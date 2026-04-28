# Physics prompt — analyses/zh_recoil_mumu

Redo the **model-independent ZH production cross-section measurement at
FCC-ee** using the recoil-mass technique in the Z → μ⁺μ⁻ channel. The
reference paper is

> *Model-independent ZH production cross section at FCC-ee*
> arXiv:2512.21290
(the papers are in the papers folder so you have direct access)

Target precision benchmark: ≲1% relative precision on the ZH cross
section at √s = 240 GeV in the μμ channel alone (the published result
combines μμ + ee + hadronic and quotes 0.52% for the leptonic
combination and 0.31% overall at 240 GeV — our target is the μμ-only
line of that analysis).

## Scope (this analysis, one JFC session)

- **Channel:** μ⁺μ⁻ only. Electron and hadronic channels are out of scope
  for this session; leave stubs for follow-up.
- **Energy:** √s = 240 GeV, integrated luminosity 10.8 ab⁻¹.
- **Signal:** e⁺e⁻ → ZH with Z → μμ (any H decay), i.e. process
  `wzp6_ee_mumuH_ecm240` in the FCCAnalyses winter2023 IDEA procDict.
- **Backgrounds:** `p8_ee_WW_ecm240` (or `p8_ee_WW_mumu_ecm240`),
  `p8_ee_ZZ_ecm240` (or `p8_ee_ZZ_mumu_ecm240`), `wzp6_ee_mumu_ecm240`
  (Z/γ* → μμ). Let Phase 1 strategy finalise the background list after
  inspecting the procDict.
- **Observable:** the recoil mass m_recoil computed against the dimuon
  system, m²_recoil = (√s − E_μμ)² − |p⃗_μμ|². Extraction is a template
  fit (or counting) of the recoil mass peak at m_H.
- **Simulation (primary):** CLD full-sim (`CLD_o2_v08`). Input samples on EOS:
  - `ee_mumuH`  → `/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090`


  **Follow the full-sim code pattern** used in
  `jeyserma/FCCAnalyzer/analyses/higgs_mass_xsec/analysis.py`, lines
  55-77 and the surrounding `if 'FullSim' in dataset.name:` branch:
  <https://github.com/jeyserma/FCCAnalyzer/blob/main/analyses/higgs_mass_xsec/analysis.py#L55-L77>

  Concretely, the histmaker must:
  - Apply `FCCAnalyses::unBoostCrossingAngle(PandoraPFOs, -0.015)`
    (and the same to `MCParticles`) before any kinematic cut — the
    crossing-angle correction is mandatory for full-sim.
  - Build the reco-particle collection from `PandoraPFOs`, not from
    the Delphes-era `ReconstructedParticles` alias.
  - Select muons with `FCCAnalyses::sel_type(13, PandoraPFOs)` rather
    than the pre-indexed `Muon#0.index` alias used in Delphes.
  - Use the full-sim MC association aliases (`_MCParticles_parents.index`,
    `_MCParticles_daughters.index`) rather than the fast-sim
    `Particle#0.index` / `Particle#1.index`.
  - Build the same downstream observables as the fast-sim reference
    (`m_recoil`, `m_mumu`, `muon_p`, `cosThetaMiss`) with the cut flow
    from the paper: two OS muons, 86 < m_μμ < 96 GeV, 20 < p_Z < 70 GeV,
    120 < m_recoil < 140 GeV, plus the missing-energy direction cut.
  - try BDT optimization 
  - do model-independence check via bias tests (explained in the paper)
  
- **Backgrounds not in full-sim:** The CLD full-sim sample list above
  does **not** include backgrounds. The strategy is to use  Delphes winter2023 IDEA for
  those backgrounds with an aliasing shim, (b) request production of
  CLD samples (out of scope for this session), or (c) constrain them
  from a sideband. Document the choice as a binding decision [D]. Use 100%.
- **Framework:** FCCAnalyses RDataFrame histmaker pattern. See
  `conventions/fcc_ee.md` and the reference histmaker copied into
  `phase3_selection/src/histmaker.py`. Use the FCCAnalyzer full-sim
  pattern (link above) as the authoritative template; the Delphes-only
  examples (`FCCAnalyses/examples/FCCee/higgs/mH-recoil/histmaker_mumu.py`,
  `jeyserma/FCCPhysics/analyses/h_zh/h_zh_leptonic.py`) remain useful
  references for the observable definitions and fit setup but must be
  adapted to the full-sim collections above.

## Key deliverables

- Phase 1: Strategy citing arXiv:2512.21290 and reproducing its
  μμ-channel systematic programme as the baseline commitment.
- Phase 3: Working `build_graph(df, dataset)` that produces the
  `m_recoil`, `m_mumu`, `muon_p`, `cosThetaMiss` histograms per process,
  with correct normalisation to 10.8 ab⁻¹.
- Phase 4a: Binned likelihood on the recoil mass with signal (ZH) as
  the parameter of interest and background yields as nuisance
  parameters; Asimov fit reports expected relative precision σ(ZH)/ZH.
- Phase 4b: ≥500 Poisson toys, pulls unit-Gaussian.
- Phase 4c: Full-stats expected result + comparison to the 0.52%
  leptonic combination quoted in arXiv:2512.21290 (keep in mind our
  target is the μμ-only line, which should be close to √2 × that).
- Phase 5: 50-100 page AN with full derivation, tables, and figures.

## Dual-sim note (post-session)

This session runs on **CLD full-sim** as the primary simulation for the
signal and for every background that has a CLD_o2_v08 sample available.
Whatever backgrounds Phase 1 elects to take from Delphes must be wired
through the Delphes↔CLD aliasing shim from `conventions/fcc_ee.md` and
documented as such. After Phase 5 PASSes, a Delphes-only cross-check of
the signal recoil-mass histograms may be produced in `comparisons/` as a
detector-simulation sanity check — not a re-running of the phased
workflow.

## Notes
- do not use the variable cos(theta_miss) in the cut nor BDT as it kills the model independence

## Pitfalls to avoid (lessons from earlier sessions)

These are real issues that broke the m_recoil peak shape in past iterations.
Each item must be checked at Phase 3.

1. **The FCCAnalyses `unBoostCrossingAngle` helper has the WRONG SIGN
   for the spring-2024 CLD data.** The helper applies `E' = γ(E − β·px)`,
   `px' = γ(px − β·E)`. jeyserma's reference code applies the *opposite*
   sign: `E' = E·sec(α) + px·tan(α)`, `px' = px·sec(α) + E·tan(α)`. On
   v05 and v08 mumuH, jeyserma's sign gives mode at 125.18 GeV with
   σ_core = 0.70 GeV (matches his published plot). The FCCAnalyses sign
   shifts mode to 127 GeV and inflates FWHM/2.355 by ~3.7× (0.70 → 2.59).
   No-op (skip the unboost entirely) gives mode at 125.5 with σ ≈ 1.5 GeV
   — partial fix only. **The right fix is to call
   `unBoostCrossingAngle(PandoraPFOs, +0.015f)` (positive sign) instead
   of `-0.015f`** in `selection.py:apply_crossing_angle`. Same for
   `unBoostCrossingAngleMC(MCParticles, +0.015f)`. Diagnostic: fit the
   m_recoil signal peak σ_core under three setups (no unboost / FCCA
   −0.015 / FCCA +0.015) — the correct setup gives σ_core ≈ 0.7 GeV with
   mode ≤ 125.2 GeV.

2. **Sort the chosen muon pair by p AFTER the χ² resonance builder.**
   `resonanceBuilder_mass_recoil` (and its Higgs-veto variant) emits the
   chosen pair in input-list order, NOT p-descending order. On Delphes the
   `Muon#0.index` collection happens to be p-sorted ~80% of the time, so
   `muon1`/`muon2` align with leading/sub-leading. On CLD, PandoraPFOs is
   in reconstruction order — `muon1` is leading only ~50% of the time, and
   carries a θ-position bias on top. This silently breaks any per-muon
   variable used downstream (per-muon p / θ histograms, BDT inputs that
   include `muon1_p`, `muon2_p`, `muon1_theta`, `muon2_theta` — the AN's
   Phase-3 figures 25–28 looked completely different between chains for
   exactly this reason). Fix: after the resonance builder, sort the chosen
   pair by `|p|` descending before defining `muon1_*`/`muon2_*`.

3. **Use `MUON_SCALE_REL = 1×10⁻⁵`, not the IDEA design spec 0.001.**
   The 0.1 % number quoted in the IDEA design report is the worst-case
   *uncalibrated* upper bound on muon momentum scale. Jan's reference
   implementation (`jeyserma/FCCAnalyzer/analyses/higgs_mass_xsec/analysis.py:391–392`)
   uses `lepton_momentum_scale(±1e-5)` — i.e., 100× tighter — because at
   FCC-ee the Z-pole runs (10⁵× more Z bosons than LEP) calibrate the
   muon momentum scale at the ~10⁻⁵ level via the Z-mass lineshape. The
   IDEA spec 0.001 is what we'd assume *with no calibration data*; 1e-5
   is what we'll *actually* know by the time σ(ZH) is measured.

   - Set `MUON_SCALE_REL = 1e-5` in `phase4_inference/4a_expected/src/_common.py:79`.
   - The justification line in the AN systematics section should read
     "muon momentum scale calibration achievable from Z-pole running at
     FCC-ee, ±10 ppm, per the reference μμ-channel implementation
     (`jeyserma/FCCAnalyzer/analysis.py:391`)".
   - With this prior, the muon_scale NP shrinks from rank-1 (17 % of CLD
     systematic budget) to a sub-percent contribution; the rank-1 spot
     moves to MC-stat or x-sec NPs.

   **Application convention (also matters):** Jan applies the scale
   variation to the muon 4-vectors *before* the χ² Z-builder runs, then
   re-runs the builder on scaled muons. We apply it as a deterministic
   ±150 GeV·rel shift to the m_recoil signal-template bin contents
   (`build_variations.py:60–86`). Both are valid and the numerical impact
   is the same to leading order at 1e-5. If precision on the muon_scale
   NP itself is ever scrutinised at review, prefer Jan's kinematic-correct
   form — apply `lepton_momentum_scale(±rel)` to the muon collection
   before building the Z, then recompute m_recoil. The linearised form
   we use is fine for the Asimov fit because the linear approximation is
   exact at first order in α.

4. **Field-naming differences between CLD productions.** PandoraPFOs in
   `CLD_o2_v05` exposes the muon ID via `.type`; in `CLD_o2_v08` via
   `.PDG`. The current FCCAnalyses C++ class only exposes `.PDG`. So
   v05 samples cannot be analysed through fccanalysis without a schema
   workaround — bypass via uproot if needed. The custom helper
   `sel_muons_pandorapfos` in `functions.h` uses `.PDG`; if a future
   production switches back to `.type` this helper will silently return
   empty muon collections.

5. **Luminosity unit conversion.** 10.8 ab⁻¹ = 10800 fb⁻¹ = 1.08 × 10⁷
   pb⁻¹. Cross sections in the procDict are in pb. Don't accidentally
   write `LUMI = 10800` when treating xs in pb — that's 1000× too low and
   silently scales every weight wrong.

6. **CLD MC statistics on `wzp6_ee_mumu` and `wzp6_ee_tautau` are tiny.**
   Spring-2024 has only 99k μμ and 100k ττ events (0.17% / 0.20% of full
   luminosity). After BDT cuts only ~41 / 3 effective events survive, each
   carrying weight ~577 / 504. This drives the BB-lite envelope on the
   dominant CLD background template and is the binding constraint on the
   final precision — independent of any selection or systematic-model fix. 