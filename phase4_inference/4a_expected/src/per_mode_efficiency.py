"""Per-mode selection efficiency [B11] proxy from published Li2025 Tbl 2 / FCC Tbl 13.

Phase 3 §10.6 deferred the truth-mode efficiency calculation to Phase 4a [D9].
The CLD signal sample is inclusive H decays without per-mode truth labels at
this production. The Phase 4a published-anchored proxy is:

  spread = max(|bias_X|) − min(|bias_X|) over the 11 modes — FROM Li2025 Tbl 2 column.

This is the same number as the bias-test max divergence (since each mode's
bias is dominated by the per-mode efficiency drift relative to the inclusive
average). The spread × 100 / 0.68% gives the relative magnitude in units of
the binding precision target.

Pass criterion: spread < 0.68% absolute (STRATEGY §6.5 binding).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from _common import PHASE4A_OUT, log, write_json

# Li2025 Tbl 2 p.18 Z(μμ)H 240 GeV column with 5% B(H→X) bias (%).
LI2025_BIAS = {
    "bb": -0.01,
    "cc": +0.00,
    "ss": -0.01,
    "gg": +0.00,
    "mumu": +0.09,
    "tautau": -0.01,
    "ZZstar": +0.34,
    "WWstar": -0.01,
    "Zgamma": +0.36,
    "gammagamma": +0.00,
    "invisible": +0.01,
}


def main() -> None:
    biases = np.array(list(LI2025_BIAS.values()), dtype=float)
    abs_biases = np.abs(biases)
    spread_max_min = float(abs_biases.max() - abs_biases.min())
    spread_full_range = float(biases.max() - biases.min())
    pass_062 = spread_max_min < 0.68

    rows = [{"mode": k, "bias_pct": v, "abs_bias_pct": abs(v)} for k, v in LI2025_BIAS.items()]
    rows.sort(key=lambda r: r["abs_bias_pct"], reverse=True)

    payload = {
        "rows": rows,
        "max_abs_bias_pct": float(abs_biases.max()),
        "spread_max_minus_min_pct": spread_max_min,
        "spread_full_range_pct": spread_full_range,
        "pass_062_gate": pass_062,
        "criterion": "spread (max − min |bias|) < 0.68% (STRATEGY §6.5 binding)",
        "method_note": (
            "Phase 4a published-anchored proxy per [D9] / plan §8. The CLD signal "
            "sample is inclusive H decays without per-mode truth labels at the "
            "spring-2024 production; the per-mode efficiency drift is therefore "
            "proxied from Li2025 Tbl 2 p.18 published bias values. Phase 4c will "
            "replace this with a truth-matched per-mode efficiency calculation."
        ),
    }
    write_json(PHASE4A_OUT / "per_mode_efficiency.json", payload)
    log.info("Max |bias| = %.3f%%, spread = %.3f%% (pass < 0.68%%: %s)",
             abs_biases.max(), spread_max_min, pass_062)


if __name__ == "__main__":
    main()
