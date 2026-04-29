"""Per-chunk histmaker for Condor jobs.

Reads PROC_NAME and FILELIST from environment variables, processes one
chunk worth of input files for one process, and writes outputs to a
chunk-specific directory.

Driven by phase3_selection/src/setup_condor_chunks.py + run_chunk.sh.

Environment:
    FCC_HISTMAKER_PROC      process name (matches procDict key)
    FCC_HISTMAKER_CHUNK     chunk index (zero-padded string)
    FCC_HISTMAKER_FILELIST  text file, one /eos/... path per line
    FCC_HISTMAKER_OUTDIR    absolute output directory for this chunk
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
HERE = REPO_ROOT / "phase3_selection" / "src"
sys.path.insert(0, str(HERE))

# Re-use build_graph etc. from histmaker_delphes.
import histmaker_delphes as _hd  # noqa: E402
from histmaker_delphes import build_graph  # noqa: F401, E402

PROC_NAME = os.environ["FCC_HISTMAKER_PROC"]
CHUNK_IDX = os.environ.get("FCC_HISTMAKER_CHUNK", "00")
INPUT_DIR = os.environ["FCC_HISTMAKER_INPUTDIR"]
OUT_DIR_ENV = os.environ["FCC_HISTMAKER_OUTDIR"]

# Snapshot path in build_graph reads `outputDir` as a module-level global
# of histmaker_delphes — override it so the snapshot lands in the chunk dir.
_hd.outputDir = OUT_DIR_ENV
Path(OUT_DIR_ENV).mkdir(parents=True, exist_ok=True)

# Count files for logging.
n_files = len(list(Path(INPUT_DIR).glob("*.root")))
print(f"[histmaker_chunk] PROC={PROC_NAME}  CHUNK={CHUNK_IDX}  "
      f"INPUTDIR={INPUT_DIR}  n_files={n_files}", flush=True)

# fccanalysis run picks up these globals.
# `inputDir` per-process overrides the prodTag-based file discovery.
processList = {
    PROC_NAME: {
        "fraction": 1.0,
        "inputDir": INPUT_DIR,
    },
}

prodTag      = "FCCee/winter2023/IDEA/"
procDict     = "/cvmfs/fcc.cern.ch/FCCDicts/FCCee_procDict_winter2023_IDEA.json"
nCPUS        = 8
doScale      = True
intLumi      = 1.08e7  # pb^-1 ([D5] = 10.8 ab^-1)
outputDir    = OUT_DIR_ENV
includePaths = [str(HERE / "zh_recoil_helpers.h")]
Path(outputDir).mkdir(parents=True, exist_ok=True)
