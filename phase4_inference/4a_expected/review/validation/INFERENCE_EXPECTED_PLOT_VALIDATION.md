# Phase 4a — Plot Validation

**Reviewer:** Plot Validator (lint + visual)
**Session:** plot_validator_4a_v1_20260428T2148
**Artifact reviewed:** `phase4_inference/4a_expected/outputs/figures/*.{png,pdf}` and the
compiled AN PDF `phase4_inference/4a_expected/outputs/ANALYSIS_NOTE_4a_v1.pdf`.
**Source script:** `phase4_inference/4a_expected/src/plots_inference.py` (and helpers
in `_common.py`).

---

## Section 1 — Lint exit status

```
$ pixi run lint-plots
✨ Pixi task (lint-plots): python conventions/lint_plots.py .
No plotting violations found in 32 file(s).
EXIT: 0
```

Same as Phase 3 — the mechanical lint passes.

Manual greps for `ax.text(`, `ax.set_title(`, `tight_layout(`, `plt.colorbar(`,
`fig.colorbar(im, ax=`, absolute `fontsize=N`: **none found**. `bbox_inches="tight"`,
`dpi=200`, `transparent=True`, both PDF+PNG, `plt.close(fig)` are all present
(see `plots_inference.py:42–46`). `mh.style.use("CMS")` is set in
`_common.setup_plot_style`. `figsize=(10, 10)` is used everywhere
(`plots_inference.py:79, 111, 128, 145, 164, 182, 197, 215`). Ratio plots
use `sharex=True` + `fig.subplots_adjust(hspace=0)`
(`plots_inference.py:80–82`).

**Soft / hand-checked violations the linter does not catch:**

- **L1 (Cat B):** `_common.cms_label` defaults to `llabel="Simulation"` —
  the rendered label stacks as "FCC-ee Simulation". Per
  `conventions/fcc_ee.md` §"Plot style" the label MUST be
  `"Delphes Simulation"` or `"CLD Simulation"` (or `"Delphes vs CLD"` for
  overlays). All 21 PNGs render `"FCC-ee Simulation"` with no chain
  identifier — readers cannot tell whether the plot is fast-sim or full-sim.
  The signal templates here are CLD; the backgrounds are Delphes; the
  flagship/post-fit/impact plots mix both. The correct llabel here is
  `"CLD Simulation"` for ZH-only, `"Delphes Simulation"` for
  Delphes-borrowed templates, or `"Delphes vs CLD"` for the mixed
  workspace. **Fix:** plumb `llabel` through `cms_label(...)` calls in
  `plots_inference.py` (or set the helper default to the workspace-wide
  chain string `"CLD signal + Delphes bkg"` or similar).
- **L2 (Cat A):** All 13 per-NP impact ratio plots (`impact_*.png`) use
  `sharex=True` + `exp_label(loc=0)` with no "Axis 0" suppression and no
  `tick_params(labelbottom=False)` on the main panel. The exact failure
  mode documented in `appendix-plotting.md` is reproduced: the main
  panel's bottom y-tick ("0", "1.000", "1.002", "1.0025", etc.) collides
  with the ratio panel's top y-tick at the panel boundary. This is
  visible in every `impact_*.png` (see Section 2). The fix in the
  appendix is to (a) add `for txt in rax.texts: if "Axis" in
  txt.get_text(): txt.remove()` after `exp_label`, and (b) call
  `ax_main.tick_params(labelbottom=False)` and trim the ratio panel's
  top y-tick. Per the appendix this is "Category B" for boundary tick
  collision; in this implementation it is reproduced on **13 figures**
  and the readability impact is large at 0.45\linewidth, so I escalate
  to A (cumulative).
- **L3 (Cat A):** No `mpl_magic(ax)` is used anywhere in
  `plots_inference.py`; legends are placed by hard-coded `loc="upper
  right"` / `"lower right"` / `"upper left"`. Per the appendix this is
  only allowed for plots with a "genuinely empty region" — the
  `gof_toys`, `m_recoil_postfit_low_mva`, and `validation_target` plots
  do not satisfy this. See visual findings below.
- **L4 (Cat A):** Label-quality grep on `plots_inference.py` finds raw
  Python identifiers passed straight into legends and tick labels:
  - `plot_per_np_impact` (`plots_inference.py:84–86`):
    `np_label = np_name.replace("_", r"\_")` then renders as
    `${np_label}$ +1$\sigma$`. The escaping does NOT translate the
    code identifier into a publication name — the legend literally
    shows `mu\_id\_iso\_eff +1σ`, `muon\_resolution`, `delphes\_cld\_env`,
    `norm\_WW`, etc. (see Section 2). This violates
    `appendix-plotting.md` "Text labels must be publication-quality."
  - `plot_np_ranking` (`plots_inference.py:107`):
    `names = [r["np"].replace("_", "-") for r in rows]` produces
    y-tick labels `mu-id-iso-eff`, `muon-resolution`, `norm-Zmumu`,
    `delphes-cld-env`, `bes`, `lumi`, `fsr`, `isr`, `sqrts` — code
    identifiers, not publication labels.
  - The bias and per-mode plots (`plots_inference.py:152, 171`) DO use
    `r"H→{m}"` / `r"H$\rightarrow${m}$"` — those are publication-quality.
- **L5 (Cat C):** Ratio-panel y-axis label uses `r"Var / Nom"` which
  renders fine (`Var / Nom`). No issue, just noting.
- **L6 (Cat C):** `plot_validation_target` and `plot_per_mode_efficiency`
  use `ax.vlines` of width-40 (resp. width-8) as a "lint-safe categorical
  bar". The lint guard is satisfied, but the visual is a stack of thin
  vertical lines instead of bars — readable, slightly unconventional.
  Acceptable.

---

## Section 2 — Per-PNG visual inspection (21 figures)

For every PNG: PASS / list of violations. Render size assumed
`0.45\linewidth` per the AN preamble.

### 1. `np_impact_ranking.png` — flagship NP impact bar chart
- **READ:** Horizontal "bars" (hlines) per NP, sorted by max|Δμ|, blue=+1σ,
  purple=−1σ. Range −0.4% to +1.0%. Legend in lower right (no overlap with
  bars). Experiment label upper-left. Axis label `Δμ [%]`.
- **VIOLATION (Cat A) — code-variable y-tick labels.** Visible y-axis
  labels are `fsr`, `norm-Zmumu`, `mu-id-iso-eff`, `norm-ZZ`, `bes`,
  `lumi`, `norm-WW`, `muon-resolution`, `norm-Rare`, `isr`. None are
  publication-quality. `bes` should be "Beam-energy spread", `mu-id-iso-eff`
  should be "Muon ID/iso efficiency", `muon-resolution` should be
  `$\sigma_{p_T}/p_T$` or "Muon momentum resolution", `norm-Zmumu` should
  be `$Z(\gamma^*) \to \mu\mu$ norm.` (or similar), `delphes-cld-env`
  should be "Delphes-CLD detector envelope", `sqrts` should be `$\sqrt{s}$
  scale`, `fsr`/`isr` should be "FSR" / "ISR" (those two are borderline —
  the acronym IS the published name).
- **NOTE:** The plot is visually titled "the flagship Phase 4a result"
  in the AN; it must be publication-grade.
- **PASS:** No "Axis 0", no overlap, ranges sensible. Bars are horizontal
  hlines (not `ax.barh`) — visually a stack of thin coloured bars; this
  is acceptable per L6 above.
- **Verdict:** RESIDUAL (Cat A — labels).

### 2. `bias_test_table.png` — 11 H decay modes
- **READ:** Scatter (Li2025 reference vs This analysis) + ±0.68% pass
  band. Modes labelled `H→bb`, `H→cc`, ..., `H→γγ` (publication-quality).
- **PASS:** No overlap; legend upper-left in empty region; values match
  Li2025 Tbl 2 entries from the AN text (H→Zγ +0.36%, H→ZZ* +0.34%,
  H→μμ +0.09% etc., see Table 11 in the PDF).
- **Verdict:** CLEAN.

### 3. `gof_toys.png` — saturated −2 log L toy distribution
- **READ:** Step histogram of toys (n=20) on x ∈ [0, 15] with the Asimov
  observed line at x=0.07 hard up against the y-axis.
- **VIOLATION (Cat B) — legend-data near-overlap.** Legend "Toy
  distribution (n=20) / Asimov observed = 0.07" sits in the upper right
  where the toy histogram has count=2 at the rightmost bin (x≈14). The
  legend box partially covers the right tail. With `mpl_magic(ax)` the
  y-axis would extend to leave room.
- **NOTE (informational, not a plot violation):** The toy distribution
  median ~9 is very far from the observed 0.07 — this is the
  Asimov-on-Asimov fit-triviality regime documented in CLAUDE.md and
  the AN text §8.2 acknowledges it explicitly. Plot validator does not
  flag the physics; the figure honestly shows what it shows. The very
  low toy count (20, not the 500+ called for in 4b — though the AN
  notes 4a is GoF only, 4b will rebuild) yields a coarse step shape.
- **VIOLATION (Cat B) — y-axis offset notation risk.** y-tick labels
  `0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0` are clean (no "1e6" offset).
  Acceptable.
- **Verdict:** RESIDUAL (Cat B — legend overlap).

### 4. `per_mode_efficiency.png` — 11-mode bar chart
- **READ:** Vertical bars (vlines) per H decay mode; ±0.68% pass band
  dotted lines; experiment label upper-left.
- **VIOLATION (Cat B) — legend overlaps experiment label region.**
  The legend "±0.68% pass band" is anchored at upper-left, just above
  the topmost data bar. It does not overlap data bars but it sits very
  close to / partially under the FCC-ee experiment label. At
  0.45\linewidth this looks crammed.
- **PASS:** Labels are publication-quality (`H→Zgamma`, `H→ZZstar`,
  `H→mumu`, `H→bb`, `H→ss`, `H→tautau`, `H→WWstar`, `H→invisible`,
  `H→cc`, `H→gg`, `H→gammagamma`). The `Zgamma` and `gammagamma` should
  ideally be `Z\gamma` and `\gamma\gamma`, but they are the modes' written
  names (acceptable; pre-existing convention). Spread < 0.68% as the AN claims.
- **Verdict:** RESIDUAL (Cat B — legend/exp_label crowding).

### 5. `stability_2region.png` — σ_μ vs BDT boundary (4 points)
- **READ:** Line+marker plot, σ_μ ∈ [2.9, 3.2]% across boundaries
  [0.81, 0.83, 0.86, 0.91]; Li2025 0.68% target as a dotted reference.
  Legend upper right.
- **VIOLATION (Cat C) — wasted vertical space.** ~80% of the plot below
  y=2.5 is empty (only the 0.68% target line). Tight axis limits would
  zoom into the data. Acceptable for showing the gap to the target —
  but the text-rendered values (2.9, 3.0, 3.18) at 0.45\linewidth are
  legible.
- **PASS:** Axis labels publication-quality, no overlap, no Axis 0.
- **Verdict:** CLEAN (Cat C suggestion only).

### 6. `validation_target.png` — three-bar comparison
- **READ:** Three vlines (width 40) at x=0,1,2 with values 3.06, 0.66,
  0.68 and the Li2025 dashed reference. Legend upper right.
- **VIOLATION (Cat A) — legend overlaps the σ_total bar.** The legend
  text "This analysis σ_total / σ_stat,data (Phase 3 baseline) / Li2025
  Tbl 1 target" sits in the upper-right where the σ_total bar reaches
  ~3.06. The legend frame is plotted AT the top of that bar; the box
  visibly cuts the bar. Use `mpl_magic(ax)` or `loc="center right"`
  to clear the bar.
- **PASS:** Axis labels are clean (`σ(ZH)/ZH [%]`); x-tick labels render
  `\sigma_{total}`, `\sigma_{stat,data}`, "Li2025 ref" correctly.
- **Verdict:** RESIDUAL (Cat A — legend overlap on flagship validation
  figure).

### 7–8. `m_recoil_postfit_high_mva.png` / `m_recoil_postfit_low_mva.png`
- **READ:** Stacked Delphes backgrounds (WW, ZZ, Zmumu, Rare) with red
  ZH+stack overlay; high-MVA peaks at 125 GeV (~24k events/GeV); low-MVA
  is broader, peaks at 130 GeV (~9k events/GeV).
- **VIOLATION (Cat B) — large empty axis region.** Both plots show the
  full [100, 150] GeV window even though all content is in [120, 145]
  GeV. ~40% of the panel left of x=120 is white space. Either zoom
  `ax.set_xlim(118, 148)` or label this as "fit window 100–150 GeV;
  display range 120–145 GeV". Per appendix "Axis ranges appropriate —
  data fills the plot area, no excessive whitespace."
- **VIOLATION (Cat B) — low-MVA legend overlaps stack near peak.**
  In `m_recoil_postfit_low_mva.png` the legend in upper right overlaps
  the rising tail of the stack at x∈[140, 150] — small but visible at
  0.45\linewidth.
- **VIOLATION (Cat A) — y-axis label misleading.** Label is
  "Events / GeV" but the underlying plotting passes raw bin yields
  (1 GeV bins, so the magnitude is correct but the histograms are NOT
  normalised by bin width). Looking at the code (`plots_inference.py:228`)
  — bins ARE 1 GeV wide so `Events / GeV` is mathematically OK. Downgrade
  to NOTE.
- **VIOLATION (Cat B) — label "ZH+stack (signal)" is opaque jargon.**
  The legend entry should be e.g. "ZH (CLD) + total bkg" or
  "Total prediction (ZH + stack)". Pre-fit/post-fit distinction is also
  unclear from the legend.
- **PASS:** Stack colours distinct; experiment label clean; no Axis 0;
  no negative bins.
- **Verdict:** RESIDUAL (Cat B — empty axis range, legend overlap on
  low-MVA, ambiguous legend label).

### 9–21. `impact_*.png` — 13 per-NP impact ratio plots
The 13 figures are: `impact_lumi`, `impact_bes`, `impact_sqrts`,
`impact_muon_scale`, `impact_muon_resolution`, `impact_mu_id_iso_eff`,
`impact_isr`, `impact_fsr`, `impact_norm_WW`, `impact_norm_ZZ`,
`impact_norm_Zmumu`, `impact_norm_Rare`, `impact_delphes_cld_env`.

Common to ALL 13:
- **VIOLATION (Cat A — RED FLAG, applies once across the set) — code
  identifiers in legends.** The legend entries use raw underscored
  Python names with `\_` LaTeX-escaping but no publication translation:
  `lumi`, `bes`, `sqrts`, `muon\_scale`, `muon\_resolution`,
  `mu\_id\_iso\_eff`, `isr`, `fsr`, `norm\_WW`, `norm\_ZZ`,
  `norm\_Zmumu`, `norm\_Rare`, `delphes\_cld\_env`. This is exactly
  the "raw `m_recoil` / `mu_id_iso_eff` underscores visible" Category-A
  red flag the validator was instructed to look for. **This is the
  single largest finding of the review.**
- **VIOLATION (Cat A) — main/ratio boundary tick collision.** The main
  panel's bottom y-tick label and the ratio panel's top y-tick label
  collide at the boundary on every figure. Most visible on `impact_lumi`
  (main "1.002" overlaps ratio "1.000"), `impact_mu_id_iso_eff` (main "0"
  overlaps ratio "1.0025"), `impact_norm_Rare` (main "0" overlaps ratio
  "1.02"). Code fix per `appendix-plotting.md` is a 2-line change:
  `ax_main.tick_params(labelbottom=False)` + ratio y-lim with margin.
- **VIOLATION (Cat A) — ratio panel y-range dominated by single-bin
  outliers on three figures.** `impact_muon_resolution.png` ratio panel
  spans [-50, +50] driven by one bin near x=140 with var/nom≈+45 (likely
  near-zero divisor); the rest of the ratio is invisible at this scale.
  `impact_fsr.png` ratio panel spans [0, 2] driven by edge-bin spikes;
  the central peak distortion is squashed into 0.5–1.5. `impact_delphes_cld_env.png`
  ratio panel spans [0, 2] for the same reason. Recommended fix: clip
  ratio bins where the nominal yield is below some threshold (e.g.,
  10 events) or zoom `rax.set_ylim(0.9, 1.1)` and let outlier bins fall
  outside the panel — caption then notes the tail is suppressed.
- **VIOLATION (Cat B) — large empty x-range.** All 13 plots show
  [100, 150] GeV; signal+stack content is concentrated in [115, 145]
  on the variations and [120, 140] on most ratios. Same as 7–8.
- **NOTE (per Phase 4 gate-5 requirement):** Each NP DOES have its own
  per-systematic figure (per CLAUDE.md gate 5). Count is correct (13
  shape NPs × 1 figure = 13 figures). The TYPE of figure (ratio panel
  with ±1σ shifts) is appropriate. The execution is what fails.
- **PASS:** sharex/hspace=0 implemented (no gap between main and ratio);
  experiment label on main panel only; no spurious "Axis 0" text was
  observed in the rendered PNGs (loc=0 + sharex sometimes triggers it,
  here it does NOT — small mercy).
- **Verdict (per figure, all 13):** RESIDUAL (Cat A — labels +
  boundary tick collision; subset Cat A — ratio outlier scaling).

---

## Section 3 — PDF rendering check

Read pages 1–35 of `ANALYSIS_NOTE_4a_v1.pdf` (806 KB, 41 pages total
incl. references and appendices).

**Composition:**
- Figure 1 (Phase-3 N-1 plots, page 7) IS rendered as a 1×3 composite —
  the typesetter honoured the COMPOSE annotation. Three panels visible
  at consistent height. The `8` is rendered as `1.×10^5` / `1×10^5`
  offset notation in panels (a) and (c) — that's a Phase-3 figure
  already on disk; it pre-dates Phase 4a. Out of scope for this review
  but flagged for typesetter regression cleanup.
- Figures 2 (cutflow waterfall), 3 (recoil mass at preselection),
  4 (m_μμ stack), 5 (p_Z stack), 6 (BDT diagnostic triplet) — all
  rendered as individual figures, presented as Phase-3 deliverables.
  Not Phase-4a's responsibility.
- Figure 7 (closure test) — Phase-3 figure, individual.
- Figures 8–16 (per-NP impact ratio plots, pages 17–25) — rendered
  INDIVIDUALLY at standard 0.45\linewidth. The text in the AN refers to
  them by Figure-N references. There is **no** 3×3 grid composite;
  the typesetter received either no COMPOSE annotation for these or
  ignored it. Per CLAUDE.md gate 5 the per-NP figures DO exist; whether
  they are composited is an AN-style question, not a plot-validator
  blocker.
- Figure 10 (page 19) shows a 2×2 LaTeX-composited grid of `norm_*`
  ratio plots — this WAS composited successfully. The 4 panels render
  at consistent height; spacing is uniform. Caption identifies panels
  by (a)/(b)/(c)/(d) — NOTE this conflicts with `appendix-plotting.md`
  "No `(a)`, `(b)` labels — use `(left)`, `(right)` in caption text"
  (Cat C; pre-existing AN style elsewhere also uses (a)/(b)/(c)).
- Figure 17 (NP impact ranking, page 27) renders at full \linewidth —
  the typesetter wrapped the flagship as wide. Text is legible; the
  code-identifier y-tick problem persists.
- Figure 18 (post-fit recoil, page 28) is a 1×2 LaTeX composite
  (high-MVA + low-MVA). Composition works; per-panel issues from
  Section 2 carry through.
- Figures 19 (gof toys), 20 (stability), 21 (per-mode), 22 (bias),
  23 (validation target) — individual figures, render fine size-wise
  but carry the per-figure issues called out in Section 2.

**Sizing:**
- All individually-included figures fit on page; no overflow.
- Composites (Fig 1, Fig 10, Fig 18) use `height=0.30\linewidth` /
  similar and fit. No 2×-the-linewidth blow-ups.
- Captions are 2–4 sentences each (compliant with appendix). Some
  captions still contain code names like `norm_Zmumu` in the body
  (Figure 10 caption page 19: "(a) `norm_Zmumu`: …"). This is
  **acceptable in captions** — `appendix-plotting.md` allows code
  identifiers in markdown body / captions when annotated as code (text
  font), it is the rendered figure axis/legend that must be
  publication-quality.

**Cut-offs / overflow:** None observed across pages 1–35.

---

## Section 4 — Findings

Listing only NEW findings beyond Section 2/3. RED FLAG = automatic
Category A per the agent definition. The arbiter is forbidden from
downgrading RED FLAG findings.

### RED FLAG (auto-Cat-A)

1. **RF1 — Code-variable identifiers visible in figure legends/labels.**
   13 per-NP impact figures + the NP impact ranking flagship figure (14
   figures total) render code-identifier strings (`mu_id_iso_eff`,
   `muon_resolution`, `delphes_cld_env`, `norm_WW`, `norm_ZZ`, `norm_Zmumu`,
   `norm_Rare`, `bes`, `sqrts`, `lumi`, `fsr`, `isr`) in legends and
   y-axis tick labels. The agent prompt explicitly listed this as a red
   flag: *"no raw `m_recoil`/`mu_id_iso_eff` underscores visible."*
   This is the dominant finding of the review.
   - **Fix:** define a `NP_LABELS = {"mu_id_iso_eff": r"Muon ID/iso eff.",
     "muon_resolution": r"$\sigma_{p_T}/p_T$", "delphes_cld_env":
     "Delphes–CLD envelope", "norm_WW": r"WW norm.", ...}` map in
     `_common.py`, look up the label in `plot_per_np_impact` and
     `plot_np_ranking`. Five-line patch.

### VIOLATION (A or B)

2. **V1 (Cat A) — Ratio-panel boundary y-tick collision (13 figures).**
   See L2 above. Fix is two lines in `_common.cms_label` (or in the
   ratio-plot helper): `ax_main.tick_params(labelbottom=False)` and
   ratio y-lim with margin (e.g., `rax.set_ylim(0.997, 1.003)` for the
   sub-percent NPs).

3. **V2 (Cat A) — Ratio-panel y-range dominated by single outlier bins
   on `impact_muon_resolution`, `impact_fsr`, `impact_delphes_cld_env`.**
   See item under figures 9–21. Fix: clip bins below a small-yield
   threshold or set `rax.set_ylim(0.9, 1.1)` and clip outliers visually
   with a caption note.

4. **V3 (Cat A) — Legend on `validation_target.png` overlaps σ_total
   bar.** See figure 6.

5. **V4 (Cat B) — `cms_label` defaults to `llabel="Simulation"`,
   producing "FCC-ee Simulation" instead of the conventions-required
   `"Delphes Simulation"` / `"CLD Simulation"` / `"Delphes vs CLD"`.**
   Affects ALL 21 PNGs. Fix in one place (`_common.cms_label` default
   or per-call argument).

6. **V5 (Cat B) — Legend overlap on `gof_toys.png`,
   `m_recoil_postfit_low_mva.png`, `per_mode_efficiency.png`.** Use
   `mpl_magic(ax)` after plotting (preferred) or move legends to a
   genuinely empty region.

7. **V6 (Cat B) — Excess empty x-range on the 13 impact figures and
   the 2 post-fit figures.** Display range [100, 150] when content is
   in [115, 145]; tighten `set_xlim` or note in caption.

### WARNING (B or C)

8. **W1 (Cat C) — `stability_2region.png` y-axis has ~80% empty space
   between data and target.** Acceptable for the gap-to-target story;
   tightening would compress the visual story.

9. **W2 (Cat C) — Composites use (a)/(b) labels instead of "(left)/(right)"
   in captions (Figure 10 caption).** Pre-existing style elsewhere in
   the AN; not blocking.

10. **W3 (Cat C) — Legend label `"ZH+stack (signal)"` on post-fit
    plots is jargon.** Use `"Total prediction"` or `"ZH (CLD) + bkg"`.

---

## Section 5 — Verdict

**RESIDUAL.**

The lint passes at exit 0 and most mechanical rules are honoured
(figsize, no titles, sharex+hspace, savefig+close, no `ax.text`/`ax.bar`/
`tight_layout`/`plt.colorbar`). The visual quality of the rendered PNGs,
however, fails on multiple Category-A axes:

- **One RED FLAG (RF1)** — code-variable identifiers leaked into 14
  figures' legends and tick labels. This is the explicit auto-Cat-A
  trip-wire from the agent definition.
- **Three further Cat A violations (V1–V3)** — ratio-panel boundary
  tick collision on every impact figure, ratio outlier scaling on three
  impact figures, and a legend overlapping the dominant bar on the
  flagship validation_target figure.
- **Three Cat B violations (V4–V6)** — wrong llabel default,
  legend-data overlap on 3 plots, excessive empty x-range on 15 plots.

**Recommended action.** Send back to executor for a single-pass fix:
1. Add `NP_LABELS` map and use it in `plot_per_np_impact` legend and
   `plot_np_ranking` y-tick labels (RF1, ~20 lines).
2. Add `ax_main.tick_params(labelbottom=False)` and a sensible
   `rax.set_ylim` to `plot_per_np_impact` (V1, 2 lines).
3. Add per-bin yield clipping or fixed `rax.set_ylim(0.9, 1.1)` for the
   three outlier-dominated figures (V2, ~5 lines).
4. Switch `validation_target` legend to `loc="center right"` or use
   `mpl_magic(ax)` (V3, 1 line).
5. Set `cms_label` default to `llabel="CLD signal + Delphes bkg"`
   (or per-figure as appropriate) (V4, 1 line).
6. Apply `mpl_magic(ax)` everywhere a legend is placed (V5, ~8 lines).
7. `ax.set_xlim(115, 148)` on impact and post-fit figures (V6, 1 line
   per call).

Total estimated agent time: under 30 minutes. After the fix,
re-render and re-compile the PDF; this review can be re-run with the
new artifacts.

The underlying physics analysis and the figure inventory are correct
(every NP has a figure, the bias/per-mode/stability/postfit plots all
exist and carry the right content). The issues are presentation —
which the appendix unambiguously classifies as Category A because the
figures are physics deliverables.
