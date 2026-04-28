"""Build the Phase 4a pyhf HistFactory workspace.

Reads the Phase 3 scored training tree, builds nominal templates per
(sample, BDT region), and emits a pyhf workspace JSON with:

- POI: ``mu`` (Gaussian-unconstrained, signal strength of ZH).
- 2 channels: ``low_mva`` (BDT in [BDT_LO, BDT_OP)), ``high_mva`` (BDT >= BDT_OP).
- 5 samples: ZH (signal), WW, ZZ, Zmumu, Rare.
- Modifiers per [D5]/[D8]/§8.x (priors LOCKED):
  * ``lumi`` — 1e-3 normsys, 100% correlated across all samples (lumimodifier).
  * ``norm_<bkg>`` — 1% Gaussian normsys per background sample (uncorrelated).
  * ``bkg_lumi_corr`` — implicit through ``lumi`` modifier above.
  * ``mu_id_iso_eff`` — 0.2% normsys (= 2x 0.1% per muon, fully correlated).
  * Shape NPs (BES, sqrts, muon scale, muon resolution, ISR, FSR,
    Delphes-CLD envelope) are added by ``build_variations.py`` after this
    script writes the nominal workspace.

The shape NPs are added in a follow-up step so this script remains a
fast, deterministic nominal-template builder. Workspaces are written to
``outputs/model_workspace_nominal.json``; the variations script merges in
shape modifiers and writes ``outputs/model_workspace.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from _common import (
    BACKGROUND_SAMPLES,
    BIN_EDGES,
    PHASE4A_OUT,
    REGIONS,
    SAMPLES,
    build_nominal_templates,
    load_events,
    log,
    write_json,
)


def build_nominal_workspace() -> dict:
    """Return the nominal pyhf workspace (no shape modifiers yet)."""
    ev = load_events()
    yields, sumw2 = build_nominal_templates(ev)

    # Sanity log.
    for sample in SAMPLES:
        total = sum(yields[(sample, r)].sum() for r in REGIONS)
        log.info(
            "Sample %s: total = %.1f events (low_mva %.1f, high_mva %.1f)",
            sample,
            total,
            yields[(sample, "low_mva")].sum(),
            yields[(sample, "high_mva")].sum(),
        )

    channels = []
    for region in REGIONS:
        samples_block = []
        for sample in SAMPLES:
            mods: list[dict] = []
            # Per [D5] luminosity 1e-3 correlated across all samples.
            mods.append(
                {
                    "name": "lumi",
                    "type": "normsys",
                    "data": {"hi": 1.001, "lo": 0.999},
                }
            )
            # Per [D8] / STRATEGY §8.3.1 1% Gaussian per background.
            if sample in BACKGROUND_SAMPLES:
                mods.append(
                    {
                        "name": f"norm_{sample}",
                        "type": "normsys",
                        "data": {"hi": 1.01, "lo": 0.99},
                    }
                )
            # Per STRATEGY §8.3 muon ID/iso 0.1% per muon × 2 muons fully correlated.
            mods.append(
                {
                    "name": "mu_id_iso_eff",
                    "type": "normsys",
                    "data": {"hi": 1.002, "lo": 0.998},
                }
            )
            # Signal strength POI ('mu') only on the ZH sample.
            if sample == "ZH":
                mods.append({"name": "mu", "type": "normfactor", "data": None})
            # MC stat noise per-bin Barlow-Beeston-lite (`staterror`).
            # pyhf joins identical-name `staterror` modifiers across samples
            # in the same channel into a SHARED per-bin NP — so the total
            # parameter count is 50 bins × 2 channels = 100 BB-lite NPs (not
            # 500 as a naive count would suggest). The shared NP is the
            # standard Barlow-Beeston-lite construction.
            sw2 = sumw2[(sample, region)]
            yld = yields[(sample, region)]
            stat_sigma = np.sqrt(np.maximum(sw2, 0.0))
            mods.append(
                {
                    "name": f"mcstat_{region}",  # shared across samples in the channel
                    "type": "staterror",
                    "data": stat_sigma.tolist(),
                }
            )
            samples_block.append(
                {
                    "name": sample,
                    "data": yld.tolist(),
                    "modifiers": mods,
                }
            )
        channels.append({"name": region, "samples": samples_block})

    # Asimov data = sum of nominals per channel.
    obs = []
    for region in REGIONS:
        total = np.zeros_like(yields[("ZH", region)])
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

    workspace = {
        "channels": channels,
        "observations": obs,
        "measurements": measurements,
        "version": "1.0.0",
    }
    return workspace


def main() -> None:
    ws = build_nominal_workspace()
    out = PHASE4A_OUT / "model_workspace_nominal.json"
    write_json(out, ws)
    # Also a human-readable summary.
    summary_lines: list[str] = []
    summary_lines.append("Phase 4a nominal workspace summary\n")
    summary_lines.append(f"  Channels: {len(ws['channels'])} ({', '.join(c['name'] for c in ws['channels'])})\n")
    for ch in ws["channels"]:
        summary_lines.append(f"  Channel {ch['name']}:\n")
        for s in ch["samples"]:
            mods = ", ".join(m["name"] for m in s["modifiers"])
            summary_lines.append(
                f"    {s['name']:<8s} sum yield = {sum(s['data']):.1f}, modifiers = {mods}\n"
            )
    obs_path = PHASE4A_OUT / "model_summary.txt"
    obs_path.write_text("".join(summary_lines))
    log.info("Wrote %s", obs_path)


if __name__ == "__main__":
    main()
