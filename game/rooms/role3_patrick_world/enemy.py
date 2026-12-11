from ...shared import *
from .content import ETYPES

class Enemy:
    def __init__(self, kind, x, y, hpm=1.0):
        st = ETYPES[kind]
        self.kind, self.x, self.y = kind, x, y
        self.hp = self.maxhp = st["hp"] * hpm
        self.speed = st["speed"] * random.uniform(0.9, 1.1)
        self.dmg, self.xp, self.r = st["dmg"], st["xp"], st["r"]
        self.kx = self.ky = 0.0
        self.flash = 0.0
        self.orb_cd = 0.0
        self.nova = 0
        self.dead = False
        self.face = 1
        self.t = random.uniform(0, 6.28)
        self.atk, self.atk2, self.pat = 2.0, 6.0, 0

