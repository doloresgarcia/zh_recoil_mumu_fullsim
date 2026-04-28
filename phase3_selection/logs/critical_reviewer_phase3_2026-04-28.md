# Critical reviewer session log — Phase 3

**Session:** `critical_phase3_2026-04-28`
**Reviewer role:** critical (1-bot tier; runs in parallel with plot-validator)
**Artifact under review:** `phase3_selection/outputs/SELECTION.md` v1

## Reads (all read in full via the Read tool)

1. `agents/critical_reviewer.md` (role definition + adversarial stance)
2. `phase3_selection/CLAUDE.md` (closure-test alarm bands, correction-infrastructure gate)
3. `methodology/03-phases.md` Phase 3 (lines 418-560)
4. `conventions/extraction.md` (full file)
5. `phase1_strategy/outputs/STRATEGY.md` and `COMMITMENTS.md` ([D] labels)
6. `phase3_selection/outputs/SELECTION.md` (full file, 494 lines)
7. `phase3_selection/outputs/plan.md` (full)
8. `phase3_selection/src/histmaker_cld.py` (226 lines)
9. `phase3_selection/src/histmaker_delphes.py` (211 lines)
10. `phase3_selection/src/zh_recoil_helpers.h` (236 lines)
11. `phase3_selection/src/train_bdt.py` (188 lines)
12. `phase3_selection/src/train_nn.py` (114 lines)
13. `phase3_selection/src/closure_test.py` (120 lines)
14. `phase3_selection/src/approach_comparison.py` (150 lines)
15. `phase3_selection/src/stability_scan.py` (110 lines)
16. `phase3_selection/src/cutflow.py` (lines 1-130)
17. `phase3_selection/src/build_training_tree.py` (157 lines)
18. `phase3_selection/src/plots_all.py` (336 lines)
19. `phase3_selection/outputs/{cutflow_full,bdt_metadata,nn_metadata,approach_comparison,stability_scan,closure_test}.json`
20. `experiment_log.md` (Phase 3 entries, lines 381-419)
21. `papers/ZH_mass_x_sec_Final_Report_2025.pdf` p. 19 (FCC Tbl 3 muon column, transcribed directly from PDF for cross-check)

## Key checks performed

- Verified [D2]: `unboost_crossing_angle` sign is +0.015 in `histmaker_cld.py:114`. PFOs only (MCParticles deferred).
- Verified [D3]: `p_sort_pair` immediately follows `chi2_best_pair` at `histmaker_cld.py:138-145` and `histmaker_delphes.py:140-141`. Per-muon variables computed post-sort.
- Verified [D4]: muon scale 1e-5 not present in Phase 3 (deferred — consistent with plan).
- Verified [D5]: `intLumi = 1.08e7` hard-coded in both histmakers and per-row in cutflow_full.json.
- Verified [D6]: `train_bdt.py:47-51` BDT_INPUTS list excludes `cthetam`. Confirmed.
- Confirmed FCC Tbl 3 reference yields by direct PDF read (p. 19): ZH 5.31e4, WW 4.66e4, ZZ 4.15e4, Z/γ 4.00e5, Rare 1.43e5 — match the artifact's `FCC_REF_TBL3` constants.
- Verified cutflow monotonicity across all 8 process rows from `cutflow_full.json`.
- Verified closure-test JSON values match artifact text (μ_hat=1.00454, σ_μ=0.006715, pull=0.677, pass=true).
- Cross-checked stability-scan JSON against artifact §5.2 table — found mismatch on rows 0.50 and 0.66 (Cat A finding A.2).
- Confirmed AUC 0.9663 (test) / 0.9759 (train) match `bdt_metadata.json:20-21`.
- Verified hyperparameters in `train_bdt.py:54-67` match parity-table commitment to FCC Tbl 9.
- PNG hash check: `P01_m_recoil_stack.png` and `P09c_n_minus_1_m_recoil.png` are bit-identical (md5 `8b93bb...`); same for P02 and P09a (md5 `c9dcc6...`). This led to Cat A finding A.1.

## Findings summary

- 2 Cat A: trivial "N-1" plots for m_μμ and p_Z (cuts already applied; histograms identical to stack plots); §5.2 stability-scan table inconsistent with JSON (rows 0.50 and 0.66 mismatch).
- 6 Cat B: chi²/ndf missing in stability scan (extraction.md §3 requirement); pass criterion 10% looser than STRATEGY's 5%; no input-variable quality-gate table; WW template stat noise ≫ 3% claim; [D2] MC un-boost not in Phase-4a open items; closure variance approximation slightly inflated.
- 5 Cat C: per-row FCC Tbl 3 cross-check; documentation of [D2] PFO-only scope; closure variance footnote; sigma_pct labelling; ROC caption details.

## Verdict

**RESIDUAL** — Cat A items must be fixed and the artifact re-reviewed (1-bot, critical-only) before proceeding to Phase 4a.

## Output

- Review file: `phase3_selection/review/critical/SELECTION_v1_CRITICAL_REVIEW.md`
- This log: `phase3_selection/logs/critical_reviewer_phase3_2026-04-28.md`
