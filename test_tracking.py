import uproot
import numpy as np

from modules.acceptance import apply_acceptance
from modules.tracking import apply_tracking

INPUT_FILE = "modules/smeared.root"
rng = np.random.default_rng(12345)

with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

acceptance = apply_acceptance(data)
tracking = apply_tracking(acceptance, rng)

print("\nTracking efficiency results:\n")

for particle, tracked in tracking.items():
    print(f"{particle}: {tracked.sum()}/{len(tracked)} successfully tracked ({tracked.mean()*100:.2f}%)")
