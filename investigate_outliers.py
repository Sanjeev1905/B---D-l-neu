import uproot
import numpy as np

FILE = "modules/angular_results_50k_fixed.root"

with uproot.open(FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

for name in ["q2", "ctd", "ctl", "chi"]:

    truth = data[name]
    reco = data[f"{name}_reco"]

    valid = np.isfinite(truth) & np.isfinite(reco)
    indices = np.where(valid)[0]

    residual = reco[valid] - truth[valid]

    if name == "chi":
        residual = np.arctan2(np.sin(residual), np.cos(residual))

    order = np.argsort(np.abs(residual))[::-1]
    worst = order[:10]

    print(f"\n{'='*65}")
    print(f"{name.upper()} - 10 LARGEST RESIDUALS")
    print("="*65)

    print(f"{'Event':>8} {'Truth':>12} {'Reco':>12} {'Residual':>12} {'D* mass':>12} {'Nu mass2':>12}")

    for i in worst:
        event = indices[i]
        print(f"{event:8d} {truth[event]:12.5f} {reco[event]:12.5f} {residual[i]:12.5f} {data['Dst_reco_mass'][event]:12.5f} {data['nu_reco_mass2'][event]:12.5f}")
