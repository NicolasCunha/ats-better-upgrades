"""Western Star 5700XE."""

from trucks.common import eaton, fill, ladder

TRUCK = "westernstar.5700xe"

FAMILIES = {
    "dd13": ("Detroit DD13", "dd13_410"),
    "dd15": ("Detroit DD15", "dd15_505"),
    "dd16": ("Detroit DD16", "dd16_600"),
}

ENGINES = fill(("dd13", 430), ("dd13", 480), ("dd15", 530), ("dd15", 580)) + ladder("dd16")

TRANSMISSIONS = eaton("dt12_oa")

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_s_240", "ch_200", "tank_chromed_240gal", 908.5, 1410, 13),
    ("bu_s_300", "ch_200", "tank_chromed_300gal", 1135.6, 1780, 18),
]
