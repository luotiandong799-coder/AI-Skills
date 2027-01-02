#!/usr/bin/env python3
"""Offline inventory and review flags for Graduate Skills.

The program never fetches sources, edits manuscripts, or certifies semantic
originality or journal eligibility.  It records evidence for a human/agent review.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA_VERSION = 1
SUPPORTED = {".md", ".txt", ".json", ".bib", ".ris", ".tex", ".docx"}
UNSUPPORTED_DOCUMENTS = {".pdf", ".doc", ".caj", ".rtf", ".odt", ".pptx", ".pages"}
SKIP_DIRECTORIES = {".git", ".svn", ".graduate-skills", ".graduated-skills", "__pycache__", "node_modules", ".venv", "venv"}
REQUIRED_SKILLS = ("nature-writing", "nature-polishing", "nature-academic-search")
OPTIONAL_SKILLS = ("nature-ref-verifier", "nature-downloader", "nature-reader", "nature-paper2word")
RESEARCH_ADAPTERS = ("academic-research-suite", "literature-review", "scientific-writing", "citation-management", "statistical-analysis", "scientific-visualization")
DOI_PATTERN = re.compile(
    r"\b10\.\d{4,9}/[^\s<>\"'{}\[\]\u3000-\u303f\uff00-\uffef\u4e00-\u9fff]+",
    re.I,
)
REFERENCE_HEADING = re.compile(
    r"^\s{0,3}(?:#{1,6}\s*)?(?:\*\*)?\s*"
    r"(?:(?:\d+(?:\.\d+)*|[零〇一二三四五六七八九十]+)(?:[.、]\s*|\s+))?"
    r"(?:参考文献|参考资料|文献列表|References|Bibliography)"
    r"\s*(?:\*\*)?\s*[:：]?\s*$",
    re.I | re.M,
)
NUMERIC_CITATION = re.compile(
    r"(?:\[\s*(\d+(?:\s*[,，;；~～〜—–－\-]\s*\d+)*)\s*\]"
    r"|［\s*(\d+(?:\s*[,，;；~～〜—–－\-]\s*\d+)*)\s*］"
    r"|【\s*(\d+(?:\s*[,，;；~～〜—–－\-]\s*\d+)*)\s*】)"
)
W_TEXT = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"
M_TEXT = "{http://schemas.openxmlformats.org/officeDocument/2006/math}t"
W_PARAGRAPH = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalize_doi(value: Any) -> str:
    """Normalize DOI spelling without losing a legal + or balanced parentheses."""
    if value is None:
        return ""
    text = html.unescape(str(value)).strip()
    text = re.sub(r"^doi\s*:\s*", "", text, flags=re.I)
    if re.match(r"^https?://", text, re.I):
        parsed = urllib.parse.urlsplit(text)
        if (parsed.hostname or "").lower() in {"doi.org", "www.doi.org", "dx.doi.org"}:
            text = urllib.parse.unquote(parsed.path).lstrip("/")
    else:
        # Split literal query/fragment BEFORE unquoting so percent-encoded %3F inside a DOI survives
        text = re.split(r"[?#]", text, maxsplit=1)[0]
        text = urllib.parse.unquote(text)
    match = DOI_PATTERN.search(text)
    if not match:
        return ""
    doi = match.group(0).rstrip(".,;:!。；，：")
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1].rstrip(".,;:")
    return doi.casefold()


def extract_dois(text: str) -> set[str]:
    decoded = urllib.parse.unquote(html.unescape(text))
    url_pattern = re.compile(r"https?://(?:www\.|dx\.)?doi\.org/[^\s<>\"']+", re.I)
    result = {doi for value in url_pattern.findall(decoded) if (doi := normalize_doi(value))}
    without_resolver_urls = url_pattern.sub(" ", decoded)
    result.update(doi for value in DOI_PATTERN.findall(without_resolver_urls) if (doi := normalize_doi(value)))
    return result


def normalize_title(value: Any) -> str:
    if isinstance(value, list):
        value = value[0] if value else ""
    normalized = unicodedata.normalize("NFKC", html.unescape(str(value or ""))).casefold()
    return "".join(c for c in normalized if c.isalnum())


def title_string(value: Any) -> str:
    if isinstance(value, list):
        value = value[0] if value else ""
    return re.sub(r"\s+", " ", html.unescape(str(value or ""))).strip()


def read_text_file(path: Path) -> str:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("gb18030")


def xml_paragraphs(raw: bytes) -> list[str]:
    tree = ET.fromstring(raw)
    return [
        "".join(e.text or "" for e in paragraph.iter() if e.tag in {W_TEXT, M_TEXT})
        for paragraph in tree.iter(W_PARAGRAPH)
    ]


def read_document(path: Path) -> dict[str, Any]:
    """Read main Word paragraphs/tables and separate note text without rendering."""
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported document format: {suffix or '(none)'}")
    notes: list[str] = []
    if suffix == ".docx":
        with zipfile.ZipFile(path) as archive:
            main = "\n".join(xml_paragraphs(archive.read("word/document.xml")))
            note_parts = []
            for name in ("word/footnotes.xml", "word/endnotes.xml"):
                if name in archive.namelist():
                    note_parts.extend(xml_paragraphs(archive.read(name)))
            resolver_links = []
            for name in ("word/_rels/document.xml.rels", "word/_rels/footnotes.xml.rels", "word/_rels/endnotes.xml.rels"):
                if name in archive.namelist():
                    for relationship in ET.fromstring(archive.read(name)):
                        target = relationship.get("Target", "")
                        if normalize_doi(target):
                            resolver_links.append(target)
        raw = main + ("\n" + "\n".join(note_parts + resolver_links) if note_parts or resolver_links else "")
        body = split_body(main)[0]
        notes.append("DOCX image/OCR, drawing objects, and layout were not inspected.")
    else:
        raw = read_text_file(path)
        body = split_body(raw)[0]
    bibliography_excluded = bool(REFERENCE_HEADING.search(main if suffix == ".docx" else raw))
    if suffix in {".bib", ".ris", ".json"}:
        body = ""
        notes.append("Structured bibliographic data was not treated as manuscript prose.")
    return {
        "raw_text": raw,
        "body_text": body,
        "bibliography_excluded_from_overlap": bibliography_excluded,
        "format": suffix.lstrip("."),
        "notes": notes,
    }


def split_body(text: str) -> tuple[str, str]:
    match = REFERENCE_HEADING.search(text)
    return (text[:match.start()], text[match.start():]) if match else (text, "")


def structured_references(value: Any) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []

    def visit(item: Any) -> None:
        if isinstance(item, list):
            for entry in item:
                visit(entry)
        elif isinstance(item, dict):
            doi = normalize_doi(item.get("doi") or item.get("DOI") or "")
            title = title_string(item.get("title") or item.get("Title") or "")
            if doi or title:
                records.append({"doi": doi, "title": title, "normalized_title": normalize_title(title)})
            for key, entry in item.items():
                keyed_doi = normalize_doi(key)
                if keyed_doi:
                    records.append({"doi": keyed_doi, "title": "", "normalized_title": ""})
                if isinstance(entry, (dict, list)):
                    visit(entry)

    visit(value)
    return records


def _strip_bib_comments(text: str) -> str:
    return "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("%"))


def _extract_bib_title_top_level(text: str) -> list[str]:
    cleaned = _strip_bib_comments(text)
    titles: list[str] = []
    n = len(cleaned)
    pos = 0
    field_like_re = re.compile(r"(?im)^\s*(?:year|author|journal|volume|number|pages|doi|publisher|booktitle|month|note|abstract)\s*=")
    while pos < n:
        at = cleaned.find("@", pos)
        if at < 0:
            break
        brace = cleaned.find("{", at)
        if brace < 0:
            break
        # Find entry key comma
        comma = cleaned.find(",", brace + 1)
        if comma < 0:
            pos = brace + 1
            continue
        i = comma + 1
        entry_closed = False
        while i < n:
            while i < n and cleaned[i] in " \t\r\n,":
                i += 1
            if i >= n:
                break
            if cleaned[i] == "}":
                entry_closed = True
                i += 1
                break
            m_fld = re.match(r"([A-Za-z][A-Za-z0-9_\-]*)\s*=\s*", cleaned[i:])
            if not m_fld:
                # Skip to next comma or entry end
                while i < n and cleaned[i] not in ",}":
                    i += 1
                continue
            fld_name = m_fld.group(1).lower()
            vstart = i + m_fld.end()
            if vstart >= n:
                break
            opener = cleaned[vstart]
            val = None
            if opener == "{":
                depth = 0
                j = vstart
                while j < n:
                    ch = cleaned[j]
                    if ch == "\\":
                        j += 2
                        continue
                    if ch == "{":
                        depth += 1
                    elif ch == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                if depth == 0 and j < n:
                    raw_val = cleaned[vstart + 1:j]
                    # Reject unclosed title that swallowed a sibling BibTeX field line
                    if not (fld_name == "title" and field_like_re.search(raw_val)):
                        val = raw_val
                    i = j + 1
                else:
                    i = n
            elif opener == '"':
                j = vstart + 1
                esc = False
                while j < n:
                    ch = cleaned[j]
                    if ch == '"' and not esc:
                        break
                    esc = (ch == "\\" and not esc)
                    j += 1
                if j < n and cleaned[j] == '"':
                    val = cleaned[vstart + 1:j]
                    i = j + 1
                else:
                    i = n
            else:
                j = vstart
                while j < n and cleaned[j] not in ",}\n":
                    j += 1
                val = cleaned[vstart:j]
                i = j
            if fld_name == "title" and val is not None:
                # Strip protective BibTeX inner braces while keeping escaped braces
                unbraced = re.sub(r"(?<!\\)[{}]", "", val)
                t = title_string(unbraced)
                if t:
                    titles.append(t)
        pos = i if entry_closed else n
    return titles


def bibliography_titles(text: str, suffix: str) -> list[str]:
    if suffix == ".bib":
        return _extract_bib_title_top_level(text)
    if suffix == ".ris":
        return [title_string(value) for value in re.findall(r"(?m)^(?:TI|T1)\s{2}-\s*(.+)$", text)]
    return []


def collect_paths(paths: list[str], output: Path | None = None, excludes: list[str] | None = None) -> dict[str, Any]:
    files: set[Path] = set()
    unsupported: list[str] = []
    missing: list[str] = []
    errors: list[dict[str, str]] = []
    ignored_count = 0
    output_resolved = output.expanduser().resolve() if output else None
    excluded_paths = [Path(value).expanduser().resolve() for value in (excludes or [])]

    def excluded(path: Path) -> bool:
        return any(path == item or path.is_relative_to(item) for item in excluded_paths)

    for value in paths:
        path = Path(value).expanduser().resolve()
        if path == output_resolved and path.is_file():
            raise ValueError("--out must not overwrite an explicitly supplied source file.")
        if excluded(path):
            continue
        if not path.exists():
            missing.append(str(path))
            continue
        if path.is_file():
            if path.suffix.lower() in SUPPORTED:
                files.add(path)
            else:
                unsupported.append(str(path))
            continue
        if not path.is_dir():
            missing.append(str(path))
            continue

        def onerror(error: OSError) -> None:
            errors.append({"path": str(error.filename), "error": str(error)})

        for directory, dirs, names in os.walk(path, followlinks=False, onerror=onerror):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRECTORIES and not (Path(directory) / d).is_symlink() and not excluded((Path(directory) / d).resolve()))
            for name in names:
                candidate = (Path(directory) / name).resolve()
                if candidate == output_resolved or (Path(directory) / name).is_symlink() or excluded(candidate):
                    ignored_count += 1
                    continue
                suffix = candidate.suffix.lower()
                if suffix in SUPPORTED:
                    files.add(candidate)
                elif suffix in UNSUPPORTED_DOCUMENTS:
                    unsupported.append(str(candidate))
                else:
                    ignored_count += 1
    return {
        "files": sorted(files, key=str),
        "unsupported_files": sorted(set(unsupported)),
        "missing_paths": missing,
        "discovery_errors": errors,
        "ignored_files_count": ignored_count,
        "excluded_paths": [str(path) for path in excluded_paths],
    }


def build_inventory(paths: list[str], output: Path | None = None, excludes: list[str] | None = None) -> dict[str, Any]:
    found = collect_paths(paths, output, excludes)
    doi_index: dict[str, set[str]] = defaultdict(set)
    title_index: dict[str, list[dict[str, str]]] = defaultdict(list)
    references: list[dict[str, str]] = []
    documents: list[dict[str, Any]] = []
    errors = list(found["discovery_errors"])
    for path in found["files"]:
        try:
            document = read_document(path)
            raw = document.pop("raw_text")
            records = structured_references(json.loads(raw)) if path.suffix.lower() == ".json" else []
            for title in bibliography_titles(raw, path.suffix.lower()):
                records.append({"doi": "", "title": title, "normalized_title": normalize_title(title)})
            document_dois = extract_dois(raw)
            document_dois.update(r["doi"] for r in records if r["doi"])
            for doi in document_dois:
                doi_index[doi].add(str(path))
            unique_records = set()
            for record in records:
                identity = (record["doi"], record["normalized_title"])
                if identity in unique_records:
                    continue
                unique_records.add(identity)
                record = {**record, "source": str(path)}
                references.append(record)
                if record["normalized_title"]:
                    title_index[record["normalized_title"]].append({"title": record["title"], "source": str(path)})
            documents.append({
                "path": str(path),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "source_characters": len(raw),
                **document,
            })
        except (OSError, ValueError, UnicodeError, zipfile.BadZipFile, ET.ParseError, KeyError) as error:
            errors.append({"path": str(path), "error": str(error)})
    scope_complete = bool(documents) and not (found["unsupported_files"] or found["missing_paths"] or errors)
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "graduate-skills-inventory",
        "created_at": timestamp(),
        "scope": {
            "requested_paths": paths,
            "files_read": [d["path"] for d in documents],
            "unsupported_files": found["unsupported_files"],
            "missing_paths": found["missing_paths"],
            "errors": errors,
            "ignored_files_count": found["ignored_files_count"],
            "excluded_paths": found["excluded_paths"],
            "scope_complete_for_supported_documents": scope_complete,
            "unread_history_is_not_covered": True,
        },
        "dois": sorted(doi_index),
        "doi_index": {key: sorted(value) for key, value in sorted(doi_index.items())},
        "titles": sorted(title_index),
        "title_index": dict(title_index),
        "references": references,
        "documents": documents,
        "limitations": [
            "DOI/title extraction is an offline inventory, not a Crossref or publisher verification.",
            "Free-text reference titles are not reliably parsed; use structured JSON/BibTeX/RIS for title matching.",
            "PDF, scanned images, embedded objects, and unavailable conversation history require separate reading.",
            "Semantic duplication, mechanism scope, and evidence strength still require reading and judgement.",
        ],
    }


def normalized_prose(text: str) -> str:
    text = NUMERIC_CITATION.sub("", text)
    text = re.sub(r"https?://\S+", "", text)
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def overlap_candidates(draft: str, documents: list[dict[str, Any]], minimum: int = 40, maximum: int = 30) -> list[dict[str, Any]]:
    """Find literal long matches using a fixed-window index, not quadratic diff."""
    current = normalized_prose(draft)
    if len(current) < minimum:
        return []
    draft_windows: dict[str, list[int]] = defaultdict(list)
    for index in range(0, len(current) - minimum + 1):
        draft_windows[current[index:index + minimum]].append(index)
    hits: list[dict[str, Any]] = []
    identities = set()
    for document in documents:
        old = normalized_prose(document.get("body_text", ""))
        position = 0
        while position <= len(old) - minimum:
            needle = old[position:position + minimum]
            starts = draft_windows.get(needle)
            if not starts:
                position += 1
                continue
            new_position = starts[0]
            left = 0
            while position - left > 0 and new_position - left > 0 and old[position - left - 1] == current[new_position - left - 1]:
                left += 1
            right = minimum
            while position + right < len(old) and new_position + right < len(current) and old[position + right] == current[new_position + right]:
                right += 1
            fragment = current[new_position - left:new_position + right]
            identity = (document.get("path"), fragment)
            if identity not in identities:
                identities.add(identity)
                hits.append({
                    "source": document.get("path", "unknown"),
                    "normalized_match": fragment[:350],
                    "matched_characters": len(fragment),
                    "draft_normalized_offset": new_position - left,
                    "prior_normalized_offset": position - left,
                    "interpretation": "literal_overlap_candidate_only",
                })
                if len(hits) >= maximum:
                    return hits
            position += max(1, right)
    return hits


def public_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urllib.parse.urlsplit(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.hostname)


def cas_provenance_fields(value: dict[str, Any]) -> list[str]:
    gaps = []
    if value.get("major_rank") not in {1, "1"}:
        gaps.append("major_rank_must_be_1")
    if not str(value.get("year", "")).isdigit() or len(str(value.get("year", ""))) != 4:
        gaps.append("CAS_year_missing")
    if not public_url(value.get("source_url")):
        gaps.append("CAS_source_url_missing")
    return gaps


def ni_provenance_fields(value: dict[str, Any]) -> list[str]:
    gaps = []
    parsed = urllib.parse.urlsplit(str(value.get("source_url", "")))
    if not (parsed.scheme == "https" and parsed.hostname in {"nature.com", "www.nature.com"} and "nature-index" in parsed.path):
        gaps.append("official_Nature_Index_source_url_missing")
    if value.get("journal_present") is not True:
        gaps.append("journal_presence_not_recorded")
    return gaps


def eligibility_provenance(reference: dict[str, Any], source_policy: str = "cas1-or-ni") -> dict[str, Any]:
    """Check only declared provenance fields, never the truth of journal rank."""
    value = reference.get("eligibility", {})
    if not isinstance(value, dict):
        value = {}
    if source_policy not in {"author-defined", "cas1-or-ni", "cas1-and-ni"}:
        raise ValueError("Unknown source policy.")
    if source_policy == "author-defined" and not value:
        return {"route": "not_requested", "provenance_fields_complete": True, "gaps": [], "external_verification_performed": False, "note": "No ranking policy was requested; source suitability and claim support still require review."}
    if source_policy == "author-defined" and value.get("route") in {"author_defined", "institutional", "discipline_specific"}:
        gaps = []
        if not str(value.get("criteria", "")).strip():
            gaps.append("author_or_institution_criteria_missing")
        if not str(value.get("basis", value.get("source_url", ""))).strip():
            gaps.append("criteria_assessment_basis_missing")
        return {"route": value.get("route"), "provenance_fields_complete": not gaps, "gaps": gaps, "external_verification_performed": False}
    gaps = []
    if value.get("status") != "verified":
        gaps.append("eligibility_not_recorded_as_verified")
    route = value.get("route")
    if source_policy == "cas1-and-ni" and route != "both":
        gaps.append("both_CAS_and_Nature_Index_routes_required")
    if route == "cas_major_zone1":
        gaps.extend(cas_provenance_fields(value))
    elif route == "nature_index":
        gaps.extend(ni_provenance_fields(value))
    elif route == "both":
        cas = value.get("cas", value.get("cas_major_zone1", {}))
        ni = value.get("nature_index", {})
        gaps.extend(cas_provenance_fields(cas if isinstance(cas, dict) else {}))
        gaps.extend(ni_provenance_fields(ni if isinstance(ni, dict) else {}))
    else:
        gaps.append("accepted_route_not_recorded_JCR_Q1_is_not_CAS_zone1")
    return {"route": route, "provenance_fields_complete": not gaps, "gaps": gaps, "external_verification_performed": False}


def bibliographic_gaps(reference: dict[str, Any], doi: str) -> list[str]:
    """Check source-type-appropriate fields without forcing journals onto all fields."""
    gaps = [field for field in ("title", "year", "language") if not reference.get(field)]
    if not (reference.get("authors") or reference.get("author") or reference.get("organization") or reference.get("issuing_body")):
        gaps.append("authors_or_issuing_body")
    if not (doi or reference.get("pmid") or reference.get("isbn") or reference.get("identifier") or public_url(reference.get("source_url"))):
        gaps.append("resolvable_or_local_source_identifier")
    source_type = reference.get("source_type") or reference.get("publication_type") or "journal_article"
    kind = re.sub(r"[\s-]+", "_", str(source_type).strip().lower())
    status = re.sub(r"[\s-]+", "_", str(reference.get("publication_status", "")).strip().lower())
    if kind in {"journal_article", "article", "review", "article_journal"}:
        if not reference.get("journal"):
            gaps.append("journal")
        if status not in {"online_first", "early_access"}:
            if not reference.get("volume"):
                gaps.append("volume")
            if not (reference.get("pages") or reference.get("page") or reference.get("article_number")):
                gaps.append("pages_or_article_number")
        elif not reference.get("online_date"):
            gaps.append("online_date")
    elif kind in {"book", "book_chapter", "monograph"} and not reference.get("publisher"):
        gaps.append("publisher")
    elif kind in {"conference_paper", "proceedings_article"} and not (reference.get("conference") or reference.get("proceedings")):
        gaps.append("conference_or_proceedings")
    return gaps


def numeric_citations(body: str) -> set[int]:
    result = set()
    for match in NUMERIC_CITATION.finditer(body):
        raw_grp = next((g for g in match.groups() if g is not None), "")
        content = unicodedata.normalize("NFKC", raw_grp).replace("～", "~").replace("〜", "~")
        for group in re.split(r"[,，;；]", content):
            bounds = re.split(r"\s*[~—–\-]\s*", group.strip())
            if len(bounds) == 1:
                result.add(int(bounds[0]))
            elif len(bounds) == 2:
                low, high = map(int, bounds)
                if 0 < low <= high and high - low <= 10000:
                    result.update(range(low, high + 1))
    return result


def load_reference_list(path: Path) -> list[dict[str, Any]]:
    value = json.loads(read_text_file(path))
    if isinstance(value, dict):
        value = value.get("references", value.get("items"))
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ValueError("References must be an array of objects or an object with references/items array.")
    return value


def is_new_reference(reference: dict[str, Any]) -> bool:
    return reference.get("is_new", True) is not False and reference.get("role") not in {"bridge_existing", "existing"}


def check_materials(prior: dict[str, Any], references: list[dict[str, Any]], draft: str, target: int | None = None, tolerance: int = 2, overlap_minimum: int = 40, source_policy: str = "author-defined") -> dict[str, Any]:
    prior_dois = set(prior.get("dois", []))
    prior_titles = set(prior.get("titles", []))
    issues = []
    prior_matches = []
    within_dois: dict[str, list[str]] = defaultdict(list)
    within_titles: dict[str, list[str]] = defaultdict(list)
    identity_new = set()
    reference_checks = []
    reading_counts: dict[str, int] = defaultdict(int)
    languages: dict[str, int] = defaultdict(int)
    reference_numbers: list[int] = []

    def issue(code: str, reference: str | None, detail: Any, severity: str = "warning") -> None:
        issues.append({"code": code, "reference": reference, "detail": detail, "severity": severity})

    for index, reference in enumerate(references, 1):
        rid = str(reference.get("id", reference.get("number", index)))
        value_number = reference.get("number", index)
        try:
            reference_numbers.append(int(value_number))
        except (ValueError, TypeError):
            issue("invalid_reference_number", rid, value_number)
        doi = normalize_doi(reference.get("doi") or reference.get("DOI"))
        title = title_string(reference.get("title"))
        normalized_title = normalize_title(title)
        if doi:
            within_dois[doi].append(rid)
        if normalized_title:
            within_titles[normalized_title].append(rid)
        matched = []
        if doi and doi in prior_dois:
            matched.append("doi")
        if normalized_title and normalized_title in prior_titles:
            matched.append("title")
        if matched:
            match = {"reference": rid, "doi": doi, "title": title, "matched_by": matched, "is_new": is_new_reference(reference)}
            prior_matches.append(match)
            issue("previously_used_reference", rid, match, "warning" if is_new_reference(reference) else "info")
        elif is_new_reference(reference):
            identity_new.add(doi or normalized_title or f"unresolved:{rid}")

        gaps = bibliographic_gaps(reference, doi)
        if gaps:
            issue("bibliographic_fields_incomplete", rid, gaps)

        reading = str(reference.get("reading_level", "missing"))
        reading_counts[reading] += 1
        languages[str(reference.get("language", "missing"))] += 1
        if reading in {"metadata_only", "title_only"}:
            issue("no_content_reading", rid, "Metadata/title only cannot support an empirical manuscript claim.")
        elif reading not in {"full_text", "relevant_sections", "abstract"}:
            issue("reading_level_missing_or_unrecognized", rid, reading)
        if not (reference.get("reading_source") or reference.get("content_source") or reference.get("text_source") or reference.get("local_text")):
            issue("reading_source_missing", rid, "Record the actual abstract/full-text source, not only the DOI metadata record.")
        eligibility = eligibility_provenance(reference, source_policy)
        if not eligibility["provenance_fields_complete"]:
            issue("eligibility_provenance_incomplete", rid, eligibility["gaps"])
        reference_checks.append({"reference": rid, "doi": doi, "normalized_title": normalized_title, "reading_level": reading, "is_new": is_new_reference(reference), "eligibility_provenance": eligibility})

    duplicates_doi = [{"doi": key, "references": value} for key, value in within_dois.items() if len(value) > 1]
    duplicates_title = [{"normalized_title": key, "references": value} for key, value in within_titles.items() if len(value) > 1]
    for item in duplicates_doi:
        issue("duplicate_candidate_doi", None, item)
    for item in duplicates_title:
        issue("duplicate_candidate_title", None, item)
    if len(set(reference_numbers)) != len(reference_numbers):
        issue("duplicate_reference_numbers", None, reference_numbers)
    if target is not None and not target - tolerance <= len(identity_new) <= target + tolerance:
        issue("new_reference_count_outside_requested_range", None, {"unique_new_count": len(identity_new), "target": target, "tolerance": tolerance})

    body, _ = split_body(draft)
    cited = numeric_citations(body)
    citation_report: dict[str, Any] = {"style": "numeric" if cited else "not_assessed", "cited_numbers": sorted(cited)}
    if cited:
        defined = set(reference_numbers)
        missing = sorted(cited - defined)
        uncited = sorted(defined - cited)
        citation_report.update({"undefined_citations": missing, "uncited_references": uncited})
        if missing:
            issue("undefined_numeric_citations", None, missing)
        if uncited:
            issue("uncited_references", None, uncited)
    else:
        citation_report["note"] = "No recognizable numeric citation style; author-year/reference linking requires manual checking."
    overlaps = overlap_candidates(body, prior.get("documents", []), minimum=overlap_minimum)
    if overlaps:
        issue("literal_body_overlap_candidates", None, len(overlaps))
    scope = prior.get("scope", {})
    if scope and not scope.get("scope_complete_for_supported_documents", True):
        issue("prior_inventory_scope_incomplete", None, {key: scope.get(key) for key in ("unsupported_files", "missing_paths", "errors")})
    needs_review = any(item["severity"] != "info" for item in issues)
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "graduate-skills-review-flags",
        "created_at": timestamp(),
        "status": "review_required" if needs_review else "no_machine_flags",
        "review_required": needs_review,
        "semantic_review_required": True,
        "external_verification_performed": False,
        "source_policy": source_policy,
        "reference_target": target,
        "summary": {"selected_count": len(references), "declared_new_count": sum(is_new_reference(r) for r in references), "unique_new_count": len(identity_new), "previous_reference_matches": len(prior_matches), "duplicate_doi_groups": len(duplicates_doi), "duplicate_title_groups": len(duplicates_title), "literal_overlap_candidates": len(overlaps), "reading_levels": dict(reading_counts), "languages": dict(languages)},
        "prior_reference_matches": prior_matches,
        "duplicate_candidate_dois": duplicates_doi,
        "duplicate_candidate_titles": duplicates_title,
        "reference_checks": reference_checks,
        "numeric_citations": citation_report,
        "body_overlap_candidates": overlaps,
        "issues": issues,
        "limitations": [
            "Journal fields were inspected for provenance completeness only; external rank/list membership was not verified by this program.",
            "No literal overlap candidates does not establish semantic non-duplication or novelty.",
            "A literal overlap candidate may be an allowed shared conclusion; assess its mechanism, data, substrate, and chapter role manually.",
            "Claim-to-source support, technical accuracy, denominator validity, taxonomy, and causality require reading the actual sources.",
        ],
    }


def doctor(skills_root: Path, require_nature: bool = False) -> dict[str, Any]:
    """Check the standalone installation and optional Nature adapters.

    ``required`` and ``required_available`` retain their original meaning for
    clients of version 1.0: the three primary Nature adapters.  They are not a
    prerequisite for standalone operation unless require_nature is requested.
    """
    skills_root = skills_root.expanduser().resolve()
    required = {name: (skills_root / name / "SKILL.md").is_file() for name in REQUIRED_SKILLS}
    optional = {name: (skills_root / name / "SKILL.md").is_file() for name in OPTIONAL_SKILLS}
    core = {
        "skill_entrypoint": (Path(__file__).resolve().parents[1] / "SKILL.md").is_file(),
        "audit_helper": Path(__file__).is_file(),
        "python_supported": sys.version_info >= (3, 11),
    }
    adapters = {**required, **optional}
    research_adapters = {name: (skills_root / name / "SKILL.md").is_file() for name in RESEARCH_ADAPTERS}
    core_available = all(core.values())
    nature_available = all(required.values())
    return {
        "kind": "graduate-skills-dependency-check",
        "skills_root": str(skills_root),
        "core": core,
        "core_available": core_available,
        "required": required,
        "optional": optional,
        "required_available": nature_available,
        "optional_adapters": adapters,
        "research_adapters": research_adapters,
        "missing_adapters": sorted(name for name, available in adapters.items() if not available),
        "require_nature": require_nature,
        "operational_mode": "nature_enhanced" if nature_available else "standalone",
        "ready": core_available and (nature_available or not require_nature),
        "note": "All third-party suites are optional. Legacy required fields describe the three primary Nature adapters only. Checks installed entrypoint paths and Python; tool connectivity, credentials, runtime packages, journal eligibility, and source content are not tested.",
    }


def write_json(path: Path, value: Any, protected: list[Path] | None = None) -> None:
    resolved = path.expanduser().resolve()
    if protected and resolved in {item.expanduser().resolve() for item in protected}:
        raise ValueError("Output must not overwrite a source manuscript, reference file, or prior inventory.")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Offline manuscript/reference review flags; external and semantic verification remain manual.")
    commands = cli.add_subparsers(dest="command", required=True)
    health = commands.add_parser("doctor", help="Check standalone readiness and optional Nature Skill entrypoints.")
    health.add_argument("--skills-root", type=Path, default=Path(__file__).resolve().parents[2])
    health.add_argument("--require-nature", action="store_true", help="Require the three primary Nature adapters; otherwise standalone mode is valid.")
    inv = commands.add_parser("inventory", help="Inventory explicit prior files/directories without modifying them.")
    inv.add_argument("--paths", nargs="+", required=True)
    inv.add_argument("--exclude", nargs="*", default=[], help="Explicit files/directories omitted from the prior corpus, e.g. the current draft and candidate references.")
    inv.add_argument("--out", type=Path, required=True)
    check = commands.add_parser("check", help="Flag candidate reference and body overlap issues without rewriting text.")
    check.add_argument("--prior", type=Path, required=True)
    check.add_argument("--references", type=Path, required=True)
    check.add_argument("--draft", type=Path, required=True)
    check.add_argument("--out", type=Path, required=True)
    check.add_argument("--target", type=int, default=None, help="Requested new-reference count; omitted means no universal count is enforced.")
    check.add_argument("--source-policy", choices=("author-defined", "cas1-or-ni", "cas1-and-ni"), default="author-defined", help="Author/discipline policy by default; journal ranking profiles are explicit options.")
    check.add_argument("--tolerance", type=int, default=2)
    check.add_argument("--overlap-minimum", type=int, default=40)
    return cli


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "doctor":
            result = doctor(args.skills_root, args.require_nature)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["ready"] else 1
        if args.command == "inventory":
            result = build_inventory(args.paths, args.out, args.exclude)
            explicit_sources = [Path(value).expanduser().resolve() for value in args.paths if Path(value).expanduser().is_file()]
            write_json(args.out, result, explicit_sources)
            summary = {"out": str(args.out.resolve()), "files_read": len(result["documents"]), "unique_dois": len(result["dois"]), "normalized_titles": len(result["titles"]), "scope_complete_for_supported_documents": result["scope"]["scope_complete_for_supported_documents"]}
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0
        if (args.target is not None and args.target < 0) or args.tolerance < 0 or args.overlap_minimum < 10:
            raise ValueError("Target/tolerance must be nonnegative; overlap minimum must be at least 10 characters.")
        prior = json.loads(read_text_file(args.prior))
        if not isinstance(prior, dict) or prior.get("kind") not in {"graduate-skills-inventory", "graduated-skills-inventory"}:
            raise ValueError("--prior must be an inventory generated by this helper.")
        references = load_reference_list(args.references)
        draft = read_document(args.draft)["body_text"]
        result = check_materials(prior, references, draft, args.target, args.tolerance, args.overlap_minimum, args.source_policy)
        write_json(args.out, result, [args.prior, args.references, args.draft])
        print(json.dumps({"out": str(args.out.resolve()), "status": result["status"], "summary": result["summary"], "semantic_review_required": True, "external_verification_performed": False}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, UnicodeError, zipfile.BadZipFile, ET.ParseError, KeyError) as error:
        print(json.dumps({"status": "input_or_output_error", "error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
