#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
capability_probe.py — 「有没有这个能力」的唯一可核实口径
=========================================================
背景：2026-12-09 会话里连续犯 3 类误判——
  ① 看目录没看到就断言「没装」（实际 ~/.workbuddy/skills 是 junction）
  ② 没查本地就断言「资产用不上」（44 卡早已在 D:\\论文参考\\索引\\技能库）
  ③ 先 clone 再发现已有真身，凭空造出第三份副本
本脚本把「先查真身、再下结论」变成一条命令。

用法：
  python capability_probe.py                      # 总览快照
  python capability_probe.py --skill agent-reach   # 技能是否真装 / 真身在哪 / 是否 junction
  python capability_probe.py --pkg PIL rapidocr_onnxruntime
  python capability_probe.py --find 技能库          # 已知根目录里有几份同名资产
  python capability_probe.py --tool _tools/ocr_tool.py

退出码：0 = 命中/全部可用；1 = 未命中（可据此改口径，不要靠印象）
"""
import os
import sys
import json
import glob
import subprocess

def _repo_root():
    """仓库根目录（本文件位于 <root>/_tools/ 下）。"""
    from pathlib import Path as _P
    return _P(__file__).resolve().parent.parent

def _data_root():
    """本地数据根：环境变量 WB_DATA_ROOT 优先，否则 <repo>/../WB_DATA（数据目录名）。"""
    import os as _os
    from pathlib import Path as _P
    v = _os.environ.get("WB_DATA_ROOT")
    if v:
        return _P(v)
    return _repo_root().parent / "WorkBuddy\u6570\u636e"


SKILL_ROOTS = [
    os.path.expanduser(r"~\.workbuddy\skills"),
    str(_repo_root()),
]
SEARCH_ROOTS = [
    r"D:\论文参考",
    str(_repo_root()),
    str(_data_root()),
    os.path.expanduser(r"~\Desktop"),
    os.path.expanduser(r"~\Downloads"),
    str(_repo_root().parent),
]
KEY_PKGS = ["PIL", "rapidocr_onnxruntime", "paddleocr", "pytesseract",
            "docx", "openpyxl", "pptx", "fitz", "yt_dlp",
            "whisper", "faster_whisper", "chromadb"]


def is_link(p):
    """junction / symlink 都算。os.path.islink 对 Windows junction 返回 False，故用 isjunction。"""
    try:
        if os.path.islink(p) or os.path.isjunction(p):
            return True
    except AttributeError:
        if os.path.islink(p):
            return True
    try:
        return bool(os.readlink(p))
    except OSError:
        return False


def link_target(p):
    try:
        return os.readlink(p)
    except OSError:
        return ""


def skill_dirs(root):
    if not os.path.isdir(root):
        return []
    hits = []
    for d in glob.glob(os.path.join(root, "*", "*", "SKILL.md")):
        hits.append(os.path.dirname(d))
    for d in glob.glob(os.path.join(root, "*", "SKILL.md")):
        hits.append(os.path.dirname(d))
    return sorted(set(hits))


def probe_skill(name):
    print("=== 技能：%s ===" % name)
    found = False
    for root in SKILL_ROOTS:
        if not os.path.isdir(root):
            print("  [缺] 根目录不存在：%s" % root)
            continue
        tag = "junction→ %s" % link_target(root) if is_link(root) else "实体目录"
        print("  根：%s（%s）" % (root, tag))
        for d in skill_dirs(root):
            if os.path.basename(d).lower() == name.lower():
                fm = os.path.join(d, "SKILL.md")
                size = os.path.getsize(fm)
                ver = ""
                with open(fm, encoding="utf-8", errors="ignore") as f:
                    for line in f.read(800).splitlines():
                        if line.startswith("version:"):
                            ver = line.split(":", 1)[1].strip()
                            break
                print("    [命中] %s  (%d B, version=%s)" % (fm, size, ver or "—"))
                found = True
    print("  结论：%s" % ("已安装，无需再装" if found else "未找到实体 → 可考虑安装"))
    return found


def probe_pkg(pkgs):
    print("=== Python 包 ===")
    ok_all = True
    code = ("import importlib,json,sys;"
            "print(json.dumps({m: bool(importlib.util.find_spec(m)) for m in sys.argv[1:]}))")
    try:
        out = subprocess.run([sys.executable, "-c", code] + pkgs,
                             capture_output=True, text=True, timeout=60)
        res = json.loads(out.stdout.strip().splitlines()[-1])
    except Exception as e:
        print("  探测失败：%s" % e)
        return False
    for m in pkgs:
        hit = res.get(m, False)
        print("  %-24s %s" % (m, "OK" if hit else "MISSING"))
        ok_all = ok_all and hit
    print("  装包默认源：-i https://mirrors.aliyun.com/pypi/simple （清华源本机返回 no candidates）")
    return ok_all


def probe_find(keyword):
    print("=== 同名资产副本：%s ===" % keyword)
    dir_hits, file_hits = [], []
    for root in SEARCH_ROOTS:
        if not os.path.isdir(root):
            continue
        for cur, dirs, files in os.walk(root):
            depth = cur[len(root):].count(os.sep)
            if depth > 3:
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs
                       if d not in {"node_modules", ".git", "__pycache__", ".venv", "_archive"}]
            for d in dirs:
                if keyword.lower() in d.lower():
                    dir_hits.append(os.path.join(cur, d))
            for f in files:
                if keyword.lower() in f.lower():
                    file_hits.append(os.path.join(cur, f))
    dir_hits = sorted(set(dir_hits))
    file_hits = sorted(set(file_hits))
    if not dir_hits and not file_hits:
        print("  未找到 → 可安全新建")
    for h in dir_hits[:15]:
        print("  [目录] %s" % h)
    if file_hits:
        print("  [文件] %d 条仅按名命中（多为日志/笔记，不代表副本）：" % len(file_hits))
        for h in file_hits[:3]:
            print("     %s" % h)
    print("  结论：目录 %d 处 / 文件 %d 条 → 目录命中 >0 时先确认真身，禁止再拉第二份"
          % (len(dir_hits), len(file_hits)))
    return bool(dir_hits)


def probe_tool(rel):
    print("=== 工具脚本：%s ===" % rel)
    cands = [rel] + [os.path.join(r, rel) for r in SKILL_ROOTS]
    for c in cands:
        if os.path.isfile(c):
            print("  [命中] %s (%d B)" % (os.path.abspath(c), os.path.getsize(c)))
            return True
    print("  [缺] 未找到 %s" % rel)
    return False


def overview():
    print("=== 总览 ===")
    for root in SKILL_ROOTS:
        if os.path.isdir(root):
            tag = "junction→ %s" % link_target(root) if is_link(root) else "实体目录"
            n = len({os.path.basename(d) for d in skill_dirs(root)})
            print("  技能根 %s（%s）技能数=%d" % (root, tag, n))
    probe_pkg(KEY_PKGS)


def main():
    args = sys.argv[1:]
    if not args:
        overview()
        return 0
    ok = True
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--skill" and i + 1 < len(args):
            ok &= probe_skill(args[i + 1]); i += 2
        elif a == "--pkg" and i + 1 < len(args):
            i += 1
            pkgs = []
            while i < len(args) and not args[i].startswith("--"):
                pkgs.append(args[i]); i += 1
            ok &= probe_pkg(pkgs)
        elif a == "--find" and i + 1 < len(args):
            ok &= probe_find(args[i + 1]); i += 2
        elif a == "--tool" and i + 1 < len(args):
            ok &= probe_tool(args[i + 1]); i += 2
        else:
            print("未知参数：%s" % a)
            return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
