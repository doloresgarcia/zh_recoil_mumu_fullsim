# Phase 4a Fixer Iteration 1 Log

- **Session:** fixer_iter1_arbiter_4a_v1_20260428T220651Z
- **Start:** 2026-04-28T22:06:51Z
- **Punch list:** 19 Cat A (R1-R19) + 20 Cat B + Cat C
- **Source verdict:** `phase4_inference/4a_expected/review/arbiter/INFERENCE_EXPECTED_v1_ARBITER.md`

## Initial state assessment

Read all reviews + arbiter verdict. Read `build_variations.py`, `_common.py`,
`evaluate_systematics.py`, `run_asimov_fit.py`, `run_bias_tests.py`,
`stability_2region.py`, `build_workspace.py`, `combine_crosscheck.py`.

### R1 root cause analysis

The variation generator is NOT broken in the per-bin-shape sense — inspection of
`model_workspace.json` confirms histosys hi/lo data DO differ from nominal at
the per-bin level (e.g., bes max|hi-nom|/nom ~ 9e-3 in ZH high_mva).

But:
1. The `systematics_validation.json` self-check is computed on **inclusive yields**
   (sum across bins per sample), which by construction is conservative under a
   pure m_recoil shift (events move between bins, total stays the same). Hence
   the bit-identical 1.84e-16 reading. The validation is reporting on the wrong
   metric.
2. Empty bins in nominal (e.g., bin 41 with 0 yield) get filled by random
   Gaussian smearing in muon_resolution and FSR, producing 7e8 ratio explosions
   in the lo template. This is a real numerical artefact.
3. Symmetry: `dm_d = -dm_up` means lo_data is constructed by re-binning with
   `m_recoil + (-dm_up)` — but dm_up is already a draw from a Gaussian, so
   reflecting through nominal isn't quite the same as a true ±1σ template
   (this is OK for first-order shape but explains some asymmetry).

**Fix plan for R1:**
- Update validation reporting to use per-bin shape impact (max relative
  deviation over bins with non-trivial nominal yield) instead of inclusive yield.
- Fix the muon_resolution / FSR empty-bin spike: in `template_with_shifted_m_recoil`
  + `histosys_from_yields`, floor the up/down templates by the nominal where
  nominal is small (so the histosys interpolation does not explode).
- Increase the Gaussian draw count or use the analytical (rather than stochastic)
  symmetric variation for muon_resolution.

### R2 plan

Switch `run_asimov_fit.py` impact loop and `run_bias_tests.py` to MINUIT optimizer.
Currently `run_asimov_fit.py` uses scipy + finite-difference Hessian — the
impact-fit loop calls `mle.fit` with default backend. Set MINUIT backend at
top of the script and propagate. For bias tests the scipy fits diverge on the
perturbed Asimov — MINUIT with random restart should converge.

### R3 plan

Replace `stability_2region.build_workspace_with_boundary` to call
`build_variations.build_full_workspace` with the boundary threaded through (or
re-build histosys from scratch for the new boundary). Simpler: keep the current
nominal+norm modifier set and ADD the histosys NPs from a fresh
`build_variations` call at each boundary.

### R5 plan

Try cabinetry first. cabinetry IS in pixi-dependencies (line 47). Use cabinetry
to fit the same workspace and compare σ.

## Status table

| R | Status | Notes |
|---|--------|-------|

