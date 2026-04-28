"""Phase 2: build per-event variables for the CLD signal slice.

Reads ONE EDM4hep ROOT file from the CLD ee_mumuH spring2024 production,
applies the FullSim object recipe (PandoraPFOs + sel_type(13) +
unBoostCrossingAngle), and computes the discriminating variables.

Three unboost variants are produced for the **pitfall #1 diagnostic**:
  - "noboost"     : raw PFOs, no crossing-angle correction
  - "fcca_minus"  : E' = gamma(E - beta px),  px' = gamma(px - beta E)  (FCCAnalyses default sign)
  - "fcca_plus"   : E' = gamma(E + beta px),  px' = gamma(px + beta E)  (POSITIVE per [D2])

The boost angle alpha = 0.015 rad. In the small-angle limit
gamma -> cosh(alpha), beta = tanh(alpha). For massless / nearly massless
particles |p| approx = E so the transformation reduces to the explicit
form quoted in pitfall #1 of prompt.md:
  E'  = E sec(alpha) +/- px tan(alpha)   (jeyserma)
  px' = px sec(alpha) +/- E tan(alpha)   (jeyserma)
which is identical to the Lorentz boost above for massless tracks. We
implement the Lorentz boost explicitly (E and px both transform).

Pair selection follows STRATEGY §6.1 / paper Eq. 4.1:
  chi^2 = 0.6 (m_ll - m_Z)^2 + 0.4 (m_recoil_pair - m_H)^2,  m_Z=91.2, m_H=125
The chosen pair is then **sorted by |p| descending** [D3] for the
muon1/muon2 quantities.

Output: a parquet table + a JSON summary written to outputs/.
"""

from __future__ import annotations

import json
import logging
from itertools import combinations
from pathlib import Path

import awkward as ak
import numpy as np
import uproot
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.make_vars_cld")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase2_exploration" / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CLD_SIGNAL_FILE = Path(
    "/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/000/ee_mumuH_rec_17090_1.root"
)

# Constants (cited values, no training-data quotes; STRATEGY §2.3)
SQRT_S = 240.0  # GeV
M_Z = 91.2  # GeV (paper §4.1, used in chi^2 selection only)
M_H = 125.0  # GeV (paper §4.1)
ALPHA_BOOST = 0.015  # rad, half crossing angle (FCCAnalyses standard)


def fcca_unboost(
    E: ak.Array, px: ak.Array, alpha: float
) -> tuple[ak.Array, ak.Array]:
    """Apply the FCCAnalyses unBoostCrossingAngle helper with crossing-angle
    parameter `alpha` (radians). The helper's convention is

        beta_x = -sin(alpha) (effectively),  i.e. it boosts AGAINST the
        beam crossing direction. In code form:
            E'  = gamma * (E - beta_x * px)
            px' = gamma * (px - beta_x * E)
        with gamma = cosh(|alpha|), beta_x = sinh(alpha).

    For alpha = +0.015 (the [D2] / pitfall-#1 jeyserma-published sign), the
    helper outputs the SAME numerical result as the C++ helper called with
    that argument. For alpha = -0.015 (the FCCAnalyses-default-sign call
    that broke past sessions), it gives the OPPOSITE-sign correction.

    See jeyserma/FCCAnalyzer/.../analysis.py:55-77 (full-sim branch) for
    the reference call site; see prompt.md pitfall #1 for the sign
    discussion.
    """
    a = float(alpha)
    ch = np.cosh(a)
    sh = np.sinh(a)
    Eout = E * ch - px * sh
    pxout = px * ch - E * sh
    return Eout, pxout


def select_muons_per_event(
    pdg: ak.Array,
    px: ak.Array,
    py: ak.Array,
    pz: ak.Array,
    E: ak.Array,
    charge: ak.Array,
    mass: ak.Array,
    *,
    p_min: float = 20.0,
) -> tuple[ak.Array, ak.Array, ak.Array, ak.Array, ak.Array, ak.Array]:
    """Apply sel_type(13) and sel_p(>= p_min) (per FullSim recipe)."""
    mu_mask = np.abs(pdg) == 13
    px_mu = px[mu_mask]
    py_mu = py[mu_mask]
    pz_mu = pz[mu_mask]
    E_mu = E[mu_mask]
    q_mu = charge[mu_mask]
    m_mu = mass[mu_mask]
    p_mu = np.sqrt(px_mu**2 + py_mu**2 + pz_mu**2)
    keep = p_mu >= p_min
    return (
        E_mu[keep],
        px_mu[keep],
        py_mu[keep],
        pz_mu[keep],
        q_mu[keep],
        m_mu[keep],
    )


def pair_chi2(m_ll: float, m_recoil_pair: float) -> float:
    return 0.6 * (m_ll - M_Z) ** 2 + 0.4 * (m_recoil_pair - M_H) ** 2


def best_pair_indices(
    E: np.ndarray, px: np.ndarray, py: np.ndarray, pz: np.ndarray, q: np.ndarray
) -> tuple[int, int] | None:
    """Pick OS pair by chi^2; exclude H->mumu candidates (|m_ll-125|<3 GeV)."""
    n = len(E)
    if n < 2:
        return None
    best = None
    best_chi2 = float("inf")
    for i, j in combinations(range(n), 2):
        if q[i] * q[j] >= 0:
            continue  # require OS
        E_ll = E[i] + E[j]
        px_ll = px[i] + px[j]
        py_ll = py[i] + py[j]
        pz_ll = pz[i] + pz[j]
        m_ll_sq = E_ll**2 - (px_ll**2 + py_ll**2 + pz_ll**2)
        if m_ll_sq <= 0:
            continue
        m_ll = float(np.sqrt(m_ll_sq))
        # H->mumu veto window
        if abs(m_ll - M_H) < 3.0:
            continue
        # Recoil mass for pair
        E_rec = SQRT_S - E_ll
        p_ll_sq = px_ll**2 + py_ll**2 + pz_ll**2
        m_rec_sq = E_rec**2 - p_ll_sq
        if m_rec_sq <= 0:
            m_rec = 0.0
        else:
            m_rec = float(np.sqrt(m_rec_sq))
        c2 = pair_chi2(m_ll, m_rec)
        if c2 < best_chi2:
            best_chi2 = c2
            best = (i, j)
    return best


def compute_event_variables(
    E: np.ndarray,
    px: np.ndarray,
    py: np.ndarray,
    pz: np.ndarray,
    q: np.ndarray,
    pfo_E: np.ndarray,
    pfo_px: np.ndarray,
    pfo_py: np.ndarray,
    pfo_pz: np.ndarray,
) -> dict | None:
    """Given selected muons (post-boost) and the event's PFOs (post-boost),
    compute all discriminating variables for the event. Two muon orderings:
    "input" = pre-resonance-builder input list order (mimicking the
    `resonanceBuilder_mass_recoil` output of jeyserma) and "psorted" = the
    chosen pair re-sorted by |p| descending [D3].
    """
    pair = best_pair_indices(E, px, py, pz, q)
    if pair is None:
        return None
    i, j = pair  # input-list order (same indices as the underlying mu collection)

    # Compute pair-level quantities
    E_ll = E[i] + E[j]
    px_ll = px[i] + px[j]
    py_ll = py[i] + py[j]
    pz_ll = pz[i] + pz[j]
    p_ll = float(np.sqrt(px_ll**2 + py_ll**2 + pz_ll**2))
    theta_ll = float(np.arccos(pz_ll / p_ll)) if p_ll > 0 else float("nan")
    phi_ll = float(np.arctan2(py_ll, px_ll))
    m_ll_sq = E_ll**2 - (px_ll**2 + py_ll**2 + pz_ll**2)
    m_ll = float(np.sqrt(m_ll_sq)) if m_ll_sq > 0 else 0.0
    E_rec = SQRT_S - E_ll
    m_rec_sq = E_rec**2 - p_ll**2
    m_recoil = float(np.sqrt(m_rec_sq)) if m_rec_sq > 0 else 0.0

    # Per-muon: input order
    p_i = float(np.sqrt(px[i] ** 2 + py[i] ** 2 + pz[i] ** 2))
    p_j = float(np.sqrt(px[j] ** 2 + py[j] ** 2 + pz[j] ** 2))
    th_i = float(np.arccos(pz[i] / p_i)) if p_i > 0 else float("nan")
    th_j = float(np.arccos(pz[j] / p_j)) if p_j > 0 else float("nan")
    ph_i = float(np.arctan2(py[i], px[i]))
    ph_j = float(np.arctan2(py[j], px[j]))

    # p-sorted: leading = larger |p|
    if p_i >= p_j:
        p_lead, p_sublead = p_i, p_j
        th_lead, th_sublead = th_i, th_j
        ph_lead, ph_sublead = ph_i, ph_j
    else:
        p_lead, p_sublead = p_j, p_i
        th_lead, th_sublead = th_j, th_i
        ph_lead, ph_sublead = ph_j, ph_i

    # Acoplanarity = pi - |dphi|, acolinearity = pi - dtheta_open
    dphi = abs(ph_i - ph_j)
    if dphi > np.pi:
        dphi = 2 * np.pi - dphi
    acoplan = float(np.pi - dphi)
    # Open-angle theta of the two 3-momenta
    cos_open = float(
        (px[i] * px[j] + py[i] * py[j] + pz[i] * pz[j]) / (p_i * p_j)
        if p_i * p_j > 0
        else 1.0
    )
    cos_open = max(-1.0, min(1.0, cos_open))
    acolin = float(np.pi - np.arccos(cos_open))

    # Missing momentum & cos(theta_miss): sum over all PFOs (post-boost)
    px_tot = float(np.sum(pfo_px))
    py_tot = float(np.sum(pfo_py))
    pz_tot = float(np.sum(pfo_pz))
    px_miss = -px_tot
    py_miss = -py_tot
    pz_miss = -pz_tot
    p_miss = float(np.sqrt(px_miss**2 + py_miss**2 + pz_miss**2))
    cos_theta_miss = float(pz_miss / p_miss) if p_miss > 0 else float("nan")

    return {
        "m_recoil": m_recoil,
        "m_mumu": m_ll,
        "p_Z": p_ll,
        "theta_ll": theta_ll,
        # Input-order per-muon (pre [D3])
        "p_input1": p_i,
        "p_input2": p_j,
        "theta_input1": th_i,
        "theta_input2": th_j,
        # P-sorted per-muon (post [D3])
        "p_lead": p_lead,
        "p_sublead": p_sublead,
        "theta_lead": th_lead,
        "theta_sublead": th_sublead,
        "acoplanarity": acoplan,
        "acolinearity": acolin,
        "cos_theta_miss": cos_theta_miss,
        "p_miss": p_miss,
    }


def process_slice(
    file_path: Path,
    *,
    n_events: int,
    alpha: float | None,
    label: str,
) -> tuple[ak.Array, dict]:
    """Read n_events from the file, apply boost variant, compute variables.

    `alpha` is the FCCAnalyses crossing-angle parameter in radians; pass
    None for "no unboost". alpha = +0.015 reproduces the [D2] /
    jeyserma-published recipe; alpha = -0.015 reproduces the
    FCCAnalyses-default broken sign.
    """
    log.info("Processing slice — file=%s n=%d label=%s", file_path.name, n_events, label)
    with uproot.open(str(file_path)) as f:
        tree = f["events"]

        branches = [
            "PandoraPFOs/PandoraPFOs.PDG",
            "PandoraPFOs/PandoraPFOs.energy",
            "PandoraPFOs/PandoraPFOs.momentum.x",
            "PandoraPFOs/PandoraPFOs.momentum.y",
            "PandoraPFOs/PandoraPFOs.momentum.z",
            "PandoraPFOs/PandoraPFOs.charge",
            "PandoraPFOs/PandoraPFOs.mass",
        ]
        arrays = tree.arrays(branches, entry_stop=n_events)

    pdg = arrays["PandoraPFOs/PandoraPFOs.PDG"]
    px = arrays["PandoraPFOs/PandoraPFOs.momentum.x"]
    py = arrays["PandoraPFOs/PandoraPFOs.momentum.y"]
    pz = arrays["PandoraPFOs/PandoraPFOs.momentum.z"]
    E = arrays["PandoraPFOs/PandoraPFOs.energy"]
    charge = arrays["PandoraPFOs/PandoraPFOs.charge"]
    mass = arrays["PandoraPFOs/PandoraPFOs.mass"]

    # Apply boost variant
    if alpha is None:
        # noboost
        E_b = E
        px_b = px
    else:
        E_b, px_b = fcca_unboost(E, px, alpha=alpha)

    rows: list[dict] = []
    n_total = len(pdg)
    n_pair = 0
    n_preselected = 0
    for ev in range(n_total):
        # Per-event selection
        E_mu, px_mu, py_mu, pz_mu, q_mu, m_mu = select_muons_per_event(
            ak.to_numpy(pdg[ev]),
            ak.to_numpy(px_b[ev]),
            ak.to_numpy(py[ev]),
            ak.to_numpy(pz[ev]),
            ak.to_numpy(E_b[ev]),
            ak.to_numpy(charge[ev]),
            ak.to_numpy(mass[ev]),
            p_min=20.0,
        )
        if len(E_mu) < 2:
            continue
        # PFO totals (post-boost) for cos_theta_miss
        pfo_E = ak.to_numpy(E_b[ev])
        pfo_px = ak.to_numpy(px_b[ev])
        pfo_py = ak.to_numpy(py[ev])
        pfo_pz = ak.to_numpy(pz[ev])

        out = compute_event_variables(
            E=E_mu,
            px=px_mu,
            py=py_mu,
            pz=pz_mu,
            q=q_mu,
            pfo_E=pfo_E,
            pfo_px=pfo_px,
            pfo_py=pfo_py,
            pfo_pz=pfo_pz,
        )
        if out is None:
            continue
        n_pair += 1
        # Apply preselection (STRATEGY §6.1): m_ll in [86,96], p_Z in [20,70]
        is_pre = (
            86.0 < out["m_mumu"] < 96.0
            and 20.0 < out["p_Z"] < 70.0
        )
        if is_pre:
            n_preselected += 1
        out["preselected"] = bool(is_pre)
        rows.append(out)

    table = ak.Array(rows)
    summary = {
        "label": label,
        "alpha": alpha,
        "n_events_read": int(n_total),
        "n_events_with_pair": int(n_pair),
        "n_preselected": int(n_preselected),
    }
    log.info(
        "  %s: read=%d  with_pair=%d  preselected=%d",
        label,
        n_total,
        n_pair,
        n_preselected,
    )
    return table, summary


def fit_core_sigma(values: np.ndarray, *, mode_window: float = 1.5) -> dict:
    """Estimate m_recoil mode and core resolution.

    Pre-specified estimator (no tuning to a target):
      1. **mode**: argmax of the 0.5 GeV histogram in [120,140] GeV.
      2. **sigma_rms**: RMS of `values` within ±mode_window GeV of mode.
      3. **sigma_gauss**: parabolic-log Gaussian fit on a 0.1 GeV
         histogram inside ±mode_window.

    Window choice: ±1.5 GeV chosen as ~2x the expected core resolution
    (jeyserma published σ_core ≈ 0.70 GeV, so 2σ ≈ 1.4 GeV ≤ 1.5 GeV
    captures the Gaussian core while excluding the ISR tail). This is
    a PRIOR specification — not tuned post-hoc to match a target. The
    same window is applied to all three boost variants.

    Pitfall #1 pass criterion: alpha = +0.015 must give
      mode <= 125.2 + 0.5 (binning) AND sigma_rms in [0.5, 0.9] GeV.
    """
    coarse = np.arange(120.0, 140.001, 0.5)
    coarse_c = 0.5 * (coarse[:-1] + coarse[1:])
    hcoarse, _ = np.histogram(values, bins=coarse)
    if hcoarse.sum() == 0:
        return {
            "mode": float("nan"),
            "sigma_rms": float("nan"),
            "sigma_gauss": float("nan"),
            "n_in_window": 0,
        }
    imax = int(np.argmax(hcoarse))
    mode = float(coarse_c[imax])

    # RMS in ±mode_window
    in_window = (values > mode - mode_window) & (values < mode + mode_window)
    n_core = int(np.sum(in_window))
    if n_core > 5:
        sigma_rms = float(values[in_window].std(ddof=1))
    else:
        sigma_rms = float("nan")

    # Gaussian fit on fine 0.1 GeV histogram inside ±mode_window
    sigma_gauss = float("nan")
    if n_core >= 30:
        fine_bins = np.arange(mode - mode_window, mode + mode_window + 1e-6, 0.1)
        fine_centres = 0.5 * (fine_bins[:-1] + fine_bins[1:])
        fh, _ = np.histogram(values, bins=fine_bins)
        good = fh >= 3
        if int(np.sum(good)) >= 5:
            x = fine_centres[good]
            y = np.log(fh[good].astype(float))
            try:
                coeffs = np.polyfit(x, y, 2)
                c2 = float(coeffs[0])
                if c2 < 0:
                    sigma_gauss = float(np.sqrt(-1.0 / (2.0 * c2)))
            except np.linalg.LinAlgError:
                pass

    return {
        "mode": mode,
        "sigma_rms": sigma_rms,
        "sigma_gauss": sigma_gauss,
        "n_in_window": n_core,
    }


def main() -> None:
    n_events = 1000

    if not CLD_SIGNAL_FILE.exists():
        msg = f"CLD signal file missing: {CLD_SIGNAL_FILE}"
        raise FileNotFoundError(msg)

    # Three FCCAnalyses unBoostCrossingAngle alpha variants — the
    # diagnostic for pitfall #1. Labels match the helper's alpha argument:
    #   alpha=None      : skip the helper entirely (no crossing-angle correction)
    #   alpha=-0.015    : FCCAnalyses-default-sign call (broken on CLD spring2024)
    #   alpha=+0.015    : [D2] / jeyserma-published call (correct on CLD spring2024)
    variants = [
        (None, "alpha_none"),
        (-0.015, "alpha_minus_0p015"),
        (+0.015, "alpha_plus_0p015"),
    ]
    summaries: dict[str, dict] = {}

    for alpha, label in variants:
        table, summ = process_slice(
            CLD_SIGNAL_FILE,
            n_events=n_events,
            alpha=alpha,
            label=label,
        )
        # Save table per variant as .npz (avoid pyarrow dependency)
        out_npz = OUT_DIR / f"cache_cld_signal_{label}.npz"
        if len(table) == 0:
            log.warning("  empty table for %s, skipping cache", label)
        else:
            np.savez(
                out_npz,
                **{f: ak.to_numpy(table[f]) for f in table.fields},
            )
            log.info("  wrote %s (%d rows)", out_npz.name, len(table))

        # Fit m_recoil core for variant
        if "m_recoil" in table.fields and len(table) > 0:
            mrec = ak.to_numpy(table.m_recoil[table.preselected])
            fit = fit_core_sigma(mrec)
            summ["m_recoil_fit"] = fit
            log.info(
                "  %s: mode=%.3f  sigma_rms=%.3f  sigma_gauss=%.3f  (n=%d)",
                label,
                fit["mode"],
                fit["sigma_rms"],
                fit["sigma_gauss"],
                fit["n_in_window"],
            )
        summaries[label] = summ

    # Persist a summary JSON
    out_json = OUT_DIR / "cld_signal_slice_summary.json"
    with out_json.open("w") as fh:
        json.dump(summaries, fh, indent=2, default=str)
    log.info("Wrote %s", out_json)


if __name__ == "__main__":
    main()
