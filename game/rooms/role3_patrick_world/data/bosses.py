"""Boss phase and attack definitions."""

BOSSES = {
    "lich": {
        "id": "lich",
        "name": "THE LICH",
        "enemy_kind": "boss",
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
}
