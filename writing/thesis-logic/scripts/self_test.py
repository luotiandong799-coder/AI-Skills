#!/usr/bin/env python3
"""Meaningful offline invariants for the Graduate Skills audit helper."""

import json
import io
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import graduate_audit as audit


def reference(doi="10.1000/new", number=1, title="A new soil carbon study"):
    return {
        "id": f"paper-{number}", "number": number, "title": title, "doi": doi,
        "authors": [{"family": "Example", "given": "A"}], "journal": "Example Journal",
        "year": 2025, "volume": "10", "pages": "1–10", "language": "en",
        "reading_level": "relevant_sections", "reading_source": "user-provided/source.pdf, results pp. 3–5",
        "eligibility": {"status": "verified", "route": "cas_major_zone1", "major_rank": 1, "year": 2025, "source_url": "https://example.org/rank-record"},
    }


class AuditTests(unittest.TestCase):
    def test_doctor_accepts_standalone_without_nature(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            result = audit.doctor(Path(directory))
            self.assertTrue(result["core_available"])
            self.assertTrue(result["ready"])
            self.assertFalse(result["required_available"])
            self.assertEqual(result["operational_mode"], "standalone")
            self.assertEqual(len(result["optional_adapters"]), 7)
            self.assertEqual(len(result["missing_adapters"]), 7)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(["doctor", "--skills-root", directory]), 0)

    def test_doctor_strict_nature_is_explicit(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            base = Path(directory)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(["doctor", "--skills-root", directory, "--require-nature"]), 1)
            for name in audit.REQUIRED_SKILLS:
                path = base / name / "SKILL.md"
                path.parent.mkdir()
                path.write_text("Available test adapter", encoding="utf-8")
            result = audit.doctor(base, require_nature=True)
            self.assertTrue(result["required_available"])
            self.assertTrue(result["ready"])
            self.assertEqual(result["operational_mode"], "nature_enhanced")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(["doctor", "--skills-root", directory, "--require-nature"]), 0)

    def test_doi_identity_preserves_suffix_and_balanced_parentheses(self):
        self.assertEqual(audit.normalize_doi("https://doi.org/10.1021/es960456%2B"), "10.1021/es960456+")
        self.assertEqual(audit.normalize_doi("(DOI: 10.1016/S0012-8252(00)00011-8)."), "10.1016/s0012-8252(00)00011-8")
        self.assertEqual(audit.extract_dois("[DOI](https://doi.org/10.1021/es960456+)。"), {"10.1021/es960456+"})
        self.assertEqual(audit.extract_dois("https://doi.org/10.1000/paper?utm_source=reader"), {"10.1000/paper"})

    def test_docx_notes_are_in_inventory_but_reference_section_not_overlap_body(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            path = Path(directory) / "chapter.docx"
            xml = '''<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>正文中的机制。</w:t></w:r></w:p><w:p><w:r><w:t>参考文献</w:t></w:r></w:p><w:p><w:r><w:t>https://doi.org/10.1021/es960456+</w:t></w:r></w:p></w:body></w:document>'''
            note = '''<w:footnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:footnote><w:p><w:r><w:t>doi:10.1000/footnote</w:t></w:r></w:p></w:footnote></w:footnotes>'''
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
                archive.writestr("word/footnotes.xml", note)
                archive.writestr("word/_rels/document.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="hyperlink" Target="https://doi.org/10.1000/linked" TargetMode="External" /></Relationships>')
            result = audit.build_inventory([str(path)])
            self.assertEqual(set(result["dois"]), {"10.1021/es960456+", "10.1000/footnote", "10.1000/linked"})
            self.assertEqual(result["documents"][0]["body_text"].strip(), "正文中的机制。")

    def test_inventory_structured_doi_keys_and_unsupported_scope(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            base = Path(directory)
            (base / "ledger.json").write_text(json.dumps({"10.1000/ALREADY": ["old draft"], "references": [{"title": "An Existing Study", "doi": "10.1000/second"}]}), encoding="utf-8")
            (base / "scan.pdf").write_bytes(b"%PDF-1.4\nnot-read")
            result = audit.build_inventory([str(base)])
            self.assertIn("10.1000/already", result["dois"])
            self.assertIn(audit.normalize_title("An Existing Study"), result["titles"])
            self.assertFalse(result["scope"]["scope_complete_for_supported_documents"])
            self.assertEqual(len(result["scope"]["unsupported_files"]), 1)

    def test_reference_reuse_duplicate_and_numeric_citations(self):
        prior = {"dois": ["10.1000/old"], "titles": [], "documents": []}
        refs = [reference("10.1000/OLD", 1), reference("10.1000/new", 2, "Other study"), reference("https://doi.org/10.1000/new", 3, "Other study")]
        result = audit.check_materials(prior, refs, "这些证据[1—3]，但另一个引文[4]没有书目。", target=2, tolerance=0)
        codes = {item["code"] for item in result["issues"]}
        self.assertIn("previously_used_reference", codes)
        self.assertIn("duplicate_candidate_doi", codes)
        self.assertEqual(result["summary"]["unique_new_count"], 1)
        self.assertEqual(result["numeric_citations"]["undefined_citations"], [4])
        self.assertFalse(result["external_verification_performed"])

    def test_jcr_is_not_cas_and_metadata_is_not_content_reading(self):
        ref = reference()
        ref["eligibility"] = {"status": "verified", "route": "jcr_q1", "year": 2025, "source_url": "https://example.org"}
        ref["reading_level"] = "metadata_only"
        result = audit.check_materials({"dois": [], "titles": [], "documents": []}, [ref], "结论[1]。", target=1, tolerance=0, source_policy="cas1-or-ni")
        codes = {item["code"] for item in result["issues"]}
        self.assertIn("eligibility_provenance_incomplete", codes)
        self.assertIn("no_content_reading", codes)

    def test_literal_overlap_never_certifies_semantic_originality(self):
        old = "矿物表面的有机碳与微生物释放的转化产物在多次输入过程中持续发生相互作用，因此需要测定残体来源碳的实际矿化和保留。"
        prior = {"dois": [], "titles": [], "documents": [{"path": "prior.txt", "body_text": old}]}
        result = audit.check_materials(prior, [reference()], old + "新增结果[1]。", target=1, tolerance=0)
        self.assertTrue(result["body_overlap_candidates"])
        self.assertTrue(result["semantic_review_required"])
        empty = audit.check_materials({"dois": [], "titles": [], "documents": []}, [reference()], "不同内容[1]。", target=1, tolerance=0)
        self.assertEqual(empty["status"], "no_machine_flags")
        self.assertTrue(empty["semantic_review_required"])

    def test_bridge_references_not_counted_as_new_and_output_protects_sources(self):
        bridge = reference("10.1000/old", 1)
        bridge["role"] = "bridge_existing"
        result = audit.check_materials({"dois": ["10.1000/old"], "titles": [], "documents": []}, [bridge, reference(number=2, title="A different new paper")], "已有观点[1]和新增证据[2]。", target=1, tolerance=0)
        self.assertEqual(result["summary"]["unique_new_count"], 1)
        self.assertFalse(result["review_required"])
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            path = Path(directory) / "source.txt"
            path.write_text("original", encoding="utf-8")
            with self.assertRaises(ValueError):
                audit.write_json(path, {}, [path])
            self.assertEqual(path.read_text(encoding="utf-8"), "original")

    def test_nature_index_provenance_requires_official_list(self):
        ref = reference()
        ref["eligibility"] = {"status": "verified", "route": "nature_index", "source_url": "https://www.nature.com/nature-index/faq#journals", "journal_present": True}
        self.assertTrue(audit.eligibility_provenance(ref)["provenance_fields_complete"])
        ref["eligibility"]["source_url"] = "https://example.org/nature-family"
        self.assertFalse(audit.eligibility_provenance(ref)["provenance_fields_complete"])

    def test_explicit_exclusion_prevents_candidate_from_becoming_prior(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            base = Path(directory)
            (base / "prior.txt").write_text("doi:10.1000/old", encoding="utf-8")
            draft = base / "draft.txt"
            draft.write_text("doi:10.1000/new", encoding="utf-8")
            result = audit.build_inventory([str(base)], excludes=[str(draft)])
            self.assertEqual(result["dois"], ["10.1000/old"])
            self.assertEqual(result["scope"]["excluded_paths"], [str(draft.resolve())])

    def test_empty_or_unread_scope_not_certified_complete(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            result = audit.build_inventory([directory])
            self.assertFalse(result["scope"]["scope_complete_for_supported_documents"])

    def test_cli_inventory_then_check_preserves_sources(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            base = Path(directory)
            prior = base / "prior.txt"
            refs = base / "refs.json"
            draft = base / "draft.txt"
            inventory = base / "inventory.json"
            report = base / "report.json"
            prior.write_text("前文实际使用的文献doi:10.1000/old", encoding="utf-8")
            refs.write_text(json.dumps({"references": [reference()]}), encoding="utf-8")
            draft.write_text("新的具体论述及对应证据[1]。", encoding="utf-8")
            originals = {path: path.read_bytes() for path in (prior, refs, draft)}
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(["inventory", "--paths", str(prior), "--out", str(inventory)]), 0)
                self.assertEqual(audit.main(["check", "--prior", str(inventory), "--references", str(refs), "--draft", str(draft), "--out", str(report), "--target", "1", "--tolerance", "0"]), 0)
            output = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(output["status"], "no_machine_flags")
            self.assertFalse(output["external_verification_performed"])
            self.assertTrue(output["semantic_review_required"])
            for path, raw in originals.items():
                self.assertEqual(path.read_bytes(), raw)

    def test_inventory_rejects_explicit_source_as_output_even_when_excluded(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            base = Path(directory)
            for suffix, contents in ((".txt", "论文原稿中的具体描述。doi:10.1000/keep"), (".json", '{"10.1000/keep": ["既有引文"]}')):
                source = base / ("source" + suffix)
                source.write_text(contents, encoding="utf-8")
                original = source.read_bytes()
                for exclude in (False, True):
                    with self.subTest(suffix=suffix, excluded=exclude):
                        args = ["inventory", "--paths", str(source), "--out", str(source)]
                        if exclude:
                            args += ["--exclude", str(source)]
                        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                            self.assertEqual(audit.main(args), 2)
                        self.assertEqual(source.read_bytes(), original)

    def test_directory_scan_skips_state_but_explicit_state_file_is_readable(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            base = Path(directory)
            chapter = base / "chapter.txt"
            chapter.write_text("前文实际引用doi:10.1000/chapter", encoding="utf-8")
            state = base / ".graduate-skills"
            state.mkdir()
            ledger = state / "specific-claims.json"
            ledger.write_text('{"10.1000/state-copy": ["正文副本"]}', encoding="utf-8")
            report = state / "prior-inventory.json"
            report.write_text('{"kind":"graduate-skills-inventory","dois":["10.1000/recursive-copy"]}', encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(["inventory", "--paths", str(base), "--out", str(report)]), 0)
            result = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(result["dois"], ["10.1000/chapter"])
            self.assertEqual(result["scope"]["files_read"], [str(chapter.resolve())])
            explicit = audit.build_inventory([str(ledger)])
            self.assertEqual(explicit["dois"], ["10.1000/state-copy"])

    def test_directory_scan_can_replace_own_report_without_ingesting_it(self):
        with tempfile.TemporaryDirectory(prefix="graduated-audit-") as directory:
            base = Path(directory)
            chapter = base / "chapter.txt"
            chapter.write_text("原论文doi:10.1000/actual", encoding="utf-8")
            report = base / "inventory.json"
            report.write_text('{"kind":"graduate-skills-inventory","dois":["10.1000/previous-report-only"]}', encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(["inventory", "--paths", str(base), "--out", str(report)]), 0)
            result = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(result["dois"], ["10.1000/actual"])
            self.assertNotIn(str(report.resolve()), result["scope"]["files_read"])
            self.assertEqual(chapter.read_text(encoding="utf-8"), "原论文doi:10.1000/actual")


    def test_author_defined_book_does_not_require_journal_rank_or_volume(self):
        book = {"number": 1, "title": "Synthetic history monograph", "authors": [{"family": "Example"}], "publisher": "Example Press", "year": 2020, "language": "en", "source_type": "book", "isbn": "synthetic-local-identifier", "reading_level": "relevant_sections", "reading_source": "author-provided primary text, chapter 2"}
        result = audit.check_materials({"dois": [], "titles": [], "documents": []}, [book], "A source-grounded interpretation[1].")
        self.assertEqual(result["status"], "no_machine_flags")
        self.assertIsNone(result["reference_target"])
        self.assertFalse(result["external_verification_performed"])

    def test_strict_both_policy_does_not_accept_only_one_rank(self):
        result = audit.eligibility_provenance(reference(), "cas1-and-ni")
        self.assertIn("both_CAS_and_Nature_Index_routes_required", result["gaps"])

    def test_explicit_source_policy_has_no_silent_language_exemption(self):
        chinese = {"language": "zh"}
        self.assertTrue(audit.eligibility_provenance(chinese, "author-defined")["provenance_fields_complete"])
        self.assertFalse(audit.eligibility_provenance(chinese, "cas1-or-ni")["provenance_fields_complete"])
        self.assertFalse(audit.eligibility_provenance(chinese, "cas1-and-ni")["provenance_fields_complete"])

    def test_legacy_inventory_remains_readable(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            prior = base / "old.json"; prior.write_text('{"kind":"graduated-skills-inventory","dois":[],"titles":[],"documents":[]}', encoding="utf-8")
            refs = base / "refs.json"; refs.write_text(json.dumps([reference()]), encoding="utf-8")
            draft = base / "draft.txt"; draft.write_text("Evidence[1].", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(["check", "--prior", str(prior), "--references", str(refs), "--draft", str(draft), "--out", str(base / "report.json")]), 0)


def load_tests(loader, tests, pattern):
    tests.addTests(loader.loadTestsFromName("test_thesis_review"))
    return tests


if __name__ == "__main__":
    unittest.main(verbosity=2)
