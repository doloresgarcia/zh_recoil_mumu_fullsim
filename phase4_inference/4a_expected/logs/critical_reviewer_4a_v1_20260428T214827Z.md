# Critical reviewer session log — Phase 4a v1

**Session:** critical_4a_v1_20260428T214827Z
**Date:** 2026-04-28
**Reviewer:** critical (zh_recoil_mumu)
**Artifacts under review:**
- `phase4_inference/4a_expected/outputs/INFERENCE_EXPECTED.md`
- `phase4_inference/4a_expected/outputs/ANALYSIS_NOTE_4a_v1.pdf`
- `phase4_inference/4a_expected/outputs/*.json`
- `phase4_inference/4a_expected/src/*.py`

## Reading log

1. `agents/critical_reviewer.md` — full prompt (213 lines), used
   adversarial-stance + show-your-work + keep-looking + decision-label
   traceability paradigms.
2. `methodology/06-review.md` — §6.1 (categories), §6.3 (framing), §6.4
   Phase 4a focus, §6.7 regression triggers, §6.8 validation target.
3. `phase4_inference/CLAUDE.md` — physics correctness gates 1-6, alarm
   bands, completeness self-check, [D]-label traceability.
4. `CLAUDE.md` — regression checklist (single source > 80% of syst,
   commitments fulfilled, fit-triviality).
5. `conventions/fcc_ee.md`, `conventions/extraction.md` — convention
   coverage row-by-row.
6. `phase1_strategy/outputs/STRATEGY.md` — read §1, §3, §6, §7, §8, §11,
   §12, §13, §14 for [D]-label commitments and binding gates.
7. `COMMITMENTS.md` — Phase 4a status block (lines 6-25); cross-checked
   against STRATEGY [D]-labels.
8. `phase3_selection/outputs/SELECTION.md` — §10.1, §10.5, §10.8 (lifted
   to Phase 4a) and §11 self-check.
9. AN PDF, pages 1-43 (full document).
10. JSON sources: `asimov_fit_results.json` (157 lines),
    `np_impact_table.json`, `gof_results.json`, `bias_tests.json`,
    `combine_crosscheck.json`, `stability_2region.json`,
    `per_mode_efficiency.json`, `sensitivity_scans.json`,
    `systematics_validation.json`.
11. Code: `_common.py`, `build_workspace.py`, `build_variations.py`,
    `run_asimov_fit.py`, `run_validation.py`, `run_bias_tests.py`,
    `evaluate_systematics.py`, `stability_2region.py`.

## Investigation flow

### Pass 1 — number consistency (CLAUDE.md gate)

Spot-checked 5 numbers between AN, INFERENCE_EXPECTED.md and JSONs:
- σ_total = 3.0597% (consistent)
- σ_stat = 2.9825% (consistent)
- σ_stat_data_only = 0.6572% (consistent)
- σ_mcstat = 2.9092% (consistent)
- σ_syst = 0.6829% (consistent)

Arithmetic verified: σ_total² − σ_stat² = σ_syst², σ_stat² −
σ_stat_data² = σ_mcstat². Both check.

But: spot check 6 (the AN's Eq. 7 σ_syst quadrature) **fails the
arithmetic check** by 89% relative — this became Cat A finding A.5.

Spot check 7: artifact §13 self-check claims "n_toys ~200" but
gof_results.json + AN both report 20. Inconsistency → Cat A finding A.6.

### Pass 2 — [D]-label traceability

Every [D] label cross-checked against the implementation:
- D1 ✓, D2 partial-deferred (4c), D3 ✓ (Phase 3), D4 ✓, D5 ✓, D6 ✓,
  D7-up ✓, D8 **violated**, D9 **violated**, D10 not at 4a.

D8 violation has two sub-parts: (a) Combine cross-check itself,
(b) the substitute test misreporting. → Cat A finding A.1.
D9 violation: test fell back to Li2025 publication values without
running the truth-matched test. → Cat A finding A.2.

### Pass 3 — methodology gates

CLAUDE.md Phase 4 gates 1-6:
1. Full covariance chi² — VIOLATED (Cat B finding B.2; mitigated by
   Asimov-on-Asimov triviality, but the gate is procedurally violated).
2. Systematic variation sizing — every NP is anchored (lumi 1e-3 from
   conventions, BES 1% from FCC report §6.1, sqrts 2 MeV from §6.3,
   muon scale 1e-5 from [D4]/jeyserma/FCCReport §6.4, muon resolution
   ±10% from STRATEGY §8.5 anchored to Li2025 §3.2, ISR 0.5% envelope,
   FSR 0.05% from STRATEGY §8.5/LEP). All anchored. ✓
3. Extraction method hierarchy — differential template fit on m_recoil
   is primary. ✓
4. Independent closure — Phase 3 50/50 split, pull 0.55σ, p < 2σ. ✓
5. Per-systematic impact figures — 13 NPs, all 13 figures produced
   (impact_<np>.pdf × 13). Verified in INFERENCE_EXPECTED §4.3 list. ✓
6. Resolving power statement — present at §1 and §7.4. (Cat C
   suggestion C.4: conflates Phase 4a and 4c numbers.)

### Pass 4 — closure-test alarm bands

GoF: chi²/ndf = 0.000733 < 0.1 — alarm band trip per CLAUDE.md
"chi2/ndf < 0.1 → Cat A (suspicious)". The artifact correctly attributes
this to Asimov-on-Asimov triviality (residuals = 0 by construction) and
defers the meaningful GoF to Phase 4b toy coverage scan. **Not a Cat A
finding** because the alarm band rule has an explicit exception for
Asimov self-fits (see methodology/03-phases.md "Phase 4c fit triviality
gate").

### Pass 5 — single-source-domination audit

FSR Δμ_dn = 1.001% (rank 1 of 13). σ_syst = 0.683%. FSR alone is
1.001/0.683 = 147% of σ_syst. This trips §6.7 regression: "single
source > 80% of total uncertainty warrants investigation, not
acceptance." → Cat A finding A.4 problem 3.

### Pass 6 — completeness cross-check

Conventions/fcc_ee.md sources (6): all implemented.
Conventions/extraction.md sources (8): efficiency ✓, generator ✓
(KKMC deferred to 4c, [D]-revision documented), background composition
✓, hadronization N/A (justified — leptonic), m_H ✓, sample composition
✓, hemisphere correlation N/A (justified — single-arm), tag/selection
efficiency ✓.
STRATEGY §8.x sources (16 NPs): all implemented or [D]-deferred per
INFERENCE_EXPECTED §3.

Completeness OK. The Cat A items (A.1, A.2, A.3) are about CORRECTNESS
of implementation, not completeness.

### Pass 7 — figure physics check

AN figures 1-23 reviewed. Notable observations:
- Fig 18 (post-fit m_recoil): peak at 125 GeV, expected shape — visually
  reasonable. Ratio panel shows 0 (Asimov-on-Asimov by construction).
- Fig 22 (bias-test): bars show Li2025 values, not THIS analysis. Per
  Cat A finding A.2, this figure misrepresents the analysis.
- Fig 17 (NP impact): FSR top bar is 1.001%, dwarfs others. Visually
  consistent with the σ_syst budget but creates the "147% of σ_syst"
  finding A.4.
- Fig 8-16 (per-NP impact): bin-by-bin shapes shown; ISR is in tail
  region (m > 130 GeV); BES and muon_scale near peak; norm NPs are
  flat-ratio. Physics consistent.

No Cat A figure-physics findings. Cat B finding B.1 is on the §3.1
TABLE (not the figures).

### Pass 8 — keep-looking after first finding

After identifying A.1 (Combine deferral), checked whether the same
"unilateral deferral without STRATEGY revision" pattern exists for
other commitments:
- D9 (bias test) — same pattern → A.2.
- 5% stability gate — same pattern → A.3.
- Per-mode efficiency proxy — same pattern → B.3.
- delphes_cld_env proxy — same pattern → B.8.

Five instances of the same Cat A/B failure mode (commitment violated
without formal STRATEGY [D]-revision). This is not isolated; it is
systematic. Recommendation to orchestrator: the next iteration must
update STRATEGY.md with explicit [D']-revision labels for each
deferral, OR fix the underlying issue.

### Pass 9 — Eq. 7 arithmetic check (B.5/A.5 sub-investigation)

Plugged Table 7 entries into σ_syst quadrature formula:
1.001² + 0.450² + 0.420² + 0.249² + 0.236² + 0.235² + 0.214² +
0.164² + 0.160² + 0.086² + 0.076² + 0.076² + 0² = 1.6720 %²
→ √ = 1.293%. Reported = 0.683%. **89% discrepancy.**

This is not "FSR drops out" — even excluding FSR, the sum is √(0.670)
= 0.819%, still 20% off from 0.683%. Excluding FSR + muon_resolution:
√(0.643) = 0.802%, still 17% off.

The reported 0.683% is consistent with `√(σ_total² − σ_stat²) =
0.6829%` to 4 decimals. So σ_syst comes from the COVARIANCE, not the
per-NP quadrature in Eq. 7. The AN Eq. 7 is therefore arithmetically
wrong (or the equation should be re-labeled and the "matches to
numerical precision" claim removed). → Cat A finding A.5.

### Pass 10 — competitor analysis

Per §6.3 question 3 ("If a competing group published next month, what
would they have that we don't?"), six items identified. Four are
Cat A blockers (A.1-A.4); two are Cat B (B.8) or sample-blocked.

## Decisions and verdict

Final findings: **6 Cat A, 8 Cat B, 4 Cat C.** Verdict: RESIDUAL.

Three regression triggers fire (§6.7):
- Single source > 80% of σ_syst (FSR 147%);
- Binding commitments [D8] (Combine, stability gate), [D9] (bias test)
  silently replaced;
- Wholesale optimiser failure on rank-1 and rank-13 NPs (4 of 26 ±1σ
  recoveries failed = 15%).

Per §6.5.1 arbiter dismissal rules, the fixes are mostly mechanical
(< 1 hour each) and explicitly within scope:
- A.1: shell out to cvmfs Combine OR formal [D8'] revision.
- A.2: MINUIT swap on bias test OR formal [D9'] revision.
- A.3: re-run stability with shape NPs OR formal [D]'-revision.
- A.4: MINUIT on impact loop, re-derive σ_syst.
- A.5: fix Eq. 7 arithmetic in AN.
- A.6: fix self-check typo.

Recommendation: ITERATE. Address A.1-A.6 (and bundled B.x findings)
before re-review. Do not advance to Phase 4b without this work.

## Files written

- `phase4_inference/4a_expected/review/critical/INFERENCE_EXPECTED_v1_CRITICAL_REVIEW.md`
- `phase4_inference/4a_expected/logs/critical_reviewer_4a_v1_20260428T214827Z.md` (this file)
