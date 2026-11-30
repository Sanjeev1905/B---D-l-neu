import numpy as np

PARTICLES = ["K", "pi_D0", "pi_sl", "l"]


def add_four_momenta(data, particles, suffix="_reco"):
    return {
        component: sum(data[f"{p}{suffix}_{component}"] for p in particles)
        for component in ["E", "px", "py", "pz"]
    }


def invariant_mass(p4):
    mass2 = p4["E"]**2 - p4["px"]**2 - p4["py"]**2 - p4["pz"]**2
    return np.sqrt(np.maximum(mass2, 0))


def reconstruct_candidates(data, pid):
    d0_valid = pid["K_identified"] & pid["pi_D0_identified"]
    dst_valid = d0_valid & pid["pi_sl_identified"]

    d0 = add_four_momenta(data, ["K", "pi_D0"])
    dst = add_four_momenta(data, ["K", "pi_D0", "pi_sl"])

    result = {}

    for name, p4 in [("D0", d0), ("Dst", dst)]:
        for component, values in p4.items():
            result[f"{name}_reco_{component}"] = np.where(
                d0_valid if name == "D0" else dst_valid,
                values,
                np.nan
            )

        result[f"{name}_reco_mass"] = np.where(
            d0_valid if name == "D0" else dst_valid,
            invariant_mass(p4),
            np.nan
        )

    result["D0_reco_valid"] = d0_valid
    result["Dst_reco_valid"] = dst_valid

    return result
