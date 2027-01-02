#!/usr/bin/env python3
"""Regression tests for BibTeX verbatim url/doi fields in convert.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convert  # noqa: E402

BASE = {
    "type": "article",
    "title": "A & B: 100% _test_",
    "authors": ["张三"],
    "authors_complete": True,
    "journal": "C&D Journal",
    "year": "2026",
    "volume": "12",
    "issue": "3",
    "pages": "1-9",
    "doi": "10.1000/abc_def;v2",
    "url": "https://example.org/paper_a?x=1&y=2%20#frag~v1",
    "cnki_id": "CNKI-001",
}


class ConvertBibtexVerbatimTest(unittest.TestCase):
    def test_url_and_doi_are_not_latex_escaped(self):
        text, count, warnings = convert.render([dict(BASE)])
        self.assertEqual(count, 1)
        self.assertEqual(warnings, [])
        self.assertIn("  url = {https://example.org/paper_a?x=1&y=2%20#frag~v1}", text)
        self.assertIn("  doi = {10.1000/abc_def;v2}", text)
        for broken in (r"paper\_a", r"x=1\&y=2", r"\%20", r"\#frag", r"\textasciitilde{}"):
            self.assertNotIn(broken, text)

    def test_text_fields_still_escape_latex_specials(self):
        text, _, _ = convert.render([dict(BASE)])
        self.assertIn(r"  title = {{A \& B: 100\% \_test\_}}", text)
        self.assertIn(r"  journal = {C\&D Journal}", text)
        self.assertIn("  pages = {1--9}", text)

    def test_verbatim_fields_reject_unsafe_braces_backslash_whitespace(self):
        cases = [
            ("url", "https://example.org/a}b"),
            ("url", "https://example.org/a{b"),
            ("url", "https://example.org/a\\b"),
            ("url", "https://example.org/a b"),
            ("doi", "10.1000/abc}def"),
            ("doi", "10.1000/abc\\def"),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                with self.assertRaises(ValueError):
                    convert.render([dict(BASE, **{field: value})])

    def test_ris_url_preserved_verbatim(self):
        ris = (
            "TY  - JOUR\nTI  - T & T\nAU  - A\nJO  - J\nPY  - 2026\n"
            "UR  - https://example.org/a_b?x=1&y=2%20#f\nER  - \n"
        )
        records = convert.parse_tagged(ris, "ris")
        text, count, _ = convert.render(records)
        self.assertEqual(count, 1)
        self.assertIn("  url = {https://example.org/a_b?x=1&y=2%20#f}", text)
        self.assertIn(r"  title = {{T \& T}}", text)

    def test_cli_writes_raw_url_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "in.json"
            out = root / "out.bib"
            src.write_text(json.dumps([BASE], ensure_ascii=False), encoding="utf-8")
            cmd = [sys.executable, str(Path(convert.__file__).resolve()), str(src),
                   "--format", "json", "--output", str(out)]
            first = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn('"entries": 1', first.stdout)
            bib = out.read_text(encoding="utf-8")
            self.assertIn("  url = {https://example.org/paper_a?x=1&y=2%20#frag~v1}", bib)
            self.assertIn("  doi = {10.1000/abc_def;v2}", bib)
            second = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(second.returncode, 1)
            self.assertEqual(out.read_text(encoding="utf-8"), bib)


if __name__ == "__main__":
    unittest.main(verbosity=2)
