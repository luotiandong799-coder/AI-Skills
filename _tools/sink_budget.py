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
  - 下沉节进 references/knowledge-base.md：按 (完整标题, 正文 sha256) 判重（含 references/kb/*.md 分片池）
  - 若目标 KB 首 40 行带 kb-split-vN marker（两层索引），新节只写入 references/kb/ 新分片并更新索引表/头部计数，不改主索引正文与既有分片
  - 原位索引行：## <确定性短标题>（全文见 references/knowledge-base.md）；完整原始标题+正文保留在 KB/分片
  - 短标题去来源引文尾巴、默认≤48字；全沉完仍超预算时仅确定性收紧短标题上限（不动保护节、不放宽预算）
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
INDEX_TITLE_RE = re.compile(r"^##\s+(.*?)[（(]全文见\s*references/knowledge-base\.md[）)]\s*$")
INDEX_POINTER = "（全文见 references/knowledge-base.md）"
SHORT_TITLE_LIMIT = 48
# 全部可下沉节沉完仍超预算时，按需依次收紧短标题上限（不动空节/索引行/全量触发词节保护）
TITLE_LIMIT_STEPS = (40, 32, 24, 20, 18, 16, 14, 12)
# 长标题的引文/出处/元信息尾巴起点（取最早命中者截断；核心主题与开头 rXXXX 编号保留）
TAIL_RE = re.compile(
    r"（来源|（原文|（出处|·\s*来源|；来源|，来源|来源[:：]"
    r"|（(?:TI|DI|EI|VI|RI|MI|KI|CI|OI|PI|SI|AI|PDI)\s*·"
    r"|（全文见|（正文见|（全文下沉|（正文下沉|全文下沉|正文下沉"
    r"|·\s*全文|；全文|（r\d"
)
TITLE_TRIM = ' \t·；;，,、：:-—-`（("“「『'
LEAD_ID_RE = re.compile(r"^§?r\d+[A-Za-z0-9]*(?:-\d+)?(?:[~～]\d+)?")

def head_title(line):
    return re.sub(r"^##\s*", "", line.rstrip()).strip()

def is_index_heading(line):
    return bool(INDEX_LINE_RE.match(line.rstrip()))

def index_title(line):
    m = INDEX_TITLE_RE.match(line.rstrip())
    return m.group(1).strip() if m else None

def short_title(title, limit=None):
    """确定性短标题：截掉来源引文/元信息尾巴，必要时在自然边界截断到 limit 字符内；开头 rXXXX 完整保留。"""
    if limit is None:
        limit = SHORT_TITLE_LIMIT
    t = title.strip()
    lead_m = LEAD_ID_RE.match(t)
    lead = lead_m.group(0) if lead_m else ""
    m = TAIL_RE.search(t, len(lead))
    if m and m.start() > 0:
        cut = t[:m.start()].rstrip(TITLE_TRIM)
        if len(cut) >= 4:
            t = cut
    if lead and not t.startswith(lead):
        t = lead
    if len(balance(t)) <= limit:
        res = balance(t)
        return res if res.strip() else balance(t[:limit]).strip()
    head = t[:limit]
    best = -1
    min_b = max(limit * 2 // 3, 8)
    for i, ch in enumerate(head):
        if ch in "：；，、。！？ " and i >= min_b and i > len(lead):
            best = i
    if best > 0:
        head = head[:best]
    head = head.rstrip(TITLE_TRIM)
    if lead and not head.startswith(lead):
        head = lead
    if len(head.strip()) < 4 and not lead:
        head = t[:limit].rstrip(TITLE_TRIM)
    res = balance(head)
    min_len = len(lead) if lead else 1
    while len(res) > limit and len(head) > min_len:
        head = head[:-1].rstrip(TITLE_TRIM)
        if lead and not head.startswith(lead):
            head = lead
        res = balance(head)
    if not res.strip():
        res = balance(t[:limit]).strip()
        while len(res) > limit and len(res) > 1:
            res = balance(res[:-1]).strip()
    return res

def _fit_balanced_with_suffix(base, suffix, limit, lead):
    soft = max(limit, (len(lead) + len(suffix)) if lead else limit)
    max_prefix = max(soft - len(suffix), len(lead), 0)
    stem = base[:max_prefix].rstrip(TITLE_TRIM)
    if lead and not stem.startswith(lead):
        stem = lead
    min_len = len(lead) if lead else 0
    while len(stem) > min_len:
        cand = balance(stem) + suffix
        if len(cand) <= soft:
            return cand
        stem = stem[:-1].rstrip(TITLE_TRIM)
        if lead and not stem.startswith(lead):
            stem = lead
    return balance(stem) + suffix

def dedupe_short(base, full_title, used, limit=None):
    """同文件短标题唯一：碰撞时用完整原标题的 sha1 确定性后缀（总长仍 ≤ limit）。"""
    if limit is None:
        limit = SHORT_TITLE_LIMIT
    base = balance(base)
    cand = base
    if cand not in used:
        used.add(cand)
        return cand
    lead_m = LEAD_ID_RE.match(base)
    lead = lead_m.group(0) if lead_m else ""
    h = hashlib.sha1(full_title.encode("utf-8")).hexdigest()[:6]
    n = 1
    while True:
        suffix = " #" + h + ("" if n == 1 else "-%d" % n)
        cand = _fit_balanced_with_suffix(base, suffix, limit, lead)
        if cand not in used:
            used.add(cand)
            return cand
        n += 1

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

KB_PARTMAX = 60000
KB_MARK_RE = re.compile(r"kb-split-v(\d+)")

def is_split_kb(text):
    """主 knowledge-base.md 是否已是 kb-split-vN 两层索引。"""
    return bool(KB_MARK_RE.search("\n".join(text.split("\n")[:40])))

def _blen(s):
    return len(s.encode("utf-8"))

def _kb_row_title(head):
    return re.sub(r"^##\s+", "", head).replace("|", "/")[:46]

def split_kb_append(kb_text, kb_parts_dir, sections):
    """把新下沉节追加到已拆分的两层 KB：只写新分片 + 更新主索引，不改既有分片。

    sections 为完整节文本（`## 标题\n正文`）；按节原子装箱，每片尽量 ≤KB_PARTMAX。
    返回 (new_main_text, [(shard_path, shard_text), ...])，不落盘。
    """
    secs = [s.strip("\n") for s in sections if s.strip()]
    if not secs:
        return kb_text, []
    head_text = "\n".join(kb_text.split("\n")[:40])
    m = KB_MARK_RE.search(head_text)
    ver = "kb-split-v" + (m.group(1) if m else "4")
    existing = sorted(glob.glob(os.path.join(kb_parts_dir, "*.md")))
    used_nums = sorted(int(os.path.splitext(os.path.basename(fp))[0])
                       for fp in existing if os.path.splitext(os.path.basename(fp))[0].isdigit())
    next_num = (max(used_nums) + 1) if used_nums else 1
    while os.path.exists(os.path.join(kb_parts_dir, "%03d.md" % next_num)):
        next_num += 1
    # 留 256 B 给分片 marker，保证正常节装箱后严格 ≤ KB_PARTMAX
    budget = KB_PARTMAX - 256
    groups, cur, cur_sz = [], [], 0
    for sec in secs:
        sz = _blen(sec) + (2 if cur else 0)
        if cur and cur_sz + sz > budget:
            groups.append(cur); cur, cur_sz = [], 0; sz = _blen(sec)
        cur.append(sec); cur_sz += sz
    if cur:
        groups.append(cur)
    new_M = len(used_nums) + len(groups)
    max_idx = next_num + len(groups) - 1
    total_mark = max(new_M, max_idx)
    files, rows = [], []
    for j, group in enumerate(groups):
        idx = next_num + j
        name = "%03d.md" % idx
        body = "\n\n".join(group).strip("\n") + "\n"
        txt = "<!-- %s · 片 %d/%d · 源 knowledge-base.md -->\n\n%s" % (ver, idx, total_mark, body)
        fp = os.path.join(kb_parts_dir, name)
        files.append((fp, txt))
        first_h = group[0].split("\n", 1)[0]
        last_h = group[-1].split("\n", 1)[0]
        rows.append("| %d | `kb/%s` | %d | %s | %s | %s |" % (
            idx, name, len(group), format(_blen(txt), ","),
            _kb_row_title(first_h), _kb_row_title(last_h)))

    lines = kb_text.rstrip("\n").split("\n")
    added_bytes = sum(_blen(s) + 2 for s in secs)
    # 更新首 40 行 marker 的节数 / 正文字节 / 分片数
    for i in range(min(40, len(lines))):
        if KB_MARK_RE.search(lines[i]):
            l = lines[i]
            mc = re.search(r"(原有\s*)([\d,]+)(\s*节\s*/\s*)([\d,]+)(\s*B)", l)
            if mc:
                old_n = int(mc.group(2).replace(",", ""))
                old_b = int(mc.group(4).replace(",", ""))
                new_n, new_b = old_n + len(secs), old_b + added_bytes
                ns = format(new_n, ",") if "," in mc.group(2) else str(new_n)
                bs = format(new_b, ",") if "," in mc.group(4) else str(new_b)
                l = l[:mc.start()] + mc.group(1) + ns + mc.group(3) + bs + mc.group(5) + l[mc.end():]
            l = re.sub(r"(下\s*)(\d+)(\s*个分片)",
                       lambda mm: mm.group(1) + str(new_M) + mm.group(3), l, count=1)
            lines[i] = l
            break
    # 在 分片索引/分片指针 表格末尾追加新行（保留表后指针/正文节原样）
    hdr_i = None
    for i, l in enumerate(lines):
        if re.match(r"^##\s+(?:分片索引|分片指针)\s*$", l):
            for j in range(i + 1, min(len(lines), i + 10)):
                if re.match(r"^\|\s*片\s*\|\s*文件\s*\|", lines[j]):
                    hdr_i = j
                    break
            if hdr_i is not None:
                break
    if hdr_i is None:
        lines += ["", "## 分片索引", "",
                  "| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |",
                  "|---:|---|---:|---:|---|---|"] + rows
    else:
        j = hdr_i + 1
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            j += 1
        lines[j:j] = rows
    return "\n".join(lines).rstrip("\n") + "\n", files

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
skipped_report = []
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
    kb_pairs = set()
    for _txt in kb_texts:
        _ls = _txt.split("\n")
        for _a, _b in split_sections(_ls):
            kb_heads.append(_ls[_a].rstrip())
            _t = head_title(_ls[_a])
            _content = "\n".join(_ls[_a + 1:_b]).strip("\n")
            kb_pairs.add((_t, hashlib.sha256(_content.encode("utf-8")).hexdigest()))
    kb_title_exact = {head_title(h) for h in kb_heads}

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

    # 既有长索引行：仅当完整原标题精确存在于 KB 标题池（主 KB 或分片）时才缩短；否则原样保留并报告
    for k, meta in enumerate(sec_meta):
        meta["idx_title"] = index_title(meta["head"]) if meta["is_idx"] else None

    # 全文件（含代码围栏内）H2 标题池：短标题不得与任何既有 H2 重名
    h2_reserved = set()
    fence_h2 = set()
    fence = False
    for l in text.split("\n"):
        if l.strip().startswith("```"):
            fence = not fence
            continue
        if re.match(r"^##\s+\S", l):
            ht = head_title(l)
            h2_reserved.add(ht)
            it = index_title(l)
            if it is not None:
                h2_reserved.add(it)
                if fence:
                    fence_h2.add(it)
            if fence:
                fence_h2.add(ht)
    h2_reserved.add(head_title(FULLSEC_HEAD))

    def is_batch_or_note_title(t):
        return (t.startswith("下沉批次") or "KB-only" in t
                or "全文已下沉" in t or "正文已下沉" in t or "原文已下沉" in t)

    def build_comp(limit):
        comp = {}
        skipped = []
        reserved = set(h2_reserved)
        for k, meta in enumerate(sec_meta):
            t = meta.get("idx_title")
            if t is None:
                continue
            cand = short_title(t, limit)
            if cand == t:
                continue
            if not is_batch_or_note_title(t) and t in kb_title_exact:
                s = dedupe_short(cand, t, reserved, limit)
                comp[k] = "## " + s + INDEX_POINTER
            else:
                skipped.append(t)
        return comp, skipped

    def compute_sunk(keep_set, collect=False, limit=None):
        if limit is None:
            limit = SHORT_TITLE_LIMIT
        local_pairs = set()
        index_map = {}
        kb_add = []
        used = set(fence_h2)
        used.add(head_title(FULLSEC_HEAD))
        for k in range(len(secs)):
            meta = sec_meta[k]
            if meta["protected"]:
                if k in comp_line:
                    used.add(index_title(comp_line[k]) or meta["title"])
                else:
                    used.add(meta.get("idx_title") or meta["title"])
            elif k in keep_set:
                used.add(meta["title"])
        for k in range(len(secs)):
            meta = sec_meta[k]
            if meta["protected"] or k in keep_set:
                continue
            title = meta["title"]
            if collect:
                content = "\n".join(body[secs[k][0] + 1:secs[k][1]]).strip("\n")
                if content.strip() and not meta["is_idx"]:
                    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
                    pair = (title, digest)
                    if pair not in kb_pairs and pair not in local_pairs:
                        kb_add.append(meta["head"] + "\n" + content)
                        local_pairs.add(pair)
            s = dedupe_short(short_title(title, limit), title, used, limit)
            index_map[k] = "## " + s + INDEX_POINTER
        return index_map, kb_add

    # 投影 = 真实输出（frontmatter + 前言 + 保留节 + 每下沉节 1 索引行 + 全量触发词节）
    def project(keep_set, index_map):
        nb = list(pre)
        for k in range(len(secs)):
            if sec_meta[k]["protected"]:
                if k in comp_line:
                    nb.append(comp_line[k])
                    nb.extend(body[secs[k][0] + 1:secs[k][1]])
                else:
                    nb.extend(body[secs[k][0]:secs[k][1]])
            elif k in keep_set:
                nb.extend(body[secs[k][0]:secs[k][1]])
            else:
                nb.append(index_map[k])
        nb.extend(fullsec)
        ot = ("\n".join(fm_final) + "\n" if fm_final else "") + "\n".join(nb).rstrip("\n") + "\n"
        return nb, ot

    def over_budget(txt):
        return txt.count("\n") + 1 > TARGET or len(txt.encode("utf-8")) > BYTE_TARGET

    keep_set = {k for k in range(len(secs)) if not sec_meta[k]["protected"]}
    own_map = {k: "## " + balance(sec_meta[k]["title"]) + "（全文见 references/knowledge-base.md）"
               for k in keep_set}
    cur_limit = SHORT_TITLE_LIMIT
    comp_line, skipped_idx = build_comp(cur_limit)
    new_body, out_text = project(keep_set, own_map)
    while keep_set and over_budget(out_text):
        keep_set.discard(max(keep_set))
        index_map, _ = compute_sunk(keep_set, limit=cur_limit)
        new_body, out_text = project(keep_set, index_map)
    # 全部可下沉节已沉完仍超：不动保护节、不放宽预算，仅确定性收紧短标题上限
    if over_budget(out_text):
        for lim in TITLE_LIMIT_STEPS:
            if lim >= cur_limit:
                continue
            cur_limit = lim
            comp_line, skipped_idx = build_comp(cur_limit)
            index_map, _ = compute_sunk(keep_set, limit=cur_limit)
            new_body, out_text = project(keep_set, index_map)
            if not over_budget(out_text):
                break
    index_map, kb_add = compute_sunk(keep_set, collect=True, limit=cur_limit)
    new_body, out_text = project(keep_set, index_map)
    sunk_idx = [k for k in range(len(secs)) if not sec_meta[k]["protected"] and k not in keep_set]
    before = text.count("\n") + 1
    after = out_text.count("\n") + 1
    after_bytes = len(out_text.encode("utf-8"))
    if APPLY:
        if kb_add:
            os.makedirs(kb_dir, exist_ok=True)
            if is_split_kb(kb):
                new_kb, new_shards = split_kb_append(kb, kb_parts_dir, kb_add)
                os.makedirs(kb_parts_dir, exist_ok=True)
                for _sfp, _stxt in new_shards:
                    io.open(_sfp, "w", encoding="utf-8", newline="\n").write(_stxt)
                io.open(kb_p, "w", encoding="utf-8", newline="\n").write(new_kb)
            else:
                io.open(kb_p, "w", encoding="utf-8", newline="\n").write(
                    (kb.rstrip("\n") + "\n\n" + "\n\n".join(kb_add).strip("\n") + "\n") if kb.strip() else "\n\n".join(kb_add) + "\n")
        io.open(p, "w", encoding="utf-8", newline="\n").write(out_text)
    report.append((rel, "OK" if (after <= TARGET and after_bytes <= BYTE_TARGET) else "仍超", before, after, len(sunk_idx), len(kb_add)))
    for t in skipped_idx:
        skipped_report.append((rel, t))

print(("APPLIED" if APPLY else "DRY-RUN"))
print("%-58s %-6s %7s %7s %6s %6s" % ("文件", "状态", "改前行", "改后行", "下沉节", "KB新增"))
for r in report:
    print("%-58s %-6s %7d %7d %6d %6d" % r)
if skipped_report:
    print("")
    print("跳过未压缩的既有长索引行（完整原标题不在 KB/分片标题池，保持原样）: %d 行" % len(skipped_report))
    for rel, t in skipped_report:
        print("  %s | %s" % (rel, t[:100] + ("…" if len(t) > 100 else "")))
