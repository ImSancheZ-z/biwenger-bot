"""Predicción sencilla de puntos para la próxima jornada.

No consulta ninguna web. Usa solo el catálogo de Biwenger que el panel ya
descarga: estado, texto de la lesión, puntos recientes (fitness), partidos
jugados y dificultad del próximo rival.

La probabilidad no es un once confirmado. Sin una fuente externa de
alineaciones con permiso claro de reutilización, es una estimación a partir
del estado y de si el jugador ha puntuado en las últimas jornadas.
"""
from __future__ import annotations

from dataclasses import dataclass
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

# Base de probabilidad de jugar, antes de mirar si ha puntuado últimamente.
STATUS_PLAY_CHANCE = {
    "ok": 0.86,
    "warned": 0.74,
    "doubt": 0.42,
    "injured": 0.0,
    "sanctioned": 0.0,
    "discarded": 0.0,
    "unknown": 0.35,
}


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


def forecast_player(player: Player) -> MatchForecast:
    chance = play_chance(player)
    recent = recent_points(player)
    form = sum(recent[:5]) / len(recent[:5]) if recent else None
    season = _season_average(player)
    if form is not None and season is not None:
        base = 0.65 * form + 0.35 * season
    elif form is not None:
        base = form
    elif season is not None:
        base = season
    else:
        base = 3.0

    fixture = player.next_fixture
    venue = ""
    rival = ""
    if fixture:
        difficulty = fixture.difficulty if fixture.difficulty is not None else 50
        # Rival fácil (dificultad baja) sube un poco la previsión; difícil, la baja.
        base *= 1 - 0.20 * ((difficulty - 50) / 50)
        base *= 1.06 if fixture.is_home else 0.94
        venue = "en casa" if fixture.is_home else "fuera"
        rival = fixture.rival_name

    expected = max(0.0, base * chance)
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


def backtest_recent_form(fitness_rows: list[list[float]]) -> dict:
    """Compara la media de jornadas anteriores con la última jornada conocida.

    Cada fila es fitness numérico, jornada más reciente primero.
    """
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
