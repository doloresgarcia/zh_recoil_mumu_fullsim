# Plot validator session log — Phase 3

Session: `plot_validator_phase3_20260428T071719Z`
Validator: orchestrator-spawned plot_validator subagent (model: opus)
Phase: 3 (Selection)

## Inputs

- `agents/plot_validator.md` (reviewer role definition)
- `methodology/appendix-plotting.md`
- `conventions/lint_plots.py`
- `phase3_selection/src/plots_all.py` (only figure-producing script)
- `phase3_selection/src/closure_test.py` (no figures)
- `phase3_selection/src/stability_scan.py` (no figures)
- `phase3_selection/src/cutflow.py` (no figures)
- `phase3_selection/outputs/figures/*.png` (12 PNGs, all read)
- `phase3_selection/CLAUDE.md` (phase-specific)

## Actions

1. Read agent definition + plotting standards.
2. Ran `pixi run lint-plots` from analysis root → exit 0, "No
   plotting violations found in 19 file(s)."
3. Listed `phase3_selection/outputs/figures/` — 12 PDFs + 12 PNGs.
4. Computed md5 hashes of all PNGs. Found three pairs with identical
   hashes (P01↔P09c, P02↔P09a, P03↔P09b).
5. Read every PNG via the Read tool (visual inspection at rendered
   resolution).
6. Manually re-checked `plots_all.py` for violations the linter
   missed: `ax.barh`, `loc="best"` without `mpl_magic`,
   `llabel="FCC-ee Simulation"` (creating `exp` × `llabel`
   collision), bare underscores in `set_yticklabels` /
   `set_xticklabels`.
7. Wrote `review/validation/SELECTION_PLOT_VALIDATION.md`.

## Verdict

RESIDUAL. 7 Category A, 5 Category B, 4 Category C. See validation
file for the full breakdown and concrete fixes.

## Highest-impact items

- **A1** N-1 plots are not N-1 (md5 match with stacks).
- **A2** Experiment-label collision on every figure (12/12).
- **A3** Legend-data overlap on m_recoil (P01, P09c).

## Key md5s (for traceability)

```
P01_m_recoil_stack.png       8b93bb587847496136e7a3302ba5548a
P02_m_mumu_stack.png         c9dcc69083146391db91e2bc7da0d1fc
P03_p_Z_stack.png            e8553862ba32bdeb11425544e90508ed
P04_bdt_score_overlay.png    7e84df22ea9a81f04d12a041196d6db2
P05_roc_curve.png            09e00f652d981d8cab14d74568932c2f
P06_bdt_feature_importance.png  368033339b0b6ad398e611d641a0d6be
P07_stability_scan.png       acc38ce90983217325474d9fecc0dbd1
P08_closure_test.png         aa1c0cb4e1748a736bd1899f1c91d865
P09a_n_minus_1_m_mumu.png    c9dcc69083146391db91e2bc7da0d1fc  (== P02)
P09b_n_minus_1_p_Z.png       e8553862ba32bdeb11425544e90508ed  (== P03)
P09c_n_minus_1_m_recoil.png  8b93bb587847496136e7a3302ba5548a  (== P01)
P10_cutflow_waterfall.png    2fd7a5da9fbab660e25bd2481c00ca36
```

## Note on the linter

`conventions/lint_plots.py` returned exit 0, but missed:
- `ax.barh(` (regex matches `ax.bar(` only; `barh` slips through)
- `loc="best"` without `mpl_magic` (no rule for this in lint_plots.py)
- `exp="FCC-ee" + llabel="FCC-ee Simulation"` double-stamping
- bare underscores in `set_yticklabels` / `set_xticklabels` (rule
  only checks `set_xlabel`, `set_ylabel`, `label=`)

These would be useful additions to the linter.
