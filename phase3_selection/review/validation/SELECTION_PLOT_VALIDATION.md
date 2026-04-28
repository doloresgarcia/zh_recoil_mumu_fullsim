# Phase 3 — Plot Validation

Validator session: `plot_validator_phase3_20260428T071719Z`.
Scope: code lint of Phase 3 plotting scripts + visual inspection of every
PNG in `phase3_selection/outputs/figures/`.

Verdict (top of file): **RESIDUAL — 7 Category A findings, 2 Category B,
2 Category C.** Phase 3 plot deliverables cannot pass review until the
N-1 plot reuse, the duplicate experiment-label "FCC-ee FCC-ee Simulation"
collision, the legend/data overlap on m_recoil and m_mumu, and the bare
underscore axis labels on the BDT-feature-importance plot are fixed.

---

## 1. Code lint results

**`pixi run lint-plots` exit status: 0** (`No plotting violations found in
19 file(s).`)

The mechanical linter is satisfied. The visual inspection below finds
violations that the linter cannot detect.

Per-script summary (only files that produce figures):

| Script | Figures produced | Lint status | Notes |
|--------|-----------------|-------------|-------|
| `phase3_selection/src/plots_all.py` | P01..P10 (12 PDF+PNG pairs) | clean | All `mh.histplot`, `figsize=(10,10)`, no `ax.set_title`, no absolute fontsize, `bbox_inches="tight"`, `plt.close(fig)`, every figure has `mh.label.exp_label`. **However**: uses `ax.barh(...)` for the BDT feature importance plot (bypasses the `ax.bar(` lint regex because of the `barh` suffix — a real Category B violation that the linter does not catch). Also uses `loc="best"` in legends without `mpl_magic`, which results in the P01/P09c m_recoil legend overlapping the signal histogram peak. |
| `phase3_selection/src/closure_test.py` | (no figures — JSON only) | n/a | numerical only |
| `phase3_selection/src/stability_scan.py` | (no figures — JSON only) | n/a | numerical only |
| `phase3_selection/src/cutflow.py` | (no figures — JSON/TXT only) | n/a | numerical only |
| `phase3_selection/src/histmaker_*.py`, `apply_bdt.py`, `train_*.py`, `build_training_tree.py`, `approach_comparison.py` | (no figures) | n/a | not plotting scripts |

Code-level violations the linter missed (must be fixed even though
`pixi run lint-plots` returns 0):

- **`plots_all.py:213` — `ax.barh(ypos, vals, ...)` (P06 feature importance).**
  The plotting standards say raw-count or value-axis bar charts must use
  `mh.histplot` (or, for horizontal bars, an explicit `ax.errorbar`/
  `mh.histplot` after rotating axes). The lint regex `ax\.bar\(` matches
  `ax.bar(...)` only and silently passes `ax.barh(...)`. This is a
  **Category B** code finding (visual: the bars render fine, but the rule
  is non-compliant; converting to `mh.histplot` will also let the y-axis
  use publication-quality tick labels via the standard mplhep machinery).
- **`plots_all.py:215` — `ax.set_yticklabels(names, fontsize="x-small")`.**
  Acceptable per the rule that allows relative string sizes, but the
  `names` come straight from the BDT feature dict — they are code
  variable names with bare underscores (`p_Z`, `theta_ll`, `acolin`,
  `m_mumu`, `muon1_p`, …). Visible in the PDF/PNG. **Category A** (label
  quality, see §2 P06).
- **`plots_all.py:130, 166, 233, 253, 285` — `ax.legend(loc="best", …)`.**
  No `mpl_magic(ax)` call anywhere in the file. The plotting rule says
  "Using `loc="upper right"` on a peaked distribution without
  `mpl_magic` is a violation", and `loc="best"` has the same failure
  mode (matplotlib chose locations that overlap data on P01, P09c, and
  P04 — see visual findings). **Category A** for the figures where the
  overlap is realised (P01/P09c, marginal on P04); **Category B** as a
  code rule (must add `from mplhep.plot import mpl_magic; mpl_magic(ax)`
  before save).
- **`plots_all.py:55-59` — global `EXP_KW_FCCEE = dict(exp="FCC-ee",
  data=True, rlabel=…, loc=0)` combined with `llabel="FCC-ee
  Simulation"` at every call site (lines 131, 167, 200, 218, 234, 254,
  286).** Setting `exp="FCC-ee"` AND `llabel="FCC-ee Simulation"`
  produces the rendered string "**FCC-ee** *FCC-ee Simulation* √s = 240
  GeV, 10.8 ab⁻¹". The "FCC-ee" appears twice and the "FCC-ee
  Simulation" string overlaps the rlabel (see §2 — visible on every
  figure). The plotting standard for FCC-ee says
  `llabel="Delphes Simulation"` or `llabel="CLD Simulation"` or
  `llabel="Delphes vs CLD"` — never `llabel="FCC-ee Simulation"` (the
  experiment name comes from `exp=`). **Category A** — affects all 12
  figures.
- **`plots_all.py:283` — `ax.set_xticklabels(labels, rotation=30, …)` with
  cutflow labels.** Labels include `>=2 muons (p>20 GeV)`,
  `OS pair (chi2)`, `86 < m_mumu < 96 GeV`, etc. The `m_mumu` is a bare
  underscore; should be `m_{\mu\mu}` (LaTeX). **Category B**.

---

## 2. Visual inspection — every PNG

(Listed in order. Render size = 0.45·\linewidth in the AN.)

### P01 — `P01_m_recoil_stack.png` (md5 8b93bb…)
- **CATEGORY A — Experiment-label collision.** The header reads
  "**FCC-ee** *FCC-ee Simulation*$\sqrt{s}$ = 240 GeV, 10.8 ab⁻¹" with
  "FCC-ee" duplicated and the rlabel "$\sqrt{s}$" running directly into
  "Simulation" (visible glyph overlap of the bar over `s` and the `=`
  sign). Caused by `exp="FCC-ee"` plus `llabel="FCC-ee Simulation"`.
  Fix: set `llabel="CLD Simulation"` (signal is CLD) or `"Delphes
  Simulation"` (BG) or, since this is a hybrid plot, `"Delphes vs CLD"`.
- **CATEGORY A — Legend overlap with data.** Legend sits in the centre
  of the plot at ~120-130 GeV, ~15-20 k events, directly on top of the
  red ZH-signal histogram peak at m_recoil = 125 GeV. The signal step
  passes through several legend entries. `loc="best"` chose the wrong
  region; needs `mpl_magic(ax)` to extend y-range upward, plus an
  explicit `loc="upper right"` (background is small at high m_recoil).
- **CATEGORY A — N-1 audit.** P01 md5 is **identical** to P09c (see §3).
- **WARNING (Category C).** Y-axis is linear despite spanning ~3 orders
  of magnitude (signal peak ~17 k vs continuum BG ~30 k). Log-y would
  better motivate the m_recoil cut.

### P02 — `P02_m_mumu_stack.png` (md5 c9dcc6…)
- **CATEGORY A — Experiment-label collision.** Same header bug as P01.
- **CATEGORY A — N-1 audit.** Byte-identical to P09a (see §3).
- **WARNING (Category C).** x-axis range is (80, 100) GeV but the data
  occupies (86, 96) GeV — empty region on left and right. Set
  `ax.set_xlim(85, 97)` to remove the dead space.
- Otherwise readable. Stack composition visible. ZH signal red curve
  visible at the bottom near the Z peak.

### P03 — `P03_p_Z_stack.png` (md5 e85538…)
- **CATEGORY A — Experiment-label collision.** Same bug.
- **CATEGORY A — N-1 audit.** Byte-identical to P09b (see §3).
- Legend in the upper-left, no overlap with data. Publication-quality
  process labels. Signal feature at p_Z ≈ 50 GeV is visible.
- **WARNING (Category C).** Cut window (20 < p_Z < 70) is not annotated
  on the plot. An axvspan band would make this an actual N-1 motivation
  plot rather than a generic preselection plot.

### P04 — `P04_bdt_score_overlay.png` (md5 7e84df…)
- **CATEGORY A — Experiment-label collision.** Same bug.
- Train/test overlay legible: "signal (train)" dashed and "signal
  (test)" solid; same for bkg. Train and test agree across the score
  range — no obvious overfitting. Good.
- Y-axis labelled `normalized` — acceptable but `ax.set_ylabel("a.u.")`
  or "Normalised events" would be cleaner. **Category C** (cosmetic).
- **VIOLATION (Category B).** Legend in the upper-centre overlaps the
  signal-test red curve approximately at score ∈ (0.7, 0.9). At
  0.45·\linewidth the legend border touches the signal step. Move to
  `loc="upper left"` (the upper-left corner has the lowest signal
  density apart from the bkg pile-up at score=0).
- **VIOLATION (Category B).** "BDT score" axis label is fine, but the
  y-label "normalized" is too sparse — should read e.g. "Normalised
  events" or "1/N · dN/d(score)".

### P05 — `P05_roc_curve.png` (md5 09e00f…)
- **CATEGORY A — Experiment-label collision.** Header still says
  "FCC-ee FCC-ee Simulation $\sqrt{s}$=…" with the same overlap.
- ROC curve readable; AUC values printed in legend (BDT test
  AUC=0.9663, NN cross-check AUC=0.9671). Train/test overlay shown
  (BDT train dashed). Diagonal "random" reference present. Good.
- Legend in the lower-right is in genuinely empty region (no data
  there) — appropriate use of manual `loc=` per the rule.
- **WARNING (Category C).** Linear-linear scale is OK for ROC but a
  log-x panel would more clearly show the high-rejection region —
  optional, not blocking.
- **VIOLATION (Category B).** "NN cross-check AUC=0.9671" is rendered as
  the legend `title=` (placed above the BDT entries). Visually it looks
  like a sub-header rather than a curve label. The reader cannot tell
  whether there is a NN curve in the plot (there isn't — only the AUC
  number). Move to a footer text via `mh.label.add_text` or rephrase
  the legend.

### P06 — `P06_bdt_feature_importance.png` (md5 368033…)
- **CATEGORY A — Experiment-label collision.** Same bug.
- **CATEGORY A — Code-variable names visible on a published figure.**
  Y-tick labels read `p_Z`, `acoplan`, `theta_ll`, `acolin`, `muon1_p`,
  `m_mumu`, `muon1_theta`, `muon2_theta`, `muon2_p`. These are Python
  identifiers with bare underscores — exactly the case the rule
  highlights as Category A ("efficiency_energy_dep" → "Energy-dep.
  efficiency"). Rewrite to publication form: $p_Z$, acoplanarity,
  $\theta_{\ell\ell}$, acollinearity, $p_{\mu_1}$, $m_{\mu\mu}$,
  $\theta_{\mu_1}$, $\theta_{\mu_2}$, $p_{\mu_2}$.
- **VIOLATION (Category B).** Uses `ax.barh(...)` instead of
  `mh.histplot` (the lint regex misses `barh`). Either convert to
  `mh.histplot([(val, name)], …)` over an integer y-axis or document
  this as a permitted exception (horizontal categorical bar chart).

### P07 — `P07_stability_scan.png` (md5 acc38c…)
- **CATEGORY A — Experiment-label collision.** Same bug.
- The plot itself: σ(μ)/μ vs BDT threshold for {0.5, 0.66, 0.83, 0.95}.
  The grey dotted reference at 0.68% (paper target) is labelled.
  Operating-point minimum at 0.83 is visible. Good.
- **VIOLATION (Category C).** Y-axis tight-zoomed to (0.67, 0.74)% so
  the variation looks dramatic. The text in SELECTION.md describes the
  scan as "flat to 10%". Reader should be able to see this without
  recomputing — consider `ax.set_ylim(0.5, 1.0)` or annotate the
  rel-variation.
- Legend "paper target 0.68% [Li2025]" sits in the upper-left empty
  region — OK.

### P08 — `P08_closure_test.png` (md5 aa1c0c…)
- **CATEGORY A — Experiment-label collision.** Same bug.
- The single closure point μ̂ = 1.0045 ± 0.0067, pull = 0.68σ is shown
  with truth μ = 1 reference. Legend in upper-centre, no overlap.
- **VIOLATION (Category B).** The x-axis is empty (no ticks, no label)
  but the panel border is still drawn at x ∈ [-1, 1]. This wastes ~80%
  of the figure area. Either widen the y-axis to fill the canvas
  (`ax.set_xlim(-0.3, 0.3)`) or convert to a single-row plot with
  the closure point + tagged annotation.
- **VIOLATION (Category C).** Pull = 0.68σ is displayed but the
  closure-pass criterion (|pull| < 2) is not annotated on the plot —
  add a horizontal band at μ ∈ [1−2σ_μ, 1+2σ_μ] = [0.987, 1.013] to
  visualise the pass region.

### P09a — `P09a_n_minus_1_m_mumu.png` (md5 c9dcc6…)
- **CATEGORY A — N-1 audit. Byte-identical to P02.** This is **not** an
  N-1 plot; it is a duplicate of the preselection stacked m_μμ. See §3.
- **CATEGORY A — Experiment-label collision.** Same bug.
- Per the executor's docstring: "since the histmaker already emits at
  the post-p_Z preselection (i.e., m_mumu and p_Z cuts have been
  applied already), we use the post-preselection histograms for these
  variables to motivate each cut visually". This is incorrect: a real
  N-1 plot must apply ALL cuts EXCEPT the m_μμ cut. Reusing the
  fully-preselected histogram does not demonstrate the cut's
  motivation. The histmaker must be amended to emit per-variable
  N-1 histograms (e.g., `h_m_mumu_no_mmumu_cut`) or the snapshot
  re-processed with a looser pre-mass selection.

### P09b — `P09b_n_minus_1_p_Z.png` (md5 e85538…)
- **CATEGORY A — N-1 audit. Byte-identical to P03.** Same diagnosis as
  P09a — not an N-1 plot.
- **CATEGORY A — Experiment-label collision.** Same bug.

### P09c — `P09c_n_minus_1_m_recoil.png` (md5 8b93bb…)
- **CATEGORY A — N-1 audit. Byte-identical to P01.** Contrary to the
  executor's prose ("P09c m_recoil is reportedly a true N-1 plot"), the
  byte hash matches P01 exactly — both are produced by the same call
  through `plot_observable_stack("m_recoil", …)` once for P01 and once
  for P09c with no different selection in between. This refutes the
  executor's claim. The fact that "m_recoil is shown without its cut
  (full preselection)" is true of both P01 and P09c, which is why they
  are identical. There is **no real N-1 plot for any of the three
  preselection variables**.
- **CATEGORY A — Experiment-label collision.** Same bug.
- **CATEGORY A — Legend overlap with data.** Same as P01.

### P10 — `P10_cutflow_waterfall.png` (md5 2fd7a5…)
- **CATEGORY A — Experiment-label collision.** Same bug.
- Waterfall is readable: 5 process series across 6 cut stages, log-y,
  rotated tick labels visible. Cutflow monotonically non-increasing for
  every series (visual sanity).
- **VIOLATION (Category B).** Cut tick labels include `m_mumu` and
  `p_Z` and `m_recoil` with bare underscores. Use LaTeX:
  `$m_{\mu\mu}$`, `$p_Z$`, `$m_\mathrm{recoil}$`. The lint catches
  this if labels are passed via `set_xlabel`/`label=` but not via
  `set_xticklabels`. Code-level fix.
- **VIOLATION (Category C).** "$\gamma\gamma\to\mu\mu$" label and
  "$Z/\gamma^*\to\mu\mu$" label are hard to distinguish in the colour
  scheme (both pale blue/lavender). Increase contrast or use a darker
  γγ shade.

### Cross-cutting visual finding (every figure)

The header rendering "**FCC-ee** *FCC-ee Simulation*$\sqrt{s}$=240 GeV,
10.8 ab⁻¹" (with collisions) is a **single root cause × 12-figure
amplification**. One code fix in `plots_all.py` (set `llabel="Delphes
Simulation"` / `"CLD Simulation"` / `"Delphes vs CLD"` instead of
`"FCC-ee Simulation"`) resolves it across all figures. The mplhep
rendering also pushes `llabel` against the `rlabel` because both
expand and the figure width is tight; switching to `loc=2` (upper
left) per the standard's "Known issue: 'Axis 0' text" workaround is a
safe fallback.

---

## 3. N-1 plot audit (md5 + visual)

```
P01_m_recoil_stack.png       8b93bb587847496136e7a3302ba5548a
P09c_n_minus_1_m_recoil.png  8b93bb587847496136e7a3302ba5548a   ← MATCH
P02_m_mumu_stack.png         c9dcc69083146391db91e2bc7da0d1fc
P09a_n_minus_1_m_mumu.png    c9dcc69083146391db91e2bc7da0d1fc   ← MATCH
P03_p_Z_stack.png            e8553862ba32bdeb11425544e90508ed
P09b_n_minus_1_p_Z.png       e8553862ba32bdeb11425544e90508ed   ← MATCH
```

**All three N-1 plots are byte-identical to the corresponding stack
plots.** The critical reviewer's flag on P09a/P09b is confirmed and
extends to P09c as well (the executor's mitigation claim that "P09c is a
true N-1 plot" is refuted by the md5).

Root cause: `plots_all.py:298-303` calls `plot_observable_stack(...)`
with the same histogram name, label, and x-range used for the
preselection stacks P01/P02/P03. There is no different selection
applied. The function does not know about cuts.

This is a **Category A** review finding for both content (the AN cannot
claim "every cut motivated by its N-1 distribution" — the cuts are
motivated only by their post-preselection distributions, which is a
weaker statement) and process (the executor's `SELECTION.md` apparently
labels P09a-c as N-1, which is misrepresentation).

**Required fix:** the histmaker must produce one snapshot per "all-cuts-
except-X" stage. Concretely add `h_m_mumu_NminusMmumu`,
`h_pZ_NminusPZ`, `h_mrecoil_NminusMrecoil` histograms in
`histmaker_*.py`, where each is filled after applying the other two
cuts but not the named one. Then `plot_n_minus_1` reads these new
histograms (not the post-preselection ones).

---

## 4. Findings (categorised)

### Category A — must resolve

| # | Finding | Where | Fix |
|---|---------|-------|-----|
| A1 | N-1 plots P09a/P09b/P09c are byte-identical to P02/P03/P01 stacks (md5 verified) — not real N-1 plots. | `histmaker_*.py` + `plots_all.py:298-303` | Add per-variable N-1 histograms in the histmaker; `plot_n_minus_1` reads those. |
| A2 | Experiment-label collision "FCC-ee FCC-ee Simulation $\sqrt{s}$=…" on every figure (12/12). | `plots_all.py:55-59` and all `mh.label.exp_label(...)` calls | Replace `llabel="FCC-ee Simulation"` with `"CLD Simulation"` (signal-only or sig-on-CLD), `"Delphes Simulation"` (BG-only), or `"Delphes vs CLD"` (mixed stacks). |
| A3 | Legend overlaps signal histogram peak on P01 and P09c (m_recoil), and on P04 (BDT score) marginal. | `plots_all.py:130, 166` | Add `from mplhep.plot import mpl_magic; mpl_magic(ax)` after plotting and before save; on P01/P09c use `loc="upper right"` or `"upper left"`. |
| A4 | Bare code-variable names visible as y-tick labels on P06 (`p_Z`, `theta_ll`, `acolin`, `muon1_p`, `m_mumu`, `muon1_theta`, `muon2_theta`, `muon2_p`). | `plots_all.py:215` | Map `names` through a publication-label dict before `set_yticklabels`. |
| A5 | Cutflow x-tick labels on P10 contain bare underscores `m_mumu`, `p_Z`, `m_recoil`. | `plots_all.py:34-41` (`LABELS`) read by `cutflow.py`, displayed via `plots_all.py:283` | Change to LaTeX in either the `LABELS` constant or the plotter's tick-label override. |
| A6 | `loc="best"` used everywhere with no `mpl_magic` — Phase-2 trap reintroduced. | `plots_all.py:130, 166, 233, 253, 285` | Add `mpl_magic(ax)` before save on every figure; use explicit `loc=` only where the standard permits (ROC). |
| A7 | The executor's `SELECTION.md` claim that "P09c is a true N-1 plot" is refuted by md5 — misrepresentation. | `SELECTION.md` | Correct the AN-relevant text after fixing A1, or remove the claim. |

### Category B — must fix before PASS

| # | Finding | Where | Fix |
|---|---------|-------|-----|
| B1 | `ax.barh(...)` for P06 instead of `mh.histplot`. | `plots_all.py:213` | Use `mh.histplot` with rotated axes or accept as documented exception (horizontal categorical). |
| B2 | P04 legend touches signal-test curve at 0.45·\linewidth render. | `plots_all.py:166` | `loc="upper left"` or `mpl_magic` + `loc="best"`. |
| B3 | P04 y-label "normalized" is too terse. | `plots_all.py:164` | `r"$1/N\,\mathrm{d}N/\mathrm{d}(\mathrm{score})$"` or "Normalised events". |
| B4 | P05 legend `title="NN cross-check AUC=…"` is misleading (no NN curve in plot). | `plots_all.py:198` | Move to `mh.label.add_text` or rewrite legend entry. |
| B5 | P08 vast empty x-range `[-1, 1]` with no ticks. | `plots_all.py:249` | `ax.set_xlim(-0.3, 0.3)` or convert to single-row visualisation. |

### Category C — suggestion

| # | Finding | Where | Fix |
|---|---------|-------|-----|
| C1 | P01/P09c could use log-y scale. | `plots_all.py:310, 313` | pass `log_y=True`. |
| C2 | P02 dead x-range; P03 cut window not annotated. | `plots_all.py:316-320` | tighten xlim; add `ax.axvspan` for cut windows once N-1 is fixed. |
| C3 | P07 zoom too tight — annotate rel-variation; P08 closure-pass band. | `plots_all.py:228-235, 248-251` | cosmetic. |
| C4 | P10 colour contrast between γγ→μμ and Z/γ*→μμ. | `plots_all.py:272-273` | swap one of them for a darker shade. |

---

## 5. Verdict

**RESIDUAL.** Phase 3 plotting cannot pass review: 7 Category A and 5
Category B findings remain. The two highest-impact items are:

1. The N-1 plots (P09a-c) are not N-1 plots at all — they are
   byte-identical reproductions of the corresponding preselection
   stack plots. This is a genuine physics deliverable failure: every
   cut in `SELECTION.md` is currently motivated by the post-cut
   distribution, not by the N-1 distribution. A 1-bot reviewer that
   reads the figures will catch this immediately.
2. The experiment-label collision affects every figure in the phase.
   One-line fix in `plots_all.py` propagates to all 12 figures.

Both must be fixed before the Phase 3 1-bot review can advance the
artifact; the remaining Category A items (P06 bare underscores, P10
underscores, legend overlap on P01/P09c, missing `mpl_magic`,
SELECTION.md misclaim) compound the verdict.

The `pixi run lint-plots` exit-zero result is **misleading**: the linter
does not detect `ax.barh`, `loc="best"`-without-`mpl_magic`, the
double-`exp` collision, or label-text underscores in `set_yticklabels` /
`set_xticklabels`. Recommend adding these checks to
`conventions/lint_plots.py` as a follow-up.
