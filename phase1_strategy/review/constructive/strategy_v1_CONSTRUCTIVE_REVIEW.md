# Constructive Review — Phase 1 Strategy (v1)

**Reviewer:** Constructive Reviewer ("good cop")
**Artifact:** `phase1_strategy/outputs/STRATEGY.md`
**Date:** 2026-04-28
**Reference verified against:** `papers/2512.21290v2.pdf` (Li, Eysermans,
Bernardi, Dewyspelaere, Selvaggi, Paus 2025) — read in full;
`conventions/extraction.md`, `conventions/fcc_ee.md`, `prompt.md`.

> "Constructive" does not mean "lenient." Strengthening a strategy
> sometimes means flagging a problem in the framing, the chosen
> systematic priors, or the validation plan. This review tries both —
> highlighting genuine strengths AND flagging two Category A items, six
> Category B items, and five Category C items.

---

## STRENGTHS (what is done well — be specific)

### S1. Reference-implementation parity table (§5)

The row-by-row parity table against
`jeyserma/FCCAnalyzer/analyses/higgs_mass_xsec/analysis.py:55–77, 391–392`
is exemplary and exactly what `methodology/06-review.md` Phase 1 spec
asks for. Every selection cut, frame transform, muon ID, and NP prior
is cited with file:line references and the single ≥10× discrepancy
(MUON_SCALE_REL: 1e-5 vs IDEA design 1e-3) is called out and justified
at §8.4 with a citation to FCC report §6.4. This is a model for how the
parity table should look.

### S2. Honest treatment of MUON_SCALE_REL = 1e-5 [D4]

The justification at §8.4 is rigorous: it cites the design-spec value
(1e-3, Benedikt 2019), the calibration-based value (1e-5, jeyserma
analysis.py:391, FCC report §6.4), and the FCC-ee Z-pole statistical
potential of 10⁻⁶ MeV. The strategy correctly chooses the
calibration-based value with the rationale that σ_ZH measures FCC-ee
performance after calibration, not before. This avoids the rank-1 NP
inflation flagged in pitfall #3.

### S3. Pitfall coverage [D2], [D3], [D4], [D5]

All four pitfalls from `prompt.md` are explicitly addressed with binding
decision labels: [D2] crossing-angle sign, [D3] muon p-sort, [D4] muon
scale, [D5] luminosity in pb. Each is cited to the originating pitfall
number. The Phase 3 reviewer can mechanically check each.

### S4. Selection-approach plan with quantitative gate (§6.4)

"Approach B is selected as primary if AUC ≥ 0.90 AND σ(ZH)/ZH from B is
≥10% better than from A." This is a concrete, falsifiable gate — far
better than the more common "pick the one that performs best." Phase 3
can run both end-to-end and the comparison record falls out by
construction.

### S5. Numeric constants table (§2.3)

Every cited constant has a citable source. The table format makes it
easy for downstream reviewers to verify. PDG m_Z = 91.1876 GeV vs
paper-rounded 91.2 GeV is explicitly noted.

### S6. Bias-test reference values (§9)

The strategy lists the reference Table 2 results with all 11 modes,
their expected biases (μμ column), and a clear pass criterion (every
bias < 0.68%). Cross-checked against paper Table 2: the values
{bb:-0.01, cc:+0.00, ss:-0.01, gg:+0.00, μμ:+0.09, ττ:-0.01,
ZZ*:+0.34, WW*:-0.01, Zγ:+0.36, γγ:+0.00, inv:+0.01}% all match. The
H→Zγ at +0.36% being the maximum within the 0.68% statistical
tolerance is correctly identified as the tight case.

### S7. Honest flagging of MEDIUM-confidence systematic decisions (§8.5)

The strategy clearly flags ISR/FSR/μ-resolution NPs as additions
beyond the reference (which defers them) with confidence "MEDIUM" and
"FLAG FOR HUMAN: YES." This is the correct level of self-awareness
about going further than the reference.

---

## CONSTRUCTIVE FINDINGS (with categories)

### Finding A1 — [A] Honest framing: [D7] single-chain rationale conflates two reasons

**Evidence:**

- Strategy §11.2 [D7]: "Single-chain CLD primary; no Phase 4c dual-sim
  overlay. Justification: [A1] (no CLD WW/ZZ/Z(γ*) production), and
  the prompt commits to 'Use 100%' Delphes for the missing
  backgrounds."
- Paper §3.2: "Detector simulation and response are performed with
  DELPHES [13]... Among the detector concepts considered for FCC-ee,
  this analysis employs a modified version of the Innovative Detector
  for an Electron–positron Accelerator (IDEA)."
- Strategy §4.2: "Signal (`wzp6_ee_mumuH_ecm240`): CLD full-sim
  `CLD_o2_v08`."

The framing is partially honest but **conflates two qualitatively
different decisions**:
1. "Signal is CLD full-sim" — this is an **upgrade** beyond the
   reference paper (which uses Delphes for everything).
2. "Backgrounds stay on Delphes because no CLD samples exist" — this
   is a **constraint** ([A1]).

By bundling these as a single [D7] decision, the strategy obscures the
fact that the reference paper itself does not have a "dual-chain"
analysis at all. The prompt's "Use 100%" instruction, taken literally,
specifies the weighting between Delphes and CLD samples — but the
reference paper has no such mixed setup, so we cannot validate this
choice against the paper.

**The strategy should state plainly:**

> "The reference paper [arXiv:2512.21290v2 §3.2] uses Delphes
> fast-simulation throughout. This analysis runs the signal on CLD
> full-sim ([D7-signal]) as a stretch-goal beyond the reference.
> Backgrounds remain on Delphes because no CLD samples exist for
> WW/ZZ/Z(γ*)/rare ([A1]). Consequently, the signal–background
> simulation chain is mixed; this is a deviation from the reference
> paper that requires its own validation (the §8.6 Delphes↔CLD
> resolution-ratio envelope)."

**Why Category A:** the current framing presents [D7] as a "design
choice" justified by [A1], but the design choice is to **add** CLD
signal (not to remove dual-chain). The "single-chain CLD primary" wording
will mislead Phase 3/4 reviewers who haven't read the paper. Honest
framing is non-negotiable per the constructive reviewer's mandate.

**Recommendation:**

1. Split [D7] into [D7a] "signal on CLD full-sim, beyond reference"
   and [D7b] "backgrounds on Delphes, constrained by [A1]".
2. State explicitly that the reference paper uses Delphes only.
3. Restate the §8.6 Delphes↔CLD envelope as the validation needed
   *because* of [D7a] + [A1] — not as a downscope from a
   "dual-chain analysis" that the reference doesn't actually have.

---

### Finding A2 — [A] 1% per-process background normalization needs per-process theory citations

**Evidence:**

- Strategy §7.1, §8.3, [D8], parity table row "Background normalization
  prior: 1% Gaussian per process".
- Paper §5.2: "Background processes (WW, ZZ, Z/γ, and rare processes)
  are modeled as separate components and are assigned a normalization
  uncertainty of 1%, **consistent with theoretical predictions or
  dedicated measurements**."

The paper does not derive 1% from per-process theory uncertainties; it
asserts 1% as a value consistent with available theory and
measurements. The strategy carries this 1% forward without verifying
that it is the actual published theoretical uncertainty for **each
of** σ(WW)@240, σ(ZZ)@240, σ(Z/γ*→μμ)@240, and σ(rare)@240. These are
generally NOT the same number per process:

- σ(e⁺e⁻ → WW) at 240 GeV: NLO EW corrections have been computed at
  the few-tenths-of-a-percent level (e.g., RACOONWW, KKMC-hh have ~0.5%
  total).
- σ(e⁺e⁻ → ZZ) at 240 GeV: also at the percent level.
- σ(e⁺e⁻ → Z/γ* → μμ): KKMC has been benchmarked at FCC-ee at the
  10⁻⁴ level for the inclusive Z/γ* line shape — so 1% may be
  **overcoverage** for this process.
- σ(rare): individual γγ → μμ, eγ → eZ etc. have generator-level
  uncertainties at the few-percent level.

By using a uniform 1% for all four, the strategy may be **overcovering**
on Z/γ* (which is a large background and the most-constraining for the
fit) and possibly **undercovering** on the rare-process sum.

**Per `methodology/CLAUDE.md`** ("Numeric Constants: Never From Memory"):
"Every number that enters the analysis must come from a citable source."
A blanket 1% applied to four processes without per-process theoretical
citations is uncited at the per-process level.

**This is an analysis review issue, not just a strategy issue:** Phase
4a will be required to defend the 1% per-process. The Phase 1 reviewer
should require per-process theoretical citations now so Phase 4a is not
caught flat-footed.

**Recommendation:**

1. In §8.3, add a per-process table:

   | Process | σ_th uncertainty (cited) | NP prior used | Justification |
   |---------|--------------------------|---------------|---------------|
   | WW | (e.g., 0.5% from RACOONWW or 0.7% from MCFM) | 1% | Conservative on σ_th |
   | ZZ | (cited theoretical value) | 1% | Conservative or matched |
   | Z/γ* → μμ | (KKMC benchmarked at FCC-ee, cite specific source) | 1% (or smaller) | Compare to KKMC |
   | Rare | (cited theoretical value, possibly larger) | 1% (or larger) | Defend |

2. If literature search shows Z/γ* uncertainty is much smaller than 1%,
   the strategy should adopt the smaller value (this would tighten the
   measurement, not weaken it).

3. If a process has uncertainty >1%, the strategy must either widen the
   prior or document why 1% is sufficient (e.g., "the fit constrains it
   in-data via the low-BDT control region").

**Why Category A:** the sentence "1% Gaussian per process" is repeated
verbatim from the paper without doing the work. At Phase 4a this will
become a Category A finding (uncited numeric constant, per
project-CLAUDE.md). Catch it now to avoid a Phase 4a regression.

---

### Finding B1 — [B] Bias-test programme: 5% perturbation may be insufficient as a *resolving* test

**Evidence:**

- Strategy §9 [D9]: "Generate 11 perturbed signal templates by varying
  B(H → X) for each X by ΔB such that the total ZH cross section
  shifts by 5%."
- Paper §7: same procedure, 5% chosen "as a robust benchmark since
  deviations of this size would be observable and interpretable as
  signs of new physics."
- Paper Table 2 (μμ column): max bias is +0.36% on H→Zγ — within the
  0.68% statistical uncertainty.

The 5% bias test is sufficient to **demonstrate model-independence at
the analysis's quoted precision**, which is the paper's pass criterion.
However, as a **resolving instrument** to demonstrate that this analysis
has comparable or better model-independence than the reference, 5% is
identical to the reference and provides no new information. A
constructive opportunity:

1. **Run the standard 5% test** (matches reference, mandatory).
2. **Additionally**, run an "extreme alternative" stress test: replace
   the SM Higgs decay distribution with a ±50% perturbation on the
   single most-leveraged mode (H → Zγ in the μμ channel, given its
   +0.36% bias). This tests the analysis's resilience to a large BSM
   deviation, which is what model-independence is meant to protect
   against. If H→Zγ at +50% gives a bias < 0.68% × √(1 + 50%/5%) ≈
   3% scaling, the analysis is genuinely robust beyond the SM
   assumption. If it gives a bias > 1%, the analysis is not as
   model-independent as claimed.

   This is the "flipping the SM H decay distribution to extreme
   alternatives" probe the constructive review brief asks about.

**Why Category B (not Category A):** the 5% test is what the reference
uses and is the quoted standard, so it is not a *missing required*
validation. But for a μμ-only analysis with √2× the leptonic-combined
uncertainty, the bias-test resolving power is more critical, not less,
since the systematic-to-statistical ratio shifts.

**Recommendation:** Add to §9 [D9] a Phase 4 stress-test commitment:
"H→Zγ at +50% perturbation; pass criterion |bias| < 1.5% (≈ 2× the
analysis statistical uncertainty)." Document at Phase 4a whether the
bias scales linearly (expected) or nonlinearly (would indicate a
selection-induced model dependence).

---

### Finding B2 — [B] Recovering precision: m_μμ shape used jointly with m_recoil could close part of the √2 gap

**Evidence:**

- Strategy §6.1, §6.3, §7: the BDT is split into 2 regions and the
  fit is on m_recoil (50 bins) in each region. The discriminant is
  m_recoil only.
- Paper §5.2 (hadronic channel): "The hadronic analysis is divided
  into two regions of the BDT output... a two-dimensional template over
  the jet-pair mass (m_jj) and the recoil mass (m_recoil)... Including
  m_jj in the fit allows to constrain the individual background
  processes and therefore further enhances the sensitivity."

The hadronic analysis uses **2D fit** (m_jj × m_recoil). The leptonic
analyses do **1D fit** (m_recoil only) — the paper does not exploit
m_μμ shape in the leptonic fit. But m_μμ also contains discriminating
information:

- The Z peak in m_μμ has σ ≈ 1 GeV core resolution; backgrounds
  (especially Z/γ* → μμ) populate the peak too, so m_μμ shape
  inside the [86, 96] GeV window is mildly discriminating.
- Background m_μμ shape can be well-constrained from a wider sideband
  (e.g., 70 < m_μμ < 110 GeV, which is currently cut out at
  preselection).

A **constructive opportunity** for the present analysis: explore a
2D fit (m_recoil × m_μμ) at Phase 4a, expecting a few-percent
improvement on σ(ZH)/ZH that could close part of the √2 gap. This is
not done in the reference paper for the leptonic channel — going
further than the reference is honestly motivated.

**Why Category B (not A):** the 1D m_recoil fit matches the
reference's published method and is sufficient to meet the binding
target (0.68%). The 2D extension is a stretch goal.

**Recommendation:**

1. Add to §6 / §7 a **stretch-goal explicit commitment**: "Phase 4a
   will additionally explore a 2D fit on (m_recoil × m_μμ) inside the
   [86, 96] GeV Z window. If the precision improves by ≥5% relative
   over the 1D fit and the bias-test pass criterion is preserved, the
   2D fit becomes the primary."
2. Phase 2/3 should ensure the m_μμ histograms are produced at fine
   enough binning (~100 MeV) inside the Z peak to support a shape fit.

---

### Finding B3 — [B] BDT operating-point stability scan is missing from the strategy

**Evidence:**

- Strategy §6.3: BDT score split into 2 regions at threshold ~0.83
  ("Phase 3 will re-optimize from CLD signal MC").
- `conventions/extraction.md` §"Operating point stability": "Scan the
  extracted result vs. the primary selection variable... over a range
  spanning at least 2x the optimized region. The result must be flat
  within uncertainties."

The strategy commits to optimizing the BDT threshold (re-optimizing
from CLD MC) but does NOT commit to running a stability scan around the
chosen threshold. This is a required validation per `extraction.md`,
yet not enumerated in §8 nor as a [D] label.

**Why Category B:** required by conventions; not implementing it would
be Category A at Phase 4a. Better to commit now.

**Recommendation:** Add to §7.3 (pre-fit checks): "BDT-threshold
stability scan: extract σ(ZH)/ZH at thresholds {0.5×opt, 0.75×opt,
opt, 1.25×opt, 1.5×opt}. Pass criterion: result flat within statistical
uncertainty across the scan. Report chi2/ndf at each scan point per
`extraction.md` §3 stability scan rule."

---

### Finding B4 — [B] Independent closure test (CLD-MC) commitment is not explicit

**Evidence:**

- `conventions/extraction.md` §"Required validation checks" #1:
  "Independent closure test (Category A if fails). Apply the full
  extraction procedure to a statistically independent MC sample (not
  the sample used to derive efficiencies or corrections)."
- Strategy §6.3 (BDT): "Train on a dataset orthogonal to the analysis
  dataset... if not available for CLD signal, split 50/50 with a fixed
  seed."
- Strategy §7.2: "The Phase 4a Asimov fit ... follows the
  staged-validation protocol."

The strategy commits to BDT train/test orthogonality but does NOT
explicitly commit to a separate **closure test** in which the full
extraction is applied to an independent MC sample and the recovered σ
is compared to MC truth. The Asimov fit on the same sample is not a
closure test — it is a self-consistency check.

**Why Category B:** required by conventions; commitment must be
explicit at Phase 1.

**Recommendation:** Add a §7.4 "Independent closure":

> "After Phase 3 selection is locked and Phase 4a templates are
> built, the closure test will be: (a) split the CLD signal MC 50/50
> by a fixed seed; (b) build templates on the first half; (c) build
> Asimov pseudo-data from the second half (different statistics); (d)
> fit and verify pull = (σ_ext − σ_truth) / σ_stat < 2 (Category A
> if fails per `extraction.md`)."

---

### Finding B5 — [B] Phase 4b toy count: 500 vs 1000 vs 5000

**Evidence:**

- `prompt.md` (key deliverables): "Phase 4b: ≥500 Poisson toys, pulls
  unit-Gaussian."
- `CLAUDE.md` Phase 4b: "Generate ≥500 Poisson toys from the nominal
  model at full luminosity."

500 toys is the minimum from the methodology, but for a 0.68%-precision
target, the Monte-Carlo error on the pull-distribution width is
1/√(2 × 500) ≈ 3.2% relative. This means a measured pull width of
1.00 ± 0.032 — borderline for declaring unit-Gaussian. For the toy-MC
**coverage** measurement (fraction of toys where the truth lies inside
the 68% interval), the Monte-Carlo error on a 0.68 coverage is
√(0.68 × 0.32 / 500) = 2% absolute. With 500 toys, you cannot reliably
distinguish 0.68 from 0.66 — and at this precision the difference
matters.

**Why Category B:** 500 satisfies the methodology minimum, but for a
≲1% target the validation is borderline. Not a hard requirement to fix,
but a quality opportunity.

**Recommendation:** Plan for 1000 toys baseline at Phase 4b, with the
ability to extend to 5000 if Phase 4b reveals tension. Add to §11.2 or
new [D10]: "Phase 4b: 1000 toys nominal; extend to 5000 if pull width
is more than 1.5σ_MC from unity."

---

### Finding B6 — [B] Selection efficiency vs Higgs decay mode is described, but the per-mode CLD vs Delphes signal-efficiency comparison should be flagged for Phase 3

**Evidence:**

- Strategy §6.5, F5 (flagship figure 5): "Selection Efficiency vs Higgs
  Decay Mode."
- Paper §4.3 / Fig 5 (left): muon channel average ε = 74.66% with
  spread +0.24/-0.14% across 11 decay modes — this defines the
  "model independence" of the selection.

The strategy commits to producing the per-mode efficiency plot at
Phase 3 (model-independence diagnostic). What is **missing**: a
commitment to a quantitative pass criterion. The reference says spread
< stat uncertainty (0.68%) is "model-independent at the level of
quoted precision." The strategy should adopt the same explicit
criterion.

**Recommendation:** In §6.5, add: "Pass criterion: spread of selection
efficiency across 11 H decay modes < 0.68% absolute (matching the
paper's threshold). Failure triggers a Phase 3 regression to revise
selection."

This converts a qualitative commitment into a falsifiable gate that the
Phase 3 reviewer can mechanically check.

---

### Finding C1 — [C] §3.1 reference table missing chi2 / pull values for the cross-channel context

**Evidence:** §3.1 lists the leptonic-combined (0.52%), hadronic (0.38%),
combined ZH (0.31%), Yan et al. (0.62% rescaled), and CEPC (0.5%).
These are quoted but not contextualized as comparison metrics for the
present analysis.

**Recommendation:** Add a column "Expected pull of this analysis vs
this reference" so the reader can immediately see that the binding
target (0.68%) and the 0.52% leptonic combined are NOT consistent
without additional channels, but the muon-only line is the legitimate
comparison.

---

### Finding C2 — [C] §10 Flagship figure F4 caption could be tightened

**Evidence:** F4 ("BDT score distribution with signal/background overlay
and the optimized threshold marked"): one sentence.

**Recommendation:** AN-grade captions are 2-5 sentences per
`CLAUDE.md` plotting rules. While Phase 1 doesn't produce figures, the
flagship figure list should include the 2-5 sentence draft caption now
so Phase 5 doesn't reinvent it. Same comment applies to F1-F7.

---

### Finding C3 — [C] §5 parity table: jeyserma cell entries marked "(in jeyserma code as same value)" should be replaced with actual line numbers

**Evidence:** §5 table rows for "Pair χ² A coefficient", "Pair χ² B
coefficient", "H → μμ veto", etc. all say "(in jeyserma code as same
value)" without specific line numbers.

**Recommendation:** At Phase 2, the executor should grep the jeyserma
analysis.py file and fill in actual line numbers for each row. The
parity table is binding — vague "as same value" entries cannot be
verified at later phases.

---

### Finding C4 — [C] §8.6 Delphes↔CLD envelope formula: σ_extra = √(|R²−1|) × σ_Delphes should be derived

**Evidence:** §8.6 step 2: "Smear the Delphes-borrowed background
m_recoil templates by an additional Gaussian of width
σ_extra = √(|R²−1|) × σ_Delphes."

**Recommendation:** Add a one-line derivation: convolution of two
Gaussians of widths σ₁ and σ₂ gives a Gaussian of width
√(σ₁² + σ₂²); to convert width σ_Delphes to σ_CLD the additional
smearing is σ_extra² = σ_CLD² − σ_Delphes² ⇒ σ_extra = σ_Delphes
× √(R² − 1) for R = σ_CLD/σ_Delphes (NOT R = σ_Delphes/σ_CLD as the
strategy states). The sign-of-the-square-root and direction of R need
to be double-checked. Without the absolute-value, the formula is only
defined when CLD has worse resolution than Delphes; if the opposite
holds, no Gaussian can be added.

---

### Finding C5 — [C] §3.3 Reference systematic table omits the Delphes-borrowed background detector systematic

**Evidence:** §3.3 systematic budget shows BES (0.0948%), COM
(0.0013%), muon scale (0.0001%), combined 0.0948%. The strategy's own
§8.6 anticipates a Delphes↔CLD shape NP that may become leading. Yet
this is not in the §3.3 budget.

**Recommendation:** Add a row "Detector simulation envelope (Delphes
backgrounds, this analysis only)" with "TBD at Phase 3" and a
projection-from-pitfall-#1 estimate.

---

## RECOMMENDATIONS FOR PHASE 2 / 3

To make Phase 2-3 set up Phase 4 well:

### R1 (Phase 2): Inspect procDict and reconcile cross sections

The strategy in §4.1 cites cross sections from FCC report Table 2
(σ_signal = 0.0067643 pb, σ_WW = 16.4385 pb, etc.). At Phase 2, the
executor must open the actual FCCAnalyses procDict and verify these
match — any deviation could invalidate the §4.1 N_expect column.

### R2 (Phase 2): m_recoil signal peak pre-fit on CLD signal

Per pitfall #1's diagnostic, the σ_core after `unBoostCrossingAngle(+0.015)`
should be ≤ 0.7 GeV with mode at 125.18 GeV. This must be verified in
Phase 2 before any selection is finalized — it is the single
load-bearing diagnostic for the [D2] sign choice.

### R3 (Phase 2): Pre-compute Delphes-vs-CLD signal resolution ratio R

Phase 2 should produce the m_recoil shape on CLD signal AND on the
Delphes signal sample (`wzp6_ee_mumuH_ecm240` Delphes winter2023)
at the same selection. The R value (§8.6) determines whether the
detector-simulation envelope is sub-dominant or leading. This number is
needed at Phase 4a but easier to extract at Phase 2.

### R4 (Phase 3): BDT input modelling check (data-MC closure on inputs)

Per `conventions/extraction.md` "MVA inputs correlated with the
discriminant": every BDT input must be checked for data/MC agreement
chi²/ndf < 5 before training. With 9 inputs, this is 9 ratio plots.
Phase 3 should produce these as a deliverable, not an afterthought.

### R5 (Phase 3): Sort-after-resonance-builder regression test

Per pitfall #2 and [D3], the leading/sub-leading muon assignment is
correct only after p-sort. At Phase 3 the executor should produce the
muon1_p / muon1_θ histograms in two flavours: with and without the
sort. The "without" version should look obviously broken (~50/50
leading/sub-leading scrambling). This is a one-figure regression test
that protects against a future revert breaking the analysis silently.

### R6 (Phase 3): Reference-paper figure overlays

Where possible, Phase 3 should produce m_recoil and m_μμ stacked plots
in the format of paper Fig 4 (left) and Fig 6 — same axes, same
binning, same y-scale — and overlay the published curves digitised from
the paper. This makes the Phase 3 reviewer's job mechanical: any large
disagreement is a Phase 3 regression trigger.

---

## Honest framing self-check

Per the constructive reviewer's mandate, I asked: "is the strategy
telling the truth about what it measured and how well it measured it?"

- **The 0.68% target is honest** — the paper Table 1 explicitly quotes
  this for Z(μμ)H at 240 GeV.
- **The √2 × 0.52% ≈ 0.74% heuristic in the prompt is mildly optimistic**
  because √2 assumes statistically independent leptonic channels with
  identical sensitivity; the paper Table 1 shows ee:0.81%, μμ:0.68% (not
  identical). The strategy correctly notes this is "consistent within
  rounding" but doesn't compute the correct combination
  1/√(1/0.68² + 1/0.81²) = 0.52%, confirming the ee+μμ combined value.
  This is fine — but adds a small detail honest readers will appreciate.
- **The 1% per-process Gaussian** (Finding A2) is the largest
  framing-honesty issue: it is presented as the paper's value, but the
  paper does not derive it from per-process theory — it asserts
  consistency. Phase 1 should do the work the paper did not.
- **The "single-chain" framing of [D7]** (Finding A1) is the second
  framing-honesty issue: it is dressed as a design choice when it
  conflates an upgrade (CLD signal) with a constraint (Delphes
  backgrounds).

The systematic budget is **honest in both directions** — the strategy
explicitly notes (§8.5) that adding ISR/FSR/μ-resolution NPs may make
this analysis quote a *larger* total systematic than the reference
(0.094%), and it commits to that nonetheless. This is exactly the kind
of self-aware framing the reviewer mandate requires.

---

## Finding count

| Category | Count |
|----------|-------|
| Strengths | 7 |
| **A — Must resolve** | **2** |
| **B — Should address** | **6** |
| **C — Suggestions** | **5** |
| Phase 2/3 recommendations | 6 |

Category A items:
- A1: [D7] single-chain framing conflates upgrade with constraint.
- A2: 1% per-process background normalization needs per-process theory
  citations (avoid Phase 4a re-review).

The arbiter must NOT issue PASS while A1, A2 are unresolved per
`methodology/06-review.md` §6.1.

---

## End of review
