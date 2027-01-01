#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""web-scrape/scripts/batch.py 离线回归测试。

不联网：把子进程调用替换为假抓取器，断言批量调度层的真实契约——
  1) 同域名多页各自落盘（按输入顺序 000_/001_ 编号），不得互相覆盖；
  2) --delay 只在两页之间 sleep 一次，绝不透传成单页抓取的 --wait（JS 加载等待）；
  3) 单页失败不中断整批，退出码 1 且报告保留失败原因。
"""
import glob
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch  # noqa: E402


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _fake_ok(url):
    return (
        f"# ok | 档位=easy | 字符数={len(url)} | 耗时=0.1s | 域名记忆=example.com\n"
        f"---\n"
        f"BODY {url}\n"
    )


def _run_batch(argv, fail_urls=()):
    calls, sleeps = [], []

    def fake_run(cmd, *a, **kw):
        calls.append(list(cmd))
        url = cmd[2]
        if url in fail_urls:
            return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="boom: 模拟抓取失败")
        return subprocess.CompletedProcess(cmd, 0, stdout=_fake_ok(url), stderr="")

    with mock.patch.object(sys, "argv", ["batch.py", *argv]), \
            mock.patch.object(batch.subprocess, "run", fake_run), \
            mock.patch.object(batch.time, "sleep", lambda s: sleeps.append(s)):
        rc = batch.main()
    return rc, calls, sleeps


class BatchDispatchTest(unittest.TestCase):
    def test_same_host_urls_get_distinct_files(self):
        with tempfile.TemporaryDirectory() as td:
            rc, calls, _ = _run_batch(
                ["https://example.com/a", "https://example.com/b", "--out-dir", td, "--delay", "0"]
            )
            self.assertEqual(rc, 0)
            names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(td, "*")) if os.path.basename(p) != "_report.md")
            self.assertEqual(names, ["000_example.com.md", "001_example.com.md"])
            self.assertIn("BODY https://example.com/a", _read(os.path.join(td, names[0])))
            self.assertIn("BODY https://example.com/b", _read(os.path.join(td, names[1])))
            report = _read(os.path.join(td, "_report.md"))
            self.assertIn("000_example.com.md", report)
            self.assertIn("001_example.com.md", report)
            self.assertEqual(len(calls), 2)

    def test_distinct_hosts_keep_input_order_prefix(self):
        with tempfile.TemporaryDirectory() as td:
            rc, _, _ = _run_batch(
                ["https://a.com/1", "https://b.org/2", "--out-dir", td, "--delay", "0"]
            )
            self.assertEqual(rc, 0)
            names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(td, "*.md")) if os.path.basename(p) != "_report.md")
            self.assertEqual(names, ["000_a.com.md", "001_b.org.md"])

    def test_delay_is_only_between_pages_not_passed_as_wait(self):
        with tempfile.TemporaryDirectory() as td:
            rc, calls, sleeps = _run_batch(
                ["https://a.com/1", "https://b.org/2", "https://c.net/3", "--out-dir", td, "--delay", "1.5"]
            )
            self.assertEqual(rc, 0)
            self.assertEqual(sleeps, [1.5, 1.5])  # 只在两页之间 sleep，末尾不补
            for cmd in calls:
                self.assertNotIn("--wait", cmd)
            self.assertEqual(len(calls), 3)

    def test_failure_does_not_abort_and_report_lists_error(self):
        with tempfile.TemporaryDirectory() as td:
            rc, calls, _ = _run_batch(
                ["https://example.com/ok", "https://example.com/fail", "--out-dir", td, "--delay", "0"],
                fail_urls={"https://example.com/fail"},
            )
            self.assertEqual(rc, 1)
            self.assertEqual(len(calls), 2)
            self.assertTrue(os.path.exists(os.path.join(td, "000_example.com.md")))
            report = _read(os.path.join(td, "_report.md"))
            self.assertIn("❌", report)
            self.assertIn("boom: 模拟抓取失败", report)


if __name__ == "__main__":
    unittest.main(verbosity=2)
