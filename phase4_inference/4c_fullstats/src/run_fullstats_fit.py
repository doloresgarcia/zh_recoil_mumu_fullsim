"""Run the Asimov fit on the Phase 4c projected workspaces.

Reuses the run_asimov_fit.py methodology (MINUIT MLE + numerical
Hessian for the POI uncertainty + ±1σ NP impact ranking).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pyhf
import pyhf.infer.mle as mle

from _4c_common import PHASE4A_OUT, PHASE4C_OUT, log, write_json, read_json

# Reuse Phase 4a fit utilities.
import sys
P4A_SRC = Path(__file__).resolve().parents[2] / "4a_expected" / "src"
sys.path.insert(0, str(P4A_SRC))
from run_asimov_fit import (  # noqa: E402
    physics_np_names, numerical_hessian_diag_poi, two_nll,
)

try:
    from pyhf.optimize.opt_minuit import minuit_optimizer
    pyhf.set_backend("numpy", minuit_optimizer(verbose=0))
except Exception:
    pyhf.set_backend("numpy")


def fit_one_workspace(ws_path: Path, label: str) -> dict:
    log.info("=" * 60)
    log.info("Loading workspace %s", ws_path)
    ws = pyhf.Workspace(json.loads(ws_path.read_text()))
    model = ws.model()
    data = ws.data(model)
    poi_idx = model.config.poi_index
    par_names = list(model.config.par_names)

    log.info("Running Asimov MLE ...")
    t0 = time.time()
    init = list(model.config.suggested_init())
    best, twice_nll_min = mle.fit(data, model, init_pars=init,
                                  return_fitted_val=True)
    best = np.asarray(best, dtype=float)
    mu_hat = float(best[poi_idx])
    log.info("  μ_hat = %.6f, 2 log L = %.4f in %.1fs",
             mu_hat, float(twice_nll_min), time.time() - t0)

    log.info("Computing σ_total (full Hessian)...")
    sigma_total, _ = numerical_hessian_diag_poi(data, model, best)
    log.info("  σ_total = %.6f (%.4f%%)", sigma_total, sigma_total * 100)

    log.info("Computing σ_stat (physics NPs fixed)...")
    fix_phys = [i for i, n in enumerate(par_names) if n in physics_np_names(model)]
    sigma_stat, _ = numerical_hessian_diag_poi(data, model, best, fix_idx=fix_phys)
    log.info("  σ_stat (with mcstat free) = %.6f (%.4f%%)",
             sigma_stat, sigma_stat * 100)

    log.info("Computing σ_stat_data_only (all NPs except μ fixed)...")
    fix_all = list(fix_phys) + [
        i for i, n in enumerate(par_names)
        if n.startswith("mcstat_") or "staterr_" in n
    ]
    sigma_stat_data, _ = numerical_hessian_diag_poi(
        data, model, best, fix_idx=fix_all)
    log.info("  σ_stat_data_only = %.6f (%.4f%%)",
             sigma_stat_data, sigma_stat_data * 100)

    sigma_syst = float(np.sqrt(max(sigma_total**2 - sigma_stat**2, 0.0)))
    sigma_mcstat = float(np.sqrt(max(sigma_stat**2 - sigma_stat_data**2, 0.0)))

    payload = {
        "label": label,
        "workspace": str(ws_path.name),
        "mu_hat": mu_hat,
        "sigma_total": float(sigma_total),
        "sigma_total_pct": float(sigma_total * 100),
        "sigma_stat": float(sigma_stat),
        "sigma_stat_pct": float(sigma_stat * 100),
        "sigma_stat_data_only": float(sigma_stat_data),
        "sigma_stat_data_only_pct": float(sigma_stat_data * 100),
        "sigma_mcstat": sigma_mcstat,
        "sigma_mcstat_pct": float(sigma_mcstat * 100),
        "sigma_syst": sigma_syst,
        "sigma_syst_pct": float(sigma_syst * 100),
        "twice_nll_min": float(twice_nll_min),
        "best_pars_named": dict(zip(par_names, best.tolist())),
        "n_pars": int(model.config.npars),
        "n_bins": int(sum(model.config.channel_nbins.values())),
    }
    return payload


def main() -> None:
    out: dict = {"scenarios": {}}
    for label, fname in [
        ("scenario_5pct", "workspace_scenario_5pct.json"),
        ("scenario_2pct", "workspace_scenario_2pct.json"),
    ]:
        ws_path = PHASE4C_OUT / fname
        if not ws_path.exists():
            log.warning("Skipping %s — not found (run build_fullstats_workspace.py first)",
                        fname)
            continue
        result = fit_one_workspace(ws_path, label)
        out["scenarios"][label] = result

    # Compare to Phase 4a baseline.
    p4a = read_json(PHASE4A_OUT / "asimov_fit_results.json")
    out["phase4a_baseline"] = {
        "sigma_total_pct": float(p4a["sigma_total"] * 100),
        "sigma_stat_pct": float(p4a["sigma_stat"] * 100),
        "sigma_stat_data_only_pct": float(p4a["sigma_stat_data_only"] * 100),
        "sigma_mcstat_pct": float(p4a["sigma_mcstat"] * 100),
        "sigma_syst_pct": float(p4a["sigma_syst"] * 100),
    }

    log.info("\n" + "=" * 60)
    log.info("Phase 4c full-stats summary:")
    log.info("  Phase 4a baseline: σ_total = %.4f%%, σ_mcstat = %.4f%%",
             out["phase4a_baseline"]["sigma_total_pct"],
             out["phase4a_baseline"]["sigma_mcstat_pct"])
    for label, res in out["scenarios"].items():
        log.info("  %s: σ_total = %.4f%%, σ_mcstat = %.4f%%, σ_syst = %.4f%%",
                 label, res["sigma_total_pct"], res["sigma_mcstat_pct"],
                 res["sigma_syst_pct"])

    write_json(PHASE4C_OUT / "fullstats_results.json", out)


if __name__ == "__main__":
    main()
