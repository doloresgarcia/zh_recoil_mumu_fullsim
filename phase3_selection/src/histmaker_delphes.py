"""Phase 3: histmaker for Delphes winter-2023 IDEA backgrounds.

Implements the Delphes recipe (Muon#0.index pre-built side-collection +
ReconstructedParticles) per `conventions/fcc_ee.md` "Collection aliasing".
[D1] specifies all backgrounds run on Delphes; [A1] documents the lack
of CLD background samples.

This file is run via:
    source /cvmfs/sw.hsf.org/key4hep/setup.sh
    cd phase3_selection/src
    fccanalysis run histmaker_delphes.py

Smoke mode: P3_SMOKE=1 fccanalysis run histmaker_delphes.py
            (fraction reduced to 5e-4 per process for fast iteration).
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

# N_gen counts (FCC report Tbl 2 / procDict):
#   WW   : 3.7e8   (xs 16.4 pb, dominates total events but BG yield << signal after cuts)
#   ZZ   : 5.6e7   (xs 1.4 pb)
#   mumu : 5.3e7   (xs 5.3 pb, dominant BG by xs in [86,96])
#   tt   : 5.2e7   (xs 4.7 pb)
#   gaga : 3.4e7   (xs 1.6 pb)
#   eZ   : 6e6     (xs 0.1 pb each)
# Pure I/O bottleneck — at full statistics, > 100M events would take hours. The
# Asimov fit at Phase 4a depends on the WEIGHTED yield (xs*L) not the raw N_gen,
# so a Poisson stat noise ~1/sqrt(N_proc) on each per-process BDT-region template
# is what we manage. We choose fractions to keep N_proc per process in the
# 1e5–1e6 range — > 1000 events per BDT-region template (~3-bin × m_recoil),
# so the Phase 4a stat noise on the templates is < 3% per bin (acceptable
# given the 1% per-process Gaussian norm prior).
_smoke = os.environ.get("P3_SMOKE", "0") == "1"
_smoke_frac = 5e-4  # ~hundreds of events per process for the smoke run

if _smoke:
    _fracs = {p: _smoke_frac for p in [
        "p8_ee_WW_ecm240", "p8_ee_ZZ_ecm240", "wzp6_ee_mumu_ecm240",
        "wzp6_ee_tautau_ecm240", "wzp6_egamma_eZ_Zmumu_ecm240",
        "wzp6_gammae_eZ_Zmumu_ecm240", "wzp6_gaga_mumu_60_ecm240",
    ]}
else:
    _fracs = {
        # WW: only ~50k events make preselection at full L; fraction=0.005
        # gives 1.87M events to process and keeps the WW preselection
        # template at ~250 events. Phase 4a 1% norm prior absorbs the
        # remaining stat noise.
        "p8_ee_WW_ecm240":              0.005,
        # ZZ: fraction 0.02 → 1.1M events to process, ~1.5k events at preselection.
        "p8_ee_ZZ_ecm240":              0.02,
        # Z/gamma*: dominant BG; fraction 0.02 → 1.1M events.
        "wzp6_ee_mumu_ecm240":          0.02,
        # tau-tau: fraction 0.02.
        "wzp6_ee_tautau_ecm240":        0.02,
        # gaga: fraction 0.02.
        "wzp6_gaga_mumu_60_ecm240":     0.02,
        # eZ rare: small samples; full statistics.
        "wzp6_egamma_eZ_Zmumu_ecm240":  1.0,
        "wzp6_gammae_eZ_Zmumu_ecm240":  1.0,
    }

processList = {p: {"fraction": f} for p, f in _fracs.items()}
print("[histmaker_delphes]", "SMOKE" if _smoke else "FULL", "fractions:", _fracs)

nCPUS     = 8
doScale   = True
intLumi   = 1.08e7  # pb^-1 ([D5] = 10.8 ab^-1)
outputDir = str(REPO_ROOT / "phase3_selection" / "outputs" / "histmaker_delphes")
Path(outputDir).mkdir(parents=True, exist_ok=True)

# --- Constants (cited; mirrored from histmaker_cld.py) ---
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
    """Per-event physics graph for Delphes-IDEA backgrounds.

    Differences vs CLD branch:
      - No unBoostCrossingAngle (Delphes is lab-frame already).
      - Muons via the Muon#0.index side-collection (Delphes pre-builds
        an isolated muon index list).
      - cos_theta_miss is computed from ReconstructedParticles (diagnostic only [D6]).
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

    # --- N-1 histogram for the m_mumu cut (Phase-3 fixer iter1, A1) ---
    # `m_mumu_n1`: filled on df_pair (post OS-pair, pre m_mumu and pre p_Z).
    # Range [60, 120] GeV exposes the Z peak and non-Z contamination
    # outside the [86, 96] GeV window.
    results.append(df_pair.Histo1D(
        ("m_mumu_n1", "", 120, 60.0, 120.0), "m_mumu"))

    # CUT 3: m_ll window [86, 96].
    df_mll = df_pair.Filter(
        f"m_mumu > {M_LL_LO}f && m_mumu < {M_LL_HI}f", "86 < m_mumu < 96")
    df_mll = df_mll.Define("cut3_idx", "3")
    results.append(df_mll.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut3_idx"))

    # --- N-1 histogram for the p_Z cut (Phase-3 fixer iter1, A1) ---
    # `p_Z_n1`: filled on df_mll (post m_mumu, pre p_Z). [0, 100] GeV
    # exposes the signal kinematic edge ~51 GeV and the high-p_Z
    # Z/gamma* tail that the [20, 70] GeV cut rejects.
    results.append(df_mll.Histo1D(
        ("p_Z_n1", "", 100, 0.0, 100.0), "p_Z"))

    # CUT 4: p_Z window [20, 70].
    df_pz = df_mll.Filter(
        f"p_Z > {P_Z_LO}f && p_Z < {P_Z_HI}f", "20 < p_Z < 70")
    df_pz = df_pz.Define("cut4_idx", "4")
    results.append(df_pz.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut4_idx"))

    df_pz = (df_pz
             .Define("muon1_p",     "zh_recoil::p_of(pair[0])")
             .Define("muon2_p",     "zh_recoil::p_of(pair[1])")
             .Define("muon1_theta", "zh_recoil::theta_of(pair[0])")
             .Define("muon2_theta", "zh_recoil::theta_of(pair[1])")
             .Define("acoplan",     "zh_recoil::acoplanarity(pair)")
             .Define("acolin",      "zh_recoil::acolinearity(pair)")
             .Define("dr_mu",       "zh_recoil::dr_mumu(pair)")
             .Define("cthetam",     "zh_recoil::cos_theta_miss(ReconstructedParticles)"))

    # Histograms at full preselection. `m_recoil_n1` mirrors `m_recoil`
    # (genuinely N-1 for the m_recoil cut) under a distinct name so P09c
    # can read it explicitly — see fixer iter1 finding A1.
    results.append(df_pz.Histo1D(("m_recoil",       "", 50, 100.0, 150.0), "m_recoil"))
    results.append(df_pz.Histo1D(("m_recoil_n1",    "", 50, 100.0, 150.0), "m_recoil"))
    results.append(df_pz.Histo1D(("m_mumu",         "", 100, 80.0, 100.0), "m_mumu"))
    results.append(df_pz.Histo1D(("p_Z",            "", 80, 0.0, 80.0),    "p_Z"))
    results.append(df_pz.Histo1D(("muon1_p",        "", 100, 0.0, 100.0),  "muon1_p"))
    results.append(df_pz.Histo1D(("muon2_p",        "", 100, 0.0, 100.0),  "muon2_p"))
    results.append(df_pz.Histo1D(("muon1_theta",    "", 100, 0.0, 3.15),   "muon1_theta"))
    results.append(df_pz.Histo1D(("muon2_theta",    "", 100, 0.0, 3.15),   "muon2_theta"))
    results.append(df_pz.Histo1D(("theta_ll",       "", 100, 0.0, 3.15),   "theta_ll"))
    results.append(df_pz.Histo1D(("acoplanarity",   "", 100, 0.0, 3.15),   "acoplan"))
    results.append(df_pz.Histo1D(("acolinearity",   "", 100, 0.0, 3.15),   "acolin"))
    results.append(df_pz.Histo1D(("dr_mumu",        "", 100, 0.0, 6.0),    "dr_mu"))
    results.append(df_pz.Histo1D(("cos_theta_miss", "", 100, -1.0, 1.0),   "cthetam"))

    # CUT 5: m_recoil window — final cut (Approach A baseline).
    df_mr = df_pz.Filter(
        f"m_recoil > {M_REC_LO}f && m_recoil < {M_REC_HI}f",
        f"{M_REC_LO} < m_recoil < {M_REC_HI}")
    df_mr = df_mr.Define("cut5_idx", "5")
    results.append(df_mr.Histo1D(("cutflow", "", 8, 0.0, 8.0), "cut5_idx"))
    results.append(df_mr.Histo1D(("m_recoil_final", "", 50, 100.0, 150.0), "m_recoil"))

    # --- Snapshot training tree (eager) ---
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
