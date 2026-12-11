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
        "replaces": [],
        "hooks": ["on_fire:hailstorm_ring"],
        "desc": ["EVERY 4TH VOLLEY", "FIRES A FULL RING"],
        "unlock": "default",
    },
}
