"""Volvo VNL 2018."""

from trucks.common import eaton, fill, ladder

TRUCK = "volvo.vnl2018"

FAMILIES = {
    "d13": ("Volvo D13", "d13_455tc", " TC"),
    "x15": ("Cummins X15 Performance", "x15_565"),
}

ENGINES = fill(("d13", 475), ("d13", 500), ("d13", 550), ("x15", 605)) + ladder("d13") + ladder("x15")

TRANSMISSIONS = eaton("ato2612g")

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_s_225", "alu_175_shr", "tank_aluminium_225gal", 851.7, 1500, 13),
    ("bu_m_300", "alu_275_mid", "tank_aluminium_300gal", 1135.6, 2000, 18),
    ("bu_l_300", "alu_275_lng", "tank_aluminium_300gal", 1135.6, 2000, 18),
]
