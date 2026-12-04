"""Link retained database records to the qualitative corpus where evidence permits."""

import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    with (ROOT / relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def normalize(title):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", title).casefold())


def doi(row):
    value = row.get("doi", "").strip().lower().replace("\\_", "_")
    return value if re.fullmatch(r"10\.\d{4,9}/\S+", value) else ""


def link(row, candidates):
    direct = [candidate_id for candidate_id, candidate in candidates.items() if doi(row) and doi(row) == doi(candidate)]
    if len(direct) == 1:
        return direct[0], "DOI"

    title = normalize(row["title"])
    if len(title) < 45:
        return "", ""
    same_title = []
    for candidate_id, candidate in candidates.items():
        if doi(row) and doi(candidate) and doi(row) != doi(candidate):
            continue
        other = normalize(candidate["title"])
        if title == other or (len(row["title"].strip()) >= 95 and other.startswith(title)):
            same_title.append(candidate_id)
    return (same_title[0], "unique normalized title or export prefix") if len(same_title) == 1 else ("", "")


def write(relative, records):
    with (ROOT / relative).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


screening = read("02_screening/screening_consensus_after_adjudication_20260704.csv")
extraction = read("03_extraction/extraction_master.csv")
active = {row["paper_id"]: row for row in extraction if row["include_narrative"] == "yes"}
results = []
matched = defaultdict(set)
for row in screening:
    paper, basis = link(row, active)
    decision = row["final_decision"]
    if paper:
        matched[decision].add(paper)
    results.append({
        "record_id": row["record_id"],
        "doi": row["doi"],
        "title": row["title"],
        "title_abstract_consensus_decision": decision,
        "title_abstract_consensus_reason": row["final_notes"],
        "included_paper_id": paper,
        "link_basis": basis,
    })

retained = [row for row in results if row["title_abstract_consensus_decision"] != "exclude"]
through_retained = set.union(*(ids for status, ids in matched.items() if status != "exclude"))
through_excluded_only = matched["exclude"] - through_retained
abstract_pending = [row for row in extraction if row["include_narrative"] == "yes" and row["verification_status"] == "abstract-verified-fulltext-pending"]
assert all(row["include_meta"] == "no" for row in abstract_pending)
abstract_ids = sorted({row["paper_id"] for row in abstract_pending})
summary = {
    "screening_stage_counts": dict(Counter(row["final_decision"] for row in screening)),
    "records_advanced_after_screening": len(retained),
    "advanced_records_linked_to_active_corpus": sum(bool(row["included_paper_id"]) for row in retained),
    "active_studies_linked_to_advanced_records": len(through_retained),
    "advanced_records_without_included_link": sum(not row["included_paper_id"] for row in retained),
    "active_studies_linked_only_to_excluded_screening_records": sorted(through_excluded_only),
    "active_studies_without_any_screening_link": sorted(set(active) - through_retained - through_excluded_only),
    "narrative_rows_explicitly_abstract_verified_fulltext_pending": len(abstract_pending),
    "narrative_studies_explicitly_abstract_verified_fulltext_pending": abstract_ids,
    "retrieval_and_full_text_exclusion_totals": None,
}
write("02_screening/study_selection_linkage.csv", results)
(ROOT / "02_screening/study_selection_linkage_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=2))
