# Phase 2 Plot Validation — EXPLORATION

**Reviewer:** plot_validator (opus, 1M)
**Session:** 2026-04-28T08:10
**Artifact under review:** `phase2_exploration/outputs/EXPLORATION.md` + 14 figures + 8 plotting scripts.
**Lint command:** `pixi run lint-plots` → exit 0, 0 violations across 8 files.

## Section 1 — Code lint results

Project linter (`conventions/lint_plots.py`) was rerun: **0 violations / 8 files**. Independent grep of each script confirms:

| Script | Banned-pattern grep | Verdict |
|---|---|---|
| `read_procdict.py` | non-plotting | PASS (no plotting code) |
| `schema_survey.py` | non-plotting | PASS |
| `make_variables_cld.py` | non-plotting | PASS |
| `make_variables_delphes.py` | non-plotting | PASS |
| `cutflow.py` | non-plotting | PASS |
| `rank_variables.py` | non-plotting | PASS |
| `pdf_build_test.py` | non-plotting | PASS |
| `plot_all.py` | see below | **PASS at the lint level**, but contains the derived-quantity error-bar pattern that the linter heuristic missed (see Visual Section). |

### `plot_all.py` — manual checklist

| Check | Result |
|---|---|
| `mh.style.use("CMS")` | PRESENT (line 27) |
| `figsize=(10, 10)` everywhere | PRESENT (every `plt.subplots`) |
| No `ax.set_title(` | NONE |
| No absolute `fontsize=N` | NONE (only `'x-small'`) |
| `bbox_inches="tight"` | PRESENT in `save()` |
| Both PDF + PNG saved | PRESENT in `save()` |
| `plt.close()` after save | PRESENT in `save()` |
| `mh.label.exp_label(...)` per figure | PRESENT for F01-F08, F10-F14; **MISSING on F09 second panel (Cat A — see Section 3)** |
| No `plt.colorbar(`, no `fig.colorbar(im, ax=...` | NONE |
| Ratio plot `sharex=True` + `hspace=0` | N/A (no ratio plots produced) |
| No `ax.step(`, `ax.bar(`, `ax.text(`, `ax.annotate(` | NONE |
| No `tight_layout()` | NONE |
| No bare `print()` (T201) | uses `logging` + `RichHandler` |
| `data=False` + `llabel=` combo | NONE — every `exp_label` uses `data=True` |
| `.view()[:] =` near `histtype="errorbar"` w/o `yerr=` | **PRESENT in `_normalise()` on lines 254-258 used by `_overlay()` (F10-F13). The default `mh.histplot` rendering style for a histogram with values < 1 falls back to errorbar style with sqrt(bin_content) errors. The lint heuristic only fires on the literal `histtype="errorbar"` token, which `_overlay` does not include — but the rendered figures show the trap is present (negative error bars on normalised distributions). Cat A — see Section 3.** |

## Section 2 — Visual inspection (every PNG)

### F01 `m_recoil_unboost_compare`

- READABILITY: PASS (legible; legend in upper-right with `n=` counts).
- OVERLAP: PASS (legend placed in genuinely empty region above peak).
- LABEL QUALITY: PASS (`m_recoil` rendered as `m_recoil` subscript via LaTeX; legend uses words "alpha plus 0.015" not raw code).
- LAYOUT: PASS (square; data fills plot area in 122-130 GeV).
- ERROR BARS: PASS (Poisson sqrt(N) on filled raw counts is correct).
- RENDERING: experiment label PRESENT; no "Axis 0" artifact.
- **Pitfall #1 specific check:** The +0.015 (red) curve is the tightest peak (~125.25 GeV, narrow); the blue (no-unboost) curve is similarly narrow but shifted; the orange (-0.015) curve is visibly broader and asymmetric. This satisfies the diagnostic intent but the text-description in EXPLORATION.md ("the −0.015 line should be visibly broader") is borderline — RMS on -0.015 is only marginally larger than on no-boost. Acceptable but flag (see Findings WARNING-1).

**Verdict: PASS with note.**

### F02 `psort_diagnostic_pre_post`

- READABILITY: **WARNING** — the rendered PNG is visibly compressed (legend area is shrunk; tick labels small). This is a `bbox_inches="tight"` consequence: with 4 long legend strings stacked, mplhep scales the legend, and then the tight-bbox crop produces a non-square output (the source figsize is 10x10 but the saved PNG aspect is ~1:1 only after the legend column gets pushed in).
- OVERLAP: borderline — the four legend entries sit in the upper-right above the leading-muon peak; on a 0.45\linewidth render in the AN this will be cramped but readable.
- LABEL QUALITY: PASS.
- LAYOUT: data fills well; pre/post p-sort separation visible (dashed vs solid).
- ERROR BARS: PASS.
- RENDERING: experiment label PRESENT.
- **Pitfall #2 specific check:** Dashed curves (input-list order) overlap to within Poisson noise — confirms scrambling. Solid curves (p-sorted) clearly separate at p ≈ 60 vs p ≈ 30 GeV. Diagnostic intent satisfied.

**Verdict: PASS with cosmetic warning.**

### F03 `m_recoil_signal`

- All checks PASS. Sharp peak at ~125 GeV; ISR tail to ~145 GeV. Square aspect, clean legend, error bars Poisson.

### F04 `m_mumu_signal`

- All checks PASS. Z peak inside [86,96] window. Square aspect. Legend in clear region.

### F05 `p_Z_signal`

- All checks PASS. Peak at p_Z ≈ 51 GeV (kinematic edge of two-body recoil), ISR tail toward 0. The note that "p_Z peaks near 60 GeV" in EXPLORATION.md §5.2 is inconsistent with the figure (peak at ~51 GeV) — flag as a text/figure discrepancy (Findings WARNING-2; non-blocking, AN text edit only).

### F06 `p_leading_signal`

- All checks PASS. Leading-muon peak in 55-70 GeV region.

### F07 `p_subleading_signal`

- All checks PASS. Sub-leading-muon broad distribution 25-50 GeV.

### F08 `cos_theta_miss_signal`

- All checks PASS. Distribution shows expected ZH topology (peaks at ±1 with valley at 0). Diagnostic-only status documented in caption.
- Y-axis units "Events / 0.04" — correct (cos θ_miss is dimensionless).

### F09 `gen_truth_signal` — **CATEGORY A**

- **RED FLAG-1: missing experiment label on second panel.** The figure is two stacked **independent** panels (top: m_mumu reco; bottom: m_recoil reco) with `sharex=False`. Per `appendix-plotting.md` "Labels on every independent axes" rule, both panels need `mh.label.exp_label(...)`. The bottom panel has none. This is a missing-experiment-label red flag (auto Cat A) for the bottom panel.
- **VIOLATION-1: stacked layout with `sharex=False` is not in the approved layout set.** The plotting standard mandates: single panel, ratio plot (sharex=True + hspace=0), or LaTeX-composed side-by-side `\includegraphics`. A two-panel matplotlib figure for two different observables (m_mumu and m_recoil) should be two separate `(10, 10)` figures composed in LaTeX. The current rendering also shows the top panel's x-axis label `m_μμ [GeV]` colliding with the bottom panel's top edge.
- **VIOLATION-2: spurious open-arrow markers** appear on the bottom panel x-axis at 120 and 140 GeV (x-axis overflow indicator from matplotlib because the bin edges sit exactly at x-limits). On a square 10x10 PDF this is visible noise; not in the approved render set.
- LABEL QUALITY: PASS.
- ERROR BARS: PASS (Poisson on filled raw counts).

**Verdict: FAIL — Category A. Must split into two single-panel figures (F09a `m_mumu_signal_zoom`, F09b `m_recoil_signal_zoom`) or be deleted (F03 + F04 already cover the same physics).**

### F10 `m_recoil_sig_vs_bkg` — **CATEGORY A (RED FLAG)**

- **RED FLAG-2: derived-quantity error-bar trap.** The plot shows error bars on the normalised distributions extending into negative territory (visible y-range −0.25 to +0.85) and exceeding 100% of the bin value. The cause is that `_normalise()` (lines 254-258 of `plot_all.py`) divides bin contents by total via `h.view(flow=False)[:] = h.view(flow=False) / total`, then `mh.histplot(h, ...)` falls back to errorbar style and applies sqrt(bin_content) — which on values like 0.04 gives errors of sqrt(0.04) = 0.20, i.e. 5x the value. **This is exactly the trap documented in `appendix-plotting.md` §"Derived quantities MUST pass explicit yerr=" and should be Category A.**
- The `lint_plots.py` heuristic missed this because the executor passes no explicit `histtype="errorbar"` — `mh.histplot` chooses errorbar style automatically when error bars > step lines visible. The lint script greps for the literal `histtype="errorbar"` token. **Lint heuristic gap, not a clean pass.**
- **Fix required:** in `_overlay()`, either (a) compute `yerr = sqrt(n_raw_per_bin) / total` per bin and pass `mh.histplot(h, yerr=yerr, histtype="errorbar")`, OR (b) use `histtype="step"` to suppress error bars entirely, OR (c) drop the per-process count from the legend label and present these as shape-only step plots without error bars (the cleanest option for an exploration figure).
- LAYOUT: signal peak rises to ~0.85 normalised height while backgrounds sit at ~0.02-0.04 — the y-axis spans -0.25 to 0.85 to accommodate the bogus negative error bars; without that, the distributions would compress into the bottom 5% of the plot and be unreadable. This compounds the visual issue.

**Verdict: FAIL — Category A. The figure currently misrepresents the discrimination between signal and background.**

### F11 `m_mumu_sig_vs_bkg` — **CATEGORY A (RED FLAG-2 inherited)**

- Same derived-quantity error-bar trap as F10. Visible negative error bars going below −0.25 around the m_μμ peak.
- All three distributions cluster in the same [86,96] window (because preselection enforced this) — they appear visually identical inside that window. The "visually identical distributions that should be independent" sanity check applies: signal, Z→μμ, and ZZ all peak at the Z mass after the m_μμ ∈ [86,96] preselection. This is **expected** physics (preselection forces the peak), but the figure does not add discrimination information and could be deleted in favour of an unselected-m_μμ comparison.

**Verdict: FAIL — Category A on error bars; suggest replacement with a pre-cut m_μμ overlay.**

### F12 `p_Z_sig_vs_bkg` — **CATEGORY A (RED FLAG-2 inherited)**

- Same derived-quantity error-bar trap as F10. Visible negative bars going below 0.

**Verdict: FAIL — Category A.**

### F13 `cos_theta_miss_sig_vs_bkg` — **CATEGORY A (RED FLAG-2 inherited)**

- Same derived-quantity error-bar trap. Y-axis spans up to 2.0 because the Z→μμ rightmost bin in `|cos θ_miss| → 1` carries ~all 72 of its events (one large normalised value), and its sqrt(N=72)/72 = 0.118 sqrt(0.99)= 0.99 nonsense bar is ~0.99-2.0. The signal blue curve has its sqrt(0.02)=0.14 errors visibly extending into negative territory across all bins.
- The discriminating physics is real (Z→μμ piles up at |cos θ_miss| = 1 while ZH is flat) — but the rendered figure overstates it and shows nonsensical uncertainties.

**Verdict: FAIL — Category A.**

### F14 `auc_ranking` — **CATEGORY A (RED FLAG-3) + CATEGORY B**

- **RED FLAG-3: spurious "Axis 0" text in the lower-right corner of the figure.** Visible in the rendered PNG. Per `appendix-plotting.md` §"Known issue: Axis 0 text", this is a known mplhep `exp_label(loc=0)` artifact and is "Category B"; in the present implementation `plot_all.py` calls `label_dual(ax)` which uses `loc=0`, but does NOT apply the documented suppression workaround:
  ```python
  for txt in ax.texts:
      if "Axis" in txt.get_text():
          txt.remove()
  ```
  Per appendix's bug entry this is Cat B, but combined with the visual prominence on this single-axes figure (no ratio panel — the artifact appears on the main panel itself, which is unusual) I am classifying as Cat A pending arbiter review.
- **VIOLATION: hand-rolled bar chart via `mh.histplot(histtype="fill")` with synthetic edges.** The script comment acknowledges this is a workaround to the lint policy. The actual physics intent is a grouped bar chart (separation per variable, two backgrounds side-by-side), which would be cleanly drawn with `ax.bar(x, height, width)` — the lint policy bans `ax.bar` for *histograms*, but bar charts of summary metrics like AUC are not histograms. The workaround used here (histplot with bin edges around each bar centre) gives the *correct* visual but the legend entries say "Z to mumu" and "ZZ" with no x-axis label and the rendered output has the Axis 0 artifact. **Recommendation:** revise lint policy to permit `ax.bar()` for non-histogram bar charts, then redraw F14 with `ax.bar(x, h, w)` cleanly. Until then, the present figure is borderline Cat A on visual quality.
- LAYOUT: Y-axis range 0.45-1.0 is reasonable. X-axis labels rotated 45° readable. Grey reference line at 0.5 documents the random-classifier baseline.
- READABILITY: variable labels readable (`cos theta miss`, `acoplanarity`, `m recoil`, etc.) — publication quality, no raw underscores.

**Verdict: FAIL — Cat A on "Axis 0" + need to revise the rendering approach. The numerical content (separation values matching EXPLORATION.md table) is correct.**

## Section 3 — Findings (categorised)

### RED FLAGS (auto Category A — arbiter MAY NOT downgrade)

**RED FLAG-1 — Missing experiment label on F09 second panel.**
- Location: `plot_all.py:249` ("# No exp_label on a non-ratio second panel either — keep main-only.").
- The comment is **wrong**: `appendix-plotting.md` requires `exp_label` on every independent axes. F09 is two independent panels (sharex=False, two different observables), not a ratio plot.
- Fix: split F09 into `F09a_m_mumu_signal_zoom.{pdf,png}` and `F09b_m_recoil_signal_zoom.{pdf,png}` as separate `(10, 10)` figures, each with its own `exp_label(...)`. Compose them as a side-by-side pair in the AN with a single caption. (Or simply delete F09 — F03 and F04 already convey the Z and Higgs peaks.)

**RED FLAG-2 — Derived-quantity sqrt(N) error-bar trap on F10, F11, F12, F13.**
- Location: `plot_all.py:_normalise()` (lines 254-258) and `_overlay()` (lines 261-288).
- The `_normalise` helper assigns to `h.view(flow=False)[:]`, replacing raw counts with normalised values. `mh.histplot(h, ...)` with no explicit `yerr=` then falls back to sqrt(bin_content) errors on the normalised values, producing nonsensical bars (visible negative error bars on F10-F13).
- Fix (preferred): in `_overlay`, retain the raw-count histogram, compute `yerr = sqrt(raw_counts) / total` per bin, and call `mh.histplot(h_norm, yerr=yerr, histtype="errorbar")` OR equivalently use `ax.errorbar(centres, vals, yerr=yerr)`.
- Fix (acceptable shortcut for an exploration figure): use `histtype="step"` everywhere in `_overlay` — this suppresses error bars entirely. The figure becomes a shape comparison without uncertainties, which is appropriate for a Phase 2 exploration overlay.

**RED FLAG-3 — Spurious "Axis 0" text on F14.**
- Location: `plot_all.py:f14_auc_ranking()` — `label_dual(ax)` calls `exp_label(..., loc=0, ax=ax)` which triggers the known mplhep artifact.
- Fix: append after the `label_dual` call:
  ```python
  for txt in ax.texts:
      if "Axis" in txt.get_text():
          txt.remove()
  ```
  or switch `loc=0` → `loc=2` in `label_dual`. Apply the same suppression to all other `exp_label` call sites for consistency (none of the other figures show the artifact in the rendered PNGs, but the suppression is a no-op when no artifact is present).

### VIOLATIONS (Category A or B)

**VIOLATION-1 (Cat A) — F09 layout is not in the approved set.**
- See RED FLAG-1. The fix is the same.

**VIOLATION-2 (Cat A) — F09 spurious x-axis overflow arrows on bottom panel.**
- Location: `plot_all.py:f09_gen_truth()` — bottom panel sets `bins_H = np.linspace(120, 140, 41)` and the data falls right at the bin edges. `mh.histplot` renders `>` and `<` overflow arrows at x = 120 and x = 140.
- Fix: extend the bin range slightly (e.g. `np.linspace(118, 142, 49)`) so the overflow indicators sit beyond the visible range, OR explicitly set `ax.set_xlim(120, 140)` after the histogram, OR (cleanly) split into two figures per RED FLAG-1.

**VIOLATION-3 (Cat A) — F10/F11/F12/F13 error bars (see RED FLAG-2).**

**VIOLATION-4 (Cat A) — F14 "Axis 0" artifact (see RED FLAG-3).**

**VIOLATION-5 (Cat B) — F14 bar-chart implementation is a workaround.**
- Location: `plot_all.py:f14_auc_ranking()`, lines 320-327.
- Comment in code openly acknowledges the workaround. The figure is a summary bar chart (ROC AUC per variable), not a histogram — the lint policy ban on `ax.bar()` is over-broad here.
- Fix: discuss with the spec maintainer whether `lint_plots.py` should special-case non-histogram bar charts, then redraw with `ax.bar(x, h, w)`. Until that policy change, the workaround is acceptable but the rendered output should be checked for the "Axis 0" artifact (Cat A on rendering) before review pass.

### WARNINGS (Category B or C)

**WARNING-1 (Cat C) — F01 pitfall #1 message slightly weaker visually than the EXPLORATION.md text claims.**
- The narrative states the −0.015 curve "should be visibly broader". Visually, the difference between α=−0.015 and α=none is ~0.1 GeV in σ_rms (0.81 vs 0.76); the dramatic σ_gauss difference (2.04 vs 1.16) is from the Gaussian-fit extrapolation, not the visible width. The figure is nonetheless diagnostically correct and the +0.015 curve is the visibly tightest, satisfying the pitfall #1 demonstration. Suggestion: in the AN caption, refer to the σ_gauss values from the EXPLORATION.md table to justify the "broken" labelling instead of relying on the visible widths.

**WARNING-2 (Cat C) — F05/EXPLORATION.md text inconsistency.**
- §5.2 says "p_Z peaks near 60 GeV". F05 shows peak at ~51 GeV (consistent with the kinematic edge formula `(s − m_H²)/(2√s) ≈ 51 GeV`). The text formula and the figure agree at 51 GeV; the "60 GeV" sentence appears to be a typo. AN edit only (Phase 2 is `EXPLORATION.md`, not the AN).

**WARNING-3 (Cat C) — F02 cosmetic compression.**
- Aspect ratio after `bbox_inches="tight"` is non-square because the legend column compresses. Acceptable for a diagnostic but flag for Phase 5: at AN render `0.45\linewidth`, the legend may need a smaller font (it already uses `'x-small'`) or fewer wrapped lines.

## Section 4 — Verdict

**RESIDUAL.**

Phase 2 cannot pass plot validation as-is. The headline issues are:

1. **F10, F11, F12, F13** — derived-quantity sqrt(N) trap producing visibly nonsensical error bars (negative values on a normalised distribution). Cat A. Fix in `_overlay()`.
2. **F09** — missing experiment label on second panel + non-approved two-panel layout + spurious overflow arrows. Cat A. Fix by splitting into two single-panel figures (or deleting; redundant with F03+F04).
3. **F14** — visible "Axis 0" rendering artifact. Cat A (or Cat B per the appendix's known-issue carve-out, depending on arbiter). Fix with the documented workaround.

The other 8 figures (F01-F08, plus F09 if redrawn) are acceptable. The lint script returned 0 violations because the trap-detection heuristic only fires on the literal `histtype="errorbar"` token; the executor's `_overlay` passes no `histtype=`, leaving mplhep's default rendering — which is errorbar style with sqrt(N) — silently active. Recommendation: tighten `lint_plots.py` to also flag `.view()[:] =` followed by any `mh.histplot(` call within the same function (independent of `histtype`).

## Append entry — `phase2_exploration/logs/plot_validator_2026-04-28T08-10.md`

(written separately)
