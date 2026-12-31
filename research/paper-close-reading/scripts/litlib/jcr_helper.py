# -*- coding: utf-8 -*-
"""JCR 影响因子匹配助手（只读引用 pubmed skill 的映射表，不复制、不修改原表）。

提供 journal -> {if, jcr_quartile, jcr_category, cas_big_class, cas_top} 的自动匹配。
匹配策略（宁缺勿错：任何一步都不许拿短表键当某刊缩写命中）：
  1) 期刊名归一化（大写、去标点空格）后精确匹配表键；
     原样不中且带括号注记（如 "Lancet (London, England)"）时再剥括号重试；
  2) 去虚词（OF/AND/THE/FOR/IN/ON）后的词序列精确匹配（"Journal of X" 与 "Journal X" 同刊）；
  3) 常见 NLM/ISO 缩写展开为候选全集（含歧义：METAB→METABOLISM|METABOLIC，BIOL→BIOLOGY|BIOLOGICAL，
     由词序列匹配裁决，不再用重复字典键让后者覆盖前者）后做词序列精确匹配；
  4) 同词数下做词级前缀容忍匹配（ENDOCRINOL≈ENDOCRINOLOGY、BIOLOGY≈BIOLOGICAL，公共前缀需 >=5 且 >=80% 短词长），
     唯一命中才返回，多解视作歧义交未匹配；
  5) 仍无命中返回 None，由调用方记入未匹配清单。
  不再做「表键是查询串子串」的兜底：表里有 CELL/MED/SCI/CHEM/META/DIABETES 等 180+ 个短键，
  该兜底会把 "Nat Metab" 命中 'META'（IF 0.1 文学）、"N Engl J Med" 命中 'MED'（13.3）、
  "Sci Rep" 命中 'SCI'（4.1）——把别人的 IF/分区/中科院大类安到另一本刊头上，比未匹配更有害。
"""
import itertools
import json
import os
import re

def _find_map():
    """按优先级定位 JCR 映射表：环境变量 > 本技能自带 > 用户目录旧路径。"""
    cands = []
    env = os.environ.get("JCR_IF_MAP")
    if env:
        cands.append(env)
    cands.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "journal_if_map.json"))
    cands.append(os.path.expanduser("~/.workbuddy/skills/pubmed-position-links/scripts/journal_if_map.json"))
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return cands[1]


JCR_PATH = _find_map()

# 常见缩写 -> 候选展开（值可为 str 或 tuple；有歧义的给全集，由词序列匹配裁决）。
_ABBR = {
    "ADV": "ADVANCED", "SCI": ("SCIENCE", "SCIENCES", "SCIENTIFIC"), "CHEM": ("CHEMISTRY", "CHEMICAL"),
    "BIOL": ("BIOLOGY", "BIOLOGICAL"), "MED": ("MEDICINE", "MEDICAL"), "PHYS": "PHYSICS",
    "INT": "INTERNATIONAL", "J": "JOURNAL", "AM": "AMERICAN", "BR": "BRITISH", "EUR": "EUROPEAN",
    "NATL": "NATIONAL", "NAT": ("NATURE", "NATIONAL"), "RES": "RESEARCH", "REV": ("REVIEWS", "REVIEW"),
    "LET": "LETTERS", "COMMUN": "COMMUNICATIONS", "EXP": "EXPERIMENTAL", "MOL": "MOLECULAR",
    "BIOTECHNOL": "BIOTECHNOLOGY", "PHARMACOL": "PHARMACOLOGY", "IMMUNOL": "IMMUNOLOGY",
    "PATHOL": "PATHOLOGY", "GENET": ("GENETICS", "GENETIC"), "DEV": "DEVELOPMENTAL", "CELL": "CELL",
    "CANCER": "CANCER", "CLIN": ("CLINICAL", "CLINIC"), "TRANSL": "TRANSLATIONAL", "STRUCT": "STRUCTURAL",
    "FUNCT": "FUNCTIONAL", "ENVIRON": "ENVIRONMENTAL", "TOXICOL": "TOXICOLOGY", "NEURO": "NEURO",
    "NEUROSCI": "NEUROSCIENCE", "ONCOL": "ONCOLOGY", "RADIO": "RADIOLOGY", "SURG": "SURGERY",
    "PEDIATR": "PEDIATRIC", "CARDIOVASC": "CARDIOVASCULAR", "INFECT": "INFECTIOUS",
    "MICROBIOL": "MICROBIOLOGY", "PARASITOL": "PARASITOLOGY", "BIOCHEM": "BIOCHEMISTRY",
    "BIOPHYS": "BIOPHYSICS", "COMPUT": "COMPUTATIONAL", "MATER": "MATERIALS", "ENG": "ENGINEERING",
    "ELECTRON": "ELECTRONIC", "OPT": ("OPTICS", "OPTICAL"), "METAB": ("METABOLISM", "METABOLIC"),
    "NUTR": "NUTRITION", "FOOD": "FOOD", "AGR": "AGRICULTURAL", "PLANT": "PLANT", "ANIM": "ANIMAL",
    "VET": "VETERINARY", "REPROD": "REPRODUCTIVE", "ENDOCR": ("ENDOCRINOLOGY", "ENDOCRINE"),
    "ENDOCRINOL": "ENDOCRINOLOGY", "PHYSIO": "PHYSIOLOGY", "ALLERGY": "ALLERGY",
    "RHEUMATOL": "RHEUMATOLOGY", "HEMATOL": "HEMATOLOGY", "GASTRO": "GASTROENTEROLOGY",
    "HEPATOL": "HEPATOLOGY", "NEPHROL": "NEPHROLOGY", "UROL": "UROLOGY", "DERMATOL": "DERMATOLOGY",
    "PSYCHIATRY": "PSYCHIATRY", "NEUROLOGY": "NEUROLOGY", "PATH": "PATHOLOGY", "RADIAT": "RADIATION",
    "ATOM": "ATOMIC", "SOLID": "SOLID", "APPL": "APPLIED", "THEOR": "THEORETICAL",
    "MATH": "MATHEMATICAL", "STAT": "STATISTICAL", "COMP": "COMPUTER", "PROC": "PROCEEDINGS",
    "ANN": "ANNALS", "ARCH": "ARCHIVES", "BULL": "BULLETIN", "REP": "REPORTS", "OPEN": "OPEN",
    "FRONT": "FRONTIERS", "PLOS": "PLOS", "BMC": "BMC", "ELIFE": "ELIFE", "SOC": "SOCIETY",
    "ACAD": "ACADEMY", "U": ("UNITED", "UNIVERSITY"), "S": ("STATES", "SCIENCES", "SOCIETY"),
    "A": ("AMERICA", "AMERICAN", "ACADEMY", "ANNALS"), "N": ("NEW", "NATURE"),
    "ENGL": ("ENGLAND", "ENGLISH"), "OBES": "OBESITY", "DISCOV": "DISCOVERY",
    "INVEST": "INVESTIGATION", "RESPIR": "RESPIRATORY", "CRIT": "CRITICAL", "CLINICAL": "CLINICAL",
    "HUM": "HUMAN", "BEHAV": ("BEHAVIOUR", "BEHAVIOR"), "DIS": ("DISEASES", "DISEASE"),
}

# 去停用词后的词序列；OF/AND/THE 等虚词不参与比较（"Journal of X" 与 "Journal X" 同刊）
_STOP = {"OF", "AND", "THE", "FOR", "IN", "ON"}

_CACHE = None
_IDX = None


def _norm(s):
    if not s:
        return ""
    s = str(s).upper().strip()
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    s = re.sub(r"\\s+", " ", s).strip()
    return s


def _clean(s):
    """去括号注记（NLM 引用里的 "Lancet (London, England)" 之类），再归一化。"""
    s = re.sub(r"\\([^)]*\\)", " ", str(s or ""))
    return _norm(s)


def _sig(tokens):
    return tuple(t for t in tokens if t not in _STOP)


def _load():
    global _CACHE
    if _CACHE is None:
        if not os.path.isfile(JCR_PATH):
            _CACHE = {}
            return _CACHE
        with open(JCR_PATH, "r", encoding="utf-8-sig") as f:
            _CACHE = json.load(f)
    return _CACHE


def _index():
    """一次扫描表建三张索引：归一化全名 / 去虚词词序列 / 按词数的词序列列表。"""
    global _IDX
    table = _load()
    if _IDX is None or _IDX[0] != len(table):
        by_norm, by_sig, by_len = {}, {}, {}
        for k in table:
            n = _norm(k)
            if not n:
                continue
            by_norm.setdefault(n, k)
            sg = _sig(n.split())
            by_sig.setdefault(sg, k)
            by_len.setdefault(len(sg), []).append((sg, k))
        _IDX = (len(table), by_norm, by_sig, by_len)
    return _IDX[1], _IDX[2], _IDX[3]


def _candidates(tokens):
    """每个 token 给出候选展开列表并求笛卡尔积（上限 128，防歧义缩写组合爆炸）。"""
    choices = []
    total = 1
    for t in tokens:
        alt = _ABBR.get(t)
        if alt is None:
            c = (t,)
        elif isinstance(alt, str):
            c = (alt,)
        else:
            c = tuple(alt)
        choices.append((t, c))
        total *= len(c)
    if total > 128:
        # 歧义缩写不展开（原样保留），只展开无歧义 token，避免组合爆炸
        cols = [(c if len(c) == 1 else (t,)) for t, c in choices]
    else:
        cols = [c for _, c in choices]
    return [tuple(p) for p in itertools.product(*cols)]


def _tok_match(a, b):
    """词级容忍相等：相等；或较短词长 >=4 的前缀；或公共前缀 >=5 且 >=80% 短词长。"""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if la < 4 or lb < 4:
        return False
    if a.startswith(b) or b.startswith(a):
        return True
    m = min(la, lb)
    i = 0
    while i < m and a[i] == b[i]:
        i += 1
    return i >= 5 and i >= 0.8 * m


def _lookup(n, table, by_norm, by_sig, by_len):
    """对归一化串 n 依次做：全名精确 -> 去虚词词序列 -> 缩写展开词序列 -> 同词数前缀容忍。"""
    # 1) 归一化全名精确匹配
    k = by_norm.get(n)
    if k is not None:
        return table[k]
    qt = _sig(n.split())
    if not qt:
        return None
    # 2) 去虚词词序列精确匹配（"Journal of X" 与 "Journal X" 同刊）
    k = by_sig.get(qt)
    if k is not None:
        return table[k]
    # 3) 缩写展开后词序列精确匹配（歧义缩写给出候选全集，命中才认）
    cands = _candidates(qt)
    for c in cands:
        k = by_sig.get(c)
        if k is not None:
            return table[k]
    # 4) 同词数词级前缀容忍匹配（ENDOCRINOL≈ENDOCRINOLOGY 这类截断词）；唯一命中才返回，多解视作歧义
    hits = []
    seen = set()
    limit = 64 if len(cands) > 64 else len(cands)
    for c in cands[:limit]:
        for ksig, key in by_len.get(len(c), ()):
            if not _tok_match(c[0], ksig[0]):
                continue
            if all(_tok_match(a, b) for a, b in zip(c, ksig)):
                if key not in seen:
                    seen.add(key)
                    hits.append(key)
    if len(hits) == 1:
        return table[hits[0]]
    return None


def match(journal):
    """返回匹配到的 JCR 字典或 None（宁缺勿错：拿不准就进未匹配清单，绝不拿短表键充数）。"""
    if not journal:
        return None
    table = _load()
    if not table:
        return None
    by_norm, by_sig, by_len = _index()
    raw = _norm(journal)
    r = _lookup(raw, table, by_norm, by_sig, by_len)
    if r is not None:
        return r
    # 括号注记只在原样匹配失败后才剥掉，避免误伤表里自带括号缩写的正式键（如 "IEEE ... (VLSI) SYSTEMS"）
    stripped = _clean(journal)
    if stripped and stripped != raw:
        return _lookup(stripped, table, by_norm, by_sig, by_len)
    return None


def resolve(journal):
    """返回 (matched_bool, dict_or_none)。"""
    r = match(journal)
    return r is not None, r


if __name__ == "__main__":
    import sys
    for j in sys.argv[1:]:
        ok, r = resolve(j)
        print(j, "->", r if ok else "未匹配")
