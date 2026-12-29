#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSI-Research 常驻自检（v3.0）
检查项：
  1. 全部 CSV 列数一致、无 None 字段
  2. 05_维度打分会话.json：11 维、权重和 100、group 总和 80/20
  3. 复算：能力分 / 安全治理分 / 综合 / 置信度 E 与 04 输出一致
  4. 交叉引用：01 案例卡 来源ID 均存在于 02 来源台账
  5. 版本一致：README/00/04 均为 v3.0，无残留「04_输出层_本期评估_v2.1.md」引用
  6. 脚本可编译：03、13
用法: python 20_自检.py [--quiet]
退出码: 0 全部通过 / 1 有问题
输出: 21_自检报告.md + stdout
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPORT = BASE / "21_自检报告.md"
lines = []
fails = []


def add(s):
    lines.append(s)


def mark(ok, name, detail=""):
    add(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |")
    if not ok:
        fails.append(f"{name}: {detail}")


add("# RSI-Research · 自检报告")
add("")
add("> 由 `20_自检.py` 生成；退出码 0 = 全部通过，1 = 有问题。")
add("")
add("| 检查项 | 结果 | 明细 |")
add("|---|---|---|")

# 1 CSV
csv_ok = True
for f in sorted(BASE.glob("*.csv")):
    rows = list(csv.DictReader(open(f, encoding="utf-8-sig")))
    if not rows:
        mark(False, f"CSV {f.name}", "空文件")
        csv_ok = False
        continue
    widths = {len(r) for r in rows}
    bad = sum(1 for r in rows if any(v is None for v in r.values()))
    good = len(widths) == 1 and bad == 0
    mark(good, f"CSV {f.name}", f"rows={len(rows)} cols={len(rows[0])} bad={bad}")
    csv_ok &= good

# 2 JSON
cfg = json.load(open(BASE / "05_维度打分会话.json", encoding="utf-8"))
dims = cfg["dims"]
wsum = sum(d["w"] for d in dims)
gt = {}
for d in dims:
    gt[d.get("group", "?")] = gt.get(d.get("group", "?"), 0) + d["w"]
mark(len(dims) == 11 and wsum == 100, "JSON 维度与权重", f"dims={len(dims)} wsum={wsum}")
mark(gt.get("ability") == 80 and gt.get("safety") == 20, "JSON 分组权重", f"{gt}")

# 3 复算
D = {"A": 1.0, "B": 0.7, "C": 0.4, "D": 0.0}
tot = ab = sa = conf = 0.0
for d in dims:
    eff = min(d["s"], d["cap"]) if d["cap"] is not None else d["s"]
    if d["d"] == "C":
        eff *= 0.7
    elif d["d"] == "D":
        eff = 0.0
    tot += d["w"] * eff
    conf += d["w"] * D[d["d"]]
    if d.get("group") == "ability":
        ab += d["w"] * eff
    else:
        sa += d["w"] * eff
ability, safety, total, c = round(ab / 80, 1), round(sa / 20, 1), round(tot / 100, 1), round(conf / 100, 2)

out_path = BASE / "04_输出层_本期评估_v3.md"
out = out_path.read_text(encoding="utf-8") if out_path.exists() else ""
m1 = re.search(r"能力分\*\*（能力面加权，主指标） \| \*\*([\d.]+)", out)
m2 = re.search(r"RSI 综合评分\*\* \| ([\d.]+)/100", out)
mark(m1 is not None and float(m1.group(1)) == ability, "复算 能力分", f"calc={ability} out={m1.group(1) if m1 else 'N/A'}")
mark(m2 is not None and float(m2.group(1)) == total, "复算 综合分", f"calc={total} out={m2.group(1) if m2 else 'N/A'}")
mark(abs(total - (0.8 * ability + 0.2 * safety)) < 0.11, "综合 = 0.8×能力 + 0.2×安全", f"{total} vs {round(0.8*ability+0.2*safety,1)}")

# 4 交叉引用
src_ids = {r["id"] for r in csv.DictReader(open(BASE / "02_证据层_来源台账.csv", encoding="utf-8-sig"))}
cases = list(csv.DictReader(open(BASE / "01_证据层_案例审计卡.csv", encoding="utf-8-sig")))
missing = sorted({(c["id"], s.strip()) for c in cases for s in re.split(r"[/,;]", c["来源ID"]) if s.strip() and s.strip() not in src_ids})
mark(not missing, "交叉引用 案例→来源", f"missing={missing}" if missing else "全部存在")

# 5 版本一致
v3_files = ["README.md", "00_规则_定义与评分规则.md", "04_输出层_本期评估_v3.md"]
bad_v = [f for f in v3_files if (BASE / f).exists() and "v3" not in (BASE / f).read_text(encoding="utf-8")[:2000]]
mark(not bad_v, "版本一致（头部含 v3）", f"bad={bad_v}" if bad_v else "OK")
resid = []
for f in BASE.glob("*.md"):
    if f.name in ("15_外部评审包_给别的AI看.md", "07_变更记录.md"):
        continue
    t = f.read_text(encoding="utf-8")
    if "04_输出层_本期评估_v2.1.md" in t:
        resid.append(f.name)
mark(not resid, "无残留旧输出文件引用", f"残留={resid}" if resid else "OK")

# 6 编译
for fn in ["03_评分计算.py", "13_事件扫描.py", "20_自检.py"]:
    r = subprocess.run([sys.executable, "-m", "py_compile", str(BASE / fn)], capture_output=True, text=True)
    mark(r.returncode == 0, f"编译 {fn}", "rc=0" if r.returncode == 0 else r.stderr[:80])

add("")
add(f"**结论：{'全部通过' if not fails else '有 ' + str(len(fails)) + ' 项未通过'}**")
add("")
if fails:
    add("## 未通过项")
    add("")
    for x in fails:
        add(f"- {x}")
    add("")
add(f"生成时间：{cfg.get('date', '')} · 评分口径：v3.0 · 能力分 {ability} · 综合 {total} · 置信度 {c}")
REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

if "--quiet" not in sys.argv:
    for l in lines:
        print(l)
    print(f"[rc={'0' if not fails else '1'}] report -> {REPORT.name}")
sys.exit(0 if not fails else 1)
