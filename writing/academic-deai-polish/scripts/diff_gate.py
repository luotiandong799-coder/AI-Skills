#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_gate.py — academic-deai-polish 第 5 步的机判门禁（退出码 0 过 / 2 未过 / 1 用法错）。

为什么要有它：ai_flavor_audit.py --diff-check 是上游 v2.1 原样的"打印器" —— 即使报告里
写着 [FAIL] 检测到口语化漂移、[WARN] 原文数值缺失，退出码仍恒为 0（实测），流水线
（或 agent 循环）没法靠退出码拦住不合格的改写稿。本脚本复用 ai_flavor_audit 的分析
函数，按 SKILL.md 第 5 步的验收口径重算同一组判据并给退出码：

  语体门禁：口语/网络词命中=0；单段破折号 ≤1；逗句比 ≥1.25（句子数 <4 的短样本不判）
  事实保真：引用编号集合一致；原文数值/年份/指标令牌零丢失

用法：
    python scripts/diff_gate.py 改前文件 改后文件 [--include-refs]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ai_flavor_audit as audit


def gate_failures(old_path: Path, new_path: Path, skip_refs: bool = True) -> list[str]:
    """按 SKILL.md 第 5 步验收口径返回失败原因列表；空列表=门禁全过。"""
    new_rep = audit.analyze_file(new_path, skip_refs=skip_refs)
    old_cites, old_nums = audit.extract_fact_tokens(old_path, skip_refs=skip_refs)
    new_cites, new_nums = audit.extract_fact_tokens(new_path, skip_refs=skip_refs)
    fails: list[str] = []
    if new_rep["colloquial_total"] > 0:
        fails.append(f"口语化漂移 {new_rep['colloquial_total']} 处")
    if new_rep["dash_over_limit_paras"]:
        fails.append(f"单段破折号超标 {len(new_rep['dash_over_limit_paras'])} 段")
    if new_rep["sentences"] >= 4 and new_rep["comma_period_ratio"] < 1.25:
        fails.append(f"逗句比 {new_rep['comma_period_ratio']:.2f} < 1.25")
    if (old_cites - new_cites) or (new_cites - old_cites):
        fails.append("引用编号集合变动")
    if old_nums - new_nums:
        fails.append(f"原文数值缺失 {len(old_nums - new_nums)} 个")
    return fails


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="academic-deai-polish 改写前后机判门禁（退出码 0=全过 2=未过 1=用法/文件错）"
    )
    ap.add_argument("old", type=Path, help="改前文件")
    ap.add_argument("new", type=Path, help="改后文件")
    ap.add_argument("--include-refs", action="store_true", help="包含参考文献部分（默认跳过）")
    args = ap.parse_args(argv)
    for p in (args.old, args.new):
        if not p.exists():
            print(f"文件不存在：{p}", file=sys.stderr)
            return 1
    fails = gate_failures(args.old, args.new, skip_refs=not args.include_refs)
    if fails:
        print("GATE FAIL: " + "；".join(fails))
        return 2
    print("GATE PASS: 语体门禁与事实保真全过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
