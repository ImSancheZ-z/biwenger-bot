"""Predicción sencilla de puntos para la próxima jornada.

No consulta webs externas. Usa el catálogo de Biwenger que el panel ya
descarga y, para calibrar, los snapshots locales ya guardados.

Ideas tomadas de https://github.com/miguelmartt/biwenger-agent (MIT,
Copyright (c) 2026 VerticeDev): acercar la media del jugador a lo habitual
de su puesto cuando hay pocos partidos, y aplicar una corrección general
solo si baja el error en jugadores que no se usaron para calcularla.
El código de aquí es propio y el modelo sigue siendo una cuenta corta.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from biwenger.models import Player

STATUS_LABELS = {
    "ok": "Disponible",
    "doubt": "Duda",
    "injured": "Lesionado",
    "sanctioned": "Sancionado",
    "warned": "Apercibido",
    "discarded": "Descartado",
    "unknown": "Sin dato",
}

STATUS_PLAY_CHANCE = {
    "ok": 0.86,
    "warned": 0.74,
    "doubt": 0.42,
    "injured": 0.0,
    "sanctioned": 0.0,
    "discarded": 0.0,
    "unknown": 0.35,
}

# Cuántos partidos "vale" la media del puesto frente a la del jugador.
PRIOR_GAMES = 10
# Peso de las últimas jornadas. El resto es la media de temporada, ya acercada al puesto.
FORM_WEIGHT = 0.20
SNAPSHOT_DB = Path(__file__).resolve().parents[1] / "biwenger_data.sqlite3"

SOURCE_NOTE = (
    "Alineaciones externas: no usadas. LaLiga Expert y Betora no permiten "
    "reutilizar esos datos sin permiso."
)


@dataclass
class MatchForecast:
    player_id: int
    status: str
    status_label: str
    status_info: Optional[str]
    play_chance: float
    expected_points: float
    low: float
    high: float
    explanation: str


def recent_points(player: Player) -> list[float]:
    """Fitness viene con la jornada más reciente primero."""
    return [float(value) for value in player.fitness if isinstance(value, (int, float))]


def play_chance(player: Player) -> float:
    base = STATUS_PLAY_CHANCE.get(player.status, 0.35)
    if base <= 0:
        return 0.0
    window = player.fitness[:5]
    if not window:
        return round(base * 0.75, 2)
    played = sum(1 for value in window if isinstance(value, (int, float)))
    appearance = played / len(window)
    chance = base * (0.55 + 0.45 * appearance)
    return round(min(0.95, max(0.0, chance)), 2)


def _season_average(player: Player) -> Optional[float]:
    games = (player.played_home or 0) + (player.played_away or 0)
    if games <= 0:
        return None
    return player.points / games


def position_priors(players: list[Player]) -> dict[int, float]:
    """Media de puntos por partido de cada puesto, con quien ya ha jugado."""
    buckets: dict[int, list[float]] = {}
    for player in players:
        average = _season_average(player)
        if average is None or player.position == 5:
            continue
        buckets.setdefault(player.position, []).append(average)
    return {
        position: sum(values) / len(values)
        for position, values in buckets.items()
        if values
    }


def _base_points(player: Player, prior: Optional[float]) -> tuple[float, Optional[float]]:
    recent = recent_points(player)
    form = sum(recent[:5]) / len(recent[:5]) if recent else None
    season = _season_average(player)
    games = (player.played_home or 0) + (player.played_away or 0)
    if season is None and recent:
        season = sum(recent) / len(recent)
        games = len(recent)
    if season is not None and prior is not None and games > 0:
        shrunk = (season * games + prior * PRIOR_GAMES) / (games + PRIOR_GAMES)
    elif season is not None:
        shrunk = season
    elif form is not None:
        shrunk = form
    elif prior is not None:
        shrunk = prior
    else:
        shrunk = 3.0
    if form is None:
        return shrunk, form
    return FORM_WEIGHT * form + (1 - FORM_WEIGHT) * shrunk, form


def forecast_player(
    player: Player,
    prior: Optional[float] = None,
    calib: float = 1.0,
) -> MatchForecast:
    chance = play_chance(player)
    base, form = _base_points(player, prior)
    fixture = player.next_fixture
    venue = ""
    rival = ""
    if fixture:
        difficulty = fixture.difficulty if fixture.difficulty is not None else 50
        base *= 1 - 0.20 * ((difficulty - 50) / 50)
        base *= 1.06 if fixture.is_home else 0.94
        venue = "en casa" if fixture.is_home else "fuera"
        rival = fixture.rival_name

    expected = max(0.0, base * chance * calib)
    recent = recent_points(player)
    if len(recent) >= 2:
        mean = sum(recent[:5]) / len(recent[:5])
        variance = sum((value - mean) ** 2 for value in recent[:5]) / len(recent[:5])
        spread = max(1.5, variance ** 0.5)
    else:
        spread = 2.2
    low = max(0.0, expected - spread * max(chance, 0.15))
    high = expected + spread * max(chance, 0.15)

    label = STATUS_LABELS.get(player.status, player.status)
    bits = [label.lower()]
    if form is not None:
        bits.append(f"media reciente {form:.1f}")
    if prior is not None:
        bits.append("ajustada a lo habitual de su puesto")
    if rival:
        bits.append(f"{venue} contra {rival}")
    bits.append(f"{int(round(chance * 100))}% de opciones de jugar")
    explanation = "Estimación: " + ", ".join(bits) + ". No es un once confirmado."

    return MatchForecast(
        player_id=player.id,
        status=player.status,
        status_label=label,
        status_info=player.status_info,
        play_chance=chance,
        expected_points=round(expected, 1),
        low=round(low, 1),
        high=round(high, 1),
        explanation=explanation,
    )


def forecast_players(players: list[Player], calib: Optional[float] = None) -> dict[int, MatchForecast]:
    priors = position_priors(players)
    if calib is None:
        calib = learned_scale()
    return {
        player.id: forecast_player(player, prior=priors.get(player.position), calib=calib)
        for player in players
    }


def _numeric_fitness(raw) -> list[float]:
    values = []
    for part in str(raw or "").split(","):
        try:
            values.append(float(part.strip()))
        except ValueError:
            continue
    return values


def _snapshot_rows(db_path: Path = SNAPSHOT_DB) -> list[tuple[int, int, list[float]]]:
    if not db_path.exists():
        return []
    con = sqlite3.connect(db_path)
    try:
        latest = con.execute("SELECT MAX(snapshot_date) FROM player_snapshots").fetchone()[0]
        if not latest:
            return []
        rows = con.execute(
            "SELECT player_id, position, fitness FROM player_snapshots WHERE snapshot_date = ?",
            (latest,),
        ).fetchall()
    finally:
        con.close()
    parsed = []
    for player_id, position, fitness in rows:
        values = _numeric_fitness(fitness)
        if len(values) >= 3:
            parsed.append((int(player_id), int(position or 0), values))
    return parsed


def _predict_from_history(previous: list[float], prior: Optional[float], use_new: bool) -> float:
    if not use_new:
        return sum(previous) / len(previous)
    season = sum(previous) / len(previous)
    form = sum(previous[:5]) / len(previous[:5])
    games = len(previous)
    if prior is None:
        shrunk = season
    else:
        shrunk = (season * games + prior * PRIOR_GAMES) / (games + PRIOR_GAMES)
    return FORM_WEIGHT * form + (1 - FORM_WEIGHT) * shrunk


def backtest_recent_form(fitness_rows: list[list[float]]) -> dict:
    """Compara la media de jornadas anteriores con la última jornada conocida."""
    errors = []
    zero_errors = []
    for values in fitness_rows:
        if len(values) < 3:
            continue
        predicted = sum(values[1:]) / len(values[1:])
        actual = values[0]
        errors.append(abs(predicted - actual))
        zero_errors.append(abs(actual))
    if not errors:
        return {"n": 0, "mae": None, "mae_cero": None}
    return {
        "n": len(errors),
        "mae": round(sum(errors) / len(errors), 2),
        "mae_cero": round(sum(zero_errors) / len(zero_errors), 2),
    }


def backtest_saved_model(db_path: Path = SNAPSHOT_DB) -> dict:
    """Mide el modelo nuevo contra la media simple, en el último snapshot local.

    La calibración se calcula con la mitad de los jugadores y se mide en la otra.
    """
    rows = _snapshot_rows(db_path)
    if not rows:
        return {"n": 0, "mae_antes": None, "mae_despues": None, "calib": 1.0, "adoptada": False}
    by_pos: dict[int, list[float]] = {}
    for _pid, position, values in rows:
        by_pos.setdefault(position, []).append(sum(values[1:]) / len(values[1:]))
    priors = {position: sum(items) / len(items) for position, items in by_pos.items()}

    def mae(subset, use_new: bool, scale: float) -> float:
        errors = []
        for _pid, position, values in subset:
            predicted = _predict_from_history(values[1:], priors.get(position), use_new) * scale
            errors.append(abs(predicted - values[0]))
        return sum(errors) / len(errors)

    train = [row for row in rows if row[0] % 2 == 0]
    test = [row for row in rows if row[0] % 2 == 1]
    scale = 1.0
    adopted = False
    if train and test:
        preds = [_predict_from_history(values[1:], priors.get(position), True) for _pid, position, values in train]
        actuals = [values[0] for _pid, _pos, values in train]
        denom = sum(pred * pred for pred in preds)
        if denom:
            scale = max(0.8, min(1.2, sum(pred * actual for pred, actual in zip(preds, actuals)) / denom))
        adopted = mae(test, True, scale) < mae(test, True, 1.0) * 0.995
        if not adopted:
            scale = 1.0
    before = mae(rows, False, 1.0)
    after = mae(rows, True, scale if adopted else 1.0)
    return {
        "n": len(rows),
        "mae_antes": round(before, 2),
        "mae_despues": round(after, 2),
        "mae_cero": round(sum(abs(values[0]) for _pid, _pos, values in rows) / len(rows), 2),
        "calib": round(scale if adopted else 1.0, 3),
        "adoptada": adopted,
        "snapshot": "último snapshot local",
    }


_SCALE_CACHE: dict[str, float] = {}


def learned_scale(db_path: Path = SNAPSHOT_DB) -> float:
    """Factor de calibración. 1.0 si no mejora en jugadores no usados para calcularlo."""
    key = str(db_path)
    if key not in _SCALE_CACHE:
        result = backtest_saved_model(db_path)
        _SCALE_CACHE[key] = float(result.get("calib") or 1.0)
    return _SCALE_CACHE[key]
