"""International 9900i."""

from trucks.common import eaton, fill, ladder

TRUCK = "intnational.9900i"

FAMILIES = {
    "isx": ("Cummins ISX15", "isx15_600"),
}

ENGINES = fill(("isx", 475), ("isx", 525), ("isx", 575), ("isx", 625)) + ladder("isx")

TRANSMISSIONS = eaton()

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_sh_al_300", "sh_al_240", "tank_aluminium_300gal", 1135.6, 1590, 13),
    ("bu_sh_ch_300", "sh_ch_240", "tank_chromed_300gal", 1135.6, 1780, 18),
]
