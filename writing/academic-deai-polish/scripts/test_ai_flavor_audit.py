#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ai_flavor_audit.py (v2.1) 单元测试：覆盖十类指纹、结构告警与语体门禁。"""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import ai_flavor_audit as audit


class TestAiFlavorAuditV21(unittest.TestCase):
    def _write_temp(self, content: str, suffix: str = ".md") -> Path:
        tmp = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=suffix, delete=False
        )
        tmp.write(content)
        tmp.close()
        self.addCleanup(lambda p=Path(tmp.name): p.unlink(missing_ok=True))
        return Path(tmp.name)

    def test_colloquial_and_em_dash_gates_trigger(self) -> None:
        text = (
            "## 实验讨论\n\n"
            "这套模型跑下来真的强，说白了就是踩坑之后一点一点磨出来的。\n\n"
            "该方法的优势在于——它不依赖标注数据——同时推理更快，在 2022–2024 年测试集上 AUC 为 0.8997。\n"
        )
        p = self._write_temp(text)
        rep = audit.analyze_file(p)

        self.assertGreaterEqual(rep["colloquial_total"], 3)
        self.assertEqual(len(rep["colloquial_paras"]), 1)
        self.assertEqual(len(rep["dash_over_limit_paras"]), 1)
        self.assertEqual(rep["dash_over_limit_paras"][0]["count"], 2)
        self.assertFalse(rep["register_ok"])

    def test_paired_contrast_patterns_no_double_count(self) -> None:
        text = (
            "离线训练不是为了追求复杂网络结构，而是为了满足 CPU 推理延迟约束。"
            "低误报率并不代表检测能力不足，但至少说明操作点设置偏保守，这并不等于模型失效。\n"
        )
        hits = audit.count_pattern_hits(text)["10_成对转折与否定收束"]
        self.assertEqual(len(hits), 4)
        self.assertIn("并不代表", hits)
        self.assertIn("并不等于", hits)
        self.assertIn("但至少", hits)

    def test_nested_numbers_ignore_equation_refs(self) -> None:
        eq_text = (
            "由式 (1) 和式（2）可得季节循环阈值，进一步结合公式 (3) 与 Eq. (4) 完成强度计算。"
        )
        self.assertEqual(audit.count_nested_numbers(eq_text), 0)

        list_text = (
            "系统包含三个步骤：（1）读取逐日海温数据；（2）按滑动窗口计算阈值；（3）输出事件表。"
        )
        self.assertEqual(audit.count_nested_numbers(list_text), 3)

    def test_symmetric_paragraph_runs_same_section_only(self) -> None:
        para_a = (
            "南海海洋热浪检测采用逐格点滑动窗口计算季节气候态，随后以九十分位阈值识别连续五天以上的异常高温过程，"
            "并按间隔不超过两天规则合并相邻事件后写入历史事件数据库。"
        )
        para_b = (
            "概率预报模块基于十八维海温气象与滞后气候指数特征训练轻量分类模型，再通过等渗回归校准输出未来七天和十四天的"
            "起报概率及各等级累积概率，确保测试集概率可靠性误差达标。"
        )
        para_c = (
            "在线服务采用只读特征表与本地模型文件完成逐格点推理，前端通过分片热力图、事件明细表与评估视图向用户展示预报"
            "结果与分区统计信息，同时通过令牌认证控制管理接口权限。"
        )
        text = f"## 第三章\n\n{para_a}\n\n{para_b}\n\n{para_c}\n"
        p = self._write_temp(text)
        rep = audit.analyze_file(p)
        self.assertEqual(rep["symmetric_para_runs"], [(1, 3)])

        # 跨章节不应误判为连续对称段长
        text_split = f"## 第三章\n\n{para_a}\n\n{para_b}\n\n## 第四章\n\n{para_c}\n"
        p2 = self._write_temp(text_split)
        rep2 = audit.analyze_file(p2)
        self.assertEqual(rep2["symmetric_para_runs"], [])

        # 短句/短条目（<60字）不应误判为对称正文段
        short_text = (
            "## 简表\n\n"
            "模块一负责数据读取与格式校验。\n\n"
            "模块二负责事件检测与等级划分。\n\n"
            "模块三负责模型推理与接口返回。\n"
        )
        p3 = self._write_temp(short_text)
        rep3 = audit.analyze_file(p3)
        self.assertEqual(rep3["symmetric_para_runs"], [])

    def test_clean_academic_snf_passes_all_gates(self) -> None:
        text = (
            "## 实验与方法\n\n"
            "气候态季节循环按每格点逐日 ±5 天滑动窗口计算，90% 分位作为热浪判定阈值[2]，强度由式 (3) 定义。\n\n"
            "在 2022–2024 年独立测试集上，7 天起报概率 ROC-AUC 为 0.8997，ECE 为 0.0295，"
            "事件级 PR-AUC 为 0.1061（持续性基线的 2.17 倍）。"
            "受限于事件级误报比偏高（FAR 0.850），当前版本仅发布概率产品与分级风险提示，暂不启用确定性事件告警。\n"
        )
        p = self._write_temp(text)
        rep = audit.analyze_file(p)
        self.assertTrue(rep["register_ok"])
        self.assertEqual(rep["colloquial_total"], 0)
        self.assertEqual(rep["dash_over_limit_paras"], [])
        self.assertEqual(rep["nested_num_paras"], [])
        self.assertEqual(rep["total_hits"], 0)

    def test_diff_check_outputs_register_and_fidelity_gates(self) -> None:
        old_p = self._write_temp(
            "综上所述，该系统不是为了追求复杂网络，而是为了赋能全流程落地，测试集 AUC 为 0.8997[2]。\n"
        )
        new_p = self._write_temp(
            "系统选用轻量线性模型以满足 CPU 延迟约束，测试集 AUC 为 0.8997[2]，说白了确实稳。\n"
        )
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = audit.print_diff_report(old_p, new_p, skip_refs=True)
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        self.assertIn("学术语体与防降重过度门禁", out)
        self.assertIn("[FAIL] 检测到口语化漂移", out)
        self.assertIn("[PASS] 引用编号完全一致", out)
        self.assertIn("[PASS] 原文数值/年份/指标令牌全部保留", out)

    def test_diff_gate_passes_clean_and_fails_on_drift(self) -> None:
        import diff_gate

        old_p = self._write_temp("测试集 AUC 为 0.8997[2]。\n")
        drift_p = self._write_temp("测试集 AUC 为 0.8997[2]，说白了确实稳。\n")
        fails = diff_gate.gate_failures(old_p, drift_p)
        self.assertTrue(any("口语化漂移" in f for f in fails))
        self.assertEqual(diff_gate.main([str(old_p), str(old_p)]), 0)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = diff_gate.main([str(old_p), str(drift_p)])
        self.assertEqual(rc, 2)
        self.assertIn("GATE FAIL", buf.getvalue())

    def test_diff_gate_cli_exit_code(self) -> None:
        import subprocess
        import sys

        old_p = self._write_temp("测试集 AUC 为 0.8997[2]。\n")
        drift_p = self._write_temp("测试集 AUC 为 0.8997[2]，说白了确实稳。\n")
        script = Path(__file__).resolve().parent / "diff_gate.py"
        r_bad = subprocess.run(
            [sys.executable, str(script), str(old_p), str(drift_p)],
            capture_output=True, text=True,
        )
        self.assertEqual(r_bad.returncode, 2)
        self.assertIn("GATE FAIL", r_bad.stdout)
        r_ok = subprocess.run(
            [sys.executable, str(script), str(old_p), str(old_p)],
            capture_output=True, text=True,
        )
        self.assertEqual(r_ok.returncode, 0)
        self.assertIn("GATE PASS", r_ok.stdout)


if __name__ == "__main__":
    unittest.main()
