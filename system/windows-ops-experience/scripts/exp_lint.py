#!/usr/bin/env python3
"""exp_lint - gate for the windows-ops-experience experience library.

Why this exists: SKILL.md declares a seven-field record shape
(scene -> best method -> pitfalls -> past failure+fix -> priority weight ->
verification status -> updated) and asks the loop to raise/lower the priority
of a method after comparing it with history. But the seeded entries carry no
priority weight at all, so "raise/lower priority" has nowhere to land and the
loop silently degrades into an append-only log.

Two modes, deliberately asymmetric:
  --plan  strict  : an entry you are about to append/rewrite must be complete.
  --file  lenient : a whole-library audit; entries written before this rule
                    existed are reported as LEGACY_* warnings, not failures.
  --file  --strict: the same audit, but legacy gaps become failures (use it on
                    a single entry, or when you decide to migrate the library).

Usage:
  python3 exp_lint.py --plan /tmp/new_entry.md
  python3 exp_lint.py --file experience.md
  python3 exp_lint.py --file experience.md --strict
  python3 exp_lint.py --self-test
  python3 exp_lint.py --json ...

Exit code: 0 = OK (warnings allowed unless --strict), 1 = STOP, 2 = usage error.
"""

import json
import re
import sys

FIELDS = ("场景", "最优方法", "易错点", "历史失败", "优先级权重", "验证状态", "更新")
STATUS_PREFIX = ("实测", "待验证")
ENTRY_HEAD = re.compile(r"^###\s+(E\d+)\b(.*)$")
FIELD_LINE = re.compile(r"^[-*]\s*\*{0,2}(场景|最优方法|易错点|历史失败|优先级权重|验证状态|更新)\*{0,2}\s*[：:]\s*(.*)$")


def parse_entries(text):
    """Return [{id, title, raw, fields{name: value}}] in file order."""
    entries = []
    cur = None
    for line in text.splitlines():
        m = ENTRY_HEAD.match(line.rstrip())
        if m:
            cur = {"id": m.group(1), "title": m.group(2).strip(), "lines": []}
            entries.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("## ") or line.strip() == "---":
            cur = None
            continue
        cur["lines"].append(line)
    out = []
    for e in entries:
        fields = {}
        for line in e["lines"]:
            fm = FIELD_LINE.match(line.strip())
            if fm and fm.group(1) not in fields:
                fields[fm.group(1)] = fm.group(2).strip()
        out.append({"id": e["id"], "title": e["title"], "raw": "\n".join(e["lines"]), "fields": fields})
    return out


def _weight(value):
    token = value.split()[0] if value and value.split() else ""
    try:
        return float(token)
    except (TypeError, ValueError):
        return None


def validate_entry(entry, strict):
    """Return list of (code, detail). Codes starting with LEGACY_ are warnings."""
    v = []
    f = entry.get("fields", {})
    eid = entry.get("id", "?")
    for name in FIELDS:
        if name not in f:
            v.append(("MISSING_FIELD" if strict else "LEGACY_MISSING", "%s:%s" % (eid, name)))
            continue
        if not f[name]:
            v.append(("EMPTY_FIELD", "%s:%s" % (eid, name)))
    if "优先级权重" in f and f["优先级权重"]:
        w = _weight(f["优先级权重"])
        if w is None:
            v.append(("BAD_WEIGHT", "%s:%s" % (eid, f["优先级权重"])))
        elif not 0.0 <= w <= 1.0:
            v.append(("BAD_WEIGHT_RANGE", "%s:%s" % (eid, f["优先级权重"])))
    if f.get("验证状态") and not f["验证状态"].startswith(STATUS_PREFIX):
        v.append(("BAD_STATUS", "%s:%s" % (eid, f["验证状态"])))
    return v


def audit(entries, strict):
    """Library-level checks: duplicate ids, duplicate scene keys, then per-entry."""
    v = []
    seen_ids = set()
    seen_scene = {}
    for e in entries:
        eid = e.get("id", "?")
        if eid in seen_ids:
            v.append(("DUP_ENTRY_ID", eid))
        seen_ids.add(eid)
        scene = e.get("fields", {}).get("场景", "")
        key = re.sub(r"[\s，,。.;；:：]+", "", scene)[:24]
        if key:
            if key in seen_scene:
                v.append(("DUP_SCENE", "%s~%s" % (seen_scene[key], eid)))
            else:
                seen_scene[key] = eid
        v.extend(validate_entry(e, strict))
    return v


def verdict(violations):
    stops = [c for c in violations if not c[0].startswith("LEGACY_")]
    warns = [c for c in violations if c[0].startswith("LEGACY_")]
    return ("STOP" if stops else "OK"), stops, warns


def run(argv):
    if "--self-test" in argv:
        return self_test()
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    strict = "--strict" in argv
    as_json = "--json" in argv
    if "--plan" in argv:
        path = argv[argv.index("--plan") + 1]
        entries = parse_entries(open(path, encoding="utf-8").read())
        violations = audit(entries, True) if entries else [("MISSING_ENTRY", path)]
    elif "--file" in argv:
        path = argv[argv.index("--file") + 1]
        entries = parse_entries(open(path, encoding="utf-8").read())
        violations = audit(entries, strict) if entries else [("MISSING_ENTRY", path)]
    else:
        print("usage: exp_lint.py --plan <entry.md> | --file <experience.md> [--strict] [--json] | --self-test", file=sys.stderr)
        return 2
    verdict_s, stops, warns = verdict(violations)
    if as_json:
        print(json.dumps({"verdict": verdict_s,
                          "stops": [list(c) for c in stops],
                          "warnings": [list(c) for c in warns],
                          "entries": len(entries)}, ensure_ascii=False, indent=1))
    else:
        print("%s entries=%d stops=%d warnings=%d" % (verdict_s, len(entries), len(stops), len(warns)))
        for code, detail in stops + warns:
            print("  %-18s %s" % (code, detail))
    return 0 if verdict_s == "OK" else 1


GOOD = """### E9 新增经验样例
- 场景：把网页表格搬进 Excel 并保留列宽
- 最优方法：先 `Clipboard` 复制整表 → Excel 选择性粘贴 → 再调列宽（why：避免逐格 Type 触发中文丢失）
- 易错点：整表粘贴会把日期转成文本格式
- 历史失败：2026-12-31 逐格输入中文字符丢失，改整表粘贴后实测通过
- 优先级权重：0.7
- 验证状态：实测
- 更新：2026-12-31
"""


def _var(pairs):
    text = GOOD
    for old, new in pairs:
        text = text.replace(old, new)
    return text


def self_test():
    cases = [
        ("good", GOOD, True, "OK", None),
        ("missing-pitfall", _var([("- 易错点：", "- 注意：")]), True, "STOP", "MISSING_FIELD"),
        ("legacy-missing", _var([("- 易错点：", "- 注意：")]), False, "OK", "LEGACY_MISSING"),
        ("empty-scene", _var([("场景：把网页表格搬进 Excel 并保留列宽", "场景：")]), True, "STOP", "EMPTY_FIELD"),
        ("bad-weight", _var([("优先级权重：0.7", "优先级权重：高")]), True, "STOP", "BAD_WEIGHT"),
        ("weight-range", _var([("优先级权重：0.7", "优先级权重：1.7")]), True, "STOP", "BAD_WEIGHT_RANGE"),
        ("bad-status", _var([("验证状态：实测", "验证状态：大概可以")]), True, "STOP", "BAD_STATUS"),
        ("dup-id", GOOD + "\n" + GOOD.replace("E9", "E9"), True, "STOP", "DUP_ENTRY_ID"),
        ("dup-scene", GOOD + "\n" + GOOD.replace("E9", "E10"), True, "STOP", "DUP_SCENE"),
        ("legacy-no-weight", _var([("- 优先级权重：0.7\n", "")]), False, "OK", "LEGACY_MISSING"),
        ("strict-no-weight", _var([("- 优先级权重：0.7\n", "")]), True, "STOP", "MISSING_FIELD"),
    ]
    passed = 0
    for name, payload, strict, want, code in cases:
        entries = parse_entries(payload)
        got, stops, warns = verdict(audit(entries, strict))
        codes = [c[0] for c in stops + warns]
        ok = got == want and (code is None or code in codes)
        passed += 1 if ok else 0
        print("%-17s want=%-4s got=%-4s codes=%s" % (name, want, got, codes))
    print("self-test %d/%d" % (passed, len(cases)))
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
