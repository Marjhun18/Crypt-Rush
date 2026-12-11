from .shared import *

class Player:
    def __init__(self, meta):
        lv = lambda k: meta.get(k, 0)
        self.x = self.y = 0.0
        self.maxhp = 100 + 12 * lv("vigor")
        self.hp = float(self.maxhp)
        self.speed = 68.0 * (1 + 0.04 * lv("haste"))
        self.dmg_mult = 1 + 0.06 * lv("might")
        self.xp_mult = 1 + 0.10 * lv("greed")
        self.magnet = 34.0
        self.regen = 0.0
        self.crit = 0.08
        self.interval = 0.66
        self.fire_cd = 0.3
        self.count = 1
        self.pierce = 0
        self.bolt_dmg = 12.0
        self.blades = 0
        self.nova_lvl = 0
        self.nova_t = 4.0
        self.iframes = 0.0
        self.xp = 0.0
        self.level = 1
        self.need = need_xp(1)
        self.face = 1
        self.walk = 0.0
        self.moving = False
        self.rerolls = lv("reroll")
        self.revive = lv("revive") > 0
        self.upg = {}


class Bolt:
    __slots__ = ("x", "y", "vx", "vy", "life", "dmg", "pierce", "hit", "crit")

    def __init__(self, x, y, vx, vy, dmg, pierce, crit):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life, self.dmg, self.pierce, self.crit = 0.9, dmg, pierce, crit
        self.hit = set()


class Gem:
    __slots__ = ("x", "y", "val", "kind", "pull")

    def __init__(self, x, y, val, kind="xp"):
        self.x, self.y, self.val, self.kind, self.pull = x, y, val, kind, 0.0

