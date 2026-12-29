#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""机械下沉器：把超预算 SKILL.md 压到 ≤470 行，内容零丢失（整段搬进本技能 KB，原位留索引行）。
不做任何内容判断；只按行切分。可重复执行（幂等）。

用法：
    python sink_budget.py --files "a/SKILL.md,b/SKILL.md"            # dry-run
    python sink_budget.py --files "..." --apply                      # 写回
规则：
  - 以 ^## （二级标题、跳过代码围栏）切节；首个 ## 之前的前言永远保留
  - 从尾部往前整节下沉，直到 总行数 ≤ TARGET(470)
  - 下沉节进 references/knowledge-base.md：若 KB 已有同标题（按前 40 字归一匹配）则不重复追加
  - 原位索引行：## <KB 完整标题>（原文已下沉 references/knowledge-base.md）  —— 括号/书名号自动配平
  - description >1024：截到 ≤990 字符的顿号/逗号/句号边界 + 指向句；全文另存正文末节「触发词与适用场景（全量）」
"""
import glob, io, os, re, sys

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


ROOT = str(_repo_root())
TARGET = 470
APPLY = "--apply" in sys.argv
files = []
if "--files" in sys.argv:
    files = [f.strip() for f in sys.argv[sys.argv.index("--files") + 1].split(",") if f.strip()]

def norm(s):
    return re.sub(r"[\s、，,。.：:（）()《》「」『』\-_/\\·]+", "", s)

def balance(s):
    out, sf, sh, bk = [], 0, 0, 0
    for ch in s:
        if ch == "（": sf += 1
        elif ch == "）":
            if sf: sf -= 1
            else: continue
        elif ch == "(": sh += 1
        elif ch == ")":
            if sh: sh -= 1
            else: continue
        elif ch == "《": bk += 1
        elif ch == "》":
            if bk: bk -= 1
            else: continue
        out.append(ch)
    return "".join(out) + "）" * sf + ")" * sh + "》" * bk

def split_front(text):
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[:i + 1], lines[i + 1:]
    return None, lines

def parse_desc(fm_lines):
    """返回 (start_idx, end_idx_excl, joined_text)；找不到返回 None"""
    for i, l in enumerate(fm_lines):
        m = re.match(r"^description:\s*(.*)$", l)
        if not m:
            continue
        val = m.group(1).strip()
        j = i + 1
        if val in (">-", ">", "|", "|-"):
            while j < len(fm_lines) and (fm_lines[j].startswith("  ") or fm_lines[j].startswith("\t") or not fm_lines[j].strip()):
                j += 1
            body = [x.strip() for x in fm_lines[i + 1:j] if x.strip()]
            return i, j, " ".join(body)
        while j < len(fm_lines) and fm_lines[j].startswith(" ") and not re.match(r"^\S+:", fm_lines[j].strip()):
            val += " " + fm_lines[j].strip(); j += 1
        return i, j, val.strip()
    return None

def wrap_folded(text, width=96):
    out, cur = [], ""
    for ch in text:
        cur += ch
        if len(cur) >= width and ch in " 、，,。；;":
            out.append(cur.strip()); cur = ""
    if cur.strip(): out.append(cur.strip())
    return ["description: >-"] + ["  " + o for o in out]

report = []
for rel in files:
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    if not os.path.isfile(p):
        report.append((rel, "文件不存在", 0, 0, 0, 0)); continue
    text = io.open(p, encoding="utf-8").read()
    fm, body = split_front(text)
    kb_dir = os.path.join(os.path.dirname(p), "references")
    kb_p = os.path.join(kb_dir, "knowledge-base.md")
    kb = io.open(kb_p, encoding="utf-8").read() if os.path.isfile(kb_p) else ""
    kb_heads = [l for l in kb.split("\n") if re.match(r"^##\s", l)]
    # [r1620B-fix] 两层索引改造后，老节正文已搬到 references/kb/*.md，主文件只剩分片索引。
    # 去重集必须把分片里的节标题一并纳入，否则同一节会被重复下沉一份。分片是 append-only 归档，只读标题不读正文。
    kb_parts_dir = os.path.join(kb_dir, "kb")
    if os.path.isdir(kb_parts_dir):
        for _fp in sorted(glob.glob(os.path.join(kb_parts_dir, "*.md"))):
            try:
                kb_heads.extend(l for l in io.open(_fp, encoding="utf-8").read().split("\n")
                                if re.match(r"^##\s", l))
            except OSError:
                pass

    # 切节（跳过围栏）
    fence = False; secs = []; start = None
    for i, l in enumerate(body):
        if l.strip().startswith("```"):
            fence = not fence; continue
        if fence: continue
        if re.match(r"^##\s+\S", l):
            if start is not None: secs.append((start, i))
            start = i
    if start is not None: secs.append((start, len(body)))
    pre = body[:secs[0][0]] if secs else body[:]

    kept, sunk = [], []
    # 索引行每节 1 行
    def total(nk, ns):
        return len(pre) + sum(len(body[secs[k][0]:secs[k][1]]) for k in nk) + ns
    keep_idx = list(range(len(secs)))
    while keep_idx and total(keep_idx, len(secs) - len(keep_idx)) > TARGET:
        keep_idx.pop()
    sunk_idx = [k for k in range(len(secs)) if k not in keep_idx]

    new_body = list(pre)
    kb_add = []
    for k in range(len(secs)):
        a, b = secs[k]
        sec = body[a:b]
        if k in keep_idx:
            new_body.extend(sec); continue
        head = sec[0].rstrip()
        title = re.sub(r"^##\s*", "", head)
        # KB 匹配（归一前缀 40 字）
        nt = norm(title)[:40]
        hit = None
        for h in kb_heads:
            if norm(re.sub(r"^##\s*", "", h))[:40] == nt or (nt and nt in norm(re.sub(r"^##\s*", "", h))):
                hit = re.sub(r"^##\s*", "", h); break
        if hit is None:
            kb_add.append(head + "\n" + "\n".join(sec[1:]).strip("\n"))
            kb_heads.append(head)
            hit = title
        new_body.append("## " + balance(hit) + "（全文见 references/knowledge-base.md）")
    # 全文触发词节（description 超限时用）
    d = parse_desc(fm) if fm else None
    desc_new = None
    if d and len(d[2]) > 1024:
        kept_txt = d[2]
        cut = max(kept_txt.rfind("、", 0, 990), kept_txt.rfind("，", 0, 990), kept_txt.rfind("。", 0, 990))
        if cut < 600: cut = 990
        pointer = "。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」"
        desc_new = kept_txt[:cut + 1].rstrip("、，") + pointer
        if not any(l.strip() == "## 触发词与适用场景（全量）" for l in new_body):
            new_body.append("")
            new_body.append("## 触发词与适用场景（全量）")
            new_body.append("")
            new_body.append(kept_txt)
    if fm is not None and d is not None:
        if desc_new:
            fm = fm[:d[0]] + wrap_folded(desc_new) + fm[d[1]:]
    out_text = ("\n".join(fm) + "\n" if fm else "") + "\n".join(new_body).rstrip("\n") + "\n"
    before = text.count("\n") + 1
    after = out_text.count("\n") + 1
    if APPLY:
        if kb_add:
            os.makedirs(kb_dir, exist_ok=True)
            io.open(kb_p, "w", encoding="utf-8", newline="\n").write(
                (kb.rstrip("\n") + "\n\n" + "\n\n".join(kb_add).strip("\n") + "\n") if kb.strip() else "\n\n".join(kb_add) + "\n")
        io.open(p, "w", encoding="utf-8", newline="\n").write(out_text)
    report.append((rel, "OK" if after <= TARGET + 40 else "仍超", before, after, len(sunk_idx), len(kb_add)))

print(("APPLIED" if APPLY else "DRY-RUN"))
print("%-58s %-6s %7s %7s %6s %6s" % ("文件", "状态", "改前行", "改后行", "下沉节", "KB新增"))
for r in report:
    print("%-58s %-6s %7d %7d %6d %6d" % r)
