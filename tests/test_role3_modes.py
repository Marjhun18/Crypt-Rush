import unittest
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from game.rooms.role3_patrick_world.data.modes import (
    MODES,
    infinity_boss_hp_multiplier,
    standard_enemy_hp_multiplier,
    standard_event_due_time,
    standard_spawn_rate,
)


class StandardTimelineTests(unittest.TestCase):
    def test_standard_bosses_are_spread_across_twenty_minute_run(self):
        events = MODES["standard"]["events"]
        boss_times = [event["t"] for event in events if event["type"] == "boss"]
        self.assertEqual(boss_times, [180, 360, 540, 720, 900, 1140])
        self.assertEqual(MODES["standard"]["duration_target"], 1200)
        self.assertEqual(MODES["standard"]["boss_hp_scale"], 0.24)

    def test_standard_waves_continue_near_the_final_boss(self):
        events = MODES["standard"]["events"]
        late_waves = [event for event in events
                      if event["type"] in {"line", "ring"} and event["t"] >= 900]
        self.assertGreaterEqual(len(late_waves), 3)
        self.assertTrue(any(event["world"] == 2 for event in late_waves))
        self.assertTrue(any(event["id"] == "ember_surge_930" for event in late_waves))
        self.assertTrue(any(event["id"] == "depths_hunt_990" for event in late_waves))
        self.assertEqual([event["t"] for event in events],
                         sorted(event["t"] for event in events))

    def test_world_two_waves_keep_spacing_if_world_transition_is_delayed(self):
        event = next(event for event in MODES["standard"]["events"]
                     if event["id"] == "wave_600")
        transition_time = 900
        due_time = standard_event_due_time(event, transition_time)
        self.assertEqual(due_time, 960)

    def test_twenty_minute_spawn_and_hp_curves_remain_bounded(self):
        self.assertGreater(standard_spawn_rate(1140), standard_spawn_rate(180))
        self.assertLessEqual(standard_spawn_rate(1200), 4.5)
        self.assertAlmostEqual(standard_enemy_hp_multiplier(1200), 3.0)


class InfinityBossScalingTests(unittest.TestCase):
    def test_repeating_bosses_keep_getting_harder_with_round_progress(self):
        first_visit = infinity_boss_hp_multiplier(5)
        next_cycle = infinity_boss_hp_multiplier(35)
        later_cycle = infinity_boss_hp_multiplier(65)
        self.assertAlmostEqual(first_visit, 1.75)
        self.assertGreater(next_cycle, first_visit)
        self.assertGreater(later_cycle, next_cycle)


class BossPatternTests(unittest.TestCase):
    def test_every_standard_boss_has_distinct_signatures_and_spiral_attacks(self):
        from game.rooms.role3_patrick_world.data.bosses import BOSSES
        signatures = {boss_id: tuple(boss["phases"][0]["patterns"])
                      for boss_id, boss in BOSSES.items()}
        self.assertEqual(len(set(signatures.values())), len(signatures))
        for boss_id in ("lich", "ash_colossus", "rift_stalker"):
            self.assertTrue(any("spiral" in pattern
                                for phase in BOSSES[boss_id]["phases"]
                                for pattern in phase["patterns"]))
        self.assertGreater(BOSSES["rift_stalker"]["hp_mul"],
                           BOSSES["lich"].get("hp_mul", 1.0))

    def test_spirals_emit_curving_projectiles(self):
        import math
        from types import SimpleNamespace
        from game.rooms.role3_patrick_world.world import WorldMixin
        game = SimpleNamespace(ebul=[])
        game.enemy_bullet = lambda x, y, angle, speed, life, damage, kind, spin=0: \
            game.ebul.append([x, y, math.cos(angle) * speed, math.sin(angle) * speed,
                              life, damage, kind, spin])
        game.boss_bullet = lambda enemy, angle, speed, damage=12, kind="boss", spin=0: \
            WorldMixin.boss_bullet(game, enemy, angle, speed, damage, kind, spin)
        boss = SimpleNamespace(x=0.0, y=0.0)
        for pattern in ("fire_spiral", "cinder_spiral", "rift_spiral"):
            game.ebul.clear()
            WorldMixin._boss_attack(game, pattern, boss, 1.0, 0.0, 50.0)
            self.assertTrue(game.ebul)
            self.assertTrue(any(bullet[7] != 0 for bullet in game.ebul))
            first = game.ebul[0]
            old_v = (first[2], first[3])
            game.p = SimpleNamespace(x=1000.0, y=1000.0)
            game.hurt_player = lambda _damage: None
            WorldMixin.update_bullets(game, 0.1)
            self.assertNotEqual((first[2], first[3]), old_v)

    def test_standard_final_boss_ends_without_post_boss_skill_reward(self):
        import game
        g = game.Game()
        g.new_run(start=False, mode="standard")
        g.standard_boss_index = len(MODES["standard"]["boss_sequence"]) - 1
        boss = g.spawn_enemy("boss", g.p.x + 80, g.p.y,
                             boss_id=MODES["standard"]["ends_on_boss"])
        g.boss = boss
        g.kill_enemy(boss)
        self.assertTrue(g.won)
        self.assertIsNotNone(g.end_timer)
        self.assertFalse(g.boss_reward_pending)


if __name__ == "__main__":
    unittest.main()
