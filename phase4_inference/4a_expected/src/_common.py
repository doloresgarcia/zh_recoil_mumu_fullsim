"""Common helpers shared across Phase 4a scripts.

Loads the Phase 3 scored training tree and provides per-(sample, region)
template builders, sample mapping, and analysis-wide constants.
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from rich.logging import RichHandler

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, show_path=False)],
)
log = logging.getLogger("p4a")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[3]
PHASE3_OUT = ROOT / "phase3_selection" / "outputs"
PHASE4A_OUT = ROOT / "phase4_inference" / "4a_expected" / "outputs"
PHASE4A_FIG = PHASE4A_OUT / "figures"
PHASE4A_OUT.mkdir(parents=True, exist_ok=True)
PHASE4A_FIG.mkdir(parents=True, exist_ok=True)

SCORED_TREE = PHASE3_OUT / "training_tree_scored.npz"

# ---------------------------------------------------------------------------
# Analysis configuration ([D5], [D8], Phase 3 §5.2)
# ---------------------------------------------------------------------------
LUMI_PB = 1.08e7  # [D5] 10.8 ab^-1
M_RECOIL_LO = 100.0
M_RECOIL_HI = 150.0
N_BINS = 50
BIN_WIDTH = (M_RECOIL_HI - M_RECOIL_LO) / N_BINS  # 1 GeV per [D8]
BDT_OP = 0.86  # Phase 3 §3.3 operating point
BDT_LO = 0.50  # Phase 3 stability scan input region (low-MVA control region floor)

REGIONS = ("low_mva", "high_mva")  # 2-region BDT split per [D8]


# Sample → fit-bucket map ([D1] / Phase 3 §2.3)
PROC_TO_SAMPLE: dict[str, str] = {
    "wzp6_ee_mumuH_ecm240": "ZH",
    "p8_ee_WW_ecm240": "WW",
    "p8_ee_ZZ_ecm240": "ZZ",
    "wzp6_ee_mumu_ecm240": "Zmumu",
    "wzp6_ee_tautau_ecm240": "Rare",
    "wzp6_gaga_mumu_60_ecm240": "Rare",
    "wzp6_egamma_eZ_Zmumu_ecm240": "Rare",
    "wzp6_gammae_eZ_Zmumu_ecm240": "Rare",
}

SAMPLES = ("ZH", "WW", "ZZ", "Zmumu", "Rare")
BACKGROUND_SAMPLES = ("WW", "ZZ", "Zmumu", "Rare")

# CLD signal. The other samples are Delphes-borrowed [A1].
CLD_SAMPLE = "ZH"


# ---------------------------------------------------------------------------
# Loader
# ---------------------------------------------------------------------------
@dataclass
class EventTable:
    """Per-event arrays loaded from the Phase 3 scored training tree."""

    proc: np.ndarray  # str labels (process tag)
    sample: np.ndarray  # ZH/WW/ZZ/Zmumu/Rare
    weight: np.ndarray  # event weight at L=10.8/ab
    m_recoil: np.ndarray  # GeV
    bdt_score: np.ndarray
    muon1_p: np.ndarray
    muon1_theta: np.ndarray
    muon2_p: np.ndarray
    muon2_theta: np.ndarray
    m_mumu: np.ndarray
    p_Z: np.ndarray
    closure_half: np.ndarray
    split: np.ndarray  # 0=train, 1=test (BDT)

    @property
    def region(self) -> np.ndarray:
        """Return per-event region label ('low_mva' or 'high_mva')."""
        out = np.full(self.bdt_score.shape, "low_mva", dtype=object)
        out[self.bdt_score >= BDT_OP] = "high_mva"
        return out

    def mask_in_fit(self) -> np.ndarray:
        """Events used in the binned likelihood: BDT >= BDT_LO and m_recoil in window."""
        return (
            (self.bdt_score >= BDT_LO)
            & (self.m_recoil >= M_RECOIL_LO)
            & (self.m_recoil < M_RECOIL_HI)
        )


def load_events() -> EventTable:
    """Load Phase 3 scored training tree as an EventTable."""
    if not SCORED_TREE.exists():
        raise FileNotFoundError(
            f"Phase 3 scored training tree missing: {SCORED_TREE}.\n"
            "Run `pixi run p3-apply-bdt` first."
        )
    log.info("Loading Phase 3 training_tree_scored.npz from %s", SCORED_TREE)
    z = np.load(SCORED_TREE)
    proc = np.asarray(z["proc"])
    sample = np.array([PROC_TO_SAMPLE[p] for p in proc])
    return EventTable(
        proc=proc,
        sample=sample,
        weight=np.asarray(z["weight"], dtype=np.float64),
        m_recoil=np.asarray(z["m_recoil"], dtype=np.float64),
        bdt_score=np.asarray(z["bdt_score"], dtype=np.float64),
        muon1_p=np.asarray(z["muon1_p"], dtype=np.float64),
        muon1_theta=np.asarray(z["muon1_theta"], dtype=np.float64),
        muon2_p=np.asarray(z["muon2_p"], dtype=np.float64),
        muon2_theta=np.asarray(z["muon2_theta"], dtype=np.float64),
        m_mumu=np.asarray(z["m_mumu"], dtype=np.float64),
        p_Z=np.asarray(z["p_Z"], dtype=np.float64),
        closure_half=np.asarray(z["closure_half"], dtype=np.int8),
        split=np.asarray(z["split"], dtype=np.int8),
    )


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------
BIN_EDGES = np.linspace(M_RECOIL_LO, M_RECOIL_HI, N_BINS + 1)


def make_template(
    m_recoil: np.ndarray, weight: np.ndarray, mask: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Return (yields, sumw2) histograms in N_BINS bins of [M_RECOIL_LO, M_RECOIL_HI].

    Inputs may include events outside the fit window — the histogram restricts
    automatically. ``sumw2`` is the per-bin sum of squared weights (Poisson
    variance proxy used by HistFactory ``staterror``).
    """
    if mask is None:
        mask = np.ones(m_recoil.shape, dtype=bool)
    m = m_recoil[mask]
    w = weight[mask]
    yields, _ = np.histogram(m, bins=BIN_EDGES, weights=w)
    sumw2, _ = np.histogram(m, bins=BIN_EDGES, weights=w * w)
    return yields.astype(float), sumw2.astype(float)


def build_nominal_templates(
    ev: EventTable,
) -> tuple[dict[tuple[str, str], np.ndarray], dict[tuple[str, str], np.ndarray]]:
    """Return per-(sample, region) yields and sumw2 for the nominal model.

    Region is determined by the Phase 3 BDT operating point (`BDT_OP`); we
    keep events with BDT in [BDT_LO, 1] and split low-MVA = [BDT_LO, BDT_OP),
    high-MVA = [BDT_OP, 1]. Events with bdt < BDT_LO are dropped (matches the
    fit input region of [D8] and Phase 3 §5.2 sub-scan range).
    """
    yields: dict[tuple[str, str], np.ndarray] = {}
    sumw2: dict[tuple[str, str], np.ndarray] = {}

    in_fit = ev.mask_in_fit()
    for sample in SAMPLES:
        for region in REGIONS:
            if region == "low_mva":
                rmask = (ev.bdt_score >= BDT_LO) & (ev.bdt_score < BDT_OP)
            else:
                rmask = ev.bdt_score >= BDT_OP
            mask = in_fit & rmask & (ev.sample == sample)
            y, s = make_template(ev.m_recoil, ev.weight, mask)
            yields[(sample, region)] = y
            sumw2[(sample, region)] = s
    return yields, sumw2


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------
def to_jsonable(obj):
    """Convert numpy types into JSON-serialisable forms."""
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    return obj


def write_json(path: os.PathLike, payload) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        json.dump(to_jsonable(payload), fh, indent=2, sort_keys=False)
    log.info("Wrote %s", path)


def read_json(path: os.PathLike):
    with open(path) as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# NP label map (R11 fix Phase 4a iter1 — replaces code identifiers in plots)
# ---------------------------------------------------------------------------
NP_LABELS = {
    "lumi": r"Luminosity",
    "bes": r"Beam-energy spread",
    "sqrts": r"$\sqrt{s}$ scale",
    "muon_scale": r"Muon momentum scale",
    "muon_resolution": r"Muon $\sigma_{p}/p$",
    "mu_id_iso_eff": r"Muon ID/iso efficiency",
    "isr": r"ISR",
    "fsr": r"FSR",
    "norm_WW": r"$WW$ cross-section",
    "norm_ZZ": r"$ZZ$ cross-section",
    "norm_Zmumu": r"$Z(\gamma^{*})\to\mu\mu$ cross-section",
    "norm_Rare": r"Rare bkg.\ cross-section",
    "delphes_cld_env": r"Delphes vs CLD detector envelope",
    "mu": r"Signal strength $\hat{\mu}$",
}


def np_label(name: str) -> str:
    """Return human-readable label for a nuisance-parameter code identifier.

    Falls back to the name verbatim if no entry is found (e.g., for
    staterror NPs which carry numeric indices).
    """
    return NP_LABELS.get(name, name)


# ---------------------------------------------------------------------------
# Plot helpers (CMS style)
# ---------------------------------------------------------------------------
def setup_plot_style() -> None:
    """Apply the CMS mplhep style (called once per figure-producing module)."""
    import matplotlib

    matplotlib.use("Agg")
    import mplhep as mh

    mh.style.use("CMS")


def cms_label(ax, llabel: str = "Delphes Simulation") -> None:
    """Apply the FCC-ee experiment label per `conventions/fcc_ee.md`.

    Default ``llabel="Delphes Simulation"`` (R30 / Cat-B B.30 fix Phase 4a
    iter1) reflects the Phase 4a workspace which uses Delphes BG
    templates with CLD signal templates. Callers can override with
    ``"CLD Simulation"`` or ``"Delphes vs CLD"`` for dual-sim figures.
    """
    import mplhep as mh

    mh.label.exp_label(
        exp="FCC-ee",
        data=True,
        llabel=llabel,
        rlabel=r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$",
        loc=0,
        ax=ax,
    )
