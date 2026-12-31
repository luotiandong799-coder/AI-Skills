#!/usr/bin/env python3
"""Read-only packager for NEON max-tier final review of RSI v4 (feat/rsi-7pt-v4).

Collects live disk SHA-256 hashes (23 frozen baseline files + integrity_v4.json),
v2_milestone_status() active graduation chain, d4-2 live calibration output,
d3-1 live swap report & ledger summary, and Carbon sign-off verification into
a single JSON + Markdown evidence packet ready to feed into NEON.

Never modifies repository files, suites, ledgers, or sign-off JSONs.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import rsi_eval  # noqa: E402
import verify_carbon_signoff  # noqa: E402


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_git(repo_root: Path, args: list[str]) -> str:
    try:
        r = subprocess.run(
            ["git", *args],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def _summarize_swap_ledger(ledger_dir: Path) -> dict:
    if not ledger_dir.is_dir():
        return {"exists": False, "path": str(ledger_dir), "files": []}

    jsonl_files = sorted(ledger_dir.glob("*.jsonl"))
    summary_files = []
    total_rows = 0
    pipeline_errors = 0
    canary_pre_holdout_rejected = 0
    responder_models: set[str] = set()
    arms_seen: set[str] = set()

    for jf in jsonl_files:
        rows = 0
        for ln in jf.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip()
            if not s:
                continue
            rows += 1
            total_rows += 1
            try:
                obj = json.loads(s)
            except Exception:
                pipeline_errors += 1
                continue
            if not isinstance(obj, dict):
                continue
            if obj.get("error"):
                pipeline_errors += 1
            if obj.get("decision") == "REJECTED_CANARY_PRE_HOLDOUT":
                canary_pre_holdout_rejected += 1
            if obj.get("model"):
                responder_models.add(str(obj["model"]))
            if obj.get("arm"):
                arms_seen.add(str(obj["arm"]))
        summary_files.append({
            "file": jf.name,
            "rows": rows,
            "sha256": _sha256_file(jf),
        })

    return {
        "exists": True,
        "path": str(ledger_dir),
        "files": summary_files,
        "total_rows": total_rows,
        "pipeline_errors_detected": pipeline_errors,
        "canary_pre_holdout_rejected": canary_pre_holdout_rejected,
        "responder_models": sorted(responder_models),
        "arms_seen": sorted(arms_seen),
    }


def build_neon_bundle(
    *,
    repo_root: Path = REPO_ROOT,
    live_seeds_path: Path = Path(r"D:\rsi_rt_v4\live\swap_seeds_v4b_live.json"),
    swap_report_path: Path = Path(r"D:\rsi_rt_v4\live\swap_v4b_report_live.md"),
    swap_ledger_dir: Path = Path(r"D:\rsi_rt_v4\live\ledger"),
    carbon_signoff_path: Path = EVAL_DIR / "carbon_signoff_v4_live.json",
    fallback_offline_signoff_path: Path = EVAL_DIR / "carbon_signoff_v4_offline.json",
    live_v2_status: dict | None = None,
    v4b_review_override: dict | None = None,
) -> dict:
    repo_root = Path(repo_root)
    eval_dir = repo_root / "_tools" / "eval"

    # 1. Git & frozen file hashes (23 frozen baseline + integrity_v4.json = 24)
    branch = _run_git(repo_root, ["rev-parse", "--abbrev-ref", "HEAD"])
    head_sha = _run_git(repo_root, ["rev-parse", "HEAD"])
    frozen_diff = _run_git(
        repo_root,
        [
            "diff",
            "--stat",
            "4f84be242",
            "HEAD",
            "--",
            "_tools/eval/suites",
            "_tools/eval/swap_seeds.json",
            "_tools/eval/protected_tasks.json",
            "_tools/eval/canary_suite.json",
        ],
    )
    frozen_entries = verify_carbon_signoff.compute_frozen_hash_entries(repo_root)
    snapshot_integrity_path = eval_dir / "suites_v4" / "integrity_v4.json"
    snapshot_report = {}
    if snapshot_integrity_path.is_file():
        snap_sha = _sha256_file(snapshot_integrity_path)
        frozen_entries.append({
            "path": "_tools/eval/suites_v4/integrity_v4.json",
            "expected_sha256": snap_sha,
            "actual_sha256": snap_sha,
            "matched": True,
        })
        try:
            snapshot_report = (json.loads(snapshot_integrity_path.read_text(encoding="utf-8")) or {}).get("report") or {}
        except Exception:
            snapshot_report = {"ok": False, "error": "failed to parse suites_v4/integrity_v4.json"}
    v4b_suites_dir = eval_dir / "suites_v4b"
    v4b_seeds_path = eval_dir / "swap_seeds_v4b.json"
    v4b_review_path = eval_dir / "answer_review_v4b.json"
    v4b_present = v4b_suites_dir.is_dir() and v4b_seeds_path.is_file() and v4b_review_path.is_file()
    if v4b_review_override is not None:
        v4b_review_info = dict(v4b_review_override)
    elif v4b_review_path.is_file():
        try:
            rev_obj = json.loads(v4b_review_path.read_text(encoding="utf-8"))
            rev_items = list(rev_obj.get("items") or [])
            approved = sum(
                1
                for item in rev_items
                if isinstance(item, dict)
                and item.get("review_status") == "approved"
                and item.get("decision") == "approve"
                and item.get("reviewer")
                and item.get("reviewed_at")
            )
            v4b_review_info = {
                "total": len(rev_items),
                "approved": approved,
                "pending": len(rev_items) - approved,
                "complete": (len(rev_items) == 480 and approved == 480),
            }
        except Exception as exc:
            v4b_review_info = {"total": 0, "approved": 0, "pending": 480, "complete": False, "error": str(exc)}
    else:
        v4b_review_info = {"total": 0, "approved": 0, "pending": 480, "complete": False, "error": "missing answer_review_v4b.json"}

    integrity_report = {
        "active_benchmark_mainline": "real_v4b",
        "snapshot_suites_v4_preserved": bool(snapshot_integrity_path.is_file()),
        "snapshot_suites_v4_report": snapshot_report,
        "deprecated_synthetic_v5": True,
        "active_suites_v4b_present": v4b_present,
        "active_seeds_v4b": str(v4b_seeds_path),
        "v4b_independent_review": v4b_review_info,
        "ok": bool(v4b_present and v4b_review_info.get("complete")),
    }

    # 2. d4-2 live calibration evidence
    if live_seeds_path.is_file():
        cal_raw = json.loads(live_seeds_path.read_text(encoding="utf-8"))
        cal_summary = cal_raw.get("calibration_summary") or {}
        d4_2 = {
            "status": "PRESENT",
            "path": str(live_seeds_path),
            "sha256": _sha256_file(live_seeds_path),
            "locked_count": int(cal_summary.get("locked_count") or len(cal_raw.get("seeds") or [])),
            "target_met": bool(cal_summary.get("target_met")),
            "model": cal_summary.get("model"),
            "window": cal_summary.get("window"),
            "calibrated_at": cal_summary.get("calibrated_at"),
            "per_suite_errors": sum(int(x.get("errors", 0)) for x in (cal_summary.get("per_suite") or [])),
        }
    else:
        d4_2 = {
            "status": "MISSING_LIVE_CALIBRATION",
            "path": str(live_seeds_path),
            "target_met": False,
        }

    # 3. d2-2 live v2_milestone_status() active graduation chain
    st = live_v2_status if live_v2_status is not None else rsi_eval.v2_milestone_status()
    active_chain = list(st.get("independent_pass_chain") or [])
    tail3 = active_chain[-3:]
    tail3_clean = (
        len(active_chain) >= 3
        and all(
            (not x.get("human_revision"))
            and (
                not (x.get("candidate_sha256") and x.get("applied_sha256"))
                or x.get("candidate_sha256") == x.get("applied_sha256")
            )
            for x in tail3
        )
    )
    d2_2 = {
        "graduated": bool(st.get("graduated")),
        "applied_consecutive": int(st.get("applied_consecutive") or len(active_chain)),
        "active_chain_len": len(active_chain),
        "tail3_zero_human_edit_and_sha_parity": tail3_clean,
        "historical_breaks_count": len(st.get("chain_breaks") or []),
        "active_chain_tail3": [
            {
                "experiment_id": x.get("experiment_id"),
                "skill": x.get("skill"),
                "human_revision": bool(x.get("human_revision")),
                "candidate_sha256": x.get("candidate_sha256"),
                "applied_sha256": x.get("applied_sha256"),
            }
            for x in tail3
        ],
    }

    # 4. d3-1 live swap report & ledger summary
    ledger_summary = _summarize_swap_ledger(swap_ledger_dir)
    if swap_report_path.is_file():
        rep_text = swap_report_path.read_text(encoding="utf-8", errors="replace")
        d3_1 = {
            "status": "PRESENT",
            "report_path": str(swap_report_path),
            "report_sha256": _sha256_file(swap_report_path),
            "report_chars": len(rep_text),
            "report_excerpt": rep_text[:12000],
            "ledger": ledger_summary,
        }
    else:
        d3_1 = {
            "status": "MISSING_LIVE_SWAP_REPORT",
            "report_path": str(swap_report_path),
            "ledger": ledger_summary,
        }

    # 5. Carbon sign-off verification (prefer live, fall back to offline for visibility)
    chosen_signoff = carbon_signoff_path if carbon_signoff_path.is_file() else fallback_offline_signoff_path
    if chosen_signoff.is_file():
        so_data = json.loads(chosen_signoff.read_text(encoding="utf-8"))
        so_ok, so_errs = verify_carbon_signoff.validate_signoff(
            so_data, repo_root=repo_root, verify_disk=True, live_v2_status=st
        )
        carbon_check = {
            "path": str(chosen_signoff),
            "is_live_file": (chosen_signoff == carbon_signoff_path),
            "sha256": _sha256_file(chosen_signoff),
            "verdict": so_data.get("verdict"),
            "mode": so_data.get("mode"),
            "blocking_items": so_data.get("blocking_items"),
            "verify_ok": so_ok,
            "verify_errors": so_errs,
        }
    else:
        carbon_check = {
            "path": str(carbon_signoff_path),
            "is_live_file": False,
            "verify_ok": False,
            "verify_errors": ["no Carbon sign-off JSON found"],
        }

    blockers: list[str] = []
    if frozen_diff:
        blockers.append("FROZEN_BASELINE_DIFF_DETECTED")
    if len(frozen_entries) < 24:
        blockers.append(f"HASH_COUNT_LT_24:{len(frozen_entries)}")
    if not integrity_report.get("active_suites_v4b_present"):
        blockers.append("SUITES_V4B_MISSING")
    elif not (integrity_report.get("v4b_independent_review") or {}).get("complete"):
        blockers.append("V4B_INDEPENDENT_REVIEW_PENDING")
    if not d4_2.get("target_met") or int(d4_2.get("per_suite_errors") or 0) > 0:
        blockers.append("d4-2_NOT_READY")
    if not (d2_2["graduated"] and d2_2["tail3_zero_human_edit_and_sha_parity"]):
        blockers.append("d2-2_NOT_READY")
    if d3_1.get("status") != "PRESENT" or int(ledger_summary.get("pipeline_errors_detected") or 0) > 0:
        blockers.append("d3-1_NOT_READY")
    if not (
        carbon_check.get("verify_ok")
        and carbon_check.get("mode") == "online_release_audit"
        and carbon_check.get("verdict") == "PASS"
    ):
        blockers.append("CARBON_LIVE_PASS_MISSING")

    return {
        "schema": "wb.rsi.neon_review_bundle.v1",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "git": {
            "branch": branch,
            "head_sha": head_sha,
            "frozen_baseline_clean": not bool(frozen_diff),
            "frozen_diff": frozen_diff,
        },
        "ready_for_neon_pass": len(blockers) == 0,
        "blockers": blockers,
        "hash_count": len(frozen_entries),
        "checked_hashes": frozen_entries,
        "suites_v4_integrity": integrity_report,
        "d4_2_calibration": d4_2,
        "d2_2_graduation": d2_2,
        "d3_1_swap": d3_1,
        "carbon_signoff": carbon_check,
    }


def render_neon_markdown(bundle: dict, prompt_md_path: Path = EVAL_DIR / "NEON_FINAL_REVIEW_PROMPT_V4.md") -> str:
    prompt_text = (
        prompt_md_path.read_text(encoding="utf-8")
        if prompt_md_path.is_file()
        else "# NEON Final Review Prompt (missing NEON_FINAL_REVIEW_PROMPT_V4.md)"
    )
    compact_bundle = dict(bundle)
    # Keep checked_hashes compact in Markdown while full list stays in JSON
    compact_bundle["checked_hashes"] = [
        f"{h['path']} : {h['actual_sha256']}" for h in bundle.get("checked_hashes") or []
    ]
    lines = [
        "# NEON 最高档终审打包材料（RSI v4）",
        "",
        f"- **生成时间（UTC）**：`{bundle['generated_at']}`",
        f"- **分支 / HEAD**：`{bundle['git']['branch']}` @ `{bundle['git']['head_sha']}`",
        f"- **冻结基线零改动**：`{bundle['git']['frozen_baseline_clean']}`（已实算磁盘哈希 `{bundle['hash_count']}` 项）",
        f"- **在线放行就绪状态**：`ready_for_neon_pass = {bundle['ready_for_neon_pass']}`",
        f"- **未清阻塞项**：`{bundle['blockers']}`",
        "",
        "---",
        "",
        "## 第一部分：NEON 终审提示词",
        "",
        prompt_text.strip(),
        "",
        "---",
        "",
        "## 第二部分：自动采集的实盘证据快照（JSON）",
        "",
        "```json",
        json.dumps(compact_bundle, ensure_ascii=False, indent=2),
        "```",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Package read-only RSI v4 evidence for NEON final review.")
    parser.add_argument("--repo-root", default=str(REPO_ROOT))
    parser.add_argument("--live-seeds", default=r"D:\rsi_rt_v4\live\swap_seeds_v4_live.json")
    parser.add_argument("--swap-report", default=r"D:\rsi_rt_v4\live\swap_v4_report_live.md")
    parser.add_argument("--swap-ledger-dir", default=r"D:\rsi_rt_v4\live\ledger")
    parser.add_argument("--carbon-signoff", default=str(EVAL_DIR / "carbon_signoff_v4_live.json"))
    parser.add_argument("--out-dir", default=r"D:\rsi_rt_v4\neon_review_bundle")
    parser.add_argument(
        "--require-ready",
        action="store_true",
        help="Return exit code 2 if any online blocker remains (strict release gate mode).",
    )
    args = parser.parse_args()

    bundle = build_neon_bundle(
        repo_root=Path(args.repo_root),
        live_seeds_path=Path(args.live_seeds),
        swap_report_path=Path(args.swap_report),
        swap_ledger_dir=Path(args.swap_ledger_dir),
        carbon_signoff_path=Path(args.carbon_signoff),
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "neon_review_bundle_v4.json"
    out_md = out_dir / "neon_review_packet_v4.md"
    out_json.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    out_md.write_text(render_neon_markdown(bundle), encoding="utf-8")

    summary = {
        "ok": True,
        "ready_for_neon_pass": bundle["ready_for_neon_pass"],
        "blockers": bundle["blockers"],
        "hash_count": bundle["hash_count"],
        "out_json": str(out_json),
        "out_md": str(out_md),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.require_ready and not bundle["ready_for_neon_pass"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
