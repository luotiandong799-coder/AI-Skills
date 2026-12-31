# -*- coding: utf-8 -*-
"""交付门禁：红线 35 的机器判据。

客户给一篇文章，必须交付两件：
  ① 科研文献分类导航库.html（库仪表盘，须含该条目）
  ② 文献精读_<作者>_<年份>_<关键词>.html（该条目的精读网页）
缺任一 -> 退出码 1，禁止宣告完成。
reading.md 为内部母版，只提示、不计入交付。
"""
import argparse
import glob
import os
import sqlite3
import sys

LIB_ROOT = os.environ.get("LITLIB_ROOT") or os.path.join(os.path.expanduser("~"), "Documents", "科研文献库")
DB = os.path.join(LIB_ROOT, "library.db")
DASH = os.path.join(LIB_ROOT, "科研文献分类导航库.html")


def find_entry_dir(pid):
    for cat in ("保留", "不收藏", "未分类"):
        d = os.path.join(LIB_ROOT, cat, pid)
        if os.path.isdir(d):
            return d, cat
    return None, None


def main():
    ap = argparse.ArgumentParser(description="交付门禁：两个交付物缺一即失败")
    ap.add_argument("--id", required=True, help="条目标识")
    args = ap.parse_args()
    pid = args.id

    errs, warns = [], []

    # ① 客户精读 HTML
    edir, cat = find_entry_dir(pid)
    if edir is None:
        print("交付门禁 | 条目：%s" % pid)
        print("  [FAIL] 条目目录不存在（三条分类下都找不到）")
        print("\n结论：不通过（退出码 1）")
        return 1

    htmls = glob.glob(os.path.join(edir, "文献精读_*.html"))
    if not htmls:
        errs.append("客户交付物① 文献精读_*.html 不存在于 %s —— 只入库不算交付" % edir)
        hpath, hsize = None, 0
    else:
        hpath = htmls[0]
        hsize = os.path.getsize(hpath)
        if hsize < 1024:
            errs.append("客户交付物① 存在但过小（%d 字节），疑似空壳" % hsize)

    # ② 库仪表盘（须含该条目）
    if not os.path.isfile(DASH):
        errs.append("客户交付物② 科研文献分类导航库.html 不存在于 %s" % LIB_ROOT)
        dsize, has_entry = 0, False
    else:
        dsize = os.path.getsize(DASH)
        txt = open(DASH, encoding="utf-8", errors="ignore").read()
        # 注意：不能用 basename(hpath or "") —— 空串 in 文本 恒为 True，会造成假 OK
        has_entry = False
        if pid and pid in txt:
            has_entry = True
        elif hpath:
            bn = os.path.basename(hpath)
            if bn and bn in txt:
                has_entry = True
        if not has_entry:
            errs.append("客户交付物② 仪表盘存在，但其中不含该条目（未重建/未收录）")

    # 内部母版（仅提示）
    md = os.path.join(edir, "reading.md")
    if not os.path.isfile(md):
        warns.append("内部母版 reading.md 不存在（不阻断交付，但应留底）")
    mdsize = os.path.getsize(md) if os.path.isfile(md) else 0

    print("=" * 68)
    print("交付门禁  |  红线 35：两个交付物缺一即失败")
    print("=" * 68)
    print("条目：%s  （分类：%s）" % (pid, cat))
    print("-" * 68)
    print("① 客户精读网页 ：%s" % ("OK" if hpath and hsize >= 1024 else "FAIL"))
    if hpath:
        print("     %s" % os.path.basename(hpath))
        print("     %d 字节" % hsize)
    print("② 库仪表盘     ：%s" % ("OK" if (dsize and has_entry) else "FAIL"))
    print("     科研文献分类导航库.html  %d 字节  含本条目=%s" % (dsize, has_entry))
    print("-" * 68)
    print("（内部留底，不计交付）reading.md：%s  %d 字节" % ("有" if mdsize else "无", mdsize))
    print("-" * 68)

    if warns:
        for w in warns:
            print("[WARN] %s" % w)
    if errs:
        for e in errs:
            print("[FAIL] %s" % e)
        print("\n结论：不通过（退出码 1）——禁止宣告完成")
        return 1

    print("\n结论：通过（退出码 0）——两个交付物齐全，可交付")
    return 0


if __name__ == "__main__":
    sys.exit(main())
