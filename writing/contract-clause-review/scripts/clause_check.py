#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""clause_check.py — 合同条款树解析 + 立场台账核对（零依赖，纯本地，只读原件）。

本地化自 PerryLink/dsh-legal-clause v0.2.3 与 dsh-contract-stance v0.2.14（Apache-2.0）。
用法:
  python clause_check.py tree   <contract.txt> [--json out.json]
  python clause_check.py ledger <ledger.json>  [--config org.json] [--json out.json]
"""
import argparse
import json
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DISCLAIMER = ("免责声明：本报告只列字面差异与缺口，不构成法律意见；不判定合规、不认定责任、"
              "不建议是否签署。专业判断留给复核人。")

# ---------- 路径 A：条款树 ----------

PLAYBOOK = {
    "risk": {
        "confidentiality": ["保密", "机密", "商业秘密", "confidential", "secrecy", "non-disclosure", "nda"],
        "liability_limitation": ["责任限制", "限制责任", "赔偿上限", "责任上限", "间接损失", "后果性损失",
                                 "limitation of liability", "liability cap", "consequential"],
        "indemnification": ["赔偿", "补偿", "免责", "使不受损害", "indemn", "hold harmless", "defend"],
    },
    "control": {
        "termination": ["终止", "解除", "期满", "有效期", "存续", "terminat", "expir", "survive"],
        "assignment": ["转让", "分包", "权利义务转移", "assign", "transfer", "subcontract"],
        "governing_law": ["适用法律", "法律适用", "管辖法律", "governing law", "applicable law"],
        "dispute_resolution": ["争议", "纠纷", "仲裁", "诉讼", "管辖", "dispute", "arbitration", "litigation", "jurisdiction"],
    },
    "commercial": {
        "payment_terms": ["付款", "支付", "价款", "报酬", "发票", "账期", "payment", "invoice", "fee", "price"],
        "price_adjustment": ["调价", "价格调整", "涨价", "物价", "价格指数", "price adjustment", "escalation", "indexation"],
        "intellectual_property": ["知识产权", "专利", "商标", "著作权", "版权", "intellectual property", "patent", "trademark", "copyright"],
    },
    "performance": {
        "warranty": ["保证", "担保", "质保", "保修", "承诺", "质量", "现状提供", "陈述与保证", "warrant", "guarantee", "as is", "representation"],
        "data_protection": ["数据保护", "个人信息", "隐私", "数据安全", "data protection", "personal data", "privacy", "gdpr", "pii"],
    },
}
ALL_KEYS = [k for cat in PLAYBOOK.values() for k in cat]
KEY_CAT = {k: cat for cat, keys in PLAYBOOK.items() for k in keys}

NUM_RE = re.compile(
    r"^\s*(?:"
    r"第\s*(\d+|[零〇一二三四五六七八九十百千万两]+)\s*条\s*[.、:：]?\s*(.*)"
    r"|[(（]\s*(\d+|[零〇一二三四五六七八九十百千万两]+)\s*[)）]\s*[.、]?\s*(.*)"
    r"|(\d+(?:\.\d+){1,3})(?:\s*[.、)）:：]\s*|\s+|$)(.*)"
    r"|(\d+)\s*[.、)）:：]\s*(.*)"
    r")$"
)

CN_DIGITS = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4,
             "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
CN_UNITS = {"十": 10, "百": 100, "千": 1000}


def normalize_no(raw):
    if re.fullmatch(r"\d+(?:\.\d+)*", raw):
        return raw
    total, section, number = 0, 0, 0
    for ch in raw:
        if ch in CN_DIGITS:
            number = CN_DIGITS[ch]
        elif ch in CN_UNITS:
            section += (number or 1) * CN_UNITS[ch]
            number = 0
        elif ch == "万":
            total += (section + number) * 10000
            section, number = 0, 0
    return str(total + section + number)


def read_text(path):
    for enc in ("utf-8-sig", "gb18030"):
        try:
            with open(path, encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"[error] 无法解码文件（尝试 utf-8/gb18030 均失败）: {path}")


def split_clauses(text):
    clauses, cur = [], None
    top_no = None
    for line in text.splitlines():
        m = NUM_RE.match(line)
        if m:
            if m.group(1) is not None:
                no = normalize_no(m.group(1))
                title = m.group(2)
                top_no = no
            elif m.group(3) is not None:
                sub = normalize_no(m.group(3))
                title = m.group(4)
                # Nest parenthetical items beneath an active top-level clause to avoid false collisions
                no = f"{top_no}.{sub}" if top_no is not None else sub
            elif m.group(5) is not None:
                no = m.group(5)
                title = m.group(6)
            else:
                no = m.group(7)
                title = m.group(8)
                top_no = no
            cur = {"no": no, "title": title.strip(), "body_lines": []}
            clauses.append(cur)
        elif cur is not None and line.strip():
            cur["body_lines"].append(line.strip())
    for c in clauses:
        c["body"] = " ".join(c.pop("body_lines"))
    return clauses


def map_key(clause):
    title, body = clause["title"].lower(), clause["body"].lower()
    best, best_score = None, 0
    for key in ALL_KEYS:
        score = 0
        for kw in PLAYBOOK[KEY_CAT[key]][key]:
                kw_l = kw.lower()
                if kw_l in title:
                    score += 2
                if kw_l in body:
                    score += 1
        if score > best_score:
            best, best_score = key, score
    return (best if best_score > 0 else None), best_score


def clause_integrity(clauses):
    issues = []
    seen = {}
    for c in clauses:
        if c["no"] in seen:
            issues.append({"type": "duplicate", "no": c["no"]})
        seen[c["no"]] = seen.get(c["no"], 0) + 1
    tops = []
    for c in clauses:
        if "." not in c["no"]:
            tops.append(int(c["no"]))
    if len(tops) > 5000:
        issues.append({"type": "range", "no": f"顶级编号 {len(tops)} 个，超出扫描上限"})
        return issues
    for a, b in zip(tops, tops[1:]):
        if b != a + 1:
            issues.append({"type": "gap" if b > a + 1 else "out_of_order", "no": f"{a} -> {b}"})
    return issues


def run_tree(path, json_out):
    text = read_text(path)
    clauses = split_clauses(text)
    if not clauses:
        print("[error] E_CLAUSE_TREE_INVALID: 未找到任何行首编号条款（需 `1.` / `1.2` / `1)` 格式）。fail-closed，不猜测。")
        sys.exit(2)
    mapped, unresolved = [], []
    for c in clauses:
        key, score = map_key(c)
        item = {"no": c["no"], "title": c["title"][:60], "key": key, "score": score}
        (mapped if key else unresolved).append(item)
    present = sorted({i["key"] for i in mapped})
    missing = [k for k in ALL_KEYS if k not in present]
    coverage = round(len(present) / len(ALL_KEYS) * 100)
    integrity = clause_integrity(clauses)
    result = {
        "mode": "tree", "file": path, "clauseCount": len(clauses),
        "unresolvedCount": len(unresolved), "coverage": coverage,
        "present": present, "missing": missing,
        "integrityIssues": integrity, "clauses": mapped, "unresolved": unresolved,
    }
    print(f"# 条款树报告 — {path}")
    print(f"- 条款数: {len(clauses)}　未映射: {len(unresolved)}　12键覆盖: {len(present)}/12 ({coverage}%)")
    print(f"- 缺失键: {', '.join(missing) if missing else '无'}")
    print(f"- 编号问题: {len(integrity)} 条" + ("" if not integrity else " → " + "; ".join(f"{i['type']}@{i['no']}" for i in integrity)))
    print("\n| 条款号 | 标题 | 映射键 |")
    print("|---|---|---|")
    for i in mapped:
        print(f"| {i['no']} | {i['title']} | {i['key']} |")
    for i in unresolved:
        print(f"| {i['no']} | {i['title']} | (unresolved) |")
    print("\n" + DISCLAIMER)
    if json_out:
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n[json] {json_out}")


# ---------- 路径 B：立场台账 ----------

DEFAULT_CONDITION_VALUES = ["是", "y", "yes", "true", "必保", "√"]
DEFAULT_PLACEHOLDERS = ["xx", "【", "】", "{{", "}}", "todo", "tbd", "待填", "占位", "___"]

CS_FIELDS = {
    "条款号": "no", "条款主题": "topic", "条款原文": "text", "本方立场": "stance",
    "风险等级": "riskLevel", "风险说明": "riskNote", "退让底线": "fallback",
    "是否必保": "mustKeep", "谈判责任人": "owner",
}


def norm_col(name):
    return re.sub(r"[\s_\-]", "", str(name)).lower()


FIELD_ALIASES = {
    "条款号": ["no", "clauseNo", "clauseNumber", "clauseId", "articleNo"],
    "条款主题": ["topic", "clauseTopic", "subject", "title"],
    "条款原文": ["text", "clauseText", "originalText", "clauseContent", "content"],
    "本方立场": ["stance", "ourStance", "position", "ourPosition"],
    "风险等级": ["riskLevel", "risk"],
    "风险说明": ["riskNote", "riskDescription", "riskRemark"],
    "退让底线": ["fallback", "bottomLine", "fallbackPosition"],
    "是否必保": ["mustKeep", "required", "isRequired"],
    "谈判责任人": ["owner", "negotiator", "responsiblePerson"],
}


def get_field(row, cn_name):
    canonical = CS_FIELDS.get(cn_name)
    if canonical is None:
        for cn, en in CS_FIELDS.items():
            if norm_col(cn) == norm_col(cn_name) or norm_col(en) == norm_col(cn_name):
                cn_name, canonical = cn, en
                break
    targets = {norm_col(cn_name)}
    if canonical:
        targets.add(norm_col(canonical))
    for alias in FIELD_ALIASES.get(cn_name, ()):
        targets.add(norm_col(alias))
    for k, v in row.items():
        if norm_col(k) in targets:
            return v
        mapped = CS_FIELDS.get(k)
        if mapped and norm_col(mapped) in targets:
            return v
    return None


def run_ledger(path, config_path, json_out):
    with open(path, encoding="utf-8-sig") as f:
        ledger = json.load(f)
    cfg = {}
    if config_path:
        with open(config_path, encoding="utf-8-sig") as f:
            cfg = json.load(f)
    stance_values = cfg.get("stanceValues", [])
    risk_levels = cfg.get("riskLevels", [])
    condition_values = [v.lower() for v in cfg.get("conditionValues", DEFAULT_CONDITION_VALUES)]
    placeholders = [p.lower() for p in cfg.get("placeholderTerms", DEFAULT_PLACEHOLDERS)]

    issues, skipped = [], []

    def add(rule, sev, row, field, found, expected, fix):
        issues.append({"id": f"{rule}@r{row}.{field}", "ruleId": rule, "severity": sev,
                       "locator": {"row": row, "field": field},
                       "found": found, "expected": expected, "fix": fix})

    # CS-006 表头
    for fld in ("contractName", "party"):
        if not str(ledger.get(fld, "")).strip():
            add("CS-006", "warn", 0, fld, f"表头「{fld}」为空", f"「{fld}」应写明", "补填合同名称/本方主体，否则立场无法追溯到具体交易")

    rows = ledger.get("rows", [])
    seen_no = {}
    for idx, row in enumerate(rows, 1):
        no = str(get_field(row, "条款号") or "").strip()
        text = str(get_field(row, "条款原文") or "").strip()
        stance = str(get_field(row, "本方立场") or "").strip()
        risk = str(get_field(row, "风险等级") or "").strip()
        fallback = str(get_field(row, "退让底线") or "").strip()
        must = str(get_field(row, "是否必保") or "").strip()
        owner = str(get_field(row, "谈判责任人") or "").strip()

        # CS-001 条款原文
        if not text:
            add("CS-001", "warn", idx, "text", f"第 {idx} 行「条款原文」为空", "「条款原文」应摘录", "补填条款原文；本条只核对是否摘录，不判断条款是否可接受")
        # CS-002 立场口径
        if stance_values:
            if stance and stance not in stance_values:
                add("CS-002", "info", idx, "stance", f"立场「{stance}」不在机构清单", f"应取自 {stance_values}", "改用机构口径取值，或把该值登记进口径清单")
        else:
            skipped.append({"ruleId": "CS-002", "reason": "机构立场清单未配置，规则未执行（不是「无差异」）"})
        # CS-003 风险等级口径
        if risk_levels:
            if risk and risk not in risk_levels:
                add("CS-003", "info", idx, "riskLevel", f"风险等级「{risk}」不在机构清单", f"应取自 {risk_levels}", "改用机构口径取值，或把该值登记进口径清单")
        else:
            skipped.append({"ruleId": "CS-003", "reason": "机构风险等级清单未配置，规则未执行（不是「无差异」）"})
        # CS-004 必保条款
        if must.lower() in condition_values:
            if not fallback:
                add("CS-004", "warn", idx, "fallback", f"第 {idx} 条标记必保但未写退让底线", "必保条款应写明可让到的底线", "补填退让底线；本条不判断底线是否合理")
            if not owner:
                add("CS-004", "warn", idx, "owner", f"第 {idx} 条标记必保但未写谈判责任人", "必保条款应写明责任人", "补填谈判责任人")
        # CS-005 条款号唯一
        key = re.sub(r"\s+", "", no)
        if key:
            if key in seen_no:
                add("CS-005", "warn", idx, "no", f"条款号「{no}」与第 {seen_no[key]} 行重复", "条款号在台账内唯一", "多轮谈判稿请用版本栏区分，不要重复条款号")
            else:
                seen_no[key] = idx
        # CS-007 占位符
        if text:
            low = text.lower()
            hits = [p for p in placeholders if p in low]
            if hits:
                add("CS-007", "warn", idx, "text", f"条款原文残留占位符 {hits}", "原文应为定稿摘录", "替换占位符后再核对")

    # 去重 skipped（每规则一条）
    seen_skip = set()
    skipped = [s for s in skipped if not (s["ruleId"] in seen_skip or seen_skip.add(s["ruleId"]))]

    counts = {"error": 0, "warn": 0, "info": 0}
    for i in issues:
        counts[i["severity"]] += 1
    result = {"mode": "ledger", "file": path, "summary": counts,
              "issueCount": len(issues), "skippedCount": len(skipped),
              "issues": issues, "skipped": skipped}

    print(f"# 立场台账核对 — {path}")
    print(f"- issues: {len(issues)}（error {counts['error']} / warn {counts['warn']} / info {counts['info']}）　skipped: {len(skipped)}")
    if issues:
        print("\n| 规则 | 级别 | 位置 | 发现 | 期望 | 建议 |")
        print("|---|---|---|---|---|---|")
        for i in issues:
            loc = f"行{i['locator']['row']}·{i['locator']['field']}"
            print(f"| {i['ruleId']} | {i['severity']} | {loc} | {i['found']} | {i['expected']} | {i['fix']} |")
    if skipped:
        print("\n**skipped（未执行的检查，不得读作「没有问题」）**")
        for s in skipped:
            print(f"- {s['ruleId']}: {s['reason']}")
    print("\n" + DISCLAIMER)
    if json_out:
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n[json] {json_out}")


def main():
    ap = argparse.ArgumentParser(description="合同条款树 / 立场台账 本地静态审查")
    sub = ap.add_subparsers(dest="mode", required=True)
    t = sub.add_parser("tree", help="合同纯文本 → 条款树 + 12键覆盖 + 编号完整性")
    t.add_argument("file")
    t.add_argument("--json")
    l = sub.add_parser("ledger", help="立场台账 JSON → CS-001~007 差异清单")
    l.add_argument("file")
    l.add_argument("--config", help="机构口径 JSON: stanceValues/riskLevels/conditionValues/placeholderTerms")
    l.add_argument("--json")
    args = ap.parse_args()
    if args.mode == "tree":
        run_tree(args.file, args.json)
    else:
        run_ledger(args.file, args.config, args.json)


if __name__ == "__main__":
    main()
