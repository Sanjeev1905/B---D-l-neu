import uproot
import numpy as np

from modules.angular_observables import calculate_angular_observables

INPUT_FILE = "test.root"

with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

# Prepare truth-level momenta using the reconstructed branch names
truth_data = dict(data)

for p in ["pi", "l"]:
    for v in ["E", "px", "py", "pz"]:
        truth_data[f"{p}_reco_{v}"] = data[f"{p}_{v}"]

reco = {}
for particle, source in [("D0", "D"), ("Dst", "Dst")]:
    for v in ["E", "px", "py", "pz"]:
        reco[f"{particle}_reco_{v}"] = data[f"{source}_{v}"]

reco["D0_reco_valid"] = np.ones(len(data["q2"]), dtype=bool)
reco["Dst_reco_valid"] = np.ones(len(data["q2"]), dtype=bool)

neutrino = {}
for v in ["E", "px", "py", "pz"]:
    neutrino[f"nu_reco_{v}"] = data[f"nu_{v}"]

neutrino["nu_reco_valid"] = np.ones(len(data["q2"]), dtype=bool)

# Calculate angles using truth-level four-momenta
angles = calculate_angular_observables(truth_data, reco, neutrino)

# Compare against EvtGen
for name, branch in [("ctd", "ctd"), ("ctl", "ctl"), ("chi", "chi")]:
    truth = data[branch]
    calculated = angles[f"{name}_reco"]

    valid = np.isfinite(truth) & np.isfinite(calculated)

    residual = calculated[valid] - truth[valid]

    if name == "chi":
        residual = np.arctan2(np.sin(residual), np.cos(residual))

    print(f"\n{name.upper()} comparison:")
    print(f"EvtGen:  {truth[valid]}")
    print(f"Python:  {calculated[valid]}")
    print(f"Mean absolute difference: {np.mean(np.abs(residual)):.8f}")
    print(f"Maximum absolute difference: {np.max(np.abs(residual)):.8f}")
    print(f"RMS difference: {np.sqrt(np.mean(residual**2)):.8f}")
