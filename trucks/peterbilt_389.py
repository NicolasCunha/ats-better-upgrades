"""Peterbilt 389."""

from trucks.common import eaton, fill, ladder

TRUCK = "peterbilt.389"

FAMILIES = {
    "mx13": ("Paccar MX-13", "mx13_510"),
    "isx": ("Cummins ISX15", "isx15_600"),
    "c15": ("Caterpillar C15", "c15_625"),
}

ENGINES = fill(("mx13", 480), ("mx13", 530), ("isx", 575), ("isx", 625)) + ladder("c15")

TRANSMISSIONS = eaton()

# The game sells no separate tank for this truck: it is part of the chassis.
TANKS = []
