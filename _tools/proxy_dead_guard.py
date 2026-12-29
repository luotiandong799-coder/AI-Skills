#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
proxy_dead_guard.py — 死代理守卫（2026-12-19 落地）
====================================================
背景：本机「一元机场」(33210) / Clash Verge (7897) 退出时常不还原系统代理，
      注册表 ProxyEnable=1 但端口无监听 → 豆包/Edge 等 Chromium 全部白屏或加载不出。
      12-18、12-19 两次事故同源（见 rules/02_VPN使用规则.md）。

规则：
  ProxyEnable == 1 且 ProxyServer 指向 127.0.0.1 / localhost / ::1 的本地端口，
  且该端口 socket.connect 失败（无进程监听）→ 判为死代理 →
  自动置 ProxyEnable=0 + WinINet InternetSetOptionW 刷新 + 写日志。

用法：
  python proxy_dead_guard.py          # 检查并修复（默认）；修复过返回 1，否则 0
  python proxy_dead_guard.py --check  # 只检查不修改；死代理返回 1（任务收尾用）
  python proxy_dead_guard.py --quiet  # 无输出（计划任务用）
"""
import ctypes
import json
import os
import re
import socket
import sys
import time
import winreg

def _repo_root():
    from pathlib import Path as _P
    return _P(__file__).resolve().parent.parent

def _data_root():
    import os as _os
    from pathlib import Path as _P
    v = _os.environ.get("WB_DATA_ROOT")
    if v:
        return _P(v)
    return _repo_root().parent / "WorkBuddy\u6570\u636e"


REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
LOG_PATH = str(_data_root() / "主数据" / "logs" / "proxy_dead_guard.log")


def _read_proxy():
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH)
    try:
        enable = int(winreg.QueryValueEx(k, "ProxyEnable")[0])
    except FileNotFoundError:
        enable = 0
    try:
        server = str(winreg.QueryValueEx(k, "ProxyServer")[0] or "")
    except FileNotFoundError:
        server = ""
    return enable, server


def _local_port(server):
    """ProxyServer 可能是 'host:port' 或 'http=host:port;https=host:port'。取第一个本地地址端口。"""
    if not server:
        return None
    parts = re.split(r"[;\s]+", server.strip())
    for p in parts:
        if "=" in p:
            p = p.split("=", 1)[1]
        m = re.match(r"^(?:https?|socks5?)://([^:/]+):(\d+)$", p.strip()) or re.match(r"^([^:/]+):(\d+)$", p.strip())
        if not m:
            continue
        host, port = m.group(1).lower(), int(m.group(2))
        if host in ("127.0.0.1", "localhost", "::1"):
            return port
    return None


def _port_alive(port, timeout=1.2):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def _port_alive_retry(port, tries=2, gap=2.0):
    """第一次失败后等 2 秒再测一次，避免把「代理客户端刚启动、核心还没 listen」误判成死代理。"""
    for i in range(tries):
        if _port_alive(port):
            return True
        if i < tries - 1:
            time.sleep(gap)
    return False


def _set_disable():
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(k, "ProxyEnable", 0, winreg.REG_DWORD, 0)
    winreg.CloseKey(k)
    try:
        w = ctypes.windll.wininet
        w.InternetSetOptionW(None, 39, None, 0)  # INTERNET_OPTION_SETTINGS_CHANGED
        w.InternetSetOptionW(None, 37, None, 0)  # INTERNET_OPTION_REFRESH
    except Exception:
        pass


def _log(obj):
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    except Exception:
        pass


def run(check_only=False, quiet=False):
    enable, server = _read_proxy()
    port = _local_port(server)
    state = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "ProxyEnable": enable, "ProxyServer": server, "local_port": port}
    if enable != 1 or port is None:
        state["verdict"] = "ok" if enable == 0 else "not-local-proxy"
        if not quiet:
            print(json.dumps(state, ensure_ascii=False))
        return 0
    alive = _port_alive_retry(port)
    state["port_alive"] = alive
    if alive:
        state["verdict"] = "alive"
        if not quiet:
            print(json.dumps(state, ensure_ascii=False))
        return 0
    state["verdict"] = "DEAD_PROXY"
    if check_only:
        if not quiet:
            print(json.dumps(state, ensure_ascii=False))
        return 1
    _set_disable()
    enable2, _ = _read_proxy()
    state["fixed"] = (enable2 == 0)
    state["verdict"] = "fixed" if enable2 == 0 else "fix_failed"
    _log(state)
    if not quiet:
        print(json.dumps(state, ensure_ascii=False))
    return 1 if enable2 == 0 else 2


if __name__ == "__main__":
    args = sys.argv[1:]
    rc = run(check_only="--check" in args, quiet="--quiet" in args)
    sys.exit(rc)
