#!/usr/bin/env python3
"""Gate for the repository root handed to thesis-logic offline helpers.

The upstream package lived at skills/<name>/scripts/*.py, so helpers derived the
skills root with Path(__file__).parents[2].  This repository stores skills as
<module>/<name>/scripts/*.py, one level deeper, so the same expression now
resolves to the module directory (for example .../writing) instead of the skills
root.  graduate_audit doctor echoes whatever root it was given, so a wrong root
still ends in exit 0 with ready:true and the adapter columns silently become
false.

This script pins the root by walking upwards to a marker file and then checks
that the root echoed by doctor equals the pinned root.  It never edits inputs.

Usage
  python3 scripts/skills_root_gate.py --resolve <start-dir>
  python3 scripts/skills_root_gate.py --inspect <doctor.json> --root <root>
  python3 scripts/skills_root_gate.py --self-test [--json]

Exit codes: 0 OK, 1 STOP, 2 usage or unreadable input.
"""

import argparse
import json
import sys
from pathlib import Path

MARKERS = (Path("_tools") / "learning_loop.py", Path(".git"))
FIELDS = ("skills_root", "core", "required", "optional")


def resolve_root(start):
    """Return the nearest ancestor of start that carries a repository marker."""
    path = Path(start).expanduser().resolve()
    if path.is_file():
        path = path.parent
    for candidate in [path, *path.parents]:
        if any((candidate / marker).exists() for marker in MARKERS):
            return candidate
    return None


def _norm(value):
    return str(Path(value).expanduser().resolve())


def audit(report, expected_root, strict=True):
    """Return (verdict, violations) for one doctor JSON report."""
    violations = []
    code = "ROOT_MISSING"

    expected = Path(expected_root).expanduser()
    if not expected.is_absolute():
        violations.append(f"{code}: expected root must be absolute: {expected_root}")
        return "STOP", violations
    expected_resolved = _norm(expected)
    if not any((Path(expected_resolved) / marker).exists() for marker in MARKERS):
        violations.append(f"MARKER_ABSENT: {expected_resolved} carries no _tools/learning_loop.py or .git")
        return "STOP", violations

    if not isinstance(report, dict):
        return "STOP", ["FIELDS_MISSING: report is not a JSON object"]
    missing = [field for field in FIELDS if field not in report]
    if missing:
        violations.append("FIELDS_MISSING: " + ", ".join(missing))

    echoed = report.get("skills_root")
    if echoed is None or str(echoed).strip() == "":
        violations.append("ROOT_ECHO_MISSING: doctor report carries no skills_root")
    else:
        if not Path(str(echoed)).expanduser().is_absolute():
            violations.append(f"ROOT_NOT_ABS: echoed skills_root is relative: {echoed}")
        elif _norm(echoed) != expected_resolved:
            violations.append(
                f"ROOT_ECHO_MISMATCH: doctor searched {_norm(echoed)} but the pinned root is {expected_resolved}"
            )

    verdict = "STOP" if violations else "OK"
    if verdict == "STOP" and not strict:
        verdict = "WARN"
    return verdict, violations


def _report(name, payload, expected, want, want_code=None, strict=True):
    verdict, violations = audit(payload, expected, strict=strict)
    joined = " | ".join(violations)
    code_ok = want_code is None or want_code in joined
    ok = verdict == want and code_ok
    return ok, f"{'PASS' if ok else 'FAIL'} {name}: want={want} got={verdict} {joined[:90]}"


def self_test(repo_root):
    root = str(repo_root)
    good = {"skills_root": root, "core": {}, "required": {}, "optional": {}}
    deeper = str(repo_root / "writing")
    cases = [
        ("echo-equals-root", good, root, "OK", None),
        ("echo-is-module-dir", dict(good, skills_root=deeper), root, "STOP", "ROOT_ECHO_MISMATCH"),
        ("echo-relative", dict(good, skills_root="writing"), root, "STOP", "ROOT_NOT_ABS"),
        ("no-echo", {k: v for k, v in good.items() if k != "skills_root"}, root, "STOP", "ROOT_ECHO_MISSING"),
        ("empty-echo", dict(good, skills_root="  "), root, "STOP", "ROOT_ECHO_MISSING"),
        ("missing-fields", {"skills_root": root}, root, "STOP", "FIELDS_MISSING"),
        ("not-an-object", ["nope"], root, "STOP", "FIELDS_MISSING"),
        ("root-without-marker", good, "/tmp", "STOP", "MARKER_ABSENT"),
        ("relative-expected", good, "writing", "STOP", "ROOT_MISSING"),
        ("lenient-downgrades", dict(good, skills_root=deeper), root, "WARN", "ROOT_ECHO_MISMATCH"),
    ]
    results = []
    for name, payload, expected, want, code in cases:
        strict = name != "lenient-downgrades"
        ok, line = _report(name, payload, expected, want, code, strict=strict)
        results.append((ok, line))
    resolved = resolve_root(repo_root / "writing" / "thesis-logic" / "scripts")
    resolved_ok = resolved is not None and _norm(resolved) == _norm(repo_root)
    results.append((resolved_ok, f"{'PASS' if resolved_ok else 'FAIL'} resolve-from-scripts: {resolved}"))
    missing = resolve_root("/proc")
    results.append((missing is None, f"{'PASS' if missing is None else 'FAIL'} resolve-unknown: {missing}"))
    passed = sum(1 for ok, _ in results if ok)
    for ok, line in results:
        print(line)
    print(f"self-test {passed}/{len(results)}")
    return 0 if passed == len(results) else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resolve", metavar="START", help="print the resolved repository root for START")
    parser.add_argument("--inspect", metavar="DOCTOR_JSON", help="doctor JSON report to audit")
    parser.add_argument("--root", metavar="ROOT", help="pinned repository root")
    parser.add_argument("--lenient", action="store_true", help="downgrade STOP to WARN")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        found = resolve_root(Path(__file__).resolve().parent)
        if found is None:
            print("ROOT_NOT_FOUND: cannot pin a repository root above this script")
            return 1
        return self_test(found)

    if args.resolve:
        found = resolve_root(args.resolve)
        if found is None:
            print(f"ROOT_NOT_FOUND: no _tools/learning_loop.py or .git above {args.resolve}")
            return 1
        print(found)
        return 0

    if not (args.inspect and args.root):
        print("usage: --inspect DOCTOR_JSON --root ROOT", file=sys.stderr)
        return 2

    try:
        report = json.loads(Path(args.inspect).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"BAD_INPUT: {exc}", file=sys.stderr)
        return 2

    verdict, violations = audit(report, args.root, strict=not args.lenient)
    if args.json:
        print(json.dumps({"verdict": verdict, "violations": violations}, ensure_ascii=False, indent=2))
    else:
        print(f"{verdict} violations={len(violations)}")
        for line in violations:
            print(f"  - {line}")
    return 0 if verdict == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
