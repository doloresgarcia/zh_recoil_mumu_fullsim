# Constructive Reviewer — Phase 1 session log

**Session:** phase1 constructive review
**Date:** 2026-04-28 06:24:17
**Artifact under review:** `phase1_strategy/outputs/STRATEGY.md`
**Reference:** `papers/2512.21290v2.pdf` (Li et al. 2025)

## Reads completed

- `agents/constructive_reviewer.md` — role definition, prompt template
- `methodology/06-review.md` — review classification, evidence rules,
  Phase 1 focus
- `phase1_strategy/CLAUDE.md` — phase requirements
- `CLAUDE.md` — project instructions, regression checklist
- `conventions/fcc_ee.md` — FCC-ee domain, dual-sim, required systematics
- `conventions/extraction.md` — extraction methodology, required systematics,
  pitfalls (luminosity circularity, calibration independence)
- `prompt.md` — physics prompt (target precision ≲1%; pitfalls 1-4)
- `phase1_strategy/outputs/STRATEGY.md` — artifact (15 sections)
- `phase1_strategy/outputs/plan.md` — execution plan
- `papers/2512.21290v2.pdf` (all 21 pages, 2 read passes)

## Key cross-checks against the paper (evidence-based)

- Table 1: Z(μμ)H @ 240 GeV = ±0.68% — **matches strategy §3.1, 3.2** ✓
- §3.1: BES = 0.185% (222 MeV) @ 240 GeV — **matches strategy §2.3** ✓
- §3.2: σ(p_T)/p_T = 0.15% at p ≃ 50 GeV — **matches strategy §2.3** ✓
- §4.1: A=0.6, B=0.4, m_Z=91.2, m_H=125 — **matches strategy §6.1** ✓
- §5.1: AUC ≈ 0.95 in muon channel — **matches strategy §6.3** ✓
- §5.2: BDT threshold 0.83 (μμ) at 240 GeV — **matches strategy §6.3** ✓
- §5.2: 1% normalization on each background — **matches strategy** ✓
- Table 2 (μμ column): {bb:-0.01, cc:+0.00, ss:-0.01, gg:+0.00,
  μμ:+0.09, ττ:-0.01, ZZ*:+0.34, WW*:-0.01, Zγ:+0.36, γγ:+0.00,
  inv:+0.01} — **matches strategy §9** ✓ (note: strategy lists in order
  including μμ:+0.09 which agrees)
- **§3.2: detector model is DELPHES with modified IDEA**, NOT CLD full-sim —
  the published paper uses fast simulation. The prompt and strategy
  switch this analysis to CLD full-sim. This is a meaningful divergence
  from the reference but is intentional and stated.

## Sub-assertions verified

- §5.2 paper: "Other systematic effects, such as uncertainties on the
  center-of-mass energy or the beam energy spread, have been evaluated
  and found to be negligible compared to the statistical precision."
  → Strategy §3.3 quotes 0.0948% combined systematic from FCC report
  Fig 42. The two are NOT identical but consistent: paper says
  "negligible compared to 0.68%" — 0.094% ≪ 0.68% qualifies.
- Paper §5 says BDT input list is 9 lepton-only variables; strategy
  §6.3 lists 9 variables matching ✓
- Paper §3.1: sample list (WHIZARD3+PYTHIA6 for ee→ZH, PYTHIA8 for
  diboson, WHIZARD3+PYTHIA6 for fermion pairs) — strategy §4.1
  matches ✓

## Findings (drafted, then written to review)

See `phase1_strategy/review/constructive/strategy_v1_CONSTRUCTIVE_REVIEW.md`
for the full review.

Summary count:
- Category A: 2
- Category B: 6
- Category C: 5
- STRENGTHS: 7

## Notes for the orchestrator / arbiter

- The most consequential finding is **Finding A1** (single-chain framing
  is dressed as a design choice when the reference paper itself uses
  Delphes — not CLD — so the [D7] "no dual-chain" rationale should be
  re-stated). This is honest framing.
- **Finding A2**: the 1% per-process Gaussian on background normalisation
  is asserted as the paper's value, but the paper's §5.2 says "consistent
  with theoretical predictions or dedicated measurements" — it does not
  itself derive the 1% from per-process theory uncertainties. The
  strategy should state per-process theory σ values for WW, ZZ, Z/γ*→μμ.
- Several Category B findings recommend strengthening the bias-test
  programme, the resolution-recovery plan, and the µµ shape information
  exploitation.

## End of log
