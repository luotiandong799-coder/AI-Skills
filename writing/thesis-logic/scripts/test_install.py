#!/usr/bin/env python3
"""Installation tests use synthetic runtime files in isolated temporary folders."""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import install_skill as installer


def fixture_source(base: Path) -> Path:
    source = base / "source"
    for relative in (*installer.REQUIRED_FILES, "references/guide.md"):
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("version-new: " + relative, encoding="utf-8")
    for relative in (".git/config", "examples/private-note.txt", ".graduate-skills/context.json", "references/paper.pdf", "scripts/install_skill.py", "scripts/__pycache__/cached.pyc"):
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("must not be installed", encoding="utf-8")
    return source


class InstallTests(unittest.TestCase):
    def test_default_destination_uses_codex_home(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            expected = (Path(directory) / "custom-codex" / "skills").resolve()
            self.assertEqual(installer.default_skills_dir({"CODEX_HOME": str(Path(directory) / "custom-codex")}), expected)
            with patch.object(Path, "home", return_value=Path(directory)):
                self.assertEqual(installer.default_skills_dir({}), (Path(directory) / ".codex/skills").resolve())

    def test_new_install_copies_only_runtime_files(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            result = installer.install_skill(source, base / "skills")
            target = Path(result["target"])
            self.assertEqual(result["status"], "installed")
            self.assertEqual(set(result["files"]), set(installer.REQUIRED_FILES) | {"references/guide.md"})
            self.assertEqual({p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}, set(result["files"]))
            self.assertIsNone(result["backup"])

    def test_existing_install_requires_upgrade_and_is_not_modified(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            target = base / "skills/graduate-skills"
            target.mkdir(parents=True)
            marker = target / "SKILL.md";marker.write_text("old-user-edits", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "--upgrade"):
                installer.install_skill(source, base / "skills")
            self.assertEqual(marker.read_text(encoding="utf-8"), "old-user-edits")
            self.assertFalse((base / "skill-backups").exists())

    def test_upgrade_backs_up_and_preserves_unknown_files(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            target = base / "skills/graduate-skills"
            target.mkdir(parents=True)
            (target / "SKILL.md").write_text("old-user-edits", encoding="utf-8")
            (target / "custom.txt").write_text("keep-custom", encoding="utf-8")
            result = installer.install_skill(source, base / "skills", upgrade=True)
            backup = Path(result["backup"])
            self.assertFalse(backup.is_relative_to(base / "skills"))
            self.assertEqual((backup / "SKILL.md").read_text(encoding="utf-8"), "old-user-edits")
            self.assertEqual((backup / "custom.txt").read_text(encoding="utf-8"), "keep-custom")
            self.assertEqual((target / "custom.txt").read_text(encoding="utf-8"), "keep-custom")
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "version-new: SKILL.md")

    def test_source_and_nested_destinations_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            source.rename(base / "graduate-skills");source = base / "graduate-skills"
            before = {p.relative_to(source).as_posix(): p.read_bytes() for p in source.rglob("*") if p.is_file()}
            for parent in (base, source / "nested"):
                with self.subTest(parent=parent), self.assertRaisesRegex(ValueError, "non-nested"):
                    installer.install_skill(source, parent, upgrade=True)
            after = {p.relative_to(source).as_posix(): p.read_bytes() for p in source.rglob("*") if p.is_file()}
            self.assertEqual(before, after)

    def test_dry_run_does_not_create_install_or_backup(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            skills = base / "not-created/skills"
            result = installer.install_skill(source, skills, dry_run=True)
            self.assertEqual(result["status"], "dry_run")
            self.assertFalse(skills.parent.exists())
            target = base / "existing/graduate-skills";target.mkdir(parents=True)
            (target / "SKILL.md").write_text("old", encoding="utf-8")
            upgraded = installer.install_skill(source, target.parent, upgrade=True, dry_run=True)
            self.assertEqual(upgraded["status"], "dry_run")
            self.assertFalse((base / "skill-backups").exists())
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "old")

    def test_incomplete_backup_does_not_overwrite_installation(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            target = base / "skills/graduate-skills";target.mkdir(parents=True)
            marker = target / "SKILL.md";marker.write_text("old-user-edits", encoding="utf-8")

            def unreadable_walk(path, *, followlinks=False, onerror=None):
                if onerror is not None:
                    onerror(PermissionError("Cannot read an existing installation directory"))
                return iter(())

            with patch.object(installer.os, "walk", side_effect=unreadable_walk):
                with self.assertRaises(PermissionError):
                    installer.install_skill(source, base / "skills", upgrade=True)
            self.assertEqual(marker.read_text(encoding="utf-8"), "old-user-edits")

    def test_symbolic_link_source_is_not_copied(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            external = base / "external.md";external.write_text("outside", encoding="utf-8")
            link = source / "references/linked.md"
            try:
                os.symlink(external, link)
            except (OSError, NotImplementedError):
                self.skipTest("This platform does not permit creating symbolic links.")
            with self.assertRaisesRegex(ValueError, "Symbolic"):
                installer.install_skill(source, base / "skills")
            self.assertFalse((base / "skills").exists())

    def test_cli_reports_refusal_and_successful_dry_run(self):
        with tempfile.TemporaryDirectory(prefix="graduated-install-") as directory:
            base = Path(directory);source = fixture_source(base)
            with patch.object(installer, "source_directory", return_value=source):
                stream = io.StringIO()
                with redirect_stdout(stream):
                    self.assertEqual(installer.main(["--skills-dir", str(base / "skills"), "--dry-run"]), 0)
                self.assertEqual(json.loads(stream.getvalue())["status"], "dry_run")
                target = base / "skills/graduate-skills";target.mkdir(parents=True)
                (target / "SKILL.md").write_text("old", encoding="utf-8")
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    self.assertEqual(installer.main(["--skills-dir", str(base / "skills")]), 2)
                self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "old")

    def test_legacy_name_migration_preserves_full_old_install_outside_skills(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory); source = fixture_source(base)
            legacy = base / "skills/graduated-skills"; legacy.mkdir(parents=True)
            (legacy / "SKILL.md").write_text("original old skill", encoding="utf-8")
            (legacy / "custom.txt").write_text("user custom material", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "--upgrade"):
                installer.install_skill(source, base / "skills")
            preview = installer.install_skill(source, base / "skills", upgrade=True, dry_run=True)
            self.assertTrue(preview["legacy_migration"])
            self.assertFalse((base / "skills/graduate-skills").exists())
            result = installer.install_skill(source, base / "skills", upgrade=True)
            self.assertEqual(result["status"], "migrated")
            backup = Path(result["legacy_backup"])
            self.assertFalse(backup.is_relative_to(base / "skills"))
            self.assertEqual((backup / "custom.txt").read_text(encoding="utf-8"), "user custom material")
            self.assertEqual((backup / "SKILL.md").read_text(encoding="utf-8"), "original old skill")
            self.assertTrue(installer._is_legacy_alias(legacy))
            self.assertIn("../graduate-skills/SKILL.md", (legacy / "SKILL.md").read_text(encoding="utf-8"))
            self.assertTrue((Path(result["target"]) / "scripts/thesis_review.py").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
