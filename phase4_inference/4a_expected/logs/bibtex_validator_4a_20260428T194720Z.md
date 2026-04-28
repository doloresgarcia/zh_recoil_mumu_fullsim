# bibtex_validator session log — 4a_20260428T194720Z

## Inputs read (Read tool, full files)
- `agents/bibtex_validator.md` (agent definition / checklist)
- `phase4_inference/4a_expected/outputs/references.bib` (210 lines, 19 entries)
- `phase4_inference/4a_expected/outputs/ANALYSIS_NOTE_4a_v1.md`

## Citation extraction
- 17 unique `[@key]` markers in AN
- 19 entries in `.bib`
- Two AN keys missing from `.bib`: `SELECTION`, `STRATEGY` (intra-project artifacts)
- Four orphan entries in `.bib`: `EDM4hep`, `Combine`, `FCCAnalyses`, `Delphes`

## External validations performed (WebFetch)

### arXiv
- 2512.21290 (Li2025) — exists; first author "Ang Li" (bib: "Yifan Li") — MISMATCH
- 1604.07524 (Yan2016) — exists; authors verified — bib author list largely WRONG
- 1810.09037 (An2019) — exists; matches
- 0708.4233 (Whizard) — exists; matches
- 2203.11601 (Pythia8) — exists; matches
- 1603.02754 (XGBoost) — exists; matches
- 1103.0354 (ATLAS_BBlite / Conway 2011) — exists; matches
- 1307.6346 (Delphes) — exists; matches
- hep-ph/0209330 (Denner) — exists; title "RACOONWW1.3: A Monte Carlo program for four fermion production at e+ e- colliders" — bib title WRONG ("RACOONWW: A predict ion tool ...")

### CrossRef API
- 10.21105/joss.02823 (pyhf) — title/authors/year match
- 10.1103/PhysRevD.94.113002 (Yan2016) — title matches; authors match arXiv (bib WRONG)
- 10.1088/1674-1137/43/4/043002 (An2019) — title matches
- 10.1140/epjst/e2019-900045-4 (Benedikt2019, Higgsstrahlung_FCC) — title "FCC-ee: The Lepton Collider"; first author "A. Abada" (bib's Benedikt2019 has wrong author list) — also DUPLICATE between two entries
- 10.1140/epjc/s10052-011-1742-y (Whizard) — matches
- 10.1145/2939672.2939785 (XGBoost) — matches
- 10.1007/JHEP02(2014)057 (Delphes) — matches
- **10.1016/j.cpc.2020.107714 (KKMC) — RESOLVES TO "On the delta function broadening in the Kubo-Greenwood equation" by Pavlo Bulanchuk (2021)** — RED FLAG, hallucinated DOI
- **10.1016/S0010-4655(03)00237-7 (Denner2000) — 404** — wrong DOI; correct is 10.1016/S0010-4655(03)00205-4
- **10.5170/CERN-2011-006.115 (ATLAS_BBlite) — 404** — non-resolving DOI
- 10.21468/SciPostPhysCodeb.8 (Pythia8) — 404 in CrossRef probe (SciPost paywall); arXiv validates the paper

### INSPIRE-HEP
- arxiv:hep-ph/0209330 → DOI 10.1016/S0010-4655(03)00205-4 (Denner et al., RACOONWW1.3)
- DOI 10.1016/j.cpc.2020.107714 → 0 hits (confirms KKMC entry uses wrong DOI)
- "Jadach Skrzypek Was Comput. Phys. Commun. 2020 OR 2021" → 0 hits

### Local
- `papers/ZH_mass_x_sec_Final_Report_2025.pdf` — present, matches `FCCReport2025` entry
- `papers/2512.21290v2.pdf` — present, matches `Li2025` arXiv ID

### GitHub
- jeyserma/FCCAnalyzer — exists, owner Joep Eysermans

## Findings counts
- Cat A: 5 (missing `SELECTION`/`STRATEGY` keys; Li2025 author; Yan2016 author list; KKMC fabricated DOI; Denner2000 wrong DOI + wrong title)
- Cat B: 3 (Higgsstrahlung_FCC duplicate of Benedikt2019; Benedikt2019 author mismatch; ATLAS_BBlite wrong entry type + 404 DOI)
- Cat C: 4 (orphans; FCCReport2025 local URL; Pythia8 DOI flaky; Denner keyname year mismatch)

## Verdict
RESIDUAL — must rerun after executor applies fixes.

## Output written
- `phase4_inference/4a_expected/review/validation/BIBTEX_VALIDATION.md`
