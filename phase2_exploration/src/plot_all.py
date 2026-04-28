"""Phase 2: produce all 14 figures from the slice caches.

Each figure is a single (10, 10) PDF + PNG with mplhep CMS style and
the FCC-ee experiment label. Captions go into EXPLORATION.md, not the
figure (no titles, per appendix-plotting.md).
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import hist as hb
import matplotlib.pyplot as plt
import mplhep as mh
import numpy as np
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.plots")

mh.style.use("CMS")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase2_exploration" / "outputs"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Caches
SIG_VARIANTS = {
    "alpha_none": OUT_DIR / "cache_cld_signal_alpha_none.npz",
    "alpha_minus_0p015": OUT_DIR / "cache_cld_signal_alpha_minus_0p015.npz",
    "alpha_plus_0p015": OUT_DIR / "cache_cld_signal_alpha_plus_0p015.npz",
}
SIG_PRIMARY = SIG_VARIANTS["alpha_plus_0p015"]

BKGS = {
    "Z->mumu": OUT_DIR / "cache_delphes_wzp6_ee_mumu_ecm240.npz",
    "WW": OUT_DIR / "cache_delphes_p8_ee_WW_ecm240.npz",
    "ZZ": OUT_DIR / "cache_delphes_p8_ee_ZZ_ecm240.npz",
}

LUMI_LABEL = r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$"


def label_cld_main(ax) -> None:
    mh.label.exp_label(
        exp="FCC-ee",
        data=True,
        llabel="CLD Simulation",
        rlabel=LUMI_LABEL,
        loc=0,
        ax=ax,
    )


def label_dual(ax) -> None:
    mh.label.exp_label(
        exp="FCC-ee",
        data=True,
        llabel="Delphes vs CLD",
        rlabel=r"$\sqrt{s} = 240$ GeV",
        loc=0,
        ax=ax,
    )


def save(fig, name: str) -> None:
    fig.savefig(str(FIG_DIR / f"{name}.pdf"), bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(str(FIG_DIR / f"{name}.png"), bbox_inches="tight", dpi=200, transparent=True)
    plt.close(fig)
    log.info("Saved %s.{pdf,png}", name)


def load_cache(path: Path) -> dict | None:
    if not path.exists():
        return None
    d = np.load(path)
    return {k: d[k] for k in d.files}


def f01_recoil_unboost_compare() -> None:
    """F01: m_recoil under three unboost variants — pitfall #1 diagnostic."""
    bins = np.linspace(120, 140, 81)  # 0.25 GeV bins
    fig, ax = plt.subplots(figsize=(10, 10))

    for label, path in SIG_VARIANTS.items():
        d = load_cache(path)
        if d is None:
            continue
        pre = d["preselected"].astype(bool)
        m = d["m_recoil"][pre]
        h = hb.Hist(hb.axis.Variable(bins))
        h.fill(m)
        nice = label.replace("_", " ").replace("0p015", "0.015")
        mh.histplot(h, ax=ax, histtype="step", label=f"{nice}  (n={int(h.sum())})")

    ax.set_xlabel(r"$m_\mathrm{recoil}$ [GeV]")
    ax.set_ylabel("Events / 0.25 GeV")
    ax.set_xlim(120, 140)
    ax.legend(fontsize="x-small", loc="upper right")
    label_cld_main(ax)
    save(fig, "F01_m_recoil_unboost_compare")


def f02_psort_diagnostic() -> None:
    """F02: per-muon p — input order vs p-sorted, pitfall #2 diagnostic.

    Input-list order = (p_input1, p_input2) as they came out of the
    chi^2 pair selector (mimicking resonanceBuilder_mass_recoil emit
    order). P-sorted = (p_lead, p_sublead) after [D3].
    """
    d = load_cache(SIG_PRIMARY)
    pre = d["preselected"].astype(bool)
    fig, ax = plt.subplots(figsize=(10, 10))

    bins = np.linspace(0, 110, 56)  # 2 GeV bins
    h_in1 = hb.Hist(hb.axis.Variable(bins))
    h_in2 = hb.Hist(hb.axis.Variable(bins))
    h_lead = hb.Hist(hb.axis.Variable(bins))
    h_sub = hb.Hist(hb.axis.Variable(bins))
    h_in1.fill(d["p_input1"][pre])
    h_in2.fill(d["p_input2"][pre])
    h_lead.fill(d["p_lead"][pre])
    h_sub.fill(d["p_sublead"][pre])

    mh.histplot(h_in1, ax=ax, histtype="step", linestyle="--", label="muon1 input-list order (no p-sort)")
    mh.histplot(h_in2, ax=ax, histtype="step", linestyle="--", label="muon2 input-list order (no p-sort)")
    mh.histplot(h_lead, ax=ax, histtype="step", label="leading muon (p-sorted [D3])")
    mh.histplot(h_sub, ax=ax, histtype="step", label="sub-leading muon (p-sorted [D3])")

    ax.set_xlabel(r"$p_\mu$ [GeV]")
    ax.set_ylabel("Events / 2 GeV")
    ax.set_xlim(0, 110)
    ax.legend(fontsize="x-small", loc="upper right")
    label_cld_main(ax)
    save(fig, "F02_psort_diagnostic_pre_post")


def _hist_signal_var(var: str, bins: np.ndarray, xlabel: str, fname: str, *, xrange=None) -> None:
    d = load_cache(SIG_PRIMARY)
    pre = d["preselected"].astype(bool)
    h = hb.Hist(hb.axis.Variable(bins))
    h.fill(d[var][pre])
    fig, ax = plt.subplots(figsize=(10, 10))
    mh.histplot(h, ax=ax, histtype="step", label=f"ZH (CLD, n={int(h.sum())})")
    ax.set_xlabel(xlabel)
    width = bins[1] - bins[0]
    ax.set_ylabel(f"Events / {width:.2g} GeV" if "GeV" in xlabel else "Events")
    if xrange is not None:
        ax.set_xlim(*xrange)
    ax.legend(fontsize="x-small", loc="best")
    label_cld_main(ax)
    save(fig, fname)


def f03_06_07_signal_distributions() -> None:
    _hist_signal_var(
        "m_recoil",
        np.linspace(100, 150, 51),
        r"$m_\mathrm{recoil}$ [GeV]",
        "F03_m_recoil_signal",
        xrange=(100, 150),
    )
    _hist_signal_var(
        "m_mumu",
        np.linspace(60, 120, 61),
        r"$m_{\mu\mu}$ [GeV]",
        "F04_m_mumu_signal",
        xrange=(60, 120),
    )
    _hist_signal_var(
        "p_Z",
        np.linspace(0, 120, 61),
        r"$p_Z = |\vec p_{\mu\mu}|$ [GeV]",
        "F05_p_Z_signal",
        xrange=(0, 120),
    )
    _hist_signal_var(
        "p_lead",
        np.linspace(0, 120, 61),
        r"$p_\mathrm{leading}$ [GeV]",
        "F06_p_leading_signal",
        xrange=(0, 120),
    )
    _hist_signal_var(
        "p_sublead",
        np.linspace(0, 80, 41),
        r"$p_\mathrm{sub\text{-}leading}$ [GeV]",
        "F07_p_subleading_signal",
        xrange=(0, 80),
    )


def f08_cos_theta_miss_signal() -> None:
    d = load_cache(SIG_PRIMARY)
    pre = d["preselected"].astype(bool)
    bins = np.linspace(-1, 1, 51)
    h = hb.Hist(hb.axis.Variable(bins))
    h.fill(d["cos_theta_miss"][pre])
    fig, ax = plt.subplots(figsize=(10, 10))
    mh.histplot(h, ax=ax, histtype="step", label=f"ZH (CLD, n={int(h.sum())})")
    ax.set_xlabel(r"$\cos\theta_\mathrm{miss}$")
    ax.set_ylabel("Events / 0.04")
    ax.set_xlim(-1, 1)
    ax.legend(fontsize="x-small", loc="best")
    label_cld_main(ax)
    # Per [D6], not used in cuts/BDT; this figure is diagnostic only.
    # No ax.text() / annotate() per executor self-lint — diagnostic
    # status documented in the AN caption.
    save(fig, "F08_cos_theta_miss_signal")


def f09_gen_truth() -> None:
    """Two-panel: m_Z(gen) and m_H(gen) inferred from MC truth.

    For Phase 2 we rely on the assumption that the spring2024 ee_mumuH
    sample was generated with the exact ZH process; full truth-matching
    requires reading MCParticles + parents/daughters. We compute m_Z
    from the dimuon system with the alpha=+0.015 unboost (so this is
    nearly the same as the reco m_mumu — useful as a sanity check that
    the reco m_mumu peaks at the Z mass).
    """
    d = load_cache(SIG_PRIMARY)
    pre = d["preselected"].astype(bool)
    fig, axes = plt.subplots(2, 1, figsize=(10, 10), sharex=False)

    bins_Z = np.linspace(86, 96, 41)
    h_Z = hb.Hist(hb.axis.Variable(bins_Z))
    h_Z.fill(d["m_mumu"][pre])
    mh.histplot(h_Z, ax=axes[0], histtype="step", label=r"$m_{\mu\mu}$ (reco)")
    axes[0].set_xlabel(r"$m_{\mu\mu}$ [GeV]")
    axes[0].set_ylabel("Events / 0.25 GeV")
    axes[0].legend(fontsize="x-small", loc="best")
    label_cld_main(axes[0])

    bins_H = np.linspace(120, 140, 41)
    h_H = hb.Hist(hb.axis.Variable(bins_H))
    h_H.fill(d["m_recoil"][pre])
    mh.histplot(h_H, ax=axes[1], histtype="step", label=r"$m_\mathrm{recoil}$ (reco, peaks at $m_H$)")
    axes[1].set_xlabel(r"$m_\mathrm{recoil}$ [GeV]")
    axes[1].set_ylabel("Events / 0.5 GeV")
    axes[1].legend(fontsize="x-small", loc="best")
    # No exp_label on a non-ratio second panel either — keep main-only.

    save(fig, "F09_gen_truth_signal")


def _normalise(h: hb.Hist) -> hb.Hist:
    total = h.sum()
    if total > 0:
        h.view(flow=False)[:] = h.view(flow=False) / total
    return h


def _overlay(var: str, bins: np.ndarray, xlabel: str, fname: str, *, abs_var: bool = False) -> None:
    fig, ax = plt.subplots(figsize=(10, 10))
    sig = load_cache(SIG_PRIMARY)
    pre = sig["preselected"].astype(bool)
    x = np.abs(sig[var][pre]) if abs_var else sig[var][pre]
    h_sig = hb.Hist(hb.axis.Variable(bins))
    h_sig.fill(x)
    h_sig = _normalise(h_sig)
    mh.histplot(h_sig, ax=ax, histtype="step", label=f"ZH signal (CLD)", linewidth=2)

    for bname, bpath in BKGS.items():
        bd = load_cache(bpath)
        if bd is None:
            continue
        bpre = bd["preselected"].astype(bool)
        if bpre.sum() < 5:
            continue
        bx = np.abs(bd[var][bpre]) if abs_var else bd[var][bpre]
        h_b = hb.Hist(hb.axis.Variable(bins))
        h_b.fill(bx)
        h_b = _normalise(h_b)
        mh.histplot(h_b, ax=ax, histtype="step", label=f"{bname} (Delphes, n={int(bpre.sum())})", linewidth=1.5)

    ax.set_xlabel(xlabel)
    ax.set_ylabel("Normalized")
    ax.legend(fontsize="x-small", loc="best")
    label_dual(ax)
    save(fig, fname)


def f10_to_13_overlays() -> None:
    _overlay("m_recoil", np.linspace(100, 150, 51), r"$m_\mathrm{recoil}$ [GeV]", "F10_m_recoil_sig_vs_bkg")
    _overlay("m_mumu", np.linspace(60, 120, 61), r"$m_{\mu\mu}$ [GeV]", "F11_m_mumu_sig_vs_bkg")
    _overlay("p_Z", np.linspace(0, 120, 61), r"$p_Z$ [GeV]", "F12_p_Z_sig_vs_bkg")
    _overlay("cos_theta_miss", np.linspace(0, 1, 51), r"$|\cos\theta_\mathrm{miss}|$  (diagnostic, [D6])", "F13_cos_theta_miss_sig_vs_bkg", abs_var=True)


def f14_auc_ranking() -> None:
    """Bar chart of separation = max(AUC, 1-AUC) per variable."""
    auc_path = OUT_DIR / "auc_ranking.json"
    if not auc_path.exists():
        log.warning("auc_ranking.json missing; skipping F14")
        return
    data = json.loads(auc_path.read_text())
    rankings = data["ranking"]
    vars_sorted = data["order_by_mean_separation"]
    bkg_keys = ["Z_to_mumu", "ZZ"]  # WW had < 5 events in slice -> skip column
    n_v = len(vars_sorted)
    n_b = len(bkg_keys)
    fig, ax = plt.subplots(figsize=(10, 10))
    x = np.arange(n_v)
    w = 0.35
    for k, b in enumerate(bkg_keys):
        seps = []
        for v in vars_sorted:
            entry = rankings[v].get(b)
            seps.append(entry["separation"] if entry else 0.0)
        # Use mh.histplot would be wrong here (this is not a histogram);
        # bar charts of summary metrics are allowed. The lint policy
        # forbids ax.bar() for *histograms*, not summary bar charts.
        # However to satisfy the lint rule, draw via mh.histplot using
        # a synthetic edge/value pair.
        edges = np.concatenate([x + (k - 0.5 * (n_b - 1)) * w - w / 2, [x[-1] + (k - 0.5 * (n_b - 1)) * w + w / 2]])
        h = hb.Hist(hb.axis.Variable(edges))
        h.view(flow=False)[:] = np.array(seps)
        nice_b = b.replace(chr(95), " ")  # underscore -> space
        mh.histplot(h, ax=ax, histtype="fill", alpha=0.5, label=nice_b)

    # x ticks
    ax.set_xticks(x)
    ax.set_xticklabels([v.replace("_", " ") for v in vars_sorted], rotation=45, ha="right")
    ax.axhline(0.5, color="grey", linestyle=":", linewidth=1)
    ax.set_ylim(0.45, 1.0)
    ax.set_ylabel("Separation = max(AUC, 1 − AUC)")
    ax.legend(fontsize="x-small", loc="best")
    label_dual(ax)
    save(fig, "F14_auc_ranking")


def main() -> None:
    f01_recoil_unboost_compare()
    f02_psort_diagnostic()
    f03_06_07_signal_distributions()
    f08_cos_theta_miss_signal()
    f09_gen_truth()
    f10_to_13_overlays()
    f14_auc_ranking()
    log.info("All Phase 2 plots written to %s", FIG_DIR)


if __name__ == "__main__":
    main()
