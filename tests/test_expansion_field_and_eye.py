import unittest
import math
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

    def test_field_gem_density_replenishes_toward_nine_nearby_crystals(self):
        game = SimpleNamespace(
            p=SimpleNamespace(x=0.0, y=0.0),
            gems=[SimpleNamespace(kind="field_xp", x=i * 2.0, y=0.0)
                  for i in range(8)],
            ambient_gem_cd=0.1, ambient_pickup_cd=100.0, world_pickups=[],
        )
        game._spawn_field_gem = lambda: ExpansionMixin._spawn_field_gem(game)

        ExpansionMixin._update_ambient_drops(game, 0.2)

        self.assertEqual(sum(g.kind == "field_xp" for g in game.gems), 9)

    def test_base_eye_shot_visibly_hits_and_damages_nearby_enemy(self):
        enemy = SimpleNamespace(x=590.0, y=350.0, r=4, dead=False)
        damages = []
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0, dmg_mult=1.0),
            enemies=[enemy], eye_fx=[], skill_evolutions={},
            expansion_clock={"eye": 0.0}, audio=SilentAudio(),
            _watcher_eye_positions=lambda count: ExpansionMixin._watcher_eye_positions(game, count),
            hurt_enemy=lambda target, damage, _kx, _ky: damages.append((target, damage)),
        )

        ExpansionMixin._cast_eye(game, 1)

        self.assertEqual(game.eye_fx[0]["kind"], "shot")
        self.assertGreater(game.eye_fx[0]["t"], 0)
        ExpansionMixin._advance_eye_fx(game, 0.3)
        ExpansionMixin._advance_eye_fx(game, 0.04)
        self.assertEqual(damages, [(enemy, 10.4)])
        self.assertFalse(game.eye_fx)

    def test_each_watcher_eye_fires_from_its_own_visible_position(self):
        enemy = SimpleNamespace(x=590.0, y=350.0, r=4, dead=False)
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0, dmg_mult=1.0),
            enemies=[enemy], eye_fx=[], skill_evolutions={},
            expansion_clock={"eye": 0.0}, audio=SilentAudio(),
            _watcher_eye_positions=lambda count: ExpansionMixin._watcher_eye_positions(game, count),
            hurt_enemy=lambda *_args: None,
        )

        visible_eye_positions = ExpansionMixin._watcher_eye_positions(game, 2)
        ExpansionMixin._cast_eye(game, 2)

        shot_origins = [(fx["x"], fx["y"]) for fx in game.eye_fx]
        self.assertEqual(len(shot_origins), 2)
        self.assertEqual(shot_origins, visible_eye_positions)
        self.assertNotIn((game.p.x, game.p.y), shot_origins)
        for fx, (origin_x, origin_y) in zip(game.eye_fx, visible_eye_positions):
            angle = math.atan2(enemy.y - origin_y, enemy.x - origin_x)
            self.assertAlmostEqual(fx["vx"], math.cos(angle) * 270)
            self.assertAlmostEqual(fx["vy"], math.sin(angle) * 270)


if __name__ == "__main__":
    unittest.main()
