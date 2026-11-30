import uproot
import numpy as np

from modules.acceptance import apply_acceptance
from modules.tracking import apply_tracking
from modules.pid import apply_pid
from modules.reconstruction import reconstruct_candidates
from modules.neutrino import reconstruct_neutrino
from modules.observables import calculate_q2

INPUT_FILE = "modules/smeared.root"
rng = np.random.default_rng(12345)

with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

acceptance = apply_acceptance(data)
tracking = apply_tracking(acceptance, rng)
pid = apply_pid(tracking, rng)
reco = reconstruct_candidates(data, pid)
nu = reconstruct_neutrino(data, reco, pid)

observables = calculate_q2(data, nu, pid)

valid = observables["q2_reco_valid"]
q2_reco = observables["q2_reco"]
q2_truth = data["q2"]

print("\nQ2 reconstruction results:\n")
print(f"Valid events: {valid.sum()}/{len(valid)}")
print(f"Truth q2: {q2_truth[valid]}")
print(f"Reco q2:  {q2_reco[valid]}")

print(f"\nMean truth q2: {np.mean(q2_truth[valid]):.5f} GeV²")
print(f"Mean reco q2:  {np.mean(q2_reco[valid]):.5f} GeV²")
print(f"Mean residual: {np.mean(q2_reco[valid] - q2_truth[valid]):.5f} GeV²")

residual = q2_reco[valid] - q2_truth[valid]

print(f"\nResidual standard deviation: {np.std(residual):.5f} GeV²")
print(f"Residual RMS: {np.sqrt(np.mean(residual**2)):.5f} GeV²")
print(f"Minimum residual: {np.min(residual):.5f} GeV²")
print(f"Maximum residual: {np.max(residual):.5f} GeV²")
