#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""中文学术论文 AI 味与 AIGC 风格指纹量化检测脚本（v2.1）。

核心能力：
1. 支持 .txt / .md / .docx / .tex（自动跳过代码块、表格、公式与参考文献）
2. 全局指标：句长突发性 CV、短句/超长句占比、逗句比（，/。）、长定语“的”链、
   连续冒号清单体、段首句式重复度、连续段落长度对称性、段内嵌套编号、
   10 类 AI 风格指纹命中明细（含成对转折/否定收束）
3. 学术语体与“防降重过度”门禁：口语化/网络词/情绪词零容忍、单段全角破折号
   （——）密度上限（≤1 个/段）、防过度拆句电报体（逗句比 ≥1.25）
4. 段落级高危热力定位（--top N）：对每个正文段落独立打分并给出标红/语体告警原因
5. 改写前后对比与保真/语体门禁审计（--diff-check OLD NEW）：
   并列输出改写前后指标变化，核对数字/年份/阈值与引用编号是否丢失，并验收语体门禁

用法：
    python ai_flavor_audit.py <file> [--top 5] [--include-refs] [--json]
    python ai_flavor_audit.py --diff-check <old_file> <new_file> [--include-refs]
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# 10 类中文学术 AI 味指纹词库/正则
PATTERNS: dict[str, list[str]] = {
    "1_分类排比与等长枚举": [
        r"第一类是",
        r"第二类是",
        r"第三类是",
        r"第四类是",
        r"一是[^。；]{4,}二是[^。；]{4,}三是",
        r"存在以下[三四五六]方面不足",
        r"存在[三四五六]方面不足",
    ],
    "2_总分总机械过渡词": [
        r"总体来看",
        r"综上所述",
        r"综合国内外[^，。；]{0,16}现状",
        r"针对上述[^，。；]{0,10}(?:短板|不足|问题)",
        r"由此可见",
        r"值得注意的是",
        r"不可否认",
    ],
    "3_口号大词与通稿腔": [
        r"打通为完整应用",
        r"工程化落地",
        r"可复现的工程参考",
        r"填补了[^，。；]{0,16}空白",
        r"赋能",
        r"工程范式",
        r"全链路",
        r"全流程",
        r"全海域",
        r"全生命周期",
        r"生态闭环",
        r"底座",
        r"抓手",
    ],
    "4_自我评价与表决心收尾": [
        r"具有明确的现实需求与工程实践价值",
        r"具有重要的理论意义与(?:现实|实践|应用)价值",
        r"完整客观报告",
        r"客观报告",
        r"客观评估",
        r"不夸大[^，。；]{0,10}",
        r"充分(?:证明|验证)了",
        r"取得了令人满意的",
    ],
    "5_工整对仗句式": [
        r"在工程实现上[^。]+在应用实践上",
        r"既为[^。；]+也(?:可)?为",
        r"一方面[^。]+另一方面",
        r"不仅[^。；]{2,30}而且",
    ],
    "6_破折号多连流程链": [
        r"(?:[\u4e00-\u9fffA-Za-z]{2,14}—){3,}[\u4e00-\u9fffA-Za-z]{2,14}",
    ],
    "7_高频AI过渡副词": [
        r"与此同时",
        r"此外，",
        r"然而，",
        r"显著(?:优于|提升|提高|降低)",
        r"有效(?:解决|提升|避免|控制)",
    ],
    "8_空动词与名物化堆砌": [
        r"进行了[^，。；]{1,14}的(?:构建|设计|实现|分析|验证|评估|研究|探索|优化)",
        r"开展了[^，。；]{1,14}的(?:研究|分析|验证|评估|实验|工作|探索)",
        r"实现了[^，。；]{1,12}的(?:有效)?(?:提升|提高|优化|突破|改善)",
        r"提供了(?:有力|重要|坚实|有效|可靠)?(?:的)?(?:支撑|保障|依据|支持)",
        r"构建了[^，。；]{1,14}的(?:完整|综合)?(?:体系|框架|机制|链条)",
    ],
    "9_模糊对冲与虚饰词": [
        r"在一定程度上",
        r"在某种程度上",
        r"相对而言",
        r"总体而言",
        r"一定范围内",
        r"较为显著",
        r"较好地",
        r"进一步提升了",
    ],
    "10_成对转折与否定收束": [
        r"不是[^。；！？\n]{1,40}而是",
        r"并非[^。；！？\n]{1,28}而是",
        r"但至少",
        r"并?不代表",
        r"并?不等于",
        r"并不意味着",
    ],
}

# 长定语“的”字连串（24 字内连续出现 2 个“的”夹短语）
DE_CHAIN_RE = re.compile(r"[\u4e00-\u9fff]{2,10}的[\u4e00-\u9fff]{2,10}的[\u4e00-\u9fff]{1,8}")
# 冒号清单体段首（如“类别不平衡：……”）
COLON_LEAD_RE = re.compile(r"^[\u4e00-\u9fffA-Za-z0-9/（()）·]{2,14}[：:]")
# 段内嵌套编号（排除公式编号如“式 (5)”“Eq. (2)”）
INLINE_NUM_RE = re.compile(r"[（(](\d{1,2})[）)]")
EQ_PREFIX_RE = re.compile(r"(?:公式|式|Eq\.?|eq\.?)\s*$")
# 全角破折号（DeepSeek 等模型及过度降重高频口癖，单段上限 1 个）
EM_DASH = "——"
# 口语化 / 网络用语 / 情绪词负面清单（降重过度导致语体崩塌的硬门禁，须为 0）
COLLOQUIAL_TERMS: tuple[str, ...] = (
    # 网络用语与非学术词
    "yyds",
    "绝绝子",
    "破防",
    "emo",
    "拿捏",
    "整活",
    "有梗",
    "无语",
    "离谱",
    "逆天",
    "炸裂",
    "社死",
    "摆烂",
    "搞定",
    "踩坑",
    "翻车",
    "封神",
    "硬核",
    "谁懂啊",
    "手感",
    "拉满",
    # 情绪化口语
    "气死",
    "乐死",
    "笑死",
    "烦躁",
    "郁闷",
    # 口语化固定搭配与主观闲聊腔
    "说实话",
    "坦白讲",
    "老实说",
    "不瞒你说",
    "说白了",
    "讲真",
    "反正",
    "大概齐",
    "差不多就是",
    "这事儿",
    "这事的难度",
    "一点一点磨出来",
    "撑起来",
    "比表面看起来大得多",
    "说到底",
    "归根结底就是",
    "真的强",
    "真的行",
    "没跑偏",
    "笔者觉得",
    "我们感觉",
    "当然啦",
    "挺高的",
    "火得不行",
)
# 高频模板化段首族
OPENER_FAMILIES: list[tuple[str, re.Pattern[str]]] = [
    ("在……方面", re.compile(r"^在[\u4e00-\u9fffA-Za-z0-9]{1,12}(?:方面|层面|领域|上)")),
    ("针对……", re.compile(r"^针对[\u4e00-\u9fffA-Za-z0-9]{1,14}")),
    ("基于……", re.compile(r"^基于[\u4e00-\u9fffA-Za-z0-9]{1,14}")),
    ("为了……", re.compile(r"^为了[\u4e00-\u9fffA-Za-z0-9]{1,14}")),
    ("通过……", re.compile(r"^通过[\u4e00-\u9fffA-Za-z0-9]{1,14}")),
    ("随着……", re.compile(r"^随着[\u4e00-\u9fffA-Za-z0-9]{1,14}")),
]


@dataclass
class ParagraphItem:
    index: int
    section: str
    text: str


@dataclass
class ParagraphScore:
    index: int
    section: str
    char_count: int
    risk: int
    comma_period_ratio: float
    long_sents: int
    de_chains: int
    hits: int
    nested_nums: int = 0
    em_dashes: int = 0
    colloquial_hits: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    snippet: str = ""


def strip_latex(raw: str) -> list[str]:
    """从 .tex 提取正文段落，去除导言区、注释、公式、代码块与参考文献。"""
    # 去注释（保留 \%）
    no_comment = re.sub(r"(?<!\\)%.*", "", raw)
    doc_match = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", no_comment, re.S)
    body = doc_match.group(1) if doc_match else no_comment
    # 截断参考文献
    for bib_kw in (r"\\begin\{thebibliography\}", r"\\bibliography\{", r"\\printbibliography"):
        parts = re.split(bib_kw, body, maxsplit=1)
        body = parts[0]
    # 去除显示公式、代码块、图表环境
    for env in (
        "equation",
        "equation*",
        "align",
        "align*",
        "gather",
        "gather*",
        "lstlisting",
        "verbatim",
        "minted",
        "figure",
        "figure*",
        "table",
        "table*",
        "longtable",
        "tabular",
        "tabular*",
    ):
        body = re.sub(
            rf"\\begin\{{{re.escape(env)}\}}.*?\\end\{{{re.escape(env)}\}}",
            " ",
            body,
            flags=re.S,
        )
    body = re.sub(r"\$\$.*?\$\$", " ", body, flags=re.S)
    body = re.sub(r"\\\[.*?\\\]", " ", body, flags=re.S)
    body = re.sub(r"\$[^$\n]+\$", " X ", body)
    body = re.sub(r"\\\(.*?\\\)", " X ", body, flags=re.S)
    # 章节标题保留为标记行
    body = re.sub(
        r"\\(?:chapter|section|subsection|subsubsection)\*?\{([^}]+)\}",
        r"\n\n### \1\n\n",
        body,
    )
    # 展开常见文本格式宏
    for _ in range(3):
        body = re.sub(r"\\(?:textbf|textit|emph|underline|textrm|text)\{([^{}]*)\}", r"\1", body)
    # 保留 \cite 为 [cite] 占位避免拉长句长
    body = re.sub(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])?\{[^}]+\}", "[ref]", body)
    body = re.sub(r"\\(?:ref|eqref|label|pageref)\{[^}]+\}", "X", body)
    # 去掉其余零散命令
    body = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})?", "", body)
    body = body.replace("{", "").replace("}", "")
    paras = []
    for block in re.split(r"\n\s*\n", body):
        line = re.sub(r"\s+", " ", block).strip()
        if line:
            paras.append(line)
    return paras


def load_raw_paragraphs(path: Path) -> tuple[list[str], str]:
    """读取 .txt / .md / .docx / .tex，返回 (原始段落列表, 原始全文供保真提取)。"""
    suffix = path.suffix.lower()
    if suffix == ".docx":
        try:
            import docx  # type: ignore
        except ImportError as exc:
            raise RuntimeError("读取 .docx 需要安装 python-docx（pip install python-docx）") from exc
        doc = docx.Document(path)
        paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return paras, "\n".join(paras)

    raw = path.read_text(encoding="utf-8-sig")
    if suffix == ".tex":
        return strip_latex(raw), raw

    # .md / .txt：过滤 fenced code block（反引号/波浪线）与已闭合 HTML 注释（跳过行内反引号代码）
    raw_lines = raw.splitlines()
    # 先移除 fenced code block，再在非代码内容上仅剥离存在配对 --> 的 HTML 注释
    non_code_lines: list[str] = []
    in_code = False
    fence_char = ""
    fence_len = 0
    for line in raw_lines:
        s = line.strip()
        if in_code:
            close = re.match(r"^(`+|~+)\s*$", s)
            if close and close.group(1)[0] == fence_char and len(close.group(1)) >= fence_len:
                in_code = False
            continue
        fence = re.match(r"^(`{3,}|~{3,})(.*)$", s)
        if fence and not (fence.group(1)[0] == "`" and "`" in fence.group(2)):
            in_code = True
            fence_char = fence.group(1)[0]
            fence_len = len(fence.group(1))
            continue
        non_code_lines.append(line)

    # 在非代码文本上做行内代码感知的 HTML 注释剥离（未闭合 <!-- 保留后续文本防失明）
    joined = "\n".join(non_code_lines)
    out_chunks: list[str] = []
    pos = 0
    n = len(joined)
    while pos < n:
        ch = joined[pos]
        if ch == "`":
            run_end = pos
            while run_end < n and joined[run_end] == "`":
                run_end += 1
            tick = joined[pos:run_end]
            close_tick = joined.find(tick, run_end)
            if close_tick >= 0:
                out_chunks.append(joined[pos:close_tick + len(tick)])
                pos = close_tick + len(tick)
                continue
        if joined.startswith("<!--", pos):
            end_c = joined.find("-->", pos + 4)
            if end_c >= 0:
                pos = end_c + 3
                continue
        out_chunks.append(ch)
        pos += 1
    lines = [ln.strip() for ln in "".join(out_chunks).splitlines() if ln.strip()]
    return lines, raw


def _is_references_heading(title: str, exact: bool = False) -> bool:
    t = title.lstrip("#").strip()
    if exact:
        return bool(
            re.match(
                r"^(?:参考文献|(?:\d+(?:\.\d+)*[.、]?\s*)?(?:references?|bibliography|works\s+cited|literature\s+cited))\s*[:：]?$",
                t,
                re.IGNORECASE,
            )
        )
    if "参考文献" in t:
        return True
    return bool(
        re.match(
            r"^(?:\d+(?:\.\d+)*[.、]?\s*)?(?:references?|bibliography|works\s+cited|literature\s+cited)(?:\s*[:：].*|\s*\(.*\))?$",
            t,
            re.IGNORECASE,
        )
    )


def filter_body_paragraphs(paragraphs: list[str], skip_refs: bool) -> list[ParagraphItem]:
    """过滤非正文行，保留章节标题上下文。"""
    items: list[ParagraphItem] = []
    in_refs = False
    section = "正文"
    idx = 0
    for p in paragraphs:
        if p.startswith(("===", "---", "【系统填报", "说明：", "填报时请", "广东海洋大学")):
            continue
        if p.startswith("【栏位"):
            section = p.split("】")[0] + "】"
            in_refs = _is_references_heading(p)
            continue
        if re.match(r"^[一二三四五六七八九十]、", p):
            section = p
            in_refs = _is_references_heading(p)
            continue
        if re.match(r"^（[一二三四五六七八九十]）", p):
            section = p
            in_refs = _is_references_heading(p)
            continue
        if p.startswith("#"):
            title = p.lstrip("#").strip()
            section = title or section
            in_refs = _is_references_heading(title)
            continue
        if p.startswith("|") or p.startswith(">"):
            continue
        if _is_references_heading(p, exact=True):
            section = p
            in_refs = True
            continue
        if skip_refs and (in_refs or re.match(r"^\[\d+\]\s+", p)):
            continue
        # 跳过纯图表题注
        if re.match(r"^(?:图|表)\s*\d+(?:[-.\u2014]\d+)*\s+", p) and len(p) < 45:
            continue
        idx += 1
        items.append(ParagraphItem(index=idx, section=section, text=p))
    return items


def split_sentences(texts: list[str]) -> list[str]:
    sents: list[str] = []
    for t in texts:
        for seg in re.split(r"[。！？；]", t):
            seg = seg.strip()
            if len(seg) >= 6:
                sents.append(seg)
    return sents


def count_pattern_hits(text: str) -> dict[str, list[str]]:
    res: dict[str, list[str]] = {}
    for cat, regexes in PATTERNS.items():
        hits: list[str] = []
        for pat in regexes:
            for m in re.finditer(pat, text):
                snippet = m.group(0)
                if len(snippet) > 48:
                    snippet = snippet[:24] + "..." + snippet[-18:]
                hits.append(snippet)
        res[cat] = hits
    return res


def detect_colon_runs(items: list[ParagraphItem]) -> list[tuple[int, int]]:
    """找出连续 >=3 段以“概念词：”开头的冒号清单体区间（返回起止 index 列表）。"""
    runs: list[tuple[int, int]] = []
    start: int | None = None
    prev: int | None = None
    for it in items:
        if COLON_LEAD_RE.match(it.text):
            if start is None:
                start = it.index
            prev = it.index
        else:
            if start is not None and prev is not None and (prev - start + 1) >= 3:
                runs.append((start, prev))
            start = None
            prev = None
    if start is not None and prev is not None and (prev - start + 1) >= 3:
        runs.append((start, prev))
    return runs


def detect_repeated_openers(items: list[ParagraphItem]) -> dict[str, list[int]]:
    """找出重复使用 >=3 次的模板化段首族。"""
    found: dict[str, list[int]] = {}
    for name, pat in OPENER_FAMILIES:
        idxs = [it.index for it in items if pat.match(it.text)]
        if len(idxs) >= 3:
            found[name] = idxs
    return found


def detect_symmetric_para_runs(items: list[ParagraphItem]) -> list[tuple[int, int]]:
    """找出同章节内连续 >=3 段长度相近（相邻偏差 <20%，且每段 >=60 字）的对称段落组。"""
    runs: list[tuple[int, int]] = []
    substantive = [it for it in items if len(it.text) >= 60]
    if len(substantive) < 3:
        return runs

    run_start_idx = substantive[0].index
    run_prev = substantive[0]
    run_len = 1

    for it in substantive[1:]:
        same_sec = it.section == run_prev.section
        consecutive = it.index == run_prev.index + 1
        prev_len = max(len(run_prev.text), 1)
        dev = abs(len(it.text) - prev_len) / prev_len
        if same_sec and consecutive and dev < 0.20:
            run_len += 1
        else:
            if run_len >= 3:
                runs.append((run_start_idx, run_prev.index))
            run_start_idx = it.index
            run_len = 1
        run_prev = it

    if run_len >= 3:
        runs.append((run_start_idx, run_prev.index))
    return runs


def count_nested_numbers(text: str) -> int:
    """统计段内嵌套编号 (1)/(2)/(3) 数量，排除公式引用如“式 (5)”“Eq. (2)”。"""
    cnt = 0
    for m in INLINE_NUM_RE.finditer(text):
        prefix = text[max(0, m.start() - 8) : m.start()]
        if EQ_PREFIX_RE.search(prefix):
            continue
        cnt += 1
    return cnt


def detect_colloquial_terms(text: str) -> list[str]:
    """检测口语化/网络用语/情绪词（不区分英文大小写），返回去重命中列表。"""
    lowered = text.lower()
    hits: list[str] = []
    for term in COLLOQUIAL_TERMS:
        if term.lower() in lowered:
            hits.append(term)
    return hits


def score_paragraphs(
    items: list[ParagraphItem],
    colon_runs: list[tuple[int, int]],
    repeated_openers: dict[str, list[int]],
    symmetric_runs: list[tuple[int, int]],
) -> list[ParagraphScore]:
    colon_set = {i for s, e in colon_runs for i in range(s, e + 1)}
    sym_set = {i for s, e in symmetric_runs for i in range(s, e + 1)}
    opener_map: dict[int, str] = {}
    for name, idxs in repeated_openers.items():
        for i in idxs:
            opener_map[i] = name

    scores: list[ParagraphScore] = []
    for it in items:
        colloquial_hits = detect_colloquial_terms(it.text)
        em_dashes = it.text.count(EM_DASH)
        if len(it.text) < 40 and not colloquial_hits and em_dashes < 2:
            continue
        p_sents = split_sentences([it.text])
        p_lens = [len(s) for s in p_sents] or [len(it.text)]
        commas = it.text.count("，")
        ends = max(1, len(re.findall(r"[。！？；]", it.text)))
        cp_ratio = commas / ends
        long_cnt = sum(1 for n in p_lens if n >= 85)
        vlong_cnt = sum(1 for n in p_lens if n >= 120)
        short_cnt = sum(1 for n in p_lens if n <= 30)
        de_chains = len(DE_CHAIN_RE.findall(it.text))
        nested_nums = count_nested_numbers(it.text)
        hit_map = count_pattern_hits(it.text)
        hit_total = sum(len(v) for v in hit_map.values())

        risk = 0
        reasons: list[str] = []
        if colloquial_hits:
            risk += min(35, len(colloquial_hits) * 20)
            reasons.append(f"【语体门禁】口语/网络词({','.join(colloquial_hits[:3])})")
        if em_dashes >= 2:
            risk += 16
            reasons.append(f"【语体门禁】单段破折号超标({em_dashes}个，上限1)")
        if hit_total:
            risk += min(45, hit_total * 14)
            hit_cats = [k.split("_", 1)[1] for k, v in hit_map.items() if v]
            reasons.append(f"AI指纹{hit_total}处({','.join(hit_cats[:3])})")
        if cp_ratio > 3.2:
            risk += 18 if cp_ratio > 4.0 else 10
            reasons.append(f"逗句比偏高({cp_ratio:.1f})")
        elif cp_ratio < 1.1 and len(p_sents) >= 3 and len(it.text) >= 100:
            reasons.append(f"断句偏碎/连贯性弱(逗句比{cp_ratio:.2f})")
        if vlong_cnt:
            risk += min(24, vlong_cnt * 14)
            reasons.append(f"≥120字超长句{vlong_cnt}句")
        elif long_cnt:
            risk += min(16, long_cnt * 8)
            reasons.append(f"≥85字长句{long_cnt}句")
        if len(it.text) >= 140 and short_cnt == 0 and len(p_sents) >= 2:
            risk += 10
            reasons.append("长段无短句调节")
        if de_chains >= 2:
            risk += min(15, de_chains * 5)
            reasons.append(f"长定语“的”链{de_chains}处")
        if nested_nums >= 3:
            risk += 10
            reasons.append(f"段内嵌套编号({nested_nums}处)")
        if it.index in colon_set:
            risk += 12
            reasons.append("连续冒号清单体")
        if it.index in sym_set:
            risk += 8
            reasons.append("连续对称段长")
        if it.index in opener_map:
            risk += 10
            reasons.append(f"重复段首({opener_map[it.index]})")

        risk = min(100, risk)
        snippet = it.text[:38] + ("..." if len(it.text) > 38 else "")
        scores.append(
            ParagraphScore(
                index=it.index,
                section=it.section,
                char_count=len(it.text),
                risk=risk,
                comma_period_ratio=round(cp_ratio, 2),
                long_sents=long_cnt,
                de_chains=de_chains,
                hits=hit_total,
                nested_nums=nested_nums,
                em_dashes=em_dashes,
                colloquial_hits=colloquial_hits,
                reasons=reasons,
                snippet=snippet,
            )
        )
    return scores


def analyze_file(path: Path, skip_refs: bool = True) -> dict:
    raw_paras, _ = load_raw_paragraphs(path)
    items = filter_body_paragraphs(raw_paras, skip_refs=skip_refs)
    if not items:
        raise ValueError(f"未从 {path} 提取到有效正文段落。")

    texts = [it.text for it in items]
    full_text = "\n".join(texts)
    sents = split_sentences(texts)
    lengths = [len(s) for s in sents] or [0]

    mean_len = statistics.mean(lengths)
    std_len = statistics.stdev(lengths) if len(lengths) > 1 else 0.0
    cv = std_len / mean_len if mean_len else 0.0
    short_cnt = sum(1 for n in lengths if n <= 30)
    long_cnt = sum(1 for n in lengths if n >= 85)
    vlong_cnt = sum(1 for n in lengths if n >= 120)

    commas = full_text.count("，")
    ends = max(1, len(re.findall(r"[。！？；]", full_text)))
    cp_ratio = commas / ends
    de_chains = len(DE_CHAIN_RE.findall(full_text))

    hit_map = count_pattern_hits(full_text)
    total_hits = sum(len(v) for v in hit_map.values())
    colon_runs = detect_colon_runs(items)
    repeated_openers = detect_repeated_openers(items)
    symmetric_para_runs = detect_symmetric_para_runs(items)
    nested_num_paras = [
        {"index": it.index, "count": cnt}
        for it in items
        if (cnt := count_nested_numbers(it.text)) >= 3
    ]
    nested_num_total = sum(count_nested_numbers(it.text) for it in items)
    colloquial_paras = [
        {"index": it.index, "terms": terms}
        for it in items
        if (terms := detect_colloquial_terms(it.text))
    ]
    colloquial_total = sum(len(p["terms"]) for p in colloquial_paras)
    dash_over_limit_paras = [
        {"index": it.index, "count": cnt}
        for it in items
        if (cnt := it.text.count(EM_DASH)) >= 2
    ]
    total_em_dashes = sum(it.text.count(EM_DASH) for it in items)
    para_scores = score_paragraphs(items, colon_runs, repeated_openers, symmetric_para_runs)

    # 综合风格风险指数（0–100，仅作改写前后对比，非商业检测器分数）
    risk = 0
    if cv < 0.35:
        risk += 12
    if cp_ratio > 3.2:
        risk += 12 if cp_ratio > 4.0 else 6
    if long_cnt / max(1, len(sents)) > 0.15:
        risk += 20
    if vlong_cnt > 0:
        risk += min(16, vlong_cnt * 4)
    if colon_runs:
        risk += min(10, len(colon_runs) * 5)
    if symmetric_para_runs:
        risk += min(8, len(symmetric_para_runs) * 4)
    if nested_num_paras:
        risk += min(8, len(nested_num_paras) * 4)
    if repeated_openers:
        risk += min(8, len(repeated_openers) * 4)
    if de_chains / max(1, len(items)) > 0.6:
        risk += 6
    risk += min(36, total_hits * 3)
    risk = min(100, risk)

    register_ok = (
        colloquial_total == 0
        and len(dash_over_limit_paras) == 0
        and (cp_ratio >= 1.25 or len(sents) < 4)
    )

    top_long = [
        {"length": len(s), "snippet": f"{s[:34]} ... {s[-22:]}"}
        for s in sorted(sents, key=len, reverse=True)[:8]
        if len(s) >= 85
    ]

    return {
        "file": str(path),
        "file_name": path.name,
        "paragraphs": len(items),
        "chars": sum(len(t) for t in texts),
        "sentences": len(sents),
        "mean_len": round(mean_len, 1),
        "std_len": round(std_len, 1),
        "max_len": max(lengths),
        "cv": round(cv, 3),
        "short_cnt": short_cnt,
        "short_pct": round(short_cnt / max(1, len(sents)) * 100, 1),
        "long_cnt": long_cnt,
        "long_pct": round(long_cnt / max(1, len(sents)) * 100, 1),
        "very_long_cnt": vlong_cnt,
        "comma_period_ratio": round(cp_ratio, 2),
        "de_chains": de_chains,
        "colon_runs": colon_runs,
        "symmetric_para_runs": symmetric_para_runs,
        "nested_num_total": nested_num_total,
        "nested_num_paras": nested_num_paras,
        "repeated_openers": repeated_openers,
        "colloquial_total": colloquial_total,
        "colloquial_paras": colloquial_paras,
        "total_em_dashes": total_em_dashes,
        "dash_over_limit_paras": dash_over_limit_paras,
        "register_ok": register_ok,
        "hit_map": hit_map,
        "total_hits": total_hits,
        "risk_index": risk,
        "top_long_sentences": top_long,
        "paragraph_scores": [asdict(ps) for ps in sorted(para_scores, key=lambda x: x.risk, reverse=True)],
        "body_text": full_text,
    }


def extract_fact_tokens(path: Path, skip_refs: bool = True) -> tuple[set[str], set[str]]:
    """抽取正文中的引用编号集合与数值/年份/指标令牌集合，用于改写保真审计。"""
    raw_paras, raw_full = load_raw_paragraphs(path)
    items = filter_body_paragraphs(raw_paras, skip_refs=skip_refs)
    body = "\n".join(it.text for it in items)

    cites: set[str] = set()
    # 数字上标引用 [1], [1,2], [1-3]
    for grp in re.findall(r"\[(\d+(?:[,，\-—]\s*\d+)*)\]", body):
        for tok in re.split(r"[,，]", grp):
            cites.add(tok.strip())
    # LaTeX \cite{key1, key2}
    if path.suffix.lower() == ".tex":
        for grp in re.findall(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])?\{([^}]+)\}", raw_full):
            for key in grp.split(","):
                if key.strip():
                    cites.add(key.strip())

    # 数值/年份/百分比/小数/经纬度（过滤行首序号如 "1. "）
    body_no_list_num = re.sub(r"(?m)^\d+\.\s+", "", body)
    # 排除引用方括号内的纯数字
    body_no_cites = re.sub(r"\[\d+(?:[,，\-—]\s*\d+)*\]", "", body_no_list_num)
    nums: set[str] = set()
    num_re = (
        r"(?<![\d.])(?:(?<![\w])[-+−])?"
        r"(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
        r"(?:[eE][-+]?\d+)?"
        r"(?:[ \t]*\\?%|°C|°[NSEW]?)?"
    )
    for m in re.finditer(num_re, body_no_cites):
        val = (
            re.sub(r"[ \t]+", "", m.group(0))
            .replace("\\%", "%")
            .replace("−", "-")
        )
        # 跳过极短的常规技术名版本号如 Vue 3 / Python 3 以外可保留；这里全部保留以防漏检
        nums.add(val)
    return cites, nums


def print_single_report(rep: dict, top_k: int) -> None:
    print("=" * 74)
    print(f"AI 味量化检测报告 (v2.1)：{rep['file_name']}")
    print("=" * 74)
    print(f"正文段落数       : {rep['paragraphs']} 段  |  正文字数: {rep['chars']} 字  |  切分句数: {rep['sentences']} 句")
    print(f"平均句长         : {rep['mean_len']:.1f} 字（标准差 {rep['std_len']:.1f}，最长 {rep['max_len']} 字）")
    print(f"句长突发性 CV    : {rep['cv']:.3f}  （参考：>=0.40 节奏较自然，<0.30 偏均匀）")
    print(f"短句占比 (<=30字): {rep['short_cnt']}/{rep['sentences']} ({rep['short_pct']:.1f}%)  （参考：15%—35%）")
    print(f"超长句 (>=85字)  : {rep['long_cnt']}/{rep['sentences']} ({rep['long_pct']:.1f}%)  （其中 >=120字：{rep['very_long_cnt']} 句）")
    print(f"逗句比 (，/。)   : {rep['comma_period_ratio']:.2f}  （参考：1.4—2.6 学术连贯，<1.25 偏碎，>3.2 偏喘）")
    if rep["comma_period_ratio"] < 1.25 and rep["sentences"] >= 4:
        print("  [连贯性提示] 逗句比低于 1.25，存在过度拆句成“电报体”风险，建议适当合并因果紧密的短句以恢复学术连贯感。")
    print(
        f"结构告警统计     : “的”字链 {rep['de_chains']} 处  |  连续冒号清单 {len(rep['colon_runs'])} 组  |  "
        f"对称段长 {len(rep['symmetric_para_runs'])} 组  |  嵌套编号段 {len(rep['nested_num_paras'])} 段  |  "
        f"重复段首 {len(rep['repeated_openers'])} 组"
    )

    if rep["colon_runs"]:
        runs_str = ", ".join(f"P{s}-P{e}" for s, e in rep["colon_runs"])
        print(f"  [结构提示] 连续冒号清单体段落区间：{runs_str}（建议改为自然段叙述或表格）")
    if rep["symmetric_para_runs"]:
        sym_str = ", ".join(f"P{s}-P{e}" for s, e in rep["symmetric_para_runs"])
        print(f"  [结构提示] 连续对称段长（≥3 段字数偏差 <20%）：{sym_str}（建议制造详略波幅）")
    if rep["nested_num_paras"]:
        nn_str = ", ".join(f"P{p['index']}({p['count']}处)" for p in rep["nested_num_paras"])
        print(f"  [结构提示] 段内嵌套编号过多：{nn_str}（建议拆散为自然衔接叙述）")
    if rep["repeated_openers"]:
        for name, idxs in rep["repeated_openers"].items():
            print(f"  [结构提示] 段首“{name}”重复 {len(idxs)} 次：段落 {idxs}")

    print("\n--- 学术语体与防降重过度门禁 ---")
    if rep["colloquial_total"] == 0:
        print("  [PASS] 口语化 / 网络用语 / 情绪词：0 处")
    else:
        col_str = "；".join(f"P{p['index']}({','.join(p['terms'])})" for p in rep["colloquial_paras"])
        print(f"  [FAIL] 口语化 / 网络用语命中 {rep['colloquial_total']} 处（必须清零并改回书面学术语体）：{col_str}")
    if not rep["dash_over_limit_paras"]:
        print(f"  [PASS] 单段破折号（——）密度：全部 ≤1 个（全文共 {rep['total_em_dashes']} 个）")
    else:
        d_str = ", ".join(f"P{p['index']}({p['count']}个)" for p in rep["dash_over_limit_paras"])
        print(f"  [WARN] 单段破折号超过上限（>1 个/段）：{d_str}（建议改为逗号、句号或括号）")

    print("\n--- 十类 AI 味指纹命中统计 ---")
    for cat, hits in rep["hit_map"].items():
        status = "OK" if not hits else f"命中 {len(hits)} 处"
        print(f"  [{status:^8}] {cat}")
        for h in hits[:6]:
            print(f"             -> {h}")
        if len(hits) > 6:
            print(f"             -> ... 其余 {len(hits) - 6} 处")

    top_paras = [p for p in rep["paragraph_scores"] if p["risk"] > 0][:top_k]
    if top_paras:
        print(f"\n--- 高危段落热力定位（Top {len(top_paras)}，优先改写） ---")
        for p in top_paras:
            reason_txt = "；".join(p["reasons"]) if p["reasons"] else "综合偏长"
            print(f"  P{p['index']:02d} [风险 {p['risk']:2d}] ({p['section']}, {p['char_count']}字) {reason_txt}")
            print(f"      摘录: {p['snippet']}")

    if rep["top_long_sentences"]:
        print("\n--- 最长的超长嵌套句（优先拆句） ---")
        for i, item in enumerate(rep["top_long_sentences"][:6], 1):
            print(f"  {i}. [{item['length']}字] {item['snippet']}")

    print("\n" + "-" * 74)
    reg_tag = "语体门禁 PASS" if rep["register_ok"] else "⚠️ 语体门禁存在告警"
    print(f"AI 风格风险指数（0-100，越低越自然）: {rep['risk_index']} / 100（指纹命中总计 {rep['total_hits']} 处 | {reg_tag}）")
    print("-" * 74)


def print_diff_report(old_path: Path, new_path: Path, skip_refs: bool) -> int:
    old_rep = analyze_file(old_path, skip_refs=skip_refs)
    new_rep = analyze_file(new_path, skip_refs=skip_refs)
    old_cites, old_nums = extract_fact_tokens(old_path, skip_refs=skip_refs)
    new_cites, new_nums = extract_fact_tokens(new_path, skip_refs=skip_refs)

    print("=" * 74)
    print("降 AI 味前后对比、事实保真与语体门禁审计 (v2.1)")
    print(f"  改前: {old_path.name}")
    print(f"  改后: {new_path.name}")
    print("=" * 74)
    rows = [
        ("AI 风格风险指数 (越低越好)", f"{old_rep['risk_index']} / 100", f"{new_rep['risk_index']} / 100", f"{new_rep['risk_index'] - old_rep['risk_index']:+d}"),
        ("十类指纹命中总数", str(old_rep["total_hits"]), str(new_rep["total_hits"]), f"{new_rep['total_hits'] - old_rep['total_hits']:+d}"),
        ("平均句长 (字)", f"{old_rep['mean_len']:.1f}", f"{new_rep['mean_len']:.1f}", f"{new_rep['mean_len'] - old_rep['mean_len']:+.1f}"),
        ("句长突发性 CV (>=0.40)", f"{old_rep['cv']:.3f}", f"{new_rep['cv']:.3f}", f"{new_rep['cv'] - old_rep['cv']:+.3f}"),
        ("短句占比 <=30字 (15-35%)", f"{old_rep['short_pct']:.1f}%", f"{new_rep['short_pct']:.1f}%", f"{new_rep['short_pct'] - old_rep['short_pct']:+.1f}%"),
        ("超长句占比 >=85字", f"{old_rep['long_pct']:.1f}%", f"{new_rep['long_pct']:.1f}%", f"{new_rep['long_pct'] - old_rep['long_pct']:+.1f}%"),
        ("逗句比 (，/。)", f"{old_rep['comma_period_ratio']:.2f}", f"{new_rep['comma_period_ratio']:.2f}", f"{new_rep['comma_period_ratio'] - old_rep['comma_period_ratio']:+.2f}"),
        ("长定语“的”字链", str(old_rep["de_chains"]), str(new_rep["de_chains"]), f"{new_rep['de_chains'] - old_rep['de_chains']:+d}"),
        ("连续对称段长组数", str(len(old_rep["symmetric_para_runs"])), str(len(new_rep["symmetric_para_runs"])), f"{len(new_rep['symmetric_para_runs']) - len(old_rep['symmetric_para_runs']):+d}"),
        ("段内嵌套编号超标段", str(len(old_rep["nested_num_paras"])), str(len(new_rep["nested_num_paras"])), f"{len(new_rep['nested_num_paras']) - len(old_rep['nested_num_paras']):+d}"),
        ("口语/网络词命中 (须=0)", str(old_rep["colloquial_total"]), str(new_rep["colloquial_total"]), f"{new_rep['colloquial_total'] - old_rep['colloquial_total']:+d}"),
        ("单段破折号超标段 (须=0)", str(len(old_rep["dash_over_limit_paras"])), str(len(new_rep["dash_over_limit_paras"])), f"{len(new_rep['dash_over_limit_paras']) - len(old_rep['dash_over_limit_paras']):+d}"),
    ]
    print(f"{'指标':<24} {'改前':>12} {'改后':>12} {'变化':>10}")
    print("-" * 64)
    for label, v1, v2, delta in rows:
        print(f"{label:<22} {v1:>12} {v2:>12} {delta:>10}")

    print("\n--- 学术语体与防降重过度门禁（改后） ---")
    if new_rep["colloquial_total"] == 0:
        print("  [PASS] 口语化 / 网络用语 / 情绪词：0 处")
    else:
        col_str = "；".join(f"P{p['index']}({','.join(p['terms'])})" for p in new_rep["colloquial_paras"])
        print(f"  [FAIL] 检测到口语化漂移（必须改回书面学术语体）：{col_str}")
    if not new_rep["dash_over_limit_paras"]:
        print(f"  [PASS] 单段破折号（——）密度：全部 ≤1 个")
    else:
        d_str = ", ".join(f"P{p['index']}({p['count']}个)" for p in new_rep["dash_over_limit_paras"])
        print(f"  [WARN] 单段破折号超标（>1 个/段）：{d_str}")
    if new_rep["comma_period_ratio"] >= 1.25 or new_rep["sentences"] < 4:
        print(f"  [PASS] 句法连贯性：逗句比 {new_rep['comma_period_ratio']:.2f}（未出现过度碎句电报体）")
    else:
        print(f"  [WARN] 逗句比 {new_rep['comma_period_ratio']:.2f} < 1.25，存在过度拆句电报体风险")

    print("\n--- 学术事实与引用保真核对 ---")
    missing_cites = sorted(old_cites - new_cites)
    added_cites = sorted(new_cites - old_cites)
    missing_nums = sorted(old_nums - new_nums)
    added_nums = sorted(new_nums - old_nums)

    if not missing_cites and not added_cites:
        print(f"  [PASS] 引用编号完全一致（共 {len(new_cites)} 个独立引用标记）")
    else:
        print(f"  [WARN] 引用集合有变动！缺失: {missing_cites or '无'} | 新增: {added_cites or '无'}")

    if not missing_nums:
        print(f"  [PASS] 原文数值/年份/指标令牌全部保留（{len(old_nums)} 个无一遗漏）")
    else:
        print(f"  [WARN] 以下原文数值/年份在改写后未出现（请人工确认是否刻意删改）:")
        print(f"         缺失: {', '.join(missing_nums)}")
    if added_nums:
        print(f"  [INFO] 改写后新增的数值/年份令牌（请确认有真实依据）:")
        print(f"         新增: {', '.join(added_nums)}")
    print("-" * 74)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="中文学术论文 AI 味量化检测脚本（v2.1）")
    parser.add_argument("file", nargs="?", type=Path, help="待检测文件路径（.txt / .md / .docx / .tex）")
    parser.add_argument(
        "--diff-check",
        nargs=2,
        metavar=("OLD", "NEW"),
        type=Path,
        help="对比改写前后两个文件，输出指标变化与数字/引用保真审计",
    )
    parser.add_argument("--top", type=int, default=5, help="显示高危段落数量（默认 5）")
    parser.add_argument("--include-refs", action="store_true", help="包含参考文献部分（默认跳过）")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出（仅单文件模式）")
    args = parser.parse_args()

    skip_refs = not args.include_refs
    if args.diff_check:
        old_p, new_p = args.diff_check
        for p in (old_p, new_p):
            if not p.exists():
                print(f"文件不存在：{p}", file=sys.stderr)
                return 1
        return print_diff_report(old_p, new_p, skip_refs=skip_refs)

    if not args.file:
        parser.print_help()
        return 1
    if not args.file.exists():
        print(f"文件不存在：{args.file}", file=sys.stderr)
        return 1

    rep = analyze_file(args.file, skip_refs=skip_refs)
    if args.json:
        rep_out = {k: v for k, v in rep.items() if k != "body_text"}
        print(json.dumps(rep_out, ensure_ascii=False, indent=2))
    else:
        print_single_report(rep, top_k=args.top)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
