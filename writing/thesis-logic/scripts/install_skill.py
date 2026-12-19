#!/usr/bin/env python3
"""Install only Graduate Skills runtime files, using the Python standard library.

Existing installations require --upgrade and receive a local backup outside the
skills directory. Unknown user files remain untouched. This program does not
download adapters, access manuscripts, or remove installation directories.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping


SKILL_ID = "graduate-skills"
LEGACY_SKILL_ID = "graduated-skills"
REQUIRED_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "scripts/graduate_audit.py",
    "scripts/graduated_audit.py",
    "scripts/thesis_review.py",
    "scripts/test_thesis_review.py",
    "scripts/self_test.py",
    "README.md",
    "README_EN.md",
    "CITATION.cff",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "examples/README.md",
    "examples/chapter-map.json",
    "examples/feedback.json",
    "examples/precision-draft.txt",
    "examples/candidate-references.json",
    "examples/prior-references.json",
    "examples/prior-chapter.txt",
    "examples/draft.txt",
    "LICENSE",
)
REFERENCE_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml"}
BACKUP_SKIP = {"__pycache__", ".git", ".svn", ".venv", "node_modules"}


def default_skills_dir(environment: Mapping[str, str] | None = None) -> Path:
    env = os.environ if environment is None else environment
    codex = env.get("CODEX_HOME", "").strip()
    root = Path(codex).expanduser() if codex else Path.home() / ".codex"
    return (root / "skills").resolve()


def source_directory() -> Path:
    return Path(__file__).resolve().parents[1]


def _validate_source_file(path: Path, source: Path) -> None:
    if not path.is_file():
        raise ValueError(f"Missing runtime file: {path.relative_to(source)}")
    if not path.resolve().is_relative_to(source):
        raise ValueError(f"Runtime file resolves outside the source: {path}")
    current = path
    while current != source:
        if current.is_symlink():
            raise ValueError(f"Symbolic links cannot be installed: {current}")
        current = current.parent


def runtime_files(source: Path) -> list[Path]:
    source = source.expanduser().resolve()
    files = [source / relative for relative in REQUIRED_FILES]
    reference_root = source / "references"
    if reference_root.is_symlink():
        raise ValueError("The references directory must not be a symbolic link.")
    if not reference_root.is_dir():
        raise ValueError("Missing runtime references directory.")
    for path in sorted(reference_root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Symbolic links cannot be installed: {path}")
        if path.is_file() and path.suffix.lower() in REFERENCE_SUFFIXES:
            files.append(path)
    if not any(path.is_relative_to(reference_root) for path in files):
        raise ValueError("The references directory has no supported guide files.")
    for path in files:
        _validate_source_file(path, source)
    return files


def _check_destination(path: Path, target: Path) -> None:
    current = path
    while current != target.parent:
        if current.is_symlink():
            raise ValueError(f"Refusing to write through an installation symbolic link: {current}")
        current = current.parent
    if path.exists() and not path.is_file():
        raise ValueError(f"Runtime destination is not a regular file: {path}")


def _backup(target: Path, backup_root: Path) -> tuple[Path, list[str]]:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    backup = backup_root / stamp
    backup.mkdir(parents=True, exist_ok=False)
    skipped: list[str] = []
    def fail_on_unreadable(error: OSError) -> None:
        raise error

    for directory, directories, filenames in os.walk(target, followlinks=False, onerror=fail_on_unreadable):
        directory_path = Path(directory)
        accepted = []
        for name in directories:
            child = directory_path / name
            if name in BACKUP_SKIP or child.is_symlink():
                skipped.append(str(child.relative_to(target)))
            else:
                accepted.append(name)
        directories[:] = accepted
        for name in filenames:
            path = directory_path / name
            if path.is_symlink():
                skipped.append(str(path.relative_to(target)))
                continue
            relative = path.relative_to(target)
            destination = backup / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
    return backup, skipped


def _is_legacy_alias(path: Path) -> bool:
    entry = path / "SKILL.md"
    return entry.is_file() and 'legacy_alias_for: "graduate-skills"' in entry.read_text(encoding="utf-8", errors="replace")


def _write_legacy_alias(skills_dir: Path) -> Path:
    alias = skills_dir / LEGACY_SKILL_ID
    if alias.exists() and not _is_legacy_alias(alias):
        raise ValueError("An unrecognized legacy directory still exists; it was not overwritten.")
    alias.mkdir(exist_ok=True)
    (alias / "SKILL.md").write_text('''---
name: graduated-skills
description: Compatibility alias for Graduate Skills. Use when the former graduated-skills name is explicitly requested.
metadata:
  version: "2.0.0"
  legacy_alias_for: "graduate-skills"
---

# Graduate Skills compatibility alias

The canonical skill is now `graduate-skills`. Read and follow
[Graduate Skills](../graduate-skills/SKILL.md) for the current task.
Use the canonical project context at `.graduate-skills/`, with read-only fallback
to existing `.graduated-skills/` records. Do not create a second research workflow.
''', encoding="utf-8")
    ui = alias / "agents/openai.yaml"
    ui.parent.mkdir(exist_ok=True)
    ui.write_text('''interface:
  display_name: "Graduate Skills (legacy alias)"
  short_description: "Former invocation name for the renamed thesis skill"
  default_prompt: "Use $graduated-skills as the compatibility alias for Graduate Skills."
policy:
  allow_implicit_invocation: false
''', encoding="utf-8")
    return alias


def install_skill(source: Path, skills_dir: Path, *, upgrade: bool = False, dry_run: bool = False) -> dict[str, Any]:
    if sys.version_info < (3, 11):
        raise ValueError("Python 3.11 or newer is required.")
    source = source.expanduser().resolve()
    skills_dir = skills_dir.expanduser().resolve()
    raw_target = skills_dir / SKILL_ID
    if raw_target.is_symlink():
        raise ValueError("The installation target must not be a symbolic link.")
    target = raw_target.resolve()
    if target == source or target.is_relative_to(source) or source.is_relative_to(target):
        raise ValueError("Source and installation target must be separate, non-nested directories.")
    if target.exists() and not target.is_dir():
        raise ValueError("The installation target exists and is not a directory.")
    exists = target.exists()
    legacy = skills_dir / LEGACY_SKILL_ID
    if legacy.is_symlink() or (legacy.exists() and not legacy.is_dir()):
        raise ValueError("The legacy installation must be a regular directory.")
    migrate_legacy = legacy.is_dir() and not _is_legacy_alias(legacy)
    if migrate_legacy and (source == legacy.resolve() or source.is_relative_to(legacy.resolve()) or legacy.resolve().is_relative_to(source)):
        raise ValueError("The source and legacy installation must be separate, non-nested directories.")
    if (exists or migrate_legacy) and not upgrade:
        raise ValueError("An installation already exists. Use --upgrade to update it with a backup.")
    files = runtime_files(source)
    relatives = [path.relative_to(source) for path in files]
    for relative in relatives:
        _check_destination(target / relative, target)
    backup_root = (skills_dir.parent / "skill-backups" / SKILL_ID).resolve()
    if backup_root.is_relative_to(target) or backup_root.is_relative_to(source) or source.is_relative_to(backup_root):
        raise ValueError("Backup storage must be outside both source and installation directories.")
    result: dict[str, Any] = {
        "status": "dry_run" if dry_run else ("upgraded" if exists else "installed"),
        "source": str(source),
        "skills_dir": str(skills_dir),
        "target": str(target),
        "files": [relative.as_posix() for relative in relatives],
        "upgrade": exists,
        "backup": None,
        "backup_skipped": [],
        "unknown_user_files": "preserved",
        "legacy_migration": migrate_legacy,
        "legacy_backup": None,
        "legacy_alias": None,
    }
    if dry_run:
        result["would_backup_to"] = str(backup_root) if exists or migrate_legacy else None
        return result
    if exists:
        backup, skipped = _backup(target, backup_root)
        result["backup"] = str(backup)
        result["backup_skipped"] = skipped
    target.mkdir(parents=True, exist_ok=True)
    try:
        for path, relative in zip(files, relatives):
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
    except OSError as error:
        backup_note = f" Existing runtime files were backed up to {result['backup']}." if result["backup"] else ""
        raise ValueError(f"Installation copy failed: {error}.{backup_note}") from error
    if migrate_legacy:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        retired = (backup_root / ("legacy-" + stamp)).resolve()
        if not legacy.resolve().is_relative_to(skills_dir) or retired.is_relative_to(skills_dir) or retired.exists():
            raise ValueError("Legacy migration paths failed validation; the legacy folder was not moved.")
        retired.parent.mkdir(parents=True, exist_ok=True)
        legacy.rename(retired)
        result["legacy_backup"] = str(retired)
        result["legacy_alias"] = str(_write_legacy_alias(skills_dir))
        result["unknown_legacy_files"] = "preserved intact in legacy_backup"
        result["status"] = "migrated" if not exists else "upgraded_and_migrated"
    elif legacy.is_dir() and _is_legacy_alias(legacy):
        result["legacy_alias"] = str(_write_legacy_alias(skills_dir))
    return result


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Install Graduate Skills locally; no network access or adapter installation.")
    cli.add_argument("--skills-dir", type=Path, help="Skill parent directory; defaults to CODEX_HOME/skills or ~/.codex/skills.")
    cli.add_argument("--dry-run", action="store_true", help="Show the validated copy plan without creating files or backups.")
    cli.add_argument("--upgrade", action="store_true", help="Update an existing installation, first backing it up outside the skills directory.")
    return cli


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        result = install_skill(source_directory(), args.skills_dir or default_skills_dir(), upgrade=args.upgrade, dry_run=args.dry_run)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "installation_error", "error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
