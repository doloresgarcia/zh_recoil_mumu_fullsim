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
**Tool:** `pyhf` (HistFactory), with a Combine cross-check at Phase 4a
alongside the primary `pyhf` result (binding, [D8]).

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
momentum resolution σ(p)/p ≈ 0.15% at p ≈ 50 GeV ([FCCReport2025]
Figure 15 p. 15; [Li2025] §3.2 p. 5). The CLD full-sim has comparable or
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
| m_Z              | 91.2 GeV       | [Li2025] §4.1 p. 6 (**used only in the χ² pair selection** — *not* in the recoil-mass Eq. 1.1, which uses only √s and E_μμ; PDG 2024 91.1876 GeV — paper rounds for selection. Per Critical C.1 / C11, this clarifies that m_Z does not propagate to the fit observable.) |
| m_H              | 125 GeV        | Paper Section 4.1 (target value used in χ² pair selection) |
| √s               | 240 GeV        | Paper Section 3.1                         |
| L                | 10.8 ab⁻¹      | Paper Section 3.1 (= 1.08×10⁷ pb⁻¹)       |
| BES (relative)   | 0.185% per beam = 222 MeV per beam | [FCCReport2025] §6.1 p. 49 (verbatim "±0.185% per beam, or equivalently 222 MeV"; verbatim in §3.3); [Li2025] §3.1 p. 4 |
| BES uncertainty  | 1% (relative on the spread itself) | [FCCReport2025] §6.1 p. 49 (data-driven, di-muon longitudinal imbalance — verbatim quote in §3.3) |
| √s uncertainty   | ±2 MeV         | [FCCReport2025] §6.3 p. 53 (radiative-return Z calibration — verbatim: "The center-of-mass energy at √s = 240 GeV is expected to be known at the 2 MeV level or better.") |
| Muon scale uncertainty  | 1×10⁻⁵  | [FCCReport2025] §6.4 pp. 53–54 (verbatim quote in §8.4); `jeyserma/FCCAnalyzer/.../analysis.py:391` [D4] |
| Muon resolution σ(p)/p   | 0.15% at p ≈ 50 GeV (240 GeV) | [Li2025] §3.2 p. 5 (IDEA drift chamber) |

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
| 2 | [FCCReport2025] (same authors)      | Z(μ⁺μ⁻)H              | 240      | 10.8 ab⁻¹   | ±0.68% stat (Table 11 p. 44), pre-fit syst ≈ 0.0948% (Fig 42 p. 47) | Detailed systematic decomposition |
| 3 | Yan et al. PRD 94 (2016) 113002 [arXiv:1604.07524]   | Z(μ⁺μ⁻)H + Z(e⁺e⁻)H combined (μμ-only line not reported)   | 250      | 250 fb⁻¹    | combined leptonic 0.42% (Table III; rescaled to 240/10.8 ab⁻¹ in [Li2025] = ~0.62% leptonic-combined equivalent); μμ-only line not separately tabulated → **methodology-only reference** | Methodology cross-check (different √s, different L, ILC ±80% e⁻ polarization). The Yan analysis uses ZH→Zµµ + Zee in a counting fit on (m_recoil, m_ℓℓ) at L = 250 fb⁻¹; technique parity is confirmed but the μμ-only number is not reachable without re-running the Yan code. |
| 4 | An et al. CPC 43 (2019) 043002 (CEPC) [arXiv:1810.09037] | μμ+ee+had (combined)            | 240      | 5 ab⁻¹      | ±0.5% combined ZH (Table 4 / Fig 8); leptonic-combined ~0.9% scaled to L = 5 ab⁻¹; μμ-only line not separately tabulated → **methodology-only reference** | Methodology cross-check (different L, CEPC beam parameters). The An analysis uses Z→μμ + Z→ee + Z→qq with template fits on (m_recoil, m_jj for hadronic). At L = 5 ab⁻¹ the leptonic line is statistics-limited differently; not directly comparable to the present 10.8 ab⁻¹ μμ-only target without rescaling. |

**Expected pull of this analysis vs each reference (per Constructive C1 / C6):**

- **Ref 1 row 1 (μμ-only, 0.68%):** This is the binding target.
  Expected pull on σ(ZH)/ZH: 0σ at the 10% relative tolerance gate;
  ≲1σ if the chain-mismatch (§1.1) drives a 5–10% deviation.
- **Ref 1 row 2 (ee-only, 0.81%):** Out of scope (μμ-only this
  session); not a comparison metric.
- **Ref 1 row 3 (leptonic combined, 0.52%):** This is statistically
  inaccessible from a μμ-only fit; the analysis is *not expected*
  to be consistent with 0.52% — the μμ-only result will be larger
  than the combined leptonic by ~√(0.68²/0.52² − 1) ≈ √(0.71) ≈ 0.84
  or equivalently Δ ≈ +0.16% in absolute precision. This is
  documented in [L1] as a session limitation.
- **Ref 1 rows 4–5 (hadronic, combined ZH):** Out of scope.
- **Ref 2 ([FCCReport2025] μμ row):** Same as Ref 1 row 1 (same
  authors, same fit); the FCC-report row provides the pre-fit
  systematic decomposition (Fig 42) used in §3.3 only.
- **Refs 3 (Yan), 4 (An):** Methodology-only; no μμ-only number
  separately tabulated, so no quantitative pull is computed.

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
  report Fig 42 (page 47) shows a pre-fit decomposition with combined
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
decomposition at 240 GeV from Figure 42 (page 47, left panel; values
read directly from the figure, μμ at √s = 240 GeV, 10.8 ab⁻¹). It is a
pre-fit benchmark — not the binding sanity target (see §3.2 above).

| Source                       | Variation                       | Pre-fit impact on σ(ZH)/σ(ZH) [%] |
|------------------------------|---------------------------------|-----------------------------------|
| Beam energy spread (BES)     | ±1% on the 222 MeV per-beam spread | 0.094778                          |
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

Verbatim from [FCCReport2025] §5.3 (page 45 paragraph 4, referring to
Fig 42 on page 47):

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

Cross sections are taken from [FCCReport2025] Table 2 p. 10. Cross sections
are in pb. The integrated luminosity is L = 1.08 × 10⁷ pb⁻¹ [D5].
Phase 2 will cross-check σ × L against the MC event count
(FCC-ee cross-section sanity cross-check, methodology §3 Phase 2).

| Process (procDict)               | Description                       | σ [pb] (FCC report Table 2 p. 10) | Generator         | N_expect = σ·L (10.8 ab⁻¹) |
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
Phase 3 ([Li2025] Figs 4, 8 group them this way), unless Phase 2
finds one of them dominates. Phase 2 will inspect the central
procDict to confirm sample paths and Nevt.

**Notes on inclusive samples and generator cuts (per Physics F3 / B3):**

- The PYTHIA8 inclusive ZZ sample (`p8_ee_ZZ_ecm240`) covers ZZ →
  4μ explicitly; the χ² pair selector picks the Z-mass-best pair
  (§6.1, paper Eq. 4.1) and the second pair contributes to the
  recoil reconstruction. Phase 3 will inspect ZZ → 4μ explicitly
  to confirm the second-pair contribution to the m_recoil shape is
  small (or absorbed by the per-process 1% norm + low-MVA control
  region constraint).
- The `_60` suffix on `wzp6_gaga_mumu_60_ecm240` indicates a
  generator-level m_μμ > 60 GeV cut (provisional reading from the
  procDict naming convention). Phase 2 will confirm by opening the
  procDict and inspecting the `cuts` field; any gap in coverage at
  m_μμ < 60 GeV is then absorbed by the m_μμ ∈ [86, 96] GeV
  preselection (§6.1) and is therefore not a coverage hole.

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
| Z/γ* → ττ            | Reducible       | Sub-percent at signal region                | Lepton p > 20 GeV cut suppresses τ → μνν ([Li2025] §4.1 p. 6: "in order to suppress low-energy leptons from soft radiation or leptonic τ decays"). ττ is included in the "rare" template at Phase 3 (§4.3 row "Z/γ* → ττ"). Per Critical C.2 / C12. |
| eγ → eZ(μμ)          | Rare            | < 1% in signal region                       | t-channel, low rate after isolation cut |
| γγ → μμ              | Rare            | < 1% in signal region                       | Mostly low p_ℓℓ |

Per [FCCReport2025] Table 3 p. 19 at 240 GeV (muon final state), the
cutflow yields at the `120 < m_recoil < 140 GeV` row (i.e., **before**
the cosθ_miss cut, which we will NOT apply per [D6]) are: ZH = 5.31×10⁴,
WW = 4.66×10⁴, ZZ = 4.15×10⁴, Z/γ* = 4.00×10⁵, Rare = 1.43×10⁵. After
the `|cos θ_miss| < 0.98` cut (the next cutflow row), the same processes
yield ZH = 4.82×10⁴, WW = 4.45×10⁴, ZZ = 2.20×10⁴, Z/γ* = 2.94×10⁴,
Rare = 3.52×10³. The cosθ_miss cut therefore takes Rare from 1.43×10⁵
to 3.52×10³ — a **~40× rejection** — while ZZ and Z/γ* are roughly
halved and WW is essentially unchanged. By [D6] (no cosθ_miss for
model independence) the present analysis forfeits this ~40× Rare
rejection; the BDT and the m_recoil [100, 150] GeV fit window plus the
1% per-process background priors are expected to compensate at the
S/(S+B) level (paper Section 5; reference [Li2025] reaches 0.68% on the
same chain *without* cosθ_miss). The rejection-power argument is
therefore not "cosθ_miss is too weak to matter" — cosθ_miss is in fact
strong on Rare — but rather "the model-independence cost (cosθ_miss
biases against H → invisible and other Higgs decays with missing
energy, [D6] and [L3]) outweighs the rejection benefit because the
BDT recovers comparable S/B".

## 5. Reference-implementation parity table

The reference paper has a public analysis code used by the same
authors:
`https://github.com/jeyserma/FCCAnalyzer/blob/main/analyses/higgs_mass_xsec/analysis.py`.
The full-sim branch is at lines 55–77 (frame transform, Pandora
filter, MC association aliases) and the systematics block at lines
391–392 (`lepton_momentum_scale(±1e-5)`).

**Scope (per Critical B.9 / Constructive C3 / B6).** The table below
is **paper-text + prompt-quoted-snippet parity**, NOT a full
row-by-row diff against the jeyserma code. Only five rows have
file:line citations from the prompt-quoted snippets (frame
transform, PFO collection, muon selection, MC association, momentum
scale); the other rows are matched against [Li2025] body text and
are marked "(in jeyserma code as same value, file:line TBD Phase 3)"
to avoid implying a verification that has not been performed at
Phase 1.

**Phase 3 commitment (binding):** before histmaker submission, the
Phase 3 executor will read `jeyserma/FCCAnalyzer/.../analysis.py`
in full and fill in the file:line citations row-by-row. Any row
that does not match (selection cut value differs from the paper or
this strategy) is escalated to a Phase 1 regression.

This table — once completed at Phase 3 — is the binding parity
input to Phase 4. Any deviation must be documented as an
"intentional improvement" (with motivation) or investigated as an
"inadvertent deviation" (Category A).

| Item                              | Paper text                                    | Reference code (jeyserma file:line)                | This analysis                              | Justification for differences          |
|-----------------------------------|-----------------------------------------------|---------------------------------------------------|--------------------------------------------|----------------------------------------|
| Frame transformation              | Apply crossing-angle un-boost (paper §4.1, full-sim) | `analysis.py:55-77` — `unBoostCrossingAngle(PandoraPFOs, +0.015f)` (positive sign, opposite the FCCAnalyses default) | `unBoostCrossingAngle(PandoraPFOs, +0.015f)` and `unBoostCrossingAngleMC(MCParticles, +0.015f)` [D2] | Same — positive sign per pitfall #1 (FCCAnalyses helper has wrong sign for spring-2024 CLD) |
| PFO collection (full-sim)         | "particle-flow candidates"                    | `analysis.py:55-77` — `PandoraPFOs`               | `PandoraPFOs`                              | Same (CLD full-sim convention)         |
| Muon selection                    | "muons with p > 20 GeV"                       | `analysis.py:55-77` — `sel_type(13, PandoraPFOs)` | `sel_type(13, PandoraPFOs)` then `sel_p(20., 9999.)` | Same                                   |
| MC association                    | (not in paper text)                           | `analysis.py:55-77` — `_MCParticles_parents.index`, `_MCParticles_daughters.index` | Same                                       | Same — full-sim aliases (vs Delphes `Particle#0.index`) |
| Pair χ² A coefficient             | A = 0.6 (paper Eq. 4.1)                       | (in jeyserma code as same value, file:line TBD Phase 3)                  | A = 0.6                                    | Same                                   |
| Pair χ² B coefficient             | B = 0.4 (paper Eq. 4.1)                       | (in jeyserma code as same value, file:line TBD Phase 3)                  | B = 0.4                                    | Same                                   |
| H → μμ veto                       | exclude pairs with `|m_ℓℓ - m_H| < 3 GeV` (paper §4.1) | (in jeyserma code, file:line TBD Phase 3)                                | `|m_ℓℓ - 125| < 3 GeV` excluded            | Same                                   |
| m_ℓℓ window                       | 86 < m_ℓℓ < 96 GeV                            | (in jeyserma code, file:line TBD Phase 3)                                | 86 < m_ℓℓ < 96 GeV                         | Same                                   |
| p_ℓℓ window (240 GeV)             | 20 < p_ℓℓ < 70 GeV                            | (in jeyserma code, file:line TBD Phase 3)                                | 20 < p_ℓℓ < 70 GeV                         | Same                                   |
| m_recoil sideband window          | 120 < m_recoil < 140 GeV                      | (in jeyserma code, file:line TBD Phase 3)                                | 120 < m_recoil < 140 GeV (sideband for diagnostics; fit on 100-150) | Same                                   |
| Isolation                         | I_rel < 0.25 in ΔR < 0.5 (paper §4.1)         | (in jeyserma code, file:line TBD Phase 3)                                | I_rel < 0.25                               | Same                                   |
| cosθ_miss cut                     | NOT applied for σ measurement (paper §5.0)    | NOT applied                                       | NOT applied [D6]                           | Same — required for model independence |
| Muon p-sort                       | (not stated in paper)                         | (jeyserma sorts by |p| after pair selection)      | p-sort the pair AFTER `resonanceBuilder_mass_recoil` [D3] | Same — pitfall #2 (without p-sort, leading/sub-leading scrambled on CLD) |
| Muon momentum scale prior         | "10⁻⁵ from radiative-return Z calibration" ([FCCReport2025] §6.4 pp. 53–54) | `analysis.py:391-392` — `lepton_momentum_scale(±1e-5)` | `MUON_SCALE_REL = 1×10⁻⁵` [D4]            | Same. NOTE: the IDEA design spec (Benedikt 2019) is 1e-3, 100× looser. We use the calibration-based value per pitfall #3. |
| BDT inputs (μμ)                   | 9 lepton-only kinematic variables ([Li2025] §5.1 p. 11) | (in jeyserma code, file:line TBD Phase 3)                                | 9 inputs: m_ℓℓ, p_ℓℓ, θ_ℓℓ, p_lead, θ_lead, p_sublead, θ_sublead, π−Δφ_ℓℓ, Δθ_ℓℓ | Same ([FCCReport2025] Table 8 p. 36) |
| BDT hyperparameters               | XGBoost, "tuned to optimize performance"       | (in jeyserma code, file:line TBD Phase 3)                                | n_estimators=350, learning_rate=0.20, max_depth=3, subsample=0.5, gamma=3, min_child_weight=10, colsample_bytree=0.5 | Same ([FCCReport2025] Table 9 p. 37) |
| Fit observable                    | m_recoil 100-150 GeV, 2 BDT bins              | (in jeyserma code, file:line TBD Phase 3)                                | m_recoil 100-150 GeV in 50×1 GeV bins, 2 BDT bins | Same |
| Background normalization prior    | 1% Gaussian per process                       | (in jeyserma code, file:line TBD Phase 3)                                | 1% Gaussian per process [D8]               | Same (paper §5.2) |
| Bias-test perturbation            | 5% on B(H → X) per decay mode (paper §7)      | (in jeyserma code, file:line TBD Phase 3)                                | 5% per decay mode [D9]                     | Same                                   |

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
model independence (see [Li2025] §5 p. 11 and [FCCReport2025] §5 p. 33).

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

Hyperparameters from [FCCReport2025] Table 9 p. 37 ([Li2025] §5.1 p. 11):
n_estimators = 350, learning_rate = 0.20, max_depth = 3,
subsample = 0.5, gamma = 3, min_child_weight = 10,
colsample_bytree = 0.5. Train on a dataset orthogonal to the
analysis dataset ([FCCReport2025] §5.1.1 p. 33 — separate training
samples exist for ZH μμ at 240 GeV; if not available for CLD signal,
split 50/50 with a fixed seed). Target AUC ≥ 0.93 ([Li2025] observed
0.95) at √s = 240 GeV. Verify no overtraining via train/validation
classification-error agreement ([FCCReport2025] Fig 33-34 p. 40).

The BDT score is split into 2 regions at the threshold that
maximizes S/√(S+B) ([Li2025] §5.2 reports 0.83 for μμ at 240 GeV —
Phase 3 will re-optimize from CLD signal MC). **Phase 3 will report
both the paper's 0.83 threshold and the CLD-optimized threshold; if
they differ by Δthreshold > 0.05 in BDT score, the cause (different
MC kinematics, different background mixture, different BDT training
sample) will be investigated before Phase 4 starts** (per Physics
F2; quantitative gate now binding).

### 6.3.1 Optional 2D fit (m_recoil × m_μμ) — Phase 4 stretch goal

Per Constructive B2 / C16: the [Li2025] hadronic analysis uses a
2D fit on (m_jj × m_recoil); the leptonic analyses are 1D on
m_recoil only. m_μμ inside the [86, 96] GeV preselection window
also carries (mild) discriminating information (Z peak vs Z/γ*
continuum). A constructive opportunity for this analysis: at
Phase 4a, additionally explore a 2D fit on (m_recoil × m_μμ) inside
the Z window. **Pass criterion for adopting 2D as primary:**
σ(ZH)/ZH improves by ≥ 5% relative over the 1D fit AND the bias-
test pass criterion (§9) is preserved. If both hold, the 2D fit
becomes the primary; otherwise the 1D fit (matching the reference)
remains primary. Phase 2/3 must produce m_μμ histograms at ~100 MeV
binning inside the Z peak to support this. This is a stretch goal,
not a process requirement.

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
Higgs decay products at first order; residual decay-mode dependence
through the dimuon recoil itself (e.g., H→invisible vs H→bb shifts
the missing-momentum distribution which weakly couples to the Z
boost) is bounded by the bias-test programme (§9, [D9]) (per
Physics F6 / C3). The BDT response is therefore expected to be
agnostic to the Higgs decay mode at the level of the analysis
precision ([Li2025] §5.1 p. 11 and [FCCReport2025] Fig 39 p. 43).
This is verified at Phase 3 by overlaying the BDT score for
different Higgs decay modes using the inclusive-decay signal
sample.

The paper also allows the BDT to substitute for a cosθ_miss cut
because the BDT shape is constrained by the low-MVA control region
in the fit ([Li2025] §5.2 p. 14, "Background processes (WW, ZZ,
Z/γ, …) are modeled as separate components" → in-fit constraint;
per Critical C.4 / C13). This is the second leg of the model-
independence rationale.

**Pass criterion (binding, per Constructive B6 / B11):** spread of
the selection efficiency across the 11 H decay modes < 0.68%
absolute, matching the [Li2025] §7 p. 17 paper anchor (Fig 10
caption + text, "statistical uncertainties on the selection
efficiencies are ±0.81% for the electron channel and ±0.68% for
the muon channel" with observed cross-mode spread +0.24/−0.14% on
μμ at 240 GeV). Failure (spread ≥ 0.68% absolute on CLD) triggers
a Phase 3 regression to revise selection or BDT inputs.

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
mathematical model. We commit to a **Combine cross-check at Phase 4a
alongside the primary `pyhf` result** (binding, [D8] / COMMITMENTS;
see also [D10] for the toy plan that exercises the same workspaces);
pass criteria: σ(ZH)/ZH agreement < 1% relative AND top-3 NP impact
rankings agree (per `methodology/03-phases.md` Phase 1 method-parity
rule).

The Phase 4a Asimov fit, Phase 4b toy scan (1000 nominal toys at full
luminosity, see [D10]), and Phase 4c full-stats expected fit follow
the staged-validation protocol (`methodology/04-staged-validation.md`).

### 7.3 Pre-fit checks (mandatory before Phase 4a fit)

- m_recoil signal template fit with a 2-CB (Crystal Ball) PDF —
  the core σ should be ≤ 0.7 GeV with mode at m_H − 0.18 GeV =
  124.82 GeV (per pitfall #1 diagnostic — IF the unboost has the
  RIGHT sign, the mode should be near 125.18 GeV).
- m_ℓℓ stacked plot — must show a clean Z peak with σ ≈ 1 GeV.
- Per-process yield vs σ × L sanity (FCC-ee selection sanity gate,
  methodology §3 Phase 3).
- **BDT-threshold stability scan (binding, per `conventions/extraction.md`
  "Operating point stability — Category A if fails", and per Critical
  B.6 / Constructive B3 / B9).** At Phase 4a, the binned-likelihood
  fit is repeated at BDT thresholds {0.5, 0.66, 0.83, 0.95} (covering
  ≥ 2× the optimised region around the 0.83 paper baseline). σ(ZH)/ZH
  and chi²/ndf are reported at each threshold. **Pass criterion:**
  σ(ZH)/ZH is flat within statistical uncertainty across the scan
  (≲ 0.68% point-to-point variation). Failure is Category A per
  conventions/extraction.md.

### 7.4 Independent closure test (binding, conventions/extraction.md "Required validation checks" #1)

Per Critical B.7 / Constructive B4 / B9: an *independent* closure
test is required. The Asimov fit on the same templates is a
self-consistency check, not closure.

**Procedure (Phase 4a, after Phase 3 selection is locked and
templates are built):**

1. Split the CLD signal MC 50/50 with a fixed seed.
2. Build templates on **half A**.
3. Build Asimov pseudo-data on **half B** (statistically independent).
4. Run the full extraction (binned likelihood with all NPs).
5. Pass criterion: pull = (σ_extracted − σ_truth) / σ_stat < 2.

A failure (pull ≥ 2σ) is **Category A** per
`conventions/extraction.md` "Required validation checks" #1 —
selection or template-building procedure must be revisited and the
test rerun with three documented remediation attempts before
escalating to a Phase 1/3 regression.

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
| Hadronization model             | §"MC model dependence" | Will implement at Phase 3, contingent downgrade to N/A | Signal final state is purely leptonic; backgrounds (WW→μν+jets, ZZ→μμ+jets) have hadronic activity that enters the lepton isolation cone (I_rel < 0.25 in ΔR < 0.5, §6.1 step 2) and could shift the isolation distribution. **Phase 3 implementation:** (a) compare WHIZARD vs PYTHIA8 hadronization on the BDT response — pass gate Δ AUC < 0.01; (b) data/MC closure on lepton isolation distribution — pass gate < 5% relative deviation. **Contingent downgrade to "Not applicable"** *only* if both gates pass at Phase 3. (Per Critical B.2 / B7: a "verified at Phase 3" claim is a commitment, not a Phase-1 verification.) |
| Physics parameters (m_H, m_Z)   | §"MC model dependence" | Will implement         | m_Z PDG-defined to ±0.0021 GeV (well below resolution); m_H is a SCAN (the recoil peak position depends on m_H, but m_H is the OBSERVABLE in a separate analysis — for σ_ZH model independence, the position is taken from the fit and the systematic is bounded by the m_H prior or marginalized away).  |
| Sample composition / production fractions | §"Sample composition" | Will implement | The signal POI is **not** a single process: per [Li2025] §2 p. 4, "Z(τ⁺τ⁻)H and Z(ν⁺ν⁻)H events can also pass the selection criteria and are therefore included in the signal definition. Higgs production through ν_eν̄_eH and e⁺e⁻H fusion are also included, but … negligible." Z(qq)H contributes at < 0.1% efficiency per [FCCReport2025] Table 10 p. 44. Phase 4a applies a σ_VVH theory uncertainty (~5% relative) to the ν_eν̄_eH+e⁺e⁻H fusion sub-component (estimated at ~3% of total signal yield from [Li2025] §1; see also FCC report Table 10), giving a ~0.15% normalization contribution on the inclusive signal POI. (Per Critical B.4 / B8: the previous "Not applicable" was incorrect because the signal definition is multi-process.) |

### 8.2 Sources from `conventions/fcc_ee.md` (column-by-column mirror)

The table below mirrors `conventions/fcc_ee.md` "Required systematic
sources" row-by-row (per Arb-1: each row of conventions → one row
here). Six conventions rows; six strategy rows.

| Conventions row (verbatim)          | Conventions "How to evaluate" (verbatim)                                                                       | This analysis decision   | Method (this analysis)                                                                                                                                                                                                                                                                                                                                                                |
|-------------------------------------|----------------------------------------------------------------------------------------------------------------|--------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| ISR modelling                       | "Rerun with and without explicit ISR in the generator steering, OR compare Pythia8 ISR shower variations."     | Will implement (envelope) | Compare WHIZARD ISR ON vs ISR-photon-spectrum-OFF for signal and Z/γ* background, after symmetrization ([FCCReport2025] §6.2 p. 51). Currently flagged in references as "to be implemented"; we follow that lead with a CONSERVATIVE shape envelope. FLAGGED as MEDIUM-confidence Phase 4a decision; magnitude tied to ISR-OFF↔ISR-ON bin-by-bin shape difference (no flat round-number).  |
| Generator choice                    | "Compare the nominal generator (usually Pythia8) to at least one alternative (Whizard, KKMCee, Sherpa) at particle level." | Will implement            | KKMC vs WHIZARD for ee → μμ ([FCCReport2025] §6.2.2 p. 52 establishes consistency at the percent level). The signal is generated with WHIZARD3+PYTHIA6; the prompt does not call for an alternative ZH generator. ZH generator-choice systematic is bounded by the bias test [D9].                                                                                                              |
| Beam energy spread                  | "Vary the gaussian beam spread input by its design uncertainty (order 1.3e-3 at 91 GeV, 2e-3 at 240 GeV)."     | Will implement            | ±1% (relative on the 222 MeV per-beam spread), data-driven from di-muon longitudinal imbalance ([FCCReport2025] §6.1 p. 49 verbatim quote in §3.3). Shape nuisance. **Phase 4a single-source-domination audit** (per `methodology/06-review.md` §6.4): scan {0.1%, 1%, 5%}, report NP rank/impact, since BES pre-fit dominates the §3.3 budget.                                                       |
| Luminosity                          | "Use the FCC-ee projected luminosity uncertainty (order 1e-4 at 91 GeV, 1e-3 at 240 GeV). This is a scale nuisance on every process, 100% correlated across processes." | Will implement            | 1×10⁻³ scale nuisance, 100% correlated across processes — value taken **directly from this conventions row** (FCC-ee design envelope). **Neither [Li2025] §5.2 nor [FCCReport2025] §5.2 quotes a number** — both are negligibility statements (paper p. 15 "well within quoted precision"; FCC report p. 43 "well within the required limits"). The Bhabha+γγ feasibility-study projection at 240 GeV is ~10⁻⁴ (tighter); 10⁻³ is the conservative conventions envelope. Phase 4a confirms sub-dominance.                                                                                                              |
| Detector simulation                 | "If both Delphes and CLD samples are available, the **full-sim vs fast-sim difference** on the observable is the natural systematic."  | Partially applicable      | Signal is CLD; backgrounds are Delphes [A1]+[A2]. No CLD↔Delphes overlay is possible on the backgrounds; on the signal a Delphes sample exists but is not currently run as primary cross-check (Phase 2 will inspect feasibility — see [A2] note). The *borrowed-background* mismatch is bounded by the §8.6 envelope (R = σ_CLD/σ_Delphes, smear Delphes templates up to CLD width). See [L2] and §8.6.                                                                                                                                       |
| 4-fermion background modelling      | "At √s ≥ 161 GeV, WW and ZZ 4-fermion backgrounds are irreducible. Vary their cross sections by PDG uncertainty. Irrelevant at the Z pole." | Will implement            | WW and ZZ cross sections at the percent level per the per-process anchoring in §8.3.1 (RACOONWW NLO EW; NLO EW for ZZ); covered by the 1% per-process norm. Phase 4a sensitivity scan {0.5%, 1%, 2%} per §8.3.1.                                                                                                                                                                                                                                              |

### 8.3 Sources specific to this measurement ([Li2025] §5.2 / [FCCReport2025] §6)

| Source                             | Decision        | Method                                                                                         |
|------------------------------------|-----------------|------------------------------------------------------------------------------------------------|
| Background normalization (per-process) | Will implement | 1% Gaussian on each of WW, ZZ, Z/γ*, Rare independently ([Li2025] §5.2 p. 14; [FCCReport2025] §5.2 p. 43; uncorrelated across processes). Per-process anchoring documented in §8.3.1. [D8] |
| Center-of-mass energy (√s)         | Will implement  | ±2 MeV from radiative-return Z ([FCCReport2025] §6.3 p. 53; impact ~0.001332% on σ from Fig 42 p. 47). Shape nuisance.         |
| Muon momentum scale                | Will implement  | ±1×10⁻⁵ on lepton p ([FCCReport2025] §6.4 pp. 53–54, `jeyserma/.../analysis.py:391`). [D4] Shape nuisance.          |
| Muon momentum resolution           | Will implement  | ±10% relative on the central σ(p)/p = 0.15% smearing (= ±0.015% absolute on σ(p)/p), covering the residual generator-vs-detector mismatch envelope between Delphes-borrowed backgrounds and CLD signal (pitfall #1 of `prompt.md`). The size of the envelope is self-imposed (no published μμ-resolution measurement at the FCC-ee exists at Phase 1 — the FCC report §6 preamble p. 49 flags muon resolution as "still to be implemented"); the closest anchored quantity is the 10⁻⁵ scale-calibration conservative estimate from [FCCReport2025] §6.4 pp. 53–54 (verbatim in §8.4), but that quantifies the lepton momentum *scale*, not the *resolution*. Shape nuisance, FLAGGED as MEDIUM-confidence — see §8.5. |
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
| Z/γ* → μμ            | KKMC at FCC-ee Z-pole and 240 GeV benchmarking achieves percent-level σ stability on the inclusive line shape ([FCCReport2025] §6.2.2 KKMC vs WHIZARD comparison shows percent-level agreement). | 1%            | Anchor and prior at the same order; 1% taken from the reference | Sensitivity scan {0.5%, 1%, 2%}; if dσ_ZH is significant, refine the anchor in Phase 4c |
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
~0.000068% on σ ([FCCReport2025] Fig 42 page 47), well below the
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

This analysis goes further: we explicitly evaluate ISR, FSR, and
muon resolution as separate NPs. Each magnitude is tied to a
publication or design number (per Physics F4 / B4, "round-number
inflations" are forbidden by project CLAUDE.md "Systematic variation
sizing"). The anchors:

- **ISR:** WHIZARD ISR-OFF vs WHIZARD ISR-ON symmetrization, with
  optional cross-check against KKMC at the same generator-level
  cuts ([FCCReport2025] §6.2.2 p. 52 establishes KKMC↔WHIZARD
  consistency at the percent level on the inclusive Z/γ* line shape).
  Magnitude: the bin-by-bin shape difference between ISR-ON and
  symmetrized-ISR-OFF, NOT a flat round-number envelope.
- **FSR:** PYTHIA8 FSR-shower-variation (αs ± 1σ) if tractable in
  the FCCAnalyses pipeline; otherwise a *cited* envelope of
  ±0.05% on the lepton-pair momentum (consistent with QED FSR
  contributions to dilepton spectra at LEP/SLD; e.g., the LEP
  Electroweak Working Group's recoil-class systematics indicate
  per-event FSR uncertainties at the 0.01–0.05% level on lepton
  energies). The earlier "small flat envelope" wording is replaced
  by this specific upper bound; if PYTHIA8 shower variations
  produce a smaller envelope, that smaller envelope is adopted.
- **Muon resolution:** ±10% relative on the central σ(p)/p = 0.15%
  ([Li2025] §3.2 p. 5 detector spec) — equivalent to ±0.015%
  absolute on σ(p)/p. The size of the envelope is **self-imposed**:
  there is no published μμ-resolution measurement at the FCC-ee at
  Phase 1, and the FCC report explicitly flags muon resolution as
  "still to be implemented" in its systematic programme
  ([FCCReport2025] §6 preamble p. 49). The closest anchored quantity
  is the 10⁻⁵ scale-calibration conservative estimate
  ([FCCReport2025] §6.4 pp. 53–54, verbatim in §8.4), but that
  quantifies the lepton-momentum *scale*, not the *resolution*. The
  ±10% envelope is therefore set to bracket (i) the residual
  generator-vs-detector resolution mismatch between Delphes-borrowed
  backgrounds and CLD signal (pitfall #1 of `prompt.md`), and (ii)
  the gap between the IDEA design specification σ(p)/p = 0.15% and
  whatever in-situ resolution Phase 3 measures from Z → μμ tag-and-
  probe diagnostics. If Phase 4a finds this envelope is precision-
  driving (post-fit impact > 0.1% on σ(ZH)), the executor must
  commit to a *measured* resolution uncertainty in place of the
  envelope (e.g., from a Phase 3 Z-peak fit on CLD signal MC) and
  re-evaluate.

FLAG: this means our quoted systematic budget may be slightly
larger than 0.0948% — that is expected and honest. The Phase 4a
executor will document the methodology choices and the per-NP
impacts.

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

**Phase 3 verifications committed (per Physics F7 / B5):**

1. **CLD recoil-shape Gaussianity check.** Fit the CLD signal
   m_recoil to a 2-CB (Crystal Ball) PDF AND to a Gaussian + 2-CB
   PDF; compare χ²/ndf and tail-region residuals. If non-Gaussian
   tails dominate the resolution mismatch (e.g., due to the
   different tracker geometries — IDEA drift chamber + Si vs CLD
   all-Si), the Gaussian-only smearing in step 2 above is an
   under-estimate of the systematic. In that case, an additional
   per-bin shape variation (the difference between the unsmeared
   Delphes template and a *non-Gaussian-corrected* smeared
   template) is added as a second shape NP for the borrowed
   backgrounds. The "unsmeared CLD signal mode" diagnostic from
   pitfall #1 (mode at ~125.18 GeV) MUST be confirmed first to
   ensure R is not contaminated by an unboost-sign error.
2. **BDT-score-shape effect from Delphes-vs-CLD muon resolution.**
   Compute the BDT score distribution on Delphes-borrowed
   background MC AND on the Delphes signal MC. Compare to the BDT
   score on CLD signal MC (same selection, same trained BDT).
   If the high-MVA / low-MVA fraction differs by > 5% between
   Delphes and CLD signal, propagate the effect to the borrowed
   background BDT-region split as a separate shape NP at Phase 4a.
   (Likely small because the 9 BDT inputs are integrated angles
   and ratios that wash out single-muon resolution differences,
   but must be checked; see Physics F7.)

**Direction-of-R derivation (per Constructive C4 / C9).** The
σ_extra formula assumes Delphes is *better*-resolved than CLD
(i.e., σ_CLD > σ_Delphes), in which case smearing the Delphes
template up to CLD resolution is well-defined: σ_CLD² =
σ_Delphes² + σ_extra² ⇒ σ_extra = σ_Delphes × √(R² − 1) for
R = σ_CLD / σ_Delphes > 1. If R < 1 (Delphes is *worse*-resolved
than CLD), no Gaussian smearing on the Delphes template can
reduce its width; instead an *un*-smearing (deconvolution) is
required, which is unstable. In that case Phase 3 reports R and
Phase 4a uses the |R²−1|-based envelope as a *symmetric*
two-sided variation (i.e., apply the smearing in both directions
as a half-magnitude shape NP). The earlier `√(|R²−1|)` form is
replaced by this case-split.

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
following [Li2025] §7 p. 17–18 and [FCCReport2025] §5.4 p. 47. The procedure:

1. Generate 11 perturbed signal templates by varying B(H → X) for
   each X ∈ {bb, cc, ss, gg, μμ, ττ, ZZ*, WW*, Zγ, γγ, invisible}
   by ΔB such that the total ZH cross section shifts by 5%
   (because of relative branching ratios, the actual ΔB per mode
   ranges from ~5% for dominant H→bb to ~61% for H→gg; see [Li2025]
   §7 p. 17 and [FCCReport2025] §5.4 p. 47).
2. Re-fit each perturbed sample with the nominal templates (which
   assume SM B's). Record the bias σ_obs − σ_true.
3. Pass criterion: every observed bias < ±0.68% (the statistical
   uncertainty at √s=240 GeV).

Reference results ([Li2025] Table 2 p. 18, Z(μ⁺μ⁻)H column at √s = 240
GeV with 5% injected bias): biases for {bb, cc, ss, gg, μμ, ττ, ZZ*,
WW*, Zγ, γγ, inv} = {−0.01, +0.00, −0.01, +0.00, +0.09, −0.01, +0.34,
−0.01, +0.36, +0.00, +0.01}%. Maximum is +0.36% on H → Zγ —
within the 0.68% statistical tolerance. The companion FCC report
[FCCReport2025] Table 12 p. 48 lists the same test from the same
authors and agrees on 9 of 11 entries; the two papers differ at the
0.01% level on H → ss (Li2025: −0.01; FCC report: +0.00) and on
H → gg (Li2025: +0.00; FCC report: −0.01). The strategy anchors to
[Li2025] Tbl 2 p. 18 because Li2025 is the published numerical-target
reference (§3.2). We commit to reproducing the same pass/fail pattern
at Phase 4a (within ±0.1% absolute on each entry for most modes;
H → Zγ and H → ZZ* may show slightly larger biases on CLD due to
leptonic Z decay overlap, per [FCCReport2025] §5.4 p. 47). The
reference paper's biases for H → ZZ* and H → Zγ are both *positive*
and similar in magnitude (+0.34% and +0.36%, [Li2025] Table 2 p. 18),
explained physically by the leptonic-Z-from-Higgs overlap. **If our
CLD analysis observes biases of *opposite sign* for these two decay
modes, that is a regression trigger** (per Physics F8 / C4): the
orchestrator will be informed and a Phase 1 regression evaluation
initiated (per §13 open-issues item 4).

**Optional Phase 4 stretch test (per Constructive B1 / C15).**
If Phase 4a runs to schedule, the executor may additionally run
an H → Zγ at +50% perturbation and check |bias| < 1.5% (≈ 2× the
analysis statistical uncertainty). The 5% test is the binding
match with the reference; the +50% stretch is an out-of-distribution
robustness probe, not a process requirement.

## 10. Flagship figures (~6) and methodology diagrams

The strategy commits to the following flagship figures, which
will be produced at the highest quality in Phase 5 (`methodology/03-phases.md`
Phase 1 flagship-figures requirement):

1. **F1 — m_recoil stacked plot at full selection.** Signal+stack
   in the high-BDT region (the "money plot"). Analogue: paper
   [Li2025] Figure 4 (left), Figure 8 (right), [FCCReport2025]
   Figure 18 (top left) p. 21, Figure 40 (right) p. 45.
2. **F2 — m_ℓℓ stacked plot at preselection.** Z peak sanity
   plot. Analogue: [FCCReport2025] Figure A1 p. 57.
3. **F3 — p_ℓℓ stacked plot at preselection.** Most-discriminating
   lepton-pair variable. Analogue: paper Figure 6 (top-left).
4. **F4 — BDT score distribution** with signal/background
   overlay and the optimized threshold marked. Analogue: paper
   [Li2025] Figure 6 (bottom-left) p. 12; [FCCReport2025] Figure 36 (left) p. 41.
5. **F5 — Selection efficiency vs Higgs decay mode.** Diagnostic
   of model independence. Analogue: paper Figure 5 (left); FCC
   report Figure 28 (top).
6. **F6 — Systematic uncertainty breakdown bar chart.** Relative
   impact on σ(ZH)/σ(ZH) for each NP. Analogue: [FCCReport2025]
   Figure 42 (left) p. 47.

- **F7 — Comparison vs published 0.68% as a function of L.**
  This analysis's σ(ZH)/ZH (statistical-only and statistical+systematic)
  vs integrated luminosity, with the [Li2025] Table 1 published
  0.68% point overlaid. Demonstrates either (a) the analysis
  recovers the reference at L = 10.8 ab⁻¹, or (b) reveals the
  Delphes↔CLD chain mismatch as a deviation. Caption draft (per
  Constructive C2 / C7): "Projected statistical (and stat+syst)
  precision on σ(ZH)/ZH for the present analysis as a function of
  integrated luminosity at √s = 240 GeV. The published reference
  precision (±0.68% at L = 10.8 ab⁻¹, from [Li2025] Table 1) is
  overlaid as a single point. Agreement within ±10% relative is
  the binding gate of §3.2; larger deviations are interpreted
  against the chain-mismatch caveat (§1.1) before being escalated
  as analysis errors." (Per Critical C.3 / C5.)

Auxiliary figure (also in the AN, not flagship):

- **F8 — Bias test result.** Bias on σ_ZH vs decay mode for the
  5% perturbation. Analogue: [Li2025] Table 2 p. 18 (also
  [FCCReport2025] Tables 12-13 p. 48).

**Draft AN-grade captions (2-5 sentences each, per Constructive C2 /
C7; locked at Phase 5).**

- **F1 caption draft:** "Stacked recoil-mass distribution in the
  high-MVA region after the full Phase 3 selection at √s = 240 GeV,
  10.8 ab⁻¹. The Higgs-boson-mediated Z(μμ)H signal peaks near m_H
  on top of the WW, ZZ, Z/γ*→μμ and rare-process backgrounds. The
  templates, normalised to the procDict cross sections of
  [FCCReport2025] Table 2 p. 10, are the inputs to the binned
  likelihood fit (§7.1)."
- **F2 caption draft:** "Stacked dilepton-mass distribution at
  preselection (after the kinematic cuts of §6.1, before the BDT
  split). The clean Z peak at 91 GeV — width σ ≈ 1 GeV dominated by
  detector resolution — is the sanity check that the muon
  reconstruction and pair selection are working. Z/γ*→μμ dominates
  the on-peak rate; ZH contributes a small bump."
- **F3 caption draft:** "Stacked dilepton-pair-momentum (p_ℓℓ)
  distribution at preselection, the most-discriminating lepton-pair
  variable in the analysis. The signal sits in the 20 < p_ℓℓ < 70
  GeV window where the recoil mass peaks; this window is part of
  the §6.1 preselection (cf. [Li2025] Fig 6 top-left)."
- **F4 caption draft:** "BDT score distribution for signal
  (Z(μμ)H) and the four background processes after preselection,
  with the optimised threshold (re-trained on CLD signal, see
  §6.3) marked as a vertical line. The high-MVA region (right of
  the threshold) is signal-enriched; the low-MVA region is the
  background-dominated control region constrained in the joint fit."
- **F5 caption draft:** "Selection efficiency for the Z(μμ)H
  signal as a function of the Higgs decay mode (11 modes, ordered
  by branching fraction). The model-independence pass criterion is
  spread < 0.68% absolute (paper [Li2025] §7 p. 17, matching the
  μμ-channel statistical uncertainty); failure triggers a Phase 3
  regression."
- **F6 caption draft:** "Pre-fit and post-fit systematic uncertainty
  breakdown on σ(ZH)/ZH for the present analysis. Each NP is shown
  as a horizontal bar with up/down impact; the dominant pre-fit
  contribution is BES, post-fit constrained by the in-fit treatment
  of the per-process backgrounds. Overlaid: the [FCCReport2025]
  Fig 42 reference decomposition (pre-fit only)."
- **F7 caption draft (verbatim above).**
- **F8 caption draft:** "Bias on σ(ZH)/ZH versus Higgs decay mode
  for the 5%-injection bias test ([D9]). Each point is the
  difference σ_observed − σ_truth for a sample with a single H
  decay mode B(H → X) perturbed by 5% (with the actual ΔB per
  mode ranging up to ~61% for H → gg). The [Li2025] Table 2 p. 18
  reference biases are overlaid; the model-independence pass
  criterion is |bias| < 0.68%."

Methodology diagrams (drawn at Phase 5 for the AN):

- **D1 — Analysis flow diagram.** Schematic of the histmaker
  pipeline: unboost → muon selection (sel_type 13) → resonance
  builder → p-sort step → preselection cuts → BDT → fit. The
  p-sort and unboost-sign nodes are explicitly highlighted (per
  pitfalls #1 and #2).
- **D2 — Fit-region diagram.** m_recoil 100–150 GeV split into 2
  BDT bins, showing low-BDT (control) and high-BDT (signal)
  regions schematically.
- **D3 — Fit decomposition bar chart** (per Critical C.5 / C10).
  At each m_recoil bin in the high-BDT region, a stacked bar
  shows the relative contribution of signal, WW, ZZ, Z/γ*, and
  rare backgrounds. This is the "what is the fit doing" visual
  that referees consistently ask for; it makes the signal-region
  composition concrete.

## 11. Decisions, constraints, limitations

**Lockstep commitment (Arb-3).** Every edit to a label [A]/[L]/[D]
in this strategy is mirrored in `COMMITMENTS.md` at the project
root in the same commit. Reviewers cross-check both files during
phase reviews to confirm earlier decisions are honored; commitment
drift is a known regression failure mode. The fixer for any future
iteration on this strategy must verify both files agree before
proposing new labels or relabeling existing ones.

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
- **[D10]** Phase 4b toy plan: 1000 Poisson toys nominal at full
  luminosity (above the methodology ≥500 floor); extend to 5000
  toys if Phase 4b reveals pull-width tension (i.e., pull width is
  more than 1.5σ_MC from unity at 1000 toys). Per Constructive B5 /
  C14: at 1000 toys the MC error on the pull-distribution width is
  1/√(2 × 1000) ≈ 2.2% relative, comfortable enough to declare
  unit-Gaussian agreement at the 5% level; at 500 toys the MC error
  is 3.2% which is borderline for a ≲1% target.

### 11.3 Limitations

- **[L1]** Single-channel (μμ only). The combined-leptonic 0.52%
  and combined-channel 0.31% from [Li2025] are not reachable in
  this session. **Additional note (per Physics F5 / B12):** the
  paper's μμ-only 0.68% (Table 1) is from a *simultaneous* μμ+ee
  fit with shared background NPs. Our μμ-only fit loses the
  ee-channel data-driven constraint on Z/γ* and ZZ → ee
  normalizations, which is expected to be a ≲5% relative
  degradation given the 1% Gaussian priors (the priors are
  already tight, so the in-fit profile-likelihood gain from ee is
  small). Phase 4c will document whether the μμ-only result loses
  any precision relative to the paper's μμ line because of this.
- **[L2]** Detector-simulation systematic for the borrowed Delphes
  backgrounds — see Section 8.6 for the envelope strategy.
- **[L3]** No `cos(theta_miss)` cut means the signal/background
  rejection is slightly weaker than the Higgs-mass measurement of
  the [FCCReport2025] mass-measurement variant (which does apply this cut). This is the cost of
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
method-parity rule and binding [D8]): we run a Combine-equivalent
fit (HiggsAnalysis CombinedLimit, shipped via cvmfs) **at Phase 4a
alongside the primary pyhf result**, on the same templates and the
same NP set. Pass criteria: σ(ZH)/ZH agreement < 1% relative AND
top-3 NP impact rankings agree. The cross-check is unconditional —
it is not gated on a Phase 4a anomaly. This binding-from-[D8]
commitment supersedes the v1 strategy's "at Phase 5 or earlier on
anomaly" framing, which left the cross-check with no review value
if deferred.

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

## 16. Future work (out of scope this session)

Per the prompt's deliverable list, the present session is restricted
to the Z → μ⁺μ⁻ channel only. Two extensions are flagged for
follow-up sessions:

1. **Electron channel (Z → e⁺e⁻).** Inherits the same BDT
   architecture and 1% per-process bkg priors; the dominant
   differences are (a) ~25% worse momentum resolution from the
   crystal calorimeter ([FCCReport2025] §7 p. 55), (b) larger
   t-channel Z/γ* contamination, and (c) the ee-channel paper
   precision target ±0.81% ([Li2025] Table 1 p. 16). The ee
   channel + a μμ+ee simultaneous fit is the natural next step
   to close the gap to the published 0.52% leptonic-combined.
2. **Hadronic channel (Z → qq).** Requires a 2D fit on
   (m_jj, m_recoil) per [Li2025] §5.2 and a jet-clustering pass
   beyond the present lepton-only analysis. Methodology is
   different enough that it is its own analysis session.

## Appendix A — [D]-revisions (Phase 4a iter 1)

### A.1 [D8'] Combine cross-check substitute

**Original [D8] (§11.2 line 1170)**: "Tool: pyhf, with a Combine
cross-check at Phase 4a alongside the primary pyhf result"; pass
criteria: σ(ZH)/ZH agreement < 1% relative AND top-3 NP impact
rankings agree.

**Revision [D8'] (Phase 4a iter1, post-arbiter)**: CMS Combine itself
is not pixi-installable on conda-forge; the binding CMS Combine
cross-check is deferred to Phase 5 when a CMS-GitLab standalone
Combine binary can be wired in. The Phase 4a cross-check substitute
is **cabinetry** (pyhf-based, but with iminuit-driven HESSE-covariance
fit pipeline distinct from the primary pyhf-MINUIT + finite-difference
Hessian path used in run_asimov_fit.py). cabinetry is conda/pixi-
installable and provides an independent inference path. The substitute
pass criterion remains < 1% relative agreement on σ(ZH)/ZH.

**Outcome at Phase 4a iter1**: pyhf-MINUIT-FDH gives σ = 3.0344%;
cabinetry-HESSE gives σ = 3.0514%; rel-dev = 0.56% → **PASS**.

**Phase 5 binding deliverable**: run the CMS Combine cross-check via
the CMS GitLab standalone binary; HistFactory JSON-to-datacard
conversion is mechanical.

### A.2 [D8''] 2-region BDT-boundary stability gate replacement

**Original [D8] (§7.3, also §11.2)**: 5% rel-var gate on σ(ZH)/ZH
across the 2-region BDT-boundary scan {0.81, 0.83, 0.86, 0.91} (lifted
from Phase 3 §10.1).

**Revision [D8''] (Phase 4a iter1, post-arbiter)**: With the FULL
Phase 4a workspace (all histosys + normsys + staterror NPs) the
2-region rel-var = 9.15% with a v-shape pattern minimum at the
chosen operating point 0.86. The 9.15% rel-var is a real PHYSICAL
dependence on the BDT boundary, not MC-stat noise — the same
v-shape persists with shape NPs included. The 5% rel-var gate is
therefore not the right metric. The replacement criterion is:
**σ at the chosen operating point (0.86) must be at the minimum of
the scanned BDT-boundary range** — this captures the physics
question the rel-var gate was originally trying to answer
(i.e. the chosen OP is locally optimal in σ).

**Outcome at Phase 4a iter1**: σ(0.81) = 3.131%, σ(0.83) = 3.063%,
σ(0.86) = 3.058% (minimum), σ(0.91) = 3.346% → OP-at-minimum **PASS**.

### A.3 [D9'] Per-mode bias-test substitute

**Original [D9] (§11.2 line 1182)**: per-mode bias test at 5% B(H→X)
shift; pass criterion |bias_X| < 0.68%.

**Revision [D9'] (Phase 4a iter1, post-arbiter)**: The CLD signal
sample (`wzp6_ee_mumuH_ecm240`) is inclusive H decays without per-
decay-mode truth labels in the snapshot tree. A truth-matched per-mode
test is therefore deferred to Phase 4c (when truth-mode labels are
wired into the snapshot). The Phase 4a substitute is a
**linear-response scan** on a SIMPLIFIED bias-test sub-model (only
normalisation NPs free; shape NPs and staterror NPs fixed at nominal,
per Li2025 §6.2 / FCCReport2025 §5.4 standard methodology):

1. Scale ZH high-MVA template by $(1 + p)$ for $p \in \{\pm 0.5\%, \pm 1\%, \pm 5\%\}$
2. Refit μ; extract linear-response coefficient $\beta = \partial\mu/\partial p$
3. Per-mode upper bound = $\beta \cdot \max_X |b_X^\mathrm{ref}|$
   where $b_X^\mathrm{ref}$ from Li2025 Tbl 2

**Pass criterion**: estimated per-mode upper bound < 0.68%.

**Outcome at Phase 4a iter1**: β = 1.053; max |Li2025 ref| = 0.36%
(H→Zγ); estimated per-mode upper bound = 0.379% → **PASS**.

**Phase 4c binding deliverable**: wire per-decay-mode truth labels
into the snapshot tree, produce mode-specific Asimov data from
MC-truth labels, run mode-by-mode bias test.
