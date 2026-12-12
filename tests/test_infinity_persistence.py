import json
import os
import tempfile
import unittest
from unittest.mock import patch

from game import shared


class SaveMigrationTests(unittest.TestCase):
    def test_v1_stats_migrate_and_unknown_fields_survive(self):
        data = shared.migrate_save({
            "gold": 44, "runs": 7, "best_time": 210.0, "best_kills": 90,
            "wins": 2, "fastest_win": 180.0, "meta": {"vigor": 1},
            "future_setting": "kept", "collection": "bad type",
        })
        self.assertEqual(data["records"]["standard"]["best_time"], 210.0)
        self.assertEqual(data["records"]["standard"]["wins"], 2)
        self.assertEqual(data["collection"]["enemies_seen"], [])
        self.assertEqual(data["future_setting"], "kept")

    def test_infinity_records_and_discoveries_write_and_reload(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "save.json")
            with patch.object(shared, "SAVE_PATH", path):
                data = shared.migrate_save({})
                data["gold"] = 12
                shared.record_run(data, "infinity", {
                    "best_time": 300, "best_kills": 80, "best_score": 950,
                    "best_round": 6,
                })
                shared.mark_enemy_seen(data, "bone_splinter")
                shared.mark_boss_defeated(data, "lich")
                shared.mark_enemy_seen(data, "bone_splinter")
                shared.write_save(data)
                with open(path) as save_file:
                    loaded = shared.migrate_save(json.load(save_file))
            self.assertEqual(loaded["records"]["infinity"]["best_score"], 950)
            self.assertEqual(loaded["records"]["infinity"]["best_round"], 6)
            self.assertEqual(loaded["collection"]["enemies_seen"], ["bone_splinter"])
            self.assertEqual(loaded["collection"]["bosses_defeated"], ["lich"])
            self.assertEqual(loaded["runs"], 1)


if __name__ == "__main__":
    unittest.main()
