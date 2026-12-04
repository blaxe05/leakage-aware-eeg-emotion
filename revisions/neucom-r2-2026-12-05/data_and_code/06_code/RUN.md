# Reproducing the analysis and figures

Run all commands from the `data_and_code` directory. The analyses are CPU-only.

## 1. Environment

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r 06_code/requirements.txt
```

## 2a. Apply the December 2026 study-selection corrections (already applied)

The shipped `03_extraction/extraction_master.csv` already contains these
corrections. Starting from the September 2026 master, run:

```bash
python 06_code/apply_selection_audit_corrections_20261205.py
```

## 2b. Reconcile study selection and regenerate the PRISMA counts

```bash
python 06_code/reconcile_study_selection.py
python 06_code/audit_study_selection_20261205.py
```

The second script writes the PRISMA 2020 counts, record-level outcomes, model
screening accuracy, and the DEPL/TD-DANN sensitivity analysis.

## 2. Recompute the frozen meta-analysis

```bash
python 06_code/recompute_statistics_after_adjudication.py
```

This reads `03_extraction/extraction_master.csv` and the independent-assessment
and adjudication inputs, then regenerates outputs under `05_meta_analysis/`.

## 3. Regenerate the figures

```bash
python 06_code/generate_nature_style_figures.py
python 06_code/generate_electrode_montage_figure.py
python 06_code/generate_publication_bias_diagnostics.py
```

Generated figures are written under `generated_figures/nature_style/`.

## 4. Regenerate the matched and protocol-branch analyses

```bash
python 06_code/generate_revision_analyses.py
```

This validates `03_extraction/matched_target_access_extraction_20261204.csv` and
regenerates the matched case-series, architecture-by-protocol, and
generalization-mechanism-by-protocol summaries under `05_meta_analysis/`. It does
not pool the descriptive contrasts because comparator access is incomplete, multiple
rows within each study are dependent, and paired covariance was unavailable.

## 5. Trace manuscript values

See `08_manuscript/manuscript_data_traceability.md`. The normalization decision
trail is `03_extraction/normalization_access_audit_20260906.csv`.

Run `python 06_code/audit_r2_evidence.py` to reproduce the paired-screening
counts and the result-verification status summary for the December revision.
