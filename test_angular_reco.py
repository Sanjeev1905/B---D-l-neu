import uproot
import numpy as np

from modules.acceptance import apply_acceptance
from modules.tracking import apply_tracking
from modules.pid import apply_pid
from modules.reconstruction import reconstruct_candidates
from modules.neutrino import reconstruct_neutrino
from modules.angular_observables import calculate_angular_observables

INPUT_FILE = "modules/smeared.root"
RNG = np.random.default_rng(42)

# --------------------------------------------------
# 1. Load smeared data
# --------------------------------------------------
with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

n_events = len(data["ctd"])
print(f"Total events: {n_events}")

# --------------------------------------------------
# 2. Detector response
# --------------------------------------------------
acceptance = apply_acceptance(data)
tracking = apply_tracking(acceptance, RNG)
pid = apply_pid(tracking, RNG)

# --------------------------------------------------
# 3. Reconstruct D0 and D*
# --------------------------------------------------
reco = reconstruct_candidates(data, pid)

# --------------------------------------------------
# 4. Reconstruct neutrino (temporary closure method)
# --------------------------------------------------
neutrino = reconstruct_neutrino(data, reco, pid)

# --------------------------------------------------
# 5. Calculate reconstructed angular observables
# --------------------------------------------------
angles = calculate_angular_observables(data, reco, neutrino)

# --------------------------------------------------
# 6. Compare truth and reconstructed observables
# --------------------------------------------------
for name in ["ctd", "ctl", "chi"]:

    truth = data[name]
    predicted = angles[f"{name}_reco"]

    valid = np.isfinite(truth) & np.isfinite(predicted)
    truth_valid = truth[valid]
    reco_valid = predicted[valid]

    if len(truth_valid) == 0:
        print(f"\n{name}: No valid events")
        continue

    residual = reco_valid - truth_valid

    if name == "chi":
        residual = np.arctan2(np.sin(residual), np.cos(residual))
        mean_bias = np.arctan2(np.mean(np.sin(residual)), np.mean(np.cos(residual)))
        mean_abs = np.mean(np.abs(residual))
        correlation = np.sum(np.sin(truth_valid - np.mean(truth_valid)) * np.sin(reco_valid - np.mean(reco_valid))) / np.sqrt(
            np.sum(np.sin(truth_valid - np.mean(truth_valid))**2) *
            np.sum(np.sin(reco_valid - np.mean(reco_valid))**2)
        )
    else:
        mean_bias = np.mean(residual)
        mean_abs = np.mean(np.abs(residual))
        correlation = np.corrcoef(truth_valid, reco_valid)[0, 1]

    print(f"\n{name.upper()} comparison:")
    print(f"Valid events       : {len(truth_valid)}/{n_events}")
    print(f"Mean bias          : {mean_bias:.6f}")
    print(f"Mean absolute error: {mean_abs:.6f}")
    print(f"Residual RMS       : {np.sqrt(np.mean(residual**2)):.6f}")
    print(f"Correlation        : {correlation:.6f}")
