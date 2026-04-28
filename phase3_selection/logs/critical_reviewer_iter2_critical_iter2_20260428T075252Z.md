# Critical re-reviewer iter-2 session log

**Session:** `critical_iter2_20260428T075252Z`
**Phase:** 3 (Selection) — re-review of fixer iter1 outputs
**Artifact reviewed:** `phase3_selection/outputs/SELECTION.md` (post-fixer-iter1)
**Output:** `phase3_selection/review/critical/SELECTION_v2_REREVIEW.md`

## Process notes

1. Read iter-1 critical review (`SELECTION_v1_CRITICAL_REVIEW.md`) and
   iter-1 plot validation (`SELECTION_PLOT_VALIDATION.md`) in full.
2. Read updated `SELECTION.md` v2 in full (765 lines).
3. Read updated JSON artifacts: `stability_scan.json`,
   `closure_test.json`, `bdt_input_quality_gate.json`,
   `approach_comparison.json`.
4. Read updated source: `histmaker_cld.py`, `histmaker_delphes.py`,
   `plots_all.py`, `stability_scan.py`, `closure_test.py`,
   `bdt_quality_gate.py` (relevant sections grep'd).
5. Read `experiment_log.md` orchestrator note about the stability gate.
6. md5-checked all 12 PNGs in `outputs/figures/` — distinct from v1
   (matches fixer's claim). Visually inspected P01, P06, P07, P08,
   P09a/b/c, P10.

## Decisions / verdicts

### Iter-1 Cat A (2 items): both RESOLVED
- A1 N-1 plots: histmakers emit pre-cut histograms, plots distinct from
  stacks, axvspan annotations on cut window. Both md5 + visual
  verification.
- A2 §5.2 table sync: all 4 rows match `stability_scan.json` to
  reported precision.

### Iter-1 Cat B (6 items): all RESOLVED
- B1 chi²/ndf: present in JSON + §5.2; honestly noted as 0 by
  construction at the Phase-3 level.
- B2 5% gate: honest FAIL throughout artifact + JSON + experiment
  log. NOT silently relaxed.
- B3 input quality gate: §3.4 + JSON; modelling check deferred to
  Phase 4a [D9] with chain-config justification.
- B4 WW per-bin noise: corrected to ~32% per-bin / ~1.6% total stack
  share. Lifted to §10.5.
- B5 [D2] MC un-boost: open item §10.8.
- B6 closure variance: pull recomputed 0.55σ (was 0.68σ). Direction
  consistent with iter-1 finding (variance was under-counted →
  σ_μ too small → pull too large; correction restores).

### Stability-gate honesty: PASS
- Artifact never claims PASS where it should claim FAIL.
- Local stability (< 0.5% around WP) reported separately.
- Lifted to Phase 4a §10.1 with explicit [D]-label revision plan.
- Per orchestrator note (commit 57c8537): NOT a Phase 1 regression —
  strategy §7.3 ambiguous, lifted forward.

### New findings: 0 Cat A, 2 Cat B, 3 Cat C
- N1 (Cat B): P07 caption in §8 still reads "9.14% < 10% pass
  criterion" — stale gate language, contradicts FAIL verdict.
- N2 (Cat B): P08 caption in §8 still reads "μ̂ = 1.0045 ± 0.0067,
  pull = 0.68σ" — v1 numbers; contradicts JSON / §1 / §5.1 / actual
  PNG (which renders 1.0046 ± 0.0084, 0.55σ).
- N3-N5 (Cat C): JSON cosmetic mismatches.

Both N1 and N2 are the same failure mode as iter-1 A2 (text-vs-data
inconsistency in the AN-rendering source). They are trivial single-line
fixes; do not require re-running any script.

### Headline-result invariance: PASS
σ_ZH/ZH = 0.670% unchanged. AUC 0.9663 unchanged. Closure pull moved
0.68σ → 0.55σ as direct consequence of B6 (expected, in the right
direction).

## Verdict

**RESIDUAL — 0 Cat A, 2 Cat B (N1, N2 stale §8 captions), 3 Cat C.**

Recommendation: apply the two §8 caption fixes inline (no new review
iteration), then PASS to Phase 4a.
