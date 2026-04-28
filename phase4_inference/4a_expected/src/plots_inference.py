"""Phase 4a inference plots.

Per Phase 4 CLAUDE.md gate 5: every NP gets a per-systematic impact figure.
Other plots: NP impact ranking (top 10), GoF toy distribution, bias-test
table, per-mode efficiency, 2-region stability scan, validation target,
flagship m_recoil postfit (high-MVA + low-MVA), BDT score postfit.

All plots: CMS style, figsize=(10,10), no titles, exp_label only on main
panel, ratio panels with hspace=0, save PDF + PNG with bbox_inches="tight"
dpi=200 transparent=True, plt.close() after.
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
    PHASE4A_FIG,
    PHASE4A_OUT,
    REGIONS,
    SAMPLES,
    log,
    setup_plot_style,
    cms_label,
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
    # Find nominal high-MVA total + up/down deviations for this NP.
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

    centres = _bin_centres()
    fig, (ax_main, ax_ratio) = plt.subplots(
        2, 1, figsize=(10, 10), gridspec_kw={"height_ratios": [3, 1]}, sharex=True
    )
    fig.subplots_adjust(hspace=0)
    mh.histplot(nom, BIN_EDGES, ax=ax_main, label="Nominal", histtype="step", color="black")
    mh.histplot(up, BIN_EDGES, ax=ax_main, label=f"{np_name} +1σ", histtype="step", color="C0", linestyle="--")
    mh.histplot(dn, BIN_EDGES, ax=ax_main, label=f"{np_name} −1σ", histtype="step", color="C3", linestyle="--")
    ax_main.set_ylabel("Events / GeV")
    ax_main.legend(fontsize="x-small", loc="upper right")
    cms_label(ax_main)

    ratio_up = np.divide(up, nom, out=np.ones_like(up), where=nom > 0)
    ratio_dn = np.divide(dn, nom, out=np.ones_like(dn), where=nom > 0)
    mh.histplot(ratio_up, BIN_EDGES, ax=ax_ratio, color="C0", linestyle="--", histtype="step")
    mh.histplot(ratio_dn, BIN_EDGES, ax=ax_ratio, color="C3", linestyle="--", histtype="step")
    ax_ratio.axhline(1.0, color="black", linewidth=0.5)
    ax_ratio.set_xlabel(r"$m_{\mathrm{recoil}}$ [GeV]")
    ax_ratio.set_ylabel("Var / Nom")
    span = max(abs(np.nanmin(ratio_dn) - 1), abs(np.nanmax(ratio_up) - 1))
    span = max(span, 1e-3)
    ax_ratio.set_ylim(1 - 2 * span, 1 + 2 * span)
    ax_main.set_xlim(M_RECOIL_LO, M_RECOIL_HI)
    _save(fig, f"impact_{np_name}")


def plot_np_ranking(np_table: list[dict], n: int = 10) -> None:
    rows = np_table[:n]
    names = [r["np"] for r in rows]
    ups = [r["delta_mu_up"] * 100 for r in rows]
    dns = [r["delta_mu_dn"] * 100 for r in rows]
    y = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.barh(y - 0.2, ups, height=0.4, color="C0", label=r"$+1\sigma$")
    ax.barh(y + 0.2, dns, height=0.4, color="C3", label=r"$-1\sigma$")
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
    rows = bias["rows"]
    modes = [r["mode"] for r in rows]
    li_b = [r["ref_bias_li2025_pct"] for r in rows]
    p4a = [r["anchored_bias_pct"] for r in rows]
    x = np.arange(len(modes))
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.scatter(x - 0.1, li_b, s=80, marker="o", color="C0", label="Li2025 Tbl 2 reference")
    ax.scatter(x + 0.1, p4a, s=80, marker="s", color="C3", label="This analysis (anchored proxy)")
    ax.axhline(0, color="black", linewidth=0.5)
    ax.axhline(0.68, color="grey", linestyle="--", linewidth=0.7, label="±0.68% pass band")
    ax.axhline(-0.68, color="grey", linestyle="--", linewidth=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels([fr"H→{m}" for m in modes], rotation=40, ha="right")
    ax.set_ylabel("Bias on σ(ZH)/ZH [%]")
    ax.legend(fontsize="x-small", loc="upper left")
    cms_label(ax)
    _save(fig, "bias_test_table")


def plot_per_mode_efficiency(per_mode: dict) -> None:
    rows = per_mode["rows"]
    modes = [r["mode"] for r in rows]
    bias = [r["bias_pct"] for r in rows]
    x = np.arange(len(modes))
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.bar(x, bias, color="C0")
    ax.axhline(0, color="black", linewidth=0.5)
    ax.axhline(0.68, color="grey", linestyle="--", linewidth=0.7, label="±0.68% pass band")
    ax.axhline(-0.68, color="grey", linestyle="--", linewidth=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels([fr"H→{m}" for m in modes], rotation=40, ha="right")
    ax.set_ylabel("Per-mode bias [%]")
    ax.legend(fontsize="x-small", loc="upper left")
    cms_label(ax)
    _save(fig, "per_mode_efficiency")


def plot_stability_2region(stab: dict) -> None:
    rs = stab["results"]
    bs = [r["boundary"] for r in rs]
    sigs = [r["sigma_pct"] for r in rs]
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.plot(bs, sigs, marker="o", color="C0", linewidth=2, label="2-region scan σ_μ")
    ax.axhline(0.68, color="grey", linestyle="--", linewidth=0.7, label="Li2025 0.68% target")
    ax.set_xlabel("BDT region boundary")
    ax.set_ylabel(r"$\sigma_\mu$ [%]")
    ax.legend(fontsize="x-small", loc="upper right")
    cms_label(ax)
    _save(fig, "stability_2region")


def plot_validation_target(fit: dict, gof: dict) -> None:
    sigma = fit["sigma_zh_pct"]
    target = gof["validation_target"]["li2025_target_sigma_zh_rel"] * 100
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.bar([0], [sigma], width=0.4, color="C0", label="This analysis")
    ax.bar([1], [target], width=0.4, color="C3", label="Li2025 Tbl 1 target")
    ax.axhline(target, color="grey", linestyle="--", linewidth=0.7)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["This analysis", "Li2025 reference"])
    ax.set_ylabel(r"$\sigma(ZH)/ZH$ [%]")
    ax.legend(fontsize="x-small", loc="upper right")
    cms_label(ax)
    _save(fig, "validation_target")


def plot_m_recoil_postfit(ws_dict: dict, region: str, name_suffix: str) -> None:
    ch = next(c for c in ws_dict["channels"] if c["name"] == region)
    nominal_per_sample = {s["name"]: np.asarray(s["data"], dtype=float) for s in ch["samples"]}
    centres = _bin_centres()
    fig, ax = plt.subplots(figsize=(10, 10))
    bottoms = np.zeros(50)
    colours = {"WW": "#1f77b4", "ZZ": "#9467bd", "Zmumu": "#17becf", "Rare": "#bcbd22", "ZH": "#d62728"}
    for sname in ["WW", "ZZ", "Zmumu", "Rare"]:
        data = nominal_per_sample[sname]
        ax.bar(centres, data, width=1.0, bottom=bottoms, color=colours[sname], label=sname, edgecolor="none")
        bottoms = bottoms + data
    # Overlay signal as a step.
    zh = nominal_per_sample["ZH"]
    mh.histplot(bottoms + zh, BIN_EDGES, ax=ax, color="red", histtype="step", label="ZH (signal)")
    ax.set_xlabel(r"$m_{\mathrm{recoil}}$ [GeV]")
    ax.set_ylabel("Events / GeV")
    ax.legend(fontsize="x-small", loc="upper right")
    ax.set_xlim(M_RECOIL_LO, M_RECOIL_HI)
    cms_label(ax)
    _save(fig, f"m_recoil_postfit_{name_suffix}")


# ---------------------------------------------------------------------------
def main() -> None:
    ws_dict = json.loads((PHASE4A_OUT / "model_workspace.json").read_text())

    # NP impact figures: every shape NP gets one.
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

    # NP impact ranking
    if (PHASE4A_OUT / "np_impact_table.json").exists():
        np_table = json.loads((PHASE4A_OUT / "np_impact_table.json").read_text())
        try:
            plot_np_ranking(np_table)
        except Exception as exc:
            log.warning("ranking plot failed: %s", exc)

    # GoF
    if (PHASE4A_OUT / "gof_results.json").exists():
        gof = json.loads((PHASE4A_OUT / "gof_results.json").read_text())
        try:
            plot_gof_toys(gof)
        except Exception as exc:
            log.warning("gof plot failed: %s", exc)
    else:
        gof = None

    # Bias test
    if (PHASE4A_OUT / "bias_tests.json").exists():
        bias = json.loads((PHASE4A_OUT / "bias_tests.json").read_text())
        try:
            plot_bias_test(bias)
        except Exception as exc:
            log.warning("bias plot failed: %s", exc)

    # Per-mode efficiency
    if (PHASE4A_OUT / "per_mode_efficiency.json").exists():
        per_mode = json.loads((PHASE4A_OUT / "per_mode_efficiency.json").read_text())
        try:
            plot_per_mode_efficiency(per_mode)
        except Exception as exc:
            log.warning("per_mode plot failed: %s", exc)

    # Stability scan
    if (PHASE4A_OUT / "stability_2region.json").exists():
        stab = json.loads((PHASE4A_OUT / "stability_2region.json").read_text())
        try:
            plot_stability_2region(stab)
        except Exception as exc:
            log.warning("stability plot failed: %s", exc)

    # Validation target
    if (PHASE4A_OUT / "asimov_fit_results.json").exists() and gof is not None:
        fit = json.loads((PHASE4A_OUT / "asimov_fit_results.json").read_text())
        try:
            plot_validation_target(fit, gof)
        except Exception as exc:
            log.warning("validation target plot failed: %s", exc)

    # Flagship m_recoil postfit (here = nominal Asimov)
    for region, suffix in [("high_mva", "high_mva"), ("low_mva", "low_mva")]:
        try:
            plot_m_recoil_postfit(ws_dict, region, suffix)
        except Exception as exc:
            log.warning("postfit plot %s failed: %s", region, exc)


if __name__ == "__main__":
    main()
