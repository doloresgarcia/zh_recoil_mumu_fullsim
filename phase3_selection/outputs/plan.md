# Phase 3 Selection — Execution Plan

**Author:** Phase 3 executor (session 2026-04-28)
**Reads:** `agents/executor.md`, `prompt.md`, `phase3_selection/CLAUDE.md`,
`phase1_strategy/outputs/STRATEGY.md`, `COMMITMENTS.md`,
`phase2_exploration/outputs/EXPLORATION.md`, `conventions/fcc_ee.md`,
`conventions/extraction.md`, `methodology/03-phases.md` Phase 3.
**Output artifact:** `phase3_selection/outputs/SELECTION.md`

---

## 1. Binding inputs

From the orchestrator prompt, COMMITMENTS.md, and the strategy:

| Label | Decision | Implementation site |
|-------|----------|--------------------|
| [D1]  | Delphes winter2023 IDEA backgrounds with FCCAnalyses Delphes↔CLD aliasing shim, mass weight = 100% | `histmaker_cld.py` (CLD branch), `histmaker_delphes.py` (Delphes branch) |
| [D2]  | `unBoostCrossingAngle(PandoraPFOs, +0.015f)` (POSITIVE sign) and `unBoostCrossingAngleMC(MCParticles, +0.015f)` | CLD branch only |
| [D3]  | Sort chosen muon pair by &#124;p&#124; descending **after** `resonanceBuilder_mass_recoil` | both branches; muon1/muon2 only defined post-sort |
| [D4]  | `MUON_SCALE_REL = 1×10⁻⁵` (jeyserma) | Phase 4a — referenced here as the prior |
| [D5]  | `LUMI = 1.08 × 10⁷ pb⁻¹` | `intLumi = 1.08e7` in both histmakers |
| [D6]  | NO `cos(theta_miss)` in cuts nor BDT | computed for diagnostics only |
| [D7-up]| CLD signal as upgrade beyond reference | run primary CLD on signal |
| [D8]  | binned likelihood with pyhf on m_recoil ∈ [100,150] GeV in 50 × 1 GeV bins, 2 BDT regions, per-process 1% Gaussian background norms | Phase 4a — Phase 3 emits the histograms in this exact binning |
| [D9]  | bias tests with 5% B(H→X) perturbation across 11 modes | Phase 4a (out of Phase 3 scope) |
| [D10] | 1000 nominal Phase 4b toys | Phase 4b |

Phase 2 verified pitfalls #1 (sign convention) and #2 (p-sort) — Phase 3 reproduces these on the full statistics. The MC-truth association name on CLD `_o2_v08` is `MCTruthRecoLink` (Phase 2 [revision input]).

## 2. Sample inventory and chain assignment

| Process | Role | Chain | Path / prodTag | xs [pb] | N_gen | N_expect at 10.8 ab⁻¹ |
|--|--|--|--|--|--|--|
| `wzp6_ee_mumuH_ecm240` | signal | **CLD `_o2_v08`** ([D7-up]) | `/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/` | 0.0067643 | 1.0e5 (100 files × 1000 evt) | 7.31×10⁴ |
| `p8_ee_WW_ecm240` | bg | Delphes winter2023 IDEA | `prodTag = "FCCee/winter2023/IDEA/"` | 16.4385 | 3.73e8 | 1.78×10⁸ |
| `p8_ee_ZZ_ecm240` | bg | Delphes winter2023 IDEA | (same) | 1.35899 | 5.62e7 | 1.47×10⁷ |
| `wzp6_ee_mumu_ecm240` | bg | Delphes winter2023 IDEA | (same) | 5.288 | 5.34e7 | 5.71×10⁷ |
| `wzp6_ee_tautau_ecm240` | rare | Delphes winter2023 IDEA | (same) | 4.668 | 5.24e7 | 5.04×10⁷ |
| `wzp6_egamma_eZ_Zmumu_ecm240` | rare | Delphes winter2023 IDEA | (same) | 0.10368 | 6.00e6 | 1.12×10⁶ |
| `wzp6_gammae_eZ_Zmumu_ecm240` | rare | Delphes winter2023 IDEA | (same) | 0.10368 | 5.60e6 | 1.12×10⁶ |
| `wzp6_gaga_mumu_60_ecm240` | rare | Delphes winter2023 IDEA | (same) | 1.5523  | 3.39e7 | 1.68×10⁷ |

Per-process metadata (xs, N_gen) read from
`/cvmfs/fcc.cern.ch/FCCDicts/FCCee_procDict_winter2023_IDEA.json` (Phase 2
already cached this in `phase2_exploration/outputs/procdict_summary.json`).

## 3. Architecture and scripts

### 3.1 Histmaker (RDataFrame, `fccanalysis run`)

Two histmaker scripts (separate files because the FCCAnalyses
`build_graph` API receives only `(df, dataset)` and the chain branch is
selected from `dataset.name` — for clarity each chain has its own file
sharing the variable definitions through `_common_graph.py`):

- `phase3_selection/src/histmaker_cld.py` — CLD signal only.
  - `processList` lists `wzp6_ee_mumuH_ecm240` with explicit xs,
    `numberOfEvents`, `sumOfWeights` (per `conventions/fcc_ee.md`
    "Sample discovery and procDict" — full-sim mode requires inline
    procDict because no central CLD samplesDict is shipped).
  - `inputDir = "/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/000/"`.
  - `intLumi = 1.08e7` ([D5]).
  - `build_graph` applies (in order):
    1. `unBoostCrossingAngle(PandoraPFOs, +0.015f)` → `PFOs_boosted` ([D2]).
    2. `unBoostCrossingAngleMC(MCParticles, +0.015f)` → `MC_boosted` (truth, for bias tests later).
    3. `sel_type(13, PFOs_boosted)` → `muons` (full-sim recipe).
    4. `sel_p(20., 9999.)` on muons.
    5. χ² resonance builder for Z→μμ (paper Eq 4.1, m_Z = 91.2, m_H = 125, A = 0.6, B = 0.4) with the H→μμ veto (|m_ℓℓ − 125| < 3 GeV excluded).
    6. **Re-sort the chosen pair by |p| descending** ([D3]) → `muon1` (leading), `muon2` (sub-leading).
    7. Compute observables: `m_recoil`, `m_mumu`, `p_Z`, `theta_ll`, `muon1_p`, `muon1_theta`, `muon2_p`, `muon2_theta`, `acoplanarity`, `acolinearity`, `dr_mumu`, `cos_theta_miss` (diagnostic only).
  - Histograms emitted per-cut-step (cutflow accounting):
    - `cf0_inclusive`, `cf1_2_muons`, `cf2_OS`, `cf3_m_mumu`, `cf4_p_Z`, `cf5_m_recoil` — 1-bin counters used to read the cutflow yield from a single run.
    - At full preselection: `m_recoil`, `m_mumu`, `p_Z`, `muon1_p`, `muon2_p`, `muon1_theta`, `muon2_theta`, `acoplanarity`, `acolinearity`, `dr_mumu`, `cos_theta_miss` (diagnostic only).
    - **For BDT training** also emit a flat ntuple via `df.Snapshot(...)` to `phase3_selection/outputs/training_tree_<process>.root` containing per-event values of the 9 BDT inputs + per-process weight + truth label for the closure split. (One snapshot per process; 50/50 split applied later in pure-Python.)
    - **For Phase 4a** also emit a 2-D histogram `m_recoil` × BDT-region (the BDT score is filled at training time on the snapshot, not in the histmaker — the histmaker emits the inputs, the BDT scores are computed in `apply_bdt.py` and fed back into a second pass that emits the `m_recoil` × BDT histogram).
    - All histograms binned: `m_recoil` ∈ [100, 150] GeV at 1 GeV ([D8]); `m_mumu` ∈ [80, 100] at 0.2 GeV; `p_Z` ∈ [0, 80] at 1 GeV; muon-p ∈ [0, 100] at 1 GeV; angles ∈ [0, π] at π/100 rad; `cos_theta_miss` ∈ [-1, 1] at 0.02.

- `phase3_selection/src/histmaker_delphes.py` — all backgrounds (per [D1]).
  - `prodTag = "FCCee/winter2023/IDEA/"`.
  - `processList` lists the seven background processes from §2.
  - `intLumi = 1.08e7`.
  - `build_graph` does NOT call `unBoostCrossingAngle` (the Delphes
    chain has no crossing-angle convention to undo — Delphes-IDEA
    samples are pre-boosted to the lab frame).
  - **Aliasing shim** per `conventions/fcc_ee.md` "Collection aliasing":
    `df.Alias("Muon0", "Muon#0.index")` then `ReconstructedParticle::get(Muon0, ReconstructedParticles)`.
  - The remaining graph (resonance builder, p-sort, observables) is
    identical to CLD.
  - Same histogram + snapshot emission as above.

Both scripts share the variable-definition C++ via
`phase3_selection/src/zh_recoil_helpers.h` (a small header included via
`includePaths`) that defines:
- `pSortPair(...)`: takes the chosen pair from `resonanceBuilder_mass_recoil` and re-sorts by |p| descending — implements [D3].
- `acoplanarity(...)`, `acolinearity(...)`, `dr_mumu(...)`: 9-input BDT helpers.

The histmaker pattern uses FCCAnalyses-bundled helpers
`ReconstructedParticle::sel_type`, `::sel_p`, `::resonanceBuilder_mass_recoil`,
`::recoilBuilder`, etc. (per `conventions/fcc_ee.md` and the jeyserma
reference). No reimplementation in C++ beyond the small header above.

**Smoke mode.** `P3_SMOKE=1` env var triggers a 1k-event-per-process
prototype run for fast iteration. Full statistics ONLY after the smoke
run validates the cutflow numbers against Phase 2's slice extrapolation.

### 3.2 Pure-Python post-processing (pixi)

| Script | Purpose |
|--|--|
| `phase3_selection/src/build_training_tree.py` | Combine all per-process snapshots into one balanced training tree per chain (Delphes BG + CLD signal, both with `MCTruthRecoLink`-derived truth labels for the closure split). Saves `outputs/training_tree.parquet` (signal + 4 BG groups). |
| `phase3_selection/src/train_bdt.py` | Train XGBoost BDT with FCC report Table 9 hyperparameters (n_estimators=350, learning_rate=0.20, max_depth=3, subsample=0.5, gamma=3, min_child_weight=10, colsample_bytree=0.5). 50/50 train/test split, fixed seed 42. Save `outputs/bdt_model.json`, train/test ROC, score distributions, feature importance. |
| `phase3_selection/src/train_nn.py` | Cross-check architecture: small dense NN (3 hidden layers × 64 units, ReLU, sigmoid output), trained with Adam, fixed seed. Save ROC. |
| `phase3_selection/src/apply_bdt.py` | Score every event in the training tree (and in held-out half for closure), emit per-event BDT score. Then fill the m_recoil × BDT-region binned histograms required by Phase 4a, separately per process. Saves `outputs/bdt_scores_<process>.npz` and `outputs/m_recoil_2bin_<process>.root`. |
| `phase3_selection/src/cutflow.py` | Read the per-process cutflow histograms from the histmaker outputs, tabulate yields × xs × L per process per cut, write `outputs/cutflow_full.json`. Cross-check vs FCC report Table 3 row "120 < m_recoil < 140 (no cosθ_miss)". |
| `phase3_selection/src/approach_comparison.py` | Compute σ_ZH (Asimov) under (a) cut-based: m_μμ + p_Z + m_recoil window; (b) BDT: cut-based + BDT score > optimized threshold. Quick pyhf Asimov fit using the m_recoil histograms at full L. Report σ_ZH/ZH stat-only for each. |
| `phase3_selection/src/stability_scan.py` | Scan BDT thresholds {0.5, 0.66, 0.83, 0.95}, report σ_ZH at each (Asimov stat-only fit). Pass criterion: σ_ZH flat within stat uncertainty across the scan. |
| `phase3_selection/src/closure_test.py` | Split CLD signal MC 50/50 (fixed seed); use half A as templates, half B as Asimov pseudo-data; refit; pass criterion pull < 2σ. |
| `phase3_selection/src/plots_stacks.py` | Stacked signal+BG plots for m_recoil, m_μμ, p_Z, muon1_p, muon2_p — pre-cut and post-cut variants, with a ratio panel against the Asimov pseudo-data. CMS style, (10,10), `exp_label="FCC-ee Simulation"`. |
| `phase3_selection/src/plots_n_minus_1.py` | N-1 distributions for each cut (m_μμ, p_Z, m_recoil window), motivating each cut from a plot. |
| `phase3_selection/src/plots_bdt.py` | ROC, train/test score overlays, feature importance, BDT score by process. |
| `phase3_selection/src/plots_stability.py` | σ_ZH vs BDT threshold scan plot. |
| `phase3_selection/src/plots_closure.py` | Closure-test pull plot. |

### 3.3 Pixi tasks

Pixi already has the task scaffold for this phase. Match script names to existing tasks where possible (the `pixi.toml` was scaffolded with these in mind). The `all` task already chains them.

## 4. Selection definition (binding to STRATEGY §6)

Common preselection (per STRATEGY §6.1 and verified at Phase 2):
1. ≥ 2 muon-PFOs (`sel_type(13)` + `p > 20 GeV`).
2. OS pair with χ² selection (Eq 4.1, A=0.6, B=0.4); H→μμ veto |m_ℓℓ − 125| < 3 GeV excluded.
3. After resonance building, **sort chosen pair by |p| descending** ([D3]).
4. 86 < m_μμ < 96 GeV.
5. 20 < p_Z < 70 GeV.

Phase 2 omitted the lepton-isolation cut from the slice, but STRATEGY §6.1
step 2 says "≥1 isolated lepton with `I_rel < 0.25, ΔR < 0.5`" — the
hadronization-systematic gate (STRATEGY §8.1 row "Hadronization model")
makes isolation a Phase-3 deliverable. **Decision:** implement isolation
as an *additional* preselection step after the OS pair, with the standard
I_rel < 0.25 in ΔR < 0.5 cone (paper §4.1; FCCAnalyses helper
`ReconstructedParticle::isolation`). Document the impact on signal
efficiency in the cutflow; if signal efficiency drops below 95% relative
(i.e., > 5% loss), flag at review.

**Approach A (cut-based baseline):** above + 120 < m_recoil < 140 GeV.
This is the single-bin counting cross-check (paper §4 baseline).

**Approach B (BDT, primary):** above + BDT score > optimized threshold,
with the m_recoil histogram as the fit observable on [100, 150] GeV in
50 × 1 GeV bins ([D8]) split into 2 BDT regions.

The **9 BDT input variables** (per STRATEGY §6.3, [D6]):
m_μμ, p_Z, θ_ℓℓ, p_lead, θ_lead, p_sublead, θ_sublead, π−Δφ_ℓℓ (acoplanarity), Δθ_ℓℓ (acolinearity).
**ΔR(μμ)** is in the orchestrator prompt; per STRATEGY §6.3 the canonical 9
inputs are the FCC report Table 8 list — ΔR is a function of (Δη, Δφ) i.e.
of (θ_ℓℓ, Δφ_ℓℓ) which are already in the 9-input list. **Decision:** stick
to the FCC report 9 inputs (no ΔR as a 10th input — would be redundant
with the existing two angle inputs and would diverge from the parity-table
commitment STRATEGY §5). Reviewer-flag at review if a strict reading of
the prompt requires the 10th input.

`cos(theta_miss)` is **NOT** a BDT input ([D6]).

## 5. Validation suite (selection sanity gates per `methodology/03-phases.md`)

| Gate | How |
|--|--|
| Schema availability | `histmaker_*.py` asserts every read branch exists; for CLD additionally checks `MCTruthRecoLink` (not `MCRecoAssociations`). |
| Resonance-peak position | Refit m_recoil mode + sigma core after full-stats run; mode within ±0.3 GeV of 125; |mode−mean| ≤ 0.5 GeV — else flag skew. Phase 2 saw mode 125.25 GeV with σ_core 0.69 GeV on the slice — full stats should match within Poisson. |
| Yield-vs-procDict prediction | `cutflow.py` cross-checks each post-preselection process yield against σ × L × ε_slice from Phase 2. Discrepancy > 2× → Category A. |
| Cutflow monotonicity + plausibility | `cutflow.py` asserts non-increasing and flags any cut passing < 1% or > 99%. |
| Leading-vs-sub-leading sanity | `cutflow.py` asserts `<muon1_p> − <muon2_p> > 5 GeV` on signal preselection — Phase 2 verified visibility (Fig F02), full-stats confirms quantitatively. |
| Reference-code diff | Already done at the parity table (STRATEGY §5); Phase 3 fills in the file:line citations as TBD per STRATEGY §5 commitment. |

## 6. Validation: closure test

Per [B9] / `conventions/extraction.md` "Required validation checks #1":
- Split CLD signal MC 50/50 with seed=42.
- Build templates on half A.
- Asimov pseudo-data from half B.
- Refit with the full Phase 4a-style binned likelihood (same statistical model, NPs floated nominal — `closure_test.py` uses a stripped pyhf workspace with stat-only fluctuations on the templates).
- Pass criterion: pull = (σ̂ - σ_truth) / σ_stat < 2.

Failure → 3+ remediation attempts before declaring acceptable. Document each attempt in `experiment_log.md`.

## 7. Validation: operating-point stability scan

Per `conventions/extraction.md` "Operating point stability — Category A if fails":
- Threshold scan: {0.5, 0.66, 0.83, 0.95}.
- Asimov fit at each, report σ_ZH and chi²/ndf.
- Pass: σ_ZH flat within statistical uncertainty across scan.
- Document the CLD-optimized threshold; if Δ from 0.83 (paper) > 0.05, investigate.

## 8. Approach comparison

Both Approach A (cut-based) and Approach B (BDT) run end-to-end:
- Approach A: 1-bin counting σ_ZH (Asimov stat-only).
- Approach B: 50-bin × 2-region σ_ZH (Asimov stat-only).
- Pick B if AUC ≥ 0.90 AND σ_ZH(B) ≤ 0.9 × σ_ZH(A) (per STRATEGY §6.4).

## 9. Figures (per CLAUDE.md plotting rules)

All figures: (10, 10), CMS style, no `set_title`, no absolute fontsize,
PDF + PNG, `bbox_inches="tight"`, `dpi=200`, `transparent=True`.
`exp_label`: `llabel="CLD Simulation"` for CLD-only; `"Delphes Simulation"` for Delphes-only; `"FCC-ee Simulation"` for combined stacks (with explanation in caption per CLAUDE.md plotting rules).

Plotting checklist (mandatory):
- F1 m_recoil pre-cut (signal + stack) — full preselection + cutflow window
- F2 m_μμ pre-cut (signal + stack) at preselection
- F3 p_Z pre-cut (signal + stack) at preselection
- F4 BDT score distribution (signal vs BG, train/test overlaid)
- F5 ROC curve (BDT and NN cross-check)
- F6 BDT feature importance
- F7 σ_ZH vs BDT threshold (operating-point stability)
- F8 Closure-test pull plot
- F9 N-1 plots × 3 (m_μμ, p_Z, m_recoil)
- F10 Cutflow waterfall

Run `pixi run lint-plots` before committing every plot script.

## 10. Artifact: `outputs/SELECTION.md`

Sections (per `methodology/05-artifacts.md` and `phase3_selection/CLAUDE.md`):
1. Summary — headline numbers (cutflow yields vs FCC Tbl 3, BDT AUC, closure pull, σ_ZH/ZH for both approaches, selected approach).
2. Object definitions (CLD full-sim recipe + Delphes shim) with file:line references to the histmaker scripts.
3. Selection (preselection + Approach A + Approach B).
4. Cutflow tables (per process, per cut step, monotonicity check, vs FCC report Table 3 reference).
5. BDT training (inputs table, hyperparameters, ROC, feature importance, train/test score overlay).
6. NN cross-check (architecture, AUC vs BDT).
7. Validation:
   - Closure test (pull, fit details).
   - Operating-point stability scan.
   - "Is the method working?" section (per methodology §3 Phase 3 method-health rubric).
8. Reference-code parity diff (fill in jeyserma file:line per STRATEGY §5 commitment).
9. Approach comparison and final selection rationale.
10. Open issues & decisions flagged for human gate.
11. Artifacts produced.

## 11. Scale-out

| Step | Estimated time | Strategy |
|--|--|--|
| Smoke run (1k events × all processes) | ~5 min | Single-core local. |
| CLD full-stats (100 files × 1k events = 100k events) | ~15 min via `nCPUS=8` in fccanalysis | fccanalysis-managed multicore. |
| Delphes full-stats (largest = WW ~3.7e8 events) | likely > 30 min single-machine — but the histmaker is CPU-bound and scales linearly with `nCPUS`. With `nCPUS=8` → ~1 hour for the WW process alone. **Decision:** start with `nCPUS=8` and a `fraction = 0.1` (37M events) for WW, then either (a) extend to full if fit precision requires, or (b) stay at the slice if Asimov σ_ZH already converges to the paper 0.68% within tolerance. The Phase 2 slice extrapolation (3 events at 5k → ~1e5 at full) tells us WW is the smallest BG for this analysis after the m_μμ cut, so 0.1 fraction is more than sufficient for the BDT and cutflow. **Document this slicing decision** as a Phase 3 decision flagged for human gate. |
| BDT training | < 2 min | Single-core. |
| Asimov fit | < 1 min | Single-core. |
| Closure test | < 1 min | Single-core. |
| Stability scan | < 1 min | Single-core. |

## 12. Anti-fabrication checklist

- BDT hyperparameters fixed BEFORE training, copied verbatim from FCC report Table 9.
- Operating-point selection uses S/√(S+B) FoM (or σ_ZH from Asimov fit) — not posterior aesthetic.
- Closure failure → 3+ remediation attempts before declaring acceptable; do NOT frame as "known limitation".
- Cutflow yields reported as-measured. Any deviation from FCC Tbl 3 reported and investigated, NOT adjusted via cut tuning.
- All numerics from procDict and STRATEGY citations; no training-data quotes.

## 13. Self-check (pre-artifact)

- [ ] ≥2 selection approaches with quantitative comparison
- [ ] Every cut motivated by a plot (N-1)
- [ ] Cutflow monotonically non-increasing
- [ ] BDT inputs do NOT include cos(theta_miss) ([D6])
- [ ] Alternative architecture (NN) trained as cross-check
- [ ] Operating-point stability scan completed
- [ ] Closure test pass / fail (with remediation if fail)
- [ ] All figures pass `pixi run lint-plots`
- [ ] Reference cross-check vs FCC Tbl 3 documented
- [ ] [D2]–[D6] verifiable by file:line reference in `SELECTION.md`
- [ ] Cutflow yields agree with Phase 2 slice extrapolation within stat noise

## 14. Execution sequence

1. Write the C++ helper header `zh_recoil_helpers.h` (small).
2. Write `histmaker_cld.py`. Smoke run (P3_SMOKE=1, 1 file × 1k events).
3. Write `histmaker_delphes.py`. Smoke run (1k events per BG).
4. Validate cutflow + signal m_recoil peak on smoke. Compare to Phase 2 slice extrapolation. If the smoke run reproduces Phase 2 numbers, scale out.
5. Run full-stats CLD signal (100k events; ~15 min).
6. Run full-stats Delphes BG (with conservative fractions per §11). Use nCPUS=8.
7. Build training tree, train BDT, train NN.
8. Apply BDT → score per event → emit `m_recoil` × BDT-region histograms.
9. Cutflow tabulation + FCC Tbl 3 cross-check.
10. Approach comparison, stability scan, closure test.
11. Generate all figures, run `pixi run lint-plots`.
12. Write `SELECTION.md`.
13. Self-check, commit.

## 15. Open decisions flagged at this stage (for human gate / review)

- **CONFIDENCE: MEDIUM.** WW fraction = 0.1 (slicing 3.7e8 → 3.7e7 events) for compute economy. Full BG would be 30 × longer. Will be revisited if Asimov σ_ZH does not converge to ±0.68% target. Reviewer to validate.
- **CONFIDENCE: MEDIUM.** Sticking to 9 BDT inputs (no ΔR(μμ) as 10th) per STRATEGY §6.3 / FCC Tbl 8 parity. Orchestrator prompt mentioned "ΔR(μμ)" as a candidate; the canonical 9 inputs subsume the ΔR information via θ_ℓℓ + π−Δφ_ℓℓ. Decision documented; will quantify the BDT AUC delta if a 10th input is added later as a sensitivity probe.
- **CONFIDENCE: HIGH.** Lepton isolation cut (paper §4.1) added as a preselection step beyond the Phase 2 slice study, per STRATEGY §6.1.
- **CONFIDENCE: HIGH.** Following the parity table commitment to fill jeyserma file:line citations in `SELECTION.md`. The reference code is at `https://github.com/jeyserma/FCCAnalyzer/blob/main/analyses/higgs_mass_xsec/analysis.py`; file is not on the local AFS — will be fetched on demand if needed.
