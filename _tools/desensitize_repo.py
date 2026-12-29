# -*- coding: utf-8 -*-
r"""公开仓脱敏工具（可复用）：把隐私路径 / 用户名 / 账号 / 人名替换成无规律随机占位符。

用法:
  python _tools/desensitize_repo.py --scan            # 只扫描（默认）输出命中统计
  python _tools/desensitize_repo.py --apply           # 执行替换（仅 git 已跟踪文件，跳过 .py）
  python _tools/desensitize_repo.py --apply --include-py   # 同时改 .py（需先补运行时推导 helpers）
  python _tools/desensitize_repo.py --scan              # 校验：0 命中 = 已脱敏干净

设计:
  - 占位符 = 「ph_ + 12 位随机 base36」，且**每个文件 × 每类各生成一个独立随机 token**（无规律、不固定、不可跨文件关联）。
  - 映射表写到本地留档（仓库外）：%WB_DATA_ROOT%/主数据/留档/_placeholder_map_<date>.json（绝不入公开仓）。
  - 本脚本内隐私模式一律用 unicode 码点构造，不出现明文（脚本自身可公开）。
"""
import json
import random
import re
import string
import subprocess
import sys
from collections import Counter
from datetime import date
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
_GH_ACC = _u(0x6C, 0x75, 0x6F, 0x74, 0x69, 0x61, 0x6E, 0x64, 0x6F, 0x6E, 0x67, 0x37, 0x39, 0x39)  # GitHub 账号
_USER_ID = _u(0x32, 0x36, 0x37, 0x31, 0x39)
_UID = _u(0x75, 0x73, 0x65, 0x72, 0x2D, 0x34, 0x61, 0x30, 0x34, 0x62, 0x39, 0x63, 0x35, 0x2D, 0x33, 0x34,
          0x32, 0x36, 0x2D, 0x34, 0x64, 0x65, 0x64, 0x2D, 0x62, 0x62, 0x66, 0x37, 0x2D, 0x33, 0x39, 0x30,
          0x39, 0x30, 0x39, 0x37, 0x33, 0x65, 0x63, 0x36, 0x36)

# (regex, 类别名)  类别名只进映射表，不写进文件
PATTERNS = [
    (re.compile(r"C:\\+Users\\+" + _USER_ID), "user_win"),
    (re.compile(r"C:/+Users/+" + _USER_ID), "user_win"),
    (re.compile(r"[Dd]:\\+" + _CN_TENGXUN), "root"),
    (re.compile(r"[Dd]:/+" + _CN_TENGXUN), "root"),
    (re.compile(_CN_DATA), "data"),
    (re.compile(_GH_ACC + r"-coder"), "gh_user"),
    (re.compile(_GH_ACC), "gh_user"),
    (re.compile(_CN_NICK), "nick"),
    (re.compile(_CN_DS), "ds_account"),
    (re.compile(_CN_LY), "name_ly"),
    (re.compile(_CN_LUO), "name"),
    (re.compile(re.escape(_UID)), "uid"),
]

_ALPH = string.ascii_lowercase + string.digits
_RNG = random.SystemRandom()


def _new_token(used):
    while True:
        t = "ph_" + "".join(_RNG.choice(_ALPH) for _ in range(12))
        if t not in used:
            used.add(t)
            return t


def tracked_files():
    out = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True).stdout.decode("utf-8", "ignore")
    return [f for f in out.split("\0") if f]


def _map_path():
    import os
    base = os.environ.get("WB_DATA_ROOT")
    root = Path(base) if base else REPO.parent / _CN_DATA
    return root / "主数据" / "留档" / f"_placeholder_map_{date.today().strftime('%Y%m%d')}.json"


def main():
    files = tracked_files()
    if "--apply" in sys.argv:
        include_py = "--include-py" in sys.argv
        changed = 0
        total = 0
        mapping = {}
        used = set()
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
            for rx, kind in PATTERNS:
                if not rx.search(t):
                    continue
                tok = _new_token(used)
                t, n = rx.subn(tok, t)
                if n:
                    mapping.setdefault(rel, {})[kind] = tok
                    total += n
            if mapping.get(rel):
                p.write_text(t, encoding="utf-8")
                changed += 1
        mp = _map_path()
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps({"date": str(date.today()),
                                   "note": "file -> {kind: random_token}; local only, never commit",
                                   "map": mapping}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"changed files: {changed}, replacements: {total}")
        print("map ->", mp)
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
            for rx, _k in PATTERNS:
                n += len(rx.findall(t))
            if n:
                fh += 1
                hits[rel] = n
        print(f"files with hits: {fh} / {len(files)}")
        for f, n in hits.most_common(10):
            print(f"  {n:4d}  {f}")


if __name__ == "__main__":
    main()
