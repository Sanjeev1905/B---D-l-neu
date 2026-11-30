import uproot
import numpy as np

from modules.acceptance import apply_acceptance
from modules.tracking import apply_tracking
from modules.pid import apply_pid
from modules.reconstruction import reconstruct_candidates

INPUT_FILE = "modules/smeared_50k.root"
OUTPUT_FILE = "modules/reconstructed_50k.root"
SEED = 42

# Load data
with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

n_events = len(data["ctd"])
rng = np.random.default_rng(SEED)

print(f"Processing {n_events} events...")

# Detector response
acceptance = apply_acceptance(data)
tracking = apply_tracking(acceptance, rng)
pid = apply_pid(tracking, rng)

# Candidate reconstruction
reco = reconstruct_candidates(data, pid)

# Combine all branches
output = {**data, **acceptance, **tracking, **pid, **reco}

# Save ROOT file
with uproot.recreate(OUTPUT_FILE) as f:
    f["ntp"] = output

print(f"\nSaved: {OUTPUT_FILE}")
print(f"Total events: {n_events}")

# Print reconstruction efficiencies
for particle in ["K", "piD0", "pi", "l"]:
    for stage, results in [
        ("Acceptance", acceptance),
        ("Tracking", tracking),
        ("PID", pid)
    ]:
        key = f"{particle}_{stage.lower() == 'acceptance' and 'accepted' or stage.lower() == 'tracking' and 'tracked' or 'identified'}"
        if key in results:
            print(f"{particle} {stage}: {np.mean(results[key]):.4f}")

print(f"D0 reconstruction efficiency: {np.mean(reco['D0_reco_valid']):.4f}")
print(f"D* reconstruction efficiency: {np.mean(reco['Dst_reco_valid']):.4f}")
