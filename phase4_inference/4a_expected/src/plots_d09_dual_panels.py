"""D09 — Side-by-side Delphes (left) vs CLD (right) m_recoil stack at 0.1 GeV bins.

Style follows the jeyserma FCC-ee reference plot (e.g.,
http://submit08.mit.edu/~jaeyserm/fccee/higgs_mass_xsec/oct20/plots/
mass_mumu_240/zll_recoil_CLD_FullSim.png):

    - x: m_recoil [120, 140] GeV at 0.1 GeV bins (200 bins)
    - y: Events (linear), normalised to 10.8 ab^-1
    - Background stack (filled): WW, ZZ, Z/gamma*->mumu+tautau (combined),
      Rare (eeZ + gammagamma->mumu+tautau combined)
    - Signal Z(mumu)H as red unfilled line
    - Two panels side-by-side: left = Delphes-only stack + Delphes signal,
      right = same Delphes BG stack + CLD signal (the dual-sim convention,
      since CLD WW/ZZ/Z(gamma)*/rare samples are not produced — see [A1]
      / [A2] in STRATEGY.md)

The signal `m_recoil_fine_presel` at 200 bins [120, 140] GeV is already
emitted by both histmaker_cld.py (CLD signal) and histmaker_delphes_signal.py
(Delphes signal) and is lumi-scaled to 10.8 ab^-1 by `doScale=True`.

The BG histmaker (`histmaker_delphes.py`) currently only emits a 1 GeV
binning. We rebuild fine 0.1 GeV BG histograms from the post-preselection
snapshot trees (`snapshot_*.root`) and recover the per-event lumi weight
by anchoring to the existing 1 GeV `m_recoil` histogram. This is exact
(no rebin approximation): the per-event weight w is computed from
w = N_lumiscaled_1GeV / N_events_snapshot using the full lumi-scaled
1 GeV histogram and then applied to the snapshot fill at 0.1 GeV.
"""
from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as mh
import numpy as np
import uproot
import xgboost as xgb
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p4a.d09")

mh.style.use("CMS")

REPO_ROOT = Path(__file__).resolve().parents[3]
P3_OUT = REPO_ROOT / "phase3_selection" / "outputs"
CLD_DIR = P3_OUT / "histmaker_cld"
DELPHES_BG_DIR = P3_OUT / "histmaker_delphes"
DELPHES_SIG_DIR = P3_OUT / "histmaker_delphes_signal"
P4_OUT = REPO_ROOT / "phase4_inference" / "4a_expected" / "outputs"
FIG_DIR = P4_OUT / "figures" / "dual_sim"
FIG_DIR.mkdir(parents=True, exist_ok=True)

SIG_PROC = "wzp6_ee_mumuH_ecm240"

# Background grouping mirroring jeyserma's plot:
#   WW (yellow/orange), ZZ (red/pink), Z/g*->mumu+tautau (light blue),
#   Rare = eeZ-channels + gammagamma -> mumu (purple/lavender).
# Colour palette echoing the jeyserma FCC-ee CMS-style plot.
BG_GROUPS = [
    {
        "label": r"$W^{+}W^{-}$",
        "color": "#FFB347",  # orange/yellow
        "procs": ["p8_ee_WW_ecm240"],
    },
    {
        "label": r"$ZZ$",
        "color": "#D77A8E",  # rose
        "procs": ["p8_ee_ZZ_ecm240"],
    },
    {
        "label": r"$Z/\gamma^{*}\to\mu^{+}\mu^{-},\,\tau^{+}\tau^{-}$",
        "color": "#7BB7D9",  # light blue
        "procs": ["wzp6_ee_mumu_ecm240", "wzp6_ee_tautau_ecm240"],
    },
    {
        "label": r"Rare ($e(e)Z,\, \gamma\gamma\to\mu^{+}\mu^{-},\,\tau^{+}\tau^{-}$)",
        "color": "#9DA0CF",  # lavender
        "procs": [
            "wzp6_egamma_eZ_Zmumu_ecm240",
            "wzp6_gammae_eZ_Zmumu_ecm240",
            "wzp6_gaga_mumu_60_ecm240",
        ],
    },
]

EDGES = np.linspace(120.0, 140.0, 201)  # 0.1 GeV bins
RANGE = (120.0, 140.0)

# BDT operating point (Phase 3 SELECTION §1) — applied to all events
# entering D09 so the layout matches jeyserma's post-BDT reference plot.
BDT_OP = 0.86
BDT_INPUTS = [
    "m_mumu", "p_Z", "theta_ll",
    "muon1_p", "muon1_theta", "muon2_p", "muon2_theta",
    "acoplan", "acolin",
]
BDT_MODEL = REPO_ROOT / "phase3_selection" / "outputs" / "bdt_model.json"


def _load_hist(path: Path, name: str):
    with uproot.open(str(path)) as f:
        h = f[name]
        return h.to_numpy()


def _score_snapshot(snap: dict, bst: xgb.Booster) -> np.ndarray:
    """Return BDT score for every row in a snapshot dict-of-arrays."""
    X = np.stack([np.asarray(snap[f]) for f in BDT_INPUTS],
                 axis=1).astype(np.float32)
    dm = xgb.DMatrix(X, feature_names=BDT_INPUTS)
    return bst.predict(dm).astype(np.float32)


def _bg_fine_lumi_hist(proc: str, bst: xgb.Booster) -> np.ndarray:
    """Return a 200-bin [120,140] GeV lumi-weighted **post-BDT** histogram
    for a Delphes BG.

    The per-event lumi weight is anchored to the existing lumi-scaled
    1 GeV `m_recoil` histogram (which sums the SAME pre-BDT events as
    the snapshot tree) — so weight = N_lumi_120_140 / N_snap_120_140.
    Each event in the snapshot is then scored, and only events with
    BDT > BDT_OP are filled into the 0.1 GeV histogram (with the
    pre-BDT lumi weight, since the weight represents the event's
    contribution to the lumi-scaled yield independent of any selection).
    """
    coarse_hist_path = DELPHES_BG_DIR / f"{proc}.root"
    snap_path = DELPHES_BG_DIR / f"snapshot_{proc}.root"

    if not snap_path.exists() or not coarse_hist_path.exists():
        log.warning("missing inputs for %s: snap=%s coarse=%s",
                    proc, snap_path.exists(), coarse_hist_path.exists())
        return np.zeros(len(EDGES) - 1)

    coarse_counts, coarse_edges = _load_hist(coarse_hist_path, "m_recoil")
    coarse_centers = 0.5 * (coarse_edges[:-1] + coarse_edges[1:])
    sel_window = (coarse_centers >= RANGE[0]) & (coarse_centers <= RANGE[1])
    coarse_lumi_in_window = float(coarse_counts[sel_window].sum())

    with uproot.open(str(snap_path)) as f:
        cols = BDT_INPUTS + ["m_recoil"]
        snap = f["events"].arrays(cols, library="np")
    m_recoil = np.asarray(snap["m_recoil"], dtype=np.float64)

    # Per-event lumi weight (pre-BDT, anchored to the 1 GeV lumi-scaled
    # histogram so the integral over [120, 140] is reproduced exactly).
    mask_window = (m_recoil >= RANGE[0]) & (m_recoil < RANGE[1])
    n_in_window = int(mask_window.sum())
    if n_in_window == 0 or coarse_lumi_in_window <= 0:
        log.warning("%s: no events or zero lumi in [120,140] GeV", proc)
        return np.zeros(len(EDGES) - 1)
    weight = coarse_lumi_in_window / n_in_window

    # Apply BDT > BDT_OP selection.
    score = _score_snapshot(snap, bst)
    mask_post = mask_window & (score > BDT_OP)
    fine, _ = np.histogram(m_recoil[mask_post], bins=EDGES)
    log.info(
        "  %s: %d snap events in [120,140] -> %d post-BDT (%.1f%%); "
        "weight=%.3f, post-BDT lumi-int=%.1f",
        proc, n_in_window, int(mask_post.sum()),
        100 * mask_post.sum() / max(n_in_window, 1),
        weight, weight * mask_post.sum(),
    )
    return fine.astype(np.float64) * weight


def _bg_group_hists(bst: xgb.Booster) -> tuple[list[np.ndarray], list[str], list[str]]:
    counts, labels, colours = [], [], []
    for g in BG_GROUPS:
        h_total = np.zeros(len(EDGES) - 1)
        for p in g["procs"]:
            h_total += _bg_fine_lumi_hist(p, bst)
        counts.append(h_total)
        labels.append(g["label"])
        colours.append(g["color"])
    return counts, labels, colours


def _signal_fine_hist_postbdt(snap_dir: Path, hist_dir: Path,
                              bst: xgb.Booster) -> np.ndarray:
    """Build a 200-bin [120,140] post-BDT signal histogram, lumi-weighted.

    Reads the signal snapshot, scores each event, applies BDT > BDT_OP,
    and fills with a per-event weight anchored to the lumi-scaled
    `m_recoil_fine_presel` histogram so the pre-BDT integral over
    [120, 140] reproduces the histmaker output exactly.
    """
    coarse_counts, _ = _load_hist(hist_dir / f"{SIG_PROC}.root",
                                  "m_recoil_fine_presel")
    coarse_lumi_in_window = float(coarse_counts.sum())

    with uproot.open(str(snap_dir / f"snapshot_{SIG_PROC}.root")) as f:
        cols = BDT_INPUTS + ["m_recoil"]
        snap = f["events"].arrays(cols, library="np")
    m_recoil = np.asarray(snap["m_recoil"], dtype=np.float64)

    mask_window = (m_recoil >= RANGE[0]) & (m_recoil < RANGE[1])
    n_in_window = int(mask_window.sum())
    if n_in_window == 0 or coarse_lumi_in_window <= 0:
        log.warning("signal: no events or zero lumi in [120,140] GeV")
        return np.zeros(len(EDGES) - 1)
    weight = coarse_lumi_in_window / n_in_window

    score = _score_snapshot(snap, bst)
    mask_post = mask_window & (score > BDT_OP)
    fine, _ = np.histogram(m_recoil[mask_post], bins=EDGES)
    log.info(
        "  %s [%s]: %d snap events in [120,140] -> %d post-BDT (%.1f%%); "
        "weight=%.3f, post-BDT lumi-int=%.1f",
        SIG_PROC, snap_dir.name, n_in_window, int(mask_post.sum()),
        100 * mask_post.sum() / max(n_in_window, 1),
        weight, weight * mask_post.sum(),
    )
    return fine.astype(np.float64) * weight


def _draw_panel(ax, sig_counts, bg_counts, bg_labels, bg_colours,
                exp_llabel: str, panel_label: str) -> None:
    # Filled stack of backgrounds (small bins ⇒ no edgecolor for cleaner look).
    mh.histplot(bg_counts, bins=EDGES, label=bg_labels,
                color=bg_colours, stack=True, histtype="fill", ax=ax)
    # Signal as unfilled red line on top.
    mh.histplot(sig_counts, bins=EDGES, label=r"$Z(\mu^{+}\mu^{-})H$",
                color="#B22222", histtype="step", linewidth=2.2, ax=ax)

    ax.set_xlim(*RANGE)
    ax.set_xlabel(r"$m_\mathrm{recoil}$ (GeV)")
    ax.set_ylabel("Events / 0.1 GeV")

    # Legend: signal at the top, BGs by stack contribution. Panel sub-label
    # is rendered separately (next paragraph) to avoid cramping the legend.
    handles, leg_labels = ax.get_legend_handles_labels()
    # mh.histplot returns BG handles first then signal; reorder so signal
    # is at the top.
    order = [len(bg_labels)] + list(range(len(bg_labels)))
    ax.legend(
        [handles[i] for i in order],
        [leg_labels[i] for i in order],
        loc="upper right", fontsize="small", frameon=False,
        labelspacing=0.4, handlelength=1.6,
    )

    # Experiment label on the main panel (only one panel; no ratio gap).
    mh.label.exp_label(
        exp="FCC-ee", data=True, llabel=exp_llabel,
        rlabel=r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$",
        loc=0, ax=ax,
    )

    # Panel sub-label in the upper-left, under the experiment label —
    # avoids the upper-right legend area.
    ax.text(
        0.04, 0.93, panel_label,
        transform=ax.transAxes, ha="left", va="top",
        fontsize="small", style="italic",
    )


def make_figure() -> None:
    log.info("loading BDT model from %s", BDT_MODEL)
    bst = xgb.Booster()
    bst.load_model(str(BDT_MODEL))

    log.info("scoring backgrounds and building post-BDT 0.1 GeV histograms")
    bg_counts, bg_labels, bg_colours = _bg_group_hists(bst)
    log.info("scoring signal snapshots and building post-BDT histograms")
    cld_sig = _signal_fine_hist_postbdt(CLD_DIR, CLD_DIR, bst)
    del_sig = _signal_fine_hist_postbdt(DELPHES_SIG_DIR, DELPHES_SIG_DIR, bst)

    # Two panels side-by-side, each ~10x10 with a narrow gap.
    fig, (ax_l, ax_r) = plt.subplots(
        1, 2, figsize=(22, 10), sharey=True,
        gridspec_kw={"wspace": 0.05},
    )

    _draw_panel(ax_l, del_sig, bg_counts, bg_labels, bg_colours,
                exp_llabel="Delphes Simulation",
                panel_label="Delphes IDEA (winter-2023)")
    _draw_panel(ax_r, cld_sig, bg_counts, bg_labels, bg_colours,
                exp_llabel="CLD Simulation",
                panel_label="CLD detector (FullSim, _o2_v08)")

    # Match upper y-limit so the two peaks compare visually.
    ymax = max(ax_l.get_ylim()[1], ax_r.get_ylim()[1])
    ax_l.set_ylim(0, ymax)
    ax_r.set_ylim(0, ymax)

    out_pdf = FIG_DIR / "D09_recoil_dual_panel_stack.pdf"
    out_png = FIG_DIR / "D09_recoil_dual_panel_stack.png"
    fig.savefig(out_pdf, bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(out_png, bbox_inches="tight", dpi=200, transparent=True)
    plt.close(fig)
    log.info("wrote %s", out_pdf)
    log.info("wrote %s", out_png)


if __name__ == "__main__":
    make_figure()
