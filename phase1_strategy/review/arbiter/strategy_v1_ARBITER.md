# Arbiter Adjudication — Phase 1 Strategy (zh_recoil_mumu) v1

**Arbiter session:** 2026-04-28
**Iteration:** 1 of (warn at 3, hard cap at 10)
**Artifact:** `phase1_strategy/outputs/STRATEGY.md`
**Reviews adjudicated:**
- `review/physics/strategy_v1_PHYSICS_REVIEW.md` (APPROVE w/ comments; 1A 4B 4C)
- `review/critical/strategy_v1_CRITICAL_REVIEW.md` (ITERATE; 9A 9B 6C)
- `review/constructive/strategy_v1_CONSTRUCTIVE_REVIEW.md` (ITERATE; 2A 6B 5C)
- Plot validator: N/A at Phase 1 (no figures).
**Conventions consulted:** `conventions/fcc_ee.md`, `conventions/extraction.md`,
`methodology/03-phases.md` Phase 1, `methodology/06-review.md`.
**Reference paper independently re-read by arbiter:** `papers/2512.21290v2.pdf`
pages 2–7 and 13–17.

---

## 0. Verdict (preview)

**ITERATE.** Eight Category A findings, ten Category B findings, and a
clean list of Category C suggestions. The arbiter independently confirmed
the most consequential disputes against the paper (Critical A.1, Physics
F1, Critical A.3 = Constructive A2, Critical A.8). The chain-mismatch
issue (A.1) is the load-bearing failure of the strategy as written: the
strategy presents a parity table against jeyserma's full-sim branch as
if that branch produced the published 0.68% precision, but the paper
explicitly uses Delphes IDEA throughout (page 5 §3.2). This must be
named explicitly before Phase 3 begins.

The Critical reviewer identified a comparable density of A items to the
arbiter's independent expectation; the Constructive reviewer correctly
identified the two most consequential framing/citation issues; the
Physics reviewer correctly flagged the central BES-dominance
contradiction with the paper text but missed several upstream issues
that Critical caught. The arbiter sides with Critical on most disputes;
Physics's PASS-with-comments verdict is too lenient given the chain-
mismatch and missing per-process citations. No Category A item can be
dismissed under §6.5.1 (each fix is well under 1 hour of agent work).

---

## 1. Independent verification against the paper (resolves disputes)

These checks were performed by the arbiter directly — they are not
quotes from the reviews.

| # | Claim | Paper text (verified) | Implication |
|---|------|----------------------|-------------|
| V1 | Paper uses Delphes only | §3.2 p. 5: "Detector simulation and response are performed with DELPHES, a fast simulation package…this analysis employs a modified version of the…IDEA detector" | Critical A.1 (chain mismatch) is correct. Paper has NO CLD branch. |
| V2 | Paper says systematics negligible | §5.2 p. 15: "Other systematic effects, such as uncertainties on the center-of-mass energy or the beam energy spread, have been evaluated and found to be negligible compared to the statistical precision." §6 p. 16: "Systematic effects have been evaluated and found to be negligible compared to the statistical precision (see Section 5.2); therefore the measurement is expected to be statistically limited." | Physics F1 correct: strategy's 0.0948% "binding sanity target" contradicts paper's text. The 0.0948% is from the FCC internal report Fig 42, NOT from the paper. |
| V3 | Per-process 1% bkg norm derivation | §5.2 p. 14: "Background processes (WW, ZZ, Z/γ, and rare processes) are modeled as separate components and are assigned a normalization uncertainty of 1%, consistent with theoretical predictions or dedicated measurements." | Paper does NOT name the per-process source. Critical A.3 + Constructive A2 are correct: the prior is uncited at the per-process level. |
| V4 | μμ at 240 GeV result | Table 1 p. 16: 0.68% | Strategy's binding target is correct. |
| V5 | BES = 222 MeV | §3.1 p. 4: "A beam energy spread of 0.185% (0.221%), equivalent to 222 (403) MeV, is applied to both beams" | Strategy's BES central value is correct. The "1% uncertainty on the spread itself" is not in the paper. |
| V6 | μ resolution at 50 GeV | §3.2 p. 5: "transverse-momentum resolution is σ_pT/pT ≈ 0.15%" at 50 GeV | Strategy's number is correct (paper-anchored). |
| V7 | Bias-test 5% perturbation | §7 p. 17: "perturbing the branching ratio of each Higgs decay mode individually by a fixed amount, such that the resulting variation alters the total ZH cross section by a relative amount X. Due to the relative branching ratios, this perturbation leads to much larger relative changes in certain decay modes (e.g., for X = 5%, the corresponding shift in B(H → gg) is approximately 61%)" | Strategy's 5% definition is correctly transcribed. |
| V8 | μμ selection efficiency stat unc | §7 p. 17 (Fig 10 caption + text): "statistical uncertainties on the selection efficiencies are ±0.81% for the electron channel and ±0.68% for the muon channel" with observed cross-mode spread ±0.24/-0.14% (μμ) | Paper anchors a 0.68% threshold for the per-mode efficiency spread (Constructive B6 is well-grounded). |

These independent verifications rule on the disputed items: **A.1, F1,
A.3/A2, A.8 are all factually correct.** The strategy must be revised.

---

## 2. Adjudication table (consolidated, deduplicated)

**Source legend:** Phys = Physics review; Crit = Critical review;
Constr = Constructive review; Arb = arbiter raised independently.

### 2.1 Category A — must resolve before PASS

| # | Finding (one-liner) | Source(s) | Their Cats | Final Cat | Rationale |
|---|--------------------|-----------|-----------|-----------|-----------|
| **A1** | **Chain-mismatch with reference paper not named.** Strategy reads as if jeyserma's full-sim branch produces the published 0.68%. Paper §3.2 (verified V1) is Delphes-only. The 0.68% precision target, the parity table, and the [D7] single-chain decision all need an explicit caveat. | Crit A.1, Constr A1 | A, A | **A** | Reviewers agree at A. Independently verified V1. Bears on three load-bearing strategy claims (precision target, parity table, [D7] framing). Cannot dismiss — fixing requires only adding a paragraph in §1/§3 and re-labeling [D7]. |
| **A2** | **[D7] mislabel: should be [A] constraint, not [D] decision.** Methodology §3 Phase 1 dual-chain rule requires single-chain abandonment to be labeled as a formal [A] constraint with a named relaxation trigger. Strategy uses [D7] (a decision) for what is partly a constraint and partly an upgrade. | Crit A.5, Constr A1 | A, A | **A** | Constructive correctly identifies that [D7] conflates an *upgrade* (CLD signal beyond reference) with a *constraint* (no CLD bkg). Critical correctly identifies the methodology violation. Both fixes are the same: split [D7] into [A2: dual-chain abandoned because no CLD WW/ZZ/Zγ samples] and [D7-upgrade: CLD signal as stretch beyond reference]. Update STRATEGY §11 + COMMITMENTS.md. |
| **A3** | **Per-process 1% background-norm prior is uncited at the per-process level.** Paper §5.2 (verified V3) says "consistent with theoretical predictions or dedicated measurements" but names neither. Project CLAUDE.md "Numeric Constants" forbids inheriting an uncited number — at review, any uncited numeric constant is Category A. | Crit A.3, Constr A2 | A, A | **A** | Reviewers agree at A. V3 confirms paper does not derive per-process. Strategy must either (a) add per-process theory citations (RACOONWW for WW, KKMC benchmarks for Z/γ*, etc.), or (b) explicitly note the 1% is inherited from the reference and commit to a Phase 4a sensitivity test (vary 1% → 0.5%, 1% → 2%; report dσ_ZH). |
| **A4** | **Strategy's 0.0948% "binding sanity target" contradicts the paper's "negligible" framing.** Paper §5.2/§6 (verified V2) explicitly state systematics are negligible compared to the 0.68% statistical. The 0.0948% is from FCC internal report Fig 42, not the paper, and the strategy treats both references as authoritative without flagging the tension. | Phys F1, Crit A.8 (BES dominance) | A, A | **A** | Physics F1 and Critical A.8 raise overlapping but distinct concerns. Physics F1: the 0.0948% target itself contradicts paper text. Critical A.8: the BES 1% prior is uncited verbatim. Both must be addressed. Resolution: explicitly state in §3.2/§3.3 that 0.0948% is the FCC internal-report pre-fit decomposition while the paper's "negligible" reflects post-fit constraints; quote FCC report §6.1 verbatim with page number for the 1% BES prior; commit at Phase 4a to a 10× tightening sensitivity test on the BES NP per the methodology §6.4 single-source-domination audit. |
| **A5** | **Muon momentum scale prior 1×10⁻⁵ vs strategy's own derivation arguing 10⁻⁶.** Strategy §8.4 quotes FCC report §6.4 with the chain "0.11 MeV / 90 GeV = 10⁻⁶" then chooses 10⁻⁵ (jeyserma's value). The factor-10 gap on the rank-1 NP must be reconciled — and the FCC report quotation is uncited at page level (not auditable). | Crit A.4 | A | **A** | Only Critical raised it. Verified independently: §8.4 of STRATEGY does present 10⁻⁶ as the "statistical potential" and adopts 10⁻⁵ without quantitative justification of the gap. Per methodology §6.4 single-source-domination audit, this is the precision-critical NP and must be (a) page-cited verbatim in the FCC report, and (b) accompanied by a Phase 4a commitment to scan 10⁻⁶/10⁻⁵/10⁻⁴ and report rank/impact. |
| **A6** | **Fit bin width "50 × 1 GeV" is unsourced.** Paper §5.2 (independent re-read) does not specify the binning. Bin width is precision-critical at σ_core ≈ 0.7 GeV. | Crit A.6 | A | **A** | Verified by re-reading §5.2 — paper says "the fit is performed on the recoil mass distribution in the range 100–150 GeV, divided into two regions of the BDT output discriminator" but does not state bin width. With 1 GeV bins the signal occupies only a few bins. Remediation: either cite the bin width from the FCC report with page, or commit to a Phase 3 bin-width scan (0.25 / 0.5 / 1 GeV) and use the FCC-report-matched value as primary. |
| **A7** | **Luminosity 10⁻³ misuse.** Strategy §8.2 quotes paper §5.2 ("well within quoted precision") as the source of 10⁻³, but verified V (paper p. 15) says lumi is *negligible*, not specifically 10⁻³. The 10⁻³ comes from `conventions/fcc_ee.md`, not the paper. | Crit A.7 | A | **A** | Verified: paper's "well within quoted precision" is a negligibility statement, not a number. Strategy must (a) cite the FCC-ee feasibility study lumi projection at 240 GeV with units/page, (b) state that the paper itself does not give a number for this, (c) confirm the 10⁻³ is conventions-based and acceptable as a conservative envelope OR adopt a tighter projection if cited. |
| **A8** | **Bias-test regression trigger softened from "must" to "may".** STRATEGY §13 item 4: "if any bias exceeds 0.68% on CLD … the orchestrator should be informed and a regression to Phase 1 may be triggered." Methodology §6.7 lists operating-point instability as a regression *trigger*, not optional. | Crit A.9 | A | **A** | Only Critical raised. The language is a process-protocol weakening that propagates to Phase 4 review. Fix is one word ("may" → "must"). Cannot dismiss. |

**Notes on disputes resolved by the arbiter:**

- Critical A.2 ("Method parity to combine must be concurrent not
  conditional") is **downgraded to B** (see B1 below). The methodology
  rule says "use the same or better method, OR justify a simpler method
  AND commit to implementing the published method as a cross-check".
  pyhf and Combine implement the same HistFactory math — pyhf is not a
  "simpler method", it is an alternative implementation of the same
  method. The Phase 5 Combine cross-check commitment is therefore
  consistent with the rule. However, Critical's concern that the
  cross-check has no review value if deferred to Phase 5 is correct —
  the cross-check should run at Phase 4a. This is a real issue but
  does not rise to A; it is B1.

### 2.2 Category B — must address before PASS (no re-review needed if A's are clean)

| # | Finding | Source(s) | Their Cats | Final Cat | Rationale |
|---|--------|-----------|-----------|-----------|-----------|
| B1 | Combine cross-check should run at Phase 4a, not Phase 5/conditional. | Crit A.2 | A | **B** | Per methodology, pyhf-vs-Combine is method *implementation* parity, not method-choice parity. But Critical's audit-timing argument is valid: the cross-check has no review value if deferred. Move to Phase 4a in §12 and COMMITMENTS.md. |
| B2 | BDT threshold 0.83 → re-optimize on CLD; commitment to document Δthreshold > 0.05. | Phys F2 | B | **B** | Physics correctly notes strategy already says "Phase 3 will re-optimize"; the B-level ask is to add a quantitative gate. |
| B3 | Inclusive WW/ZZ samples cover 4f — confirm Phase 3; γγ→μμ "_60" generator cut needs verification. | Phys F3 | B | **B** | Both checks are easy Phase 2/3 deliverables. |
| B4 | ISR/FSR/μ-resolution envelope magnitudes need anchored citations. "±10% on resolution" and "small flat envelope" for FSR are arbitrary round numbers. Project CLAUDE.md "Systematic variation sizing" forbids arbitrary inflations. | Phys F4, Crit B.5 | B, B | **B** | Reviewers agree. Strategy must replace round numbers with values tied to publications (e.g., σ_pT/pT = 0.15% from paper §3.2 with calibration uncertainty bound; FSR 0.01–0.05% from QED literature) before Phase 4a. |
| B5 | Delphes-borrowed background detector envelope: verify Gaussian assumption + BDT-shape effect. | Phys F7 | B | **B** | Physics F7 raises two technical points (non-Gaussian tails + BDT-shape mismatch) the strategy doesn't address. Easy Phase 3 deliverables. Constructive C4 also notes the formula direction-of-R needs derivation. |
| B6 | Reference parity table missing line numbers for ~12 of the 17 rows; "(in jeyserma code as same value)" is not a verified parity. | Crit B.9, Constr C3 | B, C | **B** | Critical at B, Constructive at C. Methodology §3 Phase 1 explicitly requires file:line citations. Take the higher severity. Easy fix: grep jeyserma analysis.py for each cut. |
| B7 | "Hadronization not applicable" justification is deferred-not-verified; isolation cone includes hadronic activity. | Crit B.2 | B | **B** | Verified: §8.1 row says "verified by checking…at Phase 3" — that is a commitment, not a verification. Re-word as "Will implement at Phase 3 (Δ AUC < 0.01 + isolation data/MC < 5% gate); contingent downgrade to N/A". |
| B8 | "Sample composition not applicable" misses Z(ττ)H + Z(νν)H + ν_eν̄_eH/eeH fusion in the signal definition (paper §2 p. 4 verified independently). | Crit B.4 | B | **B** | Verified: paper §2 explicitly includes these in the signal POI. Strategy must note the σ_VVH theory uncertainty (~5% on a ~3% sub-component → ~0.15% norm contribution). |
| B9 | Operating-point stability scan + independent closure test commitments missing (required by `conventions/extraction.md`). | Crit B.6, Crit B.7, Constr B3, Constr B4 | B×4 | **B** | Reviewers agree. Both checks are mandatory per conventions/extraction.md "Required validation checks". Add as commitments in §7.3 / new §7.4. |
| B10 | Reference analyses table thin on extracted numbers for refs 3 (Yan) and 4 (CEPC). | Crit B.1 | B | **B** | Methodology §3 Phase 1 explicitly requires this. Phase 1 reviewers should be able to compare side-by-side. Easy literature lookup. |
| B11 | Per-mode efficiency spread pass criterion not stated quantitatively (paper anchor V8 = 0.68% from §7 p. 17). | Constr B6 | B | **B** | Verified: paper Fig 10 caption + §7 text gives the 0.68% threshold. Strategy commits to producing F5 but no falsifiable gate. Easy fix. |
| B12 | μμ-only fit loses ee-channel data-driven NP constraint — should be noted as ≲5% relative degradation. | Phys F5 | C | **B** | Physics flagged as C ("suggestion"). Arbiter elevates to B because Phase 4a will compare to paper's 0.68% which is from a μμ+ee simultaneous fit; without this caveat, a 5% relative degradation could be misread as a Phase 4 failure. Add to §3.2 / [L1]. |

### 2.3 Category C — apply before commit, no re-review

| # | Finding | Source | Action |
|---|--------|--------|--------|
| C1 | Add "future work" stub paragraph for ee + hadronic channels (prompt instruction). | Crit C.6 | Add 2-3 lines at §15 or new §16. |
| C2 | Use unique citation keys (`[Li2025]` vs `[FCCReport2025]`) consistently. | Crit B.8 (downgraded) | Replace ambiguous "the paper" / "FCC report" usage. |
| C3 | Refine model-independence text in §6.5 ("residual recoil correlation"). | Phys F6 | Half-sentence addition. |
| C4 | Bias-test sign-disagreement note (H→ZZ*, Zγ both positive). | Phys F8 | One sentence in §9. |
| C5 | Add "comparison vs published 0.68% as a function of L" to flagship figure list. | Crit C.3 | Add as F8 or to F6. |
| C6 | Reference table column "Expected pull of this analysis vs this reference". | Constr C1 | One added column. |
| C7 | 2-5 sentence draft captions for F1–F7 flagship figures. | Constr C2 | Phase 5 prep. |
| C8 | Section §3.3 should add a "Detector simulation envelope (Delphes backgrounds)" row to the reference budget table. | Constr C5 | One row. |
| C9 | §8.6 derivation: σ_extra = √(R² − 1) σ_Delphes derivation (and direction-of-R sign check). | Constr C4 | One-line derivation. |
| C10 | Methodology diagram D3 ("fit decomposition" bar chart). | Crit C.5 | Add to §10. |
| C11 | m_Z = 91.2 GeV — clarify it's used only in χ² selection, not in recoil eq. | Crit C.1 | Half-sentence. |
| C12 | ττ classification cite paper §4.1 wording. | Crit C.2 | One citation. |
| C13 | cosθ_miss rationale tightening with paper §5.2 BDT-as-substitute argument. | Crit C.4 | Two-line note. |
| C14 | Phase 4b toy count plan (1000 nominal, 5000 if pull-width tension) — adopted as advisory. | Constr B5 | Add to §11.2 / new [D10] OR to phase4 CLAUDE.md. Arbiter retains at C-level (not B): the ≥500 floor is met; 1000+ is a quality opportunity, not a methodology violation. |
| C15 | Bias-test stretch test (H→Zγ at +50%) for resolving power beyond paper's 5%. | Constr B1 | Constructive opportunity, not required. Optional Phase 4 stretch. |
| C16 | 2D fit on (m_recoil × m_μμ) as Phase 4a stretch goal. | Constr B2 | Optional stretch beyond paper. Note as candidate in §6/§7. |

**Note on Constructive B1, B2, B5:** These are constructive opportunities
to *exceed* the reference. Arbiter classifies as C (suggestions /
optional stretches). The methodology requires meeting the binding
target, not exceeding it; B-level findings should be process or
correctness issues. The Constructive reviewer's mandate explicitly
allows raising opportunities, but the arbiter applies the §6.1 B/C
threshold consistently.

---

## 3. Items the arbiter raised independently (ALL REVIEWERS MISSED)

Per the §6.5 ALL REVIEWERS MISSED rule, the arbiter is the last line of
defense. After re-reading conventions and the paper:

### Arb-1 (Category B). Conventions enumeration — `conventions/fcc_ee.md` "Required systematic sources" rows not all explicitly addressed.

`conventions/fcc_ee.md` table at the end lists: ISR, generator, BES,
luminosity, detector simulation, 4-fermion bkg. STRATEGY §8.2 covers
these, BUT does not explicitly map row-by-row against the conventions
table — a Phase 1 reviewer cannot do mechanical "every row mapped".
Easy fix: re-format §8.2 to mirror the conventions table column-by-column.

### Arb-2 (Category B). FCC report quotations are not auditable.

The strategy quotes the FCC report (Section 6.1 BES, Section 6.4
muon scale, Section 6.3 COM, Figure 42 systematic budget) without
page numbers. A reviewer at Phase 4a cannot mechanically verify any
of these. Even though the paper is the binding reference, the FCC
report carries equal weight in the strategy's parity claims. Add page
numbers (Critical A.4 and A.8 partly subsume this; Arb-2 generalizes).

### Arb-3 (Category B). No COMMITMENTS.md update plan recorded.

Strategy §11 introduces [A1], [D1]–[D9], [L1]–[L3]. The remediation for
A1, A2, A3, A4, A5, A6, A7, A8 will change these labels. The strategy
should commit (in §11 or a footnote) to keeping COMMITMENTS.md in lockstep
with STRATEGY edits. This is a process commitment, not a finding the
strategy got wrong, but it forestalls a known regression failure mode
("commitment drift").

### Arb-4 (Category C). Math typography cleanup.

Strategy uses Unicode `±`, `×`, `μ`, `≥`, `≤`, `∈`, `√` in body text —
all good per the analysis-note format rule (no `$\pm$` etc.).
However, uses both `m_Z` and `mZ`/`m_{Z}`-style elsewhere; standardize.
Pure typesetting; not a finding against the strategy's content.

---

## 4. Regression checklist (mandatory after every review)

Per project CLAUDE.md regression checklist:

- [ ] **Validation test failures without 3 documented remediation attempts?** N/A at Phase 1 (no validation tests run).
- [ ] **Single systematic > 80% of total uncertainty?** YES (BES at ~100% per strategy §3.3) — but this is the strategy's *plan* against the reference, not a fitted result. The methodology §6.4 single-source-domination audit applies at Phase 4a, not Phase 1. However, A4 and A5 require BES and muon-scale audits at Phase 4a; this is on track *contingent* on those Cat-A items being closed.
- [ ] **GoF toy distribution inconsistent with observed chi2?** N/A.
- [ ] **Flat-prior gate excluding > 50% of bins?** N/A.
- [ ] **Tautological comparison presented as independent validation?** N/A — but the bias test programme [D9] is genuinely independent (perturb B(H→X), refit with SM templates), so this passes.
- [ ] **Visually identical distributions that should be independent?** N/A (no figures).
- [ ] **Result > 30% relative deviation from a well-measured reference?** N/A.
- [ ] **All binding [D] commitments fulfilled?** N/A at Phase 1 (these are the binding plan, to be checked at Phase 4).
- [ ] **chi2 identically zero?** N/A.
- [ ] **Algebraically circular methodology?** Reviewed independently — the strategy does not back-calculate luminosity from event counts; LUMI is a design input from FCC-ee feasibility study (§2.3, [D5]). Cross-section inputs come from procDict (§4.1). ✓ No circularity.

**Verdict from regression checklist:** No regression trigger fires at
Phase 1 directly. The BES dominance flag is not yet active (it's a plan
to be tested at Phase 4a). The Cat-A items A4 and A5 commit the strategy
to performing the single-source-domination audit at Phase 4a; with
those fixes, the regression risk is contained.

---

## 5. Motivated-reasoning check

Per the arbiter prompt template:

- **"Consistent with reference within 10%" hiding behind big tolerance?** No — 0.68% target is paper-quoted (V4); 10% relative tolerance is appropriate for Phase 4a Asimov.
- **Calibration assumed answer?** No — μ-scale prior is from Z-pole calibration argument, independent of σ_ZH. ✓
- **Limitation acknowledged in prose but not reflected in result/uncertainty?** YES — A1 (chain mismatch) is the canonical example. The strategy acknowledges CLD is different from Delphes but doesn't propagate this into a precision-target caveat or a [A] constraint label. This is exactly why A1 is Cat A.
- **Validation that passes trivially?** Bias test methodology is sound (perturb B(H→X) by 5%, refit with SM); no obvious tautology.
- **"Will be addressed later" without consequences?** YES — the strategy defers Combine cross-check to Phase 5 with a conditional ("if Phase 4a finds anomalies"). This is exactly the pattern §6.5.1 and the motivated-reasoning rubric warn against. Hence B1.
- **Inflated systematics making validation trivial?** The MEDIUM-confidence ISR/FSR/μ-resolution envelopes are the candidate. With round-number magnitudes (B4), the total systematic could be inflated. Anchored citations close this.

**Conclusion:** A1 + B1 are direct motivated-reasoning issues; both are
addressed by the verdict.

---

## 6. Reviewer-pressure protection note

The Physics reviewer rendered "APPROVE with comments". The Critical
reviewer rendered "ITERATE" with 9A. The Constructive reviewer rendered
"ITERATE" with 2A. The arbiter is asked not to dismiss findings because
"only one reviewer caught it". The arbiter independently verified the
disputed factual matters (V1–V8) and finds Critical's A1 (chain
mismatch), A.4 (10⁻⁵ vs 10⁻⁶), A.6 (bin width), A.7 (lumi misuse), A.9
(may→must) all hold up. Physics's PASS-with-comments verdict is
generous; the arbiter does not adopt it.

The arbiter is also asked not to dismiss reviewer findings because
"this is a minor issue" — Critical A.9 ("may" vs "must") is a one-word
fix and could be tempting to wave through. It stands as A because the
methodology §6.7 protocol calls it a regression trigger, and a "may"
defaults the audit to executor discretion. One word matters here.

---

## 7. Verdict and remediation list (priority-ordered for fixer)

**VERDICT: ITERATE.**

Iteration count: 1 of (warn at 3, hard cap at 10). No escalation.

The fixer agent must address all eight Cat-A items before re-review.
Cat-B items must also be addressed (no re-review needed if A's are
clean; the re-reviewer will spot-check B fixes inline). Cat-C items
applied before commit, no documentation needed.

### Priority-ordered Cat-A remediation for the fixer

**Each item below states: which file, what to change, what evidence
the re-reviewer will check.**

**A1 — Name the chain mismatch.** *File:* `STRATEGY.md` §1 Summary +
§3 Reference analyses. *Action:* Add a top-of-document paragraph stating
"The reference paper (arXiv:2512.21290v2) uses Delphes IDEA fast-sim
throughout (§3.2 p. 5). This analysis runs the signal on CLD full-sim
as a stretch beyond the reference; the binding precision target of
0.68% is therefore expected on a *different* simulation chain than the
reference produced. The §5 parity table compares to jeyserma's full-sim
*branch*, which is a parallel code path that did not produce the
published 0.68%." *Re-reviewer check:* The new paragraph appears before
§3.1; the [D7] label is split per A2; §3.2 acknowledges the precision
target carries a chain-mismatch caveat.

**A2 — Re-label [D7] as [A2] constraint + [D7-up] design choice.** *File:*
`STRATEGY.md` §11.1 + §11.2 + `COMMITMENTS.md`. *Action:*
Introduce **[A2]: dual-chain abandoned for signal because no CLD WW/ZZ/Zγ*
samples exist; trigger for relaxation = production of CLD WW/ZZ/Zγ* at
_o2_v08-equivalent OR production of Delphes signal at the same
generator level**. Introduce **[D7]: signal on CLD full-sim as a stretch
beyond the reference** (kept as a decision because adopting CLD is an
upgrade, not a constraint). Update both files and ensure §13 open-issue
1 references [A2] not [D7]. *Re-reviewer check:* Both [A1] and [A2]
labels appear; [D7] is reduced to the upgrade decision; COMMITMENTS.md
mirrors STRATEGY.md.

**A3 — Per-process bkg-norm citations.** *File:* `STRATEGY.md` §8.3 +
§7.1. *Action:* Add a per-process table (per Constructive A2 recommendation):
WW (cite RACOONWW or NLO EW reference), ZZ (cite the equivalent),
Z/γ*→μμ (cite KKMC at FCC-ee benchmarking), rare (cite or document as
1% conservative). For each, state σ_th and whether the 1% NP is an
*upper bound* on theory or *matched* to it. If a citation is unavailable
(rare-process subset), explicitly state that 1% is inherited from the
reference and commit to a Phase 4a sensitivity test (vary 1% → 0.5%, 1%
→ 2%; report dσ_ZH). *Re-reviewer check:* Per-process citations appear;
or, the inheritance + sensitivity-test commitment appears.

**A4 — Reconcile 0.0948% vs paper "negligible".** *File:* `STRATEGY.md`
§3.2 + §3.3 + §8.2 (BES row). *Action:* Add a sentence to §3.2/§3.3
stating: "The paper §5.2/§6 finds total systematics negligible compared
to the 0.68% statistical (paper p. 15-16). The 0.0948% pre-fit
decomposition in our Table from FCC report Fig 42 reflects pre-fit
impact before in-fit constraints (1% per-process bkg NPs absorb part of
BES). This analysis will produce both pre-fit impact and post-fit
constraint; the binding sanity target is 'systematics ≪ 0.68%' (paper
text), not '0.0948%' (FCC report decomposition)." Quote FCC report §6.1
verbatim with page number for the BES "1%" prior. *Re-reviewer check:*
Paper text is referenced and the 0.0948% framing is demoted from
"binding target" to "pre-fit benchmark"; FCC §6.1 quote with page.

**A5 — Reconcile 10⁻⁵ vs 10⁻⁶ on muon scale.** *File:* `STRATEGY.md` §8.4
+ §11.2 [D4]. *Action:* Add the FCC report §6.4 quote with page number
*verbatim*. State explicitly: "Statistical potential at FCC-ee Z-pole
calibration is 10⁻⁶ (per FCC §6.4 p. X); 10⁻⁵ is the conservative
estimate adopted by jeyserma's reference code; 10⁻³ is the
uncalibrated design upper bound. We adopt 10⁻⁵ matching the reference
implementation; at Phase 4a we will scan 10⁻⁶/10⁻⁵/10⁻⁴ and report
NP rank/impact at each value (per methodology §6.4 single-source-
domination audit)." *Re-reviewer check:* The 10⁻⁶ vs 10⁻⁵ vs 10⁻³ chain
is explicit, page citation present, sensitivity-scan commitment in §11.

**A6 — Bin width source.** *File:* `STRATEGY.md` §7.1 + §11.2 [D8]. *Action:*
Either (a) cite FCC report §5.2/§5.3 with page for the 50×1 GeV binning,
or (b) commit to a Phase 3 bin-width scan (0.25, 0.5, 1 GeV) and
adopt the FCC-report-matched value as primary. Note that paper §5.2
itself does not specify the binning (verified by re-reading paper p. 14).
*Re-reviewer check:* Either a page citation appears or the scan
commitment appears in §7 or §11.

**A7 — Luminosity number source.** *File:* `STRATEGY.md` §8.2 (Luminosity
row). *Action:* (a) Remove the "paper §5.2: 'well within quoted
precision'" citation as the source of the 10⁻³ value (paper says
*negligible*, not 10⁻³). (b) Cite the FCC-ee feasibility study
projection at 240 GeV with page/section. (c) Confirm 10⁻³ is consistent
with the projection or adopt a tighter projection. *Re-reviewer check:*
The 10⁻³ value has a feasibility-study citation; paper "well within
quoted precision" is correctly framed as a negligibility statement, not
a value.

**A8 — Bias-test "must" not "may".** *File:* `STRATEGY.md` §13 item 4.
*Action:* Replace "may be triggered" with "MUST trigger regression to
Phase 1 to re-evaluate selection or BDT input choice (per
methodology/06-review.md §6.7 operating-point regression trigger)."
*Re-reviewer check:* The single word change is present; cross-reference
to methodology §6.7 added.

### Priority-ordered Cat-B remediation for the fixer (apply, no re-review)

| # | Action |
|---|--------|
| B1 | Move Combine cross-check from "Phase 5 / conditional" to "Phase 4a, alongside primary pyhf result" in §12 + COMMITMENTS.md. State pass criterion: σ(ZH)/ZH agreement < 1% relative; top-3 NP impact rankings agree. |
| B2 | Add to §6.3: "Phase 3 will report both the paper's 0.83 threshold and the CLD-optimized threshold; Δ > 0.05 triggers investigation." |
| B3 | Add to §4.1: (a) 1-line note on inclusive ZZ → 4μ pair-selection behavior; (b) 1-line note on `_60` generator-level cut on γγ→μμ + Phase 2 verification. |
| B4 | §8.3 + §8.5: replace "±10% on resolution" and "small flat envelope" for FSR with cited values (e.g., "σ(p)/p calibration ±0.005% from FCC §6.4; ±10% systematic on the central 0.15% covers the calibration plus residual generator mismatch"; FSR "0.01–0.05% from QED literature [cite]"). |
| B5 | §8.6: add commitments to verify (a) CLD recoil shape Gaussian closure, (b) BDT-shape effect from Delphes-vs-CLD muon resolution. |
| B6 | §5 parity table: replace ALL "(in jeyserma code as same value)" cells with file:line citations from `https://github.com/jeyserma/FCCAnalyzer/blob/main/analyses/higgs_mass_xsec/analysis.py`, OR re-frame the table as "paper-text + prompt-snippet parity, full row-by-row diff deferred to Phase 3 pre-histmaker". |
| B7 | §8.1 hadronization row: change "verified by checking…at Phase 3" to "Will implement at Phase 3 (Δ AUC < 0.01 + isolation data/MC < 5% gate); contingent downgrade to N/A". |
| B8 | §8.1 sample-composition row: replace "Not applicable" with "Will implement: σ_VVH theory uncertainty (~5% relative) on the ν_eν̄_eH+e⁺e⁻H fusion sub-component (~3% of signal), giving ~0.15% norm contribution. Z(ττ)H + Z(νν)H included in signal definition per paper §2 p. 4." |
| B9 | Add §7.4 "Independent closure": split CLD signal MC 50/50; build templates on half A; Asimov pseudo-data from half B; pull on σ_ZH < 2σ. Add to §7.3 "BDT-threshold stability scan" at thresholds {0.5, 0.66, 0.83, 0.95} with chi²/ndf at each. |
| B10 | §3.1: extract numerical μμ-channel σ(ZH)/ZH for refs 3 (Yan PRD 94 113002) and 4 (CEPC An CPC 43 043002). If μμ-only line not given, state and mark as methodology-only. |
| B11 | §6.5: add pass criterion "spread of selection efficiency across 11 H decay modes < 0.68% absolute (matching paper §7 p. 17 Fig 10 caption); failure triggers Phase 3 regression." |
| B12 | §3.2 / [L1]: add note that paper's 0.68% is from a μμ+ee simultaneous fit; μμ-only fit may degrade by ≲5% relative due to losing ee data-driven NP constraint. |
| Arb-1 | §8.2: re-format to mirror `conventions/fcc_ee.md` "Required systematic sources" table column-by-column (each row of conventions → row of strategy). |
| Arb-2 | All FCC-report citations: add page numbers (or section + paragraph). At minimum: §6.1 BES, §6.3 COM, §6.4 muon scale, Fig 42 systematic budget. |
| Arb-3 | §11 footnote: commit to keeping COMMITMENTS.md in lockstep with STRATEGY.md. |

### Cat-C remediation (apply before commit, no documentation needed)

C1–C16 listed in §2.3 above. The fixer should apply all of them inline
during the A/B revision pass.

---

## 8. Re-review instructions (for the next iteration)

Per §6.5 re-review documentation: a numbered re-review artifact
(`strategy_v2_REREVIEW.md` or `strategy_v1_REVIEW_v2.md`) is required.
The re-reviewer must explicitly verify each Cat-A finding has been
addressed (cite the new STRATEGY.md text + line numbers). Spot-check 3
Cat-B items. Cat-C items are applied without documentation.

The re-reviewer should be one of the existing reviewer roles plus one
new reviewer added to the panel (per the project CLAUDE.md "Category A
or B → spawn a fix agent + re-review with a fresh reviewer"). Suggested
fresh-reviewer addition: a citation-discipline-focused reviewer (e.g.,
the BibTeX validator role used at Phase 4) to specifically audit the
A4/A5/A7/Arb-2 page-citation work.

If iteration 2 still has unresolved A items, iteration 3 with strong
warning. If iteration 5, escalate. Hard cap at 10.

---

## 9. Sign-off

**VERDICT: ITERATE.** 8 Category A, 12 Category B, 16 Category C items
listed above. Spawn fix agent to address all Cat-A and Cat-B items;
apply Cat-C inline. Re-review with the existing panel + one fresh
reviewer (citation-audit focus).

— Arbiter, session 2026-04-28
