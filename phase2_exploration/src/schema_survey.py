"""Phase 2: dump schema of the CLD signal EDM4hep file via uproot.

Records:
- Tree names + entry counts
- Branch names, dtypes, leaf shapes
- Per-collection presence checks for the FullSim collections we need
- Probe Delphes EOS sample availability for the background processes

Cross-references:
- conventions/fcc_ee.md "EDM4hep collection quick reference"
- prompt.md "PandoraPFOs (NOT ReconstructedParticles)"
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import uproot
from rich.logging import RichHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, markup=False)],
)
log = logging.getLogger("p2.schema_survey")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "phase2_exploration" / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CLD_SIGNAL_FILE = Path(
    "/eos/experiment/fcc/prod/fcc/ee/test_spring2024/240gev/ee_mumuH/CLD_o2_v08/rec/00017090/000/ee_mumuH_rec_17090_1.root"
)

# Collections we expect / need per FullSim recipe + STRATEGY.
EXPECTED_FULLSIM_COLLECTIONS = [
    "PandoraPFOs",
    "MCParticles",
    "_MCParticles_parents",
    "_MCParticles_daughters",
    "MCRecoAssociations",
    "SiTracks",
]

# Backgrounds to probe (root://eospublic.cern.ch/...).
DELPHES_PROBE_PATHS = [
    "root://eospublic.cern.ch//eos/experiment/fcc/ee/generation/DelphesEvents/winter2023/IDEA/wzp6_ee_mumu_ecm240/",
    "root://eospublic.cern.ch//eos/experiment/fcc/ee/generation/DelphesEvents/winter2023/IDEA/p8_ee_WW_ecm240/",
    "root://eospublic.cern.ch//eos/experiment/fcc/ee/generation/DelphesEvents/winter2023/IDEA/p8_ee_ZZ_ecm240/",
    "root://eospublic.cern.ch//eos/experiment/fcc/ee/generation/DelphesEvents/winter2023/IDEA/wzp6_ee_tautau_ecm240/",
]


def survey_cld_signal_file(path: Path) -> dict:
    """Open CLD signal file with uproot; dump tree structure, entry counts, branch info."""
    summary: dict[str, object] = {"path": str(path), "size_bytes": path.stat().st_size}

    log.info("Opening CLD signal file %s (%.1f GB)", path, path.stat().st_size / 1e9)
    with uproot.open(str(path)) as f:
        keys = f.keys(cycle=False)
        summary["top_level_keys"] = keys
        log.info("Top-level keys: %s", keys[:20])

        trees_info: dict[str, dict] = {}
        for k in keys:
            obj = f[k]
            if not hasattr(obj, "num_entries"):
                continue
            n = int(obj.num_entries)
            log.info("Tree '%s': %d entries", k, n)
            try:
                branches = obj.keys()
            except Exception as e:  # noqa: BLE001
                log.warning("  failed to list branches: %s", e)
                branches = []
            tree_dict: dict[str, object] = {
                "n_entries": n,
                "n_branches": len(branches),
                "branches_sample": branches[:30],
            }

            # If this is the events tree, record full schema.
            if k.split(";")[0] == "events":
                # Resolve types where possible
                branch_types = {}
                for b in branches:
                    try:
                        branch_types[b] = str(obj[b].typename)
                    except Exception:  # noqa: BLE001
                        branch_types[b] = "<unresolved>"
                tree_dict["all_branches_with_types"] = branch_types

                # Check expected collections
                present = []
                missing = []
                top_collections = sorted(
                    {b.split("/", 1)[0].split(".", 1)[0] for b in branches}
                )
                tree_dict["unique_top_collections"] = top_collections[:60]

                for col in EXPECTED_FULLSIM_COLLECTIONS:
                    # Match either bare collection or its sub-branches
                    found = any(b == col or b.startswith(col + ".") or b.startswith(col + "/") for b in branches)
                    if found:
                        present.append(col)
                    else:
                        missing.append(col)
                tree_dict["expected_collections_present"] = present
                tree_dict["expected_collections_missing"] = missing
                log.info(
                    "  expected collections — present=%d missing=%d",
                    len(present),
                    len(missing),
                )
                if missing:
                    log.warning("  MISSING: %s", missing)

            trees_info[k] = tree_dict
        summary["trees"] = trees_info

    return summary


def probe_delphes_path(uri: str, *, timeout_s: float = 30.0) -> dict:
    """Try to open the EOS directory listing or a globbed file for a Delphes process.

    EOS is xrootd; uproot.open with a globbed pattern lists files. Many
    AFS hosts don't have xrootd outbound, so this is best-effort.
    """
    info: dict[str, object] = {"uri": uri, "ok": False, "err": None, "n_files": None}
    try:
        # Use uproot iterate-style discovery via globbing the directory.
        # Fall back: try opening the directory as a file.
        # Best approach: just try a known file pattern in the dir.
        candidate = uri.rstrip("/") + "/events_000000.root"
        with uproot.open(candidate, timeout=timeout_s) as f:
            keys = f.keys(cycle=False)
            info["ok"] = True
            info["candidate"] = candidate
            info["top_level_keys"] = keys[:5]
            if "events;1" in keys or "events" in keys:
                tree = f["events"]
                info["n_entries"] = int(tree.num_entries)
                info["branches_sample"] = tree.keys()[:20]
            log.info("Delphes probe OK: %s (%d top keys)", candidate, len(keys))
    except Exception as e:  # noqa: BLE001
        info["err"] = f"{type(e).__name__}: {e}"
        log.warning("Delphes probe failed for %s — %s", uri, info["err"])
    return info


def main() -> None:
    out: dict[str, object] = {}

    # CLD signal
    if not CLD_SIGNAL_FILE.exists():
        log.error("CLD signal file does not exist: %s", CLD_SIGNAL_FILE)
        out["cld_signal"] = {"path": str(CLD_SIGNAL_FILE), "exists": False}
    else:
        out["cld_signal"] = survey_cld_signal_file(CLD_SIGNAL_FILE)

    # Delphes background probes
    log.info("Probing Delphes EOS xrootd accessibility (best-effort)")
    delphes_probes = []
    for uri in DELPHES_PROBE_PATHS:
        delphes_probes.append(probe_delphes_path(uri, timeout_s=20.0))
    out["delphes_probes"] = delphes_probes

    out_path = OUT_DIR / "schema_survey.json"
    with out_path.open("w") as fh:
        json.dump(out, fh, indent=2, default=str)
    log.info("Wrote %s", out_path)


if __name__ == "__main__":
    main()
