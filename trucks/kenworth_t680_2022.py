"""Kenworth T680 2022."""

from trucks.common import fill, ladder

TRUCK = "kenworth.t680_2022"

FAMILIES = {
    "mx13": ("Paccar MX-13", "mx13_510"),
    "x15": ("Cummins X15 Productivity", "x15_605"),
}

ENGINES = fill(("mx13", 470), ("mx13", 530), ("mx13", 565), ("mx13", 600)) + ladder("mx13") + ladder("x15")

# id, câmbio de fábrica usado como base, diferencial, troca (s), preço, nível
TRANSMISSIONS = [
    ("bu_t10_247", "10_speed", 2.47, 0.9, 9800, 1),
    ("bu_t13_285", "13_speed", 2.85, 0.9, 10800, 2),
    ("bu_tx12_247", "tx12", 2.47, 0.9, 12300, 4),
    ("bu_t18_308", "18_speed", 3.08, 0.9, 12300, 5),
    ("bu_t13_264", "13_speed", 2.64, 0.8, 13500, 10),
    ("bu_t18_285", "18_speed", 2.85, 0.8, 15500, 17),
    ("bu_tx12_228", "tx12", 2.28, 0.7, 20500, 22),
    ("bu_t18_264", "18_speed", 2.64, 0.7, 18500, 23),
    ("bu_t18_247", "18_speed", 2.47, 0.6, 22500, 25),
    ("bu_t18_391", "18_speed", 3.91, 0.7, 21500, 26),
    ("bu_t18_228", "18_speed", 2.28, 0.5, 28500, 31),
    ("bu_t18_215", "18_speed", 2.15, 0.4, 37000, 35),
    ("bu_tx12_205", "tx12", 2.05, 0.4, 38000, 35),
]

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_s_200", "s_165_alu_sk", "tank_aluminium_200gal", 757.1, 1250, 2),
    ("bu_s_240", "s_165_alu_sk", "tank_aluminium_240gal", 908.5, 1650, 13),
    ("bu_m_260", "m_230_alu_sk", "tank_aluminium_260gal", 984.2, 1800, 13),
    ("bu_l_300", "l_260_alu_sk", "tank_aluminium_300gal", 1135.6, 2100, 18),
]
