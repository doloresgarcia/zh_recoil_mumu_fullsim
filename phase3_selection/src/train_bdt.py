"""Phase 3 — Train the XGBoost BDT.

Reads `phase3_selection/outputs/training_tree.parquet` (built by
`build_training_tree.py`) and trains an XGBoost binary classifier on the
9 BDT inputs per STRATEGY §6.3 / FCC report Table 8 / [D8] parity table.

Hyperparameters from FCC report Table 9 p. 37 ([Li2025] §5.1 p. 11):
  n_estimators = 350, learning_rate = 0.20, max_depth = 3,
  subsample = 0.5, gamma = 3, min_child_weight = 10, colsample_bytree = 0.5
These are FIXED before training (anti-fabrication rule): no posterior tuning
to hit a target precision. The set is verbatim from the parity table.

Training/test split: 50/50 fixed seed (the `split` column from
build_training_tree.py).

Outputs:
  outputs/bdt_model.json      — trained XGBoost model
  outputs/bdt_metadata.json   — hyperparameters, AUCs, feature importance,
                                pass/fail vs target AUC >= 0.93 (paper).

Per the executor agent's anti-fabrication checklist: hyperparameters set
once, no re-tuning.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import awkward as ak
import numpy as np
import xgboost as xgb
from rich.logging import RichHandler
from sklearn.metrics import roc_auc_score, roc_curve

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p3.train_bdt")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"

# 9 BDT inputs (STRATEGY §6.3 / FCC Tbl 8). cthetam is NOT included [D6].
BDT_INPUTS = [
    "m_mumu", "p_Z", "theta_ll",
    "muon1_p", "muon1_theta", "muon2_p", "muon2_theta",
    "acoplan", "acolin",
]

# FCC report Tbl 9 hyperparameters (FIXED). [D8] parity table.
HPARAMS = {
    "n_estimators":     350,
    "learning_rate":    0.20,
    "max_depth":        3,
    "subsample":        0.5,
    "gamma":            3,
    "min_child_weight": 10,
    "colsample_bytree": 0.5,
    "objective":        "binary:logistic",
    "eval_metric":      ["error", "logloss", "auc"],
    "tree_method":      "hist",
    "n_jobs":           4,
    "random_state":     42,
}

# Target from [Li2025] §5.1 p. 11 (paper observed AUC = 0.95; target >= 0.93).
TARGET_AUC = 0.93


def main() -> None:
    log.info("Loading training tree from %s", OUT_DIR / "training_tree.npz")
    arrs = np.load(str(OUT_DIR / "training_tree.npz"), allow_pickle=True)
    arr = {k: arrs[k] for k in arrs.files}

    n = len(arr["y"])
    log.info("Total events: %d (sig=%d, bg=%d)",
             n, int(np.sum(arr["y"])), n - int(np.sum(arr["y"])))

    # Build feature matrix.
    X = np.stack([np.asarray(arr[f]) for f in BDT_INPUTS], axis=1).astype(
        np.float32
    )
    y = np.asarray(arr["y"]).astype(np.int8)
    w = np.asarray(arr["weight"]).astype(np.float64)
    split = np.asarray(arr["split"]).astype(np.int8)

    # Train weights: balanced classes so signal isn't drowned by the dominant
    # Z/gamma* background. We re-normalize each class to ITS RAW EVENT COUNT
    # (so each event's weight is order 1.0; XGBoost's `min_child_weight=10`
    # operates on summed-weight thresholds and would never split if weights
    # were 1e-5). Reference: [Li2025] §5.1 uses balanced training.
    # Signal weight = 1.0; background weight = (n_sig / n_bg) * (xs_proc / sum_xs_proc)
    # which preserves the relative cross-section between BG processes.
    n_sig = float(np.sum(y == 1))
    n_bg = float(np.sum(y == 0))
    w_train = np.ones_like(w, dtype=np.float64)
    if n_bg > 0:
        # Background events: relative xs per process * total weight = n_sig
        # i.e. each BG process gets weight proportional to its xs * L / sumW;
        # we then normalize the total BG sumW to n_sig so classes balance.
        bg_idx = (y == 0)
        sw_bg = float(np.sum(w[bg_idx]))
        w_train[bg_idx] = w[bg_idx] * (n_sig / sw_bg) if sw_bg > 0 else 0.0
    log.info("Train-weight sums: sig=%.2f, bg=%.2f",
             float(np.sum(w_train[y == 1])), float(np.sum(w_train[y == 0])))

    is_train = split == 0
    is_test = split == 1
    log.info("Train: %d events, test: %d events",
             int(np.sum(is_train)), int(np.sum(is_test)))

    Xtr, ytr, wtr = X[is_train], y[is_train], w_train[is_train]
    Xte, yte, wte = X[is_test], y[is_test], w_train[is_test]

    # Train.
    log.info("Training XGBoost BDT with hyperparameters: %s",
             json.dumps({k: v for k, v in HPARAMS.items()
                         if k != "eval_metric"}, indent=2))
    clf = xgb.XGBClassifier(**HPARAMS)
    clf.fit(
        Xtr, ytr,
        sample_weight=wtr,
        eval_set=[(Xtr, ytr), (Xte, yte)],
        sample_weight_eval_set=[wtr, wte],
        verbose=False,
    )

    # Evaluate.
    p_tr = clf.predict_proba(Xtr)[:, 1]
    p_te = clf.predict_proba(Xte)[:, 1]
    auc_tr = roc_auc_score(ytr, p_tr, sample_weight=wtr)
    auc_te = roc_auc_score(yte, p_te, sample_weight=wte)
    log.info("AUC: train=%.4f, test=%.4f, target=%.2f",
             auc_tr, auc_te, TARGET_AUC)
    if auc_te < TARGET_AUC:
        log.warning("test AUC %.4f below target %.2f — investigate at review",
                    auc_te, TARGET_AUC)

    # Feature importance.
    fimp = dict(zip(BDT_INPUTS, [float(x) for x in clf.feature_importances_]))
    fimp_sorted = dict(sorted(fimp.items(), key=lambda kv: -kv[1]))
    log.info("Feature importance:")
    for k, v in fimp_sorted.items():
        log.info("  %-15s %.4f", k, v)

    # ROC curves (train and test) for plotting later.
    fpr_tr, tpr_tr, thr_tr = roc_curve(ytr, p_tr, sample_weight=wtr)
    fpr_te, tpr_te, thr_te = roc_curve(yte, p_te, sample_weight=wte)

    # Save model.
    model_path = OUT_DIR / "bdt_model.json"
    clf.get_booster().save_model(str(model_path))
    log.info("Wrote model to %s", model_path)

    # Save evaluation curves as npz for plotting.
    np.savez(
        OUT_DIR / "bdt_curves.npz",
        fpr_tr=fpr_tr, tpr_tr=tpr_tr, thr_tr=thr_tr,
        fpr_te=fpr_te, tpr_te=tpr_te, thr_te=thr_te,
        p_tr=p_tr, p_te=p_te, ytr=ytr, yte=yte, wtr=wtr, wte=wte,
    )
    log.info("Wrote ROC curves and scores to %s", OUT_DIR / "bdt_curves.npz")

    # Metadata.
    meta = {
        "hyperparameters":   HPARAMS,
        "auc_train":         float(auc_tr),
        "auc_test":          float(auc_te),
        "auc_target":        TARGET_AUC,
        "auc_pass":          bool(auc_te >= TARGET_AUC),
        "n_train":           int(np.sum(is_train)),
        "n_test":            int(np.sum(is_test)),
        "feature_importance": fimp_sorted,
        "bdt_inputs":        BDT_INPUTS,
        "seed":              HPARAMS["random_state"],
    }
    meta_path = OUT_DIR / "bdt_metadata.json"
    with meta_path.open("w") as fh:
        json.dump(meta, fh, indent=2)
    log.info("Wrote BDT metadata to %s", meta_path)


if __name__ == "__main__":
    main()
