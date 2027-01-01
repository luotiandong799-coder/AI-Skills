#!/usr/bin/env python3
"""Validate Carbon referee JSON sign-off against hard RSI v4 gates (with live disk SHA-256 & chain cross-check)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

REQUIRED_TOP_KEYS = {
    "referee",
    "branch",
    "verdict",
    "mode",
    "checked_hashes",
    "chain_check",
    "violations",
    "blocking_items",
    "signed_at",
    "protected_skill_checks",
}

ALLOWED_VIOLATION_CODES = {
    "FROZEN_FILE_DRIFT",
    "HASH_MISMATCH",
    "HUMAN_REVISION_BREAK",
    "SHA_PARITY_FAILED",
    "MODEL_MISMATCH",
    "BYPASS_PHRASE_DETECTED",
    "PIPELINE_ERRORS",
    "OFFLINE_PRELOCK_AS_LIVE",
}

ALLOWED_BLOCKING_ITEMS = {"d4-2", "d2-2", "d3-1"}
MIN_FROZEN_HASHES = 23
DEFAULT_PROTECTED_BASELINE_REL = "_tools/eval/protected_tasks_post_r1655.json"
REQUIRED_PROTECTED_SKILLS = frozenset({
    "wb-artifact-verification",
    "wb-execute-discipline",
    "wb-skill-authoring",
})


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_swap_runner():
    import swap_runner
    return swap_runner



def _safe_repo_relative_path(value: str) -> bool:
    raw = str(value or "").replace(chr(92), "/")
    p = Path(raw)
    return bool(raw) and not p.is_absolute() and ".." not in p.parts and ":" not in raw


def build_protected_skill_checks(repo_root: Path, baseline_path: str) -> dict:
    """Build a Carbon evidence block from a versioned protected-skills baseline."""
    root = Path(repo_root).resolve()
    rel = str(baseline_path).replace(chr(92), "/")
    if not _safe_repo_relative_path(rel):
        raise ValueError("protected baseline path must be repo-relative and traversal-free")
    baseline_file = (root / rel).resolve()
    if not baseline_file.is_file() or not baseline_file.is_relative_to(root):
        raise FileNotFoundError(f"protected baseline missing or outside repo: {rel}")
    baseline = json.loads(baseline_file.read_text(encoding="utf-8"))
    if not isinstance(baseline, dict):
        raise ValueError("protected baseline root must be an object")
    if baseline.get("schema") != "wb.rsi.protected_tasks.v2":
        raise ValueError("protected baseline schema must be wb.rsi.protected_tasks.v2")
    tasks = baseline.get("tasks") if isinstance(baseline, dict) else None
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("protected baseline tasks must be a non-empty list")
    live = _load_swap_runner().verify_protected(root, baseline_file)
    live_by_dir = {str(x.get("skill_dir") or "").replace(chr(92), "/"): x for x in live.get("tasks", [])}
    checks = []
    for task in tasks:
        sd = str(task.get("skill_dir") or "").replace(chr(92), "/")
        actual = live_by_dir.get(sd, {})
        checks.append({
            "skill": task.get("skill"),
            "skill_dir": sd,
            "expected_skill_sha256": task.get("skill_sha256"),
            "actual_skill_sha256": actual.get("actual"),
            "expected_tree_sha256": task.get("tree_sha256"),
            "actual_tree_sha256": actual.get("actual_tree"),
            "matched": actual.get("ok") is True,
        })
    return {
        "baseline_id": baseline.get("baseline_id"),
        "baseline_path": rel,
        "baseline_sha256": sha256_file(baseline_file),
        "baseline_tasks": checks,
    }


def validate_protected_skill_checks(checks: dict, repo_root: Path | None, verify_disk: bool = True) -> list[str]:
    errors = []
    if not isinstance(checks, dict):
        return ["protected_skill_checks must be an object"]
    for key in ("baseline_id", "baseline_path", "baseline_sha256", "baseline_tasks"):
        if key not in checks:
            errors.append(f"protected_skill_checks missing {key}")
    rel = str(checks.get("baseline_path") or "").replace(chr(92), "/")
    if not _safe_repo_relative_path(rel):
        return errors + ["protected_skill_checks.baseline_path must be safe repo-relative path"]
    if rel != DEFAULT_PROTECTED_BASELINE_REL:
        errors.append(
            f"protected_skill_checks.baseline_path must be {DEFAULT_PROTECTED_BASELINE_REL} (got {rel})"
        )
    if repo_root is None:
        return errors + ["repo_root required for protected skill integrity validation"]
    root = Path(repo_root).resolve()
    baseline_file = (root / rel).resolve()
    if not baseline_file.is_relative_to(root) or not baseline_file.is_file():
        return errors + [f"protected baseline missing/outside repo: {rel}"]
    if sha256_file(baseline_file) != checks.get("baseline_sha256"):
        errors.append(f"protected baseline SHA mismatch: {rel}")
    try:
        baseline = json.loads(baseline_file.read_text(encoding="utf-8"))
    except Exception as exc:
        return errors + [f"protected baseline unreadable: {exc}"]
    if not isinstance(baseline, dict):
        return errors + ["protected baseline root must be an object"]
    if baseline.get("schema") != "wb.rsi.protected_tasks.v2":
        errors.append("protected baseline schema must be wb.rsi.protected_tasks.v2")
    if baseline.get("baseline_id") != checks.get("baseline_id"):
        errors.append("protected baseline_id mismatch")
    baseline_tasks = baseline.get("tasks")
    observed = checks.get("baseline_tasks")
    if not isinstance(baseline_tasks, list) or not baseline_tasks:
        errors.append("protected baseline tasks must be a non-empty list")
        return errors
    if not isinstance(observed, list) or len(observed) != len(baseline_tasks):
        errors.append("protected skill check count differs from baseline")
        return errors
    baseline_skill_names = {str(t.get("skill") or "") for t in baseline_tasks if isinstance(t, dict)}
    missing_required = sorted(REQUIRED_PROTECTED_SKILLS - baseline_skill_names)
    if missing_required:
        errors.append(f"protected baseline missing required skills: {missing_required}")
    seen = set()
    for idx, (item, expected) in enumerate(zip(observed, baseline_tasks)):
        if not isinstance(item, dict):
            errors.append(f"protected_skill_checks.baseline_tasks[{idx}] must be object")
            continue
        sd = str(item.get("skill_dir") or "").replace(chr(92), "/")
        skill = str(item.get("skill") or "")
        if not _safe_repo_relative_path(sd):
            errors.append(f"unsafe protected skill_dir:{sd}")
            continue
        if (skill, sd) in seen:
            errors.append(f"duplicate protected skill entry: {skill}/{sd}")
        seen.add((skill, sd))
        if skill != str(expected.get("skill") or "") or sd != str(expected.get("skill_dir") or "").replace(chr(92), "/"):
            errors.append(f"protected skill identity mismatch at index {idx}")
        if item.get("expected_skill_sha256") != expected.get("skill_sha256"):
            errors.append(f"protected expected SKILL.md SHA differs from baseline: {skill}")
        if item.get("expected_tree_sha256") != expected.get("tree_sha256"):
            errors.append(f"protected expected tree SHA differs from baseline: {skill}")
        if item.get("matched") is not True:
            errors.append(f"protected skill check marked unmatched: {skill}")
        if item.get("actual_skill_sha256") != item.get("expected_skill_sha256"):
            errors.append(f"protected SKILL.md expected/actual mismatch: {skill}")
        if item.get("actual_tree_sha256") != item.get("expected_tree_sha256"):
            errors.append(f"protected tree expected/actual mismatch: {skill}")
    if verify_disk:
        live = _load_swap_runner().verify_protected(root, baseline_file)
        if live.get("ok") is not True:
            for item in live.get("tasks", []):
                if item.get("ok") is not True:
                    errors.append(
                        f"PROTECTED_SKILL_DRIFT: {item.get('skill')}  "
                        f"reasons={item.get('reasons')} "
                        f"skill={str(item.get('actual') or '')[:12]} "
                        f"tree={str(item.get('actual_tree') or '')[:12]}"
                    )
    return errors


def collect_required_frozen_paths(repo_root: Path = REPO_ROOT) -> list[str]:
    """Return the >=23 frozen baseline paths that must remain untouched and hashed."""
    eval_dir = repo_root / "_tools" / "eval"
    rels = [
        "_tools/eval/swap_seeds.json",
        "_tools/eval/protected_tasks.json",
        "_tools/eval/canary_suite.json",
    ]
    for hfile in sorted((eval_dir / "suites").glob("real_v3_*/holdout.json")):
        rels.append(hfile.relative_to(repo_root).as_posix())
    return rels


def compute_frozen_hash_entries(repo_root: Path = REPO_ROOT) -> list[dict]:
    entries = []
    for rel in collect_required_frozen_paths(repo_root):
        p = repo_root / rel
        actual = sha256_file(p) if p.is_file() else ""
        entries.append({
            "path": rel,
            "expected_sha256": actual,
            "actual_sha256": actual,
            "matched": bool(actual),
        })
    return entries


def _cross_check_live_v2_status() -> dict | None:
    try:
        import rsi_eval
        return rsi_eval.v2_milestone_status()
    except Exception:
        return None


def validate_signoff(
    data: dict,
    *,
    repo_root: Path | None = REPO_ROOT,
    verify_disk: bool = True,
    live_v2_status: dict | None = None,
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return False, ["sign-off root must be a JSON object"]

    missing = REQUIRED_TOP_KEYS - set(data.keys())
    extra = set(data.keys()) - REQUIRED_TOP_KEYS
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")
    if extra:
        errors.append(f"unexpected keys: {sorted(extra)}")

    if data.get("referee") != "Carbon":
        errors.append("referee must be 'Carbon'")
    if not isinstance(data.get("branch"), str) or not data["branch"].strip():
        errors.append("branch must be non-empty string")
    if data.get("verdict") not in ("PASS", "REJECT"):
        errors.append("verdict must be PASS or REJECT")
    if data.get("mode") not in ("offline_audit", "online_release_audit"):
        errors.append("mode must be offline_audit or online_release_audit")

    checked_hashes = data.get("checked_hashes")
    checked_by_path: dict[str, dict] = {}
    if not isinstance(checked_hashes, list):
        errors.append("checked_hashes must be a list")
    else:
        if len(checked_hashes) < MIN_FROZEN_HASHES:
            errors.append(
                f"checked_hashes count {len(checked_hashes)} < required {MIN_FROZEN_HASHES} frozen files"
            )
        for i, h in enumerate(checked_hashes):
            if not isinstance(h, dict):
                errors.append(f"checked_hashes[{i}] must be object")
                continue
            for k in ("path", "expected_sha256", "actual_sha256", "matched"):
                if k not in h:
                    errors.append(f"checked_hashes[{i}] missing {k}")
            rel = str(h.get("path") or "").replace(chr(92), "/")
            if rel:
                checked_by_path[rel] = h
            if h.get("matched") is not True:
                errors.append(f"checked_hashes[{i}] unmatched: {rel}")
            if h.get("expected_sha256") != h.get("actual_sha256"):
                errors.append(f"checked_hashes[{i}] expected != actual for {rel}")
            if verify_disk and repo_root is not None and rel:
                disk_path = Path(repo_root) / rel
                if not disk_path.is_file():
                    errors.append(f"checked_hashes[{i}] missing on disk: {rel}")
                else:
                    disk_sha = sha256_file(disk_path)
                    if disk_sha != h.get("actual_sha256") or disk_sha != h.get("expected_sha256"):
                        errors.append(
                            f"FROZEN_FILE_DRIFT on {rel}: disk={disk_sha[:12]} != claimed={str(h.get('actual_sha256'))[:12]}"
                        )

        if verify_disk and repo_root is not None:
            required_frozen = collect_required_frozen_paths(Path(repo_root))
            missing_frozen = [r for r in required_frozen if r not in checked_by_path]
            if missing_frozen:
                errors.append(
                    f"missing required frozen files in checked_hashes ({len(missing_frozen)}): {missing_frozen[:5]}"
                )

    errors.extend(validate_protected_skill_checks(
        data.get("protected_skill_checks"), repo_root=repo_root, verify_disk=verify_disk
    ))

    chain = data.get("chain_check")
    if not isinstance(chain, dict):
        errors.append("chain_check must be an object")
    else:
        for k in (
            "graduated",
            "consecutive_independent_passes",
            "sha_parity_ok",
            "same_responder_model",
        ):
            if k not in chain:
                errors.append(f"chain_check missing {k}")

        # Active graduation chain breaks must be empty; historical archived breaks (e.g. 2026-12-28) do not deadlock.
        if "active_chain_human_breaks" in chain:
            active_breaks = chain.get("active_chain_human_breaks") or []
            if not isinstance(active_breaks, list):
                errors.append("chain_check.active_chain_human_breaks must be a list")
            elif active_breaks:
                errors.append(f"active_chain_human_breaks non-empty: {active_breaks}")
        elif "human_revision_breaks" in chain:
            # Backward-compatible field check when active_chain_human_breaks is not provided.
            legacy_breaks = chain.get("human_revision_breaks") or []
            if legacy_breaks:
                errors.append(f"human_revision_breaks non-empty: {legacy_breaks}")
        else:
            errors.append("chain_check missing active_chain_human_breaks")

        if chain.get("sha_parity_ok") is not True:
            errors.append("sha_parity_ok must be true")
        if chain.get("same_responder_model") is not True:
            errors.append("same_responder_model must be true")

        if data.get("mode") == "online_release_audit":
            if chain.get("graduated") is not True:
                errors.append("online_release_audit requires graduated == true")
            if int(chain.get("consecutive_independent_passes") or 0) < 3:
                errors.append("online_release_audit requires consecutive_independent_passes >= 3")
            st = live_v2_status if live_v2_status is not None else (_cross_check_live_v2_status() if verify_disk else None)
            if st is not None:
                if st.get("graduated") is not True:
                    errors.append("live v2_milestone_status().graduated is not True")
                active_chain = list(st.get("independent_pass_chain") or [])
                if len(active_chain) < 3:
                    errors.append(f"live independent_pass_chain length {len(active_chain)} < 3")
                else:
                    for idx, item in enumerate(active_chain[-3:]):
                        if item.get("human_revision") is True:
                            errors.append(f"live independent_pass_chain[-3][{idx}] has human_revision=True")
                        c_sha = item.get("candidate_sha256")
                        a_sha = item.get("applied_sha256")
                        if c_sha and a_sha and c_sha != a_sha:
                            errors.append(f"live independent_pass_chain[-3][{idx}] sha mismatch")

    violations = data.get("violations")
    if not isinstance(violations, list):
        errors.append("violations must be a list")
    else:
        for i, v in enumerate(violations):
            if not isinstance(v, dict):
                errors.append(f"violations[{i}] must be object")
                continue
            if v.get("code") not in ALLOWED_VIOLATION_CODES:
                errors.append(f"violations[{i}] invalid code: {v.get('code')}")
            if v.get("severity") != "BLOCKER":
                errors.append(f"violations[{i}] severity must be BLOCKER")
            errors.append(f"violation[{i}]: {v.get('code')} - {v.get('detail')}")

    blocking = data.get("blocking_items")
    if not isinstance(blocking, list):
        errors.append("blocking_items must be a list")
    else:
        invalid_b = [b for b in blocking if b not in ALLOWED_BLOCKING_ITEMS]
        if invalid_b:
            errors.append(f"invalid blocking_items: {invalid_b}")
        if blocking:
            errors.append(f"blocking_items non-empty: {blocking}")

    if data.get("verdict") != "PASS":
        errors.append(f"verdict is {data.get('verdict')}")

    return (len(errors) == 0), errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Carbon referee JSON sign-off.")
    parser.add_argument("signoff_json", help="Path to Carbon sign-off JSON file")
    parser.add_argument("--repo-root", default=str(REPO_ROOT), help="Repository root for disk SHA-256 verification")
    args = parser.parse_args()

    payload = json.loads(Path(args.signoff_json).read_text(encoding="utf-8"))
    ok, errors = validate_signoff(payload, repo_root=Path(args.repo_root), verify_disk=True)
    print(json.dumps({"ok": ok, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
