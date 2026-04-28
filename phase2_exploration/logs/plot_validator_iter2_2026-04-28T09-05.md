# Plot validator iter-2 spot-check log

**Session:** 2026-04-28T09:05
**Scope:** Re-verify the six Cat A findings from iter 1.

## Actions taken

1. Read iter-1 findings: `phase2_exploration/review/validation/EXPLORATION_PLOT_VALIDATION.md`.
2. Read plotting standards: `methodology/appendix-plotting.md`.
3. Read updated plotting script: `phase2_exploration/src/plot_all.py`.
4. Read updated artifact: `phase2_exploration/outputs/EXPLORATION.md`.
5. Listed regenerated figures with `ls -la phase2_exploration/outputs/figures/`:
   confirmed `F09a_m_mumu_signal_zoom.{pdf,png}` and
   `F09b_m_recoil_signal_zoom.{pdf,png}` exist; old
   `F09_gen_truth_signal.*` is removed.
6. Visually inspected the regenerated PNGs:
   - F01 (m_recoil unboost compare) — clean overlay of three variants,
     legend top-right, no data overlap.
   - F02 (psort diagnostic) — `mpl_magic` extends y-axis, legend now
     fits with no data overlap.
   - F09a (m_μμ zoom) — single-panel, exp_label present, Z peak.
   - F09b (m_recoil zoom) — single-panel, exp_label present, Higgs
     peak; bin extension to [118, 142] hides overflow arrows.
   - F10 (m_recoil sig vs bkg) — step lines, no error bars, y starts at 0.
   - F11 (m_μμ sig vs bkg) — step lines, no negative excursion.
   - F12 (p_Z sig vs bkg) — step lines, sharp ZH peak at 51 GeV.
   - F13 (cos θ_miss sig vs bkg) — step lines, no nonsensical bars.
   - F14 (auc ranking) — no "Axis 0" text artifact, x-axis variable
     names rotated 45°, legend in upper-right.
7. Verified EXPLORATION.md updates via `grep -n`:
   - §5.1 caption now cites σ_gauss values 1.16 / 2.04 / 0.85 GeV
     (lines 173-184) and the table (lines 186-190).
   - §5.2 line 223 reads "kinematic edge ≈ 51 GeV"; the "60 GeV"
     mention at line 206 is the leading-muon p in F02 (correct).
8. Ran `pixi run lint-plots`: exit 0, 0 violations on 8 files.
9. Wrote `EXPLORATION_PLOT_VALIDATION_iter2.md`.

## Verdict

CLEAN. All Cat A findings resolved. Phase 2 plot validation passes.
