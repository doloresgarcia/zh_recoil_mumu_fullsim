# Critical reviewer session log — Phase 1 (Strategy)

Session: 2026-04-28 critical reviewer
Artifact under review: phase1_strategy/outputs/STRATEGY.md
Plan: phase1_strategy/outputs/plan.md
Project state: experiment_log.md, COMMITMENTS.md
Reference paper: papers/2512.21290v2.pdf
FCC report: papers/ZH_mass_x_sec_Final_Report_2025.pdf

## Reads completed

- agents/critical_reviewer.md (full agent definition, prompt template)
- methodology/06-review.md §6 entirety (reviewer framing, evidence rules,
  arbiter dismissal rules, regression triggers, validation target rule)
- methodology/03-phases.md §3.0 + Phase 1 + relevant Phase 3 selection
  sanity gates
- phase1_strategy/CLAUDE.md
- CLAUDE.md (project)
- conventions/fcc_ee.md (mandatory at Phase 1)
- conventions/extraction.md (technique applies)
- conventions/unfolding.md (does NOT apply — confirmed)
- conventions/search.md (does NOT apply — confirmed)
- prompt.md (binding pitfalls list — 4 numbered pitfalls)
- phase1_strategy/outputs/STRATEGY.md (artifact under review)
- phase1_strategy/outputs/plan.md
- experiment_log.md
- COMMITMENTS.md
- papers/2512.21290v2.pdf (full 22 pages — Sections 1-8, Tables 1, 2,
  Figures 1-10, references)
- papers/ZH_mass_x_sec_Final_Report_2025.pdf (TOC pages 1-3 — confirms
  §6.1 BES, §6.2 ISR, §6.3 COM, §6.4 LEPSCALE structure; full report
  not read, but ToC and Section 3.2 verified for the published paper)

## Sweep summary

KEEP-LOOKING sweep produced 9 Category A, 9 Category B, 6 Category C
findings. Major lines of attack:

1. **Chain mismatch with reference paper.** Paper is fully Delphes IDEA;
   strategy primary signal sim is CLD. Cascades into method parity,
   prior values, Delphes-borrowed background systematic, and
   single-chain justification. → A.1.
2. **Method-parity Combine cross-check is conditional.** Methodology
   requires it alongside the primary at Phase 4a. → A.2.
3. **Numeric priors copied without verifiable citations.** Background
   norm 1% (A.3), muon scale 10⁻⁵ (A.4), lumi 10⁻³ (A.7), BES 1%
   (A.8) all carry the methodology #6.4 single-source-domination
   audit obligation but the strategy treats them as "from the paper
   / FCC report" without page numbers or quotations.
4. **Decision-vs-constraint mislabel for [D7].** Single-chain
   abandonment is [A]-class per methodology, not [D]. → A.5.
5. **Bin-width binding choice asserted without source.** 1 GeV bins
   on a σ_core ≈ 0.7 GeV peak. → A.6.
6. **Bias-test pass criterion soft on regression trigger.** "may"
   trigger regression should be "must". → A.9.
7. **Conventions row sweep** revealed multiple deferred-to-Phase-3
   "Verified" claims (B.2), missing operating-point gate (B.6) and
   closure-test commitment (B.7), and the "single signal process"
   classification missing the Z(ττ)H/Z(νν)H/VVH inclusion (B.4).
8. **Reference-implementation parity table** has only 5 rows with
   actual line numbers; the rest say "(in jeyserma code as same
   value)" without verification. → B.9.

Adversarial-stance probes confirmed in the review.

Output written to:
phase1_strategy/review/critical/strategy_v1_CRITICAL_REVIEW.md
