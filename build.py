#!/usr/bin/env python3
"""Gera os arquivos do mod em mod/ e o pacote dist/better_upgrades.scs.

Uso: python build.py
Para mudar um upgrade, edite as tabelas abaixo e rode de novo.
"""
import re
import shutil
import zipfile
from pathlib import Path

VERSION = "0.1.0"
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

# família, hp, torque (lb-ft), preço, nível, freio motor, consumo
# O X15 605 existe de fábrica (o jogo já o oferece no LoneStar); os demais são recalibrações.
ENGINES = [
    ("x15", 605, 2050, 52030, 16, 2.0, 0.93),
    ("x15", 650, 2200, 58500, 18, 2.1, 0.96),
    ("x15", 700, 2350, 66000, 20, 2.2, 1.00),
    ("x15", 750, 2500, 74500, 22, 2.3, 1.04),
    ("x15", 800, 2650, 84000, 24, 2.4, 1.08),
    ("a26", 525, 1850, 50500, 13, 2.1, 1.00),
    ("a26", 575, 2000, 57000, 17, 2.2, 1.04),
    ("s13", 565, 2050, 54500, 15, 2.1, 0.96),
    ("s13", 615, 2200, 61500, 18, 2.2, 1.00),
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

# id, câmbio, chave do nome no jogo, diferencial, retarder, troca (s), preço, nível
# Os diferenciais são relações reais, citadas pela própria SCS nos arquivos do jogo.
TRANSMISSIONS = [
    ("bu_eeo12_285", EEO12, "transmission_eaton_endurant_eeo_18f112c", 2.85, 0, 0.8, 14200, 11),
    ("bu_eeo12_264", EEO12, "transmission_eaton_endurant_eeo_18f112c", 2.64, 0, 0.7, 16800, 15),
    ("bu_vxp18_285", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp", 2.85, 0, 0.8, 15500, 14),
    ("bu_vxp18r285", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 2.85, 3, 0.8, 18900, 17),
    ("bu_vxp18_264", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp", 2.64, 0, 0.7, 18500, 18),
    ("bu_vxp18r264", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 2.64, 3, 0.7, 22500, 20),
    ("bu_vxp18r391", VXP18, "transmission_eaton_ultrashift_fo_22e318b_vxp_r", 3.91, 3, 0.7, 22500, 20),
]

# ----------------------------------------------------------------- tanques

SHORT = ["4x2s", "6x2s", "6x4s"]
LONG = ["6x2m", "6x4m", "6x2l", "6x4l"]

# id, nome no jogo, modelo 3D existente, litros, chassis, preço, nível
TANKS = [
    ("bu_al_240s", "tank_aluminium_240gal", "alu_200", 908.5, SHORT, 1650, 13),
    ("bu_ch_240s", "tank_chromed_240gal", "chrome_200", 908.5, SHORT, 1800, 15),
    ("bu_al_300", "tank_aluminium_300gal", "alu_280", 1135.6, LONG, 1950, 18),
    ("bu_ch_300", "tank_chromed_300gal", "chrome_280", 1135.6, LONG, 2150, 20),
]

# ------------------------------------------------------------------- pneus

# Os pneus ficam numa pasta comum do jogo, então aparecem em todos os caminhões.
# id, eixo, chave do nome, modelo, look, ícone, disco, resistência (kg/t), aderência, preço, nível
TIRES = [
    ("bu_vortex", "f", "ftire_vortex", "front_1", "vortex", "f_285_75_vortex", "*.standard.fdisc", 4.5, 1.15, 2600, 16),
    ("bu_vortex", "r", "rtire_vortex", "rear_1", "r_vortex", "r_285_75_vortex", "*.double.rdisc", 4.5, 1.15, 5200, 16),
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
    fam = FAMILIES[fam_id]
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
        f"engine_brake_downshift: {1 if fam_id == 'x15' else 0}",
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


def tank_file(ident, key, model, litres, chassis, price, level):
    body = [
        f'name: "@@{key}@@"',
        f"price: {price}",
        f"unlock: {level}",
        f'icon: "international_lt/{model}"',
        "",
        f'exterior_model: "/vehicle/truck/intnational_lt/accessory/tank/{model}.pmd"',
        "",
        f"fuel_tank_size: {litres}",
        "",
        *[f'suitable_for[]: "{c}.{TRUCK}.chassis"' for c in chassis],
    ]
    return (f"{TRUCK_DIR}/accessory/tank/{ident}.sii",
            unit("accessory_addon_tank_data", f"{ident}.{TRUCK}.tank", body))


def tire_file(ident, axle, key, model, look, icon, disc, resistance, grip, price, level):
    body = [
        f'name: "@@{key}@@ LRR"',  # LRR = low rolling resistance, termo genérico do setor
        f"price: {price}",
        f"unlock: {level}",
        f'icon: "wheel/tire/{icon}"',
        "part_type: aftermarket",
        "",
        f'model: "/vehicle/truck/upgrade/wheel/tire/{model}.pmd"',
        f"look: {look}",
        "",
        f"roll_resistance: {resistance}",
        f"grip_factor: {grip}",
        f"wet_grip: {grip}",
        "",
        f'suitable_for[]: "{disc}"',
    ]
    return f"def/vehicle/{axle}_tire/{ident}.sii", unit("accessory_wheel_data", f"{ident}.{axle}tire", body)


def package_files():
    files = dict([engine_file(*e) for e in ENGINES]
                 + [transmission_file(*t) for t in TRANSMISSIONS]
                 + [tank_file(*t) for t in TANKS]
                 + [tire_file(*t) for t in TIRES])
    # Níveis em que o jogo avisa que há peças novas na oficina.
    levels = sorted({int(n) for text in files.values() for n in re.findall(r"unlock: (\d+)", text)})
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
