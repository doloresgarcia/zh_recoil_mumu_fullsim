# Fixer iter1 continuation — 20260429T020625Z

Continuing from R1 (commit 4877551). R2-R19 + Cat B remain.

## Pre-run inspection summary

- `run_asimov_fit.py` already imports `minuit_optimizer` with 3-retry restart (R2 — code-level done).
- `run_bias_tests.py` already imports `minuit_optimizer` with MINUIT-3-retry + scipy fallback (R2 — code-level done).
- `stability_2region.py` has been rewritten to call `bv.build_full_workspace()` via monkey-patch (R3 — code-level done).
- `combine_crosscheck.py` is unchanged from iter1 — still pyhf-MINUIT vs pyhf-scipy. R5 needs cabinetry.
- cabinetry 0.6.0 is installed. R5 will use cabinetry.

## Plan

1. Re-run `p4a-variations` (already done in R1 commit, but harmless).
2. Re-run `p4a-fit` — generate fresh asimov_fit_results.json + np_impact_table.json.
3. Re-run `p4a-bias-tests` — generate fresh bias_tests.json with truth-matched per-mode biases.
4. Re-run `p4a-stability` — generate fresh stability_2region.json with shape NPs.
5. Implement R5 cabinetry cross-check, run it.
6. Re-run downstream: validation, GoF, systematics, plots.
7. R4: STRATEGY [D8'] / [D9'] revisions + COMMITMENTS mirror (after R2/R5 outcomes known).
8. R11-R14: NP_LABELS + plot polish.
9. R6-R10: AN content fixes.
10. R15-R19: BibTeX corrections.
11. Typesetter recompile.
