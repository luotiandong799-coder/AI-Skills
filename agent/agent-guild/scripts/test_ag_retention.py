#!/usr/bin/env python3
"""Offline regression tests for RETENTION.md threshold validation in ag.py.

Run from the repository root:
    python3 agent/agent-guild/scripts/test_ag_retention.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
AG = SKILL_ROOT / "scripts" / "ag.py"


class AgRetentionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.guild = self.root / "guild"
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = os.environ.copy()
        self.env["AGENT_GUILD_DIR"] = str(self.guild)
        self.env["AG_AGENT"] = "alice"
        self.env["PYTHONIOENCODING"] = "utf-8"
        result = self.ag("init", "alice")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.ag("register", "alice", str(self.home), "copy")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def tearDown(self):
        self._tmp.cleanup()

    def ag(self, *args, stdin=""):
        return subprocess.run(
            [sys.executable, str(AG), *args],
            input=stdin,
            text=True,
            capture_output=True,
            env=self.env,
            cwd=str(self.root),
            timeout=60,
        )

    def append_retention(self, *lines):
        path = self.guild / "RETENTION.md"
        with path.open("a", encoding="utf-8") as stream:
            for line in lines:
                stream.write("\n" + line + "\n")

    def focus_path(self):
        return self.guild / "handoff" / "shared-state" / "current-focus.md"

    def focus_text(self):
        return self.focus_path().read_text(encoding="utf-8")

    def add_focus(self, title, body):
        result = self.ag("focus", "alice", title, stdin=body)
        self.assertEqual(result.returncode, 0, result.stderr)

    def load_retention(self):
        code = (
            "import importlib.util, json, sys\n"
            "spec = importlib.util.spec_from_file_location('ag_under_test', sys.argv[1])\n"
            "mod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(mod)\n"
            "print(json.dumps(mod.load_retention()))\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", code, str(AG)],
            text=True,
            capture_output=True,
            env=self.env,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def archived_focus_files(self):
        archive = self.guild / "handoff" / "shared-state" / "archive"
        return sorted(archive.glob("current-focus-*.md")) if archive.is_dir() else []

    def test_negative_focus_thresholds_do_not_archive_fresh_blocks(self):
        self.add_focus("Fresh One", "fresh body one")
        self.add_focus("Fresh Two", "fresh body two")
        self.append_retention("focus_days = -1", "focus_blocks = -1")
        dry = self.ag("groom", "--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertNotIn("would archive", dry.stdout)
        run = self.ag("groom")
        self.assertEqual(run.returncode, 0, run.stderr)
        text = self.focus_text()
        self.assertIn("fresh body one", text)
        self.assertIn("fresh body two", text)
        self.assertEqual(text.count("> Last updated:"), 2)
        self.assertEqual(self.archived_focus_files(), [])

    def test_zero_focus_thresholds_do_not_archive_fresh_blocks(self):
        self.add_focus("Fresh", "fresh zero body")
        self.append_retention("focus_days = 0", "focus_blocks = 0")
        run = self.ag("groom")
        self.assertEqual(run.returncode, 0, run.stderr)
        text = self.focus_text()
        self.assertIn("fresh zero body", text)
        self.assertEqual(text.count("> Last updated:"), 1)
        self.assertEqual(self.archived_focus_files(), [])

    def test_negative_daily_log_and_audit_thresholds_do_not_rotate(self):
        result = self.ag("log", "alice", "Today", stdin="today log body")
        self.assertEqual(result.returncode, 0, result.stderr)
        today = datetime.now().strftime("%Y-%m-%d")
        daily = self.guild / "log" / "daily" / f"{today}-alice.md"
        self.assertTrue(daily.is_file())
        self.append_retention("daily_log_days = -1", "audit_max_lines = -1", "audit_keep_lines = -5")
        run = self.ag("groom")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(daily.is_file())
        self.assertIn("today log body", daily.read_text(encoding="utf-8"))
        log_archive = self.guild / "log" / "archive"
        leftovers = list(log_archive.iterdir()) if log_archive.is_dir() else []
        self.assertEqual(leftovers, [])

    def test_bootstrap_auto_groom_ignores_negative_retention(self):
        self.add_focus("Fresh", "fresh bootstrap body")
        self.append_retention("focus_days = -1", "daily_log_days = -1")
        result = self.ag("bootstrap", "alice")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.focus_text()
        self.assertIn("fresh bootstrap body", text)
        self.assertEqual(text.count("> Last updated:"), 1)
        self.assertEqual(self.archived_focus_files(), [])
        self.assertTrue((self.guild / ".groom.json").is_file())

    def test_positive_threshold_still_expires_only_old_focus_blocks(self):
        now = datetime.now(timezone.utc).replace(microsecond=0)
        fresh = now - timedelta(minutes=5)
        old = now - timedelta(days=10)
        content = (
            "# Current Focus\n\n"
            f"> Last updated: {fresh.isoformat()} by alice\n\n"
            "## Fresh\n\nfresh kept body\n\n---\n\n"
            f"> Last updated: {old.isoformat()} by bob\n\n"
            "## Old\n\nold archived body\n\n---\n"
        )
        self.focus_path().write_text(content, encoding="utf-8")
        self.append_retention("focus_days = 5")
        dry = self.ag("groom", "--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn("would archive 1 focus block(s)", dry.stdout)
        run = self.ag("groom")
        self.assertEqual(run.returncode, 0, run.stderr)
        text = self.focus_text()
        self.assertIn("fresh kept body", text)
        self.assertNotIn("old archived body", text)
        self.assertEqual(text.count("> Last updated:"), 1)
        archived = self.archived_focus_files()
        self.assertEqual(len(archived), 1)
        self.assertIn("old archived body", archived[0].read_text(encoding="utf-8"))

    def test_non_positive_thresholds_fall_back_to_defaults(self):
        before = self.load_retention()
        self.append_retention(
            "daily_log_days = -7",
            "focus_days = 0",
            "focus_blocks = -20",
            "inbox_archive_days = -1",
            "audit_max_lines = 0",
            "audit_keep_lines = -1000",
            "ledger_resolved_days = -3",
            "trash_days = 0",
            "groom_interval_hours = -24",
        )
        self.assertEqual(self.load_retention(), before)

    def test_valid_positive_values_override_and_garbage_is_ignored(self):
        before = self.load_retention()
        self.append_retention(
            "focus_days = 7   # override",
            "daily_log_days = 45",
            "focus_blocks = abc",
            "audit_max_lines = 3.5",
            "audit_keep_lines = ",
            "trash_days = +0",
        )
        after = self.load_retention()
        self.assertEqual(after["focus_days"], 7)
        self.assertEqual(after["daily_log_days"], 45)
        self.assertEqual(after["focus_blocks"], before["focus_blocks"])
        self.assertEqual(after["audit_max_lines"], before["audit_max_lines"])
        self.assertEqual(after["audit_keep_lines"], before["audit_keep_lines"])
        self.assertEqual(after["trash_days"], before["trash_days"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
