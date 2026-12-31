#!/usr/bin/env python3
"""engine_gate.py - entry-level availability gate for this skill.

Why this exists: the skill ships only the entry script. Every "from lib import (...)"
name is a module of the engine package that has to sit next to the entry script
(scripts/lib/<name>.py). When that package was not carried over, the documented
commands die in the import phase with a bare traceback: no argument parsing, no
typed error, no degradation notice - the operator cannot tell "engine absent"
apart from "my command is wrong".

The gate does two static checks and prints one verdict:
  1. engine coverage  : every name in "from lib import (...)" resolved against the
                        shipped files (scripts/lib/<name>.py or scripts/lib/<name>/).
  2. command coverage : every "scripts/<name>.py" referenced by SKILL.md exists.

A missing engine module is only acceptable when the entry has a fail-fast guard
(the text "engine_missing" in the source), which turns the crash into a typed
error plus an explicit degradation mode. Without that guard the entry is
unrunnable and the verdict is STOP.

Usage:
    python3 engine_gate.py --script scripts/last30days.py --skill SKILL.md
    python3 engine_gate.py --run --script scripts/last30days.py -- "话题" --emit compact
    python3 engine_gate.py --self-test
    python3 engine_gate.py --script ... --json

Exit: 0 = OK (degraded is OK for audit; for --run it is 3), 1 = STOP, 2 = usage /
unreadable input, 3 = --run refused because the engine package is absent.

--run exists because an audit nobody calls changes nothing: it runs the audit,
then either runs the entry (engine present) or refuses with a typed
engine_missing error and exit 3 (engine absent), so an absent engine shows up as
"degraded mode, method handbook only" instead of an import traceback.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

GUARD_MARKER = "engine_missing"
CMD_REF_RE = re.compile(r"scripts/([A-Za-z0-9_.\-]+\.py)")


def parse_lib_imports(src: str) -> list:
    """Names imported from the engine package, aliases stripped ("query_type as qt" -> query_type)."""
    names: list = []
    m = re.search(r"from\s+lib\s+import\s*\(", src)
    if m:
        depth = 1
        i = m.end()
        while i < len(src) and depth:
            ch = src[i]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            i += 1
        blob = src[m.end():i - 1]
    else:
        m2 = re.search(r"from\s+lib\s+import\s+([^\n#]+)", src)
        blob = m2.group(1) if m2 else ""
    for part in blob.split(","):
        part = part.strip()
        if not part:
            continue
        names.append(part.split()[0])
    return names


def shipped_modules(scripts_dir: Path) -> set:
    """Modules the skill actually carries: lib/*.py, lib/<pkg>/, plus flat <scripts>/*.py."""
    got = {p.stem for p in scripts_dir.glob("*.py")}
    lib_root = scripts_dir / "lib"
    if lib_root.is_dir():
        got |= {p.stem for p in lib_root.glob("*.py")}
        got |= {p.name for p in lib_root.iterdir() if p.is_dir()}
    return got


def command_refs(skill_text: str) -> list:
    return sorted({m.group(1) for m in CMD_REF_RE.finditer(skill_text)})


def audit(script_path: Path, skill_path: Path | None = None) -> dict:
    src = script_path.read_text(encoding="utf-8")
    scripts_dir = script_path.parent
    imports = parse_lib_imports(src)
    shipped = shipped_modules(scripts_dir)
    missing = [n for n in imports if n not in shipped]
    guard = GUARD_MARKER in src

    codes: list = []
    notes: list = []
    degraded = bool(missing) and guard
    if missing:
        codes.append("ENGINE_MODULE_MISSING")
        if guard:
            codes.append("ENTRY_DEGRADED")
            notes.append(
                f"engine package absent ({len(missing)} modules); the entry has a fail-fast guard, "
                "so callers get a typed error + degradation mode instead of a traceback"
            )
        else:
            codes.append("ENTRY_UNRUNNABLE")
            notes.append(
                f"engine package absent ({len(missing)} modules) and no fail-fast guard: "
                "every documented command dies in the import phase with a bare traceback"
            )

    refs = []
    if skill_path is not None:
        for ref in command_refs(skill_path.read_text(encoding="utf-8")):
            exists = (scripts_dir / ref).is_file()
            refs.append({"ref": ref, "exists": exists})
            if not exists:
                codes.append("COMMAND_SCRIPT_MISSING")
                notes.append(f"SKILL.md points at scripts/{ref}, which is not shipped")

    blocking = bool(missing) and not guard
    verdict = "STOP" if (blocking or "COMMAND_SCRIPT_MISSING" in codes) else "OK"
    return {
        "script": str(script_path),
        "imports": imports,
        "present": [n for n in imports if n not in missing],
        "missing": missing,
        "missing_count": len(missing),
        "guard": guard,
        "degraded": degraded,
        "commands": refs,
        "codes": codes,
        "notes": notes,
        "verdict": verdict,
    }


def run_entry(rep: dict, script_path: Path, extra_args: list, capture: bool = False):
    """Run the entry behind the gate: refuse when degraded, otherwise pass through."""
    if rep["degraded"]:
        err = {
            "status": "input_error",
            "error": {
                "code": "engine_missing",
                "detail": "engine package absent; the entry would die in the import phase",
                "missing": rep["missing"],
                "missing_count": rep["missing_count"],
                "degraded_mode": "method_only",
                "next": "deliver the method handbook (query routing + output contract) only; "
                        "do not claim retrieval, reports or platform data",
            },
        }
        payload = json.dumps(err, ensure_ascii=False)
        if capture:
            return 3, "", payload
        print(payload, file=sys.stderr)
        return 3
    if rep["verdict"] != "OK":
        payload = json.dumps({"status": "input_error", "error": {
            "code": "entry_unrunnable", "codes": rep["codes"], "notes": rep["notes"]}},
            ensure_ascii=False)
        if capture:
            return 1, "", payload
        print(payload, file=sys.stderr)
        return 1
    cmd = [sys.executable, str(script_path)] + list(extra_args)
    if capture:
        p = subprocess.run(cmd, capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr
    return subprocess.run(cmd, cwd=str(script_path.parent)).returncode


def _mk(root: Path, files: dict) -> Path:
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return root


ENTRY = "import sys\nfrom lib import (a, b)\nprint('run')\n"
GUARDED = "import sys\nfrom lib import (a, b)\n# engine_missing guard\n"


def self_test() -> int:
    cases = []
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)

        r1 = _mk(base / "ok", {
            "scripts/entry.py": ENTRY,
            "scripts/lib/a.py": "",
            "scripts/lib/b.py": "",
            "SKILL.md": "```bash\npython {{SKILL_DIR}}/scripts/entry.py t\n```\n",
        })
        cases.append(("all-present", audit(r1 / "scripts/entry.py", r1 / "SKILL.md"), "OK", []))

        r2 = _mk(base / "noguard", {
            "scripts/entry.py": ENTRY,
            "scripts/lib/a.py": "",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        cases.append(("module-missing-no-guard", audit(r2 / "scripts/entry.py", r2 / "SKILL.md"), "STOP",
                      ["ENGINE_MODULE_MISSING", "ENTRY_UNRUNNABLE"]))

        r3 = _mk(base / "guarded", {
            "scripts/entry.py": GUARDED,
            "scripts/lib/a.py": "",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        a3 = audit(r3 / "scripts/entry.py", r3 / "SKILL.md")
        cases.append(("module-missing-with-guard", a3, "OK",
                      ["ENGINE_MODULE_MISSING", "ENTRY_DEGRADED"]))

        r4 = _mk(base / "pkg", {
            "scripts/entry.py": ENTRY,
            "scripts/lib/a.py": "",
            "scripts/lib/b/__init__.py": "",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        cases.append(("dir-package-counts", audit(r4 / "scripts/entry.py", r4 / "SKILL.md"), "OK", []))

        r5 = _mk(base / "alias", {
            "scripts/entry.py": "from lib import (\n    query_type as qt,\n)\nprint(qt)\n",
            "scripts/lib/query_type.py": "",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        a5 = audit(r5 / "scripts/entry.py", r5 / "SKILL.md")
        cases.append(("alias-stripped", a5, "OK", []))

        r6 = _mk(base / "ghost", {
            "scripts/entry.py": "print('run')\n",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/ghost.py t\npython {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        cases.append(("command-script-missing", audit(r6 / "scripts/entry.py", r6 / "SKILL.md"), "STOP",
                      ["COMMAND_SCRIPT_MISSING"]))

        r7 = _mk(base / "nocommand", {
            "scripts/entry.py": "import sys\nprint('run')\n",
            "SKILL.md": "no command here\n",
        })
        a7 = audit(r7 / "scripts/entry.py", r7 / "SKILL.md")
        cases.append(("no-engine-no-command", a7, "OK", []))

        r8 = _mk(base / "skill-optional", {
            "scripts/entry.py": "from lib import (a,)\n",
            "scripts/lib/a.py": "",
        })
        cases.append(("skill-md-optional", audit(r8 / "scripts/entry.py", None), "OK", []))

    ok = 0
    fail = []
    for name, got, want_verdict, want_codes in cases:
        codes = got["codes"]
        verdict_ok = got["verdict"] == want_verdict
        codes_ok = all(c in codes for c in want_codes)
        extra_ok = not got["missing"] or want_codes != []
        if verdict_ok and codes_ok and extra_ok:
            ok += 1
        else:
            fail.append(f"{name}: verdict={got['verdict']} want={want_verdict} codes={codes} want>={want_codes}")

    a5 = cases[4][1]
    alias_ok = a5["imports"] == ["query_type"] and "qt" not in a5["imports"]
    if alias_ok:
        ok += 1
    else:
        fail.append(f"alias-stripped: imports={a5['imports']}")

    a3 = cases[2][1]
    if a3["degraded"] is True and a3["missing"] == ["b"]:
        ok += 1
    else:
        fail.append(f"degraded-flag: degraded={a3['degraded']} missing={a3['missing']}")

    with tempfile.TemporaryDirectory() as td:
        base2 = Path(td)
        r9 = _mk(base2 / "run-degraded", {
            "scripts/entry.py": GUARDED,
            "scripts/lib/a.py": "",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        p9 = r9 / "scripts/entry.py"
        rc9, _o9, e9 = run_entry(audit(p9, r9 / "SKILL.md"), p9, [], capture=True)
        if rc9 == 3 and "engine_missing" in e9:
            ok += 1
        else:
            fail.append(f"run-degraded: rc={rc9} stderr={e9[:80]}")

        r11 = _mk(base2 / "run-refused", {
            "scripts/entry.py": ENTRY,
            "scripts/lib/a.py": "",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        p11 = r11 / "scripts/entry.py"
        rc11, _o11, e11 = run_entry(audit(p11, r11 / "SKILL.md"), p11, [], capture=True)
        if rc11 == 1 and "entry_unrunnable" in e11:
            ok += 1
        else:
            fail.append(f"run-refused: rc={rc11} stderr={e11[:80]}")

        r10 = _mk(base2 / "run-ok", {
            "scripts/entry.py": "import sys\nprint('entry ran')\nsys.exit(0)\n",
            "SKILL.md": "python {{SKILL_DIR}}/scripts/entry.py t\n",
        })
        p10 = r10 / "scripts/entry.py"
        rc10, o10, _e10 = run_entry(audit(p10, r10 / "SKILL.md"), p10, [], capture=True)
        if rc10 == 0 and "entry ran" in o10:
            ok += 1
        else:
            fail.append(f"run-ok: rc={rc10} stdout={o10[:80]}")

    total = len(cases) + 5
    if ok != total:
        print("self-test FAILED")
        for line in fail:
            print(" -", line)
        return 1
    print(f"self-test: {ok}/{total} contracts ok")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="entry-level availability gate for this skill")
    ap.add_argument("--script", default="scripts/last30days.py")
    ap.add_argument("--skill", default="SKILL.md")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--run", action="store_true", help="audit then exec the entry (or refuse with exit 3)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("args", nargs=argparse.REMAINDER)
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    script_path = Path(args.script)
    skill_path = Path(args.skill) if args.skill else None
    if not script_path.is_file():
        print(json.dumps({"status": "input_error", "error": {
            "code": "script_not_found", "path": str(script_path)}}, ensure_ascii=False))
        return 2
    if skill_path is not None and not skill_path.is_file():
        deliverable = {"status": "input_error", "error": {
            "code": "skill_not_found", "path": str(skill_path)}}
        print(json.dumps(deliverable, ensure_ascii=False))
        return 2

    rep = audit(script_path, skill_path)
    if args.run:
        extra = list(args.args)
        if extra and extra[0] == "--":
            extra = extra[1:]
        return run_entry(rep, script_path, extra)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
    else:
        print(f"verdict={rep['verdict']} imports={len(rep['imports'])} missing={rep['missing_count']} "
              f"guard={rep['guard']} degraded={rep['degraded']} commands={len(rep['commands'])}")
        for note in rep["notes"]:
            print(" -", note)
        for c in rep["codes"]:
            print(" code:", c)
    return 0 if rep["verdict"] == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
