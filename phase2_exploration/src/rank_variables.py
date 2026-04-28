"""Phase 2: rank discriminating variables by ROC AUC (signal vs each bkg).

Loads the slice caches, applies the m_mumu and p_Z preselection (so the
ranking is apples-to-apples with the analysis), then computes AUC for
each candidate variable in {m_recoil, m_mumu, p_Z, p_lead, p_sublead,
theta_lead, theta_sublead, acoplanarity, acolinearity, |cos_theta_miss|}.

Note: cos_theta_miss is included for diagnostic ranking only — by [D6]
it is NOT used in cuts or BDT. The ranking shows the cost of [D6].

Output: outputs/auc_ranking.json + a CSV-like summary log line per variable.

Phase 2 is allowed to run AUC on a 1000-event slice (Phase 2 CLAUDE.md
explicitly permits this). Phase 3 will redo this on the full BDT
training sample.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
from rich.logging import RichHandler
from sklearn.metrics import roc_auc_score

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.rank")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase2_exploration" / "outputs"

SIGNAL_NPZ = OUT_DIR / "cache_cld_signal_alpha_plus_0p015.npz"

BACKGROUNDS = {
    "Z_to_mumu": OUT_DIR / "cache_delphes_wzp6_ee_mumu_ecm240.npz",
    "WW": OUT_DIR / "cache_delphes_p8_ee_WW_ecm240.npz",
    "ZZ": OUT_DIR / "cache_delphes_p8_ee_ZZ_ecm240.npz",
}

VARS = [
    "m_recoil",
    "m_mumu",
    "p_Z",
    "p_lead",
    "p_sublead",
    "theta_lead",
    "theta_sublead",
    "acoplanarity",
    "acolinearity",
    "cos_theta_miss",  # diagnostic only [D6]
]


def load_preselected(path: Path) -> dict:
    if not path.exists():
        return {}
    d = np.load(path)
    pre = d["preselected"].astype(bool)
    return {k: d[k][pre] for k in d.files}


def main() -> None:
    sig = load_preselected(SIGNAL_NPZ)
    if not sig:
        log.error("No signal slice; cannot rank")
        return
    log.info("Signal n_preselected = %d", len(sig["m_recoil"]))

    bkg_data = {name: load_preselected(p) for name, p in BACKGROUNDS.items()}
    for name, d in bkg_data.items():
        log.info("Bkg %s n_preselected = %d", name, len(d.get("m_recoil", [])))

    rankings: dict[str, dict] = {}
    for var in VARS:
        var_signal = sig.get(var)
        if var_signal is None:
            log.warning("Variable %s missing in signal cache", var)
            continue
        # For ranking, treat |cos_theta_miss| (since both signs are
        # symmetric for missing-energy) and theta_lead etc. as raw.
        if var == "cos_theta_miss":
            x_sig = np.abs(var_signal)
        else:
            x_sig = var_signal

        if not np.isfinite(x_sig).all():
            x_sig = x_sig[np.isfinite(x_sig)]

        rankings[var] = {}
        for bname, bdata in bkg_data.items():
            x_bkg = bdata.get(var)
            if x_bkg is None or len(x_bkg) < 5:
                rankings[var][bname] = None
                continue
            if var == "cos_theta_miss":
                x_bkg = np.abs(x_bkg)
            x_bkg = x_bkg[np.isfinite(x_bkg)]

            x = np.concatenate([x_sig, x_bkg])
            y = np.concatenate([np.ones(len(x_sig)), np.zeros(len(x_bkg))])
            try:
                auc = float(roc_auc_score(y, x))
            except ValueError:
                auc = float("nan")
            # ROC AUC is symmetric: report max(auc, 1-auc) so it's a
            # separation metric independent of direction.
            sep = max(auc, 1 - auc)
            rankings[var][bname] = {"auc_raw": auc, "separation": sep, "n_sig": int(len(x_sig)), "n_bkg": int(len(x_bkg))}

    # Sort vars by mean separation across backgrounds
    def mean_sep(v: str) -> float:
        seps = [
            rankings[v][b]["separation"]
            for b in BACKGROUNDS
            if rankings[v].get(b) is not None
        ]
        return float(np.mean(seps)) if seps else 0.0

    sorted_vars = sorted(VARS, key=mean_sep, reverse=True)

    log.info("\n=== AUC ranking (signal-vs-each-bkg, separation = max(AUC, 1-AUC)) ===")
    log.info("%-20s %10s %10s %10s %10s", "variable", "Z->mumu", "WW", "ZZ", "mean")
    for v in sorted_vars:
        if v not in rankings:
            continue
        row = rankings[v]
        cells = []
        for b in ["Z_to_mumu", "WW", "ZZ"]:
            entry = row.get(b)
            cells.append(f"{entry['separation']:.3f}" if entry else "  -  ")
        log.info("%-20s %10s %10s %10s %10.3f", v, *cells, mean_sep(v))

    out = {"ranking": rankings, "order_by_mean_separation": sorted_vars}
    with (OUT_DIR / "auc_ranking.json").open("w") as fh:
        json.dump(out, fh, indent=2)
    log.info("Wrote %s", OUT_DIR / "auc_ranking.json")


if __name__ == "__main__":
    main()
