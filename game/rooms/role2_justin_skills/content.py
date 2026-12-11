from ...shared import *

def _set(attr, fn):
    def apply(p):
        setattr(p, attr, fn(getattr(p, attr)))
    return apply

def _vigor(p):
    p.maxhp += 25
    p.hp = min(p.maxhp, p.hp + 25)

UPGRADES = [
    dict(key="dmg", name="POWER BOLT", desc="BOLT DAMAGE +25%", max=8, col=ORANGE, fn=_set("dmg_mult", lambda v: v * 1.25)),
    dict(key="rate", name="RAPID FIRE", desc="FIRE RATE +20%", max=8, col=YELLOW, fn=_set("interval", lambda v: v * 0.83)),
    dict(key="multi", name="MULTI BOLT", desc="FIRE +1 EXTRA BOLT EVERY SHOT", max=4, col=CYAN, fn=_set("count", lambda v: v + 1)),
    dict(key="pierce", name="PIERCING", desc="BOLTS PASS THROUGH +1 ENEMY", max=4, col=BLUE, fn=_set("pierce", lambda v: v + 1)),
    dict(key="speed", name="SWIFT BOOTS", desc="MOVE SPEED +10%", max=5, col=GREEN, fn=_set("speed", lambda v: v * 1.10)),
    dict(key="magnet", name="MAGNETISM", desc="GEM PICKUP RANGE +45%", max=5, col=PINK, fn=_set("magnet", lambda v: v * 1.45)),
    dict(key="vigor", name="VITALITY", desc="+25 MAX HP AND HEAL 25", max=6, col=RED, fn=_vigor),
    dict(key="blades", name="ORBIT BLADES", desc="SPINNING BLADES SHRED NEARBY FOES", max=5, col=WHITE, fn=_set("blades", lambda v: v + 1)),
    dict(key="nova", name="SHOCKWAVE", desc="PERIODIC BLAST THAT KNOCKS FOES BACK", max=5, col=PURPLE, fn=_set("nova_lvl", lambda v: v + 1)),
    dict(key="regen", name="REGEN", desc="RECOVER +0.7 HP EVERY SECOND", max=4, col=DGREEN, fn=_set("regen", lambda v: v + 0.7)),
    dict(key="crit", name="LUCKY STAR", desc="+10% CRITICAL CHANCE (2X DMG)", max=5, col=YELLOW, fn=_set("crit", lambda v: v + 0.10)),
]

UP_BY_KEY = {u["key"]: u for u in UPGRADES}

HEAL_CARD = dict(key="heal", name="SECOND WIND", desc="RESTORE 40% OF YOUR HEALTH", max=99, col=RED, fn=None)

