import numpy as np


def make_p4(data, prefix):
    return np.column_stack([
        data[f"{prefix}_E"],
        data[f"{prefix}_px"],
        data[f"{prefix}_py"],
        data[f"{prefix}_pz"]
    ])


def boost_to_rest(p4, frame):
    """Boost four-momenta into the rest frame of frame."""

    p4 = np.asarray(p4, dtype=float)
    frame = np.asarray(frame, dtype=float)

    result = np.full_like(p4, np.nan)

    finite = np.all(np.isfinite(p4), axis=1) & np.all(np.isfinite(frame), axis=1)
    good_energy = frame[:, 0] > 0

    beta = np.zeros_like(frame[:, 1:])
    np.divide(frame[:, 1:], frame[:, 0:1], out=beta, where=good_energy[:, None])

    b2 = np.sum(beta**2, axis=1)
    valid = finite & good_energy & (b2 < 1.0 - 1e-12)

    if not np.any(valid):
        return result

    gamma = 1.0 / np.sqrt(1.0 - b2[valid])
    bp = np.sum(beta[valid] * p4[valid, 1:], axis=1)

    factor = (
        (gamma - 1.0) * bp / b2[valid]
        - gamma * p4[valid, 0]
    )

    zero_beta = b2[valid] < 1e-12
    factor[zero_beta] = -gamma[zero_beta] * p4[valid, 0][zero_beta]

    result[valid, 0] = gamma * (p4[valid, 0] - bp)
    result[valid, 1:] = p4[valid, 1:] + factor[:, None] * beta[valid]

    return result


def cos_angle(a, b):
    """Calculate cosine only when both directions are well-defined."""

    dot = np.sum(a * b, axis=1)
    norm_a = np.linalg.norm(a, axis=1)
    norm_b = np.linalg.norm(b, axis=1)

    norm = norm_a * norm_b
    valid = (
        np.all(np.isfinite(a), axis=1)
        & np.all(np.isfinite(b), axis=1)
        & (norm > 1e-12)
    )

    result = np.full(len(a), np.nan)
    result[valid] = np.clip(dot[valid] / norm[valid], -1, 1)

    return result


def calculate_angular_observables(data, reco, neutrino):

    B = make_p4(data, "B")
    D0 = make_p4(reco, "D0_reco")
    Dst = make_p4(reco, "Dst_reco")
    pi = make_p4(data, "pi_reco")
    lepton = make_p4(data, "l_reco")
    nu = make_p4(neutrino, "nu_reco")

    base_valid = (
        reco["D0_reco_valid"]
        & reco["Dst_reco_valid"]
        & neutrino["nu_reco_valid"]
    )

    # --------------------------------------------------
    # 1. cos(theta_D): D0 direction in D* rest frame
    # --------------------------------------------------

    D0_dst = boost_to_rest(D0, Dst)
    B_dst = boost_to_rest(B, Dst)

    ctd = cos_angle(D0_dst[:, 1:], -B_dst[:, 1:])
    ctd_valid = base_valid & np.isfinite(ctd)

    # --------------------------------------------------
    # 2. cos(theta_l): lepton direction in q rest frame
    # --------------------------------------------------

    q = lepton + nu

    lepton_q = boost_to_rest(lepton, q)
    B_q = boost_to_rest(B, q)

    ctl = cos_angle(lepton_q[:, 1:], -B_q[:, 1:])
    ctl_valid = base_valid & np.isfinite(ctl)

    # --------------------------------------------------
    # 3. chi: angle between decay planes in B rest frame
    # --------------------------------------------------

    D0_B = boost_to_rest(D0, B)
    pi_B = boost_to_rest(pi, B)
    lepton_B = boost_to_rest(lepton, B)
    nu_B = boost_to_rest(nu, B)
    Dst_B = boost_to_rest(Dst, B)

    n_D = np.cross(D0_B[:, 1:], pi_B[:, 1:])
    n_l = np.cross(lepton_B[:, 1:], nu_B[:, 1:])

    axis = Dst_B[:, 1:]

    norm_D = np.linalg.norm(n_D, axis=1)
    norm_l = np.linalg.norm(n_l, axis=1)
    norm_axis = np.linalg.norm(axis, axis=1)

    chi_valid = (
        base_valid
        & np.all(np.isfinite(n_D), axis=1)
        & np.all(np.isfinite(n_l), axis=1)
        & np.all(np.isfinite(axis), axis=1)
        & (norm_D > 1e-12)
        & (norm_l > 1e-12)
        & (norm_axis > 1e-12)
    )

    axis_unit = np.zeros_like(axis)
    axis_unit[chi_valid] = axis[chi_valid] / norm_axis[chi_valid, None]

    chi = np.full(len(B), np.nan)

    numerator = np.sum(
        axis_unit * np.cross(n_D, n_l), axis=1
    )

    denominator = np.sum(n_D * n_l, axis=1)

    chi[chi_valid] = np.arctan2(
        numerator[chi_valid],
        denominator[chi_valid]
    )

    chi[chi_valid] = np.mod(
        chi[chi_valid] + np.pi,
        2 * np.pi
    )

    return {
        "ctd_reco": np.where(ctd_valid, ctd, np.nan),
        "ctl_reco": np.where(ctl_valid, ctl, np.nan),
        "chi_reco": chi,
        "ctd_reco_valid": ctd_valid,
        "ctl_reco_valid": ctl_valid,
        "chi_reco_valid": chi_valid,
        "angular_reco_valid": ctd_valid & ctl_valid & chi_valid
    }
