import numpy as np

TRACKING_EFFICIENCY = {
    "K": 0.95,
    "pi_D0": 0.95,
    "pi_sl": 0.95,
    "l": 0.98
}

PARTICLES = ["K", "pi_D0", "pi_sl", "l"]


def apply_tracking(acceptance, rng):
    tracking = {}

    for particle in PARTICLES:
        accepted = acceptance[f"{particle}_accepted"]
        efficiency = TRACKING_EFFICIENCY[particle]

        reconstructed = rng.random(len(accepted)) < efficiency
        tracking[f"{particle}_tracked"] = accepted & reconstructed

    return tracking
