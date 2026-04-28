"""Phase 2: cutflow on the slice — preselection counts + weighted yields.

Reads cached variables for signal (CLD) and the three Delphes backgrounds,
applies the four cuts of the paper preselection (STRATEGY §6.1):
  1. >=2 OS muons p > 20 GeV (already enforced when building variables;
     "with_pair" count carries this).
  2. 86 < m_mumu < 96 GeV
  3. 20 < p_Z < 70 GeV
  4. 120 < m_recoil < 140 GeV (sideband window for diagnostics; the
     final fit window is 100-150 GeV).

Reports raw and weighted yields. Weights come from
`procdict_summary.json` (xs * L / N_gen). For signal, the slice is from
the CLD full-sim file (1000 events of N_gen = 1.2e6); for backgrounds,
N_gen is the full procDict number.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.cutflow")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase2_exploration" / "outputs"

# Files to load (label -> npz file)
SLICES = {
    "signal_CLD_alpha_plus": OUT_DIR / "cache_cld_signal_alpha_plus_0p015.npz",
    "Z_to_mumu":  OUT_DIR / "cache_delphes_wzp6_ee_mumu_ecm240.npz",
    "WW":         OUT_DIR / "cache_delphes_p8_ee_WW_ecm240.npz",
    "ZZ":         OUT_DIR / "cache_delphes_p8_ee_ZZ_ecm240.npz",
}

# procDict process names corresponding to each slice for weight lookup
PROCDICT_NAME = {
    "signal_CLD_alpha_plus": "wzp6_ee_mumuH_ecm240",
    "Z_to_mumu": "wzp6_ee_mumu_ecm240",
    "WW": "p8_ee_WW_ecm240",
    "ZZ": "p8_ee_ZZ_ecm240",
}

# How many MC events were *read* in the slice for each process. For the
# signal we read 1000 events (one CLD file); for backgrounds, 5000
# events. These are the divisor for the weight per slice event.
SLICE_N_READ = {
    "signal_CLD_alpha_plus": 1000,
    "Z_to_mumu": 5000,
    "WW": 5000,
    "ZZ": 5000,
}


def load_summary() -> dict:
    return json.loads((OUT_DIR / "procdict_summary.json").read_text())


def main() -> None:
    pdict = load_summary()
    log.info("Loaded procdict_summary.json")

    rows: list[dict] = []
    for label, path in SLICES.items():
        if not path.exists():
            log.warning("Missing cache for %s: %s", label, path)
            continue
        d = np.load(path)
        m_recoil = d["m_recoil"]
        m_mumu = d["m_mumu"]
        p_Z = d["p_Z"]

        n_with_pair = len(m_recoil)
        n_after_mll = int(np.sum((86.0 < m_mumu) & (m_mumu < 96.0)))
        n_after_pz = int(np.sum((86.0 < m_mumu) & (m_mumu < 96.0) & (20.0 < p_Z) & (p_Z < 70.0)))
        n_after_mrec = int(
            np.sum(
                (86.0 < m_mumu)
                & (m_mumu < 96.0)
                & (20.0 < p_Z)
                & (p_Z < 70.0)
                & (120.0 < m_recoil)
                & (m_recoil < 140.0)
            )
        )

        # Compute per-event weight from procdict (xs * L / N_gen_total)
        proc = PROCDICT_NAME[label]
        xs = pdict[proc]["crossSection_pb"]
        n_gen = pdict[proc]["numberOfEvents"]
        sumw = pdict[proc]["sumOfWeights"]
        L = pdict["_meta"]["lumi_pb_inv"]
        # Event weight = xs * L / sumOfWeights (FCCAnalyses convention)
        w_per_evt = xs * L / sumw

        n_read = SLICE_N_READ[label]
        # Weighted yield IN THE SLICE = n_read * w_per_evt scaled by selection
        # acceptance acc = n_after_X / n_read.
        def weighted(n_passing: int) -> float:
            return float(n_passing * w_per_evt)

        log.info(
            "%-25s  N_read=%6d  with_pair=%5d  +mll=%5d  +pZ=%5d  +mrecoil=%5d   w/evt=%.3g",
            label,
            n_read,
            n_with_pair,
            n_after_mll,
            n_after_pz,
            n_after_mrec,
            w_per_evt,
        )
        log.info(
            "  weighted (slice-projected yields): with_pair=%.3g  +mll=%.3g  +pZ=%.3g  +mrecoil=%.3g",
            weighted(n_with_pair),
            weighted(n_after_mll),
            weighted(n_after_pz),
            weighted(n_after_mrec),
        )

        rows.append(
            {
                "label": label,
                "process": proc,
                "n_read": n_read,
                "n_with_pair": int(n_with_pair),
                "n_after_mll": int(n_after_mll),
                "n_after_pz": int(n_after_pz),
                "n_after_mrec": int(n_after_mrec),
                "xs_pb": float(xs),
                "n_gen_total": int(n_gen),
                "weight_per_event": float(w_per_evt),
                "yield_with_pair_slice": weighted(n_with_pair),
                "yield_after_mll_slice": weighted(n_after_mll),
                "yield_after_pz_slice": weighted(n_after_pz),
                "yield_after_mrec_slice": weighted(n_after_mrec),
                # Acceptance estimates (sample slice -> full sample)
                "acceptance_with_pair": n_with_pair / n_read,
                "acceptance_after_mll": n_after_mll / n_read,
                "acceptance_after_pz": n_after_pz / n_read,
                "acceptance_after_mrec": n_after_mrec / n_read,
                # Full-sample expected yield extrapolation:
                # acceptance * (xs * L)
                "expected_yield_after_mrec_full": (n_after_mrec / n_read) * xs * L,
            }
        )

    out_json = OUT_DIR / "cutflow_summary.json"
    with out_json.open("w") as fh:
        json.dump(rows, fh, indent=2)
    log.info("Wrote %s", out_json)


if __name__ == "__main__":
    main()
