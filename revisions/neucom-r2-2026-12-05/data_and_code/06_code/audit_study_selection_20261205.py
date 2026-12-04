"""Study-selection audit for the December 2026 revision.

Produces, from archived inputs only:
  02_screening/prisma_2020_counts_20261205.json   PRISMA 2020 flow counts (both columns)
  02_screening/record_outcomes_20261205.csv       final outcome for each of the 777 screened records
  02_screening/model_screening_accuracy_20261205.json
      accuracy of the unedited Claude Opus 4.8 title/abstract decisions against the
      adjudicated consensus, at record level and at included-study level
  05_meta_analysis/sensitivity_unrecorded_exclusions_20261205.csv
      effect of reinstating the two studies removed without a recorded eligibility reason

Run after reconcile_study_selection.py, from the data_and_code directory:
    python 06_code/audit_study_selection_20261205.py
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "06_code"))
from recompute_statistics_after_adjudication import dl_pool, prep_meta_data  # noqa: E402

S = ROOT / "02_screening"
DATABASE_COUNTS = {"IEEE Xplore": 251, "Web of Science": 656, "Scopus": 616, "PubMed": 141}
DUPLICATES_REMOVED = 887


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def kappa(a: np.ndarray, b: np.ndarray) -> float:
    po = float(np.mean(a == b))
    pe = float(np.mean(a) * np.mean(b) + (1 - np.mean(a)) * (1 - np.mean(b)))
    return (po - pe) / (1 - pe)


def two_by_two(index: np.ndarray, reference: np.ndarray) -> dict:
    tp = int(np.sum(index & reference)); fn = int(np.sum(~index & reference))
    fp = int(np.sum(index & ~reference)); tn = int(np.sum(~index & ~reference))
    return {
        "true_advance": tp, "false_exclude": fn, "false_advance": fp, "true_exclude": tn,
        "false_negative_rate": fn / (tp + fn), "sensitivity": tp / (tp + fn),
        "specificity": tn / (tn + fp), "ppv": tp / (tp + fp), "npv": tn / (tn + fn),
        "accuracy": (tp + tn) / len(index), "cohen_kappa_binary": kappa(index, reference),
    }


def main() -> None:
    pairs = read(S / "paired_screening_decisions.csv")
    linkage = read(S / "study_selection_linkage.csv")
    audit = read(S / "fulltext_audit_20261205.csv")
    other = read(S / "other_methods_studies_20261205.csv")
    master = read(ROOT / "03_extraction" / "extraction_master.csv")
    active = set(master.loc[master.include_narrative.eq("yes"), "paper_id"])
    meta = set(master.loc[master.include_meta.eq("yes"), "paper_id"])

    df = pairs.merge(linkage[["record_id", "included_paper_id"]], on="record_id", how="left")
    assert len(df) == 777
    advanced = df.consensus_decision.ne("exclude")
    linked = df.included_paper_id.ne("")
    unlinked_adv = set(df.loc[advanced & ~linked, "record_id"])
    assert unlinked_adv == set(audit.record_id), "full-text audit must cover every unlinked advanced record"

    # ---------- PRISMA 2020 counts ----------
    not_retrieved = audit[audit.retrieval.eq("not retrieved")]
    retrieved = audit[audit.retrieval.eq("retrieved")]
    excluded_ft = retrieved[retrieved.fulltext_decision.eq("excluded")]
    eligible_ns = retrieved[retrieved.fulltext_decision.eq("eligible (not synthesized)")]
    included_db = df.loc[advanced & linked, "included_paper_id"]
    reinstated = df.loc[~advanced & linked, "included_paper_id"]
    db_studies = set(included_db) | set(reinstated)
    other_ids = set(other.paper_id)
    assert db_studies.isdisjoint(other_ids)
    assert db_studies | other_ids == active, (sorted(active - db_studies - other_ids), sorted((db_studies | other_ids) - active))
    prisma = {
        "databases": DATABASE_COUNTS,
        "records_identified": sum(DATABASE_COUNTS.values()),
        "duplicates_removed": DUPLICATES_REMOVED,
        "records_screened": len(df),
        "records_excluded_title_abstract": int((~advanced).sum()),
        "title_abstract_exclusions_reinstated_at_full_text": sorted(reinstated),
        "reports_sought": int(advanced.sum()),
        "reports_not_retrieved": len(not_retrieved),
        "reports_not_retrieved_reasons": dict(Counter(
            "stored file was a different paper" if n.startswith("stored PDF") else n for n in not_retrieved.note)),
        "reports_assessed": int(advanced.sum()) - len(not_retrieved),
        "reports_assessed_before_freeze_and_included": int(included_db.size),
        "reports_assessed_in_post_freeze_audit": len(retrieved),
        "reports_excluded_full_text": len(excluded_ft),
        "reports_excluded_reasons": dict(Counter(excluded_ft.reason_code)),
        "eligible_reports_not_synthesized": len(eligible_ns),
        "studies_from_databases": len(db_studies),
        "other_methods_studies": len(other_ids),
        "other_methods_sources": dict(Counter(other.source_category)),
        "other_methods_abstract_only": int(other.fulltext_status.str.startswith("abstract").sum()),
        "studies_included_qualitative": len(active),
        "result_rows_qualitative": int(master.include_narrative.eq("yes").sum()),
        "studies_meta_eligible": len(meta),
        "rows_meta_eligible": int(master.include_meta.eq("yes").sum()),
    }
    assert prisma["records_identified"] - DUPLICATES_REMOVED == prisma["records_screened"]
    assert (prisma["reports_assessed"] == prisma["reports_assessed_before_freeze_and_included"]
            + prisma["reports_excluded_full_text"] + prisma["eligible_reports_not_synthesized"])
    (S / "prisma_2020_counts_20261205.json").write_text(json.dumps(prisma, indent=2) + "\n", encoding="utf-8")

    # ---------- per-record outcomes ----------
    a = audit.set_index("record_id")
    outcome = []
    for _, r in df.iterrows():
        if r.included_paper_id:
            status = "included" if r.consensus_decision != "exclude" else "excluded at title/abstract; included after full-text check"
        elif r.consensus_decision == "exclude":
            status = "excluded at title/abstract"
        else:
            x = a.loc[r.record_id]
            status = ("not retrieved" if x.retrieval == "not retrieved" else
                      f"post-freeze audit: {x.fulltext_decision}" + (f" ({x.reason_code})" if x.reason_code else ""))
        outcome.append({"record_id": r.record_id, "model_decision": r.project_decision,
                        "independent_reviewer_decision": r.independent_reviewer_decision,
                        "consensus_decision": r.consensus_decision,
                        "included_paper_id": r.included_paper_id, "final_outcome": status})
    pd.DataFrame(outcome).to_csv(S / "record_outcomes_20261205.csv", index=False)

    # ---------- model screening accuracy ----------
    model = df.project_decision_mapped.ne("exclude").to_numpy()
    human = df.independent_reviewer_decision.ne("exclude").to_numpy()
    ref = advanced.to_numpy()
    by_study = df[linked].groupby("included_paper_id").agg(
        model=("project_decision_mapped", lambda s: s.ne("exclude").any()),
        human=("independent_reviewer_decision", lambda s: s.ne("exclude").any()),
        consensus=("consensus_decision", lambda s: s.ne("exclude").any()))
    missed = by_study[~by_study.model]
    acc = {
        "model": "Claude Opus 4.8 (Anthropic); title/abstract decisions archived unedited",
        "reference_standard": "adjudicated title/abstract consensus (advance = include-candidate or unclear)",
        "verification_set": "all 777 deduplicated records, independently double-screened by a human reviewer blinded to the model decision",
        "manual_review": {
            "title_abstract_records_human_screened": f"{len(df)}/{len(df)}",
            "records_adjudicated": int(df.project_decision_mapped.ne(df.independent_reviewer_decision).sum()),
            "extraction_rows_independently_reviewed": "202/202 initial meta-analysis candidate rows",
        },
        "record_level_model": two_by_two(model, ref),
        "record_level_human_reviewer": two_by_two(human, ref),
        "model_vs_human_kappa_binary": kappa(model, human),
        "model_vs_human_kappa_three_class": 0.431791,
        "false_excludes_by_consensus_class": dict(Counter(df.loc[~df.project_decision_mapped.ne("exclude") & advanced, "consensus_decision"])),
        "study_level": {
            "included_studies_from_database_records": int(len(by_study)),
            "missed_by_model_alone": int(len(missed)),
            "missed_by_model_alone_rate": len(missed) / len(by_study),
            "missed_by_model_alone_ids": sorted(missed.index),
            "missed_by_model_recovered_by_human": int(missed.human.all() and len(missed)),
            "missed_by_human_reviewer_alone": int((~by_study.human).sum()),
            "excluded_by_consensus_recovered_at_full_text": sorted(by_study.index[~by_study.consensus]),
            "of_which_advanced_by_model": int(by_study.loc[~by_study.consensus, "model"].sum()),
        },
        "prompt_archived": False,
    }
    (S / "model_screening_accuracy_20261205.json").write_text(json.dumps(acc, indent=2) + "\n", encoding="utf-8")

    # ---------- sensitivity: studies removed without a recorded eligibility reason ----------
    d = prep_meta_data(pd.read_csv(ROOT / "03_extraction" / "extraction_master.csv", dtype=str))
    extra = pd.read_csv(ROOT / "03_extraction" / "unrecorded_exclusion_rows_20261205.csv")
    extra["task"] = extra.dataset + " | " + extra.task
    extra["effect"] = extra.result_mean.astype(float)
    extra["se"] = extra.result_sd.astype(float) / np.sqrt(extra.n_subjects.astype(float))
    rows = []
    for (task, stratum), add in extra.groupby(["task", "target_access_protocol"]):
        base = d[(d.task == task) & (d.stratum == stratum)][["effect", "se"]]
        both = pd.concat([base, add[["effect", "se"]]])
        r0 = dl_pool(base) if len(base) else {"k": 0}
        r1 = dl_pool(both)
        fmt = lambda r, key: "" if r.get("k", 0) < 2 or key not in r or math.isnan(r[key]) else round(r[key], 2)
        rows.append({
            "dataset_task": task, "target_access_protocol": stratum, "added_studies": ";".join(sorted(set(add.paper_id))),
            "k_primary": r0.get("k", 0), "pooled_primary": fmt(r0, "DL_mean"),
            "hk_lo_primary": fmt(r0, "HK_ci_lo"), "hk_hi_primary": fmt(r0, "HK_ci_hi"),
            "k_with_reinstated": r1["k"], "pooled_with_reinstated": fmt(r1, "DL_mean"),
            "hk_lo_with_reinstated": fmt(r1, "HK_ci_lo"), "hk_hi_with_reinstated": fmt(r1, "HK_ci_hi"),
            "i2_with_reinstated": fmt(r1, "I2"),
        })
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "05_meta_analysis" / "sensitivity_unrecorded_exclusions_20261205.csv", index=False)

    print(json.dumps(prisma, indent=2))
    print(json.dumps({k: acc[k] for k in ("record_level_model", "study_level")}, indent=2))
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
