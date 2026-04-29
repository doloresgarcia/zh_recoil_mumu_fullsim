"""Full-statistics version of histmaker_delphes.py for HTCondor submission.

Identical to `histmaker_delphes.py` except every process is at fraction 1.0
with `chunks` set per process so that no single condor job exceeds ~30 min
wall clock at the measured 8-core throughput of 24 kHz.

Submission (after sourcing /cvmfs/sw.hsf.org/key4hep/setup.sh):

    fccanalysis submit -w ht-condor phase3_selection/src/histmaker_delphes_full.py

Output: phase3_selection/outputs/histmaker_delphes_full/<proc>_chunk_<N>.root
plus snapshot_<proc>_chunk_<N>.root.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "phase3_selection" / "src"))

# Re-use the build_graph + observable definitions from histmaker_delphes.
from histmaker_delphes import build_graph  # noqa: F401, E402

# Sample inventory — full statistics + per-process chunking.
# Chunk counts derived from extrapolation (24 kHz × 8-core, target ~25 min/chunk):
#   WW   370 M @ 24 kHz / 8 cores → ~25 min per chunk if split into 10 chunks.
#   ZZ    55 M → ~3-4 min per chunk; 2 chunks for safety.
#   Zmumu 55 M → 2 chunks.
#   tautau 55 M → 2 chunks.
#   gaga  34 M → 1 chunk (~24 min).
#   eZ rares 6 M → 1 chunk each (~4 min).
processList = {
    "p8_ee_WW_ecm240":              {"fraction": 1.0, "chunks": 10},
    "p8_ee_ZZ_ecm240":              {"fraction": 1.0, "chunks": 2},
    "wzp6_ee_mumu_ecm240":          {"fraction": 1.0, "chunks": 2},
    "wzp6_ee_tautau_ecm240":        {"fraction": 1.0, "chunks": 2},
    "wzp6_gaga_mumu_60_ecm240":     {"fraction": 1.0, "chunks": 1},
    "wzp6_egamma_eZ_Zmumu_ecm240":  {"fraction": 1.0, "chunks": 1},
    "wzp6_gammae_eZ_Zmumu_ecm240":  {"fraction": 1.0, "chunks": 1},
}

print("[histmaker_delphes_full] processList:", processList)

prodTag    = "FCCee/winter2023/IDEA/"
nCPUS      = 8
doScale    = True
intLumi    = 1.08e7  # pb^-1 ([D5] = 10.8 ab^-1)
outputDir  = str(REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_delphes_full")
batchQueue = "workday"      # HTCondor flavour: <8h
compGroup  = "group_u_FCC.local_gen"
HERE = Path(__file__).resolve().parent
includePaths = [str(HERE / "zh_recoil_helpers.h")]
