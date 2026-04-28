"""Phase 2: PDF build toolchain test.

Writes a minimal 5-line markdown stub at phase5_documentation/outputs/
ANALYSIS_NOTE_5_v1.md, runs `pixi run build-pdf`, asserts the PDF
exists, then deletes the stub. Catches toolchain issues early.
"""

from __future__ import annotations

import logging
import shutil
import subprocess
import sys
from pathlib import Path

from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.pdf_build_test")

REPO_ROOT = Path(__file__).resolve().parents[2]
P5_OUT = REPO_ROOT / "phase5_documentation" / "outputs"
STUB_MD = P5_OUT / "ANALYSIS_NOTE_5_v1.md"
STUB_BIB = P5_OUT / "references.bib"
STUB_PDF = P5_OUT / "ANALYSIS_NOTE_5_v1.pdf"
STUB_TEX = P5_OUT / "ANALYSIS_NOTE_5_v1.tex"

STUB_TEXT = r"""---
title: "Phase 2 PDF build test stub"
author: "Phase 2 executor"
---

# Build smoke test

This is a minimal stub used by `phase2_exploration/src/pdf_build_test.py`
to verify the pandoc/tectonic toolchain. The recoil mass observable is

$$m_\text{recoil}^2 = (\sqrt{s} - E_{\mu\mu})^2 - |\vec{p}_{\mu\mu}|^2.$$

This stub will be deleted after the test passes.
"""

STUB_BIB_TEXT = """% Empty references for the build smoke test.
"""


def main() -> int:
    P5_OUT.mkdir(parents=True, exist_ok=True)
    log.info("Writing stub %s", STUB_MD)
    STUB_MD.write_text(STUB_TEXT)
    if not STUB_BIB.exists():
        STUB_BIB.write_text(STUB_BIB_TEXT)
        bib_was_created = True
    else:
        bib_was_created = False

    try:
        log.info("Running `pixi run build-pdf`")
        result = subprocess.run(
            ["pixi", "run", "build-pdf"],
            cwd=REPO_ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=300,
        )
        if result.returncode != 0:
            log.error("build-pdf failed (rc=%d):\nSTDOUT:\n%s\nSTDERR:\n%s",
                      result.returncode, result.stdout, result.stderr)
            return 2
        log.info("build-pdf returned 0")

        if not STUB_PDF.exists():
            log.error("PDF not produced at %s", STUB_PDF)
            return 3
        size = STUB_PDF.stat().st_size
        log.info("PDF produced — %s (%d bytes)", STUB_PDF, size)
        if size < 1000:
            log.error("PDF is suspiciously small (<1 kB) — likely corrupt")
            return 4
    finally:
        # Clean up
        for f in [STUB_MD, STUB_PDF, STUB_TEX]:
            if f.exists():
                f.unlink()
                log.info("Removed %s", f)
        if bib_was_created and STUB_BIB.exists():
            STUB_BIB.unlink()
            log.info("Removed %s", STUB_BIB)
    log.info("PDF build test PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
