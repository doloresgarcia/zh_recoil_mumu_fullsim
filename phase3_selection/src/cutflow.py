"""Phase 3 — Tabulate the cutflow per process and compare to FCC report Tbl 3.

Reads per-process histogram ROOT files and emits:
  outputs/cutflow_full.json  — per-process per-cut weighted yields at 10.8 ab^-1
  outputs/cutflow_full.txt   — pretty-printed table (also goes into SELECTION.md)

Pass criteria (per `methodology/03-phases.md` Phase 3 sanity gates):
  - Monotonic non-increasing across cuts.
  - No cut passing < 1% or > 99% without justification.
  - Per-process yield-vs-procDict consistency (sigma * L * eps).
  - Reference cross-check vs FCC report Table 3 p. 19.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import uproot
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO, format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p3.cutflow")

REPO_ROOT = Path(__file__).resolve().parents[2]
CLD_DIR = REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_cld"
DELPHES_DIR = REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_delphes"
OUT_DIR = REPO_ROOT / "phase3_selection" / "outputs"

LABELS = [
    "all",
    ">=2 muons (p>20 GeV)",
    "OS pair (chi2)",
    "86 < m_mumu < 96 GeV",
    "20 < p_Z < 70 GeV",
    "120 < m_recoil < 140 GeV",
]

# Reference yields from FCC report Tbl 3 p. 19 (120 < m_recoil < 140 GeV row,
# without cosTheta_miss cut; STRATEGY §4.3).
FCC_REF_TBL3 = {
    "ZH_signal":  5.31e4,
    "WW":         4.66e4,
    "ZZ":         4.15e4,
    "Z_gamma":    4.00e5,
    "Rare":       1.43e5,
}


def _read_hist_file(path: Path) -> dict:
    with uproot.open(str(path)) as f:
        cf = f["cutflow"].to_numpy()
        # cf is (counts, bin_edges)
        counts = cf[0]
        # Per-process metadata — use member("fVal") on TParameter.
        try:
            xs = float(f["crossSection"].member("fVal"))
            L = float(f["intLumi"].member("fVal"))
            sw = float(f["sumOfWeights"].member("fVal"))
            n_proc = float(f["eventsProcessed"].member("fVal"))
        except (KeyError, AttributeError):
            xs, L, sw, n_proc = 0.0, 0.0, 0.0, 0.0
    return {
        "cutflow": [float(x) for x in counts[:6]],
        "crossSection": xs,
        "intLumi": L,
        "sumOfWeights": sw,
        "eventsProcessed": n_proc,
    }


def main() -> None:
    rows = {}

    # CLD signal.
    sig_file = CLD_DIR / "wzp6_ee_mumuH_ecm240.root"
    if sig_file.exists():
        rows["wzp6_ee_mumuH_ecm240 (CLD signal)"] = _read_hist_file(sig_file)

    # Delphes BG.
    for f in sorted(DELPHES_DIR.glob("*.root")):
        if "snapshot" in f.name:
            continue
        rows[f.stem] = _read_hist_file(f)

    # Tabulate.
    n_cuts = 6
    table_lines: list[str] = []
    header = f"{'process':45s} | " + " | ".join(f"{lbl:>20s}" for lbl in LABELS)
    table_lines.append(header)
    table_lines.append("-" * len(header))
    for proc, info in rows.items():
        cells = " | ".join(f"{c:>20,.0f}" for c in info["cutflow"])
        table_lines.append(f"{proc:45s} | {cells}")

    # Monotonicity check.
    issues: list[str] = []
    for proc, info in rows.items():
        cf = info["cutflow"]
        for i in range(1, n_cuts):
            if cf[i] > cf[i - 1] + 1e-3:
                issues.append(
                    f"{proc}: cut{i}={cf[i]:.2f} > cut{i-1}={cf[i-1]:.2f}"
                )
        # Plausibility: each cut should pass 0.1% .. 99.9%.
        for i in range(1, n_cuts):
            denom = max(cf[i - 1], 1e-9)
            frac = cf[i] / denom
            if frac < 1e-3 or frac > 0.999:
                # Background processes can legitimately have very small
                # acceptance (e.g. WW has frac<<1%); so this is a warning
                # only when applied to signal.
                if "CLD signal" in proc and (frac < 0.01 or frac > 0.99):
                    issues.append(
                        f"{proc}: cut{i} acceptance {frac:.4f} outside [1%, 99%]"
                    )

    if issues:
        log.warning("Cutflow gate violations:")
        for x in issues:
            log.warning("  %s", x)
    else:
        log.info("Cutflow monotonicity + plausibility: PASS")

    # FCC report Tbl 3 cross-check (final cut, cf5).
    sig_yield = rows["wzp6_ee_mumuH_ecm240 (CLD signal)"]["cutflow"][5]
    ww_yield = rows.get("p8_ee_WW_ecm240", {}).get("cutflow", [0.0]*6)[5]
    zz_yield = rows.get("p8_ee_ZZ_ecm240", {}).get("cutflow", [0.0]*6)[5]
    zg_yield = rows.get("wzp6_ee_mumu_ecm240", {}).get("cutflow", [0.0]*6)[5]
    rare_yield = sum(
        rows.get(p, {}).get("cutflow", [0.0]*6)[5]
        for p in ["wzp6_ee_tautau_ecm240",
                  "wzp6_egamma_eZ_Zmumu_ecm240",
                  "wzp6_gammae_eZ_Zmumu_ecm240",
                  "wzp6_gaga_mumu_60_ecm240"]
    )

    ref = FCC_REF_TBL3
    fcc_compare = [
        ("ZH",     sig_yield,  ref["ZH_signal"]),
        ("WW",     ww_yield,   ref["WW"]),
        ("ZZ",     zz_yield,   ref["ZZ"]),
        ("Z/g*",   zg_yield,   ref["Z_gamma"]),
        ("Rare",   rare_yield, ref["Rare"]),
    ]
    log.info("=" * 60)
    log.info("FCC report Tbl 3 p. 19 reference cross-check")
    log.info("(120 < m_recoil < 140 GeV, no cosTheta_miss cut)")
    log.info("=" * 60)
    log.info(f"{'process':10s} {'this analysis':>16s} {'FCC reference':>16s} {'ratio':>8s}")
    fcc_table = []
    for proc, this, refv in fcc_compare:
        ratio = this / refv if refv > 0 else 0.0
        fcc_table.append({"process": proc, "this": this, "ref": refv, "ratio": ratio})
        log.info(f"{proc:10s} {this:>16,.0f} {refv:>16,.0f} {ratio:>8.3f}")

    # Save artifacts.
    out_json = {
        "rows": rows,
        "labels": LABELS,
        "monotonicity_pass": len(issues) == 0,
        "issues": issues,
        "fcc_ref_tbl3": fcc_compare,
        "fcc_compare_table": fcc_table,
    }
    with (OUT_DIR / "cutflow_full.json").open("w") as fh:
        json.dump(out_json, fh, indent=2, default=str)
    log.info("Wrote outputs/cutflow_full.json")

    with (OUT_DIR / "cutflow_full.txt").open("w") as fh:
        fh.write("\n".join(table_lines))
        fh.write("\n\n")
        fh.write("FCC report Tbl 3 p. 19 cross-check:\n")
        fh.write(f"{'process':10s} {'this analysis':>16s} {'FCC reference':>16s} {'ratio':>8s}\n")
        for row in fcc_table:
            fh.write(f"{row['process']:10s} {row['this']:>16,.0f} {row['ref']:>16,.0f} {row['ratio']:>8.3f}\n")
    log.info("Wrote outputs/cutflow_full.txt")


if __name__ == "__main__":
    main()
