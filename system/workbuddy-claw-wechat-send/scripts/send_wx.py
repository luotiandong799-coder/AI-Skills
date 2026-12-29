#!/usr/bin/env python3
"""Send a text message to the user via the local WorkBuddy Claw WeChat bot.

Reads bot credentials from ~/.workbuddy/settings.json and POSTs to the
ilinkai weixin bot sendmessage endpoint. Usage: python send_wx.py "message text"
Returns exit code 0 only when the response confirms a message_id and no
ret/errcode error; otherwise raises SendError and exits 1.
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
SESSION_TIMEOUT_CODES = (-14, -2)


class SendError(RuntimeError):
    """Raised when the bot rejects a push or returns a non-success payload."""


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
    Best-effort: network failures here are non-fatal; sendmessage must be
    validated by parse_response() so a dead session is never reported as sent.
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


def parse_response(raw):
    """Return message_id only on an explicit success payload, else raise SendError."""
    try:
        data = json.loads(raw)
    except (ValueError, TypeError) as e:
        raise SendError("non-JSON sendmessage response: %s" % str(raw)[:300]) from e
    if not isinstance(data, dict):
        raise SendError("non-object sendmessage response: %s" % str(raw)[:300])
    errcode = data.get("errcode", 0)
    ret = data.get("ret", 0)
    msg = data.get("errmsg") or data.get("errmsg_zh") or data.get("msg") or ""
    for code in (errcode, ret):
        if code not in (0, None, "0"):
            raise SendError("sendmessage failed code=%s msg=%s" % (code, msg))
    mid = data.get("message_id")
    if not mid:
        raise SendError("sendmessage missing message_id: %s" % str(raw)[:300])
    return str(mid)


def is_session_timeout(err):
    text = str(err)
    return any(c in text for c in ("code=-14", "code=-2", "session timeout", "prepare failed"))


def send(text):
    c = load_creds()
    url = f'{c["base"]}/ilink/bot/sendmessage'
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
        "base_info": {"channel_version": "cbc-1.0.0"},
    }
    raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
    for attempt in (0, 1):
        warmup(c)
        uin = base64.b64encode(str(random.getrandbits(32)).encode()).decode()
        req = urllib.request.Request(url, data=raw, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("AuthorizationType", "ilink_bot_token")
        req.add_header("Content-Length", str(len(raw)))
        req.add_header("X-WECHAT-UIN", uin)
        req.add_header("Authorization", "Bearer " + c["token"])
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                resp = r.read().decode("utf-8", "ignore")
            return parse_response(resp)
        except urllib.error.HTTPError as e:
            err = SendError("HTTP_ERR %s %s" % (e.code, e.read().decode("utf-8", "ignore")))
        except SendError as e:
            err = e
        except Exception as e:
            err = SendError("sendmessage transport error: %s" % e)
        if attempt == 0 and is_session_timeout(err):
            continue
        raise err
    raise SendError("sendmessage failed after warmup retry")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 1:
        print("usage: send_wx.py <message>", file=sys.stderr)
        return 1
    try:
        mid = send(argv[0])
    except SendError as e:
        print("SEND_FAILED: %s" % e, file=sys.stderr)
        return 1
    print("SENT message_id=%s" % mid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
