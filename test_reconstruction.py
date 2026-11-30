import uproot
import numpy as np

from modules.acceptance import apply_acceptance
from modules.tracking import apply_tracking
from modules.pid import apply_pid
from modules.reconstruction import reconstruct_candidates

INPUT_FILE = "modules/smeared.root"
rng = np.random.default_rng(12345)

with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

acceptance = apply_acceptance(data)
tracking = apply_tracking(acceptance, rng)
pid = apply_pid(tracking, rng)

reco = reconstruct_candidates(data, pid)

print("\nReconstruction results:\n")

for name in ["D0", "Dst"]:
    valid = reco[f"{name}_reco_valid"]
    masses = reco[f"{name}_reco_mass"]
    print(f"{name}: {valid.sum()}/{len(valid)} candidates reconstructed")
    print(f"Reconstructed masses: {masses[valid]}")

print("\nTruth masses:")
print("D0:", np.sqrt(data["D_E"]**2 - data["D_px"]**2 - data["D_py"]**2 - data["D_pz"]**2))
print("Dst:", np.sqrt(data["Dst_E"]**2 - data["Dst_px"]**2 - data["Dst_py"]**2 - data["Dst_pz"]**2))
