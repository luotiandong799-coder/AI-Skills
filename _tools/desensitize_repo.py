# -*- coding: utf-8 -*-
r"""公开仓脱敏工具（可复用）：把隐私路径 / 用户名 / 账号 / 人名替换成无规律随机占位符。

用法:
  python _tools/desensitize_repo.py --scan            # 只扫描（默认）输出命中统计；有命中 exit 1
  python _tools/desensitize_repo.py --apply           # 执行替换（仅 git 已跟踪文件，跳过 .py）
  python _tools/desensitize_repo.py --apply --include-py   # 同时改 .py（需先补运行时推导 helpers）
  python _tools/desensitize_repo.py --scan              # 校验：0 命中 = 已脱敏干净
  python _tools/desensitize_repo.py --self-test         # 自测：待推送 blob / staged / 工作树 / 干净仓

设计:
  - 占位符 = 「ph_ + 12 位随机 base36」，且**每个文件 × 每类各生成一个独立随机 token**（无规律、不固定、不可跨文件关联）。
  - 映射表写到本地留档（仓库外）：%WB_DATA_ROOT%/主数据/留档/_placeholder_map_<date>.json（绝不入公开仓）。
  - 本脚本内隐私模式一律用 unicode 码点构造，不出现明文（脚本自身可公开）。
"""
import hashlib
import json
import random
import re
import string
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _u(*codes):
    return "".join(chr(c) for c in codes)


_CN_TENGXUN = _u(0x817E, 0x8BAF, 0x41, 0x49)
_CN_DATA = _u(0x57, 0x6F, 0x72, 0x6B, 0x42, 0x75, 0x64, 0x64, 0x79, 0x6570, 0x636E)
_CN_NICK = _u(0x98CE, 0x82E5, 0x4E0D, 0x6B62)
_CN_DS = _u(0x4F1A, 0x98DE, 0x7684, 0x751F, 0x83DC)
_CN_LY = _u(0x674E, 0x7476)
_CN_LUO = _u(0x96DB)
_GH_ACC = _u(0x6C, 0x75, 0x6F, 0x74, 0x69, 0x61, 0x6E, 0x64, 0x6F, 0x6E, 0x67, 0x37, 0x39, 0x39)  # GitHub 账号
_USER_ID = _u(0x32, 0x36, 0x37, 0x31, 0x39)
_UID = _u(0x75, 0x73, 0x65, 0x72, 0x2D, 0x34, 0x61, 0x30, 0x34, 0x62, 0x39, 0x63, 0x35, 0x2D, 0x33, 0x34,
          0x32, 0x36, 0x2D, 0x34, 0x64, 0x65, 0x64, 0x2D, 0x62, 0x62, 0x66, 0x37, 0x2D, 0x33, 0x39, 0x30,
          0x39, 0x30, 0x39, 0x37, 0x33, 0x65, 0x63, 0x36, 0x36)

# (regex, 类别名)  类别名只进映射表，不写进文件；统一 IGNORECASE 覆盖 Windows 路径大小写变体
_CI = re.IGNORECASE
PATTERNS = [
    (re.compile(r"C:\\+Users\\+" + _USER_ID, _CI), "user_win"),
    (re.compile(r"C:/+Users/+" + _USER_ID, _CI), "user_win"),
    (re.compile(r"[Dd]:\\+" + _CN_TENGXUN, _CI), "root"),
    (re.compile(r"[Dd]:/+" + _CN_TENGXUN, _CI), "root"),
    (re.compile(_CN_DATA, _CI), "data"),
    (re.compile(_GH_ACC + r"-coder", _CI), "gh_user"),
    (re.compile(_GH_ACC, _CI), "gh_user"),
    (re.compile(_CN_NICK, _CI), "nick"),
    (re.compile(_CN_DS, _CI), "ds_account"),
    (re.compile(_CN_LY, _CI), "name_ly"),
    (re.compile(_CN_LUO, _CI), "name"),
    (re.compile(re.escape(_UID), _CI), "uid"),
    # 密钥/令牌形态（2026-12-29 GLM 终审 MF-2：此前 pre-push 对密钥零防护）
    # 前缀加负向 lookbehind 防词尾误报：task-/ask- 里的 "sk-" 不算；
    # 字符集合 "."：真实百炼/DS 密钥是 sk-*.XXX.YYY 点分段形态，含点也必须命中。
    (re.compile(r"(?<![A-Za-z0-9_])sk-[A-Za-z0-9_.-]{20,}", _CI), "api_key_sk"),
    (re.compile(r"(?<![A-Za-z0-9_])ghp_[A-Za-z0-9]{20,}", _CI), "gh_token"),
    (re.compile(r"(?<![A-Za-z0-9_])github_pat_[A-Za-z0-9_]{20,}", _CI), "gh_token"),
]

_ALPH = string.ascii_lowercase + string.digits
_RNG = random.SystemRandom()


def _new_token(used):
    while True:
        t = "ph_" + "".join(_RNG.choice(_ALPH) for _ in range(12))
        if t not in used:
            used.add(t)
            return t


def tracked_files():
    out = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True).stdout.decode("utf-8", "ignore")
    return [f for f in out.split("\0") if f]


def _git_bytes(args):
    return subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.quotepath=false", *args],
        capture_output=True,
    )


def _decode_git_path(raw):
    if not (len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"'):
        return raw
    s = raw[1:-1]
    out = bytearray()
    i = 0
    escapes = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}
    while i < len(s):
        c = s[i]
        if c != "\\":
            out.extend(c.encode("utf-8"))
            i += 1
            continue
        i += 1
        if i >= len(s):
            break
        esc = s[i]
        i += 1
        if esc in escapes:
            out.append(escapes[esc])
        elif esc in "01234567":
            digits = esc
            while i < len(s) and len(digits) < 3 and s[i] in "01234567":
                digits += s[i]
                i += 1
            out.append(int(digits, 8) & 0xFF)
        else:
            out.extend(esc.encode("utf-8"))
    return out.decode("utf-8", "replace")


_FAKE_MARK = "desensitize:fake"


def _text_hit_count(text):
    # 行内含 desensitize:fake 标记的行整体不计命中：
    # 供自测用例放「形状逼真的假令牌」（如 swap_runner canary 夹具）。
    masked = "\n".join("" if _FAKE_MARK in ln else ln for ln in text.split("\n"))
    return sum(len(rx.findall(masked)) for rx, _kind in PATTERNS)


def _read_blob_text(sha):
    proc = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.quotepath=false", "cat-file", "-p", sha],
        capture_output=True,
    )
    if proc.returncode != 0:
        return None
    raw = proc.stdout
    if b"\0" in raw[:2000]:
        return None
    return raw.decode("utf-8", "ignore")


def _push_range_blobs():
    """Return (label, [(path, blob_sha)]) for objects in the pending push range."""
    upstream = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", "@{u}"],
        capture_output=True,
    )
    if upstream.returncode == 0:
        label = "@{u}..HEAD"
    else:
        origin = subprocess.run(
            ["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", "refs/remotes/origin/main"],
            capture_output=True,
        )
        if origin.returncode == 0:
            label = "refs/remotes/origin/main..HEAD"
        else:
            # 无 @{u} 也无 origin/main（新仓首推前的 detached worktree 等）：跳过 push-range，
            # 只扫 staged+worktree 两源；严禁退化为全史 HEAD 扫描（大仓 >270s 会拖死 pre-push）。
            return "push_range_skipped_no_upstream", []
    proc = _git_bytes(["rev-list", "--objects", label])
    if proc.returncode != 0:
        return label, []
    entries = []
    seen = set()
    for line in proc.stdout.decode("utf-8", "ignore").splitlines():
        if not line.strip():
            continue
        parts = line.split(" ", 1)
        if len(parts) != 2 or not parts[1]:
            continue
        sha = parts[0].strip()
        if not re.fullmatch(r"[0-9a-fA-F]{40,64}", sha):
            continue
        path = _decode_git_path(parts[1])
        if (sha, path) in seen:
            continue
        seen.add((sha, path))
        entries.append((path, sha))
    if not entries:
        return label, []
    # rev-list --objects also emits commits/trees; keep blob objects only.
    query = "".join(sha + "\n" for _path, sha in entries).encode("ascii", "ignore")
    chk = subprocess.run(
        ["git", "-C", str(REPO), "cat-file", "--batch-check"],
        input=query, capture_output=True,
    )
    blob_shas = set()
    for line in chk.stdout.decode("utf-8", "replace").splitlines():
        bits = line.split(" ")
        if len(bits) >= 2 and bits[1] == "blob":
            blob_shas.add(bits[0].strip())
    return label, [(path, sha) for path, sha in entries if sha in blob_shas]


def _staged_blobs():
    """Return [(path, blob_sha)] for index entries staged relative to HEAD."""
    diff = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR"],
        capture_output=True,
    )
    if diff.returncode != 0:
        return []
    staged = {p for p in diff.stdout.decode("utf-8", "ignore").split("\0") if p}
    if not staged:
        return []
    ls = subprocess.run(["git", "-C", str(REPO), "ls-files", "-s", "-z"], capture_output=True)
    out = []
    seen = set()
    for rec in ls.stdout.decode("utf-8", "ignore").split("\0"):
        if not rec or "\t" not in rec:
            continue
        meta, path = rec.split("\t", 1)
        parts = meta.split()
        if len(parts) < 2 or path not in staged or path in seen:
            continue
        seen.add(path)
        out.append((path, parts[1]))
    return out


def _token_for(kind, raw):
    return "ph_" + hashlib.sha256((kind + raw).encode("utf-8")).hexdigest()[:12]


def sanitize_text(text):
    """Deterministically replace privacy matches with ph_<sha256(kind + raw)[:12]>.

    The same kind + same original substring always maps to the same placeholder so
    callers (e.g. the learning_loop mirror boundary) can compare tokens.
    """
    if not isinstance(text, str) or not text:
        return text
    result = text
    for rx, kind in PATTERNS:
        result = rx.sub(lambda m, _k=kind: _token_for(_k, m.group(0)), result)
    return result


def scan_files(paths):
    """Scan files/directories and return a list of hit records.

    Each record: {"path": str, "hits": int, "kinds": [str, ...]}. Relative paths
    resolve against REPO; missing/unreadable/binary files are skipped.
    """
    if isinstance(paths, (str, Path)):
        paths = [paths]
    base = REPO.resolve()
    records = []
    for item in paths or []:
        p = Path(item)
        if not p.is_absolute():
            p = REPO / p
        if p.is_dir():
            files = sorted(x for x in p.rglob("*") if x.is_file())
        elif p.is_file():
            files = [p]
        else:
            continue
        for fp in files:
            try:
                raw = fp.read_bytes()
            except OSError:
                continue
            if b"\0" in raw[:2000]:
                continue
            text = raw.decode("utf-8", "ignore")
            counts = {}
            total = 0
            for rx, kind in PATTERNS:
                n = len(rx.findall(text))
                if n:
                    counts[kind] = counts.get(kind, 0) + n
                    total += n
            if total:
                try:
                    label = fp.resolve().relative_to(base).as_posix()
                except Exception:
                    label = fp.as_posix()
                records.append({"path": label, "hits": total, "kinds": sorted(counts)})
    return records


def _map_path():
    import os
    base = os.environ.get("WB_DATA_ROOT")
    root = Path(base) if base else REPO.parent / _CN_DATA
    return root / "主数据" / "留档" / f"_placeholder_map_{date.today().strftime('%Y%m%d')}.json"


def run_self_test():
    import os
    import shutil
    import tempfile

    leak_text = "D:/" + _CN_TENGXUN + "/leak-selftest.txt\n"
    clean_text = "clean selftest line\n"
    results = []

    def check(name, condition, detail=""):
        results.append((name, bool(condition), detail))

    def make_repo(root):
        repo = root / "repo"
        remote = root / "remote.git"
        (repo / "_tools").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(__file__).resolve(), repo / "_tools" / "desensitize_repo.py")
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], capture_output=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], capture_output=True)

        def git(*args):
            return subprocess.run(
                [
                    "git", "-C", str(repo),
                    "-c", "user.name=selftest",
                    "-c", "user.email=selftest@example.invalid",
                    "-c", "commit.gpgsign=false",
                    "-c", "core.autocrlf=false",
                    *args,
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )

        git("remote", "add", "origin", str(remote))
        return repo, git

    def scan(repo):
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        proc = subprocess.run(
            [sys.executable, str(repo / "_tools" / "desensitize_repo.py"), "--scan"],
            capture_output=True, cwd=str(repo), env=env,
        )
        out = proc.stdout.decode("utf-8", "replace")
        err = proc.stderr.decode("utf-8", "replace")
        return proc.returncode, out, err

    def init_base(repo, git):
        (repo / "clean.txt").write_text(clean_text, encoding="utf-8")
        git("add", "clean.txt", "_tools/desensitize_repo.py")
        git("commit", "-q", "-m", "base")
        git("push", "-q", "-u", "origin", "main")

    with tempfile.TemporaryDirectory(prefix="desensitize_selftest_") as td:
        base = Path(td)

        # 1) Fully clean repo -> rc 0.
        repo, git = make_repo(base / "clean")
        init_base(repo, git)
        rc, out, err = scan(repo)
        check(
            "clean_repo_rc0",
            rc == 0 and "RESULT: OK" in out,
            f"rc={rc} out={out.strip()[:200]} err={err.strip()[:120]}",
        )

        # 2) Leaked blob only in pending push range; later commit removes it so worktree is clean -> rc 1.
        repo, git = make_repo(base / "range")
        init_base(repo, git)
        (repo / "leak.txt").write_text(leak_text, encoding="utf-8")
        git("add", "leak.txt")
        git("commit", "-q", "-m", "add leak")
        (repo / "leak.txt").unlink()
        git("rm", "-q", "leak.txt")
        git("commit", "-q", "-m", "remove leak")
        worktree_clean = not git("status", "--porcelain").stdout.strip()
        rc, out, err = scan(repo)
        check(
            "pending_range_blob_hit_worktree_clean_rc1",
            worktree_clean and rc == 1 and "leak.txt" in out and "RESULT: FAIL" in out,
            f"worktree_clean={worktree_clean} rc={rc} out={out.strip()[:240]}",
        )

        # 3) Only an uncommitted working-tree hit -> rc 1.
        repo, git = make_repo(base / "worktree")
        init_base(repo, git)
        (repo / "clean.txt").write_text(clean_text + leak_text, encoding="utf-8")
        rc, out, err = scan(repo)
        check(
            "worktree_only_hit_rc1",
            rc == 1 and "clean.txt" in out and "RESULT: FAIL" in out,
            f"rc={rc} out={out.strip()[:240]}",
        )

        # 4) Hit exists only in the staged index blob (worktree restored clean, HEAD clean) -> rc 1.
        repo, git = make_repo(base / "staged")
        init_base(repo, git)
        (repo / "clean.txt").write_text(clean_text + leak_text, encoding="utf-8")
        git("add", "clean.txt")
        (repo / "clean.txt").write_text(clean_text, encoding="utf-8")
        worktree_clean = leak_text.strip() not in (repo / "clean.txt").read_text(encoding="utf-8")
        rc, out, err = scan(repo)
        check(
            "staged_only_hit_rc1",
            worktree_clean and rc == 1 and "clean.txt" in out and "RESULT: FAIL" in out,
            f"worktree_clean={worktree_clean} rc={rc} out={out.strip()[:240]}",
        )

        # 5) No @{u} but origin/main exists -> push range = refs/remotes/origin/main..HEAD (fast, never full history).
        repo, git = make_repo(base / "no_upstream")
        (repo / "clean.txt").write_text(clean_text, encoding="utf-8")
        git("add", "clean.txt", "_tools/desensitize_repo.py")
        git("commit", "-q", "-m", "base")
        git("push", "-q", "origin", "main")
        (repo / "leak.txt").write_text(leak_text, encoding="utf-8")
        git("add", "leak.txt")
        git("commit", "-q", "-m", "add leak")
        (repo / "leak.txt").unlink()
        git("rm", "-q", "leak.txt")
        git("commit", "-q", "-m", "remove leak")
        rc, out, err = scan(repo)
        check(
            "no_upstream_origin_main_rc1",
            rc == 1 and "leak.txt" in out and "refs/remotes/origin/main..HEAD" in out,
            f"rc={rc} out={out.strip()[:240]}",
        )

        # 7) Fake-token fixture line carrying desensitize:fake -> not counted -> rc 0 (unmarked would count).
        repo, git = make_repo(base / "fake_marker")
        init_base(repo, git)
        (repo / "clean.txt").write_text(
            clean_text + "fake sk-abcdefghijklmnopqrstuvwxyz1234  # desensitize:fake\n",
            encoding="utf-8",
        )
        rc, out, err = scan(repo)
        check(
            "fake_marker_line_skipped_rc0",
            rc == 0 and "RESULT: OK" in out,
            f"rc={rc} out={out.strip()[:240]}",
        )

        # 6) No @{u} and no origin/main -> push-range skipped (staged+worktree still scanned) -> rc 0 on clean repo.
        repo, git = make_repo(base / "no_refs")
        (repo / "clean.txt").write_text(clean_text, encoding="utf-8")
        git("add", "clean.txt", "_tools/desensitize_repo.py")
        git("commit", "-q", "-m", "base only")
        rc, out, err = scan(repo)
        check(
            "no_upstream_no_refs_skip_rc0",
            rc == 0 and "push_range_skipped_no_upstream" in out and "RESULT: OK" in out,
            f"rc={rc} out={out.strip()[:240]}",
        )

    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" ({detail})" if not ok else ""))
    failed = [r for r in results if not r[1]]
    if failed:
        print(f"DESENSITIZE SELF-TEST FAILED ({len(results) - len(failed)} passed, {len(failed)} failed)")
        return 1
    print(f"DESENSITIZE SELF-TEST OK ({len(results)}/{len(results)})")
    return 0


def main():
    if "--self-test" in sys.argv:
        return run_self_test()
    files = tracked_files()
    if "--apply" in sys.argv:
        include_py = "--include-py" in sys.argv
        changed = 0
        total = 0
        mapping = {}
        used = set()
        for rel in files:
            if (not include_py) and rel.endswith(".py"):
                continue
            p = REPO / rel
            try:
                raw = p.read_bytes()
            except Exception:
                continue
            if b"\0" in raw[:2000]:
                continue
            t = raw.decode("utf-8", "ignore")
            for rx, kind in PATTERNS:
                if not rx.search(t):
                    continue
                tok = _new_token(used)
                t, n = rx.subn(tok, t)
                if n:
                    mapping.setdefault(rel, {})[kind] = tok
                    total += n
            if mapping.get(rel):
                p.write_text(t, encoding="utf-8")
                changed += 1
        mp = _map_path()
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps({"date": str(date.today()),
                                   "note": "file -> {kind: random_token}; local only, never commit",
                                   "map": mapping}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"changed files: {changed}, replacements: {total}")
        print("map ->", mp)
        print("NOTE: 改完跑 _tools/audit_skill_budget.py 确认 CRLF=0 再 commit/push")
        return 0
    else:
        hits = Counter()
        worktree_paths = set(files)
        range_label, range_blobs = _push_range_blobs()
        blob_cache = {}
        range_paths = set()

        def note_blob(rel, sha):
            if sha not in blob_cache:
                blob_cache[sha] = _read_blob_text(sha)
            t = blob_cache[sha]
            if t is None:
                return
            n = _text_hit_count(t)
            if n and n > hits.get(rel, 0):
                hits[rel] = n

        for rel, sha in range_blobs:
            range_paths.add(rel)
            note_blob(rel, sha)
        staged_blobs = _staged_blobs()
        staged_paths = set()
        for rel, sha in staged_blobs:
            staged_paths.add(rel)
            note_blob(rel, sha)
        for rel in files:
            try:
                t = (REPO / rel).read_bytes().decode("utf-8", "ignore")
            except Exception:
                continue
            n = _text_hit_count(t)
            if n and n > hits.get(rel, 0):
                hits[rel] = n
        all_paths = worktree_paths | range_paths | staged_paths
        fh = len(hits)
        total_hits = sum(hits.values())
        print(
            f"scan scope: push_range={range_label} range_blobs={len(range_blobs)} "
            f"staged_blobs={len(staged_blobs)} worktree_tracked={len(files)}"
        )
        print(f"files with hits: {fh} / {len(all_paths)}")
        for f, n in hits.most_common(10):
            print(f"  {n:4d}  {f}")
        if fh:
            print(f"RESULT: FAIL (hits={total_hits}); desensitize before commit/push")
            return 1
        print(f"RESULT: OK (0 hits across {len(all_paths)} files)")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
