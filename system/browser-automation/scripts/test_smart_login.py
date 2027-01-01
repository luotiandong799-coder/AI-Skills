#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""smart_login.py 离线回归测试（DrissionPage stub，不启动真实浏览器）。

覆盖：静默复用已有 session / 静默自动登录两条成功路径返回的 page 必须保持存活
（quit_count == 0），失败或异常路径仍要关闭各自拉起的 headless 浏览器。
"""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("smart_login.py")
_PAGE_QUEUE = []


def _make_page(options=None):
    if not _PAGE_QUEUE:
        raise RuntimeError("unexpected browser launch")
    return _PAGE_QUEUE.pop(0)


class _StubOptions:
    def headless(self):
        pass

    def set_argument(self, *args):
        pass

    def set_user_agent(self, *args):
        pass


class FakeElement:
    def __init__(self, page, kind):
        self.page = page
        self.kind = kind
        self.attrs = {"type": kind} if kind in ("text", "password") else {}
        self.input_value = None

    def attr(self, name):
        return self.attrs.get(name)

    def clear(self):
        self.input_value = ""

    def input(self, value):
        self.input_value = value

    def click(self):
        if self.page.click_redirect:
            self.page.url = self.page.click_redirect


class FakeSetAPI:
    def __init__(self, page):
        self.page = page

    def cookies(self, data):
        if self.page.set_cookies_raise:
            raise RuntimeError("cookie inject failed")
        self.page.applied_cookies.append(data)


class FakePage:
    def __init__(self, url="https://example.test/login", cookies=None, refresh_url=None,
                 fail_get=False, form=False, click_redirect=None, eles_raise=False):
        self.url = url
        self.title = "Test Page"
        self._cookies = cookies or {}
        self.refresh_url = refresh_url
        self.fail_get = fail_get
        self.form = form
        self.click_redirect = click_redirect
        self.eles_raise = eles_raise
        self.set_cookies_raise = False
        self.get_calls = []
        self.refresh_count = 0
        self.quit_count = 0
        self.applied_cookies = []
        self.run_js_calls = []
        self.set = FakeSetAPI(self)
        self.btn = FakeElement(self, "button") if form else None
        self.inputs = [FakeElement(self, "text"), FakeElement(self, "password")] if form else []

    def get(self, url):
        self.get_calls.append(url)
        if self.fail_get:
            raise RuntimeError("navigation failed")

    def refresh(self):
        self.refresh_count += 1
        if self.refresh_url:
            self.url = self.refresh_url

    def cookies(self):
        return dict(self._cookies)

    def quit(self):
        self.quit_count += 1

    def eles(self, selector):
        if self.eles_raise:
            raise RuntimeError("eles failed")
        return list(self.inputs) if self.form else []

    def ele(self, selector):
        return self.btn if self.form else None

    def run_js(self, script, *args):
        self.run_js_calls.append(script)
        if args and args[0] is self.btn:
            self.btn.click()


def _load_module():
    stub = types.ModuleType("DrissionPage")
    stub.ChromiumOptions = _StubOptions
    stub.ChromiumPage = _make_page
    sys.modules["DrissionPage"] = stub
    spec = importlib.util.spec_from_file_location("smart_login_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.time = types.SimpleNamespace(sleep=lambda s: None, time=lambda: 1700000000.0)
    return mod


class SmartLoginTest(unittest.TestCase):
    def setUp(self):
        _PAGE_QUEUE.clear()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        tmp = Path(self.tmp.name)
        self.mod = _load_module()
        self.mod.SESSIONS_DIR = tmp / "sessions"
        self.mod.SESSIONS_DIR.mkdir()
        self.mod.ATTEMPTS_LOG = self.mod.SESSIONS_DIR / "attempts.json"

    def _run(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return self.mod.smart_login(*args)

    def _attempts(self):
        return json.loads(self.mod.ATTEMPTS_LOG.read_text(encoding="utf-8"))

    def test_reuse_saved_session_returns_live_page(self):
        session = self.mod.SESSIONS_DIR / "reuse.json"
        session.write_text(json.dumps({"cookies": {"sid": "abc"}}), encoding="utf-8")
        page = FakePage(url="https://example.test/login", cookies={"sid": "abc"},
                        refresh_url="https://example.test/dashboard")
        _PAGE_QUEUE.append(page)

        ret = self._run("https://example.test/login", "reuse")

        self.assertIs(ret, page, "复用已有 session 时应返回该 headless page")
        self.assertEqual(page.quit_count, 0, "返回给调用方的 page 不得已被 quit")
        self.assertEqual(page.refresh_count, 1)
        self.assertEqual(page.applied_cookies, [{"sid": "abc"}])
        self.assertEqual(self._attempts()[-1]["notes"], "session_reuse")
        self.assertTrue(self._attempts()[-1]["success"])

    def test_auto_login_returns_live_page_and_saves_session(self):
        first = FakePage(url="https://example.test/login")
        second = FakePage(url="https://example.test/login", cookies={"sid": "new"},
                          form=True, click_redirect="https://example.test/dashboard")
        _PAGE_QUEUE.extend([first, second])

        ret = self._run("https://example.test/login", "auto", "alice", "secret")

        self.assertIs(ret, second, "静默自动登录成功应返回第二步的 headless page")
        self.assertEqual(second.quit_count, 0, "自动登录成功返回的 page 不得已被 quit")
        self.assertEqual(second.inputs[0].input_value, "alice")
        self.assertEqual(second.inputs[1].input_value, "secret")
        self.assertEqual(first.quit_count, 1, "第一步失败尝试的浏览器仍应被关闭")
        saved = json.loads((self.mod.SESSIONS_DIR / "auto.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["cookies"], {"sid": "new"})
        self.assertEqual(self._attempts()[-1]["notes"], "auto_login")

    def test_step1_exception_closes_headless_and_falls_to_headed(self):
        headless = FakePage(url="https://example.test/login", fail_get=True)
        headed = FakePage(url="https://example.test/login")
        _PAGE_QUEUE.extend([headless, headed])

        ret = self._run("https://example.test/login", "manual")

        self.assertIs(ret, headed)
        self.assertEqual(headless.quit_count, 1, "第一步异常后 headless 浏览器必须关闭")
        self.assertEqual(headed.quit_count, 0)
        self.assertEqual(headed.get_calls, ["https://example.test/login"])

    def test_step2_exception_closes_headless_and_falls_to_headed(self):
        first = FakePage(url="https://example.test/login")
        broken = FakePage(url="https://example.test/login", form=True, eles_raise=True)
        headed = FakePage(url="https://example.test/login")
        _PAGE_QUEUE.extend([first, broken, headed])

        ret = self._run("https://example.test/login", "manual2", "alice", "secret")

        self.assertIs(ret, headed)
        self.assertEqual(first.quit_count, 1)
        self.assertEqual(broken.quit_count, 1, "第二步异常后 headless 浏览器必须关闭")
        self.assertEqual(headed.quit_count, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
