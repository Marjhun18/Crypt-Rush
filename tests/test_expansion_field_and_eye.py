import unittest
from types import SimpleNamespace

from game.rooms.role2_justin_skills.expansion import ExpansionMixin


class SilentAudio:
    def play(self, _name):
        pass


class ExpansionFieldAndEyeTests(unittest.TestCase):
    def test_field_xp_gem_spawns_inside_visible_playfield(self):
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0),
            gems=[],
        )

        ExpansionMixin._spawn_field_gem(game)

        gem = game.gems[0]
        self.assertEqual((gem.val, gem.kind), (1, "field_xp"))
        self.assertLessEqual(abs(gem.x - game.p.x), 320 * 0.46)
        self.assertLessEqual(abs(gem.y - game.p.y), 180 * 0.40)
        self.assertGreaterEqual((gem.x - game.p.x) ** 2 + (gem.y - game.p.y) ** 2, 36 ** 2)

    def test_base_eye_fires_visible_bolt_at_nearby_enemy(self):
        enemy = SimpleNamespace(x=590.0, y=350.0, dead=False)
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0, dmg_mult=1.0),
            enemies=[enemy], bolts=[], eye_fx=[], skill_evolutions={},
            expansion_clock={"eye": 0.0}, audio=SilentAudio(),
        )

        ExpansionMixin._cast_eye(game, 1)

        self.assertEqual(len(game.bolts), 1)
        self.assertGreater(game.bolts[0].vx, 0)
        self.assertEqual(game.eye_fx[0]["kind"], "shot")
        self.assertGreater(game.eye_fx[0]["t"], 0)


if __name__ == "__main__":
    unittest.main()
