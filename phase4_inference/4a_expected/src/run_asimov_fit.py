"""Run the Asimov fit and compute σ_stat / σ_total / NP impact ranking — FAST.

Strategy:

* Profile likelihood on POI for both σ_stat (NPs fixed at MAP) and σ_total
  (NPs free). Both use ~6 fits each via bisection bracketing — O(10) fits
  rather than the 514² Hesse evaluation.
* NP impact ranking: only physics NPs (skip the 500 ``staterr_*`` per-bin
  Barlow-Beeston-lite NPs which are by definition part of σ_stat).
* Use scipy_optimizer for everything; no MINUIT (which was slow because the
  Hesse step over 514 NPs takes minutes).
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Iterable

import numpy as np
import pyhf
import pyhf.infer.mle as mle

from _common import PHASE4A_OUT, log, write_json

# Use scipy optimizer for speed (default).
pyhf.set_backend("numpy")

WS_PATH = PHASE4A_OUT / "model_workspace.json"


def physics_np_names(model: pyhf.pdf.Model) -> list[str]:
    keep = []
    for name in model.config.par_names:
        if "staterr_" in name:
            continue
        if name == "mu":
            continue
        if "[" in name:
            continue
        keep.append(name)
    return keep


def profile_sigma_poi(
    data,
    model: pyhf.pdf.Model,
    free_pars: np.ndarray,
    twice_nll_min: float,
    fix_pars_mask: list[bool] | None = None,
    sigma_guess: float = 0.005,
) -> tuple[float, float]:
    """Bracket the ±1σ POI from the profile likelihood.

    Bisection on −2 log L = min + 1 in each direction.
    """
    poi_idx = model.config.poi_index
    mu_hat = float(free_pars[poi_idx])
    fp = list(fix_pars_mask) if fix_pars_mask else [False] * model.config.npars
    fp[poi_idx] = True

    def two_nll_at(mu_val: float) -> float:
        ip = list(free_pars)
        ip[poi_idx] = mu_val
        try:
            _, val = mle.fit(
                data, model, init_pars=ip, fixed_params=fp, return_fitted_val=True
            )
            return float(val)
        except Exception as exc:
            log.warning("two_nll_at(%s) failed: %s", mu_val, exc)
            return np.inf

    target = twice_nll_min + 1.0
    # Up direction
    sg = sigma_guess
    for _ in range(15):
        if two_nll_at(mu_hat + sg) > target:
            break
        sg *= 1.5
    lo, hi = 0.0, sg
    for _ in range(20):  # ~1e-5 precision after 20 bisections starting from 0–0.05
        mid = 0.5 * (lo + hi)
        if two_nll_at(mu_hat + mid) < target:
            lo = mid
        else:
            hi = mid
    sigma_up = 0.5 * (lo + hi)
    # Down direction
    sg = sigma_guess
    for _ in range(15):
        if two_nll_at(mu_hat - sg) > target:
            break
        sg *= 1.5
    lo, hi = 0.0, sg
    for _ in range(20):
        mid = 0.5 * (lo + hi)
        if two_nll_at(mu_hat - mid) < target:
            lo = mid
        else:
            hi = mid
    sigma_dn = 0.5 * (lo + hi)
    return sigma_up, sigma_dn


def main() -> None:
    if not WS_PATH.exists():
        raise FileNotFoundError(f"{WS_PATH} missing — run build_variations.py first.")
    log.info("Loading workspace from %s", WS_PATH)
    ws_dict = json.loads(WS_PATH.read_text())
    ws = pyhf.Workspace(ws_dict)
    model = ws.model()
    log.info(
        "Workspace: %d channels, %d bins, %d parameters",
        len(ws.channels),
        sum(model.config.channel_nbins.values()),
        model.config.npars,
    )

    data = ws.data(model)
    poi_idx = model.config.poi_index

    # 1. Free-floating Asimov MLE.
    log.info("Free-floating Asimov MLE ...")
    t0 = time.time()
    init = list(model.config.suggested_init())
    best, twice_nll_min = mle.fit(data, model, init_pars=init, return_fitted_val=True)
    best = np.asarray(best, dtype=float)
    mu_hat = float(best[poi_idx])
    log.info("  MLE done in %.1fs, μ_hat = %.6f, 2 log L = %.4f",
             time.time() - t0, mu_hat, float(twice_nll_min))

    # 2. σ_total via profile (all NPs free).
    log.info("Profiling POI for σ_total ...")
    t0 = time.time()
    sigma_total_up, sigma_total_dn = profile_sigma_poi(
        data, model, best, float(twice_nll_min)
    )
    sigma_total = 0.5 * (sigma_total_up + sigma_total_dn)
    log.info(
        "  σ_total = %.6f (up %.6f, dn %.6f) in %.1fs",
        sigma_total,
        sigma_total_up,
        sigma_total_dn,
        time.time() - t0,
    )

    # 3. σ_stat: fix all physics NPs at MAP, leave staterr free, profile POI.
    log.info("Profiling POI for σ_stat (physics NPs fixed) ...")
    t0 = time.time()
    par_names = list(model.config.par_names)
    fix_mask = [False] * model.config.npars
    for i, name in enumerate(par_names):
        if name == "mu":
            continue
        if "staterr_" in name:
            continue
        fix_mask[i] = True
    sigma_stat_up, sigma_stat_dn = profile_sigma_poi(
        data, model, best, float(twice_nll_min), fix_pars_mask=fix_mask
    )
    sigma_stat = 0.5 * (sigma_stat_up + sigma_stat_dn)
    sigma_syst = float(np.sqrt(max(sigma_total**2 - sigma_stat**2, 0.0)))
    log.info(
        "  σ_stat = %.6f, σ_syst (quadrature) = %.6f in %.1fs",
        sigma_stat,
        sigma_syst,
        time.time() - t0,
    )

    # σ_ZH/ZH = σ_total since μ is the relative signal strength.
    sigma_zh_rel = float(sigma_total)
    sigma_zh_pct = sigma_zh_rel * 100.0
    log.info("σ(ZH)/ZH = %.4f%%", sigma_zh_pct)

    # 4. NP impact ranking — physics NPs only, with all other physics NPs left
    #    free at MAP and staterr free.
    log.info("Computing NP impact ranking ...")
    t0 = time.time()
    phys_nps = physics_np_names(model)
    by_np: dict[str, dict] = {}
    for name in phys_nps:
        idx = par_names.index(name)
        for sign, label in ((+1.0, "up"), (-1.0, "dn")):
            shift = best[idx] + sign * 1.0
            fp = [False] * model.config.npars
            fp[idx] = True
            ip = list(best)
            ip[idx] = shift
            try:
                refit, _ = mle.fit(
                    data, model, init_pars=ip, fixed_params=fp, return_fitted_val=True
                )
                d_mu = float(np.asarray(refit)[poi_idx]) - mu_hat
            except Exception as exc:
                log.warning("Impact fit failed for %s (%s): %s", name, label, exc)
                d_mu = float("nan")
            by_np.setdefault(name, {})[label] = d_mu
    impacts = []
    for n, d in by_np.items():
        up = d.get("up", float("nan"))
        dn = d.get("dn", float("nan"))
        impacts.append(
            {
                "np": n,
                "delta_mu_up": up,
                "delta_mu_dn": dn,
                "max_abs": max(
                    abs(up) if not np.isnan(up) else 0,
                    abs(dn) if not np.isnan(dn) else 0,
                ),
            }
        )
    impacts.sort(key=lambda r: r["max_abs"], reverse=True)
    log.info("  NP impact ranking done in %.1fs", time.time() - t0)

    write_json(PHASE4A_OUT / "np_impact_table.json", impacts)
    log.info("Top 10 NPs by |Δμ|:")
    for row in impacts[:10]:
        log.info(
            "  %-25s Δμ_up = %+.5f, Δμ_dn = %+.5f, max|Δμ| = %.5f",
            row["np"],
            row["delta_mu_up"],
            row["delta_mu_dn"],
            row["max_abs"],
        )

    payload = {
        "mu_hat": mu_hat,
        "sigma_total": float(sigma_total),
        "sigma_total_up": float(sigma_total_up),
        "sigma_total_dn": float(sigma_total_dn),
        "sigma_stat": float(sigma_stat),
        "sigma_stat_up": float(sigma_stat_up),
        "sigma_stat_dn": float(sigma_stat_dn),
        "sigma_syst": sigma_syst,
        "sigma_zh_rel": sigma_zh_rel,
        "sigma_zh_pct": sigma_zh_pct,
        "twice_nll_min": float(twice_nll_min),
        "n_pars": int(model.config.npars),
        "n_bins": int(sum(model.config.channel_nbins.values())),
        "channels": list(model.config.channels),
        "samples": list(model.config.samples),
        "physics_nps": phys_nps,
        "best_pars_named": dict(zip(model.config.par_names, best.tolist())),
        "fit_optimizer": "scipy",
    }
    write_json(PHASE4A_OUT / "asimov_fit_results.json", payload)


if __name__ == "__main__":
    main()
