"""Refit each Poisson toy with the Phase 4a workspace.

Per-toy: fit POI + all NPs free (MINUIT, with retries on failure).
Records mu_hat, mu_err (from MINUIT HESSE), per-physics-NP MAP value.

Optional --workers > 1 uses ProcessPoolExecutor for parallelism (each
worker creates its own model + optimizer).
"""
from __future__ import annotations

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pyhf
import pyhf.infer.mle as mle

from _toys_common import PHASE4A_OUT, PHASE4B_OUT, log, write_json

WS_PATH = PHASE4A_OUT / "model_workspace.json"


def physics_np_names(model: pyhf.pdf.Model) -> list[str]:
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


def _setup_backend() -> None:
    try:
        from pyhf.optimize.opt_minuit import minuit_optimizer
        pyhf.set_backend("numpy", minuit_optimizer(verbose=0))
    except Exception:
        pyhf.set_backend("numpy")


def fit_one_toy(toy_idx: int, toy_data: np.ndarray, ws_dict: dict,
                phys_nps: list[str]) -> dict:
    """Fit a single toy. Returns mu_hat, mu_err, NP MAP values."""
    _setup_backend()
    ws = pyhf.Workspace(ws_dict)
    model = ws.model()
    par_names = list(model.config.par_names)
    poi_idx = model.config.poi_index

    # Build the data array: per-bin counts plus auxdata (theta=0 priors).
    auxdata = np.asarray(model.config.auxdata, dtype=np.float64)
    full_data = np.concatenate([np.asarray(toy_data, dtype=np.float64), auxdata])

    init = list(model.config.suggested_init())
    result = {"toy_idx": int(toy_idx), "ok": False, "mu_hat": float("nan"),
              "mu_err": float("nan"), "twice_nll": float("nan")}
    rng = np.random.default_rng(20260428 + toy_idx)
    for attempt in range(3):
        ip = list(init)
        if attempt > 0:
            for j in range(model.config.npars):
                if j == poi_idx:
                    continue
                ip[j] = float(ip[j]) + float(rng.normal(0, 0.1))
        try:
            best, twice_nll = mle.fit(
                full_data, model, init_pars=ip, return_fitted_val=True,
            )
            best = np.asarray(best, dtype=float)
            result["mu_hat"] = float(best[poi_idx])
            result["twice_nll"] = float(twice_nll)
            result["ok"] = True
            for n in phys_nps:
                idx = par_names.index(n)
                result[f"np_{n}"] = float(best[idx])
            break
        except Exception as exc:
            if attempt == 2:
                result["error"] = str(exc)[:200]
            continue

    # mu_err via fast 1-D parabola: scan mu in [mu_hat-0.05, mu_hat+0.05]
    # and recover the half-width at delta(2NLL) = 1. Use 5 points (faster
    # than full 2D Hessian; sufficient for pull/coverage).
    if result["ok"]:
        try:
            mu_hat = result["mu_hat"]
            scan_mu = np.array([mu_hat - 0.04, mu_hat - 0.02,
                                mu_hat, mu_hat + 0.02, mu_hat + 0.04])
            scan_nll = np.zeros_like(scan_mu)
            for k, mu_v in enumerate(scan_mu):
                fp = [False] * model.config.npars
                fp[poi_idx] = True
                ip2 = list(best)
                ip2[poi_idx] = float(mu_v)
                try:
                    _, t_nll = mle.fit(
                        full_data, model, init_pars=ip2,
                        fixed_params=fp, return_fitted_val=True,
                    )
                    scan_nll[k] = float(t_nll)
                except Exception:
                    scan_nll[k] = float("nan")
            # Fit a parabola: 2NLL = a*(mu-b)^2 + c
            mask = np.isfinite(scan_nll)
            if mask.sum() >= 3:
                coeffs = np.polyfit(scan_mu[mask], scan_nll[mask], 2)
                a = coeffs[0]
                if a > 0:
                    result["mu_err"] = float(np.sqrt(1.0 / a))
        except Exception as exc:
            log.debug("mu_err scan failed for toy %d: %s", toy_idx, exc)

    return result


def fit_one_toy_worker(arg: tuple) -> dict:
    toy_idx, toy_data, ws_dict, phys_nps = arg
    return fit_one_toy(toy_idx, toy_data, ws_dict, phys_nps)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--suffix", type=str, default="",
                        help="Suffix matching generate_toys --suffix")
    parser.add_argument("--max-toys", type=int, default=None,
                        help="Truncate the toy list (for fast testing)")
    parser.add_argument("--workers", type=int, default=1,
                        help="Parallel worker count (1 = serial)")
    args = parser.parse_args()

    suffix = f"_{args.suffix}" if args.suffix else ""
    toys_path = PHASE4B_OUT / f"toys{suffix}.npz"
    if not toys_path.exists():
        raise FileNotFoundError(f"Toys not found: {toys_path}")

    log.info("Loading toys from %s", toys_path)
    z = np.load(toys_path)
    toys = z["toys"]
    if args.max_toys is not None:
        toys = toys[: args.max_toys]
    n_toys = toys.shape[0]
    log.info("  %d toys × %d bins", n_toys, toys.shape[1])

    log.info("Loading workspace from %s", WS_PATH)
    ws_dict = json.loads(WS_PATH.read_text())
    ws = pyhf.Workspace(ws_dict)
    model = ws.model()
    phys_nps = physics_np_names(model)
    log.info("  Tracking %d physics NPs", len(phys_nps))

    t0 = time.time()
    results: list[dict] = []
    if args.workers <= 1:
        for i in range(n_toys):
            r = fit_one_toy(i, toys[i], ws_dict, phys_nps)
            results.append(r)
            if (i + 1) % 25 == 0 or i == n_toys - 1:
                ok_count = sum(1 for x in results if x["ok"])
                elapsed = time.time() - t0
                rate = (i + 1) / elapsed
                eta = (n_toys - i - 1) / max(rate, 1e-6)
                log.info("  Toy %d/%d  ok=%d  rate=%.2f/s  ETA=%.0fs",
                         i + 1, n_toys, ok_count, rate, eta)
    else:
        log.info("Running with %d workers", args.workers)
        with ProcessPoolExecutor(max_workers=args.workers) as exe:
            futures = {
                exe.submit(fit_one_toy_worker,
                           (i, toys[i], ws_dict, phys_nps)): i
                for i in range(n_toys)
            }
            done = 0
            for fut in as_completed(futures):
                r = fut.result()
                results.append(r)
                done += 1
                if done % 25 == 0 or done == n_toys:
                    ok_count = sum(1 for x in results if x["ok"])
                    elapsed = time.time() - t0
                    log.info("  Done %d/%d  ok=%d  rate=%.2f/s",
                             done, n_toys, ok_count, done / elapsed)
        results.sort(key=lambda r: r["toy_idx"])

    elapsed = time.time() - t0
    ok_count = sum(1 for x in results if x["ok"])
    log.info("Refit complete: %d/%d ok in %.1fs (%.2f/s)",
             ok_count, n_toys, elapsed, n_toys / max(elapsed, 1e-6))

    out = PHASE4B_OUT / f"refit_results{suffix}.json"
    write_json(out, {
        "n_toys": n_toys,
        "n_ok": ok_count,
        "wall_seconds": elapsed,
        "results": results,
    })


if __name__ == "__main__":
    main()
