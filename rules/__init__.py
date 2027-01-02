"""Game-wide changes: XP, fines, wear, speed limiter and headlights. The stock values are in stock.json."""

XP = 5  # XP earned; the penalty for damaged cargo grows with it, so the balance stays the same
FINES = 3
WEAR = 0.5  # wear per km, truck and trailer; the game has no wear setting per part
SPEED_LIMITER = 250  # km/h, used when the limiter is on in the gameplay options (stock: 65 mph)

# file: {field pattern: multiplier}
MULTIPLIERS = {
    "def/economy_data.sii": {r"exp_(cargo_delivery|free_roam|park_\w+|damaged_cargo)": XP},
    "def/police_data.sii": {r"fine_amounts\[\d+\]": FINES},
    "def/damage_data.sii": {r"\w+_wear(_unfixable)?": WEAR},
    "def/game_data.sii": {r"truck_speed_limit": SPEED_LIMITER / 104.607},
}

# Headlight range: low beam, high beam and the auxiliary lamps.
HEADLIGHTS = {
    "low_beam_range": 1.25, "hi_beam_range": 1.5, "front_beam_range": 1.5, "roof_beam_range": 1.5,
    "front_roof_beam_range": 1.5,
}
