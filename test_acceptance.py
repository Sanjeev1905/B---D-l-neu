import uproot
from modules.acceptance import apply_acceptance

with uproot.open("modules/smeared.root") as f:
    data = f["ntp"].arrays(library="np", how=dict)

acceptance = apply_acceptance(data)

for particle, accepted in acceptance.items():
    print(f"{particle}: {accepted.sum()}/{len(accepted)} accepted")
