import os
import tempfile
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

import game
from game.rooms.role1_onnillou_meta.menu import grimoire_entries
from game.rooms.role1_onnillou_meta import save as save_module
from game.rooms.role2_justin_skills.content import SKILLS, SUPERS


class GrimoireTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "grimoire.json")
        self.old_save_path = save_module.SAVE_PATH
        save_module.SAVE_PATH = self.path
        import game.shared as shared
        self.old_shared_save_path = shared.SAVE_PATH
        shared.SAVE_PATH = self.path

    def tearDown(self):
        save_module.SAVE_PATH = self.old_save_path
        import game.shared as shared
        shared.SAVE_PATH = self.old_shared_save_path
        pygame.quit()
        self.temp_dir.cleanup()

    def test_all_role2_skill_entries_are_represented(self):
        entries = grimoire_entries(save_module.default_save(), "skills")
        self.assertEqual({entry["id"] for entry in entries}, set(SKILLS))
        self.assertEqual(len(entries), len(SKILLS))

    def test_role2_super_entries_are_represented(self):
        entries = grimoire_entries(save_module.default_save(), "supers")
        self.assertEqual({entry["id"] for entry in entries}, set(SUPERS))
        self.assertEqual(entries[0]["name"], "???")
        self.assertEqual(entries[0]["status"], "LOCKED")

    def test_locked_discovered_unlocked_and_maxed_states(self):
        data = save_module.default_save()
        entries = grimoire_entries(data, "skills")
        by_id = {entry["id"]: entry for entry in entries}

        self.assertEqual(by_id["dmg"]["status"], "UNLOCKED")
        self.assertEqual(by_id["rate"]["status"], "UNLOCKED")
        self.assertEqual(by_id["multi"]["status"], "LOCKED")
        self.assertEqual(by_id["multi"]["name"], "???")

        save_module.mark_skill_seen(data, "multi")
        save_module.mark_skill_maxed(data, "multi")
        save_module.unlock(data, "skills", "pierce")
        save_module.mark_skill_seen(data, "speed")
        save_module.discover_super(data, "hailstorm")

        skill_entries = {entry["id"]: entry for entry in grimoire_entries(data, "skills")}
        super_entries = {entry["id"]: entry for entry in grimoire_entries(data, "supers")}
        self.assertEqual(skill_entries["multi"]["status"], "MAXED")
        self.assertEqual(skill_entries["pierce"]["status"], "UNLOCKED")
        self.assertEqual(skill_entries["speed"]["status"], "DISCOVERED")
        self.assertEqual(super_entries["hailstorm"]["status"], "UNLOCKED")
        self.assertEqual(super_entries["hailstorm"]["name"], "HAILSTORM")

    def test_locked_and_missing_collection_data_are_safe(self):
        data = save_module.default_save()
        data["collection"] = None
        skill_entries = grimoire_entries(data, "skills")
        super_entries = grimoire_entries(data, "supers")
        self.assertTrue(skill_entries)
        self.assertTrue(super_entries)
        by_id = {entry["id"]: entry for entry in skill_entries}
        self.assertEqual(by_id["dmg"]["status"], "UNLOCKED")
        self.assertEqual(by_id["rate"]["status"], "UNLOCKED")
        self.assertEqual(by_id["multi"]["status"], "LOCKED")
        self.assertEqual(by_id["multi"]["name"], "???")

    def test_selected_metadata_is_read_from_role2_definitions(self):
        data = save_module.default_save()
        save_module.unlock(data, "skills", "multi")
        entries = grimoire_entries(data, "skills")
        multi = next(entry for entry in entries if entry["id"] == "multi")
        self.assertEqual(multi["desc"], SKILLS["multi"]["desc"])
        self.assertEqual(multi["kind"], "weapon")

        super_entries = grimoire_entries(data, "supers")
        hailstorm = super_entries[0]
        self.assertEqual(hailstorm["unlock"], "default")
        self.assertEqual(hailstorm["status"], "LOCKED")

    def test_grimoire_navigation_and_existing_title_choices(self):
        g = game.Game()
        g.set_state("title")
        g.menu_i = 2
        g.on_key(pygame.K_RETURN)
        self.assertEqual(g.state, "grimoire")

        g.grimoire_tab = 0
        g.on_key(pygame.K_RIGHT)
        self.assertEqual(g.grimoire_tab, 1)
        g.on_key(pygame.K_ESCAPE)
        self.assertEqual(g.state, "title")

        g.menu_i = 0
        g.on_key(pygame.K_RETURN)
        self.assertEqual(g.state, "modes")

        g.set_state("title")
        g.menu_i = 1
        g.on_key(pygame.K_RETURN)
        self.assertEqual(g.state, "shop")

    def test_grimoire_mouse_and_touch_selection(self):
        g = game.Game()
        g.set_state("grimoire")
        g.on_grimoire_mouse(WIDTH // 2 + 20, 30)
        self.assertEqual(g.grimoire_tab, 1)

        g.on_grimoire_mouse(80, 44)
        self.assertEqual(g.grimoire_i, 0)

        g.on_grimoire_mouse(10, 170)
        self.assertEqual(g.state, "title")

        g.set_state("grimoire")
        g.on_finger_down(type("Finger", (), {"x": 0.75, "y": 30 / 180, "finger_id": 1})())
        self.assertEqual(g.grimoire_tab, 1)

    def test_grimoire_mouse_wheel_scrolls_and_back_button_is_in_footer(self):
        g = game.Game()
        g.set_state("grimoire")
        ww, wh = g.window.get_size()
        cw, ch = g.canvas.get_size()
        pointer = (round(30 * ww / cw), round(80 * wh / ch))
        event = pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=-1)
        with patch("pygame.event.get", return_value=[event]), \
                patch("pygame.mouse.get_pos", return_value=pointer):
            g.step(0)
        self.assertEqual(g.grimoire_scroll, 1)
        g.on_grimoire_mouse(10, 170)
        self.assertEqual(g.state, "title")

    def test_collection_progress_persists_after_save_reload(self):
        data = save_module.default_save()
        save_module.mark_skill_seen(data, "multi")
        save_module.mark_skill_maxed(data, "multi")
        save_module.discover_super(data, "hailstorm")
        save_module.unlock(data, "skills", "pierce")

        self.assertTrue(save_module.write(data, self.path))
        loaded = save_module.load(self.path)
        entries = {entry["id"]: entry for entry in grimoire_entries(loaded, "skills")}
        supers = {entry["id"]: entry for entry in grimoire_entries(loaded, "supers")}
        self.assertEqual(entries["multi"]["status"], "MAXED")
        self.assertEqual(entries["pierce"]["status"], "UNLOCKED")
        self.assertEqual(supers["hailstorm"]["status"], "UNLOCKED")
        self.assertEqual(loaded["gold"], 0)
        self.assertEqual(loaded["version"], 2)

    def test_grimoire_draws_headless_without_exception(self):
        g = game.Game()
        g.set_state("grimoire")
        g.draw()
        g.present()


WIDTH = 320


if __name__ == "__main__":
    unittest.main()
