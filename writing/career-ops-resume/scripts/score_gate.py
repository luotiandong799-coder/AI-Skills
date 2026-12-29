#!/usr/bin/env python3
"""10 维加权打分的可复算闸门：N/A 归一、一位小数、判决边界闭区间。

用法：
  python3 scripts/score_gate.py --record record.json   # 有违例退出码 1
  python3 scripts/score_gate.py --self-test            # 12 组样本
"""
import argparse
import json
import sys

NA_HINTS = ("查不到", "未知", "无数据", "未公开", "不适用", "缺失", "没有口碑", "无口碑")
NON_SCORE_NAMES = {"红线", "硬红线", "A", "B", "C", "D", "E", "F", "G", "H",
                   "legitimacy", "legit", "Block A", "Block E", "Block F"}
BAND = 4.00


def _decimals(n):
    s = ("%.6f" % n).rstrip("0").rstrip(".")
    return len(s.split(".")[1]) if "." in s else 0


def audit(rec):
    issues = []

    def add(code, msg):
        issues.append({"code": code, "msg": msg})

    if not isinstance(rec, dict):
        return [{"code": "RECORD_INVALID", "msg": "record 必须是 JSON 对象"}]
    dims = rec.get("dims")
    if not isinstance(dims, list) or not dims:
        return [{"code": "RECORD_INVALID", "msg": "dims 缺失或为空"}]

    wsum = 0.0
    valid_w = 0.0
    weighted = 0.0
    for i, d in enumerate(dims):
        if not isinstance(d, dict):
            add("RECORD_INVALID", "第 %d 个维度不是对象" % (i + 1))
            continue
        name = str(d.get("dim") or "").strip()
        if name in NON_SCORE_NAMES:
            add("NON_SCORE_BLOCK", "%s 是文本块/红线，不是评分维度，禁平均进总分" % name)
        w = d.get("weight")
        if not isinstance(w, (int, float)) or isinstance(w, bool) or w <= 0:
            add("WEIGHT_INVALID", "%s 权重非法：%r" % (name, w))
            w = 0.0
        wsum += w
        score = d.get("score")
        basis = str(d.get("basis") or "").strip()
        if score is None:
            if not basis or len(basis) < 2:
                add("NA_NO_REASON", "%s 记 N/A 但没写原因" % name)
            continue
        if isinstance(score, bool) or not isinstance(score, int):
            add("SCORE_NOT_INT", "%s 维度分必须是整数或 N/A：%r" % (name, score))
            continue
        if not 1 <= score <= 5:
            add("SCORE_OUT_OF_RANGE", "%s 维度分越界：%r" % (name, score))
            continue
        if not basis:
            add("MISSING_BASIS", "%s 给了 %d 分但没写依据" % (name, score))
        if any(h in basis for h in NA_HINTS):
            add("NA_AS_NUMBER", "%s 依据写着「%s」，属缺证据，必须记 N/A 不得填 %d"
                % (name, basis[:16], score))
        valid_w += w
        weighted += score * w

    if valid_w <= 0:
        add("TOTAL_UNDEFINED", "没有可评维度，总分无从计算")
        return issues

    calc = weighted / valid_w
    total = rec.get("total")
    if not isinstance(total, (int, float)) or isinstance(total, bool):
        add("TOTAL_MISSING", "缺 total")
        total = calc
    if _decimals(total) > 1:
        add("TOTAL_NOT_ONE_DECIMAL", "总分 %r 超过一位小数，须 half-up 到 X.X/5" % total)
    if abs(total - calc) > 0.05:
        add("TOTAL_RECALC", "声明 %r 与归一复算 %.3f 不符（N/A 维未剥离分母？）"
            % (total, calc))
    verdict = str(rec.get("verdict") or "").strip()
    if verdict:
        should = "放行" if calc >= BAND else "劝退"
        if verdict != should:
            add("BAND_MISMATCH", "复算 %.3f → %s，声明判决「%s」（4.00 含等号归放行）"
                % (calc, should, verdict))
    elif verdict == "":
        add("VERDICT_MISSING", "缺判决")
    return issues


CASES = [
    ("good_na_normalized", {
        "dims": [
            {"dim": "北极星对齐", "score": 5, "weight": 0.25, "basis": "JD 职能与我方向一致"},
            {"dim": "CV 匹配度", "score": 4, "weight": 0.15, "basis": "简历第 3 段覆盖 4/5 要求"},
            {"dim": "级别", "score": 3, "weight": 0.15, "basis": "JD 暗示 P6，我是 P5"},
            {"dim": "薪资", "score": None, "weight": 0.15, "basis": "JD 未标薪资，看准网查不到该岗"},
            {"dim": "流程速度", "score": 4, "weight": 0.05, "basis": "HR 说两周出结果"},
            {"dim": "工时与生活", "score": 5, "weight": 0.10, "basis": "JD 写明双休"},
            {"dim": "公司稳定性", "score": 4, "weight": 0.10, "basis": "上市公司近三年无裁员"},
            {"dim": "成长路径", "score": 4, "weight": 0.10, "basis": "有明确晋升答辩"},
            {"dim": "技术栈现代度", "score": 4, "weight": 0.05, "basis": "用主流云原生栈"},
            {"dim": "文化信号", "score": 4, "weight": 0.05, "basis": "脉脉口碑偏中性偏正"},
        ],
        "total": 4.2, "verdict": "放行"}, []),
    ("good_reject", {
        "dims": [
            {"dim": "北极星对齐", "score": 3, "weight": 0.25, "basis": "方向偏硬件采购"},
            {"dim": "CV 匹配度", "score": 3, "weight": 0.15, "basis": "只覆盖 2/5 要求"},
            {"dim": "级别", "score": 3, "weight": 0.15, "basis": "平级"},
            {"dim": "薪资", "score": 3, "weight": 0.15, "basis": "低于期望 20%"},
            {"dim": "流程速度", "score": 3, "weight": 0.05, "basis": "一个月"},
            {"dim": "工时与生活", "score": 3, "weight": 0.10, "basis": "大小周"},
            {"dim": "公司稳定性", "score": 3, "weight": 0.10, "basis": "去年裁员一轮"},
            {"dim": "成长路径", "score": 3, "weight": 0.10, "basis": "无晋升通道"},
            {"dim": "技术栈现代度", "score": 3, "weight": 0.05, "basis": "老旧 ERP"},
            {"dim": "文化信号", "score": 3, "weight": 0.05, "basis": "匿名区骂加班"},
        ],
        "total": 3.0, "verdict": "劝退"}, []),
    ("na_as_number", {
        "dims": [{"dim": "薪资", "score": 3, "weight": 1.0, "basis": "薪资区间查不到，给中间 3 分"}],
        "total": 3.0, "verdict": "劝退"}, ["NA_AS_NUMBER"]),
    ("score_not_int", {
        "dims": [{"dim": "CV 匹配度", "score": 3.5, "weight": 1.0, "basis": "覆盖一半"}],
        "total": 3.5, "verdict": "劝退"}, ["SCORE_NOT_INT"]),
    ("missing_basis", {
        "dims": [{"dim": "文化信号", "score": 4, "weight": 1.0, "basis": ""}],
        "total": 4.0, "verdict": "放行"}, ["MISSING_BASIS"]),
    ("na_no_reason", {
        "dims": [{"dim": "薪资", "score": None, "weight": 1.0, "basis": ""}],
        "total": 4.0, "verdict": "放行"}, ["NA_NO_REASON"]),
    ("weight_invalid", {
        "dims": [{"dim": "北极星对齐", "score": 4, "weight": 0, "basis": "方向一致"}],
        "total": 4.0, "verdict": "放行"}, ["WEIGHT_INVALID", "TOTAL_UNDEFINED"]),
    ("total_recalc", {
        "dims": [{"dim": "北极星对齐", "score": 5, "weight": 0.50, "basis": "方向完全一致"},
                 {"dim": "CV 匹配度", "score": 4, "weight": 0.50, "basis": "覆盖多数"}],
        "total": 2.4, "verdict": "劝退"}, ["TOTAL_RECALC"]),
    ("not_one_decimal", {
        "dims": [{"dim": "CV 匹配度", "score": 3, "weight": 1.0, "basis": "覆盖 3/5"}],
        "total": 2.75, "verdict": "劝退"}, ["TOTAL_NOT_ONE_DECIMAL"]),
    ("band_false_pass", {
        "dims": [{"dim": "北极星对齐", "score": 4, "weight": 0.99, "basis": "方向一致"},
                 {"dim": "技术栈现代度", "score": 1, "weight": 0.01, "basis": "旧栈"}],
        "total": 4.0, "verdict": "放行"}, ["BAND_MISMATCH"]),
    ("non_score_block", {
        "dims": [{"dim": "Block E", "score": 5, "weight": 0.50, "basis": "给了 Top5 修改点"},
                 {"dim": "北极星对齐", "score": 4, "weight": 0.50, "basis": "方向一致"}],
        "total": 4.5, "verdict": "放行"}, ["NON_SCORE_BLOCK"]),
]


def self_test():
    ok = 0
    for name, rec, expect in CASES:
        got = [i["code"] for i in audit(rec)]
        if expect:
            good = all(c in got for c in expect)
        else:
            good = got == []
        ok += 1 if good else 0
        print("%-22s %s got=%s" % (name, "PASS" if good else "FAIL", got))
    print("score_gate self-test: %d/%d passed" % (ok, len(CASES)))
    assert ok == len(CASES), "self-test 未全通过"
    # 非恒真断言：合法 record 与被改写 record 结论必须不同
    good_rec = CASES[0][1]
    bad_rec = dict(good_rec, verdict="劝退")
    assert audit(good_rec) == [] and [i["code"] for i in audit(bad_rec)] == ["BAND_MISMATCH"]
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.record:
        ap.print_help()
        return 2
    with open(a.record, encoding="utf-8") as f:
        rec = json.load(f)
    issues = audit(rec)
    for i in issues:
        print("[%s] %s" % (i["code"], i["msg"]))
    print("issues=%d" % len(issues))
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
