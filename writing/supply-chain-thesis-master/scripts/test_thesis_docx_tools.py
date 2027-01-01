"""supply-chain-thesis-master docx 工具离线回归（不联网、不依赖真实论文）。

覆盖：普通正文段落与表格单元格段落均被遍历、文档顺序、空文档不崩、保量对比、零宽增删。
运行：python3 scripts/test_thesis_docx_tools.py
"""
import os
import sys
import tempfile
import unittest

import docx

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import polish_audit  # noqa: E402
import zerowidth  # noqa: E402


class ThesisDocxToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _path(self, name):
        return os.path.join(self.dir, name)

    def test_polish_audit_reads_normal_body_paragraphs(self):
        path = self._path("normal.docx")
        d = docx.Document()
        d.add_paragraph("仓储作业优化对企业降本增效具有重要意义，本文对此展开系统研究。")
        d.add_paragraph("智能仓储建设需要加强库存周转与拣选流程协同，已有研究给出证据[1]并指出不足[3]。")
        d.add_paragraph("[1] 张三. 仓储作业优化研究[J]. 北京: 某出版社, 2024.")
        d.add_paragraph("[2] 李四. 库存管理研究[J]. 上海: 某出版社, 2023.")
        d.save(path)

        report = polish_audit.diagnose(docx.Document(path))
        self.assertIn("检查段落数：2", report)
        self.assertIn("| 泛化结尾/意义声明 | 1 |", report)
        self.assertIn("| AI 高频词 | 1 段 |", report)
        self.assertIn("| 引用断链 | 1 | [3] |", report)
        self.assertIn("| 文献未被引用 | 1 | [2] |", report)

    def test_polish_audit_empty_document_does_not_crash(self):
        path = self._path("empty.docx")
        docx.Document().save(path)
        report = polish_audit.diagnose(docx.Document(path))
        self.assertIn("检查段落数：0", report)
        self.assertIn("均值 0.0 字", report)

    def test_polish_audit_mixed_document_order_and_para_filter(self):
        path = self._path("mixed.docx")
        d = docx.Document()
        table = d.add_table(rows=1, cols=1)
        table.cell(0, 0).paragraphs[0].text = "表格内段落说明通过数字化赋能仓储作业并优化拣选路径。"
        d.add_paragraph("普通正文段落强调库存管理对供应链稳定运行具有重要意义。")
        d.save(path)

        doc = docx.Document(path)
        full = polish_audit.diagnose(doc)
        self.assertIn("检查段落数：2", full)
        self.assertIn("| 泛化结尾/意义声明 | 1 |", full)
        self.assertIn("| AI 高频词 | 1 段 |", full)

        first = polish_audit.diagnose(doc, only=1)
        self.assertIn("检查段落数：1", first)
        self.assertIn("| 泛化结尾/意义声明 | 0 |", first)
        self.assertIn("| AI 高频词 | 1 段 |", first)

        second = polish_audit.diagnose(doc, only=2)
        self.assertIn("检查段落数：1", second)
        self.assertIn("| 泛化结尾/意义声明 | 1 |", second)
        self.assertIn("| AI 高频词 | 0 段 |", second)

    def test_polish_audit_compare_normal_documents(self):
        orig = self._path("orig.docx")
        new = self._path("new.docx")
        body = "仓储作业优化需要结合真实业务数据进行分析研究并形成可执行方案，从而改善库存周转效率与订单履约水平。"
        ref = "[1] 张三. 仓储研究[J]. 2024."
        for p in (orig, new):
            d = docx.Document()
            d.add_paragraph(body)
            d.add_paragraph(ref)
            d.save(p)

        out = polish_audit.compare(orig, new)
        self.assertIn("保留率：100.0%", out)
        self.assertIn("✅ ≥92% 达标", out)
        self.assertIn("参考文献条目数：原文 1 → 改后 1 ✅ 条目数一致", out)

    def test_zerowidth_normal_and_table_paragraphs_roundtrip(self):
        src = self._path("src.docx")
        out = self._path("zw.docx")
        stripped = self._path("stripped.docx")
        normal = "仓储作业优化需要结合真实业务数据进行分析研究并形成可执行方案。"
        table_txt = "库存管理需要关注安全库存与订货点设置并定期复核周转情况。"
        ref = "[1] 张三. 仓储研究[J]. 2024."
        d = docx.Document()
        d.add_paragraph(normal)
        table = d.add_table(rows=1, cols=1)
        table.cell(0, 0).paragraphs[0].text = table_txt
        d.add_paragraph(ref)
        d.save(src)

        touched = zerowidth.add_zero_width(src, out, every=5, code="200B")
        self.assertEqual(touched["paras"], 2)
        self.assertGreater(touched["chars"], 0)

        added = docx.Document(out)
        self.assertIn("\u200b", added.paragraphs[0].text)
        self.assertIn("\u200b", added.tables[0].cell(0, 0).text)
        self.assertNotIn("\u200b", added.paragraphs[-1].text)

        removed = zerowidth.strip_zero_width(out, stripped)
        self.assertEqual(removed, touched["chars"])
        cleaned = docx.Document(stripped)
        self.assertEqual(cleaned.paragraphs[0].text, normal)
        self.assertEqual(cleaned.tables[0].cell(0, 0).text, table_txt)
        self.assertEqual(cleaned.paragraphs[-1].text, ref)


if __name__ == "__main__":
    unittest.main()
