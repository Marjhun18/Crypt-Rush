import unittest

from game.rooms.role3_patrick_world.data.enemies import ENEMIES


class BatBalanceTests(unittest.TestCase):
    def test_bat_speed_is_nerfed_by_exactly_one_percent(self):
        self.assertAlmostEqual(ENEMIES["bat"]["speed"], 70 * 0.99)


if __name__ == "__main__":
    unittest.main()
