# Phase 2 Plot Validation — EXPLORATION (iter 2 spot-check)

**Reviewer:** plot_validator (opus, 1M)
**Session:** 2026-04-28T09:05
**Scope:** Re-verification of the six Cat A findings from iter 1
(`EXPLORATION_PLOT_VALIDATION.md`) after the plot fixer's fixes.
**Lint command:** `pixi run lint-plots` → exit 0, "No plotting violations
found in 8 file(s)."

## Per-Cat-A finding

### 1. RED FLAG-1 / VIOLATION-1 / VIOLATION-2 — F09 split into F09a + F09b

**Verdict: PASS.**

- File system: old `F09_gen_truth_signal.{pdf,png}` is removed
  (`ls` returns no match). Two new files exist:
  `F09a_m_mumu_signal_zoom.{pdf,png}` (1780×1837 px) and
  `F09b_m_recoil_signal_zoom.{pdf,png}` (independently rendered).
- Each is a single-panel `(10, 10)` figure with its own
  `mh.label.exp_label(... llabel="CLD Simulation", rlabel="$\sqrt{s}=240$
  GeV, 10.8 ab$^{-1}$" ...)` rendered at the top in the standard mplhep
  format.
- **F09a (m_μμ):** Z peak at ~91 GeV inside [86, 96] window, clean step
  histogram with Poisson errors, no overflow arrows, square aspect.
- **F09b (m_recoil):** Higgs peak at ~125 GeV inside [120, 140] xlim;
  the bin extension to [118, 142] documented in `plot_all.py:267-268`
  successfully pushes mplhep overflow arrows out of the visible range.
  No spurious `>` / `<` markers on the x-axis. Clean step + Poisson
  errors.
- EXPLORATION.md §5.2 references both as separate `\includegraphics` —
  composition will happen in LaTeX in Phase 5.

### 2. RED FLAG-2 — Derived-quantity sqrt(N) trap on F10/F11/F12/F13

**Verdict: PASS.**

The fix in `plot_all.py:_overlay()` adds `histtype="step", yerr=False`
(lines 307, 320) and sets `ax.set_ylim(bottom=0.0)` (line 325). Visual
re-inspection of all four PNGs:

- **F10 m_recoil:** Y-axis is [0, ~0.65]. ZH signal blue peak at 125 GeV
  (~0.31), ZZ red and Z→μμ orange flat across the range (0.02-0.07).
  No error bars, only step lines. Y-axis cleanly starts at 0.
- **F11 m_μμ:** Y-axis [0, ~0.27]. All three step lines, no error bars,
  no negative excursion. (Iter-1 noted that all three peak at the Z mass
  by virtue of the m_μμ ∈ [86,96] preselection — not introduced by the
  fix; cosmetic Cat C from iter 1, still present, not in scope here.)
- **F12 p_Z:** Y-axis [0, ~0.33]. Step lines, ZH signal sharply peaked
  at the 51 GeV kinematic edge, backgrounds broader. Clean.
- **F13 |cos θ_miss|:** Y-axis [0, ~1.0]. Z→μμ piles up at |cos θ_miss|=1
  (~0.99), ZZ has the same accumulation, ZH flat. The huge tower in the
  rightmost bin is now clearly its actual normalised content (0.99) not
  inflated by sqrt(0.99) error bars. No negative bars anywhere.

All four are now clean step-shape comparisons appropriate for an
exploration figure.

### 3. RED FLAG-3 / VIOLATION-4 — F14 "Axis 0" artifact

**Verdict: PASS.**

- The fix uses two layers of defence: (a) `ax.set_xlabel("")` after
  the `mh.histplot` calls (line 380) to clear the histogram-axis
  default, and (b) the `_suppress_axis0(ax)` helper called from
  `label_dual` (line 84) which removes any `txt` containing "Axis"
  from `ax.texts` after `exp_label`.
- Visual re-inspection of the PNG: no "Axis 0" text anywhere. The
  bottom-right corner is clean. The lower y-axis tick is "0.5" (the
  reference grey line); no spurious overlay near it. Variable names
  along the x-axis ("cos theta miss", "acoplanarity", "m recoil",
  "p Z", "p lead", "acolinearity", "m mumu", "theta sublead", "p
  sublead", "theta lead") are rotated 45° and human-readable. Two
  legend entries ("Z to mumu", "ZZ"). y-range 0.45-1.0 with grey
  reference line at 0.5.
- Minor cosmetic note: the F14 PNG renders at 1812×1999 (square
  aspect within ~10% — matches the `(10, 10)` figsize after `bbox_inches="tight"`).
  The visual size on disk is similar to other figures; previous
  iter-1 concern about a compressed render is gone.

### 4. F02 mpl_magic — legend overlap

**Verdict: PASS.**

- `plot_all.py:155` adds `mpl_magic(ax)` after the `ax.legend(...)`
  call. The PNG shows the legend at the top-right with all four
  entries on independent rows ("muon1 input-list order (no p-sort)",
  "muon2 input-list order (no p-sort)", "leading muon (p-sorted [D3])",
  "sub-leading muon (p-sorted [D3])"). The data peaks (purple solid
  ~30-50 GeV, red solid ~55-75 GeV, blue+orange dashed flat 25-75 GeV)
  fit cleanly below the legend with no overlap. The y-axis was
  auto-scaled (max ~110) to give the legend its empty band.
- The iter-1 cosmetic-compression warning is no longer applicable —
  PNG aspect is square (1822×1822-class).

### 5. F01 σ_gauss caption update

**Verdict: PASS.**

- EXPLORATION.md §5.1 lines 173-184 explicitly state the σ_gauss
  values for each variant: "+0.015 ... σ_gauss = 0.85 GeV", "−0.015
  (the FCCAnalyses-default sign) is broad and bimodal with
  σ_gauss = 2.04 GeV (2.4× the +0.015 value)", "no unboost ...
  σ_gauss = 1.16 GeV — partial fix only".
- The σ_gauss = 1.16 / 2.04 / 0.85 trio also appears as a third
  numeric column in the variant-resolution table (lines 186-190).
- The caption now correctly justifies the "broken" labelling via
  σ_gauss rather than relying on visible width differences. WARNING-1
  from iter 1 is fully resolved.

### 6. §5.2 prose typo — "p_Z peaks near 60 GeV"

**Verdict: PASS.**

- `grep -n "60 GeV\|peaks near\|kinematic edge" EXPLORATION.md`:
  - The §5.2 paragraph (line 223) now reads "F05 p_Z = |p⃗_μμ| peaks
    at the kinematic edge p_Z = (s − m_H²) / (2√s) ≈ 51 GeV".
  - The single remaining "60 GeV" mention at line 206 is in §5.1's F02
    caption referring to the leading-muon p (correct; the leading
    muon does peak at ~60 GeV in F02).
  - Line 265 mentions "Z/γ* peaks near 90 GeV" — describing the m_recoil
    shape of Z→μμ in F10, which is correct.
- WARNING-2 from iter 1 is fully resolved.

## Lint exit status

`pixi run lint-plots` from analysis root (`/afs/cern.ch/work/m/mgarciam/private/FCC_FSA_work/analyses/zh_recoil_mumu`):

```
✨ Pixi task (lint-plots): python conventions/lint_plots.py .
No plotting violations found in 8 file(s).
```

Exit code: **0**.

## New issues introduced

None. All 14 figures (F01-F08, F09a, F09b, F10-F14) now satisfy:
- `figsize=(10, 10)` rendered as square PNG
- `mh.label.exp_label(...)` present on every independent axes
- `mh.histplot(..., histtype="step")` (or equivalent with explicit
  `yerr=False`) for derived-quantity overlays
- No "Axis 0" artifacts
- `bbox_inches="tight", dpi=200, transparent=True`
- `plt.close(fig)` after save
- Publication-quality variable labels (no raw underscores in tick text)
- Legend within plot canvas, no data overlap

The cosmetic Cat C residuals from iter 1 (F11 distributions all peak
inside the m_μμ window — expected by preselection design; F14 renders
slightly smaller than the others) are unchanged but were not in the
re-verification scope.

## Verdict

**CLEAN.**

All six Cat A findings from iter 1 (RED FLAG-1, RED FLAG-2 spanning
F10/F11/F12/F13, RED FLAG-3, plus the AN-text WARNING-1 and WARNING-2
that were promoted to fix-required) are resolved. Lint passes with 0
violations on 8 files. Phase 2 plot validation now passes.
