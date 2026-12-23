#!/usr/bin/env python3
"""Deterministic local audit for paper-close-reading ledgers and reading notes.

Pure Python standard library, offline, no model/network calls.
The JSON report emits only rule codes, item identifiers and counts — never
long claim or manuscript text.

Exit codes:
    0 -> valid (no hard errors)
    1 -> hard audit errors found
    2 -> usage, IO or JSON parse error
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import unquote

MODES = {"quick", "deep", "extend", "focused"}
MATERIAL_LEVELS = {
    "fulltext_figures",
    "fulltext_no_figures",
    "partial_pages",
    "abstract_only",
}
CLAIM_TYPES = {
    "descriptive",
    "correlational",
    "predictive",
    "causal",
    "mechanistic",
    "generalization",
    "other",
}
SUPPORT_LEVELS = {"supported", "partly_supported", "unsupported", "not_assessed"}
ALIGNMENT_ISSUES = {
    "none",
    "direction",
    "magnitude",
    "population",
    "outcome",
    "timepoint",
    "causal_overreach",
    "selective_reporting",
    "scope",
    "uncertainty",
}
RATIONALE_SOURCES = {"author_text", "analyst_inference", "not_reported"}
PRIORITIES = {"high", "medium", "low"}
NUMERIC_BASES = {"sourced", "estimated_assumption", "none"}
IMG_EXTS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".tif", ".tiff",
}
MD_IMG_RE = re.compile(r"!\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\s*\)")
HTML_IMG_RE = re.compile(
    r"<img\b[^>]*?\bsrc\s*=\s*(?:\"([^\"]+)\"|'([^']+)')",
    re.IGNORECASE,
)
PLACEHOLDER_RE = re.compile(r"\{\{[^{}]+\}\}|\[待填\]|\[TODO\]")
EQUIV_HINT_RE = re.compile(r"等效|等价|无差异|没有差异|non[- ]?inferior|equivalen", re.I)

DISCLAIMER = (
    "本报告仅核对台账声明的一致性与笔记图像链接/占位符完整性，"
    "不验证论文科学真假、不复现实验、不判断学术价值；输出仅含规则码与编号/路径标识。"
)


def _text(v: Any) -> str:
    return v.strip() if isinstance(v, str) else ""


def _is_nonempty_str(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _err(code: str, item_id: str, errors: list[dict[str, str]]) -> None:
    errors.append({"code": code, "item_id": item_id})


def audit_ledger(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    if not isinstance(data, dict):
        _err("LEDGER_NOT_OBJECT", "root", errors)
        return {"errors": errors, "warnings": warnings, "summary": {}}

    mode = data.get("mode")
    material = data.get("material_level")
    if mode not in MODES:
        _err("INVALID_MODE", str(mode)[:40], errors)
    if material not in MATERIAL_LEVELS:
        _err("INVALID_MATERIAL_LEVEL", str(material)[:40], errors)
    if not _is_nonempty_str(data.get("paper_id")):
        _err("PAPER_ID_MISSING", "paper_id", errors)
    if "coverage_note" not in data or not isinstance(data["coverage_note"], str):
        _err("COVERAGE_NOTE_FIELD_MISSING", "coverage_note", errors)

    if material == "abstract_only" and mode in {"deep", "extend"}:
        _err("ABSTRACT_ONLY_MODE_OVERFLOW", f"{mode}@{material}", errors)
    if material in {"partial_pages", "fulltext_no_figures"} and not _is_nonempty_str(
        data.get("coverage_note")
    ):
        _err("COVERAGE_NOTE_REQUIRED", str(material), errors)

    no_extension = data.get("no_extension") is True

    # ---- D decisions ----
    decisions = data.get("decisions", [])
    if not isinstance(decisions, list):
        _err("DECISIONS_NOT_LIST", "decisions", errors)
        decisions = []
    coverage_exception = _is_nonempty_str(data.get("coverage_exception"))
    if mode in {"deep", "extend"} and not decisions and not coverage_exception:
        _err("DEEP_DECISIONS_EMPTY", "decisions", errors)

    seen_d: set[str] = set()
    for i, d in enumerate(decisions):
        if not isinstance(d, dict):
            _err("DECISION_NOT_OBJECT", f"index:{i}", errors)
            continue
        did = _text(d.get("decision_id")) or f"index:{i}"
        if did in seen_d:
            _err("DUPLICATE_ID", did, errors)
        seen_d.add(did)
        for field in ("problem", "choice", "alternative", "alternative_cost"):
            if not _is_nonempty_str(d.get(field)):
                _err("DECISION_REQUIRED_FIELD_MISSING", f"{did}.{field}", errors)
        rs = d.get("rationale_source")
        if rs not in RATIONALE_SOURCES:
            _err("INVALID_RATIONALE_SOURCE", did, errors)
        elif rs == "author_text":
            if not (
                _is_nonempty_str(d.get("rationale_quote"))
                and _is_nonempty_str(d.get("rationale_locator"))
            ):
                _err("AUTHOR_RATIONALE_UNCITED", did, errors)
        elif rs == "analyst_inference":
            if not _is_nonempty_str(d.get("inference_basis")):
                _err("INFERENCE_BASIS_MISSING", did, errors)

    # ---- C claims ----
    claims = data.get("claims", [])
    if not isinstance(claims, list):
        _err("CLAIMS_NOT_LIST", "claims", errors)
        claims = []
    if mode in {"deep", "extend"} and not claims and not coverage_exception:
        _err("DEEP_CLAIMS_EMPTY", "claims", errors)

    claim_status: dict[str, str] = {}
    support_counts: Counter[str] = Counter()
    for i, c in enumerate(claims):
        if not isinstance(c, dict):
            _err("CLAIM_NOT_OBJECT", f"index:{i}", errors)
            continue
        cid = _text(c.get("claim_id")) or f"index:{i}"
        if cid in claim_status:
            _err("DUPLICATE_ID", cid, errors)
        claim_status[cid] = str(c.get("support_level"))

        ctype = c.get("claim_type")
        support = c.get("support_level")
        issue = c.get("alignment_issue")
        if ctype not in CLAIM_TYPES:
            _err("INVALID_CLAIM_TYPE", cid, errors)
        if support not in SUPPORT_LEVELS:
            _err("INVALID_SUPPORT_LEVEL", cid, errors)
        if issue not in ALIGNMENT_ISSUES:
            _err("INVALID_ALIGNMENT_ISSUE", cid, errors)
            issue = None
        support_counts[str(support)] += 1

        if not _is_nonempty_str(c.get("location")):
            _err("CLAIM_LOCATION_MISSING", cid, errors)
        if not _is_nonempty_str(c.get("observation")):
            _err("CLAIM_OBSERVATION_MISSING", cid, errors)
        for layer_field in ("author_interpretation", "analyst_inference"):
            if layer_field not in c or not isinstance(c[layer_field], str):
                _err("CLAIM_LAYER_FIELD_MISSING", f"{cid}.{layer_field}", errors)

        ev = c.get("evidence_ids")
        has_ev = isinstance(ev, list) and len(ev) > 0 and all(_is_nonempty_str(x) for x in ev)
        if not isinstance(ev, list):
            _err("EVIDENCE_IDS_NOT_LIST", cid, errors)

        if support == "supported":
            if not has_ev or issue != "none":
                _err("SUPPORTED_CLAIM_INCONSISTENT", cid, errors)
        elif support == "partly_supported":
            if not has_ev or issue in (None, "none"):
                _err("PARTIAL_CLAIM_NEEDS_ISSUE", cid, errors)
        elif support == "unsupported":
            if issue in (None, "none"):
                _err("UNSUPPORTED_CLAIM_NEEDS_ISSUE", cid, errors)

        if support != "supported" and not _is_nonempty_str(c.get("next_check")):
            _err("NEXT_CHECK_MISSING", cid, warnings)

        if ctype in {"causal", "mechanistic"} and support == "supported" and not _is_nonempty_str(
            c.get("causal_safeguard")
        ):
            _err("CAUSAL_SAFEGUARD_UNSTATED", cid, warnings)

        summary = c.get("claim_summary") if isinstance(c.get("claim_summary"), str) else ""
        is_equiv = c.get("equivalence_claim") is True or bool(EQUIV_HINT_RE.search(summary))
        if is_equiv and support == "supported":
            margin = c.get("equivalence_margin")
            margin_ok = isinstance(margin, (int, float)) and not isinstance(margin, bool) and margin > 0
            ci_ok = c.get("ci_within_margin") is True
            if not (margin_ok and ci_ok):
                _err("EQUIVALENCE_WITHOUT_MARGIN", cid, errors)

    # ---- A actions ----
    actions = data.get("actions", [])
    if not isinstance(actions, list):
        _err("ACTIONS_NOT_LIST", "actions", errors)
        actions = []
    if no_extension and actions:
        _err("ACTIONS_AGAINST_USER_REQUEST", "actions", errors)

    seen_a: set[str] = set()
    for i, a in enumerate(actions):
        if not isinstance(a, dict):
            _err("ACTION_NOT_OBJECT", f"index:{i}", errors)
            continue
        aid = _text(a.get("action_id")) or f"index:{i}"
        if aid in seen_a:
            _err("DUPLICATE_ID", aid, errors)
        seen_a.add(aid)

        gap = _text(a.get("source_gap"))
        if not gap or claim_status.get(gap) in (None, "supported"):
            _err("ACTION_GAP_NOT_TRACEABLE", aid, errors)

        for field in (
            "hypothesis",
            "first_step",
            "control_or_baseline",
            "supporting_outcome",
            "weakening_outcome",
            "stop_or_drop_condition",
            "transfer_boundary",
            "deliverable",
        ):
            if not _is_nonempty_str(a.get(field)):
                _err("ACTION_REQUIRED_FIELD_MISSING", f"{aid}.{field}", errors)

        if (
            _is_nonempty_str(a.get("supporting_outcome"))
            and _text(a.get("supporting_outcome")) == _text(a.get("weakening_outcome"))
        ):
            _err("ACTION_FALSIFICATION_NOT_DISTINCT", aid, errors)

        if a.get("priority") not in PRIORITIES:
            _err("INVALID_ACTION_PRIORITY", aid, errors)

        nb = a.get("numeric_basis", "none")
        if nb not in NUMERIC_BASES:
            _err("INVALID_NUMERIC_BASIS", aid, errors)
        elif nb == "sourced" and not _is_nonempty_str(a.get("numeric_source_locator")):
            _err("NUMERIC_SOURCE_LOCATOR_MISSING", aid, errors)

    return {
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "mode": mode,
            "material_level": material,
            "decision_count": len(decisions),
            "claim_count": len(claims),
            "support_counts": dict(sorted(support_counts.items())),
            "action_count": len(actions),
        },
    }


def _extract_image_targets(text: str) -> list[str]:
    targets: list[str] = []
    for m in MD_IMG_RE.finditer(text):
        t = m.group(1) if m.group(1) is not None else m.group(2)
        if t:
            targets.append(t.strip())
    for m in HTML_IMG_RE.finditer(text):
        t = m.group(1) if m.group(1) is not None else m.group(2)
        if t:
            targets.append(t.strip())
    return targets


def _is_remote(target: str) -> bool:
    low = target.strip().lower()
    return low.startswith(("http://", "https://", "data:", "mailto:", "//"))


def audit_notes(
    note_paths: list[Path], images_dirs: list[Path]
) -> tuple[dict[str, Any], dict[str, Any]]:
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    referenced_local: set[Path] = set()
    broken_refs: list[dict[str, str]] = []
    per_note: list[dict[str, Any]] = []
    remote_image_count = 0

    for note in sorted(set(p.resolve() for p in note_paths)):
        try:
            text = note.read_text(encoding="utf-8", errors="replace")
        except OSError:
            _err("NOTE_UNREADABLE", note.name, errors)
            continue

        note_broken: list[str] = []
        note_local_count = 0
        for raw in _extract_image_targets(text):
            target = raw.split("#", 1)[0].split("?", 1)[0].strip()
            if not target:
                continue
            if _is_remote(raw):
                remote_image_count += 1
                continue
            clean_rel = unquote(target)
            p = Path(clean_rel)
            full = p if p.is_absolute() else (note.parent / p)
            resolved = full.resolve()
            note_local_count += 1
            referenced_local.add(resolved)
            if not resolved.is_file():
                note_broken.append(raw)
                broken_refs.append({"note": note.name, "target": raw})
                _err("BROKEN_IMAGE_REF", f"{note.name}:{raw}", errors)

        ph_lines = [str(idx) for idx, line in enumerate(text.splitlines(), start=1) if PLACEHOLDER_RE.search(line)]
        for ln in ph_lines:
            _err("UNRESOLVED_PLACEHOLDER", f"{note.name}:L{ln}", errors)

        per_note.append(
            {
                "note": note.name,
                "local_image_refs": note_local_count,
                "broken_count": len(note_broken),
                "placeholder_lines": ph_lines,
            }
        )

    disk_images: set[Path] = set()
    for d in images_dirs:
        if not d.is_dir():
            continue
        for f in d.rglob("*"):
            if f.is_file() and f.suffix.lower() in IMG_EXTS:
                disk_images.add(f.resolve())

    orphans = sorted(disk_images - referenced_local)
    for img in orphans:
        # Keep identifier compact and non-prose: use path relative to cwd if possible, else name + parent
        try:
            ident = img.relative_to(Path.cwd().resolve()).as_posix()
        except ValueError:
            ident = f"{img.parent.name}/{img.name}"
        _err("ORPHAN_LOCAL_IMAGE", ident, errors)

    result = {
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "notes_scanned": len(note_paths),
            "local_image_refs_total": sum(n["local_image_refs"] for n in per_note),
            "remote_image_refs_skipped": remote_image_count,
            "disk_local_images": len(disk_images),
            "orphan_count": len(orphans),
            "broken_ref_count": len(broken_refs),
            "per_note": per_note,
        },
    }
    return result, {"orphans": len(orphans), "broken": len(broken_refs)}


def run_audit(
    ledger_path: Path | None = None,
    note_paths: list[Path] | None = None,
    note_dir: Path | None = None,
    images_dir: Path | None = None,
) -> tuple[dict[str, Any], int]:
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    ledger_summary: dict[str, Any] | None = None
    figure_summary: dict[str, Any] | None = None

    if ledger_path is not None:
        try:
            raw = json.loads(ledger_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            raise RuntimeError(f"cannot read ledger: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"invalid ledger JSON: {exc}") from exc
        lr = audit_ledger(raw)
        errors.extend(lr["errors"])
        warnings.extend(lr["warnings"])
        ledger_summary = lr["summary"]

    notes: list[Path] = list(note_paths or [])
    if note_dir is not None:
        if not note_dir.is_dir():
            raise RuntimeError(f"note_dir does not exist: {note_dir}")
        notes.extend(sorted(note_dir.glob("*.md")))

    resolved_notes = sorted(set(p.resolve() for p in notes))
    if notes or images_dir is not None:
        imgs_dirs: list[Path] = []
        if images_dir is not None:
            imgs_dirs.append(images_dir)
        else:
            for n in resolved_notes:
                candidate = n.parent / "imgs"
                if candidate.is_dir() and candidate not in imgs_dirs:
                    imgs_dirs.append(candidate)
        fr, _counts = audit_notes(resolved_notes, imgs_dirs)
        errors.extend(fr["errors"])
        warnings.extend(fr["warnings"])
        figure_summary = fr["summary"]

    valid = not errors
    status = "AUDIT_INVALID" if not valid else ("AUDIT_WITH_WARNINGS" if warnings else "AUDIT_OK")
    report = {
        "schema_version": "1.0",
        "valid": valid,
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "ledger_summary": ledger_summary,
        "figure_summary": figure_summary,
        "disclaimer": DISCLAIMER,
    }
    return report, (0 if valid else 1)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Audit paper-close-reading ledger and note figures offline.")
    p.add_argument("--ledger", help="Path to reading ledger JSON")
    p.add_argument("--note", action="append", help="Path to a note Markdown file (repeatable)")
    p.add_argument("--note-dir", help="Directory containing note *.md files (scans all of them)")
    p.add_argument("--images-dir", help="Local images directory to check for orphan images")
    p.add_argument("-o", "--out", help="Write JSON report to this file")
    p.add_argument("--force", action="store_true", help="Allow overwriting an existing output file")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not (args.ledger or args.note or args.note_dir or args.images_dir):
        print("error: provide at least one of --ledger, --note, --note-dir, --images-dir", file=sys.stderr)
        return 2
    try:
        report, rc = run_audit(
            ledger_path=Path(args.ledger) if args.ledger else None,
            note_paths=[Path(x) for x in (args.note or [])],
            note_dir=Path(args.note_dir) if args.note_dir else None,
            images_dir=Path(args.images_dir) if args.images_dir else None,
        )
        payload = json.dumps(report, ensure_ascii=False, indent=2)
        if args.out:
            out = Path(args.out)
            if out.exists() and not args.force:
                print(f"error: output exists (use --force to overwrite): {out}", file=sys.stderr)
                return 2
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(payload + "\n", encoding="utf-8", newline="\n")
        print(payload)
        return rc
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
