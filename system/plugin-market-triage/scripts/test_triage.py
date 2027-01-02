#!/usr/bin/env python3
"""triage.mjs CLI 契约回归测试（离线，零第三方依赖，仅需 node）。

覆盖 2027-01-02 修复：查不到条目必须以非零退出码收场；数值/未知/缺值参数必须在读缓存与查询前
报错退出 2，不得静默输出「命中 0 条」或把 --limit 缺值当 1。
运行：python3 system/plugin-market-triage/scripts/test_triage.py
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "triage.mjs"

PLUGINS = {
    "count": 4,
    "plugins": [
        {
            "owner": "acme", "name": "memo", "category": "tools", "stars": 120,
            "description": {"zh": "记忆工具"}, "capabilities": [],
            "capabilityRedLines": [], "npm": "memo", "install": "npm i memo",
            "page": "https://example.com/memo",
        },
        {
            "owner": "beta", "name": "netkit", "category": "tools", "stars": 80,
            "description": {"en": "net kit"},
            "capabilities": ["shell", "network", "credentials"], "install": "npm i netkit",
        },
        {
            "owner": "gamma", "name": "reader", "category": "workflow", "stars": 40,
            "description": {"zh": "只读阅读器"}, "capabilities": ["fs-read"],
        },
        {
            "owner": "delta", "name": "old", "category": "ui", "stars": 5,
            "description": {"zh": "皮肤"}, "capabilities": [],
        },
    ],
}


def find_node():
    for c in (
        shutil.which("node"),
        shutil.which("nodejs"),
        "/opt/nodejs/22/bin/node",
        os.path.expandvars(r"%ProgramFiles%\nodejs\node.exe"),
        r"C:\Program Files\nodejs\node.exe",
    ):
        if c and os.path.exists(c):
            return c
    raise unittest.SkipTest("未找到 node 运行时，跳过 triage CLI 测试")


NODE = None


class TriageCliTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global NODE
        NODE = find_node()
        cls.tmp = tempfile.TemporaryDirectory(prefix="triage36_")
        cls.cache_dir = Path(cls.tmp.name) / "cache"
        cls.cache_dir.mkdir()
        (cls.cache_dir / "plugins.json").write_text(
            json.dumps(PLUGINS, ensure_ascii=False), encoding="utf-8"
        )
        cls.empty_dir = Path(cls.tmp.name) / "empty"
        cls.empty_dir.mkdir()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_cli(self, *args, cache_dir=None):
        env = dict(os.environ)
        env["DSH_MARKET_CACHE"] = str(cache_dir or self.cache_dir)
        return subprocess.run(
            [NODE, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            env=env,
        )

    # ---- 正常路径 ----
    def test_list_valid_sort_and_limit(self):
        r = self.run_cli("list", "--stars", "10", "--limit", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("命中 2 条", r.stdout)
        self.assertIn("acme/memo", r.stdout)
        self.assertIn("beta/netkit", r.stdout)
        self.assertNotIn("gamma/reader", r.stdout)

    def test_list_equals_syntax_and_defaults(self):
        r = self.run_cli("list", "--stars=0", "--limit=10")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("命中 4 条", r.stdout)

    def test_q_and_cat_filters(self):
        r = self.run_cli("list", "--cat", "workflow")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("命中 1 条", r.stdout)
        self.assertIn("gamma/reader", r.stdout)
        r = self.run_cli("list", "--q", "记忆")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("命中 1 条", r.stdout)
        self.assertIn("acme/memo", r.stdout)

    def test_show_valid_entry(self):
        r = self.run_cli("show", "acme/memo")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["name"], "acme/memo")
        self.assertEqual(data["stars"], 120)
        self.assertEqual(data["description"], "记忆工具")

    def test_localizable_via_flag_and_positional(self):
        r = self.run_cli("localizable", "--limit", "1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("可本地复刻（无 shell/网络/凭证能力）1 条", r.stdout)
        self.assertIn("acme/memo", r.stdout)
        r = self.run_cli("localizable", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("可本地复刻（无 shell/网络/凭证能力）2 条", r.stdout)
        self.assertIn("acme/memo", r.stdout)
        self.assertIn("gamma/reader", r.stdout)
        self.assertNotIn("beta/netkit", r.stdout)

    # ---- 非法参数：必须退出 2，且不得打印查询结果 ----
    def test_invalid_stars_rejected(self):
        for bad in ("abc", "-5", "1.5", "", "__missing__"):
            args = ["list", "--stars"] + ([] if bad == "__missing__" else [bad])
            with self.subTest(bad=bad):
                r = self.run_cli(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--stars", r.stderr)
                self.assertNotIn("命中", r.stdout)

    def test_invalid_limit_rejected(self):
        for bad in ("abc", "0", "-1", "1.5", "", "__missing__"):
            args = ["list", "--limit"] + ([] if bad == "__missing__" else [bad])
            with self.subTest(bad=bad):
                r = self.run_cli(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--limit", r.stderr)
                self.assertNotIn("命中", r.stdout)

    def test_unknown_option_and_extra_positional_rejected(self):
        r = self.run_cli("list", "--bogus", "1")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--bogus", r.stderr)
        self.assertNotIn("命中", r.stdout)
        r = self.run_cli("list", "extra")
        self.assertEqual(r.returncode, 2)
        self.assertIn("多余", r.stderr)

    def test_empty_cat_q_and_missing_q_value_rejected(self):
        r = self.run_cli("list", "--cat", "")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("命中", r.stdout)
        r = self.run_cli("list", "--q")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--q", r.stderr)

    def test_localizable_bad_count_rejected(self):
        for args in (["localizable", "0"], ["localizable", "abc"],
                     ["localizable", "--limit", "x"], ["localizable", "1", "--limit", "2"],
                     ["localizable", "--bogus"]):
            with self.subTest(args=args):
                r = self.run_cli(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertNotIn("可本地复刻", r.stdout)

    # ---- 查不到 / 用法 / 无缓存 ----
    def test_show_not_found_exits_nonzero(self):
        r = self.run_cli("show", "nope/none")
        self.assertEqual(r.returncode, 1, "未命中不得以退出码 0 伪装成功")
        self.assertIn("没找到", r.stderr)
        self.assertEqual(r.stdout.strip(), "")

    def test_show_without_key_usage_error(self):
        r = self.run_cli("show")
        self.assertEqual(r.returncode, 2)
        self.assertIn("用法", r.stderr)
        self.assertEqual(r.stdout.strip(), "")

    def test_no_action_or_unknown_action_exit_2(self):
        r = self.run_cli()
        self.assertEqual(r.returncode, 2)
        self.assertIn("用法", r.stderr)
        r = self.run_cli("frobnicate")
        self.assertEqual(r.returncode, 2)
        self.assertIn("用法", r.stderr)

    def test_missing_cache_exits_1(self):
        r = self.run_cli("list", cache_dir=self.empty_dir)
        self.assertEqual(r.returncode, 1)
        self.assertIn("还没有目录缓存", r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
