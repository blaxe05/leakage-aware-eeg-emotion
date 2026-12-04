"""Apply the December 2026 study-selection audit corrections to the extraction master.

The corrections remove duplicate study entries and two studies that fail the
eligibility criteria, and repair bibliographic metadata. No result value of a
retained row is changed, and no meta-eligible row is added or removed, so the
pooled estimates in 05_meta_analysis/ are unchanged (verified by re-running
recompute_statistics_after_adjudication.py and diffing meta_results.csv).

Run from the data_and_code directory:
    python 06_code/apply_selection_audit_corrections_20261205.py
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "03_extraction" / "extraction_master.csv"
LOG = ROOT / "03_extraction" / "selection_audit_corrections_20261205.csv"

# Duplicate entries of the same paper: drop the duplicate, keep the retained ID.
DUPLICATES = {
    "EEG-0219": "EEG-0008",  # BiHDM; retained rows verified against the source (85.40/7.53 SEED)
    "EEG-0148": "EEG-0047",  # Imtiaz & Khan, Comput. Biol. Med. (identical values)
    "EEG-0095": "EEG-0173",  # SS-EMERGE (identical values; full-text-verified row retained)
    "EEG-0111": "EEG-0347",  # SECT (identical values; full-text-verified row retained)
}
# MECAM: EEG-0118 carried the DEAP row, EEG-0317 the SEED row of the same paper.
REASSIGN = {"EEG-0118": "EEG-0317"}

# Studies removed because they fail the eligibility criteria.
INELIGIBLE = {
    "EEG-0356": "E1 subject-dependent only (title and full text report subject-dependent evaluation; fails I2)",
    "EEG-0282": "I5 protocol not classifiable from the report (subject separation not described)",
}

# Bibliographic metadata repairs (no result fields are touched).
METADATA = {
    "EEG-0144": {"doi": "10.1016/j.asoc.2020.106954"},
    "EEG-0117": {"doi": "10.1007/s42452-026-08583-4", "url": "https://doi.org/10.1007/s42452-026-08583-4",
                 "venue": "Discover Applied Sciences"},
    "EEG-0206": {
        "authors": "Zeyu Ma",
        "year": "2026",
        "title": "Emotion recognition based on the temporal patterns of electroencephalogram signals and electrodermal response signals using the TRANSFORMER network",
        "venue": "Frontiers in Neuroscience 20:1835552",
        "doi": "10.3389/fnins.2026.1835552",
        "url": "https://doi.org/10.3389/fnins.2026.1835552",
    },
    # Preprints whose peer-reviewed versions are the database records.
    "EEG-0161": {"venue": "Biomedical Signal Processing and Control (2025); values extracted from arXiv 2408.10235v2",
                 "doi": "10.1016/j.bspc.2024.107337", "url": "https://doi.org/10.1016/j.bspc.2024.107337"},
    "EEG-0377": {"venue": "Knowledge-Based Systems (2023)",
                 "doi": "10.1016/j.knosys.2023.111011", "url": "https://doi.org/10.1016/j.knosys.2023.111011"},
    "EEG-0443": {"venue": "Neurocomputing (2025)",
                 "doi": "10.1016/j.neucom.2025.131715", "url": "https://doi.org/10.1016/j.neucom.2025.131715"},
    "EEG-0369": {"venue": "Neurocomputing 658:131767 (2025)",
                 "doi": "10.1016/j.neucom.2025.131767", "url": "https://doi.org/10.1016/j.neucom.2025.131767"},
}
NOTE = {
    "EEG-0206": "Dec-2026 audit: title/author metadata corrected to the database record; EEG+GSR fusion, four discrete classes.",
    "EEG-0161": "Dec-2026 audit: cited as the peer-reviewed version; values extracted from the preprint.",
    "EEG-0369": "Dec-2026 audit: cited as the peer-reviewed version; values extracted from the preprint.",
    "EEG-0377": "Dec-2026 audit: cited as the peer-reviewed version.",
    "EEG-0443": "Dec-2026 audit: cited as the peer-reviewed version.",
}


def main() -> None:
    with MASTER.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fields = reader.fieldnames
        rows = list(reader)

    keep_meta = {r["paper_id"]: r for r in rows if r["paper_id"] in REASSIGN.values()}
    log, out = [], []
    for row in rows:
        pid = row["paper_id"]
        if pid in DUPLICATES:
            assert row["include_meta"].strip().lower() != "yes", pid
            log.append({"paper_id": pid, "dataset": row["dataset_name"], "action": "dropped duplicate row",
                        "detail": f"duplicate of {DUPLICATES[pid]}"})
            continue
        if pid in INELIGIBLE:
            assert row["include_meta"].strip().lower() != "yes", pid
            log.append({"paper_id": pid, "dataset": row["dataset_name"], "action": "removed (ineligible)",
                        "detail": INELIGIBLE[pid]})
            continue
        if pid in REASSIGN:
            target = keep_meta[REASSIGN[pid]]
            for col in ("paper_id", "authors", "year", "title", "venue", "doi", "url"):
                row[col] = target[col]
            log.append({"paper_id": pid, "dataset": row["dataset_name"], "action": "row reassigned",
                        "detail": f"merged into {REASSIGN[pid]} (same paper)"})
        if pid in METADATA:
            changed = []
            for col, value in METADATA[pid].items():
                if row[col] != value:
                    changed.append(f"{col}: {row[col]} -> {value}")
                    row[col] = value
            if pid in NOTE and NOTE[pid] not in (row.get("ambiguity_notes") or ""):
                row["ambiguity_notes"] = ((row.get("ambiguity_notes") or "") + "; " + NOTE[pid]).strip("; ")
            if changed:
                log.append({"paper_id": pid, "dataset": row["dataset_name"], "action": "metadata corrected",
                            "detail": " | ".join(changed)})
        out.append(row)

    with MASTER.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out)
    with LOG.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["paper_id", "dataset", "action", "detail"])
        writer.writeheader()
        writer.writerows(log)
    active = {r["paper_id"] for r in out if r["include_narrative"] == "yes"}
    rows_active = sum(r["include_narrative"] == "yes" for r in out)
    print(f"rows {len(rows)} -> {len(out)}; active studies {len(active)}; active rows {rows_active}")


if __name__ == "__main__":
    main()
