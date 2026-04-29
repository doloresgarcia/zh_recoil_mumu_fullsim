"""Phase 4c plots: comparison of σ_total breakdown across scenarios."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import mplhep as mh

from _4c_common import PHASE4C_OUT, PHASE4C_FIG, PHASE4A_OUT, log

mh.style.use("CMS")


def _exp_label(ax) -> None:
    mh.label.exp_label(
        exp="FCC-ee", data=True, llabel="Delphes Simulation",
        rlabel=r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$",
        loc=0, ax=ax,
    )


def main() -> None:
    res = json.loads((PHASE4C_OUT / "fullstats_results.json").read_text())
    p4a = res["phase4a_baseline"]
    sc5 = res["scenarios"]["scenario_5pct"]
    sc2 = res["scenarios"]["scenario_2pct"]

    # 1. Stacked bar: sigma decomposition for the 3 scenarios.
    labels = ["Phase 4a\n(0.5/2% Delphes BG)",
              "Phase 4c scen-2%\n(2% all Delphes BG)",
              "Phase 4c scen-5%\n(5% all Delphes BG)",
              r"[Li2025] target"]
    sigma_stat_data = [p4a["sigma_stat_data_only_pct"],
                       sc2["sigma_stat_data_only_pct"],
                       sc5["sigma_stat_data_only_pct"],
                       0.68]
    sigma_mcstat = [p4a["sigma_mcstat_pct"],
                    sc2["sigma_mcstat_pct"],
                    sc5["sigma_mcstat_pct"],
                    0.0]
    sigma_syst = [p4a["sigma_syst_pct"],
                  sc2["sigma_syst_pct"],
                  sc5["sigma_syst_pct"],
                  0.0]

    sigma_total = [p4a["sigma_total_pct"], sc2["sigma_total_pct"],
                   sc5["sigma_total_pct"], 0.68]

    # Components stacked in QUADRATURE (visualised as squared contribution).
    # We plot the linear sigma but stack as quadrature: σ_total = sqrt(stat^2 + mc^2 + syst^2)
    # Visualise by stacking sigma^2 on y-axis (variance).
    fig, ax = plt.subplots(figsize=(10, 10))
    x = np.arange(len(labels))
    width = 0.6
    s_stat = np.array(sigma_stat_data) ** 2
    s_mc = np.array(sigma_mcstat) ** 2
    s_syst = np.array(sigma_syst) ** 2

    p1 = ax.bar(x, s_stat, width, label="σ_stat,data only²",
                color="C0", alpha=0.85)
    p2 = ax.bar(x, s_mc, width, bottom=s_stat,
                label="σ_mcstat²", color="C1", alpha=0.85)
    p3 = ax.bar(x, s_syst, width, bottom=s_stat + s_mc,
                label="σ_syst²", color="C2", alpha=0.85)
    # Annotate sigma_total above each bar.
    for i, st in enumerate(sigma_total):
        if st > 0:
            ax.text(x[i], (s_stat[i] + s_mc[i] + s_syst[i]) * 1.05,
                    f"σ_total = {st:.2f}%", ha="center",
                    fontsize="x-small", fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize="x-small")
    ax.set_ylabel(r"Variance contribution to $\sigma^2(\mu)$ [%²]")
    ax.legend(loc="upper right", fontsize="x-small")
    _exp_label(ax)
    fig.tight_layout()
    out = PHASE4C_FIG / "fullstats_comparison.pdf"
    fig.savefig(out, bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200,
                transparent=True)
    plt.close(fig)
    log.info("Wrote %s", out)

    # 2. Linear-σ comparison plot (alternative view).
    fig, ax = plt.subplots(figsize=(10, 10))
    sigma_total_plot = np.array([p4a["sigma_total_pct"],
                                 sc2["sigma_total_pct"],
                                 sc5["sigma_total_pct"]])
    sigma_stat_plot = np.array([p4a["sigma_stat_data_only_pct"],
                                sc2["sigma_stat_data_only_pct"],
                                sc5["sigma_stat_data_only_pct"]])
    short_labels = ["Phase 4a", "Phase 4c\n2% scen.", "Phase 4c\n5% scen."]
    x2 = np.arange(len(short_labels))
    w = 0.35
    ax.bar(x2 - w/2, sigma_total_plot, w, label=r"$\sigma_\mathrm{total}$",
           color="C3", alpha=0.85, edgecolor="darkred")
    ax.bar(x2 + w/2, sigma_stat_plot, w,
           label=r"$\sigma_\mathrm{stat,data\,only}$",
           color="C0", alpha=0.85, edgecolor="navy")
    ax.axhline(0.68, color="black", ls="--", lw=2,
               label=r"[Li2025] target $\sigma_\mathrm{stat} = 0.68\%$")
    for i, (v1, v2) in enumerate(zip(sigma_total_plot, sigma_stat_plot)):
        ax.text(x2[i] - w/2, v1 + 0.05, f"{v1:.2f}%", ha="center",
                fontsize="x-small")
        ax.text(x2[i] + w/2, v2 + 0.05, f"{v2:.2f}%", ha="center",
                fontsize="x-small")
    ax.set_xticks(x2)
    ax.set_xticklabels(short_labels, fontsize="small")
    ax.set_ylabel(r"$\sigma(\hat{\mu}) / \mu$  [%]")
    ax.set_ylim(0, max(sigma_total_plot) * 1.2)
    ax.legend(loc="upper right", fontsize="x-small")
    _exp_label(ax)
    fig.tight_layout()
    out = PHASE4C_FIG / "fullstats_sigma_breakdown.pdf"
    fig.savefig(out, bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200,
                transparent=True)
    plt.close(fig)
    log.info("Wrote %s", out)


if __name__ == "__main__":
    main()
