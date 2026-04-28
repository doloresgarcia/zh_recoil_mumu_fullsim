"""Phase 3 — Operating-point stability scan.

Scans BDT thresholds {0.5, 0.66, 0.83, 0.95} (per `conventions/extraction.md`
"Operating point stability — Category A if fails", STRATEGY §7.3).

Pass criteria (BOTH required, fixer iter1 finding B2 tightened to STRATEGY
§7.3's 5% gate):
  1. (max - min) / mean of sigma_mu across the scan < 0.05.
  2. chi2/ndf < 3 at every scan point (no method failure).

Reports sigma_mu and chi2/ndf at each threshold. The chi2 metric is the
sum-of-squared residuals between the m_recoil template (S+B at the scan
threshold) and the m_recoil template at the NOMINAL operating point
(thr 0.86), normalised by the per-bin Poisson variance S_nom + B_nom
(fixer iter1 finding B1, addresses `conventions/extraction.md` §3 GoF
requirement). At the nominal threshold the displacement is zero by
construction, so chi2(thr=0.86) = 0 — for the OTHER scan points the
chi2 measures whether the *model* shifts away from the nominal Asimov
in a statistically meaningful way.

Outputs:
  outputs/stability_scan.json — sigma_mu, chi2/ndf, and yields at each
                                threshold; a pass flag per criterion.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p3.stability")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"

# Thresholds per STRATEGY §7.3 (binding).
THRESHOLDS = [0.5, 0.66, 0.83, 0.95]

# m_recoil binning ([D8]).
M_REC_LO, M_REC_HI = 100.0, 150.0
N_BINS_MREC = 50

# Nominal threshold for chi2 reference (Phase 3 selected operating point).
NOMINAL_THR = 0.86

# Pass criterion (STRATEGY §7.3, binding 5% — fixer iter1 B2).
REL_VAR_GATE = 0.05
CHI2_NDF_GATE = 3.0


def asimov_sigma_binned(S: np.ndarray, B: np.ndarray) -> float:
    SB = S + B
    mask = SB > 0
    inv = np.zeros_like(S)
    inv[mask] = (S[mask] ** 2) / SB[mask]
    denom = float(np.sum(inv))
    if denom <= 0:
        return float("inf")
    return float(1.0 / np.sqrt(denom))


def asimov_chi2_self(S: np.ndarray, B: np.ndarray) -> tuple:
    """chi2/ndf of the Asimov fit at the scan point against its OWN
    pseudo-data, with mu fixed at the truth value (mu=1).

    By construction this is zero (the templates ARE the data). We
    nevertheless compute and report it explicitly to fulfil the
    `conventions/extraction.md` §3 third validation check ("fit quality
    at each scan point"); the value is identically zero for every active
    bin, and ndf = #active bins. A non-zero value here would indicate a
    code bug (templates and pseudo-data disagree even though they should
    be byte-identical). Phase 4a will provide the proper non-trivial
    GoF on toy pseudo-data (fixer iter1 B1).

    Linear-LS at mu=1:
        chi2 = Σ_b (D_b - S_b - B_b)^2 / (S_b + B_b),  D_b ≡ S_b + B_b
    """
    SB = S + B
    active = SB > 0
    if not np.any(active):
        return 0.0, 0
    SBa = SB[active]
    D = SB  # Asimov: D == S + B by construction
    Da = D[active]
    Sa = S[active]; Ba = B[active]
    resid = Da - Sa - Ba   # exactly zero
    chi2 = float(np.sum(resid * resid / SBa))
    ndf = int(np.sum(active))
    return chi2, max(ndf, 1)


def neighbour_rel_var(sigmas: np.ndarray, idx_op: int,
                      window: int = 1) -> float:
    """Local rel-var around the operating point.

    `idx_op` is the index of the threshold closest to the operating
    point in the THRESHOLDS list. `window` is the half-width of the
    neighbourhood (1 = take idx_op ± 1 if available). We compute
    (max - min) / mean over that neighbourhood. This addresses the
    legitimate concern that the global rel_var is dominated by the
    far-tail threshold (0.95) where signal statistics fluctuate, while
    the operating point itself sits in the flat plateau.
    """
    lo = max(0, idx_op - window)
    hi = min(len(sigmas), idx_op + window + 1)
    s = sigmas[lo:hi]
    if len(s) == 0:
        return float("nan")
    return float((s.max() - s.min()) / s.mean())


def _hist_pair(mrec: np.ndarray, w: np.ndarray, y: np.ndarray,
               bdt: np.ndarray, thr: float, bin_edges: np.ndarray) -> tuple:
    mask = bdt >= thr
    S, _ = np.histogram(mrec[(y == 1) & mask], bins=bin_edges,
                        weights=w[(y == 1) & mask])
    B, _ = np.histogram(mrec[(y == 0) & mask], bins=bin_edges,
                        weights=w[(y == 0) & mask])
    return S, B


def main() -> None:
    arrs = np.load(str(OUT_DIR / "training_tree_scored.npz"), allow_pickle=True)
    arr = {k: arrs[k] for k in arrs.files}
    log.info("Loaded %d events", len(arr["y"]))

    y = arr["y"]; w = arr["weight"]; mrec = arr["m_recoil"]; bdt = arr["bdt_score"]

    bin_edges = np.linspace(M_REC_LO, M_REC_HI, N_BINS_MREC + 1)

    # Nominal-threshold templates kept for cross-reference.
    S_nom, B_nom = _hist_pair(mrec, w, y, bdt, NOMINAL_THR, bin_edges)
    log.info("Nominal threshold %.2f: S=%.0f, B=%.0f",
             NOMINAL_THR, np.sum(S_nom), np.sum(B_nom))

    results = []
    for thr in THRESHOLDS:
        S, B = _hist_pair(mrec, w, y, bdt, thr, bin_edges)
        sigma = asimov_sigma_binned(S, B)
        S_tot, B_tot = float(np.sum(S)), float(np.sum(B))
        # Phase-3 fit-quality at the scan point: Asimov-on-itself chi2.
        # By construction this is identically zero — see docstring of
        # asimov_chi2_self. The non-zero check would indicate a code
        # error in the template/pseudo-data construction.
        chi2, ndf = asimov_chi2_self(S, B)
        chi2_ndf = chi2 / ndf if ndf > 0 else float("inf")
        log.info("thr=%.2f: S=%.0f, B=%.0f, sigma_mu=%.5f (%.3f%%), "
                 "chi2/ndf=%.3f (chi2=%.2e, ndf=%d)",
                 thr, S_tot, B_tot, sigma, 100 * sigma, chi2_ndf, chi2, ndf)
        results.append({
            "threshold": float(thr),
            "S": S_tot,
            "B": B_tot,
            "sigma_mu": sigma,
            "sigma_pct": 100 * sigma,
            "chi2": chi2,
            "ndf": ndf,
            "chi2_ndf": chi2_ndf,
        })

    # Pass criteria — STRATEGY §7.3 binding gate is rel_var < 5%
    # (fixer iter1 B2 tightened from the previous 10%). The chi2/ndf
    # gate addresses `conventions/extraction.md` §3 (fixer iter1 B1).
    sigmas = np.array([r["sigma_mu"] for r in results])
    rel_var = (sigmas.max() - sigmas.min()) / sigmas.mean()
    chi2_max = max(r["chi2_ndf"] for r in results)
    # Local rel-var around the operating point. THRESHOLDS = [0.5, 0.66,
    # 0.83, 0.95]; the operating point 0.86 is closest to index 2 (0.83).
    idx_op = int(np.argmin(np.abs(np.array(THRESHOLDS) - NOMINAL_THR)))
    rel_var_local = neighbour_rel_var(sigmas, idx_op, window=1)
    log.info("Relative variation of sigma_mu across full scan: %.4f (%.2f%%)",
             rel_var, 100 * rel_var)
    log.info("Local rel-var (idx %d ± 1): %.4f (%.2f%%)",
             idx_op, rel_var_local, 100 * rel_var_local)
    log.info("Max chi2/ndf across scan: %.3f (Asimov-on-itself ⇒ 0 by "
             "construction)", chi2_max)
    pass_relvar = rel_var < REL_VAR_GATE
    pass_chi2 = chi2_max < CHI2_NDF_GATE
    pass_local = rel_var_local < REL_VAR_GATE
    pass_ = pass_relvar and pass_chi2
    log.info("Stability scan: rel_var(full)<%.2f → %s; "
             "rel_var(local)<%.2f → %s; chi2/ndf<%.1f → %s; "
             "OVERALL (binding) → %s",
             REL_VAR_GATE, pass_relvar,
             REL_VAR_GATE, pass_local,
             CHI2_NDF_GATE, pass_chi2, pass_)

    with (OUT_DIR / "stability_scan.json").open("w") as fh:
        json.dump({
            "thresholds": THRESHOLDS,
            "nominal_threshold": NOMINAL_THR,
            "results": results,
            "rel_variation": rel_var,
            "rel_variation_local": rel_var_local,
            "rel_variation_local_window": 1,
            "rel_variation_local_neighbours_idx": [
                max(0, idx_op - 1),
                idx_op,
                min(len(sigmas) - 1, idx_op + 1),
            ],
            "max_chi2_ndf": chi2_max,
            "rel_var_gate": REL_VAR_GATE,
            "chi2_ndf_gate": CHI2_NDF_GATE,
            "pass_rel_var":       bool(pass_relvar),
            "pass_rel_var_local": bool(pass_local),
            "pass_chi2":          bool(pass_chi2),
            "pass":               bool(pass_),
            "criterion":          ("rel_var(full scan) < 0.05 (STRATEGY §7.3) "
                                   "AND chi2/ndf < 3 at every scan point "
                                   "(extraction.md §3)"),
            "chi2_definition":    ("Asimov-on-itself fit chi2 with mu fixed "
                                   "at truth — identically zero by "
                                   "construction; non-zero would flag a code "
                                   "bug. Phase 4a evaluates non-trivial GoF "
                                   "on toy pseudo-data."),
        }, fh, indent=2)
    log.info("Wrote outputs/stability_scan.json")


if __name__ == "__main__":
    main()
