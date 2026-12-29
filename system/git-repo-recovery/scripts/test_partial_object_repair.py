#!/usr/bin/env python3
"""Executable test for the "partial object damage" rules in this skill.

Builds a throwaway repo in a temp dir and asserts, against a real git binary:

  1. dangling/unreachable objects are normal residue: default `git fsck` stays rc=0,
     they only show up with `--unreachable --no-reflogs`;
  2. a corrupted loose object IS damage: `git fsck` rc!=0, `git cat-file -p` rc!=0,
     while `git cat-file -e` still returns 0 (so `-e` must not be used as a probe);
  3. a plain `git fetch` does NOT repair it (negotiation assumes we already have it);
  4. the work-tree rung DOES repair it offline: rm bad object + `git hash-object -w`;
  5. the skill text carries the three rungs, the refetch preconditions and the
     "fetch alone is not enough" rule, i.e. the doc matches what is measured here.

Run from the repository root:  python3 system/git-repo-recovery/scripts/test_partial_object_repair.py
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_MD = os.path.join(os.path.dirname(HERE), "SKILL.md")

_failures = []
_passes = []


def check(name, cond, detail=""):
    if cond:
        print("PASS %s" % name)
        _passes.append(name)
    else:
        print("FAIL %s %s" % (name, detail))
        _failures.append(name)


def git(cwd, *args):
    p = subprocess.run(("git",) + args, cwd=cwd, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout


def build_repo(tmp):
    origin = os.path.join(tmp, "origin.git")
    work = os.path.join(tmp, "work")
    rc, out = git(tmp, "init", "-q", "--bare", origin)
    assert rc == 0, out
    rc, out = git(tmp, "init", "-q", work)
    assert rc == 0, out
    git(work, "config", "user.email", "test@example.invalid")
    git(work, "config", "user.name", "test")
    os.makedirs(os.path.join(work, "sub"))
    with open(os.path.join(work, "a.txt"), "w", encoding="utf-8") as f:
        f.write("hello\n")
    with open(os.path.join(work, "sub", "b.txt"), "w", encoding="utf-8") as f:
        f.write("payload that must survive\n")
    git(work, "add", "-A")
    rc, out = git(work, "commit", "-qm", "init")
    assert rc == 0, out
    git(work, "remote", "add", "origin", origin)
    rc, out = git(work, "push", "-q", "origin", "HEAD:refs/heads/main")
    assert rc == 0, out
    return work


def test_dangling_is_normal(work):
    git(work, "commit", "-q", "--allow-empty", "-m", "tmp")
    git(work, "reset", "-q", "--hard", "HEAD~1")
    rc_def, out_def = git(work, "fsck", "--no-progress")
    check("dangling_default_fsck_rc0", rc_def == 0, "rc=%d %s" % (rc_def, out_def.strip()[:120]))
    check("dangling_default_hidden", "dangling" not in out_def and "unreachable" not in out_def,
          out_def.strip()[:120])
    rc_un, out_un = git(work, "fsck", "--no-progress", "--unreachable", "--no-reflogs")
    check("dangling_visible_with_no_reflogs", "unreachable commit" in out_un,
          out_un.strip()[:120])


def corrupt_blob(work, path_in_repo):
    rc, sha = git(work, "rev-parse", "HEAD:%s" % path_in_repo)
    assert rc == 0, sha
    sha = sha.strip()
    obj = os.path.join(work, ".git", "objects", sha[:2], sha[2:])
    check("corrupt_target_is_loose", os.path.isfile(obj), obj)
    os.chmod(obj, 0o644)
    with open(obj, "wb") as f:
        f.write(b"garbage-not-a-zlib-stream")
    return sha


def test_corrupt_detection(work, sha):
    rc_fsck, out_fsck = git(work, "fsck", "--no-progress")
    check("corrupt_fsck_rc_nonzero", rc_fsck != 0, "rc=%d" % rc_fsck)
    check("corrupt_fsck_reports_object",
          ("corrupt or missing" in out_fsck) or ("missing blob" in out_fsck),
          out_fsck.strip()[:160])
    rc_e, _ = git(work, "cat-file", "-e", sha)
    check("cat_file_e_is_blind_to_corruption", rc_e == 0, "rc=%d" % rc_e)
    rc_p, _ = git(work, "cat-file", "-p", sha)
    check("cat_file_p_detects_corruption", rc_p != 0, "rc=%d" % rc_p)


def test_plain_fetch_does_not_repair(work, sha):
    rc_fetch, out_fetch = git(work, "fetch", "-q", "origin")
    check("plain_fetch_exit_ok", rc_fetch == 0, "rc=%d %s" % (rc_fetch, out_fetch.strip()[:120]))
    rc_p, _ = git(work, "cat-file", "-p", sha)
    check("plain_fetch_leaves_object_broken", rc_p != 0, "rc=%d" % rc_p)


def test_worktree_rewrite_repairs(work, sha, path_in_repo):
    rc_hash, cur = git(work, "hash-object", path_in_repo)
    check("worktree_hash_matches_reported_sha", rc_hash == 0 and cur.strip() == sha,
          "got=%r want=%r" % (cur.strip(), sha))
    obj = os.path.join(work, ".git", "objects", sha[:2], sha[2:])
    if os.path.exists(obj):
        os.chmod(obj, 0o644)
        os.remove(obj)
    rc_w, _ = git(work, "hash-object", "-w", path_in_repo)
    check("hash_object_w_exit_ok", rc_w == 0, "rc=%d" % rc_w)
    rc_p, _ = git(work, "cat-file", "-p", sha)
    check("object_readable_after_rewrite", rc_p == 0, "rc=%d" % rc_p)
    rc_fsck, out_fsck = git(work, "fsck", "--no-progress")
    check("fsck_clean_after_rewrite", rc_fsck == 0, "rc=%d %s" % (rc_fsck, out_fsck.strip()[:120]))
    rc_st, out_st = git(work, "status", "--short")
    check("status_clean_after_rewrite", rc_st == 0 and out_st.strip() == "", repr(out_st))


def test_refetch_version_gate(work):
    _, ver = git(work, "--version")
    m = re.search(r"git version (\d+)\.(\d+)", ver)
    check("git_version_parsed", bool(m), ver.strip())
    major, minor = int(m.group(1)), int(m.group(2))
    supported_by_doc = (major, minor) >= (2, 36)
    rc, out = git(work, "fetch", "--refetch", "--dry-run", "origin")
    has_option = "unknown option" not in out
    if supported_by_doc:
        check("refetch_available_on_git_ge_2_36", has_option, out.strip()[:120])
    else:
        check("refetch_absent_before_2_36_matches_doc", not has_option, out.strip()[:120])


def test_skill_text():
    with open(SKILL_MD, encoding="utf-8") as f:
        text = f.read()
    required = [
        "repair_objects",
        "repair_local_objects",
        "--refetch",
        "gc.log",
        "negotiationAlgorithm noop",
        "grep -v dangling",
        "unknown option 'refetch'",
        "cat-file -e",
        "corrupt or missing",
        "broken link from tree",
        "2.36",
    ]
    missing = [s for s in required if s not in text]
    check("skill_text_has_all_rules", not missing, "missing=%r" % (missing,))
    check("skill_version_bumped", bool(re.search(r"^version: 1\.2\.5$", text, re.M), ))
    check("skill_states_fetch_alone_insufficient", "普通 `git fetch` 修不好" in text or
          "fetch 后" in text, "")


def main():
    tmp = tempfile.mkdtemp(prefix="git-partial-damage-")
    try:
        work = build_repo(tmp)
        test_dangling_is_normal(work)
        sha = corrupt_blob(work, "sub/b.txt")
        test_corrupt_detection(work, sha)
        test_plain_fetch_does_not_repair(work, sha)
        test_worktree_rewrite_repairs(work, sha, "sub/b.txt")
        test_refetch_version_gate(work)
        test_skill_text()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if _failures:
        print("FAILED (%d): %s" % (len(_failures), ", ".join(_failures)))
        return 1
    print("ALL PASS (%d checks)" % len(_passes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
