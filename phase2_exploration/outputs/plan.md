# Phase 2 Exploration — Plan

**Author:** Phase 2 executor (session 2026-04-28)
**Status:** plan-then-execute, plan locked at write time
**Reads bound:** STRATEGY.md (D1–D10, A1–A2, L1–L3), COMMITMENTS.md, prompt.md
(pitfalls 1–4), conventions/fcc_ee.md (Delphes↔CLD shim, plot style), Phase 2
CLAUDE.md, methodology/03-phases.md (Phase 2), methodology/appendix-plotting.md.

## 0. Inputs verified at planning time

- **CLD signal EOS path** `…/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/000/`
  reachable from this AFS host. 100 files of ~1.4 GB each
  (`ee_mumuH_rec_17090_*.root`). Plan: stream just **one** file (or a
  prefix subset) for the slice survey; never open >2 files in Phase 2.
- **Background procDict** at
  `/cvmfs/fcc.cern.ch/FCCDicts/FCCee_procDict_winter2023_IDEA.json`. All
  Phase 1 [D1] background processes resolved except
  `p8_ee_ZZ_mumu_ecm240` (absent — Phase 1 §4.1 commits to inclusive
  `p8_ee_ZZ_ecm240`, so this is expected, not a gap).
- **Key4hep cvmfs** present at `/cvmfs/sw.hsf.org/key4hep/setup.sh`.
- **Pixi environment** present (lockfile + toml). Phase 2 task scaffold
  stubs already exist in `pixi.toml`; the underlying scripts must still
  be written by this executor.
- **Reference papers** `2512.21290v2.pdf` and
  `ZH_mass_x_sec_Final_Report_2025.pdf` on disk.

## 1. Files to inspect (binding list)

### CLD signal (full-sim, primary)
- `/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/000/ee_mumuH_rec_17090_1.root`
  - One file is enough for the schema dump and the 1k-event variable
    survey. Will read at most ~2k events from the `events` tree.

### Delphes backgrounds (winter2023 IDEA, fast-sim)
- ProcDict: `/cvmfs/fcc.cern.ch/FCCDicts/FCCee_procDict_winter2023_IDEA.json`
  (fields `crossSection`, `numberOfEvents`, `sumOfWeights`, `kfactor`,
  `matchingEfficiency`).
- Sample paths via `prodTag = "FCCee/winter2023/IDEA/"`. Phase 2 records
  the procDict entries; we do not need to open every Delphes file —
  one process file (`p8_ee_WW_ecm240` or `wzp6_ee_mumu_ecm240`) opened
  in uproot is sufficient to dump the Delphes branch list and run a
  comparison signal-vs-background variable plot. Resolve the Delphes
  EOS path via the FCC physics-events portal pattern
  `root://eospublic.cern.ch//eos/experiment/fcc/ee/generation/DelphesEvents/winter2023/IDEA/<process>/events_*.root`.
  If that path resolves, use `wzp6_ee_mumu_ecm240` (small) and
  `p8_ee_WW_ecm240` (medium) for a 1k-event slice each.

If EOS for Delphes is unreachable from this host (we test in the
schema-survey step), the fallback is: still record the procDict
metadata (xs, N, sumOfWeights), and run the variable survey on signal
only at this phase. Background variable distributions then move to
Phase 3 first-pass histograms — the strategy already has the cross
sections in [D5] from the FCC report.

## 2. Variables to compute on the slice

All variables computed under the **FullSim** branch from
`jeyserma/FCCAnalyzer/.../analysis.py` lines 55–77, applied to
`PandoraPFOs` only (NOT `ReconstructedParticles` which Delphes-era
codes alias).

Standard objects (per [D2], [D3]):
1. `pfos = unBoostCrossingAngle(PandoraPFOs, +0.015f)` (POSITIVE per [D2]).
2. `mc   = unBoostCrossingAngleMC(MCParticles, +0.015f)`.
3. `mu_pf = sel_type(13, pfos)` then `sel_p(20.,9999.)(mu_pf)`.
4. Pair selector (standard Z-mass χ²) using `m_Z=91.2` from STRATEGY §2.3.
5. **After** pair selection: re-sort the chosen pair by |p| descending [D3].

Observables (formulas all from STRATEGY §2 / Eq 1.1):
- `m_recoil  = sqrt( (sqrt(s) - E_mumu)^2 - |p_mumu|^2 )` with √s = 240 GeV
- `m_mumu   = invariant mass of selected μμ pair`
- `p_Z      = |p_mumu|` (3-vector magnitude of the dimuon system)
- `p_lead, p_sublead` from p-sorted pair (post [D3])
- `theta_lead, theta_sublead` from same
- `cos_theta_miss` = cos of polar angle of missing 3-momentum
  `p_miss = - sum(p_PFO)`. Computed for diagnostic only ([D6] forbids
  use in cuts/BDT).

Generator-level cross-check:
- For the signal slice, find a `MCParticle` with PDG = 25 (Higgs)
  and the two muons whose parent is a Z → confirm sample identity.
- For each background, dump the top 3 process-defining MC particles
  (e.g., WW: two W bosons; ZZ: two Z; mumu: just the μμ pair).

## 3. Figures to produce (numbered, each is a single (10,10) PDF+PNG)

Single-process figures (signal-only on CLD, log+linear y where
appropriate; legend with N events shown; `mh.label.exp_label("FCC-ee", llabel="CLD Simulation", ...)`):

- **F01** `m_recoil_signal_unboost_compare.pdf` — 3 overlaid signal
  histograms: no unboost / FCCA −0.015 / FCCA +0.015. Annotated with
  fitted Gaussian σ_core in the [123, 127] window for each curve. **This
  is the pitfall #1 verification.** Pass criterion: +0.015 gives mode
  ≤ 125.2 GeV, σ_core ≈ 0.7 GeV.
- **F02** `psort_diagnostic_pre_post.pdf` — 4-curve overlay (input-list
  order vs p-sort order, leading vs sub-leading, signal only). Pitfall
  #2 verification: shows p-sort changes the per-muon-p shape.
- **F03** `m_recoil_signal.pdf` — m_recoil 100–150 GeV, 50 bins, after
  preselection 86<mμμ<96 ∧ 20<p_Z<70.
- **F04** `m_mumu_signal.pdf` — full range 60–120 GeV.
- **F05** `p_Z_signal.pdf` — full range 0–120 GeV.
- **F06** `p_leading_signal.pdf` — 0–120 GeV.
- **F07** `p_subleading_signal.pdf` — 0–80 GeV.
- **F08** `cos_theta_miss_signal.pdf` — −1..+1, 50 bins. **Annotated**
  "diagnostic only — not used in cuts/BDT per [D6]".
- **F09** `gen_truth_signal.pdf` — generator-level: pdg of MC particle
  whose status indicates Z decay; confirm Z → μμ truth content. Two
  panels stacked (sharex=True): `m_Z(gen)` and `m_H(gen)` for μμH.

Signal-vs-background overlay figures (only if Delphes background slice
opens — flagged at runtime):

- **F10** `m_recoil_sig_vs_bkg.pdf` — overlay normalized-shape m_recoil
  for signal (CLD) and 3 backgrounds (WW, ZZ, Z/γ*→μμ). Histtype = step.
- **F11** `m_mumu_sig_vs_bkg.pdf` — same comparison, m_μμ.
- **F12** `p_Z_sig_vs_bkg.pdf` — same comparison, p_Z.
- **F13** `cos_theta_miss_sig_vs_bkg.pdf` — diagnostic.

Variable ranking:
- **F14** `roc_auc_table.pdf` — bar chart of ROC AUC (signal vs each
  background) for each discriminating variable {m_recoil, m_μμ, p_Z,
  p_lead, p_sublead, θ_lead, θ_sublead, π−Δφ, Δθ, |cosθ_miss|}.

If Delphes EOS unavailable, F10–F14 are deferred and noted in the
artifact as "Phase 3 will produce on full background pass".

## 4. Pixi tasks to add / ensure present

The pre-scaffolded tasks reference scripts that don't yet exist —
this executor writes:

- `phase2_exploration/src/read_procdict.py` — JSON dump of selected
  procDict entries with σ × L expected counts.
- `phase2_exploration/src/schema_survey.py` — opens the CLD signal file
  with uproot; dumps `events` tree branch list; for each branch records
  type, jaggedness, N entries, basic non-null stats. Also tests Delphes
  EOS path probe.
- `phase2_exploration/src/schema_podio.sh` — (optional) Key4hep wrapped
  `podio-dump` for collection enumeration.
- `phase2_exploration/src/make_variables_cld.py` — computes variables
  for CLD signal slice via uproot (or via Key4hep python+podio if uproot
  schema is opaque — uproot will be tried first since we are reading
  EDM4hep and uproot supports it). Writes a flat `parquet` cache to
  `outputs/cache_cld_signal_slice.parquet`.
- `phase2_exploration/src/make_variables_delphes.py` — same for one
  Delphes BG slice (signal-vs-background panel feeders). Skip with
  warning if EOS path unreachable.
- `phase2_exploration/src/cutflow.py` — applies the preselection (2 OS
  μ, 86<mμμ<96, 20<p_Z<70, 120<m_recoil<140) and tabulates raw counts +
  weighted (σ × L / N_gen) yields per process.
- `phase2_exploration/src/rank_variables.py` — sklearn ROC AUC computation
  for the ranking bar chart.
- `phase2_exploration/src/plot_all.py` — reads the parquet caches and
  emits all F01–F14 PDFs.
- `phase2_exploration/src/pdf_build_test.py` — writes the AN stub,
  invokes `pixi run build-pdf`, asserts the PDF exists, removes the stub.

All scripts use `logging` + `rich`, no bare `print`. All plot scripts
call `mh.style.use("CMS")` and pass `lint-plots`.

## 5. Self-lint plan

After all plot scripts exist, run `pixi run lint-plots` from the
analysis root and resolve every flagged line before the artifact is
written. Re-run after any plot fix.

## 6. Process discipline

- Append to `experiment_log.md` per discovery (e.g., schema dumped,
  unboost-sign verified at σ ≈ X GeV).
- Append to `phase2_exploration/logs/executor_2026-04-28.md` per
  milestone.
- Commit at logical units:
  1. plan + scaffold scripts
  2. procdict & schema survey complete
  3. CLD slice variables produced
  4. unboost-sign diagnostic verified (pitfall #1)
  5. p-sort diagnostic verified (pitfall #2)
  6. background survey + ranking (or deferred-flag commit)
  7. PDF build test passed
  8. EXPLORATION.md written

## 7. EXPLORATION.md target structure (artifact)

1. Summary + headline numbers (σ_core, mode, AUC ranking).
2. Sample inventory — table of files, trees, branches, N, σ, σL.
3. Data-quality findings.
4. Standard objects — full-sim recipe applied (cite `conventions/fcc_ee.md`,
   pitfalls #1 #2, jeyserma analysis.py 55–77).
5. Variable survey: F01–F14 captioned figures, narrative.
6. Variable ranking table (AUC).
7. Baseline yields after preselection.
8. Strategy revision inputs (if any). Currently I expect none, given
   that Phase 1 already pre-flagged `p8_ee_ZZ_mumu_ecm240` absence and
   the unboost-sign question.
9. PDF build test status.
10. Open issues for the human gate at Phase 4b.

## 8. Risks / unknowns

- **Uproot reading EDM4hep**: EDM4hep collections in EDM4hep ROOT files
  should be accessible via uproot — they're stored as `vector<...>`
  branches. If a particular branch type is opaque (e.g., the ObjectID
  side-collections), the schema-survey script will note that and fall
  back to `podio-dump` (Key4hep) for the layout. Must NOT block the
  variable survey.
- **EOS for Delphes**: not guaranteed reachable from arbitrary AFS hosts
  — the protocol is to *try once* and proceed with the deferral if it
  isn't. Phase 3 has direct EOS access through `fccanalysis run`.
- **uproot vs PyROOT for the unBoost helper**: the helper is a C++ FCCA
  function. To compute it in pure-python at Phase 2 we either (a) do
  the boost analytically — `α = 0.015 rad`, mass-zero limit:
  `E' = γ(E + β px) = E cosh(α) + px sinh(α)`,
  `px' = px cosh(α) + E sinh(α)` (for the +0.015 sign per [D2]) —
  this is cheap and explicit, the "correct" sign per pitfall #1 — or
  (b) run a tiny FCCAnalyses histmaker via the Key4hep environment.
  **Plan:** do (a) — implement the boost in numpy. This makes pitfall
  #1 directly verifiable. Document the formula in the artifact and
  cross-cite jeyserma analysis.py 55–77 as the reference.

## 9. Acceptance gates for this phase

This plan is "executed" when:
1. `outputs/EXPLORATION.md` exists with all 10 sections.
2. All planned figures present in `phase2_exploration/outputs/figures/`.
3. `pixi run lint-plots` returns clean on all phase-2 plot scripts.
4. PDF build test PASSED.
5. `experiment_log.md` has ≥3 incremental entries from this session.
6. Pitfall #1 verified (σ_core under +0.015 ≈ 0.7 GeV, mode ≤ 125.2 GeV).
7. Pitfall #2 verified (visible per-muon-p shape difference).
8. Self-check checklist (see Phase 2 CLAUDE.md) all ticked.
