# -*- coding: utf-8 -*-
r"""公开仓脱敏工具（可复用）：把隐私路径 / 用户名 / 账号 / 人名统一替换成占位符。

用法:
  python _tools/desensitize_repo.py --scan            # 只扫描（默认）输出命中统计
  python _tools/desensitize_repo.py --apply           # 执行替换（仅 git 已跟踪文件，跳过 .py）
  python _tools/desensitize_repo.py --apply --include-py   # 同时改 .py（需先补运行时推导 helpers）

占位符约定（2026-12-29 首次全仓脱敏）:
  __ROOT__  本地仓库根
  __DATA__  本地数据根
  __USER__  Windows 用户名（C:\Users\__USER__）
  __GH_USER__  GitHub 账号
  __NAME__ / __NAME_LY__  人名
  __NICK__  昵称
  __DS_ACCOUNT__ 豆包账号
  __UID__  个人 UUID
注意: 本脚本内隐私模式一律用 unicode 码点构造，不出现明文（脚本自身可公开）。
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _u(*codes):
    return "".join(chr(c) for c in codes)


_CN_TENGXUN = _u(0x817E, 0x8BAF, 0x41, 0x49)
_CN_DATA = _u(0x57, 0x6F, 0x72, 0x6B, 0x42, 0x75, 0x64, 0x64, 0x79, 0x6570, 0x636E)
_CN_NICK = _u(0x98CE, 0x82E5, 0x4E0D, 0x6B62)
_CN_DS = _u(0x4F1A, 0x98DE, 0x7684, 0x751F, 0x83DC)
_CN_LY = _u(0x674E, 0x7476)
_CN_LUO = _u(0x96DB)
_GH_ACC = "luotiandong799"
_USER_ID = _u(0x32, 0x36, 0x37, 0x31, 0x39)

SUBS = [
    (re.compile(r"C:\\+Users\\+" + _USER_ID), r"C:\\Users\\__USER__"),
    (re.compile(r"C:/+Users/+" + _USER_ID), r"C:/Users/__USER__"),
    (re.compile(r"[Dd]:\\+" + _CN_TENGXUN), r"__ROOT__"),
    (re.compile(r"[Dd]:/+" + _CN_TENGXUN), r"__ROOT__"),
    (re.compile(_CN_DATA), r"__DATA__"),
    (re.compile(_GH_ACC + r"-coder"), r"__GH_USER__"),
    (re.compile(_GH_ACC), r"__GH_USER__"),
    (re.compile(_CN_NICK), r"__NICK__"),
    (re.compile(_CN_DS), r"__DS_ACCOUNT__"),
    (re.compile(_CN_LY), r"__NAME_LY__"),
    (re.compile(_CN_LUO), r"__NAME__"),
    (re.compile(r"user-4a04b9c5-3426-4ded-bbf7-39090973ec66"), r"__UID__"),
]


def tracked_files():
    out = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True).stdout.decode("utf-8", "ignore")
    return [f for f in out.split("\0") if f]


def main():
    files = tracked_files()
    if "--apply" in sys.argv:
        include_py = "--include-py" in sys.argv
        changed = 0
        total = 0
        per = Counter()
        for rel in files:
            if (not include_py) and rel.endswith(".py"):
                continue
            p = REPO / rel
            try:
                raw = p.read_bytes()
            except Exception:
                continue
            if b"\0" in raw[:2000]:
                continue
            t = raw.decode("utf-8", "ignore")
            orig = t
            for rx, rep in SUBS:
                t, n = rx.subn(rep, t)
                if n:
                    per[rep] += n
                    total += n
            if t != orig:
                p.write_text(t, encoding="utf-8")
                changed += 1
        print(f"changed files: {changed}, replacements: {total}")
        for k, v in per.most_common():
            print(f"  {k:16s} {v}")
        print("NOTE: 改完跑 _tools/audit_skill_budget.py 确认 CRLF=0 再 commit/push")
    else:
        fh = 0
        hits = Counter()
        for rel in files:
            try:
                t = (REPO / rel).read_bytes().decode("utf-8", "ignore")
            except Exception:
                continue
            n = 0
            for rx, _ in SUBS:
                n += len(rx.findall(t))
            if n:
                fh += 1
                hits[rel] = n
        print(f"files with hits: {fh} / {len(files)}")
        for f, n in hits.most_common(10):
            print(f"  {n:4d}  {f}")


if __name__ == "__main__":
    main()
