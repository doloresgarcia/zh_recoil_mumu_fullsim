"""Phase 3 — Closure test for [B9] / `conventions/extraction.md` "Required
validation checks #1".

Procedure (STRATEGY §7.4):
  1. Split CLD signal MC 50/50 with a fixed seed (encoded as `closure_half`
     in build_training_tree.py).
  2. Build templates on half A.
  3. Asimov pseudo-data from half B (statistically independent).
  4. Fit the binned likelihood with stat-only nuisances.
  5. Pass criterion: pull = (sigma_extracted - sigma_truth) / sigma_stat < 2.

Implementation: Asimov fit at the operating-point threshold (0.83 paper
or the optimized one). Stat-only model — POI = signal strength mu; no
systematic NPs at this stage (Phase 4a adds them).

The simplest binned likelihood fit with mu as POI:

    mu_hat = sum_b S_b * D_b / (S_b + B_b) / sum_b S_b^2 / (S_b + B_b) ?

Actually, the linear least-squares solution that minimizes
  chi2(mu) = sum_b (D_b - mu*S_b - B_b)^2 / (S_b + B_b)
gives
  mu_hat = sum_b S_b * (D_b - B_b) / (S_b + B_b) / sum_b S_b^2 / (S_b + B_b)

Outputs:
  outputs/closure_test.json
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
log = logging.getLogger("p3.closure")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"

# Use the BDT-optimal threshold from approach_comparison.json.
M_REC_LO, M_REC_HI = 100.0, 150.0
N_BINS_MREC = 50


def main() -> None:
    arrs = np.load(str(OUT_DIR / "training_tree_scored.npz"), allow_pickle=True)
    arr = {k: arrs[k] for k in arrs.files}
    y = arr["y"]; w = arr["weight"]; mrec = arr["m_recoil"]; bdt = arr["bdt_score"]
    half = arr["closure_half"]

    with (OUT_DIR / "approach_comparison.json").open() as fh:
        ap = json.load(fh)
    thr = float(ap["approach_B_bdt"]["threshold"])
    log.info("Using BDT operating point: thr=%.4f", thr)

    bin_edges = np.linspace(M_REC_LO, M_REC_HI, N_BINS_MREC + 1)

    # SIGNAL templates from half A, BG templates from full BG (BG never split).
    sig_mask_A = (y == 1) & (half == 0) & (bdt >= thr)
    sig_mask_B = (y == 1) & (half == 1) & (bdt >= thr)
    bg_mask = (y == 0) & (bdt >= thr)

    # Each half is HALF the signal, so we double the per-event weight to
    # represent the FULL-stat template. This means raw event counts are
    # N_A = sum(sig_mask_A) and the per-bin Poisson variance of the
    # *yield* template S_A (full-luminosity-scaled) is
    #   Var(S_A_b) = (2 * w)^2 * N_raw_A_b = 2 * w * S_A_b
    # for unit-weight (w=1) events; general weights multiply by w.
    # The variance proxy used in the linear-LS fit below should
    # therefore be 2*S_A + B, not S_A + B (fixer iter1 finding B6).
    S_A, _ = np.histogram(mrec[sig_mask_A], bins=bin_edges,
                          weights=w[sig_mask_A] * 2.0)
    S_B, _ = np.histogram(mrec[sig_mask_B], bins=bin_edges,
                          weights=w[sig_mask_B] * 2.0)
    B, _ = np.histogram(mrec[bg_mask], bins=bin_edges,
                        weights=w[bg_mask])
    # Per-event weight scale: at full luminosity, signal events carry
    # weight w_sig per raw event. The half-A doubling means each bin's
    # Poisson variance is 2 * S_A_b (in yield units) plus the BG Poisson
    # variance (which is just B_b in yield units since BG is not split).
    log.info("Templates: S_A=%.0f, S_B=%.0f, B=%.0f",
             np.sum(S_A), np.sum(S_B), np.sum(B))

    # Asimov pseudo-data from half B + full BG (mu_truth = 1).
    D = S_B + B

    # Linear-least-squares fit (stat-only Gaussian approximation).
    # Per-bin variance with the half-A doubling correction:
    #   var_b = 2 * S_A_b + B_b   (signal Poisson variance is doubled
    #                              by the half-stat weighting)
    SB_A = 2.0 * S_A + B
    mask = SB_A > 0
    num = np.sum(S_A[mask] * (D[mask] - B[mask]) / SB_A[mask])
    den = np.sum((S_A[mask] ** 2) / SB_A[mask])
    if den <= 0:
        log.error("zero denominator — closure test failed (no template support)")
        return
    mu_hat = num / den
    sigma_mu = 1.0 / np.sqrt(den)
    pull = (mu_hat - 1.0) / sigma_mu
    log.info("Closure fit: mu_hat=%.5f, sigma_mu=%.5f, pull=%.3f",
             mu_hat, sigma_mu, pull)
    pass_ = abs(pull) < 2.0
    log.info("Closure test pass (|pull| < 2): %s", pass_)

    with (OUT_DIR / "closure_test.json").open("w") as fh:
        json.dump({
            "operating_point":  thr,
            "S_A_total":        float(np.sum(S_A)),
            "S_B_total":        float(np.sum(S_B)),
            "B_total":          float(np.sum(B)),
            "mu_truth":         1.0,
            "mu_hat":           float(mu_hat),
            "sigma_mu":         float(sigma_mu),
            "pull":             float(pull),
            "pass":             bool(pass_),
            "criterion":        "|pull| < 2",
            "note":             ("Half-A templates fitted to half-B + full BG "
                                 "Asimov pseudo-data. mu_truth=1.0. Stat-only."),
            "variance_formula": ("var_b = 2*S_A_b + B_b -- the factor 2 on "
                                 "S_A accounts for the half-statistics "
                                 "weighting (each raw event has weight 2*w "
                                 "to reach full luminosity, so per-bin "
                                 "Poisson variance is 4*N_raw*w^2 = "
                                 "2*S_A_yield); fixer iter1 finding B6."),
        }, fh, indent=2)
    log.info("Wrote outputs/closure_test.json")


if __name__ == "__main__":
    main()
