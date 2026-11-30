import numpy as np

THETA_MIN = np.deg2rad(17)
THETA_MAX = np.deg2rad(150)

PARTICLES = ["K", "pi_D0", "pi_sl", "l"]


def apply_acceptance(data):
    acceptance = {}

    for particle in PARTICLES:
        px = data[f"{particle}_reco_px"]
        py = data[f"{particle}_reco_py"]
        pz = data[f"{particle}_reco_pz"]

        p = np.sqrt(px**2 + py**2 + pz**2)
        theta = np.arccos(np.clip(pz / np.maximum(p, 1e-12), -1, 1))

        acceptance[f"{particle}_accepted"] = (
            (theta > THETA_MIN) & (theta < THETA_MAX)
        )

    return acceptance
