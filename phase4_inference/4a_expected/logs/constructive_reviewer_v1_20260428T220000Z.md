# Constructive Reviewer — Phase 4a — Session log

**Session:** v1 — 2026-04-28 22:00 UTC
**Role:** Constructive (good cop / Cat-A-eligible)
**Phase:** 4a Expected Inference
**Output:** `phase4_inference/4a_expected/review/constructive/INFERENCE_EXPECTED_v1_CONSTRUCTIVE_REVIEW.md`

## Files read in full (Read tool, no line limits)

- `agents/constructive_reviewer.md` (role definition + prompt template)
- `methodology/06-review.md` (full §6.1-6.8)
- `phase4_inference/CLAUDE.md`
- `phase1_strategy/outputs/STRATEGY.md` (offsets 1-500, 500-1200; ~38k tokens — read in chunks)
- `phase1_strategy/CLAUDE.md` (auto-loaded as reminder)
- `phase4_inference/4a_expected/outputs/INFERENCE_EXPECTED.md`
- `phase4_inference/4a_expected/outputs/ANALYSIS_NOTE_4a_v1.pdf` pages 1-15, 15-25, 25-40 (40 pages total, all read)

## Files inspected via shell

- `phase4_inference/4a_expected/outputs/` — directory listing (figures, JSONs, AN sources)
- `phase4_inference/4a_expected/outputs/figures/` — confirmed all impact_*.pdf/png exist (FSR, ISR, BES, mu_*, norm_*, lumi, etc.)
- `phase4_inference/4a_expected/logs/` — confirmed executor + note-writer + typesetter logs exist
- `phase4_inference/4a_expected/review/` — confirmed only `physics/` and `validation/` subdirs existed; created `constructive/`

## Key findings (summary, full text in review)

### Cat A (3)

1. **FSR rank-1 NP one-sided recovery.** Δμ_up = (asym), Δμ_dn = +1.001%
   → max|Δμ| = 1.001% saturates σ_syst. BB-lite optimiser fragility on
   5/13 NPs. Required: re-run FSR with robust optimiser (~30 min) or
   reclassify σ_syst as upper bound.
2. **Bias-test "anchored proxy" + per-mode efficiency table tautology.**
   Tables 10 + 11 are byte-identical to Li2025 Tbl 2 (proxy column all
   `(asym)`, anchored column = Li2025 × 1). Text presents as PASS for
   "this analysis"; reader cannot distinguish. Required: relabel as
   "Li2025 reference (truth-matched test deferred to Phase 4c)" and
   remove PASS verdict.
3. **Combine [D8] silently deferred to Phase 5.** STRATEGY §7.2
   binding "Combine cross-check at Phase 4a"; AN §9.3 "deferred to
   Phase 5". Substitute (MINUIT vs scipy) FAILS at 294% disagreement.
   Required: formal [D] revision in COMMITMENTS, replace PASS verdict.

### Cat B (5)

- B1. BDT-boundary stability gate FAIL deferred to 4c on unverified
  hypothesis — recommend BB-lite-frozen rel-var test (~30 min).
- B2. σ_stat,data only validation partially tautological by Asimov-on-
  matched-cutflow construction — add disambiguation paragraph.
- B3. σ_total path to 1.13% framed as "one re-run away" without
  cluster-hours — add resource estimate.
- B4. Tighter muon-scale (1e-6) and per-process (0.5%) priors are NOT
  improvement opportunities; scans show priors are in flat plateau.
  Recommend "what is *not* the path forward" framing in §12.
- B5. BB-lite optimiser fragility (38% NP failure rate) needs concrete
  Phase 4b mitigation plan, not one-line stub.

### Cat C (7)

- C1. Abstract qualifier on "10% rel-tol gate".
- C2. σ_syst quadrature without FSR (asym) parenthetical.
- C3. Resolving power: present σ_total alongside σ_stat,data only.
- C4. §10.2 needs concrete recipe of which 3 changes deliver Li2025-
  comparable σ_syst.
- C5. Fig. 23 broken-axis to keep σ_total bar visible.
- C6. 2D fit stretch goal not tracked anywhere — add to COMMITMENTS.
- C7. Per-bin Δm_recoil at event level instead of zero-shift template
  tables.

## Recommendations cascade (full in review §3)

- **Phase 4b:** robust optimiser prerequisite, σ_total toy validation,
  500+ toys for GoF, BB-lite-frozen stability re-test.
- **Phase 4c:** histmaker re-run as the single dominant work item;
  Combine here NOT Phase 5; truth-matched bias test sanity (5500 events
  per mode achievable); revisit σ_syst vs σ_stat ratio for binding-
  sanity check.
- **Phase 5:** Combine moved to 4c, narrative coherence with Change Log,
  Phase 4a/4b/4c bar chart, resolving-power on σ_total + σ_stat,data only.

## Verdict

**ITERATE.** Three Cat A all under 1 hour of agent time each (Sec.
6.5.1 dismissal rule applies). Strengths S1-S7 are non-trivially good
— the analysis is honest about σ_total = 3.06% and the chain-mismatch
caveat is repeated five times. Once the FSR (asym), bias-test
tautology, and Combine [D] are resolved, this is a clean Phase 4b
launch.

— Constructive Reviewer
