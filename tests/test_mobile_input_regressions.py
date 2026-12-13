import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import game


class MobileInputRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def make_title_game(self):
        instance = game.Game()
        instance.is_mobile = True
        instance.set_state("title")
        return instance

    @staticmethod
    def finger_event(event_type, x, y):
        return pygame.event.Event(event_type, {"finger_id": 23, "x": x, "y": y})

    @staticmethod
    def step_without_display_reconfigure(instance):
        # Simulate Android's mobile event routing without asking SDL's desktop
        # dummy driver to emulate Android's fullscreen/SCALED mode.
        with patch.object(instance, "present"):
            instance.step(1 / 60)

    def test_swiping_across_main_menu_does_not_activate_a_menu_row(self):
        instance = self.make_title_game()
        pygame.event.clear()
        pygame.event.post(self.finger_event(pygame.FINGERDOWN, 0.5, 0.45))
        self.step_without_display_reconfigure(instance)
        self.assertEqual(instance.state, "title")
        pygame.event.post(self.finger_event(pygame.FINGERMOTION, 0.5, 0.80))
        self.step_without_display_reconfigure(instance)
        pygame.event.post(self.finger_event(pygame.FINGERUP, 0.5, 0.80))
        self.step_without_display_reconfigure(instance)
        self.assertEqual(instance.state, "title")
        pygame.quit()

    def test_a_stationary_main_menu_touch_activates_once_on_release(self):
        instance = self.make_title_game()
        pygame.event.clear()
        pygame.event.post(self.finger_event(pygame.FINGERDOWN, 0.5, 0.45))
        self.step_without_display_reconfigure(instance)
        self.assertEqual(instance.state, "title")
        pygame.event.post(self.finger_event(pygame.FINGERUP, 0.5, 0.45))
        self.step_without_display_reconfigure(instance)
        self.assertEqual(instance.state, "modes")
        pygame.quit()

    def test_synthesized_mobile_mouse_hover_and_click_are_ignored(self):
        instance = self.make_title_game()
        pygame.event.clear()
        mouse_down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                        {"button": 1, "pos": (160, 80), "touch": True})
        pygame.event.post(mouse_down)
        self.step_without_display_reconfigure(instance)
        self.assertEqual(instance.state, "title")
        pygame.quit()

    def test_level_up_has_a_free_clickable_reroll(self):
        instance = game.Game()
        instance.new_run(start=False)
        instance.set_state("levelup")
        instance.levelup_free_rerolls = 1
        instance.choices = [{"key": "old", "kind": "skill"}]
        replacement = [{"key": "new", "kind": "skill"}]
        instance.roll_choices = lambda: replacement
        instance.p.rerolls = 0
        with patch.object(instance.audio, "play"):
            self.assertTrue(instance.reroll_levelup())
        self.assertEqual(instance.choices, replacement)
        self.assertEqual(instance.levelup_free_rerolls, 0)
        self.assertEqual(instance.p.rerolls, 0)
        pygame.quit()


if __name__ == "__main__":
    unittest.main()
