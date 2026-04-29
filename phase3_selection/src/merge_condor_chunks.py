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

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(name)s] %(message)s",
                    datefmt="%H:%M:%S")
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


def _scale_histograms(root_path: str, factor: float) -> None:
    """Multiply all TH1 contents in `root_path` by `factor` IN PLACE.

    fccanalysis run with doScale=True applies a per-chunk normalization
    weight = xs × intLumi / N_chunk_processed. When N chunks are summed
    via hadd, the resulting histogram is over-scaled by the chunk count
    relative to a single-job equivalent (because each chunk's denominator
    is N_total / N_chunks, not N_total). Multiplying every TH1 by
    1 / N_chunks recovers the correct lumi-scaled yield.
    """
    import ROOT  # local import — only available inside the key4hep env
    f = ROOT.TFile.Open(root_path, "UPDATE")
    keys = list(f.GetListOfKeys())
    rescaled = 0
    for k in keys:
        obj = k.ReadObj()
        # Scale only TH1 (and TH1F/D/I subclasses), not TParameter etc.
        if obj.InheritsFrom("TH1"):
            obj.Scale(factor)
            obj.Write(k.GetName(), ROOT.TObject.kOverwrite)
            rescaled += 1
    f.Close()
    log.info("    rescaled %d TH1 in %s by factor %.4f", rescaled,
             Path(root_path).name, factor)


def _fix_merged_tparams(merged_path: str, ref_chunk_path: str) -> None:
    """Replace summed TParameter scalars with their per-chunk values.

    hadd treats every TParameter<float|double|int> as additive across
    its input files, but ``crossSection`` and ``intLumi`` are dataset
    constants (not per-file extensive quantities). After hadd they
    therefore contain N_chunks × correct_value. Restore the correct
    scalars from one reference chunk.
    """
    import ROOT
    fref = ROOT.TFile.Open(ref_chunk_path, "READ")
    refs = {
        name: fref.Get(name).GetVal()
        for name in ("crossSection", "intLumi")
        if fref.Get(name)
    }
    fref.Close()

    f = ROOT.TFile.Open(merged_path, "UPDATE")
    fixed = []
    for name, val in refs.items():
        old_obj = f.Get(name)
        if old_obj is None:
            continue
        old_val = old_obj.GetVal()
        # Re-write as a TParameter<double>; pyROOT uses GetVal()/SetVal().
        new_obj = ROOT.TParameter("double")(name, val)
        new_obj.Write(name, ROOT.TObject.kOverwrite)
        fixed.append(f"{name}: {old_val:.4e} -> {val:.4e}")
    f.Close()
    log.info("    fixed TParameters in %s: %s",
             Path(merged_path).name, "; ".join(fixed))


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
        n_chunks = len(chunk_files)
        log.info("merging %d hist chunks → %s", n_chunks, out_hist)
        subprocess.run(["hadd", "-f", str(out_hist)] + chunk_files, check=True)
        if n_chunks > 1:
            # Each chunk's doScale divides by its own N_processed; hadd
            # then sums them, over-scaling by N_chunks. Compensate.
            _scale_histograms(str(out_hist), 1.0 / n_chunks)
        # hadd ALWAYS sums TParameter scalars across input files. crossSection
        # and intLumi are dataset constants — restore them from one chunk.
        _fix_merged_tparams(str(out_hist), chunk_files[0])
        if snap_files:
            log.info("merging %d snap chunks → %s",
                     len(snap_files), out_snap)
            subprocess.run(["hadd", "-f", str(out_snap)] + snap_files,
                           check=True)
            _fix_merged_tparams(str(out_snap), snap_files[0])

    log.info("done — outputs at %s", CHUNK_BASE)


if __name__ == "__main__":
    main()
