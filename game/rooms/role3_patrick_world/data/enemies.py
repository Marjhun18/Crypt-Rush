"""Enemy definitions consumed by the room 3 entity and spawn systems."""

ENEMIES = {
    "bat": {
        "id": "bat", "name": "BAT", "sprite": "bat",
        "hp": 6, "speed": 70, "contact_dmg": 8, "xp": 1, "radius": 5,
        "ai": "weave",
        "ai_params": {"weave_amplitude": 28, "weave_frequency": 5},
        "tags": ["flying"],
        "spawn": {
            "from_time": 0,
            "weight": {"curve": "floor_decay", "start": 1.0, "duration": 150, "floor": 0.25},
            "max_alive": None,
        },
    },
    "skel": {
        "id": "skel", "name": "SKELETON", "sprite": "skel",
        "hp": 20, "speed": 44, "contact_dmg": 12, "xp": 2, "radius": 6,
        "ai": "chase",
        "ai_params": {"weave_amplitude": 9, "weave_frequency": 2.2},
        "tags": ["undead"],
        "spawn": {
            "from_time": 0,
            "weight": {"curve": "linear_ramp", "maximum": 0.7, "duration": 40},
            "max_alive": None,
        },
    },
    "ooze": {
        "id": "ooze", "name": "OOZE", "sprite": "ooze",
        "hp": 55, "speed": 29, "contact_dmg": 18, "xp": 5, "radius": 7,
        "ai": "chase",
        "ai_params": {"weave_amplitude": 9, "weave_frequency": 2.2},
        "tags": ["slime"],
        "spawn": {
            "from_time": 70,
            "weight": {"curve": "linear_ramp", "maximum": 0.5, "duration": 200},
            "max_alive": None,
        },
    },
    "shooter": {
        "id": "shooter", "name": "SPITTER", "sprite": "shooter",
        "hp": 14, "speed": 34, "contact_dmg": 8, "xp": 3, "radius": 6,
        "ai": "keep_distance",
        "ai_params": {
            "range": 90, "fire_every": 2.2, "initial_fire_delay": 1.0,
            "telegraph": 0.55, "bullet_speed": 70, "bullet_dmg": 8, "bullet_life": 5.0,
        },
        "tags": ["ranged"],
        "spawn": {
            "from_time": 60,
            "weight": {"curve": "constant", "value": 0.3},
            "max_alive": 12,
        },
        "first_seen_banner": "SPITTERS APPROACH!",
    },
    "boss": {
        "id": "boss", "name": "THE LICH", "sprite": "boss",
        "hp": 15000, "speed": 28, "contact_dmg": 22, "xp": 80, "radius": 14,
        "ai": "boss", "boss_id": "lich",
        "ai_params": {},
        "tags": ["boss", "undead"],
        "spawn": {"from_time": 240, "weight": 0, "max_alive": 1},
    },
}
