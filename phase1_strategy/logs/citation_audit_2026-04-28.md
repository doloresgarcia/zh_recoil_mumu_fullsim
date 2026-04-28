# Citation Audit Log — 2026-04-28

**Reviewer role:** Citation Auditor (fresh reviewer, model: opus)
**Artifact:** `phase1_strategy/outputs/STRATEGY.md` (1280 lines, post fixer iter 1)
**Companion:** `COMMITMENTS.md`
**Cited papers verified:** `papers/2512.21290v2.pdf` ([Li2025], 19 pages),
`papers/ZH_mass_x_sec_Final_Report_2025.pdf` ([FCCReport2025], 73 pages).

## Procedure

1. Walked through STRATEGY.md sections 1–14 reading the file in 320-line
   chunks via the Read tool.
2. Built an inventory of 80 numbered citation rows (page citations and
   verbatim quotes).
3. Read [Li2025] in 10-page chunks (pp. 1-10 and 10-20) and verified every
   Li2025 citation against the actual page text.
4. Read [FCCReport2025] in chunks (pp. 1-3, 10-21, 33-48, 49-58) covering
   the TOC, Table 2, cutflow Tbl 3, BDT (§5.1), fitting (§5.2), bias tests
   (§5.4), all systematic sections (§6.1-6.4), and Appendix A.
5. Cross-checked [A]/[L]/[D] labels between STRATEGY.md and COMMITMENTS.md
   (both files read in full).
6. Categorized findings as Cat A/B/C and produced a written audit at
   `phase1_strategy/review/citation_audit/strategy_v2_CITATION_AUDIT.md`.

## Headline findings

- **Cat A.1:** `Fig 42 page 51` recurs 8+ times in STRATEGY.md but the
  actual location of Fig 42 in the FCC report is **page 47**. The numeric
  values (BES 0.094778%, etc.) are correctly transcribed; only the page
  pointer is wrong.
- **Cat A.2:** §4.3 cutflow paragraph swaps pre- and post-cosθ_miss Rare
  yields. Pre-cosθ_miss Rare = 1.43×10⁵, not 3.5×10³ (which is the
  post-cosθ_miss value). FCC report Tbl 3 p. 19 is the binding source.
- **Cat A.3:** §9 line 935 lists ss-bias = -0.01% with FCC report Tbl 12 p. 47
  cited; actual FCC report Tbl 12 p. 48 has +0.00. The -0.01 value matches
  Li2025 Tbl 2 p. 18 (a different source). Strategy mixed two reference
  papers' tables.
- **Cat A.4:** "FCC-ee Z-pole calibration uncertainty ~0.005% statistical"
  cited to [FCCReport2025] §6.4 p. 53 — but the page derives 10⁻⁶ = 0.0001%,
  not 0.005%. The 0.005% value is not on the cited page.
- **5 Cat B items** (off-by-one page pattern; KKMC 10⁻³ overstatement;
  uncited envelopes for tag-and-probe and FSR; deferred BibTeX entries;
  per-beam vs total wording).
- **4 Cat C items** (Z(ν₁ν̄₁) typo; missing [D10] cross-ref; uncited σ ≈ 1 GeV
  in F2 caption; "Per FCC §6.4" needs p. 49).

## Quotes verified verbatim (no deviation)

- "Data-driven: using ee → ff(γ) events by measuring the longitudinal
  imbalance of di-muon spectrum and/or Bhabha during the fill. This
  could constrain the BES uncertainty to 1%." — [FCCReport2025] §6.1 p. 49
- "Systematic effects have been evaluated and found to be negligible
  compared to the statistical precision (see Section 5.2); therefore the
  measurement is expected to be statistically limited." — [Li2025] §6 p. 16
- "The center-of-mass energy at √s = 240 GeV is expected to be known at
  the 2 MeV level or better." — [FCCReport2025] §6.3 p. 53
- The 100-word [FCCReport2025] §6.4 pp. 53–54 quote about lepton momentum
  scale (10⁻⁶ statistical potential, 10⁻⁵ conservative with NMR probes).
- "The impact of systematic uncertainties is illustrated in Fig. 42…fully
  statistically dominated." — [FCCReport2025] §5.3 page 45 (but the
  companion "Fig 42 on page 51" pointer is wrong; actual p. 47).
- "in order to suppress low-energy leptons from soft radiation or leptonic
  τ decays" — [Li2025] §4.1 p. 6.

## Lockstep STRATEGY ↔ COMMITMENTS verification

15 labels checked: [A1], [A2], [D1]–[D10], [L1]–[L3]. All match between
the two files. The fixer-iteration-1 changes ([A2] new, [D7] → [D7-up])
are correctly propagated to both files.

## Verdict

**RESIDUAL.** Four Category A citation issues block PASS. None are physics-
strategy issues; all are citation-correctness fixes localised to STRATEGY.md.
Recommended fix dispatch is in §6 of the audit file.

Files written:
- `phase1_strategy/review/citation_audit/strategy_v2_CITATION_AUDIT.md`
  (full inventory, verification table, findings, verdict)
- `phase1_strategy/logs/citation_audit_2026-04-28.md` (this log)
