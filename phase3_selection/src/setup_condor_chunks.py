"""Set up per-chunk file lists for Condor submission of histmaker_delphes
at full statistics.

Reads merge.yaml from /cvmfs/fcc.cern.ch/FCCDicts/yaml/FCCee/winter2023/IDEA/<proc>/
to enumerate ROOT files, then splits them into chunks per process. Writes
per-chunk file lists to phase3_selection/condor/<proc>__chunk_NN.txt.

Output:
    phase3_selection/condor/file_lists/<proc>__chunk_NN.txt   (one path per line)
    phase3_selection/condor/condor_jobs.dag                   (Condor DAG)
    phase3_selection/condor/job_<idx>.jdl                     (per-job JDL)
    phase3_selection/condor/run_chunk.sh                      (worker entry)

Usage:
    pixi run -- python phase3_selection/src/setup_condor_chunks.py
    bash phase3_selection/condor/submit_all.sh
"""
from __future__ import annotations

import logging
import shutil
import yaml
from pathlib import Path
from rich.logging import RichHandler

logging.basicConfig(level=logging.INFO, format="%(message)s",
                    handlers=[RichHandler(markup=False)])
log = logging.getLogger("setup_condor")

REPO_ROOT = Path(__file__).resolve().parents[2]
YAML_BASE = Path("/cvmfs/fcc.cern.ch/FCCDicts/yaml/FCCee/winter2023/IDEA")
CONDOR_DIR = REPO_ROOT / "phase3_selection" / "condor"
FILE_LIST_DIR = CONDOR_DIR / "file_lists"
LOG_DIR = CONDOR_DIR / "logs"

# (process, n_chunks) — chunk counts derived from extrapolation:
#   WW  370 M @ 24 kHz / 8 cores → ~32 min/chunk if split into 10 chunks.
#   ZZ, Zmumu, tautau  ~55 M each → ~5 min/chunk if split into 2.
#   gaga 34 M, rares 6 M each → 1 chunk each.
PROCS = [
    ("p8_ee_WW_ecm240",              10),
    ("p8_ee_ZZ_ecm240",               2),
    ("wzp6_ee_mumu_ecm240",           2),
    ("wzp6_ee_tautau_ecm240",         2),
    ("wzp6_gaga_mumu_60_ecm240",      1),
    ("wzp6_egamma_eZ_Zmumu_ecm240",   1),
    ("wzp6_gammae_eZ_Zmumu_ecm240",   1),
]


def _read_filelist(proc: str) -> tuple[Path, list[str]]:
    merge_yaml = YAML_BASE / proc / "merge.yaml"
    if not merge_yaml.exists():
        raise FileNotFoundError(merge_yaml)
    data = yaml.safe_load(merge_yaml.read_text())
    outdir = Path(data["merge"]["outdir"])
    files = [outdir / f[0] for f in data["merge"]["outfiles"]]
    return outdir, [str(f) for f in files]


def _chunk(files: list[str], n: int) -> list[list[str]]:
    """Split files round-robin into n chunks (load-balanced)."""
    chunks: list[list[str]] = [[] for _ in range(n)]
    for i, f in enumerate(files):
        chunks[i % n].append(f)
    return chunks


def main() -> None:
    if CONDOR_DIR.exists():
        shutil.rmtree(CONDOR_DIR)
    CONDOR_DIR.mkdir(parents=True)
    FILE_LIST_DIR.mkdir(parents=True)
    LOG_DIR.mkdir(parents=True)

    job_idx = 0
    job_descriptors: list[tuple[int, str, int, str]] = []
    for proc, n_chunks in PROCS:
        outdir, files = _read_filelist(proc)
        log.info("%-35s  files=%d  outdir=%s", proc, len(files), outdir)
        chunks = _chunk(files, n_chunks)
        for i, chunk in enumerate(chunks):
            # Symlink dir of files for this chunk (fccanalysis 'inputDir').
            # FCC-analyses expects <inputDir>/<proc_name>/*.root layout.
            chunk_dir = FILE_LIST_DIR / f"{proc}__chunk_{i:02d}"
            inner_dir = chunk_dir / proc
            inner_dir.mkdir(parents=True, exist_ok=True)
            for src in chunk:
                src_p = Path(src)
                link = inner_dir / src_p.name
                if not link.exists():
                    link.symlink_to(src_p)
            # Companion text file list (for debugging / human inspection).
            list_path = FILE_LIST_DIR / f"{proc}__chunk_{i:02d}.txt"
            list_path.write_text("\n".join(chunk) + "\n")
            job_descriptors.append((job_idx, proc, i, str(chunk_dir)))
            log.info("  chunk %02d  -> %d files  (%s)", i, len(chunk),
                     chunk_dir.name)
            job_idx += 1

    # Worker entry script.
    run_chunk = CONDOR_DIR / "run_chunk.sh"
    run_chunk.write_text(
        "#!/bin/bash\n"
        "# Worker entry script for one (process, chunk) pair.\n"
        "# Argv: $1 = proc, $2 = chunk_idx, $3 = chunk_input_dir\n"
        "# NOTE: do not use 'set -u' before sourcing key4hep; the cvmfs\n"
        "# setup.sh has unbound-variable references (positional args)\n"
        "# that break under -u.\n"
        "set -eo pipefail\n"
        "PROC=$1\n"
        "CHUNK=$2\n"
        "CHUNKDIR=$3\n"
        "REPO=" + str(REPO_ROOT) + "\n"
        'echo "[run_chunk] PROC=$PROC CHUNK=$CHUNK CHUNKDIR=$CHUNKDIR"\n'
        'echo "[run_chunk] hostname=$(hostname) date=$(date)"\n'
        "source /cvmfs/sw.hsf.org/key4hep/setup.sh > /dev/null 2>&1\n"
        'echo "[run_chunk] key4hep sourced; fccanalysis=$(which fccanalysis)"\n'
        "cd $REPO\n"
        "export FCC_HISTMAKER_PROC=$PROC\n"
        "export FCC_HISTMAKER_CHUNK=$CHUNK\n"
        "export FCC_HISTMAKER_INPUTDIR=$CHUNKDIR\n"
        "export FCC_HISTMAKER_OUTDIR=$REPO/phase3_selection/outputs/"
        "histmaker_delphes_full/${PROC}__chunk_${CHUNK}\n"
        "mkdir -p $FCC_HISTMAKER_OUTDIR\n"
        "fccanalysis run phase3_selection/src/histmaker_delphes_chunk.py\n"
    )
    run_chunk.chmod(0o755)
    log.info("wrote %s", run_chunk)

    # Condor JDL (single submit file with N queue lines).
    jdl_path = CONDOR_DIR / "submit_all.jdl"
    jdl_lines = [
        "Universe              = vanilla",
        f"Executable            = {run_chunk.resolve()}",
        "Arguments             = $(proc) $(chunk) $(chunkdir)",
        f"Log                   = {LOG_DIR}/$(proc)__chunk_$(chunk).log",
        f"Output                = {LOG_DIR}/$(proc)__chunk_$(chunk).out",
        f"Error                 = {LOG_DIR}/$(proc)__chunk_$(chunk).err",
        '+JobFlavour           = "workday"',  # 8h
        "RequestCpus           = 8",
        "RequestMemory         = 8000",
        "should_transfer_files = NO",
        "getenv                = True",
        "",
    ]
    for idx, proc, chunk, chunkdir in job_descriptors:
        jdl_lines.append(f"proc = {proc}")
        jdl_lines.append(f"chunk = {chunk:02d}")
        jdl_lines.append(f"chunkdir = {chunkdir}")
        jdl_lines.append("Queue 1")
        jdl_lines.append("")
    jdl_path.write_text("\n".join(jdl_lines))
    log.info("wrote %s with %d queued jobs", jdl_path, len(job_descriptors))

    submit_all = CONDOR_DIR / "submit_all.sh"
    submit_all.write_text(
        "#!/bin/bash\n"
        "set -euo pipefail\n"
        f"cd {CONDOR_DIR}\n"
        "condor_submit submit_all.jdl\n"
        'echo "Use \'condor_q\' to monitor."\n'
    )
    submit_all.chmod(0o755)
    log.info("wrote %s", submit_all)

    log.info("Total jobs: %d", len(job_descriptors))


if __name__ == "__main__":
    main()
