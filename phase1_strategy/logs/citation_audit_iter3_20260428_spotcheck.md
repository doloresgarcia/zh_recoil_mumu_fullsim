# Citation Audit iter-3 spot-check — log

**Session:** citation_audit_iter3_phase1_20260428_spotcheck
**Started:** 2026-04-28
**Auditor:** Citation Auditor (1-bot, focused, model: opus)
**Iter-2 verdict adjudicated:** `phase1_strategy/review/arbiter/strategy_v2_ARBITER.md` — ITERATE (4 Cat A + 1 Cat B carryforward + Cat C inline).
**Iter-2 fixer log:** `phase1_strategy/logs/fixer_iter2_phase1_20260428_073000.md`
**Output:** `phase1_strategy/review/citation_audit/strategy_v3_SPOTCHECK.md`

## Scope

Focused spot-check ONLY of the iter-2 punch-list:
- A.1 — Fig 42 page 51→47 across all 8+ locations
- A.2 — §4.3 Rare yield pre/post cosθ_miss (Tbl 3 p. 19)
- A.3 — §9 bias-test re-anchor to Li2025 Tbl 2 p. 18 (per-row check on all 11 values)
- A.4 — Removal/replacement of "0.005%" calibration claim
- B.1 — Combine timing prose alignment across header / §7.2 / §12
- C-batch — 2-of-6 spot check of off-by-one page corrections

PLUS sweep for new citation issues introduced by fixer iter-2 edits.

## PDF reads performed

- `papers/2512.21290v2.pdf` — pp. 17, 18, 19, 20 (around Tbl 2 + bias-test text)
- `papers/ZH_mass_x_sec_Final_Report_2025.pdf` — pp. 19, 47, 48 (Tbl 3, Fig 42 / §5.4, Tbl 12 / Tbl 13)

## STRATEGY.md inspections performed

- Header (line 14): Combine timing
- §1 / §1.1: chain-mismatch caveat (no change required)
- §2.2 (lines 107–115): Fig 15 p. 15 verification
- §2.3 line 135: BES "per beam" wording (B.6 inline)
- §3.1 line 161: Fig 42 ref-table cell
- §3.2 line 205: Fig 42 parenthetical
- §3.3 lines 231, 256: Fig 42 page pointer
- §4.1 lines 282, 287: Tbl 2 p. 10
- §4.3 lines 339–356: cutflow paragraph + ~40× forfeit sentence
- §6.3 line 487: Fig 33-34 p. 40
- §7.2 lines 605–612: Combine cross-check timing
- §8.2 line 686: ISR §6.2 p. 51 (legitimate, NOT Fig 42)
- §8.3 line 698: √s row Fig 42 p. 47
- §8.3 line 700: muon-resolution row (A.4 replacement)
- §8.3.1 lines 720–728: WW/ZZ/Z/γ*/Rare anchors (B.2 carryforward observed)
- §8.4 lines 735–800: muon-scale chain {10⁻⁶, 10⁻⁵, 10⁻³}, Fig 42 p. 47
- §8.5 lines 805, 819, 829–845: ISR/FSR/muon-resolution medium-confidence rationale
- §9 lines 946, 953, 959, 962, 964, 968, 972, 974: bias-test table + companion FCC Tbl 12 p. 48
- §10 lines 1010, 1030, 1031, 1041: F6/F8 captions
- §12 lines 1217–1236: method-parity / Combine cross-check
- §13 / §14 (no changes required)

## Greps performed

- `grep -n "Fig 42\|Figure 42\|page 51\|p\. 51\|page 47\|p\. 47"` — 1 legit p. 51 hit on §6.2 ISR row; all Fig 42 hits cite p. 47.
- `grep -n "0.005"` — zero hits.
- `grep -n "Phase 5\|Phase 4a-concurrent\|Combine"` — no Phase-5-Combine hits; all Combine timing language is "Phase 4a alongside the primary pyhf result".
- `grep -n "Tbl 2\|Table 2\|p\. 10\|p\. 11\|Fig 33\|Fig 34\|Fig 15\|p\. 14\|p\. 15\|pp\. 38\|p\. 40\|Tbl 12\|Tbl 13\|p\. 47\|p\. 48"` — all C-batch corrections in place.
- `grep -n "ν₁\|ν⁺ν⁻"` — Z(ν⁺ν⁻)H typo C.2 fixed.
- `grep -n "BES\|222 MeV\|per beam"` — B.6 BES per-beam wording fixed.
- `grep -n "10⁻³ level\|percent-level"` — found B.2 partial fix: §8.5 softened to "percent level"; §8.3.1 line 724 still "10⁻³ level" (Cat B carry-forward, non-blocking).

## Verdict written

`phase1_strategy/review/citation_audit/strategy_v3_SPOTCHECK.md`:

- A.1 — PASS (8 Fig 42 page citations all p. 47; 1 legit p. 51 hit is FCC §6.2 ISR row, verified independently)
- A.2 — PASS (Tbl 3 pre/post values verbatim; ~40× rejection sentence anchor-clean)
- A.3 — PASS (11/11 H decay-mode values match Li2025 Tbl 2 p. 18 per-row; companion FCC Tbl 12 p. 48 correct)
- A.4 — PASS (0.005% entirely removed; self-imposed-envelope replacement explicitly labeled; {10⁻⁶, 10⁻⁵, 10⁻³} chain intact)
- B.1 — PASS (Phase 4a-concurrent, binding, [D8] in header / §7.2 / §12)
- C-batch — PASS (Tbl 2 p. 10, Fig 33-34 p. 40, Fig 15 p. 15, Tbl 12/13 p. 48)

**New issues introduced by fixer iter-2:** none. The ~40× forfeit sentence, A.4 replacement, and §9 re-anchor are all properly cited.

**Residual Cat B carry-forward (non-blocking):** §8.3.1 line 724 still says "agreement at the 10⁻³ level" while §8.5 line 819 was softened. Recommend single-line inline fix at Phase 2 kickoff.

**Verdict:** CLEAN. Recommend arbiter PASS Phase 1 strategy v3.

— Citation Auditor, session 2026-04-28 (iter 3 spot-check)
