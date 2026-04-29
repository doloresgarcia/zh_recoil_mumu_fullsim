"""Phase 4b toy diagnostic plots: pull / coverage / mu-distribution.

Produces:
- toy_mu_distribution.pdf — distribution of fitted mu_hat on the toys.
- toy_pull_mu.pdf — pull = (mu_hat - 1) / mu_err, fitted with Gaussian.
- toy_pulls_nps.pdf — 4x4 grid of NP MAP-value distributions.
- toy_coverage.pdf — empirical coverage of the 1σ HESSE interval.
"""
from __future__ import annotations

from pathlib import Path

import json
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
import mplhep as mh

from _toys_common import PHASE4A_OUT, PHASE4B_OUT, PHASE4B_FIG, log, write_json

mh.style.use("CMS")


def _exp_label(ax) -> None:
    mh.label.exp_label(
        exp="FCC-ee", data=True, llabel="Delphes Simulation",
        rlabel=r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$",
        loc=0, ax=ax,
    )


def main() -> None:
    p = PHASE4B_OUT / "refit_results.json"
    if not p.exists():
        raise FileNotFoundError(p)
    r = json.loads(p.read_text())
    ok_results = [x for x in r["results"] if x["ok"]]
    n_ok = len(ok_results)
    log.info("Loaded %d toys (ok=%d)", r["n_toys"], n_ok)

    mu = np.array([x["mu_hat"] for x in ok_results])
    err = np.array([x.get("mu_err", float("nan")) for x in ok_results])

    # Filter outliers (parabola scan failures) — keep only finite mu_err.
    mask = np.isfinite(mu) & np.isfinite(err) & (err > 0) & (err < 0.2)
    log.info("After mu_err finite filter: %d / %d (%.1f%%)",
             mask.sum(), n_ok, 100 * mask.sum() / max(n_ok, 1))
    mu = mu[mask]
    err = err[mask]
    pull = (mu - 1.0) / err

    # 1. Mu distribution.
    fig, ax = plt.subplots(figsize=(10, 10))
    n, bins, _ = ax.hist(mu, bins=40, histtype="stepfilled", alpha=0.6,
                         color="C0", edgecolor="navy",
                         label=f"Toys (N={mask.sum()})")
    ax.axvline(1.0, color="red", ls="--", lw=2, label=r"truth $\mu = 1$")
    ax.axvline(mu.mean(), color="C0", ls="-", lw=2,
               label=fr"mean = {mu.mean():.5f}")
    ax.set_xlabel(r"Fitted $\hat{\mu}$")
    ax.set_ylabel("Toys / bin")
    ax.legend(loc="best", fontsize="x-small")
    _exp_label(ax)
    fig.tight_layout()
    out = PHASE4B_FIG / "toy_mu_distribution.pdf"
    fig.savefig(out, bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200,
                transparent=True)
    plt.close(fig)
    log.info("Wrote %s", out)

    # 2. Pull on mu.
    fig, ax = plt.subplots(figsize=(10, 10))
    n, bins, _ = ax.hist(pull, bins=40, range=(-5, 5), histtype="stepfilled",
                         alpha=0.6, color="C2", edgecolor="darkgreen",
                         label=f"Toys (N={mask.sum()})", density=True)
    # Overlay unit Gaussian.
    x = np.linspace(-5, 5, 200)
    ax.plot(x, norm.pdf(x, 0, 1), "k--", lw=2,
            label=r"Unit Gaussian $\mathcal{N}(0,1)$")
    # Fit Gaussian.
    mu_fit, sig_fit = norm.fit(pull)
    ax.plot(x, norm.pdf(x, mu_fit, sig_fit), "r-", lw=2,
            label=fr"Fit $\mathcal{{N}}({mu_fit:.3f}, {sig_fit:.3f})$")
    ax.set_xlabel(r"Pull on $\hat{\mu}$:  $(\hat{\mu} - 1)/\sigma_{\hat{\mu}}$")
    ax.set_ylabel("Toys / bin (norm.)")
    ax.legend(loc="best", fontsize="x-small")
    ax.set_xlim(-5, 5)
    _exp_label(ax)
    fig.tight_layout()
    out = PHASE4B_FIG / "toy_pull_mu.pdf"
    fig.savefig(out, bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200,
                transparent=True)
    plt.close(fig)
    log.info("Wrote %s", out)

    pull_summary = {
        "n_toys_total": int(r["n_toys"]),
        "n_ok_fit": int(n_ok),
        "n_ok_pull": int(mask.sum()),
        "mu_hat_mean": float(mu.mean()),
        "mu_hat_std": float(mu.std(ddof=1)),
        "median_mu_err": float(np.median(err)),
        "pull_mean": float(np.mean(pull)),
        "pull_std": float(np.std(pull, ddof=1)),
        "pull_gaussian_mu": float(mu_fit),
        "pull_gaussian_sigma": float(sig_fit),
        "coverage_1sigma": float(np.mean(np.abs(pull) < 1)),
        "coverage_2sigma": float(np.mean(np.abs(pull) < 2)),
        "coverage_3sigma": float(np.mean(np.abs(pull) < 3)),
    }

    # 3. Per-NP MAP-value distributions (16 panels max).
    np_keys = [k for k in ok_results[0].keys() if k.startswith("np_")]
    np_keys = sorted(np_keys)
    log.info("Tracked physics NPs: %d", len(np_keys))

    n_panels = min(len(np_keys), 16)
    nrows = 4
    ncols = 4
    fig, axs = plt.subplots(nrows, ncols, figsize=(20, 20))
    axs = axs.flatten()
    np_pulls = {}
    for i, key in enumerate(np_keys[:n_panels]):
        vals = np.array([x.get(key, float("nan")) for x in ok_results])[mask]
        ax = axs[i]
        ax.hist(vals, bins=30, range=(-3, 3), histtype="stepfilled",
                alpha=0.6, color="C1", edgecolor="darkorange", density=True)
        x = np.linspace(-3, 3, 100)
        ax.plot(x, norm.pdf(x, 0, 1), "k--", lw=1.5)
        np_name = key.replace("np_", "")
        m = float(np.mean(vals))
        s = float(np.std(vals, ddof=1))
        ax.set_title(f"{np_name}\n$\\langle\\theta\\rangle$={m:+.3f}, "
                     f"$\\sigma$={s:.3f}",
                     fontsize="x-small")
        ax.set_xlim(-3, 3)
        ax.set_xlabel(r"$\theta$ MAP", fontsize="x-small")
        np_pulls[np_name] = {
            "mean": m,
            "std": s,
            "n": int(mask.sum()),
        }
    # Blank any unused panels.
    for i in range(n_panels, len(axs)):
        axs[i].axis("off")
    fig.suptitle(f"Per-NP MAP-value distributions across {mask.sum()} toys",
                 fontsize="medium")
    fig.tight_layout()
    out = PHASE4B_FIG / "toy_pulls_nps.pdf"
    fig.savefig(out, bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200,
                transparent=True)
    plt.close(fig)
    log.info("Wrote %s", out)

    # 4. Coverage figure: empirical CDF of |pull|.
    fig, ax = plt.subplots(figsize=(10, 10))
    sorted_abs = np.sort(np.abs(pull))
    cdf = np.arange(1, len(sorted_abs) + 1) / len(sorted_abs)
    ax.plot(sorted_abs, cdf, "C0-", lw=2,
            label=f"Empirical |pull| CDF (N={len(sorted_abs)})")
    # Theoretical: chi distribution with 1 dof = |N(0,1)|.
    x = np.linspace(0, 5, 200)
    cdf_theory = 2 * norm.cdf(x) - 1
    ax.plot(x, cdf_theory, "k--", lw=2,
            label=r"Unit Gaussian $|\mathcal{N}(0,1)|$ CDF")
    for q in [0.68, 0.95]:
        ax.axhline(q, color="red", ls=":", lw=1)
        # Empirical quantile.
        emp_q = np.percentile(np.abs(pull), 100 * q)
        ax.text(0.05, q + 0.01, f"emp. {q:.0%} quantile = {emp_q:.3f}",
                fontsize="x-small", color="red")
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel(r"$|$pull$|$  =  $|(\hat{\mu} - 1)/\sigma_{\hat{\mu}}|$")
    ax.set_ylabel("Cumulative fraction")
    ax.legend(loc="lower right", fontsize="x-small")
    _exp_label(ax)
    fig.tight_layout()
    out = PHASE4B_FIG / "toy_coverage.pdf"
    fig.savefig(out, bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200,
                transparent=True)
    plt.close(fig)
    log.info("Wrote %s", out)

    # Aggregate summary JSON.
    write_json(PHASE4B_OUT / "toys_summary.json", {
        "pull_summary": pull_summary,
        "np_pulls": np_pulls,
    })


if __name__ == "__main__":
    main()
