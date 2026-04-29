# Phase 4a Constructive Review — INFERENCE_EXPECTED v1

**Reviewer role:** Constructive (good cop, but Cat-A-eligible).
**Session:** 2026-04-28.
**Artifacts read in full:**

- `phase4_inference/4a_expected/outputs/INFERENCE_EXPECTED.md`
- `phase4_inference/4a_expected/outputs/ANALYSIS_NOTE_4a_v1.pdf` (40 pp.)
- `phase4_inference/4a_expected/outputs/asimov_fit_results.json`,
  `np_impact_table.json`, `combine_crosscheck.json`,
  `sensitivity_scans.json`, `gof_results.json`, `bias_tests.json`,
  `per_mode_efficiency.json`, `stability_2region.json` (machine-readable)
- `phase1_strategy/outputs/STRATEGY.md` (esp. §1.1, §3.2, §7-9, §11.2)
- `phase4_inference/CLAUDE.md`, `methodology/06-review.md` §6.3-6.8
- `conventions/fcc_ee.md`, `conventions/extraction.md`

**Verdict:** **ITERATE** — three Category A items must be resolved before
PASS. Several Cat B and a productive Cat C list. Overall the analysis
has done a great deal of honest, well-documented work; the issues below
are about *honest framing* rather than *technical mistakes*, with one
real method failure (FSR rank-1 single-sided recovery) that needs to be
re-run or formally classed as a Phase 4b prerequisite.

---

## 1. Strengths (cite-and-credit)

These are non-trivial and worth preserving in any iteration.

- **S1. σ_total honestly reported.** The headline (`INFERENCE_EXPECTED.md`
  §1; AN §7.1 Eq. 8) shows σ_total = 3.060% as the unbracketed first
  number and explicitly decomposes it into σ_stat,data only = 0.657%,
  σ_mcstat = 2.909%, σ_syst = 0.683%. The σ_total is *not* buried; the
  framing "Phase-3-comparable headline" is well-chosen wording that does
  not let the reader confuse 0.657% with the analysis's true precision.
  The AN even prints the σ_total bar in Fig. 23 as the tallest bar (3.06%)
  *next to* the Li2025 0.68% target — visually honest.
- **S2. Chain-mismatch caveat is repeated five times.** §1.1 of strategy,
  §2.4 of AN, §3.2/§5.5 of AN, §10.1 caveat, §11 validation-target verdict
  all carry the "CLD signal + Delphes BG, Li2025 was Delphes throughout"
  reminder. This is exactly the right instinct — the reader cannot
  miss it.
- **S3. chi²/ndf = 0.000733 is correctly de-fanged as Asimov-on-Asimov
  by construction.** The AN §8.1 Eq. 12 explicitly cites the
  `gof_results.json fit_triviality_note` and labels the toy-saturated
  p-value as "the meaningful GoF". This is the right answer for an
  Asimov fit; the chi² alarm band (< 0.1) does not fire here as a Cat A.
  The orchestrator regression checklist box "fit chi² identically zero"
  is therefore *not* triggered — the framing correctly anticipates the
  reviewer's question.
- **S4. Phase 4c open items are concrete plans, not stubs.** AN §12.1
  enumerates 8 items, each with a concrete remediation method (e.g.,
  "Re-run the Phase 3 histmaker on Delphes backgrounds at fraction 0.05
  (10× the events)"; "Replace the 5% proxy with a per-process measured
  R = σ_recoil^CLD/σ_recoil^Delphes from a Delphes-signal histmaker pass").
  Each item has a verb and an input. This is well above the "future work"
  bar.
- **S5. Phase 1 commitments traceability.** Appendix D Table 17 lists
  every [A]/[L]/[D] label with status + Phase 4c/5 mitigation. [D2]
  (MCParticles un-boost), [D9] (truth-matched bias test), and [D8]
  (Combine) are all explicitly carried forward, not silently dropped.
- **S6. Systematic completeness table** (AN §6 Table 6) is row-by-row
  vs `conventions/extraction.md` AND Li2025 AND Bernardi2025; nothing
  is missing without a label. The KKMC-vs-WHIZARD generator deferral is
  classed against `extraction.md`, with a Phase 4c remediation. This is
  exactly the audit format §6.4.1 of the methodology asks for.
- **S7. Per-NP narrative quality.** Each AN §6.x subsection has the
  Physical-origin / Evaluation-method / Numerical-impact / Interpretation
  pattern (BES, lumi, FSR, ISR, scale, resolution, ID/iso, four norms,
  BB-lite, detector envelope). This is publishable at the level of
  individual sub-sections and is far above the typical Phase 4a draft.

---

## 2. Constructive findings

### Category A (must resolve before PASS)

**A1. FSR rank-1 NP has (asym) one-sided recovery — Cat A (zero-systematic
sanity gate, methodology §6.4 + Phase 4 CLAUDE.md self-check 5).**

Evidence: `np_impact_table.json` row 1 / AN Table 7 first row:
`fsr` Δμ_up = (asym), Δμ_dn = +1.001%, max|Δμ| = 1.001%. The headline
σ_syst = 0.6829% is dominated by this single number — quadrature without
FSR gives σ_syst ≈ √(0.450² + 0.420² + 0.249² + 0.236² + 0.235² + 0.214²
+ 0.164² + 0.160² + 0.086² + 0.076² + 0.076²) % = 0.815% if you take
abs values, or significantly less if FSR is removed. Either way **the
rank-1 NP is reported with one of its two ±1σ shifts missing.**

Critical: this is *not* a tiny edge case. Five of 13 physics NPs report
"(asym)" in Table 7 (`fsr`, `muon_resolution`, `delphes_cld_env` and the
"asym" appears on whichever side BB-lite-constrained MINUIT failed).
The AN Table 7 caption acknowledges this is "Phase 4a optimiser
fragility" and defers a robust optimiser to Phase 4b. **But Phase 4a is
the phase whose review gate decides whether the systematic budget is
honest enough to advance.** A 1.001% impact on the rank-1 NP that may
be entirely an optimiser artefact (not a physics envelope) is exactly
the failure mode `methodology/03-phases.md` Phase 4a "Systematic
implementation self-check" item 4 ("zero-systematic sanity") and the
project CLAUDE.md "Systematic Variation Sizing" rule are designed to
catch.

The AN narrative (§6.8 last paragraph) frames this as "the up-shift was
rejected by the BB-lite-constrained optimiser (the available shift is
reported as the impact magnitude)". This is honest reporting of *what
happened*, but not honest framing of *what it means*: a 1.001% number
recovered from a single side of an optimiser-fragile fit is **not** a
1.001% systematic uncertainty. The 1.001% may be the right answer, or
half of the right answer, or the optimiser bound; the artifact does
not distinguish.

**Required action.** One of the following before PASS:

- (preferred) Re-run the FSR impact at Phase 4a *now*, using the same
  MINUIT-with-restarts or BB-lite-removed approach the artifact promises
  for Phase 4b (Phase 4c open item #8). FSR alone is one fit — < 30 min
  of agent time — and removes the Cat-A-eligible ambiguity. Document
  whether the symmetric-recovery FSR is < 1.001% (more likely) or >
  1.001% (less likely).
- (acceptable) Reclassify the FSR impact as an **upper bound** in the
  AN headline and σ_syst, with σ_syst quoted as "≤ 0.683%". The
  resolving-power statement (AN §7.4) should be updated correspondingly.

The arbiter rule §6.5.1 — "the arbiter may not dismiss a finding as out
of scope if the fix requires < ~1 hour of agent time" — applies here.
A single re-run of FSR with a robust optimiser is well under that bar.

**A2. Bias-test "anchored proxy" and per-mode efficiency table are
1:1 copies of Li2025 Tbl 2 and presented as PASS — tautology Cat A
(methodology §6.4.3 "Tautological comparisons", concrete alarm
"per-subset fits returning identical central values").**

Evidence: `bias_tests.json` and AN Table 11 (page 32) — the "Phase 4a
proxy [%]" column is all (asym) (refit-on-perturbed-data failed on the
BB-lite workspace, AN §9.5), so the "Anchored [%]" column is the
*Li2025 reference column scaled by the Phase 4a/Li2025 ratio*. With the
proxy = (asym), the scaling ratio is undefined; in practice the Anchored
column reproduces Li2025 to 3 decimal places (-0.010, +0.000, -0.010,
+0.000, +0.090, ...). The PASS verdict on max|bias| = 0.36% < 0.68%
is therefore the statement "Li2025 passed; we copied Li2025; we pass" —
which is true but is not a test of *this* analysis.

The same tautology is in the per-mode efficiency table (AN §9.4 Table
10 page 32): the table is byte-identical to the bias-test anchored
column. The header reads "Per-mode efficiency spread (per_mode_
efficiency.json), anchored to (Li et al. 2025) Tbl 2 p.18". The text
"PASSES the binding |bias| < 0.68% gate" reads as a result of this
analysis when in fact it is a result of Li2025.

The AN does say "Phase 4c will replace this proxy with a truth-matched
calculation" (§9.4 last sentence; §9.5 last sentence; §12.1 item 2),
but the way the numbers appear in §10.3 conclusion ("11/11 modes pass
the bias-test 0.68% gate") and in §11 ("max |bias| = 0.36%") makes
them indistinguishable from real Phase 4a results in the body text and
in the abstract. A reader skimming the abstract or §12 would conclude
this analysis verified model-independence at 0.36% bias; that is not
what was tested.

**Required action.** Two changes:

- Replace Table 10 and Table 11 contents with a single explicit row
  per mode showing **only** the Li2025 reference number, and re-title
  the columns "Li2025 reference (placeholder pending Phase 4c truth-
  matched test)". Remove the "PASS / True" column entirely from Phase
  4a — there is nothing to pass at Phase 4a since no measurement was
  made.
- Edit the abstract, §10.3, §11, and §12.1 item 2 to remove any phrase
  asserting that *this analysis* verified a per-mode bias < 0.68%; the
  honest phrasing is "model-independence verification deferred to
  Phase 4c (Li2025 reference passes the gate; this analysis has not
  yet executed the truth-matched test)".

This is a 30-minute documentation fix; no re-fit is required. But it is
Cat A because the AN currently asserts a result that does not exist.

**A3. Combine cross-check is "deferred to Phase 5" — silently breaks
Phase 1 [D8] commitment (methodology §6.4 "Phase 1 traceability",
COMMITMENTS.md audit gate).**

Evidence: STRATEGY §7.2 [D8] (binding): "Combine cross-check **at Phase
4a alongside the primary pyhf result** (binding, [D8] / COMMITMENTS;
pass criteria: σ(ZH)/ZH agreement < 1% relative AND top-3 NP impact
rankings agree)". COMMITMENTS [D8] mirror line. The AN §9.3 page 31
records: "the binding test is **deferred to Phase 5**". The substitute
test (pyhf-MINUIT vs pyhf-scipy) returns σ_μ = 3.066% vs 12.07% — a
**294% relative deviation**, FAIL at the 1% substitute gate (also
documented in `combine_crosscheck.json`).

The deferral itself is reasonable — Combine is genuinely not pixi-
installable on conda-forge. But this is a Phase 1 [D] *revision*, not
a silent slip. Per the orchestrator regression checklist box "All
binding commitments [D1]-[DN] from the strategy fulfilled?", a
binding decision committed in Phase 1 but replaced with an alternative
approach is Cat A — even when the alternative is reasonable — because
the decision was never formally revised. The same checklist note
explicitly warns "the strategy commits to … the executor [substitutes]
… making the fit circular" as the canonical failure mode.

Furthermore, the substitute test itself **fails its own pass criterion**
(294% disagreement between MINUIT and scipy). The AN explanation —
"the scipy bracket fails to capture the full Hessian on the BB-lite
constrained workspace" — is plausible but it means the substitute test
does not provide the assurance the binding test was supposed to
provide. The binding question — "does an independent statistical
package reproduce the result?" — remains unanswered.

**Required action.** Three options, in decreasing order of preference:

- (preferred) Run a *real* substitute that exercises the workspace
  with a different code path: e.g., re-fit the workspace with `pyhf`'s
  Numpy backend vs JAX backend (these are independent autodiff
  pipelines) or with `cabinetry` (which wraps pyhf but uses MINUIT
  natively and has separate fitting infrastructure). MINUIT-vs-scipy
  on the same `pyhf` model is one optimiser-vs-another, not an
  independent cross-check. ~1-2 hours of agent time.
- (acceptable) Formally class [D8] as **revised at Phase 4a** in
  COMMITMENTS.md — write a one-paragraph revision rationale stating
  why Combine was infeasible at Phase 4a, why the MINUIT-vs-scipy
  substitute (with its 294% gap) is **not** a substitute for Combine,
  and what concrete pass criterion will be enforced at Phase 5. The
  Phase 4a AN should classify this as an *unresolved* commitment, not
  a "PASSES at < 1%" (the AN §9.3 caption currently reads
  "PASSES at < 1% relative on µ̂; the binding Combine cross-check is
  deferred" — the "PASSES" reading is misleading because the σ
  comparison fails by 294×).
- (minimum) At least change the AN §9.3 PASS verdict to FAIL with
  rationale; if the Phase 1 commitment is to be deferred, the deferral
  must be Cat A status until Phase 5, not "PASSES at … µ̂".

---

### Category B (should address before PASS)

**B1. 2-region BDT-boundary stability gate FAILS (rel-var = 9.28%) and
the failure is deferred to Phase 4c — the deferral itself is
acceptable, but the framing is not (`conventions/extraction.md`
operating-point stability is Cat A if fails).**

Evidence: AN §9.2 Table 8 + Fig. 20. The four-point scan over BDT
boundaries {0.81, 0.83, 0.86, 0.91} gives σ_μ ranging 2.901%–3.186%;
rel-var = 9.28%. Strategy §7.3 commits to a 5% binding gate ("σ(ZH)/ZH
is flat within statistical uncertainty across the scan; failure is
Category A per conventions/extraction.md"). The AN honestly reports
the FAIL.

The interpretation — "rel-var is dominated by σ_mcstat noise driving
σ_total, not by the boundary selection per se. With reduced MC stat at
Phase 4c the rel-var is expected to drop below 5%, restoring the gate"
— is plausible; physically, MC stat noise on the WW template (32% per
bin per AN §6.9) does propagate as a per-boundary fluctuation. But
this interpretation is **a hypothesis, not a verified statement**: the
analysis has not run the scan with BB-lite NPs fixed (which would
isolate the MC-stat contribution from the boundary-selection
contribution). Without that disentangling, the "deferred to Phase 4c"
deferral relies on an unverified assumption.

A 30-minute fix would be persuasive: re-run the 4-boundary scan with
the BB-lite NPs frozen at their MAP values (the same protocol that
gives σ_stat,data only = 0.657%) and report the rel-var. If that
rel-var is also > 5%, the deferral is wrong and Phase 4c would not
fix the gate. If that rel-var is < 5%, the AN's interpretation is
verified.

**Required action.** Either (a) run the BB-lite-frozen rel-var scan and
report it (≤30 min agent time), or (b) downgrade the §9.2 wording from
"With reduced MC stat at Phase 4c the rel-var is expected to drop below
5%, restoring the gate" to "It is plausible that the rel-var is driven
by MC-stat fluctuations rather than the boundary selection itself; this
hypothesis will be tested at Phase 4c after the histmaker re-run reduces
σ_mcstat. If Phase 4c rel-var is still > 5%, the gate failure
re-escalates to Cat A".

**B2. Validation target check is *partially* tautological by
construction at Phase 4a (methodology §6.4.3 "Tautology detection").**

The σ_stat,data only = 0.657% recovers Li2025's 0.68% to 3.4% rel
deviation, well within the 10% gate. Two facts make the comparison
weaker than it appears:

- *Same-template Asimov.* The σ_stat,data only is the Asimov stat
  uncertainty on the same templates that were built. By construction
  Asimov stat uncertainty satisfies σ ~ 1/√(S²/(S+B)) at the binned-
  likelihood level; both this analysis and Li2025 have S, B at the
  per-process per-bin level matched to the same procDict and same
  selection (within 1.2% per AN §3.4 cutflow). The 3.4% recovery is
  largely a reflection that the cutflow yields agree, not that the
  statistical methodology has been independently validated.
- *Chain-mismatch directionality.* The CLD signal is *better*-resolved
  than Delphes IDEA (AN §2.4: σ_core ≈ 0.85 GeV on CLD vs σ_recoil
  ~0.7 GeV on Delphes per Li2025). Better resolution → narrower peak
  → better S/B in the high-MVA region → expected slight *improvement*
  on σ_stat over Li2025. The fact that σ_stat,data only is 3.4%
  *smaller* (0.657% < 0.68%) is *consistent* with a CLD-peak-narrower
  effect, but the AN does not explicitly say so.

This does not reduce the validation result to "uninformative" — the
3.4% match across two completely different code stacks (this analysis's
pyhf workspace vs Li2025's CMS Combine setup) is non-trivial. But the
AN should explicitly disambiguate "the cutflow yields and S/B on the
high-MVA region match Li2025 to 1.2%, which is the *necessary
condition* for σ_stat to match" from "this analysis independently
reaches the published precision".

**Suggested action.** Add a paragraph to AN §10.1 or §11 noting that
the σ_stat,data only match is consistent with the cutflow agreement
(AN §3.4: 1.2% on signal, ≤7.8% on backgrounds) and that the
expected residual variance from the CLD vs Delphes resolution
difference is at the few-percent level on σ_stat, *not* at the order-of-
magnitude level. This makes the "PASS at 3.4% rel-dev" result
informative rather than apparently impressive.

**B3. The σ_total = 3.06% is treated as "the chain-mismatch artefact
to be lifted at Phase 4c" — but the lift is conditional on a Phase 3
re-run (fraction 0.005 → 0.05 on WW = 10× more events) that has not
yet been scheduled with concrete resource estimates.**

The AN §12.1 item 1 says σ_mcstat will drop by √10 from 2.91% to ~0.92%
after the Phase 4c histmaker re-run, bringing σ_total to ~1.13%. This
is correct arithmetic on the BB-lite recipe. But:

- The Phase 3 histmaker took how long at fraction 0.005? The AN does
  not say. If it was 8 h on the WW alone, fraction 0.05 means 80 h —
  feasible on a SLURM cluster but not trivial.
- The remaining Phase 4c open items include a *separate* Delphes-signal
  histmaker pass (#4), MC un-boost wiring (#5), KKMC sample
  re-processing (#3), per-decay-mode truth labelling (#2). Each of
  these is its own histmaker invocation. The Phase 4c work plan is
  effectively five independent histmaker re-runs plus stats re-fits.
- The path to Li2025's 0.68% σ_total (rather than σ_stat,data only)
  per the AN §12 is "either full-statistics Delphes BG (fraction 1.0)
  or per-decay-mode truth-matched ZH samples". Fraction 1.0 on WW is
  200× the current Phase 3 production — likely days on a cluster.

This is a Cat B on framing, not on physics: the AN's "1.13% expected"
post-fix number is correct as arithmetic but the path to it is a
substantial Phase 4c programme. The AN should not let the reader
conclude "1.13% is around the corner" without stating the cluster
hours. (For comparison, paper Li2025 quotes 0.68% on σ_total *because*
their backgrounds are at full statistics on Delphes; this analysis's
honest comparison is "0.68% if we re-process at fraction 1.0", not
"1.13% with one re-run".)

**Suggested action.** Add to AN §12.1 item 1 a one-line cluster-hours
estimate. If the team does not yet have one, state "estimate to be
added when the Phase 3 executor produces the SLURM time accounting".

**B4. Tighter muon-scale prior at 4c (1e-6 vs 1e-5) and tighter
per-process bkg-norm (0.5% vs 1%) are NOT improvement opportunities
the analysis should pursue — the data already show this.**

Cross-checking the constructive prompt hint that 4c should consider
"Tighter muon-scale prior at 4c (1e-6 vs 1e-5)" and "Tighter per-process
bkg-norm (0.5% vs 1%)":

- Muon-scale scan (AN Table 13 / §9.7): 1e-6 → Δμ̂ = -0.0102%; 1e-5
  → Δμ̂ = -0.0090%; 1e-4 → Δμ̂ = -0.0407%. Tightening from 1e-5 to
  1e-6 changes the impact by **0.0012 percentage points** on Δμ̂.
  This is sub-leading even at the σ_stat,data only = 0.657% level by
  three orders of magnitude. Tightening the prior buys nothing.
- Per-process norm scan (AN Table 12 / §9.6): on Zmumu (the rank-2 NP
  among the four norms), 0.5% → -0.0042%, 1% → -0.0090%, 2% → -0.0526%.
  Tightening from 1% to 0.5% changes the per-process Zmumu impact by
  **0.005 percentage points**. Across all four processes, the scan-driven
  change in σ_μ is well below 0.1%.

This is great news for the analysis: the priors are already in the flat
plateau. The constructive prompt's "tighten the priors" framing is the
*wrong* improvement direction; the right framing for Phase 4c is
"the priors are at the right level — leave them; focus the Phase 4c
optimisation budget on the MC-stat re-run and the FSR/Combine items".

**Suggested action.** Add a one-paragraph "What is *not* the path
forward" to AN §12 (or §6.11 error-budget narrative) stating
explicitly that the muon-scale and per-process priors are in their
respective sub-leading plateaux at the published / calibration-anchored
priors — tightening them buys nothing because the analysis is
elsewhere-limited.

**B5. The (asym) fragility from BB-lite is recognised but the Phase 4b
mitigation plan is a one-line stub.**

AN §12.1 item 8: "BB-lite optimiser fragility. The BB-lite-constrained
workspace sometimes returns 'inequality constraints incompatible' on
one of the two ±1σ shifts of FSR / muon-resolution / delphes-CLD-env
(§[7.2] Table 7). Phase 4b will use a more robust optimiser (MINUIT
with random restarts) or remove BB-lite from the impact-fit workspace
and add it back as a closing systematic."

This is OK as far as it goes, but five (asym) entries on a 13-NP table
is a known-failure rate of 38% of NPs returning a one-sided answer.
The Phase 4b protocol should specify:

- Pass criterion: < 5% of NPs (i.e., ≤ 1 of 13) return (asym) on the
  Phase 4b workspace. Anything more is itself Cat B at Phase 4b.
- Whether the rank-1 NP FSR's recovered impact, post-mitigation, is
  expected to differ from 1.001%. If so, by how much (factor 2 down
  per the §6.8 narrative "expected to halve the impact" with KKMC)?
- A fallback if MINUIT-with-restarts also fails: e.g., explicit
  template manipulation (precompute up/down templates and read off the
  σ_μ shift directly without an in-fit profiling).

**Suggested action.** Expand item 8 to a 4-bullet plan with the above
items. This guards against the Phase 4b executor inheriting only the
one-line stub.

---

### Category C (suggestions, accept if convenient)

- **C1. AN §1 abstract.** Replace "passing the binding 10% relative
  tolerance gate" with "passing the binding 10% relative tolerance gate
  *on the σ_stat,data only metric*" — the qualifier is in §11 but the
  abstract is what reviewers read first. The same wording in §10.3
  conclusions and §12 conclusions could carry the qualifier.
- **C2. AN §6.11 "Error-budget narrative".** The total physics-NP
  quadrature 0.6829% should be re-stated *without* FSR, with a parenthetical
  "(0.6829% with FSR (asym), but FSR's true symmetric impact may differ —
  see §12 item 8)". This makes the σ_syst sensitivity to one fragile NP
  visible to the reader.
- **C3. AN §7.4 Resolving power statement.** "Sufficient to distinguish
  the SM ZH cross section at √s = 240 GeV from a 1.5% beyond-Standard-
  Model rescaling at > 2σ" — using σ_stat,data only. The honest
  resolving power against σ_total is δσ_predict^2σ = 6.12% (Eq. 10).
  Both are present, but the Phase-3-comparable statement leads. The
  abstract / conclusion should state both, with the σ_total resolving
  power flagged as the actual present capability and the σ_stat,data only
  as the post-Phase-4c projection.
- **C4. AN §10.2 "Comparison to Bernardi et al. 2025 systematic budget".**
  "The Phase 4c programme (§[12]) is expected to recover a σ_syst in the
  0.1% range (Li et al. 2025)-comparable" — a one-line recipe of *which*
  three concrete changes (Item 3, 4, 8 from §12.1) deliver this would be
  reproducible. Currently the reader has to flip three sections.
- **C5. AN Fig. 23 (Validation target check bar chart).** The dashed line
  for σ_total = 3.06% extends off the panel; consider a broken-axis
  presentation so the σ_total bar is visible alongside the 0.66% / 0.68%
  pair. As-is, the σ_total = 3.06% is reported in the caption only,
  which slightly de-emphasises it.
- **C6. 2D fit on (m_recoil × m_μμ).** Strategy §6.3.1 commits this as
  Phase 4 stretch. AN §12.1 does *not* list it. Either add it as a
  Phase 4c open item (with the strategy's pass criterion ≥ 5% relative
  improvement) or formally mark [D] on the strategy stretch goal in
  COMMITMENTS — currently neither is done. Likely it is genuinely
  out of scope at Phase 4c (the m_μμ binning would require Phase 3
  histmaker changes, item #1 in §12.1 of strategy), but the silence is
  a tracking gap. Suggest a one-line entry in COMMITMENTS marking the
  strategy stretch as deferred to a hypothetical Phase 6/journal-rev
  iteration.
- **C7. systematics_validation.json shows zero per-bin shifts on most
  shape NPs** (BES, sqrts, muon_scale, muon_resolution, FSR,
  delphes_cld_env). The AN §3.1 / §6.x sub-sections explain this as
  "the per-process template Δ-shifts vanish to numerical precision —
  the impact is recovered through the pyhf NP profile, not visible
  per-bin". This is true for histosys NPs that act on a per-event
  shift (BES, sqrts, FSR) — the per-bin yield difference *is* small
  when the smearing scale is tiny. Suggestion: in AN §6.x, replace
  the per-process template-shift table (currently zeros) with a
  per-bin Δ_recoil distribution at the *event* level. This would show
  the ~3 MeV BES shift as a real distribution, not an apparent zero.

---

## 3. Recommendations for Phase 4b / 4c / Phase 5

### Phase 4b (toy-MC coverage)

- **Robust optimiser is the prerequisite.** Without resolving the
  FSR/muon-resolution/delphes-CLD-env (asym) failures, the toy scan
  pull-width on those NPs will be unreliable. The Phase 4b executor
  must run all 13 physics NPs on the symmetric pull histogram before
  reporting coverage.
- **Toy validation of σ_total framing.** The current σ_total = 3.06%
  is dominated by BB-lite NPs. Toys generated *with* the BB-lite
  fluctuations should reproduce a pull width of 1.0 if the BB-lite
  recipe is correct. The toy scan provides exactly this check; if the
  pull width comes out > 1.0 (overcoverage from BB-lite), σ_total is
  *over*-stated and the analysis is closer to its statistical limit
  than the headline says. If pull width < 1.0 (undercoverage), σ_total
  is *under*-stated and the headline 3.06% is too small.
- **Strategy [D10] commits 1000 toys at Phase 4b** (above methodology
  ≥500 floor), with extension to 5000 if pull-width tension > 1.5σ_MC.
  This is fine; the executor should explicitly report the 1000-toy
  pull width and its MC error (1/√(2×1000) = 2.2% relative) so the
  human gate can verify before APPROVE.
- **GoF check on toys.** The Phase 4a GoF was a 20-toy distribution
  (AN §8.2 Fig. 19) — explicitly stated as too small. Phase 4b should
  redo with ≥500 toys and report the Asimov observed −2 log L within the
  toy distribution (a true coverage check, unlike Phase 4a's
  Asimov-on-Asimov triviality).
- **Operating-point stability re-test.** The §9.2 BDT-boundary scan
  failure (rel-var = 9.28%) should re-run on the Phase 4c histmaker
  re-run output — but Phase 4b can also pre-test the hypothesis by
  running the scan with BB-lite frozen (see B1).

### Phase 4c (full-stats expected)

- **The single dominant Phase 4c work item is the histmaker re-run at
  fraction 0.05 on Delphes BG** — every other deferral (B1, B5, the
  Phase 4a [D] items) is contingent on this. Suggest the Phase 4c
  executor does this re-run *first* and re-evaluates whether items
  3, 4, 8 of §12.1 are still needed in their current form. Some may be
  resolved by the lower σ_mcstat alone (e.g., the BB-lite optimiser
  fragility may go away because the BB-lite priors are tighter at 10×
  events).
- **Combine cross-check at Phase 4c, not Phase 5.** The strategy [D8]
  commitment is binding at "alongside the primary pyhf result". Phase
  4c is the right home for this — the stats workspace will be in its
  final form by then. Phase 5 is for documentation, not new technical
  cross-checks. Suggest moving Combine cross-check from §12.1 item 6
  to a new Phase 4c gate, with the substitute test (a non-Combine
  independent statistical package — e.g., zfit unbinned, or cabinetry
  + MINUIT) acceptable as a one-time Phase 4c-specific exception.
- **Truth-matched bias test ([D9]).** The AN §9.5 method note says
  "Phase 4c will replace this with a truth-matched per-mode bias
  test". The AN should specify, at item 2 of §12.1, the *minimum*
  per-mode signal sample size needed for a meaningful per-mode pull —
  e.g., 500 events per mode × 11 modes = 5500 events; the inclusive
  CLD signal sample has 100k Phase 3 events ÷ 11 = 9k per mode if
  uniform, so the per-mode sample is sufficient. This sanity-check is
  not currently in the AN.
- **Direction of σ_total from Phase 4a → Phase 4c.** The AN says σ_total
  = 3.06% → ~1.13% after Phase 4c. The conditional toy validation at
  4b will tell us whether 3.06% is even the right starting number. If
  pull width < 1.0 (undercoverage), the σ_total improvement at 4c will
  *also* be undercoverage; the Phase 4c GoF must re-verify this.
- **Independent closure with truth-matched ZH samples.** The Phase 3
  closure test (AN §9.1) used a 50/50 split with seed 42 and is
  algebraically genuine but limited to half-statistics (0.838%
  variance). A Phase 4c closure on the truth-matched samples (item 2
  of §12.1) provides a genuinely independent closure — recommend
  running it once item 2 lands.

### Phase 5 (final documentation)

- **Combine cross-check belongs to Phase 4c, not Phase 5.** Phase 5 is
  documentation; if Combine arrives at Phase 5, it is a new technical
  result and should re-trigger a 4c-style review, not be absorbed into
  the 5-bot panel as a routine documentation item. (See above.)
- **Phase 5 narrative coherence.** After Phase 4c the open items will
  collapse from 8 to ~2 (the Combine cross-check + perhaps the 2D fit
  stretch). The Phase 5 AN should re-narrate the σ_total story
  *without* the Phase 4a placeholder framing — i.e., the Phase 5 AN
  should read as if the 1.13% σ_total had been the result from the
  start, with the Change Log carrying the audit trail (per
  methodology §6.6 "Post-regression AN cohesion").
- **Combine the Phase 4a/4b/4c numbers into a cohesive narrative.**
  The Phase 5 AN should plot σ_stat,data only / σ_total / σ_syst as
  a function of Phase (4a → 4b → 4c) with a single bar chart showing
  the path to the Li2025 0.68% target. The current AN §11 Fig. 23
  shows only Phase 4a; Phase 5 should include 4b and 4c bars next
  to it.
- **Resolving-power statement at Phase 5.** Strategy §3.2 binding sanity
  is "total systematic impact negligible compared to the 0.68%
  statistical precision". Phase 5 must make this explicit on σ_total
  *and* σ_stat,data only, with a single number summarising
  σ_syst / σ_stat ratio. If Phase 4c hits σ_total = 1.13% and σ_syst =
  0.68% / σ_stat,data only = 0.66%, then σ_syst / σ_stat ≈ 1.03 — the
  measurement is *not* statistically limited at Phase 4c. This would
  itself be a Phase 4c [D] revision (the strategy committed to
  statistical limitation as the binding sanity target). Phase 5 must
  decide whether to (a) accept this and re-classify the binding sanity
  target, or (b) further reduce σ_syst (by tightening FSR, BES, mu_id
  priors) to recover statistical limitation.

---

## 4. Final verdict

**ITERATE.**

Three Cat A items (FSR rank-1 (asym), bias-test/per-mode tautology,
Combine [D8] silent deferral) must be resolved before PASS. Two of the
three are documentation-only fixes (~30 min agent time each); the third
(FSR re-run) is < 1 hour of agent time. The arbiter dismissal rule
§6.5.1 (no dismissal under 1 hour) applies to all three.

After Cat A resolution, the analysis is in genuinely strong shape and
the Cat B items can be addressed in the same iteration or carried to
Phase 4b as documented decisions. Cat C suggestions are accept-when-
convenient.

The strengths (S1-S7) are above the bar for Phase 4a. The chain-mismatch
caveat, the σ_total framing, and the Phase 4c open-item list are all
exemplary. With the FSR rerun, the bias-test wording fix, and the
Combine [D] revision, this analysis is on a clean Phase 4b path.

— Constructive Reviewer (session 2026-04-28)
