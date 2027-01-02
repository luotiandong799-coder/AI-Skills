#!/usr/bin/env python3
"""Normalize JSON/NDJSON tabular input into CSV + deterministic profile summary.

Zero dependency (Python 3 stdlib only), offline, no network, no subprocess.

Usage:
    python scripts/json_profile.py <input.json|input.ndjson|-> --out <normalized.csv>

Accepted table shapes:
    - JSON array of objects: [{"a": 1}, {"a": 2, "b": 3}]
    - NDJSON lines of objects: one JSON object per non-empty line
    - Wrapper object with one list-of-objects field: {"data"|"rows"|"records": [...]}
    - Columnar object: {"columns": ["a","b"], "data"|"rows": [[1,2],[3,4]]}
    - Single flat object: {"a": 1, "b": 2} (treated as one row)

Nested dictionaries are flattened with '.'; lists/objects inside cells are
serialized as compact JSON strings. Non-tabular input is rejected with rc=2.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import OrderedDict
from pathlib import Path

WRAPPER_KEYS = ("data", "rows", "records")
ROW_KEYS = ("data", "rows")


class InputError(ValueError):
    """Raised when input is not a supported tabular JSON shape."""


def _is_dict_list(value) -> bool:
    return isinstance(value, list) and len(value) > 0 and all(isinstance(x, dict) for x in value)


def _decode_text(raw: str):
    text = raw.strip()
    if not text:
        raise InputError("empty input")
    if text[0] in "[{":
        try:
            obj = json.loads(text)
        except json.JSONDecodeError as exc:
            if exc.msg != "Extra data":
                raise InputError(f"invalid JSON: {exc.msg} (line {exc.lineno})") from exc
        else:
            return _shape_to_records(obj)
    records = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise InputError(f"invalid NDJSON at line {lineno}: {exc.msg}") from exc
        if not isinstance(obj, dict):
            raise InputError(f"NDJSON line {lineno} is not an object")
        records.append(obj)
    if not records:
        raise InputError("no NDJSON records found")
    return records, "ndjson"


def _shape_to_records(obj):
    if isinstance(obj, list):
        if not _is_dict_list(obj):
            raise InputError("top-level array must be a non-empty array of objects")
        return obj, "records"
    if not isinstance(obj, dict):
        raise InputError("top-level value must be an object or an array of objects")
    wrapper_hits = [k for k in WRAPPER_KEYS if k in obj and _is_dict_list(obj[k])]
    if len(wrapper_hits) > 1:
        raise InputError("ambiguous wrapper: multiple list-of-objects fields")
    if wrapper_hits:
        return obj[wrapper_hits[0]], "wrapper"
    if isinstance(obj.get("columns"), list) and all(isinstance(c, str) for c in obj["columns"]):
        row_key = next((k for k in ROW_KEYS if isinstance(obj.get(k), list)), None)
        if row_key is None:
            raise InputError("columnar object missing data/rows list")
        cols = obj["columns"]
        rows = obj[row_key]
        if not rows:
            raise InputError("columnar object has no rows")
        if not all(isinstance(r, list) and len(r) == len(cols) for r in rows):
            raise InputError("columnar row length does not match columns")
        return [dict(zip(cols, r)) for r in rows], "columnar"
    if any(k in obj for k in WRAPPER_KEYS):
        raise InputError("wrapper field is not a non-empty list of objects")
    return [obj], "single_object"


def flatten(obj, prefix: str = "") -> "OrderedDict[str, object]":
    out: "OrderedDict[str, object]" = OrderedDict()
    if isinstance(obj, dict):
        for key, value in obj.items():
            name = f"{prefix}.{key}" if prefix else str(key)
            if isinstance(value, dict) and value:
                out.update(flatten(value, name))
            else:
                out[name] = (
                    "" if value is None
                    else json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                    if isinstance(value, (dict, list, tuple))
                    else value
                )
    else:
        out[prefix] = obj
    return out


def profile(records, shape: str, out_path: str | None) -> dict:
    flat_rows = [flatten(r) for r in records]
    columns: "OrderedDict[str, dict]" = OrderedDict()
    for row in flat_rows:
        for name in row:
            if name not in columns:
                columns[name] = {"missing": 0, "types": OrderedDict()}
    col_names = list(columns.keys())
    for row in flat_rows:
        for name in col_names:
            value = row.get(name)
            if value == "" or value is None:
                columns[name]["missing"] += 1
            else:
                t = "number" if isinstance(value, (int, float)) and not isinstance(value, bool) else "string"
                columns[name]["types"][t] = columns[name]["types"].get(t, 0) + 1
    if out_path:
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=col_names, lineterminator="\n", extrasaction="ignore")
            writer.writeheader()
            for row in flat_rows:
                writer.writerow({c: row.get(c, "") for c in col_names})
    return {
        "ok": True,
        "input_shape": shape,
        "row_count": len(flat_rows),
        "column_count": len(col_names),
        "columns": [
            {
                "name": c,
                "missing": columns[c]["missing"],
                "types": dict(columns[c]["types"]),
            }
            for c in col_names
        ],
        "output_csv": out_path,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Normalize tabular JSON/NDJSON to CSV + profile")
    parser.add_argument("input", help="JSON/NDJSON file path, or '-' for stdin")
    parser.add_argument("--out", help="output normalized CSV path")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            text = sys.stdin.read()
        else:
            path = Path(args.input)
            if not path.is_file():
                raise InputError(f"input file not found: {path}")
            raw = path.read_bytes()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                text = raw.decode("gb18030")
        records, shape = _decode_text(text)
        result = profile(records, shape, args.out)
    except (InputError, UnicodeDecodeError, OSError) as exc:
        print(f"JSON_PROFILE_INPUT_REJECTED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
