# Critical Review — Phase 1 Strategy (zh_recoil_mumu)

**Reviewer role:** Critical (bad cop)
**Session:** 2026-04-28 phase1 critical review
**Artifact under review:** `phase1_strategy/outputs/STRATEGY.md`
**Plan reviewed:** `phase1_strategy/outputs/plan.md`
**Upstream artifacts:** `prompt.md`, `COMMITMENTS.md`, `experiment_log.md`,
`papers/2512.21290v2.pdf`, `papers/ZH_mass_x_sec_Final_Report_2025.pdf`
(table of contents and Section 3.2 verified for the published paper).

This review applies the SHOW YOUR WORK rule: every "verified" claim
cites a STRATEGY.md line (or paper page / convention bullet).

---

## Verdict (preview)

**ITERATE.** A substantial number of Category A items must be resolved
before this strategy can serve as a binding input to Phase 3 and Phase 4.
The most consequential issue is a fundamental mismatch between the
analysis design (CLD full-sim primary signal + Delphes-borrowed
backgrounds) and the reference paper's setup (DELPHES IDEA throughout),
which silently invalidates the parity argument that justifies
[D7] (single-chain), [L2] (Delphes-borrowed-bkg shape envelope), and
the "10⁻⁵ from Z-pole calibration" prior for [D4]. This must be
explicitly named in the strategy before Phase 3 starts.

A second class of issues concerns priors and numbers quoted as
"published" that are in fact internal-report numbers (BES 1%, ±2 MeV
COM, the µ-resolution "±10%" envelope, the lumi 10⁻³, the 1% per-process
background norm). For each, the prior magnitude IS the analysis result
in disguise, so the cited source must be an actual measurement or a
specific FCC report subsection — not "FCC report Section 6.1" with no
page or quotation.

Findings: **9 Category A**, **9 Category B**, **6 Category C**.

---

## A. Category A — must resolve

### A.1. Detector-simulation mismatch with reference paper not flagged

**Evidence.**
- STRATEGY.md L8: "Primary simulation: CLD full-sim (`CLD_o2_v08`) for
  the signal".
- STRATEGY.md L246 ("Same — full-sim aliases (vs Delphes)") and the
  parity table generally treat the full-sim branch of the jeyserma code
  as the reference.
- **Reference paper (arXiv:2512.21290v2) §3.2 "Detector response", p. 5:**
  "Detector simulation and response are performed with DELPHES, a fast
  simulation package … the analysis employs a modified version of the
  Innovative Detector for an Electron–Positron Accelerator (IDEA)."
  No CLD full-sim is used in the reference paper.
- Paper §6, Conclusion (p. 19): "the IDEA detector concept" — confirms
  Delphes-IDEA throughout.
- Strategy nowhere states that the reference paper itself is Delphes-only;
  it reads as if the parity table is row-by-row matched to a paper that
  was already CLD full-sim.

**Why this is Category A.** The strategy's three load-bearing claims —
"reference precision is 0.68% on Delphes" → "we will reach 0.68% on CLD",
"jeyserma's 10⁻⁵ scale prior is the right one for our setup", and
"the only systematic added by switching to CLD is a Delphes↔CLD shape
envelope on the borrowed bkg" — all assume that the reference paper
result and the reference parity-code path are CLD. Neither is true:
the paper is fully Delphes IDEA, and the jeyserma `if 'FullSim' in
dataset.name:` branch the prompt cites is a *parallel* code path that
is not the one underpinning the published 0.68%. Without this stated
explicitly, Phase 3/4 reviewers cannot distinguish "we matched the
reference" from "we did something different and assumed it would
produce the same precision".

**Remediation.** Add a paragraph at the top of §1 or §3 stating:
(i) the reference paper uses Delphes IDEA fast sim throughout (cite
arXiv:2512.21290v2 §3.2 p. 5); (ii) this analysis chose CLD `_o2_v08`
for signal (a different detector simulation, not used to derive 0.68%);
(iii) the binding precision target therefore carries a chain-mismatch
caveat, and the parity table compares to the jeyserma code's full-sim
branch which is not the branch that produced the published numbers.
Either re-target to Delphes-IDEA primary (matching the paper) or
elevate this mismatch to a named [A] constraint, with "primary signal
sim differs from reference" stated upfront.

---

### A.2. Method parity to combine/RooFit not satisfied as written

**Evidence.**
- STRATEGY.md §12 (L646–667) commits to `pyhf` with a Combine cross-check
  "at Phase 5 or earlier if Phase 4a finds anomalies."
- `methodology/03-phases.md` §Phase 1 "Method parity" L228–243:
  "If published analyses used a more sophisticated method … the strategy
  must either (a) commit to using the same or better method, or
  (b) justify why a simpler method is adequate AND commit to
  implementing the published method as a cross-check. … Silent
  downscoping … is Category A at review."
- Per the methodology, "as a cross-check" means **alongside the primary
  result** — not "later if anomalies are found". The current §12 wording
  is conditional: a Combine cross-check only happens if Phase 4a
  trips, OR unconditionally at Phase 5.

**Why Category A.** A cross-check committed only after Phase 4a is past
review cannot serve its review purpose at Phase 4a (see
methodology §6.4 Phase 4a "statistical methodology audit"). pyhf and
combine are nominally HistFactory-equivalent; in practice
constraint-term conventions (gaussian vs gaussian_constraint),
Barlow-Beeston (autoMCStats vs combine `--barlow-beeston-lite`),
and asymptotic-vs-toy CLs handling differ. A cross-check "if
anomalies appear" is not a cross-check.

**Remediation.** Commit to a Combine (or `HiggsAnalysis-CombinedLimit`)
fit as a cross-check produced **at the same time as the primary
Phase 4a Asimov result**. Clarify acceptance criterion: σ(ZH)/ZH must
agree between pyhf and combine within 1% relative, and the per-NP
impact rankings must agree on the top-3. Move this commitment into
COMMITMENTS.md alongside [D8].

---

### A.3. Background-norm 1% prior is not justified, just copied

**Evidence.**
- STRATEGY.md §8.3 row "Background normalization (per-process)":
  "1% Gaussian on each of WW, ZZ, Z/γ*, Rare independently (paper §5.2;
  uncorrelated across processes). [D8]"
- STRATEGY.md §7.1 (L367–369): "Each background process … carries its
  normalization as a Gaussian-constrained nuisance with σ = 1% (paper
  Section 5.2; see Section 8.3 below)."
- Paper §5.2, p. 14 (verified): "Background processes (WW, ZZ, Z/γ,
  and rare processes) are modeled as separate components and are
  assigned a normalization uncertainty of 1%, **consistent with
  theoretical predictions or dedicated measurements**." (emphasis
  added).
- The paper does not name the dedicated measurements or the theoretical
  prediction whose uncertainty is 1%. The strategy inherits the 1%
  without naming the underlying source either.
- Per project CLAUDE.md "Numeric Constants: Never From Memory":
  "Every number that enters the analysis must come from a citable
  source. … At review, any uncited numeric constant is Category A."

**Why Category A.** The 1% per-process prior is a *dominant constraint*
on the fit (it is the only background normalisation uncertainty, since
WW/ZZ/Zγ* sit under the m_recoil peak on the wrong side of 125 GeV
only weakly). If the actual theory uncertainty on σ(WW@240 GeV) is, say,
0.5% or 2%, the σ(ZH) precision will move accordingly. "The paper
quotes 1%" is an authority argument, not a citation.

**Remediation.** Identify the specific source for each process:
- σ(WW@240 GeV): cite the WW theory cross-section reference (e.g.,
  Denner & Dittmaier RACOONWW NNLO uncertainty if used by the paper,
  or the FCC-ee feasibility study estimate).
- σ(ZZ@240 GeV): cite the corresponding theory paper.
- σ(Z/γ*→μμ@240 GeV): cite WHIZARD/KKMC (this is computable to ≪1%).
- σ(rare): document that 1% is conservative.

If the strategy cannot attach a citation to each, note explicitly
that the 1% is inherited from the reference paper and is
provisional pending a Phase 4 sensitivity test (vary 1% → 0.5% and
1% → 2%, report dσ_ZH).

---

### A.4. "Muon momentum scale 10⁻⁵" prior cited to "FCC report §6.4" without exact value or measurement

**Evidence.**
- STRATEGY.md §8.4 (L437–460): Justifies 10⁻⁵ via:
  - "FCC report §6.4: '100M Z bosons from the radiative return, hence
    the statistical potential to determine in-situ the scale with a
    relative uncertainty of 0.11 MeV / 90 GeV = 10⁻⁶, comparable to
    the Z mass relative uncertainty'; '10⁻⁵ as a conservative estimate'."
- FCC report (Final Report 2025) ToC verified: §6.4 is titled "Lepton
  momentum scale (LEPSCALE)", p. 53. The strategy quotes §6.4 in a
  way I cannot independently verify by ToC alone.
- Pitfall #3 in `prompt.md` is unambiguous: 1×10⁻⁵, citing
  jeyserma:391–392.
- The strategy and the prompt agree on the *value*. But the strategy's
  quoted derivation chain — "100M Z bosons → 0.11 MeV / 90 GeV = 10⁻⁶"
  — is not pulled verbatim from the FCC report's §6.4 in any text the
  reviewer can audit; it is presented in quotation marks but with no
  page number.
- A 10⁻⁶ vs 10⁻⁵ vs 10⁻³ choice spans 3 orders of magnitude. The
  difference between 10⁻⁵ (jeyserma's *implementation*) and 10⁻⁶
  (the strategy's stated *physics potential*) is itself a factor of
  10 in the rank-1 systematic. The strategy uses 10⁻⁵ but its quoted
  derivation argues for 10⁻⁶. This must be reconciled.

**Why Category A.** This is the binding precision-critical NP. Per
methodology §3 Phase 1 "Reference-implementation parity table" and
§6.4 "Single-source-domination audit", a ≥10× discrepancy on a
precision-critical NP between the design spec and the reference code
must be resolved with which value is right and why. The strategy
acknowledges the 10⁻³→10⁻⁵ jump but glosses 10⁻⁵→10⁻⁶ in the same
paragraph.

**Remediation.**
1. Quote the FCC report §6.4 paragraph verbatim with page number, or
   cite a measurement that supports 10⁻⁵.
2. Reconcile the 10⁻⁵ vs 10⁻⁶ figures: state which is the prior to
   use, and at Phase 4a perform a tightening-by-10× sensitivity check
   (per methodology §6.4 Phase 4a "Single-source-domination audit").
3. Add a Phase 1 commitment that, at Phase 4a, the muon-scale NP rank
   and impact will be reported even if it ends up sub-dominant — the
   audit must run regardless of the assigned prior.

---

### A.5. Single-chain decision [D7] not formally elevated to an [A] constraint

**Evidence.**
- STRATEGY.md L617–622 §11.2: "[D7] Single-chain CLD primary; **no**
  Phase 4c dual-sim overlay. Justification: [A1] (no CLD WW/ZZ/Z(γ*)
  production) … If challenged, escalate to the orchestrator."
- `methodology/03-phases.md` §Phase 1 "Dual-chain plan (binding)"
  L284–294: "If one chain is genuinely unavailable (no generator
  sample, no reconstruction release, not 'hard to produce'), document
  this as a formal **[A] constraint** with a named trigger for
  completion; this is the only acceptable single-chain outcome and it
  must be approved at the Phase 1 review."
- The strategy labels this as [D7] (a decision) when the methodology
  requires it be labelled as an [A] constraint. [A1] is already taken
  for "no CLD WW/ZZ/Z(γ*) backgrounds"; the dual-chain abandonment
  for *signal* is a separate consequence and must be its own [A] label.
- COMMITMENTS.md repeats the same labelling — [A1] only on "no CLD
  bkgs", [D7] for "no Phase 4c dual-sim overlay".

**Why Category A.** Per methodology, the decision-vs-constraint
labelling is binding for review traceability. A dual-chain abandonment
disguised as a decision means downstream phases (4c, 5) cannot key
on the constraint to skip dual-chain comparisons, and an arbiter
reading COMMITMENTS.md will not see "[A]" against the dual-chain
deliverable.

**Remediation.**
- Re-label as **[A2]: dual-chain abandoned for signal (CLD only),
  trigger for relaxation = production of a Delphes signal sample at
  the same `_o2_v08`-equivalent generator level, OR production of CLD
  WW/ZZ/Z(γ*) at `_o2_v08`**.
- Update STRATEGY.md §11.1 and COMMITMENTS.md.
- Note explicitly that this requires Phase 1 reviewer approval (which
  this critical review does NOT grant — see remediation in this finding).

Note also: a Delphes signal sample at 240 GeV does exist in the
winter2023 IDEA central catalogue (`wzp6_ee_mumuH_ecm240`). The
strategy could run Delphes signal alongside CLD signal at no cost
beyond a second histmaker pass and would partially restore dual-chain
coverage. The strategy does not consider this.

---

### A.6. "Method parity" check claimed but reference paper's signal extraction is not what the strategy describes

**Evidence.**
- STRATEGY.md §7.1 (L353–361) and §11.2 [D8] (L623–628): "binned-
  likelihood template fit on the m_recoil distribution in [100, 150]
  GeV using **50 bins of 1 GeV width**".
- Paper §5.2 (p. 14, verified) states the fit is on m_recoil 100–150
  GeV "divided into two regions of the BDT output discriminator", but
  does NOT state the binning granularity. Strategy's "50 × 1 GeV"
  binning is asserted without source.
- The reference paper at p. 14 also says the fit "performs … a
  shape-based fit"; the strategy's claim "1 GeV bins" makes the bin
  width comparable to the signal core resolution σ_core ≈ 0.7 GeV
  (per pitfall #1 diagnostic). This is on the edge of being a
  proper shape fit — the signal occupies only a few bins.
- The hadronic channel's 2D fit on (m_jj, m_recoil) is mentioned
  on L362–363 but as out of scope (single channel).

**Why Category A.** Bin width is a precision-critical fit-design
parameter. A non-cited choice means Phase 4 cannot validate the fit
implementation against the reference. If the reference uses, say,
0.25 GeV bins (as is plausible given σ_core ≈ 0.7 GeV), the strategy's
1 GeV bins will under-resolve the signal peak and inflate the fit
uncertainty.

**Remediation.** Either (i) cite the bin width from the paper or the
FCC report (note: the paper does not appear to state it; the FCC report
likely does, ToC §5.2/§5.3, p. 43–47), or (ii) commit to a bin-width
study at Phase 3 that scans 0.25, 0.5, 1 GeV bins and reports
σ(ZH) sensitivity to bin width. Add this as a commitment in §7
or §11.

---

### A.7. The "1% on lumi" claim mis-cites the reference paper

**Evidence.**
- STRATEGY.md §8.2 row "Luminosity": "1×10⁻³ scale nuisance, 100%
  correlated across processes (paper §5.2: 'well within quoted
  precision'; FCC-ee design value ~10⁻³ at 240 GeV)."
- Paper §5.2 (p. 15 verified): "The absolute luminosity will be
  determined from low-angle Bhabha scattering and wide-angle e⁺e⁻ → γγ
  events, **well within the quoted precision**." This text says the
  luminosity uncertainty is *negligible*, not 10⁻³ specifically.
- `conventions/fcc_ee.md` row "Luminosity": "order 1e-4 at 91 GeV,
  2e-3 [sic — actually says 1e-3] at 240 GeV. This is a scale nuisance
  on every process, 100% correlated across processes."
- The strategy uses 10⁻³ as if it were the "well within quoted precision"
  number. But the paper's wording (which the strategy quotes correctly)
  says the lumi uncertainty is too small to matter at the 0.68% level —
  i.e., it is much smaller than 10⁻³.

**Why Category A.** Lumi is a 100%-correlated normalization NP. If
the actual achievable lumi precision at 240 GeV from Bhabha+γγ is, say,
10⁻⁴, then 10⁻³ over-inflates this systematic by 10× (and conversely,
a real 2×10⁻³ would under-inflate). The methodology §6.4 Phase 4a
"Statistical methodology audit" requires every systematic to be
"justified by a measurement or published value (not arbitrary ±50%)".

**Remediation.** Cite a specific FCC-ee feasibility-study luminosity
projection (FCC report Vol 2, or the Bhabha+γγ subgroup paper). State
the value at 240 GeV with units. If the actual projection is, say,
2×10⁻⁴ at 240 GeV, use that and revise the strategy accordingly.

---

### A.8. "1% on BES uncertainty" prior copied from FCC report without verifying it is a measurement

**Evidence.**
- STRATEGY.md §2.3 row "BES uncertainty": "1% (relative on the spread
  itself) | FCC report Section 6.1 (data-driven, di-muon longitudinal
  imbalance)".
- STRATEGY.md §3.3 row "Beam energy spread (BES)": "±1% on the 222 MeV
  spread | 0.0948 [%]".
- FCC report §6.1 is titled "Beam Energy Spread (BES)", p. 49 (per ToC).
  I cannot independently verify "1%" without reading §6.1; the strategy
  asserts but does not quote.
- The strategy treats this prior as the dominant systematic — it is the
  ENTIRE 0.0948% in the §3.3 table. If 1% is wrong (say, the real
  achievable is 5%), the systematic is 5× larger; if 0.1%, it is 10×
  smaller — and the dominant-source identity changes.

**Why Category A.** Per methodology §6.4 Phase 4a "Single-source-
domination audit": "if a single named NP holds ≥ 50% of the total
systematic budget, the reviewer must verify (a) the prior is at the
reference-implementation value (not a design upper bound when a
calibration-based reference exists)." The strategy claims BES holds
~100% of the FCC report's 0.0948% systematic; the prior is therefore
required to be a measurement-derived value with a citation. It isn't.

**Remediation.** Quote FCC report §6.1 verbatim with page number and
the specific data-driven measurement (the di-muon longitudinal
imbalance method). State whether the "1%" is the *statistical* limit
of that calibration or includes a systematic estimate. At Phase 4a,
commit to a 10× tightening sensitivity test on this NP, identical to
the muon-scale audit.

---

### A.9. Bias-test pass criterion contradicts the paper

**Evidence.**
- STRATEGY.md §9 (L539–541): "Pass criterion: every observed bias <
  ±0.68% (the statistical uncertainty at √s=240 GeV)."
- STRATEGY.md §9 (L546–550): "we commit to reproducing the same
  pass/fail pattern at Phase 4a (within ±0.1% absolute on each entry
  for most modes)".
- Paper Table 2 (verified, p. 18): for Z(μ⁺μ⁻)H @ 240 GeV with **5%
  injected bias**, observed biases are −0.01, +0.00, −0.01, +0.00,
  +0.09, −0.01, +0.34, −0.01, +0.36, +0.00, +0.01.
- Paper §7 (p. 18, verified): "the test is considered successful if
  the bias remains within the quoted uncertainty." The "quoted
  uncertainty" in §6 Results is the *combined* (stat ⊕ syst) uncertainty
  given systematics are negligible compared to stat, this is
  effectively 0.68% for μμ. So the strategy's criterion is consistent.
- However, the strategy says "**every** observed bias < ±0.68%". The
  paper does not say every — it says "all observed biases lie well
  within the statistical uncertainties of the measurement, thereby
  passing the bias test" (paper p. 18). For H → Zγ the bias is +0.36%
  *<* 0.68% so this happens to be true; but if any bias on CLD goes
  to 0.7%, the strategy commits to declaring failure. The strategy
  must be explicit that the threshold may need adjustment if CLD's
  per-mode bias differs from Delphes.
- More serious: STRATEGY.md §13 (L680–684): "If any bias exceeds 0.68%
  on CLD … the orchestrator should be informed and a regression to
  Phase 1 may be triggered." The "**may**" is too soft — per
  `methodology/06-review.md` §6.7, this would be a regression trigger
  (operating point instability or systematic underestimate), not an
  optional escalation.

**Why Category A.** The pass criterion is binding and must propagate
to Phase 4. A "may" instead of "must" weakens the regression protocol.

**Remediation.** Replace "may be triggered" with "MUST trigger
regression to Phase 1 to re-evaluate selection or BDT input choice".
Also: explicitly state that if the FCC-CLD detector resolution
broadens the recoil peak relative to Delphes, the H → Zγ and H → ZZ*
biases (which ride on the leptonic-Z-from-Higgs overlap) are expected
to grow; at Phase 4 the systematic uncertainty must absorb this if
it manifests, or a stricter selection must be implemented.

---

## B. Category B — should address before PASS

### B.1. Reference analyses table thin on extracted numerical targets for refs 3 & 4

**Evidence.** STRATEGY.md §3.1 (L116–124): refs 3 (Yan et al.,
PRD 94 (2016) 113002) and 4 (CEPC An et al.) are listed but their
"Result" cells are vague ("rescaled in [8] to 0.62%", "0.5%
combined"). No paper page or table cited. Methodology §3 Phase 1
requires: "Extract published numerical results (central values and
uncertainties at representative kinematic points) from the reference
analyses … Do not defer literature data extraction to Phase 5".

**Remediation.** Pull the explicit μμ-channel σ(ZH)/σ(ZH) precision
for both refs 3 and 4 from their tables, with page numbers. If the
papers do not give a μμ-only line (Yan combines μμ+ee), state that
and mark the reference as methodology-only (which the strategy
already does, but without the numerics that justify the rescaling
heuristic).

### B.2. Conventions row for "Hadronization model" justified incorrectly

**Evidence.** STRATEGY.md §8.1 row "Hadronization model": "Not
applicable. Signal final state is purely leptonic; backgrounds
(WW→μν+jets, ZZ→μμ+jets) have hadronic activity but it is not used
in the discriminant (only lepton-pair variables enter the BDT).
Verified by checking that BDT responses for WHIZARD vs PYTHIA8
dilepton samples agree within Δ AUC < 0.01 at Phase 3."

The Phase 3 check is *deferred*, not "verified". A row that says
"verified by checking … at Phase 3" is committing to verify, not
asserting verification at Phase 1. Per methodology §3 Phase 1
binding plan, the row should read "Will implement the cross-check
at Phase 3 (Δ AUC < 0.01 acceptance gate); declare 'not applicable'
contingent on that result." Also, isolation cone (I_rel) sums all
PFOs in ΔR < 0.5 around the lepton — that does include hadronic
activity in the cone. Hadronization affects the isolation
distribution. The strategy must address this.

**Remediation.** Change the §8.1 row to "Will implement at Phase 3:
WHIZARD vs PYTHIA8 hadronization on the BDT response and on the
lepton-isolation distribution; if Δ AUC < 0.01 AND data/MC isolation
agree within 5%, downgrade to 'Not applicable'."

### B.3. "Not applicable for hemisphere correlation" inadequate justification

**Evidence.** STRATEGY.md §8.1 row "Efficiency correlation": "This is
a single-arm leptonic measurement; no hemisphere correlation factor
exists." This is true for the *signal* selection. But the BDT response
on the dimuon system involves variables that span hemispheres (Δθ_ℓℓ,
Δφ_ℓℓ), and per `conventions/extraction.md` "MVA-induced hemisphere
correlations": "classifier inputs that are correlated with event-level
properties … inflate the hemisphere correlation factors". The
strategy does not check this even informationally.

**Remediation.** Add a one-sentence note: "The MVA-induced hemisphere
correlation discussion in conventions/extraction.md is inapplicable
because the BDT does not factorise over hemispheres in this counting
fit; the dimuon variables are not used as a double-tag." This makes
the "not applicable" defensible.

### B.4. "Not applicable" for sample composition / production fractions skips an actual systematic

**Evidence.** STRATEGY.md §8.1 row "Sample composition / production
fractions": "Not applicable. Single signal process (e⁺e⁻ → ZH); no
flavour or production-fraction inputs used."

But: the signal at FCC-ee 240 GeV is **not** a single process. Paper
§2 (p. 4 verified): "Z(τ⁺τ⁻)H and Z(ν₁ν̄₁)H events can also pass the
selection criteria and are therefore included in the signal definition.
Higgs production through ν_eν̄_eH and e⁺e⁻H fusion are also included,
but … negligible." The strategy must therefore consider σ_ZH(WW
fusion) and σ_ZH(ZZ fusion) as inputs, with their theory uncertainties.
For the model-independent measurement these contributions ARE included
in the signal POI, but the relative weight depends on theory cross
sections. This is not "not applicable" — it is "1% theory on σ_VVH
relative to σ_ZH, included in the signal modelling".

**Remediation.** Replace "Not applicable" with "Will implement: theory
cross-section uncertainty on σ_VVH and σ_ZH (μ-relative weights), per
the paper signal definition (§2). At 240 GeV this contribution is
~3% of total signal yield (per paper §1, '6.5×10⁴ events from
ν_eν̄_eH fusion'), so a 5% relative uncertainty maps to a 0.15%
norm contribution — small but worth the row."

### B.5. ISR/FSR/μ-resolution NPs assigned conservative envelopes without independent justification

**Evidence.** STRATEGY.md §8.5 (L462–482): "FSR (via Pythia8 FSR
shower variation if available, otherwise a small flat envelope), and
muon resolution (±10% relative on the smearing)."

A "small flat envelope" without a value is not a plan. ±10% relative
on the muon-resolution smearing is asserted without a citation —
the IDEA detector design (paper §3.2 p. 5) gives σ_pT/pT ≈ 0.15% at
~50 GeV, but the *uncertainty* on that 0.15% is what determines the
NP magnitude, and the strategy gives no source.

**Remediation.** Replace "small flat envelope" with the actual value
(say, 1% norm if FSR shower variation is not tractable). Replace
"±10% relative on the smearing" with: "the σ(p)/p calibration at
FCC-ee Z-pole runs is achievable at the 0.005% level (cite); we
assign a ±10% systematic on the central 0.15% as a conservative
upper bound covering the calibration uncertainty plus residual
generator-resolution mismatch." Or cite a measurement.

### B.6. No explicit operating-point stability check planned

**Evidence.** `conventions/extraction.md` "Required validation checks"
#3 "Operating point stability (Category A if fails)" requires scanning
the result vs the primary selection variable (the BDT working point
in this case) over ≥ 2× the optimised region. The strategy mentions
this nowhere. Phase 3 scans S/√(S+B) but the post-Phase-4 stability
gate is not committed.

**Remediation.** Add to §6.4 Comparison plan or §7.3: "At Phase 4a,
the binned-likelihood fit is repeated at BDT thresholds 0.5, 0.66, 0.83,
0.95, and σ(ZH)/ZH and chi²/ndf are reported. The result must be flat
within statistical uncertainty across this scan; failure is Category A
per conventions/extraction.md."

### B.7. No commitment to a closure test on the binned-likelihood fit method

**Evidence.** `conventions/extraction.md` "Required validation checks"
#1 "Independent closure test (Category A if fails)" applies — the
fit method must recover the input cross section on an independent MC
sample, with pull < 2σ. The strategy mentions Asimov fits at Phase 4a
but not split-MC closure.

**Remediation.** Add explicit commitment: "At Phase 4a, the signal MC
is split 50/50 (fixed seed). Templates are derived from half A; the
fit is run on Asimov pseudo-data generated from half B. Pull on σ_ZH
must be < 2σ per conventions/extraction.md."

### B.8. "FCC report" citations sometimes inseparable from "the paper"

**Evidence.** Throughout STRATEGY.md, "FCC report" and "the paper" are
used interchangeably, sometimes within the same row. The plan.md L19–20
correctly distinguishes them: arXiv:2512.21290v2 vs the internal FCC
report. But STRATEGY.md §3 row 1 quotes the paper Table 1 and FCC
report Table 11 in the same row as "[1]". A reader cannot tell which
document any single number comes from.

**Remediation.** Use a unique citation key for each: e.g., `[Li2025]`
for arXiv:2512.21290v2 and `[FCCReport2025]` for the internal report.
Apply consistently.

### B.9. Reference-implementation parity table missing line numbers for almost every row

**Evidence.** STRATEGY.md §5 parity table: column "Reference code
(jeyserma file:line)" cites line numbers ONLY for the frame-transform,
PFO collection, muon selection, MC association, and momentum-scale
rows. The other ~12 rows say "(in jeyserma code as same value)" or
similar — i.e., not actually verified against a specific line.

Methodology §3 Phase 1 "Reference-implementation parity table"
requires: "The 'reference code' column must cite the actual source
line."

**Remediation.** Either (i) read the jeyserma code (URL given in the
prompt) and fill in the line numbers row-by-row, or (ii) state that
the executor did NOT read the reference code beyond the prompt's
quoted lines and the parity is therefore *based on the paper text plus
the prompt's quoted snippets*, with a Phase 3 commitment to do the
full row-by-row diff before histmaker submission. Right now the
table presents itself as a verified parity, but it is not.

---

## C. Category C — suggestions

### C.1. "Each constant cited" table includes a known approximation
STRATEGY.md §2.3 row m_Z = 91.2 GeV with "PDG 2024 91.1876 GeV — paper
rounds for selection". This is fine for the χ² selection but document
that the *fit* uses the χ² output; no Z mass is propagated to the
recoil mass calculation per Eq. 1.1 (only √s and E_μμ are). Worth
clarifying.

### C.2. Background classification "Z/γ* → ττ as Reducible"
STRATEGY.md §4.3: ττ is classified "Reducible" with "Lepton p > 20 GeV
cut suppresses τ → μνν". Note that Z/γ* → ττ → μν_τν_μν_τν_μ produces
two muons but each with reduced momentum after τ decay. The 20 GeV cut
removes most but not all. Worth citing the paper's own statement
(paper §4.1 p. 6: "in order to suppress low-energy leptons from soft
radiation or leptonic τ decays") and pointing at where Z/γ* → ττ
appears in the rare class.

### C.3. The strategy could plot the projected sensitivity vs ref published
The flagship figure list does not include "comparison of this
analysis's σ(ZH)/ZH vs the published 0.68% as a function of integrated
luminosity, with stat-only and stat+syst bands". Methodology §3 Phase 1
"Published overlay is mandatory". Add to flagship list.

### C.4. cosθ_miss rationale could be tightened
STRATEGY.md §6.5 (L341–349): "[D6] cos(θ_miss) NOT used … This is
verified at Phase 3 by overlaying the BDT score for different Higgs
decay modes". This commitment is fine but could be tightened by also
quoting paper §5.2 p. 14 ("Background processes (WW, ZZ, Z/γ, …) are
modeled as separate components") which is a different reason — the
paper allows BDT to substitute for cosθ_miss because it is shape-
constrained from data. A two-line note clarifying which paper
argument the strategy is following would help Phase 5 narrative.

### C.5. Methodology diagrams could include the fit decomposition
STRATEGY.md §10 lists D1 (analysis flow) and D2 (fit-region diagram).
A third would be helpful: "fit decomposition" — bar chart at each
m_recoil bin in the high-BDT region showing the relative contribution
of signal, WW, ZZ, Z/γ*, rare. This is the "what is the fit doing"
visual that referees consistently ask for.

### C.6. "Future work" tagged stubs absent
The prompt says: "Electron and hadronic channels are out of scope for
this session; leave stubs for follow-up." STRATEGY.md does not
explicitly leave stubs (no "Future Work" section). Worth a one-line
acknowledgement at §15 or a new §16: "The electron channel inherits
the same BDT architecture and 1% bkg priors; the hadronic channel
requires the 2D (m_jj, m_recoil) fit per paper §5.2. These are
deferred to follow-up sessions."

---

## Adversarial-stance probes (per agent template)

- **"BES dominates the budget."** Verified independently? **No.** The
  ~0.0948% number is from FCC report Fig 42 — same authors as the
  paper. There is no independent measurement-based check. Logged as
  A.8.
- **"Backgrounds get a 1% Gaussian constraint."** Where does 1% come
  from? **The paper says 'consistent with theoretical predictions or
  dedicated measurements' but does not name them.** Logged as A.3.
- **"Future work tagged items."** Would any invalidate Phase 1? The
  Combine cross-check (deferred) and the row-by-row jeyserma parity
  diff (deferred) BOTH have the potential to invalidate the
  precision target if the cross-check disagrees or the jeyserma cuts
  differ from what is described in the paper. Logged as A.2 and B.9.
- **"We will use the same systematic budget as the reference."** Is
  the budget actually justified for our (single-chain CLD)
  setup? **No** — the reference is Delphes, our signal is CLD;
  resolution and selection efficiency differ. Logged as A.1.

---

## Regression checklist (per project CLAUDE.md)

Phase 1 has no fits/results yet, so the validation-target tier is N/A.
Process checks:

- [ ] All binding commitments [D1]–[DN] from the strategy fulfilled?
      — Cannot evaluate at Phase 1; deferred to Phase 4 review.
- [x] [D7] (single-chain) labelled correctly? **NO** — see A.5. This
      is a [A]-class constraint.
- [x] All [A]/[L]/[D] labels propagate to COMMITMENTS.md? Yes
      ([A1], [D1]–[D9], [L1]–[L3] all present), but the labelling
      defect from A.5 propagates to COMMITMENTS.md as well — fix in
      both places.

---

## Show-your-work summary

- "Reference paper uses Delphes, not CLD" — verified by paper §3.2
  p. 5 and Conclusion p. 19.
- "Paper gives 0.68% for Z(μ⁺μ⁻)H at 240 GeV" — verified, paper Table
  1 p. 16.
- "Paper bias-test for H → Zγ in μμ at 240 GeV is +0.36%" — verified,
  paper Table 2 p. 18 (note: the paper uses 5% injection for leptonic
  channels, 1% for hadronic and combined).
- "Paper does not specify fit bin width" — verified by reading
  paper §5.2 p. 14 in full.
- "Paper §5.2: 'consistent with theoretical predictions or dedicated
  measurements' for the 1% bkg norm" — verified, paper p. 14.
- "Paper §5.2: 'well within the quoted precision' for lumi" — verified,
  paper p. 15.
- "FCC report ToC §6.4 = LEPSCALE" — verified, FCC report ToC p. 2.
- "FCC report ToC §6.1 = BES" — verified, FCC report ToC p. 2.
- "Methodology §6.4 Phase 1 single-source-domination audit applies"
  — verified, methodology/06-review.md L233–243.
- "Methodology §3 Phase 1 dual-chain plan requires [A] for single-chain"
  — verified, methodology/03-phases.md L284–294.
- "Paper §2 includes Z(ττ)H and Z(νν)H as signal" — verified, p. 4.
- "Conventions/fcc_ee.md row Luminosity says 1e-3 at 240 GeV" — verified.

---

## Findings count

| Category | Count |
|----------|-------|
| **A — must resolve** | **9** |
| **B — should address** | **9** |
| **C — suggestion** | **6** |

**Verdict:** ITERATE. Do not advance to Phase 2 until Category A
items 1–9 are resolved (re-reviewed) and Category B items 1–9 are
addressed (no re-review required for B items, but a fix-cycle with
updated artifact must occur before the arbiter PASSes).

The strategy is otherwise thorough, well-organised, and well-cited
where citations exist; the issues above are predominantly about
(i) the chain-mismatch with the reference paper not being explicitly
named, and (ii) priors quoted from internal reports without verbatim
text or page numbers that a reviewer can audit. Both are tractable.
