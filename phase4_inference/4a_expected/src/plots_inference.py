"""Phase 4a inference plots.

Per Phase 4 CLAUDE.md gate 5: every NP gets a per-systematic impact figure.
Other plots: NP impact ranking (top 10), GoF toy distribution, bias-test
linear-response, 2-region stability scan, validation target,
flagship m_recoil postfit (high-MVA + low-MVA), BDT score postfit.

All plots: CMS style, figsize=(10,10), no titles, exp_label only on main
panel, ratio panels with hspace=0, save PDF + PNG with bbox_inches="tight"
dpi=200 transparent=True, plt.close() after.

R11/R12/R13/R14 fixes Phase 4a iter1:
- NP_LABELS map used for legends + y-tick labels (no more code IDs)
- Main-panel x-tick labels suppressed via tick_params(labelbottom=False)
- Ratio outliers clipped to [0.5, 1.5] (or NP-appropriate margin)
- validation_target legend moved to lower right (away from σ_total bar)
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mplhep as mh

from _common import (
    BIN_EDGES,
    M_RECOIL_HI,
    M_RECOIL_LO,
    NP_LABELS,
    PHASE4A_FIG,
    PHASE4A_OUT,
    REGIONS,
    SAMPLES,
    cms_label,
    log,
    np_label,
    setup_plot_style,
)

setup_plot_style()


# ---------------------------------------------------------------------------
def _save(fig, name: str) -> None:
    fig.savefig(PHASE4A_FIG / f"{name}.pdf", bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(PHASE4A_FIG / f"{name}.png", bbox_inches="tight", dpi=200, transparent=True)
    plt.close(fig)
    log.info("saved %s.{pdf,png}", PHASE4A_FIG / name)


def _bin_centres() -> np.ndarray:
    return 0.5 * (BIN_EDGES[:-1] + BIN_EDGES[1:])


# ---------------------------------------------------------------------------
def plot_per_np_impact(ws_dict: dict, np_name: str) -> None:
    """Per-NP shape variation in the high-MVA region (sum over samples), as ratio panel."""
    high_mva = next(c for c in ws_dict["channels"] if c["name"] == "high_mva")
    nom = np.zeros(50)
    up = np.zeros(50)
    dn = np.zeros(50)
    for s in high_mva["samples"]:
        d = np.asarray(s["data"], dtype=float)
        nom = nom + d
        up_d = d.copy()
        dn_d = d.copy()
        for mod in s["modifiers"]:
            if mod["name"] != np_name:
                continue
            if mod["type"] == "histosys":
                up_d = np.asarray(mod["data"]["hi_data"], dtype=float)
                dn_d = np.asarray(mod["data"]["lo_data"], dtype=float)
            elif mod["type"] == "normsys":
                up_d = d * mod["data"]["hi"]
                dn_d = d * mod["data"]["lo"]
        up = up + up_d
        dn = dn + dn_d

    fig, (ax_main, ax_ratio) = plt.subplots(
        2, 1, figsize=(10, 10), gridspec_kw={"height_ratios": [3, 1]}, sharex=True
    )
    fig.subplots_adjust(hspace=0)
    label_text = np_label(np_name)
    mh.histplot(nom, BIN_EDGES, ax=ax_main, label="Nominal", histtype="step", color="black")
    label_up = label_text + r" $+1\sigma$"
    label_dn = label_text + r" $-1\sigma$"
    mh.histplot(up, BIN_EDGES, ax=ax_main, label=label_up, histtype="step", color="C0", linestyle="--")
    mh.histplot(dn, BIN_EDGES, ax=ax_main, label=label_dn, histtype="step", color="C3", linestyle="--")
    ax_main.set_ylabel("Events / GeV")
    ax_main.legend(fontsize="x-small", loc="upper right")
    cms_label(ax_main)
    # Suppress main-panel bottom tick labels (R12 fix — ratio-panel
    # boundary tick collision).
    ax_main.tick_params(axis="x", labelbottom=False)

    ratio_up = np.divide(up, nom, out=np.ones_like(up), where=nom > 0)
    ratio_dn = np.divide(dn, nom, out=np.ones_like(dn), where=nom > 0)
    mh.histplot(ratio_up, BIN_EDGES, ax=ax_ratio, color="C0", linestyle="--", histtype="step")
    mh.histplot(ratio_dn, BIN_EDGES, ax=ax_ratio, color="C3", linestyle="--", histtype="step")
    ax_ratio.axhline(1.0, color="black", linewidth=0.5)
    ax_ratio.set_xlabel(r"$m_{\mathrm{recoil}}$ [GeV]")
    ax_ratio.set_ylabel("Var / Nom")

    # Compute ratio span using bins where nominal is well-populated, with
    # outlier clipping (R13 fix). For NPs that produce extreme ratios in
    # nearly-empty bins, clip to a sensible range.
    well_pop = nom >= 1.0
    if well_pop.sum() > 0:
        ratio_up_clean = ratio_up[well_pop]
        ratio_dn_clean = ratio_dn[well_pop]
        # Use 95th percentile to clip outliers from the few nearly-empty
        # bins that may still pass the >= 1 cut.
        max_dev = max(
            np.percentile(np.abs(ratio_up_clean - 1), 95),
            np.percentile(np.abs(ratio_dn_clean - 1), 95),
        )
        max_dev = max(max_dev, 1e-3)
        margin = 1.5 * max_dev
    else:
        margin = 0.05
    # Cap the ratio panel margin at ±50% to avoid unreadable tiny shape
    # changes drowned by single-bin outliers.
    margin = min(margin, 0.5)
    ax_ratio.set_ylim(1 - margin, 1 + margin)
    ax_main.set_xlim(M_RECOIL_LO, M_RECOIL_HI)
    _save(fig, f"impact_{np_name}")


def plot_np_ranking(np_table: list[dict], n: int = 10) -> None:
    rows = np_table[:n]
    # R11 fix: use NP_LABELS instead of code identifiers for y-tick labels.
    names = [np_label(r["np"]) for r in rows]
    ups = np.array([(r["delta_mu_up"] or 0) * 100 for r in rows])
    dns = np.array([(r["delta_mu_dn"] or 0) * 100 for r in rows])
    y = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.hlines(y - 0.2, 0, ups, colors="C0", linewidth=8, label=r"$+1\sigma$")
    ax.hlines(y + 0.2, 0, dns, colors="C3", linewidth=8, label=r"$-1\sigma$")
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlabel(r"$\Delta\mu$ [%]")
    ax.axvline(0, color="black", linewidth=0.5)
    ax.legend(fontsize="x-small", loc="lower right")
    cms_label(ax)
    _save(fig, "np_impact_ranking")


def plot_gof_toys(gof: dict) -> None:
    toys = np.asarray(gof["toy_saturated_two_nll"], dtype=float)
    obs = float(gof["saturated_two_nll_obs"])
    fig, ax = plt.subplots(figsize=(10, 10))
    bins = np.linspace(toys.min(), max(toys.max(), obs) * 1.05, 30)
    ax.hist(toys, bins=bins, histtype="step", color="C0", label=f"Toy distribution (n={toys.size})")
    ax.axvline(obs, color="C3", linewidth=2, label=f"Asimov observed = {obs:.2f}")
    ax.set_xlabel(r"Saturated $-2\log L$")
    ax.set_ylabel("Toys")
    ax.legend(fontsize="x-small", loc="upper right")
    cms_label(ax)
    _save(fig, "gof_toys")


def plot_bias_test(bias: dict) -> None:
    """Linear-response bias test plot (R6 fix Phase 4a iter1).

    Two panels:
    - Top: linear-response scan — bias vs perturbation, with linear fit
      slope β.
    - Bottom: Li2025 per-mode reference biases (NOT this analysis;
      annotated as published prior).
    """
    fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=(10, 10), height_ratios=[1, 1])
    fig.subplots_adjust(hspace=0.45)

    # Top panel: linear-response scan
    scan = bias["linear_response_scan"]
    rows = scan["perturbations"]
    perts = []
    bias_vals = []
    for r in rows:
        if r["bias_up_pct"] is not None:
            perts.append(r["perturbation_pct"])
            bias_vals.append(r["bias_up_pct"])
        if r["bias_dn_pct"] is not None:
            perts.append(-r["perturbation_pct"])
            bias_vals.append(r["bias_dn_pct"])
    perts = np.array(perts)
    bias_vals = np.array(bias_vals)
    beta = scan["beta_bias_per_perturbation"]
    ax_top.scatter(perts, bias_vals, s=80, color="C0", label="Refit bias")
    xs = np.linspace(perts.min() * 1.1, perts.max() * 1.1, 50)
    ax_top.plot(xs, beta * xs, color="C3", linestyle="--",
                label=fr"Linear fit $\beta={beta:.3f}$")
    ax_top.axhline(0.68, color="grey", linestyle=":", linewidth=0.7,
                   label=r"$\pm 0.68\%$ pass band")
    ax_top.axhline(-0.68, color="grey", linestyle=":", linewidth=0.7)
    ax_top.axhline(0, color="black", linewidth=0.5)
    ax_top.set_xlabel("ZH high-MVA perturbation [%]")
    ax_top.set_ylabel(r"Bias on $\hat{\mu}$ [%]")
    ax_top.legend(fontsize="x-small", loc="upper left")
    cms_label(ax_top)

    # Bottom panel: Li2025 per-mode reference values
    li2025 = bias["li2025_per_mode_reference"]
    rows_li = li2025["rows"]
    modes = [r["mode"] for r in rows_li]
    li_b = [r["ref_bias_li2025_pct"] for r in rows_li]
    x = np.arange(len(modes))
    ax_bot.scatter(x, li_b, s=80, marker="o", color="C2",
                   label="Li2025 Tbl 2 (published prior)")
    ax_bot.axhline(0.68, color="grey", linestyle=":", linewidth=0.7,
                   label=r"$\pm 0.68\%$ pass band")
    ax_bot.axhline(-0.68, color="grey", linestyle=":", linewidth=0.7)
    ax_bot.axhline(0, color="black", linewidth=0.5)
    ax_bot.set_xticks(x)
    ax_bot.set_xticklabels([fr"H$\rightarrow${m}" for m in modes], rotation=40, ha="right")
    ax_bot.set_ylabel("Bias [%]")
    ax_bot.legend(fontsize="x-small", loc="upper left")

    _save(fig, "bias_test_table")


def plot_per_mode_efficiency(per_mode: dict) -> None:
    rows = per_mode["rows"]
    modes = [r["mode"] for r in rows]
    bias = np.array([r["bias_pct"] for r in rows])
    x = np.arange(len(modes))
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.vlines(x, 0, bias, colors="C0", linewidth=8)
    ax.axhline(0, color="black", linewidth=0.5)
    ax.axhline(0.68, color="grey", linestyle="--", linewidth=0.7, label=r"$\pm 0.68\%$ pass band")
    ax.axhline(-0.68, color="grey", linestyle="--", linewidth=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels([fr"H$\rightarrow${m}" for m in modes], rotation=40, ha="right")
    ax.set_ylabel("Per-mode bias [%]")
    ax.legend(fontsize="x-small", loc="upper left")
    cms_label(ax)
    _save(fig, "per_mode_efficiency")


def plot_stability_2region(stab: dict) -> None:
    rs = stab["results"]
    bs = [r["boundary"] for r in rs]
    sigs = [r["sigma_pct"] for r in rs]
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.plot(bs, sigs, marker="o", color="C0", linewidth=2, label=r"2-region scan $\sigma_\mu$")
    op_idx = bs.index(0.86) if 0.86 in bs else None
    if op_idx is not None:
        ax.scatter([0.86], [sigs[op_idx]], s=200, marker="*", color="C3",
                   zorder=5, label=r"Operating point (BDT $\geq 0.86$)")
    ax.set_xlabel("BDT region boundary")
    ax.set_ylabel(r"$\sigma_\mu$ [%]")
    ax.legend(fontsize="x-small", loc="upper right")
    cms_label(ax)
    _save(fig, "stability_2region")


def plot_validation_target(fit: dict, gof: dict) -> None:
    sigma = fit["sigma_zh_pct"]
    sigma_data_only = fit.get("sigma_stat_data_only", 0) * 100
    vt = gof["validation_target"]
    target = vt["li2025_target_sigma_zh_rel"] * 100
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.vlines([0], 0, sigma, colors="C0", linewidth=40,
              label=r"This analysis $\sigma_{\mathrm{total}}$")
    ax.vlines([1], 0, sigma_data_only, colors="C2", linewidth=40,
              label=r"This analysis $\sigma_{\mathrm{stat,data}}$ (Phase 3 baseline)")
    ax.vlines([2], 0, target, colors="C3", linewidth=40, label="Li2025 Tbl 1 target")
    ax.axhline(target, color="grey", linestyle="--", linewidth=0.7)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels([r"$\sigma_{\mathrm{total}}$", r"$\sigma_{\mathrm{stat,data}}$", "Li2025 ref"])
    ax.set_ylabel(r"$\sigma(ZH)/ZH$ [%]")
    # R14 fix: move legend to LOWER RIGHT to avoid overlap with σ_total bar.
    ax.legend(fontsize="x-small", loc="lower right")
    cms_label(ax)
    _save(fig, "validation_target")


def plot_m_recoil_postfit(ws_dict: dict, region: str, name_suffix: str) -> None:
    ch = next(c for c in ws_dict["channels"] if c["name"] == region)
    nominal_per_sample = {s["name"]: np.asarray(s["data"], dtype=float) for s in ch["samples"]}
    fig, ax = plt.subplots(figsize=(10, 10))
    bg_names = ["WW", "ZZ", "Zmumu", "Rare"]
    bg_data = [nominal_per_sample[n] for n in bg_names]
    bg_colours = ["#1f77b4", "#9467bd", "#17becf", "#bcbd22"]
    mh.histplot(
        bg_data, BIN_EDGES, ax=ax, stack=True, histtype="fill",
        label=bg_names, color=bg_colours,
    )
    zh = nominal_per_sample["ZH"]
    total_bg = np.sum(np.asarray(bg_data), axis=0)
    mh.histplot(total_bg + zh, BIN_EDGES, ax=ax, color="red", histtype="step", label="ZH+stack (signal)")
    ax.set_xlabel(r"$m_{\mathrm{recoil}}$ [GeV]")
    ax.set_ylabel("Events / GeV")
    ax.legend(fontsize="x-small", loc="upper right")
    # R-Cat-B-V6 fix: tighten x-range to where content lives.
    ax.set_xlim(115, 145) if region == "high_mva" else ax.set_xlim(M_RECOIL_LO, M_RECOIL_HI)
    cms_label(ax)
    _save(fig, f"m_recoil_postfit_{name_suffix}")


# ---------------------------------------------------------------------------
def main() -> None:
    ws_dict = json.loads((PHASE4A_OUT / "model_workspace.json").read_text())

    shape_nps = [
        "lumi",
        "mu_id_iso_eff",
        "norm_WW",
        "norm_ZZ",
        "norm_Zmumu",
        "norm_Rare",
        "bes",
        "sqrts",
        "muon_scale",
        "muon_resolution",
        "isr",
        "fsr",
        "delphes_cld_env",
    ]
    for npn in shape_nps:
        try:
            plot_per_np_impact(ws_dict, npn)
        except Exception as exc:
            log.warning("plot for %s failed: %s", npn, exc)

    if (PHASE4A_OUT / "np_impact_table.json").exists():
        np_table = json.loads((PHASE4A_OUT / "np_impact_table.json").read_text())
        try:
            plot_np_ranking(np_table)
        except Exception as exc:
            log.warning("ranking plot failed: %s", exc)

    if (PHASE4A_OUT / "gof_results.json").exists():
        gof = json.loads((PHASE4A_OUT / "gof_results.json").read_text())
        try:
            plot_gof_toys(gof)
        except Exception as exc:
            log.warning("gof plot failed: %s", exc)
    else:
        gof = None

    if (PHASE4A_OUT / "bias_tests.json").exists():
        bias = json.loads((PHASE4A_OUT / "bias_tests.json").read_text())
        try:
            plot_bias_test(bias)
        except Exception as exc:
            log.warning("bias plot failed: %s", exc)

    if (PHASE4A_OUT / "per_mode_efficiency.json").exists():
        per_mode = json.loads((PHASE4A_OUT / "per_mode_efficiency.json").read_text())
        try:
            plot_per_mode_efficiency(per_mode)
        except Exception as exc:
            log.warning("per_mode plot failed: %s", exc)

    if (PHASE4A_OUT / "stability_2region.json").exists():
        stab = json.loads((PHASE4A_OUT / "stability_2region.json").read_text())
        try:
            plot_stability_2region(stab)
        except Exception as exc:
            log.warning("stability plot failed: %s", exc)

    if (PHASE4A_OUT / "asimov_fit_results.json").exists() and gof is not None:
        fit = json.loads((PHASE4A_OUT / "asimov_fit_results.json").read_text())
        try:
            plot_validation_target(fit, gof)
        except Exception as exc:
            log.warning("validation target plot failed: %s", exc)

    for region, suffix in [("high_mva", "high_mva"), ("low_mva", "low_mva")]:
        try:
            plot_m_recoil_postfit(ws_dict, region, suffix)
        except Exception as exc:
            log.warning("postfit plot %s failed: %s", region, exc)


if __name__ == "__main__":
    main()
