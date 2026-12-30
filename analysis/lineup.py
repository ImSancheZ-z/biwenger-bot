"""Once sugerido a partir de la plantilla y de la predicción de puntos.

Solo propone. No llama a Biwenger ni cambia la alineación.
"""
from __future__ import annotations

from analysis.forecast import MatchForecast, forecast_player
from biwenger.models import Player

# Formaciones habituales de Biwenger: portero, defensas, medios, delanteros.
FORMATIONS = {
    "3-4-3": (1, 3, 4, 3),
    "3-5-2": (1, 3, 5, 2),
    "4-3-3": (1, 4, 3, 3),
    "4-4-2": (1, 4, 4, 2),
    "4-5-1": (1, 4, 5, 1),
    "5-3-2": (1, 5, 3, 2),
    "5-4-1": (1, 5, 4, 1),
}

POSITION_ORDER = {1: 0, 2: 1, 3: 2, 4: 3}


def suggest_lineup(players: list[Player], formation: str, forecasts: dict[int, MatchForecast] | None = None) -> dict:
    if formation not in FORMATIONS:
        raise ValueError(f"Formación no contemplada: {formation}")
    forecasts = forecasts or {player.id: forecast_player(player) for player in players}
    need = FORMATIONS[formation]
    picked = []
    missing = []
    for position, count in zip((1, 2, 3, 4), need):
        pool = [
            player for player in players
            if player.position == position and forecasts[player.id].play_chance > 0
        ]
        pool.sort(key=lambda player: forecasts[player.id].expected_points, reverse=True)
        chosen = pool[:count]
        if len(chosen) < count:
            missing.append({1: "PT", 2: "DF", 3: "MC", 4: "DL"}[position])
        for player in chosen:
            forecast = forecasts[player.id]
            picked.append({
                "player": player,
                "forecast": forecast,
                "why": _why(player, forecast, pool),
            })
    picked.sort(key=lambda item: POSITION_ORDER.get(item["player"].position, 9))
    bench = []
    picked_ids = {item["player"].id for item in picked}
    for player in players:
        if player.position == 5 or player.id in picked_ids:
            continue
        forecast = forecasts[player.id]
        bench.append({"player": player, "forecast": forecast})
    bench.sort(key=lambda item: item["forecast"].expected_points, reverse=True)
    coaches = [player for player in players if player.position == 5]
    coach = None
    if coaches:
        coach = max(coaches, key=lambda player: forecasts[player.id].expected_points)
    total = round(sum(item["forecast"].expected_points for item in picked), 1)
    captain = None
    if picked:
        captain = max(picked, key=lambda item: item["forecast"].expected_points)["player"]
    return {
        "formation": formation,
        "players": picked,
        "bench": bench,
        "coach": coach,
        "captain": captain,
        "missing": missing,
        "expected_points": total,
        "complete": not missing,
    }


def best_formation(players: list[Player], forecasts: dict[int, MatchForecast] | None = None) -> dict:
    forecasts = forecasts or {player.id: forecast_player(player) for player in players}
    options = [suggest_lineup(players, formation, forecasts) for formation in FORMATIONS]
    complete = [option for option in options if option["complete"]]
    pool = complete or options
    return max(pool, key=lambda option: option["expected_points"])


def _why(player: Player, forecast: MatchForecast, pool: list[Player]) -> str:
    chance = int(round(forecast.play_chance * 100))
    if forecast.status != "ok":
        return (
            f"Entra porque, aun estando en {forecast.status_label.lower()}, "
            f"es de los que más puntos puede sumar en su puesto ({forecast.expected_points:.1f})."
        )
    return (
        f"De los mejores de su puesto ahora mismo: {forecast.expected_points:.1f} puntos esperados "
        f"y {chance}% de opciones de jugar."
    )
