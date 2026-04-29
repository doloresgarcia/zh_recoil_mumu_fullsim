"""Phase 3: histmaker for the CLD `_o2_v08` ZH signal sample.

Implements the full-sim object recipe (PandoraPFOs + sel_type(13) +
unBoostCrossingAngle(+0.015) per [D2]) and emits per-process histograms
plus a flat training-tree snapshot for the BDT.

This file is run via:
    source /cvmfs/sw.hsf.org/key4hep/setup.sh
    cd phase3_selection/src
    fccanalysis run histmaker_cld.py

Smoke mode: P3_SMOKE=1 fccanalysis run histmaker_cld.py
            (1 file × 1000 events, fast iteration).

Selection chain (from STRATEGY §6.1, paper §4.1, prompt.md pitfalls):
  1. unBoostCrossingAngle on PandoraPFOs and MCParticles, alpha = +0.015 [D2]
  2. sel_type(|PDG|==13) on the boosted PFOs
  3. sel_p > 20 GeV
  4. chi^2 best OS pair (A=0.6, B=0.4; m_Z=91.2, m_H=125; H->mumu veto |m_ll-125|<3)
  5. Sort the chosen pair by |p| descending [D3] -- pitfall #2 fix
  6. 86 < m_mumu < 96 GeV
  7. 20 < p_Z < 70 GeV
  8. (final cut for cutflow only) 120 < m_recoil < 140 GeV

cos(theta_miss) is computed for diagnostics; NOT used as a cut/BDT input [D6].
"""

from __future__ import annotations

import os
from pathlib import Path

import ROOT  # noqa: F401  (FCCAnalyses requires ROOT to be importable)

# --- Resolve absolute paths relative to this file ---
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent

# Custom C++ helpers (project-local).
includePaths = [str(HERE / "zh_recoil_helpers.h")]

# --- Sample inventory ---
# Per Phase 1 STRATEGY §4.1 Tbl, Phase 2 EXPLORATION §2.2.
CLD_INPUT_DIR = "/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/000/"
SIGNAL_PROCESS = "wzp6_ee_mumuH_ecm240"

# FCCAnalyses requires procDict for cross-section + N normalization.
# We ship a custom one for the CLD signal alone.
procDict = str(HERE / "procDict_cld_signal.json")

# Locate input files. Each file has 1000 entries.
def _list_cld_files(input_dir: str) -> list[str]:
    p = Path(input_dir)
    if not p.is_dir():
        return []
    return sorted(str(x) for x in p.glob("ee_mumuH_rec_17090_*.root"))


_all_files = _list_cld_files(CLD_INPUT_DIR)
_smoke = os.environ.get("P3_SMOKE", "0") == "1"
if _smoke:
    _files = _all_files[:1]  # 1 file × 1000 events for smoke
else:
    _files = _all_files
print(f"[histmaker_cld] {'SMOKE' if _smoke else 'FULL'}: {len(_files)} files (of {len(_all_files)} on EOS)")

# FCCAnalyses scans `inputDir/<process>/...`. We provide a sibling
# directory `cld_inputs/` that contains a symlink
# `wzp6_ee_mumuH_ecm240 -> CLD_INPUT_DIR` so the per-process pattern works.
inputDir = str(HERE / "cld_inputs")

processList = {
    SIGNAL_PROCESS: {
        "fraction": 0.01 if _smoke else 1.0,
    },
}

# Output configuration.
nCPUS     = 8
doScale   = True
intLumi   = 1.08e7  # pb^-1 ([D5] = 10.8 ab^-1)
outputDir = str(REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_cld")
Path(outputDir).mkdir(parents=True, exist_ok=True)

# --- Constants (cited; see STRATEGY §2.3) ---
SQRT_S = 240.0
M_Z = 91.2     # paper §4.1, used in chi^2 selection only
M_H = 125.0    # paper §4.1
ALPHA_BOOST = 0.015  # half crossing angle, rad
H_MUMU_VETO = 3.0    # GeV (paper §4.1)

# Pair chi^2 coefficients (paper Eq. 4.1)
CHI2_A = 0.6
CHI2_B = 0.4

# Preselection
P_MIN_MUON = 20.0  # GeV
M_LL_LO, M_LL_HI = 86.0, 96.0
P_Z_LO, P_Z_HI = 20.0, 70.0

# Final cut window (Approach A baseline, cutflow diagnostic)
M_REC_LO, M_REC_HI = 120.0, 140.0


def build_graph(df, dataset):
    """Per-event physics graph for CLD full-sim ZH signal."""
    results = []
    df = df.Define("weight", "1.0")
    weightsum = df.Sum("weight")

    # 1. Crossing-angle un-boost on PFOs and MC ([D2]; positive sign).
    df = df.Define(
        "PFOs_boosted",
        f"zh_recoil::unboost_crossing_angle(PandoraPFOs, {ALPHA_BOOST}f)",
    )

    # 2. Muon selection: |PDG|==13 then p > 20 GeV (paper §4.1).
    df = df.Define(
        "muons_pdg",
        "zh_recoil::sel_muons_by_pdg(PFOs_boosted)",
    )
    df = df.Define(
        "muons",
        f"zh_recoil::sel_p(muons_pdg, {P_MIN_MUON}f)",
    )
    df = df.Define("n_muons", "(int) muons.size()")

    # n_muons (post p>20 GeV) — for D07 multiplicity comparison.
    results.append(df.Histo1D(("n_muons_all", "", 11, -0.5, 10.5), "n_muons"))

    # Inclusive cutflow counter (cf0).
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
    # Sort the chosen pair by |p| descending — [D3] / pitfall #2.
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

    # --- N-1 histograms (Phase-3 fixer iter1, finding A1) ---
    # `m_mumu_n1`: filled on df_pair (post OS-pair, pre m_mumu and pre p_Z).
    # This is the "all cuts except m_mumu" distribution: the cuts already
    # applied are n_muons>=2 and the chi^2 OS pair selection; the m_mumu
    # cut and the p_Z cut have NOT been applied. Because m_mumu and p_Z
    # are correlated, this is "N - 2" rather than strict "N - 1", but it
    # is the cleanest way to motivate the m_mumu window without the
    # cosmetically-tighter "p_Z applied first" choice. The window [60, 120]
    # GeV reveals the Z peak and any non-Z background contamination.
    results.append(df_pair.Histo1D(
        ("m_mumu_n1", "", 120, 60.0, 120.0), "m_mumu"))

    # CUT 3: m_ll window [86, 96].
    df_mll = df_pair.Filter(
        f"m_mumu > {M_LL_LO}f && m_mumu < {M_LL_HI}f",
        "86 < m_mumu < 96",
    )
    df_mll = df_mll.Define("cut3_idx", "3")
    results.append(df_mll.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut3_idx"))

    # `p_Z_n1`: filled on df_mll (post m_mumu, pre p_Z). All cuts except
    # the p_Z window have been applied; the [0, 100] GeV range exposes
    # the kinematic edge at ~51 GeV (signal) and the high-p_Z Z/gamma*
    # tail that the [20, 70] GeV cut rejects.
    results.append(df_mll.Histo1D(
        ("p_Z_n1", "", 100, 0.0, 100.0), "p_Z"))

    # CUT 4: p_Z window [20, 70].
    df_pz = df_mll.Filter(
        f"p_Z > {P_Z_LO}f && p_Z < {P_Z_HI}f",
        "20 < p_Z < 70",
    )
    df_pz = df_pz.Define("cut4_idx", "4")
    results.append(df_pz.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut4_idx"))

    # Per-muon variables (post p-sort).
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
             .Define("cthetam",     "zh_recoil::cos_theta_miss(PFOs_boosted)"))

    # --- Histograms at full preselection (post p_Z, pre m_recoil) ---
    # `m_recoil` is the standard preselection histogram used for P01.
    # `m_recoil_n1` is the corresponding N-1 histogram for the m_recoil cut
    # (binning identical to `m_recoil`, but emitted under a distinct name
    # so P09c's caption can reference it as the explicit N-1 plot — see
    # fixer iter1 finding A1).
    results.append(df_pz.Histo1D(("m_recoil",       "", 50, 100.0, 150.0), "m_recoil"))
    results.append(df_pz.Histo1D(("m_recoil_n1",    "", 50, 100.0, 150.0), "m_recoil"))
    # Fine-binned m_recoil at preselection (matches D02 binning).
    results.append(df_pz.Histo1D(("m_recoil_fine_presel", "", 200, 120.0, 140.0), "m_recoil"))
    results.append(df_pz.Histo1D(("m_mumu",         "", 100, 80.0, 100.0), "m_mumu"))
    results.append(df_pz.Histo1D(("p_Z",            "", 80, 0.0, 80.0),    "p_Z"))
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

    # CUT 5: m_recoil window — final cut (Approach A baseline).
    df_mr = df_pz.Filter(
        f"m_recoil > {M_REC_LO}f && m_recoil < {M_REC_HI}f",
        f"{M_REC_LO} < m_recoil < {M_REC_HI}",
    )
    df_mr = df_mr.Define("cut5_idx", "5")
    results.append(df_mr.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut5_idx"))
    results.append(df_mr.Histo1D(("m_recoil_final", "", 50, 100.0, 150.0), "m_recoil"))

    # --- Snapshot training tree (BDT inputs + diagnostic vars) ---
    # Snapshot is triggered eagerly (fLazy=False) so the snapshot file is
    # written *before* the driver loops over `results` (which expects only
    # RResultPtr<TH1*>). The snapshot fires here, then immediately discarded
    # — its output ROOT file at `outputDir/snapshot_<process>.root` carries
    # the BDT input training tree for downstream Python.
    snapshot_branches = ROOT.std.vector("string")()
    for b in ["m_recoil", "m_mumu", "p_Z", "theta_ll",
              "muon1_p", "muon2_p", "muon1_theta", "muon2_theta",
              "acoplan", "acolin", "dr_mu", "cthetam"]:
        snapshot_branches.push_back(b)

    proc_name = dataset if isinstance(dataset, str) else getattr(dataset, "name", "process")
    snap_path = (Path(outputDir) / f"snapshot_{proc_name}.root").as_posix()
    snap_opts = ROOT.RDF.RSnapshotOptions()
    snap_opts.fLazy = False  # trigger now
    df_pz.Snapshot("events", snap_path, snapshot_branches, snap_opts)

    return results, weightsum
