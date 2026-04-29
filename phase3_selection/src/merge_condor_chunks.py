"""Merge per-chunk Condor histmaker outputs into per-process ROOT files.

After the 19 condor jobs from setup_condor_chunks.py finish, each
`{proc}__chunk_NN` directory holds one ROOT file per chunk. This
script hadds them per-process into
phase3_selection/outputs/histmaker_delphes_full/<proc>.root, mirroring
the layout of the original phase3_selection/outputs/histmaker_delphes/
directory so the downstream plotting / fit code works without changes.
"""
from __future__ import annotations

import logging
import shutil
import subprocess
from pathlib import Path

from rich.logging import RichHandler

logging.basicConfig(level=logging.INFO, format="%(message)s",
                    handlers=[RichHandler(markup=False)])
log = logging.getLogger("merge_chunks")

REPO_ROOT = Path(__file__).resolve().parents[2]
CHUNK_BASE = REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_delphes_full"

PROCS = [
    "p8_ee_WW_ecm240",
    "p8_ee_ZZ_ecm240",
    "wzp6_ee_mumu_ecm240",
    "wzp6_ee_tautau_ecm240",
    "wzp6_gaga_mumu_60_ecm240",
    "wzp6_egamma_eZ_Zmumu_ecm240",
    "wzp6_gammae_eZ_Zmumu_ecm240",
]


def main() -> None:
    if shutil.which("hadd") is None:
        log.error("hadd not found — source /cvmfs/sw.hsf.org/key4hep/setup.sh first")
        raise SystemExit(2)

    for proc in PROCS:
        chunks = sorted(CHUNK_BASE.glob(f"{proc}__chunk_*"))
        if not chunks:
            log.warning("no chunks for %s — skipping (job not done?)", proc)
            continue
        chunk_files = []
        snap_files = []
        for d in chunks:
            hist_root = d / f"{proc}.root"
            snap_root = d / f"snapshot_{proc}.root"
            if hist_root.exists():
                chunk_files.append(str(hist_root))
            if snap_root.exists():
                snap_files.append(str(snap_root))

        if not chunk_files:
            log.warning("no per-chunk hist files inside %s — skipping", proc)
            continue

        out_hist = CHUNK_BASE / f"{proc}.root"
        out_snap = CHUNK_BASE / f"snapshot_{proc}.root"
        log.info("merging %d hist chunks → %s", len(chunk_files), out_hist)
        subprocess.run(["hadd", "-f", str(out_hist)] + chunk_files, check=True)
        if snap_files:
            log.info("merging %d snap chunks → %s",
                     len(snap_files), out_snap)
            subprocess.run(["hadd", "-f", str(out_snap)] + snap_files,
                           check=True)

    log.info("done — outputs at %s", CHUNK_BASE)


if __name__ == "__main__":
    main()
