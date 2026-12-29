#!/usr/bin/env python3
"""Behavioral test for send_wx.py delivery check and bounded retry contract.

Runs a local fake ilink server (stdlib only) and drives send_wx against it.

    python3 system/workbuddy-claw-wechat-send/scripts/test_send_wx.py
"""
import json
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import send_wx  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        body = json.loads(raw.decode("utf-8"))
        srv = self.server
        srv.calls.append({"path": self.path, "body": body})
        if self.path.endswith("/ilink/bot/getupdates"):
            payload = {"ret": 0, "errcode": 0, "msgs": [], "get_updates_buf": ""}
        elif self.path.endswith("/ilink/bot/sendmessage"):
            if srv.plan and srv.plan[0] == "DROP":
                srv.plan.pop(0)
                # close without answering: transport failure for the client
                self.close_connection = True
                return
            payload = srv.plan.pop(0) if srv.plan else {"ret": 0, "message_id": "default"}
        else:
            payload = {"ret": -1, "errmsg": "unexpected path"}
        data = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class FakeIlink:
    def __init__(self, plan):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.httpd.calls = []
        self.httpd.plan = list(plan)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()

    @property
    def calls(self):
        return self.httpd.calls

    @property
    def sends(self):
        return [c for c in self.calls if c["path"].endswith("/ilink/bot/sendmessage")]

    @property
    def warms(self):
        return [c for c in self.calls if c["path"].endswith("/ilink/bot/getupdates")]

    def base_url(self):
        host, port = self.httpd.server_address[:2]
        return "http://%s:%d" % (host, port)


def use_settings(tmpdir, base_url):
    settings = Path(tmpdir) / "settings.json"
    settings.write_text(json.dumps({
        "claw": {"users": {"u1": {"channels": {"weixinClawBot": {
            "enabled": True, "botToken": "tok@a:b", "userId": "owner-1",
            "baseUrl": base_url}}}}}}
    }), encoding="utf-8")
    send_wx.SETTINGS_PATH = str(settings)


def run(plan):
    with tempfile.TemporaryDirectory() as td, FakeIlink(plan) as fake:
        use_settings(td, fake.base_url())
        return send_wx.send("测试推送"), fake


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def test_success_first_try():
    res, fake = run([{"ret": 0, "errcode": 0, "message_id": "m-1"}])
    check(res["ok"] is True and res["message_id"] == "m-1", "success result: %r" % res)
    check(res["attempts"] == 1, "one attempt expected")
    check(len(fake.sends) == 1 and len(fake.warms) == 1, "one warmup + one send")
    cid = fake.sends[0]["body"]["msg"]["client_id"]
    check(cid == res["client_id"] and cid.startswith("cbc-"), "client_id echoed: %r" % cid)


def test_session_timeout_retry_same_client_id():
    plan = [{"ret": 0, "errcode": -14, "errmsg": "session timeout"},
            {"ret": 0, "errcode": 0, "message_id": "m-2"}]
    res, fake = run(plan)
    check(res["ok"] is True and res["attempts"] == 2, "retry then success: %r" % res)
    check(len(fake.sends) == 2, "expected 2 sends, got %d" % len(fake.sends))
    check(len(fake.warms) == 2, "expected a fresh warm-up before the retry")
    cids = {s["body"]["msg"]["client_id"] for s in fake.sends}
    check(len(cids) == 1, "both attempts must reuse one client_id, got %r" % cids)


def test_silent_drop_retry_same_client_id():
    plan = [{"ret": 0, "errcode": 0},
            {"ret": 0, "errcode": 0, "message_id": "m-3"}]
    res, fake = run(plan)
    check(res["ok"] is True and res["attempts"] == 2, "silent-drop retry: %r" % res)
    cids = {s["body"]["msg"]["client_id"] for s in fake.sends}
    check(len(cids) == 1, "silent-drop retry must reuse client_id")


def test_missing_message_id_is_not_success():
    res = send_wx._classify(json.dumps({"ret": 0, "errcode": 0, "errmsg": ""}))
    check(res["ok"] is False and res["retryable"] is True,
          "ret=0 without message_id must be unconfirmed + retryable: %r" % res)


def test_application_error_no_retry():
    plan = [{"ret": 40001, "errcode": 40001, "errmsg": "bad request"},
            {"ret": 0, "message_id": "never"}]
    res, fake = run(plan)
    check(res["ok"] is False, "application error must fail: %r" % res)
    check(len(fake.sends) == 1, "application rejection must not retry, got %d" % len(fake.sends))
    check(res["ret"] == 40001 and "bad request" in res["errmsg"], "errmsg surfaced: %r" % res)


def test_transport_error_retry_same_client_id():
    plan = ["DROP", {"ret": 0, "errcode": 0, "message_id": "m-4"}]
    res, fake = run(plan)
    check(res["ok"] is True and res["attempts"] == 2, "transport retry: %r" % res)
    check(len(fake.sends) == 2, "two send attempts expected")
    cids = {s["body"]["msg"]["client_id"] for s in fake.sends}
    check(len(cids) == 1, "transport retry must reuse client_id")


def test_exit_codes():
    with tempfile.TemporaryDirectory() as td, FakeIlink([{"ret": 0, "message_id": "m-5"}]) as fake:
        use_settings(td, fake.base_url())
        check(send_wx.main(["hello"]) == 0, "main returns 0 on confirmed delivery")
    with tempfile.TemporaryDirectory() as td, FakeIlink([{"ret": 123, "errmsg": "nope"}]) as fake:
        use_settings(td, fake.base_url())
        check(send_wx.main(["hello"]) == 2, "main returns 2 on unconfirmed delivery")
    check(send_wx.main([]) == 1, "usage error returns 1")


def test_skill_md_states_the_rule():
    skill = (Path(__file__).resolve().parent.parent / "SKILL.md").read_text(encoding="utf-8")
    for needle in ("same `client_id`", "non-empty `message_id`", "Exit status for automation"):
        check(needle in skill, "SKILL.md missing rule: %s" % needle)


def main():
    tests = [test_success_first_try, test_session_timeout_retry_same_client_id,
             test_silent_drop_retry_same_client_id, test_missing_message_id_is_not_success,
             test_application_error_no_retry, test_transport_error_retry_same_client_id,
             test_exit_codes, test_skill_md_states_the_rule]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print("ALL PASS (%d tests)" % len(tests))


if __name__ == "__main__":
    main()
