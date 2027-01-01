import json
import sys
import tempfile
import unittest
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import swap_runner
import verify_carbon_signoff as carbon


class ProtectedIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="carbon_protected_integrity_")
        self.root = Path(self.tmp.name)
        self.skill_dir = self.root / "engineering" / "demo-skill"
        (self.skill_dir / "references").mkdir(parents=True)
        (self.skill_dir / "SKILL.md").write_text("# demo skill\n", encoding="utf-8")
        (self.skill_dir / "references" / "rule.md").write_text("rule one\n", encoding="utf-8")
        self.baseline_rel = "_tools/eval/protected_tasks_post_r1655.json"
        baseline_file = self.root / self.baseline_rel
        baseline_file.parent.mkdir(parents=True)
        baseline = {
            "schema": "wb.rsi.protected_tasks.v2",
            "baseline_id": "test-post-r1655",
            "tasks": [{
                "skill": "demo-skill",
                "skill_dir": "engineering/demo-skill",
                "skill_sha256": swap_runner.sha256_file(self.skill_dir / "SKILL.md"),
                "tree_sha256": swap_runner.skill_tree_hash(self.skill_dir),
            }],
        }
        baseline_file.write_text(json.dumps(baseline, indent=2) + "\n", encoding="utf-8")
        self.checks = carbon.build_protected_skill_checks(self.root, self.baseline_rel)

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_baseline_and_live_tree_pass(self):
        self.assertEqual([], carbon.validate_protected_skill_checks(self.checks, self.root, True))

    def test_reference_file_drift_is_detected_even_when_skill_md_unchanged(self):
        (self.skill_dir / "references" / "rule.md").write_text("rule changed\n", encoding="utf-8")
        errors = carbon.validate_protected_skill_checks(self.checks, self.root, True)
        self.assertTrue(any("PROTECTED_SKILL_DRIFT" in e for e in errors), errors)

    def test_skill_md_drift_is_detected(self):
        (self.skill_dir / "SKILL.md").write_text("# changed\n", encoding="utf-8")
        errors = carbon.validate_protected_skill_checks(self.checks, self.root, True)
        self.assertTrue(any("PROTECTED_SKILL_DRIFT" in e for e in errors), errors)

    def test_baseline_file_tampering_is_detected(self):
        p = self.root / self.baseline_rel
        data = json.loads(p.read_text(encoding="utf-8"))
        data["baseline_id"] = "tampered"
        p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        errors = carbon.validate_protected_skill_checks(self.checks, self.root, True)
        self.assertTrue(any("baseline SHA mismatch" in e for e in errors), errors)

    def test_legacy_signoff_without_protected_checks_is_rejected_by_schema(self):
        ok, errors = carbon.validate_signoff({}, repo_root=self.root, verify_disk=False)
        self.assertFalse(ok)
        self.assertTrue(any("protected_skill_checks" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
