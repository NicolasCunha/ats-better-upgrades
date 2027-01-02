# ATS Better Upgrades

American Truck Simulator mod that adds part levels above what the game offers, so you don't have to switch trucks to get more performance. It also retunes XP, fines, wear, suspension and headlights. It only uses brands and parts that already exist in the game.

It covers the 18 trucks sold at the in-game dealers, new or used. The Volvo VNR Electric is left out because it only appears in quick jobs.

## Parts

Every truck gets at least one new part at each level from 1 to 36. The top setup reaches about 250 km/h (155 mph) with 36 t (an estimate, not yet measured in the game).

| International LT | Base game | With the mod |
|---|---|---|
| Cummins X15 Efficiency | 400, 450 and 500 hp | 425 hp |
| Cummins X15 Performance | up to 565 hp | 605 to 1200 hp, in 9 steps |
| International A26 | up to 475 hp | 500, 525 and 575 hp |
| S13 Integrated Powertrain | up to 515 hp | 565 and 615 hp |
| Eaton and T14 transmissions | 2.64 to 3.55 final drive | down to 2.15 (speed) and up to 3.91 (heavy haul) |
| Tank | up to 280 gal | 160 and 240 on the short chassis, 300 on the medium and long |

| Volvo VNL 2025 | Base game | With the mod |
|---|---|---|
| Volvo D13 TC | up to 500 hp | 440 to 1200 hp, in 12 steps |
| I-Shift | 2.17 to 2.79 final drive | down to 2.05 (speed) and up to 3.08 (heavy haul) |
| Tank | up to 275 gal | 200 and 240 (day cab), 225 and 260 (medium), 300 (long) |

| Other trucks | Mod engines | Tallest final drive | Separate tank |
|---|---|---|---|
| Freightliner Cascadia 2019 | Detroit DD13 430 to 480, Detroit DD15 530 to 580, Detroit DD16 650 to 1200 hp | 2.05 | no |
| Freightliner Cascadia 2024 | Detroit DD13 440 to 480, Detroit DD15 530 to 1200 hp | 2.05 | no |
| International 9900i | Cummins ISX15 475 to 1200 hp | 2.15 | up to 300 gal |
| International LoneStar | Cummins ISX15 475 to 575, Cummins X15 Performance 625 to 1200 hp | 2.05 | no |
| Kenworth T680 | Paccar MX-13 480 to 565, Cummins ISX15 625 to 1200 hp | 2.15 | no |
| Kenworth T680 2022 | Paccar MX-13 470 to 1200, Cummins X15 Productivity 650 to 1200 hp | 2.05 | up to 300 gal |
| Kenworth W900 | Paccar MX-13 480 to 530, Cummins ISX15 575 to 625, Caterpillar C15 650 to 1200 hp | 2.15 | up to 260 gal |
| Mack Anthem | Mack MP7 425, Mack MP8 475 to 1200 hp | 2.05 | no |
| Mack Pinnacle | Mack MP8 430 to 1200 hp | 2.05 | up to 300 gal |
| Peterbilt 389 | Paccar MX-13 480 to 530, Cummins ISX15 575 to 625, Caterpillar C15 650 to 1200 hp | 2.15 | no |
| Peterbilt 579 | Paccar MX-13 480 to 565, Cummins ISX15 625 to 1200 hp | 2.15 | no |
| Volvo VNL | Volvo D13 455 to 540, Volvo D16 625 to 1200 hp | 2.05 | no |
| Volvo VNL 2018 | Volvo D13 475 to 1200, Cummins X15 Performance 605 to 1200 hp | 2.05 | up to 300 gal |
| Western Star 49X | Detroit DD13 430 to 480, Detroit DD15 530 to 580, Detroit DD16 650 to 1200 hp | 2.05 | no |
| Western Star 5700XE | Detroit DD13 430 to 480, Detroit DD15 530 to 580, Detroit DD16 650 to 1200 hp | 2.05 | up to 300 gal |
| Western Star 57X | Detroit DD13 430 to 480, Detroit DD15 530 to 580, Detroit DD16 650 to 1200 hp | 2.05 | up to 300 gal |

Where there is no separate tank, it is part of the chassis and keeps the game's capacity.

| All trucks | Base game | With the mod |
|---|---|---|
| Chassis | air resistance 3.0 | Stage 1, 2 and 3 of each chassis, down to 2.4 |
| Tires | rolling resistance 5.5, grip 1.0 | 5 levels, down to 3.5 resistance and up to 1.45 grip |

- Stage chassis also have disc brakes, a lighter front axle and firmer suspension.
- The stronger engines have more engine braking, and the better transmissions shift faster.
- The tires show up on every truck because the game keeps them in a shared folder.
- Each transmission in the mod shows its top gear speed at 2000 rpm in the shop. That is its ceiling with any engine: a stock direct-drive gearbox with a 2.85 final drive tops out at 83 mph, even with 1200 hp.
- On the Western Star 49X, the game's 6 cabins are replaced by themselves plus the Stage chassis.
- Chassis-specific parts from the W900 Tuning DLC don't fit the W900 Stage chassis. Copying them would hand paid content to people who don't own the DLC.
- Base game parts that only fit certain chassis (side skirts, tanks, exhausts) get a copy that fits the Stage chassis.

## Game-wide changes

| Setting | Base game | With the mod |
|---|---|---|
| XP from deliveries, free roam and parking | 1x | 5x |
| Fines | $200 to $3,000 before the level, overspeed and nearby police factors | 3x |
| Wear per km, truck and trailer | 1x | half, for every part (the game has no wear setting per part) |
| Truck speed limiter, when it is on | 65 mph | 155 mph (250 km/h) |
| Headlight range | low 80 to 90, high 180 to 220 | low 1.25x, high and auxiliary lamps 1.5x |
| Suspension | 1x front damping, 0.1 m front travel | 0.6x front damping, 0.15 m front travel, 1.6x sway bar |
| Cabin and driver camera | 0.05 m cabin travel | 0.09 m, with softer damping and less roll |

The suspension values are our own, tuned from the stock files. Brakes only improve with the Stage chassis.

Job pay, fuel, repair prices and collision damage stay as in the base game. The values are in `rules/__init__.py`.

These changes replace `economy_data.sii`, `police_data.sii`, `damage_data.sii`, `game_data.sii`, `physics.sii`, `physics_interior_camera.sii` and the headlight and chassis files of each truck. If another mod changes the same file, only the one higher in the Mod Manager list counts for that file. Turn off other XP and truck physics mods.

## Install

1. Run `python build.py`, which creates `dist/better_upgrades.scs`.
2. Copy the file to `Documents\American Truck Simulator\mod` (the folder appears after you open the game once).
3. Enable the mod in the Mod Manager.

## Develop

- `trucks/<truck>.py`: upgrade tables of each truck.
- `trucks/common.py`: engine and transmission ladders shared by several trucks.
- `trucks/stock/`: summary of the stock parts, created by the tools below.
- `rules/`: game-wide changes and the stock values they start from.
- `build.py`: generates `mod/` and the package. It fails if any level has no new part.

To add another truck, or update one after a new game version:

```
python tools/scs.py "<game folder>/dlc_volvo_vnl2025.scs" extracted
python tools/import_truck.py volvo.vnl2025 extracted
```

After a new game version, also extract `def.scs` and run `python tools/import_rules.py extracted`.

For a new truck, create its table in `trucks/` and add the module to `TRUCKS` in `build.py`. The extracted folder contains SCS files and must not be committed.
