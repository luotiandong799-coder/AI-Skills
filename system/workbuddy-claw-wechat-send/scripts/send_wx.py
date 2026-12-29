#!/usr/bin/env python3
"""Send a text message to the user via the local WorkBuddy Claw WeChat bot.

Reads bot credentials from ~/.workbuddy/settings.json and POSTs to the
ilinkai weixin bot sendmessage endpoint. Usage: python send_wx.py "message text"

Delivery contract (SKILL.md "Delivery check and bounded retry"):
  - confirmed only when ret == 0, errcode == 0/absent and message_id is non-empty;
  - at most 2 attempts, both reusing the SAME client_id (server dedupe key);
  - retry only on transport error/timeout, errcode/ret == -14 (re-warm first),
    or a ret == 0 reply with no message_id (silent drop);
  - exit 0 = confirmed delivery, exit 2 = not confirmed, exit 1 = usage error.
"""
import base64
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request

SETTINGS_PATH = os.path.expandvars("%USERPROFILE%/.workbuddy/settings.json")


def load_creds():
    with open(SETTINGS_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    claw = cfg.get("claw", {})
    users = claw.get("users", {})
    for uid, u in users.items():
        ch = u.get("channels", {}).get("weixinClawBot")
        if ch and ch.get("enabled"):
            return {
                "token": ch["botToken"],
                "to_user": ch["userId"],
                "base": ch.get("baseUrl", "https://ilinkai.weixin.qq.com").rstrip("/"),
            }
    raise SystemExit("weixinClawBot channel not found/enabled in settings.json")


def warmup(c=None):
    """Activate the bot's server-side send session.

    The Claw bot's sendmessage endpoint only accepts a push when the bot has an
    *active* server-side session, which exists only for a short window after the
    bot has polled (getupdates) or received an inbound message. A standalone
    sendmessage without a recent warm-up is rejected with errcode:-14
    "session timeout". Calling getupdates first establishes that session.
    Best-effort: failures here are non-fatal; sendmessage will surface the real
    error if the session is still down.
    """
    if c is None:
        c = load_creds()
    url = f'{c["base"]}/ilink/bot/getupdates'
    body = {"base_info": {"channel_version": "cbc-1.0.0"}, "get_updates_buf": ""}
    raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
    uin = base64.b64encode(str(random.getrandbits(32)).encode()).decode()
    req = urllib.request.Request(url, data=raw, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("AuthorizationType", "ilink_bot_token")
    req.add_header("Content-Length", str(len(raw)))
    req.add_header("X-WECHAT-UIN", uin)
    req.add_header("Authorization", "Bearer " + c["token"])
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            r.read()
    except Exception:
        pass


def _to_int(v):
    try:
        return int(v or 0)
    except (TypeError, ValueError):
        return 0


def _classify(raw):
    """Classify one sendmessage response body.

    ok: ret == 0, errcode == 0 and a non-empty message_id.
    retryable: only the -14 session timeout and a silent drop
    (ret == 0 with no message_id); any other non-zero code is an application
    rejection and must not be retried.
    """
    try:
        data = json.loads(raw)
    except ValueError:
        return {"ok": False, "message_id": "", "ret": None, "errcode": None,
                "errmsg": "non-JSON response: %s" % raw[:200],
                "session_stale": False, "retryable": True}
    if not isinstance(data, dict):
        return {"ok": False, "message_id": "", "ret": None, "errcode": None,
                "errmsg": "non-object response: %s" % raw[:200],
                "session_stale": False, "retryable": True}
    ret = _to_int(data.get("ret"))
    errcode = _to_int(data.get("errcode"))
    msg_id = str(data.get("message_id") or "")
    errmsg = str(data.get("errmsg") or "")
    if ret == 0 and errcode == 0 and msg_id:
        return {"ok": True, "message_id": msg_id, "ret": ret, "errcode": errcode,
                "errmsg": errmsg, "session_stale": False, "retryable": False}
    stale = ret == -14 or errcode == -14
    silent_drop = ret == 0 and errcode == 0 and not msg_id
    return {"ok": False, "message_id": msg_id, "ret": ret, "errcode": errcode,
            "errmsg": errmsg, "session_stale": stale,
            "retryable": bool(stale or silent_drop)}


def _post_send(c, text, client_id):
    url = f'{c["base"]}/ilink/bot/sendmessage'
    body = {
        "msg": {
            "from_user_id": "",
            "to_user_id": c["to_user"],
            "client_id": client_id,
            "message_type": 2,
            "message_state": 2,
            "item_list": [{"type": 1, "text_item": {"text": text}}],
        },
        "base_info": {"channel_version": "cbc-1.0.0"},
    }
    raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
    uin = base64.b64encode(str(random.getrandbits(32)).encode()).decode()
    req = urllib.request.Request(url, data=raw, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("AuthorizationType", "ilink_bot_token")
    req.add_header("Content-Length", str(len(raw)))
    req.add_header("X-WECHAT-UIN", uin)
    req.add_header("Authorization", "Bearer " + c["token"])
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "ignore")


def send(text):
    """Send one text with at most one retry; return a result dict."""
    c = load_creds()
    client_id = "cbc-%d-%s" % (
        int(time.time() * 1000),
        "".join(random.choice("abcdef0123456789") for _ in range(6)),
    )
    res = {}
    for attempt in (1, 2):
        warmup(c)
        try:
            res = _classify(_post_send(c, text, client_id))
        except Exception as e:  # transport error / timeout -> retryable branch
            res = {"ok": False, "message_id": "", "ret": None, "errcode": None,
                   "errmsg": "transport: %s" % e, "session_stale": False,
                   "retryable": True}
        res["attempts"] = attempt
        res["client_id"] = client_id
        if res["ok"] or not res["retryable"]:
            break
    return res


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("usage: send_wx.py <message>")
        return 1
    res = send(argv[0])
    print(json.dumps(res, ensure_ascii=False))
    return 0 if res.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
