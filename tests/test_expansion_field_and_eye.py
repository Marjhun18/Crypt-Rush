import unittest
from types import SimpleNamespace
from unittest.mock import patch

from game.rooms.role2_justin_skills.expansion import ExpansionMixin
from game.rooms.role2_justin_skills.content import SKILLS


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

    def test_field_gem_spawns_ahead_of_exploration_path_offscreen(self):
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0),
            gems=[],
            _ambient_gem_player_pos=(250.0, 350.0),
        )
        with patch("game.rooms.role2_justin_skills.expansion.random.uniform",
                   side_effect=[2.0, 0.0, 40.0]), \
             patch("game.rooms.role2_justin_skills.expansion.random.random", return_value=0.0):
            ExpansionMixin._spawn_field_gem(game)
        gem = game.gems[0]
        self.assertGreater(gem.x, game.p.x + 160)
        self.assertAlmostEqual(gem.y, game.p.y)

    def test_magnetism_range_bonus_is_small_per_level(self):
        magnet = SKILLS["magnet"]
        self.assertEqual(magnet["levels"][0][0]["value"], 1.10)
        self.assertIn("+10%", magnet["desc"][0])

    def test_field_gems_replenish_near_exploration_route(self):
        game = SimpleNamespace(
            p=SimpleNamespace(x=2400.0, y=-900.0),
            gems=[SimpleNamespace(kind="field_xp", x=0.0, y=0.0)],
            ambient_gem_cd=0.1, ambient_pickup_cd=100.0, world_pickups=[],
        )
        game._spawn_field_gem = lambda: ExpansionMixin._spawn_field_gem(game)

        ExpansionMixin._update_ambient_drops(game, 0.2)

        self.assertEqual(len(game.gems), 2)
        gem = game.gems[-1]
        self.assertTrue(abs(gem.x - game.p.x) > 320 / 2 or
                        abs(gem.y - game.p.y) > 180 / 2)

    def test_eye_cooldown_is_reduced_two_percent_per_level(self):
        game = SimpleNamespace(
            p=SimpleNamespace(x=0.0, y=0.0, dmg_mult=1.0),
            enemies=[], eye_fx=[], skill_evolutions={},
            expansion_clock={"eye": 0.0}, audio=SilentAudio(),
            _watcher_eye_offsets=lambda level: ExpansionMixin._watcher_eye_offsets(game, level),
        )
        ExpansionMixin._cast_eye(game, 1)
        self.assertAlmostEqual(game.expansion_clock["eye"], 1.86 * 0.98)

    def test_red_eye_laser_starts_at_head_eye_not_player_center(self):
        enemy = SimpleNamespace(x=600.0, y=350.0, r=4, dead=False)
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0, dmg_mult=1.0),
            enemies=[enemy], eye_fx=[], skill_evolutions={"eye": "red"},
            expansion_clock={"eye": 0.0}, audio=SilentAudio(),
            nearest_enemy=lambda _radius: enemy,
            hurt_enemy=lambda *_args: None,
        )
        ExpansionMixin._cast_eye(game, 8)
        self.assertEqual(game.eye_fx[0]["kind"], "laser")
        self.assertEqual(game.eye_fx[0]["a"], (500.0, 333.0))

    def test_base_eye_shot_visibly_hits_and_damages_nearby_enemy(self):
        enemy = SimpleNamespace(x=590.0, y=350.0, r=4, dead=False)
        damages = []
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0, dmg_mult=1.0),
            enemies=[enemy], eye_fx=[], skill_evolutions={},
            expansion_clock={"eye": 0.0}, audio=SilentAudio(),
            hurt_enemy=lambda target, damage, _kx, _ky: damages.append((target, damage)),
            _watcher_eye_offsets=lambda level: ExpansionMixin._watcher_eye_offsets(game, level),
        )

        ExpansionMixin._cast_eye(game, 1)

        self.assertEqual(game.eye_fx[0]["kind"], "shot")
        self.assertEqual((game.eye_fx[0]["x"], game.eye_fx[0]["y"]), (500.0, 333.0))
        self.assertGreater(game.eye_fx[0]["t"], 0)
        ExpansionMixin._advance_eye_fx(game, 0.3)
        ExpansionMixin._advance_eye_fx(game, 0.04)
        self.assertEqual(damages, [(enemy, 20.0)])
        self.assertFalse(game.eye_fx)


if __name__ == "__main__":
    unittest.main()
