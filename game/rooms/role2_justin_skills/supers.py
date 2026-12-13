from ...shared import *


SUPERS = {
    "hailstorm": {
        "id": "hailstorm",
        "name": "HAILSTORM",
        "requires": {
            "multi": 3,
            "rate": 3,
        },
        "min_player_level": 8,
        "replaces": ["multi", "rate"],
        "hooks": ["on_fire:hailstorm_ring"],
        "desc": ["CONSUMES MULTI + RATE", "16 BOLTS EVERY 4TH SHOT"],
        "unlock": "default",
    },
}
