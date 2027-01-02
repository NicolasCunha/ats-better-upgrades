"""Kenworth W900."""

from trucks.common import eaton, fill, ladder

TRUCK = "kenworth.w900"

FAMILIES = {
    "mx13": ("Paccar MX-13", "mx13_510"),
    "isx": ("Cummins ISX15", "isx15_600"),
    "c15": ("Caterpillar C15", "c15_625"),
}

ENGINES = fill(("mx13", 480), ("mx13", 530), ("isx", 575), ("isx", 625)) + ladder("c15")

TRANSMISSIONS = eaton()

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_sh_al_260", "alu_sh180", "tank_aluminium_260gal", 984.2, 1550, 13),
    ("bu_sh_ch_260", "chr_sh180", "tank_chromed_260gal", 984.2, 1730, 18),
]
