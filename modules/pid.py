import numpy as np

PID_EFFICIENCY = {
    "K": 0.85,
    "pi_D0": 0.90,
    "pi_sl": 0.90,
    "l": 0.89
}

PARTICLES = ["K", "pi_D0", "pi_sl", "l"]


def apply_pid(tracking, rng):
    pid = {}

    for particle in PARTICLES:
        tracked = tracking[f"{particle}_tracked"]
        efficiency = PID_EFFICIENCY[particle]

        identified = rng.random(len(tracked)) < efficiency
        pid[f"{particle}_identified"] = tracked & identified

    return pid
