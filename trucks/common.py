"""Escadas de upgrades compartilhadas pelos caminhões.

Família de motor: (nome, motor de fábrica usado como base[, sufixo]). Som, giros e emblema vêm da base.
"""

# nível: torque (lb-ft), preço, freio motor, consumo
FILL = {
    3: (1700, 41500, 2.0, 0.92),
    9: (1800, 47800, 2.0, 0.94),
    11: (1900, 50500, 2.1, 0.95),
    15: (2050, 57000, 2.1, 0.96),
}

# hp, torque (lb-ft), preço, nível, freio motor, consumo
LADDER = [
    (650, 2200, 58500, 18, 2.1, 0.96),
    (700, 2350, 66000, 20, 2.2, 1.00),
    (750, 2500, 74500, 22, 2.3, 1.04),
    (800, 2650, 84000, 24, 2.4, 1.08),
    (900, 2950, 98000, 27, 2.5, 1.12),
    (1000, 3250, 115000, 30, 2.6, 1.16),
    (1100, 3550, 135000, 33, 2.8, 1.20),
    (1200, 3850, 160000, 36, 3.0, 1.25),
]


def fill(*engines):
    """Motores dos primeiros níveis, um par (família, hp) para cada nível de FILL."""
    return [(fam, hp, lbft, price, level, brake, use)
            for (fam, hp), (level, (lbft, price, brake, use)) in zip(engines, FILL.items(), strict=True)]


def ladder(family):
    """Motores de 650 a 1200 hp da família mais forte do caminhão."""
    return [(family, *step) for step in LADDER]


def eaton(brand=None):
    """Câmbios UltraShift de 10, 13 e 18 marchas e, se houver, o automatizado overdrive da marca.

    id, câmbio de fábrica usado como base, diferencial, troca (s), preço, nível
    """
    steps = [
        ("bu_t10_264", "10_speed", 2.64, 0.9, 9800, 1),
        ("bu_t10r_264", "10_speed_r", 2.64, 0.9, 11500, 2),
        ("bu_t13_308", "13_speed", 3.08, 0.9, 10800, 4),
        ("bu_t13r_308", "13_speed_r", 3.08, 0.9, 13900, 5),
        ("bu_t13_264", "13_speed", 2.64, 0.8, 13500, 10),
        ("bu_t18_285", "18_speed", 2.85, 0.8, 15500, 14),
        ("bu_t18r_285", "18_speed_r", 2.85, 0.8, 18900, 17),
        ("bu_t18_264", "18_speed", 2.64, 0.7, 18500, 23),
        ("bu_t18r_264", "18_speed_r", 2.64, 0.7, 22500, 25),
        ("bu_t18r_391", "18_speed_r", 3.91, 0.7, 22500, 26),
        ("bu_t18r_228", "18_speed_r", 2.28, 0.5, 29500, 31),
        ("bu_t18r_215", "18_speed_r", 2.15, 0.4, 38000, 35),
    ]
    if brand:
        steps += [
            ("bu_od_285", brand, 2.85, 0.8, 14200, 10),
            ("bu_od_247", brand, 2.47, 0.7, 20500, 22),
            ("bu_od_205", brand, 2.05, 0.4, 38000, 35),
        ]
    return steps
