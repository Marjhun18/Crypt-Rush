import unittest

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
        self.assertEqual(MODES["standard"]["boss_hp_scale"], 0.15)

    def test_standard_waves_continue_near_the_final_boss(self):
        events = MODES["standard"]["events"]
        late_waves = [event for event in events
                      if event["type"] in {"line", "ring"} and event["t"] >= 960]
        self.assertGreaterEqual(len(late_waves), 3)
        self.assertTrue(any(event["world"] == 2 for event in late_waves))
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


if __name__ == "__main__":
    unittest.main()
