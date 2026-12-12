import json
import os
import tempfile
import unittest
from unittest.mock import patch

from game.rooms.role1_onnillou_meta import save as save_module


class SaveSystemV2Tests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "save.json")
        self.old_save_path = save_module.SAVE_PATH
        save_module.SAVE_PATH = self.path

    def tearDown(self):
        save_module.SAVE_PATH = self.old_save_path
        self.temp_dir.cleanup()

    def write_raw(self, value):
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(value, handle)

    def test_new_player_defaults(self):
        data = save_module.load(self.path)
        self.assertEqual(data["version"], 2)
        self.assertEqual(data["gold"], 0)
        self.assertEqual(data["runs"], 0)
        self.assertEqual(data["meta"], {})
        self.assertEqual(data["unlocked"]["skills"], ["dmg", "rate"])
        self.assertEqual(data["unlocked"]["modes"], ["standard"])
        self.assertEqual(data["records"]["standard"]["wins"], 0)

    def test_legacy_save_migrates_and_preserves_progress(self):
        legacy = {
            "gold": 725,
            "best_time": 244.5,
            "best_kills": 300,
            "wins": 2,
            "runs": 9,
            "fastest_win": 240.0,
            "meta": {"vigor": 3, "might": 2, "reroll": 1},
        }
        self.write_raw(legacy)

        data = save_module.load(self.path)

        self.assertEqual(data["gold"], 725)
        self.assertEqual(data["meta"]["vigor"], 3)
        self.assertEqual(data["meta"]["might"], 2)
        self.assertEqual(data["runs"], 9)
        self.assertEqual(data["records"]["standard"]["best_time"], 244.5)
        self.assertEqual(data["records"]["standard"]["best_kills"], 300)
        self.assertEqual(data["records"]["standard"]["wins"], 2)
        self.assertEqual(data["records"]["standard"]["fastest_win"], 240.0)
        self.assertTrue(os.path.isfile(self.path + ".v1.bak"))
        with open(self.path + ".v1.bak", "r", encoding="utf-8") as handle:
            backup = json.load(handle)
        self.assertNotIn("version", backup)
        self.assertEqual(backup["gold"], 725)

        with open(self.path, "r", encoding="utf-8") as handle:
            rewritten = json.load(handle)
        self.assertEqual(rewritten["version"], 2)
        self.assertIn("records", rewritten)
        self.assertNotIn("best_time", rewritten)

    def test_v2_save_round_trip_preserves_unknown_keys(self):
        data = save_module.default_save()
        data["gold"] = 42
        data["meta"]["haste"] = 4
        data["unlocked"]["skills"].append("multi")
        data["future_field"] = {"keep": True}
        self.assertTrue(save_module.write(data, self.path))

        loaded = save_module.load(self.path)
        self.assertEqual(loaded["gold"], 42)
        self.assertEqual(loaded["meta"]["haste"], 4)
        self.assertIn("multi", loaded["unlocked"]["skills"])
        self.assertEqual(loaded["future_field"], {"keep": True})

    def test_missing_save_returns_defaults(self):
        data = save_module.load(self.path)
        self.assertEqual(data, save_module.default_save())
        self.assertFalse(os.path.exists(self.path))

    def test_corrupt_save_returns_defaults_and_creates_backup(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{broken")

        data = save_module.load(self.path)

        self.assertEqual(data["gold"], 0)
        self.assertEqual(data["version"], 2)
        self.assertTrue(os.path.isfile(self.path + ".bak"))
        with open(self.path + ".bak", "r", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "{broken")

    def test_wrong_types_fall_back_to_defaults(self):
        self.write_raw({
            "version": 2,
            "gold": "many",
            "runs": -5,
            "meta": {"vigor": "high", "might": 3},
            "unlocked": {"skills": "dmg", "modes": ["standard", 7]},
            "collection": {"skills_seen": {"bad": True}},
            "records": {
                "standard": {
                    "best_time": "fast",
                    "best_kills": -1,
                    "wins": True,
                    "fastest_win": None,
                },
            },
            "settings": {
                "music_volume": 99,
                "sfx_volume": -1,
                "screen_shake": "yes",
            },
        })

        data = save_module.load(self.path)

        self.assertEqual(data["gold"], 0)
        self.assertEqual(data["runs"], 0)
        self.assertEqual(data["meta"], {"vigor": 0, "might": 3})
        self.assertEqual(data["unlocked"]["skills"], [])
        self.assertEqual(data["unlocked"]["modes"], ["standard"])
        self.assertEqual(data["collection"]["skills_seen"], [])
        self.assertEqual(data["records"]["standard"]["best_time"], 0.0)
        self.assertEqual(data["records"]["standard"]["wins"], 0)
        self.assertEqual(data["settings"]["music_volume"], 1.0)
        self.assertEqual(data["settings"]["sfx_volume"], 0.0)
        self.assertTrue(data["settings"]["screen_shake"])

    def test_unsupported_save_version_is_not_overwritten(self):
        self.write_raw({
            "version": 99,
            "gold": 500,
            "meta": {"vigor": 5},
            "future_field": "preserve",
        })

        data = save_module.load(self.path)

        self.assertEqual(data["version"], 99)
        self.assertEqual(data["gold"], 500)
        self.assertEqual(data["meta"]["vigor"], 5)
        self.assertEqual(data["future_field"], "preserve")
        self.assertFalse(save_module.write(data, self.path))
        with open(self.path, "r", encoding="utf-8") as handle:
            unchanged = json.load(handle)
        self.assertEqual(unchanged["version"], 99)

    def test_failed_atomic_write_does_not_replace_save_and_cleans_tmp(self):
        self.write_raw(save_module.default_save())
        with open(self.path, "rb") as handle:
            original = handle.read()

        with patch("game.rooms.role1_onnillou_meta.save.os.replace",
                   side_effect=OSError("disk full")):
            success = save_module.write(save_module.default_save(), self.path)

        self.assertFalse(success)
        with open(self.path, "rb") as handle:
            self.assertEqual(handle.read(), original)
        self.assertFalse(os.path.exists(self.path + ".tmp"))

    def test_save_helpers_mutate_collection_unlocks_and_runs(self):
        data = save_module.default_save()
        save_module.mark_skill_seen(data, "multi")
        save_module.mark_skill_maxed(data, "multi")
        save_module.discover_super(data, "hailstorm")
        save_module.mark_enemy_seen(data, "bat")
        save_module.unlock(data, "characters", "astronomer")

        self.assertIn("multi", data["collection"]["skills_seen"])
        self.assertIn("multi", data["collection"]["skills_maxed"])
        self.assertIn("hailstorm", data["collection"]["supers_discovered"])
        self.assertIn("bat", data["collection"]["enemies_seen"])
        self.assertIn("astronomer", data["unlocked"]["characters"])

        save_module.record_run(data, "standard", {
            "gold": 37,
            "time": 245.0,
            "kills": 120,
            "won": True,
        })
        self.assertEqual(data["gold"], 37)
        self.assertEqual(data["runs"], 1)
        self.assertEqual(data["records"]["standard"]["wins"], 1)
        self.assertEqual(data["records"]["standard"]["best_kills"], 120)
        self.assertEqual(data["records"]["standard"]["fastest_win"], 245.0)

    def test_legacy_aliases_keep_existing_ui_and_world_calls_compatible(self):
        data = save_module.default_save()
        data["best_time"] = 123.0
        data["best_kills"] = 75
        data["wins"] = 1
        data["fastest_win"] = 200.0

        self.assertEqual(data["records"]["standard"]["best_time"], 123.0)
        self.assertEqual(data["records"]["standard"]["best_kills"], 75)
        self.assertEqual(data["records"]["standard"]["wins"], 1)
        self.assertEqual(data["records"]["standard"]["fastest_win"], 200.0)


if __name__ == "__main__":
    unittest.main()
