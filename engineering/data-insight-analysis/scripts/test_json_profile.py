#!/usr/bin/env python3
"""Offline behavior tests for json_profile.py and its SKILL.md contract."""

from __future__ import annotations

import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_DIR / "scripts" / "json_profile.py"
SKILL_MD = SKILL_DIR / "SKILL.md"

spec = importlib.util.spec_from_file_location("json_profile", SCRIPT)
jp = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(jp)


class JsonProfileTests(unittest.TestCase):
    def test_shape_records_and_nested_flatten(self):
        data = json.dumps([
            {"id": 1, "user": {"name": "A", "age": 20}, "tags": ["x", "y"]},
            {"id": 2, "user": {"name": "B"}},
        ], ensure_ascii=False)
        records, shape = jp._decode_text(data)
        self.assertEqual(shape, "records")
        self.assertEqual(len(records), 2)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out.csv"
            res = jp.profile(records, shape, str(out))
            self.assertEqual(res["row_count"], 2)
            self.assertEqual([c["name"] for c in res["columns"]], ["id", "user.name", "user.age", "tags"])
            self.assertEqual(res["columns"][2]["missing"], 1)
            with out.open(encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(rows[0]["tags"], '["x","y"]')
            self.assertEqual(rows[0]["user.name"], "A")
            self.assertEqual(rows[1]["user.age"], "")

    def test_ndjson_wrapper_columnar_single(self):
        cases = [
            ('{"a":1}\n\n{"a":2,"b":3}\n', "ndjson", 2),
            ('{"records":[{"a":1},{"a":2}]}', "wrapper", 2),
            ('{"columns":["a","b"],"data":[[1,2],[3,4]]}', "columnar", 2),
            ('{"a":1,"b":2}', "single_object", 1),
        ]
        for text, expected_shape, expected_rows in cases:
            with self.subTest(shape=expected_shape):
                records, shape = jp._decode_text(text)
                self.assertEqual(shape, expected_shape)
                self.assertEqual(len(records), expected_rows)

    def test_reject_non_tabular_shapes_with_exit_code_2(self):
        bad_inputs = ["", "42", '"hello"', "[1,2,3]", "[]", '{"columns":["a"],"data":[[1,2]]}',
                      '{"data":[{"a":1}],"records":[{"b":2}]}', "not json at all"]
        for text in bad_inputs:
            with self.subTest(bad=text[:30]):
                proc = subprocess.run([sys.executable, str(SCRIPT), "-"], input=text,
                                      text=True, capture_output=True)
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertIn("JSON_PROFILE_INPUT_REJECTED", proc.stderr)

    def test_cli_emits_profile_and_csv(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "in.json"
            out = Path(td) / "norm.csv"
            src.write_text('[{"k":"a","v":1},{"k":"b","v":2}]', encoding="utf-8")
            proc = subprocess.run([sys.executable, str(SCRIPT), str(src), "--out", str(out)],
                                  text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            summary = json.loads(proc.stdout)
            self.assertTrue(summary["ok"])
            self.assertEqual(summary["input_shape"], "records")
            self.assertEqual(summary["row_count"], 2)
            self.assertEqual(summary["column_count"], 2)
            self.assertEqual(out.read_text(encoding="utf-8").splitlines(), ["k,v", "a,1", "b,2"])

    def test_skill_body_contract(self):
        body = SKILL_MD.read_text(encoding="utf-8")
        self.assertIn("version: 1.2.8", body)
        for needle in ("### 0.1 识别数据源", "JSON / NDJSON 文件",
                       "python scripts/json_profile.py", "### JSON / NDJSON",
                       "scripts/json_profile.py"):
            self.assertIn(needle, body)

    def test_budget_and_zero_loss_sink(self):
        raw = SKILL_MD.read_bytes()
        self.assertLessEqual(len(raw), 24000, "SKILL.md exceeds 24KB preload budget")
        self.assertNotIn(b"\r\n", raw)
        body = raw.decode("utf-8")
        kb = (SKILL_DIR / "references" / "knowledge-base.md").read_text(encoding="utf-8")
        pointers = [ln for ln in body.splitlines() if ln.startswith("## r1520A-3 ")]
        self.assertEqual(len(pointers), 1)
        self.assertIn("全文见 references/knowledge-base.md", pointers[0])
        self.assertIn("先聚合到单元格，再读单条", kb)
        self.assertIn("harness 层改动要能被量化", kb)
        self.assertIn("失败退出码 2 即视为「输入不合规」", body)
        self.assertIn("规范化产出的 CSV 即阶段 1–4 的唯一数据真身", body)


if __name__ == "__main__":
    unittest.main(verbosity=1)
