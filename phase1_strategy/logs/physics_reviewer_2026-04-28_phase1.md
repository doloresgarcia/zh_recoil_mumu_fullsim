# Physics reviewer session log — Phase 1 (zh_recoil_mumu)

**Session:** 2026-04-28
**Role:** Physics reviewer (senior collaboration / ARC stance, no methodology spec read)
**Artifact:** `phase1_strategy/outputs/STRATEGY.md` v1
**Reference:** `papers/2512.21290v2.pdf`

## Reads

- agents/physics_reviewer.md (full prompt template, skeptical-stance directives)
- prompt.md (founding physics question, four pitfalls, scope, samples)
- phase1_strategy/outputs/STRATEGY.md (v1, 718 lines)
- phase1_strategy/outputs/plan.md (executor's plan)
- papers/2512.21290v2.pdf, pages 1-19 (full paper) — read via Read tool with `pages: "1-20"`

## Key cross-checks

- Paper Table 1: μμ at 240 GeV = ±0.68% — strategy's binding target ✓
- Paper §5.2 final paragraph (page 15): "Other systematic effects ... have been evaluated and found to be negligible" — **conflicts** with strategy's 0.0948% BES claim.
- Paper Table 2: bias test results — strategy transcribes correctly.
- Paper Fig 8: BDT fit on m_recoil 100-150 GeV split into 2 BDT regions, threshold 0.83 for μμ at 240 GeV — matches strategy [D8].
- Paper §5.1: 9 leptonic BDT inputs, all dimuon-pair kinematics — matches strategy §6.3.
- Paper §4.1 Eq 4.1: χ² = 0.6·(m_ℓℓ − m_Z)² + 0.4·(m_recoil − m_H)² with m_Z = 91.2, m_H = 125, |m_ℓℓ − 125| < 3 GeV exclusion — matches strategy §6.1.

## Findings produced

- F1 (A): BES systematic target inconsistent with paper text
- F2 (B): BDT threshold re-optimization commitment
- F3 (B): Inclusive WW/ZZ + γγ→μμ generator cut
- F4 (B): Round-number ISR/FSR/μ-resolution envelopes need anchors
- F5 (C): μμ-only loses ee data constraint
- F6 (C): Model-independence text refinement
- F7 (B): Delphes-borrowed background envelope (Gaussian + BDT shape)
- F8 (C): Bias-test sign agreement with paper
- F9 (C): Precision target internally consistent

## Verdict

**APPROVE with comments.** F1 is Category A and must be reconciled (paper says systematics negligible; strategy commits to 0.0948% target — inconsistency). F3, F4, F7 are Category B improvements before Phase 3.

## Output

`phase1_strategy/review/physics/strategy_v1_PHYSICS_REVIEW.md` written.
