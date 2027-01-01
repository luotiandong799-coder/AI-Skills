#!/usr/bin/env python3
"""csv-profile.mjs CLI 契约回归测试（离线，零第三方依赖，仅需 node）。

覆盖 2027-01-01 修复：选项前置（--sep/--encoding/--limit 在文件前）不得把选项值当文件名；
非法/缺值/未知参数必须退出码 2 且不读文件。
运行：python3 engineering/data-insight-analysis/scripts/test_csv_profile.py
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "csv-profile.mjs"


def find_node():
    for c in (
        shutil.which("node"),
        shutil.which("nodejs"),
        "/opt/nodejs/22/bin/node",
        os.path.expandvars(r"%ProgramFiles%\\nodejs\\node.exe"),
        r"C:\\Program Files\\nodejs\\node.exe",
    ):
        if c and os.path.exists(c):
            return c
    raise unittest.SkipTest("未找到 node 运行时，跳过 csv-profile CLI 测试")


NODE = None


def run_cli(*args):
    return subprocess.run(
        [NODE, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )


class CsvProfileCliTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global NODE
        NODE = find_node()
        cls.tmp = tempfile.TemporaryDirectory(prefix="csvprof29_")
        cls.csv = Path(cls.tmp.name) / "d.csv"
        cls.csv.write_text("a;b\n1;x\n2;y\n", encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_sep_before_file(self):
        r = run_cli("--sep", ";", str(self.csv), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.loads(r.stdout)
        self.assertEqual(rep["delimiter"], ";")
        self.assertEqual(rep["rows"], 2)
        self.assertEqual(rep["columns"], 2)

    def test_encoding_and_limit_before_file(self):
        r = run_cli("--encoding", "utf8", "--limit", "1", str(self.csv), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.loads(r.stdout)
        self.assertEqual(rep["rows"], 1)
        self.assertEqual(rep["encoding"], "utf8")

    def test_json_before_file(self):
        r = run_cli("--json", str(self.csv), "--sep", ";")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["delimiter"], ";")

    def test_file_first_backward_compatible(self):
        r = run_cli(str(self.csv), "--sep", ";", "--limit", "1", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.loads(r.stdout)
        self.assertEqual(rep["delimiter"], ";")
        self.assertEqual(rep["rows"], 1)

    def test_missing_value_exit2(self):
        r = run_cli(str(self.csv), "--sep")
        self.assertEqual(r.returncode, 2)
        self.assertIn("缺少取值", r.stderr)

    def test_unknown_flag_exit2(self):
        r = run_cli("--bogus", str(self.csv))
        self.assertEqual(r.returncode, 2)
        self.assertIn("未知参数", r.stderr)

    def test_invalid_limit_exit2(self):
        for bad in ("abc", "-1", "1.5"):
            with self.subTest(limit=bad):
                r = run_cli("--limit", bad, str(self.csv))
                self.assertEqual(r.returncode, 2)
                self.assertIn("无效的 --limit", r.stderr)

    def test_invalid_sep_exit2(self):
        for bad in (";;", ""):
            with self.subTest(sep=bad):
                r = run_cli("--sep", bad, str(self.csv))
                self.assertEqual(r.returncode, 2)
                self.assertIn("无效的 --sep", r.stderr)

    def test_no_file_or_extra_positional_exit2(self):
        r = run_cli("--sep", ";")
        self.assertEqual(r.returncode, 2)
        self.assertIn("用法", r.stderr)
        r2 = run_cli(str(self.csv), str(self.csv))
        self.assertEqual(r2.returncode, 2)
        self.assertIn("只接受一个输入文件", r2.stderr)


if __name__ == "__main__":
    unittest.main()
