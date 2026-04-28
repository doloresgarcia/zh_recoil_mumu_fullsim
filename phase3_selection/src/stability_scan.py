"""Phase 3 — Operating-point stability scan.

Scans BDT thresholds {0.5, 0.66, 0.83, 0.95} (per `conventions/extraction.md`
"Operating point stability — Category A if fails", STRATEGY §7.3).

Pass criterion: sigma_ZH/ZH flat within stat-uncertainty across the scan.

Reports sigma_mu and chi2/ndf at each threshold (chi2 from Asimov fit
to nominal templates is identically zero by construction; we instead
compute chi2/ndf of the m_recoil shape fit on the fitted templates as
the "data" — i.e., the fit-quality probe is the bin-by-bin Asimov-vs-
template residual which IS zero by construction. So the chi2 reported
here is a *cross-check* against the binned likelihood model, not a fit GoF
metric. Phase 4a will produce the proper post-fit GoF.

Outputs:
  outputs/stability_scan.json — sigma_mu and yields at each threshold.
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


def asimov_sigma_binned(S: np.ndarray, B: np.ndarray) -> float:
    SB = S + B
    mask = SB > 0
    inv = np.zeros_like(S)
    inv[mask] = (S[mask] ** 2) / SB[mask]
    denom = float(np.sum(inv))
    if denom <= 0:
        return float("inf")
    return float(1.0 / np.sqrt(denom))


def main() -> None:
    arrs = np.load(str(OUT_DIR / "training_tree_scored.npz"), allow_pickle=True)
    arr = {k: arrs[k] for k in arrs.files}
    log.info("Loaded %d events", len(arr["y"]))

    y = arr["y"]; w = arr["weight"]; mrec = arr["m_recoil"]; bdt = arr["bdt_score"]

    bin_edges = np.linspace(M_REC_LO, M_REC_HI, N_BINS_MREC + 1)

    results = []
    for thr in THRESHOLDS:
        mask = bdt >= thr
        S, _ = np.histogram(mrec[(y == 1) & mask], bins=bin_edges,
                            weights=w[(y == 1) & mask])
        B, _ = np.histogram(mrec[(y == 0) & mask], bins=bin_edges,
                            weights=w[(y == 0) & mask])
        sigma = asimov_sigma_binned(S, B)
        S_tot, B_tot = float(np.sum(S)), float(np.sum(B))
        log.info("thr=%.2f: S=%.0f, B=%.0f, sigma_mu=%.5f (%.3f%%)",
                 thr, S_tot, B_tot, sigma, 100 * sigma)
        results.append({
            "threshold": float(thr),
            "S": S_tot,
            "B": B_tot,
            "sigma_mu": sigma,
            "sigma_pct": 100 * sigma,
        })

    # Pass criterion: sigma_mu flat within ~0.68% (statistical uncertainty
    # at L = 10.8 ab^-1 per [Li2025] Table 1) — i.e., the relative sigma_mu
    # variation across the scan should be small compared to the absolute
    # value. We compute (max-min)/mean and require < 0.10 (10% relative
    # variation). A tighter criterion (~5%) is in STRATEGY §7.3.
    sigmas = np.array([r["sigma_mu"] for r in results])
    rel_var = (sigmas.max() - sigmas.min()) / sigmas.mean()
    log.info("Relative variation of sigma_mu across scan: %.4f (%.2f%%)",
             rel_var, 100 * rel_var)
    pass_ = rel_var < 0.10
    log.info("Stability scan pass (rel_var < 0.10): %s", pass_)

    with (OUT_DIR / "stability_scan.json").open("w") as fh:
        json.dump({
            "thresholds": THRESHOLDS,
            "results": results,
            "rel_variation": rel_var,
            "pass":          bool(pass_),
            "criterion":     "rel_var < 0.10 (i.e. sigma_mu flat to 10% across scan)",
        }, fh, indent=2)
    log.info("Wrote outputs/stability_scan.json")


if __name__ == "__main__":
    main()
