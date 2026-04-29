# BibTeX Validation — Phase 4a (`ANALYSIS_NOTE_4a_v1`)

- Reviewer: bibtex_validator
- Session: bibtex_validator_4a_20260428T194720Z
- Inputs:
  - `phase4_inference/4a_expected/outputs/references.bib`
  - `phase4_inference/4a_expected/outputs/ANALYSIS_NOTE_4a_v1.md`
- Tools: Read (full files), WebFetch (DOI / arXiv / INSPIRE / CrossRef API)

---

## Section 1 — Citation extraction

All `[@key]` citations found in the AN, ranked by frequency:

| # | Key in AN | Occurrences | Matching `.bib` entry? |
|---|-----------|-------------|------------------------|
| 1 | `Li2025` | 55 | yes (`@article{Li2025,...}`) |
| 2 | `FCCReport2025` | 19 | yes (`@techreport{FCCReport2025,...}`) |
| 3 | `jeyserma_FCCAnalyzer` | 4 | yes (`@misc{jeyserma_FCCAnalyzer,...}`) |
| 4 | `pyhf` | 3 | yes |
| 5 | `Benedikt2019` | 3 | yes |
| 6 | `Yan2016` | 2 | yes |
| 7 | `Whizard` | 2 | yes |
| 8 | `SELECTION` | 2 | **NO — no entry in .bib** |
| 9 | `KKMC` | 2 | yes |
| 10 | `Denner2000` | 2 | yes |
| 11 | `Cranmer2012` | 2 | yes |
| 12 | `ATLAS_BBlite` | 2 | yes |
| 13 | `An2019` | 2 | yes |
| 14 | `XGBoost` | 1 | yes |
| 15 | `STRATEGY` | 1 | **NO — no entry in .bib** |
| 16 | `Pythia8` | 1 | yes |
| 17 | `Higgsstrahlung_FCC` | 1 | yes |

**Orphan entries** (in `.bib` but never cited from AN — warning only):
`EDM4hep`, `Combine`, `FCCAnalyses`, `Delphes`.

**Missing entries** (cited in AN, no matching `.bib` entry → broken
citation, `(SELECTION?)` / `(STRATEGY?)` rendered in PDF):
`SELECTION`, `STRATEGY`. These are intra-project artifact references
(`phase1_strategy/outputs/STRATEGY.md`, `phase3_selection/outputs/SELECTION.md`)
that were written using `[@key]` syntax intended for bibliographic
citations. Either (a) add stub `@misc` / `@techreport` entries that
point to the artifacts, or (b) replace the `[@SELECTION]` / `[@STRATEGY]`
markers with plain prose ("STRATEGY §3.2", "SELECTION §5.1"). The PDF
will currently show broken-citation markers. **Cat A.**

---

## Section 2 — Per-entry verification

External-record verification (DOI via CrossRef + DOI redirect; arXiv via
arxiv.org; INSPIRE via API). Author-list match is checked verbatim.

| Key | DOI | arXiv | Title match | Year | Author match | Status |
|-----|-----|-------|-------------|------|--------------|--------|
| `Li2025` | (none) | 2512.21290 OK | OK | 2025 OK | **WRONG: bib lists "Yifan Li", arXiv first author is "Ang Li"** | **Cat A** |
| `FCCReport2025` | (none, internal) | (none) | matches `papers/ZH_mass_x_sec_Final_Report_2025.pdf` (file present) | 2025 | n/a (technical report; not externally indexed) | OK (internal companion) |
| `pyhf` | 10.21105/joss.02823 OK | (none) | OK ("pyhf: pure-Python implementation of HistFactory statistical models") | 2021 OK | Heinrich/Feickert/Stark/Cranmer OK | OK |
| `Cranmer2012` | (none) | (none) | OK ("HistFactory: A tool for creating statistical models for use with RooFit and RooStats") via CDS 1456844 | 2012 OK | Cranmer/Lewis/Moneta/Shibata/Verkerke OK | OK |
| `Yan2016` | 10.1103/PhysRevD.94.113002 OK | 1604.07524 OK | OK | 2016 OK | **WRONG: bib has "Yan, Jiayin and Watanabe, Sho and Fujii, Keisuke and Ito, Tatsuki and Suehara, Taikan and Tanabe, Tomohiko"; the actual published author list is "J. Yan, S. Watanuki, K. Fujii, A. Ishikawa, D. Jeans, J. Strube, J. Tian, H. Yamamoto" (CrossRef + arXiv + INSPIRE all agree).** First author given name is wrong (Jiayin → Jacqueline), 5 of 6 co-authors are misnamed, and 2 actual co-authors are dropped. | **Cat A** |
| `An2019` | 10.1088/1674-1137/43/4/043002 OK | 1810.09037 OK | OK ("Precision Higgs physics at the CEPC") | 2019 OK | "An, Fenfen and others" — acceptable | OK |
| `Benedikt2019` | 10.1140/epjst/e2019-900045-4 OK | (none) | Title in bib: "Future Circular Collider conceptual design report Volume 2: The lepton collider (FCC-ee)". CrossRef title: "FCC-ee: The Lepton Collider". Same paper, but stated title differs. | 2019 OK | **WRONG: bib lists Benedikt/Blondel/Janot/Mangano/Zimmermann; actual lead author per CrossRef is "A. Abada" et al. (FCC Collaboration). The five named persons are FCC editors but not the listed first authors; the keyname "Benedikt2019" is misleading.** Bibliographically the paper resolves correctly via DOI but the displayed first author will be wrong. | **Cat B** (DOI valid; metadata mismatch) |
| `Whizard` | 10.1140/epjc/s10052-011-1742-y OK | 0708.4233 OK | OK | 2011 OK | OK | OK |
| `Pythia8` | 10.21468/SciPostPhysCodeb.8 (CrossRef 404 in our probe; arXiv 2203.11601 confirms paper) | 2203.11601 OK | OK ("A comprehensive guide to the physics and usage of PYTHIA 8.3") | 2022 OK | OK | **Cat C** (DOI may be intermittently unresolvable through CrossRef API; arXiv ID validates the paper) |
| `KKMC` | **10.1016/j.cpc.2020.107714 — RESOLVES TO A DIFFERENT PAPER.** CrossRef returns title "On the delta function broadening in the Kubo–Greenwood equation" by Pavlo Bulanchuk (2021), NOT KKMC. INSPIRE has 0 hits for this DOI and 0 hits for "Jadach Skrzypek Was 2021 Comput. Phys. Commun.". | (none in bib) | **Title in bib does NOT match paper at the DOI** | 2021 (claimed) | **Authors in bib do not match the paper at the DOI** | **Cat A — fabricated/wrong DOI; entry appears to be hallucinated** |
| `Denner2000` | 10.1016/S0010-4655(03)00237-7 — **CrossRef and doi.org both return 404**. Correct DOI per INSPIRE for arXiv:hep-ph/0209330 is **10.1016/S0010-4655(03)00205-4**. | hep-ph/0209330 OK | **WRONG: bib title is "RACOONWW: A predict ion tool for W-pair production at e+ e- colliders" (note the typo "predict ion"). Actual title (INSPIRE/arXiv) is "RACOONWW1.3: A Monte Carlo program for four-fermion production at e+ e- colliders".** | Bib year=2003 (CPC publication); keyname "Denner2000" is misleading. | Authors OK | **Cat A — DOI does not resolve, title wrong** |
| `XGBoost` | 10.1145/2939672.2939785 OK | 1603.02754 OK | OK | 2016 OK | OK | OK |
| `ATLAS_BBlite` | 10.5170/CERN-2011-006.115 — **CrossRef 404; doi.org also 404.** Use of `@article` for a conference proceedings entry is a typing error (entry has both `journal` (absent) and `booktitle = "PHYSTAT 2011"`). | 1103.0354 OK | OK ("Incorporating Nuisance Parameters in Likelihoods for Multisource Spectra") | 2011 OK | Conway OK | **Cat B — wrong/non-resolving DOI; @article should be @inproceedings**. arXiv eprint validates the paper. |
| `Higgsstrahlung_FCC` | 10.1140/epjst/e2019-900045-4 OK | (none) | OK ("FCC-ee: The Lepton Collider") | 2019 OK | "Abada, A. and others" OK | **DUPLICATE: same DOI as `Benedikt2019` — both entries point to the FCC-ee CDR Vol. 2.** | **Cat B (duplicate)** |
| `Delphes` | 10.1007/JHEP02(2014)057 OK | 1307.6346 OK | OK | 2014 OK | OK | OK (orphan — never cited) |
| `EDM4hep` | 10.5281/zenodo.5879319 (not probed; Zenodo entries typically valid; orphan entry — never cited) | (none) | n/a | 2022 | n/a | OK (orphan) |
| `FCCAnalyses` | (none) URL OK; orphan | (none) | n/a | 2024 | n/a | OK (orphan) |
| `Combine` | (none) URL `https://cms-analysis.github.io/HiggsAnalysis-CombinedLimit/` OK; orphan | (none) | n/a | 2011 | n/a | OK (orphan) |
| `jeyserma_FCCAnalyzer` | (none) URL `https://github.com/jeyserma/FCCAnalyzer` OK | (none) | OK (repository exists, owner Joep Eysermans / "jeyserma") | 2024 | OK | OK |

### Formatting checks

- **Title LaTeX-math contamination:** none of the titles contain `$`,
  `\alpha`, `\mathrm`, etc. Plain text throughout. PASS.
- **No duplicate keys.** PASS.
- **Required fields:** every entry has author/title/year and at least
  one of {journal, booktitle, eprint, doi, url, howpublished}. PASS
  (modulo classification typing — see ATLAS_BBlite below).
- **Entry-type typing:**
  - `ATLAS_BBlite` is `@article` but lacks a journal field and supplies
    `booktitle = "PHYSTAT 2011"`. Should be `@inproceedings`. Cat B.
  - All other typings are reasonable.
- **Year plausibility:** all years 2011–2025; no future or pre-1900
  dates. PASS.
- **Collaboration handling:** `Combine` uses `{CMS Collaboration}` braces
  correctly. `Higgsstrahlung_FCC` uses `Abada, A. and others` (acceptable
  for a "and others" / `et al.` collaboration paper). `An2019` uses
  `An, Fenfen and others` (acceptable). PASS.

### Author-list format consistency

Entries use a single style — `Last, First and Last, First` — consistently.
PASS.

---

## Section 3 — Findings

### Category A — Must resolve (block PASS)

**A1. Two cited keys missing from references.bib (`SELECTION`, `STRATEGY`).**
The AN includes `[@SELECTION]` (twice, in §5.1 / §5.2 region of the
"Selection cross-checks" subsection) and `[@STRATEGY]` (once, in the
binding-target preamble). Neither key has a matching `.bib` entry, so
pandoc-citeproc will render `(SELECTION?)` / `(STRATEGY?)`. Either
add `@misc` stubs for the upstream artifacts (e.g.,
```
@misc{STRATEGY,
  author       = "{ZH(Zmumu) recoil analysis team}",
  title        = "Phase 1 strategy document",
  year         = "2026",
  howpublished = "Internal artifact, phase1\_strategy/outputs/STRATEGY.md"
}
@misc{SELECTION,
  author       = "{ZH(Zmumu) recoil analysis team}",
  title        = "Phase 3 selection document",
  year         = "2026",
  howpublished = "Internal artifact, phase3\_selection/outputs/SELECTION.md"
}
```
) or rewrite the three call-sites to use plain prose.

**A2. `Li2025` first author is wrong.**
Bib: `author = "Li, Yifan and ..."`. arXiv 2512.21290v2 lists the
first author as **"Ang Li"** (verified twice via arxiv.org). The bib
also reorders / re-spells subsequent authors compared to the published
list. Replace with the verbatim published list:
`author = "Li, Ang and Eysermans, Jan and Bernardi, Gregorio and
Dewyspelaere, Kevin and Selvaggi, Michele and Paus, Christoph"`.
This is the most-cited reference in the AN (55 occurrences) — wrong
authorship will be visible everywhere.

**A3. `Yan2016` author list is largely fabricated.**
Bib lists co-authors `Watanabe, Sho and Fujii, Keisuke and Ito, Tatsuki
and Suehara, Taikan and Tanabe, Tomohiko`. The actual published list
(Phys. Rev. D 94 113002, arXiv 1604.07524) is `Yan, Jacqueline and
Watanuki, Shun and Fujii, Keisuke and Ishikawa, Akimasa and Jeans,
Daniel and Strube, Jan and Tian, Junping and Yamamoto, Hitoshi`.
Five of six co-authors in the bib are wrong (Watanuki misspelled
Watanabe; Ishikawa, Jeans, Strube, Tian, Yamamoto replaced with Ito,
Suehara, Tanabe; first author given name "Jiayin" should be
"Jacqueline"). This is the canonical reference analysis cited in
Phase 1 — must be correct. Replace verbatim from CrossRef / INSPIRE.

**A4. `KKMC` DOI resolves to an unrelated paper.**
DOI `10.1016/j.cpc.2020.107714` is registered for **"On the delta
function broadening in the Kubo–Greenwood equation"** by Pavlo
Bulanchuk (2021) — verified directly through the CrossRef API. INSPIRE
returns zero hits for this DOI and zero hits for "Jadach Skrzypek Was
Comput. Phys. Commun. 2021". The KKMC entry as written looks
hallucinated: title, authors, journal, volume and DOI cannot be
co-validated against any record. Resolve by replacing with the actual
KKMC reference being used (likely `arXiv:2207.06746` (Jadach et al.,
"KKMC-hh"), or the original Jadach–Ward–Was 2000 KKMC paper
`hep-ph/9912214` → CPC 130 (2000) 260, depending on the version
deployed in the FCC-ee Whizard chain). Do not retain the current
entry. The cited material in AN §3.2 / §3.4 (radiator/ISR systematics)
must point to an actually-existing paper.

**A5. `Denner2000` DOI does not resolve and title is wrong.**
DOI `10.1016/S0010-4655(03)00237-7` returns 404 from both
doi.org and CrossRef. Correct DOI per INSPIRE for arXiv:hep-ph/0209330
is `10.1016/S0010-4655(03)00205-4`. Bib title `"RACOONWW: A predict ion
tool for W-pair production at e+ e- colliders"` (note the literal
space in "predict ion") is wrong. Actual title:
`"RACOONWW1.3: A Monte Carlo program for four-fermion production at
e+ e- colliders"`. The keyname `Denner2000` is also misleading — the
paper is published in 2003. Fix DOI, fix title, keep arXiv eprint
`hep-ph/0209330`. Optionally rename key to `Denner2003` for
consistency with the year shown.

### Category B — Should fix before PASS

**B1. `Higgsstrahlung_FCC` is a duplicate of `Benedikt2019`.**
Both entries point to DOI `10.1140/epjst/e2019-900045-4` (FCC-ee CDR
Vol. 2). Keep one. The AN cites `Benedikt2019` 3× and
`Higgsstrahlung_FCC` 1×, so the simplest resolution is to drop
`Higgsstrahlung_FCC` and replace its single citation with
`[@Benedikt2019]`. (Alternatively, keep `Higgsstrahlung_FCC` — it has
the correct first author "Abada, A." — and drop `Benedikt2019`.)

**B2. `Benedikt2019` author list disagrees with the published paper.**
DOI metadata gives the first author as "A. Abada" (FCC Collaboration);
bib lists Benedikt/Blondel/Janot/Mangano/Zimmermann. These five are
editors but not the published first authors. Either keep the keyname
but switch the author field to `"Abada, A. and others"`, or merge
into `Higgsstrahlung_FCC` (which is already correct) — see B1.

**B3. `ATLAS_BBlite` has wrong entry type and non-resolving DOI.**
- Entry type `@article` is incorrect — entry contains `booktitle =
  "PHYSTAT 2011"` and no `journal`. Use `@inproceedings`.
- DOI `10.5170/CERN-2011-006.115` returns 404 from doi.org and
  CrossRef. Drop the DOI field (the arXiv eprint `1103.0354` is
  sufficient) or replace with the correct CERN Yellow Report DOI if
  one exists.
- The keyname `ATLAS_BBlite` is also a slight misnomer (this is
  Conway 2011 PHYSTAT, not an ATLAS publication); consider renaming
  to `Conway2011` for clarity, but cosmetic.

### Category C — Suggestions (apply silently)

- **C1.** Orphan entries (`EDM4hep`, `Combine`, `FCCAnalyses`,
  `Delphes`) are present in `.bib` but never cited from
  `ANALYSIS_NOTE_4a_v1.md`. They will be retained if cited later in
  Phase 4b/4c/5; otherwise consider removing for tidiness. (Delphes
  in particular: the AN discusses Delphes simulation but never cites
  the Delphes paper — likely should be cited at first mention,
  upgrading this to Cat C-borderline-B.)
- **C2.** `FCCReport2025` is a `@techreport` whose `url` field points
  to a local path (`papers/ZH_mass_x_sec_Final_Report_2025.pdf`).
  The file exists. Consider adding a stable external URL (CDS,
  Zenodo, or FCC document server) once available so the bibliography
  is reproducible from the .bib alone.
- **C3.** `Pythia8` DOI `10.21468/SciPostPhysCodeb.8` returned 404
  from CrossRef in our probe (the SciPost native page was
  inaccessible behind Anubis). The arXiv eprint validates the paper.
  No action required, but if the DOI continues to fail at PDF
  compilation, fall back to the arXiv eprint.
- **C4.** `Denner2000` keyname does not match the publication year
  (2003). Consider `Denner2003` after fixing A5. Cosmetic.

---

## Section 4 — Verdict

**RESIDUAL — five Category A issues + three Category B issues.**

Category A items A1–A5 must be resolved before this BibTeX validation
can return CLEAN. A1 (two missing entries) breaks PDF rendering. A2
(`Li2025`) and A3 (`Yan2016`) misattribute the principal reference
analysis and the most-cited paper in the document — both have the
hallmarks of LLM hallucination (plausible-looking but verifiably
wrong authors). A4 (`KKMC`) is an outright fabricated/misplaced DOI.
A5 (`Denner2000`) has a non-resolving DOI and an incorrect title.

Category B items (B1 duplicate, B2 author mismatch, B3 entry-type
+ non-resolving DOI) are not blocking renderer correctness but mislead
the bibliography. They should be fixed in the same pass that resolves
the Category A items.

After the executor / note writer applies fixes, re-run this validator
on the updated `references.bib` to confirm CLEAN.
