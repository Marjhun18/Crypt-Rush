"""
skill_icons.py  -  14x14 pixel icons for every CRYPT RUSH upgrade/skill (no letters, each icon looks like what it is).

    from skill_icons import build_skill_icons
    icons  = build_skill_icons()                                   # {skill_id: 14x14 Surface}  (call AFTER pygame.init)
    icons2 = {k: pygame.transform.scale(v, (28, 28)) for k, v in icons.items()}   # 2x version for level-up cards

Keys: dmg rate multi pierce speed magnet vigor blades nova regen crit heal.
To add an icon for a new skill: add rows to ICON_ROWS (14 chars per row, palette below) or write a small
function in build_skill_icons(); keep the 14x14 size and a 1 px black outline where it helps.
"""
import math

import pygame

BLACK = (16, 14, 28)
WHITE = (244, 244, 240)
RED = (224, 64, 72)
ORANGE = (250, 150, 60)
YELLOW = (252, 226, 96)
GREEN = (80, 200, 100)
DGREEN = (40, 120, 80)
CYAN = (80, 220, 240)
BLUE = (70, 120, 235)
PURPLE = (150, 90, 210)
DPURPLE = (80, 44, 120)
PINK = (240, 120, 180)
GRAY = (150, 150, 170)
DGRAY = (66, 64, 92)
BROWN = (130, 84, 60)
SKIN = (246, 204, 160)
PAL = {"k": BLACK, "w": WHITE, "r": RED, "o": ORANGE, "y": YELLOW, "g": GREEN, "G": DGREEN,
       "c": CYAN, "b": BLUE, "p": PURPLE, "P": DPURPLE, "n": PINK, "a": GRAY, "A": DGRAY,
       "B": BROWN, "s": SKIN, "e": BLACK}

ICON_ROWS = {
    "dmg": [   # impact starburst
        "......oo......", ".o....oo....o.", "..o...yy...o..", "...o..yy..o...", "....oyyyyo....",
        ".....yyyy.....", "ooyyyywwyyyyoo", "ooyyyywwyyyyoo", ".....yyyy.....", "....oyyyyo....",
        "...o..yy..o...", "..o...yy...o..", ".o....oo....o.", "......oo......",
    ],
    "rate": [  # fast-forward chevrons
        "..............", ".yy...yy......", "..yy...yy.....", "...yy...yy....", "....yy...yy...",
        ".....yy...yy..", "......yy...yy.", "......yy...yy.", ".....yy...yy..", "....yy...yy...",
        "...yy...yy....", "..yy...yy.....", ".yy...yy......", "..............",
    ],
    "speed": [  # winged boot with speed lines
        ".....kkkkk....", ".....kGGGk....", ".....kgggk....", ".....kgggk....", ".....kgggk....",
        ".....kgggk....", ".....kggggkk..", "yy...kggggggk.", ".yy..kgwggggk.", "yy...kggggggk.",
        "....kkkkkkkkk.", "...kBBBBBBBBk.", "...kkkkkkkkkk.", "..............",
    ],
    "magnet": [  # horseshoe magnet
        "...kkkkkkkk...", "..krrrrrrrrk..", ".krrrrrrrrrrk.", ".krrrkkkkrrrk.", ".krrk....krrk.",
        ".krrk....krrk.", ".krrk....krrk.", ".krrk....krrk.", ".krrk....krrk.", ".kwwk....kwwk.",
        ".kwwk....kwwk.", ".kaak....kaak.", ".kkkk....kkkk.", "..............",
    ],
    "vigor": [  # heart
        "..............", "..kkkk..kkkk..", ".krrrrkkrrrrk.", "krrwrrrrrrrrrk", "krwrrrrrrrrrrk",
        "krrrrrrrrrrrrk", "krrrrrrrrrrrrk", ".krrrrrrrrrrk.", "..krrrrrrrrk..", "...krrrrrrk...",
        "....krrrrk....", ".....krrk.....", "......kk......", "..............",
    ],
    "regen": [  # healing cross
        "..............", "....kkkkkk....", "....kggggk....", "....kggggk....", ".kkkkggggkkkk.",
        ".kggggwwggggk.", ".kggggwwggggk.", ".kkkkggggkkkk.", "....kggggk....", "....kggggk....",
        "....kkkkkk....",
    ],
    "heal": [  # potion bottle
        ".....kkkk.....", ".....kBBk.....", ".....kwwk.....", ".....kwwk.....", "....kwwwwk....",
        "...kwrrrrwk...", "..kwrrrrrrwk..", "..kwrrrrrrwk..", "..kwrrnrrrwk..", "..kwrrrrrrwk..",
        "...kwrrrrwk...", "....kkkkkk....",
    ],
}


def _rows_icon(rows):
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    oy = (14 - len(rows)) // 2
    for y, row in enumerate(rows):
        for x, ch in enumerate(row.ljust(14, ".")[:14]):
            if ch != ".":
                s.set_at((x, y + oy), PAL[ch])
    return s


def _dart(s, tx, ty, dx, dy, col, edge):
    nx, ny = -dy, dx
    head = ((tx, ty), (tx - dx * 4 + nx * 2.2, ty - dy * 4 + ny * 2.2), (tx - dx * 2.6, ty - dy * 2.6),
            (tx - dx * 4 - nx * 2.2, ty - dy * 4 - ny * 2.2))
    pygame.draw.polygon(s, col, head)
    pygame.draw.polygon(s, edge, head, 1)


def build_skill_icons():
    """Returns {skill_id: 14x14 surface}."""
    icons = {k: _rows_icon(v) for k, v in ICON_ROWS.items()}
    # MULTI BOLT: three darts fanning out
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    for yy in (3, 7, 11):
        pygame.draw.line(s, BLUE, (0, yy), (8, yy), 1)
        _dart(s, 13, yy, 1, 0, CYAN, BLUE)
        s.set_at((10, yy), WHITE)
    icons["multi"] = s
    # PIERCING: a dart that goes straight through a wall
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.rect(s, BLACK, (4, 1, 6, 12))
    pygame.draw.rect(s, (90, 88, 120), (5, 2, 4, 10))
    pygame.draw.rect(s, (130, 128, 160), (5, 2, 1, 10))
    pygame.draw.line(s, BLUE, (0, 7), (10, 7), 1)
    _dart(s, 13, 7, 1, 0, CYAN, BLUE)
    s.set_at((11, 7), WHITE)
    icons["pierce"] = s
    # ORBIT BLADES: three blades circling a centre
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.circle(s, (80, 78, 110), (7, 7), 5, 1)
    pygame.draw.rect(s, PURPLE, (6, 6, 2, 2))
    for ang in (-90, 30, 150):
        a = math.radians(ang)
        bx, by = 7 + math.cos(a) * 5, 7 + math.sin(a) * 5
        pts = ((bx, by - 2.4), (bx + 1.6, by), (bx, by + 2.4), (bx - 1.6, by))
        pygame.draw.polygon(s, WHITE, pts)
        pygame.draw.polygon(s, BLUE, pts, 1)
    icons["blades"] = s
    # SHOCKWAVE: expanding rings
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.circle(s, PURPLE, (7, 7), 6, 1)
    pygame.draw.circle(s, (196, 160, 255), (7, 7), 4, 1)
    pygame.draw.circle(s, WHITE, (7, 7), 2, 1)
    s.set_at((7, 7), WHITE)
    icons["nova"] = s
    # LUCKY STAR
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pts = [(7 + (6.8 if i % 2 == 0 else 2.9) * math.cos(-math.pi / 2 + i * math.pi / 5),
            7.6 + (6.8 if i % 2 == 0 else 2.9) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    pygame.draw.polygon(s, YELLOW, pts)
    pygame.draw.polygon(s, (200, 140, 20), pts, 1)
    s.set_at((6, 5), WHITE)
    s.set_at((7, 4), WHITE)
    icons["crit"] = s
    # New compact symbols are deliberately distinct by silhouette as well as hue.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    points = ((1, 7), (5, 3), (8, 6), (12, 1), (9, 9), (6, 6), (2, 12))
    pygame.draw.lines(s, (20, 52, 105), False, points, 4)
    pygame.draw.lines(s, CYAN, False, points, 2)
    s.set_at((12, 1), WHITE)
    icons["arc"] = s
    # Frost: a crystalline six-point flake.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    for a in range(0, 360, 60):
        r = math.radians(a)
        x, y = 7 + math.cos(r) * 6, 7 + math.sin(r) * 6
        pygame.draw.line(s, (70, 145, 220), (7, 7), (x, y), 2)
        bx, by = 7 + math.cos(r) * 3.5, 7 + math.sin(r) * 3.5
        for sign in (-1, 1):
            a2 = r + sign * 0.75
            pygame.draw.line(s, (170, 230, 255), (bx, by),
                             (bx - math.cos(a2) * 2, by - math.sin(a2) * 2), 1)
    pygame.draw.circle(s, WHITE, (7, 7), 1)
    icons["frost"] = s
    # Ward: pointed sapphire shield with a bright rune slit.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    shield = ((7, 1), (12, 3), (11, 9), (7, 13), (3, 9), (2, 3))
    pygame.draw.polygon(s, (24, 44, 90), shield)
    pygame.draw.polygon(s, (85, 180, 255), shield, 2)
    pygame.draw.line(s, WHITE, (7, 3), (7, 10), 1)
    icons["ward"] = s
    # Meteor: molten rock with a three-pixel tail.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.line(s, (255, 104, 40), (1, 1), (7, 6), 2)
    pygame.draw.line(s, YELLOW, (3, 0), (8, 4), 1)
    pygame.draw.polygon(s, (80, 38, 30), ((5, 5), (11, 4), (13, 8), (10, 13), (5, 11), (3, 8)))
    pygame.draw.polygon(s, ORANGE, ((6, 6), (10, 5), (11, 8), (9, 11), (6, 10)))
    s.set_at((8, 7), YELLOW)
    icons["meteor"] = s
    # Echo: twin offset bolts with fading afterimage.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    _dart(s, 12, 4, 1, 0, (190, 130, 255), DPURPLE)
    _dart(s, 9, 9, 1, 0, CYAN, BLUE)
    pygame.draw.line(s, (100, 76, 145), (1, 4), (5, 4), 1)
    icons["echo"] = s
    # Soul Siphon: spectral spiral pulling toward a heart-shaped core.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.arc(s, (80, 190, 150), (1, 1, 12, 12), 0.4, 5.4, 1)
    pygame.draw.arc(s, (150, 255, 195), (4, 4, 7, 7), 0.4, 5.4, 1)
    pygame.draw.polygon(s, PINK, ((7, 11), (4, 8), (4, 6), (6, 5), (7, 7), (9, 5), (11, 6), (10, 8)))
    icons["siphon"] = s
    # Scavenger: a gold coin with a keyed notch.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.circle(s, (124, 77, 20), (7, 7), 6)
    pygame.draw.circle(s, YELLOW, (7, 7), 5)
    pygame.draw.circle(s, (220, 145, 30), (7, 7), 3, 1)
    pygame.draw.line(s, WHITE, (7, 4), (7, 10), 1)
    s.set_at((10, 2), BLACK)
    icons["scavenge"] = s
    # Last Stand: cracked red heart braced by a bright gold spine.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.polygon(s, (110, 24, 42), ((1, 4), (3, 1), (6, 2), (7, 4), (9, 1), (12, 3), (12, 7), (7, 13), (2, 8)))
    pygame.draw.line(s, RED, (2, 4), (6, 4), 2)
    pygame.draw.line(s, RED, (8, 4), (11, 4), 2)
    pygame.draw.line(s, YELLOW, (8, 2), (6, 7), 1)
    pygame.draw.line(s, YELLOW, (6, 7), (8, 8), 1)
    icons["laststand"] = s
    # Eye: a glossy orbiting iris. Evolution icons reuse the eye with distinct cores.
    def eye_icon(color):
        eye = pygame.Surface((14, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(eye, (18, 14, 30), (0, 3, 14, 8))
        pygame.draw.ellipse(eye, color, (1, 3, 12, 8))
        pygame.draw.ellipse(eye, WHITE, (3, 4, 8, 6))
        pygame.draw.circle(eye, color, (7, 7), 3)
        pygame.draw.circle(eye, BLACK, (7, 7), 1)
        eye.set_at((5, 5), WHITE)
        return eye
    icons["eye"] = eye_icon((180, 105, 255))
    icons["eye_red"] = eye_icon(RED)
    icons["eye_purple"] = eye_icon((190, 95, 255))
    icons["eye_amber"] = eye_icon((255, 190, 55))
    # ERROR 404: fractured cyan terminal glyph, intentionally not a level pip.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.rect(s, (16, 38, 42), (1, 1, 12, 12))
    pygame.draw.rect(s, CYAN, (2, 2, 10, 10), 1)
    pygame.draw.line(s, (125, 255, 230), (3, 4), (10, 4), 1)
    pygame.draw.line(s, (125, 255, 230), (3, 4), (7, 8), 1)
    pygame.draw.line(s, (125, 255, 230), (7, 8), (7, 10), 1)
    s.set_at((1, 7), WHITE)
    s.set_at((12, 9), WHITE)
    icons["error404"] = s
    # HAILSTORM: a ring volley of eight bolts.
    s = pygame.Surface((14, 14), pygame.SRCALPHA)
    pygame.draw.circle(s, (72, 54, 120), (7, 7), 6, 1)
    for a in range(0, 360, 45):
        r = math.radians(a)
        x, y = round(7 + math.cos(r) * 5), round(7 + math.sin(r) * 5)
        pygame.draw.line(s, (95, 126, 220), (7, 7), (x, y), 1)
        pygame.draw.rect(s, CYAN, (x - 1, y - 1, 3, 3))
        s.set_at((x, y), WHITE)
    pygame.draw.circle(s, YELLOW, (7, 7), 2)
    s.set_at((7, 7), WHITE)
    icons["hailstorm"] = s
    return icons
