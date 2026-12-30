"""International LT."""

TRUCK = "intnational.lt"

# Características de cada família de motor, iguais às do jogo base.
FAMILIES = {
    "x15e": dict(
        label="Cummins X15 Efficiency", icon="engine_cummins_x15_efficiency", badge="cummins",
        volume=14.9, sound="sound.sui", idle=600, neutral=1200, limit=1800, zero=2100, peak_from=1000, power_to=1700,
        low="800, 1500", high="1000, 1400", power="1350, 1800", downshift=1, adblue=0.05,
    ),
    "x15": dict(
        label="Cummins X15 Performance", icon="engine_cummins_x15_performance", badge="cummins",
        volume=14.9, sound="sound.sui", idle=600, neutral=1600, limit=2000, zero=2300, peak_from=1150, power_to=1800,
        low="850, 1550", high="1100, 1500", power="1500, 2000", downshift=1, adblue=0.05,
    ),
    "a26": dict(
        label="International A26", icon="engine_international_a26", badge="international",
        volume=12.4, sound="sound_a26.sui", idle=600, neutral=1600, limit=1800, zero=2100, peak_from=1000, power_to=1700,
        low="700, 1500", high="1000, 1400", power="1350, 1800", downshift=0, adblue=0.05,
    ),
    "s13": dict(
        label="S13 Integrated Powertrain", icon="engine_scania_s13", badge="s13",
        volume=12.7, sound="sound_s13.sui", idle=600, neutral=1600, limit=1800, zero=2200, peak_from=900, power_to=1700,
        low="830, 1550", high="900, 1260", power="1350, 1800", downshift=0, adblue=0.05,
    ),
}

# família, hp, torque (lb-ft), preço, nível, freio motor, consumo
# O X15 605 existe de fábrica (o jogo já o oferece no LoneStar); os demais são recalibrações.
ENGINES = [
    ("x15e", 425, 1750, 41500, 3, 2.0, 0.90),
    ("a26", 500, 1800, 47800, 9, 2.0, 1.00),
    ("a26", 525, 1850, 50500, 11, 2.1, 1.00),
    ("a26", 575, 2000, 57000, 15, 2.2, 1.04),
    ("s13", 565, 2050, 58500, 17, 2.1, 0.96),
    ("s13", 615, 2200, 66000, 21, 2.2, 1.00),
    ("x15", 605, 2050, 52030, 16, 2.0, 0.93),
    ("x15", 650, 2200, 58500, 18, 2.1, 0.96),
    ("x15", 700, 2350, 66000, 20, 2.2, 1.00),
    ("x15", 750, 2500, 74500, 22, 2.3, 1.04),
    ("x15", 800, 2650, 84000, 24, 2.4, 1.08),
    ("x15", 900, 2950, 98000, 27, 2.5, 1.12),
    ("x15", 1000, 3250, 115000, 30, 2.6, 1.16),
    ("x15", 1100, 3550, 135000, 33, 2.8, 1.20),
    ("x15", 1200, 3850, 160000, 36, 3.0, 1.25),
]

# id, câmbio de fábrica usado como base, diferencial, troca (s), preço, nível
# Os diferenciais são relações reais: 2.64 a 3.91 estão citados pela SCS nos arquivos do
# jogo, 2.28 é oferecido pela Cummins-Meritor e 2.15 é recomendado pela Navistar.
TRANSMISSIONS = [
    ("bu_fam10_264", "fam15810b", 2.64, 0.9, 10200, 1),
    ("bu_ee11_264", "ee17f111b", 2.64, 0.9, 11300, 4),
    ("bu_t14_228", "t14", 2.28, 0.9, 12500, 5),
    ("bu_eeo12_285", "eeo18f112c", 2.85, 0.8, 14200, 10),
    ("bu_vxp18_285", "18_speed", 2.85, 0.8, 15500, 14),
    ("bu_vxp18r285", "18_speed_r", 2.85, 0.8, 18900, 17),
    ("bu_eeo12_264", "eeo18f112c", 2.64, 0.7, 16800, 22),
    ("bu_vxp18_264", "18_speed", 2.64, 0.7, 18500, 23),
    ("bu_vxp18r264", "18_speed_r", 2.64, 0.7, 22500, 25),
    ("bu_vxp18r391", "18_speed_r", 3.91, 0.7, 22500, 26),
    ("bu_vxp18r228", "18_speed_r", 2.28, 0.5, 29500, 31),
    ("bu_vxp18r215", "18_speed_r", 2.15, 0.4, 38000, 35),
]

# id, tanque de fábrica usado como base, nome no jogo, litros, preço, nível
TANKS = [
    ("bu_al_160s", "al_140", "tank_aluminium_160gal", 605.7, 860, 2),
    ("bu_ch_160s", "ch_140", "tank_chromed_160gal", 605.7, 1040, 4),
    ("bu_al_240s", "al_200", "tank_aluminium_240gal", 908.5, 1650, 13),
    ("bu_ch_240s", "ch_200", "tank_chromed_240gal", 908.5, 1800, 15),
    ("bu_al_300", "al_280", "tank_aluminium_300gal", 1135.6, 1950, 18),
    ("bu_ch_300", "ch_280", "tank_chromed_300gal", 1135.6, 2150, 20),
]

# chassi de fábrica: (nome curto, níveis dos estágios 1, 2 e 3)
SHORT, MEDIUM, LONG = (8, 16, 26), (14, 21, 29), (24, 28, 32)
CHASSIS = {
    "4x2s": ("4x2s", SHORT), "6x2s": ("6x2s", SHORT), "6x4s": ("6x4s", SHORT), "6x4s2": ("6x4s2", SHORT),
    "6x2m": ("6x2m", MEDIUM), "6x4m": ("6x4m", MEDIUM),
    "6x2l": ("6x2l", LONG), "6x4l": ("6x4l", LONG),
}
