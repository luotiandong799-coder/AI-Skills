#!/usr/bin/env python3
"""Anti-leakage, scenario-disjoint verifier for RSI v5 (real_v5_*) suites."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

EVAL_ROOT = Path(r"D:\腾讯AI\skills\_tools\eval")
REQUIRED_KEYS = {"id", "prompt", "fields", "expected", "field_types"}
FORBIDDEN_PROMPT_PATTERNS = [
    re.compile(r"补充核查视角"),
    re.compile(r"保底核查"),
    re.compile(r"盲区细则"),
    re.compile(r"先判.{0,12}再判"),
    re.compile(r"优先守卫"),
]
FORBIDDEN_ENUM_PREFIXES = ("base_", "kb_")


def verify_suite_v5(suite_dir: Path, provenance_entry: dict) -> list[str]:
    errs: list[str] = []
    if not suite_dir.is_dir():
        return [f"missing suite dir: {suite_dir}"]

    scenario_splits: dict[str, set[str]] = {}
    for sp in ("train", "val", "holdout"):
        fp = suite_dir / f"{sp}.json"
        if not fp.is_file():
            errs.append(f"missing {sp}.json")
            continue
        rows = json.loads(fp.read_text(encoding="utf-8"))
        want = {"train": 5, "val": 5, "holdout": 14}[sp]
        if len(rows) != want:
            errs.append(f"{sp}.json count {len(rows)} != {want}")
        for r in rows:
            if set(r.keys()) != REQUIRED_KEYS:
                errs.append(f"{sp}/{r.get('id')} keys != standard 5 keys")
            prompt = str(r.get("prompt") or "")
            for rx in FORBIDDEN_PROMPT_PATTERNS:
                if rx.search(prompt):
                    errs.append(f"{sp}/{r.get('id')} prompt leaked pattern {rx.pattern}")
            for k, v in (r.get("expected") or {}).items():
                if isinstance(v, str) and v.startswith(FORBIDDEN_ENUM_PREFIXES):
                    errs.append(f"{sp}/{r.get('id')} expected.{k} leaked prefix {v}")

    prov_cases = provenance_entry.get("cases") or {}
    for sp in ("train", "val", "holdout"):
        rows = json.loads((suite_dir / f"{sp}.json").read_text(encoding="utf-8"))
        for r in rows:
            cid = r.get("id")
            meta = prov_cases.get(cid) or {}
            sid = meta.get("scenario_id")
            if not sid:
                errs.append(f"{cid} missing scenario_id in provenance")
                continue
            for req_m in ("rule_source", "answer_basis", "necessary_condition", "counterfactual"):
                if not meta.get(req_m):
                    errs.append(f"{cid} missing {req_m} in provenance")
            scenario_splits.setdefault(sid, set()).add(sp)

    total_cases = sum(len(json.loads((suite_dir / f"{sp}.json").read_text(encoding="utf-8"))) for sp in ("train", "val", "holdout"))
    if len(scenario_splits) != total_cases:
        errs.append(f"scenario_id not globally unique: {len(scenario_splits)} != {total_cases}")
    for sid, sps in scenario_splits.items():
        if len(sps) > 1:
            errs.append(f"scenario_id {sid} crosses splits: {sorted(sps)}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify real_v5_* anti-leakage and scenario disjointness.")
    ap.add_argument("--suites-root", default=str(EVAL_ROOT / "suites_v5"))
    ap.add_argument("--provenance", default=str(EVAL_ROOT / "suites_v5" / "provenance_v5.json"))
    args = ap.parse_args()
    prov = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    all_errs = []
    for sdir in sorted(p for p in Path(args.suites_root).glob("real_v5_*") if p.is_dir()):
        errs = verify_suite_v5(sdir, prov.get(sdir.name) or {})
        all_errs.extend(f"{sdir.name}: {e}" for e in errs)
    print(json.dumps({"ok": not all_errs, "errors": all_errs}, ensure_ascii=False, indent=2))
    return 0 if not all_errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
