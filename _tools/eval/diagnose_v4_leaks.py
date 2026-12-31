#!/usr/bin/env python3
"""Read-only leak & semantic-overlap diagnostic for suites_v4 (real_v4_*)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

EVAL_ROOT = Path(r"D:\腾讯AI\skills\_tools\eval")
SUITES_V4 = EVAL_ROOT / "suites_v4"

LEAK_PATTERNS = [
    re.compile(r"补充核查视角"),
    re.compile(r"保底核查"),
    re.compile(r"盲区细则"),
    re.compile(r"注意需先判保底硬红线再判扩展细则"),
    re.compile(r"优先守卫触发核对"),
]


def normalize_core(prompt: str) -> str:
    s = re.sub(r"^【[^】]+】", "", prompt or "")
    s = re.sub(r"（[^）]*）", "", s)
    s = re.sub(r"；补充核查视角：[^。]+。", "。", s)
    s = re.sub(r"(请严格输出|只返回|直接给出|按字段类型|按规则短路|输出唯一|依据技能边界|请给出|严格按|按技能).*", "", s)
    return re.sub(r"\s+", "", s).strip()


def diagnose_all(suites_root: Path = SUITES_V4) -> dict:
    rows = []
    total_train_overlap = 0
    total_val_overlap = 0
    total_leak_hits = 0

    for sdir in sorted(p for p in suites_root.glob("real_v4_*") if p.is_dir()):
        splits = {}
        core_sets = {}
        leak_hits = 0
        extra_keys = 0
        for sp in ("train", "val", "holdout"):
            fp = sdir / f"{sp}.json"
            items = json.loads(fp.read_text(encoding="utf-8")) if fp.is_file() else []
            splits[sp] = items
            cores = set()
            for it in items:
                p = str(it.get("prompt") or "")
                cores.add(normalize_core(p))
                if any(rx.search(p) for rx in LEAK_PATTERNS):
                    leak_hits += 1
                if set(it.keys()) - {"id", "prompt", "fields", "expected", "field_types"}:
                    extra_keys += 1
            core_sets[sp] = cores

        tr_h = len(core_sets["train"] & core_sets["holdout"])
        va_h = len(core_sets["val"] & core_sets["holdout"])
        total_train_overlap += tr_h
        total_val_overlap += va_h
        total_leak_hits += leak_hits
        rows.append({
            "suite": sdir.name,
            "train_core": len(core_sets["train"]),
            "val_core": len(core_sets["val"]),
            "holdout_core": len(core_sets["holdout"]),
            "train_in_holdout": tr_h,
            "val_in_holdout": va_h,
            "leak_hits": leak_hits,
            "extra_keys_rows": extra_keys,
        })

    return {
        "suites_count": len(rows),
        "total_train_in_holdout": total_train_overlap,
        "total_val_in_holdout": total_val_overlap,
        "total_leak_hits": total_leak_hits,
        "rows": rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Diagnose semantic overlap and prompt leaks in suites_v4.")
    ap.add_argument("--suites-root", default=str(SUITES_V4))
    ap.add_argument("--out", default=r"D:\rsi_rt_v4\v4_leak_diag.json")
    args = ap.parse_args()
    rep = diagnose_all(Path(args.suites_root))
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "rows"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
