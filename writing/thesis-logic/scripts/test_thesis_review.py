#!/usr/bin/env python3
"""Behavioral tests for the bounded thesis-review helper; no external services."""
from __future__ import annotations

from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import thesis_review as review


def chapter(identity, *, requires=None, provides=None, depends=None, handoff=None):
    return {"id": identity, "question": "Which interpretation follows from the supplied documents?", "purpose": "Develop a bounded document-based argument.", "requires": requires or [], "provides": provides or [], "depends_on": depends or [], "handoff_to": handoff or []}


class ThesisReviewTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.calls = 0

    def tearDown(self):
        self.directory.cleanup()

    def run_cli(self, command, content, *, raw=False, same_output=False, output=None):
        self.calls += 1
        source = self.root / ("draft.txt" if command == "precision" else "input.json")
        source.write_bytes(content if raw else json.dumps(content, ensure_ascii=False).encode())
        before = source.read_bytes()
        output = source if same_output else output or self.root / f"report-{self.calls}.json"
        flag = {"outline": "--map", "precision": "--draft", "learn": "--feedback"}[command]
        capture = io.StringIO()
        with redirect_stdout(capture):
            code = review.main([command, flag, str(source), "--out", str(output)])
        result = json.loads(capture.getvalue())
        self.assertEqual(source.read_bytes(), before)
        self.assertFalse(result["external_verification_performed"])
        self.assertTrue(result["semantic_review_required"])
        return code, result, output

    def test_valid_humanities_map_has_no_fixed_chapter_order(self):
        data = {"available_inputs": ["archive"], "chapters": [chapter("interpretation", requires=["context"], provides=["argument"], depends=["context"]), chapter("context", requires=["archive"], provides=["context"], handoff=["interpretation"])]}
        code, result, _ = self.run_cli("outline", data)
        self.assertEqual(code, 0)
        self.assertEqual(result["issues"], [])

    def test_cycle_is_reported(self):
        data = {"chapters": [chapter("a", provides=["a-result"], depends=["b"]), chapter("b", provides=["b-result"], depends=["a"])]}
        code, result, _ = self.run_cli("outline", data)
        self.assertEqual(code, 0)
        self.assertTrue(any(x["code"] == "dependency_cycle" for x in result["issues"]))

    def test_unknown_dependency_and_unresolved_handoff(self):
        data = {"chapters": [chapter("a", provides=["context"], handoff=["b"]), chapter("b", requires=["evidence"], depends=["missing"])]}
        _, result, _ = self.run_cli("outline", data)
        self.assertTrue({"unknown_chapter", "unresolved_requirement", "handoff_without_matching_requirement", "handoff_missing_dependency"}.issubset({x["code"] for x in result["issues"]}))

    def test_transitive_unconnected_output_is_not_silently_inherited(self):
        data = {"chapters": [chapter("a", provides=["source"]), chapter("b", depends=["a"]), chapter("c", requires=["source"], depends=["b"])]}
        _, result, _ = self.run_cli("outline", data)
        issue = next(x for x in result["issues"] if x["code"] == "unresolved_requirement")
        self.assertEqual(issue["unconnected_providers"], ["a"])

    def test_invalid_schema_is_typed_json_and_exit_two(self):
        code, result, output = self.run_cli("outline", {"chapters": [{"id": "a"}]})
        self.assertEqual(code, 2)
        self.assertEqual(result["error"]["code"], "schema_error")
        self.assertEqual(json.loads(output.read_text())["status"], "input_error")

    def test_duplicate_json_keys_are_rejected(self):
        code, result, _ = self.run_cli("learn", b'{"scope":"project","scope":"global"}', raw=True)
        self.assertEqual(code, 2)
        self.assertEqual(result["error"]["code"], "invalid_json")

    def test_unpaired_unicode_is_a_typed_input_error(self):
        code, result, _ = self.run_cli("outline", b'{"project_id":"\\ud800","chapters":[]}', raw=True)
        self.assertEqual(code, 2)
        self.assertEqual(result["error"]["code"], "invalid_json_unicode")

    def test_output_cannot_replace_source(self):
        code, result, _ = self.run_cli("outline", {"chapters": [chapter("a")]}, same_output=True)
        self.assertEqual(code, 2)
        self.assertEqual(result["error"]["code"], "output_conflict")

    def test_precision_finds_locations_without_rewriting(self):
        text = "第一行。\n该制度具有重要意义。\nThe method significantly improves performance.\n"
        code, result, _ = self.run_cli("precision", text.encode(), raw=True)
        self.assertEqual(code, 0)
        self.assertEqual([x["line"] for x in result["candidates"]], [2, 3])
        self.assertEqual(result["candidates"][0]["column"], 4)
        self.assertFalse(result["automatic_rewrites_performed"])
        self.assertIn("only when applicable", result["candidates"][0]["rewriting_questions"]["evidence"])

    def test_cli_emits_utf8_json_with_chinese_matches(self):
        source, output = self.root / "中文草稿.txt", self.root / "result.json"
        source.write_text("该制度具有重要意义。", encoding="utf-8")
        before = source.read_bytes()
        result = subprocess.run([sys.executable, "-B", review.__file__, "precision", "--draft", str(source), "--out", str(output)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
        payload = json.loads(result.stdout.decode("utf-8"))
        self.assertEqual(payload["candidate_count"], 1)
        self.assertEqual(source.read_bytes(), before)

    def test_precise_humanities_prose_needs_no_numbers(self):
        text = "作者根据已提供的会议记录，比较制度变更前后代表资格的解释，并以相应档案位置说明论证依据。"
        _, result, _ = self.run_cli("precision", text.encode(), raw=True)
        self.assertEqual(result["candidates"], [])
        self.assertNotIn("missing_numbers", json.dumps(result))

    def test_code_examples_are_not_prose_candidates(self):
        text = "```text\n具有重要意义\n```\n这里列出制度文件的出处。"
        _, result, _ = self.run_cli("precision", text.encode(), raw=True)
        self.assertEqual(result["candidates"], [])

    def feedback(self, accepted=False):
        return {"scope": "project", "project_id": "test-thesis", "feedback": [{"issue": "An object was unnamed.", "lesson": "Name the documented actor.", "applies_when": "The source identifies that actor.", "source": "Explicit author feedback fixture.", "author_accepted": accepted}]}

    def test_feedback_remains_candidate_without_acceptance(self):
        data = self.feedback()
        _, result, _ = self.run_cli("learn", data)
        self.assertEqual(result["lessons"][0]["status"], "candidate")
        self.assertEqual(result["feedback_source_sha256"], hashlib.sha256(json.dumps(data, ensure_ascii=False).encode()).hexdigest())
        self.assertFalse(result["global_skill_modified"])
        self.assertFalse(result["model_training_performed"])

    def test_acceptance_is_recorded_not_verified(self):
        _, result, _ = self.run_cli("learn", self.feedback(True))
        self.assertEqual(result["lessons"][0]["status"], "author_accepted")
        self.assertEqual(result["lessons"][0]["acceptance_basis"], "input_declaration_not_independently_verified")
        self.assertFalse(result["author_acceptance_independently_verified"])

    def test_second_feedback_batch_cannot_replace_learning_history(self):
        code, first_report, output = self.run_cli("learn", self.feedback())
        self.assertEqual(code, 0)
        before = output.read_bytes()
        second_batch = self.feedback(True)
        second_batch["feedback"][0]["lesson"] = "A different accepted lesson."
        code, result, _ = self.run_cli("learn", second_batch, output=output)
        self.assertEqual(code, 2)
        self.assertEqual(result["error"]["code"], "existing_lesson_output")
        self.assertEqual(output.read_bytes(), before)
        self.assertEqual(json.loads(output.read_text())["lessons"], first_report["lessons"])

    def test_learning_cannot_replace_unknown_existing_json(self):
        output = self.root / "unrelated.json"
        before = b'{"keep":"unrelated project record"}\n'
        output.write_bytes(before)
        code, result, _ = self.run_cli("learn", self.feedback(), output=output)
        self.assertEqual(code, 2)
        self.assertEqual(result["error"]["code"], "existing_lesson_output")
        self.assertEqual(output.read_bytes(), before)

    def test_exclusive_publication_protects_a_racing_output(self):
        source, output = self.root / "source.json", self.root / "batch.json"
        source.write_text(json.dumps(self.feedback()))
        review.check_output(output, source, "learn")
        before = b'{"keep":"created after the initial check"}\n'
        output.write_bytes(before)
        with self.assertRaises(review.InputError) as raised:
            review.write_json(output, {"would": "replace history"}, exclusive=True)
        self.assertEqual(raised.exception.code, "existing_lesson_output")
        self.assertEqual(output.read_bytes(), before)

    def test_outline_and_precision_can_refresh_advisory_reports(self):
        for command, content, raw in [("outline", {"chapters": [chapter("a")]}, False), ("precision", "该制度具有重要意义。".encode(), True)]:
            output = self.root / f"{command}.json"
            output.write_text('{"old_report":true}')
            code, result, _ = self.run_cli(command, content, raw=raw, output=output)
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), result)

    def test_global_scope_is_rejected_at_root_and_item(self):
        for nested in [False, True]:
            data = self.feedback()
            if nested:
                data["feedback"][0]["scope"] = "global"
            else:
                data["scope"] = "global"
            code, result, _ = self.run_cli("learn", data)
            self.assertEqual(code, 2)
            self.assertEqual(result["error"]["code"], "unsupported_scope")

    def test_learning_cannot_write_skill_instructions(self):
        source = self.root / "feedback.json"
        source.write_text(json.dumps(self.feedback()))
        target = self.root / "SKILL.md"
        target.write_text("Existing instructions")
        capture = io.StringIO()
        with redirect_stdout(capture):
            code = review.main(["learn", "--feedback", str(source), "--out", str(target)])
        self.assertEqual(code, 2)
        self.assertEqual(target.read_text(), "Existing instructions")

    def test_learning_cannot_write_into_global_skill_directory(self):
        source = self.root / "feedback.json"
        source.write_text(json.dumps(self.feedback()))
        target = Path.home() / ".codex/skills/example-skill/lessons.json"
        with self.assertRaises(review.InputError) as raised:
            review.check_output(target, source, "learn")
        self.assertEqual(raised.exception.code, "unsafe_output")


if __name__ == "__main__":
    unittest.main()
