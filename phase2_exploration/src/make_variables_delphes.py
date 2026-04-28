"""Phase 2: build per-event variables for Delphes winter2023 IDEA bkg slices.

Reads a few thousand events from each of the three primary backgrounds
(WW, ZZ, Z/gamma* -> mumu) using the Delphes-fast-sim collection layout:
  - ReconstructedParticles (instead of CLD's PandoraPFOs)
  - Muon#0.index pre-built side-collection (not used here — we filter
    by |PDG|==13 for chain consistency with the CLD analysis script)

No crossing-angle correction is applied to Delphes (Delphes already runs
in the head-on frame; the unBoost is a full-sim-only fix per pitfall #1).

Output: cache_delphes_<process>.npz tables alongside the CLD slices.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import awkward as ak
import numpy as np
import uproot
from rich.logging import RichHandler

# Reuse the variable-computation routines from the CLD module.
import sys
sys.path.insert(0, str(Path(__file__).parent))
from make_variables_cld import (
    SQRT_S,
    M_Z,
    M_H,
    select_muons_per_event,
    compute_event_variables,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.make_vars_delphes")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase2_exploration" / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DELPHES_BASE = Path("/eos/experiment/fcc/ee/generation/DelphesEvents/winter2023/IDEA")

# Process -> sample directory under DELPHES_BASE
PROCESSES = {
    "wzp6_ee_mumu_ecm240": "wzp6_ee_mumu_ecm240",
    "p8_ee_WW_ecm240": "p8_ee_WW_ecm240",
    "p8_ee_ZZ_ecm240": "p8_ee_ZZ_ecm240",
}


def find_first_file(dir_path: Path) -> Path | None:
    """Return the lexicographically first events_*.root file in dir_path."""
    if not dir_path.exists():
        return None
    candidates = sorted(dir_path.glob("events_*.root"))
    if not candidates:
        return None
    return candidates[0]


def process_delphes(name: str, *, n_events: int) -> tuple[ak.Array, dict]:
    """Read a Delphes file and compute the same variables as the CLD slice."""
    dir_path = DELPHES_BASE / PROCESSES[name]
    fpath = find_first_file(dir_path)
    summary: dict[str, object] = {"process": name, "dir": str(dir_path)}
    if fpath is None:
        log.error("No events file for %s in %s", name, dir_path)
        summary["err"] = "no events file"
        return ak.Array([]), summary

    summary["file"] = str(fpath)
    log.info("Delphes %s: opening %s", name, fpath.name)

    with uproot.open(str(fpath)) as f:
        keys = f.keys(cycle=False)
        # Find the 'events' tree (handle Delphes file naming variants)
        tree_name = None
        for k in keys:
            if k.split(";")[0] == "events":
                tree_name = k
                break
        if tree_name is None:
            log.error("No 'events' tree in %s", fpath)
            summary["err"] = "no events tree"
            return ak.Array([]), summary
        tree = f[tree_name]
        n_total = int(tree.num_entries)
        n_read = min(n_total, n_events)
        log.info("  events tree has %d entries; reading %d", n_total, n_read)
        summary["n_entries_total"] = n_total
        summary["n_read"] = n_read

        # Delphes layout: ReconstructedParticles is the PFlow collection;
        # particle PDG is NOT stored on the RP — instead Muon#0.index
        # gives indices into RP for ID-tagged muons. We read both.
        try:
            arrays = tree.arrays(
                [
                    "ReconstructedParticles/ReconstructedParticles.energy",
                    "ReconstructedParticles/ReconstructedParticles.momentum.x",
                    "ReconstructedParticles/ReconstructedParticles.momentum.y",
                    "ReconstructedParticles/ReconstructedParticles.momentum.z",
                    "ReconstructedParticles/ReconstructedParticles.charge",
                    "ReconstructedParticles/ReconstructedParticles.mass",
                    "Muon#0/Muon#0.index",
                ],
                entry_stop=n_read,
            )
            E = arrays["ReconstructedParticles/ReconstructedParticles.energy"]
            px = arrays["ReconstructedParticles/ReconstructedParticles.momentum.x"]
            py = arrays["ReconstructedParticles/ReconstructedParticles.momentum.y"]
            pz = arrays["ReconstructedParticles/ReconstructedParticles.momentum.z"]
            charge = arrays["ReconstructedParticles/ReconstructedParticles.charge"]
            mass = arrays["ReconstructedParticles/ReconstructedParticles.mass"]
            mu_idx = arrays["Muon#0/Muon#0.index"]
        except Exception as e:  # noqa: BLE001
            log.error("Failed to read RP branches: %s", e)
            summary["err"] = f"{type(e).__name__}: {e}"
            return ak.Array([]), summary

    rows: list[dict] = []
    n_pair = 0
    n_pre = 0
    for ev in range(n_read):
        # Delphes muon selection: dereference Muon#0.index into RP, then
        # apply p > 20 GeV.
        idx = ak.to_numpy(mu_idx[ev])
        if len(idx) < 2:
            continue
        E_ev = ak.to_numpy(E[ev])
        px_ev = ak.to_numpy(px[ev])
        py_ev = ak.to_numpy(py[ev])
        pz_ev = ak.to_numpy(pz[ev])
        q_ev = ak.to_numpy(charge[ev])
        # Bounds-check the indices (some Delphes files have stale links)
        idx = idx[(idx >= 0) & (idx < len(E_ev))]
        E_mu = E_ev[idx]
        px_mu = px_ev[idx]
        py_mu = py_ev[idx]
        pz_mu = pz_ev[idx]
        q_mu = q_ev[idx]
        # p>20 cut
        p_mu = np.sqrt(px_mu**2 + py_mu**2 + pz_mu**2)
        keep = p_mu >= 20.0
        E_mu = E_mu[keep]
        px_mu = px_mu[keep]
        py_mu = py_mu[keep]
        pz_mu = pz_mu[keep]
        q_mu = q_mu[keep]
        if len(E_mu) < 2:
            continue
        out = compute_event_variables(
            E=E_mu,
            px=px_mu,
            py=py_mu,
            pz=pz_mu,
            q=q_mu,
            pfo_E=E_ev,
            pfo_px=px_ev,
            pfo_py=py_ev,
            pfo_pz=pz_ev,
        )
        if out is None:
            continue
        n_pair += 1
        is_pre = (
            86.0 < out["m_mumu"] < 96.0
            and 20.0 < out["p_Z"] < 70.0
        )
        if is_pre:
            n_pre += 1
        out["preselected"] = bool(is_pre)
        rows.append(out)

    table = ak.Array(rows)
    summary["n_with_pair"] = int(n_pair)
    summary["n_preselected"] = int(n_pre)
    log.info("  %s: read=%d  with_pair=%d  preselected=%d", name, n_read, n_pair, n_pre)
    return table, summary


def main() -> None:
    n_events_per_process = 5000
    summaries: dict[str, dict] = {}

    for name in PROCESSES:
        table, summ = process_delphes(name, n_events=n_events_per_process)
        out_npz = OUT_DIR / f"cache_delphes_{name}.npz"
        if len(table) == 0:
            log.warning("Empty table for %s; skipping cache write", name)
        else:
            np.savez(
                out_npz,
                **{f: ak.to_numpy(table[f]) for f in table.fields},
            )
            log.info("  wrote %s (%d rows)", out_npz.name, len(table))
        summaries[name] = summ

    out_json = OUT_DIR / "delphes_slice_summary.json"
    with out_json.open("w") as fh:
        json.dump(summaries, fh, indent=2, default=str)
    log.info("Wrote %s", out_json)


if __name__ == "__main__":
    main()
