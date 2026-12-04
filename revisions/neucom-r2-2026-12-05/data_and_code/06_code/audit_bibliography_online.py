from __future__ import annotations

import csv
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from difflib import SequenceMatcher
from pathlib import Path


DATA_ROOT = Path(__file__).resolve().parents[1]
REVISION_ROOT = DATA_ROOT.parents[1]
BIB_PATH = REVISION_ROOT / "source" / "manuscript_refs.bib"
OUTPUT_ROOT = DATA_ROOT / "08_manuscript"
CACHE_PATH = OUTPUT_ROOT / "bibliography_registry_cache_20260907.json"
CSV_PATH = OUTPUT_ROOT / "bibliography_online_audit_20260907.csv"
MD_PATH = OUTPUT_ROOT / "bibliography_online_audit_20260907.md"

USER_AGENT = (
    "LeakageAwareEEGReview/1.0 "
    "(mailto:hafizlatif736@gmail.com; bibliographic verification for manuscript revision)"
)
AUDIT_VERSION = 3

OFFICIAL_SOURCE_VERIFICATIONS = {
    "eeg_review_paths": "Official IEEE article PDF manually verifies title, author order, year, volume, and pages; Crossref reverses the first author's name components.",
    "zhenglu2016": "Official IJCAI 2016 proceedings PDF manually verified by title, authors, year, and pages 2732-2738.",
}


def parse_braced_entries(text: str) -> list[tuple[str, str, str]]:
    entries: list[tuple[str, str, str]] = []
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        entry_type, key = match.group(1).lower(), match.group(2)
        depth = 1
        pos = match.end()
        while pos < len(text) and depth:
            if text[pos] == "{" and (pos == 0 or text[pos - 1] != "\\"):
                depth += 1
            elif text[pos] == "}" and (pos == 0 or text[pos - 1] != "\\"):
                depth -= 1
            pos += 1
        entries.append((entry_type, key, text[match.end() : pos - 1]))
    return entries


def field(body: str, name: str) -> str:
    match = re.search(rf"(?im)^\s*{re.escape(name)}\s*=\s*([{{\"])", body)
    if not match:
        return ""
    opener = match.group(1)
    start = match.end()
    if opener == '"':
        pos = start
        while pos < len(body):
            if body[pos] == '"' and body[pos - 1] != "\\":
                return body[start:pos].strip()
            pos += 1
        return ""
    depth = 1
    pos = start
    while pos < len(body) and depth:
        if body[pos] == "{" and body[pos - 1] != "\\":
            depth += 1
        elif body[pos] == "}" and body[pos - 1] != "\\":
            depth -= 1
        pos += 1
    return body[start : pos - 1].strip()


def clean_bib_text(value: str) -> str:
    value = re.sub(r"\\[A-Za-z]+\s*", " ", value)
    value = value.replace("{", "").replace("}", "")
    value = value.replace("--", "-").replace("~", " ")
    return re.sub(r"\s+", " ", value).strip()


def normalize_title(value: str) -> str:
    value = clean_bib_text(value)
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-z0-9]+", " ", value.lower())
    return re.sub(r"\s+", " ", value).strip()


def title_similarity(left: str, right: str) -> float | None:
    if not left or not right:
        return None
    return round(SequenceMatcher(None, normalize_title(left), normalize_title(right)).ratio(), 3)


def first_author_family(value: str) -> str:
    first = re.split(r"\s+and\s+", clean_bib_text(value), maxsplit=1, flags=re.IGNORECASE)[0].strip()
    if not first:
        return ""
    family = first.split(",", 1)[0] if "," in first else first.split()[-1]
    family = unicodedata.normalize("NFKD", family).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", family.lower())


def normalized_pages(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9]", "", clean_bib_text(value).lower())
    return re.sub(r"^e(?=\d+$)", "", normalized)


def request_json(url: str) -> tuple[int | None, dict | None, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return response.status, json.load(response), ""
    except urllib.error.HTTPError as exc:
        return exc.code, None, f"HTTP {exc.code}"
    except Exception as exc:  # Network and registry errors are preserved for audit.
        return None, None, f"{type(exc).__name__}: {exc}"


def resolve_url(url: str) -> tuple[int | None, str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return response.status, response.geturl(), ""
    except urllib.error.HTTPError as exc:
        # Some publisher sites reject HEAD; retry with a byte-range GET.
        if exc.code in {400, 403, 405}:
            retry = urllib.request.Request(
                url,
                headers={"User-Agent": USER_AGENT, "Range": "bytes=0-1023"},
            )
            try:
                with urllib.request.urlopen(retry, timeout=25) as response:
                    return response.status, response.geturl(), ""
            except urllib.error.HTTPError as retry_exc:
                return retry_exc.code, retry_exc.geturl(), f"HTTP {retry_exc.code}"
            except Exception as retry_exc:
                return None, "", f"{type(retry_exc).__name__}: {retry_exc}"
        return exc.code, exc.geturl(), f"HTTP {exc.code}"
    except Exception as exc:
        return None, "", f"{type(exc).__name__}: {exc}"


def registry_year(message: dict) -> int | None:
    for key in ("published-print", "published-online", "published", "issued", "created"):
        parts = message.get(key, {}).get("date-parts", []) if isinstance(message.get(key), dict) else []
        if parts and parts[0]:
            try:
                return int(parts[0][0])
            except (TypeError, ValueError):
                pass
    return None


def crossref_record(doi: str) -> tuple[dict | None, str]:
    encoded = urllib.parse.quote(doi, safe="")
    status, payload, error = request_json(f"https://api.crossref.org/works/{encoded}")
    if status == 200 and payload:
        message = payload.get("message", {})
        titles = message.get("title") or []
        return {
            "registry": "Crossref",
            "title": titles[0] if titles else "",
            "year": registry_year(message),
            "container": (message.get("container-title") or [""])[0],
            "first_author": (message.get("author") or [{}])[0].get("family", ""),
            "pages": message.get("page", ""),
            "volume": message.get("volume", ""),
            "issue": message.get("issue", ""),
            "doi": message.get("DOI", doi),
        }, ""
    return None, error


def datacite_record(doi: str) -> tuple[dict | None, str]:
    encoded = urllib.parse.quote(doi, safe="")
    status, payload, error = request_json(f"https://api.datacite.org/dois/{encoded}")
    if status == 200 and payload:
        attributes = payload.get("data", {}).get("attributes", {})
        titles = attributes.get("titles") or []
        title = titles[0].get("title", "") if titles else ""
        year = attributes.get("publicationYear")
        creators = attributes.get("creators") or []
        first_creator = creators[0] if creators else {}
        return {
            "registry": "DataCite",
            "title": title,
            "year": int(year) if str(year).isdigit() else None,
            "container": attributes.get("publisher", ""),
            "first_author": first_creator.get("familyName", "") or first_creator.get("name", ""),
            "pages": "",
            "volume": "",
            "issue": "",
            "doi": attributes.get("doi", doi),
        }, ""
    return None, error


def audit_entry(entry: dict[str, str]) -> dict[str, object]:
    doi = entry["doi"].strip().lower().removeprefix("https://doi.org/")
    url = entry["url"].strip()
    result: dict[str, object] = {
        **entry,
        "audit_version": AUDIT_VERSION,
        "doi": doi,
        "registry": "",
        "registry_title": "",
        "registry_year": "",
        "registry_container": "",
        "registry_first_author": "",
        "first_author_match": "",
        "registry_pages": "",
        "pages_match": "",
        "registry_volume": "",
        "volume_match": "",
        "registry_issue": "",
        "issue_match": "",
        "title_similarity": "",
        "year_difference": "",
        "resolver_status": "",
        "resolved_url": "",
        "status": "",
        "notes": "",
    }

    record = None
    errors: list[str] = []
    if doi:
        record, error = crossref_record(doi)
        if error:
            errors.append(f"Crossref {error}")
        if not record:
            record, error = datacite_record(doi)
            if error:
                errors.append(f"DataCite {error}")
        resolver_status, resolved_url, resolver_error = resolve_url(f"https://doi.org/{doi}")
        result["resolver_status"] = resolver_status or ""
        result["resolved_url"] = resolved_url
        if resolver_error:
            errors.append(f"DOI resolver {resolver_error}")
    elif url:
        resolver_status, resolved_url, resolver_error = resolve_url(url)
        result["resolver_status"] = resolver_status or ""
        result["resolved_url"] = resolved_url
        if resolver_error:
            errors.append(f"URL resolver {resolver_error}")
    else:
        errors.append("No DOI or URL in bibliography")

    similarity = None
    year_difference = None
    if record:
        result["registry"] = record["registry"]
        result["registry_title"] = record["title"]
        result["registry_year"] = record["year"] or ""
        result["registry_container"] = record["container"]
        result["registry_first_author"] = record["first_author"]
        result["registry_pages"] = record["pages"]
        result["registry_volume"] = record["volume"]
        result["registry_issue"] = record["issue"]
        similarity = title_similarity(entry["title"], str(record["title"]))
        result["title_similarity"] = similarity if similarity is not None else ""
        if entry["author"] and record["first_author"]:
            result["first_author_match"] = first_author_family(entry["author"]) == first_author_family(str(record["first_author"]))
        if entry["pages"] and record["pages"]:
            result["pages_match"] = normalized_pages(entry["pages"]) == normalized_pages(str(record["pages"]))
        if entry["volume"] and record["volume"]:
            result["volume_match"] = clean_bib_text(entry["volume"]) == clean_bib_text(str(record["volume"]))
        if entry["number"] and record["issue"]:
            result["issue_match"] = clean_bib_text(entry["number"]) == clean_bib_text(str(record["issue"]))
        if entry["year"].isdigit() and record["year"]:
            year_difference = int(entry["year"]) - int(record["year"])
            result["year_difference"] = year_difference

    resolves = isinstance(result["resolver_status"], int) and 200 <= int(result["resolver_status"]) < 400
    title_ok = similarity is None or similarity >= 0.78
    year_ok = year_difference is None or abs(year_difference) <= 1
    author_ok = result["first_author_match"] in {"", True}
    pages_ok = result["pages_match"] in {"", True}
    volume_ok = result["volume_match"] in {"", True}
    issue_ok = result["issue_match"] in {"", True}
    if entry["key"] in OFFICIAL_SOURCE_VERIFICATIONS and (record or resolves):
        result["status"] = "verified-official-source"
        errors.append(OFFICIAL_SOURCE_VERIFICATIONS[entry["key"]])
    elif record and title_ok and year_ok and author_ok and pages_ok and volume_ok and issue_ok:
        result["status"] = "verified"
    elif record:
        result["status"] = "manual-review"
    elif resolves:
        result["status"] = "verified-resolution-only"
    else:
        result["status"] = "unresolved"
    result["notes"] = "; ".join(errors)
    return result


entries = []
for entry_type, key, body in parse_braced_entries(BIB_PATH.read_text(encoding="utf-8")):
    entries.append(
        {
            "key": key,
            "entry_type": entry_type,
            "title": clean_bib_text(field(body, "title")),
            "author": clean_bib_text(field(body, "author")),
            "year": clean_bib_text(field(body, "year")),
            "journal_or_booktitle": clean_bib_text(field(body, "journal") or field(body, "booktitle")),
            "volume": clean_bib_text(field(body, "volume")),
            "number": clean_bib_text(field(body, "number")),
            "pages": clean_bib_text(field(body, "pages")),
            "doi": clean_bib_text(field(body, "doi")),
            "url": clean_bib_text(field(body, "url")),
        }
    )

cache: dict[str, dict[str, object]] = {}
if CACHE_PATH.exists():
    cache = json.loads(CACHE_PATH.read_text(encoding="utf-8"))

pending = [
    entry
    for entry in entries
    if entry["key"] not in cache
    or entry["key"] in OFFICIAL_SOURCE_VERIFICATIONS
    or int(cache[entry["key"]].get("audit_version", 0) or 0) != AUDIT_VERSION
    or str(cache[entry["key"]].get("title", "")) != entry["title"]
    or str(cache[entry["key"]].get("author", "")) != entry["author"]
    or str(cache[entry["key"]].get("year", "")) != entry["year"]
    or str(cache[entry["key"]].get("pages", "")) != entry["pages"]
    or str(cache[entry["key"]].get("volume", "")) != entry["volume"]
    or str(cache[entry["key"]].get("number", "")) != entry["number"]
    or str(cache[entry["key"]].get("doi", "")) != entry["doi"].strip().lower().removeprefix("https://doi.org/")
    or str(cache[entry["key"]].get("url", "")) != entry["url"].strip()
]
with ThreadPoolExecutor(max_workers=4) as executor:
    futures = {executor.submit(audit_entry, entry): entry["key"] for entry in pending}
    for future in as_completed(futures):
        key = futures[future]
        try:
            cache[key] = future.result()
        except Exception as exc:
            cache[key] = {
                **next(entry for entry in entries if entry["key"] == key),
                "status": "unresolved",
                "notes": f"Audit exception: {type(exc).__name__}: {exc}",
            }
        time.sleep(0.05)

CACHE_PATH.write_text(json.dumps(cache, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
rows = [cache[entry["key"]] for entry in entries]

fieldnames = [
    "key",
    "entry_type",
    "title",
    "author",
    "year",
    "journal_or_booktitle",
    "volume",
    "number",
    "pages",
    "doi",
    "url",
    "registry",
    "registry_title",
    "registry_year",
    "registry_container",
    "registry_first_author",
    "first_author_match",
    "registry_pages",
    "pages_match",
    "registry_volume",
    "volume_match",
    "registry_issue",
    "issue_match",
    "title_similarity",
    "year_difference",
    "resolver_status",
    "resolved_url",
    "status",
    "notes",
]
with CSV_PATH.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)

status_counts: dict[str, int] = {}
for row in rows:
    status = str(row.get("status", "unresolved"))
    status_counts[status] = status_counts.get(status, 0) + 1

review_rows = [row for row in rows if not str(row.get("status", "")).startswith("verified")]
lines = [
    "# Online Bibliography Audit",
    "",
    "Generated 7 September 2026 from `source/manuscript_refs.bib` using Crossref, DataCite, and DOI/URL resolution.",
    "Registry title matching used a normalized similarity threshold of 0.78; issue and online-first years within one year were accepted.",
    "",
    f"- Bibliography entries checked: {len(rows)}",
]
for status, count in sorted(status_counts.items()):
    lines.append(f"- {status}: {count}")

lines.extend(
    [
        "",
        "## Entries Requiring Review",
        "",
        "| Key | Status | DOI/URL status | Title similarity | Bib year | Registry year | Notes |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
)
if review_rows:
    for row in review_rows:
        notes = str(row.get("notes", "")).replace("|", "\\|")
        lines.append(
            f'| `{row.get("key", "")}` | {row.get("status", "")} | {row.get("resolver_status", "")} | '
            f'{row.get("title_similarity", "")} | {row.get("year", "")} | {row.get("registry_year", "")} | {notes} |'
        )
else:
    lines.append("| None | - | - | - | - | - | All entries verified |")

lines.extend(
    [
        "",
        "## Interpretation",
        "",
        "A registry mismatch is a review flag, not automatic evidence that a citation is invalid. Conference records, preprints, older DOI deposits, and online-first articles may have incomplete registry metadata. Resolver failures may also reflect publisher blocking rather than a nonexistent work; such cases require title-level manual verification.",
    ]
)
MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps({"entries": len(rows), "status_counts": status_counts, "review": len(review_rows)}, indent=2))
