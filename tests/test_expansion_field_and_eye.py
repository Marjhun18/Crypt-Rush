import unittest
from types import SimpleNamespace

from game.rooms.role2_justin_skills.expansion import ExpansionMixin


class SilentAudio:
    def play(self, _name):
        pass


class ExpansionFieldAndEyeTests(unittest.TestCase):
    def test_field_xp_gem_spawns_outside_camera_view(self):
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0),
            gems=[],
        )

        ExpansionMixin._spawn_field_gem(game)

        gem = game.gems[0]
        self.assertEqual((gem.val, gem.kind), (1, "field_xp"))
        self.assertTrue(abs(gem.x - game.p.x) > 320 / 2 or
                        abs(gem.y - game.p.y) > 180 / 2)

    def test_base_eye_shot_visibly_hits_and_damages_nearby_enemy(self):
        enemy = SimpleNamespace(x=590.0, y=350.0, r=4, dead=False)
        damages = []
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0, dmg_mult=1.0),
            enemies=[enemy], eye_fx=[], skill_evolutions={},
            expansion_clock={"eye": 0.0}, audio=SilentAudio(),
            hurt_enemy=lambda target, damage, _kx, _ky: damages.append((target, damage)),
        )

        ExpansionMixin._cast_eye(game, 1)

        self.assertEqual(game.eye_fx[0]["kind"], "shot")
        self.assertGreater(game.eye_fx[0]["t"], 0)
        ExpansionMixin._advance_eye_fx(game, 0.3)
        ExpansionMixin._advance_eye_fx(game, 0.04)
        self.assertEqual(damages, [(enemy, 10.4)])
        self.assertFalse(game.eye_fx)


if __name__ == "__main__":
    unittest.main()
