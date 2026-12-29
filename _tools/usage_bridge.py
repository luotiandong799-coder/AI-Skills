#!/usr/bin/env python3
r"""Antigravity usage_events.jsonl -> learning_loop.track_usage bridge.

Reads usage events emitted by antigravity_usage_hook.py and records per-candidate
usage for active (DEPLOYED/PROVEN) candidates whose manifest.target_files or
state.validated_files match event.skills[].skill_path.

Invariants:
  * outcome is coerced to "unknown" unless the event says "negative";
    "positive"/"regression"/anything else is never passed to track_usage.
  * commit_sha/deployment_id are never passed (no positive binding).
  * malformed JSON lines, missing fields, bad skill paths and unmatched skills
    are skipped; sync always returns 0.
  * event_id is passed through, so repeat sync is idempotent (DUPLICATE).
  * --dry-run performs no writes at all.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import learning_loop  # noqa: E402

DEFAULT_EVENTS_PATH = Path(
    os.environ.get("ANTIGRAVITY_USAGE_EVENTS_PATH", "").strip()
    or str(HERE.parent.parent / "WorkBuddy\u6570\u636e" / "learning-loop" / "usage_events.jsonl")
)
DEFAULT_STATE_DIR = DEFAULT_EVENTS_PATH.parent
ACTIVE_STATUSES = ("DEPLOYED", "PROVEN")
ALLOWED_OUTCOMES = ("unknown", "negative")
_DRIVE_RE = re.compile(r"^[A-Za-z]:")


def normalize_skill_path(value: Any) -> str | None:
    """Normalize a repo-relative skill path to POSIX; reject traversal/external paths."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text or "\x00" in text:
        return None
    text = text.replace("\\", "/")
    if text.startswith("/"):
        return None
    parts: list[str] = []
    for part in text.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            return None
        parts.append(part)
    if not parts:
        return None
    joined = "/".join(parts)
    if _DRIVE_RE.match(joined):
        return None
    return joined


def _as_file_list(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, str)]
    return []


def _read_json_dict(path: Path) -> dict[str, Any]:
    try:
        if not path.is_file():
            return {}
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _norm_key(path_value: str) -> str:
    return path_value.casefold()


def load_candidate_index(state_dir: Path) -> dict[str, list[dict[str, str]]]:
    """Map normalized skill path keys -> active candidate records."""
    state_dir = Path(state_dir)
    index: dict[str, list[dict[str, str]]] = {}
    croot = state_dir / "candidates"
    try:
        if not croot.is_dir():
            return index
        cand_dirs = sorted(croot.iterdir(), key=lambda p: p.name)
    except OSError:
        return index
    for cd in cand_dirs:
        try:
            if not cd.is_dir():
                continue
            manifest = _read_json_dict(cd / "manifest.json")
            state = _read_json_dict(cd / "state.json")
            if state.get("status") not in ACTIVE_STATUSES:
                continue
            insight_id = manifest.get("insight_id") or state.get("insight_id")
            if not isinstance(insight_id, str) or not insight_id.strip():
                continue
            keys: set[str] = set()
            for raw in (
                *_as_file_list(manifest.get("target_files")),
                *_as_file_list(state.get("validated_files")),
            ):
                norm = normalize_skill_path(raw)
                if norm:
                    keys.add(_norm_key(norm))
            if not keys:
                continue
            record = {"candidate_id": cd.name, "insight_id": insight_id.strip()}
            for key in keys:
                bucket = index.setdefault(key, [])
                if not any(item["candidate_id"] == record["candidate_id"] for item in bucket):
                    bucket.append(record)
        except Exception:
            continue
    return index


def normalize_outcome(value: Any) -> str:
    """Only 'negative' survives; everything else (incl. positive) becomes 'unknown'."""
    if isinstance(value, str) and value.strip().casefold() == "negative":
        return "negative"
    return "unknown"


def derive_task_id(event: dict[str, Any], event_id: str) -> str:
    conversation_id = event.get("conversation_id")
    execution_num = event.get("execution_num")
    conv_ok = (
        not isinstance(conversation_id, bool)
        and isinstance(conversation_id, (str, int))
        and str(conversation_id).strip() != ""
    )
    exec_ok = (
        not isinstance(execution_num, bool)
        and isinstance(execution_num, (str, int))
        and str(execution_num).strip() != ""
    )
    if conv_ok and exec_ok:
        return f"antigravity:{str(conversation_id).strip()}:{str(execution_num).strip()}"
    return event_id


def build_note(skill_names: list[str], termination_reason: Any) -> str:
    names = [name for name in dict.fromkeys(skill_names) if name]
    skill_text = ",".join(names) if names else "unknown"
    reason = "" if termination_reason is None else str(termination_reason)
    return f"antigravity hook skill={skill_text}; termination_reason={reason}"


def _optional_str(value: Any) -> str | None:
    if value is None:
        return None
    return value if isinstance(value, str) else str(value)


def _process_event_obj(
    event: dict[str, Any],
    index: dict[str, list[dict[str, str]]],
    state_dir: Path,
    dry_run: bool,
) -> dict[str, Any]:
    event_id = event.get("event_id")
    if not isinstance(event_id, str) or not event_id.strip():
        return {"event_id": None, "results": [], "skipped": [{"reason": "missing_event_id"}]}
    event_id = event_id.strip()
    skills = event.get("skills")
    if not isinstance(skills, list) or not skills:
        return {
            "event_id": event_id,
            "results": [],
            "skipped": [{"reason": "missing_skills", "event_id": event_id}],
        }

    matched: dict[str, dict[str, Any]] = {}
    unmatched: list[dict[str, Any]] = []
    for item in skills:
        if not isinstance(item, dict):
            unmatched.append({"reason": "invalid_skill_item"})
            continue
        raw_path = item.get("skill_path")
        norm = normalize_skill_path(raw_path)
        if norm is None:
            unmatched.append(
                {"skill": item.get("skill"), "skill_path": raw_path, "reason": "invalid_skill_path"}
            )
            continue
        entries = index.get(_norm_key(norm), [])
        if not entries:
            unmatched.append(
                {"skill": item.get("skill"), "skill_path": norm, "reason": "unmatched_skill"}
            )
            continue
        skill_name = item.get("skill")
        if not isinstance(skill_name, str) or not skill_name.strip():
            skill_name = norm
        for entry in entries:
            slot = matched.setdefault(
                entry["candidate_id"],
                {"insight_id": entry["insight_id"], "skills": []},
            )
            if skill_name not in slot["skills"]:
                slot["skills"].append(skill_name)

    if not matched:
        skipped_entry: dict[str, Any] = {
            "reason": "no_matching_candidate",
            "event_id": event_id,
            "unmatched": unmatched,
        }
        return {"event_id": event_id, "results": [], "skipped": [skipped_entry]}

    task_id = derive_task_id(event, event_id)
    outcome = normalize_outcome(event.get("outcome"))
    model_version = _optional_str(event.get("model_version"))
    evidence_ref = _optional_str(event.get("evidence_ref"))
    termination_reason = event.get("termination_reason")

    results: list[dict[str, Any]] = []
    for candidate_id in sorted(matched):
        info = matched[candidate_id]
        note = build_note(info["skills"], termination_reason)
        base = {
            "event_id": event_id,
            "candidate_id": candidate_id,
            "insight_id": info["insight_id"],
            "task_id": task_id,
            "outcome": outcome,
            "skills": list(info["skills"]),
            "note": note,
        }
        if dry_run:
            base.update(
                {
                    "ok": True,
                    "duplicate": False,
                    "decision": "DRY_RUN",
                    "dry_run": True,
                }
            )
            results.append(base)
            continue
        try:
            res = learning_loop.track_usage(
                Path(state_dir),
                info["insight_id"],
                task_id,
                outcome,
                note=note,
                model_version=model_version,
                evidence_ref=evidence_ref,
                event_id=event_id,
            )
            if not isinstance(res, dict):
                res = {"ok": False, "decision": "BRIDGE_ERROR", "error": f"unexpected result: {res!r}"}
        except Exception as exc:
            res = {
                "ok": False,
                "duplicate": False,
                "decision": "BRIDGE_ERROR",
                "error_code": "BRIDGE_ERROR",
                "error": f"{type(exc).__name__}: {exc}",
            }
        row = dict(res)
        row.update(base)
        row["dry_run"] = False
        results.append(row)

    skipped_out = []
    if unmatched:
        skipped_out.append({"event_id": event_id, "partial": True, "unmatched": unmatched})
    return {"event_id": event_id, "results": results, "skipped": skipped_out}


def ingest_event(
    event: Any,
    state_dir: Path | None = None,
    dry_run: bool = False,
    candidate_index: dict[str, list[dict[str, str]]] | None = None,
) -> list[dict[str, Any]]:
    """Process one event dict (or skip it); never raises on bad input."""
    target_state = Path(state_dir) if state_dir is not None else DEFAULT_STATE_DIR
    if not isinstance(event, dict):
        return [{"ok": False, "skipped": True, "decision": "SKIPPED", "reason": "not_object"}]
    index = candidate_index
    if index is None:
        try:
            index = load_candidate_index(target_state)
        except Exception:
            index = {}
    try:
        proc = _process_event_obj(event, index, target_state, bool(dry_run))
    except Exception as exc:
        return [
            {
                "ok": False,
                "skipped": True,
                "decision": "BRIDGE_ERROR",
                "reason": f"{type(exc).__name__}: {exc}",
            }
        ]
    if proc["results"]:
        return proc["results"]
    return proc["skipped"]


def sync_events(events_path: Path, state_dir: Path, dry_run: bool = False) -> dict[str, Any]:
    """Read events JSONL and bridge each event; idempotent, never raises."""
    events_path = Path(events_path)
    state_dir = Path(state_dir)
    summary: dict[str, Any] = {
        "ok": True,
        "events_path": str(events_path),
        "state_dir": str(state_dir),
        "dry_run": bool(dry_run),
        "events_exists": events_path.is_file(),
        "events_total": 0,
        "processed": 0,
        "recorded": 0,
        "duplicate": 0,
        "rejected": 0,
        "planned": 0,
        "skipped_lines": 0,
        "skipped_events": 0,
        "skipped": [],
        "results": [],
    }
    if not events_path.is_file():
        return summary
    try:
        index = load_candidate_index(state_dir)
    except Exception:
        index = {}
    try:
        text = events_path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        summary["ok"] = False
        summary["error"] = f"{type(exc).__name__}: {exc}"
        return summary

    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            event = json.loads(stripped)
        except Exception:
            summary["skipped_lines"] += 1
            summary["skipped"].append({"line": lineno, "reason": "bad_json"})
            continue
        if not isinstance(event, dict):
            summary["skipped_lines"] += 1
            summary["skipped"].append({"line": lineno, "reason": "not_object"})
            continue
        summary["events_total"] += 1
        try:
            proc = _process_event_obj(event, index, state_dir, bool(dry_run))
        except Exception as exc:
            summary["skipped_events"] += 1
            summary["skipped"].append(
                {"line": lineno, "reason": f"bridge_error: {type(exc).__name__}: {exc}"}
            )
            continue
        results = proc.get("results") or []
        skipped = proc.get("skipped") or []
        for item in skipped:
            summary["skipped"].append({"line": lineno, **item})
        if not results:
            summary["skipped_events"] += 1
            continue
        summary["processed"] += 1
        for res in results:
            summary["results"].append(res)
            decision = str(res.get("decision") or "")
            if dry_run:
                summary["planned"] += 1
            elif res.get("duplicate") is True or decision == "DUPLICATE":
                summary["duplicate"] += 1
            elif res.get("ok") is True:
                summary["recorded"] += 1
            else:
                summary["rejected"] += 1
    return summary


def _print_results(results: list[dict[str, Any]], as_json: bool) -> None:
    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return
    for res in results:
        print(
            f"{res.get('decision', '')} event={res.get('event_id', '')} "
            f"candidate={res.get('candidate_id', '')} insight={res.get('insight_id', '')} "
            f"task={res.get('task_id', '')} outcome={res.get('outcome', '')}"
        )


def _print_summary(summary: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return
    for res in summary.get("results", []):
        print(
            f"{res.get('decision', '')} event={res.get('event_id', '')} "
            f"candidate={res.get('candidate_id', '')} insight={res.get('insight_id', '')} "
            f"task={res.get('task_id', '')} outcome={res.get('outcome', '')}"
        )
    for skip in summary.get("skipped", []):
        print(f"SKIP line={skip.get('line', '')} reason={skip.get('reason', '')}")
    print(
        "SUMMARY "
        f"events_total={summary.get('events_total', 0)} processed={summary.get('processed', 0)} "
        f"recorded={summary.get('recorded', 0)} duplicate={summary.get('duplicate', 0)} "
        f"rejected={summary.get('rejected', 0)} planned={summary.get('planned', 0)} "
        f"skipped_lines={summary.get('skipped_lines', 0)} skipped_events={summary.get('skipped_events', 0)} "
        f"dry_run={summary.get('dry_run', False)}"
    )


def run_self_test() -> int:
    python_exe = sys.executable
    script_path = Path(__file__).resolve()
    passed: list[str] = []
    failed: list[str] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        if condition:
            passed.append(name)
        else:
            failed.append(name + (f" ({detail})" if detail else ""))

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"

    def run_cli(args: list[str]) -> tuple[int, str, str]:
        proc = subprocess.run(
            [python_exe, str(script_path), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            env=env,
        )
        return proc.returncode, proc.stdout, proc.stderr

    def write_json(path: Path, obj: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def write_candidate(
        root: Path,
        cid: str,
        insight_id: str,
        status: str,
        target_files: list[str] | None = None,
        validated_files: list[str] | None = None,
        task_results: list[dict[str, Any]] | None = None,
    ) -> Path:
        cd = root / "candidates" / cid
        write_json(
            cd / "manifest.json",
            {
                "candidate_id": cid,
                "insight_id": insight_id,
                "target_files": target_files or [],
            },
        )
        write_json(
            cd / "state.json",
            {
                "candidate_id": cid,
                "insight_id": insight_id,
                "status": status,
                "validated_files": validated_files or [],
                "task_results": task_results or [],
                "usage_count": 0,
                "positive_effect_count": 0,
                "regression_count": 0,
                "history": [],
                "round_id": f"r-{cid}",
                "deployment_commit_sha": "a" * 40,
            },
        )
        return cd

    def read_state(root: Path, cid: str) -> dict[str, Any]:
        return json.loads((root / "candidates" / cid / "state.json").read_text(encoding="utf-8"))

    def read_ledger(root: Path) -> list[dict[str, Any]]:
        path = root / "usage_ledger.jsonl"
        if not path.is_file():
            return []
        rows = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
        return rows

    def snapshot(root: Path, ignore_locks: bool = False) -> dict[str, tuple[int, int, str]]:
        out: dict[str, tuple[int, int, str]] = {}
        if not root.exists():
            return out
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            if ignore_locks and rel.startswith("locks/"):
                continue
            stat = path.stat()
            out[rel] = (
                stat.st_size,
                stat.st_mtime_ns,
                hashlib.sha256(path.read_bytes()).hexdigest(),
            )
        return out

    def make_event(
        event_id: str,
        outcome: str = "unknown",
        skill_path: str = "system/git-repo-recovery/SKILL.md",
        skill_name: str = "git-repo-recovery",
        conv: Any = "conv-1",
        execution_num: Any = 2,
        model: str = "gemini-test",
        reason: str = "NO_TOOL_CALL",
        evidence: str = "C:/tmp/transcript.jsonl",
    ) -> dict[str, Any]:
        return {
            "event_id": event_id,
            "source": "antigravity",
            "conversation_id": conv,
            "execution_num": execution_num,
            "model_version": model,
            "termination_reason": reason,
            "fully_idle": True,
            "outcome": outcome,
            "evidence_ref": evidence,
            "repo_head": "d" * 40,
            "skills": [
                {"skill": skill_name, "skill_path": skill_path, "commit_sha": "e" * 40}
            ],
            "recorded_at": "2026-12-29T00:00:00Z",
        }

    def write_events(path: Path, items: list[Any]) -> None:
        lines = []
        for item in items:
            lines.append(item if isinstance(item, str) else json.dumps(item, ensure_ascii=False))
        path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    def make_standard_state(root: Path) -> None:
        write_candidate(
            root,
            "cand-a",
            "ins-a",
            "DEPLOYED",
            target_files=["system/git-repo-recovery/SKILL.md"],
            validated_files=["00_foo.md", "system/git-repo-recovery/SKILL.md"],
        )
        write_candidate(
            root,
            "cand-b",
            "ins-b",
            "DEPLOYED",
            target_files=["agent/agent-guild/SKILL.md"],
            validated_files=["defaults/wb-ponytail/SKILL.md"],
        )
        write_candidate(
            root,
            "cand-c",
            "ins-c",
            "PROVEN",
            target_files=["engineering/wb-subagent-delegation/SKILL.md"],
        )
        write_candidate(
            root,
            "cand-d",
            "ins-d",
            "VALIDATED",
            target_files=["system/not-deployed/SKILL.md"],
        )

    check(
        "normalize_skill_path_windows_dot_segments",
        normalize_skill_path("system\\git-repo-recovery\\./SKILL.md")
        == "system/git-repo-recovery/SKILL.md",
        str(normalize_skill_path("system\\git-repo-recovery\\./SKILL.md")),
    )
    check(
        "normalize_skill_path_rejects_traversal_and_absolute",
        normalize_skill_path("system/git-repo-recovery/../git-repo-recovery/SKILL.md") is None
        and normalize_skill_path("/system/git-repo-recovery/SKILL.md") is None
        and normalize_skill_path("X:\\repo\\skills\\system\\git-repo-recovery\\SKILL.md") is None,
        "traversal/absolute not rejected",
    )
    check(
        "normalize_outcome_only_negative",
        normalize_outcome("negative") == "negative"
        and normalize_outcome("positive") == "unknown"
        and normalize_outcome("regression") == "unknown"
        and normalize_outcome(None) == "unknown",
        "outcome coercion failed",
    )

    with tempfile.TemporaryDirectory(prefix="usage_bridge_selftest_") as tmp:
        base = Path(tmp)

        s0 = base / "state_empty"
        make_standard_state(s0)
        rc, out, err = run_cli(
            ["sync", "--events", str(base / "missing.jsonl"), "--state-dir", str(s0), "--json"]
        )
        try:
            data = json.loads(out)
        except Exception:
            data = {}
        check(
            "sync_missing_events_returns_zero",
            rc == 0 and data.get("events_total") == 0 and data.get("ok") is True,
            f"rc={rc} out={out[:200]} err={err[:200]}",
        )
        empty_events = base / "empty.jsonl"
        empty_events.write_text("", encoding="utf-8")
        rc, out, err = run_cli(
            ["sync", "--events", str(empty_events), "--state-dir", str(s0), "--json"]
        )
        try:
            data_empty = json.loads(out)
        except Exception:
            data_empty = {}
        check(
            "sync_empty_events_returns_zero",
            rc == 0
            and data_empty.get("events_total") == 0
            and not (s0 / "usage_ledger.jsonl").exists(),
            f"rc={rc} out={out[:200]}",
        )

        s1 = base / "state_unknown"
        make_standard_state(s1)
        events_unknown = base / "events_unknown.jsonl"
        write_events(
            events_unknown,
            [
                make_event(
                    "evt-unknown-1",
                    "unknown",
                    skill_path="system\\git-repo-recovery\\./SKILL.md",
                )
            ],
        )
        rc, out, err = run_cli(
            ["sync", "--events", str(events_unknown), "--state-dir", str(s1), "--json"]
        )
        try:
            data = json.loads(out)
        except Exception:
            data = {}
        check(
            "unknown_sync_recorded_one_candidate",
            rc == 0
            and data.get("recorded") == 1
            and data.get("duplicate") == 0
            and data.get("rejected") == 0
            and data.get("events_total") == 1
            and len(data.get("results") or []) == 1
            and data["results"][0].get("candidate_id") == "cand-a"
            and data["results"][0].get("insight_id") == "ins-a"
            and data["results"][0].get("outcome") == "unknown"
            and data["results"][0].get("task_id") == "antigravity:conv-1:2"
            and data["results"][0].get("decision") == "RECORDED",
            f"rc={rc} data={json.dumps(data, ensure_ascii=False)[:500]} err={err[:200]}",
        )
        rows = read_ledger(s1)
        row = rows[0] if len(rows) == 1 else {}
        check(
            "unknown_ledger_fields",
            len(rows) == 1
            and row.get("recorded") is True
            and row.get("candidate_id") == "cand-a"
            and row.get("insight_id") == "ins-a"
            and row.get("outcome") == "unknown"
            and row.get("event_id") == "evt-unknown-1"
            and row.get("task_id") == "antigravity:conv-1:2"
            and row.get("model_version") == "gemini-test"
            and row.get("evidence_ref") == "C:/tmp/transcript.jsonl"
            and row.get("note")
            == "antigravity hook skill=git-repo-recovery; termination_reason=NO_TOOL_CALL"
            and not row.get("commit_sha")
            and not row.get("deployment_id"),
            str(row)[:500],
        )
        st_a = read_state(s1, "cand-a")
        check(
            "unknown_does_not_count_or_promote",
            st_a.get("status") == "DEPLOYED"
            and st_a.get("usage_count") == 0
            and st_a.get("positive_effect_count") == 0
            and len(st_a.get("task_results") or []) == 1
            and st_a["task_results"][0].get("outcome") == "unknown",
            str(st_a)[:400],
        )
        check(
            "unmatched_candidates_untouched",
            read_state(s1, "cand-b").get("task_results") == []
            and read_state(s1, "cand-c").get("task_results") == []
            and read_state(s1, "cand-d").get("task_results") == [],
            "other candidates mutated",
        )

        before_dup = snapshot(s1, ignore_locks=True)
        rows_before_dup = len(read_ledger(s1))
        rc, out, err = run_cli(
            ["sync", "--events", str(events_unknown), "--state-dir", str(s1), "--json"]
        )
        try:
            data_dup = json.loads(out)
        except Exception:
            data_dup = {}
        check(
            "repeat_sync_all_duplicate",
            rc == 0
            and data_dup.get("duplicate") == 1
            and data_dup.get("recorded") == 0
            and len(data_dup.get("results") or []) == 1
            and data_dup["results"][0].get("decision") == "DUPLICATE",
            f"rc={rc} data={json.dumps(data_dup, ensure_ascii=False)[:400]}",
        )
        check(
            "repeat_sync_no_ledger_or_state_change",
            len(read_ledger(s1)) == rows_before_dup
            and snapshot(s1, ignore_locks=True) == before_dup,
            "state/ledger changed on duplicate",
        )

        s2 = base / "state_negative"
        make_standard_state(s2)
        events_neg = base / "events_negative.jsonl"
        write_events(
            events_neg,
            [
                make_event(
                    "evt-neg-1",
                    "negative",
                    skill_path="defaults\\wb-ponytail\\SKILL.md",
                    skill_name="wb-ponytail",
                    conv="conv-neg",
                    execution_num=5,
                    reason="Error",
                ),
                make_event(
                    "evt-pos-1",
                    "positive",
                    skill_path="system/git-repo-recovery/SKILL.md",
                    conv="conv-pos",
                    execution_num=6,
                ),
                make_event(
                    "evt-reg-1",
                    "regression",
                    skill_path="system/git-repo-recovery/SKILL.md",
                    conv="conv-reg",
                    execution_num=7,
                ),
                make_event(
                    "evt-proven-1",
                    "unknown",
                    skill_path="./engineering/wb-subagent-delegation/SKILL.md",
                    skill_name="wb-subagent-delegation",
                    conv="conv-proven",
                    execution_num=8,
                ),
            ],
        )
        rc, out, err = run_cli(
            ["sync", "--events", str(events_neg), "--state-dir", str(s2), "--json"]
        )
        try:
            data_neg = json.loads(out)
        except Exception:
            data_neg = {}
        check(
            "negative_and_coerced_batch_recorded",
            rc == 0 and data_neg.get("recorded") == 4 and data_neg.get("rejected") == 0,
            f"rc={rc} data={json.dumps(data_neg, ensure_ascii=False)[:500]}",
        )
        by_event: dict[Any, list[dict[str, Any]]] = {}
        for res in data_neg.get("results") or []:
            by_event.setdefault(res.get("event_id"), []).append(res)
        rows_neg = read_ledger(s2)
        rows_by_event: dict[Any, list[dict[str, Any]]] = {}
        for r in rows_neg:
            rows_by_event.setdefault(r.get("event_id"), []).append(r)
        neg_row = (rows_by_event.get("evt-neg-1") or [{}])[0]
        st_b = read_state(s2, "cand-b")
        check(
            "negative_recorded_not_positive",
            neg_row.get("outcome") == "negative"
            and neg_row.get("candidate_id") == "cand-b"
            and neg_row.get("task_id") == "antigravity:conv-neg:5"
            and neg_row.get("note")
            == "antigravity hook skill=wb-ponytail; termination_reason=Error"
            and st_b.get("status") == "DEPLOYED"
            and st_b.get("positive_effect_count") == 0
            and st_b.get("regression_count") == 0
            and [t.get("outcome") for t in (st_b.get("task_results") or [])] == ["negative"],
            f"row={neg_row} state={str(st_b)[:300]}",
        )
        pos_res = (by_event.get("evt-pos-1") or [{}])[0]
        pos_row = (rows_by_event.get("evt-pos-1") or [{}])[0]
        reg_row = (rows_by_event.get("evt-reg-1") or [{}])[0]
        check(
            "positive_and_regression_outcomes_coerced_unknown",
            pos_res.get("outcome") == "unknown"
            and pos_row.get("outcome") == "unknown"
            and reg_row.get("outcome") == "unknown",
            f"pos_res={pos_res} pos_row={pos_row} reg_row={reg_row}",
        )
        st_a2 = read_state(s2, "cand-a")
        st_c2 = read_state(s2, "cand-c")
        check(
            "no_positive_ever_produced",
            all(r.get("outcome") in ("unknown", "negative") for r in rows_neg)
            and all(
                t.get("outcome") != "positive"
                for cid in ("cand-a", "cand-b", "cand-c")
                for t in (read_state(s2, cid).get("task_results") or [])
            )
            and st_a2.get("status") == "DEPLOYED"
            and st_a2.get("positive_effect_count") == 0
            and st_a2.get("regression_count") == 0,
            f"outcomes={[r.get('outcome') for r in rows_neg]}",
        )
        check(
            "proven_candidate_stays_proven_on_unknown",
            st_c2.get("status") == "PROVEN"
            and [t.get("outcome") for t in (st_c2.get("task_results") or [])] == ["unknown"],
            f"state={str(st_c2)[:300]}",
        )

        s3 = base / "state_skip"
        make_standard_state(s3)
        events_bad = base / "events_bad.jsonl"
        bad_lines = [
            "{not valid json",
            "[]",
            "",
            json.dumps(
                make_event(
                    "evt-unmatched", "unknown", skill_path="system/not-deployed/SKILL.md"
                ),
                ensure_ascii=False,
            ),
            json.dumps(
                make_event(
                    "evt-traversal",
                    "unknown",
                    skill_path="system/git-repo-recovery/../git-repo-recovery/SKILL.md",
                ),
                ensure_ascii=False,
            ),
            json.dumps(
                {
                    "skills": [
                        {"skill": "x", "skill_path": "system/git-repo-recovery/SKILL.md"}
                    ]
                },
                ensure_ascii=False,
            ),
            json.dumps({"event_id": "evt-no-skills", "outcome": "unknown"}, ensure_ascii=False),
            json.dumps(make_event("evt-badline-ok", "unknown"), ensure_ascii=False),
        ]
        events_bad.write_text("\n".join(bad_lines) + "\n", encoding="utf-8")
        rc, out, err = run_cli(
            ["sync", "--events", str(events_bad), "--state-dir", str(s3), "--json"]
        )
        try:
            data_bad = json.loads(out)
        except Exception:
            data_bad = {}
        check(
            "bad_lines_and_unmatched_skipped_return_zero",
            rc == 0
            and data_bad.get("skipped_lines") == 2
            and data_bad.get("skipped_events") == 4
            and data_bad.get("recorded") == 1
            and len(data_bad.get("results") or []) == 1
            and data_bad["results"][0].get("event_id") == "evt-badline-ok",
            f"rc={rc} data={json.dumps(data_bad, ensure_ascii=False)[:600]} err={err[:200]}",
        )
        rows_bad = read_ledger(s3)
        check(
            "skipped_events_do_not_write_ledger",
            len(rows_bad) == 1
            and rows_bad[0].get("event_id") == "evt-badline-ok"
            and read_state(s3, "cand-d").get("task_results") == [],
            f"rows={rows_bad}",
        )

        s4 = base / "state_dry"
        make_standard_state(s4)
        events_dry = base / "events_dry.jsonl"
        write_events(events_dry, [make_event("evt-dry-1", "unknown")])
        snap_dry = snapshot(s4)
        rc, out, err = run_cli(
            [
                "sync",
                "--events",
                str(events_dry),
                "--state-dir",
                str(s4),
                "--dry-run",
                "--json",
            ]
        )
        try:
            data_dry = json.loads(out)
        except Exception:
            data_dry = {}
        check(
            "dry_run_reports_plan_without_writes",
            rc == 0
            and data_dry.get("dry_run") is True
            and data_dry.get("planned") == 1
            and data_dry.get("recorded") == 0
            and (data_dry.get("results") or [{}])[0].get("decision") == "DRY_RUN"
            and snapshot(s4) == snap_dry
            and not (s4 / "usage_ledger.jsonl").exists(),
            f"rc={rc} data={json.dumps(data_dry, ensure_ascii=False)[:400]}",
        )

        s5 = base / "state_fallback"
        make_standard_state(s5)
        events_fb = base / "events_fallback.jsonl"
        write_events(
            events_fb,
            [make_event("evt-fallback-1", "unknown", conv="", execution_num=None)],
        )
        rc, out, err = run_cli(
            ["sync", "--events", str(events_fb), "--state-dir", str(s5), "--json"]
        )
        rows_fb = read_ledger(s5)
        check(
            "missing_conversation_falls_back_to_event_id",
            rc == 0
            and len(rows_fb) == 1
            and rows_fb[0].get("task_id") == "evt-fallback-1",
            f"rows={rows_fb}",
        )

        s6 = base / "state_api"
        make_standard_state(s6)
        api_results = ingest_event(
            make_event("evt-api-1", "negative"), state_dir=s6
        )
        check(
            "ingest_event_api_returns_result",
            len(api_results) == 1
            and api_results[0].get("decision") == "RECORDED"
            and api_results[0].get("outcome") == "negative",
            str(api_results)[:300],
        )
        rc, out, err = run_cli(
            ["sync", "--events", str(base / "missing2.jsonl"), "--state-dir", str(s6)]
        )
        check("sync_non_json_output_returns_zero", rc == 0 and "SUMMARY" in out, f"rc={rc} out={out[:200]}")

    for name in passed:
        print(f"PASS {name}")
    for name in failed:
        print(f"FAIL {name}")
    if failed:
        print(f"SELF-TEST FAILED ({len(passed)} passed, {len(failed)} failed)")
        return 1
    print(f"SELF-TEST OK ({len(passed)}/{len(passed)}); temp dir cleaned")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        prog="usage_bridge.py",
        description="Bridge Antigravity usage events to learning_loop.track_usage",
    )
    sub = parser.add_subparsers(dest="command")
    p_sync = sub.add_parser("sync")
    p_sync.add_argument("--events", default=str(DEFAULT_EVENTS_PATH))
    p_sync.add_argument("--state-dir", default=str(DEFAULT_STATE_DIR))
    p_sync.add_argument("--dry-run", action="store_true")
    p_sync.add_argument("--json", action="store_true")
    p_ing = sub.add_parser("ingest-event")
    p_ing.add_argument("--state-dir", default=str(DEFAULT_STATE_DIR))
    p_ing.add_argument("--event-file", default="")
    p_ing.add_argument("--dry-run", action="store_true")
    p_ing.add_argument("--json", action="store_true")
    sub.add_parser("self-test")
    if not args:
        parser.print_help()
        return 0
    ns = parser.parse_args(args)
    if ns.command == "self-test":
        try:
            return run_self_test()
        except Exception as exc:
            print(f"usage_bridge self-test failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
    if ns.command == "sync":
        summary = sync_events(Path(ns.events), Path(ns.state_dir), dry_run=bool(ns.dry_run))
        _print_summary(summary, bool(ns.json))
        return 0
    if ns.command == "ingest-event":
        raw = ""
        if ns.event_file:
            try:
                raw = Path(ns.event_file).read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                print(f"ingest-event read error: {exc}", file=sys.stderr)
                return 0
        else:
            raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        event: Any = None
        stripped = raw.strip()
        if stripped:
            try:
                event = json.loads(stripped)
            except Exception:
                for line in stripped.splitlines():
                    if line.strip():
                        try:
                            event = json.loads(line)
                        except Exception:
                            event = None
                        break
        results = ingest_event(event, state_dir=Path(ns.state_dir), dry_run=bool(ns.dry_run))
        _print_results(results, bool(ns.json))
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
