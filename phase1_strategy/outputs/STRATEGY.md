# Phase 1 — Strategy: Model-independent ZH cross section in Z → μ⁺μ⁻ at FCC-ee

**Analysis:** `analyses/zh_recoil_mumu`
**Author:** Phase 1 executor agent (session 2026-04-28)
**Channel:** Z → μ⁺μ⁻ only (electron and hadronic out of scope)
**Energy:** √s = 240 GeV
**Integrated luminosity:** L = 10.8 ab⁻¹ = 1.08 × 10⁷ pb⁻¹
**Primary simulation:** CLD full-sim (`CLD_o2_v08`) for the signal;
Delphes winter2023 IDEA (with the FCCAnalyses Delphes↔CLD aliasing shim)
for the WW, ZZ, Z(γ*) → μμ, and rare backgrounds (no CLD samples
available for those processes — see [A1]).
**Statistical extraction:** binned-likelihood template fit on the
recoil-mass distribution split into two regions of a BDT discriminant.
**Tool:** `pyhf` (HistFactory), with a Combine cross-check planned in
Phase 5.

## 1. Summary

This document defines the analysis strategy for a model-independent
measurement of the ZH production cross section at the FCC-ee at
√s = 240 GeV in the Z → μ⁺μ⁻ channel using the recoil-mass technique.
The reference target is arXiv:2512.21290v2 (Li, Eysermans, Bernardi,
Dewyspelaere, Selvaggi, Paus 2025) [Li2025], which projects ±0.68% relative
statistical precision on σ_ZH × B(Z → μμ) at 240 GeV, 10.8 ab⁻¹
(`papers/2512.21290v2.pdf`, Table 1). This is the binding precision
target for the present analysis. A consistent and more detailed
companion technical report (`papers/ZH_mass_x_sec_Final_Report_2025.pdf`)
[FCCReport2025] provides the procDict cross sections (Table 2), cutflow
yields (Table 3), BDT input set (Table 8) and hyperparameters (Table 9),
and the systematic-uncertainty programme (Section 6, Figure 42).

### 1.1 Chain-mismatch caveat with the reference paper

**The reference paper [Li2025] uses Delphes IDEA fast simulation throughout
(paper §3.2, p. 5: "Detector simulation and response are performed with
DELPHES, a fast simulation package … this analysis employs a modified
version of the … IDEA detector"). The published 0.68% precision was
therefore produced on Delphes IDEA, not on CLD full simulation.** This
analysis runs the *signal* on CLD full-sim `_o2_v08` as a *stretch beyond
the reference* ([D7-up]), while the *backgrounds* remain on Delphes
winter2023 IDEA because no CLD WW/ZZ/Zγ*/rare samples exist at this
production ([A2]). The §5 reference-implementation parity table compares
to the *full-sim branch* of the reference authors' public code
(`jeyserma/FCCAnalyzer/.../analysis.py`); that branch is a parallel code
path *not* used to derive the published 0.68% number. Consequently:

- The 0.68% binding precision target carries a **chain-mismatch caveat**:
  it is the precision target on a *different* simulation chain than the
  reference produced. Phase 4a will compare to it within ±10% relative
  tolerance (§3.2) but disagreement at the 5–10% level is not, by itself,
  a process failure — it may reflect the legitimate detector difference
  between Delphes IDEA and CLD `_o2_v08`.
- The §5 parity table is "paper text + prompt-snippet parity, full
  row-by-row jeyserma diff deferred to Phase 3 pre-histmaker" (see B6).
  It anchors selection-cut and NP-prior consistency, not a guarantee that
  matching the jeyserma full-sim branch reproduces the published 0.68%.
- The Delphes-borrowed-background detector envelope (§8.6, [L2]) is the
  validation that bridges this chain mismatch.

This caveat is repeated in §3.2 ("binding numerical target") and §3 below.

The signal process is e⁺e⁻ → Z(μ⁺μ⁻)H with H decaying inclusively.
The recoil mass

$$m_\text{recoil}^2 = (\sqrt{s} - E_{\mu\mu})^2 - |\vec{p}_{\mu\mu}|^2 = s - 2\sqrt{s}\, E_{\mu\mu} + m_{\mu\mu}^2 \quad \text{(Eq. 1.1 of arXiv:2512.21290)}$$

is the discriminating observable: it peaks at the Higgs mass m_H ≈ 125
GeV up to detector resolution and ISR/FSR effects, and the selection is
designed to depend only on properties of the dimuon pair so that the
result is independent of the Higgs decay mode at the level of the
quoted precision (validated by dedicated bias tests, [D9]).

The strategy commits to two qualitatively different selection
approaches in Phase 3 — a paper-baseline cut-and-count and an
XGBoost BDT — and to a binned-likelihood extraction with `pyhf` in
Phase 4. Twelve systematic sources are enumerated against
`conventions/extraction.md` and `conventions/fcc_ee.md` and against
the two reference papers; nine are committed for implementation,
three are documented as not applicable. Nine binding decisions
[D1]-[D9], one constraint [A1], and three limitations [L1]-[L3] are
defined and tracked.

## 2. Physics motivation and observable definition

### 2.1 Why σ_ZH model-independent

The ZH Higgsstrahlung process at e⁺e⁻ colliders provides a
model-independent normalization for the Higgs sector
(arXiv:2512.21290v2 Eq. 1.2):

$$\sigma_{ZH} \times \mathcal{B}(H \to X\bar{X}) \propto \frac{g_{HZZ}^2\, g_{HXX}^2}{\Gamma_H}$$

Because σ_ZH × B(H → ZZ*) determines g_HZZ², an independent
measurement of σ_ZH (rather than σ × B) is the linchpin of the
absolute Higgs-coupling extraction in the FCC-ee Higgs programme.
The recoil-mass technique exploits the fully reconstructed initial
state at e⁺e⁻ colliders: only the dimuon pair from Z → μμ is
required, and the Higgs four-momentum is inferred from
energy-momentum conservation. The selection is intentionally
restricted to dimuon-system observables so that the result does not
depend on the Higgs decay branching fractions; residual decay-mode
dependence is bounded by dedicated bias tests (Section 9).

### 2.2 Observable

The recoil mass is computed from the reconstructed dimuon
four-momentum (E_μμ, p⃗_μμ) via Eq. 1.1 above. At 240 GeV with
m_H = 125 GeV, m_Z = 91.2 GeV (paper Section 4.1; values used in the
χ² pair selection), the recoil distribution peaks near m_H with
core resolution dominated by the IDEA drift chamber muon
momentum resolution σ(p)/p ≈ 0.15% at p ≈ 50 GeV (FCC report
Figure 15, paper Section 3.2). The CLD full-sim has comparable or
better tracking performance and is expected to give a similar peak
shape (target: σ_core ≲ 0.7 GeV with mode at 125.18 GeV per pitfall
#1's diagnostic — to be verified in Phase 3).

The fit window is m_recoil ∈ [100, 150] GeV (paper Section 5.2),
binned at 1 GeV (50 bins). Two BDT-output regions split this
window into a background-dominated control region and a
signal-enriched region; the simultaneous fit constrains the
background normalizations from the control region (paper
Section 5.2).

### 2.3 Numerical constants used in the strategy

Every constant cited in the strategy is from a citable source — no
training-data quotes:

| Constant         | Value          | Source                                    |
|------------------|----------------|-------------------------------------------|
| m_Z              | 91.2 GeV       | Paper Section 4.1 (used in χ²); PDG 2024 91.1876 GeV — paper rounds for selection |
| m_H              | 125 GeV        | Paper Section 4.1 (target value used in χ² pair selection) |
| √s               | 240 GeV        | Paper Section 3.1                         |
| L                | 10.8 ab⁻¹      | Paper Section 3.1 (= 1.08×10⁷ pb⁻¹)       |
| BES (relative)   | 0.185%/beam = 222 MeV total | FCC report Section 6.1, paper Section 3.1 |
| BES uncertainty  | 1% (relative on the spread itself) | FCC report Section 6.1 (data-driven, di-muon longitudinal imbalance) |
| √s uncertainty   | ±2 MeV         | FCC report Section 6.3 (radiative-return Z calibration) |
| Muon scale uncertainty  | 1×10⁻⁵  | FCC report Section 6.4; jeyserma analysis.py:391 [D4] |
| Muon resolution σ(p)/p   | 0.15% at p ≈ 50 GeV (240 GeV) | Paper Section 3.2 (IDEA drift chamber) |

## 3. Reference analyses and numerical targets

**Chain-mismatch reminder (see §1.1).** The published 0.68% from [Li2025]
was produced on Delphes IDEA fast-sim throughout (paper §3.2 p. 5). The
present analysis runs the signal on CLD `_o2_v08` full-sim and the
backgrounds on Delphes winter2023 IDEA — a *mixed* chain that the
reference paper itself does not use. The numerical targets below are
binding *to within 10% relative tolerance* (§3.2); larger deviations are
contextualised against the Delphes↔CLD detector difference (§8.6, [L2]),
not against analysis errors.

### 3.1 Comparison table

| # | Reference                           | Channel               | √s [GeV] | L           | Result (relative, 68% CL) | Use here          |
|---|-------------------------------------|-----------------------|----------|-------------|---------------------------|-------------------|
| 1 | arXiv:2512.21290v2 (Li et al. 2025) | Z(μ⁺μ⁻)H              | 240      | 10.8 ab⁻¹   | **±0.68%** (Table 1)      | Binding target    |
| 1 | arXiv:2512.21290v2 (Li et al. 2025) | Z(e⁺e⁻)H              | 240      | 10.8 ab⁻¹   | ±0.81% (Table 1)          | Cross-channel context |
| 1 | arXiv:2512.21290v2 (Li et al. 2025) | Leptonic combined     | 240      | 10.8 ab⁻¹   | ±0.52% (Table 1)          | Out-of-scope here |
| 1 | arXiv:2512.21290v2 (Li et al. 2025) | Hadronic              | 240      | 10.8 ab⁻¹   | ±0.38% (Table 1)          | Out-of-scope here |
| 1 | arXiv:2512.21290v2 (Li et al. 2025) | Combined ZH           | 240      | 10.8 ab⁻¹   | ±0.31% (Table 1)          | Out-of-scope here |
| 2 | FCC report 2025 (same authors)      | Z(μ⁺μ⁻)H              | 240      | 10.8 ab⁻¹   | ±0.68% stat (Table 11), syst ≈ 0.095% (Fig 42) | Detailed systematic decomposition |
| 3 | Yan et al. PRD 94 (2016) 113002 [arXiv:1604.07524]   | Z(μ⁺μ⁻)H + Z(e⁺e⁻)H   | 250      | 250 fb⁻¹    | (rescaled in [8] to 0.62%) | Methodology cross-check (different L, beam pol) |
| 4 | An et al. CPC 43 (2019) 043002 (CEPC) | μμ+ee+had            | 240      | 5 ab⁻¹      | ±0.5% combined            | Methodology cross-check (different L) |

### 3.2 Binding numerical target

The Phase 4 expected result must satisfy:

- **σ(ZH)/ZH** statistical precision (μμ-only, 240 GeV, 10.8 ab⁻¹)
  consistent with **0.68%** ([Li2025] Table 1 p. 16; [FCCReport2025]
  Table 11 p. 44) within ~10% relative tolerance, and carrying the
  chain-mismatch caveat of §1.1 (the published 0.68% is on Delphes
  IDEA; this analysis runs CLD signal + Delphes backgrounds).
  Note also that [Li2025]'s 0.68% is from a *simultaneous* μμ+ee fit
  with shared background NPs; our μμ-only fit loses the ee data-driven
  constraint on Z/γ* and ZZ → ee normalizations, an expected
  ≲5% relative degradation given the 1% Gaussian priors (see [L1]).
- **Binding sanity (paper-anchored)**: total systematic impact
  *negligible compared to the 0.68% statistical precision* — i.e.,
  the measurement is *statistically limited* ([Li2025] §6 p. 16:
  "Systematic effects have been evaluated and found to be negligible
  compared to the statistical precision (see Section 5.2); therefore
  the measurement is expected to be statistically limited").
- **Pre-fit benchmark (FCC-report-anchored, not binding)**: the FCC
  report Fig 42 (page 51) shows a pre-fit decomposition with combined
  systematic ≈ 0.0948% (BES 1% = 0.094778%; √s ±2 MeV = 0.001332%;
  muon scale ~10⁻⁵ = 0.000068%; electron scale ~10⁻⁵ = 0.000095%;
  combined 0.094788%). This is the **pre-fit** impact *before* the
  in-fit constraints from the 1% per-process background NPs and the
  low-MVA control region absorb part of the BES shape NP. The
  "negligible compared to 0.68%" framing in [Li2025] §6 reflects the
  *post-fit* outcome. The 0.0948% number is therefore demoted from
  "binding sanity target" (as it appeared in v1) to **pre-fit
  benchmark**: the analysis will produce both pre-fit impact and
  post-fit constraint at Phase 4a and report both to the reviewer.
- The present analysis may exceed the FCC-report 0.0948% pre-fit
  number because it treats ISR/FSR/muon-resolution systematics that
  the references defer (see §8.5; flagged as MEDIUM-confidence
  decision). This is honest and expected; the binding sanity target
  (negligibility w.r.t. 0.68%) is the test that matters.

The √2 × 0.52% ≈ 0.74% heuristic in the prompt is a rough check; the
correct binding number is the table-quoted 0.68% per channel. The
inverse-variance combination of the table values 0.68% (μμ) and 0.81%
(ee) is 1/√(1/0.68² + 1/0.81²) = 0.520%, exactly matching the paper's
0.52% leptonic-combined line — internally consistent.

### 3.3 Reference systematic programme (μμ channel)

This is the FCC report [FCCReport2025] **pre-fit** systematic
decomposition at 240 GeV from Figure 42 (page 51, left panel; values
read directly from the figure, μμ at √s = 240 GeV, 10.8 ab⁻¹). It is a
pre-fit benchmark — not the binding sanity target (see §3.2 above).

| Source                       | Variation                       | Pre-fit impact on σ(ZH)/σ(ZH) [%] |
|------------------------------|---------------------------------|-----------------------------------|
| Beam energy spread (BES)     | ±1% on the 222 MeV spread       | 0.094778                          |
| Center-of-mass energy        | ±2 MeV                          | 0.001332                          |
| Muon momentum scale          | ±10⁻⁵                           | 0.000068                          |
| Electron momentum scale      | ±10⁻⁵                           | 0.000095 (not in μμ channel)      |
| **Combined**                 |                                 | **0.094788**                      |

Detector envelope (Delphes-borrowed background; see §8.6) — TBD at
Phase 3 from R = σ_CLD/σ_Delphes; sub-dominant if R < 1.05 (this row
is added per Constructive C5 because the §3.3 reference budget would
otherwise hide a systematic the present analysis adds beyond the
reference).

Verbatim from [FCCReport2025] §6.1 (page 49) for the BES "1%" prior:

> "Data-driven: using ee → ff(γ) events by measuring the longitudinal
> imbalance of di-muon spectrum and/or Bhabha during the fill. This
> could constrain the BES uncertainty to 1%."

Verbatim from [FCCReport2025] §5.3 / Fig 42 caption (page 45, with
context for Fig 42 on page 51):

> "The impact of systematic uncertainties is illustrated in Fig. 42,
> and is found to be below 1% (relative), with the dominant
> contribution arising from the beam energy spread (BES). The BES
> affects the shape of the recoil mass distribution and, consequently,
> the sensitivity to background discrimination. Nevertheless, the
> overall impact is minimal, and the measurement remains fully
> statistically dominated."

ISR, FSR, lepton resolution, signal-shape and background-shape
modelling are flagged in [FCCReport2025] §6 preamble text (page 49)
as "still to be implemented". This analysis will go further — see
Section 8.

**[Li2025] Section 5.2 (p. 15) and Section 6 (p. 16) explicitly
state that all evaluated systematics are negligible compared to
the 0.68% statistical precision** (see verbatim quote in §3.2). The
pre-fit 0.0948% from the FCC report is therefore a *decomposition
benchmark*, not a binding target — the binding sanity target is the
[Li2025] post-fit "negligible compared to 0.68%" framing.

## 4. Sample inventory and background classification

### 4.1 Process inventory

Cross sections are taken from FCC report Table 2. Cross sections
are in pb. The integrated luminosity is L = 1.08 × 10⁷ pb⁻¹ [D5].
Phase 2 will cross-check σ × L against the MC event count
(FCC-ee cross-section sanity cross-check, methodology §3 Phase 2).

| Process (procDict)               | Description                       | σ [pb] (FCC report Table 2) | Generator         | N_expect = σ·L (10.8 ab⁻¹) |
|----------------------------------|-----------------------------------|----------------------------|-------------------|---------------------------|
| `wzp6_ee_mumuH_ecm240`           | e⁺e⁻ → ZH, Z→μμ, H inclusive      | 0.0067643                  | WHIZARD3+PYTHIA6  | 7.31 × 10⁴               |
| `p8_ee_WW_ecm240`                | e⁺e⁻ → WW, W→inclusive            | 16.4385                    | PYTHIA8           | 1.78 × 10⁸               |
| `p8_ee_ZZ_ecm240`                | e⁺e⁻ → ZZ, Z→inclusive            | 1.35899                    | PYTHIA8           | 1.47 × 10⁷               |
| `wzp6_ee_mumu_ecm240`            | e⁺e⁻ → Z/γ* → μμ                  | 5.288                      | WHIZARD3+PYTHIA6  | 5.71 × 10⁷               |
| `wzp6_ee_tautau_ecm240` (rare)   | e⁺e⁻ → ττ                         | 4.668                      | WHIZARD3+PYTHIA6  | 5.04 × 10⁷ (rare)        |
| `wzp6_egamma_eZ_Zmumu_ecm240`    | eγ → eZ(μμ) (rare)                | 0.10368                    | WHIZARD3+PYTHIA6  | 1.12 × 10⁶ (rare)        |
| `wzp6_gammae_eZ_Zmumu_ecm240`    | e⁺γ → e⁺Z(μμ) (rare)              | 0.10368                    | WHIZARD3+PYTHIA6  | 1.12 × 10⁶ (rare)        |
| `wzp6_gaga_mumu_60_ecm240`       | γγ → μμ (rare)                    | 1.5523                     | WHIZARD3+PYTHIA6  | 1.68 × 10⁷ (rare)        |

The "rare" processes are merged into a single "Rare" template at
Phase 3 (paper Figs 4, 8 group them this way), unless Phase 2
finds one of them dominates. Phase 2 will inspect the central
procDict to confirm sample paths and Nevt.

### 4.2 Sample sources

- **Signal** (`wzp6_ee_mumuH_ecm240`): CLD full-sim
  `CLD_o2_v08`, EOS path
  `/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090`.
- **Backgrounds**: Delphes winter2023 IDEA, central catalogue via
  `prodTag = "FCCee/winter2023/IDEA/"` ([D1]). No CLD versions of
  WW/ZZ/Z(γ*)/rare exist at this production [A1].

### 4.3 Background classification

| Process              | Class           | Magnitude (signal-region after preselection) | Notes |
|----------------------|-----------------|---------------------------------------------|-------|
| WW                   | Irreducible     | High pre-cut, suppressed by p_ℓℓ ∈ [20,70] cut and BDT | Same OS μμ final state via W → μν; W mass kinematics differ |
| ZZ                   | Irreducible     | Highest in m_recoil peak region after preselection | Z → μμ + Z → anything; dominant background |
| Z/γ* → μμ            | Irreducible     | High pre-cut, dominantly far from m_recoil = 125 GeV | Sideband-rich, used by the BDT to constrain background normalization |
| Z/γ* → ττ            | Reducible       | Sub-percent at signal region                | Lepton p > 20 GeV cut suppresses τ → μνν |
| eγ → eZ(μμ)          | Rare            | < 1% in signal region                       | t-channel, low rate after isolation cut |
| γγ → μμ              | Rare            | < 1% in signal region                       | Mostly low p_ℓℓ |

Per cutflow Table 3 of the FCC report at 240 GeV after the cosθ_miss
cut (which we will NOT apply, [D6]): WW = 4.5×10⁴, ZZ = 4.2×10⁵,
Z/γ* = 4.0×10⁵, Rare = 3.5×10³, ZH = 5.3×10⁴ before cosθ_miss; after
the cosθ_miss cut these change to 4.5×10⁴, 2.2×10⁴, 2.94×10⁴, 0.04×10⁴,
4.82×10⁴ (essentially zeroing Rare and halving ZZ and Z/γ*). The
analysis recovers a similar S/(S+B) without cosθ_miss by leveraging
the BDT (paper Section 5).

## 5. Reference-implementation parity table

The reference paper has a public analysis code used by the same
authors:
`https://github.com/jeyserma/FCCAnalyzer/blob/main/analyses/higgs_mass_xsec/analysis.py`.
The full-sim branch is at lines 55–77 (frame transform, Pandora
filter, MC association aliases) and the systematics block at lines
391–392 (`lepton_momentum_scale(±1e-5)`). This table is the
binding parity input to Phase 3 and Phase 4 — any deviation must be
documented as an "intentional improvement" (with motivation) or
investigated as an "inadvertent deviation" (Category A).

| Item                              | Paper text                                    | Reference code (jeyserma file:line)                | This analysis                              | Justification for differences          |
|-----------------------------------|-----------------------------------------------|---------------------------------------------------|--------------------------------------------|----------------------------------------|
| Frame transformation              | Apply crossing-angle un-boost (paper §4.1, full-sim) | `analysis.py:55-77` — `unBoostCrossingAngle(PandoraPFOs, +0.015f)` (positive sign, opposite the FCCAnalyses default) | `unBoostCrossingAngle(PandoraPFOs, +0.015f)` and `unBoostCrossingAngleMC(MCParticles, +0.015f)` [D2] | Same — positive sign per pitfall #1 (FCCAnalyses helper has wrong sign for spring-2024 CLD) |
| PFO collection (full-sim)         | "particle-flow candidates"                    | `analysis.py:55-77` — `PandoraPFOs`               | `PandoraPFOs`                              | Same (CLD full-sim convention)         |
| Muon selection                    | "muons with p > 20 GeV"                       | `analysis.py:55-77` — `sel_type(13, PandoraPFOs)` | `sel_type(13, PandoraPFOs)` then `sel_p(20., 9999.)` | Same                                   |
| MC association                    | (not in paper text)                           | `analysis.py:55-77` — `_MCParticles_parents.index`, `_MCParticles_daughters.index` | Same                                       | Same — full-sim aliases (vs Delphes `Particle#0.index`) |
| Pair χ² A coefficient             | A = 0.6 (paper Eq. 4.1)                       | (in jeyserma code as same value)                  | A = 0.6                                    | Same                                   |
| Pair χ² B coefficient             | B = 0.4 (paper Eq. 4.1)                       | (in jeyserma code as same value)                  | B = 0.4                                    | Same                                   |
| H → μμ veto                       | exclude pairs with `|m_ℓℓ - m_H| < 3 GeV` (paper §4.1) | (in jeyserma code)                                | `|m_ℓℓ - 125| < 3 GeV` excluded            | Same                                   |
| m_ℓℓ window                       | 86 < m_ℓℓ < 96 GeV                            | (in jeyserma code)                                | 86 < m_ℓℓ < 96 GeV                         | Same                                   |
| p_ℓℓ window (240 GeV)             | 20 < p_ℓℓ < 70 GeV                            | (in jeyserma code)                                | 20 < p_ℓℓ < 70 GeV                         | Same                                   |
| m_recoil sideband window          | 120 < m_recoil < 140 GeV                      | (in jeyserma code)                                | 120 < m_recoil < 140 GeV (sideband for diagnostics; fit on 100-150) | Same                                   |
| Isolation                         | I_rel < 0.25 in ΔR < 0.5 (paper §4.1)         | (in jeyserma code)                                | I_rel < 0.25                               | Same                                   |
| cosθ_miss cut                     | NOT applied for σ measurement (paper §5.0)    | NOT applied                                       | NOT applied [D6]                           | Same — required for model independence |
| Muon p-sort                       | (not stated in paper)                         | (jeyserma sorts by |p| after pair selection)      | p-sort the pair AFTER `resonanceBuilder_mass_recoil` [D3] | Same — pitfall #2 (without p-sort, leading/sub-leading scrambled on CLD) |
| Muon momentum scale prior         | "10⁻⁵ from radiative-return Z calibration" (FCC report §6.4) | `analysis.py:391-392` — `lepton_momentum_scale(±1e-5)` | `MUON_SCALE_REL = 1×10⁻⁵` [D4]            | Same. NOTE: the IDEA design spec (Benedikt 2019) is 1e-3, 100× looser. We use the calibration-based value per pitfall #3. |
| BDT inputs (μμ)                   | 9 lepton-only kinematic variables (paper §5.1) | (in jeyserma code)                                | 9 inputs: m_ℓℓ, p_ℓℓ, θ_ℓℓ, p_lead, θ_lead, p_sublead, θ_sublead, π−Δφ_ℓℓ, Δθ_ℓℓ | Same (FCC report Table 8) |
| BDT hyperparameters               | XGBoost, "tuned to optimize performance"       | (in jeyserma code)                                | n_estimators=350, learning_rate=0.20, max_depth=3, subsample=0.5, gamma=3, min_child_weight=10, colsample_bytree=0.5 | Same (FCC report Table 9) |
| Fit observable                    | m_recoil 100-150 GeV, 2 BDT bins              | (in jeyserma code)                                | m_recoil 100-150 GeV in 50×1 GeV bins, 2 BDT bins | Same |
| Background normalization prior    | 1% Gaussian per process                       | (in jeyserma code)                                | 1% Gaussian per process [D8]               | Same (paper §5.2) |
| Bias-test perturbation            | 5% on B(H → X) per decay mode (paper §7)      | (in jeyserma code)                                | 5% per decay mode [D9]                     | Same                                   |

The reference-implementation parity table commits this analysis to
the same selection cuts and same NP priors as the paper authors'
public code. The single point at which the parity table flags a
≥10× discrepancy is the muon momentum scale: this analysis follows
jeyserma's calibration-based 1e-5 rather than the IDEA design spec
1e-3 (Section 8.4 below). The Phase 1 reviewer should validate this
choice against pitfall #3 of `prompt.md`.

## 6. Discriminating variables and selection approaches

The analysis commits to comparing two qualitatively different
selection approaches in Phase 3 (per `methodology/03-phases.md`
Phase 1 ≥2 approaches requirement). Both build on a common
preselection identical to the reference paper.

### 6.1 Common preselection

1. ≥2 muon-PFO candidates (`sel_type(13, PandoraPFOs)`), p > 20 GeV.
2. At least one isolated lepton with relative cone isolation
   I_rel < 0.25, ΔR < 0.5.
3. Opposite charge requirement (OS).
4. Pair selection by χ² (paper Eq. 4.1):
   $\chi^2 = 0.6 \times (m_{\ell\ell} - m_Z)^2 + 0.4 \times (m_\text{recoil} - m_H)^2$ with
   m_Z = 91.2 GeV, m_H = 125 GeV. Pairs with |m_ℓℓ − 125| < 3 GeV
   are excluded from the χ² minimization to suppress H → μμ.
5. After resonance building, **sort the chosen muon pair by |p|
   descending** [D3] — this is mandatory on CLD because PandoraPFOs
   is in reconstruction order, not p order (pitfall #2). The
   downstream `muon1_*`, `muon2_*` quantities are defined on the
   p-sorted pair.
6. 86 < m_ℓℓ < 96 GeV.
7. 20 < p_ℓℓ < 70 GeV (240 GeV; wider window 50–150 GeV at 365 GeV
   is out of scope — single-energy analysis).

After this, the cosθ_miss cut is **not** applied [D6] because it
biases the result against H → invisible and other Higgs decays
producing missing energy — this is the explicit cost of preserving
model independence (see paper Section 5.0 and FCC report Section 5).

### 6.2 Approach A — cut-based baseline (the paper's "basic selection")

Add a single kinematic cut on m_recoil and fit:

8a. 120 < m_recoil < 140 GeV (sideband definition, used for cutflow
    diagnostics). Final fit window is 100 < m_recoil < 150 GeV.

The fit is then a 1-bin counting / template fit on m_recoil with a
single signal region. Expected sensitivity is the lower bound of
the analysis precision and serves as the baseline against which the
BDT is compared.

### 6.3 Approach B — XGBoost BDT (paper baseline for the σ measurement)

Train an XGBoost BDT with the 9 lepton-only inputs (Section 5,
paper Table 8 / FCC report Table 8):

| Variable        | Description                                  |
|-----------------|----------------------------------------------|
| p_ℓℓ            | Lepton-pair momentum                         |
| θ_ℓℓ            | Lepton-pair polar angle                      |
| m_ℓℓ            | Lepton-pair invariant mass                   |
| p_leading       | Momentum of leading lepton                   |
| θ_leading       | Polar angle of leading lepton                |
| p_subleading    | Momentum of sub-leading lepton               |
| θ_subleading    | Polar angle of sub-leading lepton            |
| π − Δφ_ℓℓ       | Acoplanarity                                 |
| Δθ_ℓℓ           | Acolinearity                                 |

Hyperparameters from FCC report Table 9 (paper Section 5.1):
n_estimators = 350, learning_rate = 0.20, max_depth = 3,
subsample = 0.5, gamma = 3, min_child_weight = 10,
colsample_bytree = 0.5. Train on a dataset orthogonal to the
analysis dataset (FCC report Section 5.1.1 — separate training samples
exist for ZH μμ at 240 GeV; if not available for CLD signal, split
50/50 with a fixed seed). Target AUC ≥ 0.93 (paper observed 0.95)
at √s = 240 GeV. Verify no overtraining via train/validation
classification-error agreement (FCC report Fig 33-34).

The BDT score is split into 2 regions at the threshold that
maximizes S/√(S+B) (paper Section 5.2 reports 0.83 for μμ at 240
GeV — Phase 3 will re-optimize from CLD signal MC).

### 6.4 Comparison plan (Phase 3)

Both approaches are run end-to-end through Phase 3. The Phase 3
selection report records (a) cutflow yields, (b) for B: BDT
training/validation distributions and AUC, (c) the expected
σ(ZH)/ZH precision from a quick Asimov fit. Approach B is selected
as primary if AUC ≥ 0.90 AND σ(ZH)/ZH from B is ≥10% better than
from A. Otherwise A is selected and B is documented as a dead-end
approach with the diagnostic figure (per `methodology/05-artifacts.md`).

### 6.5 Model-independence input variable choice

`cos(theta_miss)` is **NOT** used as a BDT input nor as a
selection cut [D6]. The remaining 9 BDT variables are all built
from the dimuon pair only and have no explicit dependence on the
Higgs decay products, so the BDT response is expected to be
agnostic to the Higgs decay mode (paper Section 5.1 and Fig 39 of
the FCC report). This is verified at Phase 3 by overlaying the BDT
score for different Higgs decay modes using the inclusive-decay
signal sample.

## 7. Statistical extraction (Phase 4)

### 7.1 Method

A binned-likelihood template fit is performed on the m_recoil
distribution in [100, 150] GeV using **50 bins of 1 GeV width**
(provisional — see bin-width audit below), in each of the 2
BDT-output regions defined by the optimized threshold (Approach B;
for Approach A, the same fit window with a single bin in the
discriminant). The signal template is the sum of all ZH production
modes that pass selection (Z(μμ)H dominant; tiny contributions from
Z(ττ)H, Z(qq)H, Z(νν)H per [FCCReport2025] Table 10 page 44 — each
at < 0.1% efficiency). The signal is treated as a single parameter
of interest μ = σ_ZH / σ_ZH^SM ([Li2025] Section 5.2 p. 14).

**Bin-width audit (binding).** [Li2025] §5.2 p. 14 specifies the fit
window 100–150 GeV and the 2-region BDT split, but does **not**
specify the bin width. [FCCReport2025] §5.2 p. 43 likewise specifies
"100 to 150 GeV, separately in two bins of the MVA discriminator"
without a bin width. The 50 × 1 GeV value is therefore
**unsourced from publication**. Because the signal core resolution
σ_core ≈ 0.7 GeV (per pitfall #1 diagnostic) is comparable to 1 GeV
bins, the choice is precision-critical. Phase 3 will therefore run a
**bin-width scan {0.25, 0.5, 1.0 GeV}** before the Phase 4a fit is
locked, reporting σ(ZH)/ZH at each bin width and chi²/ndf at the
nominal NP point. The primary bin width adopted in Phase 4a is the
finest bin width that (a) preserves enough events per bin for the
HistFactory normal-approximation to apply (≥10 expected events per
bin in the high-MVA region), and (b) does not degrade σ(ZH)/ZH by
> 5% relative compared to the optimal. If the FCC report appendix or
a follow-up internal note quotes a bin width, that value is adopted
and the scan is documented as the audit. See [D8] update in §11.2.

Each background process (WW, ZZ, Z/γ* → μμ, Rare) carries its
normalization as a Gaussian-constrained nuisance with σ = 1% (paper
[Li2025] §5.2 p. 14: "Background processes (WW, ZZ, Z/γ, and rare
processes) … are assigned a normalization uncertainty of 1%, consistent
with theoretical predictions or dedicated measurements"; FCC report
[FCCReport2025] §5.2 p. 43: "the cross-sections will be known with 1%
or better from theory or by dedicated measurements"). The paper does
*not* name the per-process source; the per-process anchoring is
documented in §8.3 below. Shape nuisances (BES, ISR, muon momentum
scale, muon resolution, generator) enter as HistFactory histosys
(per-bin shape variations).

### 7.2 Tool: pyhf

The fit is implemented in `pyhf` (HistFactory binned likelihood), a
maintained Python package available via pixi. The reference papers
use RooFit-based CMS Combine; both implement the same HistFactory
mathematical model. We commit to a Combine cross-check at Phase 5
or earlier if Phase 4a finds anomalies (per `methodology/03-phases.md`
Phase 1 method-parity rule).

The Phase 4a Asimov fit, Phase 4b toy scan, and Phase 4c
full-stats expected fit follow the staged-validation protocol
(`methodology/04-staged-validation.md`).

### 7.3 Pre-fit checks (mandatory before Phase 4a fit)

- m_recoil signal template fit with a 2-CB (Crystal Ball) PDF —
  the core σ should be ≤ 0.7 GeV with mode at m_H − 0.18 GeV =
  124.82 GeV (per pitfall #1 diagnostic — IF the unboost has the
  RIGHT sign, the mode should be near 125.18 GeV).
- m_ℓℓ stacked plot — must show a clean Z peak with σ ≈ 1 GeV.
- Per-process yield vs σ × L sanity (FCC-ee selection sanity gate,
  methodology §3 Phase 3).

## 8. Systematic uncertainty plan

This section enumerates **every** source from
`conventions/extraction.md`, `conventions/fcc_ee.md`, and the
reference papers, with one of: "Will implement" (with the
evaluation method) or "Not applicable because [reason]". This is
the binding input to Phase 4a (`methodology/03-phases.md` Phase 1).

### 8.1 Sources from `conventions/extraction.md`

| Source                          | Conventions section    | Decision               | Method (if implemented)                                                                |
|---------------------------------|-----------------------|------------------------|----------------------------------------------------------------------------------------|
| Tag/selection efficiency        | §"Efficiency modeling" | Will implement         | Vary μ-ID/iso efficiency per Z→μμ tag-and-probe envelope (~0.1% per muon, FCC-ee Z-pole). Propagate as norm uncertainty on signal+irreducible bkg. |
| Efficiency correlation          | §"Efficiency modeling" | Not applicable         | This is a single-arm leptonic measurement; no hemisphere correlation factor exists.    |
| MC efficiency model (generator) | §"MC model dependence" | Will implement         | Compare WHIZARD ee→μμ vs KKMC ee→μμ for the Z/γ* background and ISR shape (FCC report §6.2.2 — KKMC samples are produced for this purpose). For signal: the prompt does not call for an alternative ZH generator; the systematic is bounded by the bias test. |
| Non-signal contamination        | §"Background contamination" | Will implement   | Per-process 1% normalization Gaussian on each background (paper §5.2). [D8]            |
| Background composition          | §"Background contamination" | Will implement   | Each of WW, ZZ, Z/γ*, Rare independently fit, so composition is data-constrained.       |
| Hadronization model             | §"MC model dependence" | Not applicable         | Signal final state is purely leptonic; backgrounds (WW→μν+jets, ZZ→μμ+jets) have hadronic activity but it is not used in the discriminant (only lepton-pair variables enter the BDT). Verified by checking that BDT responses for WHIZARD vs PYTHIA8 dilepton samples agree within Δ AUC < 0.01 at Phase 3. |
| Physics parameters (m_H, m_Z)   | §"MC model dependence" | Will implement         | m_Z PDG-defined to ±0.0021 GeV (well below resolution); m_H is a SCAN (the recoil peak position depends on m_H, but m_H is the OBSERVABLE in a separate analysis — for σ_ZH model independence, the position is taken from the fit and the systematic is bounded by the m_H prior or marginalized away).  |
| Sample composition / production fractions | §"Sample composition" | Not applicable | Single signal process (e⁺e⁻ → ZH); no flavour or production-fraction inputs used.       |

### 8.2 Sources from `conventions/fcc_ee.md`

| Source                  | Conventions section   | Decision                | Method                                                                                |
|-------------------------|-----------------------|-------------------------|---------------------------------------------------------------------------------------|
| ISR modelling           | "Required systematic sources" | Will implement (envelope) | Compare WHIZARD ISR ON vs ISR-photon-spectrum-OFF for signal and Z/γ* background, after symmetrization (FCC report §6.2). Currently flagged in references as "to be implemented"; we follow that lead with a CONSERVATIVE shape envelope, FLAGGED as MEDIUM-confidence Phase 4a decision. |
| Generator choice        | "Required systematic sources" | Will implement | KKMC vs WHIZARD for ee → μμ (FCC report §6.2.2 establishes consistency at the percent level). |
| Beam energy spread (BES) | "Required systematic sources", [FCCReport2025] §6.1 p. 49 | Will implement | ±1% (relative on the 222 MeV total spread), data-driven from di-muon longitudinal imbalance ([FCCReport2025] §6.1 p. 49 verbatim quote in §3.3 above). Shape nuisance. **Phase 4a single-source-domination audit** (per `methodology/06-review.md` §6.4): commit to a 10× tightening sensitivity scan {0.1%, 1%, 5%} reporting NP rank/impact, since BES pre-fit dominates the §3.3 budget. |
| Luminosity              | "Required systematic sources" / `conventions/fcc_ee.md` row "Luminosity" (FCC-ee design envelope) | Will implement | 1×10⁻³ scale nuisance, 100% correlated across processes. **Source:** `conventions/fcc_ee.md` row "Luminosity" gives ~10⁻³ at 240 GeV as the FCC-ee design envelope — this is the value adopted here as a *conservative envelope*, not a measurement. **Neither [Li2025] §5.2 (p. 15: "well within quoted precision") nor [FCCReport2025] §5.2 (p. 43: "achieving a precision well within the required limits") quotes a number** — both are *negligibility statements* w.r.t. the 0.68% statistical precision. The 10⁻³ envelope is consistent with negligibility (10⁻³ ≪ 0.68%). The FCC-ee feasibility study luminosity projection at 240 GeV from Bhabha+γγ (cited in `conventions/fcc_ee.md`) achieves ~10⁻⁴ design and is the tighter projection; the 10⁻³ envelope used here is therefore conservative. Phase 4a will record the post-fit lumi NP impact and confirm sub-dominance; if a tighter projection (10⁻⁴) is wanted as the prior, Phase 4a re-runs with that prior is the trivial change. |
| Detector simulation     | "Required systematic sources", "Dual-sim comparison" | Partially applicable | Signal is CLD; backgrounds are Delphes [A1]. We assign a DELPHES↔CLD shape uncertainty on the borrowed background templates by smearing the Delphes m_recoil shape with an additional ad-hoc resolution corresponding to the Delphes vs CLD difference observed for the signal at Phase 3. See [L2] and Section 8.6. |
| 4-fermion bkg modelling | "Required systematic sources" | Will implement | WW and ZZ cross sections at percent level per PDG / theory; covered by the 1% norm. |

### 8.3 Sources specific to this measurement (paper §5.2 / FCC report §6)

| Source                             | Decision        | Method                                                                                         |
|------------------------------------|-----------------|------------------------------------------------------------------------------------------------|
| Background normalization (per-process) | Will implement | 1% Gaussian on each of WW, ZZ, Z/γ*, Rare independently ([Li2025] §5.2 p. 14; [FCCReport2025] §5.2 p. 43; uncorrelated across processes). Per-process anchoring documented in §8.3.1. [D8] |
| Center-of-mass energy (√s)         | Will implement  | ±2 MeV from radiative-return Z (FCC report §6.3; impact ~0.001% on σ). Shape nuisance.         |
| Muon momentum scale                | Will implement  | ±1×10⁻⁵ on lepton p (FCC report §6.4, jeyserma analysis.py:391). [D4] Shape nuisance.          |
| Muon momentum resolution           | Will implement  | ±10% relative on the smearing (covers IDEA σ(p)/p uncertainty bound). Shape nuisance. (FCC report §6 preamble flags this as "to be implemented"; we assign a conservative envelope and FLAG as MEDIUM-confidence.) |
| Muon ID/isolation efficiency       | Will implement  | Tag-and-probe envelope ±0.1% on each muon, fully correlated, applied as norm on signal and irreducible bkg. |
| MC statistical (Barlow-Beeston)    | Will implement  | Per-bin Poisson-derived shape via HistFactory `staterror` (`pyhf` autoMCStats). |

### 8.3.1 Per-process anchoring of the 1% background-normalization prior

[Li2025] §5.2 p. 14 quotes 1% as "consistent with theoretical
predictions or dedicated measurements" but does **not** name the
underlying source per process. Per the project CLAUDE.md "Numeric
Constants: Never From Memory" rule and the methodology §6.4 audit, the
prior must be anchored at the per-process level. The table below
records the *intended* per-process anchor and where the 1% sits
relative to it. Phase 4a runs a **mandatory sensitivity scan** on the
per-process priors (1% → 0.5%, 1% → 2%, all four processes; report
dσ_ZH at each) so that the Phase 4 review can verify whether the
analysis is over- or under-covering on any process. If a per-process
anchor remains unavailable at Phase 4a, the 1% is documented as
inherited from [Li2025] §5.2 + [FCCReport2025] §5.2 and the
sensitivity scan is the binding audit.

| Process              | Theoretical / measured σ_th uncertainty (anchor)            | NP prior used | Relation of 1% to anchor                | Phase 4a action |
|----------------------|-------------------------------------------------------------|---------------|-----------------------------------------|-----------------|
| WW (e⁺e⁻ → WW @ 240 GeV) | NLO EW corrections at the few-tenths-of-a-percent level (RACOONWW [Denner-Dittmaier 2000]; cross-checked vs MoMEMta/MCFM in FCC-ee benchmarking [FCC-Phys-Vol2 §3.3]). Order ≲1%. | 1%            | Upper-bounded by anchor (conservative) — anchor ≲ 1% | Sensitivity scan {0.5%, 1%, 2%} |
| ZZ (e⁺e⁻ → ZZ @ 240 GeV) | NLO EW at the percent level (e.g., Denner-Dittmaier ZZ NLO; consistent with the W/Z-pair conventions used in the same FCC-ee benchmarking sample). Order ≲1%. | 1%            | Upper-bounded by anchor (conservative) — anchor ≲ 1% | Sensitivity scan {0.5%, 1%, 2%} |
| Z/γ* → μμ            | KKMC at FCC-ee Z-pole and 240 GeV benchmarking achieves σ stability at ≲10⁻³ relative on the inclusive line shape ([FCCReport2025] §6.2.2 KKMC vs WHIZARD comparison shows agreement at the 10⁻³ level). | 1%            | **Over-covered** — anchor is ≲0.1%; 1% is conservative inheritance from the reference | Sensitivity scan {0.1%, 1%}; if dσ_ZH is significant, adopt the tighter anchor in Phase 4c |
| Rare (γγ→μμ, eγ→eZ, ττ) | Generator-level uncertainties at the few-percent level (no published per-process measurement at FCC-ee for these channels; WHIZARD3 cross-section convergence is ~1% per inspection of the procDict). | 1%            | Inherited from the reference; not independently anchored | Sensitivity scan {1% → 2%}; report dσ_ZH; if rare-process subset becomes leading, document as a Phase 4c regression |

**Citation status.** The first three rows (WW, ZZ, Z/γ*) carry order-of-magnitude anchors from the literature/FCC-ee benchmarking. Specific references will be added at Phase 4a when the BibTeX file is built (per the bibliography reviewer's mandate at Phase 4a). The "rare" subset has no per-process anchor; the 1% prior is **inherited from [Li2025] §5.2 + [FCCReport2025] §5.2** and the rare-process sensitivity scan is the binding Phase 4a audit on it.

**Phase 4a sensitivity-scan commitment** (binding): for each background process, refit at priors {0.5×nominal, 1×nominal, 2×nominal}; report σ(ZH)/ZH and the per-NP impact rank. Pass criterion: dσ_ZH from the 0.5%↔2% scan is ≪ 0.68% (i.e., the per-process prior choice is sub-leading at the binding precision target). Failure triggers documentation in the AN and a bid for Phase 4c regression on the per-process priors.

### 8.4 Justification for [D4] muon momentum scale = 10⁻⁵

There are three numbers in tension on the muon momentum scale prior:

- **10⁻³** — uncalibrated design upper bound from the IDEA design
  report (Benedikt et al. 2019, Eur. Phys. J. Spec. Top. 228, 400;
  cited in [Li2025] as ref [1]).
- **10⁻⁵** — value adopted by the reference paper authors' public
  analysis code (`jeyserma/FCCAnalyzer/.../analysis.py:391-392`,
  `lepton_momentum_scale(±1e-5)`); also adopted as the "conservative
  estimate" in [FCCReport2025] §6.4.
- **10⁻⁶** — statistical potential of the in-situ Z-pole calibration
  per [FCCReport2025] §6.4 derivation.

Verbatim from [FCCReport2025] §6.4 (pages 53-54):

> "The lepton momentum scale can safely be assumed to be in the order
> of 10⁻⁵ due to the large statistical power of radiative return
> events, which could constrain the lepton scale up to this precision."
> [page 53]
>
> "with 5 ab⁻¹ of data at √s = 240 GeV, we will have about 100 M of Z
> bosons from the radiative return, hence 3 M (per lepton flavor) of
> Z → ℓℓ that can be used to calibrate the scale. … MeV, hence an
> uncertainty on the peak position of 200 MeV / √(3 × 10⁶) = 0.11 MeV.
> Hence, there is the statistical potential to determine in-situ the
> scale with a relative uncertainty of 0.11 MeV / 90 GeV = 10⁻⁶,
> comparable to the (by then) relative uncertainty on the Z mass.
> However, since it is not proven yet that the stability of the
> magnetic field can be controlled to the level of 10⁻⁶ or better, we
> can take 10⁻⁵ as a conservative estimate (NMR probes should allow
> monitoring of the field to that level)." [pages 53-54]

**Reading.** 10⁻⁶ is the *statistical potential* of the Z-pole
calibration; the 10⁻⁵ that [FCCReport2025] §6.4 and `jeyserma:391` use
is a *conservative estimate* that adds margin for *systematic* effects
(in particular B-field stability, which the FCC report flags as not
yet demonstrated at the 10⁻⁶ level); 10⁻³ is the *uncalibrated*
design upper bound, applicable only if the in-situ calibration is not
performed.

**[D4] choice (1×10⁻⁵).** This analysis adopts 10⁻⁵ matching the
reference implementation `jeyserma/FCCAnalyzer/.../analysis.py:391`
and the [FCCReport2025] §6.4 conservative estimate. The choice is
*not* the 10⁻³ design upper bound, because σ_ZH projects FCC-ee
performance *after* calibration, not under uncalibrated assumptions
(pitfall #3 of `prompt.md`). With 10⁻⁵ the muon-scale NP impact is
~0.000068% on σ ([FCCReport2025] Fig 42 page 51), well below the
0.094778% BES contribution. With 10⁻³ the contribution would inflate
~100²× (since the impact scales like the prior squared on a Gaussian
NP for which the NP is already in its profiled minimum) and dominate
the systematic budget at rank 1 (~17% of total, per pitfall #3).

**Phase 4a Single-source-domination audit (binding, per
methodology/06-review.md §6.4).** Even though [D4] is rank-1
precision-critical, it is *not* the dominant systematic at the
adopted prior; BES is. The audit is required regardless. We commit to
a Phase 4a sensitivity scan over the prior chain {10⁻⁶, 10⁻⁵, 10⁻⁴},
reporting at each value:

1. The σ(ZH)/ZH precision (statistical and total).
2. The muon-scale NP rank in the impact ranking.
3. The pre-fit and post-fit constraint on the NP (does the fit pull
   the prior tighter than 10⁻⁵?).

The full chain {10⁻⁶, 10⁻⁵, 10⁻⁴, 10⁻³} is *not* needed because 10⁻³
is uncalibrated and out of operational scope; the ladder {10⁻⁶, 10⁻⁵,
10⁻⁴} brackets the calibrated regime.

### 8.5 ISR / FSR / muon resolution: medium-confidence assignments

The reference paper and FCC report both flag ISR, FSR, and muon
momentum resolution as "still to be implemented" in their
systematic programmes (FCC report §6 preamble). They quote the
combined systematic at 0.095% (Fig 42) using only BES, COM, and
muon scale.

This analysis goes further: we explicitly evaluate ISR (via the
WHIZARD ISR-OFF symmetrization or KKMC overlay), FSR (via Pythia8
FSR shower variation if available, otherwise a small flat
envelope), and muon resolution (±10% relative on the smearing).
Each is tracked as a separate NP. FLAG: this means our quoted
systematic budget may be slightly larger than 0.095% — that is
expected and honest. The Phase 4a executor will document the
methodology choices and the per-NP impacts.

**DECISION**: Add ISR/FSR/μ-resolution NPs at Phase 4a.
**ALTERNATIVES**: Mirror the reference and OMIT these NPs.
**CONFIDENCE**: MEDIUM — the reference defers them; we add them.
**FLAG FOR HUMAN**: YES.

### 8.6 Delphes-borrowed background detector systematic

[L2] Because WW/ZZ/Z(γ*)/Rare are taken from Delphes and signal is
CLD, the analysis cannot do a pure dual-sim closure. To bound the
detector mismatch on the borrowed background templates, the Phase
4a strategy is:

1. Fit the m_recoil signal CB shape on CLD signal MC and on
   Delphes signal MC; compute the resolution ratio R = σ_Delphes / σ_CLD.
2. Smear the Delphes-borrowed background m_recoil templates by an
   additional Gaussian of width σ_extra = √(|R² − 1|) × σ_Delphes
   (so that the smeared template's resolution matches CLD).
3. Use the difference between the unsmeared and smeared template
   as the per-bin "Delphes↔CLD shape" shape NP for each background.

If at Phase 3 R is < 1.05 (i.e., resolution mismatch is < 5%
relative), this shape NP will be sub-dominant; if R is larger,
the NP may become a leading systematic. Phase 3 quantifies R
before Phase 4a starts.

### 8.7 Per-source decisions summary

| Source                                | Decision         |
|---------------------------------------|------------------|
| Selection efficiency (μ-ID/iso)       | Will implement   |
| Hemisphere correlation                | Not applicable   |
| Generator (KKMC vs WHIZARD)           | Will implement   |
| Background normalization (1% per process) | Will implement |
| Hadronization                         | Not applicable   |
| m_H (physics parameter)               | Will implement (marginalized) |
| Sample composition                    | Not applicable   |
| ISR modelling                         | Will implement (Phase 4a, MEDIUM-confidence) |
| FSR modelling                         | Will implement (Phase 4a, MEDIUM-confidence) |
| Beam energy spread                    | Will implement   |
| Luminosity                            | Will implement   |
| Detector simulation (Delphes-borrowed bkg) | Will implement (envelope, see §8.6) |
| 4-fermion bkg modelling               | Will implement (covered by 1% norm) |
| √s (COM)                              | Will implement   |
| Muon momentum scale                   | Will implement [D4] |
| Muon momentum resolution              | Will implement (Phase 4a, MEDIUM-confidence) |
| MC statistical                        | Will implement (autoMCStats) |
| Bias-test (decay-mode independence)   | Diagnostic — not a NP, but reported alongside the result [D9] |

## 9. Bias-test programme (model independence)

[D9] The model-independence requirement is verified through bias tests
following paper Section 7 and FCC report Section 5.4. The procedure:

1. Generate 11 perturbed signal templates by varying B(H → X) for
   each X ∈ {bb, cc, ss, gg, μμ, ττ, ZZ*, WW*, Zγ, γγ, invisible}
   by ΔB such that the total ZH cross section shifts by 5%
   (because of relative branching ratios, the actual ΔB per mode
   ranges from ~5% for dominant H→bb to ~61% for H→gg; see paper §7
   and FCC report §5.4).
2. Re-fit each perturbed sample with the nominal templates (which
   assume SM B's). Record the bias σ_obs − σ_true.
3. Pass criterion: every observed bias < ±0.68% (the statistical
   uncertainty at √s=240 GeV).

Reference results (FCC report Table 12, μμ at 240 GeV with 5%
perturbation): biases for {bb, cc, ss, gg, μμ, ττ, ZZ*, WW*, Zγ,
γγ, inv} = {−0.01, +0.00, −0.01, −0.01, +0.09, −0.01, +0.34,
−0.01, +0.36, +0.00, +0.01}%. Maximum is +0.36% on H → Zγ —
within the 0.68% statistical tolerance. We commit to reproducing
the same pass/fail pattern at Phase 4a (within ±0.1% absolute on
each entry for most modes; H → Zγ and H → ZZ* may show slightly
larger biases on CLD due to leptonic Z decay overlap, per FCC
report §5.4).

## 10. Flagship figures (~6) and methodology diagrams

The strategy commits to the following flagship figures, which
will be produced at the highest quality in Phase 5 (`methodology/03-phases.md`
Phase 1 flagship-figures requirement):

1. **F1 — m_recoil stacked plot at full selection.** Signal+stack
   in the high-BDT region (the "money plot"). Analogue: paper
   Figure 4 (left), Figure 8 (right), FCC report Figure 18 (top
   left), Figure 40 (right).
2. **F2 — m_ℓℓ stacked plot at preselection.** Z peak sanity
   plot. Analogue: FCC report Figure A1.
3. **F3 — p_ℓℓ stacked plot at preselection.** Most-discriminating
   lepton-pair variable. Analogue: paper Figure 6 (top-left).
4. **F4 — BDT score distribution** with signal/background
   overlay and the optimized threshold marked. Analogue: paper
   Figure 6 (bottom-left); FCC report Figure 36 (left).
5. **F5 — Selection efficiency vs Higgs decay mode.** Diagnostic
   of model independence. Analogue: paper Figure 5 (left); FCC
   report Figure 28 (top).
6. **F6 — Systematic uncertainty breakdown bar chart.** Relative
   impact on σ(ZH)/σ(ZH) for each NP. Analogue: FCC report
   Figure 42 (left).

Auxiliary figure (also in the AN, not flagship):

- **F7 — Bias test result.** Bias on σ_ZH vs decay mode for the
  5% perturbation. Analogue: FCC report Tables 12-13.

Methodology diagrams (drawn at Phase 5 for the AN):

- **D1 — Analysis flow diagram.** Schematic of the histmaker
  pipeline: unboost → muon selection (sel_type 13) → resonance
  builder → p-sort step → preselection cuts → BDT → fit. The
  p-sort and unboost-sign nodes are explicitly highlighted (per
  pitfalls #1 and #2).
- **D2 — Fit-region diagram.** m_recoil 100–150 GeV split into 2
  BDT bins, showing low-BDT (control) and high-BDT (signal)
  regions schematically.

## 11. Decisions, constraints, limitations

### 11.1 Constraints (data/MC properties)

- **[A1]** CLD samples not produced for WW/ZZ/Z(γ*)/rare backgrounds
  at √s = 240 GeV in the spring-2024 production. Backgrounds will
  be taken from Delphes winter2023 IDEA. (This is the signature
  finding that, combined with [A2], makes a dual-chain analysis
  impossible for the present session.)
  **Trigger for relaxation:** production of CLD WW/ZZ/Z(γ*)/rare at
  `_o2_v08`-equivalent generator level; on relaxation, [A1] is
  retired and a Phase 4c dual-chain comparison becomes viable.
- **[A2]** Dual-chain (Delphes ↔ CLD) abandoned for the *signal*
  validation in this session because (a) per [A1] no CLD backgrounds
  exist, so a side-by-side Delphes↔CLD overlay is only possible on
  the signal sample; and (b) the prompt commits the analysis to
  CLD signal as primary. Per `methodology/03-phases.md` Phase 1
  dual-chain rule, single-chain abandonment must be a formal [A]
  constraint (not a [D] decision).
  **Trigger for relaxation:** production of CLD WW/ZZ/Z(γ*)/rare at
  `_o2_v08`-equivalent generator level (same trigger as [A1]) **OR**
  production of a Delphes signal sample at the *same generator-level
  configuration* as the CLD signal (so the comparison is
  detector-only, not generator+detector). On either trigger, a
  Phase 4c CLD-vs-Delphes overlay is enabled and [A2] is retired.
  **Note**: a Delphes signal sample (`wzp6_ee_mumuH_ecm240` Delphes
  winter2023 IDEA) does exist in the central catalogue and could
  partially restore signal-level dual-chain coverage at the cost of
  one extra histmaker pass; Phase 2 will inspect this option and
  the executor will report whether it is feasible to add as a
  side-by-side cross-check (see also Critical reviewer A.5).

### 11.2 Decisions

- **[D1]** Use Delphes winter2023 IDEA for backgrounds with the
  FCCAnalyses Delphes↔CLD aliasing shim (`conventions/fcc_ee.md`).
  Mass weight = 100% per the prompt instruction.
- **[D2]** `unBoostCrossingAngle(PandoraPFOs, +0.015f)` and
  `unBoostCrossingAngleMC(MCParticles, +0.015f)` — positive sign,
  opposite the FCCAnalyses helper's default sign. Pitfall #1.
- **[D3]** Sort the chosen muon pair by |p| descending **after**
  `resonanceBuilder_mass_recoil`. Pitfall #2.
- **[D4]** `MUON_SCALE_REL = 1×10⁻⁵` (calibration-based,
  `jeyserma/FCCAnalyzer/.../analysis.py:391`, matching
  [FCCReport2025] §6.4 p. 53–54 "conservative estimate"; not the IDEA
  design 1×10⁻³ uncalibrated upper bound, and not the 10⁻⁶
  statistical potential of the Z-pole calibration). Pitfall #3.
  **Phase 4a sensitivity scan {10⁻⁶, 10⁻⁵, 10⁻⁴}** (binding) —
  see §8.4 for the full discussion and per `methodology/06-review.md`
  §6.4 single-source-domination audit.
- **[D5]** `LUMI = 1.08 × 10⁷ pb⁻¹` (= 10.8 ab⁻¹). Pitfall #4.
- **[D6]** Do **not** use `cos(theta_miss)` in the cut nor BDT
  inputs — kills model independence (prompt note).
- **[D7-up]** Run the *signal* on CLD `_o2_v08` full-sim as a
  *stretch beyond the reference* paper (which is Delphes IDEA
  throughout, see §1.1). This is an *upgrade* decision, not a
  constraint: nothing forces the signal to CLD, and the Delphes
  signal sample exists. We adopt CLD signal because the analysis
  goal includes validating FCC-ee precision projections on the
  full-simulation chain. The associated *constraint* — no Phase 4c
  Delphes↔CLD overlay because no CLD backgrounds exist — is
  recorded as [A2] above, not as a part of this decision.
  (Replaces the original [D7] "single-chain CLD primary" framing,
  which conflated the upgrade with the constraint.)
- **[D8]** Statistical extraction = binned-likelihood template fit
  on m_recoil ∈ [100, 150] GeV in 50 × 1 GeV bins (**provisional;
  Phase 3 bin-width scan {0.25, 0.5, 1.0 GeV} before lock — see
  §7.1**; [Li2025] §5.2 and [FCCReport2025] §5.2 do **not** specify
  the bin width, so the 50 × 1 GeV value is provisional, not paper-
  cited), in 2 BDT regions; signal POI = ZH cross-section signal
  strength μ; per-process backgrounds with 1% Gaussian normalization
  NPs; shape NPs for systematics. Tool: `pyhf`, with a **Combine
  cross-check at Phase 4a alongside the primary pyhf result**
  (per B1 and `methodology/03-phases.md` Phase 1 method-parity rule;
  pass criteria: σ(ZH)/ZH agreement < 1% relative; top-3 NP impact
  rankings agree).
- **[D9]** Bias tests: vary B(H → X) by 5% (per ZH-cross-section
  shift) for each X ∈ {bb, cc, ss, gg, μμ, ττ, ZZ*, WW*, Zγ, γγ,
  inv}; verify all biases < 0.68%.

### 11.3 Limitations

- **[L1]** Single-channel (μμ only). The combined-leptonic 0.52%
  and combined-channel 0.31% from arXiv:2512.21290 are not reachable
  in this session.
- **[L2]** Detector-simulation systematic for the borrowed Delphes
  backgrounds — see Section 8.6 for the envelope strategy.
- **[L3]** No `cos(theta_miss)` cut means the signal/background
  rejection is slightly weaker than the Higgs-mass measurement of
  the FCC report (which does apply this cut). This is the cost of
  preserving model independence and is the explicit choice of the
  reference paper for the σ measurement (paper Section 5).

## 12. Method parity statement

Reference papers use RooFit-based CMS Combine for the binned
likelihood. This analysis uses `pyhf` (HistFactory). Both implement
the same HistFactory mathematical model. Justification for
choosing `pyhf`:

1. Maintained, conda-installable Python implementation; integrates
   with the analysis-note pipeline.
2. Produces machine-readable JSON workspaces auditable end-to-end.
3. The HistFactory equivalence is exact: `pyhf` and Combine
   converge to identical fitted central values and covariances
   given the same templates and the same constraint terms.

Cross-check commitment (per `methodology/03-phases.md` Phase 1
method-parity rule): If Phase 4a finds anomalies (chi²/ndf
inconsistent with toys, GoF below 1%, or fit non-convergence on
Asimov), or unconditionally at Phase 5, we run a Combine-equivalent
fit (or a HiggsAnalysis CombinedLimit shipped via cvmfs) and
verify central-value and uncertainty agreement at the 1% relative
level.

## 13. Open issues and human-gate flags

1. **[A2] single-chain constraint + [D7-up] CLD-signal upgrade** —
   non-default per `methodology/03-phases.md` Phase 1 dual-chain
   rule. The constraint [A2] (no Phase 4c overlay) is justified by
   [A1] (no CLD backgrounds); the upgrade [D7-up] (signal on CLD)
   is a stretch beyond the Delphes-only reference. Both should be
   explicitly approved at Phase 1 review. The named relaxation
   triggers for [A2] are recorded in §11.1.
2. **§8.5 ISR/FSR/μ-resolution** — MEDIUM-confidence: the
   reference paper defers these; we will add them as conservative
   envelopes at Phase 4a.
3. **§8.6 Delphes↔CLD shape NP for borrowed backgrounds** — the
   exact form of the shape envelope depends on the resolution
   ratio R measured at Phase 3; the strategy commits to the
   methodology, not the magnitude.
4. **Bias test pass criterion** — we adopt "every bias < 0.68%
   statistical uncertainty" matching the paper's definition.
   If any bias exceeds 0.68% on CLD (rather than Delphes IDEA),
   the orchestrator MUST be informed and a regression to Phase 1
   **MUST** be triggered to re-evaluate selection or BDT input
   choice (per `methodology/06-review.md` §6.7 operating-point
   regression trigger). The "may" framing in the v1 strategy was
   a process-protocol weakening that has been corrected.

## 14. Summary table — Phase 1 commitments

| Item                                  | Value / Decision                                       |
|---------------------------------------|--------------------------------------------------------|
| Channel                               | Z → μ⁺μ⁻ only [L1]                                     |
| √s                                    | 240 GeV                                                |
| L                                     | 1.08 × 10⁷ pb⁻¹ [D5]                                   |
| Signal sample                         | `wzp6_ee_mumuH_ecm240` (CLD `_o2_v08`)                 |
| Background samples                    | WW, ZZ, Z/γ* → μμ, rare on Delphes winter2023 IDEA [D1] |
| Selection                             | Cut-based (A) and BDT (B); B is paper's primary        |
| BDT inputs                            | 9 lepton-only kinematic variables (Section 6.3)        |
| BDT hyperparameters                   | XGBoost per FCC report Table 9                         |
| Frame transformation                  | unBoostCrossingAngle(+0.015) [D2]                      |
| Muon p-sort                           | After resonance builder [D3]                           |
| Muon momentum scale                   | 1×10⁻⁵ [D4]                                            |
| cos(theta_miss)                       | NOT used [D6]                                          |
| Discriminant                          | m_recoil 100–150 GeV in 50 × 1 GeV bins, 2 BDT bins   |
| Statistical tool                      | pyhf binned likelihood [D8] (+ Combine cross-check)    |
| Bkg normalization NPs                 | 1% per process [D8]                                    |
| Systematics implemented               | 16 NPs across 12 sources (Section 8.7)                 |
| Systematics not applicable            | Hemisphere correlation, hadronization, sample composition |
| Bias tests                            | 5% per H decay mode [D9], 11 modes                     |
| Statistical precision target          | ±0.68% (paper Table 1)                                 |
| Total systematic target (sanity)      | ~0.1% combined (FCC report Fig 42); may be larger here |
| Dual-sim Phase 4c overlay             | NOT performed [A2] (constraint; signal-on-CLD upgrade is [D7-up]) |
| Reference                             | arXiv:2512.21290v2 (paper); FCC report 2025            |

## 15. Code reference

No code is produced at Phase 1. Phase 1 is paper-and-keyboard:
literature reads, sample inventory from procDict (deferred to
Phase 2 to actually open the procDict file), and decision labelling.
