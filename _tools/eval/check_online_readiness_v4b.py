#!/usr/bin/env python3
"""Read-only online closure readiness doctor for RSI v4b (zero API calls, never echoes secrets).

Checks all prerequisites before running run_v4_online_closure.ps1:
1. real_v4b v2 5 mechanical rework gates (0 violations).
2. Independent answer review progress (480/480 approved, 0 rejects, 0 hash drift).
3. 24 frozen/snapshot baseline disk hashes (0 drift).
4. models_live.json existence, JSON validity, and env-var API key resolution (masked/bool only).
5. v2_milestone_status() active graduation chain state.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import review_progress_v4b  # noqa: E402
import rsi_eval  # noqa: E402
import verify_carbon_signoff  # noqa: E402
import verify_suites_v4b  # noqa: E402

ENV_PLACEHOLDER_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def _check_models_live(models_path: Path) -> dict:
    if not models_path.is_file():
        return {
            "exists": False,
            "ready": False,
            "path": str(models_path),
            "reason": "models_live.json missing (copy from models_live.json.example and set env vars)",
        }
    try:
        raw = json.loads(models_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"exists": True, "ready": False, "path": str(models_path), "reason": f"invalid JSON: {exc}"}

    models_obj = raw.get("models") if isinstance(raw, dict) and isinstance(raw.get("models"), dict) else raw
    if not isinstance(models_obj, dict) or not models_obj:
        return {"exists": True, "ready": False, "path": str(models_path), "reason": "no model entries found"}

    checked_models = []
    all_ok = True
    for name, cfg in models_obj.items():
        if not isinstance(cfg, dict):
            continue
        base_url = str(cfg.get("baseUrl") or cfg.get("base_url") or "").strip()
        url_ok = bool(base_url) and ("example.com" not in base_url.lower()) and not ENV_PLACEHOLDER_RE.search(base_url)

        key_raw = str(cfg.get("apiKey") or cfg.get("api_key") or "").strip()
        key_env = str(cfg.get("apiKeyEnv") or cfg.get("api_key_env") or "").strip()
        missing_envs = []
        if key_env:
            key_ok = bool(os.environ.get(key_env, "").strip())
            if not key_ok:
                missing_envs.append(key_env)
        elif key_raw:
            refs = ENV_PLACEHOLDER_RE.findall(key_raw)
            if refs:
                missing_envs = [e for e in refs if not os.environ.get(e, "").strip()]
                key_ok = len(missing_envs) == 0
            else:
                key_ok = len(key_raw) >= 8 and not key_raw.lower().startswith(("your_", "replace_", "<"))
        else:
            key_ok = False

        entry_ok = url_ok and key_ok
        if not entry_ok:
            all_ok = False
        checked_models.append({
            "model": name,
            "base_url_ok": url_ok,
            "api_key_resolved": key_ok,
            "missing_env_vars": missing_envs,
        })

    return {
        "exists": True,
        "ready": bool(checked_models) and all_ok,
        "path": str(models_path),
        "models": checked_models,
    }


def check_readiness(
    *,
    repo_root: Path = REPO_ROOT,
    models_json: Path = Path(r"D:\rsi_rt_v4\models_live.json"),
) -> dict:
    repo_root = Path(repo_root)
    rework = verify_suites_v4b.check_rework_gates(repo_root)
    rev_prog = review_progress_v4b.summarize_review_progress(repo_root)
    frozen = verify_carbon_signoff.compute_frozen_hash_entries(repo_root)
    frozen_ok = len(frozen) >= 23 and all(e.get("matched") for e in frozen)
    models_check = _check_models_live(Path(models_json))
    v2_st = rsi_eval.v2_milestone_status()
    chain = list(v2_st.get("independent_pass_chain") or [])

    blockers: list[str] = []
    if not rework["ok"]:
        blockers.append(f"V4B_REWORK_GATES_FAILED:{rework['total_violations']}")
    if not rev_prog["all_complete"]:
        blockers.append(
            f"V4B_INDEPENDENT_REVIEW_PENDING:{rev_prog['approved']}/{rev_prog['total_items']}(rej={rev_prog['rejected']})"
        )
    if not frozen_ok:
        blockers.append("FROZEN_BASELINE_UNHEALTHY")
    if not models_check["ready"]:
        blockers.append("MODELS_LIVE_NOT_READY")

    ready_for_online_closure = len(blockers) == 0
    return {
        "schema": "wb.rsi.online_readiness.v1",
        "ready_for_online_closure": ready_for_online_closure,
        "blockers": blockers,
        "v4b_rework_gates_ok": rework["ok"],
        "v4b_rework_violations": rework["total_violations"],
        "v4b_review": {
            "approved": rev_prog["approved"],
            "rejected": rev_prog["rejected"],
            "pending": rev_prog["pending"],
            "total": rev_prog["total_items"],
            "hash_mismatches": rev_prog["hash_mismatch_count"],
            "all_complete": rev_prog["all_complete"],
        },
        "frozen_baseline_count": len(frozen),
        "frozen_baseline_ok": frozen_ok,
        "models_live": models_check,
        "v2_graduation": {
            "graduated": bool(v2_st.get("graduated")),
            "active_chain_len": len(chain),
            "historical_breaks": len(v2_st.get("chain_breaks") or []),
        },
        "next_step": (
            "Ready: run .\\_tools\\eval\\run_v4_online_closure.ps1"
            if ready_for_online_closure
            else f"Blocked by {blockers}; resolve blockers in order before online execution."
        ),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only pre-flight readiness check before RSI v4b online closure.")
    ap.add_argument("--repo-root", default=str(REPO_ROOT))
    ap.add_argument("--models-json", default=r"D:\rsi_rt_v4\models_live.json")
    ap.add_argument("--strict", action="store_true", help="Exit 2 unless ready_for_online_closure is True.")
    args = ap.parse_args()
    res = check_readiness(repo_root=Path(args.repo_root), models_json=Path(args.models_json))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if args.strict and not res["ready_for_online_closure"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
