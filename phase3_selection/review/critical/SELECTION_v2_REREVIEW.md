# Phase 3 — Critical Re-review of `SELECTION.md` v2 (post-fixer-iter1)

**Reviewer:** critical (1-bot tier; iter-2 re-review)
**Session:** `critical_iter2_20260428T075252Z`
**Artifact:** `phase3_selection/outputs/SELECTION.md` (post-fixer-iter1)
**Iter-1 reviews:** `review/critical/SELECTION_v1_CRITICAL_REVIEW.md`,
`review/validation/SELECTION_PLOT_VALIDATION.md`
**Fixer log:** `phase3_selection/logs/fixer_iter1_20260428T072314Z.md`
**Commits inspected:** `1a87997`, `62705ac`, `d763f8f`, `1338cad`,
`7da26f6`, `ef25104`, `57c8537` (fixer iter1 + orchestrator note).

---

## Section 1 — Iter-1 Cat A resolution

| A# | Where addressed | Verified? | Evidence |
|----|-----------------|-----------|----------|
| **A1 — N-1 plots byte-identical to stack plots** | `histmaker_cld.py:158-185, 205-210` and `histmaker_delphes.py:154-193` (new `m_mumu_n1`, `p_Z_n1`, `m_recoil_n1`); `plots_all.py:391-426` (new `plot_n_minus_1`) | **YES** | (a) Histmakers now `Histo1D` three pre-cut histograms — `m_mumu_n1` filled on `df_pair` (range [60, 120] GeV), `p_Z_n1` on `df_mll` (range [0, 100] GeV), `m_recoil_n1` on `df_pz` (range [100, 150] GeV). (b) md5 verified distinct from stacks: P01 `427dbd74…` ≠ P09c `32fa825f…`; P02 `60576294…` ≠ P09a `3c162f97…`; P03 `d25dc613…` ≠ P09b `195682a1…`. (c) Visual inspection: P09a extends [60, 120] GeV with axvspan [86, 96] (was clipped to [80, 100] in v1's stack); P09b extends [0, 100] GeV with axvspan [20, 70] showing the Z/γ* tail outside the cut window (clearly N-1, not pre-cut); P09c extends [100, 150] with axvspan [120, 140]. **A1 fully resolved.** |
| **A2 — §5.2 stability table inconsistent with JSON** | `SELECTION.md:393-398` regenerated from `stability_scan.json` | **YES** | All four scan rows match the JSON to the digit: 0.50→0.7083% (JSON 0.708268), 0.66→0.6929% (JSON 0.692898), 0.83→0.6718% (JSON 0.671795), 0.95→0.7360% (JSON 0.735984). The previously-stale 0.50 / 0.66 rows are now consistent. **A2 fully resolved.** |
| **A3 — Experiment-label collision (12/12 figures)** | `plots_all.py` `EXP_KW_FCCEE` updated; visible on every regenerated PNG | **YES** | All 12 PNGs re-rendered. Header now reads "**FCC-ee** *Simulation* √s = 240 GeV, 10.8 ab⁻¹" with no FCC-ee duplication and no glyph overlap on any of P01–P10. (Plot validator finding from iter-1, not in the explicit Cat A list of this re-review but verified in passing.) |
| **A4 — Legend-data overlap on P01/P09c** | `plots_all.py` `mpl_magic(ax, soft_fail=True)` | **YES** | Legend on P01 now at upper-right where the m_recoil distribution is falling (no longer over the signal peak at 125 GeV). Same on P09c. |
| **A5 — Bare code-variable names on P06** | `FEATURE_LABEL` map applied at `plots_all.py:75-87` | **YES** | P06 y-tick labels render as `$p_Z$`, `Acoplanarity`, `$\theta_{\mu\mu}$`, `Acolinearity`, `$p_{\mu_1}$`, `$m_{\mu\mu}$`, `$\theta_{\mu_1}$`, `$\theta_{\mu_2}$`, `$p_{\mu_2}$`. No bare underscores visible. |
| **A6 — Bare underscores on P10** | `CUTFLOW_LABEL_MAP` | **YES** | P10 ticks render as `≥ 2 muons (p > 20 GeV)`, `OS pair (χ²)`, `86 < m_{μμ} < 96 GeV`, `20 < p_Z < 70 GeV`, `120 < m_{recoil} < 140 GeV`. Clean. |
| **A7 — `ax.barh` on P06** | Documented as targeted-rule waiver in fixer log | **ACCEPTED** | P06 is a categorical horizontal bar chart (feature-importance over feature names); same exception precedent as Phase 2 F14. Not a re-review blocker. |
| **A8 — SELECTION misrepresentation about P09c** | Captions §8 (P09a/b/c) rewritten | **PARTIAL** | The §8 P09a/b/c captions (lines 532-534) are correctly rewritten — they now describe the actual N-1 construction. **However, two NEW caption staleness issues introduced — see §4 N1, N2.** |

**A1 / A2 verdict: fully resolved.** A3-A8 from the plot validator: all
materially fixed, with one targeted-rule waiver (A7) and two stale caption
follow-ons (see §4).

## Section 2 — Iter-1 Cat B resolution

| B# | Where addressed | Verified? | Evidence |
|----|-----------------|-----------|----------|
| **B1 — chi²/ndf missing from stability scan** | `stability_scan.py:70-97, 149-166`; JSON keys `chi2`, `ndf`, `chi2_ndf` per scan point; §5.2 column added | **YES** | JSON: each scan point has `chi2_ndf`; values are O(10⁻²⁹) by construction (Asimov-on-itself with μ fixed at truth). Code comment (`stability_scan.py:8-18`, 70-97) honestly explains the by-construction-zero. The §5.2 caveat paragraph correctly documents that a non-zero value would flag a code bug; non-trivial GoF deferred to Phase 4a. **Convention §3 satisfied at the level Phase 3 can deliver** (the deferral is reasonable; Asimov-on-itself genuinely IS algebraically zero). |
| **B2 — Stability gate looser than STRATEGY 5%** | `stability_scan.py` gate `REL_VAR_GATE = 0.05`; `pass: false` in JSON; SELECTION §5.2 verdict explicitly **FAIL** | **YES — and honest** | JSON `pass_rel_var: false`, `pass: false`, `criterion` references "STRATEGY §7.3". SELECTION §1 summary table row "Operating-point stability" reads "9.14% / < 5% (STRATEGY §7.3) / **FAIL**". §5.2 reads "Verdict: FAIL at the 5% gate." §5.4 "Is the method working?" row 2 reads "**NO** at the binding 5% gate". Lift to Phase 4a §10.1 documented with explicit [D]-label revision plan. **No place in the artifact claims PASS where it should claim FAIL.** Local stability around the 0.86 WP (< 0.5% drift between σ_μ at 0.86 = 0.670% and at 0.83 = 0.672%) is reported separately as required. |
| **B3 — Input-variable quality gate table** | New §3.4 + `bdt_input_quality_gate.json` + `bdt_quality_gate.py` | **YES (with caveats — see §4 N3)** | All 9 BDT inputs have a row with single-feature AUC, KS p-value, discrimination verdict, modelling-check status (`deferred-Phase4a`). Numbers match the JSON. The deferral of the modelling check (Delphes-vs-CLD signal comparison) is justified by the chain configuration ([D7-up] + [A1] + [D1]); Phase 2 EXPLORATION §5.5 is cited for the discrimination side. |
| **B4 — WW per-bin stat noise corrected** | §2.3 rewritten | **YES** | §2.3 now gives the corrected calculation: ~32% per-bin WW Poisson noise on the WW template alone, ~5% WW share of the total stack → ~1.6% per-bin contribution to the total stack content. The misleading "≲ 3% per bin at fraction 0.02" claim from v1 is gone. Lifted to Phase-4a §10.5 with two remediation options (bump WW fraction or Barlow-Beeston-lite). Numbers internally consistent with the cutflow yields. |
| **B5 — [D2] MC un-boost open-issue** | New §10.8 | **YES** | §10.8 lists "MC un-boost wiring on `MCParticles` (fixer iter1 B5 / [D2])" as a Phase-4a open item, citing `unBoostCrossingAngleMC(MCParticles, +0.015f)` and the parity-table commitment. §2.1 also flags the same caveat. |
| **B6 — Closure variance proxy** | `closure_test.py` denominator `2*S_A_b + B_b`; `closure_test.json` `variance_formula` field | **YES** | JSON `pull = 0.5496`, `sigma_mu = 0.008377`, `mu_hat = 1.0046`. The factor-2 derivation is documented inline in §5.1 ("the half-statistics weighting × 2 means the per-bin Poisson variance of the half-A signal template is 2 × S_A_b in yield units") and in the JSON `variance_formula` field. P08 PNG visually consistent with the new numbers (μ̂ = 1.0046 ± 0.0084, pull = 0.55σ). Pull moved from 0.68σ (v1) to 0.55σ (v2) — direction matches the iter-1 finding (variance was UNDER-counted, so σ_μ was too SMALL → pull too LARGE; correction increases σ_μ → reduces pull). **B6 fully resolved.** |

**Cat B verdict: all 6 items fully resolved.** The fixes are honest
(B2 acknowledges FAIL), arithmetically correct (B6 sign and magnitude
consistent with the iter-1 finding), and convention-aligned (B1 satisfies
extraction.md §3 to the extent Phase 3 can; the deferral to Phase 4a's
non-trivial GoF on toy pseudo-data is reasonable).

## Section 3 — Stability gate honesty assessment

The 9.14% wide-range failure is acknowledged honestly, in matching language
across the artifact, the JSON, and the experiment log:

| Location | Statement | Verdict |
|----------|-----------|---------|
| `SELECTION.md` §1 summary table | "9.14% / < 5% (STRATEGY §7.3) / **FAIL**" | honest |
| `SELECTION.md` §1 prose (lines 40-47) | "does NOT pass the 5% gate" / "lifted as an open Phase-4a item" | honest |
| `SELECTION.md` §5.2 | "Verdict: FAIL at the 5% gate." | honest |
| `SELECTION.md` §5.4 row 2 | "NO at the binding 5% gate — rel-var 9.14%" | honest |
| `SELECTION.md` §10.1 (Open Phase-4a) | Lifted with explicit [D]-label revision plan (revise STRATEGY §7.3 to specify scan range, OR demonstrate Phase 4a 2-region fit supersedes) | honest |
| `SELECTION.md` §11 self-check | "[ ]" (unchecked) — "Operating-point stability scan FAILS the 5% gate" | honest |
| `stability_scan.json` | `pass_rel_var: false`, `pass: false`, criterion text references "STRATEGY §7.3" 5% gate | honest |
| `experiment_log.md` (orchestrator note) | "Phase 4a as binding open item" with two options (revise [D]-label, or supersede via 2-region fit) | honest |

**Local stability around 0.86 ± 0.05** is computed and reported separately:
SELECTION.md §1 footer prose ("σ_μ in the flat plateau (0.66 – 0.83) is
consistent at the < 5% level") and §5.2 ("σ_μ at 0.86 is 0.670%, the
closest scan point 0.83 gives 0.672% — these are consistent at the
< 0.5% level") and §5.4 ("Operating point itself is locally stable
(σ_μ at 0.86 = 0.670% vs 0.83 = 0.672%, < 0.5% drift)"). This is the
right physics: the 9.14% wide-scan failure is a property of the scan
endpoints (where stat noise grows), not of the operating point.

**Per orchestrator note in `experiment_log.md` (commit 57c8537),** this
is NOT a Phase 1 regression — STRATEGY §7.3 was ambiguous about the
scan range, and Phase 4a will resolve via explicit [D]-label revision.
The artifact's framing is consistent with this: it does not silently
relax the gate, it does not claim PASS where it does not pass, and it
binds Phase 4a to either revise [D] or supersede via 2-region fit.

**Section 3 verdict: HONEST.** The artifact reports the failure
truthfully and lifts it forward in a binding way. Not a Cat A
regression trigger.

## Section 4 — New findings (sweep)

The fixer added 6 commits between v1 and v2. Sweeping for new issues:

### Cat B — must fix before PASS

**N1 — STALE CAPTION on P07 (§8 figures table, line 530).**
The §8 figures-table caption for P07 reads: *"Relative variation across
scan = 9.14% < 10% pass criterion."* This is **factually wrong** in the
v2 artifact:
- The pass criterion is now 5% (STRATEGY §7.3), not 10% — that's the
  whole point of fixer iter1 B2.
- The verdict is FAIL, not PASS — every other location in the artifact
  (§1 summary, §5.2, §5.4, §11, JSON) says FAIL.
- Reading P07's caption alone, a reviewer would conclude the scan
  passes. This contradicts §1 / §5.2 / §5.4.

This is a self-inconsistency of the same type as iter-1 A2 (table out
of sync with JSON), but in a caption rather than a table. Cat B because
the §8 figures table is the AN-rendering source and a future Phase 4a
note writer reading it will get the wrong story.

**Fix:** rewrite line 530 to "Relative variation across scan = 9.14%
> 5% binding pass criterion (STRATEGY §7.3) — FAILS the gate; local
stability at the 0.86 operating point < 0.5%; lifted to Phase 4a
§10.1." Or equivalent.

**N2 — STALE CAPTION on P08 (§8 figures table, line 531).**
The §8 figures-table caption for P08 reads: *"μ̂ = 1.0045 ± 0.0067,
pull = 0.68σ."* This is the **v1 numbers**, before B6 was fixed. The
JSON, the §1 summary table, the §5.1 result table, the §11 self-check,
the change log §12.fixer-iter1, and the actual P08 PNG all carry the
corrected v2 numbers (μ̂ = 1.0046 ± 0.0084, pull = 0.55σ). Only this
one caption was missed. Verified: P08 PNG renders "μ̂ = 1.0046 ±
0.0084, pull = 0.55σ" — the caption directly contradicts the figure
it captions. This is the **v1 closure pull fossil**, identical mode
to the §5.2 v1 stability table that triggered iter-1 A2.

**Fix:** rewrite line 531 to use μ̂ = 1.0046 ± 0.0084, pull = 0.55σ
(corrected half-stat variance), to match the JSON, §1, §5.1, §11, and
the actual figure.

### Cat C — suggestions

**N3 — `discrimination_pass` flag in `bdt_input_quality_gate.json` is
internally inconsistent with the §3.4 verdict.** The JSON
`all_pass_discrimination: false` (only acoplan, acolin, muon2_p reach
the AUC ≥ 0.55 threshold). The §3.4 prose correctly explains why this
is fine ("Single-input AUC understates the joint-feature discrimination
of the 9-input BDT") and the decision to use all 9 features is
defensible by parity-table commitment. **However**, the JSON's
`all_pass_discrimination` field is set as a boolean gate (false), yet
the artifact's "Decision" column reads `use` for every row. A future
Phase-4a reviewer reading the JSON alone would see `pass: false` and
conclude the input set fails the gate. Cosmetic — the prose explains
it — but the JSON could include a `decision_rationale` field
("low single-feature AUC compensated by joint discrimination; KS-p
≪ 0.01 confirms shape difference") to remove the apparent
contradiction. Not blocking.

**N4 — `rel_variation_local: 0.09167` in `stability_scan.json` is
labelled "local idx_op±1 window" but spans thresholds 0.66/0.83/0.95.**
The window is 3-of-4 scan points, not "local around the 0.86
operating point" (which would be 0.83 and adjacent). The §5.2 prose
("Sub-scan rel-var across {0.50, 0.66, 0.83} alone is ... 5.3%")
correctly identifies the truly-local sub-scan, and the prose
("σ_μ at 0.86 is 0.670%, the closest scan point 0.83 gives 0.672%")
does the right physics. **However**, the JSON field name is
ambiguous — `rel_variation_local` here means "drop the lowest scan
point" not "scan points within ±0.05 of WP". Cosmetic. Not blocking.

**N5 — `experiment_log.md` line 487 wraps "ambiguous, not wrong" —
which is exactly the right framing — but the orchestrator note is
appended without timestamp/session header in the same date.** Not
a content issue; the note is the right note. The session log
naming (no time portion) is mildly inconvenient for a future audit.
Cosmetic.

### No new Cat A findings.

The fixer iter1 commits did not introduce uncited claims, did not
diverge from STRATEGY/COMMITMENTS [D]-labels, did not break headline
numbers, and did not introduce new figures of physics-question
quality. Only two stale captions were missed in §8 (N1, N2 — Cat B)
and two cosmetic JSON-text mismatches (N3, N4).

## Section 5 — Headline result invariance

| Quantity | v1 | v2 | Match? |
|----------|---:|---:|--------|
| σ_ZH/ZH (Approach B, BDT, Asimov) | 0.670% | 0.670% (JSON `0.6703556`) | YES |
| σ_ZH/ZH (Approach A, cut-based) | 1.535% | 1.535% (JSON `1.5348`) | YES |
| BDT test AUC | 0.9663 | 0.9663 (JSON `0.96632`) | YES |
| Operating point | 0.86 | 0.86 | YES |
| Closure-test pull | 0.68σ | **0.55σ** (B6 fix) | EXPECTED change |
| Stability rel-var | 9.14% | 9.14% (number unchanged; gate revised) | YES |

The headline result σ_ZH/ZH = 0.670% is invariant; the Phase 4a entry
condition is preserved. The closure pull moves from 0.68σ → 0.55σ as
the direct consequence of B6 (variance correction); both pass the
binding |pull| < 2 criterion.

## Section 6 — Verdict

**RESIDUAL — 0 Cat A, 2 Cat B (N1, N2 — both stale §8 captions),
3 Cat C.**

**All 2 iter-1 Cat A items are fully resolved** (A1 N-1 plots,
A2 stability table). **All 6 iter-1 Cat B items are fully resolved**
(B1 chi²/ndf, B2 5% gate honest FAIL, B3 input quality gate, B4 WW
noise correction, B5 [D2] MC un-boost open item, B6 closure variance).
The stability-gate failure is reported honestly throughout the
artifact and the experiment log; it is correctly lifted to Phase 4a
as an open item with a binding [D]-label revision plan.

**The 2 new Cat B findings are both stale captions in the §8 figures
table** — the same failure mode as iter-1 A2 (text-vs-data
inconsistency), localised to the AN-rendering source. Both are
trivial single-line fixes:
- Line 530: P07 caption "9.14% < 10% pass criterion" → "9.14% > 5%
  binding pass criterion → FAILS, see §5.2 / §10.1".
- Line 531: P08 caption "μ̂ = 1.0045 ± 0.0067, pull = 0.68σ" →
  "μ̂ = 1.0046 ± 0.0084, pull = 0.55σ" (matching the JSON, §1, §5.1,
  §11, and the actual P08 figure).

These two fixes do not require re-running any script and do not
affect any number in the analysis. After the §8 caption fixes are
applied (and a quick spot-check that §1, §5.1, §5.2, §5.4, §11 remain
consistent), the artifact can advance to Phase 4a.

**Iteration-limit note:** This is iter-2 of 1-bot review (warn at 2,
escalate after 3 per `methodology/06-review.md`). The remaining
findings are caption-only, not physics. If the §8 captions are fixed
and re-presented, the next round should be a quick verification, not
a full re-review.

**Recommendation:** apply the two §8 caption fixes inline (no new
review iteration), then PASS to Phase 4a.

---

## Appendix — files audited (iter-2)

- `phase3_selection/outputs/SELECTION.md` (read in full, 765 lines)
- `phase3_selection/outputs/stability_scan.json`
- `phase3_selection/outputs/closure_test.json`
- `phase3_selection/outputs/bdt_input_quality_gate.json`
- `phase3_selection/outputs/approach_comparison.json`
- `phase3_selection/src/histmaker_cld.py` (N-1 histogram emission)
- `phase3_selection/src/histmaker_delphes.py` (N-1 histogram emission)
- `phase3_selection/src/plots_all.py` (N-1 plotter, FEATURE_LABEL,
  CUTFLOW_LABEL_MAP, mpl_magic, EXP_KW)
- `phase3_selection/src/stability_scan.py` (chi²/ndf addition, 5% gate)
- `phase3_selection/src/closure_test.py` (variance correction)
- `phase3_selection/src/bdt_quality_gate.py` (new)
- `experiment_log.md` (Phase 3 fixer + orchestrator note)
- 12 PNGs in `phase3_selection/outputs/figures/` (md5 distinctness +
  visual inspection of P01, P06, P07, P08, P09a/b/c, P10)
- v1 review: `review/critical/SELECTION_v1_CRITICAL_REVIEW.md`
- v1 plot validation: `review/validation/SELECTION_PLOT_VALIDATION.md`
- Fixer log: `phase3_selection/logs/fixer_iter1_20260428T072314Z.md`
