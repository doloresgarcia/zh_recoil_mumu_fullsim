"""Phase 3 — Apply trained BDT to the training tree.

Reads:
  outputs/bdt_model.json     — XGBoost model.
  outputs/training_tree.parquet — flat per-event ntuple.

Writes:
  outputs/training_tree_scored.parquet — same tree + `bdt_score` column.

The BDT score is then used to:
  - define BDT regions (low / high) at the operating-point threshold,
  - fill the m_recoil × BDT-region histograms required by Phase 4a,
  - run the operating-point stability scan,
  - drive the closure test.
"""

from __future__ import annotations

import logging
from pathlib import Path

import awkward as ak
import numpy as np
import xgboost as xgb
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p3.apply_bdt")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"

BDT_INPUTS = [
    "m_mumu", "p_Z", "theta_ll",
    "muon1_p", "muon1_theta", "muon2_p", "muon2_theta",
    "acoplan", "acolin",
]


def main() -> None:
    arrs = np.load(str(OUT_DIR / "training_tree.npz"), allow_pickle=True)
    arr = {k: arrs[k] for k in arrs.files}
    n = len(arr["y"])
    log.info("Loaded %d events", n)

    X = np.stack([np.asarray(arr[f]) for f in BDT_INPUTS], axis=1).astype(np.float32)

    bst = xgb.Booster()
    bst.load_model(str(OUT_DIR / "bdt_model.json"))
    dm = xgb.DMatrix(X, feature_names=BDT_INPUTS)
    bdt_score = bst.predict(dm).astype(np.float32)
    log.info("BDT score: min=%.4f, max=%.4f, mean=%.4f",
             bdt_score.min(), bdt_score.max(), bdt_score.mean())

    arr["bdt_score"] = bdt_score
    out_path = OUT_DIR / "training_tree_scored.npz"
    np.savez(out_path, **arr)
    log.info("Wrote %s", out_path)


if __name__ == "__main__":
    main()
