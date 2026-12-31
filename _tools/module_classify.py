#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""十三模块逻辑分类：生成 / 校验 / 镜像同步（GitHub 仓库侧）

口径：主模块 = 各 SKILL.md frontmatter `module:` 首字段；次模块 = `modules:` 全部标签（含主模块）。
十三模块码固定：TI DI EI VI RI MI KI CI OI PI SI AI PDI（定位取自 module-memory/00_总索引.md）。

用法（在仓库根目录运行）：
    python _tools/module_classify.py --check          # 体检：总表/总索引计数 是否与磁盘实测一致；不一致 exit 1
    python _tools/module_classify.py --fix            # 仅重生成 module-memory/00_技能分类总表.md
    python _tools/module_classify.py --mirror <src>   # 从本地 module-memory 源目录（如 D 盘实体）镜像 MEMORY.md/总索引 到仓库，再 --fix
"""
import os
import re
import shutil
import sys

# MF-3：镜像 D 盘真身→repo 时，文本类文件逐行过脱敏（同目录直接 import，禁全局源码复制）。
# sanitize_text 对同一输入输出确定性占位 → 幂等；二进制/非文本块原样跳过。
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import desensitize_repo  # noqa: E402

_TEXT_EXTS = (".md", ".json", ".yaml", ".txt")


def _mirror_copy(sp, dp):
    """镜像单文件：文本类逐行脱敏后写；无命中则字节级原样 copyfile；二进制/解码失败原样 copyfile。"""
    ext = os.path.splitext(sp)[1].lower()
    if ext not in _TEXT_EXTS:
        shutil.copyfile(sp, dp)
        return
    try:
        with open(sp, "r", encoding="utf-8", newline="") as fh:
            text = fh.read()
    except (UnicodeDecodeError, OSError):
        shutil.copyfile(sp, dp)  # 二进制/不可解码 → 跳过脱敏，原样镜像
        return
    clean = "".join(desensitize_repo.sanitize_text(ln) for ln in text.splitlines(keepends=True))
    if clean == text:
        shutil.copyfile(sp, dp)  # 无命中 → 字节级不受影响
        return
    with open(dp, "w", encoding="utf-8", newline="") as fh:
        fh.write(clean)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MM = os.path.join(ROOT, "module-memory")
INDEX = os.path.join(MM, "00_总索引.md")
TABLE = os.path.join(MM, "00_技能分类总表.md")
CATS = ["agent", "defaults", "engineering", "meta",
        "media", "research", "system", "writing"]
MODULES = ["TI", "DI", "EI", "VI", "RI", "MI", "KI", "CI", "OI", "PI", "SI", "AI", "PDI"]


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def frontmatter(t):
    m = re.search(r"\A\ufeff?---\s*\n(.*?)\n---", t, re.S)
    return m.group(1) if m else ""


def fm_field(fm, key):
    m = re.search(r"^%s:[ \t]*(.*)$" % re.escape(key), fm, re.M)
    if not m:
        return None
    val = m.group(1).strip().strip('"').strip("'")
    return val or None


def scan():
    """返回 [{path, version, module, modules:[...]}...]，按路径排序。"""
    rows = []
    for cat in CATS:
        base = os.path.join(ROOT, cat)
        if not os.path.isdir(base):
            continue
        for name in sorted(os.listdir(base)):
            sf = os.path.join(base, name, "SKILL.md")
            if not os.path.isfile(sf):
                continue
            fm = frontmatter(read(sf))
            mod = fm_field(fm, "module") or ""
            raw = fm_field(fm, "modules") or ""
            mods = [x.strip() for x in re.split(r"[,，\s]+", raw) if x.strip()]
            rows.append({
                "path": "%s/%s" % (cat, name),
                "version": fm_field(fm, "version") or "—",
                "module": mod,
                "modules": mods,
            })
    return rows


def parse_index():
    """解析 00_总索引.md 的模块清单表 → {code: {pos, count}}"""
    out = {}
    if not os.path.isfile(INDEX):
        return out
    for line in read(INDEX).splitlines():
        if not line.strip().startswith("|"):
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) < 4 or parts[0] not in MODULES:
            continue
        cnt = parts[2]
        out[parts[0]] = {"pos": parts[1], "count": int(cnt) if cnt.isdigit() else None}
    return out


def build_table(rows, idx):
    by_main = {m: [] for m in MODULES}
    old = {}
    untagged = []
    for r in rows:
        if r["module"] in by_main:
            by_main[r["module"]].append(r)
        elif not r["module"]:
            untagged.append(r)
        else:
            old.setdefault(r["module"], []).append(r)

    # 次模块索引（含主模块标签）
    sec = {m: [] for m in MODULES}
    for r in rows:
        tags = r["modules"] or ([r["module"]] if r["module"] else [])
        for t in dict.fromkeys(tags):
            if t in sec:
                sec[t].append(r)

    tagged = sum(len(v) for v in by_main.values())
    L = []
    L.append("# 十三模块技能分类总表（自动生成 · 源：各 SKILL.md frontmatter）")
    L.append("")
    L.append("> 生成脚本：`_tools/module_classify.py`（`--fix` 重生成 · `--check` 校验，改技能/改标签后跑一次）。")
    L.append("> 口径：**主模块** = `module:` 首字段；**次模块** = `modules:` 全部标签（含主模块）。")
    L.append("> 全库 **%d** 个 SKILL.md：带十三模块主标签 **%d** 个；未标 `module:` **%d** 个；沿用旧/非标准标签（%s）**%d** 个。"
             % (len(rows), tagged, len(untagged),
                " · ".join("%s %d" % (k, len(v)) for k, v in sorted(old.items())) or "无",
                sum(len(v) for v in old.values())))
    L.append("> 物理归档仍为 8 类目录（`agent/ defaults/ engineering/ meta/ media/ research/ system/ writing/`）；十三模块是跨类能力视图。")
    L.append("")
    L.append("## 一、主模块分类（按 `module:` ∶ 13 模块）")
    L.append("")
    for m in MODULES:
        pos = idx.get(m, {}).get("pos", "")
        L.append("### %s %s（%d 个主模块技能）" % (m, pos, len(by_main[m])))
        L.append("")
        for r in by_main[m]:
            tags = ",".join(r["modules"]) if r["modules"] else r["module"]
            L.append("- `%s` · %s · 标签 %s" % (r["path"], r["version"], tags))
        L.append("")
    L.append("## 二、次模块索引（`modules:` 含该模块的技能，含主模块在本模块者）")
    L.append("")
    for m in MODULES:
        names = ["`%s`" % r["path"] for r in sec[m] if r["module"] != m]
        L.append("- **%s**（另含 %d 个跨模块技能）：%s" % (m, len(names), " · ".join(names) if names else "—"))
    L.append("")
    L.append("## 三、未纳入十三模块的技能（%d 个）" % (len(untagged) + sum(len(v) for v in old.values())))
    L.append("")
    L.append("### 3.1 未标 `module:`（%d 个）" % len(untagged))
    L.append("")
    for r in untagged:
        L.append("- `%s` · %s" % (r["path"], r["version"]))
    L.append("")
    L.append("### 3.2 沿用旧/非标准标签（%d 个）" % sum(len(v) for v in old.values()))
    L.append("")
    for k in sorted(old):
        for r in old[k]:
            L.append("- `%s` · %s · 旧标签 `%s`" % (r["path"], r["version"], k))
    L.append("")
    return "\n".join(L), {m: len(by_main[m]) for m in MODULES}


def mirror(src):
    if not os.path.isdir(src):
        print("[FAIL] 镜像源目录不存在：%s" % src)
        return 1
    os.makedirs(MM, exist_ok=True)
    copied = []
    for name in sorted(os.listdir(src)):
        sp = os.path.join(src, name)
        if name == "00_总索引.md" and os.path.isfile(sp):
            _mirror_copy(sp, INDEX)
            copied.append("00_总索引.md")
        elif os.path.isdir(sp) and name in MODULES:
            dp = os.path.join(MM, name)
            os.makedirs(dp, exist_ok=True)
            for cur, _d, files in os.walk(sp):
                for fn in files:
                    if not fn.endswith(".md"):
                        continue
                    s2 = os.path.join(cur, fn)
                    rel = os.path.relpath(s2, sp)
                    d2 = os.path.join(dp, rel)
                    os.makedirs(os.path.dirname(d2), exist_ok=True)
                    _mirror_copy(s2, d2)
                    copied.append("%s/%s" % (name, rel.replace(os.sep, "/")))
    print("[OK  ] 已从 %s 镜像 %d 个文件 → module-memory/" % (src, len(copied)))
    return 0


def main():
    args = sys.argv[1:]
    rows = scan()
    if "--mirror" in args:
        i = args.index("--mirror")
        if i + 1 >= len(args):
            print("用法：python _tools/module_classify.py --mirror <module-memory 源目录>")
            return 2
        rc = mirror(args[i + 1])
        if rc:
            return rc

    idx = parse_index()
    table, counts = build_table(rows, idx)

    if "--fix" in args:
        os.makedirs(MM, exist_ok=True)
        write(TABLE, table)
        if os.path.isfile(INDEX):
            idx_txt = read(INDEX).replace("\r\n", "\n")
            new_idx_lines = []
            for ln in idx_txt.splitlines():
                m_row = re.match(r"^(\|\s*([A-Z]{2,3})\s*\|\s*[^|]+\|\s*)\d+(\s*\|.*)$", ln)
                if m_row and m_row.group(2) in counts:
                    ln = "%s%d%s" % (m_row.group(1), counts[m_row.group(2)], m_row.group(3))
                new_idx_lines.append(ln)
            idx_out = "\n".join(new_idx_lines)
            idx_out = re.sub(r"全库 \d+ 个 SKILL\.md", "全库 %d 个 SKILL.md" % len(rows), idx_out)
            idx_out = re.sub(r"\(\d+/\d+，各模块主技能数", "(%d/%d，各模块主技能数" % (sum(counts.values()), len(rows)), idx_out)
            idx_out = re.sub(r"（\d+/\d+，各模块主技能数", "（%d/%d，各模块主技能数" % (sum(counts.values()), len(rows)), idx_out)
            write(INDEX, idx_out + ("\n" if not idx_out.endswith("\n") else ""))
        print("[OK  ] 已重生成 module-memory/00_技能分类总表.md 并同步 00_总索引.md（%d 技能 / 主标签 %d）" % (len(rows), sum(counts.values())))
        return 0

    bad = []
    if not os.path.isfile(TABLE):
        bad.append("缺少 module-memory/00_技能分类总表.md（跑 --fix）")
    elif read(TABLE).replace("\r\n", "\n") != table:
        bad.append("00_技能分类总表.md 与磁盘 SKILL.md 不一致（跑 --fix）")
    if not idx:
        bad.append("缺少或无法解析 module-memory/00_总索引.md 的 13 模块表")
    else:
        for m in MODULES:
            want = counts[m]
            got = idx.get(m, {}).get("count")
            if got is None:
                bad.append("00_总索引.md 缺 %s 行" % m)
            elif got != want:
                bad.append("00_总索引.md %s 主技能数=%s，实测=%d" % (m, got, want))
    if bad:
        print("[FAIL] 十三模块分类校验不通过：")
        for b in bad:
            print("  - " + b)
        return 1
    print("[OK  ] 十三模块分类一致：13 模块主标签 %d 个 / 全库 %d 个 SKILL.md" % (sum(counts.values()), len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
