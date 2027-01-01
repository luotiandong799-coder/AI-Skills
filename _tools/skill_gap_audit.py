#!/usr/bin/env python3
"""Skill library gap audit.

Hard failures (exit 1):
  - invalid YAML frontmatter
  - missing / non-compliant name, or name != directory name
  - missing description, or description > 320 chars (AFSS v1.0)
  - missing version field (AFSS v1.0)
  - AFSS description gate: angle brackets, no Chinese, missing trigger cue, missing negative boundary, marketing fluff
  - duplicate skill names
  - duplicate exact H2 headings inside one SKILL.md
  - broken local references (backticked or linked paths that should exist)
  - KB drift for newly added `## rXXXX` sections (with --kb-diff BASE)
  - module tag gate: `module:` must be one of the 13 module codes; `modules:`
    must be non-empty, only valid codes, and contain the primary module
  - co-learn naming gate: memory notes must live in
    `memory/co-learn/<side>/<YYYY-MM-DD>/<YYYY-MM-DD>_<topic>.md`
    (no stray files / non-date dirs / missing date prefix)

Soft warnings (never fail):
  - SKILL.md over 500 lines (line-budget exception ledger is human-owned)
  - description over 260 chars (AFSS recommended width)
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
DESC_LIMIT = 320
DESC_SOFT_LIMIT = 260
AFSS_TRIGGERS = ("适用", "当用户", "当任务", "触发")
AFSS_NEGATIONS = ("不适用", "不用于", "仅限", "仅用于", "仅在", "仅做", "仅对", "排除", "不包括", "不含", "而非", "禁止")
AFSS_BANNED = ("powerful", "comprehensive", "seamless", "一站式神器", "业界最强")

# 十三模块码（与 _tools/module_classify.py 同源）；每个 SKILL.md 必填 module + modules
VALID_MODULES = ("TI", "DI", "EI", "VI", "RI", "MI", "KI", "CI", "OI", "PI", "SI", "AI", "PDI")

# 共学区命名硬规矩：memory/co-learn/<doubao|workbuddy>/<YYYY-MM-DD>/<YYYY-MM-DD>_<主题>.md
CO_LEARN = ROOT / "memory" / "co-learn"
CO_LEARN_SIDES = ("doubao", "workbuddy")
CO_LEARN_SPECIAL_DIRS = {"personal-harness"}  # 固定镜像位（四手册镜像），非日期目录的唯一例外
DATE_DIR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATED_MD_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_.+\.md$")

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



# 宿主内置或外部领域约定转介白名单（非本仓 8 类目录但合法存在）
ALLOWED_EXTERNAL_REFERRALS = {
    "antigravity-guide",
    "skill-creator",
    "agy-customizations",
    "plugin",
    "run-workflow",
    "generative_ui",
}


def _cap_ngrams(slug: str, desc: str) -> set[str]:
    """提取『技能名 + 能力直答 + 适用触发词』（剥离『不适用：』段）的词项与中文二元语法集合。"""
    pos_part = re.split(r"不适用[：:]", desc, maxsplit=1)[0]
    norm = re.sub(r"[^\w\u4e00-\u9fff]+", " ", (slug.replace("-", " ") + " " + pos_part).lower())
    toks = set(re.findall(r"[a-z0-9]{2,}", norm))
    zh = "".join(re.findall(r"[\u4e00-\u9fff]+", norm))
    for i in range(len(zh) - 1):
        toks.add(zh[i : i + 2])
    return toks


def check_referrals_and_overlap(skill_meta: dict[str, dict]) -> tuple[list[str], list[str]]:
    """1) 负向边界转介存活硬门；2) 同类功能重叠 >50% 硬门（Jaccard>=0.42 或 最小覆盖率>=0.58 阻断，Jaccard>=0.22 软告警）。"""
    hard_err: list[str] = []
    soft_warn: list[str] = []
    live_names = set(skill_meta.keys())

    # 1. Referral target liveness check
    for name, info in sorted(skill_meta.items()):
        desc = info["desc"]
        rel = info["rel"]
        for m in re.finditer(r"转\s*(?:[a-z]+/)?([a-z0-9]+(?:-[a-z0-9]+)+)", desc):
            target = m.group(1)
            if target == name:
                hard_err.append(f"{rel}: description self-refers in 转 {target}")
            elif target not in live_names and target not in ALLOWED_EXTERNAL_REFERRALS:
                hard_err.append(f"{rel}: description refers to non-existent/deleted skill '{target}' (转 {target})")

    # 2. >50% Functional/Trigger Overlap Gate
    names = sorted(skill_meta.keys())
    tok_map = {n: _cap_ngrams(n, skill_meta[n]["desc"]) for n in names}
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            ta, tb = tok_map[a], tok_map[b]
            if not ta or not tb:
                continue
            inter = len(ta & tb)
            jac = inter / len(ta | tb)
            cov_min = inter / min(len(ta), len(tb))
            if jac >= 0.42 or cov_min >= 0.58:
                hard_err.append(
                    f"functional overlap >50% gate: {skill_meta[a]['rel']} <-> {skill_meta[b]['rel']} "
                    f"(jaccard={jac:.3f}, min_cov={cov_min:.3f}) — 须按最高法则整包合并独有点与触发词并同轮删旧"
                )
            elif jac >= 0.22:
                soft_warn.append(
                    f"adjacent similarity notice: {skill_meta[a]['rel']} <-> {skill_meta[b]['rel']} (jaccard={jac:.3f}) — 请确认功能重叠 ≤50% 且边界清晰"
                )
    return hard_err, soft_warn


def audit(scope: str, kb_base: str | None, full: bool) -> int:
    hard: list[str] = []
    warn: list[str] = []
    names: dict[str, str] = {}
    skill_meta: dict[str, dict] = {}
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
            skill_meta[name] = {'rel': rel, 'desc': desc}
        if not desc:
            hard.append(f"{rel}: missing description")
        else:
            if len(desc) > DESC_LIMIT:
                hard.append(f"{rel}: description {len(desc)} > {DESC_LIMIT} (AFSS hard limit)")
            elif len(desc) > DESC_SOFT_LIMIT:
                warn.append(f"{rel}: description {len(desc)} > {DESC_SOFT_LIMIT} (AFSS recommended)")
            if "<" in desc or ">" in desc:
                hard.append(f"{rel}: description contains angle brackets (< or >)")
            if not any("\u4e00" <= ch <= "\u9fff" for ch in desc):
                hard.append(f"{rel}: description missing Chinese summary (AFSS)")
            if not any(k in desc for k in AFSS_TRIGGERS):
                hard.append(f"{rel}: description missing trigger cue 适用/当用户/当任务/触发 (AFSS)")
            if not any(k in desc for k in AFSS_NEGATIONS):
                hard.append(f"{rel}: description missing negative boundary 不适用/不用于 (AFSS)")
            dl = desc.lower()
            for bw in AFSS_BANNED:
                if bw in dl:
                    hard.append(f"{rel}: description contains banned marketing word {bw!r} (AFSS)")
        mod = str(fm.get("module", "") or "").strip()
        mods_raw = fm.get("modules", "")
        if isinstance(mods_raw, list):
            mods = [str(x).strip() for x in mods_raw if str(x).strip()]
        else:
            mods = [x.strip() for x in re.split(r"[,，\s]+", str(mods_raw or "")) if x.strip()]
        if mod not in VALID_MODULES:
            hard.append(f"{rel}: module missing or not one of 13 modules: {mod!r}")
        elif not mods:
            hard.append(f"{rel}: modules missing (must contain primary module {mod})")
        else:
            bad_tags = [x for x in mods if x not in VALID_MODULES]
            if bad_tags:
                hard.append(f"{rel}: modules has non-13-module tags: {bad_tags}")
            elif mod not in mods:
                hard.append(f"{rel}: modules {mods} does not contain primary module {mod}")
        if not version:
            hard.append(f"{rel}: missing version field (AFSS v1.0)")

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

    ref_hard, ov_warn = check_referrals_and_overlap(skill_meta)
    hard.extend(ref_hard)
    warn.extend(ov_warn)
    hard.extend(check_co_learn())

    if kb_base:
        hard.extend(check_kb_diff(kb_base))

    if full:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "_tools/verify_skill_index.py")],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
        )
        if proc.returncode != 0:
            tail = (proc.stdout + proc.stderr).strip().splitlines()[-12:]
            hard.append("index check failed:\n  " + "\n  ".join(tail))
        proc = subprocess.run(
            [sys.executable, str(ROOT / "_tools/module_classify.py"), "--check"],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
        )
        if proc.returncode != 0:
            tail = (proc.stdout + proc.stderr).strip().splitlines()[-12:]
            hard.append("module classify check failed:\n  " + "\n  ".join(tail))

    return report(hard, warn, len(files))


def check_co_learn() -> list[str]:
    """共学区命名门：只认 memory/co-learn/<side>/<YYYY-MM-DD>/<YYYY-MM-DD>_主题.md。"""
    bad: list[str] = []
    if not CO_LEARN.is_dir():
        return bad
    for side in CO_LEARN_SIDES:
        base = CO_LEARN / side
        if not base.is_dir():
            continue
        for p in sorted(base.iterdir()):
            rel = p.relative_to(ROOT).as_posix()
            if p.is_dir():
                if DATE_DIR_RE.match(p.name):
                    for f in sorted(p.iterdir()):
                        if not (f.is_file() and f.suffix == ".md"):
                            continue
                        m = DATED_MD_RE.match(f.name)
                        if not m:
                            bad.append(f"{rel}/{f.name}: 文件名须为 YYYY-MM-DD_主题.md（日期前缀）")
                        elif m.group(1) != p.name:
                            bad.append(f"{rel}/{f.name}: 日期前缀 {m.group(1)} 与目录 {p.name} 不一致")
                elif p.name in CO_LEARN_SPECIAL_DIRS:
                    continue
                else:
                    bad.append(f"{rel}: 非日期目录（只允许 YYYY-MM-DD/ 与固定镜像位 personal-harness/）")
            elif p.is_file() and p.suffix == ".md":
                if not (p.name == "README.md" or p.name.startswith("00_") or DATED_MD_RE.match(p.name)):
                    bad.append(f"{rel}: 共学区侧根只允许 00_* 索引 / README.md / 日期前缀笔记")
    # P1-4（2026-12-29）补根级非日期目录盲区：根目录曾放行 document/、_candidate_pool/ 等非日期目录
    for p in sorted(CO_LEARN.iterdir()):
        if p.is_dir():
            if not (p.name in CO_LEARN_SIDES or p.name.startswith("00_")):
                bad.append(f"{p.relative_to(ROOT).as_posix()}: 共学区根目录只允许 {CO_LEARN_SIDES} 两侧目录与 00_* 索引目录")
        elif p.is_file() and p.suffix == ".md":
            if not (p.name == "README.md" or p.name.startswith("00_") or DATED_MD_RE.match(p.name)):
                bad.append(f"{p.relative_to(ROOT).as_posix()}: 共学区根只允许 00_* / README.md / YYYY-MM-DD_*")
    return bad


def check_kb_diff(base: str) -> list[str]:
    """Every `## rXXXX` added to a SKILL.md in BASE..HEAD must exist in its KB."""
    try:
        diff = subprocess.run(
            ["git", "diff", "--unified=0", f"{base}..HEAD", "--", "*/SKILL.md"],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            check=True,
        ).stdout or ""
    except subprocess.CalledProcessError as exc:
        return [f"git diff failed for base {base}: {exc.stderr.strip()}"]

    added: dict[str, set[str]] = defaultdict(set)
    current: str | None = None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+## ") and current:
            m = re.match(r"\+##\s+(r\d+[A-Z]?(?:-\d+)?)(?![A-Za-z0-9])", line)
            if m:
                added[current].add(m.group(1))

    missing: list[str] = []
    for rel, ids in added.items():
        kb = ROOT / Path(rel).parent / "references/knowledge-base.md"
        if not kb.exists():
            missing.append(f"{rel}: new entries {sorted(ids)} but references/knowledge-base.md missing")
            continue
        refs = ROOT / Path(rel).parent / "references"
        kb_files = [kb] + sorted((refs / "kb").glob("*.md"))
        kb_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in kb_files)
        for rid in sorted(ids):
            if not re.search(r"^#{2,3}\s+" + re.escape(rid) + r"\b", kb_text, re.M):
                missing.append(f"{rel}: {rid} not synced to references/knowledge-base.md or kb/ shards")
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
