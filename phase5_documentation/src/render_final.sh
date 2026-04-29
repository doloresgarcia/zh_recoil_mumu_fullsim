#!/usr/bin/env bash
# Phase 5 final-assembly pipeline.
# Runs after Phase 4b toy refit + Phase 4c fits are done.
# Re-renders Phase 4b plots/artifact, then re-runs the AN pandoc → tex → tectonic chain.
set -euo pipefail
cd "$(dirname "$0")/../.."

echo "[1/5] Phase 4b plots + artifact ..."
env -u PYTHONPATH -u PYTHONHOME pixi run python phase4_inference/4b_toys/src/plots_toys.py
env -u PYTHONPATH -u PYTHONHOME pixi run python phase4_inference/4b_toys/src/write_toys_artifact.py

echo "[2/5] Pandoc → .tex ..."
cd phase5_documentation/outputs
pixi run pandoc ANALYSIS_NOTE_5_v1.md -o ANALYSIS_NOTE_5_v1.tex --standalone \
  --include-in-header=../../conventions/preamble.tex \
  --include-in-header=analysis_preamble.tex \
  --number-sections --toc --filter pandoc-crossref --citeproc \
  --bibliography=references.bib

echo "[3/5] postprocess_tex.py ..."
pixi run python ../../conventions/postprocess_tex.py ANALYSIS_NOTE_5_v1.tex

echo "[4/5] tectonic ..."
pixi run -- tectonic ANALYSIS_NOTE_5_v1.tex

echo "[5/5] Done. PDF stats:"
pixi run -- pdfinfo ANALYSIS_NOTE_5_v1.pdf 2>&1 | grep -E "Pages|File size|Title"

echo "Final PDF: $(realpath ANALYSIS_NOTE_5_v1.pdf)"
