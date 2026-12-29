#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JSON / JSONL 接入前判定：形态 → 列并集 → 嵌套压平/展开 → 降级列 → 坏行清单。

只做「能不能安全变成表」的判定，不替代 DuckDB 读入；规则与 SKILL.md
「JSON / JSONL 文件」小节一一对应，--self-test 用固定样本断言每条规则。

用法：
  python3 scripts/json_ingest_check.py --self-test
  python3 scripts/json_ingest_check.py <file.json|file.jsonl>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def detect_shape(text: str) -> str:
    """返回 'ndjson' | 'array' | 'object' | 'unknown'。"""
    stripped = text.strip()
    if not stripped:
        return "unknown"
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        # 整体不是合法 JSON：按每行一个对象试（允许少数坏行，坏行由 load_records 记账）
        lines = [ln for ln in stripped.splitlines() if ln.strip()]
        parsed = 0
        for ln in lines:
            try:
                if isinstance(json.loads(ln), dict):
                    parsed += 1
            except json.JSONDecodeError:
                continue
        if not lines or parsed == 0:
            return "unknown"
        return "ndjson" if parsed / len(lines) >= 0.5 else "unknown"
    if isinstance(payload, list):
        return "array" if all(isinstance(x, dict) for x in payload) else "unknown"
    if isinstance(payload, dict):
        return "object"
    return "unknown"


def _flatten(obj: dict, prefix: str = "") -> dict:
    out: dict = {}
    for k, v in obj.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(_flatten(v, key + "_"))
        else:
            out[key] = v
    return out


def load_records(text: str) -> tuple[list[dict], list[tuple[int, str]]]:
    """按形态取记录；返回 (records, bad_lines[(行号, 原因)])。"""
    shape = detect_shape(text)
    errors: list[tuple[int, str]] = []
    records: list[dict] = []
    if shape == "array":
        records = json.loads(text)
    elif shape == "object":
        records = [json.loads(text)]
    elif shape == "ndjson":
        for i, ln in enumerate(text.splitlines(), start=1):
            if not ln.strip():
                continue
            try:
                obj = json.loads(ln)
                if not isinstance(obj, dict):
                    errors.append((i, "not an object"))
                    continue
                records.append(obj)
            except json.JSONDecodeError as e:
                errors.append((i, f"json error: {e.msg}"))
    else:
        errors.append((0, "unrecognized shape"))
    return records, errors


def audit(text: str) -> dict:
    """输出接入判定：形态、列并集、降级列、展开行、坏行。"""
    shape = detect_shape(text)
    records, errors = load_records(text)
    flat = [_flatten(r) for r in records]

    columns: list[str] = []
    for r in flat:
        for k in r:
            if k not in columns:
                columns.append(k)

    degraded: list[str] = []
    for col in columns:
        kinds = {type(r.get(col)).__name__ for r in flat if col in r and r.get(col) is not None}
        if len(kinds) > 1:
            degraded.append(col)

    exploded: list[tuple[int, int]] = []  # (父行号, 子元素序号)
    for idx, r in enumerate(records):
        for k, v in r.items():
            if isinstance(v, list):
                for j in range(len(v)):
                    exploded.append((idx, j))

    rows = len(records)
    if exploded:
        rows = 0
        for idx, r in enumerate(records):
            span = 1
            for v in r.values():
                if isinstance(v, list):
                    span = max(span, len(v))
            rows += span

    return {
        "shape": shape,
        "records": len(records),
        "columns": columns,
        "col_union": len(columns),
        "degraded": degraded,
        "exploded": exploded,
        "rows_after_explode": rows,
        "bad_lines": errors,
    }


CASES = [
    (
        '{"id": 1, "amt": 10}\n{"id": 2, "amt": 20}\n{"id": 3, "amt": null, "note": "x"}',
        {"shape": "ndjson", "records": 3, "col_union": 3, "degraded": [], "rows_after_explode": 3},
        "NDJSON 新键必须并集进列，缺失值不报错",
    ),
    (
        '[{"id": 1}, {"id": 2}, {"id": 3}]',
        {"shape": "array", "records": 3, "col_union": 1, "rows_after_explode": 3},
        "顶层对象数组按 records 读",
    ),
    (
        '[{"httpRequest": {"status": 200, "latency": "0.1s"}, "labels": {"service": "a"}}]',
        {"shape": "array", "records": 1, "col_union": 3, "rows_after_explode": 1},
        "嵌套对象压成 a_b 点列，不许整块进 TEXT",
    ),
    (
        '[{"id": 1, "tags": ["x", "y"]}, {"id": 2, "tags": ["z"]}]',
        {"shape": "array", "records": 2, "rows_after_explode": 3},
        "数组字段 explode 成多行",
    ),
    (
        '[{"v": 1}, {"v": "x"}]',
        {"shape": "array", "records": 2, "degraded": ["v"]},
        "混型列必须标进降级列",
    ),
    (
        '{"id": 1}\n{"id": 2}\nnot json\n{"id": 4}',
        {"shape": "ndjson", "records": 3, "bad_lines": 1},
        "坏行必须进清单而不是静默丢",
    ),
]


def self_test() -> int:
    fails = []
    for text, expect, note in CASES:
        got = audit(text)
        for k, v in expect.items():
            if k == "bad_lines":
                ok = len(got["bad_lines"]) == v
            else:
                ok = got.get(k) == v
            if not ok:
                fails.append(f"FAIL [{note}] {k}: expect={v} got={got.get(k) if k != 'bad_lines' else len(got['bad_lines'])}")
    print(f"json_ingest_check self-test: {len(CASES) - len(fails)}/{len(CASES)} passed")
    for f in fails:
        print(f)
    return 0 if not fails else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    if len(sys.argv) < 2:
        print("usage: json_ingest_check.py <file> | --self-test")
        sys.exit(0)
    res = audit(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(res, ensure_ascii=False, indent=2))
