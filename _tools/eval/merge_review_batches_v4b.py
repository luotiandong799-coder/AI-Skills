#!/usr/bin/env python3
"""Safe, atomic, fail-closed merger for parallel real_v4b v2 independent review batch files.

Validates all input batch JSON files in memory before touching answer_review_v4b.json:
- Rejects unknown case_id, duplicate reviewed case_id across batches, or duplicate case_id within a batch.
- Rejects mismatched benchmark_version, schema, or immutable bindings
  (suite, split, scenario_id, scenario_signature, expected_sha256, answer_basis_sha256).
- Requires expected_sha256, answer_basis_sha256, and scenario_id on every non-pending batch item.
- Verifies live disk hash parity against suites_v4b/ and provenance_v4b.json (unless --no-disk-check).
- Forbids overwriting any target item that is already non-pending.
- Enforces strict approve/reject field completeness (reviewer, ISO-8601 reviewed_at, notes).
- Recomputes header reviewed_count / pending_count and writes atomically (or validates only with --dry-run).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
SPLITS = ("train", "val", "holdout")
BINDING_FIELDS = (
    "suite",
    "split",
    "scenario_id",
    "scenario_signature",
    "expected_sha256",
    "answer_basis_sha256",
)
REQUIRED_BATCH_BINDINGS = ("scenario_id", "expected_sha256", "answer_basis_sha256")
PLACEHOLDER_REVIEWERS = frozenset({"", "todo", "tbd", "n/a", "none", "null", "unknown", "<独立审查者唯一标识>"})


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _is_valid_iso_timestamp(value: object) -> bool:
    if not isinstance(value, str):
        return False
    s = value.strip()
    if not s or "T" not in s:
        return False
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt.datetime.fromisoformat(s)
        return True
    except ValueError:
        return False


def _load_disk_hashes(repo_root: Path) -> tuple[dict[str, tuple[str, str]], list[str]]:
    """Return ({case_id: (expected_sha256, answer_basis_sha256)}, errors)."""
    eval_dir = Path(repo_root) / "_tools" / "eval"
    suite_root = eval_dir / "suites_v4b"
    prov_path = suite_root / "provenance_v4b.json"
    if not suite_root.is_dir():
        return {}, [f"missing suites_v4b directory: {suite_root}"]
    if not prov_path.is_file():
        return {}, [f"missing provenance_v4b.json: {prov_path}"]

    provenance = json.loads(prov_path.read_text(encoding="utf-8"))
    disk_map: dict[str, tuple[str, str]] = {}
    errors: list[str] = []

    for suite_dir in sorted(p for p in suite_root.glob("real_v4b_*") if p.is_dir()):
        sname = suite_dir.name
        prov_cases = (provenance.get(sname) or {}).get("cases") or {}
        for sp in SPLITS:
            fp = suite_dir / f"{sp}.json"
            if not fp.is_file():
                continue
            for row in json.loads(fp.read_text(encoding="utf-8")):
                cid = str(row.get("id") or "")
                pm = prov_cases.get(cid)
                if not pm or "answer_basis" not in pm:
                    errors.append(f"disk provenance missing answer_basis for {sname}/{sp}/{cid}")
                    continue
                exp_sha = sha256_text(canonical_json(row.get("expected")))
                basis_sha = sha256_text(canonical_json(pm["answer_basis"]))
                disk_map[cid] = (exp_sha, basis_sha)
    return disk_map, errors


def _target_is_pending(item: dict) -> bool:
    return (
        item.get("review_status") == "pending"
        and item.get("decision") is None
        and item.get("reviewer") is None
        and item.get("reviewed_at") is None
    )


def _batch_item_is_untouched_pending(item: dict) -> bool:
    return (
        item.get("review_status") == "pending"
        and not item.get("decision")
        and not item.get("reviewer")
        and not item.get("reviewed_at")
    )


def _validate_reviewed_fields(item: dict, label: str, forbidden_reviewers: set[str]) -> list[str]:
    errs: list[str] = []
    rs = item.get("review_status")
    dec = item.get("decision")
    if rs == "approved":
        if dec != "approve":
            errs.append(f"{label}: review_status='approved' requires decision='approve' (got {dec!r})")
    elif rs == "rejected":
        if dec != "reject":
            errs.append(f"{label}: review_status='rejected' requires decision='reject' (got {dec!r})")
    else:
        errs.append(f"{label}: invalid review_status={rs!r} (expected 'approved' or 'rejected')")

    reviewer = item.get("reviewer")
    if not isinstance(reviewer, str) or reviewer.strip().casefold() in PLACEHOLDER_REVIEWERS:
        errs.append(f"{label}: invalid or placeholder reviewer={reviewer!r}")
    elif reviewer.strip().casefold() in forbidden_reviewers:
        errs.append(f"{label}: forbidden reviewer (author/conflict-of-interest): {reviewer!r}")

    if not _is_valid_iso_timestamp(item.get("reviewed_at")):
        errs.append(f"{label}: invalid ISO-8601 reviewed_at={item.get('reviewed_at')!r}")

    notes = item.get("notes")
    if not isinstance(notes, str) or len(notes.strip()) < 4:
        errs.append(f"{label}: notes must be a non-empty rationale (>=4 chars)")
    return errs


def merge_review_batches(
    *,
    repo_root: Path = REPO_ROOT,
    target_path: Path | None = None,
    batch_paths: list[Path],
    out_path: Path | None = None,
    check_disk: bool = True,
    dry_run: bool = False,
    forbid_reviewers: list[str] | None = None,
) -> dict:
    eval_dir = Path(repo_root) / "_tools" / "eval"
    t_path = Path(target_path) if target_path else eval_dir / "answer_review_v4b.json"
    dest_path = Path(out_path) if out_path else t_path

    if not batch_paths:
        return {"ok": False, "errors": ["no batch JSON files supplied"], "applied_count": 0}
    if not t_path.is_file():
        return {"ok": False, "errors": [f"target review file not found: {t_path}"], "applied_count": 0}

    target_data = json.loads(t_path.read_text(encoding="utf-8"))
    target_version = target_data.get("benchmark_version")
    target_schema = target_data.get("schema")
    target_items = list(target_data.get("items") or [])
    target_by_id: dict[str, dict] = {}
    errors: list[str] = []

    for it in target_items:
        cid = str(it.get("case_id") or "")
        if not cid or cid in target_by_id:
            errors.append(f"target review file has missing or duplicate case_id={cid!r}")
        else:
            target_by_id[cid] = it

    disk_hashes: dict[str, tuple[str, str]] = {}
    if check_disk:
        disk_hashes, disk_errs = _load_disk_hashes(repo_root)
        errors.extend(disk_errs)

    forbidden_set = {r.strip().casefold() for r in (forbid_reviewers or []) if r and r.strip()}
    staged_updates: dict[str, tuple[str, dict]] = {}
    skipped_pending = 0
    per_batch_counts: list[dict] = []

    for bp in batch_paths:
        bpath = Path(bp)
        bname = bpath.name
        if not bpath.is_file():
            errors.append(f"batch file not found: {bpath}")
            continue
        try:
            raw = json.loads(bpath.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{bname}: invalid JSON: {exc}")
            continue

        if isinstance(raw, dict):
            if raw.get("schema") is not None and raw.get("schema") != target_schema:
                errors.append(f"{bname}: schema mismatch {raw.get('schema')!r} != {target_schema!r}")
            if raw.get("benchmark_version") is not None and raw.get("benchmark_version") != target_version:
                errors.append(
                    f"{bname}: benchmark_version mismatch {raw.get('benchmark_version')!r} != {target_version!r}"
                )
            b_items = raw.get("items")
            if not isinstance(b_items, list):
                errors.append(f"{bname}: dict batch payload must contain list field 'items'")
                continue
        elif isinstance(raw, list):
            b_items = raw
        else:
            errors.append(f"{bname}: batch payload must be a JSON list or object with 'items'")
            continue

        seen_in_batch: set[str] = set()
        b_approved = 0
        b_rejected = 0
        b_skipped = 0

        for idx, entry in enumerate(b_items, start=1):
            if not isinstance(entry, dict):
                errors.append(f"{bname}[{idx}]: entry must be a JSON object")
                continue
            cid = str(entry.get("case_id") or "").strip()
            label = f"{bname}/{cid or f'#{idx}'}"
            if not cid:
                errors.append(f"{label}: missing case_id")
                continue
            if cid in seen_in_batch:
                errors.append(f"{label}: duplicate case_id inside same batch file")
                continue
            seen_in_batch.add(cid)

            if _batch_item_is_untouched_pending(entry):
                skipped_pending += 1
                b_skipped += 1
                continue

            if cid not in target_by_id:
                errors.append(f"{label}: unknown case_id not present in target review manifest")
                continue
            t_item = target_by_id[cid]

            if not _target_is_pending(t_item):
                errors.append(
                    f"{label}: refusing to overwrite non-pending target item (status={t_item.get('review_status')!r}, reviewer={t_item.get('reviewer')!r})"
                )
                continue

            if cid in staged_updates:
                prev_src = staged_updates[cid][0]
                errors.append(f"{label}: duplicate reviewed case_id conflicts with earlier batch {prev_src}")
                continue

            for req_k in REQUIRED_BATCH_BINDINGS:
                if not entry.get(req_k):
                    errors.append(f"{label}: missing required binding field {req_k!r}")

            for bf in BINDING_FIELDS:
                if entry.get(bf) is not None and entry.get(bf) != t_item.get(bf):
                    errors.append(
                        f"{label}: binding mismatch on {bf} (batch={entry.get(bf)!r} != target={t_item.get(bf)!r})"
                    )

            if check_disk:
                if cid not in disk_hashes:
                    errors.append(f"{label}: case_id missing from suites_v4b on disk")
                else:
                    disk_exp, disk_basis = disk_hashes[cid]
                    if t_item.get("expected_sha256") != disk_exp or entry.get("expected_sha256") != disk_exp:
                        errors.append(f"{label}: expected_sha256 drift against live suites_v4b disk file")
                    if t_item.get("answer_basis_sha256") != disk_basis or entry.get("answer_basis_sha256") != disk_basis:
                        errors.append(f"{label}: answer_basis_sha256 drift against live provenance_v4b.json")

            field_errs = _validate_reviewed_fields(entry, label, forbidden_set)
            if field_errs:
                errors.extend(field_errs)
                continue

            staged_updates[cid] = (
                bname,
                {
                    "review_status": entry["review_status"],
                    "reviewer": entry["reviewer"].strip(),
                    "reviewed_at": entry["reviewed_at"].strip(),
                    "decision": entry["decision"],
                    "notes": entry["notes"].strip(),
                },
            )
            if entry["review_status"] == "approved":
                b_approved += 1
            else:
                b_rejected += 1

        per_batch_counts.append({
            "file": bname,
            "approved": b_approved,
            "rejected": b_rejected,
            "skipped_pending": b_skipped,
        })

    if errors:
        return {
            "ok": False,
            "dry_run": dry_run,
            "applied_count": 0,
            "skipped_pending": skipped_pending,
            "error_count": len(errors),
            "errors": errors[:50],
            "batches": per_batch_counts,
        }

    # Build updated copy in memory and recompute header counters
    new_items = []
    for it in target_items:
        cid = str(it.get("case_id"))
        copied = dict(it)
        if cid in staged_updates:
            copied.update(staged_updates[cid][1])
        new_items.append(copied)

    approved_total = sum(1 for x in new_items if x.get("review_status") == "approved")
    rejected_total = sum(1 for x in new_items if x.get("review_status") == "rejected")
    pending_total = sum(1 for x in new_items if x.get("review_status") == "pending")
    reviewed_total = approved_total + rejected_total

    merged_payload = dict(target_data)
    merged_payload["reviewed_count"] = reviewed_total
    merged_payload["pending_count"] = pending_total
    merged_payload["items"] = new_items

    if not dry_run:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = dest_path.with_suffix(dest_path.suffix + ".tmp")
        tmp_path.write_text(
            json.dumps(merged_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        os.replace(tmp_path, dest_path)

    return {
        "ok": True,
        "dry_run": dry_run,
        "target_path": str(dest_path),
        "applied_count": len(staged_updates),
        "skipped_pending": skipped_pending,
        "approved_total": approved_total,
        "rejected_total": rejected_total,
        "reviewed_count": reviewed_total,
        "pending_count": pending_total,
        "total_items": len(new_items),
        "errors": [],
        "batches": per_batch_counts,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Safely merge parallel real_v4b v2 review batch JSON files.")
    ap.add_argument("--repo-root", default=str(REPO_ROOT))
    ap.add_argument("--target", default=None, help="Defaults to _tools/eval/answer_review_v4b.json")
    ap.add_argument("--out", default=None, help="Optional alternate output path (defaults to --target)")
    ap.add_argument("--batches", nargs="+", required=True, help="One or more batch review JSON files")
    ap.add_argument("--forbid-reviewer", action="append", default=[], help="Reject conflict-of-interest reviewer IDs")
    ap.add_argument("--no-disk-check", action="store_true", help="Skip live suites_v4b/provenance hash check")
    ap.add_argument("--dry-run", action="store_true", help="Validate everything without modifying target file")
    args = ap.parse_args()

    res = merge_review_batches(
        repo_root=Path(args.repo_root),
        target_path=Path(args.target) if args.target else None,
        batch_paths=[Path(p) for p in args.batches],
        out_path=Path(args.out) if args.out else None,
        check_disk=not args.no_disk_check,
        dry_run=args.dry_run,
        forbid_reviewers=args.forbid_reviewer,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
