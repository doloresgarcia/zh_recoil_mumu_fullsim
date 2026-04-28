# Note writer (continue 2) progress log

Session: 2026-04-28T20:00:00Z

## Status

[x] §2 Data samples
[x] §3 Event selection (incl. P09abc N-1, P10 cutflow, P01/P02/P03 stacks, P04/P05/P06 BDT)
[x] §4 Corrections / unfolding (N/A rationale, ~500 words)
[x] §5 Statistical method (likelihood, channels, NP roster, sigma decomposition)
[x] §6 Systematic uncertainties — 10 subsections + budget narrative
[x] §7 Results (headline, NP impact ranking flagship, postfit flagship)
[x] §8 Goodness-of-fit (chi2 + saturated p-value)
[x] §9 Cross-checks (closure, stability, combine, per-mode efficiency, bias tests, theory scan, muon-scale scan)
[x] §10 Comparison to prior / theory
[x] §11 Validation target check
[x] §12 Conclusions + open Phase 4c items
[x] Appendix A — Sample inventory
[x] Appendix B — Per-NP impact table
[x] Appendix C — Machine-readable outputs
[x] Appendix D — Limitation index
[x] Appendix E — References (`# References {-}` + `::: {#refs} :::` placeholder for pandoc citeproc)

## Final counts

- Total lines: 1758
- Display equations ($$ blocks): 19 (target ≥ 8)
- Figures (![]): 44 figure references (target ≥ 22)
- Tables (caption ': '): 17 (target ≥ 8)
- Systematic subsections (## 6.X): 11 (= 10 NP sources + 6.11 narrative)
- "consistent with"/"compatible with"/"in agreement with" instances: 17

## Headline numbers reproduced verbatim from JSONs (no prose-derived numbers)

- mu_hat = 0.9999178677473054 (asimov_fit_results.json)
- sigma_total = 3.060% (asimov_fit_results.json sigma_total)
- sigma_stat = 2.982% (asimov_fit_results.json sigma_stat)
- sigma_stat_data_only = 0.6572% (asimov_fit_results.json sigma_stat_data_only)
- sigma_mcstat = 2.9092% (asimov_fit_results.json sigma_mcstat)
- sigma_syst = 0.6829% (asimov_fit_results.json sigma_syst)
- chi2_asimov / ndf = 0.000733 (gof_results.json chi2_ndf_asimov)
- saturated_two_nll_obs = 0.0723 (gof_results.json saturated_two_nll_obs)
- toy p-value = 1.000 (gof_results.json saturated_p_value)
- max anchored bias = 0.36% (Z-gamma) (bias_tests.json max_anchored_bias_pct)
- 2-region rel-var = 9.282% (stability_2region.json rel_variation)
- Combine substitute MINUIT sigma = 3.066% (combine_crosscheck.json pyhf_minuit.sigma_pct)

## Open issues for the typesetter

1. Figure paths: §3 references Phase 2 + Phase 3 PDFs via relative paths
   `../../../phase{2_exploration,3_selection}/outputs/figures/*.pdf`. The
   typesetter's `postprocess_tex.py` may need the Phase 2/3 figures
   sym-linked or copied into the `figures/` directory of Phase 4a so the
   pandoc → tex → pdflatex chain finds them. Alternatively the paths
   resolve at compile time if pdflatex is invoked from
   `phase4_inference/4a_expected/outputs/`.

2. The `<!-- COMPOSE: ... -->` annotations are inserted at every grouping
   point per the plan §F.composition_annotations. The typesetter should
   merge:
   - §3 P09abc N-1 triplet → 1×3 grid
   - §3 P04/P05/P06 BDT diagnostics → 1×3 grid
   - §6.3 4 per-process norm impacts → 2×2 grid
   - §7 NP-impact ranking flagship + 2 postfit flagships → 1 row, 3 cols
   - Appendix B 13 per-NP bin-by-bin impact figures → 4×4 grid (3 cells blank)

3. NaN treatment. Three NPs have asymmetric (one-sided) impact recoveries
   from the BB-lite-constrained workspace: `fsr` (up), `muon_resolution`
   (up), `delphes_cld_env` (both). The AN renders these as `(asym)` in
   tables and as `(asym, BB-lite incompatible)` in the prose. The
   typesetter should NOT auto-translate `(asym)` to `+nan%` — the
   rendering is intentional.

4. The boxed equation @eq:headline (line 1119) is a long single-line
   `$$ ... $$` display containing `\boxed{...}`. Pandoc + pdflatex should
   handle it directly (amsmath, no extra packages). If line wrapping is
   tight in the rendered PDF, the typesetter can break the boxed
   expression with `\\` inside.

5. The empty fig captions in the Appendix B 4×4 grid (e.g. `![lumi](...)`
   etc.) are intentional: the appendix is a visual contact-sheet of the
   13 per-NP impact figures. The detailed caption is in @tbl:syst_budget /
   @tbl:np_impact_full and in §[6]. If the typesetter wants a one-word
   caption per panel that's fine (e.g. "lumi NP", "BES NP", ...).

6. Cross-references `Figure @fig:xxx` — only used at sentence start.
   `@fig:xxx` (lowercase, mid-sentence) is used elsewhere. Verified
   no `[-@fig:...]` and no `@ref` inside `$...$` math.

7. Unicode `±`, `<`, `>`, `−`, `~` used outside math mode. Inside math
   mode `\pm`, `\leq`, `\geq`, `-`, `\sim` are used — but the
   project CLAUDE.md is clear that the *standalone* `$\pm$` etc. is
   forbidden; the use in display equations like `(1 \pm 1\times 10^{-5})`
   is correct.

8. Heading `# References {-}` plus `::: {#refs} :::` block at end —
   pandoc-citeproc auto-fills the bibliography from `references.bib`
   when the AN is compiled with `--citeproc --bibliography references.bib`.
