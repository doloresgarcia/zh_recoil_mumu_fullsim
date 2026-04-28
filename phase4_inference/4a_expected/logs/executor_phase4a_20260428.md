# Phase 4a executor session log

**Session:** `executor_phase4a_20260428`
**Phase:** 4a — Expected (Asimov)
**Start:** 2026-04-28

## Milestones

### Plan locked (commit pending)
- Read agents/executor.md, phase4_inference/CLAUDE.md, STRATEGY.md (full ~1200 lines), COMMITMENTS.md, experiment_log.md, SELECTION.md.
- Verified Phase 3 outputs exist: `training_tree_scored.npz` (573,330 events × 18 cols incl. `bdt_score`, `weight`, `proc`, `m_recoil`); per-process histmaker ROOT files (`m_recoil_final` 50×1 GeV [100,150]).
- Verified Combine NOT in PATH (`shutil.which('combine') = None`, `text2workspace.py = None`). Plan documents [D] revision deferring to Phase 5; substitute = iminuit-vs-scipy solver agreement.
- 8 processes, fraction-corrected weights → 5 fit samples (ZH, WW, ZZ, Zmumu, Rare).
- Plan `outputs/plan.md` written.

### Steps to execute (per plan §14)

- [x] 0 — scaffold dirs (`outputs/`, `outputs/figures/`, `src/`, `logs/`, `results/`)
- [x] 1 — `build_workspace.py` (templates + pyhf JSON; 114 NPs; per-bin BB-lite shared across samples)
- [x] 2 — `build_variations.py` (per-NP shifts; 7 shape NPs); systematics_validation.json
- [~] 3 — `run_asimov_fit.py` (running with per-bin shared BB-lite, 114 params; iteration 4)

### Iterations on Asimov fit speed
- Iter 1: 514 params (per-bin staterror per sample) → > 10 min CPU, killed.
- Iter 2: 24 params (collapsed mcstat normsys) → 7s but σ_stat 1.29% (WW high-MVA mcstat = 11% normsys swamps the fit).
- Iter 3: 24 params with /sqrt(N_active_bins) effective magnitude → σ_total = 1.02%, σ_stat = 0.91% (still inflated).
- Iter 4: 114 params (per-bin staterror **shared across samples within channel** via identical-name `mcstat_<region>`) → expected to give σ_stat ~ 0.7% matching Phase 3 baseline.
- [ ] 4 — `run_validation.py` (GoF: chi²/ndf + toy p-value)
- [ ] 5 — `run_bias_tests.py` ([D9] 11 modes proxy)
- [ ] 6 — `stability_2region.py`
- [ ] 7 — `per_mode_efficiency.py`
- [ ] 8 — `combine_crosscheck.py` ([D] deferral status)
- [ ] 9 — `plots_inference.py` (per-NP impact + flagship)
- [ ] 10 — `write_inference_artifact.py` (renders INFERENCE_EXPECTED.md)
- [ ] 11 — COMMITMENTS.md update
