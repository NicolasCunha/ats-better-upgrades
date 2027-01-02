"""Kenworth T680."""

from trucks.common import eaton, fill, ladder

TRUCK = "kenworth.t680"

FAMILIES = {
    "mx13": ("Paccar MX-13", "mx13_510"),
    "isx": ("Cummins ISX15", "isx15_600"),
}

ENGINES = fill(("mx13", 480), ("mx13", 530), ("mx13", 565), ("isx", 625)) + ladder("isx")

TRANSMISSIONS = eaton()

# The game sells no separate tank for this truck: it is part of the chassis.
TANKS = []
