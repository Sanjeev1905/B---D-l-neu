import uproot
import numpy as np

from modules.acceptance import apply_acceptance
from modules.tracking import apply_tracking
from modules.pid import apply_pid
from modules.reconstruction import reconstruct_candidates
from modules.neutrino import reconstruct_neutrino

INPUT_FILE = "modules/smeared.root"
rng = np.random.default_rng(12345)

with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

acceptance = apply_acceptance(data)
tracking = apply_tracking(acceptance, rng)
pid = apply_pid(tracking, rng)

reco = reconstruct_candidates(data, pid)
nu = reconstruct_neutrino(data, reco, pid)

valid = nu["nu_reco_valid"]

print("\nNeutrino reconstruction results:\n")
print(f"Valid neutrinos: {valid.sum()}/{len(valid)}")

for component in ["E", "px", "py", "pz", "p", "mass2"]:
    values = nu[f"nu_reco_{component}"]
    print(f"{component}: {values[valid]}")
