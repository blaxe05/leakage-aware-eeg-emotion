from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


DATA_ROOT = Path(__file__).resolve().parents[1]
REVISION_ROOT = DATA_ROOT.parents[1]
SOURCE_ROOT = REVISION_ROOT / "source"
OUTPUT_ROOT = DATA_ROOT / "08_manuscript"

TEX_PATH = SOURCE_ROOT / "manuscript.tex"
BIB_PATH = SOURCE_ROOT / "manuscript_refs.bib"
EXTRACTION_PATH = DATA_ROOT / "03_extraction" / "extraction_master.csv"
SCREENING_PATH = DATA_ROOT / "02_screening" / "screening_consensus_after_adjudication_20260704.csv"
RISK_PATH = DATA_ROOT / "04_quality" / "risk_of_bias_scoring.csv"
DATASET_COUNTS_PATH = DATA_ROOT / "05_meta_analysis" / "dataset_included_counts.csv"
META_PATH = DATA_ROOT / "05_meta_analysis" / "meta_results.csv"
MATCHED_PATH = DATA_ROOT / "05_meta_analysis" / "matched_target_access_contrasts.csv"
MATCHED_STUDY_PATH = DATA_ROOT / "05_meta_analysis" / "matched_target_access_study_summary.csv"
METHOD_PATH = DATA_ROOT / "05_meta_analysis" / "method_family_by_protocol.csv"
MODERATOR_PATH = DATA_ROOT / "05_meta_analysis" / "moderator_analysis.csv"
PUB_BIAS_PATH = DATA_ROOT / "05_meta_analysis" / "publication_bias_diagnostics.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def as_float(value: str) -> float:
    return float(value.strip())


def tex_block(tex: str, label: str) -> str:
    for environment in ("table*", "table", "figure*", "figure"):
        pattern = re.compile(
            rf"\\begin\{{{re.escape(environment)}\}}.*?\\end\{{{re.escape(environment)}\}}",
            re.DOTALL,
        )
        for match in pattern.finditer(tex):
            if rf"\label{{{label}}}" in match.group(0):
                return match.group(0)
    raise ValueError(f"Could not find block for label {label}")


def compact(value: str) -> str:
    value = value.replace("\\%", "%").replace("~", " ")
    value = re.sub(r"\\(?:rev|textbf|emph)\{([^{}]*)\}", r"\1", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def canonical_text(value: str) -> str:
    value = compact(value).lower()
    value = re.sub(r"\s*/\s*", "/", value)
    return value


checks: list[dict[str, object]] = []


def check(name: str, expected: object, observed: object, source: str) -> None:
    checks.append(
        {
            "name": name,
            "expected": expected,
            "observed": observed,
            "source": source,
            "pass": observed == expected,
        }
    )


tex = TEX_PATH.read_text(encoding="utf-8")
bib = BIB_PATH.read_text(encoding="utf-8")
extraction = read_csv(EXTRACTION_PATH)
screening = read_csv(SCREENING_PATH)
risk = read_csv(RISK_PATH)
dataset_counts = read_csv(DATASET_COUNTS_PATH)
meta = read_csv(META_PATH)
matched = read_csv(MATCHED_PATH)
matched_study = read_csv(MATCHED_STUDY_PATH)
methods = read_csv(METHOD_PATH)
moderators = read_csv(MODERATOR_PATH)
publication_bias = read_csv(PUB_BIAS_PATH)


# Citation and bibliography integrity.
bib_keys = re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bib)
citation_groups = re.findall(r"\\(?:no)?cite\w*(?:\[[^\]]*\])*\{([^}]*)\}", tex)
cited_keys = [key.strip() for group in citation_groups for key in group.split(",") if key.strip() != "*"]
bib_counter = Counter(bib_keys)
duplicate_bib_keys = sorted(key for key, count in bib_counter.items() if count > 1)
missing_citation_keys = sorted(set(cited_keys) - set(bib_keys))
unused_bib_keys = sorted(set(bib_keys) - set(cited_keys))
check("Duplicate bibliography keys", [], duplicate_bib_keys, "source/manuscript_refs.bib")
check("Citation keys absent from bibliography", [], missing_citation_keys, "source/manuscript.tex + manuscript_refs.bib")
check("Bibliography entries not cited or nocited", [], unused_bib_keys, "source/manuscript.tex + manuscript_refs.bib")


# Corpus, screening, and risk counts.
active_rows = [row for row in extraction if row["include_narrative"].strip().lower() == "yes"]
meta_rows = [row for row in extraction if row["include_meta"].strip().lower() == "yes"]
active_papers = {row["paper_id"] for row in active_rows}
meta_papers = {row["paper_id"] for row in meta_rows}
check("Active included studies", 397, len(active_papers), "03_extraction/extraction_master.csv")
check("Active result rows", 661, len(active_rows), "03_extraction/extraction_master.csv")
check("Meta-eligible studies", 98, len(meta_papers), "03_extraction/extraction_master.csv")
check("Meta-eligible result rows", 198, len(meta_rows), "03_extraction/extraction_master.csv")

screening_counts = Counter(row["final_decision"].strip() for row in screening)
check("Unique records screened", 777, len(screening), "02_screening/screening_consensus_after_adjudication_20260704.csv")
check("Screening exclusions", 130, screening_counts["exclude"], "02_screening/screening_consensus_after_adjudication_20260704.csv")
assessed = screening_counts["include-candidate"] + screening_counts["unclear-needs-fulltext"]
check("Reports assessed or sought", 647, assessed, "02_screening/screening_consensus_after_adjudication_20260704.csv")

risk_by_paper = {row["paper_id"]: row for row in risk}
active_risk = [risk_by_paper[paper_id] for paper_id in active_papers if paper_id in risk_by_paper]
quality_counts = Counter(row["quality_band"].strip() for row in active_risk)
check("Active papers represented in risk sheet", 397, len(active_risk), "04_quality/risk_of_bias_scoring.csv")
check("High quality-band papers", 21, quality_counts["High"], "04_quality/risk_of_bias_scoring.csv")
check("Moderate quality-band papers", 220, quality_counts["Moderate"], "04_quality/risk_of_bias_scoring.csv")
check("Low quality-band papers", 153, quality_counts["Low"], "04_quality/risk_of_bias_scoring.csv")
check("Not-scored active papers", 3, quality_counts["not-scored"], "04_quality/risk_of_bias_scoring.csv")
fatal_count = sum(row["fatal_flag"].strip().lower() == "yes" for row in active_risk)
check("Fatal-flag papers", 3, fatal_count, "04_quality/risk_of_bias_scoring.csv")


# Table 4 dataset counts.
table4 = compact(tex_block(tex, "tab:datasets"))
for row in dataset_counts:
    pair = f'{row["included_unique_papers"]}/{row["meta_eligible_unique_papers"]}'
    check(
        f'Table 4 {row["dataset"]} qualitative/meta count',
        True,
        pair in table4,
        "05_meta_analysis/dataset_included_counts.csv",
    )


# Table 7 method-family evidence. Check every SEED 3-class row and displayed value.
table7 = canonical_text(tex_block(tex, "tab:families"))
seed_method_rows = [row for row in methods if row["dataset_task"] == "SEED | 3-class"]
check("Table 7 SEED method rows", 14, len(seed_method_rows), "05_meta_analysis/method_family_by_protocol.csv")
for row in seed_method_rows:
    needle = (
        f'{row["method_family"]} & {int(row["k"])} & '
        f'{as_float(row["median_accuracy"]):.2f} '
        f'[{as_float(row["min_accuracy"]):.2f}, {as_float(row["max_accuracy"]):.2f}] & '
        f'{row["evidence_confidence"]}'
    )
    check(
        f'Table 7 {row["target_access_protocol"]} / {row["method_family"]}',
        True,
        canonical_text(needle) in table7,
        "05_meta_analysis/method_family_by_protocol.csv",
    )


# Table 8 pooled values. Numerical tokens are checked row-by-row against all
# non-narrative strata, allowing manuscript rounding but not changed values.
table8 = compact(tex_block(tex, "tab:meta"))
poolable = [row for row in meta if row["maturity"] != "narrative only"]
check("Table 8 poolable strata count", 13, len(poolable), "05_meta_analysis/meta_results.csv")
for row in poolable:
    tokens = [
        str(int(row["k"])),
        f'{as_float(row["DL_mean"]):.2f}',
        f'{as_float(row["DL_ci_lo"]):.2f}',
        f'{as_float(row["DL_ci_hi"]):.2f}',
        f'{as_float(row["HK_ci_lo"]):.1f}',
        f'{as_float(row["HK_ci_hi"]):.1f}',
        f'{as_float(row["tau2"]):.2f}',
        f'{as_float(row["PI_lo"]):.1f}',
        f'{min(100.0, as_float(row["PI_hi"])):.1f}',
        f'{as_float(row["LOO_lo"]):.1f}',
        f'{as_float(row["LOO_hi"]):.1f}',
    ]
    missing_tokens = [token for token in tokens if token not in table8]
    check(
        f'Table 8 {row["task"]} / {row["stratum"]}',
        [],
        missing_tokens,
        "05_meta_analysis/meta_results.csv",
    )


# Table 9 matched same-model case series.
table9 = compact(tex_block(tex, "tab:matched"))
check("Table 9 descriptive ablation contrasts", 9, len(matched), "05_meta_analysis/matched_target_access_contrasts.csv")
for row in matched:
    tokens = [
        f'{as_float(row["target_access_accuracy"]):.2f}',
        f'{as_float(row["ablated_accuracy"]):.2f}',
        f'+{as_float(row["difference_pp"]):.2f}',
    ]
    check(
        f'Table 9 {row["paper_id"]} / {row["comparison_unit"]}',
        [],
        [token for token in tokens if token not in table9],
        "05_meta_analysis/matched_target_access_contrasts.csv",
    )

differences = sorted(as_float(row["difference_pp"]) for row in matched)
study_means = sorted(as_float(row["mean_difference_pp"]) for row in matched_study)
median_difference = differences[len(differences) // 2]
check("Ablation reports", 3, len(study_means), "05_meta_analysis/matched_target_access_study_summary.csv")
check("Matched difference minimum", 1.62, differences[0], "05_meta_analysis/matched_target_access_contrasts.csv")
check("Matched difference maximum", 9.76, differences[-1], "05_meta_analysis/matched_target_access_contrasts.csv")
check("Matched contrast median", 6.24, median_difference, "05_meta_analysis/matched_target_access_contrasts.csv")
check("Matched study-mean minimum", 4.70, round(study_means[0], 2), "05_meta_analysis/matched_target_access_study_summary.csv")
check("Matched study-mean maximum", 6.66, round(study_means[-1], 2), "05_meta_analysis/matched_target_access_study_summary.csv")


# Headline manuscript claims from pooled, moderator, and publication-bias files.
meta_index = {(row["task"], row["stratum"]): row for row in meta}
headline_pairs = {
    ("SEED | 3-class", "inductive/no-target"): (26, 85.96),
    ("SEED | 3-class", "transductive-UDA"): (56, 89.07),
    ("SEED-IV | 4-class", "inductive/no-target"): (12, 75.13),
    ("SEED-IV | 4-class", "transductive-UDA"): (39, 75.38),
}
for key, expected in headline_pairs.items():
    row = meta_index[key]
    observed = (int(row["k"]), as_float(row["DL_mean"]))
    check(f'Headline pool {key[0]} / {key[1]}', expected, observed, "05_meta_analysis/meta_results.csv")

check(
    "Cross-study SEED transductive-inductive difference",
    3.11,
    round(as_float(meta_index[("SEED | 3-class", "transductive-UDA")]["DL_mean"]) - as_float(meta_index[("SEED | 3-class", "inductive/no-target")]["DL_mean"]), 2),
    "05_meta_analysis/meta_results.csv",
)
check(
    "Cross-study SEED-IV transductive-inductive difference",
    0.25,
    round(as_float(meta_index[("SEED-IV | 4-class", "transductive-UDA")]["DL_mean"]) - as_float(meta_index[("SEED-IV | 4-class", "inductive/no-target")]["DL_mean"]), 2),
    "05_meta_analysis/meta_results.csv",
)

moderator_index = {(row["analysis"], row["level"]): row for row in moderators}
transductive_year = moderator_index[("meta-reg", "SEED-3 transductive acc~year")]
check(
    "Transductive SEED year slope",
    (1.067, 0.409, 56),
    (as_float(transductive_year["pooled"]), as_float(transductive_year["ci_lo"]), int(transductive_year["k"])),
    "05_meta_analysis/moderator_analysis.csv",
)

pub_index = {(row["dataset"], row["stratum"]): row for row in publication_bias}
egger_expected = {
    ("SEED", "inductive/no-target"): (20, 0.0209),
    ("SEED", "transductive-UDA"): (42, 0.0069),
    ("SEED-IV", "transductive-UDA"): (31, 0.6381),
}
for key, expected in egger_expected.items():
    row = pub_index[key]
    check(
        f'Egger diagnostic {key[0]} / {key[1]}',
        expected,
        (int(row["k"]), as_float(row["egger_p"])),
        "05_meta_analysis/publication_bias_diagnostics.csv",
    )


# December 2026 study-selection audit: manuscript text must carry the archived counts.
prisma = json.loads((DATA_ROOT / "02_screening" / "prisma_2020_counts_20261205.json").read_text(encoding="utf-8"))
model_acc = json.loads((DATA_ROOT / "02_screening" / "model_screening_accuracy_20261205.json").read_text(encoding="utf-8"))
flat = compact(tex)
rl = model_acc["record_level_model"]; sl = model_acc["study_level"]
text_claims = {
    "Corpus size in text": f"{prisma['studies_included_qualitative']} studies ({prisma['result_rows_qualitative']} result rows)",
    "Linked advanced records": f"linked {prisma['reports_assessed_before_freeze_and_included']} advanced records",
    "Reports not retrieved": f"Full texts were not obtained for {prisma['reports_not_retrieved']} reports",
    "Post-freeze assessed reports": f"The remaining {prisma['reports_assessed_in_post_freeze_audit']} reports",
    "Full-text exclusions": f"excluded {prisma['reports_excluded_full_text']} (subject-dependent only, {prisma['reports_excluded_reasons']['subject-dependent-only']}",
    "Eligible not synthesized": f"The other {prisma['eligible_reports_not_synthesized']} met the criteria",
    "Other-methods studies": f"(11), author or user-supplied PDF collections (5), and Europe PMC full-text searches (2)",
    "Model false-negative rate": f"excluded {rl['false_exclude']} of the {rl['true_advance'] + rl['false_exclude']} advanced records, a false-negative rate of {100 * rl['false_negative_rate']:.1f}%",
    "Model sensitivity/specificity": f"sensitivity {100 * rl['sensitivity']:.1f}%; specificity {100 * rl['specificity']:.1f}%, {rl['true_exclude']}/{rl['true_exclude'] + rl['false_advance']}",
    "Model study-level misses": f"excluded {sl['missed_by_model_alone']} of the {sl['included_studies_from_database_records']} included studies identified through the databases ({100 * sl['missed_by_model_alone_rate']:.1f}%)",
}
for name, claim in text_claims.items():
    check(name, True, compact(claim) in flat, "02_screening/*_20261205.json + source/manuscript.tex")


# Figure provenance: source figures should be byte-identical to the generated
# revision outputs where the generator name maps directly.
figure_pairs = {
    "Figure 1": (SOURCE_ROOT / "figures" / "Figure_1_PRISMA.pdf", DATA_ROOT / "generated_figures" / "nature_style" / "fig1_prisma_flow.pdf"),
    "Figure 2": (SOURCE_ROOT / "figures" / "Figure_2_Evidence_Landscape.pdf", DATA_ROOT / "generated_figures" / "nature_style" / "fig11_evidence_landscape_ABCD.pdf"),
    "Figure 5": (SOURCE_ROOT / "figures" / "Figure_5_Accuracy_Risk.pdf", DATA_ROOT / "generated_figures" / "nature_style" / "fig3_accuracy_vs_risk.pdf"),
}
for name, (source_path, generated_path) in figure_pairs.items():
    source_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
    generated_hash = hashlib.sha256(generated_path.read_bytes()).hexdigest()
    check(f"{name} source/generated SHA-256", generated_hash, source_hash, "source/figures + generated_figures/nature_style")


passed = sum(bool(item["pass"]) for item in checks)
failed = [item for item in checks if not item["pass"]]
report = {
    "audit_date": "2026-12-05",
    "manuscript": TEX_PATH.relative_to(REVISION_ROOT).as_posix(),
    "bibliography_entries": len(bib_keys),
    "cited_or_nocited_unique_keys": len(set(cited_keys)),
    "checks_total": len(checks),
    "checks_passed": passed,
    "checks_failed": len(failed),
    "status": "PASS" if not failed else "FAIL",
    "checks": checks,
}

OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
json_path = OUTPUT_ROOT / "revision_manuscript_audit_20261205.json"
md_path = OUTPUT_ROOT / "revision_manuscript_audit_20261205.md"
json_path.write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")

lines = [
    "# Revision Manuscript Audit",
    "",
    "Generated 4 December 2026 by `06_code/audit_revision_manuscript.py`.",
    "",
    f"**Status:** {report['status']} ({passed}/{len(checks)} checks passed)",
    "",
    f"- Bibliography entries: {len(bib_keys)}",
    f"- Unique citation/nocitation keys: {len(set(cited_keys))}",
    f"- Missing citation keys: {len(missing_citation_keys)}",
    f"- Duplicate bibliography keys: {len(duplicate_bib_keys)}",
    f"- Unused bibliography entries: {len(unused_bib_keys)}",
    "",
    "## Check Results",
    "",
    "| Status | Check | Expected | Observed | Source |",
    "|---|---|---|---|---|",
]
for item in checks:
    status = "PASS" if item["pass"] else "FAIL"
    name = str(item["name"]).replace("|", "\\|")
    expected = str(item["expected"]).replace("|", "\\|")
    observed = str(item["observed"]).replace("|", "\\|")
    source = str(item["source"]).replace("|", "\\|")
    lines.append(f'| {status} | {name} | {expected} | {observed} | `{source}` |')

if failed:
    lines.extend(["", "## Failures", ""])
    for item in failed:
        lines.append(f'- {item["name"]}: expected `{item["expected"]}`, observed `{item["observed"]}`.')

md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps({"status": report["status"], "passed": passed, "total": len(checks), "failed": len(failed)}, indent=2))
