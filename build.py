#!/usr/bin/env python3
"""Gera os arquivos do mod em mod/ e o pacote dist/better_upgrades.scs.

Uso: python build.py
Para mudar um upgrade, edite as tabelas abaixo e rode de novo.
"""
import re
import shutil
import zipfile
from pathlib import Path

VERSION = "0.2.0"
GAME_VERSION = "1.62.*"

ROOT = Path(__file__).resolve().parent
MOD = ROOT / "mod"
PACKAGE = ROOT / "dist" / "better_upgrades.scs"

LBFT_TO_NM = 1.35582
HP_TO_KW = 0.7457
NM_RPM_PER_HP = 7127  # hp = Nm * rpm / 7127

# ---------------------------------------------------------------- motores

# Características comuns de cada família, iguais às do jogo base.
FAMILIES = {
    "x15e": dict(
        label="Cummins X15 Efficiency", icon="engine_cummins_x15_efficiency",
        volume=14.9, sound="sound.sui", badge="cummins", idle=600, limit=1800, zero=2100,
        peak_from=1000, power_from=1600, power_to=1700,
        low="800, 1500", high="1000, 1400", power="1350, 1800", neutral=1200,
    ),
    "x15": dict(
        label="Cummins X15 Performance", icon="engine_cummins_x15_performance",
        volume=14.9, sound="sound.sui", badge="cummins", idle=600, limit=2000, zero=2300,
        peak_from=1150, power_from=1600, power_to=1800,
        low="850, 1550", high="1100, 1500", power="1500, 2000", neutral=1600,
    ),
    "a26": dict(
        label="International A26", icon="engine_international_a26",
        volume=12.4, sound="sound_a26.sui", badge="international", idle=600, limit=1800, zero=2100,
        peak_from=1000, power_from=1600, power_to=1700,
        low="700, 1500", high="1000, 1400", power="1350, 1800", neutral=1600,
    ),
    "s13": dict(
        label="S13 Integrated Powertrain", icon="engine_scania_s13",
        volume=12.7, sound="sound_s13.sui", badge="s13", idle=600, limit=1800, zero=2200,
        peak_from=900, power_from=1500, power_to=1700,
        low="830, 1550", high="900, 1260", power="1350, 1800", neutral=1600,
    ),
}

# A partir deste nível de potência o X15 gira até 2100 rpm e segura a potência até lá.
HIGH_REV_HP = 900
HIGH_REV = dict(limit=2100, zero=2400, power_to=2050)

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

# ------------------------------------------------------------ transmissões

VXP18 = dict(
    reverse=[-15.06, -12.85, -4.03, -3.43],
    forward=[14.40, 12.29, 8.51, 7.26, 6.05, 5.16, 4.38, 3.74, 3.2, 2.73, 2.28, 1.94,
             1.62, 1.38, 1.17, 1.0, 0.86, 0.73],
    icon="transmission_eaton_ultrashift",
)
EEO12 = dict(
    reverse=[-16.92, -12.95],
    forward=[14.43, 11.05, 8.44, 6.46, 4.95, 3.79, 2.91, 2.23, 1.7, 1.3, 1.0, 0.77],
    icon="transmission_eaton_endurant",
)

FAM10 = dict(
    reverse=[-18.18, -3.89],
    forward=[15.42, 11.52, 8.55, 6.28, 4.67, 3.3, 2.46, 1.83, 1.34, 1.0],
    icon="transmission_eaton_advantage",
)
EE11 = dict(
    reverse=[-16.92, -12.95],
    forward=[14.43, 11.05, 8.44, 6.46, 4.95, 3.79, 2.91, 2.23, 1.7, 1.3, 1.0],
    icon="transmission_eaton_endurant",
)
T14 = dict(
    reverse=[-16.23, -12.60],
    forward=[20.81, 16.16, 12.57, 9.76, 7.56, 5.87, 4.55, 3.53, 2.77, 2.15, 1.66, 1.29, 1.0, 0.78],
    icon="transmission_scania_grs",
)

# id, câmbio, chave do nome no jogo, diferencial, retarder, troca (s), preço, nível
# Os diferenciais são relações reais: 2.64 a 3.91 estão citados pela SCS nos arquivos do
# jogo, 2.28 é oferecido pela Cummins-Meritor e 2.15 é recomendado pela Navistar.
TRANSMISSIONS = [
    ("bu_fam10_264", FAM10, "transmission_eaton_advantage_fam_15810b", 2.64, 0, 0.9, 10200, 1),
    ("bu_ee11_264", EE11, "transmission_eaton_endurant_ee_17f111b", 2.64, 0, 0.9, 11300, 4),
    ("bu_t14_228", T14, "transmission_t14", 2.28, 0, 0.9, 12500, 5),
    ("bu_eeo12_285", EEO12, "transmission_eaton_endurant_eeo_18f112c", 2.85, 0, 0.8, 14200, 10),
    ("bu_vxp18_285", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp", 2.85, 0, 0.8, 15500, 14),
    ("bu_vxp18r285", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 2.85, 3, 0.8, 18900, 17),
    ("bu_eeo12_264", EEO12, "transmission_eaton_endurant_eeo_18f112c", 2.64, 0, 0.7, 16800, 22),
    ("bu_vxp18_264", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp", 2.64, 0, 0.7, 18500, 23),
    ("bu_vxp18r264", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 2.64, 3, 0.7, 22500, 25),
    ("bu_vxp18r391", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 3.91, 3, 0.7, 22500, 26),
    ("bu_vxp18r228", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 2.28, 3, 0.5, 29500, 31),
    ("bu_vxp18r215", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 2.15, 3, 0.4, 38000, 35),
]

# ----------------------------------------------------------------- tanques

SHORT = ["4x2s", "6x2s", "6x4s"]
LONG = ["6x2m", "6x4m", "6x2l", "6x4l"]

# id, nome no jogo, modelo 3D existente, litros, chassis, preço, nível
TANKS = [
    ("bu_al_160s", "tank_aluminium_160gal", "alu_140", 605.7, SHORT, 860, 2),
    ("bu_ch_160s", "tank_chromed_160gal", "chrome_140", 605.7, SHORT, 1040, 4),
    ("bu_al_240s", "tank_aluminium_240gal", "alu_200", 908.5, SHORT, 1650, 13),
    ("bu_ch_240s", "tank_chromed_240gal", "chrome_200", 908.5, SHORT, 1800, 15),
    ("bu_al_300", "tank_aluminium_300gal", "alu_280", 1135.6, LONG, 1950, 18),
    ("bu_ch_300", "tank_chromed_300gal", "chrome_280", 1135.6, LONG, 2150, 20),
]

# ------------------------------------------------------------------- pneus

# Os pneus ficam numa pasta comum do jogo, então aparecem em todos os caminhões.
# LRR = low rolling resistance, termo genérico do setor.
# id, pneu do jogo, sufixo do nome, resistência (kg/t), aderência, preço do par dianteiro,
# nível do dianteiro, nível do traseiro
TIRES = [
    ("bu_dynamix", "dynamix", "LRR", 5.0, 1.08, 1300, 6, 7),
    ("bu_roadm", "roadm", "LRR", 4.7, 1.15, 1700, 12, 13),
    ("bu_vortex", "vortex", "LRR", 4.4, 1.22, 2300, 19, 20),
    ("bu_vortex_2", "vortex", "LRR Stage 2", 4.0, 1.32, 3400, 29, 30),
    ("bu_vortex_3", "vortex", "LRR Stage 3", 3.5, 1.45, 5200, 34, 34),
]
TIRE_KEYS = {"dynamix": "dynamix", "roadm": "roadmaster", "vortex": "vortex"}
TIRE_AXLES = {
    "f": dict(model="front_1", look="{}", icon="f_285_75_{}", disc="*.standard.fdisc", price=1),
    "r": dict(model="rear_1", look="r_{}", icon="r_285_75_{}", disc="*.double.rdisc", price=2),
}

# ----------------------------------------------------------------- chassis

# id no jogo: chave do nome, tração, ícone, modelo, tamanho, preço de fábrica, peso por eixo, tração por eixo
CHASSIS = {
    "4x2s": ("chassis_short_4x2", "4x2", "international_lt/chs_4x2_s", "chs_4x2_s", "s", 17200, (4645, 1805), (0, 1)),
    "6x2s": ("chassis_short_6x2", "6x2", "international_lt/chs_6x2_s", "chs_6x2_s", "s", 19100, (4645, 1805, 1406), (0, 1, 0)),
    "6x4s": ("chassis_short_6x4", "6x4", "international_lt/chs_6x4_s", "chs_6x4_s", "s", 21300, (4645, 1805, 1805), (0, 1, 1)),
    "6x4s2": ("chassis_short_6x4_s13", "6x4", "truck/intnational_lt/chassis/chs_daycab", "chs_daycab", "s", 20500, (4645, 1805, 1805), (0, 1, 1)),
    "6x2m": ("chassis_medium_6x2", "6x2", "international_lt/chs_6x2_m", "chs_6x2_m", "m", 23600, (4924, 1916, 1516), (0, 1, 0)),
    "6x4m": ("chassis_medium_6x4", "6x4", "international_lt/chs_6x4_m", "chs_6x4_m", "m", 26200, (4924, 1916, 1916), (0, 1, 1)),
    "6x2l": ("chassis_long_6x2", "6x2", "international_lt/chs_6x2_l", "chs_6x2_l", "l", 28950, (5202, 2027, 1627), (0, 1, 0)),
    "6x4l": ("chassis_long_6x4", "6x4", "international_lt/chs_6x4_l", "chs_6x4_l", "l", 32200, (5202, 2027, 2027), (0, 1, 1)),
}

# tamanho: tanque padrão, texto do tanque, cabine padrão, cabines incompatíveis, níveis dos estágios
CHASSIS_SIZES = {
    "s": dict(tank=530, gal="70/70", cabin="day", bad=("hirise", "skyrise"), levels=(8, 16, 26), skirt="b_shr_fpl", tank_id="b_al_140"),
    "m": dict(tank=908.5, gal="120/120", cabin="hirise", bad=("day", "skyrise"), levels=(14, 21, 29), skirt="b_mid_fpl", tank_id="b_al_240"),
    "l": dict(tank=908.5, gal="120/120", cabin="skyrise", bad=("day", "hirise"), levels=(24, 28, 32), skirt="b_lng_fpl", tank_id="b_al_240"),
}

# Chassis cuja sombra tem arquivo próprio; os outros usam a do tamanho.
SHADOWS = {"4x2s": "4x2s", "6x4s2": "daycab"}

# O jogo usa 3.0 de resistência do ar e freio a tambor em todos os chassis.
# resistência do ar, peso no eixo dianteiro, barra estabilizadora, amortecimento, disco de freio (m), preço
STAGES = {
    1: (2.8, 0.97, 1.2, 1.1, 0.41, 1.3),
    2: (2.6, 0.94, 1.4, 1.2, 0.43, 1.7),
    3: (2.4, 0.90, 1.6, 1.3, 0.45, 2.3),
}


def chassis_units(ids):
    """Nomes dos chassis de fábrica e de seus estágios melhorados."""
    return list(ids) + stage_ids(ids)


def stage_ids(ids):
    return [f"bu_{c}_{stage}" for c in ids for stage in STAGES]


# ------------------------------------------- acessórios presos ao chassi

# O jogo liga estes acessórios ao nome exato do chassi. Para aparecerem nos chassis
# melhorados, cada um ganha uma cópia que aponta para eles, com o mesmo preço e nível.
SIDESKIRT_SIZES = {"s": ("shr", ["4x2s", "6x2s", "6x4s", "6x4s2"]), "m": ("mid", ["6x2m", "6x4m"]), "l": ("lng", ["6x2l", "6x4l"])}
SKIRT_ICONS = "truck/intnational_lt/accessory/sideskirt/"
# id, chave do nome, modelo, {tamanho: (preço, nível)}
SIDESKIRTS = [
    ("fpn", "sideskirt_duty_painted", "fender_paint_{}", {"s": (1550, 0), "m": (1570, 10), "l": (1580, 20)}),
    ("fpn_ch", "sideskirt_duty_painted_chromed", "fender_paint_{}_crm", {"s": (1650, 0), "m": (1670, 10), "l": (1680, 20)}),
    ("fpl", "sideskirt_duty", "fender_plast_{}", {"s": (1410, 0), "m": (1440, 10), "l": (1460, 20)}),
    ("fpl_ch", "sideskirt_duty_chromed", "fender_plast_{}_crm", {"s": (1510, 0), "m": (1540, 10), "l": (1560, 20)}),
    ("pn", "sideskirt_painted", "cover_paint_{}", {"s": (2170, 4), "m": (2840, 14), "l": (3950, 24)}),
    ("pn_s13", "sideskirt_painted_s13", "cover_paint_s13_{}", {"s": (2170, 4), "m": (2840, 14), "l": (3950, 24)}),
    ("pl", "sideskirt_standard", "cover_plast_{}", {"s": (1940, 2), "m": (2430, 12), "l": (3290, 22)}),
    ("pl_s13", "sideskirt_standard_s13", "cover_plast_s13_{}", {"s": (1940, 2), "m": (2430, 12), "l": (3290, 22)}),
]
SKIRT_ICON_EXCEPTIONS = {
    "cover_paint_m": "international_lt/mid_paint", "cover_paint_l": "international_lt/long_paint",
    "cover_plast_m": "international_lt/mid_plast", "cover_plast_l": "international_lt/long_plast",
}

REGULAR = ["6x2s", "6x4s"] + LONG
# id, chave do nome, ícone, modelo, preço, licenciado, chassis
MUDFLAPS = [
    ("b_aero", "mudflap_aero", "international_lt/mudflap_aero", "mudflap_aero", 300, False, REGULAR),
    ("b_aero_6x4", "mudflap_aero", "international_lt/mudflap_aero", "mudflap_aero_daycab", 300, False, ["6x4s2"]),
    ("b_aero_pnt", "mudflap_flowbelow_painted", "truck/intnational_lt/accessory/mudflaps/aero_paint", "aero_paint", 350, True, REGULAR),
    ("b_pnt_6x4", "mudflap_flowbelow_painted", "truck/intnational_lt/accessory/mudflaps/aero_paint", "aero_paint_daycab", 350, True, ["6x4s2"]),
    ("b_aero_pls", "mudflap_flowbelow", "truck/intnational_lt/accessory/mudflaps/aero_plastic", "aero_plastic", 320, True, REGULAR),
    ("b_pls_6x4", "mudflap_flowbelow", "truck/intnational_lt/accessory/mudflaps/aero_plastic", "aero_plastic_daycab", 320, True, ["6x4s2"]),
]

# id, chave do nome, ícone, modelo, litros, chassis, preço, nível
STOCK_TANKS = [
    ("b_al2_140", "tank_aluminium_140gal", "truck/intnational_lt/accessory/tank/alu_daycab", "alu_daycab", 530, ["6x4s2"], 720, 0),
    ("b_ch2_140", "tank_chromed_140gal", "truck/intnational_lt/accessory/tank/crm_daycab", "crm_daycab", 530, ["6x4s2"], 950, 4),
    ("b_al_140", "tank_aluminium_140gal", "international_lt/alu_140", "alu_140", 530, SHORT, 720, 0),
    ("b_ch_140", "tank_chromed_140gal", "international_lt/chrome_140", "chrome_140", 530, SHORT, 950, 4),
    ("b_al_200", "tank_aluminium_200gal", "international_lt/alu_200", "alu_200", 757.1, SHORT, 1090, 5),
    ("b_ch_200", "tank_chromed_200gal", "international_lt/chrome_200", "chrome_200", 757.1, SHORT, 1160, 7),
    ("b_al_240", "tank_aluminium_240gal", "international_lt/alu_240", "alu_240", 908.5, LONG, 1310, 10),
    ("b_ch_240", "tank_chromed_240gal", "international_lt/chrome_240", "chrome_240", 908.5, LONG, 1410, 12),
    ("b_al_280", "tank_aluminium_280gal", "international_lt/alu_280", "alu_280", 1060, LONG, 1550, 15),
    ("b_ch_280", "tank_chromed_280gal", "international_lt/chrome_280", "chrome_280", 1060, LONG, 1730, 17),
]

TRUCK = "intnational.lt"
TRUCK_DIR = f"def/vehicle/truck/{TRUCK}"


def torque_curve(fam, hp, nm):
    """Curva (rpm, fração do torque) que atinge `hp` entre power_from e power_to."""
    def at(rpm, power):
        return min(1.0, power * NM_RPM_PER_HP / (rpm * nm))

    flat_to = int(hp * NM_RPM_PER_HP / nm // 50 * 50)  # fim do platô de torque
    points = [(0, 0.0), (500, 0.5), (fam["peak_from"], 1.0), (min(flat_to, fam["power_from"] - 50), 1.0)]
    for rpm in sorted({fam["power_from"], fam["power_to"], fam["limit"]}):
        power = hp if rpm <= fam["power_to"] else hp * 0.95
        points.append((rpm, round(at(rpm, power), 3)))
    points.append((fam["zero"], 0.0))
    peak = max(r * f * nm / NM_RPM_PER_HP for r, f in points)
    assert abs(peak - hp) / hp < 0.01, (hp, peak)
    assert all(a[0] < b[0] for a, b in zip(points, points[1:])), points
    return points


def thousands(value):
    """1850 -> 1@@dg@@850: o jogo troca @@dg@@ pelo separador do idioma."""
    return f"{value // 1000}@@dg@@{value % 1000:03d}" if value >= 1000 else str(value)


def unit(kind, name, body):
    lines = "\n".join(line if line.startswith("@include") else "\t" + line if line else "" for line in body)
    return f"SiiNunit\n{{\n{kind} : {name}\n{{\n{lines}\n}}\n}}\n"


def engine_file(fam_id, hp, lbft, price, level, brake, consumption):
    fam = dict(FAMILIES[fam_id], **(HIGH_REV if hp >= HIGH_REV_HP else {}))
    nm = round(lbft * LBFT_TO_NM)
    ident = f"bu_{fam_id}_{hp}"
    body = [
        f'name: "{fam["label"]} {hp}"',
        f"price: {price}",
        f"unlock: {level}",
        f'info[]: "{hp} @@hp@@ ({round(hp * HP_TO_KW)}@@kw@@)"',
        f'info[]: "{thousands(lbft)} @@lb_ft@@ ({nm}@@nm@@)"',
        f'info[]: "{thousands(fam["peak_from"])} @@rpm@@"',
        f'icon: "{fam["icon"]}"',
        "",
        f"torque: {nm}",
        f"volume: {fam['volume']}",
        "",
        *[f"torque_curve[]: ({r}, {f})" for r, f in torque_curve(fam, hp, nm)],
        "",
        f"rpm_idle: {fam['idle']}",
        f"rpm_limit: {fam['limit']}",
        f"rpm_limit_neutral: {fam['neutral']}",
        f"rpm_range_low_gear: ({fam['low']})",
        f"rpm_range_high_gear: ({fam['high']})",
        f"rpm_range_power: ({fam['power']})",
        "rpm_range_engine_brake: (1400, 2000)",
        "",
        f"engine_brake: {brake}",
        f"engine_brake_downshift: {1 if fam_id.startswith('x15') else 0}",
        "engine_brake_positions: 3",
        "",
        f"consumption_coef: {consumption}",
        "adblue_consumption: 0.05",
        "no_adblue_power_limit: 0.6",
        "",
        f'@include "/{TRUCK_DIR}/engine/{fam["sound"]}"',
        "",
        f'overrides[]: "/{TRUCK_DIR}/accessory/badge/{fam["badge"]}.sii"',
    ]
    return f"{TRUCK_DIR}/engine/{ident}.sii", unit("accessory_engine_data", f"{ident}.{TRUCK}.engine", body)


def transmission_file(ident, box, key, diff, retarder, shift, price, level):
    body = [
        f'name: "@@{key}@@ {diff}"',
        f"price: {price}",
        f"unlock: {level}",
        f'icon: "{box["icon"]}"',
        "",
        f"differential_ratio: {diff}",
        f"shift_time: {shift}",
        *([f"retarder: {retarder}"] if retarder else []),
        "",
        *[f"ratios_reverse[{i}]: {r}" for i, r in enumerate(box["reverse"])],
        "",
        *[f"ratios_forward[{i}]: {r}" for i, r in enumerate(box["forward"])],
        "",
        f'@include "/{TRUCK_DIR}/transmission/sound.sui"',
    ]
    return (f"{TRUCK_DIR}/transmission/{ident}.sii",
            unit("accessory_transmission_data", f"{ident}.{TRUCK}.transmission", body))


def suitable(units):
    return [f'suitable_for[]: "{u}.{TRUCK}.chassis"' for u in units]


def tank_file(ident, key, icon, model, litres, units, price, level):
    body = [
        f'name: "@@{key}@@"',
        f"price: {price}",
        f"unlock: {level}",
        f'icon: "{icon}"',
        "",
        f'exterior_model: "/vehicle/truck/intnational_lt/accessory/tank/{model}.pmd"',
        "",
        f"fuel_tank_size: {litres}",
        "",
        *suitable(units),
    ]
    return (f"{TRUCK_DIR}/accessory/tank/{ident}.sii",
            unit("accessory_addon_tank_data", f"{ident}.{TRUCK}.tank", body))


def tire_file(ident, tire, suffix, resistance, grip, price, level, axle):
    ax = TIRE_AXLES[axle]
    body = [
        f'name: "@@{axle}tire_{TIRE_KEYS[tire]}@@ {suffix}"',
        f"price: {price * ax['price']}",
        f"unlock: {level}",
        f'icon: "wheel/tire/{ax["icon"].format(tire)}"',
        "part_type: aftermarket",
        "",
        f'model: "/vehicle/truck/upgrade/wheel/tire/{ax["model"]}.pmd"',
        f"look: {ax['look'].format(tire)}",
        "",
        f"roll_resistance: {resistance}",
        f"grip_factor: {grip}",
        f"wet_grip: {grip}",
        "",
        f'suitable_for[]: "{ax["disc"]}"',
    ]
    return f"def/vehicle/{axle}_tire/{ident}.sii", unit("accessory_wheel_data", f"{ident}.{axle}tire", body)


def chassis_file(chassis, stage):
    key, drive, icon, model, size, price, kerb, powered = CHASSIS[chassis]
    sz = CHASSIS_SIZES[size]
    air, weight, sway, damping, rotor, price_factor = STAGES[stage]
    tank = "b_al2_140" if chassis == "6x4s2" else sz["tank_id"]
    ident = f"bu_{chassis}_{stage}"
    base = "/vehicle/truck/intnational_lt"
    shadow = SHADOWS.get(chassis, size)
    body = [
        f'name: "@@{key}@@ Stage {stage}"',
        f"price: {round(price * price_factor, -2):.0f}",
        f"unlock: {sz['levels'][stage - 1]}",
        f'info[]: "{drive}"',
        f'info[]: "{sz["gal"]} @@gal@@"',
        f'icon: "{icon}"',
        "",
        f'model: "{base}/chassis/{model}.pmd"',
        f'collision: "{base}/chassis/{model}.pmc"',
        "variant: default",
        "look: default",
        "",
        f'extended_shadow_texture: "{base}/ui_shadow_{shadow}.tobj"',
        "extended_shadow_intensity: 1.0",
        "extended_shadow_fadeout_start: 10",
        "extended_shadow_fadeout_length: 0",
        f'ui_shadow: "{base}/ui_shadow/ui_shadow_{shadow}.pmd"',
        "",
        f"tank_size: {sz['tank']}",
        "air_tank_pressure: 8.5",
        "nominal_voltage: 12",
        "",
        f"air_resistance: {air}",
        f"sway_bar_stiffness: {sway}",
        *[f"suspension_damping_factor[]: {damping}" for _ in kerb],
        *["disc_brake[]: true" for _ in kerb],
        *[f"brake_rotor_diameter[]: {rotor}" for _ in kerb],
        "",
        *[f"residual_travel[]: {0.1 if i == 0 else 0.088}" for i in range(len(kerb))],
        *[f"powered_axle[]: {'true' if p else 'false'}" for p in powered],
        *[f"kerb_weight[]: {round(w * weight) if i == 0 else w}" for i, w in enumerate(kerb)],
        "",
        f'defaults[]: "/{TRUCK_DIR}/cabin/{sz["cabin"]}.sii"',
        f'defaults[]: "/{TRUCK_DIR}/accessory/sideskirt/{sz["skirt"]}.sii"',
        f'defaults[]: "/{TRUCK_DIR}/accessory/tank/{tank}.sii"',
        "",
        *[f'conflict_with[]: "{c}.{TRUCK}.cabin"' for c in sz["bad"]],
        *([f'conflict_with[]: "{e}.{TRUCK}.exhaust"' for e in ("day_back", "day_dbl")] if chassis == "6x4s2" else []),
        "",
        f'@include "/{TRUCK_DIR}/chassis/sound.sui"',
    ]
    return f"{TRUCK_DIR}/chassis/{ident}.sii", unit("accessory_chassis_data", f"{ident}.{TRUCK}.chassis", body)


def addon_file(kind, ident, key, icon, model, price, level, chassis, licensed=False):
    body = [
        f'name: "@@{key}@@"',
        f"price: {price}",
        f"unlock: {level}",
        f'icon: "{icon}"',
        *(["part_type: licensed"] if licensed else []),
        "",
        f'exterior_model: "/vehicle/truck/intnational_lt/accessory/{kind}/{model}.pmd"',
        "",
        *suitable(stage_ids(chassis)),
    ]
    return f"{TRUCK_DIR}/accessory/{kind}/{ident}.sii", unit("accessory_addon_data", f"{ident}.{TRUCK}.{kind}", body)


def chassis_accessories():
    files = [tank_file(i, key, icon, model, litres, stage_ids(ch), price, level)
             for i, key, icon, model, litres, ch, price, level in STOCK_TANKS]
    for skirt, key, model, prices in SIDESKIRTS:
        for size, (price, level) in prices.items():
            prefix, chassis = SIDESKIRT_SIZES[size]
            name = model.format(size)
            icon = SKIRT_ICON_EXCEPTIONS.get(name, SKIRT_ICONS + name)
            files.append(addon_file("sideskirt", f"b_{prefix}_{skirt}", key, icon, name, price, level, chassis))
    for ident, key, icon, model, price, licensed, chassis in MUDFLAPS:
        files.append(addon_file("mudflaps", ident, key, icon, model, price, 9, chassis, licensed))
    return files


def package_files():
    files = dict([engine_file(*e) for e in ENGINES]
                 + [transmission_file(*t) for t in TRANSMISSIONS]
                 + [tank_file(i, key, f"international_lt/{model}", model, litres, chassis_units(ch), price, level)
                    for i, key, model, litres, ch, price, level in TANKS]
                 + [tire_file(i, tire, suffix, rr, grip, price, level, axle)
                    for i, tire, suffix, rr, grip, price, front, rear in TIRES
                    for axle, level in (("f", front), ("r", rear))]
                 + [chassis_file(c, stage) for c in CHASSIS for stage in STAGES])
    # Níveis em que o jogo avisa que há peças novas na oficina.
    levels = sorted({int(n) for text in files.values() for n in re.findall(r"unlock: (\d+)", text)})
    assert levels == list(range(1, max(levels) + 1)), f"nível sem peça nova: {levels}"
    files.update(chassis_accessories())  # cópias de peças do jogo não contam como novidade
    files["def/vehicle/truck/unlock_levels.better_upgrades.sii"] = unit(
        "unlock_levels", ".levels", [f"level[]: {n}" for n in levels])
    files["manifest.sii"] = unit("mod_package", ".package_name", [
        f'package_version: "{VERSION}"',
        'display_name: "Better Upgrades"',
        'author: "NicolasCunha"',
        'category[]: "tuning_parts"',
        'icon: "mod_icon.jpg"',
        'description_file: "mod_description.txt"',
        f'compatible_versions[]: "{GAME_VERSION}"',
    ])
    return files


def main():
    if MOD.exists():
        shutil.rmtree(MOD)
    for name, text in package_files().items():
        path = MOD / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    for asset in (ROOT / "assets").iterdir():
        shutil.copy(asset, MOD / asset.name)

    PACKAGE.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(PACKAGE, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(p for p in MOD.rglob("*") if p.is_file()):
            z.write(path, path.relative_to(MOD).as_posix())
    print(f"{PACKAGE} pronto")


if __name__ == "__main__":
    main()
