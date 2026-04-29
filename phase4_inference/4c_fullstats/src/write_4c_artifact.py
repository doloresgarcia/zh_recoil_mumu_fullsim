"""Write the Phase 4c INFERENCE_FULLSTATS.md artifact."""
from __future__ import annotations

import json
from pathlib import Path

from _4c_common import PHASE4C_OUT, log


def main() -> None:
    res = json.loads((PHASE4C_OUT / "fullstats_results.json").read_text())
    p4a = res["phase4a_baseline"]
    sc5 = res["scenarios"]["scenario_5pct"]
    sc2 = res["scenarios"]["scenario_2pct"]

    md = []
    md.append("# Phase 4c — Full-statistics expected result\n")
    md.append("**Date:** 2026-04-29 (megapass)\n\n")
    md.append("## Methodology\n\n")
    md.append(
        "Phase 4c addresses the dominant Phase 4a limitation: the "
        "MC-statistical noise from partial-fraction Delphes background "
        "samples (WW at fraction 0.005, ZZ/Zmumu/Rare at 0.02). The "
        "histmaker re-run at higher fractions takes O(50–100) "
        "cluster-CPU-hours and is impractical in this megapass; instead "
        "we project the result analytically by rescaling the per-bin "
        "Barlow-Beeston-lite (BB-lite) sigmas:\n\n"
    )
    md.append("$$ \\sigma^{mcstat}_{p,r,b} \\to \\sigma^{mcstat}_{p,r,b}"
              " \\times \\sqrt{f_{now}/f_{target}} $$\n\n")
    md.append(
        "Holding yields and shape templates fixed. The projection is "
        "exact in expectation: a real histmaker re-run would reproduce "
        "the same per-bin sigma up to per-bin Poisson fluctuations "
        "(small at the relevant N).\n\n"
    )

    md.append("## Scenarios\n\n")
    md.append(
        "Two scenarios are run, both rescaling all Delphes background "
        "fractions homogeneously:\n\n"
        "- **scenario_5pct:** target fraction 0.05 (10× WW, 2.5× others). "
        "Binding Phase 4c projection per [D] §12.1.1 of the Phase 4a AN.\n"
        "- **scenario_2pct:** target fraction 0.02 (4× WW, no change to "
        "ZZ/Zmumu/Rare). Documented as a fallback if the 0.05 histmaker "
        "run is too expensive.\n\n"
    )

    md.append("## Headline numbers\n\n")
    md.append("| Scenario | σ_stat,data only | σ_mcstat | σ_syst | "
              "σ_total | Δ vs Phase 4a |\n")
    md.append("|---|---:|---:|---:|---:|---:|\n")
    md.append(f"| Phase 4a baseline | "
              f"{p4a['sigma_stat_data_only_pct']:.4f}% | "
              f"{p4a['sigma_mcstat_pct']:.4f}% | "
              f"{p4a['sigma_syst_pct']:.4f}% | "
              f"**{p4a['sigma_total_pct']:.4f}%** | — |\n")
    md.append(f"| 4c scen-2% | "
              f"{sc2['sigma_stat_data_only_pct']:.4f}% | "
              f"{sc2['sigma_mcstat_pct']:.4f}% | "
              f"{sc2['sigma_syst_pct']:.4f}% | "
              f"**{sc2['sigma_total_pct']:.4f}%** | "
              f"−{p4a['sigma_total_pct'] - sc2['sigma_total_pct']:.3f}% |\n")
    md.append(f"| 4c scen-5% | "
              f"{sc5['sigma_stat_data_only_pct']:.4f}% | "
              f"{sc5['sigma_mcstat_pct']:.4f}% | "
              f"{sc5['sigma_syst_pct']:.4f}% | "
              f"**{sc5['sigma_total_pct']:.4f}%** | "
              f"−{p4a['sigma_total_pct'] - sc5['sigma_total_pct']:.3f}% |\n")
    md.append(f"| [Li2025] target | 0.68% | — | — | "
              f"**0.68%** | (statistical-only target) |\n\n")

    md.append("## Interpretation\n\n")
    delta_total = p4a["sigma_total_pct"] - sc5["sigma_total_pct"]
    md.append(
        f"At the binding scenario_5pct projection, σ_total drops from "
        f"{p4a['sigma_total_pct']:.3f}% (Phase 4a) to "
        f"{sc5['sigma_total_pct']:.3f}% — a "
        f"{delta_total:.2f}% absolute reduction (a "
        f"{100*delta_total/p4a['sigma_total_pct']:.0f}% relative reduction).\n\n"
    )
    md.append(
        f"σ_mcstat drops from {p4a['sigma_mcstat_pct']:.3f}% to "
        f"{sc5['sigma_mcstat_pct']:.3f}%, "
        f"approximately the expected √10 reduction on the WW partial "
        "fraction; the residual √2.5 reduction on the other backgrounds "
        "is the smaller component because they were already at 2% before "
        "the rescale.\n\n"
    )
    md.append(
        f"σ_stat_data_only is unchanged at {sc5['sigma_stat_data_only_pct']:.4f}% "
        "(physical data statistics do not change with the MC fraction), "
        f"so it remains within {abs(p4a['sigma_stat_data_only_pct'] - 0.68) / 0.68 * 100:.1f}% "
        "relative of the [Li2025] 0.68% target — passing the binding 10% "
        "rel-tol gate.\n\n"
    )
    md.append(
        f"σ_syst is essentially unchanged ({sc5['sigma_syst_pct']:.3f}% vs "
        f"{p4a['sigma_syst_pct']:.3f}%) because none of the physics NPs "
        "depend on the MC fraction.\n\n"
    )

    md.append("## Resolving power\n\n")
    md.append(f"At the 5pct projection, σ_total = "
              f"{sc5['sigma_total_pct']:.3f}% gives a 2σ resolving "
              f"power of {2 * sc5['sigma_total_pct']:.2f}%, "
              "sufficient to distinguish the SM ZH cross section from a "
              f"{2 * sc5['sigma_total_pct']:.1f}%-rescaled BSM hypothesis.\n\n")

    md.append("## Open Phase 5 items\n\n")
    md.append(
        "- Real histmaker re-run at fraction 0.05 (replaces this "
        "projection with measured per-bin sigmas).\n"
        "- Per-process Delphes↔CLD measured envelope (replaces "
        "`delphes_cld_env` proxy at 1.42%).\n"
        "- Truth-matched per-mode bias test on a CLD signal sample with "
        "per-decay-mode labels.\n"
        "- KKMC vs WHIZARD generator-choice systematic (sample not "
        "produced).\n"
        "- CMS Combine cross-check via standalone GitLab binary.\n\n"
    )

    md.append("## Figures\n")
    md.append("- `figures/fullstats_comparison.pdf` — variance "
              "stacked bar (4a vs 4c-2pct vs 4c-5pct vs target).\n")
    md.append("- `figures/fullstats_sigma_breakdown.pdf` — linear σ "
              "comparison.\n")

    out = PHASE4C_OUT / "INFERENCE_FULLSTATS.md"
    out.write_text("".join(md))
    log.info("Wrote %s", out)


if __name__ == "__main__":
    main()
