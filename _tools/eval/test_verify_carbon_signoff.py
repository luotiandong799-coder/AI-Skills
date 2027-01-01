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

REQUIRED_SKILLS = (
    ("wb-artifact-verification", "engineering/wb-artifact-verification"),
    ("wb-execute-discipline", "engineering/wb-execute-discipline"),
    ("wb-skill-authoring", "engineering/wb-skill-authoring"),
)


class ProtectedIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="carbon_protected_integrity_")
        self.root = Path(self.tmp.name)
        tasks = []
        for skill, rel_dir in REQUIRED_SKILLS:
            sdir = self.root / rel_dir
            (sdir / "references").mkdir(parents=True)
            (sdir / "SKILL.md").write_text(f"# {skill}\n", encoding="utf-8", newline="\n")
            (sdir / "references" / "rule.md").write_text(f"rule for {skill}\n", encoding="utf-8", newline="\n")
            tasks.append({
                "skill": skill,
                "skill_dir": rel_dir,
                "skill_sha256": swap_runner.sha256_file(sdir / "SKILL.md"),
                "tree_sha256": swap_runner.skill_tree_hash(sdir),
            })
        self.skill_dir = self.root / "engineering" / "wb-execute-discipline"
        self.baseline_rel = carbon.DEFAULT_PROTECTED_BASELINE_REL
        baseline_file = self.root / self.baseline_rel
        baseline_file.parent.mkdir(parents=True)
        baseline = {
            "schema": "wb.rsi.protected_tasks.v2",
            "baseline_id": "test-post-r1655",
            "tasks": tasks,
        }
        baseline_file.write_text(json.dumps(baseline, indent=2) + "\n", encoding="utf-8", newline="\n")
        self.checks = carbon.build_protected_skill_checks(self.root, self.baseline_rel)

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_baseline_and_live_tree_pass(self):
        self.assertEqual([], carbon.validate_protected_skill_checks(self.checks, self.root, True))

    def test_reference_file_drift_is_detected_even_when_skill_md_unchanged(self):
        (self.skill_dir / "references" / "rule.md").write_text("rule changed\n", encoding="utf-8", newline="\n")
        errors = carbon.validate_protected_skill_checks(self.checks, self.root, True)
        self.assertTrue(any("PROTECTED_SKILL_DRIFT" in e for e in errors), errors)

    def test_skill_md_drift_is_detected(self):
        (self.skill_dir / "SKILL.md").write_text("# changed\n", encoding="utf-8", newline="\n")
        errors = carbon.validate_protected_skill_checks(self.checks, self.root, True)
        self.assertTrue(any("PROTECTED_SKILL_DRIFT" in e for e in errors), errors)

    def test_baseline_file_tampering_is_detected(self):
        p = self.root / self.baseline_rel
        data = json.loads(p.read_text(encoding="utf-8"))
        data["baseline_id"] = "tampered"
        p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
        errors = carbon.validate_protected_skill_checks(self.checks, self.root, True)
        self.assertTrue(any("baseline SHA mismatch" in e for e in errors), errors)

    def test_legacy_signoff_without_protected_checks_is_rejected_by_schema(self):
        ok, errors = carbon.validate_signoff({}, repo_root=self.root, verify_disk=False)
        self.assertFalse(ok)
        self.assertTrue(any("protected_skill_checks" in e for e in errors), errors)

    def test_missing_required_protected_skill_is_rejected(self):
        p = self.root / self.baseline_rel
        data = json.loads(p.read_text(encoding="utf-8"))
        data["tasks"] = data["tasks"][:1]
        p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
        stripped_checks = carbon.build_protected_skill_checks(self.root, self.baseline_rel)
        errors = carbon.validate_protected_skill_checks(stripped_checks, self.root, True)
        self.assertTrue(any("missing required skills" in e for e in errors), errors)

    def test_substituted_baseline_path_is_rejected(self):
        alt_rel = "_tools/eval/fake_protected_tasks.json"
        alt_file = self.root / alt_rel
        alt_file.write_bytes((self.root / self.baseline_rel).read_bytes())
        alt_checks = carbon.build_protected_skill_checks(self.root, alt_rel)
        errors = carbon.validate_protected_skill_checks(alt_checks, self.root, True)
        self.assertTrue(any("baseline_path must be" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
