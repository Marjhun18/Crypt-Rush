import random
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from game.rooms.role2_justin_skills.content import (
    HEAL_CARD,
    SKILLS,
    SUPERS,
    UPGRADES,
    UP_BY_KEY,
    almost_ready,
    apply_skill_level,
    describe,
    is_super_ready,
    ready_supers,
)
from game.rooms.role2_justin_skills.skills import (
    SkillsMixin,
    apply_offer,
    roll_offers,
)


def make_player():
    return SimpleNamespace(
        upg={},
        x=100,
        y=90,
        dmg_mult=1.0,
        interval=1.0,
        count=1,
        pierce=0,
        speed=100.0,
        magnet=34.0,
        xp_mult=1.0,
        maxhp=100,
        hp=50,
        blades=0,
        nova_lvl=0,
        regen=0.0,
        crit=0.08,
        level=1,
    )


class FakeSave:
    def __init__(self, unlocked=None):
        self.unlocked = unlocked
        self.seen = []
        self.maxed = []
        self.discovered = []

    def is_unlocked(self, kind, skill_id):
        if kind != "skills":
            return False
        return self.unlocked is None or skill_id in self.unlocked

    def mark_skill_seen(self, skill_id):
        self.seen.append(skill_id)

    def mark_skill_maxed(self, skill_id):
        self.maxed.append(skill_id)

    def discover_super(self, super_id):
        self.discovered.append(super_id)


class SkillDataTests(unittest.TestCase):
    def test_all_skills_have_complete_level_data(self):
        self.assertEqual(len(SKILLS), 21)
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
            "multi": ("count", 3),
            "pierce": ("pierce", 1),
            "speed": ("speed", 110.0),
            "magnet": ("magnet", 34.0 * 1.12),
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
        self.assertEqual(UP_BY_KEY["hailstorm"]["kind"], "super")

    def test_hailstorm_definition_preserves_permanent_skill_ids(self):
        hailstorm = SUPERS["hailstorm"]
        self.assertEqual(hailstorm["id"], "hailstorm")
        self.assertEqual(hailstorm["name"], "HAILSTORM")
        self.assertEqual(hailstorm["requires"], {"multi": 3, "rate": 3})
        self.assertEqual(hailstorm["min_player_level"], 8)
        self.assertEqual(hailstorm["replaces"], ["multi", "rate"])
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

    def test_almost_ready_reports_one_missing_requirement(self):
        player = make_player()
        player.level = 8
        player.upg.update({"multi": 3, "rate": 2})
        self.assertEqual(almost_ready(player), [("hailstorm", [("rate", 1)])])

        player.upg["rate"] = 3
        player.level = 1
        self.assertEqual(almost_ready(player), [("hailstorm", [("player_level", 7)])])

    def test_describe_returns_skill_and_super_text(self):
        self.assertEqual(describe("multi", 0), ["LV 1: +2 EXTRA BOLTS", "NEXT: +1 EACH LEVEL"])
        self.assertEqual(describe("hailstorm", 0),
                         ["CONSUMES MULTI + RATE", "16 BOLTS EVERY 4TH SHOT"])

    def test_roll_offers_guarantees_ready_super_in_first_slot(self):
        player = make_player()
        player.level = 8
        player.upg.update({"multi": 3, "rate": 3})
        offers = roll_offers(player, rng=random.Random(1))
        self.assertEqual(offers[0], {
            "id": "hailstorm",
            "kind": "super",
            "level_from": 0,
            "level_to": 1,
        })
        self.assertEqual(len(offers), 3)
        self.assertEqual(roll_offers(player, rng=random.Random(2))[0]["id"], "hailstorm")

    def test_roll_offers_excludes_maxed_and_locked_skills(self):
        player = make_player()
        player.upg["multi"] = SKILLS["multi"]["max_level"]
        save = FakeSave(["dmg", "rate"])
        offers = roll_offers(player, save, rng=random.Random(1))
        ids = {offer["id"] for offer in offers}
        self.assertNotIn("multi", ids)
        self.assertTrue(ids <= (set(SKILLS) - {"multi"}) | {"heal"})

    def test_default_skills_ignore_incomplete_legacy_unlocked_list(self):
        player = make_player()
        save = FakeSave(["dmg", "rate"])
        offers = roll_offers(player, save, rng=random.Random(4))
        self.assertTrue(any(offer["id"] not in {"dmg", "rate", "heal"} for offer in offers))

        with patch.dict(SKILLS["multi"], {"unlock": "gold:100"}):
            gated = roll_offers(player, save, rng=random.Random(4))
        self.assertNotIn("multi", {offer["id"] for offer in gated})

    def test_roll_offers_applies_weapon_pity_rule(self):
        player = make_player()
        offers = roll_offers(player, rng=random.Random(1), force_weapon=True)
        self.assertTrue(any(
            offer["kind"] == "skill"
            and SKILLS[offer["id"]]["kind"] == "weapon"
            for offer in offers
        ))

    def test_early_offers_guarantee_a_group_clearing_weapon_until_owned(self):
        for seed in range(20):
            player = make_player()
            offers = roll_offers(
                player,
                rng=random.Random(seed),
                force_group_weapon=True,
            )
            self.assertTrue(any(
                offer["kind"] == "skill" and offer["id"] in {"multi", "pierce", "blades", "nova"}
                for offer in offers
            ))

        game = SimpleNamespace(p=make_player(), save=FakeSave(), _weapon_pity_streak=0)
        game.roll_choices = SkillsMixin.roll_choices.__get__(game)
        cards = game.roll_choices()
        self.assertTrue(any(card["key"] in {"multi", "pierce", "blades", "nova"} for card in cards))

    def test_apply_offer_updates_skill_and_save_collection(self):
        player = make_player()
        save = FakeSave()
        game = SimpleNamespace(p=player, save=save)
        offer = {
            "id": "multi",
            "kind": "skill",
            "level_from": 0,
            "level_to": 1,
        }
        apply_offer(game, offer)
        self.assertEqual(player.upg["multi"], 1)
        self.assertEqual(player.count, 3)
        self.assertEqual(save.seen, ["multi"])

    def test_legacy_choice_keeps_current_skill_level(self):
        player = make_player()
        player.upg["multi"] = 1
        for skill_id, skill in SKILLS.items():
            if skill_id != "multi":
                player.upg[skill_id] = skill["max_level"]
        game = SimpleNamespace(
            p=player,
            save=FakeSave(),
            _weapon_pity_streak=0,
        )
        game.roll_choices = SkillsMixin.roll_choices.__get__(game)
        game.pick_upgrade = SkillsMixin.pick_upgrade.__get__(game)
        game.pending = 0
        game.sel = 0
        game.choices = game.roll_choices()
        game.audio = SimpleNamespace(play=lambda name: None)
        game.burst = lambda *args: None
        game.set_state = lambda state: None
        for index, card in enumerate(game.choices):
            if card["key"] == "multi":
                game.sel = index
                break
        game.pick_upgrade()
        self.assertEqual(player.upg["multi"], 2)
        self.assertEqual(player.count, 2)

    def test_weapon_pity_tracks_non_weapon_levelups(self):
        game = SimpleNamespace(
            p=make_player(),
            save=FakeSave(),
            pending=0,
            sel=0,
            choices=[],
            audio=SimpleNamespace(play=lambda name: None),
            burst=lambda *args: None,
            set_state=lambda state: None,
            _weapon_pity_streak=0,
        )
        game.pick_upgrade = SkillsMixin.pick_upgrade.__get__(game)
        game.roll_choices = SkillsMixin.roll_choices.__get__(game)
        for _ in range(3):
            game.choices = [HEAL_CARD]
            game.pick_upgrade()
        self.assertEqual(game._weapon_pity_streak, 3)
        offers = game.roll_choices()
        self.assertTrue(any(
            card.get("kind") == "skill"
            and SKILLS[card["key"]]["kind"] == "weapon"
            for card in offers
        ))

    def test_apply_offer_consumes_hailstorm_ingredients_and_restores_stats(self):
        player = make_player()
        player.level = 8
        for skill_id in ("multi", "rate"):
            for _ in range(3):
                apply_skill_level(player, skill_id)
                player.upg[skill_id] = player.upg.get(skill_id, 0) + 1
        old_count, old_interval = player.count, player.interval
        save = FakeSave()
        game = SimpleNamespace(p=player, save=save)
        offer = {
            "id": "hailstorm",
            "kind": "super",
            "level_from": 0,
            "level_to": 1,
        }
        apply_offer(game, offer)
        self.assertEqual(player.upg["hailstorm"], 1)
        self.assertEqual(player.upg["multi"], 0)
        self.assertEqual(player.upg["rate"], 0)
        self.assertEqual(player.count, 1)
        self.assertAlmostEqual(player.interval, 1.0)
        self.assertEqual(save.discovered, ["hailstorm"])
        with self.assertRaises(ValueError):
            apply_offer(game, offer)

    def test_consumed_hailstorm_ingredients_cannot_be_offered_again(self):
        player = make_player()
        player.upg.update({"hailstorm": 1, "multi": 0, "rate": 0})
        offers = roll_offers(player, rng=random.Random(4), n=3)
        self.assertNotIn("multi", [offer["id"] for offer in offers])
        self.assertNotIn("rate", [offer["id"] for offer in offers])


if __name__ == "__main__":
    unittest.main()

