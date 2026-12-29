#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""批量索引下沉：对「小节数量本身超过行数预算」的文件，把连续下沉节合并成批量索引行。
用法：python batch_sink.py --files "rel,rel" [--apply] [--per 40] [--target 470]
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
APPLY = "--apply" in sys.argv
PER = int(sys.argv[sys.argv.index("--per") + 1]) if "--per" in sys.argv else 40
TARGET = int(sys.argv[sys.argv.index("--target") + 1]) if "--target" in sys.argv else 470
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

for rel in files:
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    text = io.open(p, encoding="utf-8").read()
    lines = text.split("\n")
    # frontmatter
    fi = 0
    if lines and lines[0].strip() == "---":
        fi = next(i for i in range(1, len(lines)) if lines[i].strip() == "---") + 1
    fm, body = lines[:fi], lines[fi:]
    kb_p = os.path.join(os.path.dirname(p), "references", "knowledge-base.md")
    kb = io.open(kb_p, encoding="utf-8").read() if os.path.isfile(kb_p) else ""
    kb_heads = set(l.strip() for l in kb.split("\n") if re.match(r"^##\s", l))
    # [r1620B-fix] 两层索引改造后，老节正文已搬到 references/kb/*.md，主文件只剩分片索引。
    # 去重集必须把分片里的节标题一并纳入，否则同一节会被重复下沉一份。分片是 append-only 归档，只读标题不读正文。
    kb_parts_dir = os.path.join(os.path.dirname(p), "references", "kb")
    if os.path.isdir(kb_parts_dir):
        for _fp in sorted(glob.glob(os.path.join(kb_parts_dir, "*.md"))):
            try:
                kb_heads |= set(l.strip() for l in io.open(_fp, encoding="utf-8").read().split("\n")
                                if re.match(r"^##\s", l))
            except OSError:
                pass

    fence = False; secs = []; start = None
    for i, l in enumerate(body):
        if l.strip().startswith("```"):
            fence = not fence; continue
        if fence: continue
        if re.match(r"^##\s+\S", l):
            if start is not None: secs.append((start, i))
            start = i
    if start is not None: secs.append((start, len(body)))
    if not secs:
        print(rel, "无二级节"); continue
    pre = body[:secs[0][0]]

    # 保留头部节直到「保留行 + 批量索引行」<= TARGET
    n = len(secs)
    def total(keep):
        sunk = n - keep
        b = (sunk + PER - 1) // PER
        return len(pre) + sum(len(body[secs[k][0]:secs[k][1]]) for k in range(keep)) + b
    keep = n
    while keep > 0 and total(keep) > TARGET:
        keep -= 1
    kept_secs = secs[:keep]
    sunk_secs = secs[keep:]

    new_body = list(pre)
    for a, b2 in kept_secs:
        new_body.extend(body[a:b2])
    kb_add = []
    for gi in range(0, len(sunk_secs), PER):
        chunk = sunk_secs[gi:gi + PER]
        first_t = re.sub(r"^##\s*", "", body[chunk[0][0]].strip())[:40]
        last_t = re.sub(r"^##\s*", "", body[chunk[-1][0]].strip())[:40]
        for a, b2 in chunk:
            head = body[a].rstrip()
            if head not in kb_heads:
                kb_add.append(head + "\n" + "\n".join(body[a + 1:b2]).strip("\n"))
                kb_heads.add(head)
        new_body.append(balance("## 下沉批次 %d（%s … %s，共 %d 节，KB-only）（全文见 references/knowledge-base.md）"
                                % (gi // PER + 1, first_t, last_t, len(chunk))))
    out = "\n".join(fm + new_body).rstrip("\n") + "\n"
    before = len(lines)
    if APPLY:
        if kb_add:
            io.open(kb_p, "w", encoding="utf-8", newline="\n").write(kb.rstrip("\n") + "\n\n" + "\n\n".join(kb_add) + "\n")
        io.open(p, "w", encoding="utf-8", newline="\n").write(out)
    print("%-52s %6d -> %5d  保留 %d 节 / 下沉 %d 节 / 批量索引 %d 行 / KB新增 %d"
          % (rel, before, out.count("\n") + 1, len(kept_secs), len(sunk_secs), (len(sunk_secs) + PER - 1) // PER, len(kb_add)))
