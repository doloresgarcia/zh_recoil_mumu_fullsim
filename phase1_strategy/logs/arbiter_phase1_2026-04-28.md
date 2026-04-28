# Arbiter Session Log — Phase 1 Strategy v1

**Session:** arbiter_phase1
**Date:** 2026-04-28
**Iteration:** 1

## Context

Three reviewers completed Phase 1 review of `STRATEGY.md`:
- Physics: APPROVE w/ comments (1A 4B 4C)
- Critical: ITERATE (9A 9B 6C)
- Constructive: ITERATE (2A 6B 5C)

Tasked with adjudication. Read all three reviews, the artifact, methodology
§06-review, conventions/extraction.md, conventions/fcc_ee.md, and
verified disputed claims directly against `papers/2512.21290v2.pdf` pages
2-7 and 13-17.

## Independent paper verification

Confirmed the following load-bearing facts by reading the paper PDF directly:

- §3.2 page 5: "Detector simulation and response are performed with DELPHES"
  (paper is Delphes-only; Critical A.1 chain mismatch correct).
- §5.2 page 14: "Background processes ... are assigned a normalization
  uncertainty of 1%, consistent with theoretical predictions or dedicated
  measurements" (no per-process derivation; Critical A.3 + Constructive
  A2 correct).
- §5.2 page 15: "Other systematic effects ... have been evaluated and
  found to be negligible compared to the statistical precision."
- §6 page 16: "Systematic effects have been evaluated and found to be
  negligible compared to the statistical precision (see Section 5.2)"
  (Physics F1 correct: paper explicitly says "negligible", not 0.0948%).
- Table 1 page 16: μμ at 240 GeV = ±0.68% (strategy target correct).
- §3.1 page 4: BES = 222 (403) MeV at 240 (365) GeV (strategy correct).
- §3.2 page 5: σ_pT/pT = 0.15% at 50 GeV (strategy correct).
- §7 page 17 Fig 10: stat unc on μμ selection eff = ±0.68% (anchor for B11).
- §7 page 17: 5% perturbation definition correctly transcribed in strategy.
- §2 page 4: signal includes Z(ττ)H + Z(νν)H + ν_eν̄_eH/e⁺e⁻H fusion
  (Critical B.4 correct — strategy's §8.1 "not applicable" is wrong).

## Adjudication summary

- 8 Cat A retained: A1 chain mismatch, A2 [D7] mislabel, A3 1% bkg norm
  uncited, A4 0.0948% vs paper "negligible", A5 10⁻⁵ vs 10⁻⁶ unreconciled,
  A6 bin width unsourced, A7 lumi misuse, A8 may→must.
- 12 Cat B (consolidated/deduplicated from physics + critical + constructive
  + 3 arbiter-raised).
- 16 Cat C (mostly Constructive's stretch goals + Physics's wording fixes
  + Critical's reference-table thinness items).

Critical A.2 (combine cross-check) downgraded to B1: pyhf vs Combine is
implementation parity not method-choice parity, so methodology rule is
satisfied; but timing (Phase 5/conditional) is a real concern.

## Motivated-reasoning check fired on

- A1: limitation acknowledged in prose but not propagated to result/uncertainty.
- B1: "will be addressed later" without consequences for current verdict.

## Regression checklist

No Phase 1 regression triggers active. BES dominance flag is contingent
on Phase 4a; A4 and A5 commit the executor to perform the single-source
audit at Phase 4a, which contains the risk.

## Verdict

ITERATE. Iteration 1 of 10. No escalation. Fix agent spawned to address
all 8 Cat-A and 12 Cat-B items; Cat-C applied inline. Re-review with
existing panel + 1 fresh citation-focused reviewer.

## Outputs

- `phase1_strategy/review/arbiter/strategy_v1_ARBITER.md` — full
  adjudication (8 Cat-A, 12 Cat-B, 16 Cat-C, prioritized remediation
  list for the fixer agent).
