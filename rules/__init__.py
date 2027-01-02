"""Game-wide changes: XP, fines, wear, speed limiter, suspension and headlights. The stock values are in stock.json."""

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

# Softer, more alive suspension. file: {field: new value}; the stock value is in the comment.
# Brakes stay as in the game: better ones come only with the Stage chassis.
VALUES = {
    "def/vehicle/physics.sii": {
        "damping_scaling_front_factor": 0.6,  # 1.0
        "damping_scaling_rear_factor": 0.7,  # 0.5
        "damping_scaling_trailer_factor": 0.65,  # 0.5
        "sway_bar_stiffness_factor": 1.6,  # 1.0: less lean in curves, to balance the softer springs
        "fifth_wheel_roll": 2.5,  # 3
        "trailer_joint_roll": 2.5,  # 3
        "cabin_suspension_travel": 0.09,  # 0.05
        "cabin_suspension_damping_factor": 0.75,  # 1.0
        "cabin_sway_bar_factor": 1.15,  # 1.0
        "cabin_max_roll_angle": 1.25,  # 2.25
        "cabin_cog_height_offset": 0.3,  # 0.5
        "bristle_stiffness_lateral_factor": 1.1,  # 1.0: tires respond sooner to the steering
    },
    "def/vehicle/physics_interior_camera.sii": {
        "driver_height_stiffness_factor": 0.65,  # 0.55
        "driver_height_damping_factor": 0.55,  # 0.4
        "driver_pitch_damping_factor": 0.55,  # 0.5
        "pitch_limit_backward": 14.0,  # 8.0
    },
}
FRONT_TRAVEL = 0.15  # front axle suspension travel in meters, on every chassis (stock: 0.1)

# Headlight range: low beam, high beam and the auxiliary lamps.
HEADLIGHTS = {
    "low_beam_range": 1.25, "hi_beam_range": 1.5, "front_beam_range": 1.5, "roof_beam_range": 1.5,
    "front_roof_beam_range": 1.5,
}
