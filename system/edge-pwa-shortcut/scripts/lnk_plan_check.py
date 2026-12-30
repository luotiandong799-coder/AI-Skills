#!/usr/bin/env python3
"""Gate for Edge --app shortcut plans: resolve Known Folders first, verify .lnk after.

Why: `expanduser("~") + "Desktop"` is only the Default Path from
learn.microsoft.com/windows/win32/shell/knownfolderid; after OneDrive Known Folder
Move (sharepoint/redirect-known-folders) Explorer shows the redirected Desktop, so a
.lnk written into the old location reports Save() success while the icon is nowhere.

Usage:
  python3 lnk_plan_check.py --plan plan.json
  python3 lnk_plan_check.py --self-test
Exit codes: 0 = clean or self-test passed, 1 = violations, 2 = bad input.
"""

import argparse
import json
import sys

CODES = [
    "PLAN_INVALID",
    "KNOWN_FOLDER_UNRESOLVED",
    "HARDCODE_DIVERGED",
    "APP_ARG_MISSING",
    "PROFILE_FLAG_MISSING",
    "ONEDRIVE_NOT_NOTICED",
    "LNK_UNVERIFIED",
    "SHORTCUT_INVALID",
]


def _norm(path):
    p = str(path).replace("/", "\\").strip()
    while p.endswith("\\"):
        p = p[:-1]
    return p.lower()


def _parent(path):
    p = str(path).replace("/", "\\").strip().rstrip("\\")
    return p.rsplit("\\", 1)[0] if "\\" in p else ""


def audit(plan):
    out = []
    if not isinstance(plan, dict):
        return ["PLAN_INVALID"]
    known = plan.get("known_folders")
    shortcuts = plan.get("shortcuts")
    edge = plan.get("edge")
    if not isinstance(known, dict) or not isinstance(shortcuts, list) or not edge:
        return ["PLAN_INVALID"]

    desktop = known.get("Desktop") or ""
    programs = known.get("Programs") or ""
    if not desktop or not programs:
        out.append("KNOWN_FOLDER_UNRESOLVED")
        return out
    targets = {_norm(desktop), _norm(programs)}
    if "onedrive" in desktop.lower() and not plan.get("onedrive_notice"):
        out.append("ONEDRIVE_NOT_NOTICED")

    for sc in shortcuts:
        if not isinstance(sc, dict):
            out.append("SHORTCUT_INVALID")
            continue
        lnk = sc.get("lnk")
        url = sc.get("url")
        args = sc.get("args") or ""
        if not lnk or not url:
            out.append("SHORTCUT_INVALID")
            continue
        if _norm(_parent(lnk)) not in targets:
            out.append("HARDCODE_DIVERGED")
        if "--app=" not in args or url.rstrip("/") not in args:
            out.append("APP_ARG_MISSING")
        if "--user-data-dir=" not in args:
            out.append("PROFILE_FLAG_MISSING")
        rb = sc.get("readback") or {}
        if _norm(rb.get("target") or "") != _norm(edge) or (rb.get("args") or "").strip() != args.strip():
            out.append("LNK_UNVERIFIED")
    return out


def _sc(app, lnk, url="https://example.com/", profile=r"C:\Users\u\AppData\Local\app-EdgeProfile",
        target=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", args=None, readback=None):
    args = args if args is not None else '--app=%s --user-data-dir="%s" --window-size=1300,900' % (url, profile)
    if readback is None:
        readback = {"target": target, "args": args}
    return {"app": app, "lnk": lnk, "url": url, "args": args, "readback": readback}


DESKTOP = r"C:\Users\u\OneDrive\Desktop"
PROGRAMS = r"C:\Users\u\AppData\Roaming\Microsoft\Windows\Start Menu\Programs"
OLD_DESKTOP = r"C:\Users\u\Desktop"

GOOD = {
    "known_folders": {"Desktop": DESKTOP, "Programs": PROGRAMS},
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "onedrive_notice": True,
    "shortcuts": [
        _sc("ChatGPT", DESKTOP + r"\ChatGPT.lnk", "https://chatgpt.com/"),
        _sc("Notion", PROGRAMS + r"\Notion.lnk", "https://notion.so/"),
    ],
}

CASES = [
    ("good_two_targets", GOOD, []),
    ("missing_known_folder", {"known_folders": {"Desktop": "", "Programs": PROGRAMS},
                              "edge": GOOD["edge"], "shortcuts": []}, ["KNOWN_FOLDER_UNRESOLVED"]),
    ("hardcoded_userprofile_desktop", {"known_folders": {"Desktop": DESKTOP, "Programs": PROGRAMS},
                                       "edge": GOOD["edge"], "onedrive_notice": True,
                                       "shortcuts": [_sc("ChatGPT", OLD_DESKTOP + r"\ChatGPT.lnk")]},
     ["HARDCODE_DIVERGED"]),
    ("hardcoded_start_menu", {"known_folders": {"Desktop": DESKTOP, "Programs": PROGRAMS},
                              "edge": GOOD["edge"], "onedrive_notice": True,
                              "shortcuts": [_sc("ChatGPT", DESKTOP + r"\ChatGPT.lnk", url="https://chatgpt.com/",
                                                args='--app=https://chatgpt.com/ --window-size=1300,900')]},
     ["PROFILE_FLAG_MISSING"]),
    ("app_flag_dropped", {"known_folders": {"Desktop": DESKTOP, "Programs": PROGRAMS},
                          "edge": GOOD["edge"], "onedrive_notice": True,
                          "shortcuts": [_sc("ChatGPT", DESKTOP + r"\ChatGPT.lnk",
                                            args='--user-data-dir="C:\\p"')]},
     ["APP_ARG_MISSING"]),
    ("onedrive_silent", {"known_folders": {"Desktop": DESKTOP, "Programs": PROGRAMS},
                         "edge": GOOD["edge"],
                         "shortcuts": [_sc("ChatGPT", DESKTOP + r"\ChatGPT.lnk")]},
     ["ONEDRIVE_NOT_NOTICED"]),
    ("readback_target_wrong", {"known_folders": {"Desktop": DESKTOP, "Programs": PROGRAMS},
                               "edge": GOOD["edge"], "onedrive_notice": True,
                               "shortcuts": [_sc("ChatGPT", DESKTOP + r"\ChatGPT.lnk",
                                                 readback={"target": r"C:\Windows\notepad.exe", "args": ""})]},
     ["LNK_UNVERIFIED"]),
    ("shortcut_invalid", {"known_folders": {"Desktop": DESKTOP, "Programs": PROGRAMS},
                          "edge": GOOD["edge"], "onedrive_notice": True,
                          "shortcuts": [{"app": "X"}]}, ["SHORTCUT_INVALID"]),
    ("plan_not_dict", [], ["PLAN_INVALID"]),
]


def self_test():
    ok = 0
    total = 0
    for name, plan, expect in CASES:
        total += 1
        got = audit(plan)
        if got == expect:
            ok += 1
            print("PASS %-28s %s" % (name, got or "clean"))
        else:
            print("FAIL %-28s got=%s want=%s" % (name, got, expect))
    n = len(CASES)
    # non-tautological: the good plan must be clean while a diverged one must trip
    assert audit(GOOD) == [], "good plan must be clean"
    assert audit(CASES[2][1]) == ["HARDCODE_DIVERGED"], "old Desktop must diverge"
    assert n == 9 and ok == n, "all %d cases" % n
    print("lnk_plan_check self-test: %d/%d passed" % (ok, total))
    return 0 if ok == n else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.plan:
        print("need --plan or --self-test")
        return 2
    try:
        plan = json.load(open(a.plan, encoding="utf-8"))
    except Exception as exc:
        print("PLAN_INVALID: %s" % exc)
        return 2
    codes = audit(plan)
    for c in codes:
        print(c)
    return 1 if codes else 0


if __name__ == "__main__":
    sys.exit(main())
