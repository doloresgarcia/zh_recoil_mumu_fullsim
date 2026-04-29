"""Common helpers for Phase 4b toy-MC scripts.

Re-exports the Phase 4a helpers (logging, paths, NP labels) and adds
Phase 4b-specific paths.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Make Phase 4a _common importable.
P4A_SRC = Path(__file__).resolve().parents[2] / "4a_expected" / "src"
if str(P4A_SRC) not in sys.path:
    sys.path.insert(0, str(P4A_SRC))

from _common import (  # noqa: E402  (intentional sys.path tweak above)
    PHASE4A_OUT, log, write_json, read_json, NP_LABELS, np_label,
    setup_plot_style, cms_label, ROOT,
)

PHASE4B_OUT = ROOT / "phase4_inference" / "4b_toys" / "outputs"
PHASE4B_FIG = PHASE4B_OUT / "figures"
PHASE4B_OUT.mkdir(parents=True, exist_ok=True)
PHASE4B_FIG.mkdir(parents=True, exist_ok=True)
