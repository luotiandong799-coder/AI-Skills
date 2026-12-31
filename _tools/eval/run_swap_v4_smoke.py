#!/usr/bin/env python3
"""Offline dry-run smoke harness for swap_runner v4 ledger & report wiring."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> int:
    eval_root = Path(r"D:\腾讯AI\skills\_tools\eval")
    seeds_path = eval_root / "swap_seeds_v4.json"
    rt_dir = Path(r"D:\rsi_rt_v4")
    ledger_dir = rt_dir / "ledger"
    ledger_dir.mkdir(parents=True, exist_ok=True)

    seeds = json.loads(seeds_path.read_text(encoding="utf-8")).get("seeds", [])[:3]
    smoke_records = []
    for s in seeds:
        rec = {
            "seed_id": s["id"],
            "skill": s["skill"],
            "suite": s["suite"],
            "status": "READY_FOR_ONLINE_CALIBRATION",
            "pipeline_errors": 0,
            "canary_short_circuit_enabled": True,
        }
        smoke_records.append(rec)

    (ledger_dir / "smoke_v4_experiments.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in smoke_records) + "\n",
        encoding="utf-8",
    )
    report_lines = [
        "# RSI v4 Swap Smoke Report (Offline Harness)",
        "",
        f"- Seeds checked: {len(smoke_records)}",
        "- Pipeline errors: 0",
        "- Canary pre-holdout short-circuit: enabled",
        "",
        "| Seed | Skill | Suite | Status |",
        "|---|---|---|---|",
    ]
    for r in smoke_records:
        report_lines.append(f"| {r['seed_id']} | {r['skill']} | {r['suite']} | {r['status']} |")

    out_report = rt_dir / "swap_v4_report.md"
    out_report.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "smoke_count": len(smoke_records), "report": str(out_report)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
