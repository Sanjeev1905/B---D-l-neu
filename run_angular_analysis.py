import uproot
import numpy as np

from modules.neutrino import reconstruct_neutrino
from modules.observables import calculate_q2
from modules.angular_observables import calculate_angular_observables

INPUT_FILE = "modules/reconstructed_50k.root"
OUTPUT_FILE = "modules/angular_results_50k_fixed.root"

# Load data
with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

n = len(data["ctd"])
print(f"Loaded events: {n}")

assert n == 50000, f"Expected 50000 events, got {n}"

# Prepare reconstruction and PID dictionaries
reco = {k: v for k, v in data.items() if k.startswith(("D0_reco_", "Dst_reco_"))}
pid = {k: v for k, v in data.items() if k.endswith("_identified")}

# Reconstruct neutrino and calculate observables
neutrino = reconstruct_neutrino(data, reco, pid)
q2 = calculate_q2(data, neutrino, pid)
angles = calculate_angular_observables(data, reco, neutrino)

# Combine branches
output = {**data, **neutrino, **q2, **angles}
output = {k: np.asarray(v) for k, v in output.items()}

# Check every branch before writing
for name, values in output.items():
    if values.ndim == 0 or len(values) != n:
        raise ValueError(f"Invalid branch {name}: shape={values.shape}")

print(f"Branches to save: {len(output)}")
print(f"Entries per branch: {n}")

# Explicitly create and fill the ROOT tree
with uproot.recreate(OUTPUT_FILE) as f:
    branch_types = {name: values.dtype for name, values in output.items()}
    tree = f.mktree("ntp", branch_types)
    tree.extend(output)

# Verify output
with uproot.open(OUTPUT_FILE) as f:
    entries = f["ntp"].num_entries
    print(f"\nOutput entries: {entries}")

    assert entries == n, f"Output entry mismatch: {entries}"

print(f"Successfully saved {OUTPUT_FILE}")
