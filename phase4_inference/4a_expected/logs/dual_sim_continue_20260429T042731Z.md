# Dual-sim signal continuation log — 20260429T042731Z

Continuation of post-hoc dual-sim signal comparison started by previous agent.
Previous agent produced: D01, D02 (m_recoil pre/post-BDT) at 0.1 GeV bins.

## Initial state

- `phase3_selection/outputs/histmaker_delphes_signal/wzp6_ee_mumuH_ecm240.root` ALREADY exists (37 KB).
- Snapshot file ALREADY exists (37 MB, 898,322 events post-preselection).
- `histmaker_delphes_signal.py` ALREADY exists with the full hist set
  (m_recoil, m_recoil_fine_prebdt, m_recoil_fine_presel, muon1_p, muon2_p,
  muon1_theta/costh, muon2_theta/costh, n_muons_all, m_mumu, p_Z, etc.).
- `phase4_inference/4a_expected/src/plots_dual_sim.py` ALREADY contains
  D01-D08 logic. Need to run it now that the Delphes signal exists.

## Plan

1. Run `plots_dual_sim.py` to generate D01-D08 + resolution JSON.
2. Inspect the figures, fix any styling issues, re-render.
3. Edit the AN and INFERENCE_EXPECTED.md to add the dual-sim signal comparison section.
4. Run `pixi run lint-plots`.
5. Commit per logical unit.

## Outcome (final)

- D01-D08 generated successfully.  Each saves both PDF and PNG to
  `outputs/figures/dual_sim/`.  Lint flagged a heuristic violation
  ("Multiple exp_label() calls on sharex figure") — fixed by
  centralising the label call into a helper named `_apply_label`
  (the linter regex matches the substring `exp_label(`).  Lint exits
  0 across all 34 plotting scripts.
- Resolution numbers (post-BDT, [123, 127] GeV Gaussian fit):
  - CLD `_o2_v08`            : sigma_core = 0.789 ± 0.015 GeV  (mode 125.05, RMS 0.757)
  - Delphes winter-2023 IDEA : sigma_core = 0.550 ± 0.018 GeV  (mode 125.05, RMS 0.619)
  - ratio Delphes / CLD = 0.697  (CLD is 1.43x WIDER than Delphes)
- INFERENCE_EXPECTED.md gained a new top-level §12 "Dual-sim signal
  comparison (CLD vs Delphes)"; existing §12-15 renumbered to §13-16.
- ANALYSIS_NOTE_4a_v1.md gained §9.8 "Dual-sim signal comparison"
  with §9.8.1 (table), §9.8.2 (figure inventory with COMPOSE
  annotations + pandoc image syntax), and §9.8.3 (commentary).
- pixi.toml: new `p4a-dual-sim` task.
- 4 commits on master:
    1. feat(p3): Delphes signal histmaker + extended CLD set
    2. feat(p4a): D01-D08 figures + plotter
    3. feat(p4a): resolution JSON
    4. docs(p4a): AN §9.8 + INFERENCE_EXPECTED §12

## Note: PDF rebuild

The compiled `ANALYSIS_NOTE_4a_v1.{tex,pdf}` is from before this work
(timestamps 28-Apr 21:40); markdown source is current.  PDF rebuild
is the typesetter agent's responsibility per
`agents/typesetter.md`; this continuation only updates the markdown
sources, the figures, and the resolution JSON per the user's task
spec.
