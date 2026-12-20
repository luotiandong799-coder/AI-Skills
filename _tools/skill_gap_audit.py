#!/usr/bin/env python3
"""Skill library gap audit.

Hard failures (exit 1):
  - invalid YAML frontmatter
  - missing / non-compliant name, or name != directory name
  - missing description, or description > 1024 chars
  - duplicate skill names
  - duplicate exact H2 headings inside one SKILL.md
  - broken local references (backticked or linked paths that should exist)
  - KB drift for newly added `## rXXXX` sections (with --kb-diff BASE)

Soft warnings (never fail):
  - SKILL.md over 500 lines (line-budget exception ledger is human-owned)
  - missing version (allowed for external/research skills)
  - duplicate rXXXX ids split across several sections
  - index tables (checked by verify_skill_index.py; --full makes it hard)
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DESC_LIMIT = 1024

EXTERNAL_REF_MARKERS = (
    "github.com",
    "raw.githubusercontent.com",
    "official/",
    "skills/",
    "docs/",
    "http://",
    "https://",
)
RUNTIME_REF_MARKERS = (".tier-cache", "<", ">", "*", "$", "|", '"', "'")


def load_yaml(text: str):
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML is required: python3 -m pip install pyyaml")
    if not text.startswith("---"):
        return None, "does not start with ---"
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None, "frontmatter not closed"
    try:
        return yaml.safe_load(m.group(1)) or {}, None
    except Exception as exc:  # noqa: BLE001 - report the parser error verbatim
        return None, str(exc).splitlines()[0]


def skill_files() -> list[Path]:
    return sorted(ROOT.glob("*/*/SKILL.md"))


def resolve_ref(ref: str, skill_dir: Path) -> bool:
    ref = ref.split("#")[0].strip().strip("`")
    if not ref:
        return True
    if any(mark in ref for mark in EXTERNAL_REF_MARKERS + RUNTIME_REF_MARKERS):
        return True
    if ref.startswith("./scripts/x.sh"):
        return True
    if (skill_dir / ref).exists() or (ROOT / ref).exists():
        return True
    if "*" in ref or "?" in ref:
        return bool(list(skill_dir.glob(ref))) or bool(list(ROOT.glob(ref)))
    return False


EXTERNAL_LINE_MARKERS = ("来源", "同上", "GitHub", "官方", "外部", "示例", "e.g.", "如 `references/")
GENERIC_EXAMPLE_REFS = {
    "uv run scripts/extract.py",
    "references/REFERENCE.md",
    "scripts/extract.py",
    "references/a/b/c.md",
    "enforced by scripts/check.py",
    "references/*.md",
}


def extract_refs(text: str) -> list[str]:
    refs: list[str] = []
    for line in text.splitlines():
        found = re.findall(r"`([^`\n]*(?:references|scripts|assets)/[^`\n]*\.(?:md|py|json|txt|yaml|yml|sh))`", line)
        found += re.findall(r"\]\(([^)]*(?:references|scripts|assets)/[^)]*\.(?:md|py|json|txt|yaml|yml|sh))\)", line)
        if any(mark in line for mark in EXTERNAL_LINE_MARKERS):
            continue
        for ref in found:
            ref = re.sub(r"^(?:Read|Grep|Open|执行|运行)\s+", "", ref).strip()
            if ref in GENERIC_EXAMPLE_REFS:
                continue
            refs.append(ref)
    return refs


def audit(scope: str, kb_base: str | None, full: bool) -> int:
    hard: list[str] = []
    warn: list[str] = []
    names: dict[str, str] = {}
    files = skill_files()
    if not files:
        return report(["no SKILL.md found"], [], 0)

    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        fm, err = load_yaml(text)
        if err:
            hard.append(f"{rel}: invalid YAML frontmatter: {err}")
            continue
        name = str(fm.get("name", "") or "").strip()
        desc = str(fm.get("description", "") or "").strip()
        version = str(fm.get("version", "") or "").strip()
        if not name:
            hard.append(f"{rel}: missing name")
        elif not NAME_RE.match(name):
            hard.append(f"{rel}: name is not lowercase-hyphen slug: {name!r}")
        elif name != path.parent.name:
            hard.append(f"{rel}: name {name!r} != directory {path.parent.name!r}")
        if name:
            if name in names and names[name] != rel:
                hard.append(f"{rel}: duplicate name {name!r} also used by {names[name]}")
            names[name] = rel
        if not desc:
            hard.append(f"{rel}: missing description")
        elif len(desc) > DESC_LIMIT:
            hard.append(f"{rel}: description {len(desc)} > {DESC_LIMIT}")
        if not version:
            warn.append(f"{rel}: no version field (allowed for external/research skills)")

        lines = text.count("\n") + (0 if text.endswith("\n") else 1)  # 以换行结尾时不多算一行
        if lines > 500:
            warn.append(f"{rel}: {lines} lines > 500 budget")

        heads = [h.strip() for h in re.findall(r"^##\s+(.+)$", text, re.M)]
        for heading, count in Counter(heads).items():
            if count > 1:
                hard.append(f"{rel}: duplicate H2 heading x{count}: {heading[:80]}")

        rheads = re.findall(r"^##\s+(r\d+[A-Z]?(?:-\d+)?)\s*(.*)$", text, re.M)
        by_id: dict[str, list[str]] = defaultdict(list)
        for rid, rest in rheads:
            by_id[rid].append(rest.strip())
        for rid, rests in by_id.items():
            if len(rests) > 1 and len(set(rests)) == 1:
                hard.append(f"{rel}: identical r-section repeated: {rid}")

        for ref in extract_refs(text):
            if not resolve_ref(ref, path.parent):
                hard.append(f"{rel}: broken local reference: {ref}")

    if kb_base:
        hard.extend(check_kb_diff(kb_base))

    if full:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "_tools/verify_skill_index.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        if proc.returncode != 0:
            tail = (proc.stdout + proc.stderr).strip().splitlines()[-12:]
            hard.append("index check failed:\n  " + "\n  ".join(tail))

    return report(hard, warn, len(files))


def check_kb_diff(base: str) -> list[str]:
    """Every `## rXXXX` added to a SKILL.md in BASE..HEAD must exist in its KB."""
    try:
        diff = subprocess.run(
            ["git", "diff", "--unified=0", f"{base}..HEAD", "--", "*/SKILL.md"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
    except subprocess.CalledProcessError as exc:
        return [f"git diff failed for base {base}: {exc.stderr.strip()}"]

    added: dict[str, set[str]] = defaultdict(set)
    current: str | None = None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+## ") and current:
            m = re.match(r"\+##\s+(r\d+[A-Z]?(?:-\d+)?)", line)
            if m:
                added[current].add(m.group(1))

    missing: list[str] = []
    for rel, ids in added.items():
        kb = ROOT / Path(rel).parent / "references/knowledge-base.md"
        if not kb.exists():
            missing.append(f"{rel}: new entries {sorted(ids)} but references/knowledge-base.md missing")
            continue
        kb_text = kb.read_text(encoding="utf-8", errors="replace")
        for rid in sorted(ids):
            if not re.search(r"^#{2,3}\s+" + re.escape(rid) + r"\b", kb_text, re.M):
                missing.append(f"{rel}: {rid} not synced to references/knowledge-base.md")
    return missing


def report(hard: list[str], warn: list[str], count: int) -> int:
    print(f"技能缺口审计 · {count} 个 SKILL.md")
    print(f"硬缺口 {len(hard)} · 软告警 {len(warn)}")
    if hard:
        print("\n[硬缺口]")
        for item in hard:
            print(" -", item)
    if warn:
        print("\n[软告警]")
        for item in warn[:40]:
            print(" -", item)
        if len(warn) > 40:
            print(f" ... 另有 {len(warn)-40} 条")
    if hard:
        return 1
    print("\n通过：frontmatter / name / description / 本地引用 / 重复标题 / KB 同步")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", choices=["all", "staged"], default="all")
    ap.add_argument("--kb-diff", metavar="BASE", help="check KB sync for SKILL.md entries added since BASE")
    ap.add_argument("--full", action="store_true", help="also require verify_skill_index.py to pass")
    args = ap.parse_args()
    return audit(args.scope, args.kb_diff, args.full)


if __name__ == "__main__":
    raise SystemExit(main())
