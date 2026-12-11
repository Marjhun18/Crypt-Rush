from ...shared import *
from .data.enemies import ENEMIES
from .data.bosses import BOSSES

class Enemy:
    def __init__(self, kind, x, y, hpm=1.0, boss_id=None):
        st = ENEMIES[kind]
        self.kind, self.x, self.y = kind, x, y
        self.hp = self.maxhp = st["hp"] * hpm
        self.speed = st["speed"] * random.uniform(0.9, 1.1)
        self.dmg, self.xp, self.r = st["contact_dmg"], st["xp"], st["radius"]
        self.ai, self.ai_params = st["ai"], st["ai_params"]
        self.boss_id = boss_id or st.get("boss_id")
        self.sprite_key = BOSSES.get(self.boss_id, {}).get("sprite", kind)
        self.name = BOSSES.get(self.boss_id, {}).get("name", st["name"])
        self.tags = frozenset(st["tags"])
        self.kx = self.ky = 0.0
        self.flash = 0.0
        self.orb_cd = 0.0
        self.nova = 0
        self.dead = False
        self.face = 1
        self.t = random.uniform(0, 6.28)
        self.atk, self.atk2, self.pat = 2.0, 6.0, 0
        self.phase = -1
        self.fire_timer = st["ai_params"].get("initial_fire_delay", 0.0)
        self.telegraph_timer = 0.0
        self.telegraph_angle = 0.0
        self.telegraph_range = 0.0
        self.telegraph_shape = "line"
        self.pending_attack = None
        self.attack_warn_timer = 0.0
        self.charge_timer = 0.0
        self.charge_active = 0.0
        self.charge_angle = 0.0
        self.charge_speed = 0.0

