import uproot
import numpy as np
import matplotlib.pyplot as plt
import os

INPUT_FILE = "modules/angular_results_50k_fixed.root"
OUTPUT_DIR = "angular_performance"

os.makedirs(OUTPUT_DIR, exist_ok=True)

with uproot.open(INPUT_FILE) as f:
    data = f["ntp"].arrays(library="np", how=dict)

observables = ["q2", "ctd", "ctl", "chi"]

for name in observables:

    truth = data[name]
    reco = data[f"{name}_reco"]

    valid = np.isfinite(truth) & np.isfinite(reco)
    truth, reco = truth[valid], reco[valid]

    residual = reco - truth

    if name == "chi":
        residual = np.arctan2(np.sin(residual), np.cos(residual))
        bias = np.arctan2(np.mean(np.sin(residual)), np.mean(np.cos(residual)))
    else:
        bias = np.mean(residual)

    mae = np.mean(np.abs(residual))
    rms = np.sqrt(np.mean(residual**2))
    
    print("Absolute residual quantiles:", np.percentile(np.abs(residual), [50, 90, 95, 99, 	 99.9]))

    thresholds = [0.05, 0.10, 0.20] if name in ["ctl", "chi"] else [0.02, 0.05, 0.10]

    for threshold in thresholds:
        count = np.sum(np.abs(residual) > threshold)
        print(f"|Residual| > {threshold:.2f}: {count} ({count/len(residual)*100:.3f}%)")
    
    

    print(f"\n{name.upper()}")
    print(f"Valid events: {len(truth)}")
    print(f"Mean bias: {bias:.6f}")
    print(f"Mean absolute error: {mae:.6f}")
    print(f"Residual RMS: {rms:.6f}")

    # Truth vs reconstructed
    plt.figure(figsize=(7, 6))
    plt.scatter(truth, reco, s=3, alpha=0.3)

    low = min(truth.min(), reco.min())
    high = max(truth.max(), reco.max())

    plt.plot([low, high], [low, high], "r--")
    plt.xlabel(f"Truth {name}")
    plt.ylabel(f"Reconstructed {name}")
    plt.title(f"{name}: Truth vs Reconstructed")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/{name}_scatter.png", dpi=200)
    plt.close()

    # Residual distribution
    plt.figure(figsize=(7, 5))
    plt.hist(residual, bins=100, histtype="step")
    plt.xlabel(f"Reconstructed - Truth ({name})")
    plt.ylabel("Events")
    plt.title(f"{name}: Residual Distribution")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/{name}_residual.png", dpi=200)
    plt.close()

print(f"\nPlots saved in {OUTPUT_DIR}/")
