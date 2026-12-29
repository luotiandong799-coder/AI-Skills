#!/usr/bin/env python3
"""Send a text message to the user via the local WorkBuddy Claw WeChat bot.

Reads bot credentials from ~/.workbuddy/settings.json and POSTs to the
ilinkai weixin bot sendmessage endpoint. Usage: python send_wx.py "message text"
Exit codes: 0 = API accepted (ret=0 / errcode=0), 1 = bad usage or credentials,
2 = API rejection / session timeout after warm-up retry.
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
CHANNEL_VERSION = "cbc-1.0.0"
TIMEOUT = 20


class SendError(RuntimeError):
    """API-level delivery failure; must never be reported as delivered."""


def load_creds():
    with open(SETTINGS_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    claw = cfg.get("claw", {})
    users = claw.get("users", {})
    for uid, u in users.items():
        ch = u.get("channels", {}).get("weixinClawBot")
        if ch and ch.get("enabled"):
            token = ch.get("botToken")
            to_user = ch.get("userId")
            if isinstance(token, dict) and token.get("$wbEncrypted"):
                raise SystemExit(
                    "weixinClawBot botToken is encrypted in settings.json; raw Bearer send is unavailable")
            if not isinstance(token, str) or not token.strip() or not isinstance(to_user, str) or not to_user:
                raise SystemExit("weixinClawBot enabled but botToken/userId invalid in settings.json")
            return {
                "token": token,
                "to_user": to_user,
                "base": ch.get("baseUrl", "https://ilinkai.weixin.qq.com").rstrip("/"),
            }
    raise SystemExit("weixinClawBot channel not found/enabled in settings.json")


def _post(c, endpoint, body):
    """POST to an ilink bot endpoint and reject HTTP/JSON/ret/errcode errors."""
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
        if warmup_retries > 0 and _is_session_error(e):
            warmup(c)
            return send(text, warmup_retries=warmup_retries - 1, _prewarmed=True)
        raise
    return json.dumps(data, ensure_ascii=False)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: send_wx.py <message>", file=sys.stderr)
        raise SystemExit(1)
    try:
        print(send(sys.argv[1]))
    except SendError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(2)
