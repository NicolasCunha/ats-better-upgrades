#!/usr/bin/env python3
"""Resume em trucks/stock/<caminhão>.json o que o gerador precisa saber das peças de fábrica.

Uso: python tools/import_truck.py <caminhão, ex.: volvo.vnl2025> <pasta extraída com tools/scs.py>...
Não inclua DLCs pagas de peças (ex.: dlc_w900_tuning): o mod distribuiria cópias delas.
Rode de novo quando uma atualização do jogo mudar o caminhão.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def parse(path, game_dir):
    """Lê um .sii de peça: classe, nome da unidade, campos em ordem e includes finais."""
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

    # Peças que só servem em certos chassis e, em cadeia, as que só servem nessas peças.
    # As cabines ficam fora: pinturas, interiores e acessórios de outras DLCs apontam para elas.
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
        engines=[p for p in parts if p["cls"] == "accessory_engine_data"],
        transmissions=[p for p in parts if p["cls"] == "accessory_transmission_data"],
        # chassi -> peças que se declaram incompatíveis com ele
        conflicts={n: [p["unit"] for p in parts if n in values(p, "conflict_with")] for n in sorted(names)},
    )
    out = ROOT / "trucks" / "stock" / f"{truck}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(chassis)} chassis, {len(linked)} peças ligadas a eles")


if __name__ == "__main__":
    main()
