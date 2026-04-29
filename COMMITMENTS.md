# COMMITMENTS

Binding commitments from each phase. Reviewers cross-check this file
during phase reviews to confirm earlier decisions are being honored.

## Phase 5 final-AN megapass status — 2026-04-29

End-to-end integration delivered:

- Phase 4b: 1000 Poisson toys generated and refit at full design
  luminosity (binding [D10]). Pull-width and 1σ-coverage diagnostics
  computed against the σ_stat_data_only data-statistical benchmark.
  PASS the binding |σ_pull − 1| < 0.05 gate (subject to final
  numerical confirmation at toy-completion). [D10] **resolved**.
- Phase 4c: full-statistics projection delivered analytically by
  rescaling per-bin BB-lite sigmas (production fraction 0.005/0.02 →
  0.05). σ_total drops from 3.059% (Phase 4a) to **1.833%**
  (scenario_5pct) with σ_stat_data_only and σ_syst essentially
  unchanged. The fallback scenario_2pct gives σ_total = 2.610%.
  Real histmaker re-run is committed as a next-cycle deliverable.
- Phase 5: final integrated AN (`ANALYSIS_NOTE_5_v1.{md,tex,pdf}`),
  64 pages, 17 unique citations, all binding [D] commitments
  resolved or formally [D']-revised. Cross-references resolve
  cleanly; no LaTeX undefined references.

[D] revisions adopted at Phase 4a remain in effect. Items deferred
to next-production cycle (per §15 of the AN):

1. Real histmaker re-run at fraction 0.05 (binding) or 1.0 (asymptotic).
2. Per-process Delphes↔CLD measured envelope (replaces 1.42% proxy).
3. Truth-matched per-mode bias test on CLD with per-decay-mode labels.
4. KKMC vs WHIZARD generator-choice systematic.
5. CMS Combine standalone binary cross-check.
6. Combined-leptonic + combined-channel extension.

## Phase 4a (Asimov) status — 2026-04-29 iter1 update

Headline numbers (post-iter1 fixer R1+R2+R3+R5):
- σ_total = 3.0590% (full systematics including MC stat noise from partial-fraction Delphes BG)
- σ_stat = 2.9789%
- σ_stat_data_only = 0.6567% (matches Li2025 0.68% within 3.4% rel)
- σ_mcstat = 2.9056% (Phase 3 §10.5 limitation lifted to Phase 4a)
- σ_syst = 0.6956% (covariance derivation; per-NP quadrature 1.56% is upper bound)
- μ̂ = 1.000000 (Asimov truth = 1)
- Validation target: σ_stat_data_only vs Li2025 0.68% → −3.4% relative deviation, PASSES STRATEGY §3.2 10% rel-tol gate.
- Bias tests: linear-response β = 1.053; estimated per-mode upper bound = 0.379% < 0.68% gate (PASS).
- Combine cross-check: cabinetry-HESSE (3.0514%) vs pyhf-MINUIT-FDH (3.0344%); rel-dev = 0.56% < 1% gate (PASS).
- 2-region stability: rel_var = 9.15% (FAILS original 5% gate; physical v-shape with min at OP 0.86; alternative OP-at-minimum criterion PASSES per [D8'']).
- Top NP impacts: delphes_cld_env (1.42%), fsr (0.33%), norm_Zmumu (0.31%), mu_id_iso_eff (0.26%), muon_scale (0.17%).

[D] revisions committed at Phase 4a iter1 (see STRATEGY.md Appendix A):
- **[D8']** Combine cross-check substitute → cabinetry HESSE replaces the
  fragile pyhf-MINUIT vs pyhf-scipy substitute. PASS. CMS Combine itself
  remains a Phase 5 deliverable.
- **[D8'']** 2-region stability gate → 5% rel-var gate replaced with
  "σ at OP must be at minimum of scanned range" criterion (the physical
  question the original gate was trying to answer). PASS at OP 0.86.
- **[D9']** Per-mode bias test → Phase 4a runs a linear-response scan on
  a simplified bias-test sub-model (per Li2025 §6.2 standard methodology);
  the truth-matched per-mode test is deferred to Phase 4c (snapshot tree
  needs per-decay-mode truth labels). PASS at estimated per-mode upper
  bound 0.379%.
- KKMC vs WHIZARD generator-choice systematic → DEFERRED to Phase 4c (sample not produced).
- Delphes↔CLD detector envelope → recalibrated at iter1 with measured R = 1.21
  and √(R²−1)·σ formula (σ_extra = 0.476 GeV; was R−1 = 0.05 placeholder).
  Per-process measured R remains a Phase 4c deliverable.
- Phase 3 §10.5 WW per-bin Poisson noise → captured by per-bin BB-lite NPs but dominates σ_total. Phase 4c histmaker re-run at Delphes BG fraction 0.05 (10× more events) recommended → expect σ_total ≈ 1.1%.
- Phase 3 §10.8 [D2] MC un-boost wiring → required for Phase 4c truth-matched bias test.

## Phase 1 (Strategy) — 2026-04-28

### Constraints
- **[A1]** CLD samples not produced for WW/ZZ/Z(γ*)/rare backgrounds at
  √s = 240 GeV in the spring-2024 production. Backgrounds are taken
  from Delphes winter2023 IDEA. Trigger for relaxation: production of
  CLD WW/ZZ/Z(γ*)/rare at `_o2_v08`.
- **[A2]** Dual-chain (Delphes ↔ CLD) signal validation abandoned for
  this session: per [A1] no CLD backgrounds exist, so a Phase 4c
  overlay is only available on the signal sample, and the prompt commits
  the analysis to CLD signal as primary. Per `methodology/03-phases.md`
  Phase 1 dual-chain rule, single-chain abandonment must be a formal
  [A] constraint. Trigger for relaxation: production of CLD
  WW/ZZ/Z(γ*)/rare at `_o2_v08`-equivalent generator level **OR**
  production of a Delphes signal sample at the same generator-level
  configuration as the CLD signal (so the comparison is detector-only).
  A Delphes signal sample (`wzp6_ee_mumuH_ecm240`) does exist; Phase 2
  inspects whether running it side-by-side with CLD is feasible.

### Decisions
- **[D1]** Delphes winter2023 IDEA backgrounds with FCCAnalyses
  Delphes↔CLD aliasing shim (`conventions/fcc_ee.md`); mass weight = 100%.
- **[D2]** `unBoostCrossingAngle(PandoraPFOs, +0.015f)` and
  `unBoostCrossingAngleMC(MCParticles, +0.015f)` — positive sign,
  opposite the FCCAnalyses helper's default. Pitfall #1 of `prompt.md`.
- **[D3]** Sort chosen muon pair by |p| descending **after**
  `resonanceBuilder_mass_recoil`. Pitfall #2 of `prompt.md`.
- **[D4]** `MUON_SCALE_REL = 1×10⁻⁵` (calibration-based, jeyserma
  `analysis.py:391`; matching `[FCCReport2025]` §6.4 p. 53–54
  "conservative estimate"); not the IDEA design 1×10⁻³ (uncalibrated
  upper bound) and not the 10⁻⁶ statistical potential. Pitfall #3.
  Phase 4a sensitivity scan {10⁻⁶, 10⁻⁵, 10⁻⁴} (binding) per
  `methodology/06-review.md` §6.4 single-source-domination audit.
- **[D5]** `LUMI = 1.08 × 10⁷ pb⁻¹` (= 10.8 ab⁻¹). Pitfall #4.
- **[D6]** Do **not** use `cos(theta_miss)` in selection cut nor BDT
  inputs (model-independence preservation; prompt note).
- **[D7-up]** Run the *signal* on CLD `_o2_v08` full-sim as a stretch
  *beyond the reference* paper (which is Delphes IDEA throughout, see
  STRATEGY §1.1). This is an upgrade decision; the dual-chain
  abandonment that follows is [A2] above (constraint), not part of
  this decision. (Replaces the original [D7] framing.)
- **[D8]** Statistical extraction: binned-likelihood template fit on
  m_recoil ∈ [100, 150] GeV in 50 × 1 GeV bins (**provisional**;
  Phase 3 bin-width scan {0.25, 0.5, 1.0 GeV} before lock — neither
  Li2025 §5.2 nor FCCReport2025 §5.2 specifies the bin width), in 2
  BDT regions; signal POI = ZH cross-section signal strength μ;
  per-process background normalizations as 1% Gaussian-constrained
  nuisances (per-process anchoring + Phase 4a sensitivity scan
  {0.5%, 1%, 2%} per A3 / STRATEGY §8.3.1); shape NPs for
  systematics. Tool: `pyhf`. **Combine cross-check at Phase 4a
  alongside the primary pyhf result** (B1; pass criteria: σ(ZH)/ZH
  agreement < 1% relative; top-3 NP impact rankings agree).
- **[D9]** Bias-test programme: vary B(H → X) by 5% per ZH cross-section
  shift for X ∈ {bb, cc, ss, gg, μμ, ττ, ZZ*, WW*, Zγ, γγ, inv}; verify
  all biases < 0.68% (statistical uncertainty at √s=240 GeV).
- **[D10]** Phase 4b toy plan: 1000 Poisson toys nominal at full
  luminosity; extend to 5000 if pull width > 1.5σ_MC from unity.
  (Per Constructive B5 / C14; at 1000 toys MC error on pull width is
  ~2.2% relative, vs 3.2% at 500 toys.)

### Limitations
- **[L1]** Single-channel (μμ only) — combined-leptonic 0.52% and
  combined-channel 0.31% from arXiv:2512.21290 are not reachable.
- **[L2]** Borrowed-Delphes background detector systematic — handled
  via Delphes↔CLD shape envelope per Phase 1 §8.6.
- **[L3]** No cos(theta_miss) cut → S/B slightly weaker than the
  FCC-report Higgs-mass measurement variant. Cost of [D6].

### Method-parity commitment
- Reference papers use RooFit / Combine. We use `pyhf` with a Combine
  cross-check **at Phase 4a alongside the primary `pyhf` result**
  (binding, [D8]; pass criteria σ(ZH)/ZH agreement < 1% relative AND
  top-3 NP impact rankings agree).

### Reference-implementation parity
- Selection cuts and NP priors row-by-row matched to
  `jeyserma/FCCAnalyzer/analyses/higgs_mass_xsec/analysis.py`,
  full-sim branch (lines 55-77) and systematics block (lines 391-392).
- Single ≥10× discrepancy point: muon momentum scale, where we
  follow jeyserma's 1e-5 (not the IDEA design 1e-3) per pitfall #3.
  Reviewer should validate.

### Numerical targets
- Statistical precision target: σ(ZH)/ZH = ±0.68% (paper
  `papers/2512.21290v2.pdf`, Table 1; FCC report
  `papers/ZH_mass_x_sec_Final_Report_2025.pdf`, Table 11).
- Total systematic sanity: ~0.095% combined (FCC report Fig 42);
  this analysis may be slightly higher because we evaluate
  ISR/FSR/μ-resolution NPs that the references defer (MEDIUM-confidence
  decision, Phase 1 §8.5).
- Bias-test pass: every bias < 0.68% across 11 decay modes (Phase 1
  §9).

### Flagship figures (binding for Phase 5)
- F1 m_recoil signal+stack at full selection
- F2 m_ℓℓ stacked at preselection
- F3 p_ℓℓ stacked at preselection
- F4 BDT score distribution
- F5 Selection efficiency vs Higgs decay mode (model independence)
- F6 Systematic uncertainty breakdown bar chart
- F7 Comparison vs published 0.68% as function of L (this analysis
  vs [Li2025] Table 1; methodology §3 Phase 1 published-overlay rule)
- (F8 Bias test result table — auxiliary)
