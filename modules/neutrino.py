import numpy as np


def reconstruct_neutrino(data, reconstruction, pid):
    nu = {}

    for component in ["E", "px", "py", "pz"]:
        nu[f"nu_reco_{component}"] = (
            data[f"B_{component}"]
            - reconstruction[f"Dst_reco_{component}"]
            - data[f"l_reco_{component}"]
        )

    px, py, pz = (nu[f"nu_reco_{v}"] for v in ["px", "py", "pz"])
    E = nu["nu_reco_E"]

    nu["nu_reco_p"] = np.sqrt(px**2 + py**2 + pz**2)
    nu["nu_reco_mass2"] = E**2 - nu["nu_reco_p"]**2

    finite = np.ones(len(E), dtype=bool)
    for component in ["E", "px", "py", "pz"]:
        finite &= np.isfinite(nu[f"nu_reco_{component}"])

    nu["nu_reco_valid"] = (
        reconstruction["Dst_reco_valid"]
        & pid["l_identified"]
        & finite
        & (E > 0)
    )

    return nu
