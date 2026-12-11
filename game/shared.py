#!/usr/bin/env python3
"""
CRYPT RUSH  -  a 16-bit style survivor roguelite.

Python + pygame-ce only. There are NO image or sound files: every sprite, tile,
font glyph, sound effect and music track is generated in code at start-up.

    pip install pygame-ce
    python crypt_rush.py

CONTROLS
    WASD / Arrows ... move (your wizard fires automatically at the nearest foe)
    Enter / Space ... confirm            1 2 3 / A D ... pick a level-up card
    R ............... reroll level-up cards (buy REROLLS in the upgrade shop)
    P / Esc ......... pause              M ... mute        F11 ... fullscreen

GOAL
    Survive. Collect gems, level up, build a monstrous combo of upgrades.
    At 4:00 the Lich awakens. Kill it to win. Gold earned each run buys
    permanent upgrades, so every run makes the next one stronger.
"""
import array
import json
import math
import os
import random
import sys
import textwrap

import pygame

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------
W, H, SCALE = 320, 180, 4          # internal 16-bit-ish resolution
FPS = 60
BOSS_TIME = 240.0                  # seconds until the Lich awakens
MAX_ENEMIES = 150
if os.environ.get("ANDROID_APP_PATH") or os.environ.get("ANDROID_ARGUMENT"):
    # pygame 2.1.0 in python-for-android does not expose pygame.system.
    # Use python-for-android's app-private writable directory instead.
    _save_dir = (os.environ.get("ANDROID_PRIVATE") or
                 os.environ.get("HOME") or os.getcwd())
    os.makedirs(_save_dir, exist_ok=True)
    SAVE_PATH = os.path.join(_save_dir, "crypt_rush_save.json")
else:
    # Keep the desktop save beside the project's launchers (not inside game/).
    SAVE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "crypt_rush_save.json")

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
SHADOW_TXT = (20, 16, 34)

PAL = {"k": BLACK, "w": WHITE, "r": RED, "o": ORANGE, "y": YELLOW, "g": GREEN, "G": DGREEN,
       "c": CYAN, "b": BLUE, "p": PURPLE, "P": DPURPLE, "n": PINK, "a": GRAY, "A": DGRAY,
       "B": BROWN, "s": SKIN, "e": BLACK}


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def need_xp(level):
    return int(5 + 4.2 * level + 0.07 * level * level)


def midi_freq(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def fmt_time(t):
    t = int(t)
    return "%02d:%02d" % (t // 60, t % 60)


# ----------------------------------------------------------------------------
# Tiny 3x5 pixel font (so text looks like the rest of the art)
# ----------------------------------------------------------------------------
_RAW_FONT = {
    "A": ".#./#.#/###/#.#/#.#", "B": "##./#.#/##./#.#/##.", "C": ".##/#../#../#../.##",
    "D": "##./#.#/#.#/#.#/##.", "E": "###/#../##./#../###", "F": "###/#../##./#../#..",
    "G": ".##/#../#.#/#.#/.##", "H": "#.#/#.#/###/#.#/#.#", "I": "###/.#./.#./.#./###",
    "J": "..#/..#/..#/#.#/.#.", "K": "#.#/#.#/##./#.#/#.#", "L": "#../#../#../#../###",
    "M": "#.#/###/#.#/#.#/#.#", "N": "##./#.#/#.#/#.#/#.#", "O": ".#./#.#/#.#/#.#/.#.",
    "P": "##./#.#/##./#../#..", "Q": ".#./#.#/#.#/##./.##", "R": "##./#.#/##./#.#/#.#",
    "S": ".##/#../.#./..#/##.", "T": "###/.#./.#./.#./.#.", "U": "#.#/#.#/#.#/#.#/###",
    "V": "#.#/#.#/#.#/#.#/.#.", "W": "#.#/#.#/###/###/#.#", "X": "#.#/#.#/.#./#.#/#.#",
    "Y": "#.#/#.#/.#./.#./.#.", "Z": "###/..#/.#./#../###",
    "0": "###/#.#/#.#/#.#/###", "1": ".#./##./.#./.#./###", "2": "##./..#/.#./#../###",
    "3": "##./..#/.#./..#/##.", "4": "#.#/#.#/###/..#/..#", "5": "###/#../##./..#/##.",
    "6": ".##/#../###/#.#/###", "7": "###/..#/.#./.#./.#.", "8": "###/#.#/###/#.#/###",
    "9": "###/#.#/###/..#/##.",
    ".": ".../.../.../.../.#.", ":": ".../.#./.../.#./...", "!": ".#./.#./.#./.../.#.",
    "?": "##./..#/.#./.../.#.", "+": ".../.#./###/.#./...", "-": ".../.../###/.../...",
    "/": "..#/..#/.#./#../#..", "%": "#.#/..#/.#./#../#.#", "X_": ".../#.#/.#./#.#/...",
    "'": ".#./.#./.../.../...", ",": ".../.../.../.#./#..", "<": "..#/.#./#../.#./..#",
    ">": "#../.#./..#/.#./#..", "(": ".#./#../#../#../.#.", ")": ".#./..#/..#/..#/.#.",
    "=": ".../###/.../###/...", "*": ".../#.#/.#./#.#/...", " ": ".../.../.../.../...",
    "#": "#.#/###/#.#/###/#.#",
}
_FONT = {k: v.split("/") for k, v in _RAW_FONT.items()}
_text_cache = {}


def text_surf(s, color, scale, shadow):
    key = (s, color, scale, shadow)
    surf = _text_cache.get(key)
    if surf is None:
        if len(_text_cache) > 900:
            _text_cache.clear()
        extra = scale if shadow else 0
        surf = pygame.Surface((max(1, len(s) * 4 * scale + extra), 5 * scale + extra), pygame.SRCALPHA)
        layers = ((1, SHADOW_TXT), (0, color)) if shadow else ((0, color),)
        for off, col in layers:
            for i, ch in enumerate(s.upper()):
                g = _FONT.get(ch)
                if not g:
                    continue
                for ry, row in enumerate(g):
                    for rx, c in enumerate(row):
                        if c == "#":
                            surf.fill(col, ((i * 4 + rx) * scale + off * scale, ry * scale + off * scale, scale, scale))
        _text_cache[key] = surf
    return surf


def draw_text(dst, s, x, y, color=WHITE, scale=1, align="l", shadow=True):
    s = str(s)
    surf = text_surf(s, color, scale, shadow)
    w = len(s) * 4 * scale - scale
    if align == "c":
        x -= w // 2
    elif align == "r":
        x -= w
    dst.blit(surf, (int(x), int(y)))


def draw_bar(dst, x, y, w, h, frac, color, back=DGRAY):
    pygame.draw.rect(dst, BLACK, (x - 1, y - 1, w + 2, h + 2))
    pygame.draw.rect(dst, back, (x, y, w, h))
    fw = int(w * clamp(frac, 0.0, 1.0))
    if fw > 0:
        pygame.draw.rect(dst, color, (x, y, fw, h))
        pygame.draw.rect(dst, WHITE, (x, y, fw, 1))


# ----------------------------------------------------------------------------
# Save data (atomic writes, tolerant loading)
# ----------------------------------------------------------------------------
DEFAULT_SAVE = {"gold": 0, "best_time": 0.0, "best_kills": 0, "wins": 0, "runs": 0,
                "fastest_win": 0.0, "meta": {}}


def load_save():
    data = json.loads(json.dumps(DEFAULT_SAVE))
    try:
        with open(SAVE_PATH) as f:
            raw = json.load(f)
        for k, default in DEFAULT_SAVE.items():
            if k in raw and isinstance(raw[k], type(default)):
                data[k] = raw[k]
            elif k in raw and isinstance(default, (int, float)) and isinstance(raw[k], (int, float)):
                data[k] = raw[k]
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return data


def write_save(data):
    try:
        tmp = SAVE_PATH + ".tmp"
        with open(tmp, "w") as f:
            json.dump(data, f)
        os.replace(tmp, SAVE_PATH)
    except OSError:
        pass


# ----------------------------------------------------------------------------
# Sprite art (drawn as text rows -> surfaces). '.' = transparent.
# ----------------------------------------------------------------------------
PLAYER_A = [
    "...kkkkk...", "..kpppppk..", ".kpppppppk.", ".kpyyyyypk.", "kkkkkkkkkkk",
    "..ksssssk..", "..ksesesk..", "..ksssssk..", "...kwwwk...", "..kpppppk..",
    ".kpppppppk.", ".kpPpppPpk.", ".kpppppppk.", "..kk...kk..",
]
PLAYER_B = PLAYER_A[:-1] + ["...kk.kk..."]
BAT_A = ["k.........k", "kk..k.k..kk", "kpk.kPk.kpk", "kppkPyPkppk", ".kppkPkppk.", "..kk.k.kk.."]
BAT_B = ["....k.k....", "...kkPkk...", ".kkpPyPpkk.", "kppkPPPkppk", "kpk.kkk.kpk", "k...k.k...k"]
_SK = ["...kkkkk...", "..kwwwwwk..", "..kwrwrwk..", "..kwwwwwk..", "...kwkwk...", "....kkk....",
       "..kwwwwwk..", ".kkwkwkwkk.", "..kwwwwwk..", "..kwkwkwk..", "...kwwwk..."]
SKEL_A = _SK + ["...kw.wk...", "..kkk.kkk.."]
SKEL_B = _SK + ["..kw...wk..", "..kk...kk.."]
OOZE = ["....kkkkk....", "..kkgggggkk..", ".kgggggggggk.", ".kggwkgkwggk.", "kgggggggggggk",
        "kgGgggggggGgk", "kgggkkkkkgggk", "kGggggwwwggGk", ".kGGGGGGGGGk.", "..kkkkkkkkk.."]
BOSS = [
    "..k..kkkkkk..k..", "..kk.kPPPPk.kk..", "...kkPPPPPPkk...", "...kPPPPPPPPk...",
    "..kPPwwwwwwPPk..", "..kPwwrwwrwwPk..", "..kPwwwwwwwwPk..", "...kPwkwkwkwPk..",
    "....kkkkkkkk....", "...kPPPPPPPPk...", "..kPPPnPPnPPPk..", ".kPPPPPPPPPPPPk.",
    ".kPPpPPPPPPpPPk.", ".kPPPPPPPPPPPPk.", ".kPPPPPPPPPPPPk.", "..kPPPPPPPPPPk..",
    "..kkPPPPPPPPkk..", "...kkkkkkkkkk...",
]
TOMB = ["..kkkk..", ".kaaaak.", "kaaaaaak", "kaakkaak", "kaaaaaak", "kaakkaak", "kaaaaaak", "kAAAAAAk", "kkkkkkkk"]

# Upgrade skill icons (8x8 each) - use 'w' (white) for tinting
UPGRADE_ICONS = {
    "dmg": [       # POWER BOLT - lightning bolt
        "........", "....w...", "...www..", "..w.w.w.", ".w...w..", "w.....w.", "........", "........",
    ],
    "rate": [      # RAPID FIRE - three dots (fast)
        "........", "........", "..w.w.w.", "........", "..w.w.w.", "........", "........", "........",
    ],
    "multi": [     # MULTI BOLT - split arrows
        "........", "....w...", "...w.w..", "..w...w.", ".w.....w", "........", "........", "........",
    ],
    "pierce": [    # PIERCING - arrow through line
        "........", "....w...", "...www..", "....w...", "....w...", "...www..", "........", "........",
    ],
    "speed": [     # SWIFT BOOTS - wing/boot
        "........", "........", ".ww..ww.", "w.w..w.w", ".wwww.w.", "..ww.ww.", "........", "........",
    ],
    "magnet": [    # MAGNETISM - horseshoe magnet
        "........", ".ww..ww.", "w......w", "w......w", "w......w", ".wwwwwwww", "........", "........",
    ],
    "vigor": [     # VITALITY - heart
        "........", ".ww.ww..", "wwwwwwww", "wwwwwwww", ".wwwwww.", "..wwww..", "...ww...", "........",
    ],
    "blades": [    # ORBIT BLADES - spinning blades
        "........", "...w....", "..www...", ".wwwww..", "..www...", "...w....", "........", "........",
    ],
    "nova": [      # SHOCKWAVE - ring blast
        "........", "..wwww..", ".w....w.", ".w....w.", ".w....w.", "..wwww..", "........", "........",
    ],
    "regen": [     # REGEN - cross/plus
        "........", "....w...", "....w...", "..wwwww.", "....w...", "....w...", "........", "........",
    ],
    "crit": [      # LUCKY STAR - star
        "........", "....w...", "...www..", "..wwwww.", "...www..", "....w...", "........", "........",
    ],
}


def make_sprite(rows, scale=1):
    w = max(len(r) for r in rows)
    s = pygame.Surface((w, len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                s.set_at((x, y), PAL[ch])
    return pygame.transform.scale(s, (w * scale, len(rows) * scale)) if scale > 1 else s


def silhouette(s):
    return pygame.mask.from_surface(s).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
