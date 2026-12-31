#!/usr/bin/env python3
"""Mirror frozen real_v3_* suites into isolated real_v4_* suites & swap_seeds_v4.json."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Build isolated real_v4_* suites from real_v3_*.")
    parser.add_argument("--src-suites", default="D:/腾讯AI/skills/_tools/eval/suites")
    parser.add_argument("--out-suites", default="D:/腾讯AI/skills/_tools/eval/suites_v4")
    parser.add_argument("--out-seeds", default="D:/腾讯AI/skills/_tools/eval/swap_seeds_v4.json")
    parser.add_argument("--max-suites", type=int, default=20)
    args = parser.parse_args()

    src_root = Path(args.src_suites)
    out_root = Path(args.out_suites)
    out_root.mkdir(parents=True, exist_ok=True)

    v3_dirs = sorted(p for p in src_root.glob("real_v3_*") if p.is_dir())[: args.max_suites]
    seeds: list[dict] = []
    provenance: dict[str, dict] = {}

    for idx, src_dir in enumerate(v3_dirs, start=1):
        skill_name = src_dir.name.removeprefix("real_v3_")
        v4_name = f"real_v4_{skill_name}"
        dst_dir = out_root / v4_name
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        shutil.copytree(src_dir, dst_dir)

        counts = {}
        for sp in ("train", "val", "holdout"):
            f = dst_dir / f"{sp}.json"
            counts[sp] = len(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else 0

        seeds.append({
            "id": f"v4_seed_{idx:02d}",
            "skill": skill_name,
            "suite": v4_name,
            "calibration_status": "pending_online_holdout",
        })
        provenance[v4_name] = {
            "source_suite": src_dir.name,
            "counts": counts,
        }

    payload = {
        "meta": {
            "suite_version": "real_v4",
            "branch": "feat/rsi-7pt-v4",
            "frozen_baseline_ref": "real_v3_swap_seeds_locked",
            "count": len(seeds),
        },
        "seeds": seeds,
    }
    Path(args.out_seeds).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_root / "provenance_v4.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({"suites_mirrored": len(seeds), "out_suites": str(out_root), "out_seeds": args.out_seeds}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
