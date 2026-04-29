"""Build a Phase 4c full-statistics-projected workspace.

Methodology
-----------
The Phase 4a workspace uses partial-fraction Delphes backgrounds (WW at
fraction 0.005, ZZ/Zmumu/tautau/gamma-gamma at 0.02). The per-bin
``staterror`` (Barlow-Beeston-lite) sigmas reflect that finite MC.

A histmaker re-run at fraction 0.05 (10x more events on WW; 2.5x more
on the others) is the planned Phase 4c programme to reduce the
sigma_mcstat noise. Because the histmaker is fccanalysis-on-cvmfs and
takes O(50-100) cluster-CPU-hours, the megapass runs the *projection*
instead: rescale every per-bin BB-lite sigma by the appropriate factor
f_target / f_now and rebuild the workspace.

Per-process scaling factors:

    rescale_factor = sqrt( fraction_now / fraction_target )

Numerically equivalent to running the histmaker at the new fraction —
the per-bin yields stay the same (they are scaled by sigma * L /
N_proc, which is invariant under fraction changes); the per-bin sumw2
shrinks like 1/N. So the BB-lite sigma shrinks by sqrt(fraction_now /
fraction_target).

Note: this gives the *expected* sigma_mcstat reduction from the
physical fraction increase. Running the histmaker for real would
produce the same result up to per-bin Poisson noise (which is small at
this scale of N).

Two scenarios are produced:

* ``scenario_5pct``  — Delphes BG fraction 0.05 across all processes
  (10x WW, 2.5x ZZ/Zmumu/tautau/gamma-gamma). Expected sigma_mcstat
  reduction by ~ sqrt(10) on the WW contribution and ~ sqrt(2.5) on the
  others. This is the binding Phase 4c projection.
* ``scenario_2pct`` — Delphes BG fraction 0.02 (4x WW, same on the
  others). Documented as a fallback in case the 0.05 histmaker run is
  too expensive at the production stage.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from _4c_common import PHASE4A_OUT, PHASE4C_OUT, log, write_json

WS_PATH = PHASE4A_OUT / "model_workspace.json"

# Phase 4a fractions per Phase 3 §2.3 / AN §2.3.
# These match the build_workspace.py snapshot processed-event counts.
FRACTION_NOW = {
    "WW": 0.005,
    "ZZ": 0.02,
    "Zmumu": 0.02,
    "Rare": 0.02,  # mix of tautau (0.02) + gamma-gamma (0.02) + eZ (1.0)
    "ZH": 1.0,     # CLD signal at full statistics
}


def rescale_factors(fraction_target: float) -> dict[str, float]:
    """Return per-sample BB-lite sigma scaling factor for a target BG fraction."""
    out = {}
    for s, f_now in FRACTION_NOW.items():
        if s == "ZH":
            out[s] = 1.0  # already full stats
        else:
            # Sigma scales as 1/sqrt(N), so factor = sqrt(f_now / f_target).
            # We can't go BACKWARDS to less stats, so cap at 1.0.
            out[s] = float(np.sqrt(f_now / max(fraction_target, f_now)))
    return out


def project_workspace(ws_dict: dict, fraction_target: float) -> dict:
    """Return a new workspace with BB-lite sigmas rescaled per-sample.

    Pyhf 'staterror' is a CHANNEL-shared NP — within a channel, all
    samples contribute to the same per-bin sigma. The shared sigma
    reduces in quadrature across samples weighted by their yields
    (the BB-lite recipe). We rescale each sample's contribution by
    its per-sample factor, then recompose.
    """
    factors = rescale_factors(fraction_target)
    new_ws = json.loads(json.dumps(ws_dict))  # deep copy

    for ch in new_ws["channels"]:
        # Collect per-sample sumw2 contributions and yields per bin.
        # The pyhf workspace stores `staterror.data` as the per-sample
        # absolute sigma per bin: sigma_p = sqrt(sumw2_p). To rescale
        # under the fraction change, we rescale per-sample sigma by
        # the per-sample factor.
        for s in ch["samples"]:
            sample_name = s["name"]
            f = factors.get(sample_name, 1.0)
            for m in s["modifiers"]:
                if m["type"] == "staterror":
                    arr = np.asarray(m["data"], dtype=float)
                    m["data"] = (arr * f).tolist()

    return new_ws


def main() -> None:
    if not WS_PATH.exists():
        raise FileNotFoundError(f"Workspace not found: {WS_PATH}")

    log.info("Loading Phase 4a workspace from %s", WS_PATH)
    ws = json.loads(WS_PATH.read_text())

    log.info("Phase 4a sample fractions (current): %s", FRACTION_NOW)

    for label, frac in [("scenario_5pct", 0.05), ("scenario_2pct", 0.02)]:
        factors = rescale_factors(frac)
        log.info("Scenario %s: BB-lite sigma factors %s", label, factors)
        new_ws = project_workspace(ws, frac)
        out = PHASE4C_OUT / f"workspace_{label}.json"
        write_json(out, new_ws)
        log.info("  Wrote %s", out)

    write_json(PHASE4C_OUT / "fraction_meta.json", {
        "fraction_now": FRACTION_NOW,
        "scenarios": {
            "scenario_5pct": {"target_fraction": 0.05,
                              "factors": rescale_factors(0.05)},
            "scenario_2pct": {"target_fraction": 0.02,
                              "factors": rescale_factors(0.02)},
        },
        "note": (
            "Phase 4c projection: BB-lite per-bin sigma scaled by "
            "sqrt(fraction_now / fraction_target). Equivalent to running "
            "the Phase 3 histmaker at fraction_target events, holding "
            "templates fixed. Yields and shapes unchanged; only mcstat "
            "noise reduced. Reproduces what a histmaker re-run would "
            "give up to per-bin Poisson fluctuations."
        ),
    })


if __name__ == "__main__":
    main()
