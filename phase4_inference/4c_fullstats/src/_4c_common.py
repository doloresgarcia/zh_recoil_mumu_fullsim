"""Common helpers for Phase 4c full-stats scripts.

Re-exports the Phase 4a helpers and adds Phase 4c-specific paths.
"""
from __future__ import annotations

import sys
from pathlib import Path

P4A_SRC = Path(__file__).resolve().parents[2] / "4a_expected" / "src"
if str(P4A_SRC) not in sys.path:
    sys.path.insert(0, str(P4A_SRC))

from _common import (  # noqa: E402
    PHASE4A_OUT, log, write_json, read_json, ROOT,
    setup_plot_style, cms_label, NP_LABELS, np_label,
)

PHASE4C_OUT = ROOT / "phase4_inference" / "4c_fullstats" / "outputs"
PHASE4C_FIG = PHASE4C_OUT / "figures"
PHASE4C_OUT.mkdir(parents=True, exist_ok=True)
PHASE4C_FIG.mkdir(parents=True, exist_ok=True)
