# Arbiter session log — Phase 4a iteration 1

- **Session:** arbiter_4a_v1_20260428T195711Z
- **Phase:** 4a (Expected — Asimov)
- **Iteration:** 1 of (warn 3, strong warn 5, hard cap 10)
- **Reviewer panel synthesised:** physics + critical + constructive + plot validator + bibtex
- **Output:** `phase4_inference/4a_expected/review/arbiter/INFERENCE_EXPECTED_v1_ARBITER.md`

## Inputs read (full, no line limits)

- `agents/arbiter.md`
- `methodology/06-review.md` (full §6 review protocol; §6.5.1 dismissal rules; §6.7 regression triggers; §6.8 validation target rule)
- `phase4_inference/CLAUDE.md`
- `phase4_inference/4a_expected/outputs/INFERENCE_EXPECTED.md`
- `phase4_inference/4a_expected/outputs/asimov_fit_results.json`
- `phase4_inference/4a_expected/outputs/np_impact_table.json`
- `phase4_inference/4a_expected/outputs/bias_tests.json`
- `phase4_inference/4a_expected/outputs/combine_crosscheck.json`
- `phase4_inference/4a_expected/outputs/stability_2region.json`
- `phase4_inference/4a_expected/outputs/systematics_validation.json`
- `phase4_inference/4a_expected/outputs/gof_results.json`
- `phase4_inference/4a_expected/review/physics/INFERENCE_EXPECTED_v1_PHYSICS_REVIEW.md`
- `phase4_inference/4a_expected/review/critical/INFERENCE_EXPECTED_v1_CRITICAL_REVIEW.md`
- `phase4_inference/4a_expected/review/constructive/INFERENCE_EXPECTED_v1_CONSTRUCTIVE_REVIEW.md`
- `phase4_inference/4a_expected/review/validation/INFERENCE_EXPECTED_PLOT_VALIDATION.md`
- `phase4_inference/4a_expected/review/validation/BIBTEX_VALIDATION.md`

## JSON disputes verified

| Dispute | JSON evidence | Verdict |
|---------|---------------|---------|
| FSR rank-1 NaN | `np_impact_table.json` row 1: `delta_mu_up: NaN`, `delta_mu_dn: 0.01001` | confirmed |
| Bias-test full NaN proxy | `bias_tests.json`: every row `phase4a_proxy_bias_pct: NaN`; `method_used: "li2025-reference-fallback"` | confirmed (tautology) |
| Combine substitute FAIL | `combine_crosscheck.json`: pyhf-MINUIT 3.066% vs pyhf-scipy 12.07%; `pass_1pct: false`; `rel_dev_sigma: 2.936` (293.6%) | confirmed |
| Systematics validation phantoms | `systematics_validation.json`: 6 of 7 shape NPs have rel_up/rel_down = 0 or 1.842e-16 (float64 round-off on identical numbers) | confirmed |
| Stability workspace missing histosys | `stability_2region.json` reproduces FAIL; reading `stability_2region.py:62-95` confirms workspace = lumi + norm_<bkg> + mu_id_iso_eff + staterror only (no histosys NPs) | confirmed |
| n_toys 200 vs 20 | `gof_results.json`: `n_toys: 20` | confirmed |
| Eq. 7 σ_syst arithmetic | Independent recomputation of √Σ(Δμ_p)² across the 13 NP impacts gives 1.293%, not 0.683% | confirmed (89% discrepancy) |
| Headline arithmetic | σ_stat² − σ_stat_data² = σ_mcstat² and σ_total² − σ_stat² = σ_syst² to 4 decimals | internally consistent |

## Regression checklist (project CLAUDE.md, applied independently)

| # | Trigger | Result |
|---|---------|--------|
| 1 | Validation test failures without 3 documented remediation attempts | FIRES (bias test, stability scan) |
| 2 | Single systematic > 80% of σ_syst | FIRES (FSR 147%) |
| 3 | GoF toy distribution inconsistent with observed chi² | not fired (Asimov-on-Asimov triviality, correctly de-fanged) |
| 4 | > 50% bin exclusion via flat-prior gate | not fired |
| 5 | Tautological comparison presented as independent validation | FIRES (bias test verbatim Li2025 + half-split closure) |
| 6 | Visually identical distributions that should be independent | not fired |
| 7 | > 30% rel-dev from a well-measured reference | not fired (σ_stat_data_only = 0.66% vs 0.68% → −3.4%) |
| 8 | All binding [D] commitments fulfilled | FIRES ([D8] Combine concurrent; [D9] bias test; [D8] 5% stability gate — all silently replaced) |
| 9 | chi² identically zero (fit triviality) | not fired (Asimov context) |

**At least 4 boxes fire.** Triggers point to Phase 4a itself (executor decisions during 4a), not to an earlier phase. Verdict pathway: **ITERATE within Phase 4a**, not non-destructive regression to Phase 1/2/3.

## Verdict

**ITERATE.** 19 Cat A items, 20 Cat B items, ~25 Cat C items.

- Total estimated fixer agent time: 3.5–5 hours.
- Re-review with the same 5-bot+bib panel after the fix.
- Two STRATEGY [D]-revisions mandatory (D8' and conditionally D9'), mirrored in COMMITMENTS.md per §11 lockstep rule.

Iteration 1 of 10. No warning trigger yet (warn at 3).

## Notes for future iterations

- If iter 2 still fails on the histmaker variation bug (R1), respawn an investigator subagent to trace `build_variations.py` line-by-line. The bit-identity 1.842e-16 round-off pattern strongly suggests the per-event shift loop is no-op'd, not that the propagation is subtle.
- If iter 2's Combine cross-check still cannot reach < 1% σ-agreement, the analysis has a real fit-stability problem on the BB-lite workspace and a [D8''] revision must classify this as a Phase 4c-or-later deliverable with a documented why.
- The rank-1 NP after R1 + R2 is most likely `norm_Zmumu` (currently rank 2 at 0.45%) once FSR retreats to its physical magnitude. Reviewers should re-check the §6.7 80% threshold against the post-fix top NP.
- Bias-test taking real numbers after R2 will produce per-mode biases at the few-percent level on this analysis's chain (CLD signal + Delphes BG); these may differ from Li2025 verbatim, and the post-fix bias-test PASS is then a real Phase 4a result, not an inherited one.
