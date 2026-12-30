#!/usr/bin/env python3
"""ssh443_gate.py — 首次连接闸门：ssh.github.com:443 的 known_hosts 键名 + 官方指纹核验。

用法：
  python3 scripts/ssh443_gate.py --plan plan.json     # 审计一份首次连接计划
  python3 scripts/ssh443_gate.py --self-test          # 内建样本自检（应 9/9）

plan.json 字段：
  ssh_config    : str   —— ~/.ssh/config 里 github.com 那一段原文
  known_hosts   : [str] —— 逐行 known_hosts 条目（"host keytype base64"）
  scanned       : {keytype: fingerprint}  —— ssh-keyscan 结果算出的 SHA256 指纹
  official      : {keytype: fingerprint}  —— api.github.com/meta 的 ssh_keys 算出的指纹
  diag          : str   —— ssh -T 的真实输出（可为空）
  push_attempted: bool  —— 是否已经尝试 push
退出码：0 = 可继续（OK / 仅差公钥）；1 = 停手（必须先预置或指纹不符）。
"""
import argparse
import json
import sys

HOST_KEY = "[ssh.github.com]:443"
ALLOWED = {"OK", "AUTH_PENDING"}


def _norm_fp(fp):
    fp = (fp or "").strip()
    return fp if fp.startswith("SHA256:") else "SHA256:" + fp


def audit(plan):
    codes = []
    cfg = plan.get("ssh_config") or ""
    low = cfg.lower()
    rows = [ln.strip() for ln in cfg.splitlines() if ln.strip()]
    kv = {}
    for ln in rows:
        parts = ln.split(None, 1)
        if len(parts) == 2:
            kv[parts[0].lower()] = parts[1].strip()

    if kv.get("hostname", "").lower() != "ssh.github.com":
        codes.append("HOSTNAME_NOT_SSH_GITHUB")
    if kv.get("port", "") != "443":
        codes.append("PORT_NOT_443")
    if kv.get("user", "").lower() != "git":
        codes.append("USER_NOT_GIT")
    if "identitiesonly" not in low:
        codes.append("IDENTITIES_ONLY_MISSING")

    kh = plan.get("known_hosts") or []
    if not kh:
        codes.append("KNOWNHOSTS_EMPTY")
    for line in kh:
        parts = line.split()
        host = parts[0] if parts else ""
        if host != HOST_KEY:
            codes.append("KNOWNHOSTS_KEY_WRONG")
            break

    scanned = {k.lower(): _norm_fp(v) for k, v in (plan.get("scanned") or {}).items()}
    official = {k.lower(): _norm_fp(v) for k, v in (plan.get("official") or {}).items()}
    if not scanned or not official:
        codes.append("HOSTKEY_FP_MISSING")
    else:
        for kt, fp in scanned.items():
            if kt in official and fp != official[kt]:
                codes.append("HOSTKEY_MISMATCH")
                break

    diag = plan.get("diag") or ""
    auth_pending = False
    if "successfully authenticated" in diag:
        pass
    elif "Host key verification failed" in diag or ("host key is known for " + HOST_KEY) in diag:
        codes.append("DIAG_PRIME_KNOWN_HOSTS")
    elif "Permission denied (publickey)" in diag:
        auth_pending = True
    elif diag.strip():
        codes.append("DIAG_UNREADABLE")

    if plan.get("push_attempted") and (
        "KNOWNHOSTS_EMPTY" in codes or "HOSTKEY_MISMATCH" in codes or "KNOWNHOSTS_KEY_WRONG" in codes
    ):
        codes.append("PUSH_BEFORE_PRIME")

    if not codes:
        verdict = "AUTH_PENDING" if auth_pending else "OK"
    elif set(codes) <= {"DIAG_PRIME_KNOWN_HOSTS", "KNOWNHOSTS_EMPTY", "KNOWNHOSTS_KEY_WRONG"}:
        verdict = "PRIME_KNOWN_HOSTS"
    else:
        verdict = "STOP"
    return {"verdict": verdict, "codes": codes, "host_key": HOST_KEY,
            "next": ("ssh-keyscan -p 443 ssh.github.com" if verdict == "PRIME_KNOWN_HOSTS" else "fix")}


OFFICIAL = {"ssh-ed25519": "SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU",
            "ecdsa-sha2-nistp256": "SHA256:p2QAMXNIC1TJYWeIOttrVc98/R1BUFWu3/LiyKgUfQM",
            "ssh-rsa": "SHA256:uNiVztksCsDhcc0u9e8BujQXVUpKZIDTMczCvj3tD2s"}
GOOD_CFG = ("Host github.com\n  HostName ssh.github.com\n  Port 443\n"
            "  User git\n  IdentityFile ~/.ssh/id_ed25519\n  IdentitiesOnly yes")
GOOD_KH = ["[ssh.github.com]:443 ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsa"]
BAD_KH = ["[ssh.github.com]:443 ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIXXXXnkVzrm0SdG6UOoqKLsa"]
CASES = [
    ("good_plan", {"ssh_config": GOOD_CFG, "known_hosts": GOOD_KH, "scanned": OFFICIAL,
                   "official": OFFICIAL, "diag": "Hi tester! You've successfully authenticated",
                   "push_attempted": True}, [], "OK"),
    ("empty_known_hosts_real_diag", {"ssh_config": GOOD_CFG, "known_hosts": [],
                                     "scanned": OFFICIAL, "official": OFFICIAL,
                                     "diag": "Host key verification failed."}, ["KNOWNHOSTS_EMPTY", "DIAG_PRIME_KNOWN_HOSTS"], "PRIME_KNOWN_HOSTS"),
    ("bare_host_entry", {"ssh_config": GOOD_CFG, "known_hosts": [
        "ssh.github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsa"],
        "scanned": OFFICIAL, "official": OFFICIAL}, ["KNOWNHOSTS_KEY_WRONG"], "PRIME_KNOWN_HOSTS"),
    ("port_22", {"ssh_config": GOOD_CFG.replace("Port 443", "Port 22"), "known_hosts": GOOD_KH,
                 "scanned": OFFICIAL, "official": OFFICIAL}, ["PORT_NOT_443"], "STOP"),
    ("hostname_github_com", {"ssh_config": GOOD_CFG.replace("HostName ssh.github.com", "HostName github.com"),
                             "known_hosts": GOOD_KH, "scanned": OFFICIAL, "official": OFFICIAL},
     ["HOSTNAME_NOT_SSH_GITHUB"], "STOP"),
    ("fp_mismatch", {"ssh_config": GOOD_CFG, "known_hosts": BAD_KH,
                     "scanned": dict(OFFICIAL, **{"ssh-ed25519": "SHA256:AAAAmismatch"}),
                     "official": OFFICIAL}, ["HOSTKEY_MISMATCH"], "STOP"),
    ("push_before_prime", {"ssh_config": GOOD_CFG, "known_hosts": [], "scanned": OFFICIAL,
                           "official": OFFICIAL, "push_attempted": True},
     ["KNOWNHOSTS_EMPTY", "PUSH_BEFORE_PRIME"], "STOP"),
    ("auth_pending", {"ssh_config": GOOD_CFG, "known_hosts": GOOD_KH, "scanned": OFFICIAL,
                      "official": OFFICIAL,
                      "diag": "git@ssh.github.com: Permission denied (publickey)."},
     [], "AUTH_PENDING"),
    ("identities_only_off", {"ssh_config": GOOD_CFG.replace("\n  IdentitiesOnly yes", ""),
                             "known_hosts": GOOD_KH, "scanned": OFFICIAL, "official": OFFICIAL},
     ["IDENTITIES_ONLY_MISSING"], "STOP"),
]


def _run_case(name, plan, want_codes, want_verdict):
    got = audit(plan)
    ok = got["codes"] == want_codes and got["verdict"] == want_verdict
    print(("PASS " if ok else "FAIL ") + name + " -> " + got["verdict"] + " " + json.dumps(got["codes"]))
    return ok


def self_test():
    results = [_run_case(*c) for c in CASES]
    assert audit(CASES[0][1])["verdict"] == "OK"
    assert audit(CASES[1][1])["verdict"] != "OK"
    assert audit(CASES[1][1])["next"].startswith("ssh-keyscan")
    print("ssh443_gate self-test: %d/%d passed" % (sum(results), len(results)))
    return 0 if all(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.plan:
        got = audit(json.load(open(a.plan, encoding="utf-8")))
        print(json.dumps(got, ensure_ascii=False) if a.json else
              "%s %s" % (got["verdict"], ",".join(got["codes"])))
        return 0 if got["verdict"] in ALLOWED else 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
