"""Phase 3 (post-hoc): histmaker for the Delphes winter-2023 IDEA ZH signal.

Mirrors `histmaker_delphes.py` (Muon#0.index aliasing, no unboost) but
points at the `wzp6_ee_mumuH_ecm240` signal sample, so the dual-sim
overlay (CLD vs Delphes for the same physics) can be produced. The
histogram set matches `histmaker_cld.py` (so any CLD plot can be redone
as a Delphes overlay) plus an explicit `n_muons` histogram for the D07
multiplicity comparison.

This file is run via:
    source /cvmfs/sw.hsf.org/key4hep/setup.sh
    cd phase3_selection/src
    fccanalysis run histmaker_delphes_signal.py

Smoke mode: P3_SMOKE=1 (fraction reduced to 5e-4 for fast iteration).

Strategy ref: [A2] relaxation — re-run Delphes signal for direct
CLD-vs-Delphes signal comparison (NOT a swap of the baseline analysis;
the Phase 4a inference results are unchanged).
"""

from __future__ import annotations

import os
from pathlib import Path

import ROOT  # noqa: F401  (FCCAnalyses requires ROOT to be importable)

# --- Resolve absolute paths relative to this file ---
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent

# C++ helpers (ours).
includePaths = [str(HERE / "zh_recoil_helpers.h")]

# --- Sample inventory ---
prodTag = "FCCee/winter2023/IDEA/"
procDict = "/cvmfs/fcc.cern.ch/FCCDicts/FCCee_procDict_winter2023_IDEA.json"

SIGNAL_PROCESS = "wzp6_ee_mumuH_ecm240"  # 1.2M generated; xs = 0.0067643 pb

_smoke = os.environ.get("P3_SMOKE", "0") == "1"
# Full statistics: 1.2M events, lightweight Delphes — runs in minutes on
# 8 CPUs. No need for fractional reads here.
_frac = 5e-4 if _smoke else 1.0

processList = {SIGNAL_PROCESS: {"fraction": _frac}}
print("[histmaker_delphes_signal]", "SMOKE" if _smoke else "FULL", "fraction:", _frac)

nCPUS     = 8
doScale   = True
intLumi   = 1.08e7  # pb^-1 ([D5] = 10.8 ab^-1)
outputDir = str(REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_delphes_signal")
Path(outputDir).mkdir(parents=True, exist_ok=True)

# --- Constants (mirrored from histmaker_delphes.py / histmaker_cld.py) ---
SQRT_S = 240.0
M_Z = 91.2
M_H = 125.0
H_MUMU_VETO = 3.0
CHI2_A = 0.6
CHI2_B = 0.4
P_MIN_MUON = 20.0
M_LL_LO, M_LL_HI = 86.0, 96.0
P_Z_LO, P_Z_HI = 20.0, 70.0
M_REC_LO, M_REC_HI = 120.0, 140.0


def build_graph(df, dataset):
    """Per-event physics graph for the Delphes ZH signal.

    Identical to histmaker_delphes.py's BG graph, with one extra histogram
    `n_muons_all` (filled before the >=2 muon cut) for D07.
    """
    results = []
    df = df.Define("weight", "1.0")
    weightsum = df.Sum("weight")

    # Aliasing shim per `conventions/fcc_ee.md`.
    df = df.Alias("Muon0", "Muon#0.index")
    df = df.Define(
        "muons_indexed",
        "FCCAnalyses::ReconstructedParticle::get(Muon0, ReconstructedParticles)",
    )
    df = df.Define(
        "muons",
        f"zh_recoil::sel_p(muons_indexed, {P_MIN_MUON}f)",
    )
    df = df.Define("n_muons", "(int) muons.size()")

    # n_muons (post p>20 GeV) — for D07 multiplicity comparison.
    results.append(df.Histo1D(("n_muons_all", "", 11, -0.5, 10.5), "n_muons"))

    # Inclusive cutflow counter.
    df = df.Define("cut0_idx", "0")
    results.append(df.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut0_idx"))

    # CUT 1: >= 2 muons.
    df_2mu = df.Filter("muons.size() >= 2", "n_muons >= 2")
    df_2mu = df_2mu.Define("cut1_idx", "1")
    results.append(df_2mu.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut1_idx"))

    # CUT 2: chi^2 best OS pair selection.
    df_pair = df_2mu.Define(
        "pair_pre",
        f"zh_recoil::chi2_best_pair(muons, {SQRT_S}f, {M_Z}f, {M_H}f, "
        f"{CHI2_A}f, {CHI2_B}f, {H_MUMU_VETO}f)",
    )
    df_pair = df_pair.Filter("pair_pre.size() == 2", "OS pair found")
    df_pair = df_pair.Define("pair", "zh_recoil::p_sort_pair(pair_pre)")
    df_pair = df_pair.Define("cut2_idx", "2")
    results.append(df_pair.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut2_idx"))

    # Pair-level kinematics.
    df_pair = (df_pair
               .Define("pkin",     f"zh_recoil::pair_kin(pair, {SQRT_S}f)")
               .Define("m_mumu",   "pkin.m_ll")
               .Define("p_Z",      "pkin.p_ll")
               .Define("theta_ll", "pkin.theta_ll")
               .Define("m_recoil", "pkin.m_recoil"))

    # m_recoil pre-BDT, fine binning [120, 140] GeV @ 0.1 GeV bins for D01.
    results.append(df_pair.Histo1D(
        ("m_recoil_fine_prebdt", "", 200, 120.0, 140.0), "m_recoil"))

    # CUT 3: m_ll window.
    df_mll = df_pair.Filter(
        f"m_mumu > {M_LL_LO}f && m_mumu < {M_LL_HI}f", "86 < m_mumu < 96")
    df_mll = df_mll.Define("cut3_idx", "3")
    results.append(df_mll.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut3_idx"))

    # CUT 4: p_Z window.
    df_pz = df_mll.Filter(
        f"p_Z > {P_Z_LO}f && p_Z < {P_Z_HI}f", "20 < p_Z < 70")
    df_pz = df_pz.Define("cut4_idx", "4")
    results.append(df_pz.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut4_idx"))

    df_pz = (df_pz
             .Define("muon1_p",     "zh_recoil::p_of(pair[0])")
             .Define("muon2_p",     "zh_recoil::p_of(pair[1])")
             .Define("muon1_theta", "zh_recoil::theta_of(pair[0])")
             .Define("muon2_theta", "zh_recoil::theta_of(pair[1])")
             .Define("muon1_costh", "TMath::Cos(zh_recoil::theta_of(pair[0]))")
             .Define("muon2_costh", "TMath::Cos(zh_recoil::theta_of(pair[1]))")
             .Define("acoplan",     "zh_recoil::acoplanarity(pair)")
             .Define("acolin",      "zh_recoil::acolinearity(pair)")
             .Define("dr_mu",       "zh_recoil::dr_mumu(pair)")
             .Define("cthetam",     "zh_recoil::cos_theta_miss(ReconstructedParticles)"))

    # Histograms at full preselection (post p_Z, pre m_recoil).
    results.append(df_pz.Histo1D(("m_recoil",       "", 50, 100.0, 150.0), "m_recoil"))
    # Fine-binned m_recoil at preselection (matches D01 binning).
    results.append(df_pz.Histo1D(("m_recoil_fine_presel", "", 200, 120.0, 140.0), "m_recoil"))
    results.append(df_pz.Histo1D(("m_mumu",         "", 100, 80.0, 100.0), "m_mumu"))
    results.append(df_pz.Histo1D(("p_Z",            "", 80, 0.0, 80.0),    "p_Z"))
    # Match histmaker_delphes.py BG binning exactly so D03/D04 can stack
    # the BG histograms with the signal overlay (100 × [0, 100] GeV).
    # Plotter restricts x-range to [0, 90] GeV per the D03/D04 spec.
    results.append(df_pz.Histo1D(("muon1_p",        "", 100, 0.0, 100.0),  "muon1_p"))
    results.append(df_pz.Histo1D(("muon2_p",        "", 100, 0.0, 100.0),  "muon2_p"))
    results.append(df_pz.Histo1D(("muon1_theta",    "", 100, 0.0, 3.15),   "muon1_theta"))
    results.append(df_pz.Histo1D(("muon2_theta",    "", 100, 0.0, 3.15),   "muon2_theta"))
    # cos(theta_mu) at preselection — D05/D06 use [-1, 1].
    results.append(df_pz.Histo1D(("muon1_costh",    "", 100, -1.0, 1.0),   "muon1_costh"))
    results.append(df_pz.Histo1D(("muon2_costh",    "", 100, -1.0, 1.0),   "muon2_costh"))
    results.append(df_pz.Histo1D(("theta_ll",       "", 100, 0.0, 3.15),   "theta_ll"))
    results.append(df_pz.Histo1D(("acoplanarity",   "", 100, 0.0, 3.15),   "acoplan"))
    results.append(df_pz.Histo1D(("acolinearity",   "", 100, 0.0, 3.15),   "acolin"))
    results.append(df_pz.Histo1D(("dr_mumu",        "", 100, 0.0, 6.0),    "dr_mu"))
    results.append(df_pz.Histo1D(("cos_theta_miss", "", 100, -1.0, 1.0),   "cthetam"))

    # CUT 5: m_recoil window.
    df_mr = df_pz.Filter(
        f"m_recoil > {M_REC_LO}f && m_recoil < {M_REC_HI}f",
        f"{M_REC_LO} < m_recoil < {M_REC_HI}")
    df_mr = df_mr.Define("cut5_idx", "5")
    results.append(df_mr.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut5_idx"))
    results.append(df_mr.Histo1D(("m_recoil_final", "", 50, 100.0, 150.0), "m_recoil"))

    # --- Snapshot training tree (eager) — needed for BDT scoring (D02). ---
    snapshot_branches = ROOT.std.vector("string")()
    for b in ["m_recoil", "m_mumu", "p_Z", "theta_ll",
              "muon1_p", "muon2_p", "muon1_theta", "muon2_theta",
              "acoplan", "acolin", "dr_mu", "cthetam"]:
        snapshot_branches.push_back(b)

    proc_name = dataset if isinstance(dataset, str) else getattr(dataset, "name", "process")
    snap_path = (Path(outputDir) / f"snapshot_{proc_name}.root").as_posix()
    snap_opts = ROOT.RDF.RSnapshotOptions()
    snap_opts.fLazy = False
    df_pz.Snapshot("events", snap_path, snapshot_branches, snap_opts)

    return results, weightsum
