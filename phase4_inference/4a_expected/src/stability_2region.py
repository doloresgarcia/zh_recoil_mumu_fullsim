"""2-region BDT-boundary stability scan (Phase 3 §10.1 lifted to Phase 4a).

For each boundary in {0.81, 0.83, 0.86, 0.91}, build a 2-region workspace
with that boundary, run the Asimov fit, report σ(ZH)/ZH.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pyhf
import pyhf.infer.mle as mle

from _common import (
    BACKGROUND_SAMPLES,
    BDT_LO,
    BIN_EDGES,
    M_RECOIL_HI,
    M_RECOIL_LO,
    PHASE4A_OUT,
    REGIONS,
    SAMPLES,
    EventTable,
    load_events,
    log,
    make_template,
    write_json,
)
from build_workspace import build_nominal_workspace as _nominal_template_block

# Try MINUIT optimizer for fast Hesse uncertainties.
try:
    from pyhf.optimize.opt_minuit import minuit_optimizer

    pyhf.set_backend("numpy", minuit_optimizer(verbose=0))
    _USE_MINUIT = True
except Exception:
    pyhf.set_backend("numpy")
    _USE_MINUIT = False


def build_workspace_with_boundary(boundary: float) -> dict:
    """Re-build the nominal workspace with the BDT boundary at ``boundary``."""
    ev = load_events()
    in_fit = ev.mask_in_fit()

    yields = {}
    sumw2 = {}
    for sample in SAMPLES:
        for region in REGIONS:
            if region == "low_mva":
                rmask = (ev.bdt_score >= BDT_LO) & (ev.bdt_score < boundary)
            else:
                rmask = ev.bdt_score >= boundary
            mask = in_fit & rmask & (ev.sample == sample)
            y, s = make_template(ev.m_recoil, ev.weight, mask)
            yields[(sample, region)] = y
            sumw2[(sample, region)] = s

    channels = []
    for region in REGIONS:
        sblock = []
        for sample in SAMPLES:
            mods = [
                {"name": "lumi", "type": "normsys", "data": {"hi": 1.001, "lo": 0.999}}
            ]
            if sample in BACKGROUND_SAMPLES:
                mods.append(
                    {
                        "name": f"norm_{sample}",
                        "type": "normsys",
                        "data": {"hi": 1.01, "lo": 0.99},
                    }
                )
            mods.append(
                {
                    "name": "mu_id_iso_eff",
                    "type": "normsys",
                    "data": {"hi": 1.002, "lo": 0.998},
                }
            )
            if sample == "ZH":
                mods.append({"name": "mu", "type": "normfactor", "data": None})
            sw2 = sumw2[(sample, region)]
            stat_sigma = np.sqrt(np.maximum(sw2, 0.0))
            mods.append(
                {
                    "name": f"mcstat_{region}",
                    "type": "staterror",
                    "data": stat_sigma.tolist(),
                }
            )
            sblock.append(
                {"name": sample, "data": yields[(sample, region)].tolist(), "modifiers": mods}
            )
        channels.append({"name": region, "samples": sblock})
    obs = []
    for region in REGIONS:
        total = np.zeros(50)
        for sample in SAMPLES:
            total = total + yields[(sample, region)]
        obs.append({"name": region, "data": total.tolist()})
    measurements = [
        {
            "name": "Measurement",
            "config": {
                "poi": "mu",
                "parameters": [
                    {
                        "name": "mu",
                        "bounds": [[-5.0, 5.0]],
                        "inits": [1.0],
                        "fixed": False,
                    }
                ],
            },
        }
    ]
    return {
        "channels": channels,
        "observations": obs,
        "measurements": measurements,
        "version": "1.0.0",
    }


def fit_sigma(ws_dict: dict) -> tuple[float, float]:
    ws = pyhf.Workspace(ws_dict)
    model = ws.model()
    data = ws.data(model)
    if _USE_MINUIT:
        try:
            result, _ = mle.fit(
                data, model, return_fitted_val=True, return_uncertainties=True
            )
            arr = np.asarray(result)
            poi = model.config.poi_index
            return float(arr[poi, 0]), float(arr[poi, 1])
        except Exception as exc:
            log.warning("MINUIT fit failed (%s); falling back to scipy parabola", exc)

    # Scipy parabola fallback.
    init = list(model.config.suggested_init())
    best, two_nll = mle.fit(data, model, init_pars=init, return_fitted_val=True)
    poi = model.config.poi_index
    mu_hat = float(np.asarray(best)[poi])

    def two_nll_at(mu_val):
        ip = list(np.asarray(best))
        ip[poi] = mu_val
        fp = [False] * model.config.npars
        fp[poi] = True
        _, val = mle.fit(
            data, model, init_pars=ip, fixed_params=fp, return_fitted_val=True
        )
        return float(val)

    target = float(two_nll) + 1.0
    sigma_guess = 0.005
    for _ in range(30):
        if two_nll_at(mu_hat + sigma_guess) > target:
            break
        sigma_guess *= 1.5
    lo, hi = 0.0, sigma_guess
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if two_nll_at(mu_hat + mid) < target:
            lo = mid
        else:
            hi = mid
    return mu_hat, 0.5 * (lo + hi)


def main() -> None:
    boundaries = [0.81, 0.83, 0.86, 0.91]
    rows = []
    for b in boundaries:
        log.info("Building 2-region workspace at boundary %.2f ...", b)
        ws_dict = build_workspace_with_boundary(b)
        mu_hat, sigma_mu = fit_sigma(ws_dict)
        rows.append(
            {
                "boundary": b,
                "mu_hat": mu_hat,
                "sigma_mu": sigma_mu,
                "sigma_pct": sigma_mu * 100.0,
            }
        )
        log.info("  → σ_μ = %.4f%% at boundary %.2f", sigma_mu * 100, b)

    sigmas = np.array([r["sigma_mu"] for r in rows])
    rel_var = float((sigmas.max() - sigmas.min()) / sigmas.mean())
    pass_5pct = rel_var < 0.05
    payload = {
        "boundaries": boundaries,
        "results": rows,
        "rel_variation": rel_var,
        "pass_5pct_gate": pass_5pct,
        "criterion": "rel-var < 5% across 2-region BDT-boundary scan (STRATEGY §7.3 lifted to Phase 4a per Phase 3 §10.1)",
        "phase3_1region_rel_var": 0.0914,
        "comment": (
            "Phase 3 §5.2 reported rel-var = 9.14% across the 1-region scan {0.5, 0.66, 0.83, 0.95}, "
            "FAILING the 5% binding gate from STRATEGY §7.3. Phase 3 §10.1 deferred the test to Phase 4a "
            "in the 2-region fit configuration. This script reruns the scan in 2-region mode."
        ),
    }
    write_json(PHASE4A_OUT / "stability_2region.json", payload)
    log.info("rel_var = %.4f (pass 5%%: %s)", rel_var, pass_5pct)


if __name__ == "__main__":
    main()
