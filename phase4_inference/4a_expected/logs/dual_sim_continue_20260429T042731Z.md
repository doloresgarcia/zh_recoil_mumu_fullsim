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
