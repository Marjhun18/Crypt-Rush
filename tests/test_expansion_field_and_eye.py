import unittest
import math
from types import SimpleNamespace

from game.rooms.role2_justin_skills.expansion import ExpansionMixin


class SilentAudio:
    def play(self, _name):
        pass


class ExpansionFieldAndEyeTests(unittest.TestCase):
    def test_eight_eyes_are_the_base_cap_and_level_nine_offers_three_forms(self):
        import os
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        import game
        from game.rooms.role2_justin_skills.content import SKILLS
        from game.rooms.role2_justin_skills.expansion import EYE_EVOLUTIONS

        g = game.Game()
        g.new_run(start=False)
        g.p.upg["eye"] = 8
        g.skill_evolutions = {}
        self.assertEqual(SKILLS["eye"]["max_level"], 9)
        self.assertEqual(len(ExpansionMixin._watcher_eye_positions(g, min(8, g.p.upg["eye"]))), 8)
        self.assertNotEqual({card["key"] for card in g.roll_choices()}, set(EYE_EVOLUTIONS))
        g.p.upg["eye"] = 9
        self.assertEqual({card["key"] for card in g.roll_choices()}, set(EYE_EVOLUTIONS))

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
            self.assertAlmostEqual(fx["vx"], math.cos(angle) * 340)
            self.assertAlmostEqual(fx["vy"], math.sin(angle) * 340)

    def test_hailstorm_fires_sixteen_bolts_on_each_fourth_volley(self):
        game = SimpleNamespace(
            p=SimpleNamespace(upg={"hailstorm": 1}, x=100.0, y=90.0,
                              bolt_dmg=12.0, dmg_mult=1.0),
            bolts=[], hailstorm_volley=0, hailstorm_fx=0.0,
            audio=SilentAudio(),
        )
        for _ in range(3):
            ExpansionMixin._hailstorm_volley(game)
            self.assertEqual(game.bolts, [])
        ExpansionMixin._hailstorm_volley(game)
        self.assertEqual(len(game.bolts), 16)
        self.assertAlmostEqual(game.bolts[0].dmg, 8.4)
        self.assertGreater(game.hailstorm_fx, 0)

    def test_purple_eye_repeats_multitarget_cuts(self):
        enemy = SimpleNamespace(x=560.0, y=333.0, r=5, dead=False)
        second = SimpleNamespace(x=590.0, y=328.0, r=5, dead=False)
        damages = []
        game = SimpleNamespace(
            p=SimpleNamespace(x=500.0, y=350.0, dmg_mult=1.0),
            enemies=[enemy, second], eye_fx=[], skill_evolutions={"eye": "purple"},
            expansion_clock={"eye": 0.0}, anim=0.0, audio=SilentAudio(),
            _watcher_eye_positions=lambda count: ExpansionMixin._watcher_eye_positions(game, count),
            nearest_enemy=lambda _range: enemy,
            hurt_enemy=lambda target, damage, _kx, _ky: damages.append((target, damage)),
        )
        ExpansionMixin._cast_eye(game, 8)
        self.assertEqual(len([fx for fx in game.eye_fx if fx["kind"] == "slash"]), 4)
        self.assertEqual(sum(target is enemy for target, _ in damages), 4)
        self.assertEqual(sum(target is second for target, _ in damages), 4)
        self.assertAlmostEqual(game.expansion_clock["eye"], 0.82)


if __name__ == "__main__":
    unittest.main()
