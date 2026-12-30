import unittest

from analysis.forecast import backtest_recent_form, backtest_saved_model, forecast_player, play_chance
from analysis.lineup import best_formation, suggest_lineup
from biwenger.parse import parse_players


def make_player(**fields):
    raw = {
        "id": 1,
        "name": "Uno",
        "position": 3,
        "price": 1000000,
        "points": 40,
        "playedHome": 5,
        "playedAway": 5,
        "fitness": [6, 5, 7, 4, 6],
        "status": "ok",
        "teamID": 1,
    }
    raw.update(fields)
    data = {
        "teams": {"1": {"id": 1, "name": "Club"}},
        "players": {str(raw["id"]): raw},
        "activeEvents": [{
            "id": 9,
            "games": [{
                "home": {"id": 1, "name": "Club"},
                "away": {"id": 2, "name": "Rival", "difficulty": {"rating": 40}},
            }],
        }],
    }
    return parse_players(data)[0]


class ForecastTests(unittest.TestCase):
    def test_injured_player_has_zero_chance_and_zero_points(self):
        player = make_player(status="injured", statusInfo="Lesión muscular.")
        self.assertEqual(play_chance(player), 0.0)
        forecast = forecast_player(player)
        self.assertEqual(forecast.expected_points, 0.0)
        self.assertEqual(forecast.status_label, "Lesionado")
        self.assertIn("No es un once confirmado", forecast.explanation)

    def test_doubt_is_below_available_and_explanation_is_plain(self):
        available = forecast_player(make_player(status="ok"))
        doubtful = forecast_player(make_player(id=2, status="doubt"))
        self.assertGreater(available.play_chance, doubtful.play_chance)
        self.assertGreater(available.expected_points, doubtful.expected_points)
        self.assertLess(available.low, available.expected_points)
        self.assertGreater(available.high, available.expected_points)
        self.assertIn("en casa", available.explanation)
        self.assertIn("Rival", available.explanation)

    def test_short_history_moves_toward_the_position_average(self):
        raw = forecast_player(make_player(points=8, playedHome=1, playedAway=0, fitness=[8]))
        adjusted = forecast_player(
            make_player(points=8, playedHome=1, playedAway=0, fitness=[8]),
            prior=3.0,
        )
        self.assertLess(adjusted.expected_points, raw.expected_points)
        self.assertIn("puesto", adjusted.explanation)

    def test_saved_backtest_beats_the_previous_average(self):
        result = backtest_saved_model()
        self.assertGreaterEqual(result["n"], 300)
        self.assertLess(result["mae_despues"], result["mae_antes"])
        self.assertLess(result["mae_antes"], result["mae_cero"])

    def test_backtest_beats_predicting_zero(self):
        result = backtest_recent_form([[8, 6, 7, 5], [2, 3, 2, 4], [5, 5]])
        self.assertEqual(result["n"], 2)
        self.assertLess(result["mae"], result["mae_cero"])


class LineupTests(unittest.TestCase):
    def squad(self):
        players = [make_player(id=1, name="Portero", position=1, fitness=[5, 4, 6])]
        for index in range(4):
            players.append(make_player(id=10 + index, name=f"Defensa {index}", position=2, fitness=[4 + index, 3, 5]))
        for index in range(4):
            players.append(make_player(id=20 + index, name=f"Medio {index}", position=3, fitness=[5, 6, 4]))
        for index in range(3):
            players.append(make_player(id=30 + index, name=f"Delantero {index}", position=4, fitness=[7, 6, 8]))
        players.append(make_player(id=40, name="Lesionado", position=4, status="injured", fitness=[9, 9, 9]))
        return players

    def test_formation_counts_and_injured_stays_out(self):
        suggestion = suggest_lineup(self.squad(), "4-4-2")
        self.assertTrue(suggestion["complete"])
        positions = [item["player"].position for item in suggestion["players"]]
        self.assertEqual(positions.count(1), 1)
        self.assertEqual(positions.count(2), 4)
        self.assertEqual(positions.count(3), 4)
        self.assertEqual(positions.count(4), 2)
        self.assertNotIn("Lesionado", [item["player"].name for item in suggestion["players"]])
        self.assertTrue(all(item["why"] for item in suggestion["players"]))
        self.assertIsNotNone(suggestion["captain"])
        self.assertIn(suggestion["captain"].id, [item["player"].id for item in suggestion["players"]])

    def test_incomplete_squad_reports_missing_positions(self):
        suggestion = suggest_lineup(self.squad()[:2], "4-3-3")
        self.assertFalse(suggestion["complete"])
        self.assertTrue(suggestion["missing"])

    def test_best_formation_returns_a_complete_eleven(self):
        suggestion = best_formation(self.squad())
        self.assertTrue(suggestion["complete"])
        self.assertEqual(len(suggestion["players"]), 11)
        self.assertGreater(suggestion["expected_points"], 0)


if __name__ == "__main__":
    unittest.main()
