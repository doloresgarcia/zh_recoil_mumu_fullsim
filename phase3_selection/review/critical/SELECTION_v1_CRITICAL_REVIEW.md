# Phase 3 — Critical Review of `SELECTION.md` v1

**Reviewer:** critical (1-bot tier; runs in parallel with plot-validator)
**Session:** `critical_phase3_2026-04-28`
**Artifact:** `phase3_selection/outputs/SELECTION.md`
**Plan:** `phase3_selection/outputs/plan.md`
**Source code:** `phase3_selection/src/{histmaker_cld.py, histmaker_delphes.py, zh_recoil_helpers.h, build_training_tree.py, train_bdt.py, train_nn.py, approach_comparison.py, stability_scan.py, closure_test.py, cutflow.py, plots_all.py}`
**Numerical artifacts:** `outputs/{cutflow_full.json, bdt_metadata.json, nn_metadata.json, approach_comparison.json, stability_scan.json, closure_test.json}`

The artifact is structurally complete (12 sections, 12 figures, 6 JSON results,
2 histmakers) and the headline σ(ZH)/ZH = 0.670% is plausibly close to the
[Li2025] target of 0.68%. Most binding [D] commitments are honoured. **However,
review surfaced one Cat A and several Cat B issues that should be resolved
before advancing to Phase 4a.** The most consequential is that the so-called
"N-1" plots for `m_μμ` and `p_Z` are not N-1 plots at all — the histograms
are filled after both cuts have already been applied — so two of the six
selection cuts are not actually motivated by a plot, in violation of the
mandatory Phase 3 requirement. A second concern is a numerical
self-consistency mismatch in §5.2 between the SELECTION text and
`stability_scan.json` (thresholds 0.50 and 0.66). Convention §3 of
`extraction.md` requires chi²/ndf alongside σ_μ in the stability scan;
neither the JSON nor the artifact reports it.

## Section 1 — Binding-decision verification ([D2]–[D6])

| [D] | Implementation file:line | Verified? | Evidence |
|-----|--------------------------|-----------|----------|
| [D2] crossing-angle un-boost on PFOs, sign **+0.015** | `histmaker_cld.py:111-115` calls `zh_recoil::unboost_crossing_angle(PandoraPFOs, 0.015f)`; helper math at `zh_recoil_helpers.h:192-204` (`E' = ch·E − sh·px`, `px' = ch·px − sh·E`). Phase 2 m_recoil mode 125.25 GeV, σ_core 0.69 GeV at +0.015 vs 2.04 GeV at −0.015 (`experiment_log.md:280-293`). | **YES (PFOs only)** | Sign is **positive** as required. **Caveat:** the [D2] commitment also asks for `unBoostCrossingAngleMC(MCParticles, +0.015f)`. The CLD histmaker does **not** call un-boost on MCParticles (only on PFOs). The artifact §7 row "MC association" notes this is "not used here (Phase 4a bias test will)". Acceptable Phase-3 deferral since MCParticles are unused here, but **must be wired in at Phase 4a** for any bias test. (Cat C — note-only.) |
| [D3] muon p-sort **after** χ² resonance builder | `histmaker_cld.py:145` and `histmaker_delphes.py:141`: `df_pair.Define("pair", "zh_recoil::p_sort_pair(pair_pre)")` immediately after `chi2_best_pair`. Helper at `zh_recoil_helpers.h:40-46` swaps `out[0]/out[1]` if `p_of(out[0]) < p_of(out[1])`. Per-muon variables (lines 173-181 / 165-173) are computed **post-sort** on `pair[0]`/`pair[1]`. | **YES** | The order is correct: `chi2_best_pair → p_sort_pair → muon1_p, muon2_p, etc.` Phase 2 reported a leading-vs-sub-leading momentum gap consistent with the pitfall fix. |
| [D4] muon scale **1×10⁻⁵** | Searched `phase3_selection/src/` for `1e-5`, `1e-3`, `MUON_SCALE_REL`. Hit only at `train_bdt.py:94` (a comment about XGBoost's min_child_weight, unrelated to muon momentum scale). | **N/A at Phase 3 (deferred)** | [D4] is a Phase-4a NP prior, not a Phase-3 deliverable. Plan §1 row [D4] explicitly defers ("Phase 4a — referenced here as the prior"). Artifact §7 row "Muon momentum scale prior" repeats the deferral. Acceptable. |
| [D5] LUMI **1.08×10⁷ pb⁻¹** | `histmaker_cld.py:81` `intLumi = 1.08e7`; `histmaker_delphes.py:83` `intLumi = 1.08e7`; `cutflow_full.json` `"intLumi": 10800000.0` per row. | **YES** | Hard-coded design value. Not back-calculated from N_events. Convention §6.4 "Circular luminosity" pitfall avoided. |
| [D6] cos(θ_miss) **NOT** in BDT | `train_bdt.py:47-51` `BDT_INPUTS = ["m_mumu", "p_Z", "theta_ll", "muon1_p", "muon1_theta", "muon2_p", "muon2_theta", "acoplan", "acolin"]` — 9 inputs, no `cthetam`. `histmaker_*.py:182/173` compute `cthetam` and snapshot it but never select on it. | **YES** | Artifact §3.3 BDT-input table matches the code line-by-line. cos(θ_miss) is computed for diagnostics only as required. |

**Finding 1.1 (Cat C, deferred to Phase 4a):** [D2] MC un-boost not applied to
`MCParticles` at Phase 3. Acceptable here because MC truth association is not
used in the histmaker, but must be wired in for the Phase-4a bias test
([D9]). Add to §10 "Open issues for Phase 4a" of the SELECTION artifact (it
is currently absent there).

## Section 2 — Closure / operating-point / selection-comparison results

### 2.1 Closure test (binding, [B9] / extraction.md §1)

| Quantity | JSON value | Artifact value | Match? |
|----------|-----------:|---------------:|--------|
| Operating point | 0.86 | 0.86 | YES |
| S_A_total | 41,690.7 | (matched in Fig P08) | YES |
| S_B_total | 41,896.7 | (matched in Fig P08) | YES |
| B_total | 44,308.1 | 44,308 | YES |
| μ_hat | 1.00454 | 1.0045 | YES |
| σ_μ | 0.006715 | 0.0067 | YES |
| pull | 0.6767 | 0.677 / 0.68 | YES |
| pass criterion | \|pull\| < 2 | \|pull\| < 2 | YES |

Pull = 0.68σ < 2σ → PASS as reported. **Closure-test alarm bands**
(`phase3_selection/CLAUDE.md`):
- chi²/ndf < 0.1 → Cat A (suspiciously good): N/A — chi²/ndf is **not
  reported** at all (see Cat B finding below).
- chi²/ndf > 3 or any pull > 5σ: pull = 0.68σ is far below the threshold.
- "passes:false in JSON while artifact says pass": JSON `"pass": true`,
  artifact says PASS. Consistent.

**Subtle methodological check.** The closure splits CLD signal MC 50/50; both
halves are weighted ×2 to reach the full-luminosity rate (`closure_test.py:73-75`).
Templates use `S_A + B` as the variance proxy; pseudo-data is `S_B + B`. Since
S_A and S_B are independent draws from disjoint signal halves, the mean-shift
test (μ̂ − 1) is genuinely non-tautological for the signal POI. The full
backgrounds enter both template and pseudo-data identically — but the fit
floats only μ (B is fixed), so this is consistent with the
`extraction.md` §6.4 closure pitfall framing (the test must be capable of
failing). **Caveat:** the variance approximation `var(D_b) ≈ S_A + B` slightly
inflates σ_μ relative to the true two-half stat noise (S_B has its own
half-stat variance), so the reported pull (0.68σ) is conservatively shallow,
not over-stated. Acceptable. (Cat C — methodological footnote.)

### 2.2 Operating-point stability scan (binding, extraction.md §3)

| Threshold | SELECTION.md (S, B, σ_μ%) | stability_scan.json (S, B, σ_μ%) | Match? |
|---:|---:|---:|---|
| 0.50 | 47,786 / 100,019 / 0.714% | **52,084 / 155,154 / 0.7083%** | **NO** |
| 0.66 | 46,140 / 71,069 / 0.668% | **49,245 / 102,987 / 0.6929%** | **NO** |
| 0.83 | 43,583 / 52,216 / 0.672% | 43,583 / 52,216 / 0.6718% | YES |
| 0.95 | 28,124 / 16,293 / 0.736% | 28,124 / 16,293 / 0.7360% | YES |

**Finding 2.2.1 (Cat A — numerical self-consistency violation):** The
SELECTION.md table for thresholds **0.50 and 0.66 does not match
`stability_scan.json`**. The yields and σ_μ for those two rows are
inconsistent with the JSON output of `stability_scan.py`. Two rows match
exactly (0.83, 0.95) and two do not (0.50, 0.66) — this is the typical
signature of a partial copy/edit during artifact authoring. The reader who
trusts the SELECTION.md table will get different numbers than the reader
who runs the script. The relative variation (max − min)/mean = 9.14% from
the JSON; using SELECTION's numbers gives 9.7% — a different value
(also < 10%, so the pass verdict is unchanged, but the table itself is
incorrect). **Fix:** regenerate the SELECTION.md table from
`stability_scan.json` in a single script.

**Finding 2.2.2 (Cat B — convention violation):** `conventions/extraction.md`
§3 explicitly requires: *"The stability scan must include fit quality. Report
chi²/ndf (or equivalent GoF metric) at each scan point alongside the extracted
value."* Neither `stability_scan.json` nor the artifact reports chi²/ndf.
The `stability_scan.py` source comment (lines 8-14) acknowledges the gap
("chi² from Asimov fit ... is identically zero by construction; we instead
compute chi² of the m_recoil shape fit on the fitted templates as the data
— ... but [we don't] report a fit GoF metric"). For an Asimov fit at the
nominal operating point chi² is zero by construction, but the *cross-check*
required by the convention is the chi² of the fit at the scan-displaced
operating point (the model has shifted, so the residual is nontrivial when
fitted against the nominal Asimov). Add a chi²/ndf column to the scan and
re-publish.

**Finding 2.2.3 (Cat B — pass criterion under-motivated):** The artifact's
"rel_var < 0.10" criterion is loose. `STRATEGY.md` §7.3 referenced in
`stability_scan.py:88-89` mentions a tighter ~5% threshold. With the
actual rel_var of 9.14%, the pass margin against 10% is small — and against
5% it would fail. The artifact should justify why 10% is the operative
threshold (and not the strategy's 5%).

### 2.3 Selection-comparison results (Approach A vs B)

| Approach | Method | σ(ZH)/ZH (Asimov, stat-only) | Source |
|----------|--------|------------------------------:|--------|
| A — cut-based | 1-bin counting on m_recoil ∈ [120, 140] | 1.535% | `approach_comparison.json:7` |
| B — BDT (selected) | 50-bin shape fit on [100, 150] @ thr 0.86 | 0.670% | `approach_comparison.json:14` |

Both approaches use the same 1-region pre-fit setup (same m_recoil binning
range; A integrates a 20-GeV slice, B fits the full 50-bin shape with one
BDT cut at 0.86). Selection rule (AUC ≥ 0.90 AND σ_B ≤ 0.9·σ_A): AUC = 0.9663
and σ_B/σ_A = 0.670/1.535 = 0.437 → both criteria satisfied. **Selected
approach: BDT.** Verified.

The artifact and JSON values match (1.5348% and 0.6704% in JSON; 1.535%
and 0.670% in artifact). OK.

## Section 3 — Cutflow cross-check vs FCC report Tbl 3 p. 19

I read FCC report p. 19 (muon final state column).  Row "120 < m_recoil < 140
GeV" (no cosθ_miss, matching [D6]) — independently transcribed from the PDF:

| Process | FCC Tbl 3 (p. 19, no cosθ_miss row) | Artifact "FCC ref" | This analysis | Ratio reported |
|---------|------------------------------------:|------------------:|--------------:|--------------:|
| ZH      | 5.31×10⁴                             | 53,100            | 53,758        | 1.012 |
| WW      | 4.66×10⁴                             | 46,600            | 46,066        | 0.989 |
| ZZ      | 4.15×10⁴                             | 41,500            | 41,499        | 1.000 |
| Z/γ*    | 4.00×10⁵                             | 400,000           | 385,339       | 0.963 |
| Rare    | 1.43×10⁵                             | 143,000           | 154,090       | 1.078 |

All five components agree at < 8% with the FCC reference. Verified.

**Cutflow monotonicity** verified row-by-row from `cutflow_full.json`:
each per-process cutflow array is non-increasing (ZH: 73,054 → 69,493 →
69,329 → 55,661 → 55,284 → 53,758; WW: 1.78×10⁸ → 2.31×10⁶ → 2.20×10⁶ →
1.57×10⁵ → 9.24×10⁴ → 4.61×10⁴; etc.). PASS.

**Note (Cat C):** The FCC reference cutflow has 7 rows (incl. an
"≥1ℓ± + ISO" isolation step and a `|cosθ_miss| < 0.98` step). This
analysis omits both — isolation is deferred (artifact §3.1) and cosθ_miss
is excluded by [D6]. The fact that the 5-row cutflow agrees with FCC's
7-row cutflow at < 8% indicates the χ² OS-pair rejection compensates for
the missing isolation cut. The artifact's reasoning is sound; document
the per-row correspondence in §4.2 of the artifact (currently the table
only shows the final m_recoil row, not the upstream rows).

## Section 4 — BDT input audit

| Check | Result | Evidence |
|-------|--------|----------|
| BDT inputs do NOT include cos(θ_miss) | YES | `train_bdt.py:47-51` lists 9 inputs; `cthetam` absent. `bdt_metadata.json:37-46` reports the 9 inputs. |
| Inputs match parity-table commitment | YES | The 9 inputs (m_μμ, p_Z, θ_ℓℓ, muon1_p, muon1_θ, muon2_p, muon2_θ, acoplan, acolin) match STRATEGY §6.3 / FCC report Tbl 8. |
| Train/test split present, fixed seed | YES | `build_training_tree.py:59` `SEED = 42`; per-event `split` column. `train_bdt.py:67` `random_state=42`. |
| Train AUC vs test AUC compatible | 0.9759 train vs 0.9663 test, |Δ| = 0.0096 — not overtrained. | `bdt_metadata.json:20-21` |
| Alternative-architecture cross-check | YES — sklearn MLPClassifier (3×64), AUC 0.9671 | `train_nn.py`; `nn_metadata.json` |
| Train/test ROC overlay figure exists | YES — Fig P05 plots both ROCs | `plots_all.py:171-201` |
| Train/test BDT-score overlay figure exists | YES — Fig P04 (signal/bg × train/test, normalized) | `plots_all.py:135-168` |
| Hyperparameters fixed before training | YES — `train_bdt.py:54-67` HPARAMS dict, no posterior re-tuning | matches FCC Tbl 9 |
| AUC vs paper reference | Test AUC 0.9663 vs paper 0.95 ([Li2025] §5.1) — within +1.7 pp absolute. | Plausible: paper uses Delphes signal + Delphes BG; this analysis uses CLD signal (which has marginally tighter resolution and richer kinematic structure for the BDT to exploit), so a slightly higher AUC is expected. **Not** indicative of target leakage. |
| Target leakage check | No leakage suspected | The 9 inputs are all kinematic; signal-vs-background is decided by m_μμ, p_Z, the per-muon momenta and angles, plus acoplanarity/acolinearity — nothing derived from the truth label. |

**Finding 4.1 (Cat B — input variable quality gate not produced):**
`methodology/03-phases.md` Phase 3 "Input variable quality gate (MVA
analyses)" requires **a variable survey table for all candidate input
features** with a discrimination check AND a modelling check (data/MC
χ²/ndf), with a decision per variable. The artifact gives the BDT input
list (§3.3) and feature importance (§3.3), but **does not produce the
required quality-gate table**. Phase 2 §5.5 quotes AUC separations per
variable, which addresses the discrimination side; the modelling side
(generator-vs-detector or Delphes-vs-CLD chi²/ndf per input) is not in the
artifact. For an MC-only study without data the modelling check is
typically a Delphes-vs-CLD comparison of each input on the signal sample
(or a generator-variant comparison). Since CLD background samples don't
exist ([A1]), the strict modelling check cannot be performed for the
BG inputs, but it COULD be performed on the signal alone (Delphes signal
sample exists per [A2]). Either produce the comparison table or document
why it cannot be produced — the current silence is Cat B.

**Finding 4.2 (Cat C — feature importance ordering inconsistency):** The
artifact §3.3 says the top 5 features in importance order are p_Z (0.275),
acoplanarity (0.273), theta_ll (0.154), acolinearity (0.082), muon1_p
(0.079). `bdt_metadata.json:27-35` confirms this. OK — verified.

## Section 5 — Findings (with show-your-work evidence)

### Cat A — must resolve before PASS

**Finding A.1 — N-1 plots P09a (m_μμ) and P09b (p_Z) are not actually N-1 plots.**
`plots_all.py:290-303` calls `plot_observable_stack(hist_name, ...)` to produce
the "N-1" plots, reading the histograms named `m_mumu`, `p_Z`, `m_recoil` from
the per-process ROOT files. **These histograms are filled from `df_pz`** —
the dataframe **after** the m_μμ AND p_Z cuts have already been applied in
`histmaker_cld.py:166-196` and `histmaker_delphes.py:160-188`. As a result:

- P09a "N-1 m_μμ" shows m_μμ filled only with events that pass m_μμ ∈
  [86, 96] AND p_Z ∈ [20, 70]. The plot is identical to P02 (the
  preselection stack). **Empty bins outside [86, 96]** carry no
  information, so the cut window cannot be motivated by the plot.
- P09b "N-1 p_Z" shows p_Z filled only with events that pass p_Z ∈
  [20, 70] AND m_μμ ∈ [86, 96]. The plot is identical to P03. **Empty
  bins outside [20, 70]** make the cut window unmotivated.
- P09c "N-1 m_recoil" IS a true N-1 plot (the m_recoil cut is applied
  AFTER the histogram is filled, line 199-205 in histmaker_cld.py).

PNG hash check confirms: `md5sum P01_m_recoil_stack.png P09c_n_minus_1_m_recoil.png`
gives **identical** hashes (`8b93bb587847496136e7a3302ba5548a`); same for
P02 ↔ P09a (`c9dcc69083146391db91e2bc7da0d1fc`) and P03 ↔ P09b (different
hashes for PDFs because of timestamps but the plot content is the same call).
The N-1 plots are byte-for-byte copies of the corresponding stack plots.

`methodology/03-phases.md` Phase 3 "Selection" hard requirement: *"Every
cut must be motivated by a plot. N-1 distributions preferred."* This
requirement is not met for the m_μμ and p_Z cuts. Both cuts are
load-bearing — m_μμ rejects ~85% of WW and Z/γ* tail; p_Z rejects ~94%
of Z/γ* — so leaving them unmotivated by a plot is not a cosmetic
issue.

**Fix:** in `histmaker_*.py`, emit a SECOND histogram for `m_mumu` filled
on `df_pair` (post-OS-pair, pre-m_μμ-cut) with range say [60, 120], and
likewise for `p_Z` filled on `df_mll` (post-m_μμ, pre-p_Z) with range
[0, 80]. Re-plot P09a/P09b from these new histograms. Verify visually
that distributions extend across the full range and the cut window is
motivated by signal-vs-background separation outside the window.

**Finding A.2 — Numerical self-consistency violation in §5.2 stability table.**
SELECTION.md §5.2 reports yields and σ_μ for thresholds 0.50 and 0.66 that
do **not** match `stability_scan.json`. See §2.2 above for the full table.
Two rows match (0.83, 0.95), two do not (0.50, 0.66). Fix: regenerate the
table programmatically from the JSON.

### Cat B — should fix before PASS

**Finding B.1 — chi²/ndf not reported for stability scan.**
`conventions/extraction.md` §3 third validation check explicitly states:
*"The stability scan must include fit quality. Report chi²/ndf ... at each
scan point ..."*. Neither `stability_scan.json` nor the artifact §5.2
includes chi²/ndf. The pass criterion in the artifact is rel_var(σ_μ)<10%;
the convention asks for a joint criterion (precision AND GoF). Fix: add
chi²/ndf to `stability_scan.py` (e.g., compute chi² of the half-A vs
nominal-Asimov m_recoil shape at each threshold) and re-publish JSON +
table.

**Finding B.2 — Stability-scan pass criterion looser than STRATEGY §7.3.**
The artifact uses 10% relative variation; STRATEGY §7.3 (referenced in
`stability_scan.py:88-89`) mentions ~5%. Justify why 10% is the operative
threshold or tighten the gate.

**Finding B.3 — Input-variable quality gate table missing.**
Per `methodology/03-phases.md` Phase 3 "Input variable quality gate (MVA
analyses)", the artifact must include a variable survey table covering
discrimination AND modelling (data/MC chi²/ndf or its FCC-ee analogue,
e.g., Delphes-vs-CLD chi² on the signal). Neither table exists. Either
produce the modelling-side comparison on the signal (Delphes signal vs
CLD signal exist) or document explicitly why this is infeasible at
Phase 3 (e.g., "Delphes-IDEA signal sample available at the same
generator level — defer the comparison to Phase 4a [D9] bias test").

**Finding B.4 — WW per-bin template stat noise understated.**
Artifact §2.3 claims "the per-bin template stat noise is ≲ 3% per bin
at fraction 0.02". For WW at fraction **0.005** (not 0.02), at the
m_recoil cut the yield is 46,066 with scale = 16.4385 × 1.08e7 / 1.9e6
≈ 93.4 per event → ~493 raw events spread over the 50 m_recoil bins → ~10
events per bin → ~32% per-bin stat noise (NOT 3%). The 1% per-process
Gaussian norm prior at Phase 4a does not absorb shape-level fluctuations
at the 30% per-bin level — this could create spurious m_recoil features
in the BG template. Either bump the WW fraction (recommended:
fraction → 0.05 gives ~10× more events, ~10% per-bin noise), or add
shape NPs for WW (per-bin), or add an MC stat term to each bin in the
likelihood (the Barlow-Beeston "lite" trick that pyhf supports natively).

**Finding B.5 — "Open issues for Phase 4a" missing the [D2] MC un-boost wiring.**
Artifact §10 lists 4 open Phase-4a items (2-region fit, isolation, WW residual,
muon scale NP). It does **not** list the MC-particle un-boost wiring
required for the [D9] bias test. Add it.

**Finding B.6 — Closure-test variance approximation inflates σ_μ slightly.**
`closure_test.py:85` uses `(S_A + B)` as the variance proxy in the chi²
denominator, where S_A = (half-A signal × 2). The true Poisson variance of
the half-A template is `Var(S_A) = N_A·(weight)²·2² ≈ S_A·weight·2` (where
weight is the per-event scale factor). The half-A weighting × 2 means the
variance is **double** what Poisson on S_A alone would give. The reported
σ_μ is therefore ~√2 too LARGE → the pull (0.68σ) is conservatively
shallow. The conclusion ("PASS") is unaffected, but the closure test
doesn't actually test what the artifact claims. Add a footnote
acknowledging the variance-inflation factor, or correct the variance
formula.

### Cat C — suggestions, no re-review required

**Finding C.1 — Add per-row FCC-Tbl-3 cross-check in §4.2.** Currently only
the post-recoil row is compared. Add the `>=2 muons` and `OS pair` and
`m_μμ` rows for visibility.

**Finding C.2 — [D2] MC un-boost note.** Acknowledge in §2.1 that the
unboost is currently applied only to PandoraPFOs (not MCParticles); add
to §10 open items.

**Finding C.3 — Add a sentence to §5.1 closure-test description noting
that the (S_A + B) variance approximation is conservative.** (See B.6.)

**Finding C.4 — `sigma_pct` in JSON is `100*sigma_mu`, but SELECTION's
table column is "σ_μ/μ" with values like "0.00714 (0.714%)".** The display
mixes σ_μ and σ_μ% (the % column is `100*sigma_mu`, not `sigma_mu/mu`
since μ_truth = 1). Cosmetic but improves clarity.

**Finding C.5 — Caption length on P05 (ROC).** The caption mentions
NN cross-check AUC = 0.9671 but does not specify the input set is
identical (same 9 features, same train/test split, same seed). Add for
clarity.

## Section 6 — Verdict

**RESIDUAL — 2 Cat A, 6 Cat B, 5 Cat C.**

The analysis is structurally sound and the headline σ(ZH)/ZH = 0.670%
result reproduces the reference 0.68% within 1.5%. The pass criteria
(closure pull < 2σ, stability rel-var < 10%) are met as reported. All
binding [D2]–[D6] commitments are honoured (with [D2] MC un-boost
deferral noted). However, two findings (the trivial "N-1" plots for
m_μμ and p_Z, and the §5.2 numerical self-consistency violation) are
Cat A and must be resolved before advancing to Phase 4a. The Cat B
findings (chi²/ndf in stability scan, input-variable quality gate,
WW template stat noise, etc.) should be addressed in the same pass.

**Required actions before the artifact can be re-validated:**

1. Fix the m_μμ and p_Z N-1 histograms in `histmaker_*.py` (emit pre-cut
   versions on `df_pair` and `df_mll` respectively); regenerate P09a/P09b.
2. Regenerate the §5.2 stability table from `stability_scan.json` (or
   re-run `stability_scan.py` and copy the output verbatim).
3. Add chi²/ndf to the stability scan output and to the §5.2 table.
4. Produce the input-variable quality-gate table or a documented
   infeasibility statement.
5. Either bump the WW fraction or add shape NPs / Barlow-Beeston for WW.
6. Add [D2] MC un-boost wiring to §10 as an Open Phase-4a item.

After fix + 1-bot re-review (critical only), proceed to Phase 4a.

## Appendix — files audited

- `phase3_selection/outputs/SELECTION.md` (read in full)
- `phase3_selection/outputs/plan.md` (read in full)
- `phase3_selection/src/histmaker_cld.py` (read in full, lines 1-226)
- `phase3_selection/src/histmaker_delphes.py` (read in full, lines 1-211)
- `phase3_selection/src/zh_recoil_helpers.h` (read in full, lines 1-236)
- `phase3_selection/src/train_bdt.py` (read in full, lines 1-188)
- `phase3_selection/src/train_nn.py` (read in full, lines 1-114)
- `phase3_selection/src/closure_test.py` (read in full, lines 1-120)
- `phase3_selection/src/approach_comparison.py` (read in full, lines 1-150)
- `phase3_selection/src/stability_scan.py` (read in full, lines 1-110)
- `phase3_selection/src/cutflow.py` (read lines 1-130)
- `phase3_selection/src/build_training_tree.py` (read in full, lines 1-157)
- `phase3_selection/src/plots_all.py` (read in full, lines 1-336)
- `phase3_selection/outputs/{cutflow_full,bdt_metadata,nn_metadata,approach_comparison,stability_scan,closure_test}.json`
- `experiment_log.md` (Phase 3 entries)
- `STRATEGY.md`, `COMMITMENTS.md`, `phase3_selection/CLAUDE.md`,
  `methodology/03-phases.md` Phase 3, `conventions/extraction.md`
- `papers/ZH_mass_x_sec_Final_Report_2025.pdf` p. 19 (Tbl 3 muon column,
  read directly from PDF)
- 12 figures in `phase3_selection/outputs/figures/` (PNG hashes verified)
