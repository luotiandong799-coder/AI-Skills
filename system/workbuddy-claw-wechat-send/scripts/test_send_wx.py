#!/usr/bin/env python3
"""Offline behavioral tests for send_wx.py delivery-result contract."""
import http.server
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("send_wx", str(HERE / "send_wx.py"))
sw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sw)


class Stub:
    def __init__(self, replies):
        self.replies = replies
        self.calls = []
        self.server = None
        self.thread = None

    def __enter__(self):
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                self.rfile.read(n)
                ep = self.path.rsplit("/", 1)[-1]
                outer.calls.append(ep)
                status, payload = outer.replies[ep].pop(0)
                raw = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *args):
                pass

        self.server = http.server.HTTPServer(("127.0.0.1", 0), H)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def __exit__(self, *a):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)


def creds(base):
    return {"token": "dummy:tok@1", "to_user": "u123", "base": base}


def prepare_home(td, base, token="dummy:tok@1"):
    p = Path(td) / ".workbuddy" / "settings.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"claw": {"users": {"u1": {"channels": {
        "weixinClawBot": {"enabled": True, "botToken": token,
                          "userId": "u123", "baseUrl": base}}}}}}), encoding="utf-8")
    return str(p)


def use_stub_settings(base, token="dummy:tok@1"):
    td = tempfile.mkdtemp(prefix="wx_test_")
    sw.SETTINGS_PATH = prepare_home(td, base, token)
    return td


def test_nonzero_ret_is_failure():
    stub = Stub({"getupdates": [(200, {"ret": 0})],
                 "sendmessage": [(200, {"ret": 1, "errmsg": "channel disabled"})]})
    with stub as base:
        td = use_stub_settings(base)
        try:
            try:
                sw.send("hello", warmup_retries=0)
            except sw.SendError as e:
                assert "ret=1" in str(e) and "channel disabled" in str(e)
            else:
                raise AssertionError("HTTP 200 with non-zero ret must raise SendError")
        finally:
            shutil.rmtree(td, ignore_errors=True)
    assert stub.calls == ["getupdates", "sendmessage"]


def test_session_timeout_retries_warmup_once():
    stub = Stub({"getupdates": [(200, {"ret": 0}), (200, {"ret": 0})],
                 "sendmessage": [(200, {"errcode": -14, "errmsg": "session timeout"}),
                                 (200, {"ret": 0, "message_id": "m-42"})]})
    with stub as base:
        td = use_stub_settings(base)
        try:
            out = sw.send("hello", warmup_retries=1)
            assert "m-42" in out
        finally:
            shutil.rmtree(td, ignore_errors=True)
    assert stub.calls == ["getupdates", "sendmessage", "getupdates", "sendmessage"]


def test_warmup_failure_still_attempts_send():
    stub = Stub({"getupdates": [(500, {"ret": 500, "errmsg": "poll down"})] * 2,
                 "sendmessage": [(200, {"ret": 0, "message_id": "m-9"})]})
    with stub as base:
        td = use_stub_settings(base)
        try:
            assert sw.warmup(creds(base)) is False
            assert "m-9" in sw.send("hi", warmup_retries=0)
        finally:
            shutil.rmtree(td, ignore_errors=True)


def test_encrypted_token_fails_fast():
    stub = Stub({"getupdates": [], "sendmessage": []})
    with stub as base:
        td = use_stub_settings(base, token={"$wbEncrypted": 1, "envelope": "opaque"})
        try:
            try:
                sw.send("hello", warmup_retries=0)
            except SystemExit as e:
                assert "encrypted" in str(e)
            else:
                raise AssertionError("encrypted botToken must fail fast with actionable error")
        finally:
            shutil.rmtree(td, ignore_errors=True)


def test_cli_exit_two_on_api_error():
    stub = Stub({"getupdates": [(200, {"ret": 0})],
                 "sendmessage": [(200, {"ret": 3, "errmsg": "stale token"})]})
    with stub as base, tempfile.TemporaryDirectory() as td:
        prepare_home(td, base)
        r = subprocess.run([sys.executable, str(HERE / "send_wx.py"), "hello"],
                           env=dict(os.environ, USERPROFILE=td), capture_output=True,
                           text=True, timeout=30)
        assert r.returncode == 2 and "API_ERR" in (r.stdout + r.stderr), (r.returncode, r.stdout, r.stderr)


def test_cli_exit_zero_on_success():
    stub = Stub({"getupdates": [(200, {"ret": 0})],
                 "sendmessage": [(200, {"ret": 0, "message_id": "m-ok"})]})
    with stub as base, tempfile.TemporaryDirectory() as td:
        prepare_home(td, base)
        r = subprocess.run([sys.executable, str(HERE / "send_wx.py"), "hello"],
                           env=dict(os.environ, USERPROFILE=td), capture_output=True,
                           text=True, timeout=30)
        assert r.returncode == 0 and "m-ok" in r.stdout, (r.returncode, r.stdout, r.stderr)


if __name__ == "__main__":
    for fn in (test_nonzero_ret_is_failure, test_session_timeout_retries_warmup_once,
               test_warmup_failure_still_attempts_send, test_encrypted_token_fails_fast,
               test_cli_exit_two_on_api_error, test_cli_exit_zero_on_success):
        fn()
    print("PASS 6 send_wx delivery-contract behavioral tests")
