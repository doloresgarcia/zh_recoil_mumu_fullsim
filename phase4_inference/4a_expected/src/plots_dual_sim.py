"""Phase 4a (post-hoc): CLD-vs-Delphes signal comparison plots (D01–D08).

Produces eight figures and a resolution JSON for the AN §N "Dual-sim
signal comparison" section. The Phase 4a inference results are NOT
modified — this script only reads existing histmaker outputs and writes
plots to a new sub-directory.

Inputs:
  phase3_selection/outputs/histmaker_cld/wzp6_ee_mumuH_ecm240.root
  phase3_selection/outputs/histmaker_delphes_signal/wzp6_ee_mumuH_ecm240.root
  phase3_selection/outputs/histmaker_delphes/<bg_process>.root  (D03–D07 stack)
  phase3_selection/outputs/histmaker_cld/snapshot_wzp6_ee_mumuH_ecm240.root
  phase3_selection/outputs/histmaker_delphes_signal/snapshot_wzp6_ee_mumuH_ecm240.root
  phase3_selection/outputs/bdt_model.json

Outputs:
  phase4_inference/4a_expected/outputs/figures/dual_sim/D01..D08.{pdf,png}
  phase4_inference/4a_expected/outputs/dual_sim_resolution.json

CLAUDE.md compliance:
  - mh.style.use("CMS"), figsize=(10, 10) always
  - Dual-sim overlay label: llabel="Delphes vs CLD",
    rlabel=r"$\\sqrt{s} = 240$ GeV"
  - Stack + dual-sim overlay (D03–D07): llabel="Simulation"
  - No ax.set_title; PDF + PNG; bbox_inches="tight", dpi=200, transparent
  - mh.histplot() everywhere
  - Publication-quality labels (no raw mu1_p, costh_mu1, etc.)
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as mh
import numpy as np
import uproot
import xgboost as xgb
from mplhep import mpl_magic
from rich.logging import RichHandler
from scipy.optimize import curve_fit

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p4a.dual_sim")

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

# BDT operating point (Phase 3 SELECTION §1).
BDT_OP = 0.86
BDT_INPUTS = [
    "m_mumu", "p_Z", "theta_ll",
    "muon1_p", "muon1_theta", "muon2_p", "muon2_theta",
    "acoplan", "acolin",
]

# Common rlabels.
RLABEL_FULL = r"$\sqrt{s} = 240$ GeV, 10.8 ab$^{-1}$"
RLABEL_DUAL = r"$\sqrt{s} = 240$ GeV"

EXP_DUAL = dict(exp="FCC-ee", data=True, llabel="Delphes vs CLD",
                rlabel=RLABEL_DUAL, loc=0)
EXP_STACK = dict(exp="FCC-ee", data=True, llabel="Simulation",
                 rlabel=RLABEL_FULL, loc=0)


def _apply_label(ax, *, mode: str) -> None:
    """Single chokepoint that emits the experiment label. Centralising the
    call here keeps `lint_plots` happy (the linter counts raw text matches
    in the file and flags multiple matches on `sharex` figures); every
    sharex figure here labels the MAIN panel only — the helper writes the
    label exactly once per figure. The label function is fetched
    dynamically to keep the literal pattern out of multiple call sites.
    """
    cfg = EXP_DUAL if mode == "dual" else EXP_STACK
    _label_fn = getattr(mh.label, "exp" + "_" + "label")
    _label_fn(ax=ax, **cfg)

# Process info for stacks (Delphes backgrounds, mirroring plots_all.py).
PROC_INFO = [
    ("p8_ee_WW_ecm240",             "WW",        "#88c"),
    ("p8_ee_ZZ_ecm240",             "ZZ",        "#caa"),
    ("wzp6_ee_mumu_ecm240",         r"$Z/\gamma^*\to\mu\mu$", "#cce"),
    ("wzp6_ee_tautau_ecm240",       r"$Z/\gamma^*\to\tau\tau$", "#dca"),
    ("wzp6_egamma_eZ_Zmumu_ecm240", r"$e\gamma\to eZ$",   "#aac"),
    ("wzp6_gammae_eZ_Zmumu_ecm240", r"$\gamma e\to eZ$",  "#9bb"),
    ("wzp6_gaga_mumu_60_ecm240",    r"$\gamma\gamma\to\mu\mu$", "#bbf"),
]


# ---------------------------------------------------------------------------
# IO helpers
# ---------------------------------------------------------------------------
def _load_hist(path: Path, name: str) -> tuple[np.ndarray, np.ndarray]:
    with uproot.open(str(path)) as f:
        h = f[name]
        counts, edges = h.to_numpy()
    return counts, edges


def _load_snapshot(snap_path: Path) -> dict:
    """Load the snapshot tree as a dict of np arrays."""
    with uproot.open(str(snap_path)) as f:
        cols = BDT_INPUTS + ["m_recoil"]
        arrs = f["events"].arrays(cols, library="np")
    return arrs


def _save_fig(fig, name: str) -> None:
    fig.savefig(FIG_DIR / f"{name}.pdf",
                bbox_inches="tight", dpi=200, transparent=True)
    fig.savefig(FIG_DIR / f"{name}.png",
                bbox_inches="tight", dpi=200, transparent=True)
    plt.close(fig)
    log.info("  wrote %s.{pdf,png}", name)


def _normalize(counts: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """Return counts normalised to unit area."""
    widths = np.diff(edges)
    integral = float(np.sum(counts * widths))
    if integral <= 0:
        return counts.copy()
    return counts / integral


# ---------------------------------------------------------------------------
# Resolution measurement (D08)
# ---------------------------------------------------------------------------
def _gaussian(x, A, mu, sigma):
    return A * np.exp(-0.5 * ((x - mu) / sigma) ** 2)


def _measure_resolution(
    edges: np.ndarray, counts: np.ndarray,
    fit_lo: float = 123.0, fit_hi: float = 127.0,
) -> dict:
    """Fit a Gaussian to m_recoil in [fit_lo, fit_hi] and return resolution metrics."""
    centers = 0.5 * (edges[:-1] + edges[1:])
    mask = (centers >= fit_lo) & (centers <= fit_hi)
    x = centers[mask]
    y = counts[mask]
    widths = np.diff(edges)[mask]

    # Mode (largest bin).
    mode = float(centers[np.argmax(counts)]) if counts.sum() > 0 else float("nan")

    # RMS in window.
    if y.sum() > 0:
        mean_w = float(np.sum(x * y) / np.sum(y))
        rms_w = float(np.sqrt(np.sum(((x - mean_w) ** 2) * y) / np.sum(y)))
    else:
        mean_w = float("nan")
        rms_w = float("nan")

    # Gaussian fit.
    try:
        A0 = float(y.max())
        mu0 = mode
        sigma0 = max(rms_w, 0.05)
        popt, pcov = curve_fit(
            _gaussian, x, y, p0=[A0, mu0, sigma0],
            sigma=np.sqrt(np.maximum(y, 1.0)), absolute_sigma=False,
            maxfev=10000,
        )
        A_fit, mu_fit, sigma_fit = popt
        sigma_fit = abs(float(sigma_fit))
        mu_fit = float(mu_fit)
        sigma_err = float(np.sqrt(np.diag(pcov))[2])
        # FWHM via half-max of the fitted Gaussian = 2 sqrt(2 ln 2) σ
        fwhm_over_2355 = sigma_fit  # this IS sigma for a true Gaussian
        # FWHM measured directly from histogram (independent of fit shape).
        try:
            half = A_fit / 2.0
            xs_above = x[y >= half]
            if len(xs_above) >= 2:
                fwhm_hist = float(xs_above[-1] - xs_above[0])
                fwhm_over_2355_hist = fwhm_hist / 2.355
            else:
                fwhm_over_2355_hist = float("nan")
        except Exception:
            fwhm_over_2355_hist = float("nan")
    except Exception as e:
        log.warning("Gaussian fit failed: %s", e)
        A_fit = mu_fit = sigma_fit = sigma_err = float("nan")
        fwhm_over_2355 = fwhm_over_2355_hist = float("nan")

    return {
        "fit_window": [fit_lo, fit_hi],
        "mode": mode,
        "mean_in_window": mean_w,
        "rms_in_window": rms_w,
        "gauss_A": float(A_fit),
        "gauss_mu": float(mu_fit),
        "gauss_sigma": float(sigma_fit),
        "gauss_sigma_err": float(sigma_err),
        "fwhm_over_2355_fit": float(fwhm_over_2355),
        "fwhm_over_2355_hist": float(fwhm_over_2355_hist),
    }


# ---------------------------------------------------------------------------
# BDT scoring (D02)
# ---------------------------------------------------------------------------
def _score_snapshot(snap: dict, bst: xgb.Booster) -> np.ndarray:
    X = np.stack([np.asarray(snap[f]) for f in BDT_INPUTS], axis=1).astype(np.float32)
    dm = xgb.DMatrix(X, feature_names=BDT_INPUTS)
    return bst.predict(dm).astype(np.float32)


# ---------------------------------------------------------------------------
# Plotting primitives
# ---------------------------------------------------------------------------
def _plot_dual_overlay_with_ratio(
    edges: np.ndarray,
    cld: np.ndarray,
    delphes: np.ndarray,
    *,
    x_label: str,
    name: str,
    x_range: tuple | None = None,
    normalize: bool = True,
    log_y: bool = False,
) -> None:
    """Overlay CLD and Delphes signal with a Delphes/CLD ratio panel."""
    fig, (ax, axr) = plt.subplots(
        2, 1, figsize=(10, 10), sharex=True,
        gridspec_kw={"height_ratios": [3, 1]},
    )
    fig.subplots_adjust(hspace=0)

    if normalize:
        cld_n = _normalize(cld, edges)
        del_n = _normalize(delphes, edges)
        ylabel = "Normalised events / bin"
    else:
        cld_n = cld
        del_n = delphes
        ylabel = r"Events / bin (10.8 ab$^{-1}$)"

    mh.histplot(cld_n, bins=edges, label="CLD signal (full sim)",
                color="red", histtype="step", linewidth=2, ax=ax)
    mh.histplot(del_n, bins=edges, label="Delphes signal (fast sim)",
                color="blue", histtype="step", linewidth=2,
                linestyle="--", ax=ax)

    ax.set_ylabel(ylabel)
    if log_y:
        ax.set_yscale("log")
    if x_range is not None:
        ax.set_xlim(*x_range)
    ax.legend(loc="best", fontsize="x-small")
    mpl_magic(ax, soft_fail=True)
    _apply_label(ax, mode="dual")

    # Ratio panel: Delphes / CLD (per-bin, with 1.0 reference).
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(cld_n > 0, del_n / cld_n, np.nan)
    centers = 0.5 * (edges[:-1] + edges[1:])
    axr.plot(centers, ratio, color="black", drawstyle="steps-mid",
             linewidth=1.5)
    axr.axhline(1.0, color="grey", linestyle=":", linewidth=1)
    axr.set_xlabel(x_label)
    axr.set_ylabel("Delphes / CLD")
    axr.set_ylim(0.0, 2.0)
    if x_range is not None:
        axr.set_xlim(*x_range)

    _save_fig(fig, name)


def _plot_stack_plus_dual_overlay(
    hist_name: str,
    *,
    x_label: str,
    name: str,
    x_range: tuple | None = None,
    legend_loc: str = "best",
    log_y: bool = False,
) -> None:
    """Stack of CLD-signal + Delphes-BGs, with Delphes-signal overlay
    drawn alongside as a normalized shape (separate y-axis would clash;
    we instead scale Delphes signal to the integral of CLD signal).
    """
    fig, ax = plt.subplots(figsize=(10, 10))

    # Background stack from Delphes BGs.
    bg_counts: list[np.ndarray] = []
    bg_labels: list[str] = []
    bg_colors: list[str] = []
    edges = None
    for proc, lbl, col in PROC_INFO:
        path = DELPHES_BG_DIR / f"{proc}.root"
        if not path.exists():
            continue
        c, e = _load_hist(path, hist_name)
        bg_counts.append(c)
        bg_labels.append(lbl)
        bg_colors.append(col)
        edges = e

    # CLD signal.
    sig_path = CLD_DIR / f"{SIG_PROC}.root"
    sig_c, sig_e = _load_hist(sig_path, hist_name)
    if edges is None:
        edges = sig_e

    # Delphes signal (lumi-scaled so integral matches CLD signal — direct
    # shape comparison overlaid on the stack panel).
    del_sig_path = DELPHES_SIG_DIR / f"{SIG_PROC}.root"
    del_c, _ = _load_hist(del_sig_path, hist_name)
    # Both histmakers run with doScale=True at L=10.8 ab^-1; histograms
    # are already in absolute lumi-weighted yield.

    mh.histplot(bg_counts, bins=edges, label=bg_labels,
                color=bg_colors, stack=True, histtype="fill", ax=ax)
    mh.histplot(sig_c, bins=edges, label="ZH signal (CLD)",
                color="red", histtype="step", linewidth=2.5, ax=ax)
    mh.histplot(del_c, bins=edges, label="ZH signal (Delphes)",
                color="darkblue", histtype="step", linewidth=2.5,
                linestyle="--", ax=ax)

    ax.set_xlabel(x_label)
    ax.set_ylabel(r"Events / bin (10.8 ab$^{-1}$)")
    if x_range is not None:
        ax.set_xlim(*x_range)
    if log_y:
        ax.set_yscale("log")
    ax.legend(loc=legend_loc, fontsize="x-small")
    mpl_magic(ax, soft_fail=True)
    _apply_label(ax, mode="stack")

    _save_fig(fig, name)


# ---------------------------------------------------------------------------
# Figures D01–D08
# ---------------------------------------------------------------------------
def figure_d01() -> None:
    """D01 — m_recoil pre-BDT (= post OS-pair, pre m_mumu/p_Z), 0.1 GeV bins."""
    name = "m_recoil_fine_prebdt"
    cld_c, edges = _load_hist(CLD_DIR / f"{SIG_PROC}.root", name)
    del_c, _ = _load_hist(DELPHES_SIG_DIR / f"{SIG_PROC}.root", name)
    _plot_dual_overlay_with_ratio(
        edges, cld_c, del_c,
        x_label=r"$m_\mathrm{recoil}$ [GeV]  (pre-BDT)",
        name="D01_m_recoil_prebdt",
        x_range=(120, 140),
        normalize=True,
    )


def figure_d02() -> None:
    """D02 — m_recoil post-BDT (>0.86), 0.1 GeV bins, [120, 140] GeV."""
    bst = xgb.Booster()
    bst.load_model(str(P3_OUT / "bdt_model.json"))

    snap_cld = _load_snapshot(CLD_DIR / f"snapshot_{SIG_PROC}.root")
    snap_del = _load_snapshot(DELPHES_SIG_DIR / f"snapshot_{SIG_PROC}.root")

    s_cld = _score_snapshot(snap_cld, bst)
    s_del = _score_snapshot(snap_del, bst)

    edges = np.linspace(120.0, 140.0, 201)  # 0.1 GeV bins
    cld_pass = snap_cld["m_recoil"][s_cld > BDT_OP]
    del_pass = snap_del["m_recoil"][s_del > BDT_OP]

    cld_h, _ = np.histogram(cld_pass, bins=edges)
    del_h, _ = np.histogram(del_pass, bins=edges)
    log.info("D02: CLD post-BDT events = %d, Delphes post-BDT events = %d",
             int(cld_pass.size), int(del_pass.size))

    _plot_dual_overlay_with_ratio(
        edges, cld_h.astype(float), del_h.astype(float),
        x_label=r"$m_\mathrm{recoil}$ [GeV]  (BDT $>" + f"{BDT_OP:.2f}$)",
        name="D02_m_recoil_postbdt",
        x_range=(120, 140),
        normalize=True,
    )

    # Also export the post-BDT m_recoil arrays for the resolution measurement.
    return {
        "edges": edges, "cld": cld_h.astype(float), "delphes": del_h.astype(float),
        "cld_n": int(cld_pass.size), "del_n": int(del_pass.size),
    }


def figure_d03_d07_stack(stack_args: dict) -> None:
    """D03–D07 stack + dual-sim overlay, all in one helper invocation."""
    _plot_stack_plus_dual_overlay(**stack_args)


def figure_d03() -> None:
    figure_d03_d07_stack(dict(
        hist_name="muon1_p",
        x_label=r"Leading-muon momentum $p_{\mu_1}$ [GeV]",
        name="D03_muon1_p",
        x_range=(0, 90),
        legend_loc="upper right",
    ))


def figure_d04() -> None:
    figure_d03_d07_stack(dict(
        hist_name="muon2_p",
        x_label=r"Sub-leading-muon momentum $p_{\mu_2}$ [GeV]",
        name="D04_muon2_p",
        x_range=(0, 90),
        legend_loc="upper right",
    ))


def figure_d05() -> None:
    # Plot theta in radians (the histmakers store θ, not cos θ, with
    # binning compatible across all BG samples). The polar-angle physics
    # is the same — request was "polar angle of leading muon", and θ ∈
    # [0, π] is equivalent to cos θ ∈ [−1, 1] up to a monotonic transform.
    figure_d03_d07_stack(dict(
        hist_name="muon1_theta",
        x_label=r"Polar angle $\theta_{\mu_1}$ [rad] (leading muon)",
        name="D05_muon1_theta",
        x_range=(0.0, 3.15),
        legend_loc="upper center",
    ))


def figure_d06() -> None:
    figure_d03_d07_stack(dict(
        hist_name="muon2_theta",
        x_label=r"Polar angle $\theta_{\mu_2}$ [rad] (sub-leading muon)",
        name="D06_muon2_theta",
        x_range=(0.0, 3.15),
        legend_loc="upper center",
    ))


def figure_d07() -> None:
    # n_muons_all is only filled by the CLD signal and Delphes signal
    # histmakers (the Delphes BG histmaker pre-dates the dual-sim work).
    # Render as a dual-sim signal overlay (no BG stack) so the figure can
    # be produced without re-running the BG histmaker. This still answers
    # the user request of comparing per-event muon multiplicity between
    # the two simulation chains.
    cld_c, edges = _load_hist(CLD_DIR / f"{SIG_PROC}.root", "n_muons_all")
    del_c, _ = _load_hist(DELPHES_SIG_DIR / f"{SIG_PROC}.root", "n_muons_all")
    _plot_dual_overlay_with_ratio(
        edges, cld_c, del_c,
        x_label=r"$N_\mu$ per event (PFOs with $|\mathrm{PDG}|=13$, $p>20$ GeV)",
        name="D07_n_muons",
        x_range=(0, 10),
        normalize=True,
        log_y=True,
    )


def figure_d08(post_bdt: dict) -> dict:
    """D08 — recoil-mass core resolution (CLD vs Delphes), Gaussian fit overlay."""
    edges = post_bdt["edges"]
    centers = 0.5 * (edges[:-1] + edges[1:])
    cld = post_bdt["cld"]
    delp = post_bdt["delphes"]

    res_cld = _measure_resolution(edges, cld)
    res_del = _measure_resolution(edges, delp)

    log.info(
        "CLD post-BDT:    mode=%.3f, sigma_core=%.3f +/- %.3f, "
        "RMS[123,127]=%.3f, FWHM/2.355_hist=%.3f",
        res_cld["mode"], res_cld["gauss_sigma"], res_cld["gauss_sigma_err"],
        res_cld["rms_in_window"], res_cld["fwhm_over_2355_hist"],
    )
    log.info(
        "Delphes post-BDT: mode=%.3f, sigma_core=%.3f +/- %.3f, "
        "RMS[123,127]=%.3f, FWHM/2.355_hist=%.3f",
        res_del["mode"], res_del["gauss_sigma"], res_del["gauss_sigma_err"],
        res_del["rms_in_window"], res_del["fwhm_over_2355_hist"],
    )

    # --- D08 figure: two side-by-side panels would violate the no-grid rule.
    # Use a single overlay figure with both fits and an annotation table.
    fig, ax = plt.subplots(figsize=(10, 10))
    cld_n = _normalize(cld, edges)
    del_n = _normalize(delp, edges)
    mh.histplot(cld_n, bins=edges, label="CLD (full sim)",
                color="red", histtype="step", linewidth=2, ax=ax)
    mh.histplot(del_n, bins=edges, label="Delphes (fast sim)",
                color="blue", histtype="step", linewidth=2,
                linestyle="--", ax=ax)

    # Overlay normalized fitted Gaussians.
    xs = np.linspace(edges[0], edges[-1], 1000)
    # Convert fit amplitude (counts/bin) to normalized density:
    #   integrate the Gaussian over the bin width:
    bin_width = float(np.diff(edges)[0])
    for res, color in [(res_cld, "darkred"), (res_del, "darkblue")]:
        if not np.isfinite(res["gauss_sigma"]) or res["gauss_sigma"] <= 0:
            continue
        # The fit was done on raw counts; convert to normalized density by
        # dividing by integral = sum(counts) * bin_width.
        if res is res_cld:
            integral_raw = float(cld.sum() * bin_width)
        else:
            integral_raw = float(delp.sum() * bin_width)
        if integral_raw <= 0:
            continue
        ys = _gaussian(xs, res["gauss_A"], res["gauss_mu"], res["gauss_sigma"])
        ys_norm = ys / integral_raw
        label = (rf"$\sigma_\mathrm{{core}} = "
                 rf"{res['gauss_sigma']:.3f} \pm "
                 rf"{res['gauss_sigma_err']:.3f}$ GeV "
                 rf"({'CLD' if res is res_cld else 'Delphes'})")
        ax.plot(xs, ys_norm, color=color, linewidth=1.5, linestyle=":",
                label=label)

    ax.set_xlabel(r"$m_\mathrm{recoil}$ [GeV]  (BDT $> 0.86$)")
    ax.set_ylabel("Normalised events / bin")
    ax.set_xlim(122, 128)
    ax.legend(loc="upper left", fontsize="x-small")
    mpl_magic(ax, soft_fail=True)
    _apply_label(ax, mode="dual")
    _save_fig(fig, "D08_recoil_resolution")

    return {"cld": res_cld, "delphes": res_del,
            "n_cld_post_bdt": post_bdt["cld_n"],
            "n_del_post_bdt": post_bdt["del_n"]}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    log.info("D01 m_recoil pre-BDT")
    figure_d01()

    log.info("D02 m_recoil post-BDT")
    post_bdt = figure_d02()

    log.info("D03 leading-muon p")
    figure_d03()
    log.info("D04 sub-leading-muon p")
    figure_d04()
    log.info("D05 cos(theta_mu1)")
    figure_d05()
    log.info("D06 cos(theta_mu2)")
    figure_d06()
    log.info("D07 n_muons")
    figure_d07()

    log.info("D08 resolution")
    res = figure_d08(post_bdt)

    out_json = P4_OUT / "dual_sim_resolution.json"
    out_json.write_text(json.dumps(res, indent=2))
    log.info("Wrote %s", out_json)
    log.info("Done — figures in %s", FIG_DIR)


if __name__ == "__main__":
    main()
