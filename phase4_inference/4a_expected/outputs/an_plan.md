# Analysis Note plan — Phase 4a v1

**Author:** Note Writer (session 2026-04-28)
**Target:** `outputs/ANALYSIS_NOTE_4a_v1.md` (pandoc-compatible markdown), `outputs/references.bib`
**Page-count target:** 50–100 rendered pages.

This plan enumerates the AN sections, figure inventory, results-table list, change-log entry, and sample tables BEFORE prose is written, per `agents/note_writer.md`.

---

## Section list (12 sections + Change Log + appendices)

| # | Section | Notes |
|---|---|---|
| – | Title page / Abstract | ~150 words; quotes σ_stat_data_only = 0.657% and σ_total = 3.060% with explicit framing of the difference |
| – | Change Log `{-}` | First content after TOC; initialization entry "Initial AN version (Phase 4a)" |
| 1 | Introduction | Physics motivation, observable definition, prior measurements (cross-experiment context: Yan PRD 2016, An CPC 2019, ALEPH/OPAL Higgs limit) |
| 2 | Data samples | Sample summary table, MC sample table per process, chain-mismatch caveat ([A2] / §1.1 STRATEGY), Delphes↔CLD envelope (§8.6) |
| 3 | Event selection | Full reconstruction recipe (CLD + Delphes shim), preselection cuts, BDT (9 inputs no cosθ_miss [D6], OP 0.86) |
| 4 | Corrections / unfolding | N/A for counting-style template-fit extraction; documents WHY per `conventions/extraction.md`. ~500 words |
| 5 | Statistical method | pyhf binned likelihood, m_recoil [100,150] in 50×1 GeV bins per [D8], 2 BDT regions, Asimov μ_ZH=1, displayed likelihood + propagation eqs |
| 6 | Systematic uncertainties | 4-part subsection per source × 9 implemented sources + 4 deferred sources |
| 7 | Cross-checks | Independent closure (Phase 3 50/50, pull 0.55σ), 2-region OP scan (FAIL 5% gate, lifted to 4c), Combine cross-check (deferred to 5), per-mode efficiency, bias tests |
| 8 | Results | Asimov-only at 4a — headline μ̂ ± σ_total / σ_stat / σ_stat_data_only / σ_syst, NP impact ranking, GoF, validation target check, resolving-power statement |
| 9 | Comparison to prior / theory | Compare to Li2025 Tbl 1 0.68% (chain-mismatch), pre-fit FCCReport2025 budget |
| 10 | Conclusions | Expected precision; observed results to follow in Phase 4c; concrete open Phase-4c items |
| 11 | Future directions | Concrete roadmap (electron channel, hadronic, MC stat fix) |
| 12 | Known limitations | 3-5 most significant open issues with quantitative impact and concrete fix plans |
| A | Appendix A — Sample inventory (full per-process detail) | Per-file inventory, chain breakdown, fractions |
| B | Appendix B — Per-NP impact table (full top 25) | All 13 physics NPs + dominant BB-lite |
| C | Appendix C — Machine-readable outputs | List of JSON files (asimov_fit_results.json …) |
| D | Appendix D — Limitation index | All [A], [L], [D] labels with one-line description, where introduced, impact, mitigation |
| E | Appendix E — Reproduction contract | pixi-task command sequence to re-derive every number |
| F | Appendix F — References | BibTeX `references.bib` |

---

## Figure inventory

Total figures available across phases 2–4a: **48 PDF files**. The note writer references **≥ 22** in the AN. Composition annotations (`<!-- COMPOSE: ... -->`) are inserted to direct the typesetter.

### From Phase 2 (exploration; 14 figures)

- F01 m_recoil unboost compare (PITFALL #1 verification) → §3 Event selection (verifies [D2])
- F02 p-sort diagnostic (PITFALL #2 verification) → §3 Event selection (verifies [D3])
- F03 m_recoil signal → Appendix A
- F04 m_mumu signal → Appendix A
- F05 p_Z signal → Appendix A
- F06 p_leading signal → Appendix A
- F07 p_subleading signal → Appendix A
- F08 cos_theta_miss signal → §3 Selection (diagnostic only, [D6])
- F09a m_mumu zoom + F09b m_recoil zoom → side-by-side in §3
- F10 m_recoil sig vs bkg, F11 m_mumu sig vs bkg, F12 p_Z sig vs bkg → 1×3 grid in §3
- F13 cos_theta_miss sig vs bkg → §3 (cost of [D6])
- F14 AUC ranking → §3 (motivates BDT)

### From Phase 3 (selection; 12 figures)

- P01 m_recoil stack (preselection) → §3 (FLAGSHIP F1 stand-in for 4a)
- P02 m_mumu stack → §3
- P03 p_Z stack → §3 (FLAGSHIP F3)
- P04 BDT score overlay → §3 (FLAGSHIP F4)
- P05 ROC curve → §3
- P06 BDT feature importance → §3
- P07 stability scan (1-region) → §7 Cross-checks
- P08 closure test → §7 Cross-checks
- P09a/b/c N-1 plots (m_mumu, p_Z, m_recoil) → §3 in 1×3 grid
- P10 cutflow waterfall → §3

### From Phase 4a (inference; 22 figures)

- np_impact_ranking → §8 Results (FLAGSHIP for headline)
- gof_toys → §8 Results
- bias_test_table → §7 Cross-checks
- per_mode_efficiency → §7 Cross-checks
- stability_2region → §7 Cross-checks (FAIL framing)
- validation_target → §8 Results
- m_recoil_postfit_high_mva, m_recoil_postfit_low_mva → §8 Results (postfit; FLAGSHIP)
- impact_lumi, impact_bes, impact_sqrts, impact_muon_scale, impact_muon_resolution, impact_mu_id_iso_eff, impact_isr, impact_fsr, impact_norm_WW, impact_norm_ZZ, impact_norm_Zmumu, impact_norm_Rare, impact_delphes_cld_env → 13 individual per-NP impact figures, mostly cited in §6 systematic subsections

### Composition annotations to insert

- F09a + F09b → `<!-- COMPOSE: side-by-side -->` (zoom panels)
- F10 + F11 + F12 → `<!-- COMPOSE: 1x3 grid -->`
- P09a + P09b + P09c → `<!-- COMPOSE: 1x3 grid -->`
- P04 + P05 + P06 → `<!-- COMPOSE: 1x3 grid -->` (BDT diagnostics triplet)
- np_impact_ranking + m_recoil_postfit_high_mva + m_recoil_postfit_low_mva → `<!-- FLAGSHIP -->`
- impact_lumi … impact_delphes_cld_env (13 per-NP) → `<!-- COMPOSE: 4x4 grid -->` in Appendix B (with one row blank)

---

## Results tables (≥ 5 needed; AN target ≥ 5)

1. **Sample summary** (1 row per process; xs, N_processed, N_expected at 10.8 ab⁻¹) — §2
2. **Cutflow** (per-process, weighted to L) + FCC-ref ratio — §3
3. **Systematic completeness vs conventions + reference analyses** — §6
4. **Systematic budget** (per-NP magnitude + impact on σ(ZH)/ZH) — §6
5. **NP impact ranking (top 10)** — §8
6. **Bias tests per-mode (Li2025 anchored)** — §7
7. **Per-mode efficiency spread** — §7
8. **2-region stability scan (4 boundaries)** — §7
9. **Sensitivity scans (per-process norm prior, muon-scale)** — §6
10. **Validation-target check (σ_stat_data_only vs Li2025)** — §8
11. **Limitation index** — Appendix D
12. **Reproduction contract** — Appendix E

---

## Change Log entry

```
# Change Log {-}

**Phase 4a v1 (2026-04-28)**
- Initial AN version. Asimov-expected results on the full systematic
  workspace at 10.8 ab⁻¹, μ_ZH = 1. Reports σ_stat_data_only = 0.657%
  (Phase-3-comparable, matches Li2025 Tbl 1 within 3.4% rel) and
  σ_total = 3.060% (inflated by MC stat noise from partial-fraction
  Delphes-borrowed backgrounds; Phase 3 §10.5 limitation lifted to
  Phase 4c).
- Locks the 13 physics NPs (lumi, bes, sqrts, muon_scale,
  muon_resolution, mu_id_iso_eff, isr, fsr, 4× per-process norm,
  delphes_cld_env) and the per-bin Barlow-Beeston-lite mcstat NPs
  per region.
- Reports first per-mode bias test (Li2025 Tbl 2 anchored fallback;
  truth-matched test deferred to Phase 4c).
- Records 4 deferred items: KKMC vs WHIZARD generator systematic
  (Phase 4c), Delphes↔CLD per-process envelope (Phase 4c),
  Combine cross-check (Phase 5), [D2] MC un-boost wiring on
  MCParticles (Phase 4c).
```

---

## Numerical sources (JSON-only-numbers rule)

Every numeric value enters the AN by reading from one of these JSON files (no transcribing from prose):

| JSON file | Contains | Used in AN |
|---|---|---|
| `asimov_fit_results.json` | μ̂, σ_total, σ_stat, σ_stat_data_only, σ_mcstat, σ_syst, MAP NP values | §5, §8 |
| `np_impact_table.json` | Per-NP Δμ_up, Δμ_dn, max|Δμ| | §6, §8 |
| `gof_results.json` | chi², chi²/ndf, saturated −2 log L, toy distribution, p-value, validation_target subdict | §5, §8 |
| `bias_tests.json` | Per-mode bias % with Li2025 reference + anchored | §7 |
| `per_mode_efficiency.json` | Per-mode efficiency drift, max abs, spread | §7 |
| `stability_2region.json` | 4 boundaries, μ̂, σ_μ, rel_var | §7 |
| `combine_crosscheck.json` | pyhf-MINUIT vs scipy substitute, deferral rationale | §7 |
| `sensitivity_scans.json` | Per-process norm scan, muon-scale scan | §6 |
| `systematics_validation.json` | Per-NP nominal/up/dn yields per sample | §6 |

---

## Reference / BibTeX plan (≥ 8 entries; ≥ 15 target for non-thin AN)

| Key | Description | Source |
|---|---|---|
| `Li2025` | arXiv:2512.21290v2 | papers/2512.21290v2.pdf (binding reference) |
| `FCCReport2025` | ZH mass × cross-section Final Report 2025 | papers/ZH_mass_x_sec_Final_Report_2025.pdf |
| `pyhf` | pyhf software | DOI; Heinrich, Feickert, Stark JOSS |
| `Cranmer2012` | HistFactory | CERN-OPEN-2012-016 |
| `Yan2016` | Higgs at e⁺e⁻, PRD 94 113002, arXiv:1604.07524 | published reference precursor |
| `An2019` | CEPC, CPC 43 043002, arXiv:1810.09037 | precursor measurement |
| `Benedikt2019` | IDEA design report (FCC-ee CDR Vol 2) | EPJ ST 228, 261 |
| `Whizard` | WHIZARD3 generator | EPJ C 71 1742 |
| `Pythia8` | PYTHIA 8 generator | Comp. Phys. Comm. 191, 159 |
| `KKMC` | KKMCee at FCC-ee | Jadach, Skrzypek et al. |
| `Denner2000` | RACOONWW, NLO EW WW | Comp. Phys. Comm. 153, 462 |
| `XGBoost` | XGBoost classifier | KDD 2016 |
| `EDM4hep` | EDM4hep / Key4hep | Hegner et al. |
| `Combine` | CMS HiggsAnalysis-CombinedLimit | CERN-CMS-NOTE-2011-005 |

(BibTeX titles use plain text, not LaTeX math, per project CLAUDE.md.)

---

## Self-check targets

- ≥ 8 display equations (likelihood, recoil mass, propagation, χ² pair, BDT, validation target, etc.)
- ≥ 22 figure references
- ≥ 8 table references
- 13 systematic subsections (one per implemented physics NP) — equals number in summary budget
- Every "consistent with" / "compatible with" instance has a quantitative chi²/pull/ratio nearby
- Corrections section: ≥ 500 words documenting the N/A rationale
- Each systematic subsection: ≥ 100 words

---

## Open issues for the typesetter

1. **Composition annotations** are present at every grouping point. Typesetter should merge the 13 per-NP impact PDFs into one 4×4 grid in Appendix B.
2. **Two σ values must not be conflated.** σ_stat_data_only (0.657%) is the Phase-3-comparable, paper-comparable headline; σ_total (3.060%) is the inflated full Phase 4a number. Both quoted side-by-side in abstract, §1, §8.
3. **NaN in NP impact table.** `fsr`, `muon_resolution`, and `delphes_cld_env` have NaN entries on one of the two ±1σ shifts (constraint violations on per-bin BB-lite). The AN reports the available side and uses `max_abs` as the magnitude — typesetter to render `+nan%` as `(asym)` or omit; we use Unicode `−` for negatives.
4. **No `\mathrm`** in captions / headers; Unicode `±`, `<`, `>`, `−`, `~` used outside math mode.
5. **No `@ref` cross-references inside `$...$`.** Verified at composition.
6. The **Stability fail** in §7 must be framed honestly with the FAIL verdict, the 9.28% number, and the Phase 4c [D] revision plan — typesetter must not soften the wording.
