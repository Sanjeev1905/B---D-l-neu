import uproot
import numpy as np

from modules.acceptance import apply_acceptance
from modules.tracking import apply_tracking
from modules.pid import apply_pid

INPUT_FILE = "modules/smeared.root"
rng = np.random.default_rng(12345)

with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

acceptance = apply_acceptance(data)
tracking = apply_tracking(acceptance, rng)
pid = apply_pid(tracking, rng)

print("\nParticle identification results:\n")

for particle, identified in pid.items():
    print(f"{particle}: {identified.sum()}/{len(identified)} identified ({identified.mean()*100:.2f}%)")
