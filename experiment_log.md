# Experiment log — analyses/zh_recoil_mumu

## 2026-04-28 Phase 1 strategy executor (session phase1)

### Literature queries executed
- Read `papers/2512.21290v2.pdf` — full 22 pages. Key extractions:
  - Table 1: Z(μ⁺μ⁻)H statistical precision = ±0.68% at √s = 240 GeV,
    10.8 ab⁻¹. This is the binding numerical target.
  - Section 4.1: object selection — ≥2 OS muons p > 20 GeV, I_rel < 0.25,
    χ² pair selection with A = 0.6 / B = 0.4, |m_ℓℓ−125| < 3 GeV
    excluded (H→μμ veto).
  - Section 4.2: kinematic cuts — 86 < m_ℓℓ < 96 GeV, 20 < p_ℓℓ < 70 GeV
    at 240 GeV.
  - Section 5.1: BDT with 9 lepton-only inputs, AUC = 0.95.
  - Section 5.2: binned likelihood on m_recoil 100–150 GeV in 2 BDT
    regions; 1% per-process background normalization.
  - Section 7 / Table 2: bias tests (5% B(H→X) perturbation for
    lepton channel; max bias 0.36% < 0.68% statistical).
- Read `papers/ZH_mass_x_sec_Final_Report_2025.pdf` — sections 2-3, 5,
  6, conclusions (pages 1-22, 33-48, 49-56). Key extractions:
  - Table 2: procDict samples and cross sections — wzp6_ee_mumuH
    σ = 0.0067643 pb, p8_ee_WW σ = 16.4385 pb, p8_ee_ZZ σ = 1.35899 pb,
    wzp6_ee_mumu σ = 5.288 pb, plus rare samples.
  - Table 3: cutflow at 240 GeV — ZH μμ signal yield 4.82×10⁴ after
    full selection (with cosθ_miss cut, which we will not apply).
  - Table 8: BDT input variables (9 vars, lepton-only).
  - Table 9: BDT hyperparameters — n_est=350, lr=0.20, max_depth=3,
    subsample=0.5, gamma=3, min_child_weight=10, colsample_bytree=0.5.
  - Section 6.1: BES = ±0.185%/beam = 222 MeV; uncertainty 1% (data-driven
    from di-muon longitudinal imbalance).
  - Section 6.3: √s ±2 MeV from radiative-return Z calibration.
  - Section 6.4: lepton momentum scale 10⁻⁵ from Z-pole calibration
    (100M Z bosons from radiative return).
  - Figure 42: total systematic on σ(μμ) ≈ 0.095% combined,
    dominated by BES (0.0948%).
  - Tables 12-13: μμ bias tests at 240 GeV — max bias +0.36% (H→Zγ),
    all within 0.68% statistical.
  - Section 6 preamble: "ISR, FSR, lepton resolution, signal, and
    background modeling uncertainties have to be evaluated more
    precisely before being implemented in these analyses." We
    flag this as MEDIUM-confidence Phase 4a decision: we will add
    these NPs.

### Conventions read
- `conventions/fcc_ee.md` — FCC-ee/Key4hep/EDM4hep/FCCAnalyses domain.
  Confirmed Delphes↔CLD shim pattern (apply_sim_aliases in
  `common/build_graph.py`); CMS plot style with FCC-ee labels;
  required systematic sources (ISR, generator, BES, luminosity,
  detector sim, 4-fermion).
- `conventions/extraction.md` — extraction-method convention. Confirmed
  applies (binned likelihood / counting). Required systematic categories
  enumerated. The "circular luminosity" pitfall is noted: the prompt's
  L = 1.08e7 pb⁻¹ is the design value, NOT back-calculated.
- `conventions/unfolding.md` — confirmed NOT applicable.
- `conventions/search.md` — confirmed NOT applicable.

### Samples confirmed to exist
- Signal CLD path stated in prompt:
  `/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090`
- Background Delphes winter2023 IDEA samples to be discovered via
  `prodTag = "FCCee/winter2023/IDEA/"` at Phase 2.
- The prompt confirms backgrounds NOT in CLD full-sim — handled
  via Delphes [A1].

### Decisions committed (binding)
- [A1] CLD WW/ZZ/Z(γ*)/rare not produced; use Delphes for those.
- [D1] Delphes winter2023 IDEA backgrounds with FCCAnalyses
  Delphes↔CLD aliasing shim; mass weight 100%.
- [D2] unBoostCrossingAngle sign = +0.015 (jeyserma's, opposite the
  FCCAnalyses helper).
- [D3] Sort chosen muon pair by |p| AFTER resonance builder.
- [D4] MUON_SCALE_REL = 1×10⁻⁵.
- [D5] LUMI = 1.08 × 10⁷ pb⁻¹.
- [D6] No cos(theta_miss) in cut nor BDT input.
- [D7] Single-chain CLD primary; no Phase 4c dual-sim overlay
  (justified by [A1]).
- [D8] Binned likelihood with pyhf, m_recoil [100,150] GeV in 50×1
  GeV bins, 2 BDT bins, 1% per-process bkg norm Gaussians.
- [D9] Bias tests: 5% B(H→X) perturbation, 11 decay modes.

### Open items / flags for human gate
1. [D7] single-chain decision is non-default; Phase 1 reviewer
   should validate.
2. ISR/FSR/μ-resolution NPs are added at Phase 4a (the references
   defer them); MEDIUM-confidence.
3. Bias test pass criterion is "every bias < 0.68%". Reproduction
   of FCC report Table 12 results within ±0.1% absolute is the
   target.

### Artifacts produced
- `phase1_strategy/outputs/plan.md` (execution plan)
- `phase1_strategy/outputs/STRATEGY.md` (primary artifact)
- `phase1_strategy/logs/executor_phase1_2026-04-28.md` (session log)
