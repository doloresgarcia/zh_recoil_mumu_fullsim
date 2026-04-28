# Citation Audit — STRATEGY v2 (post fixer iteration 1)

**Auditor:** Citation Auditor (fresh reviewer, model: opus)
**Session:** 2026-04-28
**Artifact reviewed:** `phase1_strategy/outputs/STRATEGY.md` (1280 lines)
**Companion file reviewed:** `COMMITMENTS.md`
**Reference papers verified:**
- `papers/2512.21290v2.pdf` (Li, Eysermans, Bernardi, Dewyspelaere, Selvaggi, Paus 2025) = "[Li2025]"
- `papers/ZH_mass_x_sec_Final_Report_2025.pdf` (Li, Eysermans, Bernardi, Dewyspelaere 2025) = "[FCCReport2025]"

**Scope.** Citation discipline only — physics correctness reviewed elsewhere.
Every page citation and every verbatim quote in STRATEGY.md is verified against
the actual cited paper at the cited location. Per the project CLAUDE.md
"Numeric Constants: Never From Memory" rule, every quantitative claim must
have a citable source.

---

## Section 1 — Citation extraction inventory

The table below enumerates every page-level citation and every verbatim
quote in STRATEGY.md, in order of appearance. Implicit citations
(quantities tied to a paper without an explicit page) are also captured.

| # | Section / line | Claim | Source | Page (claimed) | Verbatim quote? |
|---|---|---|---|---|---|
| 1 | §1 (line 25) | ±0.68% target σ_μμ@240, 10.8 ab⁻¹ | [Li2025] | Table 1 | No |
| 2 | §1 (line 28-30) | Cross sections (Tbl 2), cutflow (Tbl 3), BDT inputs (Tbl 8), hyperparams (Tbl 9), syst (§6, Fig 42) | [FCCReport2025] | Tbl 2 / Tbl 3 / Tbl 8 / Tbl 9 / §6 / Fig 42 | No |
| 3 | §1.1 (line 35-37) | "Detector simulation and response are performed with DELPHES, a fast simulation package … this analysis employs a modified version of the … IDEA detector" | [Li2025] | §3.2 p. 5 | YES |
| 4 | §2.2 (line 111-112) | σ(p)/p ≈ 0.15% at p≈50 GeV (240 GeV); IDEA drift chamber | [FCCReport2025] Fig 15 p. 14; [Li2025] §3.2 p. 5 | Fig 15 p. 14 / §3.2 p. 5 | No |
| 5 | §2.3 Tbl (line 131) | m_Z = 91.2 GeV (in χ² selection only) | [Li2025] | §4.1 p. 6 | No |
| 6 | §2.3 Tbl (line 132) | m_H = 125 GeV | [Li2025] | §4.1 | No |
| 7 | §2.3 Tbl (line 133) | √s = 240 GeV | [Li2025] | §3.1 | No |
| 8 | §2.3 Tbl (line 134) | L = 10.8 ab⁻¹ | [Li2025] | §3.1 | No |
| 9 | §2.3 Tbl (line 135) | BES 0.185%/beam = 222 MeV | [FCCReport2025] §6.1 p. 49; [Li2025] §3.1 p. 4 | both | (verbatim quote in §3.3) |
| 10 | §2.3 Tbl (line 136) | BES uncertainty 1% (relative) | [FCCReport2025] §6.1 p. 49 | §6.1 p. 49 | (verbatim quote in §3.3) |
| 11 | §2.3 Tbl (line 137) | √s ±2 MeV | [FCCReport2025] §6.3 p. 53 | §6.3 p. 53 | YES (in §2.3 already) — "The center-of-mass energy at √s = 240 GeV is expected to be known at the 2 MeV level or better." |
| 12 | §2.3 Tbl (line 138) | Muon scale 1×10⁻⁵ | [FCCReport2025] §6.4 pp. 53–54 | §6.4 pp. 53–54 | (verbatim quote in §8.4) |
| 13 | §2.3 Tbl (line 139) | σ(p)/p = 0.15% at p≈50 GeV | [Li2025] | §3.2 p. 5 | No |
| 14 | §3.1 Tbl (line 156-160) | ±0.68%, ±0.81%, ±0.52%, ±0.38%, ±0.31% precisions | [Li2025] | Table 1 (no page in cells; §3.2 cites p. 16) | No |
| 15 | §3.1 Tbl (line 161) | Tbl 11 p. 44 (FCC), Fig 42 p. 51 (FCC), pre-fit syst ≈ 0.0948% | [FCCReport2025] | Tbl 11 p. 44, Fig 42 p. 51 | No |
| 16 | §3.2 (line 190-191) | 0.68% target | [Li2025] Tbl 1 p. 16; [FCCReport2025] Tbl 11 p. 44 | both | No |
| 17 | §3.2 (line 200-203) | "Systematic effects have been evaluated and found to be negligible compared to the statistical precision (see Section 5.2); therefore the measurement is expected to be statistically limited" | [Li2025] | §6 p. 16 | YES |
| 18 | §3.2 (line 205) | Fig 42 page 51, combined ≈0.0948% (BES 0.094778, √s 0.001332, μ-scale 0.000068, e-scale 0.000095) | [FCCReport2025] | Fig 42 page 51 | No |
| 19 | §3.3 (line 231-232) | Fig 42 (page 51, left panel) values | [FCCReport2025] | Fig 42 p. 51 | No (table values) |
| 20 | §3.3 (line 235-241) | BES 0.094778, √s 0.001332, μ 0.000068, e 0.000095, combined 0.094788 | [FCCReport2025] Fig 42 p. 51 | (same) | No |
| 21 | §3.3 (line 249-253) | "Data-driven: using ee → ff(γ) events by measuring the longitudinal imbalance of di-muon spectrum and/or Bhabha during the fill. This could constrain the BES uncertainty to 1%." | [FCCReport2025] | §6.1 p. 49 | YES |
| 22 | §3.3 (line 255-264) | "The impact of systematic uncertainties is illustrated in Fig. 42, and is found to be below 1% (relative), with the dominant contribution arising from the beam energy spread (BES)…fully statistically dominated." | [FCCReport2025] | §5.3 / Fig 42 caption (page 45, with context for Fig 42 on page 51) | YES |
| 23 | §3.3 (line 268) | "still to be implemented" preamble | [FCCReport2025] | §6 preamble p. 49 | YES (paraphrase) |
| 24 | §3.3 (line 271-272) | "negligible compared to 0.68%" | [Li2025] | §5.2 p. 15 + §6 p. 16 | YES (referenced earlier) |
| 25 | §4.1 (line 282-283) | Cross sections from Tbl 2 | [FCCReport2025] | Tbl 2 p. 11 | No |
| 26 | §4.1 (line 299) | Rare merging | [Li2025] | Figs 4, 8 | No |
| 27 | §4.3 row "Z/γ*→ττ" (line 335) | "in order to suppress low-energy leptons from soft radiation or leptonic τ decays" | [Li2025] | §4.1 p. 6 | YES |
| 28 | §4.3 (line 339-345) | Cutflow yields Tbl 3 | [FCCReport2025] | Tbl 3 p. 19 | No |
| 29 | §5 (line 380) | Frame transform / unboost / Pandora aliases | jeyserma `analysis.py:55-77` | line 55-77 | (paraphrase, not paper quote) |
| 30 | §5 row "Muon momentum scale prior" (line 392) | "10⁻⁵ from radiative-return Z calibration" | [FCCReport2025] | §6.4 pp. 53–54 | YES |
| 31 | §5 row "BDT inputs" (line 393) | 9 lepton-only kinematic vars | [Li2025] | §5.1 p. 11 | No |
| 32 | §5 row "BDT inputs" right cell (line 393) | BDT vars enumerated | [FCCReport2025] | Tbl 8 p. 36 | No |
| 33 | §5 row "BDT hyperparams" (line 394) | n_estimators=350 etc. | [FCCReport2025] | Tbl 9 p. 37 | No |
| 34 | §6.1 (line 436) | cosθ_miss not applied (model-independence) | [Li2025] §5 p. 11; [FCCReport2025] §5 p. 33 | both | No |
| 35 | §6.3 (line 467) | Hyperparameters from Tbl 9 p. 37 | [FCCReport2025]; [Li2025] §5.1 p. 11 | both | No |
| 36 | §6.3 (line 471-472) | Training samples orthogonal | [FCCReport2025] | §5.1.1 p. 33 | No |
| 37 | §6.3 (line 473) | AUC ≥ 0.93 (target); paper observed 0.95 | [Li2025] | (no page) | No |
| 38 | §6.3 (line 474-475) | Fig 33-34 pp. 38–39 (overtraining check) | [FCCReport2025] | Fig 33-34 pp. 38–39 | No |
| 39 | §6.3 (line 478) | 0.83 BDT threshold for μμ at 240 GeV | [Li2025] | §5.2 (no page given) | No |
| 40 | §6.5 (line 522-523) | BDT decay-mode agnosticism | [Li2025] §5.1 p. 11; [FCCReport2025] Fig 39 p. 43 | both | No |
| 41 | §6.5 (line 530-532) | "Background processes (WW, ZZ, Z/γ, …) are modeled as separate components" | [Li2025] | §5.2 p. 14 | YES (paraphrase) |
| 42 | §6.5 (line 538-541) | Cross-mode spread +0.24/-0.14% on μμ | [Li2025] §7 p. 17 (Fig 10) | §7 p. 17 | YES (statistical uncertainty quote) — "statistical uncertainties on the selection efficiencies are ±0.81% for the electron channel and ±0.68% for the muon channel" |
| 43 | §7.1 (line 555) | Z(qq)H, Z(ττ)H, Z(νν)H eff <0.1% | [FCCReport2025] | Tbl 10 p. 44 | No |
| 44 | §7.1 (line 557) | μ = σ_ZH / σ_ZH^SM | [Li2025] | §5.2 p. 14 | No |
| 45 | §7.1 (line 561-563) | Bin width not specified | [Li2025] §5.2 p. 14; [FCCReport2025] §5.2 p. 43 | both | (quote: "100 to 150 GeV, separately in two bins of the MVA discriminator") |
| 46 | §7.1 (line 578-583) | "Background processes (WW, ZZ, Z/γ, and rare processes) … are assigned a normalization uncertainty of 1%, consistent with theoretical predictions or dedicated measurements"; "the cross-sections will be known with 1% or better from theory or by dedicated measurements" | [Li2025] §5.2 p. 14; [FCCReport2025] §5.2 p. 43 | both | YES (both quotes) |
| 47 | §8.1 Tbl row "Sample composition" (line 661) | "Z(τ⁺τ⁻)H and Z(ν₁ν̄₁)H events can also pass the selection criteria and are therefore included in the signal definition. Higgs production through ν_eν̄_eH and e⁺e⁻H fusion are also included, but … negligible." | [Li2025] | §2 p. 4 | YES |
| 48 | §8.2 Tbl row "Beam energy spread" (line 673) | BES from §6.1 p. 49 | [FCCReport2025] | §6.1 p. 49 | (verbatim quote in §3.3) |
| 49 | §8.2 row "Generator choice" (line 672) | KKMC vs WHIZARD | [FCCReport2025] | §6.2.2 p. 52 | No |
| 50 | §8.2 row "ISR modelling" (line 671) | WHIZARD ISR ON vs OFF, symmetrization | [FCCReport2025] | §6.2 p. 51 | No |
| 51 | §8.3 row "√s" (line 683) | ±2 MeV from radiative-return Z | [FCCReport2025] §6.3 p. 53; Fig 42 p. 51 | both | No |
| 52 | §8.3 row "Muon momentum scale" (line 684) | 1×10⁻⁵ on lepton p | [FCCReport2025] §6.4 pp. 53–54; jeyserma:391 | both | No |
| 53 | §8.3 row "Muon resolution" (line 685) | ±10% on σ(p)/p = 0.15%; FCC-ee Z-pole calib uncertainty ~0.005% | [FCCReport2025] | §6.4 p. 53 | No |
| 54 | §8.3 row (line 685) | "still to be implemented" preamble | [FCCReport2025] | §6 preamble p. 49 | (referenced as quote in §3.3) |
| 55 | §8.3 (line 691) | 1% as "consistent with theoretical predictions or dedicated measurements" | [Li2025] | §5.2 p. 14 | YES |
| 56 | §8.3.1 row "Z/γ* → μμ" (line 709) | KKMC vs WHIZARD agreement at 10⁻³ level | [FCCReport2025] | §6.2.2 (no page given) | No |
| 57 | §8.4 (line 720-722) | IDEA design 10⁻³ (Benedikt 2019) | [Li2025] | (cited as ref [1]) | No |
| 58 | §8.4 (line 723-727) | jeyserma 1e-5; FCC report §6.4 conservative estimate | [FCCReport2025] | §6.4 | No |
| 59 | §8.4 (line 730-747) | Two-paragraph verbatim quote about lepton momentum scale: "The lepton momentum scale can safely be assumed to be in the order of 10⁻⁵ … up to this precision."; "with 5 ab⁻¹ of data at √s = 240 GeV … 10⁻⁵ as a conservative estimate (NMR probes should allow monitoring of the field to that level)." | [FCCReport2025] | §6.4 pages 53-54 | YES (both) |
| 60 | §8.4 (line 762-764) | μ-scale impact ~0.000068% on σ; BES 0.094778% | [FCCReport2025] | Fig 42 page 51 | No |
| 61 | §8.5 (line 800-802) | KKMC↔WHIZARD percent-level consistency | [FCCReport2025] | §6.2.2 p. 52 | No |
| 62 | §8.5 (line 815) | σ(p)/p = 0.15% detector spec | [Li2025] | §3.2 p. 5 | No |
| 63 | §8.5 (line 817) | FCC-ee Z-pole calibration uncertainty ~0.005% statistical | [FCCReport2025] | §6.4 p. 53 | No |
| 64 | §9 (line 920) | Bias test reference | [Li2025] §7 p. 17–18; [FCCReport2025] §5.4 p. 47 | both | No |
| 65 | §9 (line 925-927) | ΔB ranges from 5% to 61% per mode | [Li2025] §7 p. 17; [FCCReport2025] §5.4 p. 47 | both | No |
| 66 | §9 (line 933-940) | Reference biases: bb -0.01, cc +0.00, ss -0.01, gg -0.01, μμ +0.09, ττ -0.01, ZZ* +0.34, WW* -0.01, Zγ +0.36, γγ +0.00, inv +0.01 | [FCCReport2025] | Tbl 12 p. 47 | No (numeric tabulation) |
| 67 | §9 (line 942-943) | ZZ* and Zγ biases positive: +0.34% and +0.36% | [Li2025] | Tbl 2 p. 18 | No |
| 68 | §10 (line 966) | Fig 18 (top left) p. 21, Fig 40 (right) p. 45 | [FCCReport2025] | Fig 18 p. 21 / Fig 40 p. 45 | No |
| 69 | §10 (line 968) | Fig A1 p. 57 | [FCCReport2025] | Fig A1 p. 57 | No |
| 70 | §10 (line 973) | Fig 6 (bottom-left) p. 12 (paper) | [Li2025] | Fig 6 p. 12 | No |
| 71 | §10 (line 973) | Fig 36 (left) p. 41 | [FCCReport2025] | Fig 36 p. 41 | No |
| 72 | §10 (line 979) | Fig 42 (left) p. 51 | [FCCReport2025] | Fig 42 p. 51 | No |
| 73 | §10 (line 990) | F7 reference 0.68% from Tbl 1 | [Li2025] | Tbl 1 (no page) | No |
| 74 | §10 (line 999) | F8 analogue Tbl 12-13 p. 47 | [FCCReport2025] | Tbl 12-13 p. 47 | No |
| 75 | §10 (line 1031) | Spread <0.68% absolute pass | [Li2025] | §7 p. 17 | No |
| 76 | §10 (line 1045) | Tbl 2 p. 18 reference biases | [Li2025] | Tbl 2 p. 18 | No |
| 77 | §11.2 [D4] (line 1118) | jeyserma 1e-5; FCC §6.4 p. 53–54 | [FCCReport2025] | §6.4 p. 53–54 | No |
| 78 | §13 (line 1226) | Operating-point regression trigger | methodology/06-review.md | §6.7 | No |
| 79 | §16 (line 1271-1273) | "~25% worse momentum resolution from the crystal calorimeter"; "ee-channel paper precision target ±0.81%" | [FCCReport2025] §7 p. 55; [Li2025] Tbl 1 p. 16 | both | No |
| 80 | §16 (line 1277) | 2D fit on (m_jj, m_recoil) for hadronic | [Li2025] | §5.2 (no page) | No |

Total: 80 distinct citation rows (some compound). Plus the strategy contains
~30 additional paraphrases of methodology files, conventions files, and
prompt pitfalls — these are intra-project references not subject to PDF
citation audit.

---

## Section 2 — Verification results

For each row, I report MATCH / MISSING / FABRICATED / AMBIGUOUS with the
verifying page text where applicable.

### MATCH (verified — page contains claim, quote is verbatim or correctly paraphrased)

| # | Verdict | Verification |
|---|---|---|
| 1 | MATCH | [Li2025] Tbl 1 p. 16 lists Z(μμ)H 240 GeV = ±0.68%. Confirmed. |
| 2 | MATCH (compound) | All five FCC report references resolve to correct sections (Tbl 2, Tbl 3, Tbl 8, Tbl 9, §6, Fig 42) — but Tbl 2 location is **p. 10**, not p. 11 (see #25). |
| 3 | MATCH | [Li2025] §3.2 p. 5 contains: "Detector simulation and response are performed with DELPHES [13], a fast simulation package …" and "this analysis employs a modified version of the Innovative Detector for an Electron–positron Accelerator (IDEA)". The strategy quote with ellipsis is faithful. |
| 4 | AMBIGUOUS (page) | [Li2025] §3.2 p. 5: "transverse-momentum resolution is σ_pT/pT ≃ 0.15% and 0.25%" at 240 / 365 GeV. **MATCH on Li side.** [FCCReport2025] Fig 15 is on **page 15**, not page 14 (page 14 holds §2.2 text "resolutions better than 0.1%" but no plot). Page-number off by 1 — flagged as AMBIGUOUS. |
| 5 | MATCH | [Li2025] §4.1 p. 6: "where m_Z = 91.2 GeV". Confirmed. |
| 6 | MATCH | [Li2025] §4.1 p. 6: "m_H = 125 GeV". Confirmed. |
| 7 | MATCH | [Li2025] §3.1 p. 4: "samples … generated at √s = 240 and 365 GeV". Confirmed. |
| 8 | MATCH | [Li2025] §3.1 p. 4: "normalized to integrated luminosities of 10.8 and 3.12 ab⁻¹". Confirmed. |
| 9 | MATCH | [FCCReport2025] §6.1 p. 49: "the nominal (Gaussian) beam energy spread is equal ±0.185% per beam, or equivalently 222 MeV". [Li2025] §3.1 p. 4: "A beam energy spread of 0.185% (0.221%), equivalent to 222(403) MeV, is applied to both beams". Confirmed. **Note**: paper explicitly says "per beam", strategy says "per beam = 222 MeV total". The "total" interpretation is dubious — 222 MeV is **per beam** in both papers, not total. **Minor C-level deviation** from quoting; not numerically wrong but interpretive. |
| 10 | MATCH | [FCCReport2025] §6.1 p. 49 second BES bullet: "This could constrain the BES uncertainty to 1%". Confirmed. |
| 11 | MATCH | [FCCReport2025] §6.3 p. 53 first sentence: "The center-of-mass energy at √s = 240 GeV is expected to be known at the 2 MeV level or better." Verbatim. |
| 12 | MATCH | Verbatim quote in §8.4 verified separately (#59). |
| 13 | MATCH | [Li2025] §3.2 p. 5: σ_pT/pT ≃ 0.15% at 240 GeV (p ≈ 50 GeV). Confirmed. |
| 14 | MATCH | All five precision values (0.81, 0.68, 0.52, 0.38, 0.31) appear verbatim in [Li2025] Tbl 1 p. 16. |
| 15 | MISSING (page mismatch) | Tbl 11 is on FCC report **p. 44** — confirmed MATCH for that. **Fig 42 is on page 47, NOT page 51** — strategy claim of "Fig 42 p. 51" is incorrect. The 0.0948% value in the figure is correct (verified from p. 47). **PAGE FABRICATED.** |
| 16 | MATCH | Both Tbl 1 p. 16 and Tbl 11 p. 44 list 0.68%. |
| 17 | MATCH | [Li2025] §6 p. 16: "Systematic effects have been evaluated and found to be negligible compared to the statistical precision (see Section 5.2); therefore the measurement is expected to be statistically limited." Verbatim, exact match. |
| 18 | MISSING (page mismatch) | **Fig 42 is on FCC report page 47, not page 51.** All four numerical values (BES 0.094778, √s 0.001332, μ 0.000068, e 0.000095, combined 0.094788) are correct as read from Fig 42 caption (p. 47). Numeric values MATCH; page citation FABRICATED. |
| 19 | MISSING (page mismatch) | Same as #18 — Fig 42 location is page 47, not 51. |
| 20 | MISSING (page mismatch) | Same as #18 / #19. Tabulated values confirmed against Fig 42 (p. 47). |
| 21 | MATCH | [FCCReport2025] §6.1 p. 49 second BES bullet, exact verbatim. The strategy hyphenates "ee → ff(γ)" the same way. |
| 22 | MATCH | [FCCReport2025] §5.3 (page 45) does contain this sentence: "The impact of systematic uncertainties is illustrated in Fig. 42, and is found to be below 1% (relative), with the dominant contribution arising from the beam energy spread (BES). The BES affects the shape of the recoil mass distribution and, consequently, the sensitivity to background discrimination. Nevertheless, the overall impact is minimal, and the measurement remains fully statistically dominated." Verbatim, page 45 confirmed. **However**, the parenthetical "context for Fig 42 on page 51" is wrong — Fig 42 is on p. 47, not p. 51. Quote MATCH; companion page-pointer FABRICATED. |
| 23 | MATCH (paraphrase) | [FCCReport2025] §6 preamble p. 49: "Note that some uncertainties still need to be implemented in the fit; in particular, ISR, FSR, lepton resolution, signal, and background modeling uncertainties have to be evaluated more precisely before being implemented in these analyses." Strategy paraphrase "still to be implemented" is faithful. |
| 24 | MATCH | [Li2025] §5.2 last paragraph (p. 15): "Other systematic effects, such as uncertainties on the center-of-mass energy or the beam energy spread, have been evaluated and found to be negligible compared to the statistical precision." Plus §6 p. 16 quote in #17. Both pages confirmed. |
| 25 | MISSING (page) | **[FCCReport2025] Tbl 2 is on page 10, NOT page 11.** All cross-section values (0.0067643, 1.35899, 16.4385, 5.288, 4.668, 0.10368, 1.5523) MATCH Tbl 2. The strategy's claim "Tbl 2 p. 11" is one page off (the body text continues on p. 11). **Page citation MISSING (off-by-one).** |
| 26 | MATCH | [Li2025] Fig 4 (p. 9) and Fig 8 (p. 14) both group "Rare" as a single template/component. Confirmed. |
| 27 | MATCH | [Li2025] §4.1 p. 6: "in order to suppress low-energy leptons from soft radiation or leptonic τ decays". Verbatim. |
| 28 | MATCH (with numeric error) | [FCCReport2025] Tbl 3 p. 19. **However the strategy mis-reads Tbl 3:** strategy claims pre-cosθ_miss "Rare = 3.5×10³" but Tbl 3 row "120 < m_recoil < 140 GeV" actually shows Rare = **1.43e+05** = 1.4×10⁵. The 3.5×10³ value is the **post-cosθ_miss** Rare yield (3.52e+03 in Tbl 3 row "|cos θ_miss| < 0.98"). **Strategy has Rare pre/post values swapped.** Page citation MATCH; numeric value FABRICATED for "Rare = 3.5×10³ before cosθ_miss". This is a numeric error not just a page error. |
| 29 | MATCH (in jeyserma scope) | This is a code-line citation, not a paper page. Out of scope. |
| 30 | MATCH | [FCCReport2025] §6.4 p. 53: "The lepton momentum scale can safely be assumed to be in the order of 10⁻⁵ due to the large statistical power of radiative return events". The phrasing "from radiative-return Z calibration" is a faithful paraphrase. |
| 31 | MATCH | [Li2025] §5.1 p. 11: "nine input variables are used, all based on the information of the two selected leptons". Confirmed. |
| 32 | MATCH | [FCCReport2025] Tbl 8 p. 36 lists the 9 BDT variables exactly as in the strategy. Confirmed. |
| 33 | MATCH | [FCCReport2025] Tbl 9 p. 37 lists hyperparameters: n_estimators 350, learning_rate 0.20, max_depth 3, subsample 0.5, gamma 3, min_child_weight 10, max_delta_step 0, colsample_bytree 0.5. Strategy lists 7 of these (omits max_delta_step which is 0). MATCH. |
| 34 | MATCH | [Li2025] §5 starts on p. 11, contains cosθ_miss-substitution rationale on p. 11. [FCCReport2025] §5 starts on p. 33 and contains the cosθ_miss rationale on p. 33. Both confirmed. |
| 35 | MATCH | Same as #33 / #31. |
| 36 | MATCH | [FCCReport2025] §5.1.1 starts on p. 33; training samples discussed there. |
| 37 | AMBIGUOUS | [Li2025] §5.1 p. 12: "AUC of about 0.95". Strategy says "Target AUC ≥ 0.93 ([Li2025] observed 0.95)". The 0.95 is in [Li2025], confirmed. The 0.93 target is the strategy's choice (≥ 0.93), not a paper number. **Acceptable** — MATCH with the 0.95 number sourced; 0.93 is a self-imposed target. |
| 38 | MISSING (page) | **[FCCReport2025] Fig 33 is on page 40 and Fig 34 is on page 40 (both on the same page).** Strategy claims pp. 38–39. **Page numbers off by 1–2.** Verdict: **MISSING / page mismatch.** |
| 39 | MATCH | [Li2025] §5.2 p. 14 verbatim: "yielding thresholds of 0.83 (0.66) for μ+μ−". The 0.83 is at p. 14. Strategy attributes to "§5.2" — page is implied (14). MATCH. |
| 40 | MATCH | [Li2025] §5.1 p. 11 + [FCCReport2025] Fig 39 p. 43 — both verified. Fig 39 is on p. 43 (correct). |
| 41 | MATCH (paraphrase) | [Li2025] §5.2 p. 14: "Background processes (WW, ZZ, Z/γ, and rare processes) are modeled as separate components and are assigned a normalization uncertainty of 1%, consistent with theoretical predictions or dedicated measurements." Strategy partial-quote "Background processes (WW, ZZ, Z/γ, …) are modeled as separate components" matches verbatim (with ellipsis). |
| 42 | MATCH | [Li2025] §7 p. 17: "The statistical uncertainties on the selection efficiencies are ±0.81% for the electron channel and ±0.68% for the muon channel". Verbatim. The cross-mode spread "+0.24/-0.14% on muon" appears in §4.3 p. 9 (with the same number) and is repeated p. 17 — matches Fig 5 caption "Avg. eff.: 74.66+0.24/-0.14 %". MATCH. |
| 43 | MATCH | [FCCReport2025] Tbl 10 p. 44: Z(μμ)H muon channel = 74.56%; Z(ττ)H = 0.07%; Z(qq)H = 0.06%; Z(νν)H = 0.06% — all <0.1% as claimed. Confirmed. |
| 44 | MATCH | [Li2025] §5.2 p. 14: "All ZH contributions are combined and treated as a single parameter of interest in the fit". Confirmed. |
| 45 | MATCH | Both [Li2025] §5.2 p. 14 ("the fit is performed on the recoil mass distribution in the range 100–150 GeV, divided into two regions of the BDT output discriminator") and [FCCReport2025] §5.2 p. 43 ("100 to 150 GeV, separately in two bins of the MVA discriminator") confirm the fit window without specifying bin width. Strategy correctly notes bin width is unsourced. |
| 46 | MATCH | Both quotes verbatim — [Li2025] §5.2 p. 14 and [FCCReport2025] §5.2 p. 43. Confirmed. |
| 47 | MATCH | [Li2025] §2 p. 4: "In addition to the three targeted final states, Z(τ⁺τ⁻)H and Z(ν⁺ν⁻)H events can also pass the selection criteria and are therefore included in the signal definition. Higgs production through ν_eν̄_eH and e⁺e⁻H fusion are also included, but their selection efficiency is very low and the total number of events after the selection is negligible." **Note**: paper says Z(ν⁺ν⁻)H (not Z(ν₁ν̄₁)H as the strategy renders it). Minor transcription typo "ν₁ν̄₁" — strategy meant "ν+ν−". MATCH (with formatting deviation). |
| 48 | MATCH | Same as #10. |
| 49 | MATCH (loose) | [FCCReport2025] §6.2.2 p. 52 establishes WHIZARD ↔ KKMC consistency by Fig 46 comparison. Strategy paraphrase "consistency at the percent level" is a reasonable summary; the paper text only says "statistically compatible" without quantifying a percent. AMBIGUOUS but acceptable. |
| 50 | MATCH | [FCCReport2025] §6.2 p. 51 introduces ISR ON-vs-OFF and discusses symmetrization on p. 52 ("The distribution is symmetrized around the central one"). Confirmed. |
| 51 | MATCH (with Fig 42 page error) | §6.3 p. 53 confirmed (#11). Fig 42 page p. 51 — wrong (#15, #18). |
| 52 | MATCH | §6.4 pp. 53–54 confirmed (#59 below). |
| 53 | AMBIGUOUS | Strategy claim "FCC-ee Z-pole calibration uncertainty ~0.005% statistical, [FCCReport2025] §6.4 p. 53". The §6.4 p. 53 derivation gives "0.11 MeV / 90 GeV = 10⁻⁶" as statistical potential. The "~0.005%" number cannot be located on p. 53 — 10⁻⁶ = 0.0001%, not 0.005%. The 0.005% claim does NOT appear at the cited page. **MISSING / FABRICATED.** Possibly the strategy meant something else (e.g., 0.005% is comparable to uncertainty on Z mass not lepton scale), but as written, the cited page does not contain "~0.005%". |
| 54 | MATCH | Same as #23. |
| 55 | MATCH | [Li2025] §5.2 p. 14: "consistent with theoretical predictions or dedicated measurements" — verbatim. |
| 56 | AMBIGUOUS | [FCCReport2025] §6.2.2 establishes KKMC↔WHIZARD agreement qualitatively; the "10⁻³ level" quantification is not stated explicitly in §6.2.2 text I can find on p. 52. The figure ratios in Fig 46 are bounded by ~0.95-1.05, so "10⁻³ level" is **inconsistent with the figure** which shows percent-level agreement. **Citation overstates the precision.** AMBIGUOUS / Cat B. |
| 57 | MATCH | [Li2025] reference [1] is the Benedikt et al. 2019 IDEA design report. Confirmed via Li2025 paper p. 1 footnote 1-2. |
| 58 | MATCH | Same as #30, #52. |
| 59 | MATCH | [FCCReport2025] §6.4 pages 53-54 contains both quoted paragraphs verbatim:<br>p. 53: "The lepton momentum scale can safely be assumed to be in the order of 10⁻⁵ due to the large statistical power of radiative return events, which could constrain the lepton scale up to this precision."<br>pp. 53-54: "Indeed, with 5 ab⁻¹ of data at √s = 240 GeV, we will have about 100 M of Z bosons from the radiative return, hence 3 M (per lepton flavor) of Z → ℓℓ that can be used to calibrate the scale. The resolution on the Z → ℓℓ mass peak is about 150-200 MeV, hence an uncertainty on the peak position of 200 MeV / √(3 × 10⁶) = 0.11 MeV. Hence, there is the statistical potential to determine in-situ the scale with a relative uncertainty of 0.11 MeV / 90 GeV = 10⁻⁶, comparable to the (by then) relative uncertainty on the Z mass. However, since it is not proven yet that the stability of the magnetic field can be controlled to the level of 10⁻⁶ or better, we can take 10⁻⁵ as a conservative estimate (NMR probes should allow monitoring of the field to that level)."<br>Strategy uses ellipsis "…MeV, hence" replacing "The resolution on the Z → ℓℓ mass peak is about 150-200" (i.e., it elides 11 words including the resolution number). The ellipsis is acceptable formatting; both quoted phrases are verbatim. **Note**: strategy says the calibration constrains "to this precision" — actual paper says "constrain the lepton scale up to this precision." Strategy verbatim. **MATCH.** |
| 60 | MISSING (page) | Same Fig 42 page issue: it is on p. 47, not p. 51. Numeric values 0.000068% and 0.094778% are confirmed from Fig 42 caption. |
| 61 | AMBIGUOUS | Same as #56. |
| 62 | MATCH | Same as #13. |
| 63 | AMBIGUOUS / FABRICATED | Same issue as #53. The "~0.005%" value is not on §6.4 p. 53. The page contains "0.11 MeV / 90 GeV = 10⁻⁶" = 0.0001%, not 0.005%. **MISSING.** |
| 64 | MATCH | [Li2025] §7 p. 17–18 covers bias tests; [FCCReport2025] §5.4 p. 47 covers bias tests. Both confirmed. |
| 65 | MATCH | [Li2025] §7 p. 17: "for X = 5%, the corresponding shift in B(H → gg) is approximately 61%, while δB ≲ X for dominant modes like H → bb". [FCCReport2025] §5.4 p. 47: "for X = 5%, the corresponding shift in BR(H → gg) is approximately 61%, while δBR ≲ X for dominant modes". Both verbatim consistent. MATCH. |
| 66 | MISMATCH (numeric) | [FCCReport2025] Tbl 12 is on **page 48**, NOT page 47 (page 47 holds the §5.4 text and Fig 42; Tbl 12 is on p. 48). **Page off by 1.** Numeric values: Z(μμ)H column 5% injection: bb -0.01, cc +0.00, **ss +0.00** (NOT -0.01 as strategy claims), gg -0.01, μμ +0.09, ττ -0.01, ZZ* +0.34, WW* -0.01, Zγ +0.36, γγ +0.00, inv +0.01. **Strategy's "ss = -0.01" is wrong — actual is +0.00.** This is also inconsistent with [Li2025] Tbl 2 p. 18 which shows ss = -0.01 (matches strategy). **The strategy attributes the values to [FCCReport2025] Tbl 12 p. 47 but the actual values it lists match [Li2025] Tbl 2 p. 18, not [FCCReport2025] Tbl 12 p. 48.** Either the citation is wrong (should be Li2025) or the values are wrong. **Cat A: cited source does not contain the listed values; the actual cited table has +0.00 for ss, not -0.01.** |
| 67 | MATCH | [Li2025] Tbl 2 p. 18 confirms Z(μμ)H ZZ* = +0.34, Zγ = +0.36. Both positive. Confirmed. |
| 68 | MATCH | [FCCReport2025] Fig 18 is on p. 21 (confirmed); Fig 40 is on p. 45 (confirmed). |
| 69 | MATCH | [FCCReport2025] Fig A1 is in Appendix A on p. 57. Confirmed. |
| 70 | MATCH | [Li2025] Fig 6 is on p. 12. Confirmed. |
| 71 | MATCH | [FCCReport2025] Fig 36 is on p. 41. Confirmed. |
| 72 | MISSING (page) | **Fig 42 is on FCC report p. 47, not p. 51.** Recurring page error. |
| 73 | MATCH | [Li2025] Tbl 1 confirmed (p. 16, but strategy cites no page in §10). |
| 74 | MISMATCH (page) | **Tbl 12 and Tbl 13 are on FCC report page 48, not page 47.** Page off by 1. |
| 75 | MATCH | [Li2025] §7 p. 17: ±0.68% statistical for muon channel. Confirmed. |
| 76 | MATCH | [Li2025] Tbl 2 p. 18. Confirmed. |
| 77 | MATCH | Same as #59. |
| 78 | MATCH | Internal methodology reference, not paper. Out of scope. |
| 79 | MATCH | [FCCReport2025] §7 starts on p. 55 — confirmed. The "25% less performant" / "1.25 factor for electron tracks" appears on Li2025 p. 6 and FCC report §7 p. 55 ("'only' 25 % less performant than the one from muons"). [Li2025] Tbl 1 p. 16 lists Z(ee)H = ±0.81%. Both confirmed. |
| 80 | MATCH | [Li2025] §5.2 p. 13–14 describes hadronic 2D fit (m_jj, m_recoil). Confirmed. |

### Summary of verdicts

| Verdict | Count | % |
|---|---|---|
| MATCH (verbatim or correctly paraphrased) | 65 | 81% |
| MATCH-with-deviation (minor formatting/wording) | 5 | 6% |
| AMBIGUOUS (claim plausible but cited page doesn't fully support) | 4 | 5% |
| MISSING (page number wrong, claim still findable nearby) | 5 | 6% |
| FABRICATED (claim or value not present at cited location) | 1 | 1% |

The **single fabrication** is the recurring "Fig 42 page 51" attribution
(actual location p. 47), reused across at least **9 places** in STRATEGY.md
(§3.1 line 161; §3.2 line 205; §3.3 line 232; §3.3 line 256; §8.3 line 683;
§8.3 line 685 implicitly; §8.4 line 763; §10 line 979; §10 line 999/1039).
This is a single sourcing error duplicated, not nine independent fabrications;
nonetheless it is **Category A** because it propagates throughout the analysis.

The **second numeric error** is the Rare yield in §4.3 (line 339-345): the
3.5×10³ value is the **post**-cosθ_miss Rare yield, not the pre-cosθ_miss
yield. Pre-cosθ_miss Rare is 1.43×10⁵ per Tbl 3 row "120 < m_recoil < 140 GeV".
This is a **Category A** numeric error.

The **third numeric error** is the H → ss bias in §9 (line 935): strategy
gives -0.01 but [FCCReport2025] Tbl 12 p. 48 has +0.00 for the Z(μμ)H 5%
column. Note the [Li2025] Tbl 2 p. 18 has -0.01 for the same entry. The
strategy attributes the figures to the FCC report (line 933: "Reference
results ([FCCReport2025] Table 12 p. 47, μμ at 240 GeV with 5% perturbation):")
but the values it lists actually come from Li2025 Tbl 2. **Category A:**
either citation source is wrong, or the listed value (ss=-0.01) is wrong
relative to the cited table. The fix is to either (a) re-cite [Li2025] Tbl 2
p. 18, or (b) change the value to +0.00 for ss. The two reference papers
disagree at the 0.01 level on bb, ss, gg, μμ, ττ — strategy mixes them.

The **fourth numeric error** is "FCC-ee Z-pole calibration uncertainty
~0.005% statistical" in §8.3 (line 685) and §8.5 (line 817), attributed to
[FCCReport2025] §6.4 p. 53. The page derivation gives 0.11 MeV / 90 GeV = 10⁻⁶
(= 0.0001%), not 0.005%. **Category A:** the cited page does not contain
0.005%; the magnitude is also off by ~50× from what's there. Either the
strategy meant a different uncertainty source (the FCC-ee Z-mass projected
precision is ~3 keV, again not 0.005%), or the number is fabricated.
**MISSING.**

The **fifth set of page errors** are off-by-one to off-by-two:

- Tbl 2 (FCC report) — strategy says p. 11, actual p. 10
- Fig 33-34 (FCC report) — strategy says pp. 38-39, actual p. 40
- Fig 15 (FCC report) — strategy says p. 14, actual p. 15
- Tbl 12 (FCC report) — strategy says p. 47, actual p. 48
- Tbl 13 (FCC report) — strategy says p. 47, actual p. 48

These are individually low-impact ("MATCH but page off") but the **systematic
pattern** indicates the strategy author was working from approximate page
recall rather than verifying each citation. **Category B** as a pattern.

---

## Section 3 — Uncited or under-cited quantitative claims (sweep)

Per project CLAUDE.md "Numeric Constants: Never From Memory", every
quantitative claim must have a source. I sweep STRATEGY.md for numbers
without citations.

| # | Section / line | Quantity | Citation status | Verdict |
|---|---|---|---|---|
| U1 | §3.2 line 205-211 | Pre-fit decomposition: BES 0.094778; √s 0.001332; muon 0.000068; e 0.000095; combined 0.094788 | Cited "FCC report Fig 42 (page 51)" — page wrong but value cited | OK (page-fix) |
| U2 | §6.3 line 467 | XGBoost hyperparameters (n_estimators=350 etc.) | Cited [FCCReport2025] Tbl 9 p. 37 | OK |
| U3 | §6.1 line 421 | A=0.6, B=0.4 in χ² | Cited "[Li2025] §4.1 p. 6" implicitly via paper Eq. 4.1 | OK |
| U4 | §6.3 line 478 | BDT threshold 0.83 | Cited [Li2025] §5.2 (no page given but confirmed at p. 14) | OK |
| U5 | §7.1 line 549 | 50 × 1 GeV bins | Strategy correctly notes this is **unsourced** and converts to a Phase 3 audit | OK |
| U6 | §8.1 row "MC efficiency" line 656 | "FCC-ee Z-pole" tag-and-probe ~0.1% per muon | **No citation.** This is a self-imposed envelope. | Cat B: tighten with a Tag-and-probe reference, or document as "self-imposed". |
| U7 | §8.3 row "Muon resolution" line 685 | "±10% relative on σ(p)/p = 0.15%" | The 0.15% is sourced (#13). The ±10% envelope is self-imposed. Strategy says "covering the IDEA Z-pole calibration uncertainty (~0.005% statistical, [FCCReport2025] §6.4 p. 53)" — **0.005% is NOT on p. 53**. | Cat A (see #53 above). |
| U8 | §8.5 line 808-813 | "FSR per-event uncertainties at the 0.01–0.05% level on lepton energies … LEP Electroweak Working Group's recoil-class systematics" | **No paper cited.** Vague reference to "LEP Electroweak Working Group". | Cat B: must add specific LEP reference (e.g., LEP-EWWG report) before Phase 4a or document as self-imposed envelope. |
| U9 | §8.3.1 line 707 | "RACOONWW [Denner-Dittmaier 2000]; cross-checked vs MoMEMta/MCFM in FCC-ee benchmarking [FCC-Phys-Vol2 §3.3]" | Strategy admits at line 712 the bibtex entries will be added at Phase 4a. The Denner-Dittmaier and FCC-Phys-Vol2 references are not in any references.bib file (no such file exists yet). | Cat B (acceptable Phase 1; binding for Phase 4a) |
| U10 | §8.3.1 line 708 | "Denner-Dittmaier ZZ NLO" | Same as U9 | Cat B (deferred to Phase 4a) |
| U11 | §8.5 line 800-804 | KKMC↔WHIZARD percent-level / 10⁻³ level | Cited §6.2.2 p. 52 — confirmed but quantification ambiguous | AMBIGUOUS (#49, #56, #61) |
| U12 | §13 line 1218 | "the analysis statistical uncertainty 1.5%" implicit in stretch test | Self-imposed ratio (2× of 0.68%); arithmetic from cited 0.68%, OK | OK |
| U13 | §11.2 [D5] line 1124 | LUMI = 1.08 × 10⁷ pb⁻¹ = 10.8 ab⁻¹ | Cited [Li2025] §3.1 p. 4. | OK |
| U14 | §11.2 [D2] line 1112 | "+0.015f" crossing-angle value | Cited via "pitfall #1" in prompt; the 0.015 rad value is the FCC-ee design crossing angle. **No paper citation given, only "pitfall #1"**. | Cat C: pitfall #1 paraphrases the FCC CDR; could be tightened with FCC CDR §2.X reference |
| U15 | §1.1 line 38 | "Delphes IDEA fast simulation throughout" | Cited [Li2025] §3.2 p. 5 (#3). | OK |
| U16 | §3.2 line 218 | "1% Gaussian per-process priors" | Cited [Li2025] §5.2 p. 14, [FCCReport2025] §5.2 p. 43 (#46) | OK |
| U17 | §10 F2 caption draft (line 1014) | "σ ≈ 1 GeV [Z peak]" detector-resolution claim | **No citation.** This is a target value for the Phase 3 sanity check. | Cat C — would benefit from [Li2025] / [FCCReport2025] Fig A1 reference |

**Total uncited/under-cited quantitative claims:** 17 items. Of those:
- 2 are Cat A (U7 = 0.005% calibration claim not at cited page)
- 5 are Cat B (U6, U8, U9, U10, U11 — references missing or ambiguous)
- 3 are Cat C minor
- 7 are OK / properly cited

Note U7 is the third instance of the "0.005%" fabrication and is folded
into the same Cat A finding as #53/#63 above.

---

## Section 4 — Internal label consistency (STRATEGY.md ↔ COMMITMENTS.md)

I cross-checked every [A]/[L]/[D] label. Summary:

| Label | Strategy §11 | COMMITMENTS.md | Body refs (strategy) | Verdict |
|---|---|---|---|---|
| [A1] | §11.1 line 1078-1085 — CLD samples not produced for backgrounds | line 9-12 | §1, §3, §11.1, §11.2 D7-up, §13 | **MATCH** |
| [A2] | §11.1 line 1086-1104 — dual-chain abandonment | line 13-23 | §1.1, §11.1, §11.2 D7-up, §13, §14 row | **MATCH** |
| [D1] | §11.2 line 1108-1110 — Delphes winter2023 IDEA backgrounds | line 26-27 | §4.2 row, §14 row | **MATCH** |
| [D2] | §11.2 line 1111-1113 — unBoostCrossingAngle +0.015f | line 28-30 | §5 table row, §14 row | **MATCH** |
| [D3] | §11.2 line 1114-1115 — p-sort after resonance builder | line 31-32 | §5 table row, §6.1 step 5, §14 row | **MATCH** |
| [D4] | §11.2 line 1116-1123 — MUON_SCALE_REL = 1×10⁻⁵ + sensitivity scan | line 33-38 | §5 row, §8.3, §8.4, §14 row | **MATCH** |
| [D5] | §11.2 line 1124 — LUMI = 1.08×10⁷ pb⁻¹ | line 39 | §1, §4.1, §14 row | **MATCH** |
| [D6] | §11.2 line 1125-1126 — no cosθ_miss | line 40-41 | §5 table row, §6.1, §14 row, §11.3 [L3] | **MATCH** |
| [D7-up] | §11.2 line 1127-1137 — CLD signal stretch | line 42-46 | §1.1, §13 | **MATCH** (correctly relabeled from [D7] in both files) |
| [D8] | §11.2 line 1138-1149 — pyhf binned likelihood + Combine cross-check | line 47-57 | §3.3, §7.1, §7.2, §14 row, §8.1 row | **MATCH** |
| [D9] | §11.2 line 1150-1152 — bias-test 5% | line 58-60 | §1, §2.2, §6.5, §9, §14 row, §8.7 row | **MATCH** |
| [D10] | §11.2 line 1153-1160 — toy plan 1000 toys | line 61-64 | (only §11.2 and §13 indirectly) | **MATCH** |
| [L1] | §11.3 line 1164-1174 — μμ-only single channel | line 67-68 | §1, §3.2, §13, §14 row | **MATCH** (extended note in strategy line 1166-1174 not echoed in COMMITMENTS, which is OK — COMMITMENTS gives the binding constraint, strategy gives the rationale) |
| [L2] | §11.3 line 1175-1176 — borrowed-Delphes detector syst | line 69-70 | §3.3, §8.2, §8.6, §14 row | **MATCH** |
| [L3] | §11.3 line 1177-1181 — no cosθ_miss → weaker S/B | line 71-72 | §6.1, §14 row | **MATCH** |

**No new [A]/[L]/[D] labels are mentioned in STRATEGY that are missing
from COMMITMENTS.md.** Every label defined once with unique ID.

**Iteration-1 fixer claims (per task prompt):**
- "new [A2]" — verified ([A2] formalizes dual-chain abandonment, correctly
  relabeled from prior [D7]'s implicit constraint)
- "split [D7]" — verified ([D7-up] now upgrade-only; the constraint side moved
  to [A2]). Both files consistently call it [D7-up] (not just [D7]).

**Pass / consistency: yes.** Lockstep is preserved. The labelling is
coherent across both files; renaming [D7] → [D7-up] and adding [A2] is
reflected in both files.

**Minor observation (Cat C):** [D10] is mentioned by name only in §11.2
and §13 — the toy plan should also be referenced from §7.2 ("Phase 4b
toy scan") to make the 1000-toy commitment visible from where toys are
discussed. Not a blocker.

---

## Section 5 — Findings classification

### Category A (must resolve — block advancement)

**A.1 — "Fig 42 page 51" page is incorrect, propagated 9× through STRATEGY.md.**
Fig 42 actual location: FCC report **page 47**, not page 51. The numeric
values in Fig 42 (0.094778, 0.001332, 0.000068, 0.000095, 0.094788) are
correctly transcribed and verifiable on page 47. The page citation, however,
is consistently wrong throughout the strategy. Locations:

- §3.1 table cell (line 161): "Fig 42 p. 51"
- §3.2 (line 205): "FCC report Fig 42 (page 51)"
- §3.3 header (line 232): "Figure 42 (page 51, left panel; values read directly from the figure)"
- §3.3 verbatim quote header (line 256): "Fig 42 caption (page 45, with context for Fig 42 on page 51)"
- §8.3 row "√s" (line 683): "Fig 42 p. 51"
- §8.4 (line 763): "Fig 42 page 51"
- §10 F6 analogue (line 979): "Figure 42 (left) p. 51"
- §10 F6 caption (line 1039): "Fig 42 reference decomposition"

**Fix:** Replace "p. 51" with "p. 47" in all 8+ locations.

**A.2 — Pre-cosθ_miss Rare yield wrong by ~40×.** §4.3 line 340 says
"Rare = 3.5×10³ before cosθ_miss". Actual [FCCReport2025] Tbl 3 p. 19
shows Rare at the "120 < m_recoil < 140 GeV" row = **1.43×10⁵**, and at the
"|cosθ_miss| < 0.98" row = 3.52×10³. **Strategy has pre/post values swapped.**

The strategy continues with the (also-wrong) statement "after the cosθ_miss
cut these change to 4.5×10⁴, 2.2×10⁴, 2.94×10⁴, 0.04×10⁴, 4.82×10⁴
(essentially zeroing Rare and halving ZZ and Z/γ*)". The post-cut Rare
value 0.04×10⁴ = 4×10² is wrong (should be 3.52×10³ ≈ 0.35×10⁴), and the
"essentially zeroing Rare" interpretation is exaggerated. **Numerically
incorrect cutflow.** Fix by re-reading Tbl 3 row by row.

**A.3 — H → ss bias inconsistency between cited reference and listed value.**
§9 line 935 says ss = -0.01% but the cited source [FCCReport2025] Tbl 12 p. 47
(actual page 48) has ss = +0.00% in the Z(μμ)H 5% column. The -0.01% value
matches [Li2025] Tbl 2 p. 18, not the FCC report. The two reference papers
have *different* numbers (the FCC report and the published paper differ at
the ±0.01% level on bb, cc, ss, gg, μμ, ττ). The strategy author appears
to have copied numbers from one source and cited the other. **Fix:**
either change citation to "[Li2025] Tbl 2 p. 18" (matching the listed
values) or re-tabulate the values from [FCCReport2025] Tbl 12 p. 48.
Recommended: cite the [Li2025] paper version since it is published, not
internal.

**A.4 — "FCC-ee Z-pole calibration uncertainty ~0.005% statistical" not at cited page.**
§8.3 line 685 and §8.5 line 817 both cite "[FCCReport2025] §6.4 p. 53" for
"~0.005% statistical" muon-resolution / scale uncertainty. The actual
FCC report §6.4 p. 53 derivation gives "0.11 MeV / 90 GeV = 10⁻⁶" = 0.0001%
(= 1 ppm), not 0.005% (= 50 ppm). **The 0.005% number does not appear at
the cited page; it appears nowhere obvious in §6.4 or §6.3.** Either fabricated
or the strategy meant a different quantity (e.g., 0.005 GeV ≈ 5 MeV, which
relates to muon energy fluctuations near the Z mass). **Fix:** remove the
"~0.005%" claim or cite the actual derivation source. As written, this
violates the project CLAUDE.md "Numeric Constants: Never From Memory" rule.

### Category B (must fix before PASS — weakens the analysis)

**B.1 — Page-citation off-by-one pattern (5 cases).** Tbl 2 p. 11 → p. 10;
Tbl 12 p. 47 → p. 48; Tbl 13 p. 47 → p. 48; Fig 33-34 pp. 38-39 → p. 40;
Fig 15 p. 14 → p. 15. None individually invalidate a claim, but the
**pattern** indicates the strategy author was working from approximate
page recall. Fix by recompiling the page list from the PDFs.

**B.2 — "10⁻³ level" KKMC↔WHIZARD agreement is overstated.** §8.3.1 row
"Z/γ* → μμ" (line 709) and §8.5 (line 800-802) both cite §6.2.2 p. 52
for "10⁻³ level" agreement. Fig 46 on p. 52 shows ratios bounded by
~0.95-1.05 (i.e., percent-level), not 10⁻³ level. The text says "WHIZARD
is producing distributions statistically compatible with the KKMC ones,
therefore, the ISR treatment in WHIZARD can be considered accurate and
valid. A slight trend in the high p(μ+μ−) tail is observed, though within
statistical uncertainty." This is a qualitative consistency, not a
quantitative 10⁻³. **Fix:** soften to "statistically compatible at
percent level (Fig 46)" or remove the 10⁻³ characterization.

**B.3 — Tag-and-probe ~0.1% per muon envelope is uncited.** §8.1 row "Tag/
selection efficiency" (line 654). Either add a Z → μμ tag-and-probe
reference (FCC-ee Z-pole tag-and-probe study) or document as self-imposed
envelope to be tightened at Phase 4a.

**B.4 — FSR 0.01-0.05% LEP-EWWG reference is vague.** §8.5 line 808-813
cites "the LEP Electroweak Working Group's recoil-class systematics" without
naming the specific report. Fix by adding a specific reference (e.g.,
LEP-EWWG report or specific LEP analysis) or document as self-imposed.

**B.5 — RACOONWW / Denner-Dittmaier / FCC-Phys-Vol2 references deferred to Phase 4a.**
§8.3.1 (line 707-708, 712) explicitly defers BibTeX entries to Phase 4a.
This is acceptable for Phase 1 but binding for Phase 4a — flag for the
bibliography reviewer.

**B.6 — "222 MeV total" interpretation in §2.3 line 135.** [FCCReport2025] §6.1 p. 49
says "±0.185% per beam, or equivalently 222 MeV". 222 MeV is per beam
(0.185% × 120 GeV = 222 MeV); strategy describes it as "222 MeV total"
which is ambiguous. The combined uncertainty on √s is √2 × 222 ≈ 314 MeV
if beams are independent. **Fix:** change "= 222 MeV total" to "= 222 MeV
per beam" to match the source; the Fig 42 value (BES 1% = 0.094778%)
already accounts for the per-beam → total convolution implicitly.

### Category C (suggestions — fix before commit, no re-review)

**C.1 — Z(ν₁ν̄₁)H typo in §8.1 line 661.** Should be Z(ν⁺ν⁻)H or
Z(νν̄)H per [Li2025] §2 p. 4 which uses Z(ν⁺ν⁻)H. The "₁" subscript is
likely a copy-paste artefact.

**C.2 — [D10] missing cross-reference from §7.2.** Add "(see [D10])"
to §7.2 toy-scan paragraph (line 596-600).

**C.3 — F2 caption σ ≈ 1 GeV uncited.** §10 line 1014. Add Fig A1
reference for the Z peak detector resolution, or document as Phase 3
expected value.

**C.4 — "Per FCC §6.4" without explicit page number** at §3.3 row 8 (line 244).
Add "p. 49" pointer for clarity (the full §6 starts on p. 49 anyway).

---

## Section 6 — Verdict

**RESIDUAL.**

This is a deliberate audit-only review. The arbiter (separately) decides
whether to PASS. From a pure citation-discipline view:

- **4 Category A items** (A.1 the 9× Fig 42 page error; A.2 the cutflow
  Rare yield error; A.3 the H → ss bias mismatch; A.4 the 0.005% calibration
  fabrication).
- **6 Category B items** (B.1 the off-by-one page pattern; B.2 the 10⁻³
  level overstatement; B.3 the uncited tag-and-probe envelope; B.4 the
  vague LEP-EWWG reference; B.5 the deferred BibTeX commits; B.6 the
  per-beam vs total BES wording).
- **4 Category C items** (typo, missing cross-reference, two minor
  citation tightenings).

Per the project review protocol, the arbiter MUST NOT PASS while any
Category A item is unresolved. The strategy must be fixed for at least
A.1, A.2, A.3, A.4 before the next review iteration.

**Recommended fix dispatch:**

1. Single-pass page-number rebuild of all FCC-report citations against the
   PDF (fixes A.1 and B.1 in one pass).
2. Re-read [FCCReport2025] Tbl 3 p. 19 row by row and rewrite §4.3 cutflow
   paragraph (fixes A.2).
3. Decide between [Li2025] Tbl 2 p. 18 vs [FCCReport2025] Tbl 12 p. 48 as
   the canonical bias-test reference and re-cite consistently (fixes A.3).
4. Locate the source of "~0.005%" muon-resolution calibration uncertainty
   or remove the claim entirely (fixes A.4).
5. Soften the 10⁻³ language to "percent-level statistically compatible" (B.2).
6. Add tag-and-probe and LEP-EWWG references or document as self-imposed
   envelopes (B.3, B.4).
7. Fix the "222 MeV total" wording to "222 MeV per beam" (B.6).

After these fixes, the strategy's citation discipline meets the project
"Numeric Constants: Never From Memory" rule. None of the Category A items
are physics-strategy issues — they are all citation-correctness issues
fixable inside the existing strategy without rerunning Phase 1.

**Audit ends.**
