#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""归档自检：litlib.py 收文 / 归档 之前的前置校验（默认只读，不写任何文件）。

2026-12-31 本库实跑发现：
  · 归档 要产出的客户交付物①「文献精读_<作者>_<年份>_<关键词>.html」依赖一份
    「精读转网页.py」模板，而这份模板没随包落地；
  · 缺模板时 归档 只打印【警告】跳过 HTML 生成，照样把 reading.md、meta.json、DB 记录
    写完（reading_html_path=null），最后才被 交付门禁 判 FAIL 并 rc=1 —— 半成品已经落盘；
  · 代码里本来有隐式兜底：设环境变量 LIT_READING_TPL 指向模板即可，但 SKILL.md 与
    references/litlib-guide 全文 0 次提及，等于没有。

本脚本把「缺件」判据提前到 归档 之前，并给出可执行的恢复路径：
  python 归档自检.py                       # 体检（只读）：退出码 0 可归档 / 2 缺模板 / 1 模板可疑
  python 归档自检.py --check-template T    # 校验某个文件像不像「精读转网页」模板（0 像 / 1 不像）
  python 归档自检.py --install T [--force] # 校验并装到 litlib 旧解析器能命中的位置，装完复检
  python 归档自检.py --self-test           # 离线自测
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(os.path.dirname(HERE))
TPL_NAME = "精读转网页.py"
SIBLINGS = ("research-literature-analyzer", "科研文献精读剖析助手")
INSTALL_TO = os.path.join(SKILL_DIR, "科研文献精读剖析助手", "templates", TPL_NAME)
BASELINE = os.path.join(HERE, "视觉规格基线.txt")


def template_candidates():
    """与 litlib._generate_reading_html 的解析顺序保持一致：LIT_READING_TPL → 兄弟目录 → 子目录扫描。"""
    out = []
    env = os.environ.get("LIT_READING_TPL")
    if env:
        out.append(os.path.abspath(env))
    for sib in SIBLINGS:
        out.append(os.path.join(SKILL_DIR, sib, "templates", TPL_NAME))
    try:
        for d in sorted(os.listdir(SKILL_DIR)):
            out.append(os.path.join(SKILL_DIR, d, "templates", TPL_NAME))
    except OSError:
        pass
    seen, uniq = set(), []
    for c in out:
        if c not in seen:
            seen.add(c); uniq.append(c)
    return uniq


def find_template():
    for c in template_candidates():
        if os.path.isfile(c):
            return c
    return None


def baseline_anchors():
    """从 视觉规格基线.txt 读期望 CSS 片段（# 开头为注释，__meta 行是元数据）。"""
    anchors = []
    if os.path.isfile(BASELINE):
        with open(BASELINE, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if not line or line.startswith("#") or line.startswith("__meta"):
                    continue
                parts = line.split("\t")
                if len(parts) >= 2 and parts[1].strip():
                    anchors.append(parts[1].strip())
    return anchors


def check_template(path):
    """返回 (ok, reason)：模板须含 CSS 三引号常量块，且命中基线里的全部 CSS 片段。"""
    if not os.path.isfile(path):
        return False, "文件不存在：%s" % path
    txt = open(path, encoding="utf-8", errors="ignore").read()
    if 'CSS = """' not in txt:
        return False, "没有 CSS 三引号常量块（不像 精读转网页.py 模板）"
    anchors = baseline_anchors()
    missing = [a for a in anchors if a not in txt]
    if missing:
        return False, "缺 %d 条视觉规格片段，例如：%s" % (len(missing), "；".join(missing[:3]))
    return True, "CSS 锚点全命中（%d 条）" % len(anchors)


def do_doctor():
    cands = template_candidates()
    tpl = find_template()
    print("=" * 68)
    print("paper-close-reading 归档前置自检（只读，不写任何文件）")
    print("=" * 68)
    if tpl:
        ok, why = check_template(tpl)
        print("精读转网页模板：OK  %s" % tpl)
        print("  模板校验：%s" % why)
        if not ok:
            print("  注意：模板能解析但校验没过 → 视觉规格门禁 会判样式漂移，先核对再 归档")
            return 1
        print("可归档：接着跑 litlib.py 归档 --id <id> --reading <reading.md>")
        return 0
    print("精读转网页模板：缺（%d 条候选全部落空，列前 6 条）" % len(cands))
    for c in cands[:6]:
        print("   - %s" % c)
    print("别直接跑 归档：缺模板时它照样会写 reading.md/meta/DB（reading_html_path=null），")
    print("之后 交付门禁 红线 35 判 FAIL、退出码 1，半成品已落盘。恢复三选一：")
    print("   ① 有模板 → 设环境变量 LIT_READING_TPL=<绝对路径> 再跑 归档（可先 --check-template 验）；")
    print("   ② 想固定下来 → python 归档自检.py --install <模板路径> 装到旧解析器能命中的位置；")
    print("   ③ 都没有 → 改纯聊天交付，不要跑 归档。")
    return 2


def cmd_install(args):
    src = args.install
    ok, why = check_template(src)
    print(("模板校验：OK  " if ok else "模板校验：FAIL  ") + why)
    if not ok:
        return 1
    if os.path.isfile(INSTALL_TO):
        if open(INSTALL_TO, "rb").read() == open(src, "rb").read():
            print("已安装且内容一致：%s" % INSTALL_TO)
            return 0
        if not args.force:
            print("目标已存在且内容不同：%s（加 --force 才覆盖）" % INSTALL_TO)
            return 1
    os.makedirs(os.path.dirname(INSTALL_TO), exist_ok=True)
    with open(src, "rb") as f_in, open(INSTALL_TO, "wb") as f_out:
        f_out.write(f_in.read())
    print("已安装到：%s" % INSTALL_TO)
    tpl = find_template()
    print("复检：%s" % (("命中 " + tpl) if tpl else "仍解析不到"))
    return 0 if tpl else 2


def selftest():
    import subprocess
    import tempfile

    res = []

    def chk(name, ok_):
        res.append(bool(ok_))
        print("  %s %s" % ("✓" if ok_ else "✗", name))

    print("=" * 68)
    print("归档自检 · self-test")
    print("=" * 68)
    old = os.environ.pop("LIT_READING_TPL", None)
    try:
        have_local = find_template() is not None
        anchors = baseline_anchors()
        chk("基线锚点可读且 >=10 条", len(anchors) >= 10)
        cands = template_candidates()
        chk("候选去重且非空", bool(cands) and len(cands) == len(set(cands)))
        with tempfile.TemporaryDirectory() as td:
            good = os.path.join(td, "good.py")
            with open(good, "w", encoding="utf-8") as f:
                f.write('CSS = """' + "\n".join(anchors) + '"""\n')
            bad = os.path.join(td, "bad.py")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("print('not a template')\n")
            chk("check_template 放行含全部锚点的模板", check_template(good)[0] is True)
            chk("check_template 拦住缺锚点的假模板", check_template(bad)[0] is False)
            os.environ["LIT_READING_TPL"] = good
            chk("LIT_READING_TPL 排候选第一位", template_candidates()[0] == os.path.abspath(good))
            chk("设 LIT_READING_TPL 后 find_template 命中", find_template() == os.path.abspath(good))
            env_ok = dict(os.environ)
            env_bad = dict(os.environ)
            env_bad["LIT_READING_TPL"] = os.path.join(td, "nope.py")
            r_ok = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=env_ok)
            chk("体检 rc=0（模板可解析）", r_ok.returncode == 0)
            r_ct = subprocess.run([sys.executable, os.path.abspath(__file__), "--check-template", bad], capture_output=True, text=True, env=env_bad)
            chk("--check-template 假模板 rc=1", r_ct.returncode == 1)
            if not have_local:
                r_bad = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=env_bad)
                chk("体检 rc=2（候选全落空）", r_bad.returncode == 2)
    finally:
        os.environ.pop("LIT_READING_TPL", None)
        if old is not None:
            os.environ["LIT_READING_TPL"] = old
    print("ARCHIVE_SELFCHECK %s (%d/%d)" % ("OK" if all(res) else "FAIL", sum(res), len(res)))
    return 0 if all(res) else 1


def main():
    ap = argparse.ArgumentParser(description="paper-close-reading 归档前置自检（默认只读）")
    ap.add_argument("--check-template", metavar="TPL", help="校验某个文件像不像「精读转网页」模板")
    ap.add_argument("--install", metavar="TPL", help="校验并安装模板到 litlib 旧解析器能命中的位置")
    ap.add_argument("--force", action="store_true", help="覆盖已存在且内容不同的模板")
    ap.add_argument("--self-test", action="store_true", help="离线自测")
    args = ap.parse_args()
    if args.self_test:
        return selftest()
    if args.check_template:
        ok, why = check_template(args.check_template)
        print(("[OK] " if ok else "[FAIL] ") + why)
        return 0 if ok else 1
    if args.install:
        return cmd_install(args)
    return do_doctor()


if __name__ == "__main__":
    sys.exit(main())
