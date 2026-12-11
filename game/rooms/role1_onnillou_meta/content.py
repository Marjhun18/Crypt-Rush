from ...shared import *

META = [
    ("vigor", "VIGOR", "+12 MAX HP PER LEVEL", 10, lambda l: 40 + 30 * l),
    ("might", "MIGHT", "+6% DAMAGE PER LEVEL", 10, lambda l: 50 + 40 * l),
    ("haste", "HASTE", "+4% MOVE SPEED PER LEVEL", 5, lambda l: 40 + 40 * l),
    ("greed", "GREED", "+10% XP GAINED PER LEVEL", 8, lambda l: 60 + 40 * l),
    ("reroll", "LUCK", "+1 LEVEL-UP REROLL PER RUN", 3, lambda l: 100 + 100 * l),
    ("revive", "SECOND LIFE", "REVIVE ONCE PER RUN WITH A BLAST", 1, lambda l: 250),
]

