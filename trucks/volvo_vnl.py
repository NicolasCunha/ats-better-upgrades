"""Volvo VNL."""

from trucks.common import eaton, fill, ladder

TRUCK = "volvo.vnl"

FAMILIES = {
    "d13": ("Volvo D13", "d13_475"),
    "d16": ("Volvo D16", "d16_600"),
}

ENGINES = fill(("d13", 455), ("d13", 500), ("d13", 540), ("d16", 625)) + ladder("d16")

TRANSMISSIONS = eaton("ato3112d_r")

# The game sells no separate tank for this truck: it is part of the chassis.
TANKS = []
