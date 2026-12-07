import unittest

import pandas as pd

from export_private_demo import pseudonymise_demo


class PseudonymiseDemoTest(unittest.TestCase):
    def test_only_allowed_fields_and_ids_are_exported(self):
        first_player = 76561198000000001
        second_player = 76561198000000002
        ticks = pd.DataFrame({
            "tick": [10, 10, 10, 10],
            "steamid": pd.array([first_player, second_player, 0, None], dtype="UInt64"),
            "name": ["Alice", "Bob", "Bot", None],
            "crosshair_code": ["a", "b", "", ""],
            "X": [1.0, 2.0, 3.0, 4.0],
            "Y": [5.0, 6.0, 7.0, 8.0],
        })
        deaths = pd.DataFrame({
            "tick": [10, 11],
            "attacker_steamid": [str(first_player), "0"],
            "user_steamid": [str(second_player), str(first_player)],
            "assister_steamid": [None, str(second_player)],
            "user_name": ["Bob", "Alice"],
            "unexpected_steam_id": [first_player, second_player],
        })
        ticks.attrs["server_name"] = "Private server"

        private_ticks, private_deaths = pseudonymise_demo(ticks, deaths)
        first_id, second_id = private_ticks["player_id"].iloc[:2]

        self.assertEqual(list(private_ticks), ["tick", "X", "Y", "player_id"])
        self.assertEqual(list(private_deaths), [
            "tick", "total_rounds_played", "attacker_X", "attacker_Y", "user_X", "user_Y",
            "attacker_id", "victim_id", "assister_id",
        ])
        self.assertEqual(private_ticks.attrs, {})
        self.assertNotEqual(first_id, second_id)
        self.assertNotEqual(first_id, str(first_player))
        self.assertEqual(private_deaths.loc[0, "attacker_id"], first_id)
        self.assertEqual(private_deaths.loc[0, "victim_id"], second_id)
        self.assertEqual(private_deaths.loc[1, "victim_id"], first_id)
        self.assertEqual(private_deaths.loc[1, "assister_id"], second_id)
        self.assertTrue(private_ticks["player_id"].iloc[2:].isna().all())
        self.assertTrue(pd.isna(private_deaths.loc[1, "attacker_id"]))
        self.assertTrue(pd.isna(private_deaths.loc[0, "assister_id"]))
        self.assertIn("steamid", ticks)
        self.assertIn("user_steamid", deaths)

        next_ticks, _ = pseudonymise_demo(ticks, deaths)
        self.assertNotEqual(next_ticks.loc[0, "player_id"], first_id)


if __name__ == "__main__":
    unittest.main()
