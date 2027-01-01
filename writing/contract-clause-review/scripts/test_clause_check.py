#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline regression tests for clause_check.py keyword boundary matching."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("clause_check.py")


def tree_mapping(text):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "contract.txt"
        out = Path(tmp) / "tree.json"
        src.write_text(text, encoding="utf-8")
        proc = subprocess.run([sys.executable, str(SCRIPT), "tree", str(src), "--json", str(out)],
                              capture_output=True, text=True)
        assert proc.returncode == 0, proc.stderr + proc.stdout
        data = json.loads(out.read_text(encoding="utf-8"))
    mapping = {c["no"]: c["key"] for c in data["clauses"]}
    for c in data["unresolved"]:
        mapping[c["no"]] = None
    return mapping, data


class KeywordBoundaryTests(unittest.TestCase):
    def test_ascii_keywords_match_only_full_words(self):
        mapping, data = tree_mapping(
            "1. AUDIT\nSupplier shall maintain standard accounting records for inspection.\n\n"
            "2. SERVICE FEEDBACK\nParty may review coffee service feedback.\n")
        self.assertIsNone(mapping.get("1"), "standard must not trigger nda/confidentiality")
        self.assertIsNone(mapping.get("2"), "coffee/feedback must not trigger fee/payment_terms")
        self.assertEqual(data["unresolvedCount"], 2)

    def test_ascii_keywords_keep_real_matches(self):
        mapping, data = tree_mapping(
            "1. CONFIDENTIALITY\nDiscloser requires a signed NDA and confidential treatment.\n\n"
            "2. INDEMNITY\nSupplier shall indemnify and hold harmless the customer.\n\n"
            "3. WARRANTY\nServices are provided as is, without warranty of any kind.\n\n"
            "4. PAYMENT\nInvoices are due within 30 days; late fees are non-refundable.\n\n"
            "5. TERMINATION\nEither party may terminate this agreement upon notice.\n")
        self.assertEqual(mapping.get("1"), "confidentiality")
        self.assertEqual(mapping.get("2"), "indemnification")
        self.assertEqual(mapping.get("3"), "warranty")
        self.assertEqual(mapping.get("4"), "payment_terms")
        self.assertEqual(mapping.get("5"), "termination")
        self.assertEqual(data["unresolvedCount"], 0)

    def test_chinese_keyword_matching_preserved(self):
        mapping, _ = tree_mapping(
            "1. 保密义务\n乙方应对保密信息承担保密义务。\n\n"
            "2. 付款与发票\n甲方应在收到发票后三十日内支付价款。\n")
        self.assertEqual(mapping.get("1"), "confidentiality")
        self.assertEqual(mapping.get("2"), "payment_terms")


if __name__ == "__main__":
    unittest.main()
