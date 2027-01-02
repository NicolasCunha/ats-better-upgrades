"""Freightliner Cascadia 2024."""

from trucks.common import fill, ladder

TRUCK = "freightliner.cascadia2024"

FAMILIES = {
    "dd13": ("Detroit DD13", "dd13_525"),
    "dd15": ("Detroit DD15", "dd15_505"),
}

ENGINES = fill(("dd13", 440), ("dd13", 480), ("dd15", 530), ("dd15", 580)) + ladder("dd15")

# id, stock gearbox used as base, final drive ratio, shift time (s), price, level
TRANSMISSIONS = [
    ("bu_he_216", "dt12_he", 2.16, 0.9, 11900, 1),
    ("bu_ohe_285", "dt12_ohe", 2.85, 0.9, 12500, 2),
    ("bu_ohe_264", "dt12_ohe", 2.64, 0.9, 13200, 4),
    ("bu_t18_308", "18_speed", 3.08, 0.9, 12300, 5),
    ("bu_ohe_247", "dt12_ohe", 2.47, 0.8, 14900, 10),
    ("bu_t18_285", "18_speed", 2.85, 0.8, 15500, 17),
    ("bu_ohe_228", "dt12_ohe", 2.28, 0.7, 20500, 22),
    ("bu_t18_264", "18_speed", 2.64, 0.7, 18500, 23),
    ("bu_t18_247", "18_speed", 2.47, 0.6, 22500, 25),
    ("bu_t18_391", "18_speed", 3.91, 0.7, 21500, 26),
    ("bu_t18_228", "18_speed", 2.28, 0.5, 28500, 31),
    ("bu_t18_215", "18_speed", 2.15, 0.4, 37000, 35),
    ("bu_ohe_205", "dt12_ohe", 2.05, 0.4, 38000, 35),
]

# The game sells no separate tank for this truck: it is part of the chassis.
TANKS = []
