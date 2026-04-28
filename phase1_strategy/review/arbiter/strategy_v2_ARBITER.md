# Arbiter Adjudication — Phase 1 Strategy (zh_recoil_mumu) v2 (iteration 2)

**Arbiter session:** 2026-04-28
**Iteration:** 2 of (warn at 3, hard cap at 10)
**Artifact:** `phase1_strategy/outputs/STRATEGY.md` (1280 lines)
**Companion:** `COMMITMENTS.md` (107 lines)
**Reviews adjudicated:**
- `review/physics/strategy_v2_REREVIEW.md` (APPROVE; 0A 0B 3C)
- `review/critical/strategy_v2_REREVIEW.md` (RESIDUAL; 1A 3B 1C)
- `review/constructive/strategy_v2_REREVIEW.md` (APPROVE w/ comments; 0A 0B 4C)
- `review/citation_audit/strategy_v2_CITATION_AUDIT.md` (RESIDUAL; 4A 6B 4C)

**Reference papers re-read by arbiter (this iteration):**
- `papers/ZH_mass_x_sec_Final_Report_2025.pdf` pp. 19–20 (Tbl 3/4 cutflow), pp. 45–54 (Fig 42, §5.4 Bias tests, Tbl 12/13, §6 Sources, §6.1 BES, §6.3 COM, §6.4 LEPSCALE)

---

## 0. Verdict (preview)

**ITERATE.** Four Category A items remain. The fixer cleanly resolved 6 of 8 iter-1 Cat A items on substance and made the strategy materially more honest (chain-mismatch caveat, [A2]/[D7-up] split, per-process bkg anchoring, [Li2025] §6 negligibility quote, muon-scale 10⁻⁵ chain explained). However, four Cat-A errors are present in v2 — three of them are citation/data-integrity defects, not "mechanical" page-number typos:

1. **A.1 (Fig 42 page citation)** — wrong in 8+ locations. Pure mechanical fix.
2. **A.2 (pre-cosθ_miss Rare yield swapped with post)** — a numerical / physics-relevance error: §4.3 has 3.5×10³ (post-cut) where it should have 1.43×10⁵ (pre-cut), making the cosθ_miss rejection power look ~40× weaker than the FCC report shows. This bears on the cosθ_miss-vs-BDT trade discussion.
3. **A.3 (ss-bias cross-paper mix)** — cited values attributed to FCC Tbl 12 are actually Li2025 Tbl 2 values (papers disagree at the 0.01 level on bb/cc/ss/gg/μμ/ττ).
4. **A.4 (0.005% calibration not at cited page)** — value cited to FCC §6.4 p. 53 is not present there; the page derives 10⁻⁶ = 0.0001%. This is uncited per CLAUDE.md "Numeric Constants: Never From Memory" and propagates to two locations (§8.3 line 685; §8.5 line 817).

A.2 and A.4 are NOT eligible for "PASS WITH FIXER LOOP". A.2 is a numeric error in a cutflow table that is referenced when discussing the [D6] no-cosθ_miss decision; the fix requires the executor to re-read FCC Tbl 3 carefully, not merely find/replace. A.4 is a fabricated/wrong-page numeric constant; either the source must be located or the value must be removed and the systematic re-justified.

Plus one substantive Cat-B (B1-residual): the §7.2 / §12 / header still describe the Combine cross-check as "Phase 5 / conditional" while [D8] / COMMITMENTS now bind it to Phase 4a — exactly the iter-1 finding the fixer was supposed to close. This is a self-contradiction across load-bearing sections.

**Iteration count:** 2 of 10 (warn at 3). One more iteration brings us to the warn level, but the remaining items are localized and an iteration-3 fixer pass should resolve them in well under 1 hour of agent work. No escalation.

---

## 1. Independent page-verification (arbiter direct read)

These checks were performed by the arbiter against the PDF, not relayed from reviewers.

| # | Disputed claim in STRATEGY | Verified location in FCC report | Verdict |
|---|---|---|---|
| V1 | "Fig 42 p. 51" (8+ locations: §1, §3.1, §3.2, §3.3, §8.3, §8.4, §10) | **Fig 42 is on p. 47** — caption "Fig. 42 Uncertainty breakdown on the cross-section analysis" appears at top of p. 47 followed by §5.4 "Bias tests" text. Page 51 contains §6.2 ISR text + Fig 45 (ISR ON/OFF). | **STRATEGY WRONG.** Page 47 is correct. |
| V2 | "Rare = 3.5×10³ before cosθ_miss" (§4.3 line 340) | Tbl 3 p. 19, muon final state, row "120 < m_recoil < 140 GeV" (PRE-cosθ_miss): Rare = **1.43e+05 ± 2.40e+02**. Row "|cos θ_miss| < 0.98" (POST): Rare = **3.52e+03 ± 2.54e+01**. | **STRATEGY WRONG (swapped).** The pre/post values are inverted in §4.3. The cosθ_miss cut takes Rare from 1.43×10⁵ to 3.52×10³, a ~40× rejection — substantively different from "Rare ~3.5×10³ → ~0" the strategy currently implies. |
| V3 | "[FCCReport2025] Tbl 12 p. 47" with H→ss at -0.01% (§9 line 933–940) | **Tbl 12 is on p. 48** (not p. 47). Z(μμ)H 5% column row "H → ss" reads **+0.00(+0.00)**, NOT -0.01. The -0.01 value matches **Li2025** Tbl 2 p. 18 (different paper). | **STRATEGY WRONG.** Citation says FCC Tbl 12 but values match Li2025 Tbl 2. The two reference papers disagree at the 0.01 level on bb, cc, ss, gg, μμ, ττ. Cross-paper citation mix. |
| V4 | "FCC-ee Z-pole calibration uncertainty ~0.005% statistical, [FCCReport2025] §6.4 p. 53" (§8.3 line 685; §8.5 line 817) | §6.4 p. 53–54 derivation reads: "200 MeV / √(3 × 10⁶) = 0.11 MeV. Hence, there is the statistical potential to determine in-situ the scale with a relative uncertainty of 0.11 MeV / 90 GeV = 10⁻⁶". 10⁻⁶ = 0.0001%. **No "0.005%" or equivalent appears on p. 53–54.** Page 53 says "1 MeV on the mass" via δ = 10⁻⁵ × 45 GeV propagation (1 MeV / 125 GeV ≈ 0.0008%, which is also not 0.005%). | **STRATEGY WRONG.** "0.005%" is not present at the cited page. Either fabricated, mis-derived, or sourced elsewhere — fixer must locate or remove. Per CLAUDE.md "Numeric Constants" rule, this is Cat A. |

**Arbiter conclusion on the four disputed items:** All four reviewer assertions are independently confirmed against the PDF. The four findings stand at Cat A.

Additional sweep checks while PDF was open (cross-checked reviewer claims):

- Tbl 3 p. 19: confirmed as cited (correct page on the cutflow table itself); only the *value transcription* (V2) is wrong.
- §5.4 Bias tests text on **p. 47** (correct); Tables 12 and 13 on **p. 48**.
- §6.1 BES on **p. 49** (correct).
- §6.3 COM on **p. 53** (correct, "2 MeV level or better" verbatim).
- §6.4 LEPSCALE on **p. 53–54** (correct; verbatim quotes of two paragraphs match exactly).
- Fig 40 caption on **p. 45** (correct); Fig 42 on **p. 47** (NOT p. 51).
- §6 preamble "still to be implemented" on **p. 49** (correct).

Conclusion: Critical and Citation Auditor are correct that Fig 42 is on p. 47. Citation Auditor is correct on the swapped Tbl 3 yield, the H→ss cross-paper mix, and the fabricated "0.005%" calibration. Physics and Constructive both gave APPROVE without independently verifying the page citations — their physics narrative endorsement stands but does not overrule the citation defects.

---

## 2. Iteration-2 finding adjudication (consolidated)

**Source legend:** Phys = Physics; Crit = Critical; Constr = Constructive; CitAud = Citation Auditor; Arb = arbiter raised.

### 2.1 Category A — must resolve

| # | Finding | Source(s) | Their Cats | Final Cat | Rationale |
|---|---|---|---|---|---|
| **A.1** | "Fig 42 p. 51" wrong page propagated to 8+ locations (actual: p. 47). | Crit (N1), CitAud (A.1) | A, A | **A** | Reviewers agree at A; arbiter independently verified V1. Pure mechanical fix (find/replace), but per the orchestrator's stated rule "any fabricated quote or wrong page is Category A at this re-review." Cannot dismiss. ~10 min fixer work. |
| **A.2** | §4.3 Rare yield 3.5×10³ is the **post**-cosθ_miss value, not the pre-cut value (1.43×10⁵). The downstream "after cosθ_miss these change to 4.5×10⁴, 2.2×10⁴, 2.94×10⁴, 0.04×10⁴, 4.82×10⁴" sentence also has wrong post-cut Rare (should be 0.35×10⁴, not 0.04×10⁴), and the qualitative claim "essentially zeroing Rare" is exaggerated relative to the actual 40× rejection. | CitAud (A.2) | A | **A** | Only Citation Auditor raised; arbiter independently verified V2 against Tbl 3 p. 19 — strategy is wrong. **This is a substance error, not a page typo.** It bears on the rejection-power justification of the cosθ_miss vs BDT trade-off (§6.1 / [D6] commits to NOT use cosθ_miss; the cutflow paragraph in §4.3 describes what cosθ_miss would do if used). Mis-stating the rejection power by ~40× distorts the [D6] trade-off discussion. The fix requires re-reading Tbl 3 and rewriting §4.3, not just find/replace. ~20 min fixer work. |
| **A.3** | §9 bias-test table cites "[FCCReport2025] Tbl 12 p. 47" but values listed match Li2025 Tbl 2 p. 18. H→ss = -0.01 (Li2025) vs +0.00 (FCC report Tbl 12 p. 48). The two papers differ at 0.01% level on bb/cc/ss/gg/μμ/ττ. | CitAud (A.3) | A | **A** | Only Citation Auditor raised; arbiter independently verified V3. The strategy mixes a citation from one paper with values from another. While the physics signal of the bias test (sub-percent biases, ZZ* and Zγ standout) is unaffected at the level of the [D9] regression-trigger gate (1.5% absolute), the citation-discipline failure is unambiguous. Fix: re-attribute the listed values to Li2025 Tbl 2 p. 18 (preferred — published reference) OR re-tabulate from FCC Tbl 12 p. 48 (then values change at the 0.01% level). ~10 min fixer work. |
| **A.4** | "FCC-ee Z-pole calibration uncertainty ~0.005% statistical" cited to FCC §6.4 p. 53 — NOT present at cited page. §6.4 p. 53–54 derivation gives 10⁻⁶ = 0.0001% (statistical floor) and 1 MeV on the mass via the standard δ = 10⁻⁵ × 45 GeV propagation. No "0.005%" appears. Used in §8.3 line 685 and §8.5 line 817 (twice). | Phys-N1-adjacent (Phys flagged the "±10%" envelope as still-handwavy at C-level), Crit (B4 spot-check noted "0.005% reading is reasonable but is not literally in the FCC text — it's a derivation"), CitAud (A.4) | C-adjacent / B / A | **A** | Reviewers split: Phys C, Crit accepts as derivation, CitAud A. Arbiter independently verified V4: the value is not on the cited page. Per project CLAUDE.md "Numeric Constants: Never From Memory" — *"every number that enters the analysis must come from a citable source. … At review, any uncited numeric constant is Category A."* The Critical reviewer's framing ("a derivation, OK") is too generous — derivations are fine but the strategy attributes the value to a verbatim page that does not contain it. **This is the canonical CLAUDE.md violation.** Fix: either locate the actual source page and re-cite, derive it explicitly with cited inputs, or remove "~0.005%" and replace the ±10% justification with a different anchored value. ~20 min fixer work. |

### 2.2 Category B — must address (no re-review needed if A's are clean)

| # | Finding | Source(s) | Their Cats | Final Cat | Rationale |
|---|---|---|---|---|---|
| **B.1** | §7.2 (lines 593–596), §12 (lines 1196–1203), and header line 14 still describe Combine cross-check as "Phase 5 / conditional", contradicting [D8] (§11.2) and COMMITMENTS [D8] which bind it to Phase 4a-concurrent. | Crit (N2), Constr (C-new-1) | B, C | **B** | Reviewers split on category; arbiter takes B (the higher severity) per §6.5.1. **This is the same finding the iter-1 arbiter raised as B1.** Iter-1 verdict required this be moved to Phase 4a. The fixer applied the move to [D8] and COMMITMENTS but not to the discussion sections — a partial fix that creates a self-contradiction. The contradiction is across load-bearing sections (the §12 "Method parity" statement is what a Phase 4a reviewer reads first). Cat B is correct because: (a) [D8] is the formally binding label and arbiters/reviewers go to commitments first; (b) §12 and the header are still wrong. ~10 min fixer work. **Borderline-A reasoning rejected:** the iter-1 finding was already classified B by arbiter and the binding commitment IS in place via [D8]; only the prose alignment is missing. |
| **B.2** | §8.3.1 / §8.5 cite "10⁻³ level" KKMC ↔ WHIZARD agreement to FCC §6.2.2 p. 52, but Fig 46 on that page shows percent-level (0.95–1.05) ratios and the text says "statistically compatible" qualitatively. | CitAud (B.2) | B | **B** | Arbiter accepts. The strategy overstates the precision by ~10×. Fix: soften to "statistically compatible at percent level (Fig 46)" or quote the actual paper text. ~5 min fixer work. |
| **B.3** | "Bhabha+γγ feasibility-study projection at 240 GeV is ~10⁻⁴" (§8.2 Luminosity row, line 674) lacks page/section citation. | Crit (N3) | B | **B** | Arbiter accepts. Per CLAUDE.md "Numeric Constants" rule. Fix: cite FCC-ee feasibility study Vol 2 §X.Y or remove the 10⁻⁴ alternative. ~10 min fixer work. Substance of A7 (lumi misuse) is resolved; this residual is the uncited alternative. |
| **B.4** | Off-by-one page pattern across 5 citations (Tbl 2 p. 11→p. 10; Tbl 12/13 p. 47→p. 48; Fig 33-34 pp. 38–39→p. 40; Fig 15 p. 14→p. 15). | CitAud (B.1) | B | **B** | Arbiter accepts. None individually invalidates a claim, but the pattern indicates page-recall rather than verification. Fix in single-pass page rebuild. ~15 min fixer work. |
| **B.5** | Tag-and-probe "~0.1% per muon" envelope (§8.1) and FSR "0.01–0.05% LEP-EWWG" (§8.5) lack specific paper references. | CitAud (B.3, B.4); Phys (N1) | B, C | **B** | Arbiter takes higher. Per CLAUDE.md numeric-constants rule. Acceptable Phase 1 if explicitly labeled "self-imposed envelope, to be tightened at Phase 4a"; otherwise must cite. ~10 min fixer work. |
| **B.6** | "BES = 222 MeV total" wording (§2.3) — paper says "222 MeV per beam". | CitAud (B.6) | B | **B** | Arbiter accepts. Verifiable from §6.1 p. 49 verbatim quote which says "per beam". Wording change. ~2 min fixer work. |

### 2.3 Category C — apply before commit, no re-review

| # | Finding | Source | Action |
|---|---|---|---|
| C.1 | Tbl 12/13 page typo p. 47 → p. 48 (subset of B.4 above; folded in). | Crit, CitAud | Inline. |
| C.2 | Z(ν₁ν̄₁)H typo in §8.1 line 661 → Z(ν⁺ν⁻)H. | CitAud | Inline. |
| C.3 | Add (see [D10]) cross-reference from §7.2 to toy plan. | CitAud, Constr | Inline. |
| C.4 | F2 caption "σ ≈ 1 GeV" target value uncited. | CitAud | Inline OR add Fig A1 reference. |
| C.5 | F8 in COMMITMENTS flagship list — clarify auxiliary status. | Constr | Inline. |
| C.6 | Refs 3/4 methodology-only operational parity (Yan, An). | Constr | Optional, not blocking. |
| C.7 | Phys N1 (FSR LEP-EWWG specificity), N2 (m_H profile vs scan), N3 (2D fit bias-test interaction) — all deferred to Phase 4a. | Phys | Phase 4a executor pickup; not blocking Phase 1. |

---

## 3. Comparison vs iteration 1 (which iter-1 items the iter-2 found incompletely fixed)

The iter-1 arbiter listed 8 Cat A items (A1–A8) and 12 Cat B items.

### Iter-1 Cat A status at iter 2

| Iter-1 # | Item | Iter-2 substance | Iter-2 documentation | Net |
|---|---|---|---|---|
| **A1** | Chain mismatch | RESOLVED (§1.1 + §3.2 + §3 preamble caveat) | Clean | ✓ CLEAN |
| **A2** | [D7] split into [A2] + [D7-up] | RESOLVED ([A2] constraint; [D7-up] upgrade; both files mirrored) | Clean | ✓ CLEAN |
| **A3** | Per-process bkg-norm citations | RESOLVED (§8.3.1 anchoring + Phase 4a {0.5/1/2}× scan) | Clean (BibTeX deferred to Phase 4a — acceptable) | ✓ CLEAN |
| **A4** | 0.0948% framing reconciled with paper "negligible" | SUBSTANCE RESOLVED (demoted to pre-fit benchmark) | **DEFECTIVE** — Fig 42 cited at p. 51 (actual p. 47) in 8+ locations | ✗ A.1 residual |
| **A5** | Muon-scale 10⁻⁵ vs 10⁻⁶ chain + scan | RESOLVED (§8.4 explicit; verbatim §6.4 p. 53–54 quotes verified accurate; {10⁻⁶, 10⁻⁵, 10⁻⁴} scan binding) | Clean on the verbatim quote (V also confirmed by arbiter). However — the **0.005% calibration claim added to support B4** is itself uncited (A.4). | Partial — main A5 clean; new defect A.4 attached. |
| **A6** | Bin-width source / scan | RESOLVED (Phase 3 scan {0.25, 0.5, 1.0 GeV}; both papers explicitly noted as not specifying bin width) | Clean | ✓ CLEAN |
| **A7** | Luminosity 10⁻³ misuse | SUBSTANCE RESOLVED ("well within quoted precision" reframed as negligibility; 10⁻³ anchored to conventions/fcc_ee.md) | **DEFECTIVE** — alternative "10⁻⁴ Bhabha+γγ projection" uncited (B.3) | Partial — substance clean; new B-level defect. |
| **A8** | "may" → "must" on bias-test trigger | RESOLVED (§13 lines 1221–1228 with methodology §6.7 cross-reference) | Clean | ✓ CLEAN |

**Net iter-1 closure:** 6/8 Cat A clean, 2/8 Cat A have residuals (A4 → A.1 page error; A5/A7 generated new defects A.4 / B.3). The iter-1 arbiter's A1, A2, A3, A6, A8 are fully resolved.

### Iter-1 Cat B status at iter 2

Constructive's spot-check of 16+ Cat B items (their §2 table) and Critical's spot-check of B1/B4/B11 confirm:
- B1 (Combine cross-check at Phase 4a): **PARTIALLY** — applied to [D8] but not §7.2/§12/header → **B.1 residual above.**
- B2–B12 + Arb-1, Arb-2, Arb-3: ADDRESSED.

**One iter-1 B item is incompletely fixed (B1).** Same finding as iter-1, demoted at iter-1 from Cat A to B by the arbiter — the iter-2 fixer did not propagate the move across all sections. This is the kind of incomplete fix that the orchestrator's regression checklist warns about ("All binding [D] commitments fulfilled?" — answer: yes for [D8] itself, but the prose surrounding [D8] is inconsistent).

### Iter-1 Cat C status

Constructive verified all 16 iter-1 Cat C items applied. Spot-check confirms (e.g., C1 future-work stub at §16; C2 unique citation keys [Li2025] / [FCCReport2025]; C5 detector-envelope row in §3.3). No regressions on Cat-C.

---

## 4. Regression checklist (mandatory)

Per project CLAUDE.md regression checklist, independently evaluated by arbiter:

- [ ] **Validation test failures without 3 documented remediation attempts?** N/A at Phase 1.
- [ ] **Single systematic > 80% of total uncertainty?** BES at ~100% pre-fit per §3.3 — but this is the strategy's *plan*. The §6.4 single-source-domination audit is committed at Phase 4a per [D4] muon-scale scan and §8.2 BES row scan. **No regression trigger; on track.**
- [ ] **GoF toy distribution inconsistent with observed chi2?** N/A.
- [ ] **Flat-prior gate excluding > 50% of bins?** N/A.
- [ ] **Tautological comparison presented as independent validation?** N/A — bias test perturbs B(H→X) and refits with SM templates, genuinely independent. Independent closure §7.4 also non-tautological (50/50 split).
- [ ] **Visually identical distributions that should be independent?** N/A (no figures yet).
- [ ] **Result > 30% relative deviation from a well-measured reference?** N/A.
- [ ] **All binding [D] commitments fulfilled?** YES — [D1]–[D6], [D7-up], [D8]–[D10], [A1]–[A2], [L1]–[L3] are all consistent across STRATEGY §11 ↔ COMMITMENTS.md (verified by Citation Auditor §4 and confirmed by arbiter). **However:** the Phase-4a-concurrent Combine cross-check commitment in [D8] is not propagated into §7.2/§12/header — this is *prose-vs-binding* inconsistency, not a binding-commitment failure. B-level.
- [ ] **chi² identically zero?** N/A.
- [ ] **Algebraically circular methodology?** Reviewed independently: the strategy uses LUMI as a design input ([D5] = 10.8 ab⁻¹ from [Li2025] §3.1 p. 4) and procDict cross-sections (§4.1) — does NOT back-calculate luminosity from event yields. **No circularity.**

**Regression checklist verdict:** No regression trigger fires. The strategy's plan and binding commitments remain intact. The four Cat A defects are localized (citation discipline + one numeric error in a non-binding cutflow paragraph) and do NOT trigger phase regression — they trigger another iteration of the strategy fixer.

---

## 5. Motivated-reasoning check

- **"Consistent with reference within 10%" hiding behind big tolerance?** No — chain-mismatch caveat now explicit; 10% relative tolerance is contextualized against the Delphes ↔ CLD detector difference (§3.2 + §1.1).
- **Calibration assumed answer?** No — μ-scale chain (10⁻⁶/10⁻⁵/10⁻⁴) is independent of σ_ZH; LUMI is a design input; cross-sections come from procDict.
- **Limitation acknowledged in prose but not reflected in result/uncertainty?** No — [L1], [L2], [L3], [A1], [A2] all carry rationales; [L1] gained the ≲5% degradation note.
- **Validation that passes trivially?** No — bias test, independent closure, op-point scan are all genuinely independent.
- **"Will be addressed later" without consequences?** **Yes — the B.1 residual.** The Phase 4a Combine cross-check is bound by [D8] but the §7.2 / §12 / header still hedge to Phase 5. The iter-1 arbiter's exact concern ("the cross-check has no review value if deferred") was supposed to be closed at iter 2 and was only partially closed.
- **Inflated systematics making validation trivial?** Watching: the "0.005% calibration" attached to the muon-resolution ±10% envelope (A.4) propagates a value not at the cited page. Until A.4 is resolved, the muon-resolution systematic is not properly anchored — which means it could be either too tight or too loose. Cat A.

**Conclusion:** A.4 + B.1 are direct motivated-reasoning concerns (uncited number propping up a systematic; commitment hedged in some sections after binding in another). Both are addressed by this verdict.

---

## 6. Reviewer-pressure protection

The Physics and Constructive reviewers both rendered APPROVE; the Critical reviewer rendered RESIDUAL with 1 Cat A; the Citation Auditor rendered RESIDUAL with 4 Cat A. The orchestrator brief explicitly noted that reviewers may overlap (Critical and Citation Auditor both raised Fig 42). The arbiter is asked NOT to dismiss Citation Auditor findings just because Physics/Constructive approved — and **independently verified** the four Cat A items by direct PDF reading (V1–V4 above). All four hold.

The Critical reviewer's downgrade of A.4 to "Crit accepts as derivation" is too generous: the strategy attributes "~0.005%" to a verbatim page that does not contain it. CLAUDE.md "Numeric Constants" rule is bright-line; this is Cat A.

The Physics reviewer's narrow scope (physics correctness) explains why the citation-discipline issues weren't caught — but the arbiter cannot accept Physics's APPROVE as overriding the Citation Auditor's substantiated A items.

The arbiter sides with Citation Auditor on A.1, A.2, A.3, A.4, B.2, B.3 (=Crit-N3), B.4, B.5, B.6; with Critical on A.1 (overlapping) and B.1 (=Crit-N2). The arbiter dismisses no reviewer finding.

---

## 7. Verdict

**ITERATE.**

Iteration count: 2 of 10. No escalation; warn level is at iteration 3.

The fixer agent must address the four Cat A items and the six Cat B items. Cat C items applied inline. After the fixer pass, **a 1-bot re-review by the Citation Auditor** is required to spot-check that the page corrections, the cutflow rewrite, the bias-test re-citation, and the muon-resolution calibration source are clean. Physics and Constructive do NOT need to re-review (their physics narrative endorsement stands); a fresh full-panel re-review would be overkill for citation-discipline residuals.

### Priority-ordered Cat A remediation for the fixer

**A.1 — Global page correction Fig 42 p. 51 → p. 47.**
*Action:* Find/replace "Fig 42 p. 51", "page 51, left panel", "Figure 42 (page 51", "Fig 42 page 51" → use page 47 throughout. Also delete the parenthetical "(page 45, with context for Fig 42 on page 51)" in §3.3 line 256 and replace with "(page 45 paragraph 4, referring to Fig 42 on p. 47)".
*Files:* STRATEGY.md (§1, §3.1, §3.2, §3.3, §8.3, §8.4, §10), COMMITMENTS.md (if mentioned).
*Re-reviewer check:* `grep -n "p\. 51\|page 51" STRATEGY.md COMMITMENTS.md` returns no Fig 42 hits.

**A.2 — Rewrite §4.3 cutflow paragraph from FCC Tbl 3 p. 19.**
*Action:* Re-read [FCCReport2025] Tbl 3 p. 19 muon final state row by row. Correct §4.3 line 339–345 to:
- Pre-cosθ_miss yields at "120 < m_recoil < 140 GeV": ZH = 5.31×10⁴, WW = 4.66×10⁴, ZZ = 4.15×10⁴, Z/γ* = 4.00×10⁵, **Rare = 1.43×10⁵**.
- Post-cosθ_miss yields at "|cos θ_miss| < 0.98": ZH = 4.82×10⁴, WW = 4.45×10⁴, ZZ = 2.20×10⁴, Z/γ* = 2.94×10⁴, **Rare = 3.52×10³**.
The cosθ_miss cut takes Rare from 1.43×10⁵ to 3.52×10³ (a ~40× rejection); ZZ and Z/γ* roughly halve; WW is essentially unchanged. The qualitative claim "essentially zeroing Rare" is wrong — the cut is a strong rejector but does not zero Rare. Update the prose to reflect the actual rejection power and reconnect this to the [D6] no-cosθ_miss decision (§6.1): the strategy chooses BDT over cosθ_miss not because cosθ_miss is weak but because BDT is comparable in S/B AND preserves model independence.
*Files:* STRATEGY.md §4.3 lines ~338–345; possibly §6.1 if it cross-references §4.3 numerically.
*Re-reviewer check:* The values in §4.3 match Tbl 3 p. 19 exactly; the qualitative statement about cosθ_miss rejection power is consistent with the 40× Rare reduction.

**A.3 — Re-cite the bias-test table consistently.**
*Action:* Decision: cite [Li2025] Tbl 2 p. 18 (preferred — published reference, and the listed values match it). Update §9 line 933 from "[FCCReport2025] Table 12 p. 47" to "[Li2025] Table 2 p. 18". Verify all 11 listed values match Li2025 Tbl 2 p. 18 exactly. If FCC Tbl 12 p. 48 is needed for a separate purpose (e.g., showing the FCC-internal version), make it a separate citation. Update §10 caption F8 line 999 ("Tbl 12-13 p. 47") similarly to "[Li2025] Tbl 2 p. 18 (also [FCCReport2025] Tbl 12-13 p. 48)".
*Files:* STRATEGY.md §9, §10.
*Re-reviewer check:* The cited source matches the listed values; if both papers are cited, the page numbers (Li2025 p. 18, FCC report p. 48) are correct.

**A.4 — Resolve the "0.005% calibration" claim.**
*Action:* Either (a) locate a citable source for "0.005% Z-pole calibration uncertainty" (e.g., a measured FCC-ee Z-mass projection, or a different section of the FCC report — search §7 p. 55 onward, or the Li2025 paper) and re-cite with verifiable page; (b) derive it explicitly from cited inputs (e.g., propagate the 10⁻⁶ statistical floor through a coupling factor and show the math); or (c) remove "~0.005%" from §8.3 line 685 and §8.5 line 817 and re-justify the muon-resolution ±10% envelope using a different anchor (e.g., the 1 MeV mass uncertainty per §6.4 p. 53 propagated to relative resolution).
*Files:* STRATEGY.md §8.3, §8.5.
*Re-reviewer check:* The "0.005%" value (or its replacement) is verifiably present at the cited page, OR the value is removed and the systematic is anchored to a different citable source.

### Priority-ordered Cat B remediation for the fixer (apply, no re-review on B)

| # | Action |
|---|---|
| **B.1** | Rewrite STRATEGY header line 14, §7.2 lines 593–596, §12 lines 1196–1203 to match [D8] / COMMITMENTS [D8]: "Combine cross-check runs at Phase 4a alongside the primary pyhf result (binding, [D8]); pass criteria σ(ZH)/ZH < 1% relative + top-3 NP impact rankings agree." Remove all "Phase 5 / conditional / if Phase 4a finds anomalies" hedging. |
| **B.2** | §8.3.1 line 709 + §8.5 lines 800–802: replace "10⁻³ level" with "percent-level statistically compatible (Fig 46, FCC §6.2.2 p. 52)" or quote the actual paper text "WHIZARD is producing distributions statistically compatible with the KKMC ones … A slight trend in the high p(μ⁺μ⁻) tail is observed, though within statistical uncertainty." |
| **B.3** | §8.2 Luminosity row line 674: cite the FCC-ee feasibility study Vol 2 (or equivalent Bhabha+γγ subgroup paper) for the "~10⁻⁴ projection", or remove the alternative number and retain only the conventions-envelope 10⁻³. |
| **B.4** | Page-rebuild pass on FCC report citations: Tbl 2 p. 11→p. 10; Tbl 12/13 p. 47→p. 48; Fig 33-34 pp. 38–39→p. 40; Fig 15 p. 14→p. 15. Verify each remaining citation against the PDF. |
| **B.5** | §8.1 tag-and-probe envelope line 654 + §8.5 FSR line 808–812: either add specific paper citations (FCC-ee Z-pole tag-and-probe study; LEP-EWWG specific report) or label explicitly "self-imposed envelope, to be tightened at Phase 4a when BibTeX is built". |
| **B.6** | §2.3 line 135: change "BES 0.185%/beam = 222 MeV" to "BES 0.185% per beam (= 222 MeV per beam, [FCCReport2025] §6.1 p. 49)". |

### Cat C items (apply inline, no documentation)

C.1–C.7 above. Apply during the A/B fixer pass.

### Re-review instructions

After fixer pass:

- **Re-review by Citation Auditor only** (1-bot, focused). Verify: (i) all "Fig 42" instances now read "p. 47"; (ii) §4.3 cutflow paragraph values match Tbl 3 p. 19 muon row exactly; (iii) §9 bias-test citation matches the listed values (Li2025 Tbl 2 p. 18); (iv) "0.005%" either appears at the cited page or has been replaced with a properly anchored value; (v) §7.2 / §12 / header now match [D8] / COMMITMENTS on the Phase 4a Combine timing.
- Cat B items inline-applied; spot-check 2 of 6 (B.1 prose alignment + B.4 page rebuild are the priority).
- Cat C applied without documentation.

If iteration 3 still has residual Cat A from this list, escalate per §6.5 (warn level reached). Hard cap at 10.

---

## 8. Sign-off

**VERDICT: ITERATE.** 4 Category A, 6 Category B, 7 Category C items listed above. Spawn fixer to address all Cat A and Cat B; apply Cat C inline. Re-review with Citation Auditor only (1-bot, focused on citation discipline + numeric correctness). Physics and Constructive narrative endorsements carry forward; no full-panel re-review needed.

— Arbiter, session 2026-04-28 (iter 2)
