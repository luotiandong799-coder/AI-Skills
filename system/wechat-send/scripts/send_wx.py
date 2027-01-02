#!/usr/bin/env python3
"""Send a text message to the user via the local WorkBuddy Claw WeChat bot.

Reads bot credentials from ~/.workbuddy/settings.json and POSTs to the
ilinkai weixin bot sendmessage endpoint. Usage: python send_wx.py "message text" | python send_wx.py -- "-text starting with dash" | python send_wx.py --selftest (7 offline contract tests)
Exit codes: 0 = API accepted (ret=0 / errcode=0 and sendmessage has message_id),
1 = bad usage or credentials (validated before any HTTP request), 2 = API rejection / missing message_id / session timeout after warm-up retry.
"""
import base64
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request

def _default_settings_path():
    """WorkBuddy settings path, resolved from env instead of os.path.expandvars.

    os.path.expandvars only expands %NAME% on Windows. On POSIX hosts the old
    literal "%USERPROFILE%/.workbuddy/settings.json" stayed unexpanded and
    resolved relative to cwd (or raised FileNotFoundError), breaking the
    documented offline selftest and ignoring the USERPROFILE override.
    """
    profile = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    return os.path.join(profile, ".workbuddy", "settings.json")


SETTINGS_PATH = _default_settings_path()
CHANNEL_VERSION = "cbc-1.0.0"
TIMEOUT = 20
USAGE = 'usage: send_wx.py "消息内容" | send_wx.py -- "-以横线开头的消息" | send_wx.py --selftest'


class SendError(RuntimeError):
    """API-level delivery failure; must never be reported as delivered."""


def load_creds():
    try:
        with open(SETTINGS_PATH, encoding="utf-8") as f:
            cfg = json.load(f)
    except FileNotFoundError:
        raise SystemExit("settings.json not found: " + SETTINGS_PATH)
    except OSError as e:
        raise SystemExit("cannot read settings.json: %s: %s" % (SETTINGS_PATH, e))
    except ValueError as e:
        raise SystemExit("settings.json is not valid JSON: %s: %s" % (SETTINGS_PATH, e))
    if not isinstance(cfg, dict):
        raise SystemExit("settings.json must be a JSON object: " + SETTINGS_PATH)
    claw = cfg.get("claw")
    users = claw.get("users") if isinstance(claw, dict) else None
    if not isinstance(users, dict):
        users = {}
    for uid, u in users.items():
        chans = u.get("channels") if isinstance(u, dict) else None
        ch = chans.get("weixinClawBot") if isinstance(chans, dict) else None
        if isinstance(ch, dict) and ch.get("enabled"):
            token = ch.get("botToken")
            to_user = ch.get("userId")
            if isinstance(token, dict) and token.get("$wbEncrypted"):
                raise SystemExit(
                    "weixinClawBot botToken is encrypted in settings.json; raw Bearer send is unavailable")
            if not isinstance(token, str) or not token.strip() or not isinstance(to_user, str) or not to_user:
                raise SystemExit("weixinClawBot enabled but botToken/userId invalid in settings.json")
            base = ch.get("baseUrl", "https://ilinkai.weixin.qq.com")
            if not isinstance(base, str) or not base.strip():
                raise SystemExit("weixinClawBot enabled but baseUrl invalid in settings.json")
            return {
                "token": token,
                "to_user": to_user,
                "base": base.rstrip("/"),
            }
    raise SystemExit("weixinClawBot channel not found/enabled in settings.json")


def parse_cli(argv):
    """Return ("selftest", None) or ("send", text); raise ValueError on bad usage.

    Every usage error must be rejected before load_creds()/warmup()/sendmessage,
    so an unknown option copied from another channel (for example --contact)
    can never be delivered as literal message text.
    """
    if argv and argv[0] == "--selftest":
        if len(argv) != 1:
            raise ValueError("--selftest takes no extra arguments")
        return "selftest", None
    if argv and argv[0] == "--":
        argv = argv[1:]
    elif argv and argv[0].startswith("-"):
        raise ValueError("unknown option: " + argv[0])
    if not argv:
        raise ValueError("missing message text")
    if len(argv) != 1:
        raise ValueError("expected exactly one message argument, got %d" % len(argv))
    text = argv[0]
    if not text.strip():
        raise ValueError("message text must be non-empty")
    return "send", text


def _post(c, endpoint, body):
    """POST to an ilink bot endpoint and reject HTTP/JSON/ret/errcode errors.

    sendmessage must also return a non-empty message_id: ret=0 without it means
    the API did not acknowledge a delivered message, so it is never exit 0.
    """
    url = f'{c["base"]}/ilink/bot/{endpoint}'
    raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
    uin = base64.b64encode(str(random.getrandbits(32)).encode()).decode()
    req = urllib.request.Request(url, data=raw, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("AuthorizationType", "ilink_bot_token")
    req.add_header("Content-Length", str(len(raw)))
    req.add_header("X-WECHAT-UIN", uin)
    req.add_header("Authorization", "Bearer " + c["token"])
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            text = r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")
        raise SendError("HTTP_ERR %s %s %s" % (e.code, endpoint, detail)) from None
    except Exception as e:
        raise SendError("NET_ERR %s %s" % (endpoint, e)) from None
    try:
        data = json.loads(text) if text.strip() else {}
    except ValueError:
        raise SendError("BAD_JSON %s %s" % (endpoint, text[:300])) from None
    if not isinstance(data, dict):
        raise SendError("BAD_JSON %s non-object response" % endpoint)
    ret = data.get("ret", 0)
    errcode = data.get("errcode", 0)
    try:
        if int(ret) != 0 or int(errcode) != 0:
            raise SendError("API_ERR %s ret=%s errcode=%s errmsg=%s" % (
                endpoint, ret, errcode, data.get("errmsg", "")))
    except (TypeError, ValueError):
        raise SendError("API_ERR %s non-numeric ret/errcode: %r" % (endpoint, data)) from None
    if endpoint == "sendmessage":
        mid = data.get("message_id")
        if not isinstance(mid, str) or not mid.strip():
            raise SendError("API_ERR sendmessage missing message_id: %r" % (data,))
    return data


def warmup(c=None):
    """Activate the bot's server-side send session.

    The Claw bot's sendmessage endpoint only accepts a push when the bot has an
    *active* server-side session, which exists only for a short window after the
    bot has polled (getupdates) or received an inbound message. A standalone
    sendmessage without a recent warm-up is rejected with errcode:-14
    "session timeout". Calling getupdates first establishes that session.
    Best-effort: returns False on failure instead of hiding the outcome.
    """
    if c is None:
        c = load_creds()
    body = {"base_info": {"channel_version": CHANNEL_VERSION}, "get_updates_buf": ""}
    try:
        _post(c, "getupdates", body)
        return True
    except SendError as e:
        sys.stderr.write("WARMUP_WARN %s\n" % e)
        return False


def _is_session_error(exc):
    msg = str(exc).lower()
    return "errcode=-14" in msg or "ret=-2" in msg or "session timeout" in msg


def send(text, warmup_retries=1, _prewarmed=False):
    c = load_creds()
    if not _prewarmed and not warmup(c):
        sys.stderr.write("WARMUP_FAILED proceeding to sendmessage once\n")
    body = {
        "msg": {
            "from_user_id": "",
            "to_user_id": c["to_user"],
            "client_id": "cbc-%d-%s"
            % (int(time.time() * 1000), "".join(random.choice("abcdef0123456789") for _ in range(6))),
            "message_type": 2,
            "message_state": 2,
            "item_list": [{"type": 1, "text_item": {"text": text}}],
        },
        "base_info": {"channel_version": CHANNEL_VERSION},
    }
    try:
        data = _post(c, "sendmessage", body)
    except SendError as e:
        if warmup_retries != 0 and _is_session_error(e):
            warmup(c)
            return send(text, warmup_retries=warmup_retries - 1, _prewarmed=True)
        raise
    return json.dumps(data, ensure_ascii=False)


def _run_selftests():
    """Run the 7 offline delivery-contract behavioral tests.

    Sourced from test_send_wx.py of the merged source skill
    workbuddy-claw-wechat-send v1.0.2; run: python send_wx.py --selftest
    """
    import http.server
    import shutil
    import subprocess
    import tempfile
    import threading
    from pathlib import Path

    HERE = Path(__file__).resolve().parent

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
            return "http://127.0.0.1:%d" % self.server.server_address[1]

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
        global SETTINGS_PATH
        td = tempfile.mkdtemp(prefix="wx_test_")
        SETTINGS_PATH = prepare_home(td, base, token)
        return td

    def test_nonzero_ret_is_failure():
        stub = Stub({"getupdates": [(200, {"ret": 0})],
                     "sendmessage": [(200, {"ret": 1, "errmsg": "channel disabled"})]})
        with stub as base:
            td = use_stub_settings(base)
            try:
                try:
                    send("hello", warmup_retries=0)
                except SendError as e:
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
                out_ = send("hello", warmup_retries=1)
                assert "m-42" in out_
            finally:
                shutil.rmtree(td, ignore_errors=True)
        assert stub.calls == ["getupdates", "sendmessage", "getupdates", "sendmessage"]

    def test_warmup_failure_still_attempts_send():
        stub = Stub({"getupdates": [(500, {"ret": 500, "errmsg": "poll down"})] * 2,
                     "sendmessage": [(200, {"ret": 0, "message_id": "m-9"})]})
        with stub as base:
            td = use_stub_settings(base)
            try:
                assert warmup(creds(base)) is False
                assert "m-9" in send("hi", warmup_retries=0)
            finally:
                shutil.rmtree(td, ignore_errors=True)

    def test_encrypted_token_fails_fast():
        stub = Stub({"getupdates": [], "sendmessage": []})
        with stub as base:
            td = use_stub_settings(base, token={"$wbEncrypted": 1, "envelope": "opaque"})
            try:
                try:
                    send("hello", warmup_retries=0)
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

    def test_missing_message_id_is_failure():
        stub = Stub({"getupdates": [(200, {"ret": 0})],
                     "sendmessage": [(200, {"ret": 0, "errcode": 0})]})
        with stub as base, tempfile.TemporaryDirectory() as td:
            prepare_home(td, base)
            r = subprocess.run([sys.executable, str(HERE / "send_wx.py"), "hello"],
                               env=dict(os.environ, USERPROFILE=td), capture_output=True,
                               text=True, timeout=30)
            assert r.returncode == 2 and "missing message_id" in (r.stdout + r.stderr), (
                r.returncode, r.stdout, r.stderr)

    for fn in (test_nonzero_ret_is_failure,
               test_session_timeout_retries_warmup_once,
               test_warmup_failure_still_attempts_send,
               test_encrypted_token_fails_fast,
               test_cli_exit_two_on_api_error,
               test_cli_exit_zero_on_success,
               test_missing_message_id_is_failure):
        fn()
    print("PASS 7 send_wx delivery-contract behavioral tests")
if __name__ == "__main__":
    try:
        action, message = parse_cli(sys.argv[1:])
    except ValueError as e:
        sys.stderr.write(USAGE + "\n" + str(e) + "\n")
        raise SystemExit(1)
    if action == "selftest":
        _run_selftests()
        raise SystemExit(0)
    try:
        print(send(message))
    except SendError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(2)
