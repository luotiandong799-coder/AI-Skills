#!/usr/bin/env python3
"""归档方案的目标名写前校验（Windows）。

用法：
  python3 filing_name_check.py --plan plan.json        # 退出码 1 = 存在 reject
  python3 filing_name_check.py --self-test
plan.json: {"existing": ["D:/论文/数据/a.docx", ...],
            "rows": [{"src": "...", "target": "D:/论文/数据/拣选数据.xlsx"}]}
"""
import argparse
import json
import os
import sys
import unicodedata

ILLEGAL = set('<>:"/\\|?*')
RESERVED = {"con", "prn", "aux", "nul", "conin$", "conout$"} | {
    f"com{i}" for i in "0123456789" + "²³¹"
} | {f"lpt{i}" for i in "0123456789" + "²³¹"}
MAX_PATH = 260


def _stem(name):
    """Windows 判定保留名只看第一个点之前的主干：NUL.tar.gz 等价于 NUL。"""
    return name.split(".")[0].strip().lower()


def _key(path):
    """批内撞名键：不区分大小写 + NFC 折叠（Windows 大小写不敏感、保留大小写）。"""
    name = os.path.basename(path)
    return unicodedata.normalize("NFC", name).lower()


def check_name(name):
    codes = []
    if not name.strip():
        return ["EMPTY_NAME"]
    if any(c in ILLEGAL for c in name) or any(ord(c) < 32 for c in name):
        codes.append("ILLEGAL_CHAR")
    if _stem(name) in RESERVED:
        codes.append("RESERVED_NAME")
    if name != name.rstrip(" ."):
        codes.append("TRAILING_DOT_SPACE")
    return codes


def audit(plan):
    rows = plan.get("rows", [])
    existing = plan.get("existing", [])
    existing_keys = {_key(p) for p in existing}
    seen = {}
    out = []
    for i, r in enumerate(rows):
        target = r.get("target", "")
        codes = check_name(os.path.basename(target))
        if len(target) > MAX_PATH:
            codes.append("PATH_TOO_LONG")
        key = _key(target)
        if key in existing_keys:
            codes.append("COLLIDE_EXISTING")
        if key in seen:
            codes.append("DUP_IN_BATCH")
            out[seen[key]]["decision"] = "rename"
            out[seen[key]]["reason"] = sorted(set(out[seen[key]]["reason"]) | {"DUP_IN_BATCH"})
        elif not codes:
            seen[key] = i
        if codes:
            decision = "reject" if {"ILLEGAL_CHAR", "RESERVED_NAME", "EMPTY_NAME"} & set(codes) else "rename"
        else:
            decision = "move"
        out.append({"row": i, "src": r.get("src", ""), "target": target,
                    "decision": decision, "reason": sorted(set(codes))})
    return out


CASES = [
    ("好名", "拣选数据分析.xlsx", [], "move"),
    ("非法冒号", "拣选:数据.xlsx", ["ILLEGAL_CHAR"], "reject"),
    ("保留名带扩展名", "NUL.tar.gz", ["RESERVED_NAME"], "reject"),
    ("上标设备名", "COM¹.log", ["RESERVED_NAME"], "reject"),
    ("尾随句点", "报告.", ["TRAILING_DOT_SPACE"], "rename"),
    ("空名", "   ", ["EMPTY_NAME"], "reject"),
    ("路径超长", "a/" + "x" * 260 + ".docx", ["PATH_TOO_LONG"], "rename"),
]


def self_test():
    ok = 0
    for label, name, want, _dec in CASES:
        got = sorted(check_name(os.path.basename(name)))
        extra = []
        if len(name) > MAX_PATH:
            extra = ["PATH_TOO_LONG"]
        got = sorted(set(got) | set(extra))
        assert got == sorted(want) or (not want and not got), f"{label}: got {got} want {want}"
        ok += 1
    # 撞名：本批两条归一后同键 → 两条都要动
    plan = {"existing": ["D:/t/report.docx"],
            "rows": [{"src": "a/Report.docx", "target": "D:/t/Report.docx"},
                     {"src": "b/报告.docx", "target": "D:/t/报告.docx"}]}
    res = audit(plan)
    assert res[0]["decision"] == "rename" and "COLLIDE_EXISTING" in res[0]["reason"], res
    assert res[1]["decision"] == "move" and res[1]["reason"] == [], res
    ok += 2
    plan2 = {"existing": [], "rows": [{"src": "a/x.docx", "target": "D:/t/x.docx"},
                                      {"src": "b/X.docx", "target": "D:/t/X.docx"}]}
    res2 = audit(plan2)
    assert res2[0]["reason"] == ["DUP_IN_BATCH"] and res2[1]["reason"] == ["DUP_IN_BATCH"], res2
    assert res2[0]["decision"] == "rename" and res2[1]["decision"] == "rename", res2
    ok += 2
    # 反例：全合法计划不得产生任何改动
    plan3 = {"existing": [], "rows": [{"src": "a/x.docx", "target": "D:/t/x.docx"}]}
    res3 = audit(plan3)
    assert res3[0]["decision"] == "move" and res3[0]["reason"] == [], res3
    ok += 1
    print(f"filing_name_check self-test: {ok}/{ok} passed")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.plan:
        print("need --plan or --self-test", file=sys.stderr)
        return 2
    plan = json.load(open(a.plan, encoding="utf-8"))
    res = audit(plan)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 1 if any(r["decision"] == "reject" for r in res) else 0


if __name__ == "__main__":
    sys.exit(main())
