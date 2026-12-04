# Supplementary material

**Cross-Subject EEG Emotion Recognition: A Protocol-Normalized Systematic Review and Meta-Analysis of Benchmark Comparability**

This package accompanies the 5 December 2026 revision. It contains the
extraction records, analysis code, traceability records, and supplementary
figures. It retains the quantitative analysis inputs from
`neucom-r1-2026-09-06` and documents the current provenance and figure rules.

## Frozen corpus counts

| Quantity | Value | Primary source |
|---|---:|---|
| Active included studies | 397 | `data_and_code/03_extraction/extraction_master.csv` |
| Active result rows | 661 | `data_and_code/03_extraction/extraction_master.csv` |
| Meta-eligible studies | 98 | `data_and_code/03_extraction/extraction_master.csv` |
| Meta-eligible result rows | 198 | `data_and_code/03_extraction/extraction_master.csv` |

## December 2026 study-selection audit

The audit reconciled all 777 screened records with the included corpus and
produced a complete PRISMA 2020 flow. It merged five duplicate study entries and
removed two ineligible studies; no pooled estimate changed. Key files:

| File | Contents |
|---|---|
| `data_and_code/02_screening/prisma_2020_counts_20261205.json` | Figure 1 counts |
| `data_and_code/02_screening/record_outcomes_20261205.csv` | Final outcome of each screened record |
| `data_and_code/02_screening/fulltext_audit_20261205.csv` | Post-freeze full-text assessments, including the 115 eligible reports not synthesized |
| `data_and_code/02_screening/other_methods_studies_20261205.csv` | The 18 studies identified by other methods |
| `data_and_code/02_screening/model_screening_accuracy_20261205.json` | Claude Opus 4.8 screening accuracy against the adjudicated decision |
| `data_and_code/00_protocol/screening_prompt_reconstruction_20261205.md` | Reconstruction (not the original) of the screening instruction |
| `data_and_code/03_extraction/selection_audit_corrections_20261205.csv` | Corrections applied to the extraction master |
| `data_and_code/05_meta_analysis/sensitivity_unrecorded_exclusions_20261205.csv` | Sensitivity analysis for DEPL and TD-DANN |

## Contents

| Path | Contents |
|---|---|
| `data_and_code/00_protocol/` | Protocol, PICOS scope, and eligibility rules |
| `data_and_code/01_search/` | Search strings, search log, and PRISMA records |
| `data_and_code/02_screening/` | Screening, deduplication, and consensus records |
| `data_and_code/03_extraction/` | Extraction corpus and citation-to-record map |
| `data_and_code/04_quality/` | Risk rubric, ratings, and protocol evidence |
| `data_and_code/05_meta_analysis/` | Pooled estimates and statistical diagnostics |
| `data_and_code/06_code/` | Analysis and figure-generation code |
| `data_and_code/07_reviewer_audit/` | Independent assessment and consensus adjudication records |
| `data_and_code/08_manuscript/` | Number-to-source traceability and reporting checks |
| `figures/` | Supplementary SEED-IV and DEAP forest plots |

## Reproduction

1. Trace a manuscript value through
   `data_and_code/08_manuscript/manuscript_data_traceability.md`.
2. Reproduce the meta-analysis and figures by following
   `data_and_code/06_code/RUN.md`.
3. Map a cited meta-analysis report to its extraction record with
   `data_and_code/03_extraction/meta_eligible_reference_audit_20260705.csv`.

An independent human reviewer assessed all 777 title and abstract records.
Independent extraction review covered the initial meta-analysis candidate rows.
See `data_and_code/02_screening/paired_screening_decisions.csv` for the paired
screening decisions and `data_and_code/08_manuscript/r2_evidence_audit.json` for
coverage, agreement, and the retrospective project-pass miss rate.

`Full text accessed; result verification incomplete` means that the record
documents full-text access and a remaining table or figure verification gap.
The 90 rows with this status contribute to the qualitative evidence map.
Their result values are excluded from pooling and the descriptive accuracy
plots. Legacy statuses remain in the provenance field. Three records
removed after adjudication are listed in
`data_and_code/03_extraction/excluded_from_active_analysis_20260704.csv`.

`CHECKSUMS.sha256` records the SHA-256 hash of every supplementary file other than
the checksum file itself.
