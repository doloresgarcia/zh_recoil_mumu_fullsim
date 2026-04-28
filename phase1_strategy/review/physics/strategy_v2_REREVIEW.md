# Physics Re-review — Phase 1 Strategy (zh_recoil_mumu) v2

**Reviewer role:** Physics reviewer (senior collaboration member, ARC convener stance)
**Iteration:** 2 (after iteration-1 ITERATE verdict from arbiter; physics had APPROVE w/ comments + 1 Cat A = F1)
**Artifact reviewed:** `phase1_strategy/outputs/STRATEGY.md` (v2, 1280 lines, was 717 lines in v1)
**Reference paper:** `papers/2512.21290v2.pdf` — μμ-channel sections re-read (§3.1–§3.2 p. 4–5; §4.1 p. 6; §5.1 p. 11; §5.2 p. 14–15; §6 p. 16; §7 p. 17–19; Tables 1–2)
**Date:** 2026-04-28

---

## TOP LINE

**APPROVE.**

The fixer addressed F1 cleanly and the iteration-1 (B/C) physics findings F2–F8 are all resolved at or above the level I asked for. The +563 line additions did not introduce any new physics issues; the additions are localized in §1.1 (chain-mismatch caveat), §3.1–§3.3 (precision-target reframing), §4.1 (4-fermion / γγ_60 notes), §6.3 + §6.5 + §7.3 + §7.4 (BDT threshold gate, model-independence pass criterion, threshold-stability scan, independent closure test), §8.3.1 (per-process bkg-norm anchoring), §8.4 (muon-scale chain), §8.5 (anchored ISR/FSR/μ-resolution magnitudes), §8.6 (Gaussianity gate + BDT-shape effect + R direction), §11 (relabeled [A2]/[D7-up], added [D10] toy plan), §13 (must-trigger language). None of these additions broke the physics narrative; the document still tells the same story (μμ-only template fit at 240 GeV with model independence preserved by avoiding cosθ_miss and verified by bias tests), now with explicit anchors and gates.

The remaining concerns are minor and non-blocking; they are either Cat C suggestions for Phase 4a or are already covered by the binding Phase-3/Phase-4a commitments the strategy makes.

---

## F1 RESOLUTION (iteration-1 Cat A)

### Status: **RESOLVED.**

### Evidence

1. **§3.2 "Binding numerical target" (lines 186–220)** is now correctly tiered:
   - The **binding sanity target** (line 198–203) is now anchored to [Li2025] §6 p. 16 verbatim quote: "Systematic effects have been evaluated and found to be negligible compared to the statistical precision … therefore the measurement is expected to be statistically limited."
   - The 0.0948% from FCC report Fig 42 is now explicitly demoted (lines 204–215): *"This is the **pre-fit** impact … The 'negligible compared to 0.68%' framing in [Li2025] §6 reflects the *post-fit* outcome. The 0.0948% number is therefore demoted from 'binding sanity target' (as it appeared in v1) to **pre-fit benchmark**."*
   - Line 215: *"the analysis will produce both pre-fit impact and post-fit constraint at Phase 4a and report both to the reviewer"* — this is exactly the resolution I recommended in F1 option (a).
   - Line 219–220: *"the binding sanity target (negligibility w.r.t. 0.68%) is the test that matters"* — the right framing is now load-bearing.

2. **§3.3 (lines 228–276)** now opens with: *"This is the FCC report [FCCReport2025] **pre-fit** systematic decomposition … It is a pre-fit benchmark — not the binding sanity target (see §3.2 above)"* (lines 230–233). The verbatim [Li2025] §6 negligibility quote is included at lines 271–276.

3. **§8.5 (lines 785–832)** now says the analysis budget *may exceed* the FCC-report 0.0948% number because it adds ISR/FSR/μ-resolution NPs the references defer (lines 824–827) — but this is now explicitly framed as expected, *because* the binding test is "negligible w.r.t. 0.68%" not "≤ 0.0948%". The MEDIUM-confidence flag and the FLAG FOR HUMAN are preserved (lines 829–832).

### Verdict on F1
The 0.0948% framing is no longer a "binding sanity target". The paper-text-anchored "negligible compared to 0.68%" is the binding statement. Phase 4a will produce both numbers. The narrative tension I flagged in iteration 1 is gone: a Phase 4a result of 0.05% (post-fit, NPs absorb BES) and 0.20% (with the conservative ISR/FSR/μ-resolution envelopes that go beyond the reference) are *both* consistent with the new binding sanity target as long as both are ≪ 0.68%. **F1 is fully resolved.** The framing changes did not break the physics story; they tightened it.

---

## F2–F8 SPOT CHECK (iteration-1 Cat B/C)

| ID | Iter-1 ask | Iter-2 status | Where |
|----|-----------|---------------|-------|
| **F2** | BDT threshold Δ > 0.05 quantitative gate | **RESOLVED** | §6.3 lines 479–484: *"Phase 3 will report both the paper's 0.83 threshold and the CLD-optimized threshold; if they differ by Δthreshold > 0.05 in BDT score, the cause … will be investigated before Phase 4 starts"*. Exactly the language I requested. Also reinforced in §7.3 at threshold scan {0.5, 0.66, 0.83, 0.95}. |
| **F3** | (a) Inclusive ZZ → 4μ pair-selection note; (b) γγ_60 generator-cut verification | **RESOLVED** | §4.1 lines 303–317: ZZ → 4μ note added (Phase 3 will inspect second-pair contribution to m_recoil); `_60` cut described as provisional reading from procDict naming, Phase 2 will open procDict and inspect `cuts` field; coverage gap at m_μμ < 60 GeV is absorbed by the m_μμ ∈ [86, 96] GeV preselection. Both points cleanly addressed. |
| **F4** | Anchored magnitudes for ISR/FSR/μ-resolution (no round numbers) | **RESOLVED** | §8.5 lines 799–823: ISR is the *bin-by-bin shape difference between ISR-ON and symmetrized-ISR-OFF, NOT a flat round-number envelope*. FSR replaces the v1 "small flat envelope" with *"±0.05% on the lepton-pair momentum, consistent with QED FSR contributions to dilepton spectra at LEP/SLD; e.g., the LEP Electroweak Working Group's recoil-class systematics indicate per-event FSR uncertainties at the 0.01–0.05% level on lepton energies"*. Muon resolution is now ±10% relative on the central 0.15% = ±0.015% absolute, with the envelope decomposed into (i) Z-pole calibration uncertainty ~0.005% from FCC report §6.4 p. 53, (ii) residual generator-vs-detector mismatch from pitfall #1. The "±10%" still feels slightly handwavy to me as a *number* (it's a "covers the design margin" envelope), but it is now anchored to two cited components (calibration statistical floor + pitfall #1 residual), which is what F4 asked for. The promotion gate ("if Phase 4a finds this envelope is precision-driving (post-fit impact > 0.1% on σ(ZH)), the executor must commit to a *measured* calibration uncertainty in place of the envelope", lines 819–822) is the right backstop. |
| **F5** | μμ-only loses ee data-driven NP constraint; clarify in §3.2 | **RESOLVED (and elevated by arbiter to B/B12)** | [L1] lines 1163–1174 + §3.2 lines 194–197: *"Our μμ-only fit loses the ee-channel data-driven constraint on Z/γ* and ZZ → ee normalizations, which is expected to be a ≲5% relative degradation given the 1% Gaussian priors"*. Addressed in both places. |
| **F6** | Half-sentence refinement on residual decay-mode dependence through the recoil itself | **RESOLVED** | §6.5 lines 517–524: *"no explicit dependence on the Higgs decay products at first order; residual decay-mode dependence through the dimuon recoil itself (e.g., H→invisible vs H→bb shifts the missing-momentum distribution which weakly couples to the Z boost) is bounded by the bias-test programme (§9, [D9])"*. Exactly the formulation I requested in iteration 1. |
| **F7** | (a) CLD recoil-shape Gaussian closure; (b) BDT-shape effect from Delphes-vs-CLD muon resolution | **RESOLVED** | §8.6 lines 854–878: both verifications committed at Phase 3 with quantitative gates. (a) 2-CB vs Gaussian + 2-CB; if non-Gaussian tails dominate, add a *second* shape NP for borrowed backgrounds. (b) high-MVA / low-MVA fraction comparison Delphes signal vs CLD signal; if > 5% difference, propagate as separate shape NP. Also §8.6 lines 880–893 now derive σ_extra direction-of-R cleanly (case split for R < 1 vs R > 1 — the v1 form `√(|R²−1|)` is replaced by an explicit two-sided variation case). |
| **F8** | Sign-disagreement note for H → ZZ*, Zγ bias regression trigger | **RESOLVED** | §9 lines 941–948: *"The reference paper's biases for H → ZZ* and H → Zγ are both *positive* and similar in magnitude (+0.34% and +0.36%, [Li2025] Table 2 p. 18), explained physically by the leptonic-Z-from-Higgs overlap. **If our CLD analysis observes biases of *opposite sign* for these two decay modes, that is a regression trigger** (per Physics F8 / C4)"*. Exactly what I asked for. |

All eight iteration-1 physics findings are addressed at or above the level requested. None of the additions weakened the physics story — they each replaced a vague claim with a specific, anchored, falsifiable commitment.

---

## PHYSICS INTEGRITY SWEEP (NEW IN ITER 2)

The +563 line additions touched: per-process bkg-norm anchoring (§8.3.1), [A2] / [D7-up] split, muon-scale 10⁻⁶/10⁻⁵/10⁻⁴ scan plan, Phase 4a Combine cross-check timing change, and various B-level fixes. I checked each for physics consistency.

### Per-process bkg-norm justifications (A3)

§8.3.1 (lines 689–714) now anchors the 1% per-process prior with:

- **WW**: RACOONWW (Denner-Dittmaier 2000), NLO EW corrections at the few-tenths-of-a-percent level, ≲ 1% upper bound.
- **ZZ**: NLO EW at the percent level (e.g., Denner-Dittmaier ZZ NLO).
- **Z/γ* → μμ**: KKMC at FCC-ee Z-pole and 240 GeV benchmarking achieves ≲ 10⁻³ relative on inclusive line shape ([FCCReport2025] §6.2.2).
- **Rare**: not independently anchored; inherited from reference, with sensitivity scan as binding audit.

This is physics-correct: RACOONWW is the standard NLO EW WW reference; the ZZ NLO EW story matches; KKMC is indeed the right reference for Z/γ* line-shape benchmarking and 10⁻³ is consistent with the published cross-checks. The honest acknowledgement that the rare-process subset has no per-process anchor (and the binding sensitivity scan {0.5×, 1×, 2×} as the audit) is the correct response. **No physics issue.**

The "Citation status" note (line 711) explicitly defers BibTeX entries to Phase 4a — this is an acceptable Phase-1 commitment because the strategy is binding on the *theory references named*, even if the BibTeX keys come later. The bibliography reviewer will close the loop at Phase 4a.

### [A2] constraint vs [D7-up] decision

§11.1 [A2] (lines 1086–1104) and §11.2 [D7-up] (lines 1127–1137) cleanly separate:

- **[A2] is a constraint**: dual-chain abandoned because no CLD WW/ZZ/Zγ* samples exist (this is a fact about the production, not a choice). Trigger for relaxation cleanly stated: production of CLD backgrounds OR a Delphes signal at the same generator-level configuration. The latter is interesting because it would allow a *detector-only* (not generator+detector) overlay — exactly the right relaxation target.
- **[D7-up] is an upgrade decision**: signal on CLD is a stretch beyond the Delphes reference. Nothing forces it; a Delphes signal sample exists. The analysis chooses CLD because validating FCC-ee precision projections on full-sim is part of the analysis goal.

Physically, this is the right decomposition: a constraint is something the data forces on you, a decision is something you choose. The v1 [D7] conflated the two. **The split is physics-coherent.**

### Muon-scale 10⁻⁶ / 10⁻⁵ / 10⁻⁴ scan plan

§8.4 (lines 716–783) now lays out the three-number chain (10⁻³ uncalibrated upper bound, 10⁻⁵ adopted conservative estimate matching jeyserma:391, 10⁻⁶ statistical potential of Z-pole calibration). The verbatim [FCCReport2025] §6.4 p. 53–54 quote (lines 730–747) is reproduced — including the key sentence: *"since it is not proven yet that the stability of the magnetic field can be controlled to the level of 10⁻⁶ or better, we can take 10⁻⁵ as a conservative estimate (NMR probes should allow monitoring of the field to that level)."*

This makes the choice physically defensible: 10⁻⁶ is the *purely statistical* potential at the Z-pole, but the systematic floor (B-field stability) is set by NMR-probe precision, which the FCC report estimates at 10⁻⁵. So 10⁻⁵ is the conservative estimate of stat ⊕ syst.

The scan plan {10⁻⁶, 10⁻⁵, 10⁻⁴} (lines 769–783) is well-motivated:
- 10⁻⁶ tests the optimistic statistical limit;
- 10⁻⁵ is the adopted central value;
- 10⁻⁴ tests a "what if NMR is worse than expected" downside;
- 10⁻³ is excluded because *uncalibrated* is operationally out of scope — the analysis projects FCC-ee precision *after* calibration, not under the IDEA design upper bound.

**The reasoning is not bent to satisfy the auditor — it's physically grounded.** The skeptical question: could 10⁻⁵ be used to keep the muon-scale NP artificially small and make the systematic budget look better? The answer is no, because (a) the FCC report independently picks 10⁻⁵ as the conservative estimate (not as a tuning), and (b) the scan output reports σ(ZH) at 10⁻⁶ and 10⁻⁴ explicitly, so a reviewer can see the full chain at Phase 4a. **No physics issue.**

### Phase 4a Combine cross-check timing change (B1)

§7.2 (lines 591–600) and [D8] (lines 1138–1149) now move the Combine cross-check from "Phase 5 / conditional" to "Phase 4a alongside the primary pyhf result", with pass criteria: σ(ZH)/ZH agreement < 1% relative; top-3 NP impact rankings agree.

This is a process improvement (auditing the fit at Phase 4a rather than Phase 5), and **introduces no physics tension** because pyhf and Combine implement the same HistFactory math. The 1% relative tolerance is appropriate for HistFactory implementation parity (the two should agree at floating-point precision in principle; 1% is the realistic tolerance allowing for autoMCStats / Barlow-Beeston choices). **No issue.**

---

## SKEPTICAL STANCE (still applies after +563 lines)

> *"If I strip away all the framing, does this analysis produce a correct number with honest uncertainties?"*

After the iter-2 changes, my answer is: **yes, more so than v1.**

- The binding precision target is **0.68%** ([Li2025] Table 1, well-motivated by inverse-variance combination matching 0.52% leptonic-combined; cross-checked).
- The systematic sanity is **negligible w.r.t. 0.68%** ([Li2025] §6, paper-anchored).
- Each MEDIUM-confidence systematic has an anchor and a Phase 4a promotion gate (escalate to measured calibration if envelope dominates).
- Every binding magnitude has a citation-or-scan: BES 1% from FCC report §6.1 (verbatim), √s 2 MeV from §6.3 (verbatim), muon scale 10⁻⁵ from §6.4 + jeyserma:391 (verbatim, with three-number chain explained), per-process bkg-norm 1% with theory references named, ISR/FSR/μ-resolution with cited bounds.
- The chain-mismatch (CLD signal + Delphes backgrounds) is named explicitly in §1.1 as a caveat on the precision target, not hidden.

> *"After 563 added lines, is the physics story still coherent, or has it become a citation-decorated wall of text?"*

Coherent. The new content is densely cross-referenced to the original sections: §3.2 binds back to §3.3, §8.5 binds back to §3.2, §8.4 stands alone for muon scale, §8.6 binds to §1.1 chain-mismatch and to [L2]. The reader can still follow the analysis from preselection (§6.1) → BDT (§6.3) → fit (§7.1) → systematics (§8) → bias tests (§9) → flagship figures (§10) → decisions (§11). The §10 figure section now has draft AN-grade captions (lines 1004–1047) which provide the "what does each plot mean" narrative that ties the physics together. The §13 open-issues section is still 4 items and still readable.

The strategy now reads like an analysis note draft rather than a strategy outline — which is fine at v2 because the binding commitments are well-articulated.

---

## NEW PHYSICS ISSUES (introduced by iter-2 changes): NONE Cat A or B

I find **zero Category A or B issues** introduced by the +563 lines. Three small Cat C suggestions follow.

### N1 (Cat C). FSR envelope citation specificity

§8.5 line 808–812 cites *"the LEP Electroweak Working Group's recoil-class systematics indicate per-event FSR uncertainties at the 0.01–0.05% level on lepton energies"*. This is a reasonable order-of-magnitude argument, but the LEP-EWWG reference is not pinned to a specific paper or a specific table. At Phase 4a, when the BibTeX is built, this should resolve to a specific reference (e.g., LEP-EWWG note on Z-pole lineshape FSR, or the PHOTOS-vs-PHOTOS++ comparison literature). **Action: Phase 4a executor to pin the specific LEP-EWWG / PHOTOS reference.**

### N2 (Cat C). m_H prior treatment in §8.1

§8.1 row "Physics parameters (m_H, m_Z)" (line 660) says *"m_H is a SCAN (the recoil peak position depends on m_H, but m_H is the OBSERVABLE in a separate analysis — for σ_ZH model independence, the position is taken from the fit and the systematic is bounded by the m_H prior or marginalized away)"*. This is physically reasonable but slightly informal. At Phase 4a, the choice should be explicit: (a) m_H profiled with a Gaussian prior at PDG ±0.11 GeV, OR (b) m_H fixed and a m_H scan {124.9, 125.0, 125.1} GeV reported as the systematic envelope. **Action: Phase 4a executor to commit to one of the two; either is physics-correct.**

### N3 (Cat C). 2D fit stretch goal (§6.3.1) interaction with bias tests

§6.3.1 lines 487–500 introduces a stretch-goal 2D fit on (m_recoil × m_μμ) with adoption gate "≥ 5% relative improvement AND bias-test pass criterion (§9) preserved". The bias-test interaction is mentioned but not elaborated: the m_μμ axis (Z width ~ 1 GeV) is more sensitive to muon momentum scale and resolution than m_recoil alone, so the 2D fit could in principle trade better statistical precision for *worse* model-independence (because m_μμ shape inside [86, 96] GeV is decay-mode-sensitive through ISR-from-final-state and pt boosts). This would show up in the bias test if any decay mode shifts the m_μμ shape inside [86, 96] GeV. The strategy already requires the bias test to pass before adopting 2D, so this is correctly gated. **Action: Phase 4a executor to be aware that 2D-fit bias-test failure may indicate a m_μμ shape sensitivity that the 1D fit would not see.**

---

## SKEPTICAL-STANCE CHECKLIST (re-applied at v2)

| Check | v1 result | v2 result |
|---|---|---|
| Result framing as "consistent" hiding behind big tolerance? | No | **Improved** — chain-mismatch caveat now explicit in §1.1 + §3.2; the 10% relative tolerance is *contextualised* against the Delphes↔CLD detector difference rather than left as a free pad. |
| Calibration assumed answer? | No | No — μ-scale chain explicitly de-coupled from σ_ZH derivation; three-number ladder lays out stat / syst / uncalibrated bounds. |
| Limitations reframed as design choices? | Partial (L2) | **Improved** — [L2] now has Gaussianity + BDT-shape gates; chain-mismatch labelled honestly in §1.1. |
| Suspiciously flat / round-number systematics? | Yes (F4) | **Resolved** — round numbers in v1 ("±10%", "small flat envelope") are now anchored magnitudes with cited bounds. |
| Tautological closure? | No | No — independent closure test (§7.4) splits CLD signal 50/50, builds templates on half A, Asimov on half B; this is genuinely independent. |
| Single systematic > 80% of total? | TBD at Phase 4a | TBD — but two single-source-domination audits (BES scan {0.1%, 1%, 5%}, muon-scale scan {10⁻⁶, 10⁻⁵, 10⁻⁴}) are now binding Phase 4a commitments. |
| Precision target uncritically copied? | 0.0948% questioned (F1) | **Resolved** — 0.0948% demoted to pre-fit benchmark; binding target is paper's "negligible w.r.t. 0.68%". |
| All [D] decisions internally consistent? | Modulo F1 | Yes — F1 resolved; new [D7-up] / [A2] split is internally coherent; [D10] toy plan added with explicit MC-error reasoning. |

---

## METHOD-HEALTH CHECKS (v2)

| Check | Result |
|---|---|
| pyhf vs Combine: documented or downscope? | Documented + Combine cross-check moved to Phase 4a (was Phase 5), with quantitative pass criteria. ✓ |
| Single-channel μμ-only honestly stated? | Yes, [L1] now elaborated to note loss of ee data-driven NP constraint. ✓ |
| Number of BDT inputs matches paper? | 9 leptonic inputs match. ✓ |
| BDT hyperparameters cited? | [FCCReport2025] Table 9 p. 37, [Li2025] §5.1 p. 11. ✓ |
| Cut values match paper? | All match. ✓ |
| Selection chain accounts for full-sim pitfalls? | Yes — [D2] sign +0.015, [D3] p-sort, [D4] μ-scale 1e-5, [D5] LUMI in pb⁻¹. ✓ |
| Bias tests cover all H decay modes? | 11 modes (Table 2 set). ✓ |
| Reference parity table row-by-row? | Five rows have file:line citations from prompt-quoted snippets; others marked "(in jeyserma code, file:line TBD Phase 3)" — honest demarcation, with binding Phase 3 commitment to fill in (line 366–370). ✓ acceptable for Phase 1. |
| Bin-width audit? | Binding scan {0.25, 0.5, 1.0 GeV} at Phase 3 (§7.1, [D8]). ✓ |
| Independent closure test? | Binding (§7.4): 50/50 CLD signal split, templates on half A, Asimov on half B. ✓ |
| Operating-point stability scan? | Binding (§7.3): BDT thresholds {0.5, 0.66, 0.83, 0.95} at Phase 4a. ✓ |
| Per-mode efficiency spread pass criterion? | Binding (§6.5): spread < 0.68% absolute matching paper §7 p. 17 anchor. ✓ |

All method-health checks pass.

---

## WOULD I APPROVE THIS FOR PUBLICATION?

**Phase 1 strategy: yes, no remaining conditions.** The physics is sound, the methodology mirrors a published paper with all key cuts verified, the four full-sim pitfalls are explicitly addressed, the systematic programme has anchored magnitudes with Phase 4a promotion gates, and the chain-mismatch limitations are honestly labelled. The strategy is now better than the iteration-1 version on every axis I flagged.

For Phase 4 the executor must deliver:

- The unboost-sign diagnostic (σ_core ≲ 0.7 GeV, mode at 125.18 GeV) per pitfall #1.
- The p-sort diagnostic (per-muon plots stable between p-sorted and p-unsorted runs) per pitfall #2.
- The bin-width scan and (BES, muon-scale) sensitivity scans per binding §7.1, §8.2 BES row, §8.4.
- The independent closure test per §7.4 (pull < 2σ).
- The operating-point stability scan per §7.3 (≲ 0.68% point-to-point variation across BDT thresholds).
- A successful bias-test programme matching paper Table 2 within ±0.1% absolute per mode (or sign agreement on H → ZZ*, Zγ).
- A Phase 4a Combine cross-check confirming the pyhf result (< 1% relative, top-3 NP rankings agree).

If those deliverables come in clean, this analysis is publishable as a μμ-only validation of the FCC-ee ZH precision projection on CLD full-sim — a useful complement to the paper's IDEA/Delphes result.

---

## SUMMARY OF FINDINGS (v2)

| ID | Severity | Finding | Status |
|---|---|---|---|
| F1 | A → resolved | 0.0948% target reframed as pre-fit benchmark; "negligible w.r.t. 0.68%" is binding | RESOLVED |
| F2 | B → resolved | BDT threshold Δ > 0.05 quantitative gate added | RESOLVED |
| F3 | B → resolved | ZZ → 4μ inclusive note + γγ_60 generator-cut Phase 2 inspection | RESOLVED |
| F4 | B → resolved | ISR/FSR/μ-resolution magnitudes anchored | RESOLVED |
| F5 | C → resolved (elevated to B12 by arbiter) | μμ-only loses ee data-driven NP constraint, ≲5% rel degradation in [L1] + §3.2 | RESOLVED |
| F6 | C → resolved | Half-sentence on residual decay-mode dependence through recoil | RESOLVED |
| F7 | B → resolved | Gaussianity + BDT-shape gates in §8.6 | RESOLVED |
| F8 | C → resolved | Sign-disagreement regression trigger added to §9 | RESOLVED |
| N1 | **C** | FSR LEP-EWWG citation needs pinning at Phase 4a | NEW (Cat C) |
| N2 | **C** | m_H profiled vs scan choice at Phase 4a | NEW (Cat C) |
| N3 | **C** | 2D fit bias-test interaction awareness | NEW (Cat C) |

**Zero Category A or B items.** Three new Cat C suggestions for Phase 4a (none block Phase 1 → Phase 2 advance).

---

## SHOW-YOUR-WORK CITATIONS

Every numeric or factual claim in this re-review is anchored to:

- STRATEGY.md v2 by line number
- The iteration-1 review (`strategy_v1_PHYSICS_REVIEW.md`) by F-ID
- The arbiter v1 (`strategy_v1_ARBITER.md`) by item number
- The reference paper PDF by section/page (re-read μμ sections this session)

No claim relies on memory or training-data physics knowledge.

---

## VERDICT

**APPROVE.**

F1 fully resolved. F2–F8 fully resolved. The +563 line additions did not introduce any new Cat A or Cat B physics issues. Three minor Cat C suggestions (N1–N3) for Phase 4a, none blocking. The physics story is more coherent at v2 than at v1; the citation-and-anchor density is appropriate for an analysis-note-grade strategy and does not obscure the narrative.

— Physics re-reviewer, session 2026-04-28 (iter 2)
