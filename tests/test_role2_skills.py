import unittest
from types import SimpleNamespace

from game.rooms.role2_justin_skills.content import (
    SKILLS,
    SUPERS,
    UPGRADES,
    UP_BY_KEY,
    apply_skill_level,
    is_super_ready,
    ready_supers,
)


def make_player():
    return SimpleNamespace(
        upg={},
        dmg_mult=1.0,
        interval=1.0,
        count=1,
        pierce=0,
        speed=100.0,
        magnet=34.0,
        maxhp=100,
        hp=50,
        blades=0,
        nova_lvl=0,
        regen=0.0,
        crit=0.08,
        level=1,
    )


class SkillDataTests(unittest.TestCase):
    def test_all_skills_have_complete_level_data(self):
        self.assertEqual(len(SKILLS), 11)
        for skill_id, skill in SKILLS.items():
            with self.subTest(skill=skill_id):
                self.assertEqual(skill["id"], skill_id)
                self.assertEqual(len(skill["levels"]), skill["max_level"])
                self.assertTrue(skill["name"])
                self.assertIn("kind", skill)
                self.assertIn("tags", skill)
                self.assertIn("hooks", skill)

    def test_first_level_effects(self):
        expected = {
            "dmg": ("dmg_mult", 1.25),
            "rate": ("interval", 0.83),
            "multi": ("count", 2),
            "pierce": ("pierce", 1),
            "speed": ("speed", 110.0),
            "magnet": ("magnet", 34.0 * 1.45),
            "vigor": ("maxhp", 125),
            "blades": ("blades", 1),
            "nova": ("nova_lvl", 1),
            "regen": ("regen", 0.7),
            "crit": ("crit", 0.18),
        }

        for skill_id, (stat, value) in expected.items():
            with self.subTest(skill=skill_id):
                player = make_player()
                apply_skill_level(player, skill_id)
                self.assertAlmostEqual(getattr(player, stat), value)

    def test_vitality_also_heals(self):
        player = make_player()
        apply_skill_level(player, "vigor")
        self.assertEqual(player.maxhp, 125)
        self.assertEqual(player.hp, 75)

    def test_every_level_applies_without_error(self):
        for skill_id, skill in SKILLS.items():
            with self.subTest(skill=skill_id):
                player = make_player()
                for level in range(skill["max_level"]):
                    apply_skill_level(player, skill_id)
                    player.upg[skill_id] = level + 1
    def test_max_level_is_protected(self):
        player = make_player()
        player.upg["multi"] = SKILLS["multi"]["max_level"]
        with self.assertRaises(ValueError):
            apply_skill_level(player, "multi")

    def test_room4_legacy_card_interface(self):
        self.assertEqual(set(UP_BY_KEY), set(SKILLS))
        for card in UPGRADES:
            with self.subTest(card=card["key"]):
                self.assertIn("name", card)
                self.assertIn("col", card)
                self.assertIn("key", card)
                self.assertIn("max", card)
                self.assertTrue(callable(card["fn"]))

    def test_hailstorm_definition_preserves_permanent_skill_ids(self):
        hailstorm = SUPERS["hailstorm"]
        self.assertEqual(hailstorm["id"], "hailstorm")
        self.assertEqual(hailstorm["name"], "HAILSTORM")
        self.assertEqual(hailstorm["requires"], {"multi": 3, "rate": 3})
        self.assertEqual(hailstorm["min_player_level"], 8)
        self.assertEqual(hailstorm["replaces"], [])
        self.assertEqual(hailstorm["hooks"], ["on_fire:hailstorm_ring"])
        self.assertIn("multi", SKILLS)
        self.assertIn("rate", SKILLS)

    def test_hailstorm_requires_both_ingredients_and_player_level(self):
        player = make_player()
        player.upg.update({"multi": 3, "rate": 3})
        self.assertFalse(is_super_ready(player, "hailstorm"))

        player.level = 8
        self.assertTrue(is_super_ready(player, "hailstorm"))
        self.assertEqual(ready_supers(player), ["hailstorm"])

        player.upg["multi"] = 2
        self.assertFalse(is_super_ready(player, "hailstorm"))
        player.upg.update({"multi": 3, "rate": 2})
        self.assertFalse(is_super_ready(player, "hailstorm"))

    def test_hailstorm_cannot_be_selected_twice(self):
        player = make_player()
        player.level = 8
        player.upg.update({"multi": 3, "rate": 3, "hailstorm": 1})
        self.assertFalse(is_super_ready(player, "hailstorm"))
        self.assertEqual(ready_supers(player), [])


if __name__ == "__main__":
    unittest.main()

