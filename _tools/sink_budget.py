#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""机械下沉器：把超预算 SKILL.md 压到 ≤470 行且 UTF-8 ≤22000 字节，内容零丢失（整段搬进本技能 KB，原位留索引行）。
不做任何内容判断；只按行切分。可重复执行（幂等）。

用法：
    python sink_budget.py --files "a/SKILL.md,b/SKILL.md"            # dry-run
    python sink_budget.py --files "..." --apply                      # 写回
规则：
  - 以 ^## （二级标题、跳过代码围栏）切节；首个 ## 之前的前言永远保留
  - 从尾部往前整节下沉，直到 总行数 ≤ TARGET(470) 且 UTF-8 字节 ≤ BYTE_TARGET(22000)
    （投影按真实输出计算：frontmatter + 保留节 + 每个下沉节一行索引；零保留节仍超则保留最小结果）
  - 下沉节进 references/knowledge-base.md：若 KB 已有同标题（按前 40 字归一匹配）则不重复追加
  - 原位索引行：## <KB 完整标题>（原文已下沉 references/knowledge-base.md）  —— 括号/书名号自动配平
  - description >320（AFSS v1.0 硬限 DESC_LIMIT）：截到 ≤(320-指向句长) 的顿号/逗号/句号边界 + 指向句，
    折行后 yaml.safe_load 解析长度 ≤320；全文另存正文末节「触发词与适用场景（全量）」
"""
import glob, hashlib, io, os, re, sys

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
BYTE_TARGET = 22000
DESC_LIMIT = 320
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

POINTER = "。全量触发词、适用与不适用边界见正文末节「触发词与适用场景（全量）」"
OLD_POINTER = "。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」"
FULLSEC_HEAD = "## 触发词与适用场景（全量）"
INDEX_LINE_RE = re.compile(r"^##\s+.*[（(]全文见\s*references/knowledge-base\.md[）)]\s*$")

def head_title(line):
    return re.sub(r"^##\s*", "", line.rstrip()).strip()

def is_index_heading(line):
    return bool(INDEX_LINE_RE.match(line.rstrip()))

def split_sections(lines):
    """按 ^## 切节（跳过代码围栏），返回 [(start, end_excl), ...]。"""
    fence = False; secs = []; start = None
    for i, l in enumerate(lines):
        if l.strip().startswith("```"):
            fence = not fence; continue
        if fence: continue
        if re.match(r"^##\s+\S", l):
            if start is not None: secs.append((start, i))
            start = i
    if start is not None: secs.append((start, len(lines)))
    return secs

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
    """单行折叠块：避免 YAML 折叠在指向句/条款内插入空格导致解析后不连续。"""
    return ["description: >-", "  " + text.replace("\n", " ").strip()]

def folded_len(fm_lines):
    """折行 YAML 经 safe_load 解析后的 description 字符数（折叠换行→空格）。"""
    import yaml as _y
    fm = _y.safe_load("\n".join(fm_lines)) or {}
    return len(str(fm.get("description") or ""))

def shrink_desc(txt, limit):
    """保留真实适用/不适用条款并截断 + 负边界指向句，解析后 ≤limit 且指向句连续不重复。返回 (desc_new, fm_lines)。"""
    t = txt
    if OLD_POINTER in t:
        t = t.replace(OLD_POINTER, POINTER)
    has_pointer = POINTER in t
    prefix = t.split(POINTER)[0] if has_pointer else t

    clause_re = re.compile(r"不适用[：:]|(?<!不)适用[：:]")
    marks = list(clause_re.finditer(prefix))
    clauses = []
    for i, m in enumerate(marks):
        seg_end = marks[i + 1].start() if i + 1 < len(marks) else len(prefix)
        dot = prefix.find("。", m.end(), seg_end)
        end = dot + 1 if dot != -1 else seg_end
        raw = prefix[m.start():end].strip()
        marker = m.group(0)
        content = raw[len(marker):].strip()
        if content.endswith("。"):
            content = content[:-1]
        if content or raw:
            clauses.append((marker, content))

    def cut_prefix(s, maxlen):
        if maxlen <= 0 or not s:
            return ""
        if len(s) <= maxlen:
            return s
        cut = max(s.rfind("、", 0, maxlen), s.rfind("，", 0, maxlen),
                  s.rfind("。", 0, maxlen), s.rfind("；", 0, maxlen), s.rfind(";", 0, maxlen))
        seg = s[:cut + 1] if cut >= 0 else s[:maxlen]
        return seg.rstrip("、，；;")

    def build(budget):
        if clauses and budget > 0:
            # 先保障真实条款键名与语义，再分配能力摘要余量
            total_clause = sum(len(mk) + len(ct) + 1 for mk, ct in clauses)
            clause_parts = []
            if total_clause <= budget:
                for mk, ct in clauses:
                    clause_parts.append(mk + ct + "。")
                clauses_len = total_clause
            else:
                overhead = sum(len(mk) + 1 for mk, _ in clauses)
                avail = max(budget - overhead, 0)
                share, rem = divmod(avail, len(clauses))
                clauses_len = 0
                for idx, (mk, ct) in enumerate(clauses):
                    lim = share + (rem if idx == 0 else 0)
                    piece = cut_prefix(ct, lim).rstrip("。")
                    part = mk + piece + "。"
                    clauses_len += len(part)
                    clause_parts.append(part)
            cap_budget = budget - clauses_len
            cap_src = prefix[:marks[0].start()]
            cap = ""
            if cap_budget >= 2 and cap_src.strip():
                cap = cut_prefix(cap_src, cap_budget - 1).rstrip()
                if cap and not cap.endswith(("。", "！", "？", "；", ".", ";")):
                    cap += "。"
            core = cap + "".join(clause_parts)
        else:
            core = prefix if (has_pointer and len(prefix) <= budget) else cut_prefix(prefix, budget)
        core = core.rstrip()
        if core.endswith("。"):
            core = core[:-1]
        return (core + POINTER) if core else POINTER.lstrip("。")

    budget = limit - len(POINTER)
    desc_new = build(budget)
    fml = wrap_folded(desc_new)
    while folded_len(fml) > limit and budget > 0:
        budget -= 8
        desc_new = build(budget)
        fml = wrap_folded(desc_new)
    return desc_new, fml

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
    # [r1620B-fix] 两层索引改造后，老节正文已搬到 references/kb/*.md，主文件只剩分片索引。
    # 去重集必须把分片里的节标题一并纳入，否则同一节会被重复下沉一份。分片是 append-only 归档，只读标题不读正文。
    kb_texts = [kb]
    kb_parts_dir = os.path.join(kb_dir, "kb")
    if os.path.isdir(kb_parts_dir):
        for _fp in sorted(glob.glob(os.path.join(kb_parts_dir, "*.md"))):
            try:
                _txt = io.open(_fp, encoding="utf-8").read()
                kb_texts.append(_txt)
            except OSError:
                pass
    # 标题池与正文摘要口径一致：一律经 split_sections 跳代码围栏取真实节标题
    kb_heads = []
    for _txt in kb_texts:
        _ls = _txt.split("\n")
        for _a, _b in split_sections(_ls):
            kb_heads.append(_ls[_a].rstrip())

    # 切节（跳过围栏）
    secs = split_sections(body)
    pre = body[:secs[0][0]] if secs else body[:]

    # description 处理先于下沉循环：投影必须包含最终 frontmatter 与全量触发词节
    d = parse_desc(fm) if fm else None
    fm_final = fm
    fullsec = []
    if d and len(d[2]) > DESC_LIMIT:
        kept_txt = d[2]
        desc_new, desc_fm = shrink_desc(kept_txt, DESC_LIMIT)
        fm_final = fm[:d[0]] + desc_fm + fm[d[1]:]
        if not any(l.strip() == FULLSEC_HEAD for l in body):
            fullsec = ["", FULLSEC_HEAD, "", kept_txt]

    # 节元数据：已有索引行 / 空正文节 / 全量触发词末节不可下沉，保证仍超场景二次 --apply 幂等
    sec_meta = []
    for k, (a, b) in enumerate(secs):
        sec = body[a:b]
        head = sec[0].rstrip()
        title = head_title(head)
        is_idx = is_index_heading(head)
        is_empty = not any(l.strip() for l in sec[1:])
        sec_meta.append({"head": head, "title": title, "key": norm(title)[:40],
                         "is_idx": is_idx, "is_empty": is_empty,
                         "protected": is_idx or is_empty or head.strip() == FULLSEC_HEAD})

    # KB 去重池只含真实 KB 标题（含分片）及本轮已下沉节，绝不含保留节
    kb_map = {}
    for h in kb_heads:
        t = head_title(h)
        key = norm(t)[:40]
        if key and key not in kb_map:
            kb_map[key] = t
    kb_bodies = {}
    for _txt in kb_texts:
        _ls = _txt.split("\n")
        for _a, _b in split_sections(_ls):
            _t = head_title(_ls[_a])
            _key = norm(_t)[:40]
            if not _key:
                continue
            _content = "\n".join(_ls[_a + 1:_b]).strip("\n")
            kb_bodies.setdefault(_key, set()).add(hashlib.sha256(_content.encode("utf-8")).hexdigest())

    def compute_sunk(keep_set, collect=False):
        local = {}
        local_bodies = {}
        index_map = {}
        kb_add = []
        for k in range(len(secs)):
            meta = sec_meta[k]
            if meta["protected"] or k in keep_set:
                continue
            title = meta["title"]
            nt = meta["key"]
            hit = local.get(nt) if nt else None
            if hit is None and nt:
                hit = kb_map.get(nt)
            if hit is None:
                if nt:
                    local[nt] = title
                hit = title
            if collect:
                content = "\n".join(body[secs[k][0] + 1:secs[k][1]]).strip("\n")
                if content.strip() and not meta["is_idx"]:
                    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
                    seen = bool(nt and (digest in kb_bodies.get(nt, ()) or digest in local_bodies.get(nt, ())))
                    if not seen:
                        kb_add.append(meta["head"] + "\n" + content)
                        if nt:
                            local_bodies.setdefault(nt, set()).add(digest)
            index_map[k] = "## " + balance(hit) + "（全文见 references/knowledge-base.md）"
        return index_map, kb_add

    # 投影 = 真实输出（frontmatter + 前言 + 保留节 + 每下沉节 1 索引行 + 全量触发词节）
    def project(keep_set, index_map):
        nb = list(pre)
        for k in range(len(secs)):
            if sec_meta[k]["protected"] or k in keep_set:
                nb.extend(body[secs[k][0]:secs[k][1]])
            else:
                nb.append(index_map[k])
        nb.extend(fullsec)
        ot = ("\n".join(fm_final) + "\n" if fm_final else "") + "\n".join(nb).rstrip("\n") + "\n"
        return nb, ot

    keep_set = {k for k in range(len(secs)) if not sec_meta[k]["protected"]}
    own_map = {k: "## " + balance(sec_meta[k]["title"]) + "（全文见 references/knowledge-base.md）"
               for k in keep_set}
    new_body, out_text = project(keep_set, own_map)
    while keep_set and (out_text.count("\n") + 1 > TARGET or len(out_text.encode("utf-8")) > BYTE_TARGET):
        keep_set.discard(max(keep_set))
        index_map, _ = compute_sunk(keep_set)
        new_body, out_text = project(keep_set, index_map)
    index_map, kb_add = compute_sunk(keep_set, collect=True)
    new_body, out_text = project(keep_set, index_map)
    sunk_idx = [k for k in range(len(secs)) if not sec_meta[k]["protected"] and k not in keep_set]
    before = text.count("\n") + 1
    after = out_text.count("\n") + 1
    after_bytes = len(out_text.encode("utf-8"))
    if APPLY:
        if kb_add:
            os.makedirs(kb_dir, exist_ok=True)
            io.open(kb_p, "w", encoding="utf-8", newline="\n").write(
                (kb.rstrip("\n") + "\n\n" + "\n\n".join(kb_add).strip("\n") + "\n") if kb.strip() else "\n\n".join(kb_add) + "\n")
        io.open(p, "w", encoding="utf-8", newline="\n").write(out_text)
    report.append((rel, "OK" if (after <= TARGET and after_bytes <= BYTE_TARGET) else "仍超", before, after, len(sunk_idx), len(kb_add)))

print(("APPLIED" if APPLY else "DRY-RUN"))
print("%-58s %-6s %7s %7s %6s %6s" % ("文件", "状态", "改前行", "改后行", "下沉节", "KB新增"))
for r in report:
    print("%-58s %-6s %7d %7d %6d %6d" % r)
