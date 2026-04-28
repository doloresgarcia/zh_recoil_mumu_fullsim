"""Phase 3 — Build the BDT training tree.

Reads per-process snapshot ROOT files emitted by `histmaker_cld.py` and
`histmaker_delphes.py`, applies cross-section weighting (luminosity-
normalized), and writes a single combined training tree as a parquet
file at `phase3_selection/outputs/training_tree.parquet`.

Truth label:
  y = 1  --> signal (wzp6_ee_mumuH_ecm240, CLD)
  y = 0  --> background (all 7 Delphes BG processes)

Per-event weight:
  w = (xs * intLumi / sumOfWeights) * 1.0

A 50/50 train/test split is encoded in a `split` column (0=train, 1=test)
using a fixed seed. The closure split for [B9] (50/50 of CLD signal MC
half_A / half_B for closure) is encoded in `closure_half` (only for signal).

Inputs (the 9 BDT features per STRATEGY §6.3 / FCC Tbl 8) are stored as
named columns; `cthetam` is also written for diagnostic comparisons but
**not** an MVA input ([D6]).
"""

from __future__ import annotations

import logging
from pathlib import Path

import awkward as ak
import numpy as np
import uproot
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p3.build_tree")

REPO_ROOT = Path(__file__).resolve().parents[2]
CLD_DIR = REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_cld"
DELPHES_DIR = REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_delphes"
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SIGNAL_PROCESS = "wzp6_ee_mumuH_ecm240"

# 9 BDT inputs per STRATEGY §6.3 / FCC report Tbl 8.
BDT_INPUTS = [
    "m_mumu", "p_Z", "theta_ll",
    "muon1_p", "muon1_theta", "muon2_p", "muon2_theta",
    "acoplan", "acolin",
]
# Diagnostic columns (not BDT inputs; carried for plots / closure / Phase 4).
DIAG_COLS = ["m_recoil", "dr_mu", "cthetam"]

ALL_COLS = BDT_INPUTS + DIAG_COLS

SEED = 42


def _load_proc(snap_path: Path, hist_path: Path, label: str) -> dict:
    """Load a process snapshot and its scale factor (xs * L / sumOfWeights)."""
    with uproot.open(str(hist_path)) as hf:
        xs = float(hf["crossSection"].member("fVal"))
        L = float(hf["intLumi"].member("fVal"))
        sw = float(hf["sumOfWeights"].member("fVal"))
        nproc = float(hf["eventsProcessed"].member("fVal"))
    scale = xs * L / sw if sw > 0 else 0.0

    if not snap_path.exists():
        log.warning("snapshot missing: %s", snap_path)
        return {}

    with uproot.open(str(snap_path)) as sf:
        if "events" not in sf:
            log.warning("no 'events' tree in %s", snap_path)
            return {}
        arrs = sf["events"].arrays(ALL_COLS, library="np")
    n = len(arrs[ALL_COLS[0]]) if ALL_COLS[0] in arrs else 0

    log.info(
        "  %s [%s]: snapshot=%d, xs=%.6g pb, L=%.3e pb^-1, "
        "sumOfWeights=%g, scale=%.4e, "
        "expected_at_L=%.3e",
        label, snap_path.name, n, xs, L, sw, scale, scale * n,
    )

    arrs["weight"] = np.full(n, scale, dtype=np.float64)
    arrs["proc"] = np.array([snap_path.stem.replace("snapshot_", "")] * n)
    return arrs


def main() -> None:
    rng = np.random.default_rng(SEED)

    rows: list[dict] = []
    # Signal: CLD
    sig_snap = CLD_DIR / f"snapshot_{SIGNAL_PROCESS}.root"
    sig_hist = CLD_DIR / f"{SIGNAL_PROCESS}.root"
    sig = _load_proc(sig_snap, sig_hist, "signal")
    if sig:
        n = len(sig["weight"])
        sig["y"] = np.ones(n, dtype=np.int8)
        # Closure-test split for [B9] — 50/50 on signal only.
        ch = rng.integers(0, 2, size=n).astype(np.int8)
        sig["closure_half"] = ch
        # Train/test split: same seed but separate stream.
        tt = rng.integers(0, 2, size=n).astype(np.int8)
        sig["split"] = tt
        rows.append(sig)

    # Backgrounds: all Delphes processes.
    for snap_path in sorted(DELPHES_DIR.glob("snapshot_*.root")):
        proc = snap_path.stem.replace("snapshot_", "")
        hist_path = DELPHES_DIR / f"{proc}.root"
        if not hist_path.exists():
            log.warning("histogram missing for %s", proc)
            continue
        d = _load_proc(snap_path, hist_path, f"bkg/{proc}")
        if not d:
            continue
        n = len(d["weight"])
        d["y"] = np.zeros(n, dtype=np.int8)
        d["closure_half"] = np.zeros(n, dtype=np.int8)
        d["split"] = rng.integers(0, 2, size=n).astype(np.int8)
        rows.append(d)

    if not rows:
        log.error("no per-process snapshots found; run histmakers first")
        return

    # Concatenate.
    cols = list(rows[0].keys())
    out = {c: np.concatenate([r[c] for r in rows]) for c in cols}
    n_tot = len(out["y"])
    n_sig = int(np.sum(out["y"]))
    n_bg = n_tot - n_sig
    sumw_sig = float(np.sum(out["weight"][out["y"] == 1]))
    sumw_bg = float(np.sum(out["weight"][out["y"] == 0]))

    log.info(
        "Total events: %d (sig=%d, bg=%d); "
        "luminosity-weighted sums: sig=%.3e, bg=%.3e",
        n_tot, n_sig, n_bg, sumw_sig, sumw_bg,
    )

    # Save as NPZ (avoid pyarrow dependency).
    # Per-column dtype-preserving save.
    out_path = OUT_DIR / "training_tree.npz"
    np.savez(out_path, **{c: out[c] for c in cols})
    log.info("Wrote %s (%d events, %d columns)", out_path, n_tot, len(cols))


if __name__ == "__main__":
    main()
