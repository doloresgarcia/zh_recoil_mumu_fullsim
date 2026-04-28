# Phase 1 executor session log — 2026-04-28

## Session boot
- Read `agents/executor.md`, `prompt.md`, `phase1_strategy/CLAUDE.md`,
  `CLAUDE.md`, `methodology/03-phases.md` (Phase 1 section),
  `methodology/05-artifacts.md`, `methodology/06-review.md` (Phase 1
  focus), `conventions/fcc_ee.md`, `conventions/extraction.md`. Confirmed
  `conventions/unfolding.md` and `conventions/search.md` do not apply
  (this is a binned-likelihood template-fit extraction).
- Read `papers/2512.21290v2.pdf` (full, 22 pages). Extracted: μμ
  channel statistical precision = 0.68% at 240 GeV (Table 1);
  selection cuts (Section 4); BDT setup with 9 lepton-only inputs
  (Section 5.1, AUC = 0.95); fitting strategy (Section 5.2 — binned
  likelihood on m_recoil 100-150 GeV, 2 BDT bins, threshold 0.83
  for μμ at 240 GeV); 1% normalization uncertainty per background;
  bias test results (Table 2).
- Read `papers/ZH_mass_x_sec_Final_Report_2025.pdf` (sections
  1-3, 5, 6, conclusions; pages 1-22, 33-48, 49-56). Extracted:
  procDict samples & cross sections (Table 2); cutflow yields at 240
  GeV (Table 3 — ZH μμ signal yield 4.82e4 after the 5-cut chain);
  BDT input variable list (Table 8) and hyperparameters (Table 9);
  systematic programme (§6 — BES 1%, COM ±2 MeV, lepton momentum
  scale 1e-5, ISR currently flagged as not yet propagated);
  systematic breakdown (Fig 42 — combined syst ≈ 0.095% on σ at 240
  GeV, dominated by BES); bias test results (Tables 12-13).

## Plan
- Wrote `phase1_strategy/outputs/plan.md`. Plan includes literature
  reads, sample inventory, two-approach (cut-based A vs BDT B) selection,
  systematic enumeration, reference table, parity table, flagship
  figures, [A]/[L]/[D] labels, method parity statement, artifact outline.

## Key decisions committed in plan (binding for STRATEGY.md)
- [A1] CLD WW/ZZ/Z(γ*)/rare backgrounds not produced — Delphes
  used for those.
- [D1] Delphes↔CLD aliasing shim, mass weight 100%.
- [D2] unBoostCrossingAngle sign = +0.015 (jeyserma's, opposite the
  FCCAnalyses helper).
- [D3] p-sort the chosen muon pair AFTER resonance builder.
- [D4] MUON_SCALE_REL = 1e-5 (jeyserma's value, not IDEA design 1e-3).
- [D5] LUMI = 1.08e7 pb⁻¹.
- [D6] No cos(theta_miss) in selection nor BDT.
- [D7] Single-chain CLD primary (justified by [A1]) — no Phase 4c
  dual-sim overlay.
- [D8] Binned likelihood with pyhf, m_recoil 100-150 GeV in 50×1 GeV
  bins, 2 BDT bins, 1% Gaussian per-process bkg norms.
- [D9] Bias tests inject 5% B(H→X) shift per decay mode.

## Open uncertainties / items to flag for human
1. The reference paper currently flags ISR/FSR/lepton-resolution
   systematics as "still need to be implemented". The FCC report
   §6 preamble explicitly notes: "ISR, FSR, lepton resolution,
   signal, and background modeling uncertainties have to be
   evaluated more precisely before being implemented in these
   analyses." We will follow the prompt's pattern and assign a
   conservative envelope at Phase 4a — flag for the human as a
   MEDIUM-confidence decision because the reference is incomplete here.
2. The single-chain decision [D7] is non-default (the methodology
   prefers dual-chain overlay at Phase 4c). Justification is [A1] —
   the prompt commits to "Use 100%" Delphes for missing backgrounds.
   Reviewer should validate [A1]/[D7]; if challenged, escalate to
   orchestrator.
3. The μμ-only 0.68% target comes directly from arXiv:2512.21290
   Table 1 (NOT the √2 × 0.52% heuristic from the prompt — Table 1
   gives the channel-by-channel decomposition: μμ = 0.68%, ee =
   0.81%, leptonic combined = 0.52%). We adopt 0.68% as the binding
   numerical target.

## To do next
1. Write STRATEGY.md per the plan's artifact outline.
2. Append summary to `experiment_log.md`.
3. Final self-check.
