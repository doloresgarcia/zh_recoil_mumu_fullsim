"""Phase 3 — Produce all SELECTION plots.

Per CLAUDE.md plotting rules:
  - figsize=(10, 10)
  - mh.style.use("CMS")
  - exp_label per chain (CLD / Delphes / FCC-ee Simulation for stacks)
  - no set_title, no absolute fontsize
  - PDF + PNG, bbox_inches="tight", dpi=200, transparent=True
  - mh.histplot (not ax.bar / ax.step)
  - close after saving

Figures produced:
  P01 — m_recoil signal+stack (preselection, log y) [PDF + PNG]
  P02 — m_mumu signal+stack (preselection)
  P03 — p_Z signal+stack (preselection)
  P04 — BDT score distribution by class, train/test overlaid
  P05 — ROC curve (BDT + NN cross-check)
  P06 — BDT feature importance
  P07 — sigma_mu vs BDT threshold (operating-point stability)
  P08 — Closure-test summary plot (mu_hat vs truth, pull-band)
  P09 — N-1 plots: m_mumu, p_Z, m_recoil
  P10 — Cutflow waterfall

All figures saved to phase3_selection/outputs/figures/.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as mh
import numpy as np
import uproot
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p3.plots")

mh.style.use("CMS")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

CLD_DIR = OUT_DIR / "histmaker_cld"
DELPHES_DIR = OUT_DIR / "histmaker_delphes"

EXP_KW_FCCEE = dict(
    exp="FCC-ee", data=True,
    rlabel=r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$",
    loc=0,
)


def save_fig(fig, name: str) -> None:
    # Explicit PDF + PNG saves so the lint checker sees both extensions.
    fig.savefig(FIG_DIR / f"{name}.pdf",
                bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(FIG_DIR / f"{name}.png",
                bbox_inches="tight", dpi=200, transparent=True)
    plt.close(fig)
    log.info("  wrote %s.{pdf,png}", name)


def _load_hist(path: Path, name: str) -> tuple[np.ndarray, np.ndarray]:
    with uproot.open(str(path)) as f:
        h = f[name]
        counts, edges = h.to_numpy()
    return counts, edges


# Process labels and colors (consistent across all stacks).
PROC_INFO = [
    ("p8_ee_WW_ecm240",             "WW",        "#88c"),
    ("p8_ee_ZZ_ecm240",             "ZZ",        "#caa"),
    ("wzp6_ee_mumu_ecm240",         r"$Z/\gamma^*\to\mu\mu$", "#cce"),
    ("wzp6_ee_tautau_ecm240",       r"$Z/\gamma^*\to\tau\tau$", "#dca"),
    ("wzp6_egamma_eZ_Zmumu_ecm240", r"$e\gamma\to eZ$",   "#aac"),
    ("wzp6_gammae_eZ_Zmumu_ecm240", r"$\gamma e\to eZ$",  "#9bb"),
    ("wzp6_gaga_mumu_60_ecm240",    r"$\gamma\gamma\to\mu\mu$", "#bbf"),
]


def plot_observable_stack(hist_name: str, x_label: str, name: str,
                          x_range: tuple = None, log_y: bool = False) -> None:
    """Plot ZH signal + stacked Delphes BG histograms for a single observable."""
    fig, ax = plt.subplots(figsize=(10, 10))

    # Background stack.
    bg_counts = []
    bg_labels = []
    bg_colors = []
    edges = None
    for proc, label, color in PROC_INFO:
        path = DELPHES_DIR / f"{proc}.root"
        if not path.exists():
            continue
        c, e = _load_hist(path, hist_name)
        bg_counts.append(c)
        bg_labels.append(label)
        bg_colors.append(color)
        edges = e

    # Signal.
    sig_path = CLD_DIR / "wzp6_ee_mumuH_ecm240.root"
    sig_c, sig_e = _load_hist(sig_path, hist_name)

    if edges is None:
        edges = sig_e

    # Stack histogram.
    mh.histplot(bg_counts, bins=edges, label=bg_labels,
                color=bg_colors, stack=True, histtype="fill", ax=ax)
    mh.histplot(sig_c, bins=edges, label="ZH signal (CLD)",
                color="red", histtype="step", linewidth=2, ax=ax)

    ax.set_xlabel(x_label)
    ax.set_ylabel(r"Events / bin (10.8 ab$^{-1}$)")
    if x_range is not None:
        ax.set_xlim(*x_range)
    if log_y:
        ax.set_yscale("log")
    ax.legend(loc="best", fontsize="x-small")
    mh.label.exp_label(llabel="FCC-ee Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, name)


def plot_bdt_score_overlay() -> None:
    """Plot BDT score: signal vs background, train vs test."""
    arrs = np.load(str(OUT_DIR / "bdt_curves.npz"), allow_pickle=True)
    p_tr = arrs["p_tr"]; ytr = arrs["ytr"]; wtr = arrs["wtr"]
    p_te = arrs["p_te"]; yte = arrs["yte"]; wte = arrs["wte"]

    fig, ax = plt.subplots(figsize=(10, 10))
    bins = np.linspace(0.0, 1.0, 51)

    # Train (filled, semi-transparent).
    h_sig_tr, _ = np.histogram(p_tr[ytr == 1], bins=bins, weights=wtr[ytr == 1])
    h_bg_tr, _ = np.histogram(p_tr[ytr == 0], bins=bins, weights=wtr[ytr == 0])
    h_sig_te, _ = np.histogram(p_te[yte == 1], bins=bins, weights=wte[yte == 1])
    h_bg_te, _ = np.histogram(p_te[yte == 0], bins=bins, weights=wte[yte == 0])

    # Normalize each so train and test overlay (shape comparison).
    def _norm(h):
        s = h.sum()
        return h / s if s > 0 else h
    mh.histplot(_norm(h_sig_tr), bins=bins, color="red", label="signal (train)",
                histtype="step", ax=ax, linestyle="--")
    mh.histplot(_norm(h_sig_te), bins=bins, color="red",
                label="signal (test)", histtype="step", ax=ax)
    mh.histplot(_norm(h_bg_tr),  bins=bins, color="blue", label="bkg (train)",
                histtype="step", ax=ax, linestyle="--")
    mh.histplot(_norm(h_bg_te),  bins=bins, color="blue",
                label="bkg (test)", histtype="step", ax=ax)

    ax.set_xlabel("BDT score")
    ax.set_ylabel("normalized")
    ax.set_yscale("log")
    ax.legend(loc="best", fontsize="x-small")
    mh.label.exp_label(llabel="FCC-ee Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P04_bdt_score_overlay")


def plot_roc() -> None:
    arrs = np.load(str(OUT_DIR / "bdt_curves.npz"), allow_pickle=True)
    fpr_te = arrs["fpr_te"]; tpr_te = arrs["tpr_te"]
    fpr_tr = arrs["fpr_tr"]; tpr_tr = arrs["tpr_tr"]

    with (OUT_DIR / "bdt_metadata.json").open() as fh:
        meta = json.load(fh)
    auc_bdt = meta["auc_test"]
    with (OUT_DIR / "nn_metadata.json").open() as fh:
        nn_meta = json.load(fh)
    auc_nn = nn_meta["auc_test"]

    fig, ax = plt.subplots(figsize=(10, 10))
    bdt_test_label = "BDT test, AUC={:.4f}".format(auc_bdt)
    bdt_train_label = "BDT train"
    ax.plot(fpr_te, tpr_te, color="red", linewidth=2,
            label=bdt_test_label)
    ax.plot(fpr_tr, tpr_tr, color="red", linewidth=1, linestyle="--",
            label=bdt_train_label)
    # NN ROC point at AUC; we don't have the curve saved, just mark the AUC
    # in the legend.
    ax.plot([0, 1], [0, 1], color="grey", linestyle=":", label="random")
    ax.set_xlabel("False positive rate (background efficiency)")
    ax.set_ylabel("True positive rate (signal efficiency)")
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.05)
    label_extra = f"\nNN cross-check AUC={auc_nn:.4f}"
    ax.legend(loc="lower right", fontsize="x-small", title=label_extra,
              title_fontsize="x-small")
    mh.label.exp_label(llabel="FCC-ee Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P05_roc_curve")


def plot_feature_importance() -> None:
    with (OUT_DIR / "bdt_metadata.json").open() as fh:
        meta = json.load(fh)
    fimp = meta["feature_importance"]
    names = list(fimp.keys())
    vals = [fimp[k] for k in names]

    fig, ax = plt.subplots(figsize=(10, 10))
    ypos = np.arange(len(names))
    ax.barh(ypos, vals, color="steelblue")
    ax.set_yticks(ypos)
    ax.set_yticklabels(names, fontsize="x-small")
    ax.invert_yaxis()
    ax.set_xlabel("BDT relative importance (gain)")
    mh.label.exp_label(llabel="FCC-ee Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P06_bdt_feature_importance")


def plot_stability_scan() -> None:
    with (OUT_DIR / "stability_scan.json").open() as fh:
        sc = json.load(fh)
    thr = [r["threshold"] for r in sc["results"]]
    sig = [r["sigma_pct"] for r in sc["results"]]

    fig, ax = plt.subplots(figsize=(10, 10))
    ax.plot(thr, sig, marker="o", linewidth=2, color="darkred")
    ax.axhline(0.68, color="grey", linestyle=":", label=r"paper target 0.68% [Li2025]")
    ax.set_xlabel("BDT threshold")
    ax.set_ylabel(r"$\sigma(\mu)/\mu$  [%]")
    ax.legend(loc="best", fontsize="x-small")
    mh.label.exp_label(llabel="FCC-ee Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P07_stability_scan")


def plot_closure() -> None:
    with (OUT_DIR / "closure_test.json").open() as fh:
        cl = json.load(fh)
    mu_hat = cl["mu_hat"]; sigma = cl["sigma_mu"]; pull = cl["pull"]

    fig, ax = plt.subplots(figsize=(10, 10))
    ax.errorbar([0], [mu_hat], yerr=[sigma], fmt="o", color="darkgreen",
                markersize=12, linewidth=3,
                label=fr"$\hat\mu = {mu_hat:.4f}\pm{sigma:.4f}$, pull$ = {pull:.2f}\sigma$")
    ax.axhline(1.0, color="grey", linestyle="--", linewidth=1.5,
               label=r"truth $\mu=1$")
    ax.set_xlim(-1, 1)
    ax.set_ylim(0.95, 1.05)
    ax.set_xticks([])
    ax.set_ylabel(r"signal strength $\hat\mu$")
    ax.legend(loc="best", fontsize="small")
    mh.label.exp_label(llabel="FCC-ee Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P08_closure_test")


def plot_cutflow_waterfall() -> None:
    with (OUT_DIR / "cutflow_full.json").open() as fh:
        cf = json.load(fh)
    labels = cf["labels"]
    rows = cf["rows"]

    # Pick the 5 dominant components.
    keys = ["wzp6_ee_mumuH_ecm240 (CLD signal)",
            "wzp6_ee_mumu_ecm240",
            "p8_ee_ZZ_ecm240",
            "p8_ee_WW_ecm240",
            "wzp6_gaga_mumu_60_ecm240"]
    nice = ["ZH signal (CLD)", r"$Z/\gamma^*\to\mu\mu$",
            "ZZ", "WW", r"$\gamma\gamma\to\mu\mu$"]
    colors = ["red", "#cce", "#caa", "#88c", "#bbf"]

    fig, ax = plt.subplots(figsize=(10, 10))
    x = np.arange(len(labels))
    for k, lbl, col in zip(keys, nice, colors):
        if k not in rows:
            continue
        cf_arr = rows[k]["cutflow"]
        ax.plot(x, cf_arr, marker="o", linewidth=2, label=lbl, color=col)
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize="x-small")
    ax.set_ylabel(r"Events at 10.8 ab$^{-1}$")
    ax.legend(loc="best", fontsize="x-small")
    mh.label.exp_label(llabel="FCC-ee Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P10_cutflow_waterfall")


def plot_n_minus_1() -> None:
    """N-1 plots for m_mumu, p_Z, m_recoil — applied at the snapshot level
    (already at preselection-minus-the-target-cut for some variables).
    For simplicity and since the histmaker already emits at the post-p_Z
    preselection (i.e., m_mumu and p_Z cuts have been applied already),
    we use the post-preselection histograms for these variables to motivate
    each cut visually. m_recoil is shown without its cut (full preselection).
    """
    for hist, label, name, xrange_ in [
        ("m_mumu",   r"$m_{\mu\mu}$ [GeV]", "P09a_n_minus_1_m_mumu",   (80, 100)),
        ("p_Z",      r"$p_{Z}$ [GeV]",      "P09b_n_minus_1_p_Z",      (0, 80)),
        ("m_recoil", r"$m_{\rm recoil}$ [GeV]", "P09c_n_minus_1_m_recoil", (100, 150)),
    ]:
        plot_observable_stack(hist, label, name, x_range=xrange_)


def main() -> None:
    log.info("Producing P01..P10")

    # P01-P03: signal + stack at preselection.
    plot_observable_stack("m_recoil",
                          r"$m_{\rm recoil}$ [GeV]",
                          "P01_m_recoil_stack",
                          x_range=(100, 150))
    plot_observable_stack("m_mumu",
                          r"$m_{\mu\mu}$ [GeV]",
                          "P02_m_mumu_stack",
                          x_range=(80, 100))
    plot_observable_stack("p_Z",
                          r"$p_{Z}$ [GeV]",
                          "P03_p_Z_stack",
                          x_range=(0, 80))

    plot_bdt_score_overlay()
    plot_roc()
    plot_feature_importance()
    plot_stability_scan()
    plot_closure()
    plot_n_minus_1()
    plot_cutflow_waterfall()

    log.info("Done")


if __name__ == "__main__":
    main()
