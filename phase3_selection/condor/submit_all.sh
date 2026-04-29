#!/bin/bash
set -euo pipefail
cd /afs/cern.ch/work/m/mgarciam/private/FCC_FSA_work/analyses/zh_recoil_mumu/phase3_selection/condor
condor_submit submit_all.jdl
echo "Use 'condor_q' to monitor."
