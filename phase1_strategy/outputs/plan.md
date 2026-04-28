# Phase 1 Strategy — Execution Plan

**Session:** 2026-04-28 phase1 executor
**Analysis:** `analyses/zh_recoil_mumu` — model-independent ZH cross
section at FCC-ee in the Z → μ⁺μ⁻ channel, √s = 240 GeV, 10.8 ab⁻¹.

This plan precedes the writing of `STRATEGY.md`. It enumerates literature
reads, sample-inventory tasks, the systematic enumeration, the figures
list, and the binding decision/constraint labels the strategy will commit to.

## 1. Literature reads (mandatory)

The strategy must cite at minimum three independent sources by file path
and section/figure/table number. The available corpus is the two PDFs
in `papers/`:

| # | Source | What we extract |
|---|--------|-----------------|
| 1 | `papers/2512.21290v2.pdf` (Li, Eysermans, Bernardi, Dewyspelaere, Selvaggi, Paus 2025 — JHEP submission) | μμ-channel selection, BDT setup, fitting strategy, μμ statistical precision (Table 1 ±0.68% at 240 GeV), bias-test programme (Table 2), reference for systematic statement that they are negligible at quoted precision |
| 2 | `papers/ZH_mass_x_sec_Final_Report_2025.pdf` (Li, Eysermans, Bernardi, Dewyspelaere — internal FCC report) | Sample inventory with cross sections (Table 2), cutflow with yields per cut (Table 3), BDT input variables (Table 8) and hyperparameters (Table 9), full systematic programme (Section 6: BES, ISR, COM, lepton momentum scale), uncertainty breakdown (Fig 42), bias test results (Tables 12-13) |
| 3 | `conventions/extraction.md` and `conventions/fcc_ee.md` | Required systematic sources, FCC-ee detector & sample conventions, unBoostCrossingAngle pattern, plot style |

Implementation reference (parity table):
| 4 | `jeyserma/FCCAnalyzer/analyses/higgs_mass_xsec/analysis.py` (full-sim branch lines 55-77 and 391-392) per the URL in `prompt.md` | Frame transformation sign convention (`unBoostCrossingAngle(PandoraPFOs, +0.015f)` opposite the FCCAnalyses helper sign per pitfall #1), MUON_SCALE_REL = 1e-5 (line 391-392, pitfall #3), full-sim PandoraPFOs filtering by `sel_type(13)`, full-sim MC association alias names |

The jeyserma reference is identified by URL and line number per the
prompt; the strategy will tabulate it row-by-row in the
"Reference-implementation parity table" (mandatory per
`methodology/03-phases.md` Phase 1 spec).

## 2. Sample inventory (Phase 1 task — confirm via procDict at Phase 2)

Read Table 2 of the FCC final report. Cross sections in pb (NOT
back-calculated). Confirm the procDict cross section at Phase 2.

| Sample (procDict name)            | Process                       | σ [pb] (paper Table 2) | Generator        | Source for Phase 3 |
|-----------------------------------|-------------------------------|------------------------|------------------|--------------------|
| `wzp6_ee_mumuH_ecm240`            | e⁺e⁻ → μ⁺μ⁻H (any H)          | 0.0067643              | WHIZARD+PYTHIA6  | CLD full-sim (primary) — `/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090` |
| `p8_ee_WW_ecm240`                 | e⁺e⁻ → WW                     | 16.4385                | PYTHIA8          | Delphes winter2023 IDEA |
| `p8_ee_ZZ_ecm240`                 | e⁺e⁻ → ZZ                     | 1.35899                | PYTHIA8          | Delphes winter2023 IDEA |
| `wzp6_ee_mumu_ecm240`             | e⁺e⁻ → Z/γ* → μμ              | 5.288                  | WHIZARD+PYTHIA6  | Delphes winter2023 IDEA |
| `wzp6_ee_tautau_ecm240` (rare)    | e⁺e⁻ → ττ                     | 4.668                  | WHIZARD+PYTHIA6  | Delphes winter2023 IDEA (optional, sub-percent at signal region) |
| `wzp6_egamma_eZ_Zmumu_ecm240`     | eγ → eZ(μμ)                   | 0.10368                | WHIZARD+PYTHIA6  | Delphes winter2023 IDEA (rare) |
| `wzp6_gaga_mumu_60_ecm240`        | γγ → μμ                       | 1.5523                 | WHIZARD+PYTHIA6  | Delphes winter2023 IDEA (rare) |

(Other ZH decays with same Z(μμ): wzp6_ee_eeH, etc. — out of scope per prompt.)

L = 10.8 ab⁻¹ = 1.08 × 10⁷ pb⁻¹ (pitfall #4). Source: paper section 3.1
("normalized to integrated luminosities of 10.8 and 3.12 ab⁻¹"), and
arXiv:2512.21290 abstract.

## 3. Selection approaches (≥2 qualitatively different)

**Approach A (cut-based, paper baseline minus cosθ_miss):**
- ≥2 muons from `PandoraPFOs` with `sel_type(13)`, p > 20 GeV, OS, isolation Iₚ < 0.25
- χ² pair selection: χ² = 0.6·(m_ℓℓ−m_Z)² + 0.4·(m_recoil−m_H)², m_Z=91.2, m_H=125
- m_ℓℓ pair excludes window |m−125|<3 GeV (suppress H→μμ)
- 86 < m_ℓℓ < 96 GeV
- 20 < p_ℓℓ < 70 GeV
- 120 < m_recoil < 140 GeV (fit window 100–150 GeV is wider, see fit)
- **NO cosθ_miss cut** (per prompt — kills model independence; also per paper Section 5: cross-section analysis omits cosθ_miss and uses BDT instead)

**Approach B (BDT-based, paper Section 5):**
- Same preselection (muons OS p>20, iso<0.25, χ² pair, m_ℓℓ window, p_ℓℓ window)
- XGBoost BDT with 9 lepton-only inputs (m_ℓℓ, p_ℓℓ, θ_ℓℓ, p_lead, θ_lead, p_sublead, θ_sublead, π−Δφ_ℓℓ, Δθ_ℓℓ); hyperparameters per Table 9 (n_estimators=350, lr=0.20, max_depth=3, subsample=0.5, gamma=3, min_child_weight=10, colsample_bytree=0.5)
- 2-bin split of BDT output (threshold ~0.83 from paper, optimized on S/√(S+B))
- Fit on m_recoil in 100–150 GeV in each BDT bin

**Why these are qualitatively different:** A is cut-and-count on
single-variable thresholds; B uses an MVA discriminant whose response
exploits multivariate correlations and produces signal- and background-
enriched control regions inside the same dataset. Phase 3 will
quantitatively compare the two and select B as primary if AUC ≥ 0.90 and
expected σ(ZH)/ZH precision improves by ≥ 10% vs A.

## 4. Systematic plan — sources to enumerate

For each, the strategy will mark "Will implement" or "Not applicable
because [reason]." Sources from `conventions/extraction.md`,
`conventions/fcc_ee.md`, the paper, and the FCC final report:

- Tag/selection efficiency (extraction.md) — selection efficiency of the cut/BDT working point
- Efficiency correlation (extraction.md) — Will mark "Not applicable" (single-arm leptonic, no hemisphere correlation)
- MC efficiency model — generator comparison (WHIZARD vs Pythia8 / KKMC)
- Background contamination & background composition — 1% per-process normalization Gaussian (paper Section 5.2)
- Hadronization/fragmentation (extraction.md) — Will mark "Not applicable for leptonic Z (no hadrons in signal region modulo ISR/FSR photons)"
- Physics parameters (extraction.md, masses) — m_Z (PDG), m_H (cite 125 GeV from paper Section 4.1)
- Sample composition / production fractions — Will mark "Not applicable" (single signal process)
- Luminosity (fcc_ee.md, paper §5.2 final paragraph "low-angle Bhabha scattering, well within quoted precision") — 1e-3 scale nuisance
- Beam energy spread (fcc_ee.md, FCC report §6.1) — 1% relative on BES (data-driven from di-muon longitudinal imbalance)
- ISR modelling (fcc_ee.md, FCC report §6.2) — paper currently omits as systematic (WHIZARD ≈ KKMC); we will assign a small shape envelope from KKMC/WHIZARD comparison or a residual flag for Phase 4a
- Generator choice (fcc_ee.md) — WHIZARD vs alternative (KKMC for di-lepton ISR; Pythia8 vs WHIZARD for diboson)
- Detector simulation (fcc_ee.md, "dual-sim comparison" — but see [A1] below) — Delphes↔CLD shape difference for BORROWED Delphes backgrounds vs CLD signal
- 4-fermion background modelling (fcc_ee.md, "WW and ZZ at √s ≥ 161 GeV are irreducible") — included via the 1% per-process norm
- Muon momentum scale — **1e-5** (pitfall #3, jeyserma analysis.py:391, FCC report §6.4)
- Muon momentum resolution — currently flagged in FCC report §6 preamble as "still needs implementation"; we will assign a shape envelope by varying resolution by ±10% relative
- Muon ID/isolation efficiency — flat scale factor envelope; tag-and-probe-style on Z→μμ from radiative return (cite FCC report §6.4 logic: 100M Z bosons available)
- Center-of-mass energy — ±2 MeV from radiative return Z (FCC report §6.3)
- MC statistical (FCC plotting) — beyond Barlow-Beeston
- Bias-test (model-independence) systematic — 5% perturbation of each H decay BR mode, paper Table 2 / FCC report Tables 12-13

## 5. Reference analysis table

| # | Reference | Channel | Result | Use in this analysis |
|---|-----------|---------|--------|---------------------|
| 1 | arXiv:2512.21290v2 (Li et al.) | Z(μ⁺μ⁻)H, 240 GeV, 10.8 ab⁻¹ | **±0.68%** stat (Table 1) | Primary comparison target |
| 2 | FCC report 2025 (same authors) | Z(μ⁺μ⁻)H, 240 GeV, 10.8 ab⁻¹ | ±0.68% stat (Table 11), syst combined ~0.094778% (Fig 42) | Detailed systematic decomposition |
| 3 | ILC: Yan et al. Phys. Rev. D 94 (2016) 113002 | Z(μμ+ee)H at √s = 250 GeV, 2.7 ab⁻¹ | (Cited via Linear Collider Vision) | Methodology cross-check (channels not directly comparable in scope) |
| 4 | CEPC (An et al. Chin. Phys. C 43 (2019) 043002) | μμ+ee+had, 5 ab⁻¹ at 240 GeV | 0.5% combined | Methodology cross-check |

The strategy will tabulate all four and extract numerical comparison
values for refs 1 and 2 (only refs 1, 2 are FCC-ee specific).

## 6. Reference-implementation parity table

Per the methodology, every selection cut and every NP prior must be
compared row-by-row to the reference code. Since `jeyserma/FCCAnalyzer`
is on GitHub but not in this repo, the strategy will cite the URL and
line numbers from the prompt:

- jeyserma/FCCAnalyzer/analyses/higgs_mass_xsec/analysis.py:55–77 (full-sim branch — frame transform, Pandora filter, MC association aliases)
- jeyserma/FCCAnalyzer/analyses/higgs_mass_xsec/analysis.py:391–392 (`lepton_momentum_scale(±1e-5)`)

For each cut and prior in our analysis, the strategy will record:
"This analysis = jeyserma value" or "This analysis = X, jeyserma = Y,
justification = ...". The single ≥10× discrepancy candidate is
MUON_SCALE_REL: jeyserma uses 1e-5 (Z-pole-calibration), IDEA design
spec is 1e-3. We commit to **1e-5** (jeyserma value), with a documented
justification per pitfall #3.

## 7. Flagship figures (~6 for AN)

1. **m_recoil signal+stack at full selection** (Phase 4 result; FCC report Fig 18 analogue; the "money plot")
2. **m_μμ stacked + ZH signal overlay** at preselection (sanity check; FCC report Fig 14 / paper Fig A1)
3. **p_ℓℓ stacked + signal overlay** (sanity check; paper Fig 6 top-left)
4. **BDT score distribution** with signal/background overlay (paper Fig 6 bottom-left)
5. **Cutflow / selection efficiency by Higgs decay mode** (model-independence diagnostic; paper Fig 5, FCC report Fig 28)
6. **Systematic breakdown bar chart** (FCC report Fig 42 analogue) — relative impact of each NP on σ(ZH)/σ(ZH)
7. **Bias test result table/figure** (paper Table 2 / FCC report Tables 12-13) — bias vs decay mode

(The strategy commits to 6; figure 7 is a diagnostic table that ALSO
goes in the AN.)

## 8. Methodology diagrams

- **Event flow / cut flow diagram** for the AN (one page, per pitfall: must show the ordering of unboost → muon selection → resonance builder → p-sort step → kinematic cuts → BDT → fit)
- **Fit-region diagram** showing the m_recoil 100–150 GeV window split into 2 BDT bins (low/high)

## 9. Decision / constraint / limitation labels

The strategy will commit to:

- **[A1]** CLD samples not produced for WW/ZZ/Z(γ*) backgrounds at 240 GeV — Delphes is used for those backgrounds.
- **[D1]** Use Delphes winter2023 IDEA backgrounds with FCCAnalyses Delphes↔CLD aliasing shim from `conventions/fcc_ee.md`. Mass weight = 100% per the prompt instruction "Use 100%".
- **[D2]** `unBoostCrossingAngle(PandoraPFOs, +0.015f)` (positive sign; jeyserma's sign), opposite the FCCAnalyses helper sign per pitfall #1.
- **[D3]** Sort the chosen muon pair by |p| descending AFTER `resonanceBuilder_mass_recoil` (pitfall #2), so that downstream `muon1_*`/`muon2_*` are well-defined leading/sub-leading.
- **[D4]** `MUON_SCALE_REL = 1×10⁻⁵` (pitfall #3, jeyserma analysis.py:391).
- **[D5]** `LUMI = 1.08e7 pb⁻¹` = 10.8 ab⁻¹ (pitfall #4).
- **[D6]** Do NOT use `cos(theta_miss)` in selection cut nor BDT input (model-independence preservation).
- **[D7]** Single-chain CLD primary; no Phase 4c dual-sim overlay because all CLD-available signal is already CLD and there is no CLD WW/ZZ/Z(γ*) production. Justified by [A1].
- **[D8]** Statistical extraction = binned likelihood template fit on m_recoil (range 100–150 GeV, 50 bins of 1 GeV). POI = ZH cross-section signal strength μ. Backgrounds: independent 1% Gaussian-constrained normalization NPs per process (paper §5.2). Tool = `pyhf` (RooFit/Combine cross-check optional in Phase 5).
- **[D9]** Bias tests for model-independence: vary B(H→X) by 5% (lepton channel) per the paper / FCC report protocol; verify all biases < 0.68% statistical uncertainty at √s=240 GeV.
- **[L1]** Single-channel only (μμ); cannot be combined with ee or hadronic in this session, so the 0.31% combined number is unreachable. Target is 0.68% (μμ-only).
- **[L2]** No CLD samples for WW/ZZ/Z(γ*) → must trust Delphes-modelled background shape; Delphes↔CLD shape closure cannot be checked for backgrounds. We assign a shape systematic to cover this (envelope of Delphes shape vs an ad-hoc CLD-like degraded-resolution variant) and document at Phase 4a.
- **[L3]** No `cos(theta_miss)` cut means the analysis sensitivity is slightly worse than the Higgs-mass measurement variant in the FCC report; this is the cost of preserving model independence and is documented as such.

## 10. Method parity statement

The reference papers use a binned likelihood with RooFit-based CMS
Combine. We commit to `pyhf` for the primary fit because:
(a) it is the maintained, conda-installable HistFactory implementation;
(b) it produces machine-readable workspaces that integrate with the
analysis-note pipeline; (c) it implements the same HistFactory binned
likelihood model as Combine. The two implementations agree within
numerical precision when given the same templates and constraints.
We commit to a Combine cross-check at Phase 5 if Phase 4a finds any
unexpected behaviour. This satisfies the methodology requirement
("simpler method only with cross-check planned").

## 11. Artifact outline

`STRATEGY.md` sections:
1. Summary
2. Physics motivation & observable definition
3. Reference analyses & numerical targets
4. Sample inventory
5. Reference-implementation parity (jeyserma full-sim code)
6. Discriminating variables & selection approaches (A and B)
7. Statistical extraction (binned likelihood, pyhf)
8. Systematic uncertainty plan (with conventions enumeration)
9. Bias-test programme (model-independence)
10. Flagship figures & methodology diagrams
11. Decisions [D1]-[D9], constraints [A1], limitations [L1]-[L3]
12. Method parity statement
13. Open issues / orchestrator flags

## 12. Self-check (per phase1_strategy/CLAUDE.md)

- [ ] ≥3 corpus reads cited (arXiv:2512.21290, FCC final report, conventions/) → done in plan
- [ ] Backgrounds classified (irreducible/reducible/instrumental) — to do in artifact
- [ ] ≥2 qualitatively different selection approaches — A (cut-based) and B (BDT)
- [ ] Systematic plan enumerates every conventions/extraction.md and conventions/fcc_ee.md source — to do in artifact
- [ ] Reference analysis table with extracted numerical targets (0.68% μμ-only) — to do in artifact
- [ ] [A]/[L]/[D] labels — defined here, to be repeated in artifact
- [ ] Flagship figures listed (~6) — yes, 6 + 1 diagnostic
- [ ] Method parity statement — pyhf vs Combine, justification + cross-check commitment
- [ ] Reference-implementation parity table — jeyserma full-sim, line numbers cited

## 13. Process

1. Write `STRATEGY.md` per artifact outline. All numbers cited.
2. Append a short entry to `experiment_log.md` and to
   `phase1_strategy/logs/executor_phase1_2026-04-28.md`.
3. State paths of `outputs/STRATEGY.md`, `outputs/plan.md`, [A]/[L]/[D] list,
   open questions, items unverified.

No code is written at Phase 1. No `fccanalysis run`. No data-touching scripts.
