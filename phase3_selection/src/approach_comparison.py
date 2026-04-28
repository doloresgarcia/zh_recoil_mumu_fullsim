"""Phase 3 — Compare cut-based vs BDT selection.

Approach A (cut-based baseline): preselection + 120 < m_recoil < 140 GeV.
  Asimov fit: 1-bin counting (S, B at full L; sigma_ZH/ZH = sqrt(S+B)/S).

Approach B (BDT, primary): preselection + BDT score > threshold,
  Asimov fit: 50-bin m_recoil shape fit on [100, 150] GeV with 2 BDT regions.
  Quick 1-region Asimov: sigma_ZH/ZH = sqrt(sum_b (S_b + B_b)) / sum_b S_b.

The threshold is the one that minimizes Asimov sigma_ZH/ZH on a fine scan.

Outputs:
  outputs/approach_comparison.json — selected approach + numbers.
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
log = logging.getLogger("p3.approach")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"

# m_recoil binning: [100, 150] GeV in 50 × 1 GeV bins ([D8]).
M_REC_LO, M_REC_HI = 100.0, 150.0
N_BINS_MREC = 50

# Final cut window for Approach A.
M_REC_A_LO, M_REC_A_HI = 120.0, 140.0


def asimov_sigma_one_bin(S: float, B: float) -> float:
    """Asimov sigma on signal strength mu = sigma/sigma_SM in a 1-bin counting.

    For Asimov pseudo-data, the stat-only uncertainty on mu is sqrt(1/S^2 / (1/(S+B))) = sqrt((S+B)/S^2)
    (Poisson variance of S+B propagated to mu = (N-B)/S). Equivalently:
        sigma_mu = sqrt(S+B)/S
    """
    if S <= 0:
        return float("inf")
    return float(np.sqrt(S + B) / S)


def asimov_sigma_binned(S: np.ndarray, B: np.ndarray) -> float:
    """Asimov sigma_mu in a binned-likelihood fit (signal strength scaling
    only the signal template). For a Poisson likelihood,

        Var(mu) = 1 / sum_b (S_b^2 / (S_b + B_b))

    so sigma_mu = 1 / sqrt(sum_b S_b^2/(S_b+B_b)). Stat-only.
    """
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
    n = len(arr["y"])
    log.info("Loaded %d events", n)

    y = arr["y"]
    w = arr["weight"]   # = xs * L / sumW per process
    mrec = arr["m_recoil"]
    bdt = arr["bdt_score"]

    # Approach A: cut-based 120 < m_recoil < 140.
    in_A = (mrec > M_REC_A_LO) & (mrec < M_REC_A_HI)
    S_A = float(np.sum(w[(y == 1) & in_A]))
    B_A = float(np.sum(w[(y == 0) & in_A]))
    sigma_A = asimov_sigma_one_bin(S_A, B_A)
    log.info("[Approach A: cut-based] S=%.1f, B=%.1f, sigma_mu=%.5f (%.3f%%)",
             S_A, B_A, sigma_A, 100 * sigma_A)

    # Approach B: BDT score > threshold, fit on m_recoil shape.
    bin_edges = np.linspace(M_REC_LO, M_REC_HI, N_BINS_MREC + 1)
    thresholds = np.linspace(0.5, 0.99, 50)
    best = None
    for thr in thresholds:
        in_B = (bdt >= thr)
        S_B, _ = np.histogram(mrec[(y == 1) & in_B], bins=bin_edges,
                              weights=w[(y == 1) & in_B])
        B_B, _ = np.histogram(mrec[(y == 0) & in_B], bins=bin_edges,
                              weights=w[(y == 0) & in_B])
        sigma_B = asimov_sigma_binned(S_B, B_B)
        if best is None or sigma_B < best["sigma"]:
            best = {"thr": float(thr),
                    "S_total": float(np.sum(S_B)),
                    "B_total": float(np.sum(B_B)),
                    "sigma": sigma_B}
    log.info("[Approach B: BDT, optimized] thr=%.4f, S=%.1f, B=%.1f, "
             "sigma_mu=%.5f (%.3f%%)",
             best["thr"], best["S_total"], best["B_total"],
             best["sigma"], 100 * best["sigma"])

    # Selection rule (STRATEGY §6.4): pick B if AUC>=0.90 AND sigma_B <= 0.9*sigma_A.
    # AUC is in bdt_metadata.json.
    with (OUT_DIR / "bdt_metadata.json").open() as fh:
        meta = json.load(fh)
    auc = meta["auc_test"]
    pick_B = (auc >= 0.90) and (best["sigma"] <= 0.9 * sigma_A)
    selected = "BDT" if pick_B else "cut-based"
    log.info("AUC test = %.4f; rule: AUC >= 0.90 AND sigma_B <= 0.9 * sigma_A",
             auc)
    log.info("Selected approach: %s", selected)

    out = {
        "approach_A_cut_based": {
            "S":             S_A,
            "B":             B_A,
            "sigma_mu":      sigma_A,
            "sigma_pct":     100 * sigma_A,
            "method":        "1-bin Asimov, 120<m_recoil<140",
        },
        "approach_B_bdt": {
            "threshold":     best["thr"],
            "S":             best["S_total"],
            "B":             best["B_total"],
            "sigma_mu":      best["sigma"],
            "sigma_pct":     100 * best["sigma"],
            "method":        f"shape fit on m_recoil [{M_REC_LO},{M_REC_HI}], 50x1 GeV bins",
        },
        "auc_test":         auc,
        "selected":         selected,
        "rule":             "AUC >= 0.90 AND sigma_B <= 0.9 * sigma_A",
    }
    with (OUT_DIR / "approach_comparison.json").open("w") as fh:
        json.dump(out, fh, indent=2)
    log.info("Wrote outputs/approach_comparison.json")


if __name__ == "__main__":
    main()
