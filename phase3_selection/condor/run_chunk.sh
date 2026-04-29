#!/bin/bash
# Worker entry script for one (process, chunk) pair.
# Argv: $1 = proc, $2 = chunk_idx, $3 = chunk_input_dir
# NOTE: do not use 'set -u' before sourcing key4hep; the cvmfs
# setup.sh has unbound-variable references (positional args)
# that break under -u.
set -eo pipefail
PROC=$1
CHUNK=$2
CHUNKDIR=$3
REPO=/afs/cern.ch/work/m/mgarciam/private/FCC_FSA_work/analyses/zh_recoil_mumu
echo "[run_chunk] PROC=$PROC CHUNK=$CHUNK CHUNKDIR=$CHUNKDIR"
echo "[run_chunk] hostname=$(hostname) date=$(date)"
source /cvmfs/sw.hsf.org/key4hep/setup.sh > /dev/null 2>&1
echo "[run_chunk] key4hep sourced; fccanalysis=$(which fccanalysis)"
cd $REPO
export FCC_HISTMAKER_PROC=$PROC
export FCC_HISTMAKER_CHUNK=$CHUNK
export FCC_HISTMAKER_INPUTDIR=$CHUNKDIR
export FCC_HISTMAKER_OUTDIR=$REPO/phase3_selection/outputs/histmaker_delphes_full/${PROC}__chunk_${CHUNK}
mkdir -p $FCC_HISTMAKER_OUTDIR
fccanalysis run phase3_selection/src/histmaker_delphes_chunk.py
