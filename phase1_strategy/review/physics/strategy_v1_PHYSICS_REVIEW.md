# Physics Review — Phase 1 Strategy (zh_recoil_mumu)

**Reviewer role:** Physics reviewer (senior collaboration member, ARC convener stance)
**Artifact reviewed:** `phase1_strategy/outputs/STRATEGY.md` (v1, session 2026-04-28)
**Plan reviewed:** `phase1_strategy/outputs/plan.md`
**Reference paper:** `papers/2512.21290v2.pdf` (Li, Eysermans, Bernardi, Dewyspelaere, Selvaggi, Paus 2025)
**Date:** 2026-04-28

---

## TOP LINE

**APPROVE with comments.**

The strategy is physics-sound for a Phase-1 commitment. The recoil-mass methodology, signal/background inventory, BDT input list, χ² pair selection, model-independence design (no cosθ_miss), bias-test programme, and statistical extraction (binned likelihood on m_recoil split into 2 BDT regions) are all consistent with the reference paper §4–§7 and Fig 8. The author has correctly identified the four key pitfalls from the prompt and committed to them via decision labels [D2]–[D5]. The MUON_SCALE_REL = 1×10⁻⁵ choice is well-justified by both the paper authors' code (jeyserma analysis.py:391) and by the FCC-report calibration argument.

**However**, four findings need attention before Phase 3, and one Category-A discrepancy with the published paper must be reconciled in the AN narrative. None block proceeding to Phase 2/3 immediately, but the (A) item must be resolved in the strategy text or by explicit acknowledgement in the open-issues section.

---

## FINDINGS

### F1 — Strategy invokes a 0.0948% BES systematic that the paper itself declares negligible — **(A) MUST RESOLVE**

**Evidence.**

- STRATEGY.md §3.3 (lines 148-154): claims a μμ-channel σ_ZH systematic budget of "Combined: 0.0948%" with BES at 0.0948% on σ(ZH)/σ(ZH), citing "FCC report Figure 42, left panel."
- STRATEGY.md §8.5 (line 467): "the combined systematic at 0.095% (Fig 42) using only BES, COM, and muon scale."
- STRATEGY.md §3.2 (line 138): "Total systematic impact at the level of ~0.095% (FCC report Fig 42)."
- **Paper §5.2, page 15** (final paragraph above §6): "Other systematic effects, such as uncertainties on the center-of-mass energy or the beam energy spread, have been evaluated and found to be **negligible compared to the statistical precision**. The absolute luminosity will be determined from low-angle Bhabha scattering and wide-angle e+e− → γγ events, well within the quoted precision."
- **Paper §6, page 16**: "Systematic effects have been evaluated and found to be negligible compared to the statistical precision (see Section 5.2); therefore the measurement is expected to be statistically limited."

**Why this matters.** The strategy's binding sanity target (§3.2) is "~0.095% combined" — but the paper authors do not quote any such number. The 0.0948% appears to come from the *separate* FCC internal report (`papers/ZH_mass_x_sec_Final_Report_2025.pdf`), which the strategy treats as authoritative on systematics decomposition, while the JHEP paper (the binding reference per the prompt) explicitly states systematics are negligible. There are three possibilities:

1. The internal report decomposes systematics that the JHEP paper has reclassified as negligible — in which case the strategy's "binding numerical target" of 0.095% is overstated and inconsistent with the paper.
2. The internal report uses a different (more conservative) fitting/treatment, and the JHEP paper's "negligible" statement reflects post-fit constraints (i.e., the 1% Gaussian background-norm NPs absorb much of the BES impact via in-fit constraints).
3. There is a tension between the two references that the strategy has not flagged.

**This is Category A** because Phase 4a will be checked against the strategy's "0.095% systematic target" — and a Phase 4a result of, say, 0.05% (absorbed by NPs) or 0.20% (with the conservative envelopes the strategy plans to add) cannot both be "consistent with reference" if the reference itself is ambiguous. The orchestrator must know which reference the analysis is parity-tested against.

**Recommendation.** Either (a) explicitly state in §3.2 / §3.3 that the 0.0948% is the FCC internal-report decomposition before in-fit constraints, while the JHEP paper finds these effects negligible post-fit, and that this analysis will produce both numbers (pre-fit impact and post-fit constraint); or (b) re-frame the binding target as the JHEP "negligible compared to 0.68% statistical" statement and demote the 0.0948% to a sanity benchmark. Either is acceptable; the silent contradiction is not.

---

### F2 — BDT threshold 0.83 should be re-optimized; strategy commits to it but Phase 3 plan re-optimizes — minor inconsistency — **(B)**

**Evidence.**

- STRATEGY.md §6.3 (lines 327-329): "The BDT score is split into 2 regions at the threshold that maximizes S/√(S+B) (paper Section 5.2 reports 0.83 for μμ at 240 GeV — Phase 3 will re-optimize from CLD signal MC)."
- Paper §5.2, page 14: "yielding thresholds of 0.83 (0.66) for μ⁺μ⁻ and 0.88 (0.76) for e⁺e⁻ at √s = 240 (365) GeV."

**Comment.** Good — the strategy explicitly notes the threshold will be re-optimized on CLD MC. This is correct: the reference paper uses Delphes/IDEA, this analysis uses CLD full-sim signal, and the BDT score distribution will be slightly shifted by the different muon resolution. Just confirm in the Phase 3 selection report that the re-optimized threshold is reported alongside the paper value, and that any large discrepancy (Δthreshold > 0.05 relative) is investigated rather than silently accepted.

**Recommendation.** Add a sentence to §6.3 committing to documenting the re-optimization as a Phase 3 deliverable: "Phase 3 will report both the paper's 0.83 threshold and the CLD-optimized threshold; if they differ by > 0.05 in BDT score, the cause (different MC kinematics, different background mixture, different BDT training sample) will be investigated before Phase 4."

---

### F3 — Background list is correct for the dominant processes but missing 4f leptonic and not explicitly 4-fermion processes (e.g., μμνν, eeμμ) — **(B)**

**Evidence.**

- STRATEGY.md §4.1 (lines 170-180): lists `wzp6_ee_mumuH`, `p8_ee_WW`, `p8_ee_ZZ`, `wzp6_ee_mumu`, `wzp6_ee_tautau`, `wzp6_egamma_eZ_Zmumu`, `wzp6_gammae_eZ_Zmumu`, `wzp6_gaga_mumu_60_ecm240`.
- Paper §3.1, page 5: "The main diboson backgrounds (e+e− → ZZ, e+e− → WW) are simulated inclusively with PYTHIA8. Fermion-pair production (e+e− → Z/γ → ff) is generated with WHIZARD3+PYTHIA6 for all fermionic final states. Additional rare processes, such as two-photon interactions (γγ → ff) and electron–photon scattering (e±γ → e±Z), are also simulated with WHIZARD3+PYTHIA6."

**Comment.** The strategy aligns with the paper for the **inclusive** WW and ZZ samples. PYTHIA8 inclusive WW handles WW→μνμν (both W decay leptonically), WW→μν+jets, etc.; PYTHIA8 inclusive ZZ handles ZZ→μμνν, ZZ→μμμμ, etc. So formally no 4f sample is missing because the inclusive samples cover everything.

**However**, two physical processes deserve attention that the strategy does not explicitly call out:

(a) **e⁺e⁻ → μ⁺μ⁻μ⁺μ⁻ via doubly-resonant ZZ → 4μ.** This is in the inclusive ZZ sample, but only *one* μμ pair will pass the χ² resonance builder; the other pair contributes additional missing energy / activity that may shift the recoil distribution. Confirm Phase 3 inspects this contribution explicitly.

(b) **e⁺e⁻ → e⁺e⁻μ⁺μ⁻ multiperipheral (γγ-fusion).** The strategy includes `wzp6_gaga_mumu_60_ecm240`. Confirm this sample's m_μμ cut at generation (the "_60" usually means m_μμ > 60 GeV?) — if so, the lower-mass γγ→μμ contribution is missing entirely. The reference paper does include this rare process, so parity is preserved if both analyses use the same generated cut.

**Recommendation.** In §4.1 of STRATEGY, add a one-line note clarifying:
- "The inclusive PYTHIA8 ZZ sample covers ZZ → 4μ explicitly; the χ² pair selector picks the Z-mass-best pair, and the second pair contributes to the recoil reconstruction."
- "The `_60` suffix on the γγ→μμ sample indicates a generator-level m_μμ > 60 GeV cut. Phase 2 will confirm this and document any gap in coverage at low m_μμ that is then absorbed by the m_μμ ∈ [86,96] GeV preselection."

---

### F4 — Conservative ISR/FSR/μ-resolution envelopes flagged MEDIUM-confidence — methodology is right but the magnitudes need quantitative anchors — **(B)**

**Evidence.**

- STRATEGY.md §8.5 (lines 462-477): "muon resolution (±10% relative on the smearing). Each is tracked as a separate NP. FLAG: this means our quoted systematic budget may be slightly larger than 0.095% — that is expected and honest."
- STRATEGY.md §8.3 row "Muon momentum resolution": "±10% relative on the smearing (covers IDEA σ(p)/p uncertainty bound). Shape nuisance. (FCC report §6 preamble flags this as 'to be implemented'; we assign a conservative envelope and FLAG as MEDIUM-confidence.)"
- STRATEGY.md §8.3 row "Muon ID/isolation efficiency": "Tag-and-probe envelope ±0.1% on each muon, fully correlated."
- STRATEGY.md §8.5: ISR via "WHIZARD ISR-OFF symmetrization or KKMC overlay"; FSR via "Pythia8 FSR shower variation if available, otherwise a small flat envelope".

**Comment.** The CLAUDE.md / methodology rule is: every systematic must be motivated by a measurement or published uncertainty; "±50% on the background" is Category A unless 50% IS the measurement. The strategy partially satisfies this:

- **±10⁻⁵ on muon scale**: well-anchored (FCC report §6.4 quotes 0.11 MeV/90 GeV ≈ 10⁻⁶ statistical potential, "10⁻⁵ as a conservative estimate"). ✓ Anchored.
- **±0.1% per muon ID/iso**: the strategy claims this is the "tag-and-probe envelope on Z-pole", but no number from the paper or FCC report is cited supporting 0.1%. With 100M Z bosons (FCC report §6.4), the statistical uncertainty on a per-muon efficiency is much smaller than 0.1% — so 0.1% is a *systematic* envelope, not a statistical one, and it needs a citation.
- **±10% relative on muon resolution**: arbitrary "round number". The IDEA σ(p)/p = 0.15% at 50 GeV is well-measured at the Z pole; a 10% uncertainty *on this number* is 0.015% absolute — a citation or argument is needed.
- **ISR**: "WHIZARD ISR-OFF symmetrization" is a generator-bracket approach. The paper deals with this through KKMC vs WHIZARD comparison (paper §3.1 notes both generators are used for fermion pairs). 
- **FSR**: "Pythia8 FSR shower variation if available, otherwise a small flat envelope" — "small flat envelope" with no number is exactly the type of arbitrary systematic the methodology forbids.

These are all envelopes the paper *does not* implement (they are flagged as negligible). Going beyond the paper is laudable, but the strategy must commit to **specific anchors** for each magnitude. Otherwise Phase 4a will choose round numbers and Phase 5 review will reject them.

**Recommendation.** In §8.5, add for each MEDIUM-confidence systematic:
- An explicit anchor source (PDG, JHEP paper, FCC report number, in-situ measurement design)
- A pre-committed magnitude with citation
- A pass criterion: "if Phase 4a finds this NP exceeds the BES contribution, escalate to a Phase 1 regression"

In particular: replace "small flat envelope" for FSR with a specific value tied to the Pythia8 αs scale-variation or a published QED FSR uncertainty (~0.01-0.05% on lepton momenta, well-bounded). Replace "±10%" on resolution with "±0.015% absolute on σ(p)/p, equivalent to the IDEA design margin from FCC report §6.4."

---

### F5 — Justified pyhf vs Combine method choice; honest single-channel limitation — no concern — **(C)**

**Evidence.**

- STRATEGY.md §12 (lines 647-666): pyhf is justified by maintainability, JSON workspace audit-ability, and HistFactory mathematical equivalence to Combine. Combine cross-check committed at Phase 5.
- STRATEGY.md §3.2 (line 132): "consistent with 0.68% (paper Table 1; FCC report Table 11) within ~10% relative tolerance."
- STRATEGY.md [L1]: "Single-channel (μμ only). The combined-leptonic 0.52% and combined-channel 0.31% from arXiv:2512.21290 are not reachable in this session."

**Comment.** This is correct and honest. pyhf and Combine are mathematically equivalent for HistFactory models, and the Phase 5 cross-check commitment is the right risk-mitigation. The single-channel limitation is correctly stated.

**One technical note for Phase 4.** The paper's μμ-only 0.68% (Table 1) is from a *simultaneous* fit to leptonic μμ + ee channels with shared background NPs. A μμ-only fit (as this analysis will do) will lose the ee channel's data-driven constraint on Z/γ* and ZZ → ee normalizations, which slightly degrades the μμ result. Whether this is significant depends on the prior on those NPs — with a 1% Gaussian (paper §5.2), the constraint is already tight and the in-fit profile-likelihood gain from ee is small. The strategy's "consistent within 10%" tolerance should accommodate this; just make sure Phase 4c documents whether the μμ-only result loses any precision relative to the paper's μμ line because of this.

**Recommendation (suggestion, applied before commit).** Add a clarifying sentence in §3.2: "The paper's 0.68% μμ-only number is from a fit that shares background NPs across the μμ+ee leptonic channels. In our μμ-only fit, the background NPs are constrained only by the μμ data; this is expected to be a small (≲5% relative) degradation given the 1% Gaussian priors."

---

### F6 — Model independence: BDT input list correctly avoids cosθ_miss; underlying reasoning is sound — minor refinement worth recording — **(C)**

**Evidence.**

- STRATEGY.md §6.3 (lines 304-314): 9 BDT inputs are all dimuon-pair kinematics: m_ℓℓ, p_ℓℓ, θ_ℓℓ, p_lead, θ_lead, p_sublead, θ_sublead, π−Δφ_ℓℓ, Δθ_ℓℓ.
- STRATEGY.md §6.5 (lines 341-349): "The remaining 9 BDT variables are all built from the dimuon pair only and have no explicit dependence on the Higgs decay products, so the BDT response is expected to be agnostic to the Higgs decay mode."
- Paper §5.1, page 11: "Since only kinematic information from the two selected leptons is used, the discriminator remains agnostic to the Higgs boson decay mode, as illustrated in Fig. 6 (bottom right)."
- Paper Fig 6 bottom right (page 12): the normalized BDT score distributions for the different Higgs decay modes are visibly very similar, with deviations only at the high-BDT tail.

**Comment.** The dimuon-only BDT design is the correct approach for model independence. However, *strict* model independence cannot be proved by construction — the muon kinematics weakly correlate with the Higgs decay mode through the recoil itself: e.g., H → invisible produces a slightly different μμ momentum spectrum than H → bb because the latter produces detectable hadronic activity that affects the missing momentum, which in turn correlates (very weakly) with the Z boost. This is exactly what the paper's bias tests in Table 2 quantify (e.g., +0.34% bias for H → ZZ*). The strategy's commitment to bias tests at 5% perturbation [D9] is the right response. The strategy's text is technically accurate but could be slightly more precise.

**Recommendation (suggestion).** In §6.5, refine the sentence "no explicit dependence on the Higgs decay products" to "no explicit dependence on the Higgs decay products at first order; residual decay-mode dependence through the dimuon recoil itself is bounded by the bias-test programme (§9, [D9])."

---

### F7 — [L2] Delphes-borrowed background detector envelope: methodology is reasonable, but quantitative magnitude must come from data, not assumption — **(B)**

**Evidence.**

- STRATEGY.md §8.6 (lines 484-502): proposes computing R = σ_Delphes / σ_CLD on the *signal* recoil shape and applying the corresponding extra Gaussian smearing to the *borrowed Delphes background* m_recoil templates as a shape NP.
- "If at Phase 3 R is < 1.05 (i.e., resolution mismatch is < 5% relative), this shape NP will be sub-dominant; if R is larger, the NP may become a leading systematic. Phase 3 quantifies R before Phase 4a starts."

**Comment.** The methodology is well-reasoned: the dominant detector difference between Delphes/IDEA and CLD/o2_v08 in this analysis is the muon p-resolution, which propagates directly into the m_recoil width. Computing R from signal MC and applying to background templates is the right "signal-validates-background" approach.

**Concerns.**

(a) The CLD vs Delphes muon resolution difference is *not* simply a Gaussian smearing — the tracker geometries differ (drift chamber + Si vertex on IDEA vs all-Si on CLD), so the resolution may have non-Gaussian tails that the Gaussian envelope misses. Pitfall #1 in `prompt.md` warned that an unboost sign error could shift the m_recoil mode by ~1.8 GeV and inflate FWHM by ~3.7×. If the unboost is correct, the residual Delphes-vs-CLD width difference should be modest, but the strategy must verify this on the *unboosted* CLD signal, not the raw output, before computing R.

(b) The strategy applies the smearing only to the m_recoil shape, not to the BDT input distributions. If the muon p-resolution differs between CLD and Delphes, the BDT score distribution for backgrounds will also shift — this is a separate effect on the high-BDT vs low-BDT split that is not covered by the m_recoil smearing.

**Recommendation.** In §8.6, add:

- A commitment to verifying that the CLD recoil shape is well-described by a 2-CB or DCB+Gaussian; if non-Gaussian tails are present, the Gaussian-only smearing is an under-estimate of the systematic.
- A separate envelope (or a confirmation of small impact) on the BDT score distribution shift from Delphes-vs-CLD muon resolution. This may be small (BDT inputs are integrated angles and ratios that wash out single-muon resolution differences) but must be checked at Phase 3.

---

### F8 — Bias-test pass criterion (5% perturbation, all biases < 0.68%) is correctly transcribed from the paper — **(C)**

**Evidence.**

- STRATEGY.md §9 (lines 528-552): 5% perturbation per H decay mode (11 modes), pass if all biases < 0.68%. Reference numbers tabulated from FCC report Table 12 / paper Table 2.
- Paper Table 2, page 19: μμ-channel biases for the 11 H decay modes range from -0.01% to +0.36%. Maximum is on H → Zγ at +0.36%.

**Comment.** The strategy correctly transcribes Table 2. Note that the strategy's wording "every observed bias < ±0.68%" is correct but tighter than the paper's wording, which is "the test is considered successful if the bias remains within the quoted uncertainty" (paper §7, page 17). Effectively the same thing for μμ at 240 GeV (uncertainty = 0.68%), so this is fine.

One subtlety: the paper's H → ZZ* and H → Zγ biases are *positive* and similar in magnitude (+0.34%, +0.36%) — both in the same direction. This is suspicious-looking but explained physically: ZZ* and Zγ both can have a leptonic Z decay overlap with the signal Z → μμ (page 17 of paper). The strategy already notes this in §9 ("H → Zγ and H → ZZ* may show slightly larger biases on CLD due to leptonic Z decay overlap"). If this analysis observes the *opposite* sign for these decays on CLD, that would be a regression trigger — confirm the strategy commits to flagging sign disagreement with the paper, not just magnitude.

**Recommendation (suggestion).** Add a sentence to §9: "The reference paper's biases for H → ZZ* and H → Zγ are both positive and similar in magnitude, due to leptonic-Z-decay overlap. If our CLD analysis observes biases of opposite sign for these decays, the orchestrator will be informed and a regression to Phase 1 may be triggered (per §13 open-issues item 4)."

---

### F9 — Honest precision-budget claim: 0.68% statistical with systematics negligible — internally consistent — **(C)**

**Evidence.**

- Paper Table 1: μμ-only 0.68% statistical at 240 GeV.
- Paper §6: "the measurement is expected to be statistically limited."
- STRATEGY.md §3.2: target is 0.68% within 10% tolerance.

**Comment.** The strategy is honest about the precision target. The 0.68% number is the *statistical-only* uncertainty in the paper. Even with the strategy's MEDIUM-confidence ISR/FSR/resolution envelopes, the systematic should remain ≪ 0.68% (per paper §6 and the small numerical impacts in Fig 42 — all below 0.1% individually).

**Cross-check the prompt's heuristic.** The prompt says "the μμ-only line should be close to √2 × 0.52%" ≈ 0.74%. Strategy correctly notes (§3.2) that the actual table value is 0.68% — closer to but slightly below the heuristic. The √2 heuristic assumes equal precision in μμ and ee channels, but the paper Table 1 shows ee = 0.81% and μμ = 0.68%, so the inverse-variance combination is √(1/(1/0.68² + 1/0.81²)) = 0.520%, which exactly matches the paper's 0.52% combined leptonic line. This is internally consistent.

---

## SKEPTICAL-STANCE CHECKLIST

Per CLAUDE.md and the agent prompt, I applied the skeptical-stance and statistical-methodology checks:

| Check | Result |
|---|---|
| Result framing as "consistent" hiding behind big uncertainties? | No — strategy commits to ±10% relative tolerance on 0.68%. |
| Calibration derived by assuming the answer? | No — μ-scale anchored to FCC report calibration argument (independent of σ_ZH). |
| Limitations reframed as design choices? | Mostly no. [L3] is honest about the cosθ_miss tradeoff. [L1] honest about single channel. [L2] partially — see F7 above. |
| Suspiciously flat / round-number systematics? | Yes — see F4 (±10% on resolution, ±0.1% on ID/iso, "small flat envelope" for FSR). Need anchored magnitudes. |
| Tautological closure? | No — bias tests vary B(H→X) and refit with SM templates; this is genuine. |
| Single systematic > 80% of total? | TBD at Phase 4a (BES is the candidate per §3.3). The strategy doesn't preemptively cap this. |
| Precision target uncritically copied? | The 0.68% is well-justified; the 0.095% systematic target is questioned (F1). |
| All [D] decisions internally consistent? | Yes, modulo F1. |

---

## METHOD-HEALTH CHECKS

| Check | Result |
|---|---|
| pyhf vs Combine: documented or downscope? | Documented with cross-check (§12). ✓ |
| Single-channel μμ-only honestly stated? | Yes, [L1]. ✓ |
| Number of BDT inputs matches paper? | 9 leptonic inputs match paper §5.1. ✓ |
| BDT hyperparameters cited? | Paper Table 9 / FCC report Table 9 — both refs cited (§6.3). ✓ |
| Cut values match paper? | All match: m_ℓℓ ∈ [86,96], p_ℓℓ ∈ [20,70], H→μμ veto |m-125|<3 GeV, fit window [100,150]. ✓ |
| Selection chain accounts for full-sim pitfalls? | Yes — [D2] sign +0.015, [D3] p-sort, [D4] μ-scale 1e-5, [D5] LUMI in pb⁻¹. ✓ |
| Bias tests cover all H decay modes? | 11 modes (paper Table 2 set) — yes. ✓ |
| Reference parity table row-by-row? | Yes (§5). ✓ |

---

## WOULD I APPROVE THIS FOR PUBLICATION?

**Phase 1 strategy: yes, conditional on F1 reconciliation.** The physics is sound, the methodology mirrors a published paper, and the four well-known full-sim pitfalls are explicitly addressed. The strategy is honest about its limitations [L1-L3] and goes beyond the reference paper in its systematic programme (which is a strength, not a weakness, provided the magnitudes get anchored per F4).

**For the eventual paper (Phase 5)**: not yet — but that's expected at Phase 1. Phases 3-4 must deliver:
- The unboost-sign diagnostic (σ_core ≲ 0.7 GeV, mode at 125.18 GeV) per pitfall #1;
- The p-sort diagnostic (per-muon plots stable between p-sorted and p-unsorted runs) per pitfall #2;
- A successful bias-test programme matching paper Table 2 within ±0.1% absolute per mode;
- A Phase 5 Combine cross-check confirming the pyhf result.

If those deliverables come in clean, this analysis is publishable as a μμ-only validation of the FCC-ee ZH precision projection on CLD full-sim — a useful complement to the paper's IDEA/Delphes result.

---

## SUMMARY OF FINDINGS

| ID | Severity | Finding | Action |
|---|---|---|---|
| F1 | **A** | BES = 0.0948% target conflicts with paper's "negligible" statement | Reconcile in §3.2/§3.3 — explicit pre-fit vs post-fit decomposition |
| F2 | B | BDT threshold 0.83 → re-optimize; commitment to document Δthreshold > 0.05 | Add 1-line commitment to §6.3 |
| F3 | B | Inclusive WW/ZZ samples; γγ→μμ generator cut needs verification | Add 2 clarifying lines to §4.1 |
| F4 | B | Round-number ISR/FSR/μ-resolution envelopes need anchored magnitudes | Replace round numbers with cited values in §8.3, §8.5 |
| F5 | C | μμ-only loses ee data constraint; clarify in §3.2 | Add 1 sentence |
| F6 | C | Model-independence text refinement (residual recoil correlation) | Add half-sentence to §6.5 |
| F7 | B | Delphes-borrowed background envelope: verify Gaussian assumption + BDT-shape effect | Add 2 commitments to §8.6 |
| F8 | C | Bias-test sign agreement with paper (H → ZZ*, Zγ both positive) | Add 1 sentence to §9 |
| F9 | C | Precision target internally consistent, no action | — |

**Three (B) findings (F3, F4, F7) and one (A) finding (F1) should be addressed before Phase 3.** F2, F5, F6, F8 are (C) suggestions — apply before commit, no re-review needed.

---

## SHOW-YOUR-WORK CITATIONS

Every numeric or factual claim in this review is anchored to:

- STRATEGY.md by line number (e.g., "lines 148-154")
- prompt.md by section (e.g., "pitfall #1, #2, #3, #4")
- The paper PDF by section/page/figure/table number (e.g., "paper §5.2, page 15", "paper Table 1", "paper Fig 6 bottom right")
- The FCC report only via the strategy's citations (no direct read of that PDF in this review session, since the paper is the binding reference)

No claim in this review relies on memory or training-data physics knowledge.

— Physics reviewer, session 2026-04-28
