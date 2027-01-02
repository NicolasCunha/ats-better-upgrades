"""Mack Anthem."""

from trucks.common import eaton, fill, ladder

TRUCK = "mack.anthem"

FAMILIES = {
    "mp7": ("Mack MP7", "mp7_395", "C"),
    "mp8": ("Mack MP8", "mp8_505", "C"),
}

ENGINES = fill(("mp7", 425), ("mp8", 475), ("mp8", 535), ("mp8", 580)) + ladder("mp8")

TRANSMISSIONS = eaton("ato2612f_r")

# The game sells no separate tank for this truck: it is part of the chassis.
TANKS = []
