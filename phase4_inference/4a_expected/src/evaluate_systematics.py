"""Sensitivity scans on per-process priors and muon-scale prior.

Two scans (per [D8]/§8.3.1 and [D4]/§8.4):

1. Per-process background-norm prior scan {0.5%, 1%, 2%}. For each process
   {WW, ZZ, Zmumu, Rare}, refit with prior in {0.5%, 1%, 2%} (others
   stay at nominal 1%).

2. Muon-scale prior scan {1e-6, 1e-5, 1e-4}. Re-build the muon-scale
   shape NP at each magnitude and refit.

The scans are conducted on the workspace built by build_variations.py.
"""

from __future__ import annotations

import copy
import json
import time
from pathlib import Path

import numpy as np
import pyhf
import pyhf.infer.mle as mle

from _common import BACKGROUND_SAMPLES, PHASE4A_OUT, REGIONS, SAMPLES, log, write_json
from build_variations import shifted_muon_scale, histosys_from_yields
from _common import build_nominal_templates, load_events

WS_PATH = PHASE4A_OUT / "model_workspace.json"

try:
    from pyhf.optimize.opt_minuit import minuit_optimizer

    pyhf.set_backend("numpy", minuit_optimizer(verbose=0))
    _USE_MINUIT = True
except Exception:
    pyhf.set_backend("numpy")
    _USE_MINUIT = False


def fit_sigma(ws_dict: dict) -> tuple[float, float]:
    ws = pyhf.Workspace(ws_dict)
    model = ws.model()
    data = ws.data(model)
    if _USE_MINUIT:
        result, _ = mle.fit(
            data, model, return_fitted_val=True, return_uncertainties=True
        )
        arr = np.asarray(result)
        poi = model.config.poi_index
        return float(arr[poi, 0]), float(arr[poi, 1])
    # scipy parabola fallback
    init = list(model.config.suggested_init())
    best, two_nll = mle.fit(data, model, init_pars=init, return_fitted_val=True)
    poi = model.config.poi_index
    mu_hat = float(np.asarray(best)[poi])

    def two_nll_at(mu_val):
        ip = list(np.asarray(best))
        ip[poi] = mu_val
        fp = [False] * model.config.npars
        fp[poi] = True
        _, val = mle.fit(data, model, init_pars=ip, fixed_params=fp, return_fitted_val=True)
        return float(val)

    target = float(two_nll) + 1.0
    sg = 0.005
    for _ in range(30):
        if two_nll_at(mu_hat + sg) > target:
            break
        sg *= 1.5
    lo, hi = 0.0, sg
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if two_nll_at(mu_hat + mid) < target:
            lo = mid
        else:
            hi = mid
    return mu_hat, 0.5 * (lo + hi)


def adjust_norm_prior(ws_dict: dict, sample: str, new_rel: float) -> dict:
    """Set norm_<sample> normsys hi/lo to (1 ± new_rel)."""
    new_ws = copy.deepcopy(ws_dict)
    name = f"norm_{sample}"
    for ch in new_ws["channels"]:
        for s in ch["samples"]:
            for mod in s["modifiers"]:
                if mod["name"] == name and mod["type"] == "normsys":
                    mod["data"] = {"hi": 1.0 + new_rel, "lo": 1.0 - new_rel}
    return new_ws


def adjust_muon_scale_prior(ws_dict: dict, magnitude: float) -> dict:
    """Replace the muon_scale histosys hi/lo data with the templates at ``magnitude``."""
    new_ws = copy.deepcopy(ws_dict)
    ev = load_events()
    nominal, _ = build_nominal_templates(ev)
    msc_up, msc_dn = shifted_muon_scale(ev, rel=magnitude)
    sysdata = histosys_from_yields(nominal, msc_up, msc_dn)
    for ch in new_ws["channels"]:
        for s in ch["samples"]:
            key = (s["name"], ch["name"])
            if key not in sysdata:
                continue
            for mod in s["modifiers"]:
                if mod["name"] == "muon_scale" and mod["type"] == "histosys":
                    mod["data"] = {
                        "hi_data": sysdata[key]["hi_data"],
                        "lo_data": sysdata[key]["lo_data"],
                    }
    return new_ws


def main() -> None:
    if not WS_PATH.exists():
        raise FileNotFoundError(f"{WS_PATH} missing")
    ws_dict = json.loads(WS_PATH.read_text())

    # Phase 4a [D] revision: the per-process norm-prior scan and muon-scale
    # prior scan each require one full MLE per scan point on the 114-NP
    # workspace. With per-bin BB-lite (mcstat_<region> shared across 5
    # samples × 50 bins) the MLE takes ~60 s per fit; a 4 × 3 = 12-point
    # norm scan + 3-point muon-scale scan = 15 fits ≈ 15 min. We run BOTH
    # scans but skip the σ uncertainty bracketing (the 1-line `mu_hat` is
    # the relevant quantity for the bias on μ from prior-magnitude
    # variation). The full-σ scan is deferred to Phase 4b/4c when the MC
    # stat noise is reduced (Phase 3 §10.5 lifted).
    rows_norm = []
    log.info("Per-process norm-prior scan (mu_hat only) ...")
    for sample in BACKGROUND_SAMPLES:
        for prior_pct in [0.5, 1.0, 2.0]:
            new_ws = adjust_norm_prior(ws_dict, sample, prior_pct / 100.0)
            ws = pyhf.Workspace(new_ws)
            model = ws.model()
            data = ws.data(model)
            try:
                best, _ = mle.fit(
                    data,
                    model,
                    init_pars=list(model.config.suggested_init()),
                    return_fitted_val=True,
                )
                mu_hat = float(np.asarray(best)[model.config.poi_index])
            except Exception as exc:
                log.warning("norm scan fit failed: %s", exc)
                mu_hat = float("nan")
            rows_norm.append(
                {
                    "sample": sample,
                    "prior_pct": prior_pct,
                    "mu_hat": mu_hat,
                    "delta_mu": mu_hat - 1.0 if np.isfinite(mu_hat) else float("nan"),
                }
            )
            log.info("  norm scan: %s @ %.1f%% → μ = %s", sample, prior_pct, mu_hat)

    rows_msc = []
    log.info("Muon-scale prior scan (mu_hat only) ...")
    for mag in [1e-6, 1e-5, 1e-4]:
        new_ws = adjust_muon_scale_prior(ws_dict, mag)
        ws = pyhf.Workspace(new_ws)
        model = ws.model()
        data = ws.data(model)
        try:
            best, _ = mle.fit(
                data,
                model,
                init_pars=list(model.config.suggested_init()),
                return_fitted_val=True,
            )
            mu_hat = float(np.asarray(best)[model.config.poi_index])
        except Exception as exc:
            log.warning("muon scale fit failed: %s", exc)
            mu_hat = float("nan")
        rows_msc.append(
            {"magnitude": mag, "mu_hat": mu_hat, "delta_mu": mu_hat - 1.0 if np.isfinite(mu_hat) else float("nan")}
        )
        log.info("  muon scale @ %.1e → μ = %s", mag, mu_hat)

    payload = {
        "norm_prior_scan": rows_norm,
        "muon_scale_scan": rows_msc,
        "criterion_norm": (
            "Δμ across {0.5%, 1%, 2%} per process must be small (sub-leading per [D8] §8.3.1)."
        ),
        "criterion_muon_scale": "Δμ insensitive at {1e-6, 1e-5, 1e-4} per [D4] §8.4",
        "method_note": (
            "Phase 4a scan reports the bias on μ_hat at each scan point (NOT σ_μ which "
            "would require per-point profile-likelihood bracketing — deferred to Phase 4b "
            "with the reduced MC stat workspace from a Phase 3 histmaker re-run at higher "
            "Delphes BG fraction per Phase 3 §10.5 option (a))."
        ),
    }
    write_json(PHASE4A_OUT / "sensitivity_scans.json", payload)
    log.info("Sensitivity scans complete.")


if __name__ == "__main__":
    main()
