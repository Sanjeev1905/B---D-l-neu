import argparse
import numpy as np
import uproot

# Particle masses in GeV
MASSES = {"K": 0.493677, "pi_D0": 0.13957039, "pi_sl": 0.13957039, "l": 0.1056583755}

# TOY VALUES ONLY: replace with Belle II calibrated resolutions
RESOLUTION = {
    "K":    {"p": 0.005, "theta": 0.001, "phi": 0.001},
    "pi_D0": {"p": 0.005, "theta": 0.001, "phi": 0.001},
    "pi_sl": {"p": 0.005, "theta": 0.001, "phi": 0.001},
    "l":    {"p": 0.005, "theta": 0.001, "phi": 0.001}
}


def smear_particle(data, name, mass, resolution, rng):
    px, py, pz = (data[f"{name}_{v}"] for v in ("px", "py", "pz"))

    p = np.sqrt(px**2 + py**2 + pz**2)
    theta = np.arccos(np.clip(pz / np.maximum(p, 1e-12), -1, 1))
    phi = np.arctan2(py, px)

    p_reco = np.maximum(0, p * (1 + rng.normal(0, resolution["p"], len(p))))
    theta_reco = np.clip(theta + rng.normal(0, resolution["theta"], len(p)), 0, np.pi)
    phi_reco = phi + rng.normal(0, resolution["phi"], len(p))
    phi_reco = np.arctan2(np.sin(phi_reco), np.cos(phi_reco))

    px_reco = p_reco * np.sin(theta_reco) * np.cos(phi_reco)
    py_reco = p_reco * np.sin(theta_reco) * np.sin(phi_reco)
    pz_reco = p_reco * np.cos(theta_reco)
    E_reco = np.sqrt(p_reco**2 + mass**2)

    data.update({
        f"{name}_reco_E": E_reco,
        f"{name}_reco_px": px_reco,
        f"{name}_reco_py": py_reco,
        f"{name}_reco_pz": pz_reco
    })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--input", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("-s", "--seed", type=int, default=12345)
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)

    with uproot.open(args.input) as f:
        tree = f["ntp"]
        data = tree.arrays(library="np", how=dict)

    for name, mass in MASSES.items():
        smear_particle(data, name, mass, RESOLUTION[name], rng)

    with uproot.recreate(args.output) as f:
        f["ntp"] = data

    print(f"Processed {len(data['B_E'])} events")
    print(f"Output saved to: {args.output}")


if __name__ == "__main__":
    main()
