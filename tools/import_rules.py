#!/usr/bin/env python3
"""Store in rules/stock.json the game-wide settings that the mod changes, without comments.

Usage: python tools/import_rules.py <folder extracted from def.scs with tools/scs.py>
Run it again when a game update changes these files: the mod replaces them as a whole.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["def/economy_data.sii", "def/police_data.sii", "def/damage_data.sii", "def/game_data.sii",
         "def/vehicle/physics.sii", "def/vehicle/physics_interior_camera.sii"]


def clean(text):
    lines = (re.sub(r'("[^"]*")|(#|//).*', lambda m: m[1] or "", raw).rstrip() for raw in text.splitlines())
    return [line for line in lines if line]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    data = {name: clean((source / name).read_text(encoding="utf-8-sig")) for name in FILES}
    out = ROOT / "rules" / "stock.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(data)} files")


if __name__ == "__main__":
    main()
