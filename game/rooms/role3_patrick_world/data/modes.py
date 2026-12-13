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
        "duration_target": 1200,
        "spawn_curve": {
            "base": 0.65, "linear_per_second": 0.001,
            "power_seconds": 180, "power": 1.2,
            "power_coefficient": 0.25, "cap": 6.3,
        },
        "hp_scale_seconds": 600,
        "boss_hp_scale": 0.40,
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
                "id": "lich_180", "t": 180, "type": "boss",
                "boss": "boss", "boss_id": "lich", "spawn_radius": 150,
                "banner": "THE LICH AWAKENS", "banner_color": "purple", "banner_duration": 3.2,
            },
            {"id": "wave_285", "t": 285, "type": "line", "kind": "bat", "count": 16,
             "sides": 2, "spawn_radius": 195, "spacing": 9, "banner": "BAT SWARM!", "banner_color": "pink"},
            {"id": "wave_330", "t": 330, "type": "ring", "kind": "skel", "count": 22,
             "radius": 190, "banner": "BONE CIRCLE!", "banner_color": "red"},
            {"id": "warden_360", "t": 360, "type": "boss", "boss": "boss", "boss_id": "bone_warden",
             "spawn_radius": 150, "banner": "THE WARDEN RISES!", "banner_color": "purple"},
            {"id": "twist_420", "t": 420, "type": "twist", "twist": "swarm"},
            {"id": "wave_465", "t": 465, "type": "ring", "kind": "ooze", "count": 9,
             "radius": 190, "extra": {"kind": "skel", "count": 14, "radius": 220},
             "banner": "CRYPT SURGE!", "banner_color": "green"},
            {"id": "wave_510", "t": 510, "type": "line", "kind": "shooter", "count": 8,
             "sides": 1, "spawn_radius": 210, "spacing": 15, "banner": "SPITTER LINE!", "banner_color": "yellow"},
            {"id": "matriarch_540", "t": 540, "type": "boss", "boss": "boss", "boss_id": "crypt_matriarch",
             "spawn_radius": 150, "banner": "THE MATRIARCH STIRS!", "banner_color": "purple"},
            {"id": "wave_600", "t": 600, "type": "ring", "world": 2, "world_offset": 60, "kind": "wraith", "count": 18,
             "radius": 210, "banner": "WRAITHS RISE!", "banner_color": "cyan"},
            {"id": "twist_660", "t": 660, "type": "twist", "twist": "fast_round"},
            {"id": "wave_690", "t": 690, "type": "ring", "world": 2, "world_offset": 150, "kind": "crypt_hound", "count": 12,
             "radius": 195, "extra": {"kind": "ember_adept", "count": 8, "radius": 225},
             "banner": "ASHEN HUNT!", "banner_color": "orange"},
            {"id": "colossus_720", "t": 720, "type": "boss", "boss": "boss", "boss_id": "ash_colossus",
             "spawn_radius": 150, "banner": "THE COLOSSUS AWAKENS!", "banner_color": "purple"},
            {"id": "wave_780", "t": 780, "type": "line", "world": 2, "world_offset": 240, "kind": "wraith", "count": 13,
             "sides": 2, "spawn_radius": 210, "spacing": 12, "banner": "WRAITH SWARM!", "banner_color": "cyan"},
            {"id": "wave_840", "t": 840, "type": "ring", "world": 2, "world_offset": 300, "kind": "cinder_husk", "count": 12,
             "radius": 205, "extra": {"kind": "mire_wisp", "count": 5, "radius": 235},
             "banner": "ASHEN AMBUSH!", "banner_color": "orange"},
            {"id": "twist_870", "t": 870, "type": "twist", "twist": "armored_round"},
            {"id": "matron_900", "t": 900, "type": "boss", "boss": "boss", "boss_id": "mire_matron",
             "spawn_radius": 150, "banner": "THE MIRE MATRON!", "banner_color": "purple"},
            {"id": "wave_960", "t": 960, "type": "ring", "world": 2, "world_offset": 420, "kind": "crypt_hound", "count": 14,
             "radius": 200, "extra": {"kind": "ember_adept", "count": 10, "radius": 230},
             "banner": "DEPTHS UNLEASHED!", "banner_color": "orange"},
            {"id": "ember_surge_930", "t": 930, "type": "ring", "world": 2, "world_offset": 390,
             "kind": "cinder_husk", "count": 24, "radius": 215,
             "extra": {"kind": "ember_adept", "count": 12, "radius": 245},
             "banner": "EMBER SURGE!", "banner_color": "orange"},
            {"id": "depths_hunt_990", "t": 990, "type": "ring", "world": 2, "world_offset": 510,
             "kind": "wraith", "count": 20, "radius": 220,
             "extra": {"kind": "cinder_husk", "count": 16, "radius": 250},
             "banner": "THE DEPTHS HUNT!", "banner_color": "red"},
            {"id": "wave_1020", "t": 1020, "type": "line", "world": 2, "world_offset": 480, "kind": "wraith", "count": 16,
             "sides": 2, "spawn_radius": 215, "spacing": 12, "banner": "WRAITH SWARM!", "banner_color": "cyan"},
            {"id": "twist_1050", "t": 1050, "type": "twist", "twist": "swarm"},
            {"id": "wave_1080", "t": 1080, "type": "ring", "world": 2, "world_offset": 540, "kind": "cinder_husk", "count": 22,
             "radius": 205, "extra": {"kind": "ember_adept", "count": 14, "radius": 235},
             "banner": "FINAL DESCENT!", "banner_color": "orange"},
            {"id": "wave_1110", "t": 1110, "type": "ring", "world": 2, "world_offset": 570, "kind": "crypt_hound", "count": 16,
             "radius": 215, "banner": "THE HUNT CLOSES IN!", "banner_color": "red"},
            {"id": "rift_stalker_1140", "t": 1140, "type": "boss", "boss": "boss", "boss_id": "rift_stalker",
             "spawn_radius": 150, "banner": "RIFT STALKER!", "banner_color": "purple", "banner_duration": 3.2},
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
        "boss_hp_per_round": 0.15,
    },
}

# Keep scripted processing chronological for catch-up frames and regression checks.
MODES["standard"]["events"].sort(key=lambda event: event["t"])


def infinity_boss_hp_multiplier(round_number):
    """Boss HP rises 15% of base per Infinity round, including repeat visits."""
    return 1.0 + MODES["infinity"]["boss_hp_per_round"] * max(0, int(round_number))


def standard_spawn_rate(elapsed_seconds):
    """Rising 20-minute pressure curve; waves add readable local spikes."""
    t = max(0.0, float(elapsed_seconds))
    curve = MODES["standard"]["spawn_curve"]
    rate = (curve["base"] + curve["linear_per_second"] * t +
            curve["power_coefficient"] * (t / curve["power_seconds"]) ** curve["power"])
    if t >= 420.0:
        progress = min(1.0, (t - 420.0) / 780.0)
        rate *= 1.35 + 0.60 * progress
    return min(curve["cap"], rate)


def standard_enemy_hp_multiplier(elapsed_seconds):
    return 1.0 + max(0.0, float(elapsed_seconds)) / MODES["standard"]["hp_scale_seconds"]


def standard_event_due_time(event, world_started_at):
    return max(event["t"], float(world_started_at) + event.get("world_offset", 0))
