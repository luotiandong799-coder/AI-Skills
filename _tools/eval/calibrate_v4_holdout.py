#!/usr/bin/env python3
"""Online holdout baseline calibrator for RSI v4b mainline (d4-2).

Runs holdout-only baseline evaluation across real_v4b_* suites (after 480/480
independent review passes), selects >=16 suites strictly within [0.30, 0.60]
pass_rate with failures >= 6 and errors == 0, and populates the shared baseline
cache directory (bc/<sanitized_seed_id>) for zero-cost reuse in subsequent V1/V2
swap runs.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import rsi_eval  # noqa: E402
import swap_runner  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def calibrate_holdout(
    *,
    repo_root: Path,
    seeds_in: Path,
    out_path: Path,
    baseline_cache_root: Path,
    model: str,
    workers: int = 4,
    min_pass: float = 0.30,
    max_pass: float = 0.60,
    min_failures: int = 6,
    target: int = 16,
    error_retries: int = 2,
    offline_runner=None,
) -> dict:
    payload = json.loads(seeds_in.read_text(encoding="utf-8"))
    seeds = list(payload.get("seeds") or [])
    if not seeds:
        raise ValueError(f"no seeds found in {seeds_in}")

    baseline_cache_root.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []
    qualified_primary: list[tuple[dict, dict]] = []
    qualified_backup: list[tuple[dict, dict]] = []

    for idx, seed in enumerate(seeds):
        seed_id = str(seed["seed_id"])
        skill_dir = repo_root / str(seed["skill_dir"])
        suite_dir = repo_root / str(seed["suite"])
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            raise FileNotFoundError(f"SKILL.md not found: {skill_file}")
        if not (suite_dir / "holdout.json").is_file():
            raise FileNotFoundError(f"holdout.json not found: {suite_dir / 'holdout.json'}")

        skill_bytes = skill_file.read_bytes()
        skill_text = skill_bytes.decode("utf-8")
        skill_sha = hashlib.sha256(skill_bytes).hexdigest()

        sanitized = swap_runner.sanitize_id(seed_id) if hasattr(swap_runner, "sanitize_id") else seed_id.replace("/", "_")
        seed_bc_dir = baseline_cache_root / sanitized
        seed_bc_dir.mkdir(parents=True, exist_ok=True)

        rep = rsi_eval.run_suite_cases(
            skill_text,
            suite_dir,
            "holdout",
            model,
            workers=workers,
            offline_runner=offline_runner,
            baseline_cache_dir=seed_bc_dir,
            expected_baseline_sha=skill_sha,
            error_retries=error_retries,
        )
        rows = list(rep.get("results") or [])
        total = len(rows)
        passed = sum(1 for r in rows if r and r.get("pass"))
        errors = int(rep.get("errors", 0))
        failures = total - passed
        pass_rate = round(passed / total, 4) if total else 0.0
        ok = (min_pass <= pass_rate <= max_pass) and (failures >= min_failures) and (errors == 0)

        stat = {
            "seed_id": seed_id,
            "skill": skill_dir.name,
            "suite": str(seed["suite"]),
            "role": seed.get("role") or ("primary" if idx < target else "backup"),
            "total": total,
            "passed": passed,
            "failures": failures,
            "errors": errors,
            "pass_rate": pass_rate,
            "qualified": ok,
            "baseline_cache_dir": str(seed_bc_dir),
            "skill_sha256": skill_sha,
        }
        results.append(stat)

        updated_seed = dict(seed)
        updated_seed["model"] = model
        updated_seed["holdout_baseline"] = {
            "pass_rate": pass_rate,
            "passed": passed,
            "failures": failures,
            "total": total,
            "errors": errors,
            "calibrated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        }
        if ok:
            if stat["role"] == "primary":
                qualified_primary.append((updated_seed, stat))
            else:
                qualified_backup.append((updated_seed, stat))

    # Deterministic selection: all qualified primary first, then backfill from backup sorted by (abs(pass_rate - 0.45), skill)
    selected: list[dict] = [s for s, _ in qualified_primary]
    need = max(0, target - len(selected))
    if need > 0 and qualified_backup:
        qualified_backup.sort(key=lambda pair: (abs(pair[1]["pass_rate"] - 0.45), pair[1]["skill"]))
        selected.extend(s for s, _ in qualified_backup[:need])

    # Deduplicate by skill_dir
    dedup_selected: list[dict] = []
    seen_skills: set[str] = set()
    for s in selected:
        sk = str(s["skill_dir"])
        if sk not in seen_skills:
            seen_skills.add(sk)
            dedup_selected.append(s)

    out_payload = {
        "schema": payload.get("schema", "wb.rsi.swap_seeds.v1"),
        "meta": dict(payload.get("meta") or {}),
        "calibration_summary": {
            "calibrated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "model": model,
            "window": [min_pass, max_pass],
            "min_failures": min_failures,
            "target": target,
            "total_evaluated": len(results),
            "qualified_total": len(qualified_primary) + len(qualified_backup),
            "locked_count": len(dedup_selected),
            "target_met": len(dedup_selected) >= target,
            "baseline_cache_root": str(baseline_cache_root),
            "per_suite": results,
        },
        "seeds": dedup_selected,
    }
    out_payload["meta"]["answer_model"] = model
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out_payload["calibration_summary"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Calibrate real_v4b_* holdout baselines (d4-2).")
    parser.add_argument("--repo-root", default=str(REPO_ROOT))
    parser.add_argument("--seeds-in", default=str(EVAL_DIR / "swap_seeds_v4b.json"))
    parser.add_argument("--out", default=r"D:\rsi_rt_v4\live\swap_seeds_v4b_live.json")
    parser.add_argument("--baseline-cache-dir", default=r"D:\rsi_rt_v4\live\bc")
    parser.add_argument("--model", default=swap_runner.DEFAULT_MODEL)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--min-pass", type=float, default=0.30)
    parser.add_argument("--max-pass", type=float, default=0.60)
    parser.add_argument("--min-failures", type=int, default=6)
    parser.add_argument("--target", type=int, default=16)
    parser.add_argument("--error-retries", type=int, default=2)
    parser.add_argument(
        "--online-execute",
        action="store_true",
        help="Explicit opt-in required to invoke live model APIs for d4-2 holdout calibration.",
    )
    args = parser.parse_args()

    if not args.online_execute:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "REFUSED_WITHOUT_ONLINE_FLAG: pass --online-execute when live model endpoint is ready.",
                },
                ensure_ascii=False,
            )
        )
        return 2

    summary = calibrate_holdout(
        repo_root=Path(args.repo_root),
        seeds_in=Path(args.seeds_in),
        out_path=Path(args.out),
        baseline_cache_root=Path(args.baseline_cache_dir),
        model=args.model,
        workers=args.workers,
        min_pass=args.min_pass,
        max_pass=args.max_pass,
        min_failures=args.min_failures,
        target=args.target,
        error_retries=args.error_retries,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["target_met"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
