from .shared import *
from .skill_icons import build_skill_icons

# Upgrade icons are defined in shared.py UPGRADE_ICONS (legacy 8x8 tinted)
# New 14x14 hand-drawn icons from ICON_ROWS + build_skill_icons()

SHOOTER_A = [
    "...kkk...", "..krrrk..", ".krrcrrk.", "krrrcrrrk",
    "krrrcrrrk", ".krrrrrk.", "..k...k..", ".kk...kk.",
]
SHOOTER_B = SHOOTER_A[:-1] + [".k.k.k.k."]

BONE_WARDEN = [
    "......kkkk......", "....kkAAAAkk....", "...kAAwwwwAAk...",
    "..kAwwPwwPwwAk..", "..kAwwwwwwwwAk..", "...kAAwwwwAAk...",
    ".kkAAkAAAAkAAkk.", "kAAkAAkAAkAAkAAk", "kAAkAAkAAkAAkAAk",
    ".kAAAAAAAAAAAAk.", "..kAwwwwwwwwAk..", "..kAwwwwwwwwAk..",
    "...kAAwwwwAAk...", "..kkAAk..kAAkk..", "..kAAk....kAAk..",
    ".kkk........kkk.", "..kk........kk..", "..kk........kk..",
]

CRYPT_MATRIARCH = [
    "......kkkk......", "...kkknnnnkkk...", "..knnnnnnnnnnk..",
    ".kknnnwwwwnnnkk.", ".knnwwywwywwnnk.", ".knnwwwwwwwwnnk.",
    "..knnwwwwwwnnk..", ".kkkPkkkkkkPkkk.", "kppkkppppppkkppk",
    "kpppknnnnnnkpppk", "kppknnnnnnnkpppk", ".kkknnnnnnkkk...",
    "..kknnnnnnkk....", "...kkPPPPPPkk...", "..kkPPk....kPPkk",
    ".kkPPk.....kPPkk", "..kkk.......kkk.", "..kk......kk....",
]

WRAITH = [
    "...kkk...", "..kccck..", ".kccwcck.", "kccwwccck",
    ".kccwcck.", "..kccck..", "..k...k..", ".k.....k.",
]

CRYPT_HOUND = [
    "....kkkk...", "...kBBBk...", "..kBssBBBk.", ".kBBkssBkkk",
    "kBBkBBBBBkk", "kBBkBBBBBBk", ".kkBBkBBk..", "...k.k.k...",
]

BONE_SPLITTER = [
    "....kkkk....", "..kkBBBBkk..", ".kBBwBBwBBk.",
    "kBBBBBBBBBBk", "kBBkBBBBkBBk", ".kBBkwwkBBk.",
    "..kkBBBBkk..", ".kBk....kBk.", "kkk......kkk",
]

BONE_FRAGMENT = [
    "...kkk...", "..kBBBk..", ".kBwBBBk.",
    "kBBBBBBBk", "kkBwwBkk.", "..kkBkk..", ".k.k.k.k.",
]

EMBER_ADEPT = [
    "...kkkk...", "..krrrkk..", ".krryrrrk.", ".krrryrrk.",
    "..krrrkk..", "..kkBkk...", ".kk.B.kk..", "...k...k..",
]

CINDER_HUSK = [
    "....kkkk....", "..kkBBBBkk..", ".kBBByyBBBk.",
    "kBBBByyyBBBk", "kBBkByyBkBBk", ".kBBByyyBBk.",
    "..kkBBBBkk..", ".kBk....kBk.", "kkk......kkk",
]

MIRE_WISP = [
    "....kkkk....", "..kkGGGGkk..", ".kGGGggGGGk.",
    "kGGGgwwgGGGk", "kGGGggggGGGk", ".kGGGGGGGGk.",
    "..kkGGGGkk..", ".kGk....kGk.", "kkk......kkk",
]

ASH_COLOSSUS = [
    "......kkkk......", "....kkBBBBkk....", "...kBBBBBBBBk...",
    "..kBBByyyBBBk...", ".kBBBByyyBBBBk..", ".kBBBBBBBBBBBk..",
    "..kBBkBBBBkBBk..", ".kkBBkBBBBkBBkk.", "kBBBBBBBBBBBBBBk",
    "kBBkBBBBBBBBkBBk", ".kkkBBBBBBBBkkk.", "...kBBBBBBBBk...",
    "..kkBBkk..kkBBkk", ".kkBBk.....kBBkk", "..kkk.......kkk.",
    "..kk........kk..",
]

MIRE_MATRON = [
    "......kkkk......", "....kkGGGGkk....", "...kGGGGGGGGk...",
    "..kGGGwwwwGGGk..", ".kGGwwywwywwGGk.", ".kGGGwwwwwwGGGk.",
    "..kGGGGwwGGGGk..", ".kkkPkkkkkkPkkk.", "kppkkGGGGGGkkppk",
    "kpppGGGGGGGGpppk", "kppkGGGGGGGGkppk", ".kkkGGGGGGGGkkk.",
    "..kkGGGGGGGGkk..", "...kkPPPPPPkk...", "..kkPPk....kPPkk",
    "..kkk......kkk..",
]

RIFT_STALKER = [
    ".......kkkk.......", ".....kkcccckk.....", "....kccbbcccck....",
    "...kccbbwwbbcck...", "..kccbbwwwwbbcck..", ".kccbbwwwwwwbbcck.",
    "..kccbbwwwwbbcck..", "...kccbbbbbbcck...", "....kkPkkkkPkk....",
    "...kppk....kppk...", "..kppk......kppk..", ".kkpk.........kpkk",
    "..kk..........kk..", ".kk............kk.", "..k............k..",
    "..kk..........kk..",
]


class Art:
    """All pre-rendered graphics."""

    def __init__(self):
        self.frames, self.flash = {}, {}
        sets = {
            "player": [make_sprite(PLAYER_A), make_sprite(PLAYER_B)],
            "bat": [make_sprite(BAT_A), make_sprite(BAT_B)],
            "skel": [make_sprite(SKEL_A), make_sprite(SKEL_B)],
            "shooter": [make_sprite(SHOOTER_A), make_sprite(SHOOTER_B)],
            "boss": [make_sprite(BOSS, 2)] * 2,
            "boss_bone_warden": [make_sprite(BONE_WARDEN, 2)] * 2,
            "boss_crypt_matriarch": [make_sprite(CRYPT_MATRIARCH, 2)] * 2,
            "boss_ash_colossus": [make_sprite(ASH_COLOSSUS, 2)] * 2,
            "boss_mire_matron": [make_sprite(MIRE_MATRON, 2)] * 2,
            "boss_rift_stalker": [make_sprite(RIFT_STALKER, 2)] * 2,
            "wraith": [make_sprite(WRAITH), make_sprite(WRAITH)],
            "crypt_hound": [make_sprite(CRYPT_HOUND), make_sprite(CRYPT_HOUND)],
            "bone_splinter": [make_sprite(BONE_SPLITTER), make_sprite(BONE_SPLITTER)],
            "bone_fragment": [make_sprite(BONE_FRAGMENT), make_sprite(BONE_FRAGMENT)],
            "mire_wisp": [make_sprite(MIRE_WISP), make_sprite(MIRE_WISP)],
            "cinder_husk": [make_sprite(CINDER_HUSK), make_sprite(CINDER_HUSK)],
            "ember_adept": [make_sprite(EMBER_ADEPT), make_sprite(EMBER_ADEPT)],
        }
        ooze = make_sprite(OOZE)
        sets["ooze"] = [ooze, pygame.transform.scale(ooze, (15, 8))]
        for k, imgs in sets.items():
            self.frames[k] = [(i, pygame.transform.flip(i, True, False)) for i in imgs]
            fl = [silhouette(i) for i in imgs]
            self.flash[k] = [(i, pygame.transform.flip(i, True, False)) for i in fl]
        self.icon = pygame.transform.scale(self.frames["player"][0][0], (22, 28))
        # New skill icons: 14x14 (HUD) and 28x28 (level-up cards)
        self.icons = build_skill_icons()
        self.icons2 = {k: pygame.transform.scale(v, (28, 28)) for k, v in self.icons.items()}
        # Legacy upgrade icons (10x10 tinted) - kept for compat
        self.upgrade_icons = {}
        for key, rows in UPGRADE_ICONS.items():
            base = make_sprite(rows)
            self.upgrade_icons[key] = pygame.transform.scale(base, (10, 10))
        self.tomb = make_sprite(TOMB)
        self.shadows = {}
        for r in (4, 5, 6, 7, 10, 16):
            s = pygame.Surface((r * 2 + 2, r // 2 + 3), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (0, 0, 0, 90), s.get_rect())
            self.shadows[r] = s
        self.tiles = self._make_tiles()
        self.variant = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 3, 3, 4, 4, 5, 2]
        self.vignette = self._make_vignette()
        self.dim = pygame.Surface((W, H), pygame.SRCALPHA)
        self.dim.fill((8, 6, 20, 165))
        self.white = pygame.Surface((W, H))
        self.white.fill(WHITE)
        self.fast_round_tint = pygame.Surface((W, H), pygame.SRCALPHA)
        self.fast_round_tint.fill((110, 86, 24, 24))

    def resize(self, width, height):
        """Rebuild full-screen overlays for the current logical viewport."""
        global W, H
        W, H = width, height
        self.vignette = self._make_vignette()
        self.dim = pygame.Surface((W, H), pygame.SRCALPHA)
        self.dim.fill((8, 6, 20, 165))
        self.white = pygame.Surface((W, H))
        self.white.fill(WHITE)
        self.fast_round_tint = pygame.Surface((W, H), pygame.SRCALPHA)
        self.fast_round_tint.fill((110, 86, 24, 24))
        # Rebuild skill icons (they're small, scale with canvas)
        self.icons = build_skill_icons()
        self.icons2 = {k: pygame.transform.scale(v, (28, 28)) for k, v in self.icons.items()}
        # Legacy upgrade icons
        self.upgrade_icons = {}
        for key, rows in UPGRADE_ICONS.items():
            base = make_sprite(rows)
            self.upgrade_icons[key] = pygame.transform.scale(base, (10, 10))
    @staticmethod
    def _make_tiles():
        rng = random.Random(5)
        tiles = []
        for v in range(6):
            t = pygame.Surface((16, 16))
            t.fill((38, 34, 62) if v % 2 == 0 else (34, 30, 56))
            pygame.draw.line(t, (28, 25, 47), (0, 15), (15, 15))
            pygame.draw.line(t, (28, 25, 47), (15, 0), (15, 15))
            for _ in range(7):
                t.set_at((rng.randrange(15), rng.randrange(15)), (48, 44, 76) if rng.random() < .5 else (30, 27, 50))
            if v == 3:
                for a, b in (((3, 4), (7, 8)), ((7, 8), (6, 12)), ((7, 8), (12, 9))):
                    pygame.draw.line(t, (22, 19, 38), a, b)
            elif v == 4:
                for _ in range(9):
                    t.set_at((rng.randrange(2, 13), rng.randrange(2, 13)), (44, 84, 84))
            elif v == 5:
                for p in ((4, 5), (5, 5), (6, 6), (5, 7), (4, 7), (9, 10), (10, 10), (11, 11)):
                    t.set_at(p, (200, 198, 210))
            tiles.append(t)
        return tiles

    @staticmethod
    def _make_vignette():
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(20, 0, -1):
            k = i / 20.0
            a = int(175 * k ** 2.3)
            rx, ry = int(k * W * 0.82), int(k * H * 1.0)
            pygame.draw.ellipse(s, (8, 6, 20, a), (W // 2 - rx, H // 2 - ry, rx * 2, ry * 2))
        return s
