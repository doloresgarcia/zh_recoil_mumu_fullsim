"""Run the Asimov fit and compute σ_stat / σ_total / NP impact ranking — FAST.

Strategy:

* Free-floating Asimov MLE once.
* σ_total: numerical Hessian at the MAP via finite difference + invert →
  parabolic σ on POI from the diagonal entry. ONE Hessian = O(N²) function
  evaluations vs O(N × M) for a profile-based bracket. With N = 114 this
  is ~13k function evals, completing in ~3 min.
* σ_stat: same approach but with all physics NPs fixed at MAP (only POI
  + per-bin BB-lite NPs free in the Hessian).
* NP impact ranking: ±1σ shift on each PHYSICS NP, refit POI (~14 fits,
  one per direction × 7 NPs), record Δμ.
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

# Use MINUIT for the MLE and impact loop (R2 fix — Phase 4a iter1).
# scipy + finite-difference Hessian was producing NaN on FSR / muon_resolution
# in the impact loop because the (asym) optimiser failed at the constraint
# boundary; MINUIT with its trust-region step handles those constrained
# minima robustly.
try:
    from pyhf.optimize.opt_minuit import minuit_optimizer

    pyhf.set_backend("numpy", minuit_optimizer(verbose=0))
    _USE_MINUIT = True
except Exception as exc:
    log.warning("MINUIT optimizer unavailable (%s); falling back to scipy", exc)
    pyhf.set_backend("numpy")
    _USE_MINUIT = False

WS_PATH = PHASE4A_OUT / "model_workspace.json"


def physics_np_names(model: pyhf.pdf.Model) -> list[str]:
    """Constrained physics NPs (excludes POI, staterror per-bin)."""
    keep = []
    for name in model.config.par_names:
        if name.startswith("mcstat_") or "staterr_" in name:
            continue
        if name == "mu":
            continue
        if "[" in name:
            continue
        keep.append(name)
    return keep


def two_nll(pars: np.ndarray, data, model: pyhf.pdf.Model) -> float:
    """Compute the binned negative log likelihood at ``pars``."""
    return float(model.logpdf(pars, data)[0]) * (-2.0)


def numerical_hessian_diag_poi(
    data, model, best: np.ndarray, fix_idx: list[int] | None = None
) -> tuple[float, np.ndarray]:
    """Compute σ_POI from the inverse-Fisher diagonal at the MAP.

    Constructs a numerical Hessian for the FREE parameters (everything not
    in ``fix_idx``), inverts, returns sqrt of the POI's diagonal entry.
    """
    poi_idx = model.config.poi_index
    n = model.config.npars
    fix_set = set(fix_idx or [])
    free = [i for i in range(n) if i not in fix_set]
    free_set = set(free)
    if poi_idx not in free_set:
        raise ValueError("POI must be free")
    fmap = {i: free.index(i) for i in free}

    # Step sizes per parameter — use 0.01 × scale; for normsys/histosys, the
    # constraint sigma is 1, so step ~ 0.01. For POI (signal strength), the
    # nominal value is 1, so step ~ 0.001 to capture per-mille scales.
    step = np.full(n, 0.01)
    step[poi_idx] = 0.001

    f0 = two_nll(best, data, model)
    log.info("Computing numerical Hessian on %d free parameters ...", len(free))
    t0 = time.time()
    H = np.zeros((len(free), len(free)))

    # Diagonal: f(x+h) + f(x-h) − 2 f(x) ≈ h² ∂²f/∂x²
    for i, gi in enumerate(free):
        h = step[gi]
        p_up = best.copy()
        p_dn = best.copy()
        p_up[gi] += h
        p_dn[gi] -= h
        H[i, i] = (two_nll(p_up, data, model) + two_nll(p_dn, data, model) - 2 * f0) / (h * h)

    # Full upper-triangular Hessian: 114² / 2 ~ 6500 paired evaluations.
    for i, gi in enumerate(free):
        for j, gj in enumerate(free):
            if j <= i:
                continue
            hi, hj = step[gi], step[gj]
            p_pp = best.copy(); p_pp[gi] += hi; p_pp[gj] += hj
            p_pm = best.copy(); p_pm[gi] += hi; p_pm[gj] -= hj
            p_mp = best.copy(); p_mp[gi] -= hi; p_mp[gj] += hj
            p_mm = best.copy(); p_mm[gi] -= hi; p_mm[gj] -= hj
            H[i, j] = (
                two_nll(p_pp, data, model)
                - two_nll(p_pm, data, model)
                - two_nll(p_mp, data, model)
                + two_nll(p_mm, data, model)
            ) / (4.0 * hi * hj)
            H[j, i] = H[i, j]

    log.info("Hessian computation done in %.1fs", time.time() - t0)

    # Hessian of −log L (= 2 × log-likelihood Hessian) — but we computed
    # Hessian of −2 log L, so the COVARIANCE = 2 × H^-1 only if the matrix
    # is the FUll second derivative of −2 log L. Actually:
    #   var(POI) ≈ 2 / (∂²(−2 log L) / ∂μ²) = 1 / (∂² / ∂μ² log L)
    # So var = 2 × inv(H_full).
    try:
        Cov = 2.0 * np.linalg.pinv(H)
    except Exception as exc:
        log.warning("Hessian inversion failed (%s); falling back to diagonal-only", exc)
        Cov = np.diag(2.0 / np.maximum(np.diag(H), 1e-12))
    ip = fmap[poi_idx]
    sigma_poi = float(np.sqrt(max(Cov[ip, ip], 0.0)))
    return sigma_poi, Cov


def main() -> None:
    if not WS_PATH.exists():
        raise FileNotFoundError(f"{WS_PATH} missing")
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
    par_names = list(model.config.par_names)

    # 1. Free MLE.
    log.info("Free-floating Asimov MLE ...")
    t0 = time.time()
    init = list(model.config.suggested_init())
    best, twice_nll_min = mle.fit(data, model, init_pars=init, return_fitted_val=True)
    best = np.asarray(best, dtype=float)
    mu_hat = float(best[poi_idx])
    log.info("  MLE done in %.1fs, μ_hat = %.6f, 2 log L = %.4f",
             time.time() - t0, mu_hat, float(twice_nll_min))

    # 2. σ_total: full Hessian over (POI, all physics NPs, all per-bin BB-lite).
    sigma_total, _ = numerical_hessian_diag_poi(data, model, best)
    log.info("σ_total (full Hessian, MC stat included) = %.6f (%.4f%%)",
             sigma_total, sigma_total * 100)

    # 3. σ_stat (incl. MC stat): same as σ_total but with all physics NPs fixed.
    log.info("σ_stat (physics NPs fixed; per-bin BB-lite free) ...")
    fix_idx = [i for i, n in enumerate(par_names) if n in physics_np_names(model)]
    sigma_stat, _ = numerical_hessian_diag_poi(data, model, best, fix_idx=fix_idx)
    log.info("σ_stat (MC stat free) = %.6f (%.4f%%)", sigma_stat, sigma_stat * 100)

    # 3b. σ_data_stat (no MC stat): fix BOTH physics NPs AND per-bin BB-lite.
    #     This is the comparable number to the Phase 3 stat-only Asimov fit
    #     which assumed infinite-statistics templates.
    log.info("σ_stat_data (physics NPs AND per-bin BB-lite fixed) — "
             "Phase 3 comparable number ...")
    fix_idx_no_mcstat = list(fix_idx) + [
        i for i, n in enumerate(par_names) if n.startswith("mcstat_") or "staterr_" in n
    ]
    sigma_stat_data, _ = numerical_hessian_diag_poi(
        data, model, best, fix_idx=fix_idx_no_mcstat
    )
    log.info("σ_stat_data (no MC stat) = %.6f (%.4f%%) — Phase 3 baseline",
             sigma_stat_data, sigma_stat_data * 100)

    sigma_syst = float(np.sqrt(max(sigma_total**2 - sigma_stat**2, 0.0)))
    sigma_mcstat = float(np.sqrt(max(sigma_stat**2 - sigma_stat_data**2, 0.0)))

    # 4. NP impact ranking — ±1σ shift on each physics NP. Use MINUIT
    # with up to 3 random restarts on failure (R2 fix — Phase 4a iter1).
    log.info("Computing NP impact ranking (physics NPs only, MINUIT)...")
    t0 = time.time()
    phys_nps = physics_np_names(model)
    by_np: dict[str, dict] = {}
    rng = np.random.default_rng(20260428)
    for name in phys_nps:
        idx = par_names.index(name)
        for sign, label in ((+1.0, "up"), (-1.0, "dn")):
            shift = best[idx] + sign * 1.0
            fp = [False] * model.config.npars
            fp[idx] = True
            d_mu = float("nan")
            for attempt in range(3):
                ip = list(best)
                ip[idx] = shift
                if attempt > 0:
                    # Random perturbation on free NPs (not POI, not fixed NP)
                    # to escape a stuck optimum.
                    for j in range(model.config.npars):
                        if j == idx or j == poi_idx:
                            continue
                        ip[j] = float(ip[j]) + float(rng.normal(0, 0.1))
                try:
                    refit, _ = mle.fit(
                        data, model, init_pars=ip, fixed_params=fp,
                        return_fitted_val=True,
                    )
                    d_mu = float(np.asarray(refit)[poi_idx]) - mu_hat
                    break
                except Exception as exc:
                    if attempt == 2:
                        log.warning(
                            "Impact fit failed for %s (%s) after %d retries: %s",
                            name, label, attempt + 1, exc,
                        )
                    continue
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
            row["np"], row["delta_mu_up"], row["delta_mu_dn"], row["max_abs"],
        )

    sigma_zh_pct = sigma_total * 100.0
    log.info("σ(ZH)/ZH = %.4f%%", sigma_zh_pct)

    payload = {
        "mu_hat": mu_hat,
        "sigma_total": float(sigma_total),
        "sigma_stat": float(sigma_stat),
        "sigma_stat_data_only": float(sigma_stat_data),
        "sigma_mcstat": float(sigma_mcstat),
        "sigma_syst": float(sigma_syst),
        "sigma_zh_rel": float(sigma_total),
        "sigma_zh_pct": float(sigma_zh_pct),
        "twice_nll_min": float(twice_nll_min),
        "n_pars": int(model.config.npars),
        "n_bins": int(sum(model.config.channel_nbins.values())),
        "channels": list(model.config.channels),
        "samples": list(model.config.samples),
        "physics_nps": phys_nps,
        "best_pars_named": dict(zip(model.config.par_names, best.tolist())),
        "fit_optimizer": "iminuit (pyhf MINUIT backend) + numerical Hessian" if _USE_MINUIT else "scipy + numerical Hessian",
        "uncertainty_method": "Hessian-from-finite-difference (full POI row/col + Cov)",
    }
    write_json(PHASE4A_OUT / "asimov_fit_results.json", payload)


if __name__ == "__main__":
    main()
