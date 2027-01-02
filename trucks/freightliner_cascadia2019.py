"""Freightliner Cascadia 2019."""

from trucks.common import eaton, fill, ladder

TRUCK = "freightliner.cascadia2019"

FAMILIES = {
    "dd13": ("Detroit DD13", "dd13_410"),
    "dd15": ("Detroit DD15", "dd15_505"),
    "dd16": ("Detroit DD16", "dd16_600"),
}

ENGINES = fill(("dd13", 430), ("dd13", 480), ("dd15", 530), ("dd15", 580)) + ladder("dd16")

TRANSMISSIONS = eaton("dt12_oa")

# The game sells no separate tank for this truck: it is part of the chassis.
TANKS = []
