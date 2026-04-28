# Citation Audit Spot-Check — STRATEGY v3 (post fixer iteration 2)

**Auditor:** Citation Auditor (1-bot, focused spot-check, model: opus)
**Session:** 2026-04-28
**Artifact reviewed:** `phase1_strategy/outputs/STRATEGY.md` (1315 lines)
**Companion file reviewed:** `COMMITMENTS.md`
**Reference papers re-verified by direct PDF read:**
- `papers/2512.21290v2.pdf` (Li2025) — Tbl 2 p. 18 (and surrounding text pp. 17–19)
- `papers/ZH_mass_x_sec_Final_Report_2025.pdf` (FCCReport2025) — pp. 19, 47–48
- Iter-2 arbiter verdict: `phase1_strategy/review/arbiter/strategy_v2_ARBITER.md`
- Iter-2 citation audit: `phase1_strategy/review/citation_audit/strategy_v2_CITATION_AUDIT.md`

**Scope.** Spot-check ONLY of the iter-2 arbiter's 4 Cat A items, 1 Cat B
(B.1 timing), and a 2-of-6 sample of the C-batch. Not a full re-audit.

---

## A.1 — Fig 42 page citation (FCC report) — **PASS**

**Required:** Every "Fig 42" / "Figure 42" reference must say **p. 47**, not p. 51.

**Direct PDF check:** Confirmed independently — Fig 42 ("Uncertainty
breakdown on the cross-section analysis") is on FCC report **page 47**
immediately above the §5.4 "Bias tests" text (verified from PDF render
of pp. 47–48).

**Grep check on STRATEGY.md:**
- `grep "p\. 51\|page 51"` returns 1 hit on line 686 (§8.2 ISR row), which
  cites `[FCCReport2025] §6.2 p. 51` — that is the legitimate §6.2 ISR
  section (Fig 45 / ISR ON-vs-OFF), not Fig 42. Verified against the PDF.
- All Fig 42 references now correctly cite **p. 47**:
  - Line 30: "(Section 6, Figure 42)" — no page (intro reference, OK)
  - Line 161: "Fig 42 p. 47"
  - Line 181: "Fig 42 used in §3.3 only" — no page (cross-ref)
  - Line 205: "Fig 42 (page 47)"
  - Line 231: "Figure 42 (page 47, left panel)"
  - Line 256: "Fig 42 on page 47"
  - Line 698: "Fig 42 p. 47"
  - Line 778: "Fig 42 page 47"
  - Line 805: "Fig 42" (no page — already cited above)
  - Line 946 / 953 / 972: "[FCCReport2025] §5.4 p. 47" (correct, §5.4 + Fig 42 share p. 47)
  - Line 1010: "Figure 42 (left) p. 47"
  - Line 1071: "Fig 42 reference decomposition" — no page (cross-ref)
  - Line 1288: "FCC report Fig 42" — no page (sanity row)

**Total Fig 42 occurrences with explicit page citation: 8 — all p. 47.**

**Verdict: PASS.** No residual "Fig 42 p. 51" citations.

---

## A.2 — §4.3 cutflow Rare yield (pre/post cosθ_miss) — **PASS**

**Required:** Pre-cosθ_miss Rare = 1.43×10⁵; post-cosθ_miss Rare = 3.52×10³;
qualitative statement updated to ~40× rejection (NOT "essentially zeroing").

**Direct PDF check (FCC Tbl 3 p. 19, muon final state):**
- Row "120 < m_recoil < 140 GeV" (PRE-cosθ_miss): ZH 5.31e+04, WW 4.66e+04,
  ZZ 4.15e+04, Z/γ 4.00e+05, **Rare 1.43e+05** ± 2.40e+02. ✓ Confirmed.
- Row "|cos θ_miss| < 0.98" (POST-cosθ_miss): ZH 4.82e+04, WW 4.45e+04,
  ZZ 2.20e+04, Z/γ 2.94e+04, **Rare 3.52e+03** ± 2.54e+01. ✓ Confirmed.

**STRATEGY §4.3 (lines 339–356) reads:**
> "the cutflow yields at the `120 < m_recoil < 140 GeV` row (i.e., **before**
> the cosθ_miss cut, which we will NOT apply per [D6]) are: ZH = 5.31×10⁴,
> WW = 4.66×10⁴, ZZ = 4.15×10⁴, Z/γ* = 4.00×10⁵, Rare = 1.43×10⁵. After
> the `|cos θ_miss| < 0.98` cut (the next cutflow row), the same processes
> yield ZH = 4.82×10⁴, WW = 4.45×10⁴, ZZ = 2.20×10⁴, Z/γ* = 2.94×10⁴,
> Rare = 3.52×10³. The cosθ_miss cut therefore takes Rare from 1.43×10⁵
> to 3.52×10³ — a **~40× rejection** — while ZZ and Z/γ* are roughly
> halved and WW is essentially unchanged."

All five pre-cut values match Tbl 3 row 6 exactly. All five post-cut
values match Tbl 3 row 7 exactly. The "~40× rejection" sentence is
present and correctly anchored.

**Forfeit sentence (new in iter-2):**
> "By [D6] (no cosθ_miss for model independence) the present analysis
> forfeits this ~40× Rare rejection; the BDT and the m_recoil [100, 150]
> GeV fit window plus the 1% per-process background priors are expected
> to compensate at the S/(S+B) level (paper Section 5; reference
> [Li2025] reaches 0.68% on the same chain *without* cosθ_miss)."

The new "~40× Rare rejection forfeit" sentence is consistent with the
preceding numeric paragraph (which is the cited Tbl 3 source); it
re-uses the explicitly cited values, so no new uncited claim is
introduced. ✓ Anchor-clean.

The qualitative reconnection to [D6] (rejection power vs model
independence) is also correctly anchored to "paper Section 5" and
[Li2025]'s 0.68% target.

**Verdict: PASS.** Numeric values match Tbl 3 p. 19; ~40× rejection
sentence is present and properly anchored to the cited source.

---

## A.3 — §9 bias-test re-citation to Li2025 Tbl 2 p. 18 — **PASS**

**Required:** Cite Li2025 Tbl 2 p. 18 (chosen over FCC Tbl 12); all 11
H decay-mode bias values for Z(μ⁺μ⁻)H 5% column must match Li2025 exactly.

**Direct PDF check (Li2025 Tbl 2 p. 18, Z(μ⁺μ⁻)H 5% injected-bias column):**

Per-row verification:

| Mode | STRATEGY §9 (line 962) | Li2025 Tbl 2 p. 18 | Match? |
|------|------------------------|--------------------|--------|
| H → bb | −0.01 | −0.01 | ✓ |
| H → cc | +0.00 | +0.00 | ✓ |
| H → ss | −0.01 | −0.01 | ✓ |
| H → gg | +0.00 | +0.00 | ✓ |
| H → μμ | +0.09 | +0.09 | ✓ |
| H → ττ | −0.01 | −0.01 | ✓ |
| H → ZZ* | +0.34 | +0.34 | ✓ |
| H → WW* | −0.01 | −0.01 | ✓ |
| H → Zγ | +0.36 | +0.36 | ✓ |
| H → γγ | +0.00 | +0.00 | ✓ |
| H → inv | +0.01 | +0.01 | ✓ |

**11/11 values match Li2025 Tbl 2 p. 18 exactly.** Citation in §9
line 959 reads: "[Li2025] Table 2 p. 18, Z(μ⁺μ⁻)H column at √s = 240 GeV
with 5% injected bias". Correct anchor.

**FCC Tbl 12 companion citation (§9 line 964):**
> "The companion FCC report [FCCReport2025] Table 12 p. 48 lists the
> same test from the same authors and agrees on 9 of 11 entries; the
> two papers differ at the 0.01% level on H → ss (Li2025: −0.01;
> FCC report: +0.00) and on H → gg (Li2025: +0.00; FCC report: −0.01)."

**Direct PDF check of FCC Tbl 12:** Tbl 12 is on **page 48** ✓ (confirmed
by direct PDF render). Z(μ⁺μ⁻)H 5% column in FCC Tbl 12: bb −0.01,
cc +0.00, **ss +0.00**, **gg −0.01**, μμ +0.09, ττ −0.01, ZZ* +0.34,
WW* −0.01, Zγ +0.36, γγ +0.00, inv +0.01. The ss/gg discrepancy is
correctly characterized.

**§10 line 1031** also correctly cites: "[Li2025] Table 2 p. 18 (also
[FCCReport2025] Tables 12-13 **p. 48**)". ✓

**Verdict: PASS.** Citation re-anchored to Li2025; all 11 values
verified verbatim; companion FCC Tbl 12 page is correct (p. 48).

---

## A.4 — "0.005% calibration" removed/replaced — **PASS**

**Required:** The "~0.005%" value must be removed (it is not at FCC §6.4
p. 53). The replacement rationale must NOT cite a fabricated number.
The chain {10⁻⁶ floor, 10⁻⁵ jeyserma, 10⁻³ uncalibrated} must be preserved.

**Grep check:** `grep "0.005"` on STRATEGY.md returns **zero hits**. ✓

**§8.3 muon-resolution row (line 700) now reads:**
> "±10% relative on the central σ(p)/p = 0.15% smearing (= ±0.015%
> absolute on σ(p)/p), covering the residual generator-vs-detector
> mismatch envelope between Delphes-borrowed backgrounds and CLD
> signal (pitfall #1 of `prompt.md`). The size of the envelope is
> self-imposed (no published μμ-resolution measurement at the FCC-ee
> exists at Phase 1 — the FCC report §6 preamble p. 49 flags muon
> resolution as 'still to be implemented'); the closest anchored
> quantity is the 10⁻⁵ scale-calibration conservative estimate from
> [FCCReport2025] §6.4 pp. 53–54 (verbatim in §8.4), but that
> quantifies the lepton momentum *scale*, not the *resolution*."

This explicitly:
- (a) Labels the ±10% envelope as "self-imposed" (no fabrication).
- (b) Anchors the closest quantitative number (10⁻⁵) to the verbatim
  quote in §8.4, which is verified against FCC §6.4 pp. 53–54.
- (c) Honestly states the gap (scale vs resolution).

**§8.5 muon-resolution paragraph (lines 829–845)** elaborates:
> "The size of the envelope is **self-imposed**: there is no published
> μμ-resolution measurement at the FCC-ee at Phase 1, and the FCC report
> explicitly flags muon resolution as 'still to be implemented' in its
> systematic programme ([FCCReport2025] §6 preamble p. 49). The closest
> anchored quantity is the 10⁻⁵ scale-calibration conservative estimate
> ([FCCReport2025] §6.4 pp. 53–54, verbatim in §8.4), but that
> quantifies the lepton-momentum *scale*, not the *resolution*. The
> ±10% envelope is therefore set to bracket (i) the residual
> generator-vs-detector resolution mismatch ... and (ii) the gap
> between the IDEA design specification σ(p)/p = 0.15% and whatever
> in-situ resolution Phase 3 measures from Z → μμ tag-and-probe
> diagnostics."

No "0.005%" claim. No new fabrication. The {10⁻⁶, 10⁻⁵, 10⁻³} chain
is preserved in §8.4 lines 735–741 verbatim:
- 10⁻³ uncalibrated IDEA design upper bound
- 10⁻⁵ jeyserma + FCC §6.4 conservative estimate
- 10⁻⁶ FCC §6.4 statistical potential

**Verdict: PASS.** The 0.005% number is removed; the replacement is
self-imposed-and-labeled-as-such; the {10⁻⁶, 10⁻⁵, 10⁻³} chain is
intact and anchored.

---

## B.1 — Combine cross-check timing alignment to [D8] — **PASS**

**Required:** Header line 14, §7.2, §12 must all match [D8] /
COMMITMENTS [D8]: Combine cross-check is **Phase 4a-concurrent and
binding**, NOT Phase 5 / conditional.

**Grep check** on the strategy: `grep -n "Phase 5.*Combine\|Combine.*Phase 5"`
returns no hits. The token "Phase 5" appears only in references to AN
flagship-figures rendering (not Combine timing).

**Header line 14:**
> "**Tool:** `pyhf` (HistFactory), with a Combine cross-check at Phase 4a
> alongside the primary `pyhf` result (binding, [D8])."

✓ Phase 4a-concurrent, binding.

**§7.2 (lines 605–612):**
> "We commit to a **Combine cross-check at Phase 4a alongside the
> primary `pyhf` result** (binding, [D8] / COMMITMENTS; see also [D10]
> for the toy plan that exercises the same workspaces); pass criteria:
> σ(ZH)/ZH agreement < 1% relative AND top-3 NP impact rankings agree."

✓ Phase 4a-concurrent, binding, references [D10] (also satisfies
inline C.3 from iter-2).

**§12 (lines 1230–1236):**
> "Cross-check commitment (per `methodology/03-phases.md` Phase 1
> method-parity rule and binding [D8]): we run a Combine-equivalent
> fit (HiggsAnalysis CombinedLimit, shipped via cvmfs) **at Phase 4a
> alongside the primary pyhf result**, on the same templates and the
> same NP set. Pass criteria: σ(ZH)/ZH agreement < 1% relative AND
> top-3 NP impact rankings agree. The cross-check is unconditional —
> it is not gated on a Phase 4a anomaly. This binding-from-[D8]
> commitment supersedes the v1 strategy's 'at Phase 5 or earlier on
> anomaly' framing, which left the cross-check with no review value
> if deferred."

✓ Phase 4a-concurrent, binding, explicit replacement-of-old-framing
acknowledgment.

**Verdict: PASS.** All three locations (header, §7.2, §12) consistently
state "Phase 4a-concurrent, binding [D8]". No residual Phase-5/conditional
hedging.

---

## C-batch (spot-check, 2 of 6 per arbiter brief) — **PASS**

### C-1: Tbl 12/13 page 47 → 48
- §9 line 964: "FCC Tbl 12 **p. 48**" ✓
- §10 line 1031: "FCC Tbl 12-13 **p. 48**" ✓
- Direct PDF check: Tbl 12 and Tbl 13 are on page 48 (confirmed). ✓

### C-2: Spot-check 2 of {Tbl 2 p. 11→p. 10, Fig 33-34 pp. 38–39→p. 40, Fig 15 p. 14→p. 15}

**Tbl 2 (FCC report) — checked:**
- Strategy line 282: "Cross sections are taken from [FCCReport2025] Table 2 **p. 10**." ✓
- Strategy line 287: "(FCC report Table 2 **p. 10**)" ✓
- Strategy line 1041: "[FCCReport2025] Table 2 **p. 10**" ✓
All instances corrected to p. 10.

**Fig 33-34 (FCC report) — checked:**
- Strategy line 487: "[FCCReport2025] Fig 33-34 **p. 40**" ✓
Corrected from "pp. 38–39" to p. 40.

**Fig 15 (FCC report) — sweep check:**
- Strategy line 112: "[FCCReport2025] Figure 15 **p. 15**" ✓
Corrected from p. 14 to p. 15.

**Verdict: PASS.** All sampled C-batch items have been corrected.

---

## Sweep for new citation issues introduced by fixer iter-2

The fixer's commits modified §3.1, §3.2, §3.3, §4.3, §8.3, §8.4, §8.5,
§9, §10, §12, the header, and §2.3 (B.6 BES wording). I sweep the
modified text for new uncited claims.

### §4.3 "~40× Rare rejection forfeit" sentence
The new sentence chain:
> "By [D6] ... the present analysis forfeits this ~40× Rare rejection;
> the BDT and the m_recoil [100, 150] GeV fit window plus the 1%
> per-process background priors are expected to compensate at the
> S/(S+B) level (paper Section 5; reference [Li2025] reaches 0.68%
> on the same chain *without* cosθ_miss)."

The "~40×" derives transparently from the just-cited Tbl 3 yields
(1.43e5 → 3.52e3). The "0.68% on same chain" is anchored to [Li2025]
(verified at Tbl 1 p. 16 in iter-2 audit row #1). **No new uncited
claim.** ✓

### §8.3.1 first three rows (WW, ZZ, Z/γ*) — pre-existing
The "few-tenths-of-a-percent" RACOONWW anchor and "≲10⁻³ relative on
the inclusive line shape" KKMC anchor are pre-existing per iter-2
audit U9–U11 (already classed B.5/B.2 — deferred to Phase 4a BibTeX,
acceptable per arbiter). The fixer did not modify these anchors;
they carry the iter-2 B-level deferral status forward.

### §8.5 KKMC↔WHIZARD line (B.2 partial fix)
- §8.5 line 819 now reads "consistency at the percent level on the
  inclusive Z/γ* line shape" — correctly softened per arbiter B.2 fix.
- However, **§8.3.1 line 724 still reads "agreement at the 10⁻³
  level"** — the fixer applied B.2 to §8.5 but not to §8.3.1.
- This is the same overstatement the iter-2 audit flagged at row #56
  and was elevated to Cat B. It is **not** in the iter-2 arbiter's
  required Cat A spot-check list; it is a Cat B residual at iter 2
  which the arbiter said inline-applied with no re-review. The fixer's
  partial application is a B-level residual carry-forward, not a new
  defect introduced by iter-2 edits.
- Recommendation (Cat B residual, non-blocking for iter-3 PASS):
  fix §8.3.1 line 724 in a single follow-up edit at the start of
  Phase 2 — replace "agreement at the 10⁻³ level" with "agreement
  at the percent level (Fig 46)".

### §8.5 muon-resolution rewrite (A.4 replacement text)
The new self-imposed-envelope language explicitly labels the ±10% as
non-anchored and ties to (i) generator-vs-detector mismatch (pitfall #1,
intra-project) and (ii) the FCC §6 "still to be implemented" preamble
(p. 49, anchored). **No new fabrications.** ✓

### §9 bias-test re-anchor propagation
Verified above (A.3): all 11 values match Li2025 Tbl 2 p. 18; ss/gg
discrepancy with FCC report correctly characterized; FCC Tbl 12 page
correctly stated as p. 48 (not p. 47). ✓ Propagation clean.

### §2.3 BES wording (B.6 inline fix)
Strategy line 135 now reads:
> "BES (relative): 0.185% per beam = **222 MeV per beam** ... verbatim
> '±0.185% per beam, or equivalently 222 MeV'"

Matches FCC §6.1 p. 49 exactly. ✓

### Header / §7.2 / §12 (B.1 timing prose)
All three locations now consistently say "Phase 4a-concurrent, binding
[D8]". ✓

### No new fabricated numbers detected
A grep for round-number candidates in the new/modified text
(0.005, 0.001%, 5e-5, etc.) returned only the pre-existing,
correctly-anchored values (10⁻⁵, 10⁻⁶, 10⁻³, 0.094778%, 0.001332%,
0.000068%, 0.000095%, 0.094788%, 0.15%, 0.68%, 0.0948%). All sourced.

---

## Verdict

**CLEAN.**

All 4 iter-2 Cat A items are properly resolved with verified PDF
anchors:
- A.1 — 8 Fig 42 page citations all corrected to p. 47.
- A.2 — §4.3 cutflow Rare yield corrected to 1.43×10⁵ pre / 3.52×10³ post,
  ~40× rejection sentence added and properly anchored.
- A.3 — §9 bias-test re-cited to Li2025 Tbl 2 p. 18; all 11 values
  match the cited source verbatim; companion FCC Tbl 12 p. 48
  correctly stated.
- A.4 — "0.005%" entirely removed; replacement self-imposed-envelope
  language is anchored to the verified §6.4 verbatim quote and the
  §6 preamble; {10⁻⁶, 10⁻⁵, 10⁻³} chain preserved.

The Cat B B.1 timing prose is consistently aligned with [D8] across
header / §7.2 / §12.

The C-batch off-by-one page corrections were applied throughout
(spot-checked: Tbl 2 p. 10, Fig 33-34 p. 40, Fig 15 p. 15, Tbl 12/13 p. 48).

**One residual Cat B (B.2 carry-forward), non-blocking:** §8.3.1 line
724 still says "agreement at the 10⁻³ level" while §8.5 line 819 was
softened to "percent level". This was a partial B.2 fix. Per the
iter-2 arbiter brief, B-items are inline-applied with no re-review,
and this residual is non-blocking for iter-3 PASS. Recommend Phase 2
opens with a single-line edit to §8.3.1 line 724 replacing the "10⁻³
level" wording with "percent-level (Fig 46)".

**No new citation issues introduced by the fixer iter-2 edits.** The
~40× rejection sentence in §4.3 is anchor-clean (re-uses cited Tbl 3
values). The §8.3/§8.5 muon-resolution rewrite is fabrication-free
(self-imposed envelope explicitly labeled). The §9 re-anchor
propagates consistently.

**Recommended arbiter action:** PASS Phase 1 strategy v3. The single
B-level residual (§8.3.1 line 724) is a 2-minute fix and can be
applied as a Cat C inline edit before Phase 2 kickoff.

— Citation Auditor, session 2026-04-28 (iter 3 spot-check)
