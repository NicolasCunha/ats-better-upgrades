#!/usr/bin/env python3
"""Generate the mod files in mod/ and the package dist/better_upgrades.scs.

Usage: python build.py
The upgrades of each truck are in trucks/. The tables below apply to all of them.
"""
import json
import re
import shutil
import zipfile
import zlib
from collections import Counter
from pathlib import Path

import rules
from trucks import (
    freightliner_cascadia2019, freightliner_cascadia2024, international_9900i, international_lonestar,
    international_lt, kenworth_t680, kenworth_t680_2022, kenworth_w900, mack_anthem, mack_pinnacle,
    peterbilt_389, peterbilt_579, volvo_vnl, volvo_vnl2018, volvo_vnl2025, westernstar_49x,
    westernstar_5700xe, westernstar_57x,
)

VERSION = "0.6.0"
GAME_VERSION = "1.62.*"
TRUCKS = [
    international_lt, volvo_vnl2025, freightliner_cascadia2019, freightliner_cascadia2024, international_9900i,
    international_lonestar, kenworth_t680, kenworth_t680_2022, kenworth_w900, mack_anthem, mack_pinnacle,
    peterbilt_389, peterbilt_579, volvo_vnl, volvo_vnl2018, westernstar_49x, westernstar_5700xe, westernstar_57x,
]

ROOT = Path(__file__).resolve().parent
MOD = ROOT / "mod"
PACKAGE = ROOT / "dist" / "better_upgrades.scs"

LBFT_TO_NM = 1.35582
HP_TO_KW = 0.7457
NM_RPM_PER_HP = 7127  # hp = Nm * rpm / 7127
MPH_PER_RPM = 39.9 / 336.1355  # at a 1:1 overall ratio with the game's 39.9 inch tire

# From this power up, the engine revs to 2100 rpm and holds its power until there.
HIGH_REV_HP = 900
HIGH_REV = dict(limit=2100, zero=2400, power_to=2050)

# A chassis with an unlock level above this is not sold in the shop.
MAX_LEVEL = 100

# highest stock chassis level -> levels of stages 1, 2 and 3
STAGE_LEVELS = [(9, (8, 16, 26)), (16, (14, 21, 29)), (23, (24, 28, 32)), (MAX_LEVEL, (27, 30, 33))]

# The game uses an air resistance of 3.0 and drum brakes on every chassis.
# air resistance, front axle weight, sway bar, damping, brake rotor (m), price
STAGES = {
    1: (2.8, 0.97, 1.2, 1.1, 0.41, 1.3),
    2: (2.6, 0.94, 1.4, 1.2, 0.43, 1.7),
    3: (2.4, 0.90, 1.6, 1.3, 0.45, 2.3),
}

# The game keeps tires in a shared folder, so they show up on every truck.
# LRR = low rolling resistance, a generic industry term.
# id, game tire, name suffix, rolling resistance (kg/t), grip, front tire price,
# front tire level, rear tire level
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
        assert name.startswith(".") or re.fullmatch(r"[a-z0-9_]{1,12}", token), f"invalid name for the game: {name}"
    lines = "\n".join(line if line.startswith("@include") else "\t" + line if line else "" for line in body)
    end = "".join(f'\n@include "{path}"\n' for path in tail)
    return f"SiiNunit\n{{\n{kind} : {name}\n{{\n{lines}\n}}\n{end}}}\n"


def fields_body(fields):
    """Fields in the stock json format -> .sii lines, with the includes last."""
    return ([f"{k}: {v}" for k, v in fields if k != "@include"]
            + [f'@include "{v}"' for k, v in fields if k == "@include"])


def replaced(fields, **new):
    """Replace the values of existing fields; a value of None removes the field."""
    out = [[k, new[k] if k in new else v] for k, v in fields if new.get(k, v) is not None]
    missing = {k for k, v in new.items() if v is not None} - {k for k, _ in fields}
    assert not missing, f"fields missing from the stock part: {missing}"
    return out


# ---------------------------------------------------------------- engines


def torque_curve(fam, hp, nm):
    """(rpm, torque fraction) curve: a torque plateau, then constant `hp` up to power_to."""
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
    """1850 -> 1@@dg@@850: the game replaces @@dg@@ with the language's digit separator."""
    return f"{value // 1000}@@dg@@{value % 1000:03d}" if value >= 1000 else str(value)


# --------------------------------------------------------------- truck


def front_travel(fields):
    """Copy of the chassis fields with more suspension travel on the first axle."""
    fields = [list(f) for f in fields]
    next(f for f in fields if f[0] == "residual_travel[]")[1] = rules.FRONT_TRAVEL
    return fields


def auto_chassis(chassis):
    """Short name and stage levels of each chassis on sale, derived from the stock parts."""
    table = {}
    for ident, part in chassis.items():
        unlock = int(dict(part["fields"])["unlock"])
        if unlock > MAX_LEVEL:
            continue
        alias = ident.replace("short", "s").replace("long", "l")
        alias = re.sub("_|x|chs", "", alias.replace("sb", "b").replace("_bl", "b"))
        table[ident] = (alias, next(levels for top, levels in STAGE_LEVELS if unlock <= top))
    aliases = [a for a, _ in table.values()]
    assert len(set(aliases)) == len(aliases), f"repeated short names: {sorted(aliases)}"
    return table


def stock_family(label, base, part, suffix=""):
    """Traits of an engine family, copied from the stock engine `base`."""
    f = dict(part["fields"])
    curve = [tuple(float(x) for x in v.strip("()").split(",")) for k, v in part["fields"] if k == "torque_curve[]"]
    limit = int(f["rpm_limit"])
    return dict(
        label=label, suffix=suffix, base=part["unit"], icon=f["icon"].strip('"'), volume=f["volume"],
        idle=f["rpm_idle"], neutral=f.get("rpm_limit_neutral"), limit=limit, zero=max(int(curve[-1][0]), limit + 200),
        peak_from=int(next(r for r, t in curve if t >= 0.99)), power_to=min(limit - 100, 1850),
        low=f["rpm_range_low_gear"].strip("()"), high=f["rpm_range_high_gear"].strip("()"),
        power=f["rpm_range_power"].strip("()"), downshift=f["engine_brake_downshift"],
        brake_range=f.get("rpm_range_engine_brake", "(1400, 2000)").strip("()"),
        adblue=f.get("adblue_consumption"), include=f["@include"],
        refs=[[k, v] for k, v in part["fields"] if k in ("overrides[]", "suitable_for[]")],
    )


class Truck:
    """Generates the parts of a truck from its tables and the stock parts."""

    def __init__(self, tables):
        self.t = tables
        self.name = tables.TRUCK
        self.dir = f"def/vehicle/truck/{self.name}"
        self.stock = json.loads((ROOT / "trucks" / "stock" / f"{self.name}.json").read_text(encoding="utf-8"))
        self.chassis = {self.short(p): p for p in self.stock["chassis"]}
        self.stages = auto_chassis(self.chassis)
        if hasattr(tables, "CHASSIS"):
            assert set(self.chassis) == set(tables.CHASSIS), "the chassis table does not match the game"
            self.stages = tables.CHASSIS
        # stock name -> names that take its place on a Stage chassis
        self.copies = {self.chassis[i]["unit"]: [f"bu_{alias}_{s}.{self.name}.chassis" for s in STAGES]
                       for i, (alias, _) in self.stages.items()}
        self.linked = []
        self.repeated = {n for n, count in Counter(map(self.copy_name, self.stock["linked"])).items() if count > 1}
        for part in self.stock["linked"]:
            if any(k == "suitable_for[]" and v.strip('"') in self.copies for k, v in part["fields"]):
                self.linked.append(part)
                self.copies[part["unit"]] = [self.copy_name(part)]
        names = [n for p in self.linked for n in self.copies[p["unit"]]]
        assert len(set(names)) == len(names), "two copies share a name"
        self.copy_files = {p["file"]: self.copy_path(p) for p in self.linked}
        self.families = {}
        for fam_id, fam in tables.FAMILIES.items():
            if isinstance(fam, tuple):
                fam = stock_family(*fam[:2], self.find("engines", fam[1]), *fam[2:])
            else:
                fam = dict(fam, include=f"/{self.dir}/engine/{fam['sound']}", brake_range="1400, 2000",
                           refs=[["overrides[]", f'"/{self.dir}/accessory/badge/{fam["badge"]}.sii"']])
            self.families[fam_id] = fam

    def find(self, group, ident):
        return next(p for p in self.stock[group] if self.short(p) == ident)

    @staticmethod
    def short(part):
        return part["unit"].split(".")[0]

    def copy_name(self, part):
        ident, rest = part["unit"].split(".", 1)
        if len(ident) > 10:
            ident = ident.replace("_", "")
        name = f"b_{ident[:10]}.{rest}"
        if name in getattr(self, "repeated", ()):
            name = f"b_{ident[:5]}{zlib.crc32(part['unit'].encode()) % 10**5:05d}.{rest}"
        return name

    def copy_path(self, part):
        ident = self.copy_name(part).split(".")[0]
        return f"{part['file'].rsplit('/', 1)[0]}/{ident}.sii"

    def path(self, part, ident):
        return f"{part['file'].rsplit('/', 1)[0]}/{ident}.sii".lstrip("/")

    def for_stages(self, fields):
        """Repoint a stock part to the Stage chassis and to the copies they use."""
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

    def with_stages(self, fields):
        """Keep the stock chassis of a part and add the Stage ones."""
        return fields + self.for_stages([f for f in fields if f[0] == "suitable_for[]" and f[1].strip('"') in self.copies])

    def engine(self, fam_id, hp, lbft, price, level, brake, consumption):
        fam = dict(self.families[fam_id])
        if hp >= HIGH_REV_HP:
            fam.update({k: max(v, fam[k]) for k, v in HIGH_REV.items()})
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
            *([f"rpm_limit_neutral: {fam['neutral']}"] if fam["neutral"] else []),
            f"rpm_range_low_gear: ({fam['low']})",
            f"rpm_range_high_gear: ({fam['high']})",
            f"rpm_range_power: ({fam['power']})",
            f"rpm_range_engine_brake: ({fam['brake_range']})",
            "",
            f"engine_brake: {brake}",
            f"engine_brake_downshift: {fam['downshift']}",
            "engine_brake_positions: 3",
            "",
            f"consumption_coef: {consumption}",
            *([f"adblue_consumption: {fam['adblue']}", "no_adblue_power_limit: 0.6"] if fam["adblue"] else []),
            "",
            f'@include "{fam["include"]}"',
            "",
            *fields_body(self.with_stages(fam["refs"])),
        ]
        return f"{self.dir}/engine/{ident}.sii", unit("accessory_engine_data", f"{ident}.{self.name}.engine", body)

    def transmission(self, ident, base, diff, shift, price, level):
        part = self.find("transmissions", base)
        name = dict(part["fields"])["name"].strip('"')
        fields = replaced(part["fields"], name=f'"{name} {diff}"', price=price, unlock=level, differential_ratio=diff)
        fields.append(["shift_time", shift])
        # Top gear speed at 2000 rpm: the gearbox sets this ceiling whatever the engine.
        last = min(float(v) for k, v in part["fields"] if k.startswith("ratios_forward"))
        fields.append(["info[]", f'"{2000 * MPH_PER_RPM / (diff * last):.0f} mph @ 2@@dg@@000 @@rpm@@"'])
        # A gearbox restricted to certain engines also accepts the mod versions of those engines.
        suited = {v.strip('"') for k, v in fields if k == "suitable_for[]"}
        fields += [["suitable_for[]", f'"bu_{e[0]}_{e[1]}.{self.name}.engine"'] for e in self.t.ENGINES
                   if self.families[e[0]].get("base") in suited]
        return self.path(part, ident), unit(part["cls"], f"{ident}.{self.name}.transmission", fields_body(fields))

    def tank(self, ident, base, key, litres, price, level):
        part = next(p for p in self.stock["linked"] if p["unit"] == f"{base}.{self.name}.tank")
        fields = replaced(part["fields"], name=f'"@@{key}@@"', price=price, unlock=level, fuel_tank_size=litres)
        fields = self.with_stages(fields)
        return self.path(part, ident), unit(part["cls"], f"{ident}.{self.name}.tank", fields_body(fields))

    def stage(self, chassis, stage):
        part = self.chassis[chassis]
        alias, levels = self.stages[chassis]
        air, weight, sway, damping, rotor, price_factor = STAGES[stage]
        ident = f"bu_{alias}_{stage}"
        stock = dict(part["fields"])
        name = stock["name"].strip('"')
        fields = self.for_stages(replaced(
            part["fields"], name=f'"{name} Stage {stage}"', unlock=levels[stage - 1],
            price=int(round(int(stock["price"]) * price_factor, -2))))
        fields = front_travel(fields)
        kerb = [f for f in fields if f[0] == "kerb_weight[]"]
        kerb[0][1] = round(float(kerb[0][1]) * weight)
        fields += [["air_resistance", air], ["sway_bar_stiffness", sway]]
        for key, value in (("suspension_damping_factor[]", damping), ("disc_brake[]", "true"),
                           ("brake_rotor_diameter[]", rotor)):
            fields += [[key, value] for _ in kerb]
        # Stock cabins and exhausts do not know the Stage chassis, so the conflict is declared here.
        declared = {v.strip('"') for k, v in fields if k == "conflict_with[]"}
        fields += [["conflict_with[]", f'"{u}"'] for u in self.stock["conflicts"][part["unit"]] if u not in declared]
        return self.path(part, ident), unit(part["cls"], f"{ident}.{self.name}.chassis", fields_body(fields))

    def upgrades(self):
        return dict([self.engine(*e) for e in self.t.ENGINES]
                    + [self.transmission(*t) for t in self.t.TRANSMISSIONS]
                    + [self.tank(*t) for t in self.t.TANKS]
                    + [self.stage(c, s) for c in self.stages for s in STAGES])

    def stock_chassis(self):
        """The game's own chassis, replaced by themselves with more front suspension travel."""
        return {p["file"].lstrip("/"): unit(p["cls"], p["unit"], fields_body(front_travel(p["fields"])), p["tail"])
                for p in self.stock["chassis"]}

    def linked_copies(self):
        """The game ties side skirts, tanks etc. to the exact chassis name, so Stage chassis need copies."""
        return {self.copy_files[p["file"]].lstrip("/"):
                unit(p["cls"], self.copies[p["unit"]][0], fields_body(self.for_stages(p["fields"])), p["tail"])
                for p in self.linked}

    def head_lights(self):
        """The visible lamps point to these files, so the longer range goes into the stock files themselves."""
        return {p["file"].lstrip("/"): unit(p["cls"], p["unit"], fields_body(
                    [[k, scaled(v, rules.HEADLIGHTS[k]) if k in rules.HEADLIGHTS else v] for k, v in p["fields"]]),
                    p["tail"])
                for p in self.stock["head_lights"]}

    def cabins(self):
        """Cabins tied to certain chassis: the game file is replaced by itself plus the Stage chassis."""
        return {p["file"].lstrip("/"): unit(p["cls"], p["unit"], fields_body(self.with_stages(p["fields"])), p["tail"])
                for p in self.stock["cabins"]}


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


def scaled(value, factor):
    return f"{float(value) * factor:.6g}"


def rule_files():
    """Game-wide settings: the stock files with some values multiplied or replaced."""
    stock = json.loads((ROOT / "rules" / "stock.json").read_text(encoding="utf-8"))
    files = {}
    for name, fields in rules.MULTIPLIERS.items():
        lines = list(stock[name])
        for pattern, factor in fields.items():
            hits = 0
            for i, line in enumerate(lines):
                m = re.fullmatch(rf"(\s*(?:{pattern})\s*:\s*)([\d.e-]+)", line)
                if m:
                    lines[i] = m[1] + scaled(m[m.lastindex], factor)
                    hits += 1
            assert hits, f"{name}: no field matches {pattern}"
        files[name] = "\n".join(lines) + "\n"
    for name, fields in rules.VALUES.items():
        files[name] = "\n".join(stock[name]) + "\n"
        for key, value in fields.items():
            files[name], hits = re.subn(rf"(?m)^(\s*{key}\s*:\s*)\S+$", rf"\g<1>{value}", files[name])
            assert hits == 1, f"{name}: {key} found {hits} times"
    return files


def unlock_levels(files):
    return {int(n) for text in files.values() for n in re.findall(r"^\tunlock: (\d+)$", text, re.M)}


def package_files():
    tires = dict(tire_file(i, tire, suffix, rr, grip, price, level, axle)
                 for i, tire, suffix, rr, grip, price, front, rear in TIRES
                 for axle, level in (("f", front), ("r", rear)))
    files, levels = {**tires, **rule_files()}, set()
    for tables in TRUCKS:
        truck = Truck(tables)
        upgrades = truck.upgrades()
        covered = unlock_levels(upgrades) | unlock_levels(tires)
        gaps = set(range(1, max(covered) + 1)) - covered
        assert not gaps, f"{truck.name}: levels without a new part: {sorted(gaps)}"
        levels |= covered
        for new in (upgrades, truck.linked_copies(), truck.cabins(), truck.head_lights(),
                    truck.stock_chassis()):
            assert not files.keys() & new.keys(), "two files at the same path"
            files.update(new)
    # Levels at which the game announces new parts in the shop.
    files["def/vehicle/truck/unlock_levels.better_upgrades.sii"] = unit(
        "unlock_levels", ".levels", [f"level[]: {n}" for n in sorted(levels)])
    files["manifest.sii"] = unit("mod_package", ".package_name", [
        f'package_version: "{VERSION}"',
        'display_name: "Better Upgrades"',
        'author: "NicolasCunha"',
        'category[]: "tuning_parts"',
        'category[]: "physics"',
        'category[]: "other"',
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
    print(f"{PACKAGE} ready, {len(files)} files")


if __name__ == "__main__":
    main()
