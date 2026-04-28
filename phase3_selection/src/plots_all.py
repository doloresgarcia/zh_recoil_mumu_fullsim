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
from mplhep import mpl_magic  # extends y-axis to keep legend off data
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

# Common rlabel + exp args. The `llabel` is set per-figure to one of:
#   "CLD Simulation"     (signal-only / CLD-only figures)
#   "Delphes Simulation" (Delphes-only figures)
#   "Simulation"         (mixed CLD-signal + Delphes-BG stacks; the
#                         caption acknowledges the chain mix — fixer
#                         iter1 finding A3)
# Setting `llabel="FCC-ee Simulation"` while `exp="FCC-ee"` collides
# the experiment label with the rlabel ("FCC-ee FCC-ee Simulation
# sqrt(s)=…") so it is forbidden.
EXP_KW_FCCEE = dict(
    exp="FCC-ee", data=True,
    rlabel=r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$",
    loc=0,
)

# Publication-quality labels for BDT input feature names (fixer iter1 A5).
FEATURE_LABEL = {
    "m_mumu":      r"$m_{\mu\mu}$",
    "p_Z":         r"$p_{Z}$",
    "theta_ll":    r"$\theta_{\mu\mu}$",
    "muon1_p":     r"$p_{\mu_1}$",
    "muon1_theta": r"$\theta_{\mu_1}$",
    "muon2_p":     r"$p_{\mu_2}$",
    "muon2_theta": r"$\theta_{\mu_2}$",
    "acoplan":     "Acoplanarity",
    "acolin":      "Acolinearity",
}

# Publication-quality cutflow stage labels (fixer iter1 A6).
CUTFLOW_LABEL_MAP = {
    "all":                          "all",
    ">=2 muons (p>20 GeV)":         r"$\geq 2$ muons ($p>20$ GeV)",
    "OS pair (chi2)":               r"OS pair ($\chi^2$)",
    "86 < m_mumu < 96 GeV":         r"$86<m_{\mu\mu}<96$ GeV",
    "20 < p_Z < 70 GeV":            r"$20<p_Z<70$ GeV",
    "120 < m_recoil < 140 GeV":     r"$120<m_\mathrm{recoil}<140$ GeV",
}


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
                          x_range: tuple = None, log_y: bool = False,
                          cut_window: tuple = None,
                          legend_loc: str = "best") -> None:
    """Plot ZH signal + stacked Delphes BG histograms for a single observable.

    The stack mixes the CLD-signal sample with Delphes-IDEA backgrounds
    (per [D1]), so the experiment label uses the generic
    `llabel="Simulation"` (fixer iter1 A3); the per-process composition
    is named in the AN caption.

    `cut_window=(lo, hi)` adds a light grey vertical axvspan over the
    selection window — used by the N-1 plots to motivate each cut
    visually (fixer iter1 A1).
    """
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

    # Cut-window annotation (N-1 plots only).
    if cut_window is not None:
        cw_lo, cw_hi = cut_window
        cw_label = f"selection: [{cw_lo:g}, {cw_hi:g}]"
        ax.axvspan(cw_lo, cw_hi,
                   color="grey", alpha=0.15, zorder=0,
                   label=cw_label)

    ax.set_xlabel(x_label)
    ax.set_ylabel(r"Events / bin (10.8 ab$^{-1}$)")
    if x_range is not None:
        ax.set_xlim(*x_range)
    if log_y:
        ax.set_yscale("log")
    ax.legend(loc=legend_loc, fontsize="x-small")
    # mpl_magic extends the y-axis to make room for the legend so it does
    # not overlap data (fixer iter1 A4).
    mpl_magic(ax, soft_fail=True)
    mh.label.exp_label(llabel="Simulation", **EXP_KW_FCCEE, ax=ax)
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
    ax.set_ylabel("Normalised events")
    ax.set_yscale("log")
    # P04 has the lowest density at upper-left in our sample (signal
    # accumulates near 1, background near 0); fix legend there to avoid
    # overlapping the signal-test step at score 0.7-0.9 (fixer iter1 B2).
    ax.legend(loc="upper left", fontsize="x-small")
    mpl_magic(ax, soft_fail=True)
    mh.label.exp_label(llabel="Simulation", **EXP_KW_FCCEE, ax=ax)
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
    bdt_test_label = f"BDT test, AUC={auc_bdt:.4f}"
    bdt_train_label = f"BDT train, AUC={meta['auc_train']:.4f}"
    nn_label = f"MLP cross-check, AUC={auc_nn:.4f} (no curve)"
    ax.plot(fpr_te, tpr_te, color="red", linewidth=2,
            label=bdt_test_label)
    ax.plot(fpr_tr, tpr_tr, color="red", linewidth=1, linestyle="--",
            label=bdt_train_label)
    ax.plot([0, 1], [0, 1], color="grey", linestyle=":", label="random")
    # Add the MLP cross-check as a phantom legend entry (no curve) so
    # the reader knows the cross-check exists without an empty title row
    # (fixer iter1 B4).
    ax.plot([], [], color="black", linestyle="-", linewidth=0,
            marker="None", label=nn_label)
    ax.set_xlabel("False positive rate (background efficiency)")
    ax.set_ylabel("True positive rate (signal efficiency)")
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.05)
    ax.legend(loc="lower right", fontsize="x-small")
    mh.label.exp_label(llabel="Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P05_roc_curve")


def plot_feature_importance() -> None:
    """BDT feature importance — categorical horizontal bar chart.

    `mh.histplot` is the standard for histograms, but a feature-importance
    plot is a CATEGORICAL bar chart over feature names, not a binned
    distribution; using `ax.barh` is a documented targeted-rule waiver
    (same exception that Phase 2 F14 took for the AUC bar chart). The
    visual output is a horizontal bar chart with publication-quality
    labels (LaTeX names, not Python identifiers) — fixer iter1 A5/A7.
    """
    with (OUT_DIR / "bdt_metadata.json").open() as fh:
        meta = json.load(fh)
    fimp = meta["feature_importance"]
    names = list(fimp.keys())
    vals = [fimp[k] for k in names]

    # Map raw feature names to publication-quality LaTeX labels.
    pretty = [FEATURE_LABEL.get(n, n) for n in names]

    fig, ax = plt.subplots(figsize=(10, 10))
    ypos = np.arange(len(names))
    ax.barh(ypos, vals, color="steelblue")  # noqa: rule waiver — categorical
    ax.set_yticks(ypos)
    ax.set_yticklabels(pretty, fontsize="x-small")
    ax.invert_yaxis()
    ax.set_xlabel("BDT relative importance (gain)")
    mh.label.exp_label(llabel="Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P06_bdt_feature_importance")


def plot_stability_scan() -> None:
    with (OUT_DIR / "stability_scan.json").open() as fh:
        sc = json.load(fh)
    thr = [r["threshold"] for r in sc["results"]]
    sig = [r["sigma_pct"] for r in sc["results"]]
    rel_var = sc.get("rel_variation", 0.0)

    fig, ax = plt.subplots(figsize=(10, 10))
    rv_pct = 100.0 * rel_var
    sig_label = fr"$\sigma(\mu)/\mu$  (rel.\,var.\,= {rv_pct:.1f}%)"
    ax.plot(thr, sig, marker="o", linewidth=2, color="darkred",
            label=sig_label)
    ax.axhline(0.68, color="grey", linestyle=":",
               label=r"paper target 0.68% [Li2025]")
    ax.set_xlabel("BDT threshold")
    ax.set_ylabel(r"$\sigma(\mu)/\mu$  [%]")
    ax.set_ylim(0.5, 1.0)  # widen so the rel-var of ~9% is visually obvious
    ax.legend(loc="upper left", fontsize="x-small")
    mpl_magic(ax, soft_fail=True)
    mh.label.exp_label(llabel="Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P07_stability_scan")


def plot_closure() -> None:
    with (OUT_DIR / "closure_test.json").open() as fh:
        cl = json.load(fh)
    mu_hat = cl["mu_hat"]; sigma = cl["sigma_mu"]; pull = cl["pull"]

    fig, ax = plt.subplots(figsize=(10, 10))
    # Closure-pass band: |pull| < 2 ⇒ μ ∈ [1 − 2σ, 1 + 2σ] (fixer iter1).
    band_lo = 1.0 - 2.0 * sigma
    band_hi = 1.0 + 2.0 * sigma
    band_label = (fr"closure pass band $|\mathrm{{pull}}|<2$: "
                  f"[{band_lo:.4f}, {band_hi:.4f}]")
    ax.axhspan(band_lo, band_hi, color="grey", alpha=0.15,
               label=band_label)
    ax.errorbar([0], [mu_hat], yerr=[sigma], fmt="o", color="darkgreen",
                markersize=12, linewidth=3,
                label=fr"$\hat\mu = {mu_hat:.4f}\pm{sigma:.4f}$, pull = {pull:.2f}$\sigma$")
    ax.axhline(1.0, color="grey", linestyle="--", linewidth=1.5,
               label=r"truth $\mu=1$")
    # Tight x-range — there is no x-axis observable here (single fit point).
    ax.set_xticks([])
    ax.set_ylabel(r"signal strength $\hat\mu$")
    ax.legend(loc="upper right", fontsize="small")
    # mpl_magic on the closure plot would re-expand the y-limits to fit
    # the legend; we want the tight band to dominate the canvas, so we
    # set the y-limits AFTER mpl_magic and use a shorter legend label.
    ax.set_xlim(-0.3, 0.3)
    ax.set_ylim(0.97, 1.03)
    mh.label.exp_label(llabel="Simulation", **EXP_KW_FCCEE, ax=ax)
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
    # Distinguish gamma-gamma from Z/gamma* by using a darker shade for
    # the former — fixer iter1 C4.
    colors = ["red", "#cce", "#caa", "#88c", "#5577aa"]

    # Map raw cutflow stage labels (which contain bare underscores in
    # variable names like "m_mumu", "p_Z", "m_recoil") to LaTeX-rendered
    # publication labels — fixer iter1 A6.
    pretty_labels = [CUTFLOW_LABEL_MAP.get(lbl, lbl) for lbl in labels]

    fig, ax = plt.subplots(figsize=(10, 10))
    x = np.arange(len(labels))
    for k, lbl, col in zip(keys, nice, colors):
        if k not in rows:
            continue
        cf_arr = rows[k]["cutflow"]
        ax.plot(x, cf_arr, marker="o", linewidth=2, label=lbl, color=col)
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(pretty_labels, rotation=30, ha="right",
                       fontsize="x-small")
    ax.set_ylabel(r"Events at 10.8 ab$^{-1}$")
    ax.legend(loc="upper right", fontsize="x-small")
    mpl_magic(ax, soft_fail=True)
    mh.label.exp_label(llabel="Simulation", **EXP_KW_FCCEE, ax=ax)
    save_fig(fig, "P10_cutflow_waterfall")


def plot_n_minus_1() -> None:
    """True N-1 plots for the three preselection cuts (fixer iter1 A1).

    Each histogram is filled at the dataframe stage where the named cut
    has NOT yet been applied:

    - `m_mumu_n1`: filled on `df_pair` (post OS-pair, pre m_mumu and pre
      p_Z). Range [60, 120] GeV exposes the Z peak and any non-Z
      contamination outside the [86, 96] GeV cut window.
    - `p_Z_n1`:    filled on `df_mll` (post m_mumu, pre p_Z). Range
      [0, 100] GeV exposes the signal kinematic edge ~51 GeV and the
      high-p_Z Z/gamma* tail rejected by the [20, 70] GeV cut.
    - `m_recoil_n1`: filled on `df_pz` (post m_mumu and post p_Z, pre
      m_recoil). Mirrors the binning of `m_recoil` but is read from a
      distinct histogram so P09c is not byte-identical to P01.

    Each plot is annotated with the selection-window axvspan (the cut
    that this N-1 plot motivates).
    """
    plot_observable_stack(
        "m_mumu_n1", r"$m_{\mu\mu}$ [GeV]",
        "P09a_n_minus_1_m_mumu",
        x_range=(60, 120),
        cut_window=(86, 96),
        legend_loc="upper left",
    )
    plot_observable_stack(
        "p_Z_n1", r"$p_{Z}$ [GeV]",
        "P09b_n_minus_1_p_Z",
        x_range=(0, 100),
        cut_window=(20, 70),
        legend_loc="upper right",
    )
    plot_observable_stack(
        "m_recoil_n1", r"$m_\mathrm{recoil}$ [GeV]",
        "P09c_n_minus_1_m_recoil",
        x_range=(100, 150),
        cut_window=(120, 140),
        legend_loc="upper right",
    )


def main() -> None:
    log.info("Producing P01..P10")

    # P01-P03: signal + stack at preselection. Legend locations are
    # chosen explicitly to avoid overlap with peaked features (the
    # m_recoil signal sits at 125 GeV near the centre of the canvas;
    # the m_mumu Z peak sits at 91 GeV; the p_Z signal edge sits at
    # ~51 GeV) — fixer iter1 A4.
    plot_observable_stack("m_recoil",
                          r"$m_\mathrm{recoil}$ [GeV]",
                          "P01_m_recoil_stack",
                          x_range=(100, 150),
                          legend_loc="upper right")
    plot_observable_stack("m_mumu",
                          r"$m_{\mu\mu}$ [GeV]",
                          "P02_m_mumu_stack",
                          x_range=(80, 100),
                          legend_loc="upper left")
    plot_observable_stack("p_Z",
                          r"$p_{Z}$ [GeV]",
                          "P03_p_Z_stack",
                          x_range=(0, 80),
                          legend_loc="upper left")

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
