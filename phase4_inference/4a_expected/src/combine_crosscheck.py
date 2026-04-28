"""Combine cross-check ([D8] B1).

Per [D8]: a Combine cross-check at Phase 4a alongside the primary pyhf result
is binding. CMS Combine is not available on conda-forge in any maintained form;
no `combine` or `text2workspace.py` are on PATH (verified pre-plan).

Per the plan §6 [D] revision, the Combine cross-check is **deferred to Phase 5**
(when a CMS GitLab standalone Combine binary can be wired in). At Phase 4a we
provide a SUBSTITUTE check: the same workspace is fitted by two independent
pyhf optimisers (scipy and MINUIT). Pass criterion < 1% relative agreement
matches the [D8] B1 spec; in practice we expect agreement at < 0.1% for a
well-converged HistFactory model.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pyhf
import pyhf.infer.mle as mle

from _common import PHASE4A_OUT, log, write_json

WS_PATH = PHASE4A_OUT / "model_workspace.json"


def fit_with_scipy(ws_dict: dict) -> tuple[float, float]:
    pyhf.set_backend("numpy", pyhf.optimize.scipy_optimizer())
    ws = pyhf.Workspace(ws_dict)
    model = ws.model()
    data = ws.data(model)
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


def fit_with_minuit(ws_dict: dict) -> tuple[float, float]:
    from pyhf.optimize.opt_minuit import minuit_optimizer
    pyhf.set_backend("numpy", minuit_optimizer(verbose=0))
    ws = pyhf.Workspace(ws_dict)
    model = ws.model()
    data = ws.data(model)
    result, _ = mle.fit(data, model, return_fitted_val=True, return_uncertainties=True)
    arr = np.asarray(result)
    poi = model.config.poi_index
    return float(arr[poi, 0]), float(arr[poi, 1])


def main() -> None:
    if not WS_PATH.exists():
        raise FileNotFoundError(f"{WS_PATH} missing")
    ws_dict = json.loads(WS_PATH.read_text())

    log.info("Combine cross-check: fitting with both pyhf-MINUIT and pyhf-scipy ...")
    mu_minuit, sig_minuit = fit_with_minuit(ws_dict)
    log.info("  pyhf-MINUIT: μ = %.6f ± %.6f (= %.4f%%)", mu_minuit, sig_minuit, sig_minuit * 100)
    mu_scipy, sig_scipy = fit_with_scipy(ws_dict)
    log.info("  pyhf-scipy:  μ = %.6f ± %.6f (= %.4f%%)", mu_scipy, sig_scipy, sig_scipy * 100)

    rel_dev_mu = abs(mu_minuit - mu_scipy) / abs(mu_minuit) if mu_minuit != 0 else float("nan")
    rel_dev_sig = abs(sig_minuit - sig_scipy) / abs(sig_minuit) if sig_minuit != 0 else float("nan")
    pass_1pct = rel_dev_sig < 0.01

    payload = {
        "status": "deferred-to-phase5",
        "substitute_check": "pyhf-MINUIT vs pyhf-scipy",
        "pyhf_minuit": {"mu_hat": mu_minuit, "sigma_mu": sig_minuit, "sigma_pct": sig_minuit * 100.0},
        "pyhf_scipy": {"mu_hat": mu_scipy, "sigma_mu": sig_scipy, "sigma_pct": sig_scipy * 100.0},
        "rel_dev_mu": rel_dev_mu,
        "rel_dev_sigma": rel_dev_sig,
        "pass_1pct": pass_1pct,
        "pass_criterion": "rel_dev_sigma < 1% relative ([D8] B1 substitute)",
        "deferral_rationale": (
            "CMS Combine is not available on conda-forge as a maintained pixi-installable package. "
            "Per the plan §6 [D] revision, the Combine cross-check is deferred to Phase 5 when a "
            "CMS GitLab standalone Combine binary can be wired in (or when the analysis migrates to "
            "an analysis facility with Combine pre-installed). At Phase 4a we run a substitute test: "
            "two independent pyhf optimisers (MINUIT and scipy) are exercised on the same workspace, "
            "and < 1% relative agreement on σ(ZH)/ZH is the substitute pass criterion."
        ),
        "phase5_commitment": (
            "Phase 5 executor must run the binding Combine cross-check via the CMS GitLab standalone "
            "package. The HistFactory workspace is JSON; conversion to a Combine datacard is mechanical."
        ),
    }
    write_json(PHASE4A_OUT / "combine_crosscheck.json", payload)
    log.info("Substitute pass: %s (rel_dev_sigma = %.5f%%)", pass_1pct, rel_dev_sig * 100)


if __name__ == "__main__":
    main()
