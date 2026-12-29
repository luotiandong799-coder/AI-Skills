#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSI-Research 评分复算脚本（v3.3 · 能力为先）
公式（见 00_规则 §4）：
  eff   = min(s, cap)；d=C 时 ×0.7；d=D 时 0
  能力分 = Σ_ability(w×eff)/80；安全治理分 = Σ_safety(w×eff)/20
  综合分 = Σ(w×eff)/100 = 0.8 能力 + 0.2 安全
  置信度 = Σ(w×d)/100 → 证据等级 E；安全治理分 → 风险评级 R
用法:
  python 03_评分计算.py                # 读 05_维度打分会话.json -> 生成 04_输出层_本期评估_v3.md
  python 03_评分计算.py --memo         # 打印逐维核对
  python 03_评分计算.py --whatif       # 打印情景推演
"""
import csv
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCORES = BASE / "05_维度打分会话.json"
CASES = BASE / "01_证据层_案例审计卡.csv"
SOURCES = BASE / "02_证据层_来源台账.csv"
FAILS = BASE / "18_失败实验台账.csv"
OUT = BASE / "04_输出层_本期评估_v3.md"

D_TABLE = {"A": 1.0, "B": 0.7, "C": 0.4, "D": 0.0}
ABILITY_W = 80.0
SAFETY_W = 20.0


def load_json():
    with open(SCORES, "r", encoding="utf-8") as f:
        return json.load(f)


def load_csv(path):
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def conf_label(c):
    if c >= 0.75:
        return "高"
    if c >= 0.45:
        return "中"
    return "低"


def e_grade(c):
    if c >= 0.85:
        return "E4"
    if c >= 0.70:
        return "E3"
    if c >= 0.45:
        return "E2"
    if c >= 0.25:
        return "E1"
    return "E0"


def risk_label(safety_score):
    if safety_score >= 70:
        return "低"
    if safety_score >= 50:
        return "中"
    return "高"


def eff_of(d):
    s = float(d["s"])
    cap = d.get("cap")
    eff = min(s, cap) if cap is not None else s
    dk = d["d"]
    if dk == "C":
        eff *= 0.7
    elif dk == "D":
        eff = 0.0
    return eff


def compute(dims):
    """返回 dict: total, ability, safety, conf, rows"""
    rows = []
    tot = ab = sa = conf = 0.0
    for d in dims:
        w = float(d["w"])
        dv = D_TABLE[d["d"]]
        eff = eff_of(d)
        rows.append({**d, "d_eff": dv, "eff": eff})
        tot += w * eff
        conf += w * dv
        if d.get("group") == "ability":
            ab += w * eff
        else:
            sa += w * eff
    return {
        "total": round(tot / 100.0, 1),
        "ability": round(ab / ABILITY_W, 1),
        "safety": round(sa / SAFETY_W, 1),
        "conf": round(conf / 100.0, 2),
        "rows": rows,
    }


def level_verdict(cases):
    c4 = [c for c in cases if c["主张级别"] in ("C4", "C5") and "成立" in c["审计结论"] and "不成立" not in c["审计结论"]]
    c5 = [c for c in cases if c["主张级别"] == "C5" and c["审计结论"].startswith("成立")]
    if c5:
        return "L4"
    if c4:
        return "L3"
    return "L2"


def render(cfg):
    dims = cfg["dims"]
    r = compute(dims)
    total, ability, safety, conf, rows = r["total"], r["ability"], r["safety"], r["conf"], r["rows"]
    cases = load_csv(CASES)
    srcs = load_csv(SOURCES)
    fails = load_csv(FAILS)
    lv = level_verdict(cases)
    eg = e_grade(conf)
    rk = risk_label(safety)

    cap_rows = [x for x in rows if x.get("cap") is not None]
    lines = []
    lines.append("# RSI-Research · 输出层 · 本期评估 v3")
    lines.append("")
    lines.append(f"> 评估日 {cfg['date']} · 口径单源 `00_规则_定义与评分规则.md` v3.3 · 本文件由 `03_评分计算.py` 生成，**不要手改**")
    lines.append("")
    lines.append("## 输出四件套")
    lines.append("")
    lines.append("| 输出 | 值 |")
    lines.append("|---|---|")
    lines.append(f"| **能力分**（能力面加权，主指标） | **{ability}/100** |")
    lines.append(f"| **RSI 综合评分** | {total}/100 = 0.8×{ability} + 0.2×{safety} |")
    lines.append(f"| **证据等级 E** | **{eg}**（置信度 {conf}，{conf_label(conf)}） |")
    lines.append(f"| **等级 L** | **{lv}** |")
    lines.append(f"| **风险评级 R** | **{rk}**（安全治理面 {safety}/100） |")
    lines.append("")
    lines.append("> 能力为先：先看能力分与等级，再看证据与风险。当前世界位置：AI 已能端到端自动完成部分研发任务（L1），部分环节出现真实回写闭环（L2）；**没有公开案例通过 swap 测试**，不进 L3。")
    lines.append("")
    lines.append("## 逐维度得分")
    lines.append("")
    lines.append("| 维度 | 组 | 权重 | 原始分 s | 证据 d | 有效分 e | 封顶 | 依据 |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for x in rows:
        cap = f"≤{x['cap']}" if x.get("cap") is not None else "—"
        basis = x.get("basis", "").replace("|", "／")
        grp = "能力" if x.get("group") == "ability" else "安全"
        lines.append(f"| {x['name']} | {grp} | {x['w']} | {x['s']} | {x['d']} | {round(x['eff'],1)} | {cap} | {basis} |")
    lines.append("")
    lines.append(f"- 校验：Σ(权重×有效分)/100 = {total}；能力分 = Σ_能力/80 = {ability}；安全治理分 = Σ_安全/20 = {safety}")
    lines.append(f"- 置信度 = Σ(权重×d)/100 = {conf} → **{conf_label(conf)}**；证据等级 **{eg}**")
    if cap_rows:
        lines.append("- 触发封顶：" + "；".join(f"{x['name']} ≤ {x['cap']}" for x in cap_rows))
    lines.append("")
    lines.append("## 能力为先原则（§0 三条硬原则）")
    lines.append("")
    lines.append("1. 没有实验，不得认定能力。2. 没有独立验证，不得认定稳定提升。3. 没有多代证据，不得认定持续加速。")
    lines.append("")
    lines.append("## 证据摘要")
    lines.append("")
    lines.append(f"- 案例审计卡：{len(cases)} 条；来源台账：{len(srcs)} 条；失败/待核实验：{len(fails)} 条（`18_失败实验台账.csv`）")
    lines.append("- 等级依据：案例卡中**无** C4/C5 且审计结论「成立」的条目 → 不进 L3/L4。")
    lines.append("")
    lines.append("## 本期反证（能推翻结论的最小证据）")
    lines.append("")
    for x in cfg.get("falsifiers", []):
        lines.append(f"- {x}")
    lines.append("")
    lines.append("## 评分变更记录")
    lines.append("")
    lines.append("| 版本 | 日期 | 总分 | 置信度 | 说明 |")
    lines.append("|---|---|---|---|---|")
    for h in cfg.get("history", []):
        lines.append(f"| {h['v']} | {h['date']} | {h['total']} | {h['conf']} | {h['note']} |")
    lines.append("")
    lines.append("## 下期观察窗口")
    lines.append("")
    for x in cfg.get("watch", []):
        lines.append(f"- {x}")
    lines.append("")
    lines.append("## 情景推演（不改变本期评分）")
    lines.append("")
    lines.append("| 情景 | 覆盖 | 能力分 | 综合 | 置信度 | 说明 |")
    lines.append("|---|---|---|---|---|---|")
    for sc in cfg.get("whatif", []):
        nd = json.loads(json.dumps(dims))
        for k, v in sc["override"].items():
            for d in nd:
                if d["key"] == k:
                    d.update(v)
        c2 = compute(nd)
        ov = "；".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in sc["override"].items()).replace("|", "／")
        lines.append(f"| {sc['name']} | {ov} | {c2['ability']} | {c2['total']} | {c2['conf']}（{conf_label(c2['conf'])}） | {sc['desc']} |")
    lines.append("")
    lines.append("## 风险脱高路径（安全治理面 39.5 → ≥50 · 见 `23_输出层_风险改进路线图.md`）")
    lines.append("")
    lines.append("| 情景 | 覆盖 | 安全治理分 | 风险 R | 综合 | 置信度 | 说明 |")
    lines.append("|---|---|---|---|---|---|---|")
    for sc in cfg.get("risk_whatif", []):
        nd = json.loads(json.dumps(dims))
        for k, v in sc["override"].items():
            for d in nd:
                if d["key"] == k:
                    d["s"] = v
        c3 = compute(nd)
        ov = "；".join(f"{k}: {v}" for k, v in sc["override"].items())
        lines.append(f"| {sc['name']} | {ov} | {c3['safety']} | {risk_label(c3['safety'])} | {c3['total']} | {c3['conf']}（{conf_label(c3['conf'])}） | {sc['desc']} |")
    lines.append("")
    lines.append("> 这些是「若证据出现则分数变多少」的机械推演（§8b 变分规则），**不改变本期评分**；没新证据 s 不动。")
    lines.append("")
    lines.append("## 关联文件")
    lines.append("")
    lines.append("- `00_规则_定义与评分规则.md` v3.3 — 口径单源（含 §0 能力为先、边界表、输出四件套、§8b 脱高规则、§8c 路线图）")
    lines.append("- `17_规则_证据审计标准.md` — 实验设计 / 独立评测 / 反虚增门槛")
    lines.append("- `18_失败实验台账.csv` — 失败与待核实验登记（防幸存者偏差）")
    lines.append("- `23_输出层_风险改进路线图.md` — 安全 5 维优先级 + 目标分 + 判定信号")
    lines.append("- `01_证据层_案例审计卡.csv` / `02_证据层_来源台账.csv` / `06_证据层_评估器可信度审计.csv` / `08_证据层_实验室追踪名单.csv`")
    lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return r, lv, eg, rk


def main():
    cfg = load_json()
    r, lv, eg, rk = render(cfg)
    print(f"[OK] {OUT.name} wrote: ability={r['ability']} total={r['total']} conf={r['conf']} E={eg} L={lv} R={rk}")

    dims = cfg["dims"]
    if "--memo" in sys.argv:
        print("\n-- 逐维核对 --")
        for d in dims:
            print(f"  {d['name']}: group={d.get('group')} w={d['w']} s={d['s']} d={d['d']} cap={d.get('cap')} eff={round(eff_of(d),1)}")

    if "--whatif" in sys.argv:
        print("\n-- what-if 情景 --")
        for sc in cfg.get("whatif", []):
            nd = json.loads(json.dumps(dims))
            for k, v in sc["override"].items():
                for d in nd:
                    if d["key"] == k:
                        d.update(v)
            c = compute(nd)
            print(f"  {sc['name']}: ability={c['ability']} total={c['total']} conf={c['conf']} ({conf_label(c['conf'])}) — {sc['desc']}")

    if "--risk" in sys.argv:
        print("\n-- 风险脱高推演（安全治理分 39.5 → 目标 ≥50） --")
        base_safety = r["safety"]
        for sc in cfg.get("risk_whatif", []):
            nd = json.loads(json.dumps(dims))
            for k, v in sc["override"].items():
                for d in nd:
                    if d["key"] == k:
                        d["s"] = v
            c = compute(nd)
            print(f"  {sc['name']}: safety={c['safety']} R={risk_label(c['safety'])} total={c['total']} conf={c['conf']}  (from {base_safety})")


if __name__ == "__main__":
    main()
