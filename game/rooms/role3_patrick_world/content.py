"""Compatibility exports for room 3 content tables."""

from .data.enemies import ENEMIES

# Keep the old compact table available to callers while the game migrates to
# the shared enemy definition schema.
ETYPES = {
    enemy_id: {
        "hp": enemy["hp"],
        "speed": enemy["speed"],
        "dmg": enemy["contact_dmg"],
        "xp": enemy["xp"],
        "r": enemy["radius"],
    }
    for enemy_id, enemy in ENEMIES.items()
}
