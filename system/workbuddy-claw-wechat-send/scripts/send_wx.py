#!/usr/bin/env python3
"""Send a text message to the user via the local WorkBuddy Claw WeChat bot.

Reads bot credentials from ~/.workbuddy/settings.json and POSTs to the
ilinkai weixin bot sendmessage endpoint. Usage: python send_wx.py "message text"
Exit code: 0 only when the API confirms success; 1 on failure (2 on bad usage).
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
RETRYABLE_CODES = (-14, -2)  # -14 session timeout, -2 prepare failed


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


def _post(url, token, body, timeout=20):
    """POST JSON with the iLink bot headers; return (http_ok, text)."""
    raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
    uin = base64.b64encode(str(random.getrandbits(32)).encode()).decode()
    req = urllib.request.Request(url, data=raw, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("AuthorizationType", "ilink_bot_token")
    req.add_header("Content-Length", str(len(raw)))
    req.add_header("X-WECHAT-UIN", uin)
    req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return True, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return False, "HTTP_ERR %s %s" % (e.code, e.read().decode("utf-8", "ignore"))
    except Exception as e:
        return False, "NET_ERR %s" % e


def warmup(c=None):
    """Activate the bot's server-side send session with a best-effort getupdates poll."""
    if c is None:
        c = load_creds()
    url = f'{c["base"]}/ilink/bot/getupdates'
    body = {"base_info": {"channel_version": "cbc-1.0.0"}, "get_updates_buf": ""}
    _post(url, c["token"], body, timeout=20)


def _parse_result(raw):
    """Return (ok, codes, errmsg) for a sendmessage response body.

    ok is True only for a JSON object whose present ret/errcode values are all 0
    (an empty JSON object counts as success; non-JSON or non-object is failure).
    """
    try:
        data = json.loads(raw)
    except Exception:
        return False, [], "unparsable response: %s" % raw[:200]
    if not isinstance(data, dict):
        return False, [], "unexpected response: %s" % raw[:200]
    codes = [data[k] for k in ("ret", "errcode") if isinstance(data.get(k), int)]
    errmsg = str(data.get("errmsg") or data.get("err_msg") or "")
    if any(code != 0 for code in codes):
        return False, codes, errmsg or ("ret=%s" % codes)
    return True, codes, ""


def _send_once(c, text):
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
    return _post(url, c["token"], body)


def send(text):
    """Send text; retry once after a fresh warm-up on session errors.

    Returns (ok: bool, detail: str). Never reports success on non-zero ret/errcode,
    HTTP/network error, or a non-JSON body.
    """
    c = load_creds()
    for attempt in (1, 2):
        warmup(c)
        http_ok, raw = _send_once(c, text)
        if not http_ok:
            return False, raw
        ok, codes, errmsg = _parse_result(raw)
        if ok:
            return True, raw
        if attempt == 1 and any(code in RETRYABLE_CODES for code in codes):
            time.sleep(1)
            continue
        return False, errmsg or raw
    return False, "send failed"


def cli(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("usage: send_wx.py <message>", file=sys.stderr)
        return 2
    ok, detail = send(argv[0])
    print(detail)
    if not ok:
        print("send failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
