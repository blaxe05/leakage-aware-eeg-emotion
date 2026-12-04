"""Reproduce the screening and result-verification counts reported in R2."""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXTRACTION = ROOT / "03_extraction" / "extraction_master.csv"
SCREENING = ROOT / "02_screening"
PAIRS = SCREENING / "paired_screening_decisions.csv"
STATUS = "Full text accessed; result verification incomplete"
MSHCL_STATUS = "verified-from-full-text-table (SEED mean and SD checked in Table III)"


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def prepare(initial_path):
    initial = read_rows(initial_path)
    consensus = read_rows(SCREENING / "screening_consensus_after_adjudication_20260704.csv")
    paired = []
    for project, human in zip(initial, consensus, strict=True):
        if (project["doi"], project["title"]) != (human["doi"], human["title"]):
            raise ValueError(f"Unmatched screening record {human['record_id']}")
        decision = project["decision"]
        paired.append({
            "record_id": human["record_id"],
            "project_decision": decision,
            "project_decision_mapped": "include-candidate" if decision == "known-in-corpus" else decision,
            "independent_reviewer_decision": human["reviewer_decision"],
            "consensus_decision": human["final_decision"],
        })
    write_rows(PAIRS, paired)

    rows = read_rows(EXTRACTION)
    pending = [row for row in rows if row["verification_status"].startswith("PARTIAL - pending visual")]
    if len(pending) != 90 or any(
        row["include_meta"] != "no" or row["include_narrative"] != "yes"
        or "full-text read directly" not in row["source_checked"]
        for row in pending
    ):
        raise ValueError("The input does not match the original 90-row verification group.")
    for row in pending:
        old_status = row["verification_status"]
        row["verification_status"] = STATUS
        row["source_checked"] += f"; legacy result-verification status: {old_status}"

    pooled_mshcl, = [
        row for row in rows
        if (row["paper_id"], row["dataset_name"], row["include_meta"]) == ("EEG-0089", "SEED", "yes")
    ]
    if (pooled_mshcl["result_mean"], pooled_mshcl["result_sd"]) != ("89.3", "4.4"):
        raise ValueError("MSHCL extraction differs from the source check.")
    pooled_mshcl["verification_status"] = MSHCL_STATUS
    pooled_mshcl["source_checked"] += (
        "; 2026-12-04: Chang et al., Table III and Sec. V-B, p. 1725, "
        "confirm SEED 3-class accuracy 89.3% and SD 4.4%; Sec. IV describes LOSO."
    )
    write_rows(EXTRACTION, rows)


def audit():
    pairs = read_rows(PAIRS)
    agreement = sum(p["project_decision_mapped"] == p["independent_reviewer_decision"] for p in pairs)
    project = Counter(p["project_decision_mapped"] for p in pairs)
    human = Counter(p["independent_reviewer_decision"] for p in pairs)
    n = len(pairs)
    chance = sum(project[label] * human[label] for label in project.keys() | human.keys()) / n**2
    consensus = Counter((p["project_decision_mapped"], p["consensus_decision"]) for p in pairs)
    misses = consensus["exclude", "include-candidate"] + consensus["exclude", "unclear-needs-fulltext"]
    retained = sum(count for (_, decision), count in consensus.items() if decision != "exclude")
    rows = read_rows(EXTRACTION)
    partial = [row for row in rows if row["verification_status"] == STATUS]
    summary = {
        "screened": n,
        "independent_human_decisions": sum(bool(p["independent_reviewer_decision"].strip()) for p in pairs),
        "agreement": agreement,
        "kappa": round((agreement / n - chance) / (1 - chance), 6),
        "consensus_retained": retained,
        "initial_exclusions_among_retained": misses,
        "project_pass_miss_percent": round(100 * misses / retained, 4),
        "project_by_consensus": [
            {"project_decision": initial, "consensus_decision": final, "count": count}
            for (initial, final), count in sorted(consensus.items())
        ],
        "full_text_accessed_result_verification_incomplete_rows": len(partial),
        "distinct_papers_with_incomplete_result_checks": len({row["paper_id"] for row in partial}),
        "incomplete_rows_with_standalone_numeric_value": sum(
            bool(re.fullmatch(r"\d+(?:\.\d+)?\s*%?", row["result_mean"].strip())) for row in partial
        ),
        "meta_eligible_rows_with_incomplete_result_checks": sum(row["include_meta"] == "yes" for row in partial),
    }
    assert (n, summary["independent_human_decisions"], agreement, retained, misses) == (777, 777, 634, 647, 49)
    assert round(summary["kappa"], 3) == 0.432
    assert (len(partial), summary["distinct_papers_with_incomplete_result_checks"]) == (90, 86)
    assert summary["incomplete_rows_with_standalone_numeric_value"] == 10
    assert summary["meta_eligible_rows_with_incomplete_result_checks"] == 0
    (ROOT / "08_manuscript" / "r2_evidence_audit.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-from-original-screening", type=Path, help="One-time preparation from the original project decision file")
    args = parser.parse_args()
    if args.prepare_from_original_screening:
        prepare(args.prepare_from_original_screening)
    audit()
