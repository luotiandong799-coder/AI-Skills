#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""两层索引拆分器（大文件治理 · 唯一入口 · r1620B 转正）
把单文件巨型文档按节原子拆成 ≤--partmax 的分片，主文件只留索引/存根，逐行复核零丢失。

为什么要它：一个 9 MB 的 knowledge-base.md 谁也不敢读；拆成「主索引 24 KB + 161 片」后，
查一条 = 读索引(几 KB) + 读一片(≤60 KB)，其余不占上下文。

用法：
  python _tools/two_layer_split.py --scan                    # 只列出该拆未拆的文件（不改）
  python _tools/two_layer_split.py --scan --apply            # 按 auto 模式全批量执行
  python _tools/two_layer_split.py --files "a.md;b.md" --mode auto  # 指定文件（不加 --apply 即 dry-run）
  python _tools/two_layer_split.py --files "x.md" --mode flat      # 无 ## 节的扁平长文，按行块切

模式（auto 自动判断）：
  index  节多且标题不承担寻址（如 knowledge-base.md）→ 主文件 = 原头 + 分片索引表
  stub   节标题带中文序号/被别处按 §号 引用（如研究主线、台账）→ 主文件 = 原头 + 全部节标题存根 + 指针
  flat   连 ## 节都没有的扁平长文 → 按空行边界切成行块，主文件 = 原头 + 行区间索引

不变量：
  1. 节原子：任何 `## ` 节永不被切断（flat 模式按空行边界切）
  2. 零丢失：原文每条非空行必须能在新产物集合中找到，否则拒绝写盘
  3. 幂等：产物首 40 行带 marker，重跑自动跳过
  4. 不划算就不动：拆不出 ≥2 片、或节数 <2（非 flat）一律跳过

落点约定：
  knowledge-base.md → 同目录 kb/001.md…
  其他 a.md        → 同目录 a_parts/001.md…
"""
import argparse, glob, io, os, re, sys

MARK = "kb-split-v4"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_SPLIT = 90 * 1024          # 低于此不考虑拆（拆出来也只有 1 片，纯多一跳）
PARTMAX = 60000
SKIP_DIRS = {"envs", ".git", ".workbuddy", ".research", "_toc", "kb"}
SKIP_NAMES = {"SKILL.md", "MEMORY.md"}   # 整读纪律 / 模块记忆语义，政策上不拆


def blen(s):
    return len(s.encode("utf-8"))


def sections_of(text):
    lines = text.split("\n")
    idx = [i for i, l in enumerate(lines) if re.match(r"^##\s", l)]
    if not idx:
        return lines, []
    return lines[: idx[0]], [[lines[s], lines[s + 1: (idx[k + 1] if k + 1 < len(idx) else len(lines))]]
                             for k, s in enumerate(idx)]


def pack(secs, partmax):
    parts, cur, cur_sz = [], [], 0
    for h, b in secs:
        sz = blen(h + "\n" + "\n".join(b)) + 2
        if cur and cur_sz + sz > partmax:
            parts.append(cur); cur, cur_sz = [], 0
        cur.append([h, b]); cur_sz += sz
    if cur:
        parts.append(cur)
    return parts


def pack_flat(lines, partmax):
    """按空行边界把行块装箱，不切断段落。"""
    blocks, cur = [], []
    for l in lines:
        cur.append(l)
        if not l.strip():
            blocks.append(cur); cur = []
    if cur:
        blocks.append(cur)
    parts, cur, cur_sz = [], [], 0
    for b in blocks:
        sz = blen("\n".join(b)) + 1
        if cur and cur_sz + sz > partmax:
            parts.append(cur); cur, cur_sz = [], 0
        cur.append(b); cur_sz += sz
    if cur:
        parts.append(cur)
    return parts


def out_dir(path):
    base = os.path.splitext(os.path.basename(path))[0]
    return os.path.join(os.path.dirname(path), "kb" if base == "knowledge-base" else base + "_parts")


def pick_mode(path, secs):
    base = os.path.splitext(os.path.basename(path))[0]
    if len(secs) < 2:
        return "flat"
    if base == "knowledge-base":
        return "index"
    numbered = sum(1 for h, _ in secs if re.match(r"^##\s*[一二三四五六七八九十百]+[、.]", h))
    return "stub" if numbered >= 3 else "index"


def build(path, partmax, mode="auto"):
    raw = io.open(path, encoding="utf-8").read()
    if "kb-split-v" in "\n".join(raw.split("\n")[:40]):
        return None
    header, secs = sections_of(raw)
    mode = pick_mode(path, secs) if mode == "auto" else mode
    d, dn = out_dir(path), os.path.basename(out_dir(path))
    rows, files, n = [], [], 0

    if mode == "flat":
        body = raw.split("\n")
        # 头部只留第一段（H1 + 紧邻导语），到第一个空行为止；其余正文全部外置
        hi = 1
        while hi < len(body) and body[hi].strip():
            hi += 1
        header_flat, rest = body[:hi], body[hi:]
        parts = pack_flat(rest, partmax)
        if len(parts) < 2:
            return None
        n = len(parts)
        ln = hi
        for i, part in enumerate(parts, 1):
            start = ln + 1
            ln += len(part)
            name = f"{i:03d}.md"
            txt = f"<!-- {MARK} · 片 {i}/{n} · 源 {os.path.basename(path)} · 行 {start}-{ln} -->\n" + \
                  "\n".join(l for blk in part for l in blk)
            files.append((os.path.join(d, name), txt.rstrip("\n") + "\n"))
            first = next((x for x in (l for blk in part for l in blk) if x.strip()), "")[:46].replace("|", "/")
            rows.append(f"| {i} | `{dn}/{name}` | {start}-{ln} | {blen(txt):,} | {first} |")
        out = list(header_flat)
        while out and not out[-1].strip():
            out.pop()
        out += ["", f"> **[{MARK}] 两层索引改造（flat）**：原 {blen(raw):,} B 无节长文已逐字外置到 `{dn}/` 下 {n} 个行块"
                    f"（每块 ≤{partmax:,} B，按空行边界切，段落不切断）。本文件只保留原头 + 行区间索引。原文字未改、只换路径。",
                "", "## 行块索引", "", "| 片 | 文件 | 行区间 | 字节 | 首行 |", "|---:|---|---:|---:|---|"] + rows + [""]
        return dict(path=path, raw=raw, secs=[], files=files, main="\n".join(out), n=n, mode=mode)

    if len(secs) < 2:
        return None
    parts = pack(secs, partmax)
    if len(parts) < 2:
        return None
    n = len(parts)
    where = {}
    for i, part in enumerate(parts, 1):
        name = f"{i:03d}.md"
        buf = [f"<!-- {MARK} · 片 {i}/{n} · 源 {os.path.basename(path)} -->", ""]
        for h, b in part:
            buf.append(h); buf.extend(b)
            where[h] = (f"{dn}/{name}", blen(h + "\n" + "\n".join(b)))
        body = "\n".join(buf).rstrip("\n") + "\n"
        files.append((os.path.join(d, name), body))
        r = lambda s: re.sub(r"^##\s+", "", s).replace("|", "/")[:46]
        rows.append(f"| {i} | `{dn}/{name}` | {len(part)} | {blen(body):,} | {r(part[0][0])} | {r(part[-1][0])} |")

    out = list(header)
    while out and not out[-1].strip():
        out.pop()
    keep = ("全部节标题 + 分片指针（节号/节名仍可寻址）" if mode == "stub" else "原始说明 + 分片索引")
    out += ["", f"> **[{MARK}] 2026-12-26 两层索引改造**：原有 {len(secs)} 节 / {blen(raw):,} B 正文已**逐字外置**到 `{dn}/` 下 "
                f"{n} 个分片（单片 ≤{partmax:,} B，节不被切断），本文件只保留{keep}。原文字未改、只换路径。",
            ""]
    if mode == "stub":
        out += ["## 分片指针", "", "| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |", "|---:|---|---:|---:|---|---|"] + rows
        out += ["", "---", ""]
        for h, _ in secs:
            rel, b = where[h]
            out += [h, "", f"> 正文已外置（原 {b:,} B）→ `{rel}`", ""]
    else:
        out += ["## 分片索引", "", "| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |", "|---:|---|---:|---:|---|---|"] + rows + [""]
    return dict(path=path, raw=raw, secs=secs, files=files, main="\n".join(out), n=n, mode=mode)


def verify(p):
    pool = set()
    for line in p["main"].split("\n"):
        if line.strip():
            pool.add(line)
    for _, b in p["files"]:
        for line in b.split("\n"):
            if line.strip():
                pool.add(line)
    miss = [l for l in p["raw"].split("\n") if l.strip() and l not in pool]
    hn = 0
    if p["secs"]:
        hn = sum(1 for h, _ in p["secs"] if h in pool)
    return miss, hn


def scan(root, minsz):
    out = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not f.endswith(".md") or f in SKIP_NAMES:
                continue
            fp = os.path.join(dp, f)
            try:
                sz = os.path.getsize(fp)
            except OSError:
                continue
            if sz < minsz:
                continue
            try:
                if "kb-split-v" in "\n".join(io.open(fp, encoding="utf-8", errors="replace").read().split("\n")[:40]):
                    continue
            except OSError:
                continue
            p = build(fp, PARTMAX, "auto")
            if p:
                out.append(p)
    out.sort(key=lambda x: -blen(x["raw"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--files", default=None, help="分号分隔的绝对路径")
    ap.add_argument("--mode", default="auto", choices=["auto", "index", "stub", "flat"])
    ap.add_argument("--partmax", type=int, default=PARTMAX)
    ap.add_argument("--min", type=int, default=MIN_SPLIT)
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    if a.files:
        plans = []
        for f in [x.strip() for x in a.files.split(";") if x.strip()]:
            if not os.path.isfile(f):
                print("跳过（不存在）", f); continue
            p = build(f, a.partmax, a.mode)
            if p:
                plans.append(p)
            else:
                print(f"跳过（已改造/不足 2 片/单节且非 flat）  {f}  {os.path.getsize(f):,} B")
    else:
        plans = scan(a.root, a.min)

    bad = tb = ta = 0
    for p in plans:
        miss, hn = verify(p)
        ok = (not miss) and (hn == len(p["secs"]) if p["secs"] else True)
        tb += blen(p["raw"]); ta += blen(p["main"])
        rel = p["path"].replace(a.root, "").lstrip("\\/")
        print(f"{'OK ' if ok else 'FAIL'} [{p['mode']:5}] {rel}\n     {blen(p['raw']):>10,} B -> 主 {blen(p['main']):,} B + {p['n']} 片 | 未找到行 {len(miss)}")
        if not ok:
            bad += 1
            if miss:
                print("     MISS:", [m[:60] for m in miss[:3]])
            continue
        if a.apply:
            os.makedirs(os.path.dirname(p["files"][0][0]), exist_ok=True)
            for fp, body in p["files"]:
                io.open(fp, "w", encoding="utf-8", newline="\n").write(body)
            io.open(p["path"], "w", encoding="utf-8", newline="\n").write(p["main"])
    print(f"\n共 {len(plans)} 个 · 合计 {tb:,} B -> 主 {ta:,} B"
          f"（降 {(1 - ta / max(tb, 1)) * 100:.1f}%）· FAIL {bad} · "
          f"{'已写盘' if a.apply else 'DRY-RUN（加 --apply 才写盘）'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
