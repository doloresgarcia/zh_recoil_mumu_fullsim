# Phase 4a Physics Review — INFERENCE_EXPECTED v1

**Reviewer role:** Physics reviewer (senior collaboration member, ARC/L2 perspective)
**Artifact reviewed:** `phase4_inference/4a_expected/outputs/INFERENCE_EXPECTED.md` and the compiled `ANALYSIS_NOTE_4a_v1.pdf` (41 pages)
**Reference paper:** arXiv:2512.21290v2 (Li et al. 2025) — quotes ±0.68% for Z(μ⁺μ⁻)H at √s = 240 GeV, 10.8 ab⁻¹
**Companion reference:** Bernardi et al. 2025 FCC feasibility report (cited throughout)
**Session:** physics_reviewer 2026-04-28T19:44:04Z

## Verdict

**REQUEST CHANGES.**

The headline σ_stat,data only = 0.657% number is interesting and the analysis programme is structurally complete (every conventions row addressed, every Phase-3 limitation acknowledged). However, multiple Category A physics issues invalidate the σ_total = 3.06% headline as currently presented, and several of the validation tests that the artifact reports as PASS do not actually test what they claim to test. In particular: (i) six of thirteen physics NPs have per-process template shifts numerically equal to zero (1e-16 level) yet are reported as ranking 1, 5, 8, 11, 12, 13 in the impact budget; (ii) the FSR rank-1 1.001% impact comes from a single one-sided Δμ on a NaN failure mode of the BB-lite optimiser, not a physical effect; (iii) the only quantitative cross-check of the fit framework — pyhf-MINUIT vs pyhf-scipy — disagrees by a factor of 4 on σ on the same workspace and is then dismissed; (iv) the 11 bias-test rows are literally copied from Li et al. 2025 Table 2 (the proxy column is NaN for every row), so the bias test is currently a citation, not a test; (v) the closure test is presented as "independent" because half-A and half-B are statistically distinct, but the BDT is trained on the full sample first — the half-split test does not retrain — making it a half-statistics extraction rather than an independent closure.

The σ_stat,data only = 0.657% number itself looks credible and the systematic-completeness table is one of the cleanest in the analysis package. With the issues below addressed (most are 4b-scope fixes, two are regression to Phase 4a code), this analysis is on track.

---

## Category A findings (must resolve before PASS)

### A1. Six of thirteen physics NPs have numerically-zero template shifts — yet are reported as driving σ_total

**Evidence.** `outputs/systematics_validation.json` records the per-process inclusive yield under nominal / +1σ / −1σ for each of seven shape-modifying NPs. For `bes`, `sqrts`, `muon_scale`, `muon_resolution`, `fsr`, and `delphes_cld_env` the relative up/down deviations are all zero or 1.842758e-16 (i.e. floating-point noise on identical numbers). The Phase 4a artifact §3.1 systematics-validation table reproduces this — every row reads `+0.000%/+0.000%`. For comparison, `isr` shows non-zero per-process shifts of 0.18%–0.19%, which is what a working systematic looks like.

The CLAUDE.md "Systematic implementation self-check" rule explicitly requires: "(2) the impact is non-zero in at least some bins" and "(5) the variation was propagated through the chain, not borrowed as a flat %". Six of seven shape NPs fail rule (2). The artifact §3.1 "self-check" is marked `[x]` — but the table immediately above the checkbox shows zeros.

**Why this matters physically.** A NP whose templates are bit-identical to nominal cannot constrain μ. Yet `fsr`, `bes`, `muon_resolution`, `muon_scale`, `sqrts`, and `delphes_cld_env` collectively occupy ranks 1, 5, 8, 11, 12, 13 of the impact ranking — and the rank-1 entry (FSR, 1.001%) is what dominates σ_syst. Either:
  (a) the templates ARE varied internally inside pyhf but the per-process inclusive-yield validator script reads pre-shift quantities — in which case the validator is broken, not the systematic; OR
  (b) the templates are genuinely zero-shift and the impact ranking is an artefact of optimiser sign asymmetry on a degenerate problem; in which case σ_syst as quoted is not physical.

The AN attempts to handle this in §6.10 by stating "the per-process template ±1σ shifts also vanish to floating-point precision — the per-process measured envelope of [L2] is what populates the actual physical impact" — but the per-process measured envelope is the deferred Phase 4c piece, so the impact in Table 7 is not currently produced by a physical effect. For `fsr` the AN states (§6.8 narrative) "the systematics-validation gate registers that the per-process template up/down shifts vanish at the numerical-precision level after the 0.05 % energy rescale". A 0.05 % rescale on a muon energy scale should produce a shift on m_recoil of order √s · 0.0005 / m_recoil ≈ 1 MeV per event, which on a 1 GeV-binned histogram is a measurable fraction of the bin contents — not zero. The "numerical-precision vanishing" is not consistent with the physics.

**Required action.** Open a regression ticket (this is a Phase 4a code issue, not a Phase 1/2/3 issue). The variation script that writes histosys templates (`build_variations.py` per the run section) must be inspected: are the up/down templates bit-identical to nominal because the shift loop is no-op'd, or is the validator reading the wrong field? Fix and re-run the impact ranking. Until this is resolved, the σ_total = 3.06% headline cannot be defended physically — the rank-1 contribution is not produced by a real shape change.

### A2. FSR rank-1 1.001% impact is one-sided NaN, not a measurement of σ_syst

**Evidence.** `outputs/np_impact_table.json` row 1: `delta_mu_up = NaN`, `delta_mu_dn = +0.01001`, `max_abs = 0.01001`. The AN §6.8 reports this honestly: `Δμ_up = "(asym, BB-lite incompatible)"`, `Δμ_dn = +1.001%`. The same applies to `muon_resolution` (rank 8, NaN up) and `delphes_cld_env` (rank 13, NaN both sides → `0 (proxy)`). 

Combined with A1, the rank-1 number is therefore: a single one-sided pyhf optimiser excursion on a templates-are-zero NP that the BB-lite-constrained optimiser then rejected on the symmetric side. The rank-1 contribution to σ_syst (which dominates the budget) is an optimiser pathology, not a physical effect.

**Comparison to the reference.** The Li 2025 paper §5.2 / Table 1 statistical-only number for Z(μμ)H at 240 GeV is 0.68% and the paper text explicitly reports systematics as "negligible compared to the statistical precision" (page 15, last paragraph of §5.2: "Other systematic effects, such as uncertainties on the center-of-mass energy or the beam energy spread, have been evaluated and found to be negligible compared to the statistical precision"). The companion Bernardi 2025 Tbl 11 systematic-budget pre-fit is cited in the AN at 0.0948% combined (AN §10.2). FSR at 1.0% in this analysis is more than 10× the published combined systematic budget, and is the rank-1 entry. This is not consistent with the physics literature.

**Required action.** (a) Fix the BB-lite optimiser failure mode for the up shift on FSR / muon_resolution / delphes_cld_env. The AN §12 item 8 already commits to this for Phase 4b — but a NaN'd rank-1 impact cannot be the headline number for Phase 4a. (b) Once both sides converge, re-evaluate whether FSR is genuinely 1% or whether (more plausibly) it is 0.05–0.1% (consistent with Li 2025 / Bernardi 2025). (c) If FSR is in fact 1%, the chain mismatch (CLD signal + Delphes BG) is the suspect — investigate.

### A3. The Combine cross-check substitute test FAILS by a factor of 4

**Evidence.** `outputs/combine_crosscheck.json`:
```
pyhf-MINUIT:  σ = 3.066%
pyhf-scipy:   σ = 12.07%
rel_dev_sigma = 293.6 %    pass_1pct = false
```
The AN §9.3 explains this as "the bracket fails to capture the full Hessian" on the BB-lite-constrained workspace. But this is not a Combine cross-check — it is two pyhf invocations on the same JSON workspace, and they disagree by a factor of 4 on σ. This is a methodology-validation failure, not a "Combine vs pyhf parity" question. Either MINUIT or scipy is computing the uncertainty on the wrong functional, on the same likelihood. If pyhf-scipy is producing 12% and the AN headline (which uses the pyhf-scipy fast path per §5.4) is 3.06%, then either the headline number was produced by a different path than the cross-check, or the cross-check pulled the wrong σ.

**Why this matters.** A measurement framework that reports σ varying by 4× between two solvers on the same likelihood cannot be used to defend a 3.06% headline as physically meaningful. This is not a "deferred" item — it is a fit-stability test that has FAILED. The AN's framing as "deferred to Phase 5 when Combine becomes available" is reframing a current methodology problem as a future deferral.

**Required action.** Resolve the pyhf-MINUIT vs pyhf-scipy disagreement at Phase 4a (or at the latest at Phase 4b before the human gate). Either fix the scipy bracket on BB-lite, OR commit to MINUIT-only for both substitute solvers and document the bracket fragility as a known limitation of the BB-lite workspace, NOT as the cross-check itself.

### A4. The "independent closure test" is half-statistics extraction, not independent closure

**Evidence.** AN §3.7: "The Phase 3 closure test splits the CLD signal sample 50/50 with seed 42 (`closure_half` column in `training_tree.npz`), trains templates on half A (per-event weights doubled), and fits an Asimov pseudo-data sample built from half B + the full Delphes-BG mix." The half-A and half-B are drawn from the SAME CLD signal sample — they are statistically independent only in the sense that no event appears in both halves. Critically:

- The BDT is trained ONCE on the full sample (Phase 3 §3.5 / AN §3.5) — the closure test does NOT retrain the BDT on half A.
- The BG templates use the FULL Delphes BG sample (not half B's BG, since BG is Delphes-only).
- The "templates trained on half A" are fits / weights — the same MC, doubled.

This is "half-statistics consistency", not closure. The closure test that conventions/extraction.md requires is a check that the extraction recovers truth on a sample drawn from a statistically independent realisation of the underlying physics — which would require a second-realisation MC sample (not a coin-flip split of the same sample). The pull = 0.55σ at half statistics is what one expects when fitting a sample to its own bootstrap mean — it tests that the optimiser converges, not that the methodology is unbiased.

**Why this matters.** Physics reviewer's CLAUDE.md prompt says: "Are closure tests genuinely independent? If the closure test uses the same MC sample as the correction derivation, the test is self-consistent by construction — this is Category A if presented as validation." The AN §3.7 / §9.1 presents the half-split as the *binding independent validation*. It is not.

**Required action.** Either (i) re-run a true closure test on a statistically-independent CLD signal MC sample (if one can be produced or borrowed — even a small one would test methodology), or (ii) re-label the half-split as "half-statistics consistency" in §9.1 and explicitly state that an independent-MC closure is deferred (with a Phase 4c/Phase 5 commitment to produce it). Do NOT continue to call this the "binding independent validation."

### A5. Bias-test fallback is a citation, not a test

**Evidence.** `outputs/bias_tests.json` shows that for every one of the 11 H→XX modes, the `phase4a_proxy_bias_pct` field is `NaN`. The `anchored_bias_pct` column is identical to the `ref_bias_li2025_pct` column (numerical equality across every row). The AN §9.5 / §7 honestly reports: "The Phase 4a bias-test programme implements the [D9] commitment in a fallback mode: the per-mode bias is extracted by perturbing the high-MVA-region ZH template by 5% (uniform in mode) and re-fitting; the per-mode bias is anchored to Li2025 Tbl 2 p.18 by scaling the Phase 4a proxy bias by the Li2025 ratio." But the proxy bias is NaN — the BB-lite-constrained workspace returned "inequality constraints incompatible" on every mode. So the "anchoring" reduces to copying the Li2025 numbers verbatim.

**Why this matters.** Model independence is the headline physics claim of this analysis (the prompt says "do model-independence check via bias tests"). The current bias test does not test the model independence of THIS analysis — it reports the model independence of THE REFERENCE PAPER. If this analysis used a different selection (it does — see A6 below), a different BDT (different operating point 0.86 vs 0.83), and a different chain (CLD signal + Delphes BG), the per-mode efficiencies could be different. Reporting Li2025's biases proves nothing about THIS analysis's model independence.

**Required action.** Either (i) fix the optimiser failure mode that returned NaN on the per-mode refits (this is plausibly the same BB-lite issue as A2/A3 — a robust optimiser should resolve it), and produce an honest set of Phase 4a per-mode biases on this workspace; or (ii) downgrade the model-independence claim explicitly: state that this analysis's model independence has NOT been tested at Phase 4a, that it is deferred to Phase 4c, and that the σ_stat,data only = 0.66% target is for a SM-Higgs branching-fraction signal only. Currently the AN claims "11/11 modes pass the 0.68% gate" — but no mode has been tested at all on this analysis.

### A6. The headline number is described as matching the published 0.68%, but the analysis configuration differs in three ways the AN doesn't quantify

**Evidence.** AN §1: "σ_stat,data only = 0.6572% — within 3.4% of the published 0.68%". The AN §10.1 explicitly invokes the chain-mismatch caveat: "Li2025's 0.68% was produced on a single-chain Delphes-IDEA configuration throughout the analysis. The present analysis runs the signal on CLD _o2_v08, while the backgrounds remain on Delphes."

But there are three additional configuration differences relative to Li 2025 that are NOT in the chain caveat:
1. **Different BDT operating point.** Li 2025 uses 0.83 (paper p.14, "yielding thresholds of 0.83 (0.66) for μ⁺μ⁻"). This analysis uses 0.86 — a +0.03 shift in operating point. AN §3.6 says this is "within the binding 0.05 gate from STRATEGY §6.3 (no investigation required)." A 3% absolute shift in the BDT working point IS a configuration difference and should be acknowledged.
2. **Cross-section input differs.** AN uses σ_ZH→μμH = 6.7643×10⁻³ pb from FCCee_procDict_winter2023_IDEA.json. Li 2025 likely uses the same procDict, so this is plausibly identical — but it is not quoted in the chain-mismatch caveat. Confirm.
3. **Pair-selection χ² coefficients.** AN §3.2 uses A=0.6, B=0.4 in the χ² combiner. Li 2025 uses Eq. 4.1 of their paper (cited as the source). Verify these are identical in normalisation.

**Why this matters (suspiciously good agreement).** The orchestrator prompt explicitly flagged this: "σ_stat,data only = 0.657% matches paper 0.68% to within 3.4% relative. This is suspiciously close given different detector simulation, different BG sample, different fit framework." The 3.4% match is impressive — but it is impressive *given* that three downstream choices (BDT WP, optimiser, fit framework) differ from Li 2025. Either:
  (a) σ_stat is genuinely insensitive to all of these (the Higgs signal yield is roughly independent of these settings in a counting fit — plausible), in which case the 3.4% match is a check on yield × acceptance, not on the full chain;
  (b) compensating errors are conspiring (the chain mismatch increases σ_stat, and the looser BDT WP at 0.86 decreases σ_stat, and they happen to cancel).

**Required action.** AN §10.1 should be expanded to enumerate ALL configuration differences (chain, BDT WP, optimiser, χ² coefficients), and explicitly state which differences are expected to affect σ_stat,data only and which are not. The current narrative ("the 3.4% rel-dev sits well within the 10% rel-tol gate that absorbs the residual chain-mismatch effects") implicitly attributes all the difference to the chain — but the chain is just one of several differences. This will not necessarily change the number, but it will make the comparison defensible.

### A7. Self-reported toy count differs from JSON: AN claims n_toys = 200, JSON shows n_toys = 20

**Evidence.** AN §13 self-check checklist: "GoF: chi²/ndf reported AND toy-based p-value (n_toys = ~200)". `outputs/gof_results.json` field `n_toys = 20`. The toy distribution figure (PDF p.29 / Figure 19) shows ≈ 20 entries on the histogram. The AN main text in §8.2 states "Twenty toys generated from the nominal model" — internally consistent in the body. The §13 self-check is wrong by 10×. This is a small instance of the broader problem of self-checks not being verified against the JSON. 20 toys is also too few to characterise the saturated −2 log L distribution to better than ~20% on the median; for any p-value claim more precise than "p > 0.5" the toy count needs to be 200–500.

**Required action.** (i) Fix the n_toys self-check claim to match the JSON. (ii) Increase n_toys to ≥ 100 for Phase 4a, ≥ 500 for Phase 4b (Phase 4b is committed to 1000 toys per [D10]).

---

## Category B findings (should address before PASS)

### B1. σ_total framing is technically honest but rhetorically misleading

The AN reports two numbers — σ_total = 3.06% and σ_stat,data only = 0.66% — and claims the latter is the "binding metric." This is technically correct: STRATEGY §3.2 commits to σ_stat,data only as the comparison metric. But a referee reading the abstract and §1 sees "σ_total = 3.060%" first, "σ_stat,data only = 0.657%" second, and "passes the binding 10% relative tolerance gate" third — the eye reads PASS without realising the binding metric is the smaller number, not the headline number.

The framing IS honest (every section explains the decomposition), but a clearer abstract would lead with: "On Asimov pseudo-data at 10.8 ab⁻¹, this analysis recovers σ_stat,data only = 0.66% (matching the Li 2025 published 0.68% within 3.4 %); the full-systematic σ_total = 3.06% includes 2.91% MC-statistical noise from partial-fraction Delphes backgrounds, which Phase 4c will resolve via a histmaker re-run." Currently the abstract puts σ_total = 3.060% first.

**Suggested action.** Rewrite the abstract sentence ordering. Lead with σ_stat,data only.

### B2. Resolving-power statement uses σ_stat,data only — but the binding measurement is σ_total

AN §7.4: "δσ_predict (2σ) = 1.31% at the Phase-3-comparable figure ... sufficient to distinguish the SM ZH cross section from a 1.5% beyond-Standard-Model rescaling at > 2σ." This is correct under the stat-only assumption. But a SM vs BSM 1.5% distinction at 2σ requires the full σ_total = 3.06% — not σ_stat,data only — because in a real measurement the systematics are ON. The AN's resolving-power statement should be the PHYSICAL resolving power, not the stat-only one. With σ_total = 3.06%, the 2σ resolving power is 6.12%, NOT 1.31%, so this measurement would not distinguish the SM from a 1.5% BSM rescaling at > 2σ in the current configuration.

**Suggested action.** Restate the resolving power on σ_total. The Phase 4c programme is the path to recovering ~1.31% resolving power; that should be the closing sentence of §7.4.

### B3. ISR systematic envelope size is generator-level, evaluated at the 0.5% wreweight, but the validation gate compares a 0.5% reweight to a 0.18% per-process shift — these are not the same thing

AN §6.7 / §3.1: ISR is implemented as a tail-region (m_recoil > 130 GeV) ±0.5% reweight. The systematics-validation table (§3.1) shows the per-process inclusive yield shift is 0.18%–0.19% — about 3× smaller than the input 0.5%. This is consistent with a tail reweight — only a fraction of events sit in the tail, so the inclusive yield change is smaller than the per-event reweight. Good — but it is the only one of the seven shape NPs that produces a non-zero validator output. This makes ISR the lone "working" shape systematic in the §3.1 table. (See also A1.) The AN should annotate this — currently the §3.1 table presents 7 rows of `+0.000%/+0.000%` and 1 row of `+0.018%/-0.018%` (for ZH, ISR) without flagging the asymmetry as suspicious.

**Suggested action.** Add a column to §3.1 indicating which NPs produce non-zero per-process inclusive shifts and which do not. Currently the table reads "everything is 0 except ISR" but the prose claims all 7 are working.

### B4. Delphes↔CLD detector envelope uses a 5% proxy that is not derived from the CLD vs Delphes spread

AN §6.10 / STRATEGY [L2]: the `delphes_cld_env` NP is implemented as a 35 MeV Gaussian smearing of background m_recoil, with R = 1.05 ± 0.10 (the 5% relative ratio). The AN states this is "the strategy phase commits to a 5% proxy of the relative ratio R = σ_recoil^CLD / σ_recoil^Delphes as the Phase 4a placeholder, pending the Phase 4c per-process measured envelope." But the 5% is a strategy-phase guess, not a measurement. A rough check using §2.4 of the AN gives σ_core ≈ 0.85 GeV (CLD) vs σ(p)/p · p_μ ≈ 0.0015 · 50 GeV ≈ 0.075 GeV per muon → ≈ 0.7 GeV for the dimuon system → R ≈ 0.85/0.7 ≈ 1.21, i.e. a 21% ratio, not a 5% one. This rough estimate suggests the proxy is a factor of 4 too small. (The AN attempts a similar estimate in §2.4 but does not propagate it into §6.10.)

The Phase 4a proxy currently has no impact on σ (the templates are zero — see A1), so this is a Phase 4c concern. But when Phase 4c lifts the proxy to a measured envelope, the impact may be larger than 0.05% — possibly 0.5%–1%, comparable to the per-process normalisations.

**Suggested action.** Use the rough σ_core comparison to give an order-of-magnitude estimate of what `delphes_cld_env` will look like at Phase 4c. If it is plausibly 0.5%, it deserves to be bookmarked in the Phase 4a "open issues" with that caveat. Currently it is presented as a sub-leading effect.

### B5. Top-5 NP list is dominated by NPs flagged in A1 as having zero per-process shifts

The AN's "headline result" in §1 lists Top-5 physics NPs as: FSR 1.00%, norm_Zmumu 0.45%, mu_id_iso_eff 0.42%, norm_ZZ 0.25%, BES 0.24%. Of these:
- FSR (rank 1): zero per-process shifts (A1), one-sided NaN (A2).
- norm_Zmumu (rank 2): normsys, no shape — works.
- mu_id_iso_eff (rank 3): normsys, no shape — works.
- norm_ZZ (rank 4): normsys, no shape — works.
- BES (rank 5): zero per-process shifts (A1).

So 2 of the 5 "top systematics" are pyhf optimiser artefacts on zero-shift templates. The actual top-5 of working systematics is: norm_Zmumu, mu_id_iso_eff, norm_ZZ, norm_WW, norm_Rare — i.e. ENTIRELY the four per-process normalisations, all sub-1%. This would put the σ_syst budget at √(0.45² + 0.42² + 0.25² + 0.21² + 0.16²) ≈ 0.71% combined for the per-process norms alone. Adding ISR (0.086%, the working shape NP) brings σ_syst to ≈ 0.71%. That is plausibly the actual physics-systematic budget.

In contrast, the published Bernardi 2025 Tbl 11 sum is 0.0948% — about 7× smaller than even the corrected estimate above. The gap (×7) is the per-process normalisations being implemented with a 1% normsys per process, while Bernardi uses a per-process measurement constraint. AN §6.3 already cites the 1% as "a conservative number" — but a 7× inflation over the published budget is not conservative, it is a disagreement with the reference.

**Suggested action.** After A1/A2 are resolved (zero-shift NPs producing genuine impacts), recompute σ_syst from the working physics NPs only and compare to Bernardi 2025 Tbl 11. If σ_syst is still >> 0.1%, the per-process normsys magnitudes need to be revisited (the in-fit constraint from the low-MVA region IS in pyhf — the question is whether the prior of 1% is too loose).

### B6. The 2-region BDT-boundary stability scan FAIL is correctly identified, but the diagnosis is pinned to MC stat without showing the dependency

AN §9.2: "rel_var = 9.28%, FAILING the binding 5% gate from STRATEGY §7.3. ... This is consistent with the Phase 3 1-region scan result of 9.14% — the 2-region fit did not damp the rel-var because σ_total is dominated by MC stat (not by the boundary selection). With reduced MC stat at Phase 4c the rel-var should drop below 5%."

But the four boundaries 0.81/0.83/0.86/0.91 give σ_μ values of 3.186%/3.173%/3.031%/2.901% — a smooth monotonic decrease with boundary, not random scatter. If MC stat were the driver, the 4-point scan would scatter randomly; instead it shows a deterministic trend. The trend is plausibly: tighter MVA cut → higher S/B → smaller σ. This is a LEGITIMATE physics dependence on the boundary, not MC-stat noise. The AN's claim that "Phase 4c will fix this once MC stat drops" may be wrong: the σ-vs-boundary curve may simply be the physical trade-off, in which case the 5% rel-var gate is itself the wrong gate.

**Suggested action.** Re-examine the 4-point trend. If σ_μ is monotonically decreasing with boundary across the scan, that is a legitimate dependence and the 5% gate should be re-thought (perhaps "rel-var of the σ_stat-component" rather than σ_total). Pinning it on MC stat is plausibly a misdiagnosis.

### B7. Closure-test pull of 0.55σ on half-statistics is internally suspicious

AN §3.7 / Figure 7: "μ̂ = 1.00460 ± 0.00838, pull = 0.55σ." The half-statistics signal yield in this analysis at L = 10.8 ab⁻¹ is S_A,b ≈ 26,000 events. The half-A weight-doubled fit has a yield variance of 2 · 26,000 ≈ 52,000, so σ_yield/yield = √52000 / 26000 ≈ 0.87% — matching the reported 0.84%. So the closure machinery is producing the right uncertainty. But the central value 1.00460 (a +0.5% shift) at this precision is on the edge of the 1σ band — which the AN reports as "passes the binding < 2σ gate". Compare to a normal-Gaussian: the prior expectation for the closure pull on a half-split is symmetric around 0 with σ = 1; observing |pull| = 0.55 is consistent. But the +0.46% central is large enough that, combined with the chain-mismatch of A6, deserves a sentence: was this run multiple times with different random seeds, or is this a single realisation? A single +0.55σ pull with seed 42 is not strong evidence either way.

**Suggested action.** State the seed dependence (or lack thereof). Optimal: redo the closure with 5 different seed splits and report the spread. Min: state explicitly that this is one realisation.

---

## Category C findings (suggestions, no re-review)

### C1. Section 6.10 "Interpretation" is too cautious

The AN's honest reporting of "the per-process template ±1σ shifts vanish to floating-point precision — the per-process measured envelope of [L2] is what populates the actual physical impact" is admirable, but the next sentence — "Honest reporting: the impact in Table 7 is reported as '0 (proxy)' rather than as 'negligible'" — should be one paragraph higher. Currently the reader sees the impact is "0 (proxy)" before learning the script is broken, and is left confused.

### C2. References

The AN cites Yan et al. 2016, An et al. 2019, Benedikt et al. 2019, Abada et al. 2019 in §1 — good context, but Yan et al. 2016 is at √s = 250 GeV (not 240 GeV) and L = 250 fb⁻¹ (not 10.8 ab⁻¹), so is a 4-decade-stale projection. Worth retaining as historical, but the narrative "Yan et al. (2016) reports a combined-leptonic 0.42% precision at √s = 250 GeV" benefits from being moved to a footnote rather than the main §1 prose, where it competes with Li 2025 / Bernardi 2025 for the reader's attention.

### C3. Figure 17 (impact ranking)

The hurricane plot is one of the standard Higgs-coupling-result figures. The AN figure correctly puts FSR at the top — but the FSR row is one-sided (asym: only one bar visible). Add a small annotation on the figure: "FSR up failed BB-lite" so the reader doesn't read the missing bar as "no upward shift." Same for muon_resolution.

### C4. AN abstract "2-region BDT-boundary stability scan reports rel-var = 9.28% (FAIL at 5% gate), traced to MC-stat noise"

If A1/B6 turn out to imply the trend is physical rather than MC-stat-noise, the abstract needs editing. Defer this until A1/B6 resolved.

### C5. Sample inventory in Tbl 1 lists `wzp6_egamma_eZ_Zmumu` and `wzp6_gammae_eZ_Zmumu` separately

These are charge-conjugate eZ samples and should be physically identical. AN reports both with σ = 0.10368 pb (identical) and 1.12×10⁶ events at 10.8 ab⁻¹ (identical). Confirm these are independent productions (not the same sample double-counted) by spot-checking the EOS path.

### C6. The AN uses both "physics NP" and "shape NP" interchangeably

A NP can be both a "physics NP" (as opposed to a BB-lite NP) and a normsys (no shape). Standardise terminology — perhaps "physics NPs" are the 13 named NPs as a class, "shape NPs" are the 6 with histosys modifiers (bes, sqrts, muon_scale, muon_resolution, isr, fsr, delphes_cld_env), and "norm NPs" are the 7 with normsys (lumi, mu_id_iso_eff, norm_WW, norm_ZZ, norm_Zmumu, norm_Rare).

---

## Suspiciously-good-agreement check (mandatory)

The orchestrator asked: σ_stat,data only = 0.657% matches paper 0.68% to within 3.4%. What COULD go wrong that this match would NOT catch?

1. **Bug in the signal yield × acceptance × luminosity normalisation that is also present in Li 2025.** Both analyses use the same procDict cross-sections. A common cross-section bug would not be caught.
2. **A sign-flip on a small effect.** σ_stat is dominated by the signal yield in the high-MVA region (S = 41,794 per AN §3.6). A −1% signal acceptance bug + a +1% selection efficiency bug would cancel and give the same σ_stat.
3. **The full chain mismatch happening to compensate.** CLD's better signal resolution (σ_core ≈ 0.85 GeV) gives narrower signal peak → better S/B in the peak bins. Delphes BG mass distribution under the peak is the noise floor; increasing the BG fraction (to fraction 0.05) would not change σ_stat,data only because σ_stat,data only is computed with the BB-lite NPs FIXED (effectively assumes BG yields are perfectly known). So σ_stat,data only is approximately resolution-of-signal-peak limited, NOT BG-stat limited. The CLD-vs-Delphes signal resolution comparison would be the natural comparison — but the AN doesn't compute σ_recoil^CLD vs σ_recoil^Delphes (it would need a Delphes signal histmaker, deferred to Phase 4c).
4. **The fit recovers σ_stat,data only by saturating against a configuration that the closure test would not catch.** The closure test uses half-A signal + Delphes BG, fits half-B signal + Delphes BG. This tests the signal extraction is unbiased on a half-stats sample — but does NOT test that the chain has the right S/B in the peak bins, because the peak bins are populated by the same mix in both halves.

In short: σ_stat,data only = 0.66% measures roughly "S over √(S+B) in the peak bins, given the CLD signal resolution and the Delphes BG shape." It is a check on signal yield / luminosity / acceptance, NOT on the full chain. The 3.4% match is real but tests fewer things than the eye would think.

This does not undermine the analysis — it just means the agreement should be claimed for what it is (yield × acceptance × luminosity calibration vs Li 2025) rather than for what it isn't (a full reproduction of Li 2025).

---

## Statistical methodology check (mandatory)

1. **Full covariance chi²?** The AN §8.1 reports `chi² = 0.0726` over `ndf = 99` bins. The formula `χ² = Σ_b (n_b − μ_b(...))² / (μ_b + σ_syst,b²)` in Eq. 11 is diagonal — there is no full covariance matrix. The Asimov-on-Asimov context (residuals = 0 by construction) makes this moot, but the methodology is diagonal not full-covariance. **Status:** acceptable at Phase 4a (Asimov), but Phase 4b/4c MUST report full-covariance χ² when the residuals are non-zero (toy-MC and full-stats expected). The AN should preview this in §8.

2. **Extraction method hierarchy.** No corrected differential distribution; this is a counting-style template fit, not unfolding. Mean-value extraction is appropriate. **Status:** OK.

3. **Independent closure.** Discussed in A4 — half-split is not independent closure. **Status:** Category A.

4. **Per-systematic justification.** Six of seven shape NPs have zero shifts (A1). Of the seven that DO produce non-zero impacts, lumi (1×10⁻³, FCC-ee design target, Bernardi 2025 §6.1), mu_id_iso_eff (0.1% per muon, Bernardi 2025 §6.4), and norm_X (1%, "conservative theoretical prior") are each cited. The 1% norm prior, however, is not actually sourced to a measurement — it is described as "a conservative number" that "bounds the residual PDF and electroweak-scheme uncertainty." This is acceptable at Phase 4a but is a place where Phase 4c can do better via in-fit constraint from the low-MVA control region.

5. **Resolving power.** Discussed in B2. **Status:** statement uses the wrong number.

6. **Convention drift check.** STRATEGY §3.2 commits to σ_stat,data only as the binding metric, and that convention IS used. STRATEGY [D4] commits to muon_scale = 1×10⁻⁵, and that IS used (AN §6.4). No convention drift detected.

---

## Method-health questions (mandatory)

1. **Does the method actually work?** Partially. The closure converges (half-stats consistency, A4), the GoF on Asimov is by construction zero (§8.1), and the binding metric σ_stat,data only is in the right ballpark (0.66% vs 0.68%). But: 6/7 shape NPs are zero-shift (A1), the rank-1 NP is one-sided NaN (A2), and the cross-check disagrees by 4× (A3). At Phase 4a, the method partially works.

2. **Tautological comparisons?** Yes (A5) — the bias-test column is literally a copy of the Li 2025 column, so the "test" is tautological.

3. **Is the measurement scope adequate?** Yes. 47 of 50 high-MVA bins contribute to the signal extraction, 50 of 50 low-MVA bins contribute to the in-fit BG constraint. No bin exclusion via flat-prior gate. **Status:** OK.

4. **Convention drift?** None detected (see above).

---

## Recommended re-spawn plan

The orchestrator should:
1. Spawn a fix agent for A1/A2/A3 — these are interrelated (BB-lite optimiser fragility + zero-shift template generation). Likely one root cause.
2. After the fix, re-evaluate the impact ranking. The 1% FSR rank-1 entry is unlikely to survive a properly-converged fit.
3. Address A4 by either re-running closure on a statistically-independent CLD signal sample OR re-labelling §3.7 / §9.1 explicitly.
4. Address A5 by either fixing the per-mode refit (likely BB-lite issue, same as A1/A2/A3) OR formally downscoping the bias-test claim.
5. Address A6 by expanding the chain-mismatch caveat to all configuration differences.
6. Address A7 by fixing the n_toys self-check claim and increasing toy count to ≥ 100.

The Category B/C items can be addressed during Phase 4b note-writing iteration; they do not block Phase 4a PASS.

---

**Reviewer signature:** physics_reviewer (senior collaboration / ARC/L2 perspective)
**Date:** 2026-04-28T19:44:04Z
**Phase 4a artifact version:** v1
**Verdict:** REQUEST CHANGES (Category A: 7 items; Category B: 7 items; Category C: 6 items)
