#!/usr/bin/env python3
"""Offline CLI-contract tests for send_wx.py.

Covers the pre-request usage gate, the platform-independent credentials path,
and readable exit-1 errors for missing/malformed settings.json. All HTTP goes
to a local stub server; no credentials or external network are used.
"""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "send_wx.py"


class StubServer:
    def __init__(self):
        self.calls = []
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8", "ignore")
                endpoint = self.path.rsplit("/", 1)[-1]
                body = json.loads(raw) if raw.strip() else {}
                outer.calls.append((endpoint, body))
                payload = {"ret": 0}
                if endpoint == "sendmessage":
                    payload["message_id"] = "m-test"
                data = json.dumps(payload).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%d" % self.server.server_address[1]

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)


class SendWxCliContractTests(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory(prefix="wx_cli_test_")
        self.root = Path(self._td.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.cwd = self.root / "cwd"
        self.cwd.mkdir()
        self.stub = StubServer()

    def tearDown(self):
        self.stub.close()
        self._td.cleanup()

    def write_settings(self, content, home=None):
        directory = (home or self.home) / ".workbuddy"
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / "settings.json"
        text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
        path.write_text(text, encoding="utf-8")
        return path

    def valid_settings(self):
        return {"claw": {"users": {"u1": {"channels": {
            "weixinClawBot": {"enabled": True, "botToken": "dummy:tok@1",
                              "userId": "u123", "baseUrl": self.stub.base}}}}}}

    def run_cli(self, args, home=None, drop_userprofile=False):
        env = dict(os.environ)
        env["USERPROFILE"] = str(home or self.home)
        if drop_userprofile:
            env.pop("USERPROFILE", None)
        return subprocess.run(
            [sys.executable, str(SCRIPT)] + list(args),
            cwd=str(self.cwd), env=env, capture_output=True, text=True, timeout=60)

    def assert_no_traceback(self, stderr):
        self.assertNotIn("Traceback", stderr)

    def test_selftest_passes_on_this_host(self):
        result = self.run_cli(["--selftest"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS 7", result.stdout)

    def test_unknown_option_rejected_before_http(self):
        self.write_settings(self.valid_settings())
        cases = (["--contact"], ["--help"], ["-h"], ["--contact", "张三", "--message", "hi"])
        for args in cases:
            with self.subTest(args=args):
                self.stub.calls.clear()
                result = self.run_cli(args)
                self.assertEqual(result.returncode, 1, (result.stdout, result.stderr))
                self.assertIn("unknown option", result.stderr)
                self.assertEqual(self.stub.calls, [])

    def test_extra_arguments_rejected_before_http(self):
        self.write_settings(self.valid_settings())
        result = self.run_cli(["hello", "extra"])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("expected exactly one message argument", result.stderr)
        self.assertEqual(self.stub.calls, [])

    def test_empty_message_rejected_before_http(self):
        self.write_settings(self.valid_settings())
        for args in ([""], ["   "]):
            with self.subTest(args=args):
                result = self.run_cli(args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("non-empty", result.stderr)
                self.assertEqual(self.stub.calls, [])

    def test_selftest_with_extra_argument_rejected(self):
        result = self.run_cli(["--selftest", "extra"])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("--selftest takes no extra arguments", result.stderr)
        self.assert_no_traceback(result.stderr)

    def test_missing_settings_gives_readable_exit1(self):
        result = self.run_cli(["hello"])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("settings.json not found", result.stderr)
        self.assertIn(str(self.home), result.stderr)
        self.assert_no_traceback(result.stderr)
        self.assertEqual(self.stub.calls, [])

    def test_invalid_json_settings_gives_readable_exit1(self):
        self.write_settings("{not json")
        result = self.run_cli(["hello"])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("not valid JSON", result.stderr)
        self.assert_no_traceback(result.stderr)
        self.assertEqual(self.stub.calls, [])

    def test_non_object_settings_gives_readable_exit1(self):
        self.write_settings("[]")
        result = self.run_cli(["hello"])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("JSON object", result.stderr)
        self.assert_no_traceback(result.stderr)
        self.assertEqual(self.stub.calls, [])

    def test_double_dash_message_sent_verbatim(self):
        self.write_settings(self.valid_settings())
        result = self.run_cli(["--", "-5度降温提醒"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([c[0] for c in self.stub.calls], ["getupdates", "sendmessage"])
        sent = self.stub.calls[1][1]["msg"]
        self.assertEqual(sent["item_list"][0]["text_item"]["text"], "-5度降温提醒")
        self.assertEqual(sent["to_user_id"], "u123")

    def test_single_message_sends_once_via_userprofile(self):
        self.write_settings(self.valid_settings())
        result = self.run_cli(["hello 世界"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([c[0] for c in self.stub.calls], ["getupdates", "sendmessage"])
        sent = self.stub.calls[1][1]["msg"]
        self.assertEqual(sent["item_list"][0]["text_item"]["text"], "hello 世界")

    def test_home_fallback_when_userprofile_unset(self):
        alt_home = self.root / "posix_home"
        alt_home.mkdir()
        self.write_settings(self.valid_settings(), home=alt_home)
        env_backup = os.environ.get("USERPROFILE")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "fallback-test"], cwd=str(self.cwd),
            env={k: v for k, v in os.environ.items() if k != "USERPROFILE"} | {"HOME": str(alt_home)},
            capture_output=True, text=True, timeout=60)
        if env_backup is not None:
            os.environ["USERPROFILE"] = env_backup
        if os.name == "nt":
            self.skipTest("HOME fallback is POSIX-only; Windows expands ~ from USERPROFILE")
        self.assertEqual(result.returncode, 0, result.stderr)
        sent = self.stub.calls[1][1]["msg"]
        self.assertEqual(sent["item_list"][0]["text_item"]["text"], "fallback-test")


if __name__ == "__main__":
    unittest.main(verbosity=2)
