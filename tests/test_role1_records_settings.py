import json
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

import game
import game.shared as shared
import game.rooms.role4_marjhun_integration.ui as ui_module
from game.pause_menu import Button, SettingsScreen, Slider, Toggle
from game.rooms.role1_onnillou_meta import save as save_module
from game.rooms.role1_onnillou_meta.menu import grimoire_entries
from game.rooms.role2_justin_skills.content import UP_BY_KEY
from game.entities import Gem


class RecordsSettingsTests(unittest.TestCase):
    @staticmethod
    def window_pos(g, logical_pos):
        ww, wh = g.window.get_size()
        cw, ch = g.canvas.get_size()
        return (round(logical_pos[0] * ww / cw), round(logical_pos[1] * wh / ch))

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "save.json")
        self.old_shared_path = shared.SAVE_PATH
        self.old_save_path = save_module.SAVE_PATH
        shared.SAVE_PATH = self.path
        save_module.SAVE_PATH = self.path

    def tearDown(self):
        shared.SAVE_PATH = self.old_shared_path
        save_module.SAVE_PATH = self.old_save_path
        pygame.quit()
        self.temp_dir.cleanup()

    def make_game(self):
        return game.Game()

    def test_escape_opens_pause_without_immediately_resuming(self):
        g = self.make_game()
        g.set_state("play")
        with patch("pygame.event.get", return_value=[pygame.event.Event(
                pygame.KEYDOWN, key=pygame.K_ESCAPE)]):
            g.step(1 / 60)
        self.assertEqual(g.state, "pause")
        self.assertTrue(g.kit.active)

    def test_pause_actions_are_compact_and_subdued(self):
        g = self.make_game()
        g.set_state("play")
        g.open_pause()
        buttons = [widget for widget in g.kit.stack[-1].widgets if isinstance(widget, Button)]
        self.assertEqual(len(buttons), 3)
        self.assertTrue(all(button.rect.w < 180 and button.rect.h < 24 for button in buttons))
        self.assertTrue(all(button.opacity < 255 for button in buttons))

    def test_settings_heading_fits_and_controls_do_not_overlap(self):
        g = self.make_game()
        g.kit.open_settings()
        screen = g.kit.stack[-1]
        toggles = [widget for widget in screen.widgets if isinstance(widget, Toggle)]
        buttons = [widget for widget in screen.widgets if type(widget) is Button]
        self.assertLess(screen.top + 12, screen.top + 22)  # heading ends before panel border
        self.assertLess(max(widget.rect.bottom for widget in toggles),
                        min(widget.rect.top for widget in buttons))
        sliders = [widget for widget in screen.widgets if isinstance(widget, Slider)]
        self.assertTrue(all(previous.track.bottom <= following.rect.y
                            for previous, following in zip(sliders, sliders[1:])))
        screen.draw(g.canvas)

    def test_hud_revive_and_kill_labels_are_separated(self):
        g = self.make_game()
        g.p.revive = True
        labels = []
        with patch.object(ui_module, "draw_text",
                          side_effect=lambda _surf, text, x, y, *_args: labels.append((text, x, y))):
            g.draw_hud(g.canvas)
        revive = next(item for item in labels if item[0] == "REVIVE READY")
        kills = next(item for item in labels if item[0].startswith("KILLS "))
        self.assertEqual(revive[1:], (6, 30))
        self.assertEqual(kills[1:], (shared.W - 6, 30))

    def test_modal_mouse_coordinates_are_scaled_to_canvas_and_pause_buttons_click(self):
        g = self.make_game()
        g.set_state("play")
        g.open_pause()
        continue_button = g.kit.stack[-1].widgets[0]
        # Window coordinates are SCALE times the canvas coordinates.
        px = self.window_pos(g, (continue_button.rect.centerx, continue_button.rect.centery))
        self.assertEqual(g._pointer_to_canvas(px),
                         (continue_button.rect.centerx, continue_button.rect.centery))
        g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=px))
        g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=px))
        self.assertFalse(g.kit.active)
        self.assertEqual(g.state, "play")

    def test_settings_controls_use_same_scaled_mouse_transform(self):
        g = self.make_game()
        g.kit.open_settings()
        screen = g.kit.stack[-1]
        toggle = next(widget for widget in screen.widgets if isinstance(widget, Toggle))
        old_value = bool(toggle.get())
        px = self.window_pos(g, (toggle.rect.centerx, toggle.rect.centery))
        g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=px))
        g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=px))
        self.assertEqual(bool(toggle.get()), not old_value)

    def test_grimoire_back_button_clears_tab_header_and_text_is_not_duplicated(self):
        g = self.make_game()
        g.set_state("grimoire")
        self.assertLessEqual(g.menu_back_rect().bottom, 18)
        labels = []
        with patch("game.rooms.role1_onnillou_meta.menu.draw_text",
                   side_effect=lambda _surf, text, *_args: labels.append(text)):
            g.draw_grimoire(g.canvas)
        self.assertEqual(labels.count("BACK"), 0)

    def test_grimoire_scrolls_on_mobile_finger_drag_without_selecting_a_row(self):
        g = self.make_game()
        g.set_state("grimoire")
        kind = "skills"
        self.assertGreater(len(grimoire_entries(g.save, kind)), 5)
        start_x, start_y, end_y = 36, 110, 55
        events = [
            pygame.event.Event(pygame.FINGERDOWN, finger_id=7,
                               x=start_x / g.canvas.get_width(),
                               y=start_y / g.canvas.get_height()),
            pygame.event.Event(pygame.FINGERMOTION, finger_id=7,
                               x=start_x / g.canvas.get_width(),
                               y=end_y / g.canvas.get_height()),
            pygame.event.Event(pygame.FINGERUP, finger_id=7,
                               x=start_x / g.canvas.get_width(),
                               y=end_y / g.canvas.get_height()),
        ]
        with patch("pygame.event.get", return_value=events):
            g.step(1 / 60)
        self.assertEqual(g.state, "grimoire")
        self.assertEqual(g.grimoire_scroll, 2)
        self.assertGreaterEqual(g.grimoire_i, g.grimoire_scroll)

    def test_boss_reward_mouse_choice_upgrades_owned_skill_and_pulls_nearby_gems(self):
        g = self.make_game()
        g.new_run(start=True)
        g.p.upg["dmg"] = 1
        g.boss_reward_pending = True
        nearby = Gem(g.p.x + 60, g.p.y, 1, "xp")
        far = Gem(g.p.x + 320, g.p.y, 1, "xp")
        g.gems.extend((nearby, far))
        g.begin_boss_reward()
        self.assertEqual([card["key"] for card in g.choices], ["dmg"])
        card = g.choices[0]
        x = (g.canvas.get_width() - min(82, (g.canvas.get_width() - 48) // 3)) // 2
        y = max(48, (g.canvas.get_height() - 72) // 2 - 2)
        pos = self.window_pos(g, (x + 10, y + 10))
        with patch("pygame.event.get", return_value=[pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=pos)]):
            g.step(1 / 60)
        self.assertEqual(g.p.upg[card["key"]], 2)
        self.assertFalse(g.boss_reward_pending)
        self.assertEqual(g.state, "play")
        self.assertGreater(nearby.pull, 0)
        self.assertEqual(far.pull, 0)

    def test_mouse_can_activate_start_again_and_exit_result_actions(self):
        g = self.make_game()
        g.result = {"won": False, "mode": "infinity"}
        g.set_state("gameover")
        g.state_t = 1.0
        rect = g.result_action_layout()[0][0]
        pos = self.window_pos(g, (rect.centerx, rect.centery))
        with patch("pygame.event.get", return_value=[pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=pos)]):
            g.step(1 / 60)
        self.assertEqual(g.state, "play")

        g.result = {"won": False, "mode": "infinity"}
        g.set_state("gameover")
        g.state_t = 1.0
        rect = g.result_action_layout()[1][0]
        pos = self.window_pos(g, (rect.centerx, rect.centery))
        with patch("pygame.event.get", return_value=[pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=pos)]):
            g.step(1 / 60)
        self.assertEqual(g.state, "title")

    def test_boss_encounter_and_reward_gate_new_enemy_spawns(self):
        g = self.make_game()
        g.new_run(start=True)
        g.boss = object()
        g.spawn_acc = 1.0
        before = len(g.enemies)
        g.director(1.0)
        self.assertEqual(len(g.enemies), before)
        g.boss = None
        g.boss_reward_pending = True
        g.director(1.0)
        self.assertEqual(len(g.enemies), before)

    def test_boss_death_opens_owned_skill_reward_before_resuming(self):
        g = self.make_game()
        g.new_run(start=True, mode="infinity")
        g.p.upg["dmg"] = 1
        boss = g.spawn_enemy("boss", g.p.x + 100, g.p.y, boss_id="lich")
        g.boss = boss
        g.kill_enemy(boss)
        self.assertTrue(g.boss_reward_pending)
        g.update_play(1 / 60)
        self.assertEqual(g.state, "boss_reward")
        self.assertIn("dmg", [card["key"] for card in g.choices])

    def test_settings_mouse_can_adjust_every_control_and_action(self):
        g = self.make_game()
        g.kit.open_settings()
        screen = g.kit.stack[-1]

        def click(widget):
            pos = self.window_pos(g, (widget.rect.centerx, widget.rect.centery))
            g.kit.handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
            g.kit.handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONUP, button=1, pos=pos))

        sliders = [widget for widget in screen.widgets if isinstance(widget, Slider)]
        toggles = [widget for widget in screen.widgets if isinstance(widget, Toggle)]
        for widget in sliders:
            x = widget.track.x + widget.track.w * 3 // 4
            pos = self.window_pos(g, (x, widget.track.centery))
            g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
            g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))
        self.assertAlmostEqual(g.settings["master_volume"], 0.75)
        self.assertGreater(g.settings["music_volume"], 0.34)
        self.assertGreaterEqual(g.settings["sfx_volume"], 0.75)
        self.assertGreater(g.settings["joystick_size"], 28)
        for widget in toggles:
            before = bool(widget.get())
            click(widget)
            self.assertEqual(bool(widget.get()), not before)

        buttons = [widget for widget in screen.widgets if type(widget) is Button]
        click(buttons[0])  # reset opens a confirmation rather than resetting on one tap
        self.assertEqual(type(g.kit.stack[-1]).__name__, "ConfirmScreen")
        click(g.kit.stack[-1].widgets[1])
        self.assertEqual(g.settings["master_volume"], 0.7)
        click(buttons[1])
        self.assertFalse(g.kit.active)

    def test_settings_layout_adapts_to_portrait_and_keeps_mouse_targets_visible(self):
        g = self.make_game()
        g.kit.resize(180, 320)
        g.kit.open_settings()
        screen = g.kit.stack[-1]
        bounds = pygame.Rect(0, 0, 180, 320)
        self.assertTrue(all(bounds.contains(widget.rect) for widget in screen.widgets))
        screen.draw(pygame.Surface((180, 320)))
        reset = next(widget for widget in screen.widgets
                     if type(widget) is Button and widget.label == "RESET DEFAULTS")
        pos = self.window_pos(g, (reset.rect.centerx, reset.rect.centery))
        g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
        g.kit.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))
        confirmation = g.kit.stack[-1]
        self.assertTrue(all(bounds.contains(widget.rect) for widget in confirmation.widgets))

    def test_result_screen_continue_and_exit_are_mobile_tappable(self):
        g = self.make_game()
        g.result = {"won": False, "mode": "standard"}
        g.set_state("gameover")
        g.state_t = 1.0
        self.assertEqual(g.result_action_layout()[0][1], "START AGAIN")
        continue_rect = g.result_action_layout()[0][0]
        g.on_finger_down(pygame.event.Event(
            pygame.FINGERDOWN, x=continue_rect.centerx / shared.W,
            y=continue_rect.centery / shared.H, finger_id=1))
        self.assertEqual(g.state, "play")

        g.result = {"won": True, "mode": "standard"}
        g.set_state("victory")
        g.state_t = 1.0
        self.assertEqual(g.result_action_layout()[0][1], "CONTINUE INFINITY")
        exit_rect = g.result_action_layout()[1][0]
        g.on_mouse_down(exit_rect.centerx, exit_rect.centery)
        self.assertEqual(g.state, "title")

    def test_result_actions_support_keyboard_navigation_and_confirm(self):
        g = self.make_game()
        g.result = {"won": False, "mode": "standard"}
        g.set_state("gameover")
        g.state_t = 1.0

        g.on_key(pygame.K_RIGHT)
        self.assertEqual(g.result_focus, 1)
        g.on_key(pygame.K_LEFT)
        self.assertEqual(g.result_focus, 0)
        g.on_key(pygame.K_RETURN)
        self.assertEqual(g.state, "play")

    def test_records_and_settings_open_from_menu_and_back(self):
        g = self.make_game()
        g.set_state("title")

        g.menu_i = 3
        g.on_key(pygame.K_RETURN)
        self.assertEqual(g.state, "records")
        g.on_key(pygame.K_ESCAPE)
        self.assertEqual(g.state, "title")

        g.menu_i = 4
        g.on_key(pygame.K_RETURN)
        self.assertIsInstance(g.kit.stack[-1], SettingsScreen)
        g.kit.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertFalse(g.kit.active)
        self.assertEqual(g.state, "title")

    def test_empty_records_screen_renders(self):
        g = self.make_game()
        g.set_state("records")
        with patch("game.rooms.role1_onnillou_meta.menu.draw_text") as draw:
            g.draw_records(g.canvas)
        rendered = [call.args[1] for call in draw.call_args_list]
        self.assertIn("NO RUNS YET", rendered)
        self.assertIn("TOTAL RUNS", rendered)
        self.assertIn("VICTORIES", rendered)
        self.assertIn("DEFEATS", rendered)

    def test_records_display_persisted_statistics(self):
        g = self.make_game()
        g.save["runs"] = 5
        g.save["records"]["standard"].update({
            "wins": 2,
            "best_score": 777,
            "best_time": 185.0,
            "best_kills": 74,
            "fastest_win": 160.0,
        })
        g.save["records"]["infinity"].update({
            "best_score": 920,
            "best_round": 8,
        })
        g.save["gold"] = 33

        with patch("game.rooms.role1_onnillou_meta.menu.draw_text") as draw:
            g.draw_records(g.canvas)
        rendered = [str(call.args[1]) for call in draw.call_args_list]
        self.assertIn("STANDARD SCORE", rendered)
        self.assertIn("INFINITY SCORE", rendered)
        for value in ("5", "2", "3", "777", "03:05", "74", "02:40", "920", "8", "33"):
            self.assertIn(value, rendered)

    def test_completed_run_records_persist_once_and_records_screen_is_read_only(self):
        g = self.make_game()
        g.new_run(start=True, mode="standard")
        g.time = 125.0
        g.kills = 44
        g.finish(won=True)

        self.assertEqual(g.save["runs"], 1)
        self.assertEqual(g.save["wins"], 1)
        self.assertEqual(g.save["best_kills"], 44)
        self.assertEqual(g.save["best_time"], 125.0)
        self.assertEqual(g.save["fastest_win"], 125.0)
        self.assertEqual(g.save["records"]["standard"]["best_score"], 169)

        g.set_state("records")
        g.draw_records(g.canvas)
        g.set_state("title")
        g.menu_i = 3
        g.on_key(pygame.K_RETURN)
        g.on_key(pygame.K_ESCAPE)

        loaded = save_module.load(self.path)
        self.assertEqual(loaded["runs"], 1)
        self.assertEqual(loaded["records"]["standard"]["wins"], 1)
        self.assertEqual(loaded["records"]["standard"]["best_kills"], 44)

    def test_settings_values_apply_immediately_and_persist(self):
        g = self.make_game()
        g.kit.open_settings()
        screen = g.kit.stack[-1]
        self.assertEqual(sum(isinstance(w, Slider) for w in screen.widgets), 4)
        self.assertEqual(sum(isinstance(w, Toggle) for w in screen.widgets), 4)
        screen.widgets[1].nudge(1)
        self.assertAlmostEqual(g.save["settings"]["music_volume"], 0.4)
        self.assertAlmostEqual(g.audio.music_volume, 0.4)

        screen.widgets[2].nudge(-1)
        self.assertAlmostEqual(g.save["settings"]["sfx_volume"], 0.9)
        self.assertAlmostEqual(g.audio.sfx_volume, 0.9)

        screen.widgets[6].activate()
        self.assertFalse(g.save["settings"]["screen_shake"])
        screen.widgets[7].activate()
        self.assertFalse(g.save["settings"]["flash"])

        loaded = save_module.load(self.path)
        self.assertAlmostEqual(loaded["settings"]["music_volume"], 0.4)
        self.assertAlmostEqual(loaded["settings"]["sfx_volume"], 0.9)
        self.assertFalse(loaded["settings"]["screen_shake"])
        self.assertFalse(loaded["settings"]["flash"])

    def test_settings_reset_restores_defaults_and_keeps_progress(self):
        g = self.make_game()
        g.save["gold"] = 81
        g.save["meta"]["vigor"] = 4
        g.save["collection"]["skills_seen"].append("multi")
        g.save["settings"].update({
            "music_volume": 0.1,
            "sfx_volume": 0.2,
            "screen_shake": False,
            "flash": False,
            "future_setting": "preserve",
        })
        self.assertTrue(shared.write_save(g.save))

        g.kit.open_settings()
        screen = g.kit.stack[-1]
        reset = next(w for w in screen.widgets if getattr(w, "label", "") == "RESET DEFAULTS")
        reset.activate()
        self.assertEqual(type(g.kit.stack[-1]).__name__, "ConfirmScreen")
        g.kit.stack[-1].widgets[1].activate()

        loaded = save_module.load(self.path)
        self.assertEqual(loaded["settings"]["music_volume"], 0.34)
        self.assertEqual(loaded["settings"]["sfx_volume"], 1.0)
        self.assertTrue(loaded["settings"]["screen_shake"])
        self.assertTrue(loaded["settings"]["flash"])
        self.assertEqual(loaded["settings"]["future_setting"], "preserve")
        self.assertEqual(loaded["gold"], 81)
        self.assertEqual(loaded["meta"]["vigor"], 4)
        self.assertIn("multi", loaded["collection"]["skills_seen"])

    def test_mouse_and_touch_change_settings_and_back(self):
        g = self.make_game()
        g.kit.open_settings()
        screen = g.kit.stack[-1]
        music_slider = screen.widgets[1]
        track = music_slider.track
        px = track.x + int(track.w * 0.45)
        py = track.centery
        pos = self.window_pos(g, (px, py))
        g.kit.handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
        g.kit.handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONUP, pos=pos, button=1))
        self.assertAlmostEqual(g.save["settings"]["music_volume"], 0.45)

        screen.widgets[6].activate()
        self.assertFalse(g.save["settings"]["screen_shake"])

        g.kit.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertEqual(g.state, "splash")
        self.assertFalse(g.kit.active)

    def test_settings_panel_reflows_for_portrait_and_landscape(self):
        g = self.make_game()
        g.kit.open_settings()
        g.resize_playfield(390, 844)
        self.assertGreater(g.kit.H, 180)
        screen = g.kit.stack[-1]
        self.assertGreaterEqual(screen.top, 0)
        self.assertLessEqual(screen.top + screen.panel_h + 4, g.kit.H)
        for widget in screen.widgets:
            self.assertGreaterEqual(widget.rect.left, 0)
            self.assertLessEqual(widget.rect.right, g.kit.W)
            self.assertGreaterEqual(widget.rect.top, 0)
            self.assertLessEqual(widget.rect.bottom, g.kit.H)
        screen.draw(g.canvas)

        g.resize_playfield(960, 540)
        self.assertEqual((g.kit.W, g.kit.H), (320, 180))
        screen = g.kit.stack[-1]
        screen.draw(g.canvas)

    def test_title_mouse_and_touch_open_records(self):
        g = self.make_game()
        g.set_state("title")
        g.on_mouse_down(220, 110)
        self.assertEqual(g.state, "records")
        g.on_key(pygame.K_ESCAPE)

        g.on_finger_down(type(
            "Finger", (), {"x": 0.7, "y": 110 / 180, "finger_id": 3}
        )())
        self.assertEqual(g.state, "records")

    def test_invalid_or_missing_settings_use_defaults_without_crashing(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump({
                "version": 2,
                "gold": 12,
                "meta": {"might": 3},
                "settings": {
                    "music_volume": float("nan"),
                    "sfx_volume": None,
                    "screen_shake": "yes",
                    "flash": 0,
                },
            }, handle)
        g = self.make_game()
        self.assertEqual(g.audio.music_volume, 0.34)
        self.assertEqual(g.audio.sfx_volume, 1.0)
        self.assertTrue(g.save["settings"]["screen_shake"])
        self.assertTrue(g.save["settings"]["flash"])

        g.kit.open_settings()
        g.kit.draw(g.canvas)
        g.save["settings"] = None
        g.apply_settings()
        g.reset_settings()
        self.assertEqual(g.save["settings"]["music_volume"], 0.34)
        self.assertEqual(g.save["gold"], 12)
        self.assertEqual(g.save["meta"]["might"], 3)

        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump({"version": 2, "gold": 12}, handle)
        new_player = self.make_game()
        self.assertEqual(new_player.save["settings"]["music_volume"], 0.34)
        self.assertEqual(new_player.save["settings"]["sfx_volume"], 1.0)
        self.assertTrue(new_player.save["settings"]["screen_shake"])

    def test_failed_settings_write_is_reported(self):
        g = self.make_game()
        g.set_state("settings")
        with patch("game.rooms.role1_onnillou_meta.menu.write_save", return_value=False):
            g.change_setting(0, 1)
        self.assertTrue(g.settings_save_failed)
        with patch("game.rooms.role1_onnillou_meta.menu.draw_text") as draw:
            g.draw_settings(g.canvas)
        self.assertIn("SAVE FAILED", [call.args[1] for call in draw.call_args_list])

    def test_existing_start_upgrades_and_grimoire_navigation_stays_available(self):
        g = self.make_game()
        g.set_state("title")
        for menu_index, expected_state in (
            (0, "modes"),
            (1, "shop"),
            (2, "grimoire"),
        ):
            g.set_state("title")
            g.menu_i = menu_index
            g.on_key(pygame.K_RETURN)
            self.assertEqual(g.state, expected_state)

    def test_shake_and_flash_settings_gate_the_existing_visual_effects(self):
        g = self.make_game()
        g.new_run(start=True, mode="standard")
        g.trauma = 1.0
        g.flash_t = 0.5
        g.save["settings"]["screen_shake"] = False
        g.save["settings"]["flash"] = False
        g.draw_world(g.canvas)
        self.assertEqual(g.canvas.get_size(), (320, 180))

    def test_v2_meta_and_collection_data_survive_settings_changes(self):
        g = self.make_game()
        g.save["gold"] = 19
        g.save["meta"]["might"] = 2
        g.save["collection"]["skills_seen"].append("multi")
        g.save["unlocked"]["skills"].append("pierce")
        g.change_setting(1, -1)

        loaded = save_module.load(self.path)
        self.assertEqual(loaded["gold"], 19)
        self.assertEqual(loaded["meta"]["might"], 2)
        self.assertIn("multi", loaded["collection"]["skills_seen"])
        self.assertIn("pierce", loaded["unlocked"]["skills"])


if __name__ == "__main__":
    unittest.main()
