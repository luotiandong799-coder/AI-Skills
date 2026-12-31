#!/usr/bin/env python3
"""assets_selftest.py — cangjie-skill 随包资产（schemas/ + templates/）回归自测。

为什么要它：本技能包是从上游 kangarooking/cangjie-skill 本地化导入的，导入时可能
漏掉 schemas/ 与 templates/（v2.5.4 实测两目录全缺 → cangjie.py doctor 恒 FAIL、
SKILL.md/methodology 里点名的模板与 eval-suite 契约全部落空）。本脚本把这事变成可回归的断言：

  1) `scripts/cangjie.py doctor` 退出码 0；
  2) SKILL.md / methodology/*.md 里点名的 schemas/*.json 与 templates/* 全部在位；
  3) schemas/**/*.json 都是合法 JSON Schema（有 jsonschema 时跑 check_schema）；
  4) 按 schemas/eval-suite.schema.json 组的最小 suite 能被 run_trigger_evals.py split 吃下（rc=0），
     而 darwin 兼容格式（templates/test-prompts.json.template，字段是 test_cases/id/type）会被拒（rc!=0）。

纯标准库（jsonschema 缺失时退化为 JSON 可解析校验）。用法：python3 scripts/assets_selftest.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL_DIR / "scripts"
SCHEMAS = SKILL_DIR / "schemas"
TEMPLATES = SKILL_DIR / "templates"
PATH_RE = re.compile(r"(?:schemas|templates)/[A-Za-z0-9_][A-Za-z0-9_./-]*\.(?:json|template|md)")

checks: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    checks.append((name, bool(ok), detail))


def run(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=str(SKILL_DIR), capture_output=True, text=True)


def main() -> int:
    # 1) doctor 必须 PASS
    doc = run([sys.executable, str(SCRIPTS / "cangjie.py"), "doctor"])
    check("doctor rc=0", doc.returncode == 0, f"rc={doc.returncode} out={doc.stdout[-200:]!r}")

    # 2) 正文点名的 schemas/ templates/ 路径必须都在
    docs = [SKILL_DIR / "SKILL.md"] + sorted((SKILL_DIR / "methodology").glob("*.md"))
    refs: set[str] = set()
    for md in docs:
        if md.is_file():
            refs.update(m.strip(".,;:)）") for m in PATH_RE.findall(md.read_text(encoding="utf-8")))
    check("docs reference >=7 asset paths", len(refs) >= 7, f"refs={len(refs)}")
    missing = sorted(r for r in refs if not (SKILL_DIR / r).exists())
    check("all referenced assets exist", not missing, f"missing={missing[:6]}")

    # 3) 每个 schema 都是合法 JSON（有 jsonschema 时再跑 check_schema）
    schema_files = sorted(SCHEMAS.rglob("*.json"))
    check("schemas count >=13", len(schema_files) >= 13, f"found={len(schema_files)}")
    try:
        from jsonschema import Draft202012Validator  # type: ignore
    except Exception:  # pragma: no cover
        Draft202012Validator = None
    for sf in schema_files:
        rel = sf.relative_to(SKILL_DIR).as_posix()
        try:
            obj = json.loads(sf.read_text(encoding="utf-8"))
        except Exception as exc:
            check(f"json {rel}", False, str(exc))
            continue
        if Draft202012Validator is not None:
            try:
                Draft202012Validator.check_schema(obj)
            except Exception as exc:
                check(f"schema {rel}", False, str(exc))
                continue
        check(f"schema {rel}", True)

    # 4) eval-suite 契约可被 CLI 吃下；darwin 格式必须被拒（两种格式别混喂）
    suite = {
        "schema_version": 1, "suite_id": "selftest-suite", "target": "demo-skill",
        "split_seed": 42, "train_ratio": 0.6,
        "trigger_cases": [
            {"case_id": "t1", "prompt": "p1", "expected": "should_trigger", "runs": 1},
            {"case_id": "t2", "prompt": "p2", "expected": "should_not_trigger", "runs": 1},
            {"case_id": "t3", "prompt": "p3", "expected": "edge_case", "runs": 1},
        ],
    }
    darwin = {"skill": "demo-skill", "version": "0.1.0",
              "test_cases": [{"id": "should-trigger-01", "type": "should_trigger", "prompt": "p1"}]}
    with tempfile.TemporaryDirectory() as td:
        sp = Path(td) / "suite.json"
        sp.write_text(json.dumps(suite, ensure_ascii=False), encoding="utf-8")
        good = run([sys.executable, str(SCRIPTS / "run_trigger_evals.py"), "split", str(sp)])
        check("eval-suite split rc=0", good.returncode == 0, f"rc={good.returncode} {good.stderr[-160:]!r}")
        check("split file written", sp.with_suffix(".split.json").is_file())
        dp = Path(td) / "test-prompts.json"
        dp.write_text(json.dumps(darwin, ensure_ascii=False), encoding="utf-8")
        bad = run([sys.executable, str(SCRIPTS / "run_trigger_evals.py"), "split", str(dp)])
        check("darwin format rejected", bad.returncode != 0, f"rc={bad.returncode}")

    failed = [c for c in checks if not c[1]]
    if failed:
        for name, _, detail in failed:
            print(f"[FAIL] {name} {detail}")
        print(f"CANGJIE_ASSETS FAIL ({len(checks) - len(failed)}/{len(checks)})")
        return 1
    print(f"CANGJIE_ASSETS OK ({len(checks)}/{len(checks)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
