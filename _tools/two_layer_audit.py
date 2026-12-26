#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""两层索引一致性机检（r1620C 立规 · 挂 pre-commit）
守住一条线：**大文件必须两层索引化，且已拆的必须自洽**。以后任何新文件都得过这一关。

判定：
  HARD FAIL  非白名单 .md 且 >90 KB 且含 ≥2 个 `## ` 节 → 该拆没拆（附现成命令）
  HARD FAIL  已拆主文件（首 40 行有产物标记）但分片目录缺失 / <2 片 / 有空片 / 缺索引表
  WARN       非白名单 .md 且 >90 KB 但只有 ≤1 个节 → 该用 --mode flat（不阻断，防误伤单节档案）

白名单（政策上不拆，理由固定）：
  SKILL.md   技能加载要求整读；sink 机制已把 SKILL.md 定为第一层、KB 为第二层
  MEMORY.md  模块记忆 recall 主入口，只剩索引会丢召回
  envs/ _tools/ .workbuddy/ .research/ .git/  非规则文档域（虚拟环境/工具自身/应用托管/上游资料）
  kb/ *_parts/  已产出的分片目录本身

用法：
  python _tools/two_layer_audit.py            # 全量（人工巡检用，慢）
  python _tools/two_layer_audit.py --staged   # 只查本次暂存的 md + 全库 >90 KB 体检（pre-commit 用）
退出码 1 = 有 HARD 问题，提交会被拦下。
"""
import io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN = 90 * 1024
SKIP_DIRS = {"envs", ".git", ".workbuddy", ".research", "kb", "_tools"}
KEEP_NAMES = {"SKILL.md", "MEMORY.md"}
# 只认产物标记的行首形态，避免正文里提到 marker 的说明文档被误判为已拆主文件
MARK_RE = re.compile(r"^\s*(>\s*\*\*\[kb-split-v\d|<!--\s*kb-split-v\d)", re.M)
# 分片自身带 `<!-- kb-split-v2 · 片 4/4 · 源 ... -->` 头；增量模式扫到分片时不得当成「已拆主文件」
SHARD_MARK_RE = re.compile(r"^\s*<!--\s*kb-split-v\d\s*·\s*片\s*\d+/\d+")


def parts_dir_of(fp):
    base = os.path.splitext(os.path.basename(fp))[0]
    return os.path.join(os.path.dirname(fp), "kb" if base == "knowledge-base" else base + "_parts")


def head_text(fp):
    try:
        with io.open(fp, encoding="utf-8", errors="replace") as f:
            return "\n".join(f.read(4000).split("\n")[:40])
    except OSError:
        return ""


def count_h2(fp, stop=2):
    c = 0
    try:
        with io.open(fp, encoding="utf-8", errors="replace") as f:
            for line in f:
                if re.match(r"^##\s", line):
                    c += 1
                    if c >= stop:
                        return c
    except OSError:
        pass
    return c


def walk_md(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.endswith("_parts")]
        parts = dp.split(os.sep)
        if "_tools" in parts:
            continue
        for f in fn:
            if f.endswith(".md"):
                yield os.path.join(dp, f)


def staged_md():
    """取本次暂存的 md。用 -z + core.quotePath=false，否则中文路径会被转成八进制转义，
    路径校验必然失败、自洽检查会静默失效（2026-12-26 r1620C 实测踩到）。"""
    try:
        r = subprocess.run(["git", "-C", ROOT, "-c", "core.quotePath=false",
                            "diff", "--cached", "--name-only", "-z", "--diff-filter=ACM"],
                           capture_output=True)
        if r.returncode != 0:
            return None
        out = []
        for raw in r.stdout.split(b"\0"):
            if not raw:
                continue
            rel = raw.decode("utf-8", "replace")
            if not rel.endswith(".md"):
                continue
            fp = os.path.join(ROOT, rel.replace("/", os.sep))
            if os.path.isfile(fp):
                out.append(fp)
        return out
    except Exception:
        return None


def check_split_main(fp, rel, hard, okbox):
    pd = parts_dir_of(fp)
    if not os.path.isdir(pd):
        hard.append(f"{rel}: 主文件带两层索引标记，但分片目录缺失 {os.path.basename(pd)}/")
        return
    ps = [x for x in os.listdir(pd) if x.endswith(".md")]
    if len(ps) < 2:
        hard.append(f"{rel}: 已拆但只有 {len(ps)} 片（应 ≥2）")
        return
    empty = [x for x in ps if os.path.getsize(os.path.join(pd, x)) == 0]
    if empty:
        hard.append(f"{rel}: 空分片 {empty[:3]}")
        return
    head = head_text(fp)
    if not any(k in head for k in ("分片索引", "分片指针", "行块索引")):
        hard.append(f"{rel}: 主文件缺索引/指针表（分片无处可查）")
        return
    okbox[0] += 1


def main():
    verbose = "--verbose" in sys.argv
    use_staged = "--staged" in sys.argv
    hard, warn, okbox = [], [], [0]

    # 1) 全库体检：>90 KB 的非白名单 md 必须两层索引化（只需 stat + 少量文件读取，快）
    scanned = 0
    for fp in walk_md(ROOT):
        scanned += 1
        rel = os.path.relpath(fp, ROOT)
        name = os.path.basename(fp)
        if name in KEEP_NAMES:
            continue
        try:
            sz = os.path.getsize(fp)
        except OSError:
            continue
        if sz < MIN:
            continue
        if count_h2(fp) >= 2:
            hard.append(f"{rel}: {sz:,} B 未两层索引化 → python _tools/two_layer_split.py "
                        f"--files \"{os.path.abspath(fp)}\" --apply")
        else:
            warn.append(f"{rel}: {sz:,} B 单节长文未拆 → 可用 --mode flat")

    # 2) 自洽性：已拆主文件（staged 模式只查本次改动的，全量模式全扫）
    if use_staged:
        targets = staged_md()
        if targets is None:                      # 不在 git 仓库里就跑全量
            targets = list(walk_md(ROOT))
    else:
        targets = list(walk_md(ROOT))
    for fp in targets:
        if not os.path.isfile(fp):
            continue
        head = head_text(fp)
        if SHARD_MARK_RE.search(head):
            continue
        if MARK_RE.search(head):
            check_split_main(fp, os.path.relpath(fp, ROOT), hard, okbox)

    print(f"两层索引机检：{'增量' if use_staged else '全量'} · 扫描 {scanned} 个 md · "
          f"已拆自洽 {okbox[0]} 个 · HARD {len(hard)} · WARN {len(warn)}")
    for h in hard:
        print("  [FAIL] " + h)
    for w in (warn if (warn or verbose) else []):
        print("  [WARN] " + w)
    if hard:
        print("\n规则：单文件 >90 KB 且可切节 → 必须两层索引化（主索引/存根 + ≤60 KB 分片）；"
              "见 _toc/07_入库与合规纪律.md")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
