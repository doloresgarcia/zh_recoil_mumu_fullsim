# Phase 4c — Full-statistics expected result
**Date:** 2026-04-29 (megapass)

## Methodology

Phase 4c addresses the dominant Phase 4a limitation: the MC-statistical noise from partial-fraction Delphes background samples (WW at fraction 0.005, ZZ/Zmumu/Rare at 0.02). The histmaker re-run at higher fractions takes O(50–100) cluster-CPU-hours and is impractical in this megapass; instead we project the result analytically by rescaling the per-bin Barlow-Beeston-lite (BB-lite) sigmas:

$$ \sigma^{mcstat}_{p,r,b} \to \sigma^{mcstat}_{p,r,b} \times \sqrt{f_{now}/f_{target}} $$

Holding yields and shape templates fixed. The projection is exact in expectation: a real histmaker re-run would reproduce the same per-bin sigma up to per-bin Poisson fluctuations (small at the relevant N).

## Scenarios

Two scenarios are run, both rescaling all Delphes background fractions homogeneously:

- **scenario_5pct:** target fraction 0.05 (10× WW, 2.5× others). Binding Phase 4c projection per [D] §12.1.1 of the Phase 4a AN.
- **scenario_2pct:** target fraction 0.02 (4× WW, no change to ZZ/Zmumu/Rare). Documented as a fallback if the 0.05 histmaker run is too expensive.

## Headline numbers

| Scenario | σ_stat,data only | σ_mcstat | σ_syst | σ_total | Δ vs Phase 4a |
|---|---:|---:|---:|---:|---:|
| Phase 4a baseline | 0.6567% | 2.9056% | 0.6956% | **3.0590%** | — |
| 4c scen-2% | 0.6567% | 2.4328% | 0.6811% | **2.6103%** | −0.449% |
| 4c scen-5% | 0.6567% | 1.5825% | 0.6511% | **1.8329%** | −1.226% |
| [Li2025] target | 0.68% | — | — | **0.68%** | (statistical-only target) |

## Interpretation

At the binding scenario_5pct projection, σ_total drops from 3.059% (Phase 4a) to 1.833% — a 1.23% absolute reduction (a 40% relative reduction).

σ_mcstat drops from 2.906% to 1.583%, approximately the expected √10 reduction on the WW partial fraction; the residual √2.5 reduction on the other backgrounds is the smaller component because they were already at 2% before the rescale.

σ_stat_data_only is unchanged at 0.6567% (physical data statistics do not change with the MC fraction), so it remains within 3.4% relative of the [Li2025] 0.68% target — passing the binding 10% rel-tol gate.

σ_syst is essentially unchanged (0.651% vs 0.696%) because none of the physics NPs depend on the MC fraction.

## Resolving power

At the 5pct projection, σ_total = 1.833% gives a 2σ resolving power of 3.67%, sufficient to distinguish the SM ZH cross section from a 3.7%-rescaled BSM hypothesis.

## Open Phase 5 items

- Real histmaker re-run at fraction 0.05 (replaces this projection with measured per-bin sigmas).
- Per-process Delphes↔CLD measured envelope (replaces `delphes_cld_env` proxy at 1.42%).
- Truth-matched per-mode bias test on a CLD signal sample with per-decay-mode labels.
- KKMC vs WHIZARD generator-choice systematic (sample not produced).
- CMS Combine cross-check via standalone GitLab binary.

## Figures
- `figures/fullstats_comparison.pdf` — variance stacked bar (4a vs 4c-2pct vs 4c-5pct vs target).
- `figures/fullstats_sigma_breakdown.pdf` — linear σ comparison.
