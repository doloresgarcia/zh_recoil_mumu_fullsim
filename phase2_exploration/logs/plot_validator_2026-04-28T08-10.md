# plot_validator session log — 2026-04-28T08:10

**Phase:** 2 (exploration)
**Reviewer model:** opus 4.7 (1M context)
**Inputs read:**
- `agents/plot_validator.md`
- `methodology/appendix-plotting.md`
- `conventions/fcc_ee.md`
- `conventions/lint_plots.py`
- `phase2_exploration/outputs/EXPLORATION.md`
- `phase2_exploration/src/{read_procdict,schema_survey,make_variables_cld,make_variables_delphes,cutflow,rank_variables,plot_all,pdf_build_test}.py` (8 scripts)
- `phase2_exploration/outputs/figures/F01..F14.png` (14 PNGs, all read with the Read tool)

**Lint command:** `pixi run lint-plots` → exit 0, "No plotting violations found in 8 file(s)."

**Visual verdict summary:**

| Figure | Verdict |
|---|---|
| F01 m_recoil_unboost_compare | PASS (with WARNING-1) |
| F02 psort_diagnostic_pre_post | PASS (with WARNING-3) |
| F03 m_recoil_signal | PASS |
| F04 m_mumu_signal | PASS |
| F05 p_Z_signal | PASS (with WARNING-2 — AN text typo, not figure) |
| F06 p_leading_signal | PASS |
| F07 p_subleading_signal | PASS |
| F08 cos_theta_miss_signal | PASS |
| F09 gen_truth_signal | **FAIL — Cat A (RED FLAG-1, VIOLATION-1, VIOLATION-2)** |
| F10 m_recoil_sig_vs_bkg | **FAIL — Cat A (RED FLAG-2 — sqrt-N trap)** |
| F11 m_mumu_sig_vs_bkg | **FAIL — Cat A (RED FLAG-2)** |
| F12 p_Z_sig_vs_bkg | **FAIL — Cat A (RED FLAG-2)** |
| F13 cos_theta_miss_sig_vs_bkg | **FAIL — Cat A (RED FLAG-2)** |
| F14 auc_ranking | **FAIL — Cat A (RED FLAG-3 — Axis 0)** |

**Headline:** 8/14 PASS, 6/14 FAIL Cat A. RESIDUAL — the artifact must be fixed before Phase 2 review can pass.

**Key finding:** the project linter has a heuristic gap — it greps for `histtype="errorbar"` but the executor's `_overlay()` uses `mh.histplot()` with no explicit `histtype`, so the linter never fires. mplhep's default rendering for histograms with values < 1 is errorbar style with sqrt(bin) errors, which on the normalised distributions produces visibly negative error bars (the literal "garbage errors" warning that the appendix explicitly calls out). Fix is to pass explicit `yerr=sqrt(raw_n)/total` or use `histtype="step"`.

**Output written to:** `phase2_exploration/review/validation/EXPLORATION_PLOT_VALIDATION.md`.
