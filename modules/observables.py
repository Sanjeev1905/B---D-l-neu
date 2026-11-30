import numpy as np


def calculate_q2(data, neutrino, pid):
    q2 = {}

    E = data["l_reco_E"] + neutrino["nu_reco_E"]
    px = data["l_reco_px"] + neutrino["nu_reco_px"]
    py = data["l_reco_py"] + neutrino["nu_reco_py"]
    pz = data["l_reco_pz"] + neutrino["nu_reco_pz"]

    q2_reco = E**2 - px**2 - py**2 - pz**2

    valid = neutrino["nu_reco_valid"] & pid["l_identified"]

    q2["q2_reco"] = np.where(valid, q2_reco, np.nan)
    q2["q2_reco_valid"] = valid

    return q2
