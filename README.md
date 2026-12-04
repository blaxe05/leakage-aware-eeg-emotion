# Cross-Subject EEG Emotion Recognition

Reproducibility package for the paper:

> **Cross-Subject EEG Emotion Recognition: A Protocol-Normalized Systematic Review and Meta-Analysis of Benchmark Comparability**
> Muhamad Hafiz Abd Latif and Nur Syahirah Roslan.
> *Neurocomputing* (revised manuscript), 2026.

This repository releases the full, auditable evidence base and analysis code behind the review: the
extraction corpus, the risk-of-bias sheet, the protocol-audit evidence, the meta-analysis inputs and
code, the figure-generation code, the search strings and PRISMA records, the blinded reviewer and
consensus-adjudication logs, the citation-to-record map, the reporting checklist, and a
data-traceability map. Its purpose is to let anyone **reproduce every number in the paper from the raw
files**.

No raw human-participant EEG data are redistributed. All quantitative synthesis uses published
aggregate results or publicly released benchmark descriptions.

## Headline corpus (frozen snapshot)

| Quantity | Value |
|---|---:|
| Active included studies (full-text verified) | 397 (404 before the December 2026 audit) |
| Extracted result rows | 661 (672 before the December 2026 audit) |
| Meta-eligible studies | 98 |
| Meta-eligible result rows | 198 |
| Public benchmarks covered | 11 |

## Revision 2 package (5 December 2026)

The complete Revision 2 supplementary package is in
[`revisions/neucom-r2-2026-12-05/`](revisions/neucom-r2-2026-12-05/) and is attached to the
release `neucom-r2-2026-12-05`. It adds a study-selection audit with a complete PRISMA 2020 flow
(both database and other-methods columns), the accuracy of the language-model screening pass against
independent human screening, a clearly labeled reconstruction of the screening instruction, and a
sensitivity analysis for two studies removed without a recorded reason. The audit merged five
duplicate study entries and removed two ineligible studies; **no pooled estimate changed**.
The 140 reports that had been retrieved but not assessed before the July 2026 extraction freeze were
assessed in December 2026 (model-assisted, reviewed by the first author): 25 were excluded and 115 met
the criteria but were not extracted or synthesized; they are listed in
`data_and_code/02_screening/fulltext_audit_20261205.csv` within that folder. Run the
package from `revisions/neucom-r2-2026-12-05/data_and_code/` following its `06_code/RUN.md`.
The SHA-256 values in its `CHECKSUMS.sha256` refer to the files in the release asset
`05_Supplementary_Data_and_Code.zip`; Git may normalize line endings in the repository copy.
The top-level folders below hold the September 2026 (Revision 1) snapshot.

## Repository layout

The folders follow the systematic-review pipeline in order.

| Path | Contents |
|---|---|
| `01_protocol/` | Review protocol, PICOS scope, inclusion/exclusion criteria (I1–I5, E1–E7) |
| `02_search/` | Boolean search strings per database, PRISMA flow record, raw search log |
| `03_screening/` | Title/abstract screening decisions, deduplication notes, and the blinded reviewer + consensus screening sheets (`reviewer_screening_777_records/`) |
| `04_extraction/` | 63-field extraction corpus (`extraction_master.csv`), extraction schema, citation-to-record map, active-exclusion log, and the blinded reviewer meta-extraction sheets (`reviewer_meta_extraction_review/`) |
| `06_quality/` | Risk-of-bias sheet, 12-item scoring rubric, protocol-audit evidence, quality summary |
| `07_meta_analysis/` | Pooled results, diagnostics, moderator analyses, publication-bias diagnostics, per-dataset counts, statistics summary, and the analysis plan |
| `scripts/` | Meta-analysis and figure-generation code |
| `10_figures_nature_style/` | Generated figures (PNG + PDF) |
| `09_manuscript/` | Data-traceability map and the minimum reporting checklist |

The revision-specific additions are dated `20260906`. They comprise the protocol amendment,
same-model target-access case-series extraction, normalization-access audit, architecture and
generalization-mechanism summaries within target-access branches, and a manifest linking each
derived output to its source and script.

**Naming note:** in file and column names the prefix `reviewer_` denotes the independent reviewer and
`adjudicator_` denotes the consensus adjudicator.

## Reproduce the analysis

Run everything from the repository root.

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1. Recompute the meta-analysis from the frozen extraction sheet.
#    Regenerates every file in 07_meta_analysis/ and prints the Revision 1 corpus counts
#    (404 studies, 672 rows, 98 meta-eligible, 198 meta rows). For Revision 2 (397 studies,
#    661 rows; same 98 meta-eligible studies and 198 rows), run the package in
#    revisions/neucom-r2-2026-12-05/ as described in its data_and_code/06_code/RUN.md.
python scripts/recompute_statistics_after_adjudication.py

# 2. Regenerate the figures.
python scripts/generate_nature_style_figures.py          # main figures (PRISMA, forest, landscape, ...)
python scripts/generate_publication_bias_diagnostics.py  # funnel plots

# 3. Regenerate the matched and branch-specific revision summaries.
#    This analysis is CPU-only and requires no deep-learning framework.
python scripts/generate_reviewer_revision_analyses.py
```

The scripts read only the CSV/JSON files in this repository and write back into `07_meta_analysis/`
and `10_figures_nature_style/`. `recompute_statistics_after_adjudication.py` is idempotent.

## Trace any number in the paper

`09_manuscript/manuscript_data_traceability.md` lists, for every reported count and pooled value, its
source file and the exact reproduction rule (e.g. "count unique `paper_id` where `include_meta == yes`").
To map a manuscript citation to its extraction record, use
`04_extraction/meta_eligible_reference_audit_20260705.csv` (paper id, citation key, DOI, title).
The within-study target-access case series is sourced from
`04_extraction/matched_target_access_extraction_20260906.csv`; its generated outputs are in
`07_meta_analysis/matched_target_access_*.{csv,json}`. The normalization decision trail is in
`04_extraction/normalization_access_audit_20260906.csv`.

## Provenance

The repository preserves the independent audit and consensus-adjudication records used to finalize
screening and extraction (`03_screening/`, `04_extraction/reviewer_meta_extraction_review/`). Three
records were removed from active analysis
(`04_extraction/excluded_from_active_analysis_20260704.csv`): EEG-0041 and EEG-0096, and the duplicate
EEG-0104 (a preprint superseded by its published version, EEG-0350). The December 2026 audit found no
recorded eligibility reason for removing EEG-0041 and EEG-0096; they remain outside the primary
analysis, and a sensitivity analysis reinstating them is in
`revisions/neucom-r2-2026-12-05/data_and_code/05_meta_analysis/sensitivity_unrecorded_exclusions_20261205.csv`.

## Citation

See `CITATION.cff`. Please cite the paper; the volume/issue/pages/DOI will be added on acceptance.
The Revision 2 package is tagged and released as `neucom-r2-2026-12-05`; the Revision 1 snapshot is
tagged `neucom-r1-2026-09-06`.

## License

- **Code** (`scripts/`): MIT — see `LICENSE`.
- **Data and documentation** (all other files): CC BY 4.0.

## Contact

Muhamad Hafiz Abd Latif (corresponding author) — ORCID [0000-0002-9246-1028](https://orcid.org/0000-0002-9246-1028)
Nur Syahirah Roslan — ORCID [0000-0002-6371-1067](https://orcid.org/0000-0002-6371-1067)
