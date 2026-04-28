# Phase 2 — Exploration: ZH → μμ recoil at FCC-ee, CLD spring-2024 + Delphes winter-2023

**Author:** Phase 2 executor (session 2026-04-28)
**Plan:** `phase2_exploration/outputs/plan.md` (commit `ce1a3c1`)
**Upstream:** `phase1_strategy/outputs/STRATEGY.md`, `COMMITMENTS.md`,
`prompt.md`, `conventions/fcc_ee.md`.
**Slices used:** 1 CLD signal file (1000 events), 5000 events per
Delphes background process. **No full pass.**

## 1. Summary — headline results

- **Pitfall #1 verified.** With `unBoostCrossingAngle(PFOs, +0.015f)`
  ([D2]) on the CLD signal, the m_recoil mode is **125.25 GeV**
  (≤ 125.2 + 0.5 binning, target satisfied) with σ_rms (±1.5 GeV
  window) = **0.69 GeV**, matching jeyserma's published 0.70 GeV core
  resolution. The two alternate sign conventions (`alpha = -0.015` =
  FCCAnalyses default; `alpha = None` = no unboost) give visibly
  broken peak shapes (Fig. F01).
- **Pitfall #2 verified.** Without the post-resonance-builder p-sort
  ([D3]), the per-muon p distributions for `muon1` and `muon2` are
  indistinguishable on CLD (Fig. F02 dashed curves overlap). After
  p-sorting, leading and sub-leading muons separate cleanly (Fig.
  F02 solid curves).
- **Sample integrity confirmed.** 100% of CLD signal events have a
  generator-level Higgs (PDG = 25). 97.1% have ≥ 2 muon-PFOs.
  Background procDict resolved 7/8 STRATEGY-§4.1 processes (the
  missing `p8_ee_ZZ_mumu_ecm240` was already accounted for by [D1]
  inclusive `p8_ee_ZZ_ecm240`).
- **Variable ranking (slice).** `|cosθ_miss|` separates ZH from
  Z/γ*→μμ at separation **0.995** — by far the strongest single
  discriminator. By [D6] this variable is **not used** in cuts/BDT;
  the cost is documented in [L3] and quantified at Phase 3 with the
  full BDT.
- **PDF build test PASSED** — pandoc + tectonic + pandoc-crossref +
  citeproc all produce a 23 kB PDF from a stub (commit `2f23bad`+).

## 2. Sample inventory

### 2.1 CLD signal (full-sim, primary)

- **EOS path:** `/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/000/`
- **Files:** 100 × `ee_mumuH_rec_17090_*.root`, ~1.4 GB each.
- **Trees:** `events`, `configuration_metadata`, `metadata`,
  `podio_metadata`. `events` has **1000 entries × 1367 branches** per
  file — the canonical EDM4hep schema for `CLD_o2_v08` reconstruction.
- **Standard collections present** (verified via uproot dump,
  `outputs/schema_survey.json`):

  | Collection | Type | Phase-3 use |
  |------------|------|-------------|
  | `PandoraPFOs` | `vector<edm4hep::ReconstructedParticleData>` | Reconstruction collection (full-sim canonical) |
  | `PandoraPFOs.{PDG,energy,momentum.{x,y,z},charge,mass}` | int32/float[] | Muon selection inputs |
  | `MCParticles` | `vector<edm4hep::MCParticleData>` | Generator-level truth |
  | `_MCParticles_parents` | `vector<podio::ObjectID>` | Decay-chain parent indices |
  | `_MCParticles_daughters` | `vector<podio::ObjectID>` | Decay-chain daughter indices |
  | `MCTruthRecoLink` | `vector<podio::LinkData>` | Reco↔truth association (note: name differs from `conventions/fcc_ee.md` "MCRecoAssociations") |
  | `LooseSelectedPandoraPFOs_objIdx` | `vector<podio::ObjectID>` | Loose-selected PF subset (not used here; PFO type cut on PandoraPFOs is preferred) |
  | `SiTracks`, `PandoraClusters`, `PandoraStartVertices` | various | Tracking + calorimetry primitives (Phase 3 isolation) |

- **Strategy-revision input (low impact):** the MC reco association
  collection is named `MCTruthRecoLink` here, not `MCRecoAssociations`
  as listed in `conventions/fcc_ee.md` "EDM4hep collection quick
  reference". Phase 3's `build_graph` for the CLD chain must use the
  new name. This is the only schema deviation found.

### 2.2 Delphes backgrounds (winter-2023 IDEA, fast-sim)

ProcDict: `/cvmfs/fcc.cern.ch/FCCDicts/FCCee_procDict_winter2023_IDEA.json`
(`outputs/procdict_summary.json`).

Per-process metadata at L = 10.8 ab⁻¹ = 1.08 × 10⁷ pb⁻¹ ([D5]):

| Process (procDict)                  | Role        | σ [pb]     | N_gen        | sumW         | N_expect at L | weight/evt |
|-------------------------------------|-------------|------------|-------------:|-------------:|--------------:|-----------:|
| `wzp6_ee_mumuH_ecm240`              | signal      | 0.0067643  | 1.20e6       | 1.20e6       | 7.31e4        | 0.0609     |
| `p8_ee_WW_ecm240`                   | background  | 16.4385    | 3.73e8       | 3.73e8       | 1.78e8        | 0.475      |
| `p8_ee_ZZ_ecm240`                   | background  | 1.35899    | 5.62e7       | 5.62e7       | 1.47e7        | 0.261      |
| `wzp6_ee_mumu_ecm240`               | background  | 5.288      | 5.34e7       | 5.34e7       | 5.71e7        | 1.069      |
| `wzp6_ee_tautau_ecm240`             | rare        | 4.668      | 5.24e7       | 5.24e7       | 5.04e7        | 0.962      |
| `wzp6_egamma_eZ_Zmumu_ecm240`       | rare        | 0.10368    | 6.00e6       | 6.00e6       | 1.12e6        | 0.187      |
| `wzp6_gammae_eZ_Zmumu_ecm240`       | rare        | 0.10368    | 5.60e6       | 5.60e6       | 1.12e6        | 0.200      |
| `wzp6_gaga_mumu_60_ecm240`          | rare        | 1.5523     | 3.39e7       | 3.39e7       | 1.68e7        | 0.495      |

**Direct EOS access** (filesystem, no xrootd) under
`/eos/experiment/fcc/ee/generation/DelphesEvents/winter2023/IDEA/<process>/`
is reachable from the AFS host. **Xrootd via `root://eospublic...` is
NOT** reachable here because `fsspec-xrootd` is not in the pixi env;
this is not a blocker — Phase 3's `fccanalysis run` accesses EOS
directly via Key4hep.

### 2.3 Slice description (Phase 2 only)

- **Signal slice:** 1 CLD file, 1000 events. After OS-pair χ² + p>20:
  946 events with a pair, 753 after preselection (m_μμ ∈ [86,96] ∧ p_Z ∈ [20,70]).
- **Background slices:** 5000 events per process from the first
  Delphes file. Yields after preselection: Z/γ*→μμ 72, WW 3, ZZ 28.
  WW yields are too low for AUC ranking (3 events) and excluded from
  the Phase-2 ranking; the full Phase-3 pass will produce statistics
  for all backgrounds.

## 3. Data quality

### 3.1 Pathologies checked

| Check | Result | Notes |
|-------|--------|-------|
| PFO energy > 0 | OK — 0/5215 PFOs in 100 events have E ≤ 0 | |
| PFO energy < √s = 240 GeV | OK — max E = 86.16 GeV (single-PFO) | Physical |
| Muon multiplicity per event (CLD) | mean = 2.39, median = 2; ≥2 muons in 971/1000 events | Standard ZH→μμ topology with FSR γ→μμ pairs |
| Generator-level H (pdg=25) presence (CLD) | 100% (1000/1000) | Sample identity confirmed |
| Generator-level Z (pdg=23) presence (CLD) | 2.9% (29/1000) | Z is mostly off-shell or stored as resonance product, not PDG 23 — expected |
| `_MCParticles_parents`, `_MCParticles_daughters` indices | present, schema = `vector<podio::ObjectID>` with `.index` and `.collectionID` | Phase 3 truth-matching |
| Charge balance in slice (OS pair found) | 946/1000 events have a valid OS pair | |

No pathology requiring deferral or strategy revision.

### 3.2 Outliers / unphysical values

None found in the slice. The m_recoil tail at 130–145 GeV (Fig. F03)
is the expected ISR + FSR continuum, not a detector artefact. The
Z/γ*→μμ background slice has 72 preselected events out of 5000 read,
which is consistent with the σ × L reference yields × the slice
acceptance (preselection acceptance ~1–2% on Z/γ* MC).

## 4. Standard objects — full-sim recipe

The full-sim object recipe applied at Phase 2 follows
`prompt.md` + jeyserma analysis.py:55–77 + `conventions/fcc_ee.md`:

1. **Particle-flow collection.** `PandoraPFOs` (NOT
   `ReconstructedParticles`, which is the Delphes-era alias).
   Verified present in `events` tree.
2. **Crossing-angle correction.** `unBoostCrossingAngle(PandoraPFOs,
   +0.015f)` and `unBoostCrossingAngleMC(MCParticles, +0.015f)` per
   [D2]. The Phase-2 Python implementation is in
   `make_variables_cld.py:fcca_unboost`:
       E'  = E·cosh(α) − px·sinh(α)
       px' = px·cosh(α) − E·sinh(α)   (α = +0.015 rad)
   Phase 3 uses the C++ helper directly via FCCAnalyses; this is
   verified equivalent in the Phase-2 diagnostic plot F01.
3. **Muon selection.** `sel_type(13, PandoraPFOs)` then
   `sel_p(20, 9999)` — i.e. abs(PDG)==13 ∧ p ≥ 20 GeV. Reference:
   prompt.md "Standard objects".
4. **Pair selection (paper Eq. 4.1).** χ² = 0.6 (m_ℓℓ−m_Z)² + 0.4
   (m_recoil_pair−m_H)², with (m_Z, m_H) = (91.2, 125) GeV per
   STRATEGY §2.3. Pairs with |m_ℓℓ−125| < 3 GeV excluded
   (H→μμ veto, paper §4.1). OS requirement enforced.
5. **Muon p-sort [D3].** After resonance building, the chosen pair
   is re-sorted by |p| descending so that `p_lead` ≥ `p_sublead`.
   Verified visually in F02.

The "Loose"/"Tight" Pandora subsets (`LooseSelectedPandoraPFOs_objIdx`,
`TightSelectedPandoraPFOs_objIdx`) are NOT used at Phase 2; the
muon-PDG cut on the parent `PandoraPFOs` is preferred as it matches
the jeyserma recipe exactly.

## 5. Variable distributions (Figs. F01–F14)

All figures saved to `outputs/figures/`. Single-panel, (10, 10),
mplhep CMS style with `exp_label("FCC-ee", "CLD Simulation",
$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$)`. **Linter clean** (`pixi run
lint-plots`). Captions are below; figures are referenced inline.

### 5.1 Pitfall verifications

#### F01 — m_recoil under three unboost variants

![F01 m_recoil under three unboost variants](figures/F01_m_recoil_unboost_compare.pdf)

Three histograms of the recoil mass after preselection on the 1000-event
CLD signal slice, one per `unBoostCrossingAngle` configuration. The red
curve (`alpha = +0.015`, the [D2] / jeyserma sign) shows a tight peak at
mode = 125.25 GeV with σ_rms (±1.5 GeV) = 0.69 GeV — matching the
jeyserma published value of 0.70 GeV; the corresponding Gaussian-fit
width is σ_gauss = 0.85 GeV. The orange curve (`alpha = -0.015`, the
FCCAnalyses-default sign) is broad and bimodal with σ_gauss = 2.04 GeV
(2.4× the +0.015 value) — the broken peak that pitfall #1 of `prompt.md`
warns about. The blue curve (no unboost) has its mode shifted to
126.25 GeV and σ_gauss = 1.16 GeV — partial fix only. The σ_gauss
metric (Gaussian fit on a 0.1 GeV histogram, table below) is the
quantitative discriminator; visible width differences in the histogram
are largest between the +0.015 and −0.015 curves (σ_gauss ratio 2.4×),
while the difference between no-unboost and −0.015 is more subtle in
RMS (0.76 vs 0.81) but clear in σ_gauss (1.16 vs 2.04).

| Variant     | mode [GeV] | σ_rms (±1.5 GeV) [GeV] | σ_gauss [GeV] | n in window |
|-------------|-----------:|-----------------------:|--------------:|------------:|
| no unboost  | 126.25     | 0.76                   | 1.16          | 374         |
| α = −0.015 (broken) | 125.25 | 0.81           | **2.04**      | 266         |
| α = +0.015 ([D2]) | **125.25** | **0.69**     | 0.85          | 487         |

[Source: `outputs/cld_signal_slice_summary.json` and
`make_variables_cld.py`.]

**Pitfall #1: VERIFIED. [D2] is the correct sign on CLD `_o2_v08` spring-2024.**

#### F02 — Per-muon p before vs after [D3] p-sort

![F02 muon-p ordering — input-list vs p-sorted](figures/F02_psort_diagnostic_pre_post.pdf)

Per-muon p of the chosen pair (preselected slice). Dashed curves
(`muon1 input-list order`, `muon2 input-list order`) overlap completely
— on CLD, the χ²-pair selector emits the muons in the
PandoraPFOs reconstruction order, which is uncorrelated with |p|. Solid
curves (`leading p-sorted [D3]`, `sub-leading p-sorted [D3]`) show the
expected separation: the leading muon peaks near 60 GeV (Z-decay-product
fast-leg kinematics at √s = 240 GeV), the sub-leading near 30 GeV.

**Pitfall #2: VERIFIED. The [D3] p-sort is mandatory on CLD; without
it, any per-muon BDT input is silently scrambled.**

### 5.2 Single-process (CLD signal) distributions

![F03 m_recoil ZH signal](figures/F03_m_recoil_signal.pdf)
![F04 m_mumu ZH signal](figures/F04_m_mumu_signal.pdf)
![F05 p_Z ZH signal](figures/F05_p_Z_signal.pdf)
![F06 leading-muon p ZH signal](figures/F06_p_leading_signal.pdf)
![F07 sub-leading-muon p ZH signal](figures/F07_p_subleading_signal.pdf)

F03 m_recoil shows the expected sharp Higgs peak at 125 GeV with the
ISR + FSR tail extending to ~145 GeV. F04 m_μμ peaks at the Z mass
inside the [86, 96] preselection window. F05 p_Z = |p⃗_μμ| peaks
at the kinematic edge p_Z = (s − m_H²) / (2√s) ≈ 51 GeV characteristic
of two-body recoil; the distribution falls off below this edge into
the ISR-degraded tail. F06/F07 are the [D3] p-sorted leading and
sub-leading muons, used as BDT inputs in Phase 3.

#### F08 — cos(θ_miss) on signal (diagnostic only, [D6])

![F08 cos(theta_miss) signal — diagnostic only](figures/F08_cos_theta_miss_signal.pdf)

Distribution of cos(θ_miss) for ZH after preselection. **By [D6] this
variable is not used in cuts or BDT** (model-independence preservation
— it biases against H → invisible). The figure is shown only to
quantify the cost in §5.5 below.

#### F09a / F09b — Generator-level cross-check (sample identity)

![F09a m_mumu zoom on the Z peak](figures/F09a_m_mumu_signal_zoom.pdf)
![F09b m_recoil zoom on the Higgs peak](figures/F09b_m_recoil_signal_zoom.pdf)

Two single-panel zooms of the same physics: F09a (left) shows the
reconstructed dimuon mass `m_μμ` peaking at the Z mass inside [86,96]
GeV; F09b (right) shows the recoil mass `m_recoil` peaking at the
Higgs mass inside [120,140] GeV. Both are filled from the 753-event
preselected CLD signal slice with the +0.015 unboost. 100% of the
1000 events in the slice have a generator-level Higgs (PDG = 25),
confirming sample identity. F09 was originally a stacked two-panel
figure; per plot validation [RED FLAG-1] the two observables are
independent and were split into separate `(10,10)` figures, each with
its own experiment label, composed here side-by-side.

### 5.3 Signal-vs-background overlays (CLD signal vs Delphes BG)

These are normalized-shape comparisons (`Delphes vs CLD` label). WW
has too few preselected events (3/5000) to plot a reliable shape; only
ZZ and Z/γ*→μμ are overlaid.

![F10 m_recoil signal vs backgrounds (normalized)](figures/F10_m_recoil_sig_vs_bkg.pdf)
![F11 m_mumu signal vs backgrounds (normalized)](figures/F11_m_mumu_sig_vs_bkg.pdf)
![F12 p_Z signal vs backgrounds (normalized)](figures/F12_p_Z_sig_vs_bkg.pdf)
![F13 |cos(theta_miss)| signal vs backgrounds (normalized) — diagnostic only](figures/F13_cos_theta_miss_sig_vs_bkg.pdf)

F10 confirms that the Higgs peak in m_recoil sits in a sideband-rich
region of Z/γ*→μμ (Z/γ* peaks near 90 GeV; ZZ continues across).
F13 shows the |cos θ_miss| asymmetry: ZH events have cos θ_miss
close to 0 (visible recoil) while Z/γ*→μμ events accumulate at
|cos θ_miss| → 1 (back-to-back μμ → small missing-momentum, beam-axis
direction). This is *exactly* the discrimination [D6] forfeits.

### 5.4 Variable ranking (Fig. F14)

ROC-AUC ranking on the 1000-event slice (signal) vs the preselected
Delphes Z/γ*→μμ (n=72) and ZZ (n=28) slices. WW skipped (n=3 < 5).
Separation = max(AUC, 1 − AUC):

| Variable           | Z/γ*→μμ | ZZ     | mean  | Notes                                    |
|--------------------|---------|--------|-------|------------------------------------------|
| `cos_theta_miss`   | 0.995   | 0.775  | 0.885 | **diagnostic only [D6]** — strongest     |
| `acoplanarity`     | 0.887   | 0.519  | 0.703 | Strongest non-[D6] discriminator         |
| `m_recoil`         | 0.525   | 0.735  | 0.630 | The fit observable                       |
| `p_Z`              | 0.511   | 0.733  | 0.622 |                                          |
| `p_lead`           | 0.548   | 0.640  | 0.594 |                                          |
| `acolinearity`     | 0.516   | 0.608  | 0.562 |                                          |
| `m_mumu`           | 0.515   | 0.607  | 0.561 |                                          |
| `theta_sublead`    | 0.552   | 0.516  | 0.534 |                                          |
| `p_sublead`        | 0.558   | 0.503  | 0.531 |                                          |
| `theta_lead`       | 0.520   | 0.540  | 0.530 |                                          |

[Source: `outputs/auc_ranking.json`.]

![F14 AUC ranking — separation per variable](figures/F14_auc_ranking.pdf)

**Findings:**
- `|cosθ_miss|` is the **single strongest discriminator** (separation
  0.995 vs Z/γ*→μμ). [D6] *does* cost the analysis significant
  separation power against Z/γ*; the BDT must compensate from the
  lepton-only inputs.
- `acoplanarity = π − Δφ_ℓℓ` is the strongest non-[D6] discriminator
  against Z/γ*→μμ (separation 0.887). It enters the 9-variable BDT
  per STRATEGY §6.3.
- `m_recoil` itself separates ZH from ZZ but only weakly from
  Z/γ*→μμ (which is mostly far from m_H = 125 GeV in m_recoil and is
  rejected by the m_μμ window). This is consistent with the published
  paper's choice of `m_recoil` as the *fit observable* (signal
  extraction) rather than a *cut variable*.

Phase 3 will redo this ranking on the full BDT training sample with
correct event-by-event weighting.

### 5.5 Cost of [D6]

The numerical cost of forfeiting cos θ_miss in cuts/BDT is
quantifiable from the AUC ranking:

- **Z/γ*→μμ rejection:** dropping cos θ_miss removes a 0.995-AUC
  variable, leaving acoplanarity (0.887) as the next-best. The BDT
  must recover the gap from the 8 remaining inputs and the m_recoil
  shape.
- The reference paper [Li2025] reaches 0.68% on the same chain
  *without* cos θ_miss; STRATEGY §6.5 (and the in-fit constraint
  from the low-MVA control region per [D8]) are the rationale.

This figure quantifies that "without cos θ_miss" is a real cost and
[L3] is a real limitation, but is not a process failure.

## 6. Baseline yields after preselection (slice → full extrapolation)

Cutflow on the slice (m_μμ ∈ [86,96] ∧ p_Z ∈ [20,70] ∧ m_recoil ∈
[120,140]; STRATEGY §6.1 minus the cos θ_miss cut [D6]):

| Process            | N_read | with_pair | +m_μμ | +p_Z  | +m_recoil | acceptance(rec) | expected yield at L (full) |
|--------------------|-------:|----------:|------:|------:|----------:|----------------:|---------------------------:|
| ZH (CLD signal)    |  1000  | 946       | 758   | 753   | 734       | 0.734           | 5.36 × 10⁴                 |
| Z/γ*→μμ (Delphes)  |  5000  | 3670      | 1221  | 72    | 36        | 0.0072          | 4.11 × 10⁵                 |
| WW (Delphes)       |  5000  | 52        | 4     | 3     | 3         | 0.0006          | 1.07 × 10⁵                 |
| ZZ (Delphes)       |  5000  | 334       | 196   | 28    | 13        | 0.0026          | 3.82 × 10⁴                 |

[Source: `outputs/cutflow_summary.json`. The "expected yield at L" =
acceptance × σ × L; this is a slice-extrapolated, weighted estimate,
not the final Phase 3 yield.]

**Comparison vs reference yields ([FCCReport2025] Table 3 p. 19, the
"120 < m_recoil < 140 GeV" row, *without* the cos θ_miss cut):**

| Process | This analysis (slice → L) | Reference Tbl 3 | ratio |
|---------|--------------------------:|----------------:|------:|
| ZH      | 5.36 × 10⁴               | 5.31 × 10⁴      | 1.01  |
| WW      | 1.07 × 10⁵               | 4.66 × 10⁴      | 2.30  |
| ZZ      | 3.82 × 10⁴               | 4.15 × 10⁴      | 0.92  |
| Z/γ*    | 4.11 × 10⁵               | 4.00 × 10⁵      | 1.03  |

**Three of four processes agree at the 1–10% level** with the
reference yields (signal 1.01×, ZZ 0.92×, Z/γ* 1.03×) within the
slice-statistics uncertainty (n=946 signal events, n=72/28/3
background events). **WW is high by 2.3×**;
this is consistent with the slice-statistics being dominated by 3
events (Poisson-fluctuation of σ ~ √3/3 = 60% on the rate, plus
the WW slice opens with `events_000005189.root` which may not be
representative of the full 100k-events-per-file run). This is **not**
a strategy revision input — Phase 3 will re-tabulate on the full
preselection sample. **Flagged as an open issue for Phase 3 review.**

## 7. Strategy revision inputs

None requiring formal revision; two minor flags:

1. **MC-reco-association collection name.** `MCTruthRecoLink` (not
   `MCRecoAssociations`). `conventions/fcc_ee.md` "EDM4hep collection
   quick reference" lists the latter; the spring-2024 CLD production
   actually uses the former. **Action:** Phase 3 `build_graph` for
   the CLD chain reads `MCTruthRecoLink`. No analysis impact (Phase 3
   only uses MC truth for the Higgs-decay-mode bias test).
2. **Xrootd remote access not available** in the pixi env. Direct
   filesystem EOS works. **Action:** Phase 3's `fccanalysis run` uses
   the EOS filesystem path via Key4hep — already the design.

Phase 1 [D1]–[D9], [A1], [A2] all confirmed compatible with the data.

## 8. PDF build test

Stub at `phase5_documentation/outputs/ANALYSIS_NOTE_5_v1.md` (5 lines
of markdown with `$m_\mathrm{recoil}^2 = ...$` math). `pixi run
build-pdf` produces a 22.8 kB PDF; stub deleted after the test.
**Status: PASSED** (commit-time, see `experiment_log.md` 2026-04-28).

Toolchain present: `pandoc` ≥ 3.0, `pandoc-crossref`, `tectonic`,
`pixi`. The build-pdf task wraps pandoc with `--standalone
--filter pandoc-crossref --citeproc --include-in-header preamble.tex`
and then `tectonic` for the LaTeX→PDF step.

## 9. Self-check (Phase 2 CLAUDE.md)

- [x] Sample inventory complete (every file, tree, branch, N events)
- [x] Data quality verified (no pathologies; outliers documented)
- [x] Object definitions applied — citing `prompt.md` pitfalls #1/#2,
      jeyserma analysis.py:55–77, `conventions/fcc_ee.md` aliasing
- [x] Variable survey with signal-vs-background distributions
- [x] Variable ranking (AUC) computed and tabulated
- [x] Baseline yields after preselection (slice + extrapolation)
- [x] PDF build test PASSED
- [x] Experiment log updated with discoveries (3+ entries)
- [x] All 14 figures pass `pixi run lint-plots` (no violations)
- [x] Pitfall #1 verified — σ_core = 0.69 GeV, mode = 125.25 GeV at α=+0.015
- [x] Pitfall #2 verified — visible per-muon-p shape difference

## 10. Open issues for the human gate (Phase 4b)

These are not blockers for Phase 3, but should be raised at Phase 4b:

1. **WW slice yield 2.3× the reference.** Slice statistics (n=3
   preselected) are too low to discriminate analysis bug vs Poisson
   fluctuation. Phase 3 full-pass cutflow will resolve this; if WW
   stays 2× high after the full pass, this is a Phase-3 regression
   trigger.
2. **`|cos θ_miss|` separates 0.995 vs Z/γ*.** [D6]'s cost is
   measurable and large for Z/γ* rejection. The Phase 4a BDT must
   demonstrate it can recover the discrimination from the remaining
   8 inputs + the m_recoil shape. Phase 3 will report S/(S+B) with
   and without the BDT to quantify recovery.
3. **F01 alpha=−0.015 σ_rms = 0.81 GeV is *not* visibly broken in
   the RMS metric** (only in σ_gauss = 2.04). Reading the actual
   distribution (`/tmp/dump_alpha_minus.py` log in
   `experiment_log.md`), the mean is 127.18 GeV with std 4.33 GeV;
   the mode at 125.25 GeV is just barely the largest single bin. The
   prompt's claim "FWHM/2.355 = 2.59" is consistent with this **broad**
   distribution (the RMS over a wider window, ±5 GeV, gives 2.30
   GeV). Phase 4a / Phase 5 will report multiple resolution metrics
   (sigma_rms, sigma_gauss, FWHM/2.355) for full transparency.

## 11. Artifacts produced

- `outputs/plan.md` — execution plan (this is the binding plan)
- `outputs/EXPLORATION.md` — this artifact
- `outputs/procdict_summary.json` — per-process metadata
- `outputs/schema_survey.json` — CLD signal `events` tree schema
- `outputs/cld_signal_slice_summary.json` — pitfall-#1 fit summary
- `outputs/delphes_slice_summary.json` — Delphes slice summaries
- `outputs/cutflow_summary.json` — preselection cutflow
- `outputs/auc_ranking.json` — variable ranking
- `outputs/cache_cld_signal_alpha_{none,minus_0p015,plus_0p015}.npz` — variable caches
- `outputs/cache_delphes_<process>.npz` — three Delphes slices
- `outputs/figures/F01–F14_*.pdf` and `.png` — 15 figures (F09 split into F09a + F09b after plot validation [RED FLAG-1])
- `src/{read_procdict,schema_survey,make_variables_cld,
   make_variables_delphes,cutflow,rank_variables,plot_all,
   pdf_build_test}.py` — eight Python scripts
- `experiment_log.md` (Phase 2 entry appended)
