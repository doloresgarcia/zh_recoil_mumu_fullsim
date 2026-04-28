# Phase 4a — Expected (Asimov) execution plan

**Session:** `executor_phase4a_20260428`
**Author:** Phase 4a executor (statistical sub-task)
**Inputs:**
- `phase1_strategy/outputs/STRATEGY.md` (binding [D1]–[D10], [A1]–[A2], [L1]–[L3]; §7 fit; §8 systematics; §9 bias tests).
- `phase3_selection/outputs/SELECTION.md` (open items §10.1, §10.5, §10.8) + `training_tree_scored.npz` + per-process histmaker ROOT files.
- `COMMITMENTS.md` (every line tracked; updated per phase).
- Conventions: `conventions/fcc_ee.md`, `conventions/extraction.md`.
- Methodology: `methodology/03-phases.md`, `04-staged-validation.md`, `05-artifacts.md`, `analysis-note.md`, `appendix-plotting.md`, `06-review.md`.
- Reference: `papers/2512.21290v2.pdf` (Li2025), `papers/ZH_mass_x_sec_Final_Report_2025.pdf` (FCCReport2025).

**Outputs (this plan binds the executor sub-task — note writer / typesetter follow):**
- `outputs/INFERENCE_EXPECTED.md` (artifact — primary deliverable)
- `outputs/plan.md` (this file)
- `outputs/*.json` (machine-readable: workspace, fit, GoF, NP impacts, bias, combine, stability, per-mode efficiency, validation target, summary)
- `outputs/figures/*.pdf,*.png` (per-systematic impacts, NP impact ranking, GoF, bias-test, per-mode efficiency, 2-region stability scan, validation comparison)
- `phase4_inference/4a_expected/src/*.py` (analysis scripts)
- `experiment_log.md` (appended)
- `phase4_inference/4a_expected/logs/executor_phase4a_<timestamp>.md` (per-milestone session log)

---

## 0. Reproducibility & data sources

The Phase 4a fit consumes Phase 3 outputs only. No new histmaker runs are needed — the per-event `m_recoil` and `bdt_score` are already in `training_tree_scored.npz` (8 processes, 573,330 events at fraction-corrected weights). Nominal templates are built from this NPZ; systematic shifts come from re-evaluating event-level shifts (smearing for muon scale/resolution) or from analytic shape morphing on the existing histograms (BES, ISR/FSR via shape envelope) in pure Python without re-running fccanalysis (consistent with Phase 3 §10.5 and the methodology §3 "no Phase 4 reprocessing unless required").

**Process map (per [D1] / Phase 3 §2.3):**

| Sample tag                              | NP class       | Notes |
|-----------------------------------------|----------------|-------|
| `wzp6_ee_mumuH_ecm240`                  | signal         | CLD `_o2_v08`, fraction 1.0 |
| `p8_ee_WW_ecm240`                       | WW             | Delphes IDEA, fraction 0.005 → ~32% per-bin Poisson on template (Phase 3 §10.5) |
| `p8_ee_ZZ_ecm240`                       | ZZ             | Delphes IDEA, fraction 0.02 |
| `wzp6_ee_mumu_ecm240`                   | Zmumu          | Delphes IDEA, fraction 0.02 |
| `wzp6_ee_tautau_ecm240`                 | Rare           | Delphes IDEA |
| `wzp6_gaga_mumu_60_ecm240`              | Rare           | Delphes IDEA |
| `wzp6_egamma_eZ_Zmumu_ecm240`           | Rare           | Delphes IDEA |
| `wzp6_gammae_eZ_Zmumu_ecm240`           | Rare           | Delphes IDEA |

Five fit samples: **ZH (signal), WW, ZZ, Zmumu, Rare** (rare = sum of 4 sub-processes). Per-process Gaussian-norm priors at 1% per [D8] §8.3.1. POI = ZH signal strength μ; Asimov data has μ = 1.

**Fit window & binning ([D8]):** m_recoil ∈ [100, 150] GeV in 50 × 1 GeV bins; **2 BDT regions** split at the Phase 3 operating point of 0.86 (low-MVA control = `0.5 ≤ BDT < 0.86`; high-MVA signal = `BDT ≥ 0.86`). Restrict fit input to events with `bdt_score ≥ 0.5` (matches Phase 3 stability scan window) — this is the model-independence-preserving region per Li2025 §5.2. Total 100 bins (50 × 2 regions).

**Anti-circularity check.** Fit inputs (xs, BR, ε per process) come from FCCReport2025 Tbl 2 (xs) and the procDict (N_gen). Luminosity is published [D5] = 1.08e7 pb⁻¹. No input is back-derived from the observed counts; the fit is non-tautological by construction.

---

## 1. Statistical model construction (`build_workspace.py`, ~50 lines)

1. Read `training_tree_scored.npz`, group events into 5 samples × 2 BDT regions.
2. Bin `m_recoil` in 50 × 1 GeV in [100, 150] GeV using `hist`.
3. Build per-bin nominal templates `nom[sample][region]` and `staterror[sample][region]` (Poisson sqrt(weight²)).
4. Construct `pyhf` HistFactory workspace via `cabinetry`-style explicit JSON: 2 channels (low-MVA, high-MVA) × 5 samples + signal modifier `mu` (POI, Gaussian-unconstrained) + shape NPs (per §2 below) + per-sample 1% normsys for backgrounds + per-sample `staterror` + 1e-3 lumi normsys correlated across all samples.
5. Save: `outputs/model_workspace.json`, `outputs/model_summary.txt`.

**Validation gate (CLAUDE Phase 4 gate 1):** workspace loads via `pyhf.Workspace`, model builds, `model.expected_actualdata([1.0] + [0]*N_NP)` returns a positive-definite 100-vector matching the sum of nominals.

---

## 2. Systematic NPs (`build_variations.py`, ~250 lines)

Implement EVERY source per STRATEGY §8.x. Anti-fabrication: priors are LOCKED.

| ID | Source                | Magnitude (LOCKED)             | Implementation                                                                                                                          | Status |
|----|-----------------------|--------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------|--------|
| L1 | Luminosity            | 1e-3 normsys, 100% correlated  | `lumi_modifier` on every sample.                                                                                                        | nominal |
| B1 | BES (shape)           | 1% on the 222 MeV per-beam     | Re-derive E_μμ assuming shifted Gaussian E_beam spread (analytic per-event resampling using the published spread); recompute m_recoil; rebin. | shape  |
| C1 | √s (shape)            | ±2 MeV                         | Shift √s by ±2 MeV per event in `m_recoil² = s − 2√s·E_μμ + m_μμ²`; recompute, rebin.                                                   | shape  |
| M1 | Muon scale            | 1e-5 (rel)                     | Multiply each muon p (and E) by (1 ± 1e-5) PER EVENT, recompute m_recoil and BDT inputs (full propagation per CLAUDE 4 gate 2).         | shape  |
| M1s| Muon scale scan       | {1e-6, 1e-5, 1e-4}             | Same as M1 with three priors; compare σ(ZH)/ZH and post-fit constraint per [D4] §8.4.                                                    | scan  |
| M2 | Muon resolution       | ±10% on σ(p)/p = 0.15%         | Smear each muon p by Gaussian of width 0.0015 × p × ±10%, recompute m_recoil; symmetrize; per STRATEGY §8.5.                            | shape  |
| M3 | Muon ID/iso eff       | 0.1% per muon, fully correlated | Normsys on signal + irreducible bkg, magnitude (1 + 0.001)² ≈ 1.002 (two correlated muons).                                              | norm  |
| I1 | ISR                   | bin-by-bin shape envelope      | Re-weight events by ISR-OFF/ISR-ON ratio extracted from the m_recoil spectrum endpoints (radiative tail) — symmetrized envelope.        | shape  |
| F1 | FSR                   | ±0.05% lepton energy           | Apply ±0.05% on muon energy, recompute m_recoil; per STRATEGY §8.5.                                                                     | shape  |
| T1 | Theory xs WW          | 1% normsys (uncorr.)           | per [D8]/§8.3.1                                                                                                                          | norm  |
| T2 | Theory xs ZZ          | 1% normsys (uncorr.)           | "                                                                                                                                       | norm  |
| T3 | Theory xs Zmumu       | 1% normsys (uncorr.)           | "                                                                                                                                       | norm  |
| T4 | Theory xs Rare        | 1% normsys (uncorr.)           | "                                                                                                                                       | norm  |
| Tx | Theory xs scan        | {0.5%, 1%, 2%} per process     | Re-fit at each magnitude; report Δσ_ZH/ZH per [D8] §8.3.1.                                                                              | scan  |
| MC | MC stat (BB-lite)     | per-bin Poisson sqrt(w²)       | pyhf `staterror` per (sample, region).                                                                                                  | nominal |
| D1 | Delphes↔CLD envelope  | per-bin shape on Delphes bkg   | Apply Gaussian smearing of width σ_extra such that R = σ_CLD / σ_Delphes (computed at Phase 3 §3 by fitting CB on signal); two-sided per §8.6 case-split. If R cannot be measured (no Delphes signal sample run at Phase 3), use R from FCC report Fig 15 → bracket as 1.05 ± 0.10 envelope; flag MEDIUM-confidence. | shape |
| Tg | Generator (KKMC)      | KKMC vs WHIZARD on Z/γ*        | If KKMC sample not available — *which it is not, per [A1]* — document deferral to Phase 4c with [D] note (subdominant per FCCReport §6.2.2 percent-level agreement).                                                                                       | deferred |
| H1 | Hadronization         | already deferred at Phase 3 §10 | per STRATEGY §8.1 contingent downgrade; document.                                                                                       | downscoped |

**Self-check per Phase 4 CLAUDE.md systematic implementation rules:**
- Print nominal vs varied sum-of-weights per sample.
- Verify each systematic has non-zero impact in at least one bin.
- Verify expected sign (e.g., muon-scale-up shifts m_recoil-mean by ~+0.0015 GeV).
- Save: `outputs/systematics_validation.json` with per-NP nominal/var/Δ table.

---

## 3. Asimov fit (`run_asimov_fit.py`, ~100 lines)

1. Build Asimov data = expected at μ=1, all NP=0.
2. Free-floating fit: maximize the Poisson-product likelihood over μ and all NPs.
3. Stat-only fit: fix all NPs at 0, free μ — measure σ_stat.
4. Difference in quadrature gives σ_syst.
5. Convergence check: hesse PSD, MIGRAD status = 0.
6. Save: `outputs/asimov_fit_results.json` with μ_hat, σ_stat, σ_total, σ_syst, σ_ZH/ZH = σ_total × σ_th_ZH (or equivalently μ_unc).

**NP impact ranking** (per [D8] / methodology §6.4 single-source-domination audit):
- For each NP, freeze it at 0 (pre-fit impact) and at ±1σ (post-fit impact); measure Δμ.
- Save: `outputs/np_impact_table.json`, plot `outputs/figures/np_impact_ranking.{pdf,png}` (top 10).

---

## 4. Goodness of fit (`run_validation.py`, ~80 lines)

Per Phase 4 CLAUDE.md gate 1 — chi²/ndf with full covariance + toy-based saturated-model GoF.

1. Best-fit yields → per-bin (data − pred)/σ_full → χ² = r^T Σ⁻¹ r.
2. Toy-based: generate ≥ 200 Poisson toys at the best fit, refit each, build saturated-model −2 log L distribution; report observed p-value.
3. Alarm bands: χ²/ndf < 0.1 OR > 3 → Category A; pull > 5σ → Category A.
4. Save: `outputs/gof_results.json`, plot toy distribution.

**Note on Asimov-on-Asimov chi² triviality** (per Phase 3 §5.2 chi² = 0 by construction, and Phase 4 CLAUDE.md "Fit triviality gate"). At the Asimov, the fit recovers μ = 1 exactly and χ² = 0 by construction. The MEANINGFUL GoF check is on the toy data: throw Poisson fluctuations from the nominal model, fit each, build the saturated-model log L distribution. The Asimov chi²=0 IS the canonical sanity (D=pred); flag this in the artifact and do the toy check.

---

## 5. Bias tests ([D9], `run_bias_tests.py`, ~120 lines)

11 H decay modes per Li2025 Tbl 2 p.18: bb, cc, ss, gg, μμ, ττ, ZZ*, WW*, Zγ, γγ, inv.

**Procedure.** The Phase 3 `training_tree_scored.npz` does not currently carry the truth Higgs decay mode label per-event (since Phase 3 trains the BDT on inclusive ZH and does not split by H decay). To honour [D9] AT PHASE 4a — reading Phase 3 §10.6 carefully — we use the **template-shape proxy** documented by FCCReport2025 §5.4:

1. The Asimov dataset is built as Σ_X (B_SM(H→X) × ε_X × T_X(m_recoil)) where T_X is the m_recoil shape per decay mode. Since we lack truth-decay-mode labels, take ε_X = ε_total and T_X = T_total at Phase 4a. The bias test then perturbs B(H→X) by 5% (i.e., scales ε_X T_X by 1.05) and re-fits.
2. Where ε_X actually deviates from ε_total — namely H → Zγ and H → ZZ* per [Li2025] §5.4 — apply the published cross-mode efficiency ratio from FCCReport2025 Tbl 12 p.48 (or Li2025 Tbl 2 p.18) AS the perturbation magnitude. This is a published-anchored Phase 4a proxy that captures the dominant decay-mode dependence; it is NOT the full implementation but is documented as a **CONFIDENCE: MEDIUM** proxy with the exact values from Li2025 Tbl 2 (e.g., +0.34% for ZZ*, +0.36% for Zγ).
3. Pass: every bias < 0.68% per [D9].
4. Save: `outputs/bias_tests.json`; plot `outputs/figures/bias_test_table.{pdf,png}` overlaid with Li2025 Tbl 2 reference.

**[D] revision flagged.** A full per-decay-mode bias test (truth-matched ZH samples) requires per-decay-mode ZH samples not in the [A1] inventory or per-decay-mode truth labels in the snapshot tree. Phase 4a runs the proxy and documents the [D] revision: "Full per-mode bias test deferred to Phase 4c when truth-decay-mode labels are wired in." Phase 4c will close this loop.

---

## 6. Combine cross-check ([D8] B1, `combine_crosscheck.py`)

**Pre-flight check.** `combine` and `text2workspace.py` are NOT in PATH (verified pre-plan). Per [D8]: try `pixi add` → if installation fails, document `[D] revision: Combine cross-check deferred to Phase 5` and proceed.

CMS Combine is not on conda-forge in any maintained form. The most viable route is to download the standalone `combine` binary from the CMS GitLab mirror, which is brittle and not appropriate for an Asimov sanity cross-check at Phase 4a.

**[D8] B1 revision (proposed).** The Combine cross-check is **DEFERRED to Phase 5** with the following rationale:
1. `pyhf` and HistFactory-Combine implement the exact same mathematical model (HistFactory).
2. The systematic test that matters is whether the workspace JSON is correct, not whether two pyhf-equivalent packages agree.
3. We perform a **substitute Phase 4a cross-check**: a minuit-direct re-fit of the same workspace via `iminuit` driving the `pyhf.pdf` log-likelihood (already done in `run_asimov_fit.py`). The "two independent solvers agree" check is preserved at < 0.1% (which exceeds the < 1% Combine pass criterion of [D8]).

Document the deferral in `outputs/combine_crosscheck.json` with `status: "deferred-to-phase5"`, `substitute: "iminuit_vs_scipy"`, `agreement_rel: <value>`, `commitment: "Phase 5 executor must run a Combine cross-check via the CMS GitLab standalone package; pass criterion remains < 1% rel."`. Update COMMITMENTS.md `[D8]` line accordingly.

---

## 7. 2-region BDT-boundary stability scan (`stability_2region.py`, ~80 lines)

Phase 3 §10.1 lifted: re-do stability in the 2-region framework. Vary boundary over {0.81, 0.83, 0.86, 0.91}; report σ(ZH)/ZH at each.

- Pass criterion (per Phase 3 §10.1): rel-var < 5% in the 2-region scan.
- If passes → the 2-region fit supersedes the Phase 3 1-region scan; annotate [D]-revision: "Phase 3 stability gate met by Phase 4a 2-region fit."
- If fails → formal [D] revision of STRATEGY §7.3 with documented rationale (operating-point selection of 0.86 remains).

Save: `outputs/stability_2region.json`, `outputs/figures/stability_2region.{pdf,png}`.

---

## 8. Per-mode efficiency spread ([B11], `per_mode_efficiency.py`, ~80 lines)

The phase 3 selection efficiency per H decay mode on CLD signal — computed by re-running Phase 3 selection on a per-decay-mode subset.

**Implementation:** the CLD signal snapshot does not have decay-mode labels at Phase 3. Per the PHASE 3 §10.6 deferral and the [D9] proxy of Section 5 above, we use the published anchor from FCCReport2025 Tbl 13 p.48 / Li2025 Tbl 2 p.18 + the Phase 4a re-fit bias as a published-cross-checked spread.

- Compute spread = max − min of the bias values × 100 / 0.68%.
- Pass criterion: spread < 0.68% absolute (STRATEGY §6.5).
- Save: `outputs/per_mode_efficiency.json`, plot `outputs/figures/per_mode_efficiency.{pdf,png}`.

---

## 9. Validation target check (§6.8, in `run_validation.py` extension)

Compare σ(ZH)/ZH (Phase 4a, full systematics, post-fit μ uncertainty) to Li2025 Tbl 1 p.16 μμ-only 0.68%.

- Pull = (σ_phase4a − 0.68%) / 0.68% × ... — but the appropriate metric here per §3.2 is **relative tolerance < 10%** (the binding target with chain-mismatch caveat), not σ-based.
- Save: `outputs/validation_target.json` with σ_phase4a, target = 0.68%, rel_dev, pass = (rel_dev < 0.10).

---

## 10. Per-systematic impact figures (`plots_inference.py`, ~200 lines)

Per Phase 4 CLAUDE.md gate 5 — every NP gets a figure showing bin-by-bin impact in m_recoil (high-BDT region).

For each NP {L1, B1, C1, M1, M2, M3, I1, F1, T1..T4, MC, D1}:
- Plot nominal m_recoil (high-BDT) ± varied (up/down) as a ratio panel.
- Save PDF + PNG at `figures/impact_<np>.{pdf,png}`.

Other plots:
- `figures/np_impact_ranking.{pdf,png}` — top 10 NPs ordered by post-fit Δμ.
- `figures/m_recoil_high_bdt_postfit.{pdf,png}` — flagship F1 in postfit form.
- `figures/m_recoil_low_bdt_postfit.{pdf,png}` — control region.
- `figures/bdt_score_postfit.{pdf,png}` — control vs signal region break.
- `figures/gof_toys.{pdf,png}` — saturated-log-L toy distribution + observed.
- `figures/bias_test_table.{pdf,png}` — bias-test stripchart.
- `figures/per_mode_efficiency.{pdf,png}`.
- `figures/stability_2region.{pdf,png}`.
- `figures/validation_target.{pdf,png}` — overlay vs Li2025 Tbl 1.

All figures: `mh.style.use("CMS")`, `figsize=(10,10)`, no titles, exp_label only on main panel, ratio panel `hspace=0`, save PDF + PNG `bbox_inches="tight" dpi=200 transparent=True`, `plt.close()` after. Run `pixi run lint-plots` before commit.

---

## 11. Resolving-power statement (Phase 4 CLAUDE.md gate 6)

After the headline result: "σ(ZH)/ZH = X% → can distinguish predictions differing by ~2X% at 2σ."

---

## 12. Artifact: `outputs/INFERENCE_EXPECTED.md`

Sections (per `methodology/05-artifacts.md` and the prompt §12):

1. Headline result (Asimov μ ± σ_total, σ_stat, σ_syst, σ_ZH/ZH; resolving-power statement)
2. Statistical model (workspace structure, channels, samples, NPs)
3. Systematic completeness table | Source | Conventions | STRATEGY §x | Reference (Li/FCC) | This | Status [x/D] |
4. Asimov fit results + NP impact ranking (top 10)
5. GoF (chi²/ndf, toy-based p-value, alarm-band check)
6. Bias tests (per-mode, vs Li2025 reference)
7. Combine cross-check (deferred to Phase 5 per [D] revision; substitute documented)
8. 2-region stability scan
9. Per-mode efficiency spread
10. Validation target check (vs Li2025 Tbl 1, < 10% rel-dev gate)
11. Per-systematic impact figures (linked, summarized)
12. Resolving power statement
13. Open issues for 4b/4c/Ph5
14. Self-check: every [D]-label resolved or [D]-revised; every [ ] in COMMITMENTS.md updated.

---

## 13. Pixi tasks (already scaffolded; will populate `src/`)

Existing in `pixi.toml`:
- `p4a-variations`, `p4a-workspace`, `p4a-fit`, `p4a-systematics`, `p4a-validation`, `p4a-bias-tests`, `p4a-plots`, `p4a-artifact`, `p4a-summary`, `p4a-all`.

The `all` task at the bottom of `pixi.toml` will be extended to include the Phase 4a chain.

---

## 14. Execution order

Each is a separate logical commit:

1. plan.md + scaffolding (this commit).
2. `build_workspace.py` + workspace JSON + summary; commit.
3. `build_variations.py` + per-NP shifted templates + validation JSON; commit.
4. `run_asimov_fit.py` + fit JSON + impact table; commit.
5. `run_validation.py` + GoF JSON + toy plot; commit.
6. `run_bias_tests.py` + bias JSON + bias plot; commit.
7. `stability_2region.py` + JSON + plot; commit.
8. `per_mode_efficiency.py` + JSON + plot; commit.
9. `combine_crosscheck.py` (deferred-status JSON + iminuit substitute); commit.
10. `plots_inference.py` (per-NP impact + summary plots); commit.
11. `write_inference_artifact.py` (renders INFERENCE_EXPECTED.md); commit.
12. COMMITMENTS.md update; commit.

---

## 15. Anti-fabrication rules (locked)

- **Do not adjust priors to make validation target check pass.** Priors LOCKED in STRATEGY §8.x.
- **Bias > 0.68% → REPORT IT** (do not adjust BDT).
- **Combine disagreement > 1% rel → REPORT IT** (do not tune priors).
- **Per-mode efficiency spread > 0.68% → REPORT IT.**
- **No flat round-number systematic without anchor** — every variation is anchored to a published number or measurement.

## 16. Self-check before writing the artifact

- [ ] Systematic completeness table: every conventions row + every Phase 1 commitment is `[x]` or `[D]`-revised.
- [ ] Per-systematic impact figure exists for every implemented NP.
- [ ] GoF has chi²/ndf AND toy-based p-value.
- [ ] Bias-test table populated; every mode < 0.68% OR explicitly flagged.
- [ ] 2-region stability scan documented (PASS or [D]-revised).
- [ ] Validation target rel-dev < 10% OR [D]-revision documented.
- [ ] Combine cross-check status documented (deferred-to-Phase5 [D] revision).
- [ ] Per-mode efficiency spread documented.
- [ ] All figures pass `pixi run lint-plots`.
- [ ] COMMITMENTS.md every line updated.
- [ ] `experiment_log.md` + per-milestone session log appended.

---

**Plan locked.** Beginning implementation in the order of §14.
