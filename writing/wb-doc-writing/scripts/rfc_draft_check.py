#!/usr/bin/env python3
"""RFC 体裁结构门禁：按 RFC 7322 §4 要素骨架与 BCP 14（RFC 2119/8174）关键词规则审一份草稿。

用法：python3 rfc_draft_check.py draft.md [--json] [--self-test]
退出码：0 = 无违例；1 = 有违例；2 = 无法解析（文件缺失/不可读）。
"""
import argparse
import json
import re
import sys

FRONT_REQUIRED = ["abstract", "table of contents", "introduction"]
FRONT_EDITOR = ["status of this memo", "copyright"]
BODY_ORDER = [
    "introduction",
    "requirements language",
    "iana considerations",
    "internationalization considerations",
    "security considerations",
    "references",
]
CAPS_KEYWORDS = ("MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
                 "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED",
                 "MAY", "OPTIONAL")
HEADING_RE = re.compile(r"^\s*(?:#+\s*)?([0-9]+(?:\.[0-9]+)*\.?\s*)?([A-Za-z][A-Za-z0-9' \-]{1,60}?)\s*$")


def _norm(title):
    t = title.strip().lower()
    t = re.sub(r"^[0-9.]+\s*", "", t)
    return t


def headings(lines):
    out = []
    for i, line in enumerate(lines):
        raw = line.strip()
        if not raw or len(raw) > 70:
            continue
        m = HEADING_RE.match(raw)
        if not m:
            continue
        title = _norm(m.group(2))
        if title in ("references", "normative references", "informative references"):
            out.append((i, title))
            continue
        if title in BODY_ORDER or title in FRONT_REQUIRED or title in FRONT_EDITOR:
            out.append((i, title))
        elif title.startswith(("appendix", "acknowledg", "contributor", "author")):
            out.append((i, title))
    return out


def audit(text):
    lines = text.splitlines()
    heads = headings(lines)
    names = [h[1] for h in heads]
    issues = []

    def add(code, detail):
        issues.append({"code": code, "detail": detail})

    # 1. 前置要素
    for req in FRONT_REQUIRED:
        if req not in names:
            add("MISSING_FRONT", "缺前置要素：%s" % req)
    if "status of this memo" not in names and "rfc editor" not in text.lower():
        add("MISSING_FRONT", "缺 Status of This Memo，且未声明由 RFC Editor 提供")

    # 2. 正文顺序（body 之外必需、body 之内强荐，统一报 ORDER，级别在 detail 里区分）
    present = [(names.index(n), n) for n in BODY_ORDER if n in names]
    for (ia, a), (ib, b) in zip(present, present[1:]):
        if ia > ib:
            add("ORDER", "%s 出现在 %s 之后" % (b, a))
    if "table of contents" in names and "introduction" in names:
        if names.index("table of contents") > names.index("introduction"):
            add("ORDER", "Table of Contents 出现在 Introduction 之后")

    # 3. BCP 14 引用与全大写
    upper_hits = sum(len(re.findall(r"\b%s\b" % k.replace(" ", r"\s"), text)) for k in CAPS_KEYWORDS)
    if upper_hits and "requirements language" not in names:
        add("BCP14_NO_REQUIREMENTS_SECTION", "用了 %d 处全大写关键词却无 Requirements Language 段" % upper_hits)
    if "requirements language" in names:
        window = "\n".join(lines[_section_span(lines, heads, "requirements language")[0]:
                                _section_span(lines, heads, "requirements language")[1]])
        if "2119" not in window:
            add("BCP14_UNCITED", "Requirements Language 段未引 RFC 2119")
        elif "8174" not in window:
            add("BCP14_UNCITED", "Requirements Language 段只引 RFC 2119，未引 RFC 8174")

    # 4. 小写关键词混用：有 BCP 14 段时，小写 must/should/may 与同段中文强制语并用即提示
    if "requirements language" in names:
        for i, line in enumerate(lines):
            if re.search(r"\b(must|should|may)\b", line) and re.search(r"(必须|严禁|应当|不得)", line):
                add("LOWER_MIXED_CASE", "第 %d 行小写关键词与强制语混用，无规范约束力" % (i + 1))

    # 5. References 二分与标签格式
    tags = re.findall(r"\[(RFC|BCP|STD|I-D)\s[0-9A-Za-z]+\]", text)
    if tags:
        add("TAG_SPACE", "引用标签含空格，应写 [RFC2119] 形式：%s" % tags[0])
    if "references" in names:
        has_split = "normative references" in names or "informative references" in names
        has_cite = re.search(r"\[RFC\d+\]", text) is not None
        if has_cite and not has_split and len(re.findall(r"\[RFC\d+\]", text)) >= 2:
            add("REFERENCES_NOT_SPLIT", "References 未拆 Normative/Informative 两个子节")

    # 6. TBD 与缺口标记
    if re.search(r"\bTBD[0-9]*\b", text) and "iana considerations" not in names:
        add("TBD_UNREGISTERED", "出现 TBD 待分配值却无 IANA Considerations 段")
    if re.search(r"\[\s*(source|input) wanted", text) or re.search(r"\bTODO\b", text):
        add("UNFILLED_PLACEHOLDER", "交付稿仍留缺口标记或 TODO")
    return {"issues": issues, "sections": names}


def _section_span(lines, heads, name):
    idx = [i for i, n in zip(range(len(heads)), [h[1] for h in heads]) if n == name]
    if not idx:
        return (0, 0)
    pos = [h[0] for h in heads]
    k = [j for j, h in enumerate(heads) if h[1] == name][0]
    start = pos[k] + 1
    end = pos[k + 1] if k + 1 < len(pos) else len(lines)
    return (start, end)


GOOD = """Title
Abstract
Status of This Memo
Copyright Notice
Table of Contents
1. Introduction
2. Requirements Language
   The key words "MUST" are to be interpreted as described in BCP 14 [RFC2119] [RFC8174]
   when, and only when, they appear in all capitals.
3. Specification
   A server MUST reject unknown frames.
4. IANA Considerations
   No values are assigned.
5. Security Considerations
   No impact.
6. References
Normative References
   [RFC2119] Bradner, S., Key words
Informative References
   [RFC8174] Leiba, B., Clarification
Appendix A
Acknowledgements
Author's Address
"""

NO_REQ = GOOD.replace("2. Requirements Language", "2. Overview").replace(
    '   The key words "MUST" are to be interpreted as described in BCP 14 [RFC2119] [RFC8174]\n'
    '   when, and only when, they appear in all capitals.\n', "")
UNCITED = GOOD.replace("[RFC2119] [RFC8174]", "[see the usual conventions]")
MISORDER = GOOD.replace("4. IANA Considerations", "TMP").replace(
    "5. Security Considerations", "4. IANA Considerations").replace("TMP", "5. Security Considerations")
ONEREF = GOOD.replace("6. References\nNormative References", "6. References").replace(
    "Informative References\n   [RFC8174] Leiba, B., Clarification", "   [RFC8174] Leiba, B., Clarification")
TAGSPACE = GOOD.replace("[RFC2119] Bradner", "[RFC 2119] Bradner")
TBD = GOOD.replace("No values are assigned.", "Registry value TBD1 is requested.").replace(
    "4. IANA Considerations", "4. Registry")
PLACEHOLDER = GOOD + "\n**[input wanted: the throughput claim]**\n"
NOFRONT = GOOD.replace("Abstract\n", "")
MIXED = GOOD.replace("   A server MUST reject unknown frames.",
                     "   A server MUST reject unknown frames; it must also 必须 log the drop.")
CASES = [
    ("good", GOOD, []),
    ("no_req_lang", NO_REQ, ["BCP14_NO_REQUIREMENTS_SECTION"]),
    ("uncited", UNCITED, ["BCP14_UNCITED"]),
    ("misorder", MISORDER, ["ORDER"]),
    ("one_ref_section", ONEREF, ["REFERENCES_NOT_SPLIT"]),
    ("tag_space", TAGSPACE, ["TAG_SPACE"]),
    ("tbd_no_iana", TBD, ["TBD_UNREGISTERED"]),
    ("placeholder", PLACEHOLDER, ["UNFILLED_PLACEHOLDER"]),
    ("no_front", NOFRONT, ["MISSING_FRONT"]),
    ("mixed_case", MIXED, ["LOWER_MIXED_CASE"]),
]


def self_test():
    ok = 0
    total = 0
    for name, text, expect in CASES:
        res = audit(text)
        codes = [i["code"] for i in res["issues"]]
        total += 1
        if sorted(set(codes)) == sorted(set(expect)):
            ok += 1
        else:
            print("FAIL %s: got %s want %s" % (name, codes, expect))
    print("rfc_draft_check self-test: %d/%d passed" % (ok, total))
    return 0 if ok == total else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.draft:
        print("usage: rfc_draft_check.py draft.md [--json] [--self-test]", file=sys.stderr)
        return 2
    try:
        text = open(a.draft, encoding="utf-8").read()
    except OSError as e:
        print("cannot read: %s" % e, file=sys.stderr)
        return 2
    res = audit(text)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for i in res["issues"]:
            print("%s: %s" % (i["code"], i["detail"]))
        print("issues=%d" % len(res["issues"]))
    return 1 if res["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
