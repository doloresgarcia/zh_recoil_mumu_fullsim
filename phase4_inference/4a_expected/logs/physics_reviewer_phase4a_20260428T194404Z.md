# Physics reviewer log — Phase 4a — session 20260428T194404Z

## Inputs read
- `agents/physics_reviewer.md` (agent definition; skeptical stance, statistical methodology check, suspiciously-good-agreement check)
- `prompt.md` (physics prompt: μμ-channel ZH recoil-mass measurement at FCC-ee, target 0.68% per Li 2025 Table 1)
- `phase4_inference/4a_expected/outputs/INFERENCE_EXPECTED.md` (artifact)
- `phase4_inference/4a_expected/outputs/ANALYSIS_NOTE_4a_v1.pdf` pages 1–40 (compiled AN, 41 pages total — last page is references)
- `phase4_inference/4a_expected/outputs/asimov_fit_results.json`
- `phase4_inference/4a_expected/outputs/np_impact_table.json`
- `phase4_inference/4a_expected/outputs/gof_results.json`
- `phase4_inference/4a_expected/outputs/bias_tests.json`
- `phase4_inference/4a_expected/outputs/systematics_validation.json`
- `phase4_inference/4a_expected/outputs/combine_crosscheck.json`
- `papers/2512.21290v2.pdf` pages 13–18 (Li 2025: Tbl 1 = 0.68% Z(μμ)H 240 GeV; Tbl 2 = bias-test reference values)

## Method
1. Read agent definition and physics prompt.
2. Read INFERENCE_EXPECTED.md in full.
3. Read PDF in two batches (1–20, 21–40).
4. Spot-checked machine-readable JSON (asimov fit, GoF, bias tests, systematics validation, np impact, combine crosscheck) against AN narrative — looking for inconsistencies between artifact-claimed numbers and underlying JSONs.
5. Cross-checked headline σ_stat,data only = 0.66% against Li 2025 Tbl 1 published 0.68%; verified the published number context (single-chain Delphes IDEA, BDT WP 0.83).
6. Suspiciously-good-agreement check: enumerated what the 3.4% match between σ_stat,data only and 0.68% does and does not constrain.

## Findings summary
- **REQUEST CHANGES** (verdict).
- 7 Category A: zero-shift shape NPs presented as drivers (A1); FSR rank-1 NaN-only impact (A2); pyhf-MINUIT vs scipy disagree 4× on σ on same workspace (A3); "independent closure" is half-stats consistency, not closure (A4); bias test is a copy of Li 2025, proxies are NaN (A5); chain-mismatch caveat omits 3 other configuration differences (A6); n_toys self-check 200 vs JSON 20 (A7).
- 7 Category B: σ_total framing leads abstract (B1); resolving-power on stat-only not total (B2); §3.1 self-check table contradicts the ✓ checkbox (B3); 5% delphes_cld_env proxy is implausible vs ~21% rough estimate (B4); top-5 NPs are dominated by NPs flagged as zero-shift (B5); 2-region stability scan is monotonic, not random — physics not MC-stat (B6); closure pull is single-seed (B7).
- 6 Category C: §6.10 prose ordering (C1); Yan 2016 footnote vs main (C2); Figure 17 NaN annotation (C3); abstract conclusion sentence (C4); eZ samples spot-check (C5); NP terminology cleanup (C6).

## Most damaging finding
A1: six of thirteen physics NPs have per-process inclusive-yield shifts numerically equal to zero (1.84e-16 floating-point noise, identical for ZH/WW/ZZ/Zmumu/Rare under +1σ and -1σ), and the artifact's §3.1 systematics validation table reports `+0.000%/+0.000%` for these six NPs across all five samples. Yet these same NPs occupy ranks 1, 5, 8, 11, 12, 13 of the impact ranking (with rank-1 FSR producing the dominant 1.001% contribution to σ_syst). This contradicts CLAUDE.md Phase 4 self-check rule (2) "the impact is non-zero in at least some bins". The σ_total = 3.06% headline cannot be defended physically as long as the rank-1 systematic produces zero template variation but non-zero impact-on-μ.

## Cross-check against the orchestrator's specific physics questions

- "Is the σ_total / σ_stat,data only framing honest?" — Technically yes (both numbers are reported, the smaller one is identified as binding). Rhetorically misleading (the abstract leads with the larger number) — see B1.
- "Is the chain-mismatch caveat properly addressed?" — Partially. AN §2.4 / §10.1 invoke the chain mismatch correctly, but only for the Delphes ↔ CLD detector envelope, not for the BDT operating point (0.86 vs Li 2025's 0.83), the optimiser, or the χ² coefficients — see A6.
- "Is the bias-test fallback physically defensible?" — No. The fallback is literally a copy of Li 2025 Table 2; the "anchored" column equals the "reference" column row-by-row. This is a citation, not a test — see A5.
- "Is the 2-region stability FAIL a real physics concern or MC-stat noise?" — Likely physics, not MC-stat. The four boundaries 0.81/0.83/0.86/0.91 give monotonically decreasing σ_μ (3.186%/3.173%/3.031%/2.901%). Random MC-stat scatter would not be monotonic — see B6.
- "Is the Combine cross-check deferral acceptable?" — No, but not for the reason the AN gives. The substitute test (pyhf-MINUIT vs pyhf-scipy) has FAILED (4× discrepancy on σ); deferring "Combine vs pyhf" while the substitute "pyhf vs pyhf" is broken is a fit-stability issue that must be resolved before Phase 4a PASS — see A3.
- "Is FSR at 1.00% the correct dominant NP?" — No. FSR templates are zero-shift per A1; the rank-1 1.001% is a single-sided NaN failure of the BB-lite optimiser per A2. In published similar analyses (Bernardi 2025 Tbl 11), the FSR contribution is sub-leading at ~0.05% combined.

## Suspiciously-good-agreement check
The 0.66% match to 0.68% (3.4% relative) is impressive but tests fewer things than it appears. σ_stat,data only is computed with BB-lite NPs FIXED (assumes BG perfectly known), so it is approximately resolution-of-signal-peak-limited. The 3.4% match constrains:
  - Signal yield × luminosity × acceptance (the procDict cross-section + luminosity × selection efficiency)
  - Signal recoil-mass resolution (CLD vs Delphes — the analyses use different signal sims)

The match does NOT constrain:
  - Backgrounds (frozen out by BB-lite NP fix)
  - Per-process normalisation priors (frozen out)
  - Detector-systematic envelope (currently zero-shift per A1)
  - Bias-test programme (NaN per A5)
  - Combine vs pyhf parity (failed per A3)

So the 3.4% match should be claimed as "yield × acceptance × luminosity calibration agrees with Li 2025 within 3.4%" — NOT as "the analysis reproduces Li 2025." This is a significant narrowing of the claim that the AN should make explicit.

## Output written
- `phase4_inference/4a_expected/review/physics/INFERENCE_EXPECTED_v1_PHYSICS_REVIEW.md` (full review)
- `phase4_inference/4a_expected/logs/physics_reviewer_phase4a_20260428T194404Z.md` (this log)

## End of session
