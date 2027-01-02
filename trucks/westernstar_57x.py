"""Western Star 57X."""

from trucks.common import fill, ladder

TRUCK = "westernstar.57x"

FAMILIES = {
    "dd13": ("Detroit DD13", "dd13_410"),
    "dd15": ("Detroit DD15", "dd15_505"),
    "dd16": ("Detroit DD16", "dd16_600"),
}

ENGINES = fill(("dd13", 430), ("dd13", 480), ("dd15", 530), ("dd15", 580)) + ladder("dd16")

# id, câmbio de fábrica usado como base, diferencial, troca (s), preço, nível
TRANSMISSIONS = [
    ("bu_dhl_241", "dt12_dhl", 2.41, 0.9, 10200, 1),
    ("bu_dh_216", "dt12_dh", 2.16, 0.9, 10600, 2),
    ("bu_dhe_228", "dt12_dhe", 2.28, 0.9, 11900, 4),
    ("bu_ohl_285", "dt12_ohl", 2.85, 0.9, 11500, 5),
    ("bu_ohe_264", "dt12_ohe", 2.64, 0.8, 14900, 10),
    ("bu_oh_264", "dt12_oh", 2.64, 0.8, 15900, 14),
    ("bu_ohe_247", "dt12_ohe", 2.47, 0.8, 17500, 17),
    ("bu_ohl_247", "dt12_ohl", 2.47, 0.7, 18500, 21),
    ("bu_ohe_241", "dt12_ohe", 2.41, 0.7, 19500, 23),
    ("bu_ohe_228", "dt12_ohe", 2.28, 0.6, 23500, 25),
    ("bu_ohe_342", "dt12_ohe", 3.42, 0.7, 21500, 26),
    ("bu_ohe_216", "dt12_ohe", 2.16, 0.5, 29500, 31),
    ("bu_ohe_205", "dt12_ohe", 2.05, 0.4, 38000, 35),
]

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_s_200", "shr_alu_160", "tank_aluminium_200gal", 757.1, 1310, 13),
    ("bu_s_240", "shr_alu_160", "tank_aluminium_240gal", 908.5, 1590, 18),
    ("bu_l_300", "lng_alu_240", "tank_aluminium_300gal", 1135.6, 1900, 18),
]
