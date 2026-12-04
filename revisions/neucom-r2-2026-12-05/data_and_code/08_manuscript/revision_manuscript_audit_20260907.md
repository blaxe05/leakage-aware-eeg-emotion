# Revision Manuscript Audit

Generated 7 September 2026 by `06_code/audit_revision_manuscript.py`.

**Status:** PASS (81/81 checks passed)

- Bibliography entries: 129
- Unique citation/nocitation keys: 129
- Missing citation keys: 0
- Duplicate bibliography keys: 0
- Unused bibliography entries: 0

## Check Results

| Status | Check | Expected | Observed | Source |
|---|---|---|---|---|
| PASS | Duplicate bibliography keys | [] | [] | `source/manuscript_refs.bib` |
| PASS | Citation keys absent from bibliography | [] | [] | `source/manuscript.tex + manuscript_refs.bib` |
| PASS | Bibliography entries not cited or nocited | [] | [] | `source/manuscript.tex + manuscript_refs.bib` |
| PASS | Active included studies | 404 | 404 | `03_extraction/extraction_master.csv` |
| PASS | Active result rows | 672 | 672 | `03_extraction/extraction_master.csv` |
| PASS | Meta-eligible studies | 98 | 98 | `03_extraction/extraction_master.csv` |
| PASS | Meta-eligible result rows | 198 | 198 | `03_extraction/extraction_master.csv` |
| PASS | Unique records screened | 777 | 777 | `02_screening/screening_consensus_after_adjudication_20260704.csv` |
| PASS | Screening exclusions | 130 | 130 | `02_screening/screening_consensus_after_adjudication_20260704.csv` |
| PASS | Reports assessed or sought | 647 | 647 | `02_screening/screening_consensus_after_adjudication_20260704.csv` |
| PASS | Active papers represented in risk sheet | 404 | 404 | `04_quality/risk_of_bias_scoring.csv` |
| PASS | High quality-band papers | 21 | 21 | `04_quality/risk_of_bias_scoring.csv` |
| PASS | Moderate quality-band papers | 224 | 224 | `04_quality/risk_of_bias_scoring.csv` |
| PASS | Low quality-band papers | 156 | 156 | `04_quality/risk_of_bias_scoring.csv` |
| PASS | Not-scored active papers | 3 | 3 | `04_quality/risk_of_bias_scoring.csv` |
| PASS | Fatal-flag papers | 4 | 4 | `04_quality/risk_of_bias_scoring.csv` |
| PASS | Table 4 SEED qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 SEED-IV qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 SEED-V qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 SEED-VII qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 DEAP qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 DREAMER qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 MAHNOB-HCI qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 AMIGOS qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 FACED qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 MPED qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 4 GAMEEMO qualitative/meta count | True | True | `05_meta_analysis/dataset_included_counts.csv` |
| PASS | Table 7 SEED method rows | 14 | 14 | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 few-shot/target-label / graph/GNN | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 few-shot/target-label / other deep | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 few-shot/target-label / unspecified/hybrid | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 inductive/no-target / classical/shallow | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 inductive/no-target / graph/GNN | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 inductive/no-target / other deep | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 inductive/no-target / transformer/attention | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 inductive/no-target / unspecified/hybrid | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 transductive-UDA / CNN/RNN/state-space | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 transductive-UDA / classical/shallow | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 transductive-UDA / graph/GNN | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 transductive-UDA / other deep | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 transductive-UDA / transformer/attention | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 7 transductive-UDA / unspecified/hybrid | True | True | `05_meta_analysis/method_family_by_protocol.csv` |
| PASS | Table 8 poolable strata count | 13 | 13 | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 DEAP \| arousal (binary) / inductive/no-target | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 DEAP \| arousal (binary) / transductive-UDA | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 DEAP \| binary / transductive-UDA | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 DEAP \| valence (binary) / transductive-UDA | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 DREAMER \| arousal (binary) / inductive/no-target | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 DREAMER \| valence (binary) / inductive/no-target | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 SEED \| 3-class / inductive/no-target | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 SEED \| 3-class / transductive-UDA | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 SEED \| 3-class / few-shot/target-label | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 SEED-IV \| 4-class / inductive/no-target | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 SEED-IV \| 4-class / transductive-UDA | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 SEED-IV \| 4-class / few-shot/target-label | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 8 SEED-V \| 5-class / inductive/no-target | [] | [] | `05_meta_analysis/meta_results.csv` |
| PASS | Table 9 eligible matched contrasts | 7 | 7 | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Table 9 EEG-0070 / Session 1 | [] | [] | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Table 9 EEG-0070 / Session 2 | [] | [] | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Table 9 EEG-0070 / Session 3 | [] | [] | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Table 9 EEG-0257 / Dataset task | [] | [] | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Table 9 EEG-0257 / Dataset task | [] | [] | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Table 9 EEG-0257 / Dataset task | [] | [] | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Table 9 EEG-0257 / Dataset task | [] | [] | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Matched contrasts favoring target adaptation | 7 | 7 | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Matched difference minimum | 1.62 | 1.62 | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Matched difference maximum | 9.76 | 9.76 | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Matched contrast median | 7.78 | 7.78 | `05_meta_analysis/matched_target_access_contrasts.csv` |
| PASS | Matched study-mean minimum | 5.96 | 5.96 | `05_meta_analysis/matched_target_access_study_summary.csv` |
| PASS | Matched study-mean maximum | 6.66 | 6.66 | `05_meta_analysis/matched_target_access_study_summary.csv` |
| PASS | Headline pool SEED \| 3-class / inductive/no-target | (26, 85.96) | (26, 85.96) | `05_meta_analysis/meta_results.csv` |
| PASS | Headline pool SEED \| 3-class / transductive-UDA | (56, 89.07) | (56, 89.07) | `05_meta_analysis/meta_results.csv` |
| PASS | Headline pool SEED-IV \| 4-class / inductive/no-target | (12, 75.13) | (12, 75.13) | `05_meta_analysis/meta_results.csv` |
| PASS | Headline pool SEED-IV \| 4-class / transductive-UDA | (39, 75.38) | (39, 75.38) | `05_meta_analysis/meta_results.csv` |
| PASS | Cross-study SEED transductive-inductive difference | 3.11 | 3.11 | `05_meta_analysis/meta_results.csv` |
| PASS | Cross-study SEED-IV transductive-inductive difference | 0.25 | 0.25 | `05_meta_analysis/meta_results.csv` |
| PASS | Transductive SEED year slope | (1.067, 0.409, 56) | (1.067, 0.409, 56) | `05_meta_analysis/moderator_analysis.csv` |
| PASS | Egger diagnostic SEED / inductive/no-target | (20, 0.0209) | (20, 0.0209) | `05_meta_analysis/publication_bias_diagnostics.csv` |
| PASS | Egger diagnostic SEED / transductive-UDA | (42, 0.0069) | (42, 0.0069) | `05_meta_analysis/publication_bias_diagnostics.csv` |
| PASS | Egger diagnostic SEED-IV / transductive-UDA | (31, 0.6381) | (31, 0.6381) | `05_meta_analysis/publication_bias_diagnostics.csv` |
| PASS | Figure 2 source/generated SHA-256 | 031ca479317c76f72706b054cd63ea4e5dc36cafe6d0d6b1412ccd06684efa0a | 031ca479317c76f72706b054cd63ea4e5dc36cafe6d0d6b1412ccd06684efa0a | `source/figures + generated_figures/nature_style` |
