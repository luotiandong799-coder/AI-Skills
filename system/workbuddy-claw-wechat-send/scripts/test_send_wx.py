#!/usr/bin/env python3
"""Offline contract tests for send_wx.py failure handling (stdlib only, no network)."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import send_wx


def _write_settings(tmp):
    path = os.path.join(tmp, "settings.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"claw": {"users": {"u1": {"channels": {"weixinClawBot": {
            "enabled": True,
            "botToken": "tok@x:y",
            "userId": "uid-1",
            "baseUrl": "https://example.invalid",
        }}}}}}, f)
    return path


class FakeResp:
    def __init__(self, body):
        self._body = body.encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class SendWxFailureContractTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, send_wx, "SETTINGS_PATH", send_wx.SETTINGS_PATH)
        send_wx.SETTINGS_PATH = _write_settings(self.tmp.name)

    def _run(self, send_responses):
        sent = list(send_responses)
        calls = []

        def fake_urlopen(req, timeout=0):
            calls.append(req.full_url)
            if req.full_url.endswith("/getupdates"):
                return FakeResp("{}")
            item = sent.pop(0)
            if isinstance(item, Exception):
                raise item
            return FakeResp(item)

        with mock.patch.object(send_wx.urllib.request, "urlopen", side_effect=fake_urlopen), \
                mock.patch.object(send_wx.time, "sleep", return_value=None):
            result = send_wx.send("hello")
        return result, calls

    def test_success_returns_true_with_single_send(self):
        res, calls = self._run([json.dumps({"ret": 0, "message_id": "m1"})])
        self.assertTrue(res[0])
        self.assertEqual(sum(u.endswith("/sendmessage") for u in calls), 1)

    def test_session_timeout_retries_once_after_rewarmup(self):
        res, calls = self._run([
            json.dumps({"ret": -14, "errmsg": "session timeout"}),
            json.dumps({"ret": 0, "message_id": "m2"}),
        ])
        self.assertTrue(res[0])
        self.assertEqual(sum(u.endswith("/getupdates") for u in calls), 2)
        self.assertEqual(sum(u.endswith("/sendmessage") for u in calls), 2)

    def test_persistent_session_error_fails_and_cli_exits_nonzero(self):
        res, calls = self._run([
            json.dumps({"ret": -14, "errmsg": "session timeout"}),
            json.dumps({"ret": -14, "errmsg": "session timeout"}),
        ])
        self.assertFalse(res[0])
        self.assertEqual(sum(u.endswith("/sendmessage") for u in calls), 2)
        with mock.patch.object(send_wx, "send", return_value=(False, "ret=-14")):
            self.assertEqual(send_wx.cli(["hello"]), 1)
        with mock.patch.object(send_wx, "send", return_value=(True, '{"ret":0}')):
            self.assertEqual(send_wx.cli(["hello"]), 0)

    def test_non_retryable_error_fails_without_resend(self):
        res, calls = self._run([json.dumps({"ret": 40001, "errmsg": "invalid token"})])
        self.assertFalse(res[0])
        self.assertEqual(sum(u.endswith("/sendmessage") for u in calls), 1)

    def test_unparsable_body_is_failure(self):
        res, _ = self._run(["<html>bad gateway</html>"])
        self.assertFalse(res[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
