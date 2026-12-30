#!/usr/bin/env python3
"""Command-origin gate for skill bodies.

A skill body may print commands that live somewhere else (an upstream repo, a
CLI binary).  When the upstream moves those files around, the printed command
still *looks* fine while the baseline / acceptance step it feeds silently stops
producing evidence.  This gate forces every step of a plan to declare where its
command comes from and checks that the thing it names really exists there.

Plan JSON:
{
  "package_root": "system/windows-agent-workstation",
  "local_files":  ["scripts/gapcheck.ps1"],
  "upstream_files": ["bootstrap.ps1", "scripts/modules/01-cli-scoop.ps1", ...],
  "upstream_subcommands": ["doctor", "zone", "agent-sync", "privacy-gate"],
  "steps": [
    {"id": "s2", "origin": "upstream", "kind": "file", "ref": "scripts/doctor.py",
     "run_dir": "repo_root", "dry_run_flag": null, "mutates": false,
     "flag": "--save-before", "report_path": null},
    {"id": "s5z", "origin": "upstream", "kind": "subcommand", "cli": "baw",
     "ref": "zone", "run_dir": "repo_root", "dry_run_flag": "--dry-run",
     "mutates": true}
  ]
}

Violation codes: LOCAL_MISSING, UPSTREAM_FILE_MISSING, SUBCOMMAND_MISSING,
CLI_NOT_BAW, WRONG_RUN_DIR, DRYRUN_STYLE, MUTATE_BEFORE_BASELINE,
BASELINE_NEVER_SAVED, OVERCLAIM_NO_REPORT, BAD_ORIGIN.
Exit code 1 when any code is emitted, 0 when the verdict is OK.
"""

import argparse
import json
import sys

LOCAL_FILES = {"scripts/gapcheck.ps1"}
UPSTREAM_FILES = {
    "bootstrap.ps1",
    "scripts/modules/01-cli-scoop.ps1",
    "scripts/modules/02-search-everything.ps1",
    "scripts/modules/03-os-unlock.ps1",
    "scripts/modules/04-mac-feel.ps1",
    "scripts/modules/06-privacy-safe.ps1",
}
UPSTREAM_SUBCOMMANDS = {"doctor", "zone", "agent-sync", "privacy-gate"}
BASELINE_EVIDENCE = ({"before.json", "after.json"}, "report")


def _norm(p):
    return p.replace("\\", "/").lstrip("./") if isinstance(p, str) else ""


def _style_for(step):
    """-DryRun belongs to the .ps1 modules; --dry-run belongs to the baw CLI."""
    return "--dry-run" if step.get("kind") == "subcommand" else "-DryRun"


def audit(plan):
    codes = []
    local = {_norm(x) for x in (plan.get("local_files") or LOCAL_FILES)}
    up_files = {_norm(x) for x in (plan.get("upstream_files") or UPSTREAM_FILES)}
    subs = set(plan.get("upstream_subcommands") or UPSTREAM_SUBCOMMANDS)
    steps = plan.get("steps") or []
    baseline_seen = False

    for st in steps:
        sid = st.get("id", "?")
        origin = st.get("origin")
        kind = st.get("kind", "file")
        ref = _norm(st.get("ref", ""))

        if origin not in ("package", "upstream"):
            codes.append("BAD_ORIGIN:%s:%s" % (sid, origin))
            continue

        if kind == "subcommand":
            if st.get("cli") != "baw":
                codes.append("CLI_NOT_BAW:%s:%s" % (sid, st.get("cli")))
            if ref not in subs:
                codes.append("SUBCOMMAND_MISSING:%s:%s" % (sid, ref))
        else:
            pool = local if origin == "package" else up_files
            if ref not in pool:
                code = "LOCAL_MISSING" if origin == "package" else "UPSTREAM_FILE_MISSING"
                codes.append("%s:%s:%s" % (code, sid, ref))

        if origin == "upstream" and st.get("run_dir") != "repo_root":
            codes.append("WRONG_RUN_DIR:%s:%s" % (sid, st.get("run_dir")))

        flag = st.get("dry_run_flag")
        if flag:
            want = _style_for(st)
            if flag != want:
                codes.append("DRYRUN_STYLE:%s:%s!=%s" % (sid, flag, want))

        mutates = bool(st.get("mutates"))
        if mutates and not baseline_seen:
            codes.append("MUTATE_BEFORE_BASELINE:%s" % sid)

        joined = " ".join(str(st.get(k) or "") for k in ("ref", "cli", "flag"))
        if "before" in joined and "save-before" in joined:
            baseline_seen = True

        if st.get("claims_verified") and not st.get("report_path"):
            codes.append("OVERCLAIM_NO_REPORT:%s" % sid)

    if steps and not baseline_seen:
        codes.append("BASELINE_NEVER_SAVED")

    return {"verdict": "STOP" if codes else "OK", "codes": codes, "steps": len(steps)}


GOOD_PLAN = {
    "steps": [
        {"id": "s1", "origin": "upstream", "kind": "file", "ref": "bootstrap.ps1",
         "run_dir": "repo_root", "flag": "-DoctorOnly"},
        {"id": "s2", "origin": "upstream", "kind": "subcommand", "cli": "baw",
         "ref": "doctor", "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s4", "origin": "upstream", "kind": "file", "ref": "scripts/modules/01-cli-scoop.ps1",
         "run_dir": "repo_root", "dry_run_flag": "-DryRun", "mutates": True},
        {"id": "s5", "origin": "upstream", "kind": "subcommand", "cli": "baw",
         "ref": "agent-sync", "run_dir": "repo_root", "dry_run_flag": "--dry-run", "mutates": True},
        {"id": "s6", "origin": "upstream", "kind": "subcommand", "cli": "baw",
         "ref": "doctor", "run_dir": "repo_root", "flag": "--save-after",
         "claims_verified": True, "report_path": "%USERPROFILE%\\Desktop\\r.md"},
        {"id": "s7", "origin": "package", "kind": "file", "ref": "scripts/gapcheck.ps1",
         "run_dir": "package"},
    ]
}


def _case(base, **over):
    plan = json.loads(json.dumps(base))
    plan.update(over)
    return plan


CASES = [
    ("good_plan", GOOD_PLAN, "OK", []),
    ("legacy_python_doctor", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s2", "origin": "upstream", "kind": "file", "ref": "scripts/doctor.py",
         "run_dir": "repo_root", "mutates": True},
    ]), "STOP", ["UPSTREAM_FILE_MISSING:s2:scripts/doctor.py"]),
    ("legacy_agent_sync_py", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s2", "origin": "upstream", "kind": "file", "ref": "scripts/modules/07-agent-sync.py",
         "run_dir": "repo_root", "mutates": True},
    ]), "STOP", ["UPSTREAM_FILE_MISSING:s2:scripts/modules/07-agent-sync.py"]),
    ("claimed_local_but_absent", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s2", "origin": "package", "kind": "file", "ref": "scripts/doctor.py",
         "run_dir": "package"},
    ]), "STOP", ["LOCAL_MISSING:s2:scripts/doctor.py"]),
    ("ran_upstream_in_package_dir", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s2", "origin": "upstream", "kind": "file", "ref": "bootstrap.ps1",
         "run_dir": "package"},
    ]), "STOP", ["WRONG_RUN_DIR:s2:package"]),
    ("dryrun_flag_on_baw", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s2", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "zone",
         "run_dir": "repo_root", "dry_run_flag": "-DryRun", "mutates": True},
    ]), "STOP", ["DRYRUN_STYLE:s2:-DryRun!=--dry-run"]),
    ("unknown_subcommand", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s2", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "setup",
         "run_dir": "repo_root"},
    ]), "STOP", ["SUBCOMMAND_MISSING:s2:setup"]),
    ("python_cli_drift", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "python", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
    ]), "STOP", ["CLI_NOT_BAW:s1:python"]),
    ("mutate_before_baseline", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "file", "ref": "scripts/modules/01-cli-scoop.ps1",
         "run_dir": "repo_root", "mutates": True},
    ]), "STOP", ["MUTATE_BEFORE_BASELINE:s1", "BASELINE_NEVER_SAVED"]),
    ("verified_without_report", _case(GOOD_PLAN, steps=[
        {"id": "s1", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-before"},
        {"id": "s2", "origin": "upstream", "kind": "subcommand", "cli": "baw", "ref": "doctor",
         "run_dir": "repo_root", "flag": "--save-after", "claims_verified": True},
    ]), "STOP", ["OVERCLAIM_NO_REPORT:s2"]),
]


def _self_test():
    bad = 0
    for name, plan, want_verdict, want_codes in CASES:
        got = audit(plan)
        ok = got["verdict"] == want_verdict and got["codes"] == want_codes
        print("%-28s %s verdict=%s codes=%s" % (name, "PASS" if ok else "FAIL",
                                                got["verdict"], ",".join(got["codes"]) or "-"))
        if not ok:
            bad += 1
            print("  expected verdict=%s codes=%s" % (want_verdict, want_codes))
    print("self-test: %d/%d passed" % (len(CASES) - bad, len(CASES)))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Audit that a skill's commands exist where they claim to.")
    ap.add_argument("--plan", help="path to plan JSON")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    if args.self_test:
        return _self_test()
    if not args.plan:
        ap.print_usage(sys.stderr)
        return 2
    with open(args.plan, encoding="utf-8") as fh:
        plan = json.load(fh)
    res = audit(plan)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print("%s %s" % (res["verdict"], ",".join(res["codes"]) or "-"))
    return 0 if res["verdict"] == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
