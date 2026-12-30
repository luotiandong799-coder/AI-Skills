#!/usr/bin/env python3
"""文本适配闸门：建前判某个文本框在给定字号下是否放得下。

可用区必须扣内边距；只写 auto_size 不算适配；中日韩无空格文本不能直接
交给 python-pptx 的 fit_text（其断行候选只按空白切词）。
本脚本用字符宽度模型估算（非字体真实度量），结果恒带 estimated 标记。
"""
import argparse
import json
import sys

EMU_PER_PT = 12700
L_INS = R_INS = 91440 / EMU_PER_PT   # 7.2pt
T_INS = B_INS = 45720 / EMU_PER_PT   # 3.6pt
LINE_FACTOR = 1.2                    # 单行高 ≈ 字号 × 1.2
MIN_PT = 5                           # 可读下限
AUTOFIT_VALUES = {"text_to_fit_shape", "norm_autofit", "shrink"}

def _em(ch):
    """单字符宽度（em）：全角 1.0，ASCII 粗分档。"""
    o = ord(ch)
    if 0x1100 <= o <= 0x115F or 0x2E80 <= o <= 0xA4CF or 0xAC00 <= o <= 0xD7A3 \
            or 0xF900 <= o <= 0xFAFF or 0xFE30 <= o <= 0xFE4F or 0xFF00 <= o <= 0xFF60 \
            or 0x20000 <= o <= 0x3FFFD:
        return 1.0
    if ch == " ":
        return 0.25
    if ch.isalnum():
        return 0.5
    return 0.35

def text_width(text, font_pt):
    """整串宽度（pt）。"""
    return sum(_em(c) for c in text) * font_pt

def wrap_lines(text, font_pt, avail_w):
    """按字断行（CJK 友好）；返回行数与最长行宽（pt）。"""
    lines, cur, widest = 1, 0.0, 0.0
    for ch in text:
        w = _em(ch) * font_pt
        if cur + w > avail_w and cur > 0:
            widest = max(widest, cur)
            lines += 1
            cur = w
        else:
            cur += w
    return lines, max(widest, cur)

def fits(text, font_pt, avail_w, avail_h):
    lines, widest = wrap_lines(text, font_pt, avail_w)
    return widest <= avail_w + 1e-9 and lines * font_pt * LINE_FACTOR <= avail_h + 1e-9

def best_fit(text, max_size, avail_w, avail_h):
    """1..max_size 内能放下的最大整数磅；都放不下返回 None。"""
    for size in range(int(max_size), 0, -1):
        if fits(text, size, avail_w, avail_h):
            return size
    return None

def audit_box(box):
    """单个文本框判据 → (codes, info)。"""
    codes = []
    text = box.get("text") or ""
    w, h = float(box.get("w_pt") or 0), float(box.get("h_pt") or 0)
    font_pt = float(box.get("font_pt") or 0)
    max_size = int(box.get("max_size") or 18)
    if w <= 0 or h <= 0 or font_pt <= 0:
        return ["BOX_INVALID"], {}
    l_ins = float(box.get("lIns_pt", L_INS))
    r_ins = float(box.get("rIns_pt", R_INS))
    t_ins = float(box.get("tIns_pt", T_INS))
    b_ins = float(box.get("bIns_pt", B_INS))
    avail_w = w - l_ins - r_ins
    avail_h = h - t_ins - b_ins
    if avail_w <= 0 or avail_h <= 0:
        return ["INSET_INVALID"], {}
    if not text.strip():
        return ["TEXT_EMPTY"], {}
    best = best_fit(text, max_size, avail_w, avail_h)
    info = {"avail_w_pt": round(avail_w, 2), "avail_h_pt": round(avail_h, 2),
            "best_fit_pt": best, "estimated": True}
    if best is None:
        codes.append("UNFITTABLE")          # 任何字号都放不下：加框/拆框/改文案
    elif best < MIN_PT:
        codes.append("BELOW_READABLE_MIN")  # 触底：不得靠自动缩放硬塞
    elif font_pt > best:
        lines, widest = wrap_lines(text, font_pt, avail_w)
        if widest > avail_w + 1e-9:
            codes.append("WIDTH_OVERFLOW")
        if lines * font_pt * LINE_FACTOR > avail_h + 1e-9:
            codes.append("HEIGHT_OVERFLOW")
    auto = str(box.get("auto_size") or "").lower()
    scale = box.get("font_scale")
    if auto in AUTOFIT_VALUES and (scale is None or float(scale) >= 100.0) and font_pt > (best or 0):
        codes.append("AUTOFIT_UNCOMPUTED")   # 只写 normAutofit、未算 fontScale
    return sorted(set(codes)) or ["FITS"], info

def audit(plan):
    """整份 plan：逐框判据 + 汇总。"""
    boxes = plan.get("boxes") or []
    if not boxes:
        return {"boxes": [], "summary": {"boxes": 0, "violations": ["PLAN_EMPTY"]}}
    out, bad = [], 0
    for box in boxes:
        codes, info = audit_box(box)
        if "FITS" not in codes:
            bad += 1
        out.append({"name": box.get("name", "?"), "codes": codes, **info})
    return {"boxes": out, "summary": {"boxes": len(boxes), "violations": [b["name"] for b in out if "FITS" not in b["codes"]], "all_pass": bad == 0}}

CASES = [
    ("cjk_fits_at_declared", {"name": "a", "w_pt": 216, "h_pt": 54, "font_pt": 10, "max_size": 18,
                              "text": "供应链管理"}, []),
    ("cjk_long_overflows", {"name": "b", "w_pt": 120, "h_pt": 20, "font_pt": 12, "max_size": 18,
                            "text": "供应链管理专业毕业论文研究方法与数据处理流程规范说明"}, ["HEIGHT_OVERFLOW"]),
    ("autofit_uncomputed", {"name": "c", "w_pt": 120, "h_pt": 22, "font_pt": 18, "max_size": 18,
                            "auto_size": "text_to_fit_shape", "font_scale": None,
                            "text": "the supply chain"}, ["AUTOFIT_UNCOMPUTED", "HEIGHT_OVERFLOW"]),
    ("inset_eats_box", {"name": "d", "w_pt": 14, "h_pt": 40, "font_pt": 10, "max_size": 18,
                        "text": "x"}, ["INSET_INVALID"]),
    ("font_scale_computed_ok", {"name": "e", "w_pt": 200, "h_pt": 40, "font_pt": 9, "max_size": 18,
                                "auto_size": "text_to_fit_shape", "font_scale": 62.5,
                                "text": "供应链管理"}, []),
    ("below_readable_min", {"name": "f", "w_pt": 40, "h_pt": 14, "font_pt": 4, "max_size": 18,
                            "text": "供应链管理研究方法"}, ["BELOW_READABLE_MIN"]),
    ("box_invalid", {"name": "g", "w_pt": 0, "h_pt": 30, "font_pt": 10, "max_size": 18, "text": "a"}, ["BOX_INVALID"]),
    ("unfittable_tiny", {"name": "i", "w_pt": 20, "h_pt": 10, "font_pt": 12, "max_size": 18,
                          "text": "供应链管理专业毕业论文"}, ["UNFITTABLE"]),
    ("empty_text", {"name": "h", "w_pt": 100, "h_pt": 30, "font_pt": 10, "max_size": 18, "text": "   "}, ["TEXT_EMPTY"]),
]

def self_test():
    ok = 0
    for name, box, expect in CASES:
        got, _ = audit_box(box)
        good = (got == expect) or (not expect and got == ["FITS"])
        print(("PASS " if good else "FAIL ") + name + " -> " + ",".join(got))
        ok += good
    print("text_fit_check self-test: %d/%d passed" % (ok, len(CASES)))
    return 0 if ok == len(CASES) else 1

def main(argv=None):
    ap = argparse.ArgumentParser(description="文本适配闸门（建前算可用区与整数磅上限）")
    ap.add_argument("--plan", help="plan JSON 路径；缺省读 stdin")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    try:
        plan = json.load(open(a.plan, encoding="utf-8")) if a.plan else json.load(sys.stdin)
    except Exception as exc:
        print("plan 读取失败: %s" % exc, file=sys.stderr)
        return 2
    r = audit(plan)
    s = r["summary"]
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        for b in r["boxes"]:
            print("%-14s %-34s best_fit=%s estimated=%s" % (b["name"], ",".join(b["codes"]),
                  b.get("best_fit_pt"), b.get("estimated")))
        print("boxes=%d violations=%d all_pass=%s" % (s["boxes"], len(s["violations"]), s["all_pass"]))
    return 0 if s["all_pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
