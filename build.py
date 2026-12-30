#!/usr/bin/env python3
"""Gera os arquivos do mod em mod/ e o pacote dist/better_upgrades.scs.

Uso: python build.py
Os upgrades de cada caminhão ficam em trucks/. As tabelas abaixo valem para todos.
"""
import json
import re
import shutil
import zipfile
from pathlib import Path

from trucks import international_lt, volvo_vnl2025

VERSION = "0.3.0"
GAME_VERSION = "1.62.*"
TRUCKS = [international_lt, volvo_vnl2025]

ROOT = Path(__file__).resolve().parent
MOD = ROOT / "mod"
PACKAGE = ROOT / "dist" / "better_upgrades.scs"

LBFT_TO_NM = 1.35582
HP_TO_KW = 0.7457
NM_RPM_PER_HP = 7127  # hp = Nm * rpm / 7127

# A partir desta potência o motor gira até 2100 rpm e segura a potência até lá.
HIGH_REV_HP = 900
HIGH_REV = dict(limit=2100, zero=2400, power_to=2050)

# O jogo usa 3.0 de resistência do ar e freio a tambor em todos os chassis.
# resistência do ar, peso no eixo dianteiro, barra estabilizadora, amortecimento, disco de freio (m), preço
STAGES = {
    1: (2.8, 0.97, 1.2, 1.1, 0.41, 1.3),
    2: (2.6, 0.94, 1.4, 1.2, 0.43, 1.7),
    3: (2.4, 0.90, 1.6, 1.3, 0.45, 2.3),
}

# Os pneus ficam numa pasta comum do jogo, então aparecem em todos os caminhões.
# LRR = low rolling resistance, termo genérico do setor.
# id, pneu do jogo, sufixo do nome, resistência (kg/t), aderência, preço do dianteiro,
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


def unit(kind, name, body, tail=()):
    for token in name.lstrip(".").split("."):
        assert name.startswith(".") or re.fullmatch(r"[a-z0-9_]{1,12}", token), f"nome inválido para o jogo: {name}"
    lines = "\n".join(line if line.startswith("@include") else "\t" + line if line else "" for line in body)
    end = "".join(f'\n@include "{path}"\n' for path in tail)
    return f"SiiNunit\n{{\n{kind} : {name}\n{{\n{lines}\n}}\n{end}}}\n"


def fields_body(fields):
    """Campos no formato do json de fábrica -> linhas do .sii, com os includes no fim."""
    return ([f"{k}: {v}" for k, v in fields if k != "@include"]
            + [f'@include "{v}"' for k, v in fields if k == "@include"])


def replaced(fields, **new):
    """Troca o valor de campos existentes; valor None remove o campo."""
    out = [[k, new[k] if k in new else v] for k, v in fields if new.get(k, v) is not None]
    missing = {k for k, v in new.items() if v is not None} - {k for k, _ in fields}
    assert not missing, f"campos ausentes na peça de fábrica: {missing}"
    return out


# ---------------------------------------------------------------- motores


def torque_curve(fam, hp, nm):
    """Curva (rpm, fração do torque): platô de torque e depois `hp` constante até power_to."""
    plateau_end = int(hp * NM_RPM_PER_HP / nm // 50 * 50)
    step = (fam["power_to"] - plateau_end) / 3
    rpms = [round(plateau_end + step * i, -1) for i in (1, 2, 3)]
    points = [(0, 0.0), (500, 0.5), (fam["peak_from"], 1.0), (plateau_end, 1.0)]
    points += [(int(r), round(min(1.0, hp * NM_RPM_PER_HP / (r * nm)), 3)) for r in rpms]
    if fam["limit"] > fam["power_to"]:
        points.append((fam["limit"], round(0.95 * hp * NM_RPM_PER_HP / (fam["limit"] * nm), 3)))
    points.append((fam["zero"], 0.0))
    peak = max(r * f * nm / NM_RPM_PER_HP for r, f in points)
    assert abs(peak - hp) / hp < 0.01, (hp, peak)
    assert all(a[0] < b[0] for a, b in zip(points, points[1:])), points
    return points


def thousands(value):
    """1850 -> 1@@dg@@850: o jogo troca @@dg@@ pelo separador do idioma."""
    return f"{value // 1000}@@dg@@{value % 1000:03d}" if value >= 1000 else str(value)


# --------------------------------------------------------------- caminhão


class Truck:
    """Gera as peças de um caminhão a partir das tabelas e das peças de fábrica."""

    def __init__(self, tables):
        self.t = tables
        self.name = tables.TRUCK
        self.dir = f"def/vehicle/truck/{self.name}"
        self.stock = json.loads((ROOT / "trucks" / "stock" / f"{self.name}.json").read_text(encoding="utf-8"))
        self.chassis = {self.short(p): p for p in self.stock["chassis"]}
        assert set(self.chassis) == set(tables.CHASSIS), "tabela de chassis diferente da do jogo"
        # nome de fábrica -> nomes que ocupam o lugar dele num chassi Stage
        self.copies = {p["unit"]: [self.copy_name(p)] for p in self.stock["linked"]}
        names = [n for (n,) in self.copies.values()]
        assert len(set(names)) == len(names), "duas cópias com o mesmo nome"
        for ident, part in self.chassis.items():
            self.copies[part["unit"]] = [f"bu_{tables.CHASSIS[ident][0]}_{s}.{self.name}.chassis" for s in STAGES]
        self.copy_files = {p["file"]: self.copy_path(p) for p in self.stock["linked"]}

    @staticmethod
    def short(part):
        return part["unit"].split(".")[0]

    def copy_name(self, part):
        ident, rest = part["unit"].split(".", 1)
        if len(ident) > 10:
            ident = ident.replace("_", "")
        return f"b_{ident[:10]}.{rest}"

    def copy_path(self, part):
        ident = self.copy_name(part).split(".")[0]
        return f"{part['file'].rsplit('/', 1)[0]}/{ident}.sii"

    def path(self, part, ident):
        return f"{part['file'].rsplit('/', 1)[0]}/{ident}.sii".lstrip("/")

    def for_stages(self, fields):
        """Reaponta uma peça de fábrica para os chassis Stage e para as cópias que eles usam."""
        out = []
        for key, value in fields:
            bare = str(value).strip('"')
            if key == "suitable_for[]" and bare in self.copies:
                out += [[key, f'"{n}"'] for n in self.copies[bare]]
            elif key == "conflict_with[]" and bare in self.copies:
                out += [[key, value]] + [[key, f'"{n}"'] for n in self.copies[bare]]
            elif key in ("defaults[]", "overrides[]"):
                out.append([key, f'"{self.copy_files.get(bare, bare)}"'])
            else:
                out.append([key, value])
        return out

    def engine(self, fam_id, hp, lbft, price, level, brake, consumption):
        fam = dict(self.t.FAMILIES[fam_id], **(HIGH_REV if hp >= HIGH_REV_HP else {}))
        nm = round(lbft * LBFT_TO_NM)
        ident = f"bu_{fam_id}_{hp}"
        body = [
            f'name: "{fam["label"]} {hp}{fam.get("suffix", "")}"',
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
            f"engine_brake_downshift: {fam['downshift']}",
            "engine_brake_positions: 3",
            "",
            f"consumption_coef: {consumption}",
            f"adblue_consumption: {fam['adblue']}",
            "no_adblue_power_limit: 0.6",
            "",
            f'@include "/{self.dir}/engine/{fam["sound"]}"',
            "",
            f'overrides[]: "/{self.dir}/accessory/badge/{fam["badge"]}.sii"',
        ]
        return f"{self.dir}/engine/{ident}.sii", unit("accessory_engine_data", f"{ident}.{self.name}.engine", body)

    def transmission(self, ident, base, diff, shift, price, level):
        part = next(p for p in self.stock["transmissions"] if self.short(p) == base)
        name = dict(part["fields"])["name"].strip('"')
        fields = replaced(part["fields"], name=f'"{name} {diff}"', price=price, unlock=level, differential_ratio=diff)
        fields.append(["shift_time", shift])
        return self.path(part, ident), unit(part["cls"], f"{ident}.{self.name}.transmission", fields_body(fields))

    def tank(self, ident, base, key, litres, price, level):
        part = next(p for p in self.stock["linked"] if p["unit"] == f"{base}.{self.name}.tank")
        fields = replaced(part["fields"], name=f'"@@{key}@@"', price=price, unlock=level, fuel_tank_size=litres)
        stock_chassis = [f for f in fields if f[0] == "suitable_for[]"]
        fields = fields + [f for f in self.for_stages(stock_chassis)]
        return self.path(part, ident), unit(part["cls"], f"{ident}.{self.name}.tank", fields_body(fields))

    def stage(self, chassis, stage):
        part = self.chassis[chassis]
        alias, levels = self.t.CHASSIS[chassis]
        air, weight, sway, damping, rotor, price_factor = STAGES[stage]
        ident = f"bu_{alias}_{stage}"
        stock = dict(part["fields"])
        name = stock["name"].strip('"')
        fields = self.for_stages(replaced(
            part["fields"], name=f'"{name} Stage {stage}"', unlock=levels[stage - 1],
            price=int(round(int(stock["price"]) * price_factor, -2))))
        kerb = [f for f in fields if f[0] == "kerb_weight[]"]
        kerb[0][1] = round(float(kerb[0][1]) * weight)
        fields += [["air_resistance", air], ["sway_bar_stiffness", sway]]
        for key, value in (("suspension_damping_factor[]", damping), ("disc_brake[]", "true"),
                           ("brake_rotor_diameter[]", rotor)):
            fields += [[key, value] for _ in kerb]
        # As cabines e escapamentos do jogo não conhecem os chassis Stage, então o aviso parte daqui.
        declared = {v.strip('"') for k, v in fields if k == "conflict_with[]"}
        fields += [["conflict_with[]", f'"{u}"'] for u in self.stock["conflicts"][part["unit"]] if u not in declared]
        return self.path(part, ident), unit(part["cls"], f"{ident}.{self.name}.chassis", fields_body(fields))

    def upgrades(self):
        return dict([self.engine(*e) for e in self.t.ENGINES]
                    + [self.transmission(*t) for t in self.t.TRANSMISSIONS]
                    + [self.tank(*t) for t in self.t.TANKS]
                    + [self.stage(c, s) for c in self.chassis for s in STAGES])

    def linked_copies(self):
        """O jogo liga saias, tanques etc. ao nome exato do chassi, então os Stage precisam de cópias."""
        return {self.copy_files[p["file"]].lstrip("/"):
                unit(p["cls"], self.copies[p["unit"]][0], fields_body(self.for_stages(p["fields"])), p["tail"])
                for p in self.stock["linked"]}


# ------------------------------------------------------------------- mod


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


def unlock_levels(files):
    return {int(n) for text in files.values() for n in re.findall(r"^\tunlock: (\d+)$", text, re.M)}


def package_files():
    tires = dict(tire_file(i, tire, suffix, rr, grip, price, level, axle)
                 for i, tire, suffix, rr, grip, price, front, rear in TIRES
                 for axle, level in (("f", front), ("r", rear)))
    files, levels = dict(tires), set()
    for tables in TRUCKS:
        truck = Truck(tables)
        upgrades = truck.upgrades()
        covered = unlock_levels(upgrades) | unlock_levels(tires)
        gaps = set(range(1, max(covered) + 1)) - covered
        assert not gaps, f"{truck.name}: níveis sem peça nova: {sorted(gaps)}"
        levels |= covered
        for new in (upgrades, truck.linked_copies()):
            assert not files.keys() & new.keys(), "dois arquivos no mesmo caminho"
            files.update(new)
    # Níveis em que o jogo avisa que há peças novas na oficina.
    files["def/vehicle/truck/unlock_levels.better_upgrades.sii"] = unit(
        "unlock_levels", ".levels", [f"level[]: {n}" for n in sorted(levels)])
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
    files = package_files()
    if MOD.exists():
        shutil.rmtree(MOD)
    for name, text in files.items():
        path = MOD / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    for asset in (ROOT / "assets").iterdir():
        shutil.copy(asset, MOD / asset.name)

    PACKAGE.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(PACKAGE, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(p for p in MOD.rglob("*") if p.is_file()):
            z.write(path, path.relative_to(MOD).as_posix())
    print(f"{PACKAGE} pronto, {len(files)} arquivos")


if __name__ == "__main__":
    main()
