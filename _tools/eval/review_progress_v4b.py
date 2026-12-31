#!/usr/bin/env python3
"""Read-only batch progress reporter for real_v4b v2 independent answer review.

Reads answer_review_v4b.json and swap_seeds_v4b.json without modifying any files,
summarizes approved / rejected / pending / other counts per batch (4 x 5 skills = 120 cases each)
and per skill, reports reviewer distribution, checks header counter consistency and optional
expected_sha256 parity against suites_v4b/, and prints rejected item notes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
SPLITS = ("train", "val", "holdout")
BATCH_SIZE = 5


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _normalize_status(item: dict) -> str:
    rs = str(item.get("review_status") or "").strip().lower()
    dec = str(item.get("decision") or "").strip().lower()
    if rs == "approved" and dec == "approve" and item.get("reviewer") and item.get("reviewed_at"):
        return "approved"
    if rs == "rejected" or dec == "reject":
        return "rejected"
    if rs == "pending" and not item.get("decision") and not item.get("reviewer"):
        return "pending"
    return "invalid_or_partial"


def summarize_review_progress(
    repo_root: Path = REPO_ROOT,
    review_path: Path | None = None,
    seeds_path: Path | None = None,
    check_hashes: bool = True,
) -> dict:
    eval_dir = Path(repo_root) / "_tools" / "eval"
    r_path = Path(review_path) if review_path else eval_dir / "answer_review_v4b.json"
    s_path = Path(seeds_path) if seeds_path else eval_dir / "swap_seeds_v4b.json"
    suite_root = eval_dir / "suites_v4b"

    review = json.loads(r_path.read_text(encoding="utf-8"))
    seeds_data = json.loads(s_path.read_text(encoding="utf-8"))
    ordered_suites = [f"real_v4b_{s['skill']}" for s in (seeds_data.get("seeds") or [])]

    items = list(review.get("items") or [])
    by_suite: dict[str, list[dict]] = {}
    for item in items:
        by_suite.setdefault(str(item.get("suite") or "UNKNOWN"), []).append(item)

    # Preserve canonical seed order first, then append any unexpected suites
    suite_order = list(ordered_suites)
    for extra in sorted(set(by_suite) - set(suite_order)):
        suite_order.append(extra)

    disk_expected_hashes: dict[tuple[str, str], str] = {}
    if check_hashes and suite_root.is_dir():
        for sname in suite_order:
            sdir = suite_root / sname
            if not sdir.is_dir():
                continue
            for sp in SPLITS:
                fp = sdir / f"{sp}.json"
                if not fp.is_file():
                    continue
                for row in json.loads(fp.read_text(encoding="utf-8")):
                    disk_expected_hashes[(sname, str(row.get("id")))] = sha256_text(
                        canonical_json(row.get("expected"))
                    )

    totals = Counter()
    reviewer_dist = Counter()
    hash_mismatches: list[str] = []
    rejected_details: list[dict] = []
    skill_rows: list[dict] = []

    for sname in suite_order:
        s_items = by_suite.get(sname, [])
        cnt = Counter()
        rev_c = Counter()
        for it in s_items:
            st = _normalize_status(it)
            cnt[st] += 1
            totals[st] += 1
            if it.get("reviewer"):
                rev_c[str(it["reviewer"])] += 1
                reviewer_dist[str(it["reviewer"])] += 1
            if st == "rejected":
                rejected_details.append({
                    "suite": sname,
                    "split": it.get("split"),
                    "case_id": it.get("case_id"),
                    "reviewer": it.get("reviewer"),
                    "reviewed_at": it.get("reviewed_at"),
                    "notes": it.get("notes"),
                })
            if check_hashes and disk_expected_hashes:
                key = (sname, str(it.get("case_id")))
                disk_sha = disk_expected_hashes.get(key)
                if disk_sha is None:
                    hash_mismatches.append(f"{sname}/{it.get('case_id')}: missing on disk")
                elif it.get("expected_sha256") != disk_sha:
                    hash_mismatches.append(f"{sname}/{it.get('case_id')}: expected_sha256 drift")

        skill_rows.append({
            "suite": sname,
            "skill": sname.removeprefix("real_v4b_"),
            "total": len(s_items),
            "approved": cnt["approved"],
            "rejected": cnt["rejected"],
            "pending": cnt["pending"],
            "invalid_or_partial": cnt["invalid_or_partial"],
            "reviewers": dict(rev_c),
        })

    batches: list[dict] = []
    for idx in range(0, len(skill_rows), BATCH_SIZE):
        chunk = skill_rows[idx : idx + BATCH_SIZE]
        b_num = idx // BATCH_SIZE + 1
        b_app = sum(r["approved"] for r in chunk)
        b_rej = sum(r["rejected"] for r in chunk)
        b_pen = sum(r["pending"] for r in chunk)
        b_inv = sum(r["invalid_or_partial"] for r in chunk)
        b_tot = sum(r["total"] for r in chunk)
        batches.append({
            "batch": b_num,
            "skills": [r["skill"] for r in chunk],
            "total": b_tot,
            "approved": b_app,
            "rejected": b_rej,
            "pending": b_pen,
            "invalid_or_partial": b_inv,
            "complete": (b_tot > 0 and b_app == b_tot and b_rej == 0 and b_inv == 0),
        })

    declared_reviewed = review.get("reviewed_count")
    declared_pending = review.get("pending_count")
    actual_reviewed = totals["approved"] + totals["rejected"]
    actual_pending = totals["pending"]
    header_consistent = (
        declared_reviewed == actual_reviewed
        and declared_pending == actual_pending
        and (actual_reviewed + actual_pending + totals["invalid_or_partial"]) == len(items)
    )
    all_complete = (
        len(items) == 480
        and totals["approved"] == 480
        and totals["rejected"] == 0
        and totals["pending"] == 0
        and totals["invalid_or_partial"] == 0
        and header_consistent
        and not hash_mismatches
    )

    return {
        "schema": "wb.rsi.review_progress.v1",
        "benchmark_version": review.get("benchmark_version"),
        "total_items": len(items),
        "approved": totals["approved"],
        "rejected": totals["rejected"],
        "pending": totals["pending"],
        "invalid_or_partial": totals["invalid_or_partial"],
        "declared_reviewed_count": declared_reviewed,
        "declared_pending_count": declared_pending,
        "header_consistent": header_consistent,
        "hash_mismatches": hash_mismatches[:20],
        "hash_mismatch_count": len(hash_mismatches),
        "reviewer_distribution": dict(reviewer_dist),
        "all_complete": all_complete,
        "batches": batches,
        "per_skill": skill_rows,
        "rejected_items": rejected_details,
    }


def format_table(rep: dict) -> str:
    lines = [
        f"real_v4b review progress ({rep['benchmark_version']})",
        f"Total: {rep['total_items']} | approved={rep['approved']} rejected={rep['rejected']} pending={rep['pending']} invalid={rep['invalid_or_partial']} | header_consistent={rep['header_consistent']} | hash_mismatches={rep['hash_mismatch_count']} | all_complete={rep['all_complete']}",
        f"Reviewers: {rep['reviewer_distribution'] or '(none yet)'}",
        "",
        "Batch Summary:",
    ]
    for b in rep["batches"]:
        status = "DONE" if b["complete"] else ("HAS_REJECT" if b["rejected"] else "IN_PROGRESS")
        lines.append(
            f"  Batch {b['batch']} [{status:11s}] {b['approved']:3d}/{b['total']:3d} approved | rej={b['rejected']} pen={b['pending']} inv={b['invalid_or_partial']} | {', '.join(b['skills'])}"
        )
    lines.append("")
    lines.append("Per-Skill Breakdown:")
    for r in rep["per_skill"]:
        revs = ", ".join(f"{k}:{v}" for k, v in r["reviewers"].items()) or "-"
        lines.append(
            f"  {r['skill']:28s} | app={r['approved']:2d} rej={r['rejected']:2d} pen={r['pending']:2d} inv={r['invalid_or_partial']:2d} / {r['total']:2d} | reviewers={revs}"
        )
    if rep["rejected_items"]:
        lines.append("")
        lines.append("Rejected Items:")
        for rj in rep["rejected_items"][:20]:
            note = str(rj.get("notes") or "")[:100]
            lines.append(f"  - {rj['suite']}/{rj['split']}/{rj['case_id']} ({rj.get('reviewer')}): {note}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only batch progress tracker for answer_review_v4b.json.")
    ap.add_argument("--repo-root", default=str(REPO_ROOT))
    ap.add_argument("--review", default=None)
    ap.add_argument("--seeds", default=None)
    ap.add_argument("--no-hash-check", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument(
        "--strict-complete",
        action="store_true",
        help="Return exit code 2 unless all 480 items are approved with 0 rejects/drifts.",
    )
    args = ap.parse_args()
    rep = summarize_review_progress(
        repo_root=Path(args.repo_root),
        review_path=Path(args.review) if args.review else None,
        seeds_path=Path(args.seeds) if args.seeds else None,
        check_hashes=not args.no_hash_check,
    )
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(format_table(rep))
    if args.strict_complete and not rep["all_complete"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
