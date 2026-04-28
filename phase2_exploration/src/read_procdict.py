"""Phase 2: read winter2023 IDEA procDict and compute expected MC counts.

Writes outputs/procdict_summary.json with per-process metadata for each
process listed in STRATEGY §4.1, plus expected counts at L = 10.8 ab^-1.

Cross-references:
- STRATEGY.md §4.1 (process inventory)
- COMMITMENTS.md [D5] (LUMI = 1.08e7 pb^-1)
- conventions/fcc_ee.md "Sample discovery and procDict"
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.read_procdict")

# --- Paths -----------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase2_exploration" / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PROCDICT = Path("/cvmfs/fcc.cern.ch/FCCDicts/FCCee_procDict_winter2023_IDEA.json")

# COMMITMENTS [D5]: 10.8 ab^-1 = 1.08e7 pb^-1
LUMI_PB_INV = 1.08e7

# Strategy §4.1 process list (signal first, then backgrounds, then rare)
PROCESSES = [
    ("wzp6_ee_mumuH_ecm240", "signal", "e+e- -> ZH, Z->mumu (CLD full-sim primary)"),
    ("p8_ee_WW_ecm240", "background", "WW inclusive (PYTHIA8)"),
    ("p8_ee_ZZ_ecm240", "background", "ZZ inclusive (PYTHIA8)"),
    ("wzp6_ee_mumu_ecm240", "background", "Z/gamma* -> mumu (WHIZARD3)"),
    ("wzp6_ee_tautau_ecm240", "rare", "Z/gamma* -> tautau"),
    ("wzp6_egamma_eZ_Zmumu_ecm240", "rare", "e gamma -> e Z(mumu)"),
    ("wzp6_gammae_eZ_Zmumu_ecm240", "rare", "e+ gamma -> e+ Z(mumu)"),
    ("wzp6_gaga_mumu_60_ecm240", "rare", "gamma gamma -> mumu (mll>60 GeV)"),
]


def main() -> None:
    if not PROCDICT.exists():
        msg = f"procDict not found at {PROCDICT}"
        raise FileNotFoundError(msg)

    log.info("Reading procDict: %s", PROCDICT)
    with PROCDICT.open() as fh:
        full_dict = json.load(fh)

    log.info("procDict has %d total entries", len(full_dict))

    summary: dict[str, dict[str, object]] = {
        "_meta": {
            "procDict_path": str(PROCDICT),
            "lumi_pb_inv": LUMI_PB_INV,
            "lumi_human": "10.8 ab^-1 = 1.08e7 pb^-1 (COMMITMENTS [D5])",
            "n_total_entries": len(full_dict),
        },
    }

    log.info("Processing %d Phase-1-listed processes:", len(PROCESSES))
    for name, role, descr in PROCESSES:
        entry = full_dict.get(name)
        if entry is None:
            log.warning("  MISSING: %s (%s) — flag for strategy revision", name, descr)
            summary[name] = {"role": role, "description": descr, "missing": True}
            continue

        xs_pb = entry.get("crossSection")
        n_gen = entry.get("numberOfEvents")
        sumw = entry.get("sumOfWeights")
        kfac = entry.get("kfactor", 1.0)
        meff = entry.get("matchingEfficiency", 1.0)

        n_expect = xs_pb * LUMI_PB_INV * kfac * meff if xs_pb is not None else None
        # Equivalent generator weight per event (xs * L / sumw) for histmaker scaling
        weight_per_event = xs_pb * LUMI_PB_INV / sumw if sumw else None

        log.info(
            "  %-32s [%-10s]  xs=%10.6g pb  Ngen=%10d  N_expect=%10.4g  w/evt=%.4g",
            name,
            role,
            xs_pb,
            n_gen,
            n_expect,
            weight_per_event,
        )

        summary[name] = {
            "role": role,
            "description": descr,
            "crossSection_pb": xs_pb,
            "numberOfEvents": n_gen,
            "sumOfWeights": sumw,
            "kfactor": kfac,
            "matchingEfficiency": meff,
            "N_expect_at_lumi": n_expect,
            "weight_per_event": weight_per_event,
        }

    out_path = OUT_DIR / "procdict_summary.json"
    with out_path.open("w") as fh:
        json.dump(summary, fh, indent=2)
    log.info("Wrote %s", out_path)


if __name__ == "__main__":
    main()
