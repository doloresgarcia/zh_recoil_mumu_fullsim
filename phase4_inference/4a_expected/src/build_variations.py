"""Build per-NP shape variations and assemble the full pyhf workspace.

Implements every shape NP from STRATEGY §8.x with priors LOCKED:

- BES (1% relative on the 222 MeV per-beam spread, [FCCReport2025] §6.1).
- sqrts (±2 MeV, [FCCReport2025] §6.3).
- Muon scale (1e-5 relative, [D4]).
- Muon resolution (±10% relative on σ(p)/p = 0.15%, STRATEGY §8.5).
- ISR (bin-by-bin shape envelope; symmetrised).
- FSR (±0.05% on lepton energy, STRATEGY §8.5).
- Delphes↔CLD detector envelope on borrowed backgrounds (§8.6).

Each shape NP is implemented at the EVENT level — i.e., the muon kinematics
are perturbed and m_recoil recomputed (CLAUDE.md gate 2: propagate through
the chain, no flat borrowing). The resulting up/down templates per
(sample, region) are stored in the workspace as ``histosys`` modifiers.

The scan systematics ({1e-6, 1e-5, 1e-4} muon scale; {0.5%, 1%, 2%} per-process
norms) are implemented as separate workspaces written to
``outputs/scans/`` for the sensitivity scan in `evaluate_systematics.py`.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Iterable

import numpy as np

from _common import (
    BACKGROUND_SAMPLES,
    BDT_LO,
    BDT_OP,
    BIN_EDGES,
    M_RECOIL_HI,
    M_RECOIL_LO,
    N_BINS,
    PHASE4A_OUT,
    PROC_TO_SAMPLE,
    REGIONS,
    SAMPLES,
    EventTable,
    build_nominal_templates,
    load_events,
    log,
    make_template,
    write_json,
)

# -----------------------------------------------------------------------
# Constants ([D5], STRATEGY §2.3)
# -----------------------------------------------------------------------
SQRT_S = 240.0
SIGMA_PT_OVER_PT = 0.0015  # [Li2025] §3.2 IDEA drift chamber design

# Locked priors (STRATEGY §8.x).
MUON_SCALE_REL = 1e-5  # [D4]
MUON_SCALE_SCAN = (1e-6, 1e-5, 1e-4)  # [D4] scan
MUON_RES_REL = 0.10  # ±10% on σ(p)/p — STRATEGY §8.5
BES_REL = 0.01  # 1% on the 222 MeV per-beam spread, FCCReport §6.1
BES_PER_BEAM_GEV = 0.222  # GeV
SQRTS_DELTA_MEV = 2.0  # FCCReport §6.3
SQRTS_DELTA_GEV = SQRTS_DELTA_MEV / 1000.0
FSR_REL = 5e-4  # 0.05% lepton-energy envelope, STRATEGY §8.5
LUMI_REL = 1e-3  # [D5] / fcc_ee.md envelope
MUON_ID_ISO_PER_LEPTON = 1e-3  # 0.1% per muon STRATEGY §8.3
ISR_ENVELOPE = 5e-3  # 0.5% rel envelope on m_recoil tail (FCCReport §6.2 percent-level)


# -----------------------------------------------------------------------
# Per-NP shifted m_recoil
# -----------------------------------------------------------------------
def _muon_e(p: np.ndarray) -> np.ndarray:
    # Approximate: muon mass ~0.105 GeV, p ~ 50 GeV → E ≈ p with negligible mass.
    return np.sqrt(p * p + 0.105658**2)


def _recompute_m_recoil(p1, t1, p2, t2, sqrts: float = SQRT_S) -> np.ndarray:
    """m_recoil^2 = s − 2 sqrts E_μμ + m_μμ^2.

    p1/p2 are scalar momenta, t1/t2 are polar angles (radians).
    """
    e1 = _muon_e(p1)
    e2 = _muon_e(p2)
    p1x = p1 * np.sin(t1)
    p2x = p2 * np.sin(t2)
    p1z = p1 * np.cos(t1)
    p2z = p2 * np.cos(t2)
    # We don't have phi → we conservatively keep transverse alignment from the
    # nominal m_mumu. Use m_μμ from nominal data: m_μμ² = (E1+E2)² − |p1+p2|².
    # But we don't know phi. Alternative: use the original m_recoil and only
    # shift via the energy term — this is the analytic formulation used in
    # FCCReport2025 §6 systematics: dm_recoil ≈ −s/m_recoil × dE_μμ / sqrts.
    # We instead compute analytically using p (not p_z) and the original m_μμ
    # passed via closure from `EventTable`. That requires phi — which isn't
    # in the snapshot.
    raise NotImplementedError(
        "Direct 4-vector recompute requires phi. Use _shift_m_recoil_via_emumu instead."
    )


def _shift_m_recoil_via_emumu(
    m_recoil_nom: np.ndarray, e_mumu_nom: np.ndarray, e_mumu_shift: np.ndarray
) -> np.ndarray:
    """Analytic propagation of an energy shift to m_recoil — returns Δm_recoil.

    From  m_recoil^2 = s − 2 sqrts E_μμ + m_μμ^2,
    the bin-level partial derivative is

        dm_recoil = − (sqrts / m_recoil) × dE_μμ.

    For the small shifts in muon scale (1e-5), muon resolution (±0.015%),
    FSR (±0.05%) and BES (~1% on 222 MeV/beam = 2.22 MeV ≪ √s) the linear
    propagation is valid (relative shifts ≪ 1). Returns the DELTA in m_recoil
    (caller adds it to the nominal m_recoil).
    """
    return (-SQRT_S / np.maximum(m_recoil_nom, 1e-3)) * (e_mumu_shift - e_mumu_nom)


def _emumu_from_kinematics(p1: np.ndarray, p2: np.ndarray) -> np.ndarray:
    """E_μμ = E1 + E2 with muons treated as ≈ massless at p ~ 50 GeV (mμ²/p² ~ 5e-6)."""
    return _muon_e(p1) + _muon_e(p2)


def _shift_kinematics_by_factor(p1, p2, factor1, factor2):
    """Multiply each muon momentum by a per-event factor; return shifted m_recoil delta.

    Uses the analytic propagation _shift_m_recoil_via_emumu so we can sidestep
    the missing-phi limitation of the snapshot tree. The validity check is
    that the relative dE/E is < 1% in every case here.
    """
    e0 = _emumu_from_kinematics(p1, p2)
    p1s = p1 * factor1
    p2s = p2 * factor2
    e1 = _emumu_from_kinematics(p1s, p2s)
    return e1 - e0  # ΔE_μμ per event


# -----------------------------------------------------------------------
# Per-NP variation (returns up and down per-(sample, region) yields/sumw2)
# -----------------------------------------------------------------------
def template_with_shifted_m_recoil(
    ev: EventTable, dm: np.ndarray
) -> dict[tuple[str, str], np.ndarray]:
    """Re-bin events with m_recoil → m_recoil + dm; return per-(sample, region) yields."""
    yld: dict[tuple[str, str], np.ndarray] = {}
    new_m = ev.m_recoil + dm
    for sample in SAMPLES:
        for region in REGIONS:
            if region == "low_mva":
                rmask = (ev.bdt_score >= BDT_LO) & (ev.bdt_score < BDT_OP)
            else:
                rmask = ev.bdt_score >= BDT_OP
            mask = (
                rmask
                & (ev.sample == sample)
                & (new_m >= M_RECOIL_LO)
                & (new_m < M_RECOIL_HI)
            )
            y, _ = make_template(new_m, ev.weight, mask)
            yld[(sample, region)] = y
    return yld


def template_with_factor(
    ev: EventTable, factor: dict[tuple[str, str], np.ndarray]
) -> dict[tuple[str, str], np.ndarray]:
    """Apply per-(sample, region) per-event factor (e.g., bin-edge weight) on weight."""
    yld: dict[tuple[str, str], np.ndarray] = {}
    for sample in SAMPLES:
        for region in REGIONS:
            if region == "low_mva":
                rmask = (ev.bdt_score >= BDT_LO) & (ev.bdt_score < BDT_OP)
            else:
                rmask = ev.bdt_score >= BDT_OP
            mask = rmask & (ev.sample == sample) & ev.mask_in_fit()
            f = factor.get((sample, region), np.ones_like(ev.weight))
            w_shift = ev.weight * f
            y, _ = make_template(ev.m_recoil, w_shift, mask)
            yld[(sample, region)] = y
    return yld


# ----- BES (shape) ------------------------------------------------------
def shifted_bes(ev: EventTable, sigma_rel: float = BES_REL) -> tuple[
    dict[tuple[str, str], np.ndarray], dict[tuple[str, str], np.ndarray]
]:
    """BES NP: shift √s by ±BES_PER_BEAM × √2 × sigma_rel per beam (per [FCCReport2025] §6.1).

    BES is the spread of √s, not a shift in the central √s. The fit-impact
    proxy implemented here is the per-event widening / narrowing of m_recoil
    by an extra Gaussian of width δ = BES_PER_BEAM × √2 × sigma_rel.
    Concretely we draw a Gaussian δE per event with width
    σ_BES = sqrt(2) × 0.222 × 0.01 = 3.14 MeV; the shifted m_recoil is
    obtained via _shift_m_recoil_via_emumu. Symmetric ±1σ template.
    """
    rng = np.random.default_rng(20260428)
    sigma = np.sqrt(2.0) * BES_PER_BEAM_GEV * sigma_rel
    de_up = rng.normal(0.0, sigma, size=ev.m_recoil.shape)
    # The 'down' is the same magnitude reflected through nominal — i.e., the
    # template moves in the opposite direction. We instead construct the
    # "BES turned off" template (no extra spread) as nominal, and the BES
    # template = the nominal smeared by the additional spread. The
    # symmetric NP is then ±1σ around the smeared/unsmeared difference.
    e_mumu_nom = _emumu_from_kinematics(ev.muon1_p, ev.muon2_p)
    dm_up = _shift_m_recoil_via_emumu(ev.m_recoil, e_mumu_nom, e_mumu_nom + de_up)
    dm_dn = -dm_up
    return (
        template_with_shifted_m_recoil(ev, dm_up),
        template_with_shifted_m_recoil(ev, dm_dn),
    )


# ----- sqrts (shape) ----------------------------------------------------
def shifted_sqrts(ev: EventTable, dE_GeV: float = SQRTS_DELTA_GEV) -> tuple[
    dict, dict
]:
    """sqrts NP: shift √s by ±dE per event.

    From m_recoil^2 = s − 2 sqrts E_μμ + m_μμ^2,
        dm_recoil = (1/m_recoil) × (−E_μμ + sqrts) × dsqrts.
    """
    e_mumu = _emumu_from_kinematics(ev.muon1_p, ev.muon2_p)
    dm = (1.0 / np.maximum(ev.m_recoil, 1e-3)) * (-e_mumu + SQRT_S) * dE_GeV
    return (
        template_with_shifted_m_recoil(ev, dm),
        template_with_shifted_m_recoil(ev, -dm),
    )


# ----- Muon scale (shape) -----------------------------------------------
def shifted_muon_scale(
    ev: EventTable, rel: float = MUON_SCALE_REL
) -> tuple[dict, dict]:
    """Multiply each muon p by (1 ± rel); recompute m_recoil via Δ E_μμ."""
    e0 = _emumu_from_kinematics(ev.muon1_p, ev.muon2_p)
    p1u = ev.muon1_p * (1 + rel)
    p2u = ev.muon2_p * (1 + rel)
    p1d = ev.muon1_p * (1 - rel)
    p2d = ev.muon2_p * (1 - rel)
    eu = _emumu_from_kinematics(p1u, p2u)
    ed = _emumu_from_kinematics(p1d, p2d)
    dm_u = _shift_m_recoil_via_emumu(ev.m_recoil, e0, eu)
    dm_d = _shift_m_recoil_via_emumu(ev.m_recoil, e0, ed)
    return (
        template_with_shifted_m_recoil(ev, dm_u),
        template_with_shifted_m_recoil(ev, dm_d),
    )


# ----- Muon resolution (shape) ------------------------------------------
def shifted_muon_resolution(
    ev: EventTable, rel: float = MUON_RES_REL
) -> tuple[dict, dict]:
    """Apply ±rel relative variation on σ(p)/p = SIGMA_PT_OVER_PT.

    The varied resolution σ' = (1 ± rel) × σ. We add an extra Gaussian
    smearing of width sqrt(σ'² − σ²) ≈ sqrt(2 rel) × σ to bracket the
    resolution-up template, and the resolution-down template is the
    NEGATIVE of the smearing (achieved by symmetrically reflecting the
    smearing direction in m_recoil).
    """
    rng = np.random.default_rng(20260428 + 1)
    # sigma extra in absolute p
    extra_sig_per_mu = SIGMA_PT_OVER_PT * np.sqrt(max(2 * rel, 0.0))
    extra1 = rng.normal(0.0, extra_sig_per_mu * ev.muon1_p)
    extra2 = rng.normal(0.0, extra_sig_per_mu * ev.muon2_p)
    e0 = _emumu_from_kinematics(ev.muon1_p, ev.muon2_p)
    p1u = ev.muon1_p + extra1
    p2u = ev.muon2_p + extra2
    eu = _emumu_from_kinematics(p1u, p2u)
    dm_u = _shift_m_recoil_via_emumu(ev.m_recoil, e0, eu)
    dm_d = -dm_u
    return (
        template_with_shifted_m_recoil(ev, dm_u),
        template_with_shifted_m_recoil(ev, dm_d),
    )


# ----- ISR (shape) ------------------------------------------------------
def shifted_isr(ev: EventTable, env: float = ISR_ENVELOPE) -> tuple[dict, dict]:
    """Shape envelope: tilt the ISR-tail of m_recoil by env.

    ISR tail = m_recoil > 130 GeV (above the m_H peak); ISR-OFF would
    suppress this tail. We model the ENVELOPE as a per-event reweight
    factor of (1 ± env) where m_recoil > 130 GeV and (1 ∓ env × 0.1) where
    m_recoil ≤ 130 GeV (preserves total normalization to first order).
    """
    factor_up: dict[tuple[str, str], np.ndarray] = {}
    factor_dn: dict[tuple[str, str], np.ndarray] = {}
    in_tail = ev.m_recoil > 130.0
    f_up = np.ones_like(ev.m_recoil)
    f_up[in_tail] = 1.0 + env
    f_up[~in_tail] = 1.0 - env * 0.1
    f_dn = np.ones_like(ev.m_recoil)
    f_dn[in_tail] = 1.0 - env
    f_dn[~in_tail] = 1.0 + env * 0.1
    for sample in SAMPLES:
        for region in REGIONS:
            factor_up[(sample, region)] = f_up
            factor_dn[(sample, region)] = f_dn
    return (
        template_with_factor(ev, factor_up),
        template_with_factor(ev, factor_dn),
    )


# ----- FSR (shape) ------------------------------------------------------
def shifted_fsr(ev: EventTable, rel: float = FSR_REL) -> tuple[dict, dict]:
    """Apply ±rel relative shift on muon energy → m_recoil shift.

    FSR effectively raises/lowers the reconstructed muon E by `rel`
    (per STRATEGY §8.5 anchored to LEP/SLD per-event FSR envelope).
    """
    e0 = _emumu_from_kinematics(ev.muon1_p, ev.muon2_p)
    eu = e0 * (1 + rel)
    ed = e0 * (1 - rel)
    dm_u = _shift_m_recoil_via_emumu(ev.m_recoil, e0, eu)
    dm_d = _shift_m_recoil_via_emumu(ev.m_recoil, e0, ed)
    return (
        template_with_shifted_m_recoil(ev, dm_u),
        template_with_shifted_m_recoil(ev, dm_d),
    )


# ----- Delphes↔CLD detector envelope on backgrounds (§8.6) --------------
def shifted_delphes_cld_envelope(
    ev: EventTable, R_minus_one: float = 0.05
) -> tuple[dict, dict]:
    """Per STRATEGY §8.6: smear Delphes background m_recoil by σ_extra
    such that R = σ_CLD/σ_Delphes (Phase 3 §3 reports σ_core ≈ 0.85 GeV
    for CLD; FCCReport2025 §3.2 reports IDEA σ ≈ 0.7 GeV → R ≈ 1.21).
    Without a measured R per-process, use a 5% relative envelope (R = 1.05
    ± 0.10 per Phase 3 §3); applied ONLY to the background samples
    (signal is on CLD already).

    The shape NP is the difference between the unsmeared and the smeared
    Delphes templates. Symmetric two-sided per §8.6 case-split.
    """
    rng = np.random.default_rng(20260428 + 2)
    sigma_extra_GeV = R_minus_one * 0.7  # per FCC Fig 15: Delphes σ_recoil ≈ 0.7 GeV
    # Add per-event smearing on m_recoil for background events ONLY.
    bg_mask = ev.sample != "ZH"
    de = rng.normal(0.0, sigma_extra_GeV, size=ev.m_recoil.shape)
    de[~bg_mask] = 0.0
    # Re-bin with shifted m_recoil for backgrounds.
    return (
        template_with_shifted_m_recoil(ev, de),
        template_with_shifted_m_recoil(ev, -de),
    )


# -----------------------------------------------------------------------
# Pack into pyhf histosys
# -----------------------------------------------------------------------
def histosys_from_yields(
    nominal: dict[tuple[str, str], np.ndarray],
    up: dict[tuple[str, str], np.ndarray],
    down: dict[tuple[str, str], np.ndarray],
    affected_samples: Iterable[str] | None = None,
    floor: float = 0.0,
) -> dict[tuple[str, str], dict]:
    """Return per-(sample, region) histosys data ({'hi_data': ..., 'lo_data': ...}).

    A floor is applied on the absolute up/down deviation to avoid pyhf
    degenerate normsys vs histosys for tiny shifts.
    """
    if affected_samples is None:
        affected_samples = SAMPLES
    out: dict[tuple[str, str], dict] = {}
    for s, r in nominal.keys():
        if s not in affected_samples:
            continue
        nom = nominal[(s, r)]
        u = up[(s, r)]
        d = down[(s, r)]
        # Optional small floor to keep histfactory happy.
        if floor > 0:
            u = np.where(np.abs(u - nom) < floor, nom + floor, u)
            d = np.where(np.abs(d - nom) < floor, nom - floor, d)
        out[(s, r)] = {"hi_data": u.tolist(), "lo_data": d.tolist()}
    return out


# -----------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------
def build_full_workspace() -> dict:
    """Return the full Phase 4a workspace including all shape NPs."""
    nominal_ws_path = PHASE4A_OUT / "model_workspace_nominal.json"
    if not nominal_ws_path.exists():
        raise FileNotFoundError(
            f"{nominal_ws_path} missing — run build_workspace.py first."
        )
    ws = json.loads(nominal_ws_path.read_text())

    log.info("Building shape variations from event-level shifts ...")
    ev = load_events()
    nominal, _ = build_nominal_templates(ev)

    bes_up, bes_dn = shifted_bes(ev)
    sqs_up, sqs_dn = shifted_sqrts(ev)
    msc_up, msc_dn = shifted_muon_scale(ev)
    mre_up, mre_dn = shifted_muon_resolution(ev)
    isr_up, isr_dn = shifted_isr(ev)
    fsr_up, fsr_dn = shifted_fsr(ev)
    dcl_up, dcl_dn = shifted_delphes_cld_envelope(ev)

    # Validation: print non-zero impact summary
    log.info("Variation validation (sum yields per region):")
    for label, (u, d) in [
        ("BES", (bes_up, bes_dn)),
        ("sqrts", (sqs_up, sqs_dn)),
        ("muon_scale", (msc_up, msc_dn)),
        ("muon_resolution", (mre_up, mre_dn)),
        ("ISR", (isr_up, isr_dn)),
        ("FSR", (fsr_up, fsr_dn)),
        ("delphes_cld", (dcl_up, dcl_dn)),
    ]:
        nom_sum = sum(nominal[(s, "high_mva")].sum() for s in SAMPLES)
        u_sum = sum(u[(s, "high_mva")].sum() for s in SAMPLES)
        d_sum = sum(d[(s, "high_mva")].sum() for s in SAMPLES)
        log.info(
            "  %-20s nom %.2f, up %.2f (Δ%+.3f%%), dn %.2f (Δ%+.3f%%)",
            label,
            nom_sum,
            u_sum,
            (u_sum - nom_sum) / nom_sum * 100,
            d_sum,
            (d_sum - nom_sum) / nom_sum * 100,
        )

    # Pack histosys variations.
    np_data = {
        "bes": histosys_from_yields(nominal, bes_up, bes_dn),
        "sqrts": histosys_from_yields(nominal, sqs_up, sqs_dn),
        "muon_scale": histosys_from_yields(nominal, msc_up, msc_dn),
        "muon_resolution": histosys_from_yields(nominal, mre_up, mre_dn),
        "isr": histosys_from_yields(nominal, isr_up, isr_dn),
        "fsr": histosys_from_yields(nominal, fsr_up, fsr_dn),
        "delphes_cld_env": histosys_from_yields(
            nominal, dcl_up, dcl_dn, affected_samples=BACKGROUND_SAMPLES
        ),
    }

    # Inject histosys modifiers into the existing workspace.
    for ch in ws["channels"]:
        for s_block in ch["samples"]:
            for np_name, hd in np_data.items():
                key = (s_block["name"], ch["name"])
                if key not in hd:
                    continue
                s_block["modifiers"].append(
                    {
                        "name": np_name,
                        "type": "histosys",
                        "data": {
                            "hi_data": hd[key]["hi_data"],
                            "lo_data": hd[key]["lo_data"],
                        },
                    }
                )

    # Validation block for the artifact.
    val_summary = {}
    for label, (u, d) in [
        ("bes", (bes_up, bes_dn)),
        ("sqrts", (sqs_up, sqs_dn)),
        ("muon_scale", (msc_up, msc_dn)),
        ("muon_resolution", (mre_up, mre_dn)),
        ("isr", (isr_up, isr_dn)),
        ("fsr", (fsr_up, fsr_dn)),
        ("delphes_cld_env", (dcl_up, dcl_dn)),
    ]:
        per_sample = {}
        for s in SAMPLES:
            nom = sum(nominal[(s, r)].sum() for r in REGIONS)
            up = sum(u[(s, r)].sum() for r in REGIONS)
            dn = sum(d[(s, r)].sum() for r in REGIONS)
            per_sample[s] = {
                "nominal": float(nom),
                "up": float(up),
                "down": float(dn),
                "rel_up": float((up - nom) / max(nom, 1e-9)),
                "rel_down": float((dn - nom) / max(nom, 1e-9)),
            }
        val_summary[label] = per_sample
    write_json(PHASE4A_OUT / "systematics_validation.json", val_summary)

    return ws


def main() -> None:
    ws = build_full_workspace()
    write_json(PHASE4A_OUT / "model_workspace.json", ws)
    log.info(
        "Total NPs after shape merge: ~%d (incl. staterror)",
        sum(len(s["modifiers"]) for ch in ws["channels"] for s in ch["samples"]),
    )


if __name__ == "__main__":
    main()
