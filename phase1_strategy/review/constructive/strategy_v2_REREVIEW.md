# Constructive Re-review — Phase 1 Strategy (v2, iteration 2)

**Reviewer:** Constructive Re-reviewer ("good cop", iter 2)
**Artifact:** `phase1_strategy/outputs/STRATEGY.md` (1280 lines, +563 vs v1)
**Companion artifact:** `COMMITMENTS.md` (107 lines)
**Date:** 2026-04-28
**Iter-1 verdict to address:** ITERATE — A1 ([D7] dishonest framing),
A2 (1% per-process background norm uncited).
**Inputs read in full:** v1 constructive review,
v1 arbiter verdict, updated STRATEGY.md (all 1280 lines), updated
COMMITMENTS.md, `prompt.md`, `conventions/extraction.md`,
`conventions/fcc_ee.md`. Reference paper `papers/2512.21290v2.pdf` was
re-checked in §3.2, §5.2, §6, and Table 1 (already read in full at iter 1).

---

## 0. Verdict (preview)

**APPROVE w/ comments.** Both iter-1 Cat A items (A1 and A2) are
RESOLVED with substantive, honest framing — not euphemism. The 12 Cat B
items spot-checked were addressed; B1, B2, B5 (the iter-1 constructive Bs)
are explicit. The honest-framing audit on the 563 added lines turns up
no new dressed-up claims. No physics errors, missing required validation,
or circular calibration found. Three new Cat C suggestions remain (one
inherited from iter 1, two new) — all should be applied at Phase 2/3, not
re-reviewed.

The strategy at v2 is now an honest, citable, falsifiable plan. The
arbiter may issue PASS.

---

## 1. Iteration-1 Cat A resolution

### A1 (Dishonest [D7] framing) — **RESOLVED**

**v1 problem:** [D7] was "single-chain CLD primary; no Phase 4c dual-sim
overlay. Justification: [A1] (no CLD WW/ZZ/Zγ* production)…" — bundling
an upgrade (signal on CLD beyond the reference) with a constraint
(backgrounds stay on Delphes because no CLD samples exist) under one
"design choice" decision label, which obscured that the reference paper
itself does not have a "dual-chain" analysis at all (it is Delphes-only).

**v2 evidence (RESOLVED):**

- **STRATEGY §1.1 "Chain-mismatch caveat"** (lines 32–60) is a brand-new
  top-of-document section that states *plainly*:
  > "The reference paper [Li2025] uses Delphes IDEA fast simulation
  > throughout (paper §3.2, p. 5: 'Detector simulation and response are
  > performed with DELPHES, a fast simulation package … this analysis
  > employs a modified version of the … IDEA detector'). The published
  > 0.68% precision was therefore produced on Delphes IDEA, not on CLD
  > full simulation. This analysis runs the *signal* on CLD full-sim
  > `_o2_v08` as a *stretch beyond the reference* ([D7-up]), while the
  > *backgrounds* remain on Delphes winter2023 IDEA because no CLD
  > WW/ZZ/Zγ*/rare samples exist at this production ([A2])."

  This is exactly the "honest, not euphemistic" framing iter 1 asked for.
  The constraint is named as a constraint; the upgrade is named as an
  upgrade.

- **[D7] is split** into [A2] (constraint) and [D7-up] (upgrade) per
  STRATEGY §11.1 (lines 1086–1098) and §11.2 (lines 1127–1137). The
  v1 [D7] label is explicitly retired with the parenthetical "Replaces
  the original [D7] 'single-chain CLD primary' framing, which conflated
  the upgrade with the constraint."

- **COMMITMENTS.md mirrors** STRATEGY: [A2] (constraint, lines 13–23) +
  [D7-up] (upgrade, lines 42–46) are present, and the file's introductory
  block (lines 8–11) reads "for WW, ZZ, Z(γ\*) → μμ, and rare backgrounds
  (no CLD samples available for those processes — see [A1])."

- **§3.2 "Binding numerical target"** (lines 187–193) carries the
  chain-mismatch caveat *attached to the precision target itself* —
  consistent with iter-1 recommendation #2: "binding *to within 10%
  relative tolerance* … larger deviations are contextualised against
  the Delphes↔CLD detector difference".

- **§5 parity-table scope** (lines 357–365) is **explicitly re-scoped**
  as "paper-text + prompt-quoted-snippet parity, NOT a full row-by-row
  diff against the jeyserma code", which fixes the iter-1 framing
  problem in S1/A1: the parity table no longer claims to verify against
  a code branch that did not produce the published 0.68%.

- **§13 open issue 1** (lines 1207–1213) flags both [A2] (constraint)
  and [D7-up] (upgrade) explicitly for human review.

The A1 fix is comprehensive and consistent across STRATEGY, COMMITMENTS,
and the §5 parity-table re-framing. The new framing is the framing
iter-1 asked for, not a euphemism.

**Status: RESOLVED.**

### A2 (1% per-process background normalization uncited) — **RESOLVED**

**v1 problem:** "1% Gaussian per process" was inherited verbatim from
[Li2025] §5.2 without per-process theory citations. The paper's "consistent
with theoretical predictions or dedicated measurements" does not
constitute a derivation; per-process anchoring (RACOONWW for WW, KKMC
for Z/γ\*, etc.) was missing. Per project CLAUDE.md "Numeric Constants",
this would be Cat A at Phase 4a.

**v2 evidence (RESOLVED):**

- **§8.3.1 "Per-process anchoring of the 1% background-normalization
  prior"** is a brand-new subsection (lines 689–714). It contains:

  1. **Explicit acknowledgement** that "[Li2025] §5.2 p. 14 quotes 1% as
     'consistent with theoretical predictions or dedicated measurements'
     but does not name the underlying source per process."
  2. **Per-process anchor table** with WW (RACOONWW [Denner-Dittmaier
     2000] cross-checked vs MoMEMta/MCFM in FCC-ee benchmarking; order
     ≲1%), ZZ (NLO EW at the percent level, Denner-Dittmaier ZZ NLO),
     Z/γ\*→μμ (KKMC at FCC-ee Z-pole and 240 GeV benchmarking, ≲10⁻³
     relative on the inclusive line shape, with [FCCReport2025] §6.2.2
     cite), and Rare (no published per-process measurement at FCC-ee;
     WHIZARD3 ~1% from procDict inspection).
  3. **Honest "Citation status"** paragraph (line 712): the WW/ZZ/Z/γ\*
     anchors are "order-of-magnitude anchors from the literature/FCC-ee
     benchmarking. Specific references will be added at Phase 4a when
     the BibTeX file is built. The 'rare' subset has no per-process
     anchor; the 1% prior is **inherited from [Li2025] §5.2 +
     [FCCReport2025] §5.2** and the rare-process sensitivity scan is
     the binding Phase 4a audit on it."
  4. **Mandatory Phase 4a sensitivity-scan commitment** (line 714):
     "for each background process, refit at priors {0.5×nominal,
     1×nominal, 2×nominal}; report σ(ZH)/ZH and the per-NP impact
     rank. Pass criterion: dσ_ZH from the 0.5%↔2% scan is ≪ 0.68% …
     Failure triggers documentation in the AN and a bid for Phase 4c
     regression on the per-process priors."

- **[D8] in COMMITMENTS** (lines 49–57) carries the binding scan
  commitment: "per-process anchoring + Phase 4a sensitivity scan {0.5%,
  1%, 2%}".

- **§7.1 fit description** (lines 578–587) cites the paper and
  FCC-report verbatim quotes, and explicitly notes "The paper does
  *not* name the per-process source; the per-process anchoring is
  documented in §8.3 below."

- **§8.2 "4-fermion bkg modelling" row** (line 676) cross-references
  §8.3.1: "covered by the 1% per-process norm. Phase 4a sensitivity
  scan {0.5%, 1%, 2%} per §8.3.1."

The fix is exactly what iter 1 asked for: per-process citations *or*
explicit inheritance + Phase 4a sensitivity-scan commitment. The
strategy provides both — anchors where they exist, explicit inheritance
where they don't, with the scan as the binding audit. The Z/γ\* row
even acknowledges the prior is **over-covering** (anchor ≲0.1% vs
inherited 1%) and commits to adopting the tighter anchor at Phase 4c
if the scan reveals the over-coverage matters.

**Status: RESOLVED.**

---

## 2. Iteration-1 Cat B spot-check

I spot-check the three iter-1 constructive Cat B items the orchestrator
called out, plus a sample of the iter-1 panel-wide B items.

### B1 (Combine cross-check at Phase 4a, not Phase 5/conditional) — **ADDRESSED**

- COMMITMENTS [D8] (lines 55–57): "**Combine cross-check at Phase 4a
  alongside the primary pyhf result** (B1; pass criteria: σ(ZH)/ZH
  agreement < 1% relative; top-3 NP impact rankings agree)."
- STRATEGY §11.2 [D8] (lines 1138–1149) repeats the same wording.
- STRATEGY §12 still says the cross-check runs "If Phase 4a finds
  anomalies … or unconditionally at Phase 5". This is a **minor
  internal inconsistency** between [D8] (binding Phase 4a) and §12
  (conditional + Phase 5). The binding [D8] takes precedence per the
  COMMITMENTS lockstep rule (Arb-3, §11 line 1068), so Phase 4a is the
  active commitment. Cat C, not B — see C-new-1 below.

**Status: ADDRESSED at the binding-commitment level.**

### B2 (m_μμ shape exploitation noted) — **ADDRESSED**

- §6.3.1 "Optional 2D fit (m_recoil × m_μμ) — Phase 4 stretch goal"
  (lines 487–500) is a new subsection. It commits to "Phase 4a will
  additionally explore a 2D fit … Pass criterion: σ(ZH)/ZH improves
  by ≥ 5% relative … AND the bias-test pass criterion (§9) is preserved.
  If both hold, the 2D fit becomes the primary."
- It also commits Phase 2/3 to producing m_μμ histograms at ~100 MeV
  binning inside the Z peak.

The framing — "stretch goal, not a process requirement" — is honest.

**Status: ADDRESSED.**

### B5 (Toy count: 1000 nominal) — **ADDRESSED**

- New decision **[D10]** in STRATEGY §11.2 (lines 1153–1160) and
  COMMITMENTS [D10] (lines 61–64): "1000 Poisson toys nominal at full
  luminosity (above the methodology ≥500 floor); extend to 5000 toys
  if Phase 4b reveals pull-width tension".
- The MC-error reasoning (2.2% at 1000 vs 3.2% at 500) is included
  verbatim, citing the iter-1 finding.

**Status: ADDRESSED.**

### Iter-1 panel-wide Cat B items (sampled)

| Iter-1 # | Finding | Status in v2 |
|----------|---------|--------------|
| Crit-A.1 / Constr-A1 (chain mismatch) | See A1 above | RESOLVED (Cat A) |
| Crit-A.3 / Constr-A2 (per-process bkg) | See A2 above | RESOLVED (Cat A) |
| Crit-A.4 (10⁻⁵ vs 10⁻⁶ on muon scale) | §8.4 (lines 716–783) carries the verbatim FCC-report §6.4 quote pp. 53–54 and binding {10⁻⁶, 10⁻⁵, 10⁻⁴} sensitivity scan. | RESOLVED |
| Crit-A.6 (bin width unsourced) | §7.1 (lines 561–575) "bin-width audit" + Phase 3 scan {0.25, 0.5, 1.0 GeV}; [D8] flagged "provisional". | RESOLVED |
| Crit-A.7 (luminosity 10⁻³ misuse) | §8.2 luminosity row (line 674): "Neither [Li2025] §5.2 nor [FCCReport2025] §5.2 quotes a number" with negligibility-statement clarification + conventions-envelope justification. | RESOLVED |
| Crit-A.8 (BES "1%" prior uncited) | §3.3 (line 250) carries verbatim FCC-report §6.1 p. 49 quote; §8.2 BES row references the §3.3 quote and commits to a §6.4 single-source-domination audit at Phase 4a. | RESOLVED |
| Crit-A.9 ("may" → "must" on bias-test trigger) | §13 item 4 (lines 1221–1228): "the orchestrator MUST be informed and a regression to Phase 1 **MUST** be triggered". v2 explicitly notes "The 'may' framing in the v1 strategy was a process-protocol weakening that has been corrected." | RESOLVED |
| Phys-F1 (0.0948% vs paper "negligible") | §3.2 (lines 197–215): 0.0948% explicitly demoted from "binding sanity target" (v1) to "pre-fit benchmark" (v2). Paper §6 verbatim quote on negligibility appears at line 200–203. | RESOLVED |
| Phys-F4 / Crit-B.5 (round-number ISR/FSR/μ-res) | §8.5 (lines 785–832): each magnitude tied to a publication or design number; "round-number inflations" forbidden language explicitly cited. | ADDRESSED |
| Crit-B.9 / Constr-C3 (parity table line numbers) | §5 (lines 357–375): re-scoped as paper-text + prompt-snippet parity, with binding Phase 3 commitment to fill in jeyserma file:line citations row-by-row. | ADDRESSED |
| Constr-B3 / Crit-B.6 (BDT op-point stability) | §7.3 (lines 611–619): binding scan at thresholds {0.5, 0.66, 0.83, 0.95} with chi²/ndf and Cat-A pass criterion. | ADDRESSED |
| Constr-B4 / Crit-B.7 (independent closure) | New §7.4 (lines 621–640): split CLD signal MC 50/50 with fixed seed; pull < 2σ pass criterion; Cat-A on failure. | ADDRESSED |
| Constr-B6 (per-mode efficiency pass criterion) | §6.5 (lines 535–542): "spread of the selection efficiency across the 11 H decay modes < 0.68% absolute, matching [Li2025] §7 p. 17". | ADDRESSED |
| Phys-F5 / Arb's B12 (μμ-only vs μμ+ee fit) | §3.2 (lines 195–197) and [L1] (lines 1166–1174): "≲5% relative degradation given the 1% Gaussian priors" — quantitative caveat now attached to the binding target. | ADDRESSED |
| Arb-1 (conventions row-by-row mirror) | §8.2 re-formatted to mirror `conventions/fcc_ee.md` row-by-row (lines 663–676). | ADDRESSED |
| Arb-2 (FCC-report page numbers) | Page numbers added throughout: §6.1 p. 49, §6.3 p. 53, §6.4 pp. 53–54, Table 11 p. 44, Fig 42 p. 51, Table 2 p. 11, Table 8 p. 36, Table 9 p. 37, Table 10 p. 44, Table 3 p. 19. | ADDRESSED |
| Arb-3 (COMMITMENTS lockstep) | §11 (lines 1068–1074): explicit lockstep commitment. | ADDRESSED |

All sampled iter-1 Cat B items are addressed. The Cat-C items are
applied throughout the document (e.g., the C1 reference-table column
"Expected pull of this analysis vs each reference" at lines 165–183;
the C5 detector-envelope row in §3.3 at lines 243–247; the C7 draft
captions at §10 lines 1004–1047).

---

## 3. Honest framing audit (the iter-1 strong-suit)

The iter-1 review's mandate was specifically to call out "framing
that obscures a problem". The fixer added 563 lines; honest framing
must be re-checked across them.

### 3.1 Are any new claims dressed up favorably?

- **§1.1 Chain-mismatch caveat** is *over-honest*: the new section
  not only acknowledges the Delphes-only paper but warns that
  "disagreement at the 5–10% level is not, by itself, a process failure"
  (line 51). This is the right framing.
- **§3.2 0.0948% demotion** is honest and explicit: "demoted from
  'binding sanity target' (as it appeared in v1) to **pre-fit
  benchmark**" (line 213).
- **§5 parity table re-scoping** (lines 357–365) is over-honest:
  "**Scope … is paper-text + prompt-quoted-snippet parity, NOT a full
  row-by-row diff against the jeyserma code**." The strategy now
  *names* the limitation it had silently violated in v1.
- **§6.3 BDT threshold gate** (lines 478–484): "if they differ by
  Δthreshold > 0.05 in BDT score, the cause … will be investigated
  before Phase 4 starts." This is a falsifiable gate, not a "we will
  investigate if needed" hedge.
- **§7.1 bin-width audit** (lines 561–575): "the 50 × 1 GeV value is
  therefore **unsourced from publication**" (line 564) and a binding
  Phase 3 scan commitment.
- **§8.3.1 over-coverage acknowledgement** (Z/γ\* row, line 709):
  "**Over-covered** — anchor is ≲0.1%; 1% is conservative inheritance
  from the reference". The strategy *names* its own conservative
  over-coverage. This is unusually honest framing for an LLM-authored
  document.
- **§8.4 muon-scale 10⁻⁵ vs 10⁻⁶** (lines 749–767): the chain is
  explicit; the strategy "adds margin for *systematic* effects (in
  particular B-field stability, which the FCC report flags as not yet
  demonstrated at the 10⁻⁶ level)".
- **§8.5 ISR/FSR/μ-resolution MEDIUM-confidence** (lines 824–832):
  retains the v1 honest flag and adds explicit publication anchors.

### 3.2 Are there new "Phase 4a will…" deferrals that should be confronted now?

The strategy commits to a number of Phase 4a/3 activities. The right
question is: are any of these *load-bearing* and should be confronted
at Phase 1 instead? My audit:

- §7.1 bin-width scan {0.25, 0.5, 1.0 GeV} — **defer is fine** (Phase
  3 needs CLD MC; not blocking strategy completeness).
- §7.3 BDT-threshold stability scan — **defer is fine** (requires
  trained BDT).
- §7.4 Independent closure test — **defer is fine** (requires Phase 3
  templates).
- §8.3.1 Per-process bkg sensitivity scan — **defer is fine** (requires
  the fit machinery from Phase 4a).
- §8.4 Muon-scale {10⁻⁶, 10⁻⁵, 10⁻⁴} scan — **defer is fine** (single-
  source-domination audit per §6.4 belongs at Phase 4a by methodology).
- §8.5 ISR/FSR/μ-resolution magnitudes — **the magnitudes themselves
  are anchored at Phase 1** (§8.5 cites publications); only the per-bin
  envelope generation is deferred.
- §8.6 R = σ_CLD/σ_Delphes — **defer is fine** (requires Phase 3
  CLD signal MC).

No load-bearing item is hidden behind a Phase 4a deferral. The deferrals
are all process-appropriate.

### 3.3 Is the precision-target chain-mismatch caveat plainly stated?

YES — three times (§1.1, §3.2, §3 preamble at line 144). The caveat is
attached to the binding target itself, not buried in a footnote.

### 3.4 Is any uncited number in the new sections?

I scanned the +563 added lines for numeric constants. All are cited:
- 222 MeV BES → [FCCReport2025] §6.1 p. 49 (verbatim)
- 2 MeV √s → [FCCReport2025] §6.3 p. 53 (verbatim)
- 0.15% σ(p)/p at 50 GeV → [Li2025] §3.2 p. 5
- 10⁻⁵ muon scale → [FCCReport2025] §6.4 pp. 53–54 (verbatim §8.4)
- 0.094778% / 0.001332% / 0.000068% / 0.000095% in §3.3 → from
  [FCCReport2025] Fig 42 p. 51 (per row)
- 0.005% Z-pole calibration statistical → [FCCReport2025] §6.4 p. 53
- 0.01–0.05% FSR → cited as "consistent with QED FSR contributions to
  dilepton spectra at LEP/SLD" (§8.5; this is **the only number whose
  citation is descriptive rather than a bare cite-key**, but the
  description of "LEP Electroweak Working Group's recoil-class
  systematics" is sufficient at Phase 1 — Phase 4a will need a
  specific cite-key when the BibTeX is built; see C-new-3 below).
- 0.68% target → [Li2025] Table 1 p. 16 (verbatim quote in §3.2).
- 5% bias-test → [Li2025] §7 p. 17 (verbatim).
- 1000 toys → reasoned from MC-error of pull-distribution width.

Every number is traceable. No uncited constants.

---

## 4. New constructive findings

### Finding C-new-1 (Cat C) — §12 vs [D8] internal consistency on Combine cross-check

**Evidence:**
- COMMITMENTS [D8] (line 55) and STRATEGY §11.2 [D8] (lines 1144–1149)
  commit the Combine cross-check at **Phase 4a, alongside the primary
  pyhf result, unconditionally**.
- STRATEGY §12 (lines 1196–1203) says the cross-check runs "If Phase 4a
  finds anomalies … or unconditionally at Phase 5".

The §12 wording is a partial leftover of v1's Phase-5/conditional
framing. The binding commitment is in [D8], so Phase 4a is the operative
date — but a Phase 3/4 reviewer reading §12 first might come away with
the wrong impression.

**Recommendation (Cat C):** Update §12 to align with [D8]: "Cross-check
commitment: a Combine-equivalent fit is run at Phase 4a alongside the
primary pyhf result (binding, [D8]); pass criteria are σ(ZH)/ZH agreement
< 1% relative and top-3 NP impact rankings agree. A Phase 5 re-run is
performed if Phase 4a finds anomalies." Apply at the next edit; no
re-review needed.

### Finding C-new-2 (Cat C) — §10 F8 should appear in COMMITMENTS flagship list

**Evidence:**
- STRATEGY §10 lists F1–F7 as flagship and F8 (Bias test result) as
  "Auxiliary figure (also in the AN, not flagship)" (line 996).
- COMMITMENTS "Flagship figures (binding for Phase 5)" (lines 97–106)
  lists "(F8 Bias test result table — auxiliary)".

The COMMITMENTS file's parenthetical correctly notes F8 is auxiliary,
but a reviewer scanning only COMMITMENTS will see F8 in the same list
as F1–F7. The list-vs-paragraph framing is a minor mismatch.

**Recommendation (Cat C):** Either remove F8 from the COMMITMENTS list
(since it's auxiliary), or re-format with a separator/header. Apply at
the next edit; no re-review.

### Finding C-new-3 (Cat C) — §8.5 FSR cite is descriptive; needs a key at Phase 4a

**Evidence:** §8.5 line 808–812 cites FSR systematics as "consistent
with QED FSR contributions to dilepton spectra at LEP/SLD; e.g., the
LEP Electroweak Working Group's recoil-class systematics indicate
per-event FSR uncertainties at the 0.01–0.05% level on lepton energies."

This is descriptive — there is no cite-key (e.g.,
`@LEPEWWG2006_finalsig`). At Phase 1 review the descriptive form is
acceptable; the BibTeX file is built at Phase 4a.

**Recommendation (Cat C, carry-over for Phase 4a):** when building the
BibTeX at Phase 4a, attach a specific reference (e.g., the LEP
Electroweak Working Group's "Precision electroweak measurements on the
Z resonance" 2006, or a more recent SLD recoil paper). This is already
covered by §8.3.1's "Specific references will be added at Phase 4a when
the BibTeX file is built" (line 712). Listed here for traceability.

### Finding C-new-4 (Cat C) — §3.1 Refs 3/4 (Yan, An) "methodology-only" framing is honest but the table column "Expected pull" reads as ratio analysis

**Evidence:** §3.1 (lines 162–163) explicitly notes Yan and An do not
report a μμ-only number, with the honest "→ **methodology-only
reference**" framing. The "Expected pull of this analysis vs each
reference" expansion (lines 165–183) correctly says "Methodology-only;
no μμ-only number separately tabulated, so no quantitative pull is
computed" for Refs 3/4. The framing is honest.

**Constructive opportunity (Cat C):** at Phase 4 / Phase 5 the
methodology-only references could be operationalised by computing a
*qualitative* methodology-parity check — e.g., "Yan's binned-likelihood
fit on (m_recoil, m_ℓℓ) at L = 250 fb⁻¹ converges to comparable
relative precision when rescaled by L^(-1/2); our analysis at 10.8 ab⁻¹
should therefore reach 0.42% × √(250/10800) × √(2) ≈ 0.6% (μμ-only
estimate from Yan's combined leptonic), consistent with our 0.68%
target within ~10%". This is a stretch, not a process requirement.
Apply at Phase 5 if the AN narrative benefits.

---

## 5. Cat-A escalation gate (mandatory check)

The agent definition requires me to escalate to Cat A if I find:
- Genuine physics errors → **none found**.
- Missing required validation → **none missing**: independent closure
  (§7.4), op-point stability (§7.3), per-mode efficiency spread (§6.5),
  per-process bkg sensitivity scan (§8.3.1), single-source-domination
  audit on muon scale (§8.4) and BES (§8.2 row) are all committed.
- Tautological comparison presented as evidence → **none**: the bias
  test perturbs B(H→X) and refits with SM templates, which is genuinely
  independent (per the iter-1 arbiter's own §4 regression checklist).
- Method failures accepted without remediation → **none**.
- Circular calibration presented as a measurement → **none**: σ_ZH does
  not depend on m_Z (m_Z appears only in the χ² selection, §2.3 line
  131 footnote); luminosity is a design input not back-calculated; the
  procDict cross sections drive event yields.

**No Cat-A escalation.**

---

## 6. Regression checklist (orchestrator-owned, but flagged here)

Per project CLAUDE.md regression checklist:

- [ ] Validation test failures without 3 documented remediation
      attempts? → N/A at Phase 1.
- [ ] Single systematic > 80% of total? → BES at ~100% pre-fit per
      §3.3, BUT this is a *plan* + audit committed at §8.2 + §8.4. No
      regression trigger fires.
- [ ] GoF toy distribution inconsistent? → N/A.
- [ ] Flat-prior gate excluding > 50% of bins? → N/A.
- [ ] Tautological comparison? → No (bias test is independent).
- [ ] Visually identical distributions that should be independent? →
      N/A (no figures at Phase 1).
- [ ] Result > 30% deviation from a well-measured reference? → N/A.
- [ ] All [D] commitments fulfilled? → N/A at Phase 1 (these are the
      plan).
- [ ] chi² identically zero? → N/A.
- [ ] Algebraically circular methodology? → No.

**No regression trigger.**

---

## 7. Verdict

**APPROVE w/ comments.** 

- Both iter-1 Cat A items (A1, A2) are **RESOLVED** with substantive,
  honest, citable framing.
- All sampled iter-1 Cat B items are **ADDRESSED**.
- The 563-line addition does not introduce new dressed-up framing,
  uncited numbers, or load-bearing deferrals.
- Three new Cat C suggestions (§12-vs-[D8] alignment; F8 in flagship
  list; FSR cite-key at Phase 4a; Refs 3/4 methodology-only operational
  parity) are non-blocking; the fixer can apply them inline without
  re-review.

The arbiter may issue PASS at iteration 2.

**Comments to forward to the arbiter:**

1. The honest-framing audit (§3 above) is the strong evidence for
   APPROVE. The strategy at v2 is *more* honest than the reference
   paper itself in some places (e.g., §8.3.1 over-coverage
   acknowledgement on Z/γ\*; §1.1 chain-mismatch caveat; §5 parity-table
   re-scoping).
2. The three new Cat C items are minor and applied-before-commit.
3. The orchestrator should verify at Phase 2 entry that the COMMITMENTS
   lockstep (Arb-3, §11 line 1068) is being honored — the v2 fixer set
   the precedent; the Phase 2 executor inherits the burden.
4. The fixer's response to Phys-F5 (μμ-only vs μμ+ee fit ≲5% degradation)
   is recorded in [L1]; this is a genuinely useful addition that the
   v1 strategy missed.

---

## 8. Iteration count tracking

This is iteration 2 of (warn at 3, hard cap at 10). With APPROVE,
escalation does not fire.

---

## End of re-review
