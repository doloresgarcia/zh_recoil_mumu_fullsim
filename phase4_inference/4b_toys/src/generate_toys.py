"""Generate Poisson toys from the nominal Phase 4a workspace.

Each toy is an array of per-bin observed counts drawn from
Poisson(model_expected_at_nominal_NPs). Optionally, the per-bin
expected yields are themselves jittered by the per-bin BB-lite sigma
to reproduce the MC-statistical noise component (the "full toy"
that pulls under both data Poisson AND template variation).

For Phase 4b we generate Poisson-only toys: the empirical scatter
across these toys is the data-statistical scatter (σ_stat_data_only),
not σ_total. This is the relevant validation: it confirms the fit
correctly recovers the data-only variance. The full-template-variation
toy (which would pull σ_total) requires sampling the per-bin yields
under their BB-lite priors, an operation pyhf does not support
natively. See INFERENCE_TOYS.md for the methodology discussion.

Usage:
    pixi run p4b-toys-gen          # default: 1000 toys
    pixi run p4b-toys-gen --n 200  # custom count
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pyhf

from _toys_common import PHASE4A_OUT, PHASE4B_OUT, log, write_json

WS_PATH = PHASE4A_OUT / "model_workspace.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=1000, help="Number of toys")
    parser.add_argument("--seed", type=int, default=20260428, help="RNG seed")
    parser.add_argument("--suffix", type=str, default="",
                        help="Optional output suffix for parallel runs")
    args = parser.parse_args()

    if not WS_PATH.exists():
        raise FileNotFoundError(f"Workspace not found: {WS_PATH}")

    log.info("Loading workspace from %s", WS_PATH)
    ws = pyhf.Workspace(json.loads(WS_PATH.read_text()))
    model = ws.model()
    log.info("Workspace: %d channels, %d bins, %d parameters",
             len(ws.channels),
             sum(model.config.channel_nbins.values()),
             model.config.npars)

    # Nominal expected yields at theta=0, mu=1.
    init = list(model.config.suggested_init())
    expected = np.asarray(model.expected_data(init, include_auxdata=False))
    n_bins = expected.shape[0]
    log.info("Nominal expected total = %.1f over %d bins (mean %.1f / bin)",
             expected.sum(), n_bins, expected.mean())

    rng = np.random.default_rng(args.seed)
    log.info("Generating %d Poisson toys (seed=%d) ...", args.n, args.seed)
    t0 = time.time()
    toys = rng.poisson(lam=expected, size=(args.n, n_bins)).astype(np.float64)
    log.info("  Toys shape %s in %.1fs", toys.shape, time.time() - t0)

    # Persist as compressed npz.
    suffix = f"_{args.suffix}" if args.suffix else ""
    out = PHASE4B_OUT / f"toys{suffix}.npz"
    np.savez_compressed(out,
                        toys=toys,
                        nominal_expected=expected,
                        seed=args.seed,
                        n_toys=args.n)
    log.info("Wrote %s (%.2f MB)", out, out.stat().st_size / 1e6)

    write_json(PHASE4B_OUT / f"toys_meta{suffix}.json", {
        "n_toys": int(args.n),
        "seed": int(args.seed),
        "n_bins": int(n_bins),
        "nominal_expected_sum": float(expected.sum()),
        "workspace": str(WS_PATH.relative_to(WS_PATH.parents[3])),
    })


if __name__ == "__main__":
    main()
