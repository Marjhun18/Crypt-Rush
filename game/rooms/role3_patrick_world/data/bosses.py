"""Boss phase and attack definitions."""

BOSSES = {
    "lich": {
        "id": "lich",
        "name": "THE LICH",
        "enemy_kind": "boss",
        "sprite": "boss",
        "phases": [
            {
                "hp_below": 1.0,
                "speed_mul": 1.0,
                "attack_every": 2.5,
                "patterns": ["ring14", "aimed5", "double_ring"],
                "summon": {"kind": "skel", "count": 6, "every": 7.5},
            },
            {
                "hp_below": 0.5,
                "speed_mul": 1.5,
                "attack_every": 1.7,
                "patterns": ["ring14", "aimed5", "double_ring", "charge"],
                "summon": {"kind": "skel", "count": 6, "every": 5.0},
            },
        ],
    },
    "bone_warden": {
        "id": "bone_warden",
        "name": "BONE WARDEN",
        "enemy_kind": "boss",
        "sprite": "boss_bone_warden",
        "hp_mul": 1.1,
        "phases": [
            {
                "hp_below": 1.0,
                "speed_mul": 0.8,
                "attack_every": 2.8,
                "patterns": ["double_ring", "aimed5"],
                "summon": {"kind": "skel", "count": 8, "every": 8.0},
            },
            {
                "hp_below": 0.5,
                "speed_mul": 1.25,
                "attack_every": 1.9,
                "patterns": ["aimed5", "charge", "double_ring"],
                "summon": {"kind": "skel", "count": 8, "every": 6.0},
            },
        ],
    },
    "crypt_matriarch": {
        "id": "crypt_matriarch",
        "name": "CRYPT MATRIARCH",
        "enemy_kind": "boss",
        "sprite": "boss_crypt_matriarch",
        "hp_mul": 1.2,
        "phases": [
            {
                "hp_below": 1.0,
                "speed_mul": 0.9,
                "attack_every": 2.6,
                "patterns": ["ring14", "aimed5"],
                "summon": {"kind": "ooze", "count": 3, "every": 7.0},
            },
            {
                "hp_below": 0.5,
                "speed_mul": 1.3,
                "attack_every": 1.8,
                "patterns": ["double_ring", "charge", "aimed5"],
                "summon": {"kind": "shooter", "count": 2, "every": 6.0},
            },
        ],
    },
}
