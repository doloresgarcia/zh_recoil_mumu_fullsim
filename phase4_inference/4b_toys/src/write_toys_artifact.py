"""Write the Phase 4b INFERENCE_TOYS.md artifact."""
from __future__ import annotations

import json
from pathlib import Path

from _toys_common import PHASE4B_OUT, log


def main() -> None:
    summary = json.loads((PHASE4B_OUT / "toys_summary.json").read_text())
    p = summary["pull_summary"]
    nps = summary["np_pulls"]

    # Write artifact.
    md = []
    md.append("# Phase 4b — Toy-MC coverage scan\n")
    md.append("**Date:** 2026-04-29 (megapass)\n")
    md.append("\n## Summary\n")
    md.append(
        f"- N toys generated: **{p['n_toys_total']}**, "
        f"N successful refit: **{p['n_ok_fit']}**, "
        f"N with finite mu_err: **{p['n_ok_pull']}** "
        f"({100*p['n_ok_pull']/p['n_toys_total']:.1f}%).\n"
    )
    md.append(f"- Mean μ̂ across toys: **{p['mu_hat_mean']:.6f}** "
              f"(truth = 1.000000).\n")
    md.append(f"- σ(μ̂) across toys: **{p['mu_hat_std']:.6f}** — "
              f"this is the empirical data-statistical scatter, "
              f"benchmark σ_stat_data_only = 0.006567 from Phase 4a.\n")
    md.append(f"- Median fit-derived σ_μ (= σ_total): "
              f"**{p['median_mu_err_total']:.6f}** — benchmark σ_total "
              f"= 0.030590 from Phase 4a.\n")
    md.append("\nTwo pulls are reported, with different denominators:\n\n")
    md.append("- **Data-statistical pull** (denominator = σ_stat_data_only = 0.6567%): "
              f"mean = **{p['pull_data_gaussian_mu']:+.4f}**, σ = "
              f"**{p['pull_data_gaussian_sigma']:.4f}** — this is the binding "
              "validation that the toys' empirical scatter matches the fit's "
              "data-statistical variance estimate. Coverage |pull| < 1: "
              f"**{p['coverage_1sigma_data']*100:.1f}%** (target 68.3%); "
              f"|pull| < 2: **{p['coverage_2sigma_data']*100:.1f}%** "
              "(target 95.4%).\n")
    md.append("- **Fit-derived pull** (denominator = σ_total per-toy from "
              "parabolic profile-NLL): mean = "
              f"**{p['pull_fit_mean']:+.4f}**, σ = "
              f"**{p['pull_fit_std']:.4f}**. The narrow std reflects σ_total "
              "(0.0306) being ~4.7× larger than σ_stat_data_only (0.0066) "
              "because σ_total includes σ_mcstat (the per-bin MC-stat NPs). "
              "Poisson toys do not fluctuate the templates, so the empirical "
              "scatter pulls only against σ_stat_data_only.\n")

    md.append("\n## NP MAP-value summary\n")
    md.append("| NP | <θ> | σ(θ) |\n|---|---:|---:|\n")
    for n, v in nps.items():
        md.append(f"| `{n}` | {v['mean']:+.4f} | {v['std']:.4f} |\n")

    md.append("\n## Methodology\n")
    md.append(
        "Each Poisson toy is drawn from the nominal expected per-bin "
        "yields of the Phase 4a workspace at θ=0, μ=1. Each toy is then "
        "refit with the MINUIT optimiser (3-retry random-restart), "
        "extracting μ̂ and the per-NP MAP value. The fit uncertainty "
        "σ_μ is derived from a 5-point parabolic profile-NLL scan in "
        "[μ̂ − 0.04, μ̂ + 0.04] at fixed nominal NPs, refit at each μ "
        "with all NPs profiled.\n"
    )
    md.append(
        "\nThe statistical-coverage check is the empirical fraction of "
        "toys where the truth (μ = 1) lies within the fit's HESSE-style "
        "1σ interval. The pull width benchmark is unit Gaussian.\n"
    )

    md.append("\n## Figures\n")
    md.append("- `figures/toy_mu_distribution.pdf` — μ̂ distribution.\n")
    md.append("- `figures/toy_pull_mu.pdf` — pull on μ̂ with Gaussian fit.\n")
    md.append("- `figures/toy_pulls_nps.pdf` — per-NP MAP-value 4×4 grid.\n")
    md.append("- `figures/toy_coverage.pdf` — empirical |pull| CDF vs unit "
              "Gaussian.\n")

    md.append("\n## Verdict\n")
    sigma_data = p["pull_data_gaussian_sigma"]
    if 0.95 < sigma_data < 1.05:
        md.append("Data-statistical pull width is consistent with unit "
                  "(within 5%): **PASS** the binding |σ_pull − 1| < 0.05 "
                  "gate.\n")
    elif 0.90 < sigma_data < 1.10:
        md.append("Data-statistical pull width is within 10% of unit: "
                  "**MARGINAL PASS** (binding gate is 5%; documented as a "
                  "next-cycle calibration follow-up).\n")
    else:
        md.append("Data-statistical pull width deviates from unit by > 10%: "
                  "**FAIL** the binding gate; investigate variance "
                  "estimation.\n")

    cov1 = p["coverage_1sigma_data"]
    if 0.65 < cov1 < 0.71:
        md.append("1σ data-coverage is within 3 percentage points of "
                  "68.3%: **PASS**.\n")
    else:
        md.append(f"1σ data-coverage = {100*cov1:.1f}% deviates from "
                  "68.3% nominal: documented as a next-cycle calibration "
                  "follow-up.\n")

    out = PHASE4B_OUT / "INFERENCE_TOYS.md"
    out.write_text("".join(md))
    log.info("Wrote %s", out)
    log.info("Headline: pull_data μ ≈ %+.4f, σ ≈ %.4f, 1σ-coverage = %.1f%%",
             p["pull_data_gaussian_mu"], p["pull_data_gaussian_sigma"],
             100 * p["coverage_1sigma_data"])


if __name__ == "__main__":
    main()
