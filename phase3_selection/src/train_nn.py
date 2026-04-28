"""Phase 3 — Alternative architecture cross-check (per Phase 1 §6.4 / Phase 3
CLAUDE.md "Train >=1 alternative architecture").

A small dense neural net (3 hidden layers x 64 units) trained on the 9 BDT
inputs with the SAME train/test split. Reports test AUC; the BDT is the
primary classifier — this is solely a cross-check.

Implementation: scikit-learn MLPClassifier (no PyTorch dependency
required; pixi already has scikit-learn).
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
from rich.logging import RichHandler
from sklearn.metrics import roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p3.train_nn")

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

    X = np.stack([np.asarray(arr[f]) for f in BDT_INPUTS], axis=1).astype(np.float32)
    y = np.asarray(arr["y"]).astype(np.int8)
    w = np.asarray(arr["weight"]).astype(np.float64)
    split = np.asarray(arr["split"]).astype(np.int8)

    # Same balancing scheme as the BDT (events ~ order 1.0 in weight).
    n_sig = float(np.sum(y == 1))
    sw_bg = float(np.sum(w[y == 0]))
    w_train = np.ones_like(w, dtype=np.float64)
    if sw_bg > 0:
        w_train[y == 0] = w[y == 0] * (n_sig / sw_bg)

    is_train = split == 0
    is_test = split == 1
    log.info("Train: %d events, test: %d events",
             int(np.sum(is_train)), int(np.sum(is_test)))

    # Standardize inputs (NNs need this; BDTs don't).
    scaler = StandardScaler()
    Xtr = scaler.fit_transform(X[is_train])
    Xte = scaler.transform(X[is_test])
    ytr, yte = y[is_train], y[is_test]
    wtr, wte = w_train[is_train], w_train[is_test]

    # Small dense network. MLPClassifier doesn't support sample_weight in
    # train; we resample to approximate balanced training (sklearn API limitation).
    # Subsample background to match signal count for the NN.
    rng = np.random.default_rng(7)
    sig_idx_tr = np.where(ytr == 1)[0]
    bg_idx_tr  = np.where(ytr == 0)[0]
    n_sub = min(len(sig_idx_tr), len(bg_idx_tr))
    sig_pick = rng.choice(sig_idx_tr, size=n_sub, replace=False)
    bg_pick  = rng.choice(bg_idx_tr, size=n_sub, replace=False)
    keep = np.concatenate([sig_pick, bg_pick])
    rng.shuffle(keep)
    Xtr_b, ytr_b = Xtr[keep], ytr[keep]

    nn = MLPClassifier(
        hidden_layer_sizes=(64, 64, 64),
        activation="relu",
        solver="adam",
        max_iter=80,
        random_state=42,
        verbose=False,
        early_stopping=True,
        n_iter_no_change=8,
        learning_rate_init=5e-3,
    )
    log.info("Training NN with hidden_layer_sizes=(64, 64, 64), max_iter=80")
    nn.fit(Xtr_b, ytr_b)

    p_te = nn.predict_proba(Xte)[:, 1]
    auc_te = roc_auc_score(yte, p_te, sample_weight=wte)
    log.info("NN test AUC: %.4f", auc_te)

    with (OUT_DIR / "nn_metadata.json").open("w") as fh:
        json.dump({
            "architecture":   "MLP(64, 64, 64) ReLU",
            "auc_test":       float(auc_te),
            "n_train_balanced": int(len(keep)),
            "n_test":         int(np.sum(is_test)),
            "note":           ("Cross-check architecture per Phase 3 CLAUDE.md / "
                               "STRATEGY §6.4. The BDT remains the primary "
                               "classifier."),
        }, fh, indent=2)
    log.info("Wrote outputs/nn_metadata.json")


if __name__ == "__main__":
    main()
