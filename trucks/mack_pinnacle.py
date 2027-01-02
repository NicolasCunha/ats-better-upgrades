"""Mack Pinnacle."""

from trucks.common import eaton, fill, ladder

TRUCK = "mack.pinnacle"

FAMILIES = {
    "mp8": ("Mack MP8", "mp8_505", "C"),
}

ENGINES = fill(("mp8", 430), ("mp8", 475), ("mp8", 535), ("mp8", 580)) + ladder("mp8")

TRANSMISSIONS = eaton("ato2612f_r")

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_al_234s", "al_72_50", "tank_aluminium_234gal", 885.8, 1310, 13),
    ("bu_cr_234s", "cr_72_50", "tank_chromed_234gal", 885.8, 1410, 13),
    ("bu_al_300", "al_142_142", "tank_aluminium_300gal", 1135.6, 1900, 18),
    ("bu_cr_300", "cr_142_142", "tank_chromed_300gal", 1135.6, 2100, 18),
]
