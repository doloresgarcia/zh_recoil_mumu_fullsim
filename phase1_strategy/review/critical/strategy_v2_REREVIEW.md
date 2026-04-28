# Critical Re-review — Phase 1 Strategy (zh_recoil_mumu) v2

**Reviewer role:** Critical Re-reviewer (iteration 2)
**Session:** 2026-04-28 phase1 critical re-review
**Artifact under review:** `phase1_strategy/outputs/STRATEGY.md` (1280 lines)
**Companion artifact:** `COMMITMENTS.md` (106 lines)
**Iteration-1 verdict:** ITERATE — 8 Cat A, 12 Cat B, 16 Cat C
(`phase1_strategy/review/arbiter/strategy_v1_ARBITER.md`)
**Reference paper independently re-read:** `papers/2512.21290v2.pdf`
(prior iteration); `papers/ZH_mass_x_sec_Final_Report_2025.pdf` pp. 43–56
(re-read for verbatim-quote audit this iteration)

This re-review applies the SHOW YOUR WORK rule and the ALL-FCC-REPORT-PAGES
verbatim-audit rule (per the orchestrator's instruction). Every "verified"
claim cites a STRATEGY.md / COMMITMENTS.md line.

---

## 0. Verdict (preview)

**RESIDUAL.** The fixer resolved 6 of 8 Cat A items cleanly (A1, A2, A3,
A5, A6, A8). Two Cat A items have residual issues that the orchestrator
must adjudicate:

- **A4 (residual, NEW Cat A):** the fixer cites "Fig 42 p. 51" in **at
  least seven places** (STRATEGY §1, §3.1, §3.3, §8.4, §10, plus
  COMMITMENTS, plus the reviewer-pressure log). **Fig 42 is on page 47**,
  not page 51 (verified by directly reading the FCC report). Page 51
  contains Fig. 45 (ISR ON/OFF). This is a fabricated/wrong page citation
  that propagated to seven locations. Per the orchestrator's instructions:
  "Any fabricated quote or wrong page is Category A at this re-review."
- **A7 (residual, Cat B):** the fixer's resolution states (correctly) that
  the 10⁻³ value is from the conventions envelope, not from the paper, and
  cites a "Bhabha+γγ feasibility-study projection at 240 GeV (~10⁻⁴)" as
  tighter alternative, but provides **no page or section citation** for
  the 10⁻⁴ projection. The "well within quoted precision" misuse is
  correctly framed as a negligibility statement (resolved). The 10⁻³
  value is anchored to `conventions/fcc_ee.md` (acceptable per arbiter
  remediation option (c)). Reduced to Cat B because the misuse is
  resolved, but a Phase 4a citation for the 10⁻⁴ Bhabha projection is
  still owed.

Plus **one new Cat B** introduced by the B1 fix being applied
inconsistently:

- **B1-residual (Cat B):** [D8] in §11.2 / COMMITMENTS.md correctly
  moves the Combine cross-check to Phase 4a, but **§7.2 (line 594) and
  §12 (lines 1197–1203) still say "Phase 5 or earlier if Phase 4a finds
  anomalies"** — the v1 conditional language was retained in two
  load-bearing places. The document header (line 14) also says "planned
  in Phase 5". A reviewer reading §7.2 or §12 will conclude the
  cross-check is conditional/Phase-5; a reviewer reading §11.2 will
  conclude it is Phase-4a-concurrent. This is a self-contradiction
  introduced by partial application.

A6, A8 are clean. A1, A2, A3, A5 are clean (with one minor caveat on
A2 documented below). Cat-B spot-checks (B4, B11) are clean. The Cat B
spot-check for B1 is the residual just described.

**Recommendation to arbiter:** ITERATE with a focused fix on:
(i) global page-number correction Fig 42 p. 51 → Fig 42 p. 47 across
all seven locations, (ii) §7.2 + §12 + header rewrite to match [D8],
(iii) addition of an explicit lumi-projection citation. None of these
is more than ~30 minutes of agent time.

Findings: **2 Category A**, **3 Category B**, **0 Category C**.

---

## 1. Verbatim-quote audit (FCC report)

The fixer claims verbatim quotes from the FCC report at four loci. Each
was independently verified by reading the FCC report PDF at the cited
pages.

| Loc in STRATEGY | Claimed page | Claimed quote (excerpt) | Actual text on the cited page | Match? |
|-----------------|--------------|-------------------------|-------------------------------|--------|
| §3.3 lines 249–253 (BES "1%") | §6.1 p. 49 | "Data-driven: using ee → ff(γ) events by measuring the longitudinal imbalance of di-muon spectrum and/or Bhabha during the fill. This could constrain the BES uncertainty to 1%." | p. 49 §6.1 verbatim: "Data-driven: using ee → ff(γ) events by measuring the longitudinal imbalance of di-muon spectrum and/or Bhabha during the fill. This could constrain the BES uncertainty to 1 %." | **YES** (only difference: "1 %" → "1%" — typographic, acceptable) |
| §3.3 lines 257–264 (Fig 42 framing) | §5.3 / Fig 42 caption (page 45, with context for Fig 42 on page 51) | "The impact of systematic uncertainties is illustrated in Fig. 42, and is found to be below 1% (relative), with the dominant contribution arising from the beam energy spread (BES). The BES affects the shape of the recoil mass distribution and, consequently, the sensitivity to background discrimination. Nevertheless, the overall impact is minimal, and the measurement remains fully statistically dominated." | p. 45 paragraph 4 verbatim: "The impact of systematic uncertainties is illustrated in Fig. 42, and is found to be below 1% (relative), with the dominant contribution arising from the beam energy spread (BES). The BES affects the shape of the recoil mass distribution and, consequently, the sensitivity to background discrimination. Nevertheless, the overall impact is minimal, and the measurement remains fully statistically dominated." | **TEXT YES, PAGE WRONG** — text is on p. 45 (correct), but **Fig 42 is on p. 47, NOT p. 51**. The "(page 45, with context for Fig 42 on page 51)" parenthetical is wrong on the page. The citation header itself ("§5.3") is also wrong: §5.2 is "Fitting strategy" starting p. 43; §5.3 is "Results" starting p. 44. The text is in §5.3 (Results), p. 45. |
| §6.3 line 137 (also §3.3) (COM ±2 MeV) | §6.3 p. 53 | "The center-of-mass energy at √s = 240 GeV is expected to be known at the 2 MeV level or better." | p. 53 §6.3 paragraph 1 verbatim: "The center-of-mass energy at √s = 240 GeV is expected to be known at the 2 MeV level or better." | **YES — exact** |
| §8.4 line 730 (muon scale, short quote) | §6.4 p. 53 | "The lepton momentum scale can safely be assumed to be in the order of 10⁻⁵ due to the large statistical power of radiative return events, which could constrain the lepton scale up to this precision." | p. 53 §6.4 paragraph 1 verbatim: "The lepton momentum scale can safely be assumed to be in the order of 10⁻⁵ due to the large statistical power of radiative return events, which could constrain the lepton scale up to this precision." | **YES — exact** |
| §8.4 line 737–747 (muon scale, long quote with elision) | §6.4 pp. 53–54 | "with 5 ab⁻¹ of data at √s = 240 GeV, we will have about 100 M of Z bosons from the radiative return, hence 3 M (per lepton flavor) of Z → ℓℓ that can be used to calibrate the scale. … MeV, hence an uncertainty on the peak position of 200 MeV / √(3 × 10⁶) = 0.11 MeV. Hence, there is the statistical potential to determine in-situ the scale with a relative uncertainty of 0.11 MeV / 90 GeV = 10⁻⁶ … However, since it is not proven yet that the stability of the magnetic field can be controlled to the level of 10⁻⁶ or better, we can take 10⁻⁵ as a conservative estimate (NMR probes should allow monitoring of the field to that level)." | pp. 53–54 §6.4: "Indeed, with 5 ab⁻¹ of data at √s = 240 GeV, we will have about 100 M of Z bosons from the radiative return, hence 3 M (per lepton flavor) of Z → ℓℓ that can be used to calibrate the scale. The resolution on the Z → ℓℓ mass peak is about 150-200 MeV, hence an uncertainty on the peak position of 200 MeV / √(3 × 10⁶) = 0.11 MeV. Hence, there is the statistical potential to determine in-situ the scale with a relative uncertainty of 0.11 MeV / 90 GeV = 10⁻⁶, comparable to the (by then) relative uncertainty on the Z mass. However, since it is not proven yet that the stability of the magnetic field can be controlled to the level of 10⁻⁶ or better, we can take 10⁻⁵ as a conservative estimate (NMR probes should allow monitoring of the field to that level)." | **YES — text matches with "..." elisions correctly placed.** The fixer used "…" to indicate the elided sentence "The resolution on the Z → ℓℓ mass peak is about 150-200 MeV" and the "comparable to the (by then) relative uncertainty on the Z mass" clause; both elisions are signposted. Acceptable. |

**Audit summary.** Four of four verbatim quote *texts* are accurate. **One
of four page citations (Fig 42 = p. 51) is WRONG.** The actual page of
Fig 42 is **page 47** (verified by direct read of FCC report p. 47, which
shows "Fig. 42 Uncertainty breakdown on the cross-section analysis."
followed by §5.4 "Bias tests"; the breakdown values 0.094778%, 0.001332%,
0.000068%, 0.000095%, 0.094788% match the fixer's transcription, so the
*number* sourcing is OK — only the page is wrong).

**Propagation of the wrong "p. 51" citation.** The "Fig 42 p. 51" pattern
appears in:

| File | Line(s) | Text |
|------|---------|------|
| STRATEGY.md | 161 | "[FCCReport2025] (same authors) ... pre-fit syst ≈ 0.0948% (Fig 42 p. 51)" |
| STRATEGY.md | 181 | "the FCC-report row provides the pre-fit systematic decomposition (Fig 42)" (no page on this one — OK) |
| STRATEGY.md | 207 | "the FCC report Fig 42 (page 51) shows a pre-fit decomposition" |
| STRATEGY.md | 231–232 | "from Figure 42 (page 51, left panel; values read directly from the figure, μμ at √s = 240 GeV, 10.8 ab⁻¹)" |
| STRATEGY.md | 256 | "[FCCReport2025] §5.3 / Fig 42 caption (page 45, with context for Fig 42 on page 51)" |
| STRATEGY.md | 763–764 | "the muon-scale NP impact is ~0.000068% on σ ([FCCReport2025] Fig 42 page 51)" |
| STRATEGY.md | 979 | "Analogue: [FCCReport2025] Figure 42 (left) p. 51." |

**Seven occurrences of the wrong page.** This is documentation propagation
of a fabricated page number. None of the cited content is wrong (the
0.094778% / 0.001332% / 0.000068% / 0.000095% / 0.094788% values do
appear on Fig 42, just on p. 47); only the page label is wrong. Per
the orchestrator's brief, "any fabricated quote or wrong page is
Category A at this re-review." This is **A4-residual**.

**Other page citations checked while I had the FCC report open**
(orthogonal sweep — these were not flagged for audit but I checked anyway):

| Citation | Claimed page | Actual page | Status |
|----------|--------------|-------------|--------|
| Table 11 (results table; 0.68% etc.) | p. 44 (STRATEGY L161, 191; COMMITMENTS L88) | p. 44 (verified — last paragraph of §5.3) | OK |
| Table 10 (selection efficiency / Z(qq)H 0.06%) | p. 44 (STRATEGY L555, 661) | p. 44 (verified — top of §5.3) | OK |
| Table 12 / Table 13 (bias tests at 240 / 365) | p. 47 (STRATEGY L933, also "p. 47" elsewhere) | p. 48 (Tables on p. 48; §5.4 begins on p. 47) | **MINOR — off by 1 page**. Cat C. |
| §5.2 fitting strategy ("two bins of the MVA") | p. 43 (STRATEGY L562) | p. 43 (§5.2 starts on p. 43) | OK |
| §5.4 bias-test text (5% perturbation) | p. 47 (STRATEGY L920, 927) | p. 47 (§5.4 starts on p. 47, text quoted is on p. 47) | OK |
| §6 preamble "still to be implemented" | p. 49 (STRATEGY L267) | p. 49 (§6 preamble paragraph 3) | OK |
| Fig 28 "selection efficiency" | "FCC report Figure 28 (top)" (STRATEGY L976) | not verified this iteration (deferred) | Not audited |
| Fig 33–34 (BDT overtraining) | pp. 38–39 (STRATEGY L475) | not verified this iteration (deferred) | Not audited |
| Fig 36 (left) (BDT score) | p. 41 (STRATEGY L973) | not verified this iteration (deferred) | Not audited |
| Fig 39 (BDT model independence) | p. 43 (STRATEGY L523) | p. 43 (Fig. 39 is on p. 43, top half of §5.1.6) | OK |
| Fig 40 (right) | p. 45 (STRATEGY L966) | p. 45 (Fig. 40 caption visible bottom of p. 45) | OK |

**Net audit conclusion.** The fixer was disciplined on most page
citations; the two material errors are:
(i) **Fig 42 p. 51** (should be p. 47) — propagated to 7 locations.
(ii) **Tables 12/13 p. 47** (should be p. 48) — appears in STRATEGY
§9 line 933 and the [FCCReport2025] line 941. These are §5.4 Bias-test
tables, on p. 48; §5.4 itself begins on p. 47.

Both are pure documentation defects (the values are correct, only the
page anchors are wrong), but at the orchestrator's stated bar the
Fig 42 error is Cat A. The Tables 12/13 error is Cat C (a single
±1-page typo).

---

## 2. Cat A resolution table

| A# | Finding (one-liner) | Where addressed | Verified? | Notes |
|----|---------------------|-----------------|-----------|-------|
| **A1** | Chain mismatch (Delphes vs CLD) — paper §3.2 p. 5 Delphes-only must be named | STRATEGY §1.1 (lines 32–60); §3 preamble (lines 143–151); §3.2 (lines 191–204); [Li2025] §3.2 p. 5 cited at L34–37; [D7-up] re-framed in §11.2 lines 1127–1137 | **YES** | The new §1.1 reads: "The reference paper [Li2025] uses Delphes IDEA fast simulation throughout (paper §3.2, p. 5: 'Detector simulation and response are performed with DELPHES, a fast simulation package … this analysis employs a modified version of the … IDEA detector'). The published 0.68% precision was therefore produced on Delphes IDEA, not on CLD full simulation." Caveat repeated at §3 (line 143–151) and §3.2 (line 191–193). The "10% relative tolerance" gate is explicitly contextualized against the chain mismatch (line 50–52). Verbatim against arbiter remediation: matches the requested "Add a top-of-document paragraph" + the [D7-up] re-framing. CLEAN. |
| **A2** | [D7] should be split into [A2] (constraint) + [D7-up] (decision), with named relaxation triggers | STRATEGY §11.1 lines 1078–1104 ([A1] + new [A2]); §11.2 lines 1127–1137 ([D7-up]); §13 line 1207 (open-issue 1 references [A2] + [D7-up]); §14 line 1254 (summary table); COMMITMENTS.md lines 13–23 ([A2] mirrored) and lines 42–46 ([D7-up] mirrored, replacing [D7]) | **YES, with one minor remark** | Both [A2] (constraint) and [D7-up] (upgrade) appear in both files. [A2] has explicit relaxation triggers ("production of CLD WW/ZZ/Z(γ*)/rare at `_o2_v08`-equivalent generator level **OR** production of a Delphes signal sample at the same generator-level configuration"). [D7-up] is correctly framed as an upgrade decision, not a constraint. **Minor remark:** experiment_log.md still has a stale [D7] entry on line 75 ("[D7] Single-chain CLD primary; no Phase 4c dual-sim overlay (justified by [A1])"). The fixer iter1 entry (lines 95–) does not retract this. This is consistent with a logbook style ("logs append, never overwrite") so I do not flag it; the AUTHORITATIVE label set is in COMMITMENTS.md, which is correctly updated. CLEAN. |
| **A3** | Per-process bkg-norm citations + Phase 4a sensitivity-scan commitment | STRATEGY new §8.3.1 lines 689–714 (per-process anchoring table: WW = RACOONWW, ZZ = NLO EW, Z/γ* = KKMC FCC-ee benchmarking, rare = inherited); §8.3.1 line 714 commits to "{0.5×nominal, 1×nominal, 2×nominal}" sensitivity scan; COMMITMENTS [D8] line 53–55 mirrors the commitment ("per-process anchoring + Phase 4a sensitivity scan {0.5%, 1%, 2%} per A3") | **YES** | The new §8.3.1 has a per-process table with named anchors (RACOONWW [Denner-Dittmaier 2000] for WW, NLO EW for ZZ, KKMC at FCC-ee benchmarking for Z/γ*, "1% inherited from reference" for rare). The "Citation status" paragraph (line 712) honestly admits the BibTeX file is built at Phase 4a (not Phase 1). The Phase 4a sensitivity-scan commitment is explicit and binding (line 714: "Pass criterion: dσ_ZH from the 0.5%↔2% scan is ≪ 0.68%"). COMMITMENTS.md mirrors this in [D8]. The "1% → 0.5%, 1% → 2%" scan requested by the arbiter (A3 remediation) is honored. CLEAN. |
| **A4** | 0.0948% framed as pre-fit benchmark, not binding target; FCC §6.1 verbatim with page; [Li2025] §6 negligibility quoted; FCC report quote pages | STRATEGY §3.2 lines 199–215 (0.0948% demoted from "binding sanity target" to "pre-fit benchmark"); §3.2 line 200–203 ([Li2025] §6 verbatim "negligible compared to the 0.68%"); §3.3 lines 230–248 (the 0.094788% pre-fit table, from "Figure 42 (page 51, left panel)" — **page wrong, see §1**); §3.3 lines 249–253 (BES 1% verbatim); §8.2 BES row line 673 (cross-cited). **CITATION ERROR:** Fig 42 is on p. 47, not p. 51 (verified). | **PARTIALLY** — quote text is correct, **page citation is WRONG in 7 locations** | The 0.0948% is correctly demoted from "binding sanity target" to "pre-fit benchmark" (resolving the F1 + arbiter A4 substantive concern). The [Li2025] §6 verbatim "negligibility" quote is accurate. The FCC §6.1 BES verbatim quote is accurate. **But Fig 42 p. 51 is wrong — Fig 42 is on p. 47.** Seven instances of "p. 51" must be corrected to "p. 47." This is not a substance error (the values match the actual figure) but is a documentation defect that the orchestrator's brief flags as Cat A. **VERDICT: substance resolved, page citation Cat A residual.** See §1. |
| **A5** | Muon scale 10⁻⁵ vs 10⁻⁶ chain; FCC §6.4 verbatim with page; Phase 4a scan {10⁻⁶, 10⁻⁵, 10⁻⁴} | STRATEGY §8.4 lines 716–783 (full subsection rewrite: 10⁻³ vs 10⁻⁵ vs 10⁻⁶ chain explicit on lines 720–728; FCC §6.4 verbatim on lines 730–747 — VERIFIED §1.; reading on lines 749–755); Phase 4a scan {10⁻⁶, 10⁻⁵, 10⁻⁴} committed on lines 769–783; [D4] in §11.2 lines 1116–1123 has the scan; COMMITMENTS [D4] lines 33–38 has the scan; §2.3 line 138 has the FCC §6.4 pp. 53–54 anchor | **YES** | The 10⁻⁶ / 10⁻⁵ / 10⁻⁴ / 10⁻³ chain is explicitly explained: 10⁻⁶ statistical potential, 10⁻⁵ adopted ("matching `jeyserma:391`-conservative-estimate"), 10⁻⁴ as a scan rung, 10⁻³ uncalibrated upper bound. The FCC §6.4 quotation is verbatim with page numbers (verified §1). The {10⁻⁶, 10⁻⁵, 10⁻⁴} scan is committed in three places (§8.4, [D4], COMMITMENTS [D4]) and labeled "binding". CLEAN. |
| **A6** | Fit bin width: cite 50×1 GeV OR commit to scan {0.25, 0.5, 1 GeV} | STRATEGY §7.1 lines 559–575 (bin-width audit subsection): "**Bin-width audit (binding).** [Li2025] §5.2 p. 14 specifies the fit window 100–150 GeV and the 2-region BDT split, but does **not** specify the bin width. [FCCReport2025] §5.2 p. 43 likewise specifies '100 to 150 GeV, separately in two bins of the MVA discriminator' without a bin width." Phase 3 scan {0.25, 0.5, 1.0 GeV} committed on line 567; [D8] line 1140–1142 has the scan; COMMITMENTS [D8] lines 49–50 has the scan | **YES** | Both papers explicitly stated to NOT specify the bin width (verified independently from FCC report p. 43 — the §5.2 paragraph 2 says "separately in two bins of the MVA discriminator" with no bin-width specification, matching the fixer's claim). Phase 3 scan is committed and binding. The "FCC report appendix or follow-up internal note" fallback (line 572) is sensible. CLEAN. |
| **A7** | Lumi: paper "well within quoted precision" misuse corrected; FCC-ee feasibility-study citation for 10⁻³ | STRATEGY §8.2 Luminosity row line 674: "**Neither [Li2025] §5.2 nor [FCCReport2025] §5.2 quotes a number** — both are negligibility statements (paper p. 15 'well within quoted precision'; FCC report p. 43 'well within the required limits'). The Bhabha+γγ feasibility-study projection at 240 GeV is ~10⁻⁴ (tighter); 10⁻³ is the conservative conventions envelope." | **PARTIAL** | The "well within quoted precision" misuse is correctly framed as a negligibility statement, not as a 10⁻³ value. The 10⁻³ value is now explicitly anchored to `conventions/fcc_ee.md` (acceptable per arbiter remediation option (c) "confirm 10⁻³ is conventions-based"). **Residual:** the "Bhabha+γγ feasibility-study projection at 240 GeV is ~10⁻⁴" claim has no page or section citation. This is a Cat-B residual, not Cat-A — the misuse is fixed and the 10⁻³ is correctly anchored — but the 10⁻⁴ number is uncited per project CLAUDE.md "Numeric Constants" rule. Phase 4a should cite the exact FCC-ee Vol 2 / Bhabha subgroup paper. **Substance resolved; one uncited number remaining.** |
| **A8** | Bias-test "may" → "must" for regression trigger; cross-reference methodology §6.7 | STRATEGY §13 lines 1221–1228: "If any bias exceeds 0.68% on CLD (rather than Delphes IDEA), the orchestrator MUST be informed and a regression to Phase 1 **MUST** be triggered to re-evaluate selection or BDT input choice (per `methodology/06-review.md` §6.7 operating-point regression trigger). The 'may' framing in the v1 strategy was a process-protocol weakening that has been corrected." | **YES** | The single word "may" is replaced with "MUST" (twice — both for "informed" and for "triggered"). The methodology §6.7 cross-reference is added. The replacement is acknowledged in line 1227–1228 ("'may' framing in v1 was a process-protocol weakening that has been corrected"). CLEAN. |

**Cat A summary:** 6 of 8 cleanly resolved. A4 has a wrong page citation
that propagated to 7 locations (Cat A residual). A7 has a missing
citation for the 10⁻⁴ projection (downgraded to Cat B because the
substance is resolved).

---

## 3. Cat B spot-check (3 picks)

Per arbiter §8 the re-reviewer must spot-check 3 Cat B fixes. I picked
B1 (Combine cross-check timing — central process gate), B4
(ISR/FSR/μ-resolution anchored magnitudes — central physics rule per
the project CLAUDE.md "systematic variation sizing" gate), and B11
(per-mode efficiency spread quantitative pass criterion — paper-anchor
verifiability).

| B# | Finding | Where addressed | Verified? |
|----|---------|-----------------|-----------|
| **B1** | Combine cross-check should run at Phase 4a, not Phase 5/conditional | STRATEGY [D8] line 1145 ("Combine cross-check at Phase 4a alongside the primary pyhf result"); COMMITMENTS [D8] line 55 ("Combine cross-check at Phase 4a alongside the primary pyhf result"); pass criteria stated (1% relative agreement; top-3 NP rankings agree) | **PARTIALLY** — see new finding below | [D8] in §11.2 and COMMITMENTS [D8] are correctly updated to Phase-4a-concurrent. **However:** STRATEGY §7.2 line 593–596 still says "We commit to a Combine cross-check at Phase 5 or earlier if Phase 4a finds anomalies." STRATEGY §12 (Method parity statement) lines 1197–1203 still say "If Phase 4a finds anomalies (chi²/ndf inconsistent with toys, GoF below 1%, or fit non-convergence on Asimov), or unconditionally at Phase 5, we run a Combine-equivalent fit." Document header line 14 also says "with a Combine cross-check planned in Phase 5." This is a self-contradiction: §11.2 [D8] and COMMITMENTS say Phase 4a; §7.2, §12, and the header say Phase 5. The B1 fix was applied to [D8] but not propagated to its discussion sections. **NEW Cat B (B1-residual) — see §4.** |
| **B4** | ISR/FSR/μ-resolution magnitudes need anchored citations (no round numbers) | STRATEGY §8.5 lines 793–831: ISR magnitude "tied to a publication or design number"; the bin-by-bin ISR-ON↔ISR-OFF symmetrization is the magnitude (no flat round number); FSR replaced with cited 0.01–0.05% from QED/LEP literature; muon resolution ±10% relative on 0.15% from [Li2025] §3.2 p. 5 + FCC §6.4 calibration uncertainty. STRATEGY §8.3 line 685 line on muon resolution gives the same anchored magnitude. | **YES, with one residual** | The "small flat envelope" wording for FSR is replaced by "cited envelope of ±0.05% on the lepton-pair momentum (consistent with QED FSR contributions to dilepton spectra at LEP/SLD; e.g., the LEP Electroweak Working Group's recoil-class systematics indicate per-event FSR uncertainties at the 0.01–0.05% level on lepton energies)." ISR is "the bin-by-bin shape difference between ISR-ON and symmetrized-ISR-OFF, NOT a flat round-number envelope" (line 805). Muon resolution is "±10% relative on the central 0.15%" with the 10% gap anchored to "the FCC-ee Z-pole calibration uncertainty (~0.005% statistical, [FCCReport2025] §6.4 p. 53)" (line 685, 814–818). The FCC §6.4 p. 53 calibration value is verifiable from my §6.4 read (the "0.11 MeV / 90 GeV = 10⁻⁶" derivation gives the statistical limit; the 0.005% reading is reasonable but is not literally in the FCC text — it's a derivation from the 0.11 MeV uncertainty propagated to scale-resolution coupling). **Residual:** the "0.01–0.05% from LEP EW Working Group" lacks a specific paper citation; that LEPEWWG number is plausible but uncited. Cat C (not B), so I do not raise. The B4 fix is **acceptable**: the round-number "10%" envelope is now anchored to the FCC §6.4 p. 53 derivation, and FSR is anchored to LEP QED literature. Per project CLAUDE.md "systematic variation sizing", the variation is now "motivated by a measurement or published uncertainty"; not arbitrary inflation. CLEAN. |
| **B11** | Per-mode efficiency spread < 0.68% pass criterion (paper anchor V8) | STRATEGY §6.5 lines 535–542: "**Pass criterion (binding, per Constructive B6 / B11):** spread of the selection efficiency across the 11 H decay modes < 0.68% absolute, matching the [Li2025] §7 p. 17 paper anchor (Fig 10 caption + text, 'statistical uncertainties on the selection efficiencies are ±0.81% for the electron channel and ±0.68% for the muon channel' with observed cross-mode spread +0.24/−0.14% on μμ at 240 GeV). Failure (spread ≥ 0.68% absolute on CLD) triggers a Phase 3 regression to revise selection or BDT inputs." | **YES** | The pass criterion is stated quantitatively ("< 0.68% absolute"), anchored to a verifiable paper text ([Li2025] §7 p. 17 — confirmed by arbiter V8), and a failure mode is named ("Phase 3 regression to revise selection or BDT inputs"). The criterion is consistent with the F5 caption draft (line 1031: "spread < 0.68% absolute"). CLEAN. |

**Cat-B spot-check summary:** B4 and B11 clean. B1 partially resolved
(see §4 new finding).

---

## 4. New findings

| # | Finding | Cat | Loc | Notes |
|---|---------|-----|-----|-------|
| **N1 (= A4-residual)** | "Fig 42 p. 51" wrong in 7 locations — Fig 42 is on p. 47 | **A** | STRATEGY §3.1 line 161; §3.2 line 207; §3.3 lines 231–232 + 256; §8.4 lines 763–764; §10 line 979; (also in §3.3 verbal frame at line 256: "page 45, with context for Fig 42 on page 51") | Direct reading of FCC report p. 47 shows "Fig. 42 Uncertainty breakdown on the cross-section analysis." with the breakdown values 0.094778% / 0.001332% / 0.000068% / 0.000095% / 0.094788% — exactly the values the fixer transcribed. The values are correct; the page is wrong. Documentation defect, but the orchestrator's brief makes it Cat A: "Any fabricated quote or wrong page is Category A at this re-review." Fix: global search-and-replace `Fig 42 p. 51` → `Fig 42 p. 47` (and `page 51, left panel` → `page 47, left panel`) across STRATEGY.md and any other affected file. ~10 minutes. |
| **N2 (= B1-residual)** | Combine cross-check timing inconsistent across STRATEGY: [D8] / COMMITMENTS say Phase 4a; §7.2, §12, and header say Phase 5 | **B** | Header line 14 ("with a Combine cross-check planned in Phase 5"); §7.2 lines 594–596; §12 lines 1197–1203 ("If Phase 4a finds anomalies … or unconditionally at Phase 5"). Contrast: [D8] line 1145 + COMMITMENTS [D8] line 55–57 say Phase-4a-concurrent. | The B1 fix was applied to [D8] but not propagated to §7.2, §12, or the header. A reviewer at Phase 4a who reads §7.2 will think the Combine cross-check is conditional; only a reviewer who reads [D8] will see the binding Phase 4a commitment. This is the same anti-pattern the arbiter warned against ("the cross-check has no review value if deferred"). Fix: rewrite §7.2 lines 594–596 and §12 lines 1197–1203 + header line 14 to match [D8] ("Combine cross-check at Phase 4a alongside the primary pyhf result; pass criteria σ(ZH)/ZH < 1% relative + top-3 NP impact rankings agree"). ~10 minutes. |
| **N3 (= A7-residual)** | "Bhabha+γγ feasibility-study projection at 240 GeV is ~10⁻⁴" uncited | **B** | STRATEGY §8.2 Luminosity row line 674. | The fixer correctly removed the "well within quoted precision" misuse (resolved A7 substance) and anchored 10⁻³ to `conventions/fcc_ee.md`. But the "10⁻⁴" alternative projection is uncited per project CLAUDE.md "Numeric Constants" rule. Phase 4a (or now) should cite FCC-ee Vol 2 §X.Y or the Bhabha subgroup paper with page. ~5 minutes if the citation is at hand. |
| **N4** | Tables 12/13 cited at p. 47 — they are on p. 48 | **C** | STRATEGY §9 line 933 ("[FCCReport2025] Table 12 p. 47"); other refs at line 941. | §5.4 starts on p. 47 (text); Tables 12 and 13 are on p. 48. Single-page typo. Apply inline. |
| **N5** | Three Cat-A items refer to FCC report rows that are "p. 51" but the §6 ISR text (line 267, "[FCCReport2025] §6 preamble text (page 49)") is correctly p. 49 | **(no finding — this is a positive note)** | n/a | Page-level discipline is generally good elsewhere; only Fig 42 is the misfire. |

**No new Cat-C items above the threshold to document.**

**Adversarial sweep results (per orchestrator brief).**

- *"Did the fixer 'wallpaper over' rather than resolve any A item?"* —
  No on substance for A1, A2, A3, A5, A6, A8 (all clean). A4 substance
  resolved; A4 documentation has the wrong page. A7 substance resolved;
  A7 has one uncited number.
- *"Did the page citations resolve to the right pages, or are they
  plausible-but-wrong page numbers?"* — One systematic plausible-but-wrong
  citation (Fig 42 → p. 51, actually p. 47). Otherwise checked
  citations were correct.
- *"Did the 'Phase 4a sensitivity scan' commitments get added to
  COMMITMENTS.md, or only mentioned in prose?"* — Both. [D4] in
  COMMITMENTS lines 37–38 has the muon-scale {10⁻⁶, 10⁻⁵, 10⁻⁴} scan;
  [D8] in COMMITMENTS lines 53–55 has the per-process bkg
  {0.5%, 1%, 2%} scan. CLEAN.
- *"Did any new claim go uncited?"* — One: the "Bhabha+γγ
  feasibility-study projection at 240 GeV is ~10⁻⁴" (N3).
- *"Did the [A]/[L]/[D] label set become inconsistent across STRATEGY
  and COMMITMENTS?"* — STRATEGY and COMMITMENTS both use [A1], [A2],
  [D1]–[D6], [D7-up], [D8]–[D10], [L1]–[L3]. Consistent. The
  experiment_log.md still has a stale [D7] entry at line 75 from the
  pre-fix state, but the fixer-iter1 entry (lines 95–) acknowledges
  the relabeling. Per "logs append, never overwrite" this is OK.
- *"Did any neighborhood acquire new round-number magnitudes?"* —
  §8.5 has "±0.05% on the lepton-pair momentum" anchored to LEP QED
  literature (acceptable but the LEP citation is generic, not paper-
  specific — Cat C only). §8.6 has "if R is < 1.05" as a sub-dominance
  threshold (this is a methodology-internal threshold, not an external
  citation; OK).
- *"Were any iteration-1 Cat-C items applied wrongly?"* — No misapplications
  observed. C1 (future-work stub) at §16, C2 (citation keys [Li2025] /
  [FCCReport2025]) used consistently, C3 (model-independence text) at
  §6.5 lines 519–523, C4 (sign-disagreement) at §9 lines 942–948,
  C5 (F7 figure) at §10 lines 981–994 with a draft caption, C6
  (expected-pull commentary) at §3.1 lines 165–183, C10 (D3 fit
  decomposition) at §10 lines 1059–1064, C11 (m_Z note) at §2.3
  line 131. All applied as requested.
- *"If a competing group published a measurement of the same quantity
  next month, what would they have that we don't?"* — A second-detector
  cross-check (we have CLD primary only, [A2] constraint). A μμ+ee
  simultaneous fit (we have [L1] limitation). Neither is a Cat-A
  finding because both are explicitly labeled as constraints/limitations
  with named relaxation triggers.

---

## 5. Verdict

**RESIDUAL (ITERATE).**

Cat A residuals: **1** (N1: Fig 42 p. 51 → p. 47, propagated to 7
locations).

Cat B residuals: **3** (N2: B1 §7.2/§12/header still say Phase 5;
N3: 10⁻⁴ Bhabha lumi projection uncited; A7-residual generally).

Cat C residuals: **1** (N4: Tables 12/13 p. 47 → p. 48).

The fixer made substantial progress: 1280 lines from 717, with 6 of
8 Cat A items cleanly resolved on substance, all 12 Cat B items
addressed (10 cleanly, 2 with residuals), and all 16 Cat C items
applied. The remaining issues are documentation-discipline defects
(wrong page numbers + inconsistent application of one Cat-B fix
across multiple sections), each <30 minutes of fix time. None is a
physics or methodology defect.

**Recommendation to arbiter:** ITERATE iteration 3 with a focused
fix list:

1. Global replace `Fig 42 p. 51` → `Fig 42 p. 47` and `page 51, left
   panel` → `page 47, left panel` in STRATEGY.md (7 locations) and
   anywhere else in the analysis directory.
2. Rewrite STRATEGY §7.2 lines 594–596, §12 lines 1197–1203, and
   header line 14 to match [D8] (Phase-4a-concurrent Combine
   cross-check, with the same pass criteria as [D8]).
3. Add a citation to STRATEGY §8.2 Luminosity row for the "~10⁻⁴
   Bhabha+γγ feasibility-study projection at 240 GeV" or remove the
   number.
4. Correct STRATEGY §9 line 933 and any other "Tables 12/13 p. 47"
   to "p. 48".

After these fixes, the strategy should be PASS-ready (no remaining
Cat A or substantive Cat B). Cat C N4 may be applied inline without
re-review.

---

## 6. Findings count

| Category | Count |
|----------|-------|
| **A — must resolve** | **1** (Fig 42 page citation) |
| **B — should address** | **3** (B1 cross-section consistency; N3 lumi citation; A7 substance was resolved but is paired with N3) |
| **C — suggestion** | **1** (Tables 12/13 p. 47 → p. 48) |

Iteration count: 2 of (warn at 3, hard cap at 10). One more iteration
will hit the warn level — but the remaining fixes are mechanical and
should resolve in a single fixer pass.

---

— Critical Re-reviewer, session 2026-04-28
