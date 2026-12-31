# -*- coding: utf-8 -*-
"""JCR 影响因子匹配助手（只读引用 pubmed skill 的映射表，不复制、不修改原表）。

提供 journal -> {if, jcr_quartile, jcr_category, cas_big_class, cas_top} 的自动匹配。
匹配策略：
  1) 期刊名归一化（大写、去标点空格）后精确匹配表键；
  2) 缩写展开后再次精确匹配（处理 Adv. Sci. / Nat. Commun. 等缩写）；
  3) 仍无命中返回 None，由调用方记入未匹配清单。
"""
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

# 常见缩写 -> 完整词，用于展开期刊名做二次匹配
_ABBR = {
    "ADV": "ADVANCED", "SCI": "SCIENCE", "CHEM": "CHEMISTRY", "BIOL": "BIOLOGY",
    "MED": "MEDICINE", "PHYS": "PHYSICS", "INT": "INTERNATIONAL", "J": "JOURNAL",
    "AM": "AMERICAN", "NATL": "NATIONAL", "RES": "RESEARCH", "REV": "REVIEWS",
    "LET": "LETTERS", "COMMUN": "COMMUNICATIONS", "EXP": "EXPERIMENTAL",
    "MOL": "MOLECULAR", "BIOTECHNOL": "BIOTECHNOLOGY", "PHARMACOL": "PHARMACOLOGY",
    "IMMUNOL": "IMMUNOLOGY", "PATHOL": "PATHOLOGY", "GENET": "GENETICS",
    "DEV": "DEVELOPMENTAL", "CELL": "CELL", "CANCER": "CANCER", "CLIN": "CLINICAL",
    "TRANSL": "TRANSLATIONAL", "STRUCT": "STRUCTURAL", "FUNCT": "FUNCTIONAL",
    "ENVIRON": "ENVIRONMENTAL", "TOXICOL": "TOXICOLOGY", "NEURO": "NEURO",
    "NEUROSCI": "NEUROSCIENCE", "ONCOL": "ONCOLOGY", "RADIO": "RADIOLOGY",
    "SURG": "SURGERY", "PEDIATR": "PEDIATRIC", "CARDIOVASC": "CARDIOVASCULAR",
    "INFECT": "INFECTIOUS", "MICROBIOL": "MICROBIOLOGY", "PARASITOL": "PARASITOLOGY",
    "BIOCHEM": "BIOCHEMISTRY", "BIOPHYS": "BIOPHYSICS", "COMPUT": "COMPUTATIONAL",
    "MATER": "MATERIALS", "ENG": "ENGINEERING", "ELECTRON": "ELECTRONIC",
    "OPT": "OPTICS", "METAB": "METABOLISM", "NUTR": "NUTRITION", "FOOD": "FOOD",
    "AGR": "AGRICULTURAL", "PLANT": "PLANT", "ANIM": "ANIMAL", "VET": "VETERINARY",
    "REPROD": "REPRODUCTIVE", "ENDOCR": "ENDOCRINOLOGY", "METAB": "METABOLIC",
    "PHYSIO": "PHYSIOLOGY", "PHARMACY": "PHARMACY", "ALLERGY": "ALLERGY",
    "RHEUMATOL": "RHEUMATOLOGY", "HEMATOL": "HEMATOLOGY", "GASTRO": "GASTROENTEROLOGY",
    "HEPATOL": "HEPATOLOGY", "NEPHROL": "NEPHROLOGY", "UROL": "UROLOGY",
    "DERMATOL": "DERMATOLOGY", "PSYCHIATRY": "PSYCHIATRY", "NEUROLOGY": "NEUROLOGY",
    "PATH": "PATHOLOGY", "RADIAT": "RADIATION", "ATOM": "ATOMIC", "SOLID": "SOLID",
    "APPL": "APPLIED", "THEOR": "THEORETICAL", "MATH": "MATHEMATICAL",
    "STAT": "STATISTICAL", "COMP": "COMPUTER", "SCI": "SCIENCE",
    "NAT": "NATURE", "PROC": "PROCEEDINGS", "ANN": "ANNALS", "ARCH": "ARCHIVES",
    "BULL": "BULLETIN", "REP": "REPORTS", "OPEN": "OPEN", "FRONT": "FRONTIERS",
    "PLOS": "PLOS", "BMC": "BMC", "ELIFE": "ELIFE", "SCI": "SCIENCE",
}

_CACHE = None


def _norm(s):
    if not s:
        return ""
    s = str(s).upper().strip()
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _expand(tokens):
    out = []
    for t in tokens:
        out.append(_ABBR.get(t, t))
    return out


def _load():
    global _CACHE
    if _CACHE is None:
        if not os.path.isfile(JCR_PATH):
            _CACHE = {}
            return _CACHE
        with open(JCR_PATH, "r", encoding="utf-8-sig") as f:
            _CACHE = json.load(f)
    return _CACHE


def match(journal):
    """返回匹配到的 JCR 字典或 None。"""
    if not journal:
        return None
    table = _load()
    n = _norm(journal)
    if not n:
        return None
    # 1) 精确匹配
    for k, v in table.items():
        if _norm(k) == n:
            return v
    # 2) 缩写展开后精确匹配
    qt = n.split()
    qe = _norm(" ".join(_expand(qt)))
    for k, v in table.items():
        if _norm(" ".join(_expand(_norm(k).split()))) == qe:
            return v
    # 3) 长查询（>=2 词）做包含匹配兜底
    if len(qt) >= 2:
        for k, v in table.items():
            nk = _norm(k)
            if nk and (n in nk or nk in n):
                return v
    return None


def resolve(journal):
    """返回 (matched_bool, dict_or_none)。"""
    return match(journal) is not None, match(journal)


if __name__ == "__main__":
    import sys
    for j in sys.argv[1:]:
        ok, r = resolve(j)
        print(j, "->", r if ok else "未匹配")
