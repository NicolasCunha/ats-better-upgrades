#!/usr/bin/env python3
"""Summarize in trucks/stock/<truck>.json what the generator needs to know about the stock parts.

Usage: python tools/import_truck.py <truck, e.g. volvo.vnl2025> <folder extracted with tools/scs.py>...
Leave out paid parts DLCs (e.g. dlc_w900_tuning): the mod would distribute copies of them.
Run it again when a game update changes the truck.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def parse(path, game_dir):
    """Read a part .sii: class, unit name, fields in order and trailing includes."""
    text = path.read_text(encoding="utf-8-sig")
    unit, fields, tail, closed = None, [], [], False
    for raw in text.splitlines():
        line = re.sub(r'("[^"]*")|(#|//).*', lambda m: m[1] or "", raw).strip()
        head = re.match(r"(accessory_\w+)\s*:\s*(\S+)", line)
        if head:
            unit = head.groups()
        elif unit and line.startswith("}"):
            closed = True
        elif line.startswith("@include"):
            target = line.split('"')[1]
            if not target.startswith("/"):
                target = "/" + (path.parent / target).relative_to(game_dir).as_posix()
            (tail if closed else fields).append(target if closed else ["@include", target])
        elif unit and not closed and ":" in line:
            key, value = line.split(":", 1)
            fields.append([key.strip(), value.strip()])
    return unit and dict(cls=unit[0], unit=unit[1], fields=fields, tail=tail,
                         file="/" + path.relative_to(game_dir).as_posix())


def values(part, key):
    return [v.strip('"') for k, v in part["fields"] if k.split("[")[0] == key]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    truck, game_dirs = sys.argv[1], [Path(a).resolve() for a in sys.argv[2:]]
    parts = [p for d in game_dirs for f in sorted((d / "def/vehicle/truck" / truck).rglob("*.sii"))
             if (p := parse(f, d))]
    chassis = [p for p in parts if p["cls"] == "accessory_chassis_data"]
    names = {p["unit"] for p in chassis}

    # Parts that only fit certain chassis and, in turn, parts that only fit those parts.
    # Cabins are kept apart: paint jobs, interiors and accessories from other DLCs point to them.
    linked, targets = [], set(names)
    while True:
        new = [p for p in parts if p not in linked and p not in chassis
               and p["cls"] != "accessory_cabin_data" and targets & set(values(p, "suitable_for"))]
        if not new:
            break
        linked += new
        targets |= {p["unit"] for p in new}

    data = dict(
        truck=truck,
        chassis=chassis,
        linked=linked,
        cabins=[p for p in parts if p["cls"] == "accessory_cabin_data" and names & set(values(p, "suitable_for"))],
        head_lights=[p for p in parts if p["cls"] == "accessory_head_lights_data"],
        engines=[p for p in parts if p["cls"] == "accessory_engine_data"],
        transmissions=[p for p in parts if p["cls"] == "accessory_transmission_data"],
        # chassis -> parts that declare a conflict with it
        conflicts={n: [p["unit"] for p in parts if n in values(p, "conflict_with")] for n in sorted(names)},
    )
    out = ROOT / "trucks" / "stock" / f"{truck}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(chassis)} chassis, {len(linked)} linked parts")


if __name__ == "__main__":
    main()
