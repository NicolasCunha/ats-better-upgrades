"""International LoneStar."""

from trucks.common import eaton, fill, ladder

TRUCK = "intnational.lonestar"

FAMILIES = {
    "isx": ("Cummins ISX15", "isx15_600"),
    "x15": ("Cummins X15 Performance", "x15_605"),
}

ENGINES = fill(("isx", 475), ("isx", 525), ("isx", 575), ("x15", 625)) + ladder("x15")

TRANSMISSIONS = eaton("eeo18f112c")

# The game sells no separate tank for this truck: it is part of the chassis.
TANKS = []
