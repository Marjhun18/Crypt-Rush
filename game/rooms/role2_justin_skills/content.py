from ...shared import *
from .supers import SUPERS


def _levels(max_level, effects):
    """Build one data-driven effect entry for each skill level."""
    return [
        [dict(effect) for effect in effects]
        for _ in range(max_level)
    ]


SKILLS = {
    "dmg": {
        "id": "dmg",
        "name": "POWER BOLT",
        "kind": "weapon",
        "tags": ["projectile"],
        "max_level": 8,
        "desc": ["BOLT DAMAGE +25%"],
        "levels": _levels(8, [
            {"stat": "dmg_mult", "op": "mul", "value": 1.25},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": ORANGE,
    },
    "rate": {
        "id": "rate",
        "name": "RAPID FIRE",
        "kind": "weapon",
        "tags": ["projectile", "fire_rate"],
        "max_level": 8,
        "desc": ["FIRE RATE +20%"],
        "levels": _levels(8, [
            {"stat": "interval", "op": "mul", "value": 0.83},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": YELLOW,
    },
    "multi": {
        "id": "multi",
        "name": "MULTI BOLT",
        "kind": "weapon",
        "tags": ["projectile"],
        "max_level": 4,
        "desc": ["LV 1: +2 EXTRA BOLTS", "NEXT: +1 EACH LEVEL"],
        "levels": [
            [{"stat": "count", "op": "add", "value": 2}],
            *[[{"stat": "count", "op": "add", "value": 1}] for _ in range(3)],
        ],
        "hooks": [],
        "unlock": "default",
        "col": CYAN,
    },
    "pierce": {
        "id": "pierce",
        "name": "PIERCING",
        "kind": "weapon",
        "tags": ["projectile"],
        "max_level": 4,
        "desc": ["BOLTS PASS THROUGH", "+1 ENEMY"],
        "levels": _levels(4, [
            {"stat": "pierce", "op": "add", "value": 1},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": BLUE,
    },
    "speed": {
        "id": "speed",
        "name": "SWIFT BOOTS",
        "kind": "passive",
        "tags": ["movement"],
        "max_level": 5,
        "desc": ["MOVE SPEED +10%"],
        "levels": _levels(5, [
            {"stat": "speed", "op": "mul", "value": 1.10},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": GREEN,
    },
    "magnet": {
        "id": "magnet",
        "name": "MAGNETISM",
        "kind": "passive",
        "tags": ["pickup"],
        "max_level": 5,
        "desc": ["GEM PICKUP RANGE +12%"],
        "levels": _levels(5, [
            {"stat": "magnet", "op": "mul", "value": 1.12},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": PINK,
    },
    "vigor": {
        "id": "vigor",
        "name": "VITALITY",
        "kind": "passive",
        "tags": ["health", "survival"],
        "max_level": 6,
        "desc": ["+25 MAX HP AND HEAL 25"],
        "levels": _levels(6, [
            {"stat": "maxhp", "op": "add", "value": 25},
            {"stat": "hp", "op": "add", "value": 25, "cap": "maxhp"},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": RED,
    },
    "blades": {
        "id": "blades",
        "name": "ORBIT BLADES",
        "kind": "weapon",
        "tags": ["orbit", "contact"],
        "max_level": 5,
        "desc": ["SPINNING BLADES SHRED", "NEARBY FOES"],
        "levels": _levels(5, [
            {"stat": "blades", "op": "add", "value": 1},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": WHITE,
    },
    "nova": {
        "id": "nova",
        "name": "SHOCKWAVE",
        "kind": "weapon",
        "tags": ["area", "knockback"],
        "max_level": 5,
        "desc": ["PERIODIC BLAST THAT", "KNOCKS FOES BACK"],
        "levels": _levels(5, [
            {"stat": "nova_lvl", "op": "add", "value": 1},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": PURPLE,
    },
    "regen": {
        "id": "regen",
        "name": "REGEN",
        "kind": "passive",
        "tags": ["health", "survival"],
        "max_level": 4,
        "desc": ["RECOVER +0.7 HP", "EVERY SECOND"],
        "levels": _levels(4, [
            {"stat": "regen", "op": "add", "value": 0.7},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": DGREEN,
    },
    "crit": {
        "id": "crit",
        "name": "LUCKY STAR",
        "kind": "passive",
        "tags": ["critical"],
        "max_level": 5,
        "desc": ["+10% CRITICAL CHANCE", "(2X DMG)"],
        "levels": _levels(5, [
            {"stat": "crit", "op": "add", "value": 0.10},
        ]),
        "hooks": [],
        "unlock": "default",
        "col": YELLOW,
    },
    # Room 4-assisted content expansion. These use lightweight gameplay hooks
    # in expansion.py; their tables stay serializable and data-driven.
    "arc": {
        "id": "arc", "name": "ARC SPARK", "kind": "weapon",
        "tags": ["lightning", "chain"], "max_level": 5,
        "desc": ["LIGHTNING JUMPS TO FOES", "+1 CHAIN PER LEVEL"],
        "levels": _levels(5, []), "hooks": ["on_update:arc_spark"],
        "unlock": "default", "col": CYAN,
    },
    "frost": {
        "id": "frost", "name": "FROST NOVA", "kind": "weapon",
        "tags": ["area", "slow"], "max_level": 5,
        "desc": ["CHILLING PULSE SLOWS FOES", "LARGER, STRONGER PULSES"],
        "levels": _levels(5, []), "hooks": ["on_update:frost_nova"],
        "unlock": "default", "col": (112, 208, 255),
    },
    "ward": {
        "id": "ward", "name": "RUNE WARD", "kind": "passive",
        "tags": ["defense", "shield"], "max_level": 5,
        "desc": ["BLOCK A HIT, THEN RECHARGE", "RECHARGES FASTER"],
        "levels": _levels(5, []), "hooks": ["on_player_hurt:rune_ward"],
        "unlock": "default", "col": (100, 180, 255),
    },
    "meteor": {
        "id": "meteor", "name": "METEOR MARK", "kind": "weapon",
        "tags": ["area", "explosive"], "max_level": 5,
        "desc": ["MARK FOES FOR A METEOR", "BIGGER BLASTS, MORE DAMAGE"],
        "levels": _levels(5, []), "hooks": ["on_update:meteor_mark"],
        "unlock": "default", "col": ORANGE,
    },
    "echo": {
        "id": "echo", "name": "ECHO SHOT", "kind": "weapon",
        "tags": ["projectile", "repeat"], "max_level": 5,
        "desc": ["BOLTS MAY FIRE AGAIN", "CHANCE IMPROVES EACH LEVEL"],
        "levels": _levels(5, []), "hooks": ["on_fire:echo_shot"],
        "unlock": "default", "col": PURPLE,
    },
    "siphon": {
        "id": "siphon", "name": "SOUL SIPHON", "kind": "passive",
        "tags": ["health", "kill"], "max_level": 5,
        "desc": ["KILLS RESTORE HEALTH", "HEAL MORE EACH LEVEL"],
        "levels": _levels(5, []), "hooks": ["on_kill:soul_siphon"],
        "unlock": "default", "col": PINK,
    },
    "scavenge": {
        "id": "scavenge", "name": "SCAVENGER", "kind": "passive",
        "tags": ["pickup", "experience"], "max_level": 5,
        "desc": ["GAIN MORE XP FROM GEMS", "+6% XP PER LEVEL"],
        "levels": _levels(5, [{"stat": "xp_mult", "op": "mul", "value": 1.06}]),
        "hooks": [], "unlock": "default", "col": GREEN,
    },
    "laststand": {
        "id": "laststand", "name": "LAST STAND", "kind": "passive",
        "tags": ["health", "survival"], "max_level": 5,
        "desc": ["LOW HP TRIGGERS A SURGE", "STRONGER SURGE EACH LEVEL"],
        "levels": _levels(5, []), "hooks": ["on_player_hurt:last_stand"],
        "unlock": "default", "col": RED,
    },
    "eye": {
        "id": "eye", "name": "WATCHER EYES", "kind": "weapon",
        "tags": ["orbit", "projectile", "evolution"], "max_level": 9,
        "desc": ["ADD AN EYE UP TO EIGHT", "LEVEL 9: CHOOSE AN EVOLUTION"],
        "levels": _levels(9, []), "hooks": ["on_update:watcher_eyes"],
        "unlock": "default", "col": (190, 120, 255),
    },
    "error404": {
        "id": "error404", "name": "ERROR 404", "kind": "weapon",
        "tags": ["glitch", "screen_clear", "cooldown"], "max_level": 1,
        "desc": ["GLITCH OUT NEARBY FOES", "LONG COOLDOWN"],
        "levels": [[]], "hooks": ["on_update:error404"],
        "unlock": "default", "col": (80, 240, 220),
    },
}

def apply_skill_level(player, skill_id):
    """Apply the next level's data-defined effects to a player."""
    skill = SKILLS[skill_id]
    level_index = player.upg.get(skill_id, 0)

    if level_index >= skill["max_level"]:
        raise ValueError("Skill is already at maximum level: " + skill_id)

    for effect in skill["levels"][level_index]:
        stat = effect["stat"]
        op = effect["op"]
        value = effect["value"]
        current = getattr(player, stat)

        if op == "add":
            result = current + value
        elif op == "mul":
            result = current * value
        elif op == "set":
            result = value
        else:
            raise ValueError("Unsupported skill operation: " + op)

        if "cap" in effect:
            result = min(result, getattr(player, effect["cap"]))

        setattr(player, stat, result)


def is_super_ready(player, super_id):
    """Return whether a super is available for a player to select."""
    super_skill = SUPERS[super_id]
    if player.upg.get(super_id, 0) > 0:
        return False
    if player.level < super_skill["min_player_level"]:
        return False
    return all(
        player.upg.get(skill_id, 0) >= required_level
        for skill_id, required_level in super_skill["requires"].items()
    )


def ready_supers(player):
    """Return every super currently available to the player."""
    return [
        super_id
        for super_id in SUPERS
        if is_super_ready(player, super_id)
    ]


def almost_ready(player):
    """Return supers missing exactly one requirement."""
    result = []
    for super_id, super_skill in SUPERS.items():
        if player.upg.get(super_id, 0) > 0:
            continue

        missing = []
        for skill_id, required_level in super_skill["requires"].items():
            level = player.upg.get(skill_id, 0)
            if level < required_level:
                missing.append((skill_id, required_level - level))

        player_gap = super_skill["min_player_level"] - player.level
        if player_gap > 0:
            missing.append(("player_level", player_gap))

        if len(missing) == 1:
            result.append((super_id, missing))
    return result


def describe(skill_or_super_id, level):
    """Describe the next level for a skill or the current super."""
    if skill_or_super_id in SUPERS:
        return list(SUPERS[skill_or_super_id]["desc"])

    skill = SKILLS[skill_or_super_id]
    if level >= skill["max_level"]:
        return list(skill["desc"])
    return list(skill["desc"])


def _make_legacy_apply(skill_id):
    """Temporary adapter for the existing SkillsMixin interface."""
    def apply(player):
        apply_skill_level(player, skill_id)
    return apply


# Compatibility interface used by the existing level-up UI.
UPGRADES = [
    {
        "key": skill_id,
        "name": skill["name"],
        "desc": " ".join(skill["desc"]),
        "max": skill["max_level"],
        "col": skill["col"],
        "fn": _make_legacy_apply(skill_id),
    }
    for skill_id, skill in SKILLS.items()
]

class _LegacyUpgradeLookup(dict):
    def __missing__(self, key):
        if key in SUPER_CARDS:
            return SUPER_CARDS[key]
        raise KeyError(key)


UP_BY_KEY = _LegacyUpgradeLookup(
    {upgrade["key"]: upgrade for upgrade in UPGRADES}
)

HEAL_CARD = {
    "key": "heal",
    "name": "SECOND WIND",
    "desc": "RESTORE 40% OF YOUR HEALTH",
    "max": 99,
    "col": RED,
    "fn": None,
}

SUPER_CARDS = {
    super_id: {
        "key": super_id,
        "name": super_skill["name"],
        "desc": " ".join(super_skill["desc"]),
        "max": 1,
        "col": YELLOW,
        "fn": None,
        "kind": "super",
        "level_from": 0,
        "level_to": 1,
    }
    for super_id, super_skill in SUPERS.items()
}
