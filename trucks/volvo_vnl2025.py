"""Volvo VNL 2025."""

TRUCK = "volvo.vnl2025"

FAMILIES = {
    "d13": dict(
        label="Volvo D13", suffix=" TC", icon="engine_volvo_d13tc", badge="volvo",
        volume=12.8, sound="sound.sui", idle=600, neutral=2100, limit=2100, zero=2400, peak_from=900, power_to=1800,
        low="800, 1550", high="900, 1250", power="1250, 1700", downshift=1, adblue=0.04,
    ),
}

# family, hp, torque (lb-ft), price, level, engine brake, consumption
# The game stops at 500 hp for this generation; all of these are recalibrations of the D13 TC.
ENGINES = [
    ("d13", 440, 1800, 46400, 3, 2.0, 0.90),
    ("d13", 475, 1900, 48000, 9, 2.0, 0.90),
    ("d13", 525, 2050, 51500, 14, 2.1, 0.93),
    ("d13", 550, 2150, 54500, 16, 2.1, 0.95),
    ("d13", 600, 2250, 59500, 18, 2.2, 0.97),
    ("d13", 650, 2400, 66000, 21, 2.2, 1.00),
    ("d13", 700, 2550, 73500, 23, 2.3, 1.03),
    ("d13", 800, 2750, 85000, 25, 2.4, 1.07),
    ("d13", 900, 3050, 99000, 28, 2.5, 1.11),
    ("d13", 1000, 3350, 116000, 31, 2.6, 1.15),
    ("d13", 1100, 3600, 136000, 33, 2.8, 1.19),
    ("d13", 1200, 3900, 161000, 36, 3.0, 1.24),
]

# id, stock gearbox used as base, final drive ratio, shift time (s), price, level
# The game already uses 2.17 and 2.47 on this truck; Volvo also offers 2.05.
TRANSMISSIONS = [
    ("bu_at12_228", "at2612g", 2.28, 0.9, 10900, 1),
    ("bu_at12_217", "at2612g", 2.17, 0.9, 12200, 4),
    ("bu_ato12_247", "ato2612g", 2.47, 0.8, 13500, 8),
    ("bu_at12_205", "at2612g", 2.05, 0.8, 14600, 10),
    ("bu_ato12_228", "ato2612g", 2.28, 0.8, 16500, 17),
    ("bu_ulc12_228", "ato2612g_au", 2.28, 0.7, 20500, 22),
    ("bu_ulc12_308", "ato2612g_au", 3.08, 0.7, 22500, 27),
    ("bu_ulc12_217", "ato2612g_au", 2.17, 0.5, 29500, 32),
    ("bu_ulc12_205", "ato2612g_au", 2.05, 0.4, 38000, 35),
]

# id, stock tank used as base, in-game name key, litres, price, level
TANKS = [
    ("bu_s_200", "s_150_alu_sk", "tank_aluminium_200gal", 757.1, 1250, 2),
    ("bu_s_240", "s_150_alu_sk", "tank_aluminium_240gal", 908.5, 1650, 11),
    ("bu_m_225", "m_175_alu_sk", "tank_aluminium_225gal", 851.7, 1500, 12),
    ("bu_m_260", "m_175_alu_sk", "tank_aluminium_260gal", 984.2, 1800, 20),
    ("bu_l_300", "l_275_alu_sk", "tank_aluminium_300gal", 1135.6, 2100, 24),
]

# stock chassis: (short name, levels of stages 1, 2 and 3)
DAY_CAB, SLEEPER_42, SLEEPER_74 = (5, 17, 26), (15, 22, 29), (24, 28, 32)
CHASSIS = {
    "dc_155_4x2": ("dc155", DAY_CAB), "dc_164_6x4": ("dc164", DAY_CAB), "dc_190_6x2m": ("dc190", DAY_CAB),
    "42_185_4x2": ("42185", SLEEPER_42), "42_194_6x4": ("42194", SLEEPER_42), "42_220_6x2m": ("42220", SLEEPER_42),
    "74_211_4x2": ("74211", SLEEPER_74), "74_220_6x4": ("74220", SLEEPER_74), "74_246_6x2m": ("74246", SLEEPER_74),
}
