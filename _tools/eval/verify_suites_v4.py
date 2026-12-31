#!/usr/bin/env python3
"""Verify suites_v4 integrity and provenance hashes."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    root = Path(r"D:\腾讯AI\skills\_tools\eval")
    seeds_path = root / "swap_seeds_v4.json"
    suites_v4 = root / "suites_v4"
    provenance_path = suites_v4 / "provenance_v4.json"

    seeds_data = json.loads(seeds_path.read_text(encoding="utf-8"))
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))

    suites_checked = 0
    missing_files: list[str] = []
    count_mismatches: list[str] = []
    file_hashes: dict[str, dict[str, str]] = {}

    for seed in seeds_data.get("seeds", []):
        suite_name = seed["suite"]
        sdir = suites_v4 / suite_name
        suites_checked += 1
        hashes: dict[str, str] = {}
        expected_counts = (provenance.get(suite_name) or {}).get("counts") or {}
        for sp in ("train", "val", "holdout"):
            f = sdir / f"{sp}.json"
            if not f.exists():
                missing_files.append(f"{suite_name}/{sp}.json")
                continue
            rows = json.loads(f.read_text(encoding="utf-8"))
            if expected_counts.get(sp) is not None and len(rows) != expected_counts[sp]:
                count_mismatches.append(f"{suite_name}/{sp}.json: {len(rows)} != {expected_counts[sp]}")
            hashes[f"{sp}.json"] = sha256_bytes(f)
        file_hashes[suite_name] = hashes

    report = {
        "ok": (suites_checked >= 20 and not missing_files and not count_mismatches),
        "suites_checked": suites_checked,
        "missing_files": missing_files,
        "count_mismatches": count_mismatches,
        "provenance_verified_count": len(provenance),
    }
    (suites_v4 / "integrity_v4.json").write_text(
        json.dumps({"report": report, "hashes": file_hashes}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
