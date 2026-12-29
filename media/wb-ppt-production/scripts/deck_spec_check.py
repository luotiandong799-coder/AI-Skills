#!/usr/bin/env python3
"""slides 数据 spec 的量纲/安全区/占位符闸门（构建前一次校验）。

用法：
    deck_spec_check.py spec.json [data.json]
退出码：0 = 通过；1 = 有违例；2 = 用法/读取错误。

综合来源（均为实拉口径，非推测）：
- python-pptx pptx/util.py：_EMUS_PER_PT = 12700、_EMUS_PER_INCH = 914400、
  _EMUS_PER_CENTIPOINT = 127；Pt(x) 落地为 int(x * 12700)。
- DrawingML ST_TextFontSize 是“百分之一 pt 的整数”，无小数读入。
- 960×540 pt 精确等于 12,192,000×6,858,000 EMU（16:9）；英寸小数 13.333″
  只能落到 12,191,695 EMU，短 305，cx*9 == cy*16 不成立。
"""

import json
import re
import sys

EMU_PER_PT = 12700
SAFE_TOP = 90          # 标题下留白（§三：内容起始 y ≥ 90）
SAFE_BOTTOM_GAP = 22   # §三：安全下边界 y ≤ 518（= 540 - 22）

# 每个 type 必填字段（与正文 §五 元素路由一一对应，多出键不报错但少键报错）
REQUIRED = {
    "text": ["x", "y", "w", "h", "text"],
    "image": ["x", "y", "w", "h", "file"],
    "shape": ["shape"],
    "table": ["rows", "cols", "data"],
    "card_list_wide": ["start_y", "item_h", "items"],
    "num_big": ["x", "y", "w", "h", "num"],
    "tagline_bar": ["text"],
}
GEOM_KEYS = ("x", "y", "w", "h", "start_y", "item_h")
PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z0-9_\-]+)\s*\}\}")


def emu(pt):
    """pt -> EMU，整数 pt 才有精确值。"""
    return int(round(pt * EMU_PER_PT))


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _decimals(v):
    s = repr(float(v))
    return len(s.split(".")[1]) if "." in s else 0


def _texts(node):
    """收集元素里所有字符串值，用于占位符扫描。"""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _texts(v)
    elif isinstance(node, list):
        for v in node:
            yield from _texts(v)


def audit(spec, data=None):
    """返回违例列表；每项 {code, where, detail}。"""
    issues = []
    add = lambda code, where, detail: issues.append(
        {"code": code, "where": where, "detail": detail}
    )

    canvas = spec.get("canvas") if isinstance(spec, dict) else None
    if not isinstance(canvas, dict) or not (_is_int(canvas.get("w")) and _is_int(canvas.get("h"))):
        add("CANVAS_INVALID", "canvas", "canvas 需为整数 w/h（pt），实得 %r" % (canvas,))
        cw, ch = 960, 540
    else:
        cw, ch = canvas["w"], canvas["h"]
        if emu(cw) * 9 != emu(ch) * 16:
            add("CANVAS_NOT_16_9", "canvas",
                "%d×%d pt -> %d×%d EMU，cx*9 != cy*16" % (cw, ch, emu(cw), emu(ch)))

    pages = spec.get("pages") if isinstance(spec, dict) else None
    if not isinstance(pages, list) or not pages:
        add("PAGES_MISSING", "pages", "pages 需为非空数组，实得 %r" % (type(pages).__name__,))
        pages = []

    keys = set((data or {}).keys()) if isinstance(data, dict) else set()
    uniq = {}   # 只报一次同一 (code, 占位符)

    for pi, page in enumerate(pages):
        where_p = "pages[%d]" % pi
        if not isinstance(page, dict):
            add("PAGE_INVALID", where_p, "页需为对象")
            continue
        if not isinstance(page.get("elements"), list):
            add("PAGE_NO_ELEMENTS", where_p, "页缺 elements 数组")
        for ei, el in enumerate(page.get("elements") or []):
            where = "%s.elements[%d]" % (where_p, ei)
            if not isinstance(el, dict):
                add("ELEMENT_INVALID", where, "元素需为对象")
                continue
            t = el.get("type")
            if t not in REQUIRED:
                add("UNKNOWN_TYPE", where, "type=%r 未在 §五 路由表中注册" % (t,))
                continue
            for f in REQUIRED[t]:
                if f not in el:
                    add("MISSING_FIELD", where, "type=%s 缺字段 %s" % (t, f))
            for g in GEOM_KEYS:
                if g in el and isinstance(el[g], (int, float)) and not _is_int(el[g]):
                    add("UNIT_SUSPECT", where,
                        "%s=%r 非整数 pt（疑似英寸小数，如 13.333″ → 12,191,695 EMU 短 305）" % (g, el[g]))
            if "fs" in el and isinstance(el["fs"], (int, float)):
                if _decimals(el["fs"]) > 2:
                    add("FONT_SUBPOINT", where, "fs=%r 超过两位小数（sz 是百分之一 pt 的整数）" % (el["fs"],))

            # 安全区（只有带完整 x/y/w/h 的元素才可判）
            if all(g in el for g in ("x", "y", "w", "h")) and all(
                isinstance(el[g], (int, float)) for g in ("x", "y", "w", "h")
            ):
                x, y, w, h = el["x"], el["y"], el["w"], el["h"]
                if x < 0 or y < SAFE_TOP or x + w > cw or y + h > ch - SAFE_BOTTOM_GAP:
                    add("OUT_OF_SAFE_AREA", where,
                        "x=%s y=%s w=%s h=%s 越界（x≥0、y≥%d、x+w≤%d、y+h≤%d）"
                        % (x, y, w, h, SAFE_TOP, cw, ch - SAFE_BOTTOM_GAP))

            for s in _texts(el):
                for name in PLACEHOLDER.findall(s):
                    if name not in keys and ("UNRESOLVED_PLACEHOLDER", name) not in uniq:
                        uniq[("UNRESOLVED_PLACEHOLDER", name)] = True
                        add("UNRESOLVED_PLACEHOLDER", where, "{{%s}} 未在 data 中解析" % (name,))
    return issues


def _good():
    return {
        "canvas": {"w": 960, "h": 540},
        "pages": [
            {
                "id": "p1",
                "layout": "cover",
                "title": "华东复购 41%",
                "elements": [
                    {"type": "text", "x": 60, "y": 100, "w": 840, "h": 40,
                     "text": "复购 41%", "fs": 40, "color": "#333333"},
                    {"type": "tagline_bar", "text": "总结 · 关键数据"},
                ],
            },
            {
                "id": "p2",
                "layout": "data",
                "title": "区域对比",
                "elements": [
                    {"type": "image", "x": 30, "y": 92, "w": 490, "h": 230,
                     "file": "images/chart_rank.png"},
                    {"type": "num_big", "x": 545, "y": 92, "w": 385, "h": 65,
                     "num": "{{kpi_east}}", "label": "华东", "fs": 34},
                ],
            },
        ],
    }


def _codes(issues):
    return sorted({i["code"] for i in issues})


def self_test():
    ok = True

    def check(name, spec, data, expect):
        nonlocal ok
        got = _codes(audit(spec, data))
        good = got == sorted(expect)
        ok = ok and good
        print("%-28s %s  codes=%s" % (name, "PASS" if good else "FAIL", got))
        if not good:
            print("   expect=%s" % (sorted(expect),))

    check("good_2pages", _good(), {"kpi_east": "41%"}, [])

    s = _good(); s["canvas"] = {"w": 960.0, "h": 540}
    check("canvas_float", s, {"kpi_east": "41%"}, ["CANVAS_INVALID"])

    s = _good(); s["canvas"] = {"w": 960, "h": 540}
    s["pages"][0]["elements"][0]["x"] = 30.5
    check("decimal_geom", s, {"kpi_east": "41%"}, ["UNIT_SUSPECT"])

    s = _good(); s["pages"][0]["elements"][0]["fs"] = 19.555
    check("font_subpoint", s, {"kpi_east": "41%"}, ["FONT_SUBPOINT"])

    s = _good(); s["pages"][0]["elements"][0]["y"] = 60
    check("out_of_safe_area", s, {"kpi_east": "41%"}, ["OUT_OF_SAFE_AREA"])

    s = _good(); s["pages"][0]["elements"][0]["x"] = 700
    check("overflow_right", s, {"kpi_east": "41%"}, ["OUT_OF_SAFE_AREA"])

    s = _good(); s["pages"][0]["elements"].append({"type": "sparkline", "x": 10, "y": 100})
    check("unknown_type", s, {"kpi_east": "41%"}, ["UNKNOWN_TYPE"])

    s = _good(); del s["pages"][0]["elements"][0]["text"]
    check("missing_field", s, {"kpi_east": "41%"}, ["MISSING_FIELD"])

    check("placeholder_unresolved", _good(), {}, ["UNRESOLVED_PLACEHOLDER"])

    check("pages_missing", {"canvas": {"w": 960, "h": 540}}, {"kpi_east": "41%"}, ["PAGES_MISSING"])

    # 量纲算术本身也要非恒真可验
    arith = emu(960) == 12192000 and emu(540) == 6858000 and emu(960) * 9 == emu(540) * 16
    inch = int(13.333 * 914400) == 12191695 and emu(960) - int(13.333 * 914400) == 305
    print("%-28s %s" % ("emu_arithmetic", "PASS" if arith and inch else "FAIL"))
    ok = ok and arith and inch

    print("deck_spec_check self-test: %s" % ("all passed" if ok else "FAILED"))
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if argv[0] == "--self-test":
        return self_test()
    try:
        with open(argv[0], encoding="utf-8") as f:
            spec = json.load(f)
    except Exception as e:                                    # noqa: BLE001
        print("读取 spec 失败：%s" % e)
        return 2
    data = None
    if len(argv) > 1:
        try:
            with open(argv[1], encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:                                # noqa: BLE001
            print("读取 data 失败：%s" % e)
            return 2
    issues = audit(spec, data)
    for i in issues:
        print("[%s] %s  %s" % (i["code"], i["where"], i["detail"]))
    print("共 %d 处违例" % len(issues))
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
