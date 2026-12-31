#!/usr/bin/env python3
"""Fail-closed importer for web/desktop NEON independent review replies.

Accepts raw Markdown replies (containing ```json ... ``` blocks) or pure JSON files
in either:
  1. Compact NEON schema (`wb.rsi.neon_compact_review.v1`) with `batch`, `pack_sha256`,
     `reviewer`, `reviewed_at`, and `verdicts: [{case_id, decision, notes}, ...]`.
  2. Full batch schema (`wb.rsi.answer_review.v1` or list of full review items).

Security & anti-tampering guarantees:
- Recomputes the exact expected `pack_sha256` from live `answer_review_v4b.json`,
  `suites_v4b/`, and `provenance_v4b.json` on disk; rejects any 1-byte mismatch.
- Requires 100% explicit coverage of every case_id in the batch (no wildcards/shortcuts).
- Refuses placeholder or forbidden author reviewer IDs (`--forbid-reviewer`).
- Emits hydrated standard batch JSON and delegates final validation/merge to
  `merge_review_batches_v4b.py` (dry-run by default; requires `--apply` to write).
- If any case is `reject`, writes a side-by-side defect audit Markdown report with the
  original prompt, expected, provenance answer_basis, and reviewer rationale.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import merge_review_batches_v4b  # noqa: E402
import pack_neon_upload_v4b  # noqa: E402

FENCED_JSON_RE = re.compile(r"```(?:json)?\s*\n(.*?)\n```", re.DOTALL | re.IGNORECASE)
DEFAULT_FORBIDDEN_REVIEWERS = ("real_v4b_author", "v4b_v2_author", "self", "author")


def extract_json_payload(raw_text: str) -> object:
    """Extract JSON from either pure JSON text or fenced Markdown code blocks."""
    stripped = raw_text.strip()
    if stripped.startswith(("{", "[")):
        return json.loads(stripped)
    matches = FENCED_JSON_RE.findall(raw_text)
    for block in matches:
        try:
            obj = json.loads(block.strip())
            if isinstance(obj, (dict, list)):
                return obj
        except json.JSONDecodeError:
            continue
    raise ValueError("no valid JSON object/array found in reply text or ```json``` fences")


def _decision_to_status(decision: str) -> tuple[str, str]:
    d = str(decision or "").strip().lower()
    if d in ("approve", "approved", "pass"):
        return "approved", "approve"
    if d in ("reject", "rejected", "fail"):
        return "rejected", "reject"
    raise ValueError(f"invalid decision value: {decision!r} (must be 'approve' or 'reject')")


def hydrate_compact_reply(
    *,
    payload: dict,
    repo_root: Path,
    target_review_path: Path | None = None,
    require_full_batch: bool = True,
) -> tuple[dict | None, list[str]]:
    """Verify pack_sha256 cryptographically and hydrate compact verdicts into full batch items."""
    eval_dir = Path(repo_root) / "_tools" / "eval"
    t_path = Path(target_review_path) if target_review_path else eval_dir / "answer_review_v4b.json"
    seeds_path = eval_dir / "swap_seeds_v4b.json"

    review_data = json.loads(t_path.read_text(encoding="utf-8"))
    seeds_data = json.loads(seeds_path.read_text(encoding="utf-8"))
    benchmark_version = str(review_data.get("benchmark_version") or "")
    seeds = list(seeds_data.get("seeds") or [])
    review_by_suite: dict[str, list[dict]] = {}
    for it in review_data.get("items") or []:
        review_by_suite.setdefault(str(it["suite"]), []).append(it)

    errs: list[str] = []
    batch_num = payload.get("batch")
    if not isinstance(batch_num, int) or batch_num < 1:
        return None, [f"invalid batch number: {batch_num!r}"]

    start = (batch_num - 1) * pack_neon_upload_v4b.BATCH_SIZE
    chunk = seeds[start : start + pack_neon_upload_v4b.BATCH_SIZE]
    if not chunk:
        return None, [f"batch {batch_num} out of range (total seeds={len(seeds)})"]

    batch_items: list[dict] = []
    for s in chunk:
        batch_items.extend(review_by_suite.get(f"real_v4b_{s['skill']}", []))

    if payload.get("benchmark_version") and payload.get("benchmark_version") != benchmark_version:
        errs.append(
            f"benchmark_version mismatch: {payload.get('benchmark_version')!r} != {benchmark_version!r}"
        )

    expected_pack_sha = pack_neon_upload_v4b.compute_batch_pack_sha256(batch_num, benchmark_version, batch_items)
    claimed_pack_sha = str(payload.get("pack_sha256") or "").strip().lower()
    if claimed_pack_sha != expected_pack_sha:
        errs.append(
            f"pack_sha256 mismatch for batch {batch_num}: claimed={claimed_pack_sha[:16]} != live={expected_pack_sha[:16]}"
        )

    default_reviewer = payload.get("reviewer")
    default_reviewed_at = payload.get("reviewed_at")
    verdicts = payload.get("verdicts")
    if not isinstance(verdicts, list) or not verdicts:
        errs.append("compact reply must contain non-empty list field 'verdicts'")
        return None, errs

    expected_by_id = {it["case_id"]: it for it in batch_items}
    seen_ids: set[str] = set()
    hydrated: list[dict] = []

    for idx, v in enumerate(verdicts, start=1):
        if not isinstance(v, dict):
            errs.append(f"verdicts[{idx}] must be an object")
            continue
        cid = str(v.get("case_id") or "").strip()
        if not cid:
            errs.append(f"verdicts[{idx}] missing case_id")
            continue
        if cid in seen_ids:
            errs.append(f"duplicate case_id in verdicts: {cid}")
            continue
        seen_ids.add(cid)
        if cid not in expected_by_id:
            errs.append(f"case_id {cid} does not belong to batch {batch_num}")
            continue
        try:
            r_status, dec = _decision_to_status(v.get("decision") or v.get("review_status") or "")
        except ValueError as exc:
            errs.append(f"{cid}: {exc}")
            continue
        base_item = dict(expected_by_id[cid])
        base_item["review_status"] = r_status
        base_item["decision"] = dec
        base_item["reviewer"] = v.get("reviewer") or default_reviewer
        base_item["reviewed_at"] = v.get("reviewed_at") or default_reviewed_at
        base_item["notes"] = v.get("notes")
        hydrated.append(base_item)

    if require_full_batch:
        missing = [cid for cid in expected_by_id if cid not in seen_ids]
        if missing:
            errs.append(
                f"batch {batch_num} incomplete: missing {len(missing)}/{len(expected_by_id)} case_ids (sample: {missing[:5]})"
            )

    if errs:
        return None, errs

    return (
        {
            "schema": review_data.get("schema", "wb.rsi.answer_review.v1"),
            "benchmark_version": benchmark_version,
            "batch": batch_num,
            "pack_sha256": expected_pack_sha,
            "items": hydrated,
        },
        [],
    )


def write_reject_audit_report(
    *,
    repo_root: Path,
    hydrated_batches: list[Path],
    out_md: Path,
) -> int:
    """Dump all rejected items side-by-side with original prompt, expected, and provenance."""
    eval_dir = Path(repo_root) / "_tools" / "eval"
    suite_root = eval_dir / "suites_v4b"
    prov = json.loads((suite_root / "provenance_v4b.json").read_text(encoding="utf-8"))

    # Load all cases on disk for quick lookup
    disk_cases: dict[str, dict] = {}
    for sdir in sorted(p for p in suite_root.glob("real_v4b_*") if p.is_dir()):
        for sp in ("train", "val", "holdout"):
            fp = sdir / f"{sp}.json"
            if fp.is_file():
                for row in json.loads(fp.read_text(encoding="utf-8")):
                    disk_cases[row["id"]] = row

    rejected: list[dict] = []
    for bp in hydrated_batches:
        raw = json.loads(bp.read_text(encoding="utf-8"))
        items = raw.get("items") if isinstance(raw, dict) else raw
        for it in items or []:
            if it.get("review_status") == "rejected" or it.get("decision") == "reject":
                rejected.append(it)

    if not rejected:
        return 0

    lines = [
        "# NEON 独立审查退回项回源核对清单（自动生成）",
        "",
        f"- 退回总数：**{len(rejected)}** 题（需逐条回源核对 `SKILL.md` / `references/`，确认真缺陷后定向修订并重新走 5 门校验与独立复审）。",
        "",
    ]
    for idx, it in enumerate(rejected, start=1):
        cid = it["case_id"]
        sname = it["suite"]
        row = disk_cases.get(cid, {})
        pm = ((prov.get(sname) or {}).get("cases") or {}).get(cid) or {}
        basis = pm.get("answer_basis") or {}
        lines.extend([
            f"## {idx}. `{cid}` ({sname} / {it.get('split')} / kind=`{pm.get('case_kind')}`)",
            f"- **审查人**：`{it.get('reviewer')}` @ `{it.get('reviewed_at')}`",
            f"- **退回理由**：{it.get('notes')}",
            f"- **原题 Prompt**：{row.get('prompt', '').splitlines()[0]}",
            f"- **原标准答案 Expected**：`{json.dumps(row.get('expected'), ensure_ascii=False)}`",
            f"- **原依据来源**：`{basis.get('source_paths')}` | anchor=`{basis.get('anchor')}` | rationale={basis.get('rationale')}",
            "",
        ])
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return len(rejected)


def import_replies(
    *,
    repo_root: Path = REPO_ROOT,
    reply_paths: list[Path],
    staged_dir: Path = Path(r"D:\rsi_rt_v4\neon_hydrated_batches"),
    target_path: Path | None = None,
    reject_report_md: Path = Path(r"D:\rsi_rt_v4\neon_reject_audit.md"),
    apply: bool = False,
    check_disk: bool = True,
    require_full_batch: bool = True,
    forbid_reviewers: list[str] | None = None,
) -> dict:
    staged_dir = Path(staged_dir)
    staged_dir.mkdir(parents=True, exist_ok=True)
    hydrated_files: list[Path] = []
    errors: list[str] = []

    for rp in reply_paths:
        rpath = Path(rp)
        if not rpath.is_file():
            errors.append(f"reply file not found: {rpath}")
            continue
        try:
            payload = extract_json_payload(rpath.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            errors.append(f"{rpath.name}: {exc}")
            continue

        if isinstance(payload, dict) and payload.get("schema") == "wb.rsi.neon_compact_review.v1":
            full_obj, h_errs = hydrate_compact_reply(
                payload=payload,
                repo_root=repo_root,
                target_review_path=target_path,
                require_full_batch=require_full_batch,
            )
            if h_errs:
                errors.extend(f"{rpath.name}: {e}" for e in h_errs)
                continue
            out_fp = staged_dir / f"review_v4b_v2_batch{full_obj['batch']}.json"
            out_fp.write_text(json.dumps(full_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            hydrated_files.append(out_fp)
        else:
            out_fp = staged_dir / f"{rpath.stem}.hydrated.json"
            out_fp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            hydrated_files.append(out_fp)

    if errors:
        return {"ok": False, "stage": "extract_and_hydrate", "errors": errors, "hydrated_files": [str(p) for p in hydrated_files]}

    forbidden = list(DEFAULT_FORBIDDEN_REVIEWERS) + list(forbid_reviewers or [])
    merge_res = merge_review_batches_v4b.merge_review_batches(
        repo_root=repo_root,
        target_path=target_path,
        batch_paths=hydrated_files,
        check_disk=check_disk,
        dry_run=not apply,
        forbid_reviewers=forbidden,
    )
    reject_count = 0
    if merge_res.get("ok"):
        reject_count = write_reject_audit_report(
            repo_root=repo_root,
            hydrated_batches=hydrated_files,
            out_md=reject_report_md,
        )
    return {
        "ok": bool(merge_res.get("ok")),
        "applied": bool(apply and merge_res.get("ok")),
        "hydrated_files": [str(p) for p in hydrated_files],
        "reject_count": reject_count,
        "reject_audit_md": str(reject_report_md) if reject_count else None,
        "merge_result": merge_res,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Import and cryptographically verify NEON independent review replies.")
    ap.add_argument("--repo-root", default=str(REPO_ROOT))
    ap.add_argument("--replies", nargs="+", required=True, help="One or more NEON reply .md/.json files")
    ap.add_argument("--staged-dir", default=r"D:\rsi_rt_v4\neon_hydrated_batches")
    ap.add_argument("--target", default=None)
    ap.add_argument("--reject-report", default=r"D:\rsi_rt_v4\neon_reject_audit.md")
    ap.add_argument("--forbid-reviewer", action="append", default=[])
    ap.add_argument("--allow-partial-batch", action="store_true")
    ap.add_argument("--no-disk-check", action="store_true")
    ap.add_argument("--apply", action="store_true", help="Actually merge into target answer_review_v4b.json (default dry-run)")
    args = ap.parse_args()

    res = import_replies(
        repo_root=Path(args.repo_root),
        reply_paths=[Path(p) for p in args.replies],
        staged_dir=Path(args.staged_dir),
        target_path=Path(args.target) if args.target else None,
        reject_report_md=Path(args.reject_report),
        apply=args.apply,
        check_disk=not args.no_disk_check,
        require_full_batch=not args.allow_partial_batch,
        forbid_reviewers=args.forbid_reviewer,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
