import importlib.util, json, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "clause_check.py"

class ClauseCheckNativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("clause_check", SCRIPT)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        cls.mod = m

    def test_chinese_tiao_and_nested_paren_hierarchy(self):
        text = "第一条 保密义务\n（1）商业秘密范围\n（2）保密期限\n第二条 付款方式\n（1）首付款\n"
        clauses = self.mod.split_clauses(text)
        self.assertEqual([c["no"] for c in clauses], ["1", "1.1", "1.2", "2", "2.1"])
        self.assertEqual(self.mod.clause_integrity(clauses), [])

    def test_plain_numeric_lines_not_parsed_as_clauses(self):
        self.assertEqual(self.mod.split_clauses("2024 年度总结\n10 万元作为首付款\n"), [])

    def test_colon_subclause_and_warranty_as_is(self):
        clauses = self.mod.split_clauses("3. 责任安排\n3.2：责任限制\n按现状提供。\n")
        self.assertEqual([c["no"] for c in clauses], ["3", "3.2"])
        self.assertEqual(self.mod.map_key({"no": "8", "title": "声明", "body": "按现状提供。"})[0], "warranty")

    def test_bom_ledger_cli(self):
        with tempfile.TemporaryDirectory() as td:
            lp = Path(td) / "bom.json"
            out = Path(td) / "out.json"
            lp.write_text(json.dumps({"contractName": "A", "party": "B", "rows": [{"no": "1", "text": "保密", "mustKeep": "否"}]}, ensure_ascii=False), encoding="utf-8-sig")
            p = subprocess.run([sys.executable, "-I", "-X", "utf8", str(SCRIPT), "ledger", str(lp), "--json", str(out)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(out.read_text("utf-8"))["summary"]["error"], 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
