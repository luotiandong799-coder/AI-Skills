"""迁移 plan 前置校验：robocopy 保真位 + junction 目标合法性 + 删旧副本顺序。

用法（仓库根目录）：
  python3 scripts/migration_plan_check.py --plan plan.json
  python3 scripts/migration_plan_check.py --self-test

判据来源：Microsoft Learn robocopy 参数表（/COPY 默认 DAT、/DCOPY 默认 DA、
/COPYALL=DATSOU、/XJ、/SJ、/MIR 覆盖目标目录安全设置）；Hard links and junctions
（junction 可跨本地卷，指向映射网络盘/文件不合法）。
"""
import json
import re
import sys

DRIVE = re.compile(r"^[A-Za-z]:\\")

CODES = {
    "TARGET_UNC": "junction 目标为 UNC/映射网络盘，junction 不支持，须改本地卷",
    "TARGET_FORMAT": "junction 目标不是本地盘符绝对路径",
    "COPY_ACL_LOST": "copy_argv 未带 S（/COPYALL 或 /COPY:*S* 或 /SEC），ACL 会丢",
    "DIRMTIME_LOST": "copy_argv 未带 /DCOPY:T，目录时间戳会丢（默认 DA 不含 T）",
    "MIR_OVERWRITES_DEST_ACL": "用了 /MIR 且目标目录有定制 ACL，会被覆盖",
    "REPARSE_TRAVERSE": "copy_argv 既无 /XJ 也无 /SJ，会遍历内层 junction 复制目标内容",
    "DELETE_WITHOUT_PROOF": "删旧副本前缺透传读写或 Target 精确匹配证据",
    "DELETE_LIVE_PATH": "清理命令里含存活 junction 的原路径",
    "PLAN_INVALID": "plan 不是含 copy_argv 的 JSON 对象",
}


def _flags(plan):
    argv = plan.get("copy_argv") or []
    return [str(a).upper().strip() for a in argv]


def _is_unc(path):
    p = str(path or "").strip()
    return p.startswith("\\\\") or p.startswith("//")


def audit(plan):
    """返回违例列表；空列表表示可执行。"""
    issues = []
    if not isinstance(plan, dict) or not isinstance(plan.get("copy_argv"), list):
        return [{"code": "PLAN_INVALID", "field": "copy_argv", "detail": CODES["PLAN_INVALID"]}]

    for field in ("junction_target", "dest"):
        target = plan.get(field)
        if not target:
            continue
        if _is_unc(target):
            issues.append({"code": "TARGET_UNC", "field": field, "detail": CODES["TARGET_UNC"]})
        elif not DRIVE.match(str(target)):
            issues.append({"code": "TARGET_FORMAT", "field": field, "detail": CODES["TARGET_FORMAT"]})

    flags = _flags(plan)
    has_acl = any(
        f.startswith("/COPY") and "S" in f.split(":")[-1]
        for f in flags if f not in ("/COPY",)
    ) or "/COPYALL" in flags or "/SEC" in flags
    if not has_acl:
        issues.append({"code": "COPY_ACL_LOST", "field": "copy_argv", "detail": CODES["COPY_ACL_LOST"]})

    has_dtime = any(f.startswith("/DCOPY") and "T" in f.split(":")[-1] for f in flags)
    if not has_dtime:
        issues.append({"code": "DIRMTIME_LOST", "field": "copy_argv", "detail": CODES["DIRMTIME_LOST"]})

    if "/MIR" in flags and plan.get("dest_acl_customized") is True:
        issues.append({"code": "MIR_OVERWRITES_DEST_ACL", "field": "copy_argv",
                       "detail": CODES["MIR_OVERWRITES_DEST_ACL"]})

    if not ("/XJ" in flags or "/SJ" in flags):
        issues.append({"code": "REPARSE_TRAVERSE", "field": "copy_argv", "detail": CODES["REPARSE_TRAVERSE"]})

    ver = plan.get("verification") or {}
    cleanup = plan.get("cleanup") or {}
    proof = ver.get("probe_write_new_read_old") is True and ver.get("target_exact_match") is True
    if cleanup.get("delete_old_after_verify") is not True or not proof:
        issues.append({"code": "DELETE_WITHOUT_PROOF", "field": "cleanup",
                       "detail": CODES["DELETE_WITHOUT_PROOF"]})

    live = str(plan.get("junction_path") or "").strip().rstrip("\\").lower()
    if live:
        for a in cleanup.get("delete_argv") or []:
            s = str(a).strip().rstrip("\\").lower()
            if s == live:
                issues.append({"code": "DELETE_LIVE_PATH", "field": "cleanup.delete_argv",
                               "detail": CODES["DELETE_LIVE_PATH"]})
                break
    return issues


GOOD = {
    "source": "C:\\Users\\u\\AppData\\Roaming\\App",
    "dest": "D:\\hub\\App",
    "junction_path": "C:\\Users\\u\\AppData\\Roaming\\App",
    "junction_target": "D:\\hub\\App",
    "copy_argv": ["robocopy", "C:\\Users\\u\\AppData\\Roaming\\App", "D:\\hub\\App",
                  "/E", "/XJ", "/COPYALL", "/DCOPY:T", "/R:2", "/W:2"],
    "verification": {"probe_write_new_read_old": True, "target_exact_match": True},
    "cleanup": {"delete_old_after_verify": True,
                "delete_argv": ["robocopy", "D:\\empty", "C:\\Users\\u\\AppData\\Roaming\\App.old-20261229",
                                "/MIR", "/R:0"]},
}


def _mut(**kw):
    p = json.loads(json.dumps(GOOD))
    for k, v in kw.items():
        if "." in k:
            a, b = k.split(".")
            p.setdefault(a, {})[b] = v
        else:
            p[k] = v
    return p


def _codes(p):
    return sorted({i["code"] for i in audit(p)})


CASES = [
    ("good_plan", GOOD, []),
    ("unc_target", _mut(junction_target="\\\\NAS\\share\\App"), ["TARGET_UNC"]),
    ("no_drive_letter", _mut(dest="/mnt/d/hub/App"), ["TARGET_FORMAT"]),
    ("no_acl_sec", _mut(copy_argv=["robocopy", "C:\\s", "D:\\d", "/E", "/XJ", "/DCOPY:T"]), ["COPY_ACL_LOST"]),
    ("acl_by_sec_flag", _mut(copy_argv=["robocopy", "C:\\s", "D:\\d", "/E", "/XJ", "/SEC", "/DCOPY:T"]), []),
    ("no_dirmtime", _mut(copy_argv=["robocopy", "C:\\s", "D:\\d", "/E", "/XJ", "/COPYALL"]), ["DIRMTIME_LOST"]),
    ("no_xj_no_sj", _mut(copy_argv=["robocopy", "C:\\s", "D:\\d", "/E", "/COPYALL", "/DCOPY:T"]), ["REPARSE_TRAVERSE"]),
    ("mir_overwrites_acl", _mut(copy_argv=GOOD["copy_argv"] + ["/MIR"], dest_acl_customized=True),
     ["MIR_OVERWRITES_DEST_ACL"]),
    ("delete_before_proof", _mut(**{"cleanup.delete_old_after_verify": False}), ["DELETE_WITHOUT_PROOF"]),
    ("no_probe_evidence", _mut(**{"verification.probe_write_new_read_old": False}), ["DELETE_WITHOUT_PROOF"]),
    ("delete_live_junction", _mut(**{"cleanup.delete_argv": ["robocopy", "D:\\empty",
                                                              "C:\\Users\\u\\AppData\\Roaming\\App",
                                                              "/MIR"]}), ["DELETE_LIVE_PATH"]),
    ("not_a_plan", ["robocopy"], ["PLAN_INVALID"]),
]


def self_test():
    bad = 0
    for name, plan, want in CASES:
        got = _codes(plan)
        ok = got == sorted(want)
        bad += 0 if ok else 1
        print(("PASS " if ok else "FAIL ") + name + " -> " + (",".join(got) or "no-issue"))
    print("migration_plan_check self-test: %d/%d passed" % (len(CASES) - bad, len(CASES)))
    return 0 if bad == 0 else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--plan" not in argv:
        print("need --plan <file.json> or --self-test")
        return 2
    path = argv[argv.index("--plan") + 1]
    try:
        with open(path, encoding="utf-8") as fh:
            plan = json.load(fh)
    except (OSError, ValueError) as exc:
        print("plan unreadable: %s" % exc)
        return 2
    issues = audit(plan)
    for i in issues:
        print("%-24s %-20s %s" % (i["code"], i["field"], i["detail"]))
    print("issues=%d" % len(issues))
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
