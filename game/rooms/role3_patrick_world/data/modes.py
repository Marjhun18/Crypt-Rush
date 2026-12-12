"""Mode definitions, scripted events, and temporary round twists."""

TWISTS = {
    "fast_round": {
        "id": "fast_round",
        "name": "FAST ROUND",
        "banner": "THEY MOVE FASTER!",
        "banner_color": "yellow",
        "duration": 40,
        "enemy_speed_mul": 1.3,
    },
    "swarm": {
        "id": "swarm",
        "name": "SWARM",
        "banner": "SWARM ROUND!",
        "banner_color": "red",
        "duration": 40,
        "spawn_rate_mul": 2.0,
        "enemy_hp_mul": 0.5,
    },
    "armored_round": {
        "id": "armored_round",
        "name": "ARMORED ROUND",
        "banner": "ENEMIES FORTIFIED!",
        "banner_color": "purple",
        "duration": 40,
        "enemy_hp_mul": 1.6,
    },
}

MODES = {
    "standard": {
        "id": "standard",
        "name": "STANDARD",
        "unlock": "default",
        "ends_on_boss": "rift_stalker",
        "boss_sequence": ["lich", "bone_warden", "crypt_matriarch",
                          "ash_colossus", "mire_matron", "rift_stalker"],
        "worlds": [
            {"id": 1, "name": "THE CRYPT", "bosses": ["lich", "bone_warden", "crypt_matriarch"],
             "enemies": ["bat", "skel", "ooze", "bone_splinter", "shooter"]},
            {"id": 2, "name": "ASHEN DEPTHS", "starts_at_boss_index": 3,
             "bosses": ["ash_colossus", "mire_matron", "rift_stalker"],
             "enemies": ["wraith", "crypt_hound", "ember_adept", "mire_wisp", "cinder_husk"]},
        ],
        "next_boss_delay": 7.0,
        "enemy_phases": [
            {
                "hp_mul": 1.2,
                "speed_mul": 1.05,
                "spawn_weight_mul": {"bat": 0.2, "skel": 1.3, "ooze": 1.4, "shooter": 1.5},
            },
            {
                "hp_mul": 1.45,
                "speed_mul": 1.12,
                "spawn_weight_mul": {"bat": 1.4, "skel": 0.5, "ooze": 1.2, "shooter": 1.8},
            },
            {
                "hp_mul": 1.75,
                "speed_mul": 1.1,
                "spawn_weight_mul": {"wraith": 1.4, "crypt_hound": 1.0, "ember_adept": 0.8},
            },
            {
                "hp_mul": 2.0,
                "speed_mul": 1.16,
                "spawn_weight_mul": {"wraith": 1.1, "crypt_hound": 1.3, "ember_adept": 1.0},
            },
            {
                "hp_mul": 2.25,
                "speed_mul": 1.22,
                "spawn_weight_mul": {"wraith": 1.0, "crypt_hound": 1.1, "ember_adept": 1.3},
            },
        ],
        "events": [
            {
                "id": "bat_swarm_40", "t": 40, "type": "line",
                "kind": "bat", "count": 18, "sides": 1,
                "spawn_radius": 195, "spacing": 9, "offset_center": 8.5,
                "banner": "BAT SWARM!", "banner_color": "pink",
            },
            {
                "id": "skeleton_ring_95", "t": 95, "type": "ring",
                "kind": "skel", "count": 26, "radius": 178,
                "banner": "THEY SURROUND YOU!", "banner_color": "red",
            },
            {
                "id": "fast_round_120", "t": 120, "type": "twist",
                "twist": "fast_round",
            },
            {
                "id": "bat_swarm_150", "t": 150, "type": "line",
                "kind": "bat", "count": 14, "sides": 2,
                "spawn_radius": 195, "spacing": 9, "offset_center": 8.5,
                "banner": "BAT SWARM!", "banner_color": "pink",
            },
            {
                "id": "ooze_ring_190", "t": 190, "type": "ring",
                "kind": "ooze", "count": 12, "radius": 178,
                "extra": {"kind": "skel", "count": 14, "radius": 205, "phase": 0.5},
                "banner": "THEY SURROUND YOU!", "banner_color": "red",
            },
            {
                "id": "armored_round_210", "t": 210, "type": "twist",
                "twist": "armored_round",
            },
            {
                "id": "lich_240", "t": 240, "type": "boss",
                "boss": "boss", "boss_id": "lich", "spawn_radius": 150,
                "banner": "THE LICH AWAKENS", "banner_color": "purple", "banner_duration": 3.2,
            },
        ],
    },
    "infinity": {
        "id": "infinity",
        "name": "INFINITY",
        "description": "ENDLESS ROUNDS. HOW LONG CAN YOU LAST?",
        "unlock": "mode_win:standard",
        "round_seconds": 60,
        "boss_every": 5,
        "twist_every": 3,
        "twists": ["fast_round", "swarm", "armored_round"],
        "spawn_rate_cap": 3.5,
        "speed_mul_cap": 1.4,
        "hp_mul_cap": 6.0,
        "boss_hp_mul_cap": 3.0,
    },
}
