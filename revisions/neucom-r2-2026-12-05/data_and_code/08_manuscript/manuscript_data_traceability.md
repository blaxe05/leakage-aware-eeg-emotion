# Manuscript Data Traceability Map

Updated 4 December 2026. Pooled values use the same numerical inputs as the
earlier analysis. The extraction log distinguishes full-text access from
verification of individual results.

## Corpus and PRISMA Counts

| Reported item | Value | Source | Reproduction rule |
|---|---:|---|---|
| Raw database records | 1,664 | `../01_search/search_log.csv` | Sum IEEE Xplore, Web of Science, Scopus, and PubMed records |
| Duplicates removed | 887 | `../05_meta_analysis/statistics_summary_20260704.json` | `raw_database_records - unique_records_screened` |
| Unique records screened | 777 | `../02_screening/screening_consensus_after_adjudication_20260704.csv` | Count rows |
| Screening exclusions | 130 | Same screening file | Count `final_decision == exclude` |
| Reports sought for retrieval | 647 | Same screening file | Count `include-candidate` plus `unclear-needs-fulltext` |
| Advanced records linked to included studies | 375 | `../02_screening/study_selection_linkage.csv` | Join on unique DOI after the December 2026 metadata corrections |
| Title/abstract exclusions included after full-text check / other-methods studies | 4 / 18 | `../02_screening/prisma_2020_counts_20261205.json` | `06_code/audit_study_selection_20261205.py` |
| Reports not retrieved / assessed / excluded / eligible not synthesized | 132 / 515 / 25 / 115 | `../02_screening/fulltext_audit_20261205.csv`; PRISMA counts JSON | `06_code/audit_study_selection_20261205.py` |
| Active included studies | 397 | `../03_extraction/extraction_master.csv` | Unique `paper_id` where `include_narrative == yes` |
| Active result rows | 661 | Same extraction file | Rows where `include_narrative == yes` |
| Meta-eligible studies | 98 | Same extraction file | Unique `paper_id` where `include_meta == yes` |
| Meta-eligible result rows | 198 | Same extraction file | Rows where `include_meta == yes` |
| Dropped active-analysis records | 3 | `../03_extraction/excluded_from_active_analysis_20260704.csv` | Count exclusion-log rows |
| Independent screening coverage | 777/777 | `../02_screening/paired_screening_decisions.csv` | Count nonblank independent decisions |
| Model false negatives among consensus-retained records | 49/647 (7.6%) | Same paired screening file; `../02_screening/model_screening_accuracy_20261205.json` | Count model-excluded records with either retained consensus category |
| Model sensitivity / specificity / binary kappa | 92.4% / 56.9% / 0.50 | `../02_screening/model_screening_accuracy_20261205.json` | 2x2 table against adjudicated decision |
| Included database studies missed by the model alone | 15/379 (4.0%) | Same JSON | Studies whose every linked record the model excluded |
| Sensitivity analysis, DEPL and TD-DANN reinstated | SEED 89.08; SEED-IV 75.42; DEAP arousal 67.98; DEAP valence 69.54 | `../05_meta_analysis/sensitivity_unrecorded_exclusions_20261205.csv` | `06_code/audit_study_selection_20261205.py` |
| Full text accessed, incomplete result verification | 90 rows from 86 papers | Extraction master and `r2_evidence_audit.json` | Count rows and distinct paper IDs with that status |
| Incomplete result checks with a standalone numeric value | 10 rows | Same extraction file | Count standalone numbers in that group |

## Risk and Reporting Counts

| Reported item | Value | Source | Reproduction rule |
|---|---:|---|---|
| Active risk-sheet papers | 397 | `../04_quality/risk_of_bias_scoring.csv`; extraction master | Join active `paper_id` values to the risk sheet |
| Risk-scored active papers | 394 | Same files | Exclude `quality_band == not-scored` |
| High quality band | 21 | Same files | Active-paper count where `quality_band == High` |
| Moderate quality band | 220 | Same files | Active-paper count where `quality_band == Moderate` |
| Low quality band | 153 | Same files | Active-paper count where `quality_band == Low` |
| Not scored | 3 | Same files | Active-paper count where `quality_band == not-scored` |
| Fatal flags | 3 | Same files | Active-paper count where `fatal_flag == yes`; contained within Low |

## Current Manuscript Tables

| Item | Data or evidence source |
|---|---|
| Table 1, prior reviews/resources | Bibliographic records in the submitted bibliography and the cited primary texts; this is contextual, not pooled evidence |
| Table 2, operational target-access taxonomy | `../00_protocol/protocol_taxonomy.md`, `../00_protocol/revision_protocol_amendment_20260906.md`, and `../03_extraction/normalization_access_audit_20260906.csv` |
| Table 3, evidence-use taxonomy | `../00_protocol/leakage_taxonomy.md`, `../04_quality/quality_scoring_rubric.md`, and extraction evidence-use fields |
| Table 4, dataset landscape | Counts: `../05_meta_analysis/dataset_included_counts.csv`; properties: extraction fields `dataset`, `n_subjects`, `n_channels`, and `label_scheme`, checked against the cited dataset papers |
| Table 5, competing explanations | Narrative synthesis of extraction fields and reporting/risk rubric; no pooled numerical claim |
| Table 6, protocol-audit examples | `../04_quality/protocol_audit_evidence.md`, extraction master, and cited full-text locations |
| Table 7, method-architecture evidence within target-access branches | `../05_meta_analysis/method_family_by_protocol.csv`, generated from `../03_extraction/extraction_master.csv` by `../06_code/generate_revision_analyses.py` |
| Table 8, pooled strata | `../05_meta_analysis/meta_results.csv` and `../05_meta_analysis/meta_diagnostics.csv` |
| Table 9, same-backbone ablations | `../03_extraction/matched_target_access_extraction_20261204.csv` and `../05_meta_analysis/matched_target_access_contrasts.csv`; case-series values linked to primary-paper tables |
| Table 10, moderator diagnostics | `../05_meta_analysis/moderator_analysis.csv`, `../05_meta_analysis/moderator_diagnostics.csv`, and the matched summary above |

Table 8 fields are `task`, `stratum`, `k`, `DL_mean`, `DL_ci_lo`, `DL_ci_hi`,
`HK_ci_lo`, `HK_ci_hi`, `I2`, `tau2`, `LOO_lo`, `LOO_hi`, and `maturity`.
Prediction intervals and Cochran-Q diagnostics are in
`../05_meta_analysis/meta_diagnostics.csv`.

## Current Manuscript Figures

| Item | Data source and reproduction |
|---|---|
| Figure 1, study selection and corpus linkage | Screening summary and linkage JSON plus `../06_code/generate_prisma_flow.py`; detailed rules in `../01_search/prisma_flow.md` |
| Figure 2A, dataset coverage | `../05_meta_analysis/dataset_included_counts.csv`; per-dataset unique-paper counts are non-additive |
| Figure 2B, SEED period/protocol cells | Active primary accuracy rows with standalone numeric values, excluding incomplete result checks. Group by publication period and target-access stratum and report median and row count |
| Figure 2C, pooled strata | `../05_meta_analysis/meta_results.csv`, retaining poolable maturity rows |
| Figure 2D, separate contract-specific pools | `../05_meta_analysis/meta_results.csv`; display independently pooled estimates under each contract for the same dataset and task |
| Figure 3, electrode families | `../03_extraction/dataset_electrode_source_verification_20260628.csv` and `../06_code/generate_electrode_montage_figure.py` |
| Figure 4, target-access ladder | Taxonomic visualization from `../00_protocol/protocol_taxonomy.md`; it carries category definitions, not empirical estimates |
| Figure 5, performance versus risk | Active primary accuracy or F1 rows with standalone numeric values, excluding incomplete result checks. Group by extraction risk rating using `../06_code/generate_nature_style_figures.py` |
| Figure 6, funnel diagnostics | `../05_meta_analysis/publication_bias_diagnostics.csv` and `../06_code/generate_publication_bias_diagnostics.py` |
| Figure 7, SEED forest | `../05_meta_analysis/meta_results.csv`, active meta-eligible extraction rows, and `../06_code/generate_nature_style_figures.py` |
| Supplementary SEED-IV/DEAP forests | Same sources and generator as Figure 7 |

The analysis script `../06_code/generate_revision_analyses.py`
regenerates the matched case-series checks and architecture/mechanism matrices.
Other analysis and figure scripts are in `../06_code/`; run the commands in
`../06_code/RUN.md` to regenerate the statistical outputs and figure assets.

## Revision-Specific Analyses

| Reported item | Value | Source | Reproduction rule |
|---|---:|---|---|
| Descriptive ablation reports | 3 | `../03_extraction/matched_target_access_extraction_20261204.csv` | Unique `paper_id` |
| Reported within-study task/session contrasts | 9 | Same file | Count rows |
| Strict no-target comparator reports | 0 | Same file and December amendment | Require confirmation across preprocessing, training, and model selection |
| Difference range | 1.62--9.76 pp | Same file | Minimum and maximum `difference_pp` |
| Contrast median | 6.24 pp | Same file | Median `difference_pp`; descriptive because rows are dependent |
| Study-level mean-difference range | 4.70--6.66 pp | `../05_meta_analysis/matched_target_access_study_summary.csv` | Mean within each paper, then range across three papers |
| Pooled matched effect | Not estimated | December amendment and summary JSON | Comparator target-data boundary incomplete, dependent contrasts, and no paired covariance |

The normalized audit file records six explicitly recoverable normalization cases.
It confirms that EEG-0020 remains in the transductive stratum and EEG-0050 remains
narrative-only; therefore the audit changes taxonomy wording but not the submitted
inductive or transductive pooled estimates.

## Adjudication and Exclusion Trail

`EEG-0041` and `EEG-0096` were removed from active analysis after review. The
duplicate `EEG-0104` (STRAViT SSRN preprint) was removed in favor of published
record `EEG-0350`. The exclusion log is
`../03_extraction/excluded_from_active_analysis_20260704.csv`.

Consensus screening decisions are in
`../02_screening/screening_consensus_after_adjudication_20260704.csv`. Applied
meta-row decisions are in
`../07_reviewer_audit/adjudicator_meta_decisions_applied_20260704.csv`. These files
record the final decision and reason without using informal reviewer labels.
