#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""learning_loop.py — 每日学习与 RSI 统一闭环工具（Learning / Validation / Integration 三引擎合一单文件）

设计约束（2026-12-28 用户定：少造模块，多证明增益）：
- 全体系只此一个学习闭环脚本；RSI 评测/突变复用 `_tools/eval/rsi_eval.py`、`rsi_loop.py`，不另造平行验证器。
- 三引擎职责在进程与状态机上分离：生成者只能 `precheck`/`problem`/`submit`（产出 DRAFTED，绝不直写 main）；
  `validate` 独立进程跑 L1–L5 才给 VALIDATED；`integrate` 仅授权写入机（Windows 本机）在临时 worktree 内分配正式
  rXXXX、精确 `git add -- <文件>`、commit、单次非强推 FF push 并用 `ls-remote` 对账。
- 运行态（锁/问题池/候选/账本/报告）默认在仓库外 `WB_DATA_ROOT/learning-loop`（可用
  `--state-dir` 或环境变量 `LEARNING_LOOP_STATE_DIR` 覆盖；云端默认 `~/learning-loop`），不污染 git 树、不跨机抢文件锁。
- 跨机 main 一致性由「只有本机推送 main + 非强推 fast-forward push（远端 CAS）」保证；本机文件锁只防同机并发。
- 所有 Git 操作禁止 force push；push 失败不立即重试（守 rules/06），结果不确定时用只读 `ls-remote` 核实 commit_sha。
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import threading
import unicodedata

def _repo_root():
    from pathlib import Path as _P
    return _P(__file__).resolve().parent.parent

def _data_root():
    import os as _os
    from pathlib import Path as _P
    v = _os.environ.get("WB_DATA_ROOT")
    if v:
        return _P(v)
    return _repo_root().parent / "WorkBuddy\u6570\u636e"

import tempfile
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_DEFAULT = HERE.parent

ALLOWED_STATUSES = {
    "DISCOVERED", "TRIAGED", "DRAFTED", "VALIDATED", "APPROVED_TO_MERGE", "DEPLOYED", "PROVEN",
    "REJECTED", "NEEDS_EVIDENCE", "PENDING_CONFLICT", "ROLLED_BACK", "DEPRECATED",
}
TRANSITIONS = {
    "DISCOVERED": {"TRIAGED", "REJECTED"},
    "TRIAGED": {"DRAFTED", "REJECTED", "NEEDS_EVIDENCE"},
    "DRAFTED": {"VALIDATED", "REJECTED", "NEEDS_EVIDENCE", "PENDING_CONFLICT"},
    "VALIDATED": {"APPROVED_TO_MERGE", "DEPLOYED", "REJECTED", "PENDING_CONFLICT"},
    "APPROVED_TO_MERGE": {"DEPLOYED", "APPROVED_TO_MERGE", "PENDING_CONFLICT", "REJECTED"},
    "DEPLOYED": {"PROVEN", "ROLLED_BACK", "DEPRECATED", "DEPLOYED"},
    "PROVEN": {"DEPRECATED", "DEPLOYED", "ROLLED_BACK"},
    "REJECTED": set(),
    "NEEDS_EVIDENCE": {"DRAFTED", "REJECTED"},
    "PENDING_CONFLICT": {"VALIDATED", "APPROVED_TO_MERGE", "REJECTED", "NEEDS_EVIDENCE", "PENDING_CONFLICT"},
    "ROLLED_BACK": {"DEPRECATED"},
    "DEPRECATED": set(),
}
CHANGE_KINDS = {"behavior_rule", "doc_only", "reference_only", "bugfix"}
SOURCE_WEIGHTS = {"eval_ledger": 0.40, "skill_gap_audit": 0.30, "task_feedback": 0.20, "external_research": 0.10}
DEFAULT_SLOTS = ("08:28", "10:28", "12:28", "14:28", "16:28", "18:28", "20:28", "22:28")
DEFAULT_INTERVAL_HOURS = 2.5  # 2026-12-29 用户令：取消固定钟点，按 2.5h 间隔放行（自动化 FREQ=MINUTELY;INTERVAL=150 同频）
INTERVAL_TOLERANCE_MINUTES = 10  # 容忍调度抖动与上一轮耗时
PATCH_CATEGORIES = ("UNIQUE", "DUPLICATE", "ALREADY_APPLIED", "CONFLICT", "STALE", "INVALID", "NEEDS_REVIEW")
FORBIDDEN_PATH_PREFIXES = (".git/", ".github/workflows/", ".githooks/")
FORBIDDEN_EXACT_FILES = {"_learning_manifest.json"}
# P0-7 门禁自保：候选 patch 额外禁止触碰进化工具链本体（_tools/、module-memory/、根部 00_ 索引）。
# 只作用于候选入口（submit/validate 的 patch 目标审查）；集成主流程的 worktree stage/snapshot
# 仍用 path_forbidden——module_classify/verify_skill_index --fix 会合法重生成 00_ 索引与模块记忆镜像。
CANDIDATE_EXTRA_FORBIDDEN_PREFIXES = ("_tools/", "module-memory/")
MODULE_CODES = ("TI", "DI", "EI", "VI", "RI", "MI", "KI", "CI", "OI", "PI", "SI", "AI", "PDI")


def now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


BJ_TZ = dt.timezone(dt.timedelta(hours=8))


def now_bj_naive() -> dt.datetime:
    """显式北京时间（UTC+8），与运行机器系统时区无关（防云端 UTC 沙箱把 08:28 判为时段外）。

    2026-12-29 用户取消固定钟表时刻，precheck 默认按间隔放行：DEFAULT_INTERVAL_HOURS=2.5h
    （与自动化 FREQ=MINUTELY;INTERVAL=150 同频）；显式传 --slots 仍可启用固定窗口模式。
    日上限 10 runs / 10 insights（24h÷2.5h=9.6 的理论上限取 10），主库每日 DEPLOYED 仍 <=3。
    """
    return dt.datetime.now(BJ_TZ).replace(tzinfo=None)


def today_str() -> str:
    return now_bj_naive().date().isoformat()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def default_state_dir() -> Path:
    env = os.environ.get("LEARNING_LOOP_STATE_DIR")
    if env:
        return Path(env)
    if os.name == "nt" and _data_root().is_dir():
        return _data_root() / "learning-loop"
    return Path.home() / "learning-loop"


def load_rsi_module():
    spec = importlib.util.spec_from_file_location("rsi_eval_for_learning", HERE / "eval" / "rsi_eval.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def atomic_write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def read_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def append_jsonl(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False, allow_nan=False) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.strip():
            try:
                out.append(json.loads(ln))
            except Exception:
                continue
    return out


class OSFileLock:
    """跨平台操作系统级文件锁（Windows msvcrt / POSIX fcntl 按平台分支延迟导入）。

    进程退出或崩溃由 OS 自动释放锁，不依赖易残留的布尔锁文件；锁内容仅作元数据展示。
    """

    def __init__(self, path: Path, timeout: float = 0.0, poll: float = 0.1):
        self.path = Path(path)
        self.timeout = float(timeout)
        self.poll = float(poll)
        self.fh = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.fh = open(self.path, "a+b")
        deadline = time.time() + self.timeout
        while True:
            try:
                self.fh.seek(0)
                if os.name == "nt":
                    import msvcrt  # 仅 Windows 分支导入
                    self.fh.seek(0, os.SEEK_END)
                    if self.fh.tell() == 0:
                        self.fh.write(b"0")
                        self.fh.flush()
                    self.fh.seek(0)
                    msvcrt.locking(self.fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl  # 仅 POSIX 分支导入
                    fcntl.flock(self.fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.time() >= deadline:
                    self.fh.close()
                    self.fh = None
                    raise TimeoutError(f"lock timeout: {self.path}")
                time.sleep(self.poll)
        try:
            self.fh.seek(0, os.SEEK_END)
            self.fh.write(("\n" + json.dumps({"pid": os.getpid(), "host": socket.gethostname(), "ts": now_iso()}) + "\n").encode("utf-8"))
            self.fh.flush()
        except Exception:
            pass
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.fh is not None:
            try:
                self.fh.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(self.fh.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self.fh.fileno(), fcntl.LOCK_UN)
            except Exception:
                pass
            self.fh.close()
            self.fh = None


def run_cmd(cmd: list[str], cwd: Path | None = None, timeout: int = 120, env: dict | None = None) -> dict:
    # 强制 LF / 禁 autocrlf：防 Windows 全局 autocrlf 在临时 worktree 检出 CRLF 后与 LF patch 混合触发预算门禁误报
    if cmd and Path(str(cmd[0])).name.lower() in ("git", "git.exe"):
        cmd = [cmd[0], "-c", "core.autocrlf=false", "-c", "core.eol=lf", *cmd[1:]]
    try:
        p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, timeout=timeout,
                           encoding="utf-8", errors="replace", env=env)
        return {"rc": p.returncode, "stdout": p.stdout or "", "stderr": p.stderr or "", "timeout": False}
    except subprocess.TimeoutExpired as e:
        return {"rc": -9, "stdout": (e.stdout or "") if isinstance(e.stdout, str) else "",
                "stderr": f"TIMEOUT after {timeout}s", "timeout": True}
    except Exception as e:
        return {"rc": -1, "stdout": "", "stderr": f"{type(e).__name__}: {e}", "timeout": False}


def git(repo: Path, *args: str, timeout: int = 120) -> dict:
    return run_cmd(["git", "-c", "core.quotepath=false", "-C", str(repo), *args], timeout=timeout)


def porcelain_paths(repo: Path) -> list[str]:
    r = git(repo, "status", "--porcelain", "-z", "--untracked-files=all")
    if r["rc"] != 0:
        return []
    items = r["stdout"].split("\0")
    out, i = [], 0
    while i < len(items):
        ent = items[i]
        if not ent:
            i += 1
            continue
        xy, path = ent[:2], ent[3:]
        out.append(path)
        if xy[0] in ("R", "C") and i + 1 < len(items):
            i += 2
        else:
            i += 1
    return out


def path_forbidden(rel: str) -> bool:
    p = rel.replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    if p in FORBIDDEN_EXACT_FILES:
        return True
    if p.startswith("/") or re.match(r"^[A-Za-z]:", p) or ".." in p.split("/"):
        return True
    return any(p == pref.rstrip("/") or p.startswith(pref) for pref in FORBIDDEN_PATH_PREFIXES)


def _case_norm(p: str) -> str:
    """MF-1：路径比对大小写归一（Windows 用 os.path.normcase _lower+斜杠归一；其他平台 lower()）。"""
    if os.name == "nt":
        return os.path.normcase(p).replace("\\", "/")
    return p.lower()


def candidate_path_forbidden(rel: str) -> bool:
    """候选专用禁路径（P0-7）：path_forbidden 之上再禁进化工具链本体。

    仅用于候选 patch 目标审查（submit/validate）；不用于集成门禁后的 worktree
    stage/snapshot 路径（--fix 门禁合法重生成 00_ 索引与 module-memory 镜像，属授权主流程写入）。
    MF-1：全部前缀/索引比对大小写不敏感（NTFS 上 git apply 会把 _Tools/ 落为 _tools/ 真实路径）。
    """
    if path_forbidden(rel):
        return True
    p = rel.replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    np = _case_norm(p)
    if np in {_case_norm(f) for f in FORBIDDEN_EXACT_FILES}:
        return True
    for pref in (*FORBIDDEN_PATH_PREFIXES, *CANDIDATE_EXTRA_FORBIDDEN_PREFIXES):
        cp = _case_norm(pref)
        if np == cp.rstrip("/") or np.startswith(cp):
            return True
    if "/" not in np and np.startswith("00_"):
        return True
    parts = np.split("/")
    if len(parts) == 4 and parts[0] == "memory" and parts[1] == "co-learn" and parts[3].startswith("00_"):
        return True
    return False


def ngrams(text: str, n: int = 4) -> set[str]:
    t = re.sub(r"\s+", "", text or "")
    if len(t) < n:
        return {t} if t else set()
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a or b) else 0.0


# ---------------------------------------------------------------------------
# 状态与状态机
# ---------------------------------------------------------------------------

def cand_dir(state_dir: Path, cid: str) -> Path:
    return Path(state_dir) / "candidates" / cid


def load_state(state_dir: Path, cid: str) -> dict:
    return read_json(cand_dir(state_dir, cid) / "state.json", {})


def transition(state_dir: Path, cid: str, new_status: str, actor: str, reason: str = "", extra: dict | None = None) -> dict:
    if new_status not in ALLOWED_STATUSES:
        raise ValueError(f"unknown status: {new_status}")
    st = load_state(state_dir, cid)
    if not st:
        raise FileNotFoundError(f"candidate state missing: {cid}")
    cur = st.get("status")
    if new_status != cur and new_status not in TRANSITIONS.get(cur, set()):
        raise ValueError(f"illegal transition {cur} -> {new_status}")
    st["status"] = new_status
    st.setdefault("history", []).append({"from": cur, "to": new_status, "ts": now_iso(), "actor": actor, "reason": reason})
    if extra:
        st.update(extra)
    atomic_write_json(cand_dir(state_dir, cid) / "state.json", st)
    append_jsonl(Path(state_dir) / "ledger.jsonl",
                 {"ts": now_iso(), "candidate_id": cid, "event": "state_transition", "from": cur, "to": new_status,
                  "actor": actor, "reason": reason, "insight_id": st.get("insight_id"), "run_id": st.get("run_id")})
    return st


def ledger_events(state_dir: Path) -> list[dict]:
    return read_jsonl(Path(state_dir) / "ledger.jsonl")


def deployed_events(state_dir: Path) -> dict:
    """按 insight_id 汇总最新部署记录（幂等依据）。"""
    out = {}
    for e in ledger_events(state_dir):
        if e.get("event") == "deployed" and e.get("insight_id"):
            out[e["insight_id"]] = e
    return out


def writer_file(state_dir: Path) -> Path:
    return Path(state_dir) / "writer_identity.json"


def ensure_dirs(state_dir: Path) -> None:
    for sub in ("locks", "candidates", "problem_pool", "reports", "backups"):
        (Path(state_dir) / sub).mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. precheck / finish-run（生产端门禁：防重入、每日上限、时间窗、幂等）
# ---------------------------------------------------------------------------

def slot_in_window(now_dt: dt.datetime, slots=DEFAULT_SLOTS, grace_minutes: int = 45) -> str | None:
    for s in slots:
        hh, mm = int(s.split(":")[0]), int(s.split(":")[1])
        start = now_dt.replace(hour=hh, minute=mm, second=0, microsecond=0)
        delta_min = (now_dt - start).total_seconds() / 60.0
        if 0 <= delta_min <= grace_minutes:
            return s
    return None


def close_lease(state_dir: Path, run_id: str) -> None:
    lf = Path(state_dir) / "active_leases" / f"{run_id}.json"
    data = read_json(lf, None)
    if data and not data.get("closed"):
        data["closed"] = True
        data["closed_at"] = now_iso()
        atomic_write_json(lf, data)


def cmd_precheck(args) -> dict:
    state_dir = Path(args.state_dir)
    ensure_dirs(state_dir)
    (state_dir / "active_leases").mkdir(parents=True, exist_ok=True)
    now_dt = now_bj_naive()
    today = now_dt.date().isoformat()
    slots = tuple(s for s in (getattr(args, "slots", "") or "").split(",") if s.strip())
    interval_hours = float(getattr(args, "min_interval_hours", DEFAULT_INTERVAL_HOURS))
    if args.slot:
        slot = args.slot
    elif slots:
        slot = slot_in_window(now_dt, slots, args.grace_minutes)
        if not args.ignore_window and not slot:
            return {"decision": "SKIPPED_OUTSIDE_WINDOW", "now": now_dt.isoformat(timespec="seconds"),
                    "allowed_slots_beijing": list(slots)}
        slot = slot or "manual"
    else:
        slot = f"interval-{interval_hours:g}h"
    run_id = args.run_id or str(uuid.uuid4())
    ttl_min = float(getattr(args, "lease_ttl_minutes", 40))

    # 原子临界区：OS 锁内完成「租约检查 + 新租约写入」，两个并发 precheck 进程只有一个能 GO
    with OSFileLock(state_dir / "locks" / "precheck.lock", timeout=10):
        runs = read_jsonl(state_dir / "runs.jsonl")
        prior = [r for r in runs if r.get("run_id") == run_id]
        if prior:
            last_ev = prior[-1].get("event")
            if last_ev == "start":
                return {"decision": "GO", "run_id": run_id, "slot": slot, "idempotent_reattach": True}
            return {"decision": "SKIPPED_DUPLICATE", "run_id": run_id, "reason": f"run_id 已有终态记录（{last_ev}）"}

        # 同机同 host 活动租约互斥（带心跳 TTL，崩溃任务超时自动释放可恢复）
        for lf in (state_dir / "active_leases").glob("*.json"):
            d = read_json(lf, {})
            if d.get("host") != args.host or d.get("closed"):
                continue
            try:
                hb = dt.datetime.fromisoformat(d.get("heartbeat_at", "")).timestamp()
            except Exception:
                hb = 0
            if time.time() - hb < ttl_min * 60:
                return {"decision": "SKIPPED_ALREADY_RUNNING", "active_run_id": d.get("run_id"),
                        "reason": "该 host 存在未关闭且未过期的心跳租约（单实例运行中）"}

        if not slots and not args.slot and not args.ignore_window:
            starts = [r for r in runs if r.get("event") == "start" and r.get("host") == args.host and r.get("ts")]
            if starts:
                try:
                    last_start = max(dt.datetime.fromisoformat(r["ts"]) for r in starts)
                except ValueError:
                    last_start = None
                if last_start is not None:
                    elapsed_min = (dt.datetime.now() - last_start).total_seconds() / 60.0
                    required_min = interval_hours * 60 - INTERVAL_TOLERANCE_MINUTES
                    if elapsed_min < required_min:
                        return {"decision": "SKIPPED_TOO_SOON", "interval_hours": interval_hours,
                                "elapsed_minutes": round(elapsed_min, 1), "required_minutes": round(required_min, 1),
                                "last_started_at": last_start.isoformat(timespec="seconds")}

        if slot != "manual" and (slots or args.slot):
            done_slot = any(r.get("event") in ("submitted", "no_actionable_insight") and r.get("date") == today
                            and r.get("host") == args.host and r.get("slot") == slot for r in runs)
            # 兼容 runs.jsonl 中 slot 存在终态行的情况
            slot_run_ids = {r.get("run_id") for r in runs if r.get("event") == "start" and r.get("date") == today
                            and r.get("host") == args.host and r.get("slot") == slot}
            done_slot = done_slot or any(r.get("run_id") in slot_run_ids and r.get("event") in ("submitted", "no_actionable_insight")
                                         for r in runs)
            if done_slot:
                return {"decision": "SKIPPED_SLOT_ALREADY_DONE", "slot": slot}

        today_host_runs = [r for r in runs if r.get("event") == "start" and r.get("date") == today and r.get("host") == args.host]
        started_ids = {r["run_id"] for r in today_host_runs}
        if len(started_ids) >= args.max_runs_per_day:
            return {"decision": "SKIPPED_DAILY_RUN_LIMIT", "runs_today": len(started_ids), "limit": args.max_runs_per_day}
        subs = [e for e in ledger_events(state_dir)
                if e.get("event") == "submitted" and str(e.get("ts", ""))[:10] == today and e.get("source_host") == args.host]
        uniq_insights = {e.get("insight_id") for e in subs}
        if len(uniq_insights) >= args.max_insights_per_day:
            return {"decision": "SKIPPED_DAILY_LIMIT", "insights_today": len(uniq_insights), "limit": args.max_insights_per_day}

        atomic_write_json(state_dir / "active_leases" / f"{run_id}.json",
                          {"run_id": run_id, "host": args.host, "slot": slot, "pid": os.getpid(),
                           "started_at": now_iso(), "heartbeat_at": now_iso(), "closed": False})
        append_jsonl(state_dir / "runs.jsonl",
                     {"event": "start", "run_id": run_id, "host": args.host, "date": today, "ts": now_iso(),
                      "slot": slot, "pid": os.getpid(), "provisional_round": f"prov-{run_id[:8]}"})
    return {"decision": "GO", "run_id": run_id, "slot": slot, "date": today,
            "provisional_round": f"prov-{run_id[:8]}",
            "max_runs_per_day": args.max_runs_per_day, "max_insights_per_day": args.max_insights_per_day,
            "rule": "本轮最多 1 个独立知识点；无可靠证据/真实问题返回 NO_ACTIONABLE_INSIGHT；结束时 finish-run 关闭租约"}


def cmd_heartbeat(state_dir: Path, run_id: str) -> dict:
    lf = Path(state_dir) / "active_leases" / f"{run_id}.json"
    d = read_json(lf, None)
    if not d or d.get("closed"):
        return {"ok": False, "reason": "lease missing or closed"}
    d["heartbeat_at"] = now_iso()
    atomic_write_json(lf, d)
    return {"ok": True, "run_id": run_id, "heartbeat_at": d["heartbeat_at"]}


def cmd_finish_run(args) -> dict:
    state_dir = Path(args.state_dir)
    runs = read_jsonl(state_dir / "runs.jsonl")
    prior_term = [r for r in runs if r.get("run_id") == args.run_id and r.get("event") in ("no_actionable_insight", "failed")]
    if prior_term:
        close_lease(state_dir, args.run_id)
        return {"decision": "SKIPPED_DUPLICATE", "run_id": args.run_id, "prior": prior_term[-1]["event"]}
    if not any(r.get("run_id") == args.run_id and r.get("event") == "start" for r in runs):
        close_lease(state_dir, args.run_id)
        return {"decision": "ERROR_UNKNOWN_RUN", "run_id": args.run_id}
    # 记录 slot/date/host 便于 slot 去重
    start_row = next(r for r in runs if r.get("run_id") == args.run_id and r.get("event") == "start")
    append_jsonl(state_dir / "runs.jsonl",
                 {"event": args.outcome, "run_id": args.run_id, "ts": now_iso(), "note": args.note or "",
                  "date": start_row.get("date"), "host": start_row.get("host"), "slot": start_row.get("slot")})
    close_lease(state_dir, args.run_id)
    return {"decision": "RECORDED", "run_id": args.run_id, "outcome": args.outcome}


# ---------------------------------------------------------------------------
# 2. 问题池（真实问题驱动 + 40/30/20/10 来源权重 + 优先级评分）
# ---------------------------------------------------------------------------

def compute_priority(p: dict) -> float:
    """0.30*impact + 0.25*frequency + 0.20*evidence_strength + 0.15*gap_relevance + 0.10*verifiability（0-5 制 ×20）。
    薄弱点映射：真实行为失败/测量盲区 impact=5 且 gap_relevance=5；结构性载体薄只有落到正文具体缺口才给高 gap_relevance。"""
    s = (0.30 * p.get("impact", 0) + 0.25 * p.get("frequency", 0) + 0.20 * p.get("evidence_strength", 0)
         + 0.15 * p.get("gap_relevance", 0) + 0.10 * p.get("verifiability", 0))
    return round(max(0.0, min(5.0, s)) * 20.0, 2)


def problem_add(state_dir: Path, p: dict) -> dict:
    pdir = Path(state_dir) / "problem_pool"
    pdir.mkdir(parents=True, exist_ok=True)
    p.setdefault("problem_id", "prob-" + sha256_bytes(
        (p.get("source", "") + "|" + p.get("target_skill", "") + "|" + p.get("observed_failure", "")).encode("utf-8")
    )[:12])
    p.setdefault("source", "task_feedback")
    p["source_weight"] = SOURCE_WEIGHTS.get(p.get("source"), 0.10)
    for k in ("impact", "frequency", "evidence_strength", "gap_relevance", "verifiability"):
        p[k] = max(0.0, min(5.0, float(p.get(k, 3))))
    p["priority_score"] = compute_priority(p)
    p.setdefault("status", "TRIAGED")
    p.setdefault("created_at", now_iso())
    p["updated_at"] = now_iso()
    fp = pdir / f"{p['problem_id']}.json"
    if fp.exists():
        old = read_json(fp, {})
        if old.get("status") in ("DEPLOYED", "PROVEN") and p.get("status") == "TRIAGED":
            return {"action": "SKIPPED_ALREADY_CLOSED", "problem_id": p["problem_id"]}
        p["created_at"] = old.get("created_at", p["created_at"])
    atomic_write_json(fp, p)
    return {"action": "SAVED", "problem_id": p["problem_id"], "priority_score": p["priority_score"], "problem": p}


def list_problems(state_dir: Path, status: str | None = None) -> list[dict]:
    out = [read_json(fp) for fp in (Path(state_dir) / "problem_pool").glob("prob-*.json")]
    out = [p for p in out if p and (not status or p.get("status") == status)]
    # 主排序仍为优先级分数；同分时「薄弱点层级」小者优先（1=行为失败/测量盲区，2=载体缺陷/未证积压，3=结构薄），再按来源权重
    out.sort(key=lambda p: (-p.get("priority_score", 0), int(p.get("weakness_tier") or 2),
                            -SOURCE_WEIGHTS.get(p.get("source"), 0)))
    return out


def sync_problems_from_sources(state_dir: Path, repo: Path) -> dict:
    added = []
    repo = Path(repo)
    # 来源 1：_tools/eval/ledger 真实失败/拒判记录（40%）
    runs_j = repo / "_tools" / "eval" / "ledger" / "runs.jsonl"
    fail_groups: dict[str, list[dict]] = {}
    for e in read_jsonl(runs_j):
        if e.get("pass") is False and e.get("skill"):
            fail_groups.setdefault(e["skill"], []).append(e)
    for skill, items in fail_groups.items():
        reasons = "; ".join(sorted({str(x.get("stage", "gate_fail")) for x in items}))
        p = {"source": "eval_ledger", "observed_failure": f"技能 {skill} 在评测门禁多次被拒/失败（{len(items)} 次：{reasons}）",
             "expected_behavior": "候选改动须解决真实失败机理并通过独立门禁，禁止刷 description 字面",
             "actual_behavior": reasons, "impact": 5, "frequency": min(5, max(2, len(items) / 2)),
             "evidence_strength": 5, "gap_relevance": 4, "verifiability": 5,
             "target_skill": skill, "reproducibility": "ledger 记录可重放",
             "validation_method": "rsi_eval promote dry-run（同模型、holdout p<0.05、lost=0）",
             "evidence_refs": [f"_tools/eval/ledger/runs.jsonl#{skill}"]}
        res = problem_add(state_dir, p)
        if res.get("action") == "SAVED":
            added.append(res["problem_id"])
    # 来源 2：skill_gap_audit 缺口（30%）
    sga = repo / "_tools" / "skill_gap_audit.py"
    if sga.exists():
        r = run_cmd([sys.executable, str(sga)], cwd=repo, timeout=120)
        out_txt = (r["stdout"] + "\n" + r["stderr"]).strip()
        if r["rc"] != 0 and out_txt:
            p = {"source": "skill_gap_audit", "observed_failure": "skill_gap_audit 报告结构/规范缺口：\n" + out_txt[:1500],
                 "expected_behavior": "skill_gap_audit 退出码 0", "actual_behavior": out_txt[:500],
                 "impact": 4, "frequency": 3, "evidence_strength": 5, "gap_relevance": 5, "verifiability": 5,
                 "target_skill": "repo-integrity", "validation_method": "python _tools/skill_gap_audit.py rc=0",
                 "evidence_refs": ["_tools/skill_gap_audit.py"]}
            res = problem_add(state_dir, p)
            if res.get("action") == "SAVED":
                added.append(res["problem_id"])
    return {"synced_count": len(added), "problem_ids": added}


# ---------------------------------------------------------------------------
# 3. submit（生产端提交候选包：严格 1 独立知识点，DRAFTED，绝不直接入库）
# ---------------------------------------------------------------------------

def _unquote_git_path(tok: str) -> str:
    """解码 core.quotePath 的 C 风格转义路径（\"a/00_\\345...\" → 真实 UTF-8 名）；非法转义抛 ValueError。"""
    if not (tok.startswith('"') and tok.endswith('"') and len(tok) >= 2):
        return tok
    body = tok[1:-1]
    out = bytearray()
    simple = {"n": 10, "t": 9, "r": 13, "a": 7, "b": 8, "f": 12, "v": 11, "\\": 92, '"': 34}
    i = 0
    while i < len(body):
        c = body[i]
        if c == "\\":
            if i + 1 >= len(body):
                raise ValueError("dangling escape in quoted git path")
            n = body[i + 1]
            if n in "01234567":
                oct3 = body[i + 1:i + 4]
                if len(oct3) != 3 or any(ch not in "01234567" for ch in oct3):
                    raise ValueError("bad octal escape in quoted git path")
                out.append(int(oct3, 8))
                i += 4
                continue
            if n in simple:
                out.append(simple[n])
                i += 2
                continue
            raise ValueError(f"unknown escape in quoted git path: \\{n}")
        out.extend(c.encode("utf-8"))
        i += 1
    return out.decode("utf-8")


def _parse_diff_git_header(rest: str) -> tuple[str, str]:
    """严格解析 'diff --git ' 之后的两个路径（支持 C 转义引号头）；任何不可靠 → ValueError。"""
    if rest.startswith('"'):
        i = 1
        while i < len(rest):
            if rest[i] == "\\":
                i += 2
                continue
            if rest[i] == '"':
                break
            i += 1
        if i >= len(rest):
            raise ValueError("unterminated quoted path in diff header")
        q1, rest2 = rest[:i + 1], rest[i + 1:].strip()
        if not rest2.startswith('"'):
            raise ValueError("second quoted path missing in diff header")
        a, b = _unquote_git_path(q1), _unquote_git_path(rest2)
    else:
        m = re.match(r"^a/(.+) b/(.+)$", rest)
        if not m:
            raise ValueError("unparseable diff header")
        a, b = "a/" + m.group(1), "b/" + m.group(2)
    if not a.startswith("a/") or not b.startswith("b/"):
        raise ValueError("diff header paths lack a//b/ prefix")
    return a[2:], b[2:]


def _parse_apply_numstat_z(data: bytes) -> list[str]:
    """git apply --numstat -z：每条 'added\\tdeleted\\tpath\\0'（rename 只报新名，旧名由 rename from 行补）。"""
    files: list[str] = []
    for ent in data.decode("utf-8").split("\0"):
        if not ent:
            continue
        parts = ent.split("\t", 2)
        if len(parts) != 3 or not parts[2]:
            raise ValueError(f"unexpected numstat entry: {ent[:60]!r}")
        files.append(parts[2])
    if not files:
        raise ValueError("numstat output has no entries")
    return files


def extract_target_files_from_patch(patch_text: str) -> list[str] | None:
    """提取候选 patch 目标文件；解析失败/未覆盖 hunk 返回 None（fail-closed，调用方必须拒绝）。

    MF-2：优先 git apply --numstat -z（core.quotepath=false + GIT_CONFIG_NOSYSTEM=1，
    临时目录内只读统计、绝不 apply），正确处理转义头/非 ASCII 名/rename/纯 unified diff。
    git 判非法或不可用时回退严格 diff --git 头解析（C 转义解码）；任何头损坏、
    头数与 numstat 条目数不一致、或孤儿 ---/+++ hunk → None。
    """
    if not patch_text.strip():
        return []
    n_headers = len(re.findall(r"^diff --git ", patch_text, re.M))
    header_paths: list[str] = []
    headers_ok = True
    for ln in patch_text.splitlines():
        if ln.startswith("diff --git "):
            try:
                a, b = _parse_diff_git_header(ln[len("diff --git "):])
                header_paths.extend([a, b])
            except ValueError:
                headers_ok = False
    extra: list[str] = []
    for m in re.finditer(r"^rename (?:from|to) (.+)$", patch_text, re.M):
        try:
            extra.append(_unquote_git_path(m.group(1).strip()))
        except ValueError:
            headers_ok = False
    try:
        with tempfile.TemporaryDirectory(prefix="wb_patchstat_") as td:
            env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                   "GIT_OPTIONAL_LOCKS": "0"}
            r = subprocess.run(["git", "-c", "core.quotepath=false", "apply", "--numstat", "-z"],
                               input=patch_text.encode("utf-8"), capture_output=True,
                               cwd=td, env=env, timeout=60)
        if r.returncode == 0:
            files = _parse_apply_numstat_z(r.stdout)
            if n_headers and (len(files) != n_headers or not headers_ok):
                return None  # hunk 未全覆盖 / 头损坏 → fail-closed
            if not n_headers and not files:
                return None
            return sorted(set(files) | set(header_paths) | set(extra))
        return None  # git 判 patch 非法/损坏 → fail-closed，不做宽松回退
    except (OSError, subprocess.SubprocessError, ValueError, UnicodeDecodeError):
        pass  # git 不可用/解析异常 → 严格正则回退
    if not n_headers or not headers_ok:
        return None
    return sorted(set(header_paths) | set(extra))


def build_patch_from_worktree(worktree: Path, base_sha: str) -> bytes:
    # 用 git add -N（intent-to-add，仅索引意图，不暂存内容）让未跟踪新文件进入 diff
    status = git(worktree, "ls-files", "--others", "--exclude-standard")
    others = [x for x in status["stdout"].splitlines() if x.strip()]
    if others:
        git(worktree, "add", "-N", "--", *others)
    r = git(worktree, "diff", "--binary", base_sha)
    if r["rc"] != 0:
        raise RuntimeError(f"git diff failed: {r['stderr']}")
    return r["stdout"].encode("utf-8")


def submit_candidate(args) -> dict:
    state_dir = Path(args.state_dir)
    ensure_dirs(state_dir)
    mf = read_json(Path(args.manifest)) if args.manifest else {}
    manifest = dict(mf or {})
    insight_count = int(manifest.get("insight_count", 1))
    if insight_count != 1:
        return {"accepted": False, "decision": "REJECTED_MULTI_INSIGHT", "reason": "每轮/每候选只允许 1 个独立知识点（insight_count 必须=1）"}

    run_id = manifest.get("run_id") or args.run_id or str(uuid.uuid4())
    insight_id = manifest.get("insight_id") or args.insight_id or f"ins-{uuid.uuid4().hex[:12]}"
    with OSFileLock(state_dir / "locks" / "submit.lock", timeout=20):
        # run_id 幂等：同一 run_id 已提交过 → 直接返回原候选，不重复建
        for cd in sorted((state_dir / "candidates").iterdir()):
            m = read_json(cd / "manifest.json", {})
            if m.get("run_id") == run_id:
                st = load_state(state_dir, cd.name)
                if st.get("status") not in ("REJECTED",):
                    return {"accepted": True, "decision": "SKIPPED_DUPLICATE_RUN", "candidate_id": cd.name, "status": st.get("status")}

        today_sub = {e.get("insight_id") for e in ledger_events(state_dir)
                     if e.get("event") == "submitted" and str(e.get("ts", ""))[:10] == today_str()
                     and e.get("source_host") == (manifest.get("source_host") or args.host)}
        if insight_id not in today_sub and len(today_sub) >= args.max_insights_per_day:
            return {"accepted": False, "decision": "SKIPPED_DAILY_LIMIT", "insights_today": len(today_sub)}

        # 重生成 patch（保证 patch_checksum 与当前工作副本精确一致）
        if args.patch:
            patch_bytes = Path(args.patch).read_bytes()
            base_sha = manifest.get("base_commit_sha") or args.base_sha
        elif args.worktree:
            wt = Path(args.worktree).resolve()
            if not base_sha_ok(wt, manifest.get("base_commit_sha") or args.base_sha):
                return {"accepted": False, "decision": "ERROR_BASE_SHA", "reason": "无法确定 base_commit_sha"}
            base_sha = manifest.get("base_commit_sha") or args.base_sha
            patch_bytes = build_patch_from_worktree(wt, base_sha)
        else:
            return {"accepted": False, "decision": "ERROR_INPUT", "reason": "须指定 --patch 或 --worktree"}
        if not base_sha:
            return {"accepted": False, "decision": "ERROR_BASE_SHA", "reason": "manifest/args 缺 base_commit_sha"}

        norm_patch = patch_bytes.replace(b"\r\n", b"\n")
        pchk = sha256_bytes(norm_patch)
        # checksum 查重（非 REJECTED/ROLLED_BACK 状态）
        for cd in (state_dir / "candidates").iterdir():
            m2 = read_json(cd / "manifest.json", {})
            s2 = load_state(state_dir, cd.name)
            if m2.get("patch_checksum") == pchk and s2.get("status") not in ("REJECTED", "ROLLED_BACK"):
                return {"accepted": False, "decision": "DUPLICATE_PATCH", "existing_candidate_id": cd.name, "patch_checksum": pchk}

        patch_files = extract_target_files_from_patch(norm_patch.decode("utf-8", errors="replace"))
        if patch_files is None:
            return {"accepted": False, "decision": "REJECTED_FORBIDDEN_PATH",
                    "reason": "patch 目标路径无法可靠解析（fail-closed）：损坏/未覆盖的 diff 头一律按禁路径拒绝"}
        target_files = manifest.get("target_files") or patch_files
        # P0-7：manifest 声明与 patch 实际目标取并集审查，防 manifest 谎报绕过工具链守卫
        bad = sorted({f for f in [*target_files, *patch_files] if candidate_path_forbidden(f)})
        if bad:
            return {"accepted": False, "decision": "REJECTED_FORBIDDEN_PATH", "files": bad,
                    "reason": "学习候选禁止修改 .git/.github/workflows/.githooks、进化工具链（_tools/、module-memory/、根部 00_ 索引）或越界路径"}
        if not target_files:
            return {"accepted": False, "decision": "EMPTY_PATCH"}

        cid = f"cand-{today_str().replace('-', '')}-{sha256_bytes((run_id + pchk).encode())[:10]}"
        cd = cand_dir(state_dir, cid)
        cd.mkdir(parents=True, exist_ok=True)
        (cd / "changes.patch").write_bytes(norm_patch)
        final_m = {
            "schema_version": "wb.learning.manifest.v1",
            "candidate_id": cid, "patch_id": "patch-" + pchk[:12], "run_id": run_id, "insight_id": insight_id,
            "insight_count": 1, "problem_id": manifest.get("problem_id") or args.problem_id or "",
            "provisional_round": manifest.get("provisional_round") or f"prov-{run_id[:8]}",
            "round_id": None,  # 正式 rXXXX 只能由唯一写入者在集成锁内分配
            "source_host": manifest.get("source_host") or args.host,
            "source_branch": manifest.get("source_branch") or "",
            "source_branch_tip": manifest.get("source_branch_tip") or "",
            "base_commit_sha": base_sha, "target_branch": "main", "target_files": target_files,
            "change_kind": manifest.get("change_kind") or args.change_kind,
            "source_type": manifest.get("source_type") or args.source_type,
            "created_at": now_iso(), "patch_checksum": pchk,
            "title": manifest.get("title") or args.title or "",
            "summary": manifest.get("summary") or args.summary or "",
            "evidence_refs": manifest.get("evidence_refs") or args.evidence or [],
            "evidence_text": manifest.get("evidence_text") or args.evidence_text or "",
            "root_cause": manifest.get("root_cause") or args.root_cause or "",
            "proposed_solution": manifest.get("proposed_solution") or args.proposed_solution or "",
            "change_scope_note": manifest.get("change_scope_note") or "",
            "validation_method": manifest.get("validation_method") or "",
            "test_command": manifest.get("test_command") or "",
            "eval_suite": manifest.get("eval_suite") or args.eval_suite or "",
            "claims_gain": manifest.get("claims_gain", (manifest.get("change_kind") or args.change_kind) == "behavior_rule"),
            "module_memory_entries": manifest.get("module_memory_entries") or [],
            "co_learn_body": manifest.get("co_learn_body") or "",
            # 2026-12-31 补：新建 SKILL.md 硬门（validate L2）要读这两个字段，submit 必须原样保留，否则新技能候选必被误拒
            "gh_similar_checked": manifest.get("gh_similar_checked") or "",
            "merge_decision": manifest.get("merge_decision") or "",
            "test_status": "pending", "merge_status": "unmerged",
        }
        if final_m["change_kind"] not in CHANGE_KINDS:
            return {"accepted": False, "decision": "ERROR_CHANGE_KIND", "value": final_m["change_kind"]}
        atomic_write_json(cd / "manifest.json", final_m)
        atomic_write_json(cd / "state.json", {
            "status": "DRAFTED", "candidate_id": cid, "insight_id": insight_id, "run_id": run_id,
            "usage_count": 0, "positive_effect_count": 0, "regression_count": 0,
            "task_results": [], "created_at": now_iso(),
            "history": [{"from": None, "to": "DRAFTED", "ts": now_iso(), "actor": f"producer:{final_m['source_host']}", "reason": "candidate submitted"}],
        })
        append_jsonl(state_dir / "ledger.jsonl",
                     {"ts": now_iso(), "event": "submitted", "candidate_id": cid, "insight_id": insight_id, "run_id": run_id,
                      "source_host": final_m["source_host"], "patch_checksum": pchk, "target_files": target_files})
        lease_fp = state_dir / "active_leases" / f"{run_id}.json"
        lease_d = read_json(lease_fp, {}) or {}
        append_jsonl(state_dir / "runs.jsonl", {"event": "submitted", "run_id": run_id, "ts": now_iso(), "candidate_id": cid,
                                               "date": today_str(), "host": final_m["source_host"],
                                               "slot": lease_d.get("slot") or manifest.get("slot") or "manual"})
        close_lease(state_dir, run_id)
    return {"accepted": True, "decision": "SUBMITTED_DRAFTED", "candidate_id": cid, "status": "DRAFTED", "patch_checksum": pchk}


def base_sha_ok(wt: Path, base_sha: str | None) -> bool:
    return bool(base_sha) or git(wt, "rev-parse", "HEAD")["rc"] == 0


# ---------------------------------------------------------------------------
# 4. ingest-branch（把云端 learn/cloud-* 分支转换为标准候选包，不碰 main）
# ---------------------------------------------------------------------------

def ingest_branch(state_dir: Path, repo: Path, branch: str, host_label: str = "doubao") -> dict:
    fetch = git(repo, "fetch", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}", timeout=90)
    if fetch["rc"] != 0:
        return {"ok": False, "error": f"fetch branch failed: {fetch['stderr'][:300]}"}
    ref = f"refs/remotes/origin/{branch}"
    # 只认分支根部的 _learning_manifest.json；禁止分支夹带该文件以外的 .github/.githooks 修改
    mf_show = git(repo, "show", f"{ref}:_learning_manifest.json")
    mf = json.loads(mf_show["stdout"]) if mf_show["rc"] == 0 and mf_show["stdout"].strip() else {}
    base_sha = mf.get("base_commit_sha") or git(repo, "merge-base", "origin/main", ref)["stdout"].strip()
    mb = git(repo, "merge-base", base_sha, ref)["stdout"].strip() or base_sha
    patch_r = run_cmd(["git", "-c", "core.quotepath=false", "-C", str(repo), "diff", "--binary", f"{mb}...{ref}"])
    patch_bytes = patch_r["stdout"].encode("utf-8")
    files0 = extract_target_files_from_patch(patch_bytes.decode("utf-8", errors="replace"))
    if files0 is None:
        return {"ok": False, "error": "分支 patch 目标路径无法可靠解析（fail-closed），拒绝摄取"}
    files = [f for f in files0 if f != "_learning_manifest.json"]
    # 若分支带 _learning_manifest.json 改动，重新生成剔除该文件后的干净 patch（_learning_manifest.json 绝不落 main）
    if "_learning_manifest.json" in files0:
        # 用临时 worktree 应用后剔除 manifest 再导出
        tmp = Path(tempfile.mkdtemp(prefix="wb_ing_branch_"))
        try:
            git(repo, "worktree", "add", "--detach", str(tmp / "wt"), mb)
            wt = tmp / "wt"
            with open(tmp / "b.patch", "wb") as fh:
                fh.write(patch_bytes)
            ap = run_cmd(["git", "apply", str(tmp / "b.patch")], cwd=wt)
            if ap["rc"] != 0:
                return {"ok": False, "error": f"branch patch apply failed: {ap['stderr'][:300]}"}
            if (wt / "_learning_manifest.json").exists():
                (wt / "_learning_manifest.json").unlink()
            git(wt, "add", "-N", "--", *others_untracked(wt))
            diff = git(wt, "diff", "--binary", mb)["stdout"]
            patch_bytes = diff.encode("utf-8")
        finally:
            git(repo, "worktree", "remove", "--force", str(tmp / "wt"))
            shutil.rmtree(tmp, ignore_errors=True)
    mf["source_host"] = mf.get("source_host") or host_label
    mf["source_branch"] = branch
    mf["source_branch_tip"] = git(repo, "rev-parse", ref)["stdout"].strip()
    mf["base_commit_sha"] = mb
    mf["target_files"] = extract_target_files_from_patch(patch_bytes.decode("utf-8", errors="replace"))
    if mf["target_files"] is None:
        return {"ok": False, "error": "重生成后的分支 patch 无法可靠解析（fail-closed）"}
    mf["insight_count"] = int(mf.get("insight_count", 1))
    ns = argparse.Namespace(
        state_dir=str(state_dir), manifest=None, patch=None, worktree=None, run_id=mf.get("run_id"),
        insight_id=mf.get("insight_id"), problem_id=mf.get("problem_id"), base_sha=mb, host=mf["source_host"],
        change_kind=mf.get("change_kind") or "behavior_rule", source_type=mf.get("source_type") or "learning",
        title=mf.get("title") or branch, summary=mf.get("summary") or "", evidence=mf.get("evidence_refs") or [],
        evidence_text=mf.get("evidence_text") or "", root_cause=mf.get("root_cause") or "",
        proposed_solution=mf.get("proposed_solution") or "", eval_suite=mf.get("eval_suite") or "",
        max_insights_per_day=10,
    )
    tmpd = Path(tempfile.mkdtemp(prefix="wb_branch_patch_"))
    try:
        pf = tmpd / "b.patch"
        pf.write_bytes(patch_bytes)
        ns.patch = str(pf)
        # 用内存 manifest 写临时文件走统一 submit
        mp = tmpd / "m.json"
        atomic_write_json(mp, mf)
        ns.manifest = str(mp)
        res = submit_candidate(ns)
        res["source_branch"] = branch
        return res
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)


def others_untracked(wt: Path) -> list[str]:
    r = git(wt, "ls-files", "--others", "--exclude-standard")
    return [x for x in r["stdout"].splitlines() if x.strip()]


# ---------------------------------------------------------------------------
# 5. validate（独立验证引擎 L1–L5；与生成者分离，独立进程/独立临时 worktree）
# ---------------------------------------------------------------------------

def make_temp_worktree(repo: Path, ref: str, prefix: str = "wb_ll_wt_") -> Path:
    root = Path(tempfile.mkdtemp(prefix=prefix))
    wt = root / "wt"
    r = git(repo, "worktree", "add", "--detach", str(wt), ref, timeout=180)
    if r["rc"] != 0:
        shutil.rmtree(root, ignore_errors=True)
        raise RuntimeError(f"worktree add failed: {r['stderr']}")
    return wt


def remove_worktree(repo: Path, wt: Path) -> None:
    root = wt.parent
    git(repo, "worktree", "remove", "--force", str(wt), timeout=120)
    shutil.rmtree(root, ignore_errors=True)


def apply_module_memory_entries(entries: list[dict], mm_root: Path) -> list[str]:
    """按标准格式 `- ｜日期｜来源技能｜结论｜证据/落点` 幂等追加到指定 mm_root（只写传入目录）。
    支持传 `line`（完整行或简写）或结构化字段 `conclusion`/`source_skill`/`evidence`。"""
    written = []
    for e in entries or []:
        mod = str(e.get("module", "")).strip()
        if mod not in MODULE_CODES:
            continue
        raw_line = str(e.get("line", "") or "").strip()
        parts = []
        if raw_line.startswith("- ｜") or raw_line.startswith("-｜"):
            parts = [x.strip() for x in raw_line.lstrip("-").lstrip("｜").strip().split("｜")]
        if len(parts) >= 4 and re.match(r"^\d{4}-\d{2}-\d{2}$", parts[0]) and all(parts[:4]):
            line_out = f"- ｜{parts[0]}｜{parts[1]}｜{parts[2]}｜{'｜'.join(parts[3:])}"
        else:
            concl = str(e.get("conclusion") or (parts[1] if len(parts) >= 3 and not re.match(r"^\d{4}-", parts[0]) else "")
                        or (parts[2] if len(parts) >= 3 else "") or raw_line.lstrip("-｜ ")).strip()
            src = str(e.get("source_skill") or (parts[1] if len(parts) >= 4 else "") or "learning-loop").strip()
            ev = str(e.get("evidence") or "learning-loop").strip()
            if not concl:
                continue
            line_out = f"- ｜{today_str()}｜{src}｜{concl}｜{ev}"
        mf = Path(mm_root) / mod / "MEMORY.md"
        if not mf.exists():
            continue
        txt = mf.read_text(encoding="utf-8")
        if line_out in txt:
            continue
        if not txt.endswith("\n"):
            txt += "\n"
        mf.write_text(txt + line_out + "\n", encoding="utf-8", newline="\n")
        written.append(str(mf))
    return written


def run_repo_static_gates(wt: Path, mm_root: Path | None = None, apply_mm_entries: list[dict] | None = None) -> list[dict]:
    results = []
    tools = wt / "_tools"
    if (tools / "skill_gap_audit.py").exists():
        results.append({"gate": "skill_gap_audit", **run_cmd([sys.executable, str(tools / "skill_gap_audit.py")], cwd=wt, timeout=180)})
    if (tools / "audit_skill_budget.py").exists():
        results.append({"gate": "audit_skill_budget", **run_cmd([sys.executable, str(tools / "audit_skill_budget.py")], cwd=wt, timeout=180)})
    if (tools / "verify_skill_index.py").exists() and (wt / "00_总目录_所有AI入口.md").exists():
        results.append({"gate": "verify_skill_index_fix",
                        **run_cmd([sys.executable, str(tools / "verify_skill_index.py"), "--fix"], cwd=wt, timeout=180)})
        results.append({"gate": "verify_skill_index_check",
                        **run_cmd([sys.executable, str(tools / "verify_skill_index.py")], cwd=wt, timeout=180)})
    if (tools / "module_classify.py").exists() and (wt / "00_总目录_所有AI入口.md").exists():
        mc_args = [str(tools / "module_classify.py")]
        if mm_root is not None and apply_mm_entries:
            mc_args += ["--mirror", str(mm_root)]
        mc_args.append("--fix")
        results.append({"gate": "module_classify_fix", **run_cmd([sys.executable, *mc_args], cwd=wt, timeout=180)})
        results.append({"gate": "module_classify_check",
                        **run_cmd([sys.executable, str(tools / "module_classify.py"), "--check"], cwd=wt, timeout=180)})
    # P0-3：用量/脱敏链路三文件存在性闸门（只查存在，不查内容；缺一即 rc=1）
    missing_chain = [f for f in ("antigravity_usage_hook.py", "usage_bridge.py", "desensitize_repo.py") if not (tools / f).exists()]
    results.append({"gate": "usage_chain_files_exist", "rc": 1 if missing_chain else 0, "stdout": "",
                    "stderr": ("missing _tools chain files: " + ", ".join(missing_chain)) if missing_chain else ""})
    return results


def stage_and_two_layer(wt: Path) -> dict:
    changed = porcelain_paths(wt)
    bad = [p for p in changed if path_forbidden(p)]
    if bad:
        return {"gate": "stage_paths_guard", "rc": 1, "stderr": f"forbidden paths in worktree: {bad}", "stdout": "", "paths": changed}
    if changed:
        r = git(wt, "add", "--", *changed)
        if r["rc"] != 0:
            return {"gate": "git_add_exact", "rc": r["rc"], "stderr": r["stderr"], "stdout": "", "paths": changed}
    out = {"gate": "two_layer_staged", "rc": 0, "stdout": "", "stderr": "", "paths": changed}
    if (wt / "_tools" / "two_layer_audit.py").exists():
        r2 = run_cmd([sys.executable, str(wt / "_tools" / "two_layer_audit.py"), "--staged"], cwd=wt, timeout=180)
        out.update({"rc": r2["rc"], "stdout": r2["stdout"], "stderr": r2["stderr"]})
    return out


def validate_candidate(args) -> dict:
    state_dir = Path(args.state_dir)
    repo = Path(args.repo).resolve()
    cid = args.candidate_id
    cd = cand_dir(state_dir, cid)
    m = read_json(cd / "manifest.json", {})
    st = load_state(state_dir, cid)
    if st.get("status") not in ("DRAFTED", "PENDING_CONFLICT"):
        return {"candidate_id": cid, "verdict": st.get("status"), "reason": "仅 DRAFTED / PENDING_CONFLICT 可执行独立验收"}

    reasons: list[str] = []
    layers: dict[str, dict] = {}
    patch_bytes = (cd / "changes.patch").read_bytes()
    pchk = sha256_bytes(patch_bytes.replace(b"\r\n", b"\n"))
    if pchk != m.get("patch_checksum"):
        transition(state_dir, cid, "REJECTED", "validation-engine", "patch_checksum 与提交时不一致（包被改动）")
        return {"candidate_id": cid, "verdict": "REJECTED", "reasons": ["checksum mismatch"]}
    # P0-7：按 patch 实际目标复核工具链禁路径（覆盖本守卫上线前已提交的存量候选）
    pf_targets = extract_target_files_from_patch(patch_bytes.decode("utf-8", errors="replace"))
    if pf_targets is None:
        transition(state_dir, cid, "REJECTED", "validation-engine", "patch 目标路径无法可靠解析（fail-closed）")
        return {"candidate_id": cid, "verdict": "REJECTED", "reasons": ["patch unparseable fail-closed"]}
    bad_targets = sorted({f for f in pf_targets if candidate_path_forbidden(f)})
    if bad_targets:
        transition(state_dir, cid, "REJECTED", "validation-engine", f"候选 patch 触碰进化工具链禁路径: {bad_targets}")
        return {"candidate_id": cid, "verdict": "REJECTED", "reasons": ["forbidden toolchain path"], "files": bad_targets}

    # L1 知识真实性 / 证据
    ev_refs = m.get("evidence_refs") or []
    ev_ok = any(str(u).startswith(("http://", "https://")) or (repo / str(u).split("#")[0]).exists() or Path(str(u).split("#")[0]).exists()
                for u in ev_refs)
    has_reasoning = len((m.get("evidence_text") or "") + (m.get("root_cause") or "") + (m.get("summary") or "")) >= 30
    l1_pass = bool(m.get("title")) and (ev_ok or m.get("source_type") == "rescue") and has_reasoning
    layers["L1_evidence_truth"] = {"pass": l1_pass, "evidence_refs": ev_refs}

    # L2 选题与重复/近似重复（4-gram 0.78 保留）
    prob_ok = True
    if m.get("problem_id"):
        prob_ok = (state_dir / "problem_pool" / f"{m['problem_id']}.json").exists()
    # 与库内已有文本 4-gram 相似检查（针对新增正文行，0.78 为既有阈值）
    added_lines = []
    for ln in patch_bytes.decode("utf-8", errors="replace").splitlines():
        if ln.startswith("+") and not ln.startswith("+++"):
            s = ln[1:].strip()
            if len(s) >= 20 and not s.startswith(("name:", "version:", "modules:")):
                added_lines.append(s)
    max_sim, dup_target = 0.0, ""
    if added_lines:
        corpus_files = []
        for f in (m.get("target_files") or []):
            fp = repo / f
            if fp.is_file() and fp.suffix == ".md":
                corpus_files.append(fp.read_text(encoding="utf-8", errors="replace"))
        blob = "\n".join(corpus_files)
        base_ng = ngrams(blob)
        for s in added_lines:
            sim = jaccard(ngrams(s), base_ng)
            # 单行与全文 Jaccard 偏低，同时与既有逐行比对精确包含
            if s in blob:
                sim = 1.0
            if sim > max_sim:
                max_sim, dup_target = sim, s[:60]
    # 知识/规则冲突粗检：同一 problem_id 已有未回滚 DEPLOYED 且 patch 修改同一行段由 git apply 兜底
    conflict_dup = 1.0 if max_sim >= 1.0 else max_sim
    # 2026-12-31 永久入库硬门：凡候选 patch 新建 */SKILL.md，manifest 必填 gh_similar_checked 与 merge_decision（证明重叠 <=50% 无法合并入既有技能）
    patch_txt_decoded = patch_bytes.decode("utf-8", errors="replace")
    creates_new_skill = bool(re.search(r"new file mode \d+\n(?:index [^\n]+\n)?--- /dev/null\n\+\+\+ b/(?:agent|defaults|engineering|media|meta|research|system|writing)/[^/]+/SKILL\.md", patch_txt_decoded))
    new_skill_gate_ok = True
    if creates_new_skill and m.get("source_type") != "rescue":
        gh_chk = str(m.get("gh_similar_checked") or "").strip()
        mg_dec = str(m.get("merge_decision") or "").strip()
        new_skill_gate_ok = bool(gh_chk) and len(mg_dec) >= 10
    l2_pass = prob_ok and conflict_dup < 0.999 and new_skill_gate_ok
    layers["L2_problem_and_dedup"] = {
        "pass": l2_pass,
        "problem_id_exists": prob_ok,
        "verbatim_added_line_dup": conflict_dup,
        "creates_new_skill": creates_new_skill,
        "new_skill_gate_ok": new_skill_gate_ok,
    }

    # 无证据 → NEEDS_EVIDENCE；重复 → REJECTED
    if not l1_pass:
        layers["L3_file_integrity"] = {"pass": False, "skipped": True}
        transition(state_dir, cid, "NEEDS_EVIDENCE", "validation-engine", "证据/来源不足，需补充后重新提交候选")
        vr = {"candidate_id": cid, "verdict": "NEEDS_EVIDENCE", "validator_pid": os.getpid(), "ts": now_iso(),
              "independent_from_generator": True, "layers": layers, "reasons": ["L1 evidence insufficient"]}
        atomic_write_json(cd / "validation_report.json", vr)
        return vr
    if not l2_pass:
        layers["L3_file_integrity"] = {"pass": False, "skipped": True}
        transition(state_dir, cid, "REJECTED", "validation-engine", "与现有内容逐行重复或 problem_id 无效")
        vr = {"candidate_id": cid, "verdict": "REJECTED", "validator_pid": os.getpid(), "ts": now_iso(),
              "independent_from_generator": True, "layers": layers, "reasons": ["L2 duplicate or invalid problem_id"]}
        atomic_write_json(cd / "validation_report.json", vr)
        return vr

    # L3 文件完整性（在 origin/main 最新干净临时 worktree 应用并跑真实门禁）
    git(repo, "fetch", "origin", "main", timeout=90)
    base_ref = "origin/main"
    base_sha_now = git(repo, "rev-parse", base_ref)["stdout"].strip()
    wt = None
    try:
        wt = make_temp_worktree(repo, base_sha_now)
        (wt / ".ll_changes.patch").write_bytes(patch_bytes)
        ap = run_cmd(["git", "apply", "--whitespace=nowarn", str(wt / ".ll_changes.patch")], cwd=wt, timeout=60)
        (wt / ".ll_changes.patch").unlink(missing_ok=True)
        if ap["rc"] != 0:
            layers["L3_file_integrity"] = {"pass": False, "apply_stderr": ap["stderr"][:1000]}
            transition(state_dir, cid, "PENDING_CONFLICT", "validation-engine",
                       "patch 基于过期版本或与当前 origin/main 冲突，保留原始 patch 待审查")
            vr = {"candidate_id": cid, "verdict": "PENDING_CONFLICT", "validator_pid": os.getpid(), "ts": now_iso(),
                  "independent_from_generator": True, "layers": layers, "reasons": ["git apply conflict"], "base_sha": base_sha_now}
            atomic_write_json(cd / "validation_report.json", vr)
            return vr

        gates = run_repo_static_gates(wt)
        # py_compile 检查改动过的 .py
        py_files = [f for f in m.get("target_files", []) if f.endswith(".py") and (wt / f).exists()]
        for pf in py_files:
            pr = run_cmd([sys.executable, "-m", "py_compile", str(wt / pf)], cwd=wt, timeout=60)
            gates.append({"gate": f"py_compile:{pf}", "rc": pr["rc"], "stdout": pr["stdout"], "stderr": pr["stderr"]})
        stg = stage_and_two_layer(wt)
        gates.append(stg)
        l3_pass = all(g["rc"] == 0 for g in gates)
        layers["L3_file_integrity"] = {"pass": l3_pass, "gates": [
            {"gate": g["gate"], "rc": g["rc"], "tail": ((g.get("stderr") or "") + (g.get("stdout") or ""))[-600:]}
            for g in gates]}

        # L4/L5 行为执行有效性与回归安全性：behavior_rule 必须有测试（eval_suite 门禁或 test_command），无测试不得 VALIDATED
        kind = m.get("change_kind", "behavior_rule")
        l4_ok, l5_ok = True, True
        l45_detail: dict = {}
        if kind == "behavior_rule":
            suite_rel = m.get("eval_suite") or ""
            tcmd = m.get("test_command") or ""
            if suite_rel and (wt / suite_rel).is_dir() or (Path(suite_rel).is_dir() if suite_rel else False):
                suite_p = Path(suite_rel) if Path(suite_rel).is_dir() else (wt / suite_rel)
                # 找被修改的技能目录
                skill_dirs = sorted({str((wt / f).parent) for f in m["target_files"] if f.endswith("SKILL.md")})
                if not skill_dirs:
                    l4_ok = False
                    l45_detail["error"] = "eval_suite 指定但未修改任何 SKILL.md"
                else:
                    sk_dir = skill_dirs[0]
                    cand_md = wt / "SKILL.candidate.md"
                    # 候选 SKILL.md 在 wt 中；live 基线需要从 base_sha_now 取一份干净副本
                    clean_root = Path(tempfile.mkdtemp(prefix="wb_ll_live_"))
                    try:
                        for f in m["target_files"]:
                            if f.endswith("SKILL.md"):
                                rel_s = Path(f)
                                outp = clean_root / rel_s
                                outp.parent.mkdir(parents=True, exist_ok=True)
                                show = git(repo, "show", f"{base_sha_now}:{f}")
                                outp.write_text(show["stdout"], encoding="utf-8", newline="\n")
                        # 按原目录结构找 clean 的 SKILL.md
                        first_sk_rel = next(f for f in m["target_files"] if f.endswith("SKILL.md"))
                        clean_sk_dir = clean_root / Path(first_sk_rel).parent
                        model = getattr(args, "model", None) or "deepseek-v4.1-flash-1214"
                        pr_cmd = [sys.executable, str(wt / "_tools" / "eval" / "rsi_eval.py"), "promote",
                                  "--skill-dir", str(clean_sk_dir), "--candidate", str(wt / first_sk_rel),
                                  "--suite", str(suite_p), "--model", model]
                        pr = run_cmd(pr_cmd, cwd=wt, timeout=int(getattr(args, "test_timeout", 900)))
                        l4_ok = (pr["rc"] == 0)
                        l5_ok = (pr["rc"] == 0)
                        l45_detail["rsi_promote"] = {"rc": pr["rc"], "tail": (pr["stdout"] + pr["stderr"])[-2000:]}
                    finally:
                        shutil.rmtree(clean_root, ignore_errors=True)
            elif tcmd:
                # 安全执行仓库内测试脚本（隔离临时 worktree，超时封顶）
                tr = run_cmd(tcmd if isinstance(tcmd, list) else ["bash", "-lc", tcmd] if os.name != "nt" else
                             ["cmd", "/c", tcmd], cwd=wt, timeout=int(getattr(args, "test_timeout", 300)))
                l4_ok = (tr["rc"] == 0)
                l5_ok = (tr["rc"] == 0)
                l45_detail["test_command"] = {"rc": tr["rc"], "tail": (tr["stdout"] + tr["stderr"])[-1500:]}
            else:
                l4_ok = False
                l45_detail["error"] = "behavior_rule 缺少 eval_suite 或 test_command：无测试不允许进入 VALIDATED"
        else:
            if m.get("claims_gain") and kind in ("doc_only", "reference_only"):
                l45_detail["note"] = "doc_only/reference_only 声明了 claims_gain=true，按协议降级为不计跑分增益（规则补全）"
            l45_detail["change_kind"] = kind
            l45_detail["claims_gain_honest"] = (not m.get("claims_gain")) or kind != "doc_only"

        layers["L4_execution_effectiveness"] = {"pass": l4_ok, **l45_detail}
        layers["L5_regression_safety"] = {"pass": l5_ok}

        all_pass = l3_pass and l4_ok and l5_ok
        verdict = "VALIDATED" if all_pass else ("PENDING_CONFLICT" if not l3_pass and any(
            g["gate"] in ("git_add_exact", "stage_paths_guard") and g["rc"] != 0 for g in gates) else "REJECTED")
        # 合规门禁失败（如 AFSS/索引）属于可拒绝，不混淆 Git 冲突
        if not l3_pass:
            verdict = "REJECTED"
        transition(state_dir, cid, verdict, "validation-engine",
                   "L1-L5 独立验收通过" if all_pass else "独立验收未通过（见 validation_report.json）",
                   extra={"validated_files": stg.get("paths", []), "validation_base_sha": base_sha_now})
        # 保存验收后精确文件清单与规范化文件内容快照（integrate 按验收过的文件内容落盘，防测后篡改）
        snap_dir = cd / "validated_snapshot"
        if snap_dir.exists():
            shutil.rmtree(snap_dir)
        saved_paths = []
        for rel in stg.get("paths", []):
            src = wt / rel
            if src.is_file():
                dst = snap_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
                saved_paths.append(rel)
        atomic_write_json(cd / "validated_files.json", {"base_sha": base_sha_now, "files": saved_paths,
                                                        "patch_checksum": sha256_bytes(json.dumps({r: sha256_bytes((snap_dir / r).read_bytes()) for r in saved_paths}, sort_keys=True).encode())})
        vr = {"candidate_id": cid, "verdict": verdict, "validator_pid": os.getpid(), "ts": now_iso(),
              "independent_from_generator": True, "layers": layers,
              "reasons": [] if all_pass else [f"{k} failed" for k in ("L3_file_integrity", "L4_execution_effectiveness", "L5_regression_safety") if not layers[k]["pass"]]}
        atomic_write_json(cd / "validation_report.json", vr)
        return vr
    finally:
        if wt is not None:
            remove_worktree(repo, wt)


# ---------------------------------------------------------------------------
# 6. integrate（唯一写入者 Integration Engine：仅授权机、临时 worktree、正式轮号、单次 FF push）
# ---------------------------------------------------------------------------

def allocate_round_id(repo: Path, state_dir: Path, wt: Path | None = None) -> tuple[str, int]:
    nums: set[int] = set()
    lg = git(repo, "log", "-n", "400", "--format=%s", "origin/main")
    for m in re.finditer(r"\br(\d{3,5})\b", lg["stdout"]):
        nums.add(int(m.group(1)))
    scan_root = wt if wt is not None else repo
    co = Path(scan_root) / "memory" / "co-learn"
    if co.is_dir():
        for dp, _dn, fns in os.walk(co):
            for fn in fns:
                for m in re.finditer(r"\br(\d{3,5})\b", fn):
                    nums.add(int(m.group(1)))
    for st_fp in (Path(state_dir) / "candidates").glob("*/state.json"):
        s = read_json(st_fp, {})
        rid = str(s.get("round_id") or "")
        if rid.startswith("r") and rid[1:].isdigit():
            nums.add(int(rid[1:]))
    for e in ledger_events(state_dir):
        rid = str(e.get("round_id") or "")
        if rid.startswith("r") and rid[1:].isdigit():
            nums.add(int(rid[1:]))
    nxt = (max(nums) if nums else 1635) + 1
    return f"r{nxt}", nxt


def safe_topic(s: str) -> str:
    s = re.sub(r"[\\/:*?\"<>|\s]+", "_", (s or "学习候选").strip())
    return s[:48].strip("_") or "主题"


def integrate_one(args, state_dir: Path, repo: Path, cid: str) -> dict:
    cd = cand_dir(state_dir, cid)
    m = read_json(cd / "manifest.json", {})
    st = load_state(state_dir, cid)
    if st.get("status") in ("DEPLOYED", "PROVEN"):
        return {"candidate_id": cid, "integrated": False, "decision": "ALREADY_DEPLOYED",
                "commit_sha": st.get("deployment_commit_sha"), "status": st.get("status")}
    if st.get("status") not in ("VALIDATED", "APPROVED_TO_MERGE"):
        return {"candidate_id": cid, "integrated": False, "decision": "NOT_VALIDATED", "reason": f"状态 {st.get('status')} 未达 VALIDATED，禁止入库"}

    # 幂等 1：账本已有同 insight_id / run_id / patch_checksum 的 DEPLOYED → 同步状态不重复提交
    for ev in ledger_events(state_dir):
        if ev.get("event") == "deployed" and (ev.get("insight_id") == m.get("insight_id") or
                                              (ev.get("patch_checksum") and ev.get("patch_checksum") == m.get("patch_checksum"))):
            if st.get("status") != "DEPLOYED":
                if st.get("status") in ("VALIDATED", "APPROVED_TO_MERGE"):
                    transition(state_dir, cid, "APPROVED_TO_MERGE", "integration-engine", "同步幂等状态")
                transition(state_dir, cid, "DEPLOYED", "integration-engine", "账本已有部署记录，幂等同步",
                           extra={"round_id": ev.get("round_id"), "deployment_commit_sha": ev.get("commit_sha")})
            return {"candidate_id": cid, "integrated": False, "decision": "ALREADY_DEPLOYED", "commit_sha": ev.get("commit_sha")}

    # 审批门禁：behavior_rule 需要显式 approve-by（策略或人审署名）；doc/bugfix 可经策略自动晋升
    kind = m.get("change_kind", "behavior_rule")
    approver = args.approve_by or ("policy:learning-loop-v2(用户2026-12-28授权低风险自动合并)" if kind != "behavior_rule" else None)
    if not approver:
        return {"candidate_id": cid, "integrated": False, "decision": "BLOCKED_NEEDS_APPROVE_BY",
                "reason": "behavior_rule 入库需 --approve-by（人审或用户预授权策略名），不得冒称人审"}

    # 全局每日入库知识点上限（合并 WB + 豆包，默认每日 ≤3）
    dep_today = [e for e in ledger_events(state_dir)
                 if e.get("event") == "deployed" and str(e.get("ts", ""))[:10] == today_str()]
    dep_insights = {e.get("insight_id") for e in dep_today}
    if not args.ignore_daily_cap and m.get("insight_id") not in dep_insights and len(dep_insights) >= args.daily_deploy_limit:
        return {"candidate_id": cid, "integrated": False, "decision": "SKIPPED_DAILY_DEPLOY_LIMIT",
                "deployed_today": len(dep_insights), "limit": args.daily_deploy_limit, "note": "已达当日主库入库上限，保留 APPROVED_TO_MERGE 队列"}

    if st.get("status") == "VALIDATED":
        transition(state_dir, cid, "APPROVED_TO_MERGE", "integration-engine", f"approve_by={approver}")

    fetch = git(repo, "fetch", "origin", "main", timeout=90)
    if fetch["rc"] != 0:
        return {"candidate_id": cid, "integrated": False, "decision": "FETCH_FAILED", "stderr": fetch["stderr"][-300:]}
    origin_sha = git(repo, "rev-parse", "origin/main")["stdout"].strip()

    # 不确定 push 后的幂等续推：已有同一 base 上的 commit_sha，直接核对/推同一 commit，不新建 commit
    prepared = st.get("prepared_push") or {}
    if prepared.get("commit_sha") and prepared.get("base_sha") == origin_sha:
        remote_now = git(repo, "ls-remote", "origin", "refs/heads/main", timeout=30)["stdout"].split()
        if remote_now and remote_now[0] == prepared["commit_sha"]:
            transition(state_dir, cid, "DEPLOYED", "integration-engine", "ls-remote 核实 commit 已在 origin/main（幂等确认）",
                       extra={"deployment_commit_sha": prepared["commit_sha"], "round_id": prepared.get("round_id")})
            record_deployed(state_dir, cid, m, prepared["commit_sha"], prepared.get("round_id"), reconciled=True)
            mm_synced = sync_module_memory_to_real(state_dir, repo, prepared["commit_sha"], m)
            return {"candidate_id": cid, "integrated": True, "decision": "DEPLOYED", "commit_sha": prepared["commit_sha"], "reconciled": True, "mm_synced": mm_synced}
        if args.push:
            pr = git(repo, "push", "origin", f"{prepared['commit_sha']}:refs/heads/main", timeout=90)
            return finalize_after_push(args, state_dir, repo, cid, m, prepared["commit_sha"], prepared.get("round_id"), pr, origin_sha)

    # 全新应用：临时 worktree（绝不动主 checkout、绝不 pull --rebase 脏树）
    wt = None
    mm_stage_tmp = None
    try:
        wt = make_temp_worktree(repo, origin_sha, prefix="wb_int_wt_")
        snap_root = cd / "validated_snapshot"
        vfiles = read_json(cd / "validated_files.json", {})
        if vfiles.get("files") and snap_root.is_dir():
            for rel in vfiles["files"]:
                if path_forbidden(rel):
                    raise RuntimeError(f"forbidden path in validated snapshot: {rel}")
                dst = wt / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(snap_root / rel, dst)
        else:
            # 兼容未落 snapshot 的旧候选：严格 git apply（冲突进 PENDING_CONFLICT，不自动选边）
            (wt / ".ll_int.patch").write_bytes((cd / "changes.patch").read_bytes())
            ap = run_cmd(["git", "apply", "--whitespace=nowarn", str(wt / ".ll_int.patch")], cwd=wt)
            (wt / ".ll_int.patch").unlink(missing_ok=True)
            if ap["rc"] != 0:
                transition(state_dir, cid, "PENDING_CONFLICT", "integration-engine", f"集成时 git apply 冲突：{ap['stderr'][:300]}")
                return {"candidate_id": cid, "integrated": False, "decision": "PENDING_CONFLICT"}

        # 模块记忆先写「临时 staging 目录」并镜像进临时 worktree；D 盘真身只在 push 远端核实成功后才落盘（dry-run 绝不碰真身）
        mm_real = _data_root() / "module-memory" if os.name == "nt" else None
        if mm_real is not None and not mm_real.is_dir():
            mm_real = None
        mm_gate_root = None
        if m.get("module_memory_entries"):
            mm_stage_tmp = Path(tempfile.mkdtemp(prefix="wb_mm_stage_"))
            entries_by_mod: dict[str, list] = {}
            for e in m["module_memory_entries"]:
                mod = str(e.get("module", ""))
                if mod in MODULE_CODES:
                    entries_by_mod.setdefault(mod, []).append(e)
            for mod, es in entries_by_mod.items():
                dst_mm = mm_stage_tmp / mod / "MEMORY.md"
                dst_mm.parent.mkdir(parents=True, exist_ok=True)
                src_mm = (mm_real / mod / "MEMORY.md") if mm_real else None
                if src_mm and src_mm.exists():
                    shutil.copyfile(src_mm, dst_mm)
                elif (wt / "module-memory" / mod / "MEMORY.md").exists():
                    # 防覆盖（2026-12-31 r1652 事故）：真身目录不可达（如在临时 worktree 里跑脚本）时，
                    # 以 origin/main 基线为准追加，绝不从空文件重建把旧记忆抹掉
                    shutil.copyfile(wt / "module-memory" / mod / "MEMORY.md", dst_mm)
                else:
                    dst_mm.write_text(f"# 模块记忆｜{mod}\n\n## 规则与经验\n", encoding="utf-8", newline="\n")
                apply_module_memory_entries(es, mm_stage_tmp)
            mm_gate_root = mm_stage_tmp

        # 跑验收后一致性门禁（在临时 worktree 内）
        gates = run_repo_static_gates(wt, mm_gate_root, m.get("module_memory_entries"))
        stg = stage_and_two_layer(wt)
        gates.append(stg)
        failed_g = [g for g in gates if g["rc"] != 0]
        if failed_g:
            transition(state_dir, cid, "REJECTED", "integration-engine",
                       "集成前复核门禁失败：" + ",".join(g["gate"] for g in failed_g))
            return {"candidate_id": cid, "integrated": False, "decision": "REJECTED_AT_FINAL_GATE",
                    "failed_gates": [{"gate": g["gate"], "tail": ((g.get("stderr") or "") + (g.get("stdout") or ""))[-400:]} for g in failed_g]}

        # 正式轮号在集成锁内分配
        round_id, _num = allocate_round_id(repo, state_dir, wt)
        side = "doubao" if str(m.get("source_host", "")).startswith("doubao") else "workbuddy"
        co_rel = f"memory/co-learn/{side}/{today_str()}/{today_str()}_{round_id}_{safe_topic(m.get('title'))}.md"
        co_fp = wt / co_rel
        co_fp.parent.mkdir(parents=True, exist_ok=True)
        co_body = m.get("co_learn_body") or f"# {round_id} · {m.get('title')}\n\n{m.get('summary', '')}\n"
        co_full = (f"# {round_id} · {m.get('title')}\n\n"
                   f"- official_round: `{round_id}`（生产临时标识 `{m.get('provisional_round')}` 作废，不入库编号）\n"
                   f"- insight_id: `{m.get('insight_id')}` | run_id: `{m.get('run_id')}` | source_host: `{m.get('source_host')}`\n"
                   f"- base_commit_sha: `{origin_sha}` | patch_checksum: `{m.get('patch_checksum')}`\n"
                   f"- change_kind: `{kind}`（{'含行为规则改动' if kind == 'behavior_rule' else '规则/参考补全，非跑分增益主张'}）\n"
                   f"- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `{approver}`）→ 由 Windows 唯一写入者 DEPLOYED\n\n"
                   f"{co_body}\n")
        co_fp.write_text(co_full, encoding="utf-8", newline="\n")
        # 重新 stage 以纳入 co-learn 新增文件
        stg2 = stage_and_two_layer(wt)
        if stg2["rc"] != 0:
            raise RuntimeError(f"stage after co-learn failed: {stg2['stderr']}")
        staged_files = sorted(set(stg.get("paths", [])) | set(stg2.get("paths", [])) | {co_rel})
        staged_files = [p for p in staged_files if p != "_learning_manifest.json" and not path_forbidden(p)]
        git(wt, "reset", "-q", "--", "_learning_manifest.json") if (wt / "_learning_manifest.json").exists() else None

        # 提交前再次核对 origin/main 未变（远端 CAS 预检）
        git(repo, "fetch", "origin", "main", timeout=90)
        if git(repo, "rev-parse", "origin/main")["stdout"].strip() != origin_sha:
            return {"candidate_id": cid, "integrated": False, "decision": "BASE_MOVED_REQUEUED",
                    "note": "集成期间 origin/main 已前进，候选保留 APPROVED_TO_MERGE 下轮基于新基线重做"}

        msg = f"{round_id} learn: {m.get('title', '')[:70]}\n\nLearning-Checksum: {m.get('patch_checksum')}\nRun-Id: {m.get('run_id')}\nInsight-Id: {m.get('insight_id')}"
        hooks_dir = str(wt / ".githooks") if (wt / ".githooks").is_dir() else str(repo / ".githooks")
        if os.name == "nt":
            hooks_dir = hooks_dir.replace("\\", "/")
        cm = git(wt, "-c", f"core.hooksPath={hooks_dir}", "commit", "-m", msg, timeout=180)
        if cm["rc"] != 0:
            transition(state_dir, cid, "REJECTED", "integration-engine", f"git commit 门禁拦截：{(cm['stderr'] + cm['stdout'])[-400:]}")
            return {"candidate_id": cid, "integrated": False, "decision": "COMMIT_GATE_FAILED", "stderr": (cm["stderr"] + cm["stdout"])[-800:]}
        commit_sha = git(wt, "rev-parse", "HEAD")["stdout"].strip()

        if args.dry_run:
            return {"candidate_id": cid, "integrated": False, "decision": "DRY_RUN_VERIFIED", "commit_sha": commit_sha, "round_id": round_id}

        if args.push:
            transition(state_dir, cid, "APPROVED_TO_MERGE", "integration-engine", "本地提交完成，准备单次 FF push",
                       extra={"prepared_push": {"commit_sha": commit_sha, "base_sha": origin_sha, "round_id": round_id}})
            pr = git(wt, "push", "origin", f"{commit_sha}:refs/heads/main", timeout=90)
            res = finalize_after_push(args, state_dir, repo, cid, m, commit_sha, round_id, pr, origin_sha)
            return res

        # 不 push 时保留本地 integrate 分支备查（不碰 main 引用强移）
        git(repo, "branch", "-f", f"integrate/{cid}", commit_sha)
        transition(state_dir, cid, "APPROVED_TO_MERGE", "integration-engine", "本地验证 commit 已建（未 push），等待推送窗口",
                   extra={"prepared_push": {"commit_sha": commit_sha, "base_sha": origin_sha, "round_id": round_id}})
        return {"candidate_id": cid, "integrated": False, "decision": "LOCAL_COMMIT_READY", "commit_sha": commit_sha, "round_id": round_id}
    except Exception as e:
        return {"candidate_id": cid, "integrated": False, "decision": "ERROR_SAFE_STOP", "error": f"{type(e).__name__}: {e}"}
    finally:
        if wt is not None:
            remove_worktree(repo, wt)
        if mm_stage_tmp is not None:
            shutil.rmtree(mm_stage_tmp, ignore_errors=True)


def record_deployed(state_dir: Path, cid: str, m: dict, commit_sha: str, round_id: str, reconciled: bool = False) -> None:
    append_jsonl(Path(state_dir) / "ledger.jsonl", {
        "ts": now_iso(), "event": "deployed", "candidate_id": cid, "insight_id": m.get("insight_id"),
        "run_id": m.get("run_id"), "problem_id": m.get("problem_id"), "round_id": round_id,
        "commit_sha": commit_sha, "patch_checksum": m.get("patch_checksum"), "source_host": m.get("source_host"),
        "reconciled": reconciled,
    })


def sync_module_memory_to_real(state_dir: Path, repo: Path, commit_sha: str, m: dict) -> list[str]:
    """远端 origin/main 核实含 commit_sha 后，把该 commit 中验收过的模块记忆落回 D 盘真身（先留档备份、幂等覆盖）。"""
    if os.name != "nt" or not m.get("module_memory_entries"):
        return []
    mm_real = _data_root() / "module-memory"
    if not mm_real.is_dir():
        return []
    mods = sorted({str(e.get("module", "")).strip() for e in m["module_memory_entries"] if e.get("module") in MODULE_CODES})
    synced = []
    for mod in mods:
        rel = f"module-memory/{mod}/MEMORY.md"
        show = run_cmd(["git", "-C", str(repo), "show", f"{commit_sha}:{rel}"], timeout=60)
        if show["rc"] != 0 or not show["stdout"].strip():
            continue
        real_fp = mm_real / mod / "MEMORY.md"
        bak = Path(state_dir) / "backups" / f"mm_after_{commit_sha[:12]}" / mod
        bak.mkdir(parents=True, exist_ok=True)
        if real_fp.exists() and not (bak / "MEMORY.md").exists():
            shutil.copyfile(real_fp, bak / "MEMORY.md")
        new_txt = show["stdout"].replace("\r\n", "\n")
        cur_txt = real_fp.read_text(encoding="utf-8").replace("\r\n", "\n") if real_fp.exists() else ""
        if new_txt != cur_txt:
            real_fp.write_text(new_txt, encoding="utf-8", newline="\n")
        synced.append(str(real_fp))
    return synced


def finalize_after_push(args, state_dir: Path, repo: Path, cid: str, m: dict,
                        commit_sha: str, round_id: str, pr: dict, origin_sha: str) -> dict:
    # 远端核实（覆盖「push 成功但响应丢失/超时」：以远端 SHA 为唯一事实）
    ls = git(repo, "ls-remote", "origin", "refs/heads/main", timeout=30)
    remote_sha = ls["stdout"].split()[0] if ls["rc"] == 0 and ls["stdout"].split() else ""
    if remote_sha == commit_sha:
        transition(state_dir, cid, "DEPLOYED", "integration-engine",
                   "push 成功并经远端 SHA 核实" if pr["rc"] == 0 else "push 返回非零/超时，但 ls-remote 核实 commit 已落 origin/main",
                   extra={"round_id": round_id, "deployment_commit_sha": commit_sha, "merge_status": "merged", "patch_checksum": m.get("patch_checksum")})
        record_deployed(state_dir, cid, m, commit_sha, round_id, reconciled=(pr["rc"] != 0))
        mm_synced = sync_module_memory_to_real(state_dir, repo, commit_sha, m)
        # 先 fetch 更新 origin/main 跟踪引用；仅当主 checkout 干净且当前分支确为 main 才 FF 对齐
        git(repo, "fetch", "origin", "main", timeout=60)
        cur_branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")["stdout"].strip()
        main_repo_clean = not porcelain_paths(repo)
        if main_repo_clean and cur_branch == "main":
            ff = git(repo, "merge", "--ff-only", "origin/main", timeout=60)
            ff_note = "ff_ok" if ff["rc"] == 0 else f"ff_skipped:{ff['stderr'][:120]}"
        elif cur_branch != "main":
            ff_note = f"not_on_main_branch({cur_branch})_skipped_ff"
        else:
            ff_note = "local_worktree_dirty_skipped_ff"
        return {"candidate_id": cid, "integrated": True, "decision": "DEPLOYED", "commit_sha": commit_sha,
                "round_id": round_id, "reconciled": pr["rc"] != 0, "local_ff": ff_note, "mm_synced": mm_synced}
    # 未推上：遵守 rules/06 push 一败即弃（不当场重试），保留 commit_sha 供下一调度周期幂等续推
    transition(state_dir, cid, "APPROVED_TO_MERGE", "integration-engine",
               f"push 未落远端（rc={pr['rc']}，遵守 push 一败即弃不当场重试）；commit_sha 已保留待下周期核对/续推",
               extra={"prepared_push": {"commit_sha": commit_sha, "base_sha": origin_sha, "round_id": round_id}})
    return {"candidate_id": cid, "integrated": False, "decision": "PUSH_DEFERRED_IDEMPOTENT",
            "commit_sha": commit_sha, "push_rc": pr["rc"], "push_stderr": pr["stderr"][-300:], "remote_main_now": remote_sha}


def cmd_integrate(args) -> dict:
    state_dir = Path(args.state_dir)
    repo = Path(args.repo).resolve()
    ensure_dirs(state_dir)
    wf = read_json(writer_file(state_dir), {})
    cur_host = socket.gethostname()
    if not wf.get("authorized_host"):
        return {"decision": "REFUSED_WRITER_NOT_INITIALIZED", "reason": "须先在本机运行 init-writer 明确指定唯一写入机"}
    if wf.get("authorized_host") != cur_host and not args.allow_nonlocal_writer_for_test:
        return {"decision": "REFUSED_NOT_AUTHORIZED_WRITER", "current_host": cur_host, "authorized_host": wf.get("authorized_host")}

    # 拉取远端候选分支（豆包 learn/cloud-*）进入候选队列（不自动合并到本地 main）
    ingested = []
    branch_tips = {}
    if args.ingest_remote_branches:
        ls = git(repo, "ls-remote", "--heads", "origin", "learn/cloud-*", timeout=60)
        for ln in ls["stdout"].splitlines():
            if "refs/heads/learn/cloud-" in ln and ln.split():
                branch_tips[ln.split()[-1].replace("refs/heads/", "")] = ln.split()[0]
        for br in sorted(branch_tips):
            tip_sha = branch_tips[br]
            already = any(
                (lambda m, st: m.get("source_branch") == br and m.get("source_branch_tip") == tip_sha
                               and st.get("status") not in ("REJECTED", "ROLLED_BACK", "PENDING_CONFLICT"))(
                    read_json(cd / "manifest.json", {}), load_state(state_dir, cd.name))
                for cd in (state_dir / "candidates").iterdir() if cd.is_dir())
            if not already:
                r = ingest_branch(state_dir, repo, br)
                ingested.append({"branch": br, "tip": tip_sha,
                                 "result": {k: r.get(k) for k in ("accepted", "decision", "candidate_id")}})

    # 可选：对待验收的 DRAFTED 候选逐个启动「独立子进程」跑 validate（Validation Engine 与生成者进程隔离）
    validated_now = []
    if getattr(args, "validate_pending", False):
        draft_cids = sorted(cd.name for cd in (state_dir / "candidates").iterdir()
                            if cd.is_dir() and load_state(state_dir, cd.name).get("status") in ("DRAFTED",))
        for dcid in draft_cids:
            vr_cmd = [sys.executable, str(Path(__file__).resolve()), "--state-dir", str(state_dir),
                      "--repo", str(repo), "validate", "--candidate-id", dcid]
            vr = run_cmd(vr_cmd, timeout=1800)
            try:
                vobj = json.loads(vr["stdout"])
            except Exception:
                vobj = {"verdict": "ERROR_PARSE", "rc": vr["rc"], "tail": (vr["stderr"] + vr["stdout"])[-400:]}
            validated_now.append({"candidate_id": dcid, "verdict": vobj.get("verdict")})

    with OSFileLock(state_dir / "locks" / "integration.lock", timeout=float(args.lock_timeout)):
        cids = [args.candidate_id] if args.candidate_id else sorted(
            cd.name for cd in (state_dir / "candidates").iterdir()
            if cd.is_dir() and load_state(state_dir, cd.name).get("status") in ("VALIDATED", "APPROVED_TO_MERGE"))
        results = [integrate_one(args, state_dir, repo, c) for c in cids]
        return {"authorized_host": wf.get("authorized_host"), "ingested_branches": ingested,
                "validated_pending": validated_now, "results": results}


# ---------------------------------------------------------------------------
# 7. 实际任务追踪（PROVEN 门槛：≥3 个不同 task_id 正向且无回归）与复核标记
# ---------------------------------------------------------------------------

USAGE_OUTCOMES = ("positive", "negative", "neutral", "regression", "unknown")
BOUND_OUTCOMES = ("positive", "regression")


def utc_now_iso() -> str:
    """UTC 时间戳（秒精度，Z 后缀），用于 usage_ledger.jsonl 的 recorded_at。"""
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _norm_sha(v) -> str:
    return str(v).strip().lower() if v is not None else ""


def _norm_round_id(v) -> str:
    return str(v).strip() if v is not None else ""


def _effective_min_proven_tasks(v) -> int:
    """PROVEN 门槛硬下限 3（API/CLI/trace 共用，小于 3 一律 clamp 为 3）。"""
    try:
        n = int(v)
    except Exception:
        n = 3
    return max(3, n)


def _sha_prefix_match(provided, expected) -> bool:
    """完整 sha 或 >=7 位前缀唯一匹配（去空白、小写；expected 为候选 state 的部署 sha）。"""
    p, e = _norm_sha(provided), _norm_sha(expected)
    if not p or not e:
        return False
    if p == e:
        return True
    if len(p) >= 7 and len(p) < len(e) and e.startswith(p):
        return True
    if len(e) >= 7 and len(e) < len(p) and p.startswith(e):
        return True
    return False


def _parse_tokens_metric(v):
    """tokens 必须为非负有限整数（bool/float/NaN/负值/非法字符串均拒绝）。"""
    if v is None:
        return None, None
    if isinstance(v, bool):
        return None, "tokens 必须为非负有限整数"
    if isinstance(v, int):
        if v < 0:
            return None, "tokens 必须为非负有限整数"
        return v, None
    if isinstance(v, str):
        s = v.strip()
        if not re.fullmatch(r"[+-]?\d+", s):
            return None, "tokens 必须为非负有限整数"
        n = int(s)
        if n < 0:
            return None, "tokens 必须为非负有限整数"
        return n, None
    return None, "tokens 必须为非负有限整数"


def _parse_wall_clock_metric(v):
    """wall_clock_sec 必须为非负有限数（NaN/Inf/负值/非法字符串均拒绝）。"""
    if v is None:
        return None, None
    if isinstance(v, bool):
        return None, "wall_clock_sec 必须为非负有限数"
    if isinstance(v, (int, float)):
        f = float(v)
        if not math.isfinite(f) or f < 0:
            return None, "wall_clock_sec 必须为非负有限数"
        return f, None
    if isinstance(v, str):
        try:
            f = float(v.strip())
        except Exception:
            return None, "wall_clock_sec 必须为非负有限数"
        if not math.isfinite(f) or f < 0:
            return None, "wall_clock_sec 必须为非负有限数"
        return f, None
    return None, "wall_clock_sec 必须为非负有限数"


def _validate_bool_metric(v, name: str):
    if v is None or isinstance(v, bool):
        return v, None
    return None, f"{name} 必须为 bool 或 None"


def _cli_bool_opt(v):
    if v is None:
        return None
    s = str(v).strip().lower()
    if s in ("1", "true", "yes", "y"):
        return True
    if s in ("0", "false", "no", "n"):
        return False
    return v  # 非法字符串原样传入 track_usage，由 REJECTED_INVALID_METRIC 拒绝


def _usage_binding(state: dict, commit_sha, deployment_id) -> dict:
    """版本绑定校验（positive 与 regression 共用；fail-closed）。"""
    exp_sha = _norm_sha(state.get("deployment_commit_sha"))
    exp_rid = _norm_round_id(state.get("round_id"))
    got_sha = _norm_sha(commit_sha)
    got_rid = _norm_round_id(deployment_id)
    state_has_binding = bool(exp_sha or exp_rid)
    commit_match = _sha_prefix_match(got_sha, exp_sha) if (got_sha and exp_sha) else None
    deployment_match = (got_rid == exp_rid) if (got_rid and exp_rid) else None
    errors = []
    if exp_sha:
        if not got_sha:
            errors.append("REJECTED_MISSING_COMMIT_SHA")
        elif not commit_match:
            errors.append("REJECTED_COMMIT_MISMATCH")
    elif got_sha and exp_rid:
        errors.append("REJECTED_STATE_MISSING_COMMIT_SHA")
    if exp_rid:
        if not got_rid:
            errors.append("REJECTED_MISSING_DEPLOYMENT_ID")
        elif not deployment_match:
            errors.append("REJECTED_DEPLOYMENT_MISMATCH")
    elif got_rid and exp_sha:
        errors.append("REJECTED_STATE_MISSING_ROUND_ID")
    return {
        "state_deployment_commit_sha": exp_sha or None,
        "state_round_id": exp_rid or None,
        "provided_commit_sha": got_sha or None,
        "provided_deployment_id": got_rid or None,
        "commit_match": commit_match,
        "deployment_match": deployment_match,
        "state_has_binding": state_has_binding,
        "ok": not errors,
        "errors": errors,
        "legacy_unbound": not state_has_binding,
    }


def _binding_status(binding: dict, outcome: str) -> str:
    if binding.get("ok"):
        return "unbound_legacy" if binding.get("legacy_unbound") else "matched"
    return "rejected" if outcome in BOUND_OUTCOMES else "mismatch_recorded_only"


def _row_is_legacy_unbound(row: dict) -> bool:
    """旧格式 task_results 行：缺 commit_sha 且缺 deployment_id，且无 binding/rejected 标记。"""
    if not isinstance(row, dict):
        return False
    if row.get("commit_sha") not in (None, ""):
        return False
    if row.get("deployment_id") not in (None, ""):
        return False
    for k in ("binding", "binding_status", "binding_ok"):
        if k in row:
            return False
    if row.get("rejected") is True or row.get("decision") in ("REJECTED_BINDING", "REJECTED_EVENT_CONFLICT"):
        return False
    return True


def _row_is_legacy(row: dict) -> bool:
    """P0-4：legacy/grandfather 行判定（显式置位、binding_status 标记或旧格式无绑定）。

    此类行可在报表单独列出（注明「不计入 PROVEN」），但不得计入 PROVEN 所需
    ≥3 个不同真实 task_id 正向；regression/usage 统计仍按 _row_matches_deployment 旧语义。
    """
    if not isinstance(row, dict):
        return False
    return (row.get("legacy_grandfathered") is True
            or row.get("binding_status") == "legacy_grandfathered"
            or _row_is_legacy_unbound(row))


def _row_matches_deployment(state: dict, row: dict, outcome: str | None = None) -> bool:
    """共享谓词：任务结果是否属于当前部署有效证据（门禁/计数/trace 唯一规则）。

    - 显式拒绝/冲突/绑定不一致 → False（显式冲突绑定仍排除）；
    - 旧格式行（缺 commit_sha 且缺 deployment_id 且无 binding/rejected 标记）→ grandfather 视作当前部署有效；
    - legacy 无绑定 state → 沿用旧语义全部视为有效。

    注意（P0-4）：PROVEN 正向计数经 _valid_positive_task_ids 额外排除 legacy/grandfather 行；
    本谓词的 legacy 容忍仅保留给 regression/usage 统计与 trace 展示，不作为 PROVEN 正向证据。
    """
    if not isinstance(row, dict):
        return False
    if outcome is not None and row.get("outcome") != outcome:
        return False
    if row.get("rejected") is True or row.get("binding_ok") is False:
        return False
    if row.get("decision") in ("REJECTED_BINDING", "REJECTED_EVENT_CONFLICT"):
        return False
    exp_sha = _norm_sha(state.get("deployment_commit_sha"))
    exp_rid = _norm_round_id(state.get("round_id"))
    if not exp_sha and not exp_rid:
        return True
    if row.get("legacy_grandfathered") is True or row.get("binding_status") == "legacy_grandfathered":
        return True
    if _row_is_legacy_unbound(row):
        return True
    got_sha = _norm_sha(row.get("commit_sha"))
    got_rid = _norm_round_id(row.get("deployment_id"))
    if exp_sha and not _sha_prefix_match(got_sha, exp_sha):
        return False
    if exp_rid and got_rid != exp_rid:
        return False
    return True


def _valid_positive_task_ids(state: dict, task_results: list) -> set:
    """PROVEN 计入的正向 task_id：legacy/grandfather 行一律排除（P0-4），只认真实绑定行。"""
    return {t["task_id"] for t in (task_results or [])
            if t.get("task_id") and not _row_is_legacy(t)
            and _row_matches_deployment(state, t, "positive")}


def _valid_regression_count(state: dict, task_results: list) -> int:
    return sum(1 for t in (task_results or [])
               if t.get("task_id") and _row_matches_deployment(state, t, "regression"))


def _real_usage_task_ids(state: dict, task_results: list) -> set:
    """真实 usage 的 task_id（排除 unknown-only 与显式冲突/无效绑定行；共享谓词）。"""
    return {t.get("task_id") for t in (task_results or [])
            if t.get("task_id") and t.get("outcome") != "unknown"
            and _row_matches_deployment(state, t)}


def _usage_counts(state: dict) -> dict:
    tr = state.get("task_results") or []
    return {
        "usage_count": len(_real_usage_task_ids(state, tr)),
        "positive_effect_count": len(_valid_positive_task_ids(state, tr)),
        "regression_count": _valid_regression_count(state, tr),
        "count_basis": "recomputed(_valid_positive_task_ids, legacy excluded)",
    }


def _entry_key(x: dict) -> tuple:
    if not isinstance(x, dict):
        return ("invalid", repr(x))
    eid = x.get("event_id")
    if eid:
        return ("event_id", str(eid))
    return ("row", str(x.get("task_id") or ""), str(x.get("outcome") or ""),
            str(x.get("recorded_at") or x.get("ts") or ""),
            _norm_sha(x.get("commit_sha")), _norm_round_id(x.get("deployment_id")))


def _entry_from_ledger(row: dict) -> dict:
    entry = {
        "task_id": row.get("task_id"), "outcome": row.get("outcome"),
        "ts": row.get("ts") or row.get("recorded_at"), "note": row.get("note", ""),
        "event_id": row.get("event_id"), "commit_sha": row.get("commit_sha"),
        "deployment_id": row.get("deployment_id"), "skill_version": row.get("skill_version"),
        "model_version": row.get("model_version"), "tokens": row.get("tokens"),
        "wall_clock_sec": row.get("wall_clock_sec"), "human_intervention": row.get("human_intervention"),
        "rework": row.get("rework"), "evidence_ref": row.get("evidence_ref"),
        "binding_ok": row.get("binding_ok"), "binding_status": row.get("binding_status"),
        "binding": row.get("binding"), "recorded_at": row.get("recorded_at"),
    }
    if row.get("legacy_grandfathered") is True or row.get("binding_status") == "legacy_grandfathered":
        entry["legacy_grandfathered"] = True
    return entry


def _reconcile_usage_state_ledger(state_dir: Path, cid: str, st: dict) -> tuple[dict, bool, bool]:
    """同锁内修复 usage_ledger 与 state.task_results 的崩溃缺口。

    - ledger 已有 recorded 事件但 state 缺 → 幂等补写 state 并恢复状态机；
    - state 已有事件但 ledger 缺（旧实现残留/legacy 行）→ 在去重返回前补写 ledger。
    """
    state_dir = Path(state_dir)
    sp = cand_dir(state_dir, cid) / "state.json"
    ulp = state_dir / "usage_ledger.jsonl"
    repaired_state, repaired_ledger = False, False
    ledger_rows = read_jsonl(ulp)
    cid_recorded = [e for e in ledger_rows if e.get("candidate_id") == cid and e.get("recorded") is True]
    entries = list(st.get("task_results") or [])
    known_keys = {_entry_key(t) for t in entries}
    pending = []
    for row in cid_recorded:
        k = _entry_key(row)
        if k not in known_keys:
            known_keys.add(k)
            pending.append(row)
    if pending:
        for row in pending:
            entries.append(_entry_from_ledger(row))
        st = dict(st)
        st["task_results"] = entries
        pos_ids = _valid_positive_task_ids(st, entries)
        reg_count = _valid_regression_count(st, entries)
        st["usage_count"] = len(_real_usage_task_ids(st, entries))
        st["positive_effect_count"] = len(pos_ids)
        st["regression_count"] = reg_count
        current_status = st.get("status")
        desired = current_status
        review_needed = False
        for row in pending:
            dec = row.get("decision")
            sa = row.get("status_after")
            if (dec == "PROVEN" or sa == "PROVEN") and desired == "DEPLOYED" and len(pos_ids) >= 3 and reg_count == 0:
                desired = "PROVEN"
            elif (dec == "ROLLED_BACK_TO_DEPLOYED" or (sa == "DEPLOYED" and dec not in ("RECORDED", None))) and desired == "PROVEN":
                desired = "DEPLOYED"
                review_needed = True
        if desired != current_status:
            extra = {k: st.get(k) for k in ("usage_count", "positive_effect_count", "regression_count", "task_results")}
            if review_needed:
                extra["review_flag"] = True
                extra["review_reason"] = "PROVEN 知识在实际任务中出现回归，待复核/回滚"
            st = transition(state_dir, cid, desired, "usage-reconciler",
                            "从 usage_ledger 幂等补写崩溃前已落账的 usage 事件", extra=extra)
        else:
            atomic_write_json(sp, st)
        repaired_state = True
    ledger_rows2 = read_jsonl(ulp)
    cid_recorded2 = [e for e in ledger_rows2 if e.get("candidate_id") == cid and e.get("recorded") is True]
    ledger_keys = {_entry_key(e) for e in cid_recorded2}
    for t in list(st.get("task_results") or []):
        if not t.get("task_id") or _entry_key(t) in ledger_keys:
            continue
        is_legacy = _row_is_legacy_unbound(t) or t.get("legacy_grandfathered") is True
        row = {
            "recorded_at": t.get("recorded_at") or t.get("ts") or utc_now_iso(),
            "ts": t.get("ts") or t.get("recorded_at") or now_iso(),
            "event_type": "usage",
            "decision": "BACKFILLED_LEGACY" if is_legacy else "BACKFILLED_FROM_STATE",
            "recorded": True, "candidate_id": cid, "insight_id": st.get("insight_id"),
            "task_id": t.get("task_id"), "outcome": t.get("outcome"), "note": t.get("note", ""),
            "event_id": t.get("event_id"), "commit_sha": t.get("commit_sha"),
            "deployment_id": t.get("deployment_id"), "skill_version": t.get("skill_version"),
            "model_version": t.get("model_version"), "tokens": t.get("tokens"),
            "wall_clock_sec": t.get("wall_clock_sec"),
            "human_intervention": t.get("human_intervention"), "rework": t.get("rework"),
            "evidence_ref": t.get("evidence_ref"), "binding": t.get("binding"),
            "binding_ok": t.get("binding_ok", True if is_legacy else None),
            "binding_status": t.get("binding_status") or ("legacy_grandfathered" if is_legacy else "backfilled"),
            "status_before": st.get("status"), "status_after": st.get("status"),
            "usage_count": st.get("usage_count"), "positive_effect_count": st.get("positive_effect_count"),
            "regression_count": st.get("regression_count"),
        }
        if is_legacy:
            row["legacy_grandfathered"] = True
        append_jsonl(ulp, row)
        ledger_keys.add(_entry_key(row))
        repaired_ledger = True
    # SF-7：存量存储计数≠新规则重算 → 只报告一行，不写状态文件（降级由用户裁定）
    stored_pos = int(st.get("positive_effect_count", 0) or 0)
    recount_pos = len(_valid_positive_task_ids(st, list(st.get("task_results") or [])))
    if stored_pos != recount_pos:
        print(f"[legacy_recount_mismatch] {cid}: state.json 存储 positive_effect_count={stored_pos}"
              f" ≠ 新规则重算={recount_pos}（只报告不写状态，降级由用户裁定）")
    return st, repaired_state, repaired_ledger


def track_usage(state_dir: Path, insight_id: str, task_id: str, outcome: str, note: str = "",
                min_proven_tasks: int = 3, commit_sha: str | None = None, deployment_id: str | None = None,
                skill_version: str | None = None, model_version: str | None = None,
                tokens: int | None = None, wall_clock_sec: float | None = None,
                human_intervention: bool | None = None, rework: bool | None = None,
                evidence_ref: str | None = None, event_id: str | None = None) -> dict:
    """记录实际任务使用事件（兼容旧 6 位置参数调用）。

    新字段（可选）：commit_sha、deployment_id、skill_version、model_version、tokens、wall_clock_sec、
    human_intervention、rework、evidence_ref、event_id。
    - outcome=unknown 仅记事件（写 usage_ledger），不计 positive_effect_count、不计 usage_count/staleness、
      不参与 distinct positive task_id、不触发 PROVEN。
    - positive 与 regression 计入前必须通过版本绑定：commit_sha 与 state.deployment_commit_sha 一致
      （去空白小写，完整 sha 或 >=7 前缀），deployment_id 等于 state.round_id；已有绑定字段的候选缺失/
      不匹配即 fail-closed 返回 REJECTED_BINDING（usage_ledger 记录拒因，state 不变；regression 不降级）。
    - event_id 幂等仅限同 payload（candidate/task_id/outcome 一致）返回 DUPLICATE；同 event_id 不同 payload →
      REJECTED_EVENT_CONFLICT（ok False 不改 state）。positive 按同 task_id 去重；negative/neutral/regression/
      unknown 不被 task_id 去重吞掉（同 task regression 必须落账并触发回退）。
    - min_proven_tasks 硬下限 3（<3 自动 clamp）。
    - 崩溃一致性：同锁内 ledger-first（先追加 usage_ledger.jsonl）再原子写 state；重试自动双向补写收敛。
    """
    state_dir = Path(state_dir)
    min_proven_tasks = _effective_min_proven_tasks(min_proven_tasks)
    if outcome not in USAGE_OUTCOMES:
        return {"ok": False, "duplicate": False, "decision": "REJECTED_INVALID_OUTCOME",
                "error_code": "INVALID_OUTCOME", "error": f"不支持的 outcome: {outcome}（允许 {list(USAGE_OUTCOMES)}）"}
    task_id = str(task_id).strip() if task_id is not None else ""
    if not task_id:
        return {"ok": False, "duplicate": False, "decision": "REJECTED_INVALID_TASK_ID",
                "error_code": "INVALID_TASK_ID", "error": "task_id 不能为空"}
    event_id = str(event_id).strip() if event_id is not None else None
    if event_id == "":
        event_id = None
    tokens_v, err = _parse_tokens_metric(tokens)
    if err:
        return {"ok": False, "duplicate": False, "decision": "REJECTED_INVALID_METRIC",
                "error_code": "INVALID_METRIC", "error": err, "field": "tokens"}
    wall_v, err = _parse_wall_clock_metric(wall_clock_sec)
    if err:
        return {"ok": False, "duplicate": False, "decision": "REJECTED_INVALID_METRIC",
                "error_code": "INVALID_METRIC", "error": err, "field": "wall_clock_sec"}
    human_v, err = _validate_bool_metric(human_intervention, "human_intervention")
    if err:
        return {"ok": False, "duplicate": False, "decision": "REJECTED_INVALID_METRIC",
                "error_code": "INVALID_METRIC", "error": err, "field": "human_intervention"}
    rework_v, err = _validate_bool_metric(rework, "rework")
    if err:
        return {"ok": False, "duplicate": False, "decision": "REJECTED_INVALID_METRIC",
                "error_code": "INVALID_METRIC", "error": err, "field": "rework"}
    usage_ledger_path = state_dir / "usage_ledger.jsonl"
    with OSFileLock(state_dir / "locks" / "usage.lock", timeout=30.0):
        matches = []
        croot = state_dir / "candidates"
        if croot.is_dir():
            for cd in croot.iterdir():
                if not cd.is_dir():
                    continue
                m = read_json(cd / "manifest.json", {})
                if m.get("insight_id") == insight_id:
                    matches.append((cd.name, m))
        if not matches:
            return {"ok": False, "duplicate": False, "decision": "REJECTED_UNKNOWN_INSIGHT",
                    "error_code": "UNKNOWN_INSIGHT", "error": f"insight_id 不存在: {insight_id}"}
        if len(matches) > 1:
            return {"ok": False, "duplicate": False, "decision": "REJECTED_AMBIGUOUS_INSIGHT",
                    "error_code": "AMBIGUOUS_INSIGHT",
                    "error": f"insight_id 匹配多个候选（{len(matches)}），拒绝任取其一: {[x[0] for x in matches]}",
                    "candidate_ids": [x[0] for x in matches], "wrote_state": False, "wrote_ledger": False}
        cid, m = matches[0]
        st = load_state(state_dir, cid)
        if st.get("status") not in ("DEPLOYED", "PROVEN"):
            return {"ok": False, "duplicate": False, "decision": "REJECTED_NOT_DEPLOYED",
                    "error_code": "NOT_DEPLOYED",
                    "error": f"仅 DEPLOYED/PROVEN 可记录实际任务效果（当前 {st.get('status')}）"}
        st, repaired_state, repaired_ledger = _reconcile_usage_state_ledger(state_dir, cid, st)
        recorded_rows = [e for e in read_jsonl(usage_ledger_path)
                         if e.get("candidate_id") == cid and e.get("recorded") is True]
        all_rows = [*list(st.get("task_results") or []), *recorded_rows]
        counts = _usage_counts(st)
        event_seen = {}
        for row in all_rows:
            eid = row.get("event_id")
            if eid:
                event_seen[str(eid)] = {"task_id": str(row.get("task_id") or ""),
                                        "outcome": row.get("outcome")}
        if event_id and event_id in event_seen:
            prev = event_seen[event_id]
            if prev["task_id"] == task_id and prev["outcome"] == outcome:
                return {"ok": True, "duplicate": True, "decision": "DUPLICATE", "duplicate_reason": "event_id",
                        "candidate_id": cid, "task_id": task_id, "event_id": event_id,
                        "outcome": outcome, "status": st.get("status"), **counts,
                        "wrote_state": repaired_state, "wrote_ledger": repaired_ledger,
                        "reconciled": repaired_state or repaired_ledger}
            return {"ok": False, "duplicate": False, "decision": "REJECTED_EVENT_CONFLICT",
                    "error_code": "EVENT_CONFLICT",
                    "error": (f"event_id {event_id} 已存在但 payload 不一致："
                              f"已记录(task_id={prev['task_id']}, outcome={prev['outcome']})，"
                              f"本次(task_id={task_id}, outcome={outcome})"),
                    "candidate_id": cid, "status": st.get("status"),
                    "existing": prev, "incoming": {"task_id": task_id, "outcome": outcome},
                    **counts, "wrote_state": repaired_state, "wrote_ledger": repaired_ledger}
        if outcome == "positive":
            existing_positive_tasks = {str(row.get("task_id")) for row in all_rows
                                       if row.get("outcome") == "positive" and row.get("task_id")}
            if task_id in existing_positive_tasks:
                return {"ok": True, "duplicate": True, "decision": "DUPLICATE", "duplicate_reason": "task_id",
                        "candidate_id": cid, "task_id": task_id, "event_id": event_id,
                        "outcome": outcome, "status": st.get("status"), **counts,
                        "wrote_state": repaired_state, "wrote_ledger": repaired_ledger,
                        "reconciled": repaired_state or repaired_ledger}
        binding = _usage_binding(st, commit_sha, deployment_id)
        bstatus = _binding_status(binding, outcome)
        ts_local, recorded_at = now_iso(), utc_now_iso()
        if outcome in BOUND_OUTCOMES and not binding["ok"]:
            error_code = binding["errors"][0]
            rej = {
                "recorded_at": recorded_at, "ts": ts_local, "event_type": "usage",
                "decision": "REJECTED_BINDING", "recorded": False, "rejected": True,
                "candidate_id": cid, "insight_id": insight_id,
                "task_id": task_id, "outcome": outcome, "note": note, "event_id": event_id,
                "commit_sha": commit_sha, "deployment_id": deployment_id,
                "skill_version": skill_version, "model_version": model_version,
                "tokens": tokens_v, "wall_clock_sec": wall_v,
                "human_intervention": human_v, "rework": rework_v, "evidence_ref": evidence_ref,
                "binding": binding, "binding_ok": False, "binding_status": bstatus,
                "error_code": error_code, "error_codes": list(binding["errors"]),
                "reason": f"{outcome} 绑定校验失败（fail-closed 拒绝计入/回退）",
                "status": st.get("status"), **counts,
            }
            append_jsonl(usage_ledger_path, rej)
            return {"ok": False, "duplicate": False, "decision": "REJECTED_BINDING",
                    "error_code": error_code, "error_codes": list(binding["errors"]),
                    "error": f"绑定校验失败（fail-closed）：{', '.join(binding['errors'])}",
                    "candidate_id": cid, "status": st.get("status"), **counts,
                    "binding": binding, "binding_status": bstatus, "ledger_recorded": True,
                    "wrote_state": repaired_state, "wrote_ledger": True}
        status_before = st.get("status")
        entry = {
            "task_id": task_id, "outcome": outcome, "ts": ts_local, "note": note,
            "event_id": event_id, "commit_sha": commit_sha, "deployment_id": deployment_id,
            "skill_version": skill_version, "model_version": model_version,
            "tokens": tokens_v, "wall_clock_sec": wall_v,
            "human_intervention": human_v, "rework": rework_v, "evidence_ref": evidence_ref,
            "binding_ok": binding["ok"], "binding_status": bstatus, "binding": binding,
            "recorded_at": recorded_at,
        }
        # SF-7：追加新事件前，存量存储计数 vs 既有行重算（legacy 排除）→ 不一致只报告
        stored_pos_before = int(st.get("positive_effect_count", 0) or 0)
        recount_existing = len(_valid_positive_task_ids(st, list(st.get("task_results") or [])))
        legacy_mismatch = stored_pos_before != recount_existing
        if legacy_mismatch:
            print(f"[legacy_recount_mismatch] {cid}: state.json 存储 positive_effect_count={stored_pos_before}"
                  f" ≠ 既有行重算={recount_existing}（只报告不写状态，降级由用户裁定）")
        task_results = [*list(st.get("task_results") or []), entry]
        pos_tasks = _valid_positive_task_ids(st, task_results)
        reg_count = _valid_regression_count(st, task_results)
        st["task_results"] = task_results
        usage_count = len(_real_usage_task_ids(st, task_results))
        st["usage_count"] = usage_count
        st["positive_effect_count"] = len(pos_tasks)
        st["regression_count"] = reg_count
        extra = {k: st[k] for k in ("usage_count", "positive_effect_count", "regression_count", "task_results")}
        decision = "RECORDED"
        status_after = status_before
        if outcome == "regression" and status_before == "PROVEN":
            decision = "ROLLED_BACK_TO_DEPLOYED"
            status_after = "DEPLOYED"
            extra["review_flag"] = True
            extra["review_reason"] = "PROVEN 知识在实际任务中出现回归，待复核/回滚"
        elif outcome == "positive" and status_before == "DEPLOYED" and len(pos_tasks) >= min_proven_tasks and reg_count == 0:
            decision = "PROVEN"
            status_after = "PROVEN"
        ledger_rec = {
            "recorded_at": recorded_at, "ts": ts_local, "event_type": "usage",
            "decision": decision, "recorded": True,
            "candidate_id": cid, "insight_id": insight_id, "task_id": task_id, "outcome": outcome,
            "note": note, "event_id": event_id, "commit_sha": commit_sha, "deployment_id": deployment_id,
            "skill_version": skill_version, "model_version": model_version,
            "tokens": tokens_v, "wall_clock_sec": wall_v,
            "human_intervention": human_v, "rework": rework_v, "evidence_ref": evidence_ref,
            "binding": binding, "binding_ok": binding["ok"], "binding_status": bstatus,
            "status_before": status_before, "status_after": status_after,
            "usage_count": usage_count, "positive_effect_count": len(pos_tasks),
            "regression_count": reg_count, "min_proven_tasks": min_proven_tasks,
        }
        # 崩溃一致性：同锁内 ledger-first，再原子写 state；中途崩溃由重试双侧补写收敛
        append_jsonl(usage_ledger_path, ledger_rec)
        if decision == "ROLLED_BACK_TO_DEPLOYED":
            new_st = transition(state_dir, cid, "DEPLOYED", "usage-tracker",
                                "实际使用出现回归，退回 DEPLOYED 复核", extra=extra)
        elif decision == "PROVEN":
            new_st = transition(state_dir, cid, "PROVEN", "usage-tracker",
                                f"累计 {len(pos_tasks)} 个独立真实任务正向且无回归，满足 PROVEN 门槛", extra=extra)
        else:
            st.update(extra)
            atomic_write_json(cand_dir(state_dir, cid) / "state.json", st)
            new_st = st
        status_after_final = new_st.get("status")
        append_jsonl(state_dir / "ledger.jsonl", {
            "ts": ts_local, "event": "usage_recorded", "candidate_id": cid, "insight_id": insight_id,
            "task_id": task_id, "outcome": outcome, "usage_count": usage_count,
            "positive_effect_count": len(pos_tasks), "regression_count": reg_count,
            "event_id": event_id, "decision": decision})
        return {"ok": True, "duplicate": False, "decision": decision, "candidate_id": cid,
                "status": status_after_final, "task_id": task_id, "event_id": event_id, "outcome": outcome,
                "binding_ok": binding["ok"], "binding_status": bstatus,
                "usage_count": usage_count, "positive_effect_count": len(pos_tasks),
                "regression_count": reg_count, "ledger_recorded": True,
                "recorded_at": recorded_at, "min_proven_tasks": min_proven_tasks,
                "legacy_recount_mismatch": legacy_mismatch,
                "count_basis": "recomputed(_valid_positive_task_ids, legacy excluded)",
                "reconciled": repaired_state or repaired_ledger}


_CANDIDATE_ID_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]{0,126}[A-Za-z0-9_-])?$")


def _safe_candidate_id(candidate_id) -> bool:
    if not isinstance(candidate_id, str) or not candidate_id or len(candidate_id) > 128:
        return False
    if candidate_id in (".", "..") or ".." in candidate_id:
        return False
    for ch in ("/", chr(92), "\x00"):
        if ch in candidate_id:
            return False
    return bool(_CANDIDATE_ID_RE.fullmatch(candidate_id))


def _trace_missing_result(candidate_id, error: str) -> dict:
    return {"found": False, "candidate_id": candidate_id, "trace_complete": False,
            "status": None, "error": error, "missing_links": ["candidate_id"],
            "chain": [], "read_only": True}


def trace_proven(state_dir: Path, candidate_id: str, min_proven_tasks: int = 3) -> dict:
    """只读追踪 PROVEN 证据链：candidate_id → commit_sha → deployment_id(round_id)
    → distinct positive task_id/usage_record → validation_record → status。

    退出码约定（CLI trace-proven）：找到候选（state.json 存在且 candidate_id 路径安全）返回 0，
    是否已 PROVEN 与缺哪环看 trace_complete / missing_links；候选不存在或 candidate_id 非法/越界返回 2。
    min_proven_tasks 硬下限 3。与门禁/计数共用 _row_matches_deployment 谓词。本函数全程只读。
    """
    min_proven_tasks = _effective_min_proven_tasks(min_proven_tasks)
    state_dir = Path(state_dir)
    if not _safe_candidate_id(candidate_id):
        return _trace_missing_result(candidate_id, f"invalid candidate_id: {candidate_id!r}")
    root = state_dir / "candidates"
    cd = cand_dir(state_dir, candidate_id)
    try:
        if os.path.normcase(str(cd.resolve().parent)) != os.path.normcase(str(root.resolve())):
            return _trace_missing_result(candidate_id, f"candidate_id 越界: {candidate_id!r}")
    except Exception as e:
        return _trace_missing_result(candidate_id, f"candidate_id 路径无效: {type(e).__name__}: {e}")
    sp = cd / "state.json"
    if not sp.exists():
        return _trace_missing_result(candidate_id, f"candidate not found: {candidate_id}")
    st = read_json(sp, {}) or {}
    manifest = read_json(cd / "manifest.json", {}) or {}
    usage_ledger = [e for e in read_jsonl(state_dir / "usage_ledger.jsonl") if e.get("candidate_id") == candidate_id]
    vr_path = cd / "validation_report.json"
    vr = read_json(vr_path, None)
    status = st.get("status")
    sha = _norm_sha(st.get("deployment_commit_sha"))
    rid = _norm_round_id(st.get("round_id"))
    missing = []
    chain = []
    chain.append({"step": "candidate_id", "ok": True, "value": candidate_id,
                  "insight_id": st.get("insight_id") or manifest.get("insight_id"),
                  "candidate_dir": str(cd)})
    commit_ok = bool(sha)
    if not commit_ok:
        missing.append("commit_sha")
    chain.append({"step": "commit_sha", "ok": commit_ok, "value": sha or None,
                  "source": "state.deployment_commit_sha"})
    dep_ok = bool(rid)
    if not dep_ok:
        missing.append("deployment_id(round_id)")
    chain.append({"step": "deployment_id(round_id)", "ok": dep_ok, "value": rid or None,
                  "source": "state.round_id"})
    task_results = st.get("task_results") or []
    ledger_pos = {}
    for e in usage_ledger:
        if e.get("recorded") is True and e.get("outcome") == "positive" and e.get("task_id"):
            ledger_pos.setdefault(e["task_id"], []).append(e)
    pos_records, bound_ids, unbound_ids, legacy_ids = [], [], [], []
    pos_rows_by_id = {}
    for t in task_results:
        if t.get("outcome") != "positive" or not t.get("task_id"):
            continue
        tid = t["task_id"]
        pos_rows_by_id[tid] = t
        grandfathered = _row_is_legacy(t)
        valid = _row_matches_deployment(st, t, "positive") and not grandfathered
        in_ledger = tid in ledger_pos
        rec = {
            "task_id": tid, "outcome": "positive", "ts": t.get("ts"), "event_id": t.get("event_id"),
            "commit_sha": t.get("commit_sha"), "deployment_id": t.get("deployment_id"),
            "skill_version": t.get("skill_version"), "model_version": t.get("model_version"),
            "tokens": t.get("tokens"), "wall_clock_sec": t.get("wall_clock_sec"),
            "human_intervention": t.get("human_intervention"), "rework": t.get("rework"),
            "evidence_ref": t.get("evidence_ref"), "recorded_at": t.get("recorded_at"),
            "binding_status": t.get("binding_status") or ("legacy_grandfathered" if grandfathered else None),
            "binding_ok_trace": valid, "grandfathered": grandfathered,
            "counts_toward_proven": not grandfathered,
            "proven_note": ("不计入 PROVEN（legacy/grandfather 行）" if grandfathered else None),
            "usage_record_present": in_ledger or grandfathered,
            "usage_record_source": ("usage_ledger" if in_ledger
                                    else ("state.task_results:legacy_grandfathered" if grandfathered else None)),
        }
        pos_records.append(rec)
        if grandfathered:
            legacy_ids.append(tid)
        else:
            (bound_ids if valid else unbound_ids).append(tid)
    distinct_pos = sorted(set(bound_ids))
    reg_count = _valid_regression_count(st, task_results)
    positive_ok = (len(distinct_pos) >= min_proven_tasks) and (reg_count == 0) and (not unbound_ids)
    if not positive_ok:
        missing.append(f"positive_tasks(count={len(distinct_pos)}/{min_proven_tasks},regression_count={reg_count},unbound={len(unbound_ids)})")
    chain.append({"step": "positive_tasks", "ok": positive_ok, "value": distinct_pos,
                  "count": len(distinct_pos), "required": min_proven_tasks,
                  "regression_count": reg_count, "unbound_positive_task_ids": unbound_ids,
                  "legacy_excluded_positive_task_ids": sorted(set(legacy_ids)),
                  "records": pos_records})
    ledger_records, missing_ledger = [], []
    for tid in distinct_pos:
        if tid in ledger_pos:
            for e in ledger_pos[tid]:
                ledger_records.append({k: e.get(k) for k in (
                    "task_id", "outcome", "decision", "recorded_at", "commit_sha", "deployment_id",
                    "event_id", "binding_status", "status_after", "usage_count", "positive_effect_count")})
        else:
            t = pos_rows_by_id.get(tid, {})
            is_gf = (_row_is_legacy_unbound(t) or t.get("legacy_grandfathered") is True
                     or t.get("binding_status") == "legacy_grandfathered")
            if is_gf:
                ledger_records.append({
                    "task_id": tid, "outcome": "positive", "decision": "LEGACY_GRANDFATHERED",
                    "recorded_at": t.get("recorded_at") or t.get("ts"), "commit_sha": t.get("commit_sha"),
                    "deployment_id": t.get("deployment_id"), "event_id": t.get("event_id"),
                    "binding_status": "legacy_grandfathered", "status_after": status,
                    "usage_count": st.get("usage_count"), "positive_effect_count": st.get("positive_effect_count"),
                })
            else:
                missing_ledger.append(tid)
    usage_ok = bool(distinct_pos) and not missing_ledger
    if not usage_ok:
        if not distinct_pos:
            missing.append("usage_record(no distinct positive tasks)")
        else:
            missing.append(f"usage_record(missing={','.join(missing_ledger)})")
    chain.append({"step": "usage_records", "ok": usage_ok,
                  "count": len({r["task_id"] for r in ledger_records}),
                  "records": ledger_records, "missing_task_ids": missing_ledger})
    validation_ok = bool(vr) and vr.get("verdict") == "VALIDATED"
    if not validation_ok:
        if not vr:
            missing.append("validation_record(validation_report.json 不存在)")
        else:
            missing.append(f"validation_record(verdict={vr.get('verdict')}, required=VALIDATED)")
    chain.append({"step": "validation_record", "ok": validation_ok,
                  "value": ({"verdict": vr.get("verdict"), "ts": vr.get("ts"),
                             "validator_pid": vr.get("validator_pid"),
                             "independent_from_generator": vr.get("independent_from_generator")}
                            if vr else None),
                  "path": str(vr_path)})
    status_ok = status == "PROVEN"
    if not status_ok:
        missing.append(f"status(current={status},required=PROVEN)")
    chain.append({"step": "status", "ok": status_ok, "value": status})
    # SF-7：显示/判定层一律用 _valid_positive_task_ids 重算值；存量存储值≠重算值只报告不写状态
    stored_pos = int(st.get("positive_effect_count", 0) or 0)
    recount_pos = len(distinct_pos)
    recount_mismatch = stored_pos != recount_pos
    if recount_mismatch:
        print(f"[legacy_recount_mismatch] {candidate_id}: state.json 存储 positive_effect_count={stored_pos}"
              f" ≠ 新规则重算={recount_pos}（legacy/grandfathered 不计入 PROVEN；只报告不写状态，降级由用户裁定）")
    return {
        "found": True,
        "read_only": True,
        "candidate_id": candidate_id,
        "insight_id": st.get("insight_id") or manifest.get("insight_id"),
        "status": status,
        "trace_complete": not missing,
        "deployment_commit_sha": sha or None,
        "round_id": rid or None,
        "positive_task_ids": distinct_pos,
        "legacy_excluded_positive_task_ids": sorted(set(legacy_ids)),
        "missing_links": missing,
        "chain": chain,
        "required_positive_tasks": min_proven_tasks,
        "stored_positive_effect_count": stored_pos,
        "recounted_positive_effect_count": recount_pos,
        "legacy_recount_mismatch": recount_mismatch,
        "count_basis": "recomputed(_valid_positive_task_ids, legacy excluded)",
    }


def review_stale(state_dir: Path, days: int = 7) -> dict:
    cutoff = time.time() - days * 86400
    flagged = []
    for cd in (Path(state_dir) / "candidates").iterdir():
        if not cd.is_dir():
            continue
        st = load_state(state_dir, cd.name)
        if st.get("status") != "DEPLOYED":
            continue
        tr = st.get("task_results")
        if tr:
            has_real_usage = bool(_real_usage_task_ids(st, tr))
        else:
            has_real_usage = int(st.get("usage_count", 0) or 0) > 0
        if has_real_usage:
            continue
        created = read_json(cd / "manifest.json", {}).get("created_at", "")
        try:
            ts = dt.datetime.fromisoformat(created).timestamp()
        except Exception:
            ts = cd.stat().st_mtime
        if ts <= cutoff:
            st["review_flag"] = True
            st["review_reason"] = f"{days} 天未被真实任务引用：仅触发复核，绝不自动删除（低频知识仍有价值）"
            atomic_write_json(cd / "state.json", st)
            flagged.append(cd.name)
    return {"flagged_count": len(flagged), "candidate_ids": flagged, "auto_deleted": 0}


# ---------------------------------------------------------------------------
# 8. 只读历史救援审计（在云 VM 或本机运行：备份 + 32/6/46 对账，绝不删/reset/push 原库）
# ---------------------------------------------------------------------------

def extract_tree_bytes(repo: Path, ref: str, dst: Path) -> bool:
    """用临时 detached worktree 导出 ref 完整树（不受 .gitattributes export-ignore 影响，不动当前分支与工作区）。"""
    dst = Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    wt_root = Path(tempfile.mkdtemp(prefix="wb_tree_wt_"))
    wt = wt_root / "wt"
    try:
        r = git(repo, "worktree", "add", "--detach", str(wt), ref, timeout=240)
        if r["rc"] != 0:
            return False
        for item in wt.iterdir():
            if item.name == ".git":
                continue
            target = dst / item.name
            if item.is_dir():
                shutil.copytree(item, target, dirs_exist_ok=True)
            else:
                shutil.copy2(item, target)
        return True
    finally:
        git(repo, "worktree", "remove", "--force", str(wt), timeout=120)
        shutil.rmtree(wt_root, ignore_errors=True)


def git_apply_check(tree_dir: Path, patch_file: Path, reverse: bool = False) -> tuple[bool, str]:
    cmd = ["git", "apply", "--check", "--whitespace=nowarn"]
    if reverse:
        cmd.append("--reverse")
    cmd.append(str(patch_file))
    r = run_cmd(cmd, cwd=tree_dir, timeout=30)
    return r["rc"] == 0, (r["stderr"] or r["stdout"]).strip()[:300]


def cmd_rescue_audit(args) -> dict:
    repo = Path(args.repo).resolve()
    out_dir = Path(args.out or (Path(args.state_dir) / "rescue_reports" / dt.datetime.now().strftime("%Y%m%d_%H%M%S"))).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    # 1) 完整备份：全引用 bundle + 工作区状态 + patch 快照（原始文件一律不动）
    bundle_path = out_dir / "rescue_full_all_refs.bundle"
    br = run_cmd(["git", "-C", str(repo), "bundle", "create", str(bundle_path), "--all"], timeout=300)
    verify_b = run_cmd(["git", "bundle", "verify", str(bundle_path)], timeout=60)
    status_snap = git(repo, "status", "--short", "--branch")
    (out_dir / "git_status_before.txt").write_text(status_snap["stdout"], encoding="utf-8", newline="\n")
    shutil.copytree(repo / ".git" / "refs", out_dir / "git_refs_snapshot", dirs_exist_ok=True)

    # 2) ahead / behind 审计
    counts = git(repo, "rev-list", "--left-right", "--count", "origin/main...HEAD")["stdout"].split()
    behind_n = int(counts[0]) if len(counts) >= 2 and counts[0].isdigit() else 0
    ahead_n = int(counts[1]) if len(counts) >= 2 and counts[1].isdigit() else 0

    # patch-id 对照（本地领先提交）
    ahead_pids = {}
    rev = git(repo, "rev-list", "origin/main..HEAD")["stdout"].split()
    for sha in rev:
        p2 = subprocess.run(["git", "-C", str(repo), "show", "--pretty=format:", sha], capture_output=True)
        p3 = subprocess.run(["git", "patch-id", "--stable"], input=p2.stdout, capture_output=True)
        lines = p3.stdout.decode("utf-8", errors="replace").strip().split()
        if lines:
            ahead_pids[lines[0]] = sha
        # revert 检测
    ahead_subjects = git(repo, "log", "--format=%H%x1f%s", "origin/main..HEAD")["stdout"].splitlines()
    reverted_subj = [ln.split("\x1f", 1)[1] for ln in ahead_subjects if "revert" in ln.lower()]

    ahead_list = []
    for ln in ahead_subjects:
        sha, subj = ln.split("\x1f", 1)
        files = git(repo, "show", "--name-only", "--pretty=format:", sha)["stdout"].split()
        files = [f for f in files if f.strip()]
        diff_bytes = subprocess.run(["git", "-C", str(repo), "show", "--pretty=format:", sha], capture_output=True).stdout
        p3 = subprocess.run(["git", "patch-id", "--stable"], input=diff_bytes, capture_output=True)
        p_id = (p3.stdout.decode("utf-8", errors="replace").strip().split() or [""])[0]
        ahead_list.append({"sha": sha, "subject": subj, "files": files, "patch_id": p_id,
                           "is_revert": subj.lower().startswith(("revert", "fix: revert"))})

    # patch-id in origin/main recent history
    origin_pids = set()
    for sha in git(repo, "rev-list", "-n", "500", "origin/main")["stdout"].split():
        p2 = subprocess.run(["git", "-C", str(repo), "show", "--pretty=format:", sha], capture_output=True)
        p3 = subprocess.run(["git", "patch-id", "--stable"], input=p2.stdout, capture_output=True)
        toks = p3.stdout.decode("utf-8", errors="replace").strip().split()
        if toks:
            origin_pids.add(toks[0])

    behind_list = []
    for ln in git(repo, "log", "--format=%H%x1f%s", "HEAD..origin/main")["stdout"].splitlines():
        if "\x1f" in ln:
            sha, subj = ln.split("\x1f", 1)
            files = [f for f in git(repo, "show", "--name-only", "--pretty=format:", sha)["stdout"].split() if f.strip()]
            overlap = sorted(set(files) & {f for a in ahead_list for f in a["files"]})
            behind_list.append({"sha": sha, "subject": subj, "files": files, "overlap_with_ahead_files": overlap})

    # 3) patch 审计（7 类标准分类）
    al_dir = Path(args.auto_learn_dir).resolve() if args.auto_learn_dir else (repo / "auto-learn")
    patch_files = sorted(al_dir.rglob("*.patch")) if al_dir.is_dir() else []
    snap_patches = out_dir / "patches_snapshot"
    if patch_files:
        shutil.copytree(al_dir, snap_patches / "auto-learn", dirs_exist_ok=True)

    seen_sha: dict[str, str] = {}
    patches_out = []
    with tempfile.TemporaryDirectory(prefix="wb_rescue_trees_") as td:
        t_origin = Path(td) / "origin"
        t_head = Path(td) / "head"
        t_origin.mkdir()
        t_head.mkdir()
        ok_o = extract_tree_bytes(repo, "origin/main", t_origin)
        ok_h = extract_tree_bytes(repo, "HEAD", t_head)
        for pf in patch_files:
            pb = pf.read_bytes()
            norm = pb.replace(b"\r\n", b"\n")
            sha_b = sha256_bytes(norm)
            item = {"file": str(pf), "sha256": sha_b, "size_bytes": len(pb), "category": "NEEDS_REVIEW", "detail": ""}
            if sha_b in seen_sha:
                item.update({"category": "DUPLICATE", "detail": f"与 {seen_sha[sha_b]} 字节级重复"})
                patches_out.append(item)
                continue
            seen_sha[sha_b] = str(pf)
            if not norm.strip() or b"diff --git" not in norm:
                item.update({"category": "INVALID", "detail": "空 patch 或非 git diff 格式"})
                patches_out.append(item)
                continue
            # patch-id 与 ahead 提交 / origin 历史比对
            p3 = subprocess.run(["git", "patch-id", "--stable"], input=norm, capture_output=True)
            p_ids = [ln.split()[0] for ln in p3.stdout.decode("utf-8", errors="replace").splitlines() if ln.strip()]
            matched_ahead = [ahead_pids[pid] for pid in p_ids if pid in ahead_pids]
            in_origin = sum(1 for pid in p_ids if pid in origin_pids)
            if ok_o and git_apply_check(t_origin, pf, reverse=True)[0]:
                item.update({"category": "ALREADY_APPLIED", "detail": "在 origin/main 上 --reverse --check 通过（已包含在远端）"})
            elif matched_ahead:
                item.update({"category": "ALREADY_APPLIED", "detail": f"已包含在本地领先提交中（不得与提交数相加）：{matched_ahead[:3]}",
                             "in_ahead_commits": matched_ahead})
            elif in_origin == len(p_ids) and len(p_ids) > 0:
                item.update({"category": "ALREADY_APPLIED", "detail": "patch-id 全部命中 origin/main 历史提交"})
            elif not ok_o:
                item.update({"category": "NEEDS_REVIEW", "detail": "无法导出 origin/main 树核对"})
            else:
                ok_check, msg = git_apply_check(t_origin, pf)
                if ok_check:
                    # 适用但基于旧基线：检查是否依赖远端已改文件
                    item.update({"category": "UNIQUE", "detail": "对 origin/main 可干净应用且未在 ahead 提交/远端历史中出现"})
                else:
                    # 区分上下文过期（STALE）与同段冲突（CONFLICT）：在 HEAD 树上试试
                    ok_on_head, _ = git_apply_check(t_head, pf) if ok_h else (False, "")
                    if ok_on_head:
                        item.update({"category": "STALE", "detail": "可应用于本地 HEAD 但不可直接应用于 origin/main（基线过期，远端已有新改动）"})
                    elif re.search(r"patch failed|error: .* does not exist|No such file", msg):
                        item.update({"category": "CONFLICT" if "patch failed" in msg else "INVALID",
                                     "detail": f"apply --check 失败：{msg}"})
                    else:
                        item.update({"category": "CONFLICT", "detail": f"与远端内容冲突：{msg}"})
            patches_out.append(item)

    cat_counts = {c: sum(1 for p in patches_out if p["category"] == c) for c in PATCH_CATEGORIES}
    report = {
        "generated_at": now_iso(), "repo": str(repo),
        "origin_main_sha": git(repo, "rev-parse", "origin/main")["stdout"].strip(),
        "head_sha": git(repo, "rev-parse", "HEAD")["stdout"].strip(),
        "ahead": ahead_n, "behind": behind_n,
        "backup": {"bundle": str(bundle_path), "bundle_rc": br["rc"], "bundle_verify_ok": "is okay" in (verify_b["stderr"] + verify_b["stdout"]),
                   "patches_snapshot_dir": str(snap_patches) if patch_files else None},
        "note": "三类资产不可相加：patch 若已含于 ahead 提交会被标 ALREADY_APPLIED（in_ahead_commits）；本工具只读原库，绝不 reset/clean/push/删 patch。",
        "ahead_commits": ahead_list, "behind_commits": behind_list,
        "patches_total": len(patches_out), "patch_category_counts": cat_counts, "patches": patches_out,
        "revert_commits_in_ahead": reverted_subj,
    }
    atomic_write_json(out_dir / "asset_audit.json", report)
    lines = [
        "# 历史资产对账报告（只读审计 · 未改动原库任何提交/patch）\n",
        f"- 生成时间：{report['generated_at']}  仓库：`{repo}`",
        f"- HEAD `{report['head_sha'][:12]}` vs origin/main `{report['origin_main_sha'][:12]}`：**ahead {ahead_n} / behind {behind_n}**",
        f"- 备份：`{bundle_path.name}`（verify_ok={report['backup']['bundle_verify_ok']}），patch 快照：`{report['backup']['patches_snapshot_dir']}`",
        f"- **严禁把 {ahead_n} 提交 + {len(patches_out)} patch 直接相加**：重叠部分已标 `ALREADY_APPLIED`。\n",
        "## patch 分类汇总\n",
        "| 类别 | 数量 |", "|---|---:|",
        *[f"| {c} | {cat_counts[c]} |" for c in PATCH_CATEGORIES],
        "\n## 逐 patch 结论\n",
        "| patch | 类别 | 依据 |", "|---|---|---|",
        *[f"| `{Path(p['file']).name}` | {p['category']} | {p['detail'].replace('|', '/')} |" for p in patches_out],
        "\n## 本地领先提交\n",
        "| SHA | message | 文件数 | revert |", "|---|---|---:|---|",
        *[f"| `{a['sha'][:10]}` | {a['subject'].replace('|', '/')} | {len(a['files'])} | {'是' if a['is_revert'] else '否'} |" for a in ahead_list],
        "\n## 远端领先提交（与本地 ahead 文件重叠高亮）\n",
        "| SHA | message | 与本地重叠文件数 |", "|---|---:|",
        *[f"| `{b['sha'][:10]}` | {b['subject'].replace('|', '/')} | {len(b['overlap_with_ahead_files'])} |" for b in behind_list],
    ]
    (out_dir / "asset_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return {"out_dir": str(out_dir), "ahead": ahead_n, "behind": behind_n, "patches_total": len(patches_out),
            "category_counts": cat_counts, "bundle_verify_ok": report["backup"]["bundle_verify_ok"]}



def _strip_yaml_comment(text: str) -> str:
    """去掉 YAML 行内注释（引号外、空白后或行首的 #），供 frontmatter 标量解析用。"""
    out: list[str] = []
    quote = ""
    escape = False
    for i, ch in enumerate(text):
        if quote:
            out.append(ch)
            if quote == '"' and ch == "\\" and not escape:
                escape = True
                continue
            if ch == quote and not escape:
                quote = ""
            escape = False
        elif ch in ('"', "'"):
            quote = ch
            out.append(ch)
        elif ch == "#" and (i == 0 or text[i - 1].isspace()):
            break
        else:
            out.append(ch)
    return "".join(out).rstrip()


def _frontmatter_description(full: str) -> str:
    """从 SKILL.md frontmatter 提取 description 标量（含 BOM、缩进指示块 >2/|2、plain 多行续行、行内注释），不依赖 PyYAML。"""
    full = full.lstrip("\ufeff")
    if not full.startswith("---"):
        return ""
    end = full.find("\n---", 3)
    fm = full[3:end] if end > 0 else full[3:]
    lines = fm.splitlines()
    for i, ln in enumerate(lines):
        m = re.match(r"^([ \t]*)description\s*:\s*(.*)$", ln)
        if not m:
            continue
        key_indent = len(m.group(1))
        val = _strip_yaml_comment(m.group(2)).strip()
        if val[:1] in ('"', "'"):
            q = val[0]
            if len(val) >= 2 and val.endswith(q):
                inner = val[1:-1]
                if q == '"':
                    inner = inner.replace('\\"', '"').replace("\\\\", "\\")
                return inner.replace("''", "'") if q == "'" else inner
            parts = [val[1:]]
            closed = False
            for cont in lines[i + 1:]:
                if cont.strip() and not cont[0].isspace():
                    break
                s = _strip_yaml_comment(cont).strip()
                if s.endswith(q):
                    parts.append(s[:-1])
                    closed = True
                    break
                if s:
                    parts.append(s)
            return " ".join(p for p in parts if p) if closed else ""
        bm = re.match(r"^([|>])([+-]?)([1-9]?)([+-]?)$", val)
        if bm and not (bm.group(2) and bm.group(4)):
            style = bm.group(1)
            chomp = bm.group(2) or bm.group(4) or ""
            ind_digit = int(bm.group(3)) if bm.group(3) else 0
            content: list[str] = []
            base = None
            for cont in lines[i + 1:]:
                if cont.strip() == "":
                    content.append("")
                    continue
                ind = len(cont) - len(cont.lstrip(" "))
                if base is None:
                    if ind == 0 and not ind_digit:
                        break
                    base = (key_indent + ind_digit) if ind_digit else ind
                if ind < base:
                    break
                content.append(cont[base:])
            while content and content[-1] == "" and chomp != "+":
                content.pop()
            if style == ">":
                out: list[str] = []
                para: list[str] = []
                for c in content:
                    if not c.strip():
                        if para:
                            out.append(" ".join(x.strip() for x in para))
                            para = []
                        out.append("")
                    else:
                        para.append(c)
                if para:
                    out.append(" ".join(x.strip() for x in para))
                text = "\n".join(out)
            else:
                text = "\n".join(c.rstrip() for c in content)
            if chomp != "+":
                text = text.rstrip("\n")
            return text.strip()
        parts = [val] if val else []
        for cont in lines[i + 1:]:
            if cont.strip() and not cont[0].isspace():
                break
            s = _strip_yaml_comment(cont).strip()
            if s:
                parts.append(s)
        return " ".join(parts).strip()
    return ""


_ACRO_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9])[A-Z][A-Za-z0-9]*(?:[.\-][A-Za-z0-9]+)*")
_QUOTE_SPAN_RE = re.compile("[「《“`]([^」》”`]{2,24})[」》”`]")
_PROSE_CONNECTOR_RE = re.compile(r"[\s→←↑↓↔+＋、，,；;。！？!?：:/\\|=\t\n—–]")
_INTERROGATIVE_RE = re.compile(r"[谁什么怎么如何为什么哪是否吗呢]")


def _looks_like_acronym(token: str) -> bool:
    """缩写（全大写 ≥2 字母）或混合大小写专名（内嵌 ≥2 个大写，如 GPTZero/McNemar），排除普通首字母大写英文词。"""
    alnum = [c for c in token if c.isalnum()]
    if len(alnum) < 2:
        return False
    upper = sum(c.isupper() for c in token)
    lower = sum(c.islower() for c in token)
    if lower == 0:
        return upper >= 2
    return upper >= 2 and len(alnum) >= 3


def _term_in_body(term: str, body: str) -> bool:
    """NFKC 归一后的正文中按词边界、大小写不敏感、容复数 s 查找术语。"""
    variants = [term]
    pm = re.fullmatch(r"([A-Z][A-Z0-9]*(?:[.\-][A-Z0-9]+)*)s", term)
    if pm:
        variants.append(pm.group(1))
    for v in variants:
        left = r"(?<![A-Za-z0-9])" if v[:1].isascii() and v[:1].isalnum() else ""
        right = r"(?![A-Za-z0-9])" if v[-1:].isascii() and v[-1:].isalnum() else ""
        tail = r"s?" if v[-1:].isascii() and v[-1:].isalnum() else ""
        if re.search(left + re.escape(v) + tail + right, body, re.IGNORECASE):
            return True
    return False


# 通用最小常见缩写展开表（键为大写缩写，值为全称/别名；不绑定具体技能，别名也走词边界大小写不敏感判定）。
_COMMON_ABBREV_EXPANSIONS: dict[str, tuple[str, ...]] = {
    "FB": ("Facebook",),
    "IG": ("Instagram",),
}
_COMPOUND_SPLIT_RE = re.compile(r"[·•・‧/／+＋&＆]+")


def _term_covered(term: str, body: str) -> bool:
    """术语是否被正文覆盖：直接词边界匹配 → 常见缩写展开别名 → 复合名按通用分隔符拆段且每段均被覆盖。"""
    def _atomic_covered(t: str) -> bool:
        if _term_in_body(t, body):
            return True
        return any(_term_in_body(alias, body) for alias in _COMMON_ABBREV_EXPANSIONS.get(t.strip().upper(), ()))

    if _atomic_covered(term):
        return True
    parts = [p.strip() for p in _COMPOUND_SPLIT_RE.split(term) if p.strip()]
    if len(parts) >= 2:
        return all(_atomic_covered(p) for p in parts)
    return False


def _desc_claim_gaps(description: str, body: str) -> list[str]:
    """通用 description vs 正文承诺断层：能力直答段（首个 适用：/适用: 之前，忽略触发与负边界段）
    里的缩写/混合大小写专名与无散文连接符的引号名词短语，若正文（NFKC、大小写不敏感、词边界、
    常见缩写展开或复合名逐段）未覆盖则记缺口；去重保序。"""
    description = unicodedata.normalize("NFKC", description or "")
    body = unicodedata.normalize("NFKC", body or "")
    cap = re.split(r"适用[:：]", description, maxsplit=1)[0]
    terms: list[str] = []
    seen: set[str] = set()

    def add(t: str) -> None:
        t = t.strip()
        if t and t.lower() not in seen:
            seen.add(t.lower())
            terms.append(t)

    for tok in _ACRO_TOKEN_RE.findall(cap):
        if _looks_like_acronym(tok):
            add(tok)
    for quoted in _QUOTE_SPAN_RE.findall(cap):
        q = quoted.strip()
        if not (2 <= len(q) <= 24):
            continue
        if not re.search(r"[\u4e00-\u9fffA-Za-z]", q):
            continue
        if _PROSE_CONNECTOR_RE.search(q) or _INTERROGATIVE_RE.search(q):
            continue
        add(q)
    return [t for t in terms if not _term_covered(t, body)]


def scan_weakness(state_dir: Path, repo: Path, top_n: int = 8) -> dict:
    """主要学习薄弱点诊断（只读实测，替代「主技能数=1 就机械刷理论」的旧口径）：
    - 梯队 1（最高优先）：真实行为失败（eval ledger 拒判且非饱和、使用追踪 regression/negative）+ 测量盲区（考卷基线饱和 ≥0.95 无区分度）。
    - 梯队 2：description 承诺但正文缺章节 / 已入库 DEPLOYED 长期未 PROVEN（PROVEN 转化断档）。
    - 梯队 3：结构载体薄（主技能数 ≤3：DI/AI/PDI/RI/MI）——只在现有载体正文有具体未覆盖行为缺口时才学；MEMORY 体积过载本身不是「缺理论」证据。
    """
    state_dir, repo = Path(state_dir), Path(repo)
    # 1) 13 模块实测统计（主技能数按仓库 SKILL.md frontmatter `module:` 首字段实扫，不用过期表格）
    counts = {m: 0 for m in MODULE_CODES}
    skills_by_mod = {m: [] for m in MODULE_CODES}
    for cat in ("agent", "defaults", "engineering", "meta", "media", "research", "system", "writing"):
        cdir = repo / cat
        if not cdir.is_dir():
            continue
        for sk in sorted(cdir.glob("*/SKILL.md")):
            txt = sk.read_text(encoding="utf-8", errors="replace")[:3000]
            mm = re.search(r"^module:\s*([A-Za-z]+)", txt, re.M)
            code = mm.group(1).strip() if mm else ""
            if code in counts:
                counts[code] += 1
                skills_by_mod[code].append((sk.parent.name, sk))
    mm_real = _data_root() / "module-memory" if os.name == "nt" else (repo / "module-memory")
    mm_rows = []
    for m in MODULE_CODES:
        mf = mm_real / m / "MEMORY.md"
        if not mf.exists():
            mf = repo / "module-memory" / m / "MEMORY.md"
        b = mf.stat().st_size if mf.exists() else 0
        entries_n = sum(1 for ln in (mf.read_text(encoding="utf-8", errors="replace").splitlines() if mf.exists() else [])
                        if ln.startswith("- ｜") or ln.startswith("-｜"))
        mm_rows.append({"module": m, "main_skills": counts[m], "memory_bytes": b, "memory_entries": entries_n,
                        "bytes_per_skill": round(b / max(1, counts[m]))})

    # 2) eval ledger 失败与饱和考卷
    runs_j = repo / "_tools" / "eval" / "ledger" / "runs.jsonl"
    skill_fail = {}
    skill_sat = {}
    for e in read_jsonl(runs_j):
        sk = e.get("skill")
        if not sk:
            continue
        bp = e.get("baseline_pass_rate")
        if isinstance(bp, (int, float)):
            if bp >= 0.95:
                skill_sat[sk] = bp
            elif bp < 0.95:
                skill_sat.pop(sk, None)
        if e.get("pass") is False and (not isinstance(bp, (int, float)) or bp < 0.95):
            skill_fail.setdefault(sk, []).append(e.get("stage", "gate_fail"))
        elif e.get("pass") is True and e.get("stage") == "promote_decision":
            skill_fail.pop(sk, None)

    # 3) 技能 -> 模块归属 & 通用 description vs 正文承诺断层核对（能力段缩写词/引号短语缺正文章节）
    skill_mod = {}
    desc_gap = []
    for m in MODULE_CODES:
        for name, sk in skills_by_mod[m]:
            skill_mod[name] = m
            full = sk.read_text(encoding="utf-8", errors="replace")
            fm_end = full.find("\n---", 3)
            body = full[fm_end:] if fm_end > 0 else full
            for term in _desc_claim_gaps(_frontmatter_description(full), body):
                desc_gap.append({"skill": name, "module": m, "keyword": term})

    # 4) 已入库未 PROVEN 积压（按目标技能 module 归属统计）
    unproven_by_mod = {m: 0 for m in MODULE_CODES}
    unproven_total = 0
    for cd in (state_dir / "candidates").glob("*/state.json"):
        st = read_json(cd, {})
        if st.get("status") != "DEPLOYED":
            continue
        unproven_total += 1
        mf = read_json(cd.parent / "manifest.json", {})
        tg_mod = mf.get("module") or ""
        if tg_mod in unproven_by_mod:
            unproven_by_mod[tg_mod] += 1
        else:
            for tf in mf.get("target_files", []):
                parts = tf.split("/")
                if len(parts) >= 2 and parts[1] in {n for n, _ in sum(skills_by_mod.values(), [])}:
                    for mcode in MODULE_CODES:
                        if parts[1] in [n for n, _ in skills_by_mod[mcode]]:
                            unproven_by_mod[mcode] += 1
                            break
                    break

    # 5) 使用回归/负反馈（ledger usage_recorded outcome in regression/negative）
    usage_neg = []
    for e in ledger_events(state_dir):
        if e.get("event") == "usage_recorded" and e.get("outcome") in ("regression", "negative"):
            usage_neg.append({"insight_id": e.get("insight_id"), "task_id": e.get("task_id"), "outcome": e.get("outcome")})

    # 6) 组装排序后的薄弱点清单
    points = []
    for sk, stages in sorted(skill_fail.items(), key=lambda kv: -len(kv[1])):
        points.append({"weakness_tier": 1, "kind": "execution_failure", "module": skill_mod.get(sk, ""),
                       "target_skill": sk, "title": f"技能 {sk} 在评测门禁存在真实失败/拒判（{len(stages)} 次，非饱和考卷）",
                       "impact": 5, "frequency": min(5, max(2, len(stages))), "evidence_strength": 5,
                       "gap_relevance": 5, "verifiability": 5, "source": "eval_ledger",
                       "action": "定位失败题共性机理 → V2 改正文执行流程（禁只改 description）→ 独立 holdout 验证"})
    for sk, bp in sorted(skill_sat.items(), key=lambda kv: -kv[1])[:6]:
        points.append({"weakness_tier": 1, "kind": "measurement_blindspot", "module": skill_mod.get(sk, ""),
                       "target_skill": sk, "title": f"考卷基线饱和（pass_rate={bp:.2f}）：无法测量 V2 正文改动增益（测量盲区）",
                       "impact": 4, "frequency": 4, "evidence_strength": 5, "gap_relevance": 5, "verifiability": 4,
                       "source": "eval_ledger",
                       "action": "先跑基线筛出真实易错场景 + 独立判歧构建 body_only 挑战卷（holdout≥12，sha256 切分），禁在饱和卷硬刷"})
    for u in usage_neg[:5]:
        points.append({"weakness_tier": 1, "kind": "usage_regression", "module": "", "target_skill": "",
                       "title": f"已入库知识在实际任务出现 {u['outcome']}（insight={u['insight_id']} task={u['task_id']}）",
                       "impact": 5, "frequency": 3, "evidence_strength": 5, "gap_relevance": 5, "verifiability": 5,
                       "source": "task_feedback", "action": "复核该 insight 对应规则触发条件，必要时回滚或收窄适用范围"})
    for dg in desc_gap:
        points.append({"weakness_tier": 2, "kind": "description_body_gap", "module": dg["module"],
                       "target_skill": dg["skill"], "title": f"description 声明含 {dg['keyword']}，正文却缺对应可执行章节",
                       "impact": 4, "frequency": 3, "evidence_strength": 4, "gap_relevance": 4, "verifiability": 5,
                       "source": "skill_gap_audit", "action": f"只补 {dg['skill']} 正文该章节的判定流程与退出条件，并用 test_command/eval_suite 验证"})
    if unproven_total > 0:
        points.append({"weakness_tier": 2, "kind": "proven_backlog", "module": "",
                       "target_skill": "", "title": f"已入库但未达 PROVEN 的知识积压 {unproven_total} 条（入库≠有效）",
                       "impact": 4, "frequency": 4, "evidence_strength": 5, "gap_relevance": 4, "verifiability": 5,
                       "source": "task_feedback", "action": "本轮优先在真实任务中调用并 track-usage 验证已入库知识，而非再堆新理论"})
    # 结构载体薄（主技能数 ≤3）：给出真实每技能厚度对照，提示「单载体过载/未覆盖场景」而非盲目再写理论
    thin_mods = [r for r in mm_rows if 0 < r["main_skills"] <= 3]
    thin_mods.sort(key=lambda r: (r["main_skills"], -r["bytes_per_skill"]))
    for r in thin_mods:
        pts_impact = 3 if r["bytes_per_skill"] > 80000 else 4
        points.append({"weakness_tier": 3, "kind": "structural_carrier_thin", "module": r["module"],
                       "target_skill": (skills_by_mod[r["module"]][0][0] if skills_by_mod[r["module"]] else ""),
                       "title": f"{r['module']} 主技能载体仅 {r['main_skills']} 个，模块记忆总量 {r['memory_bytes']//1024}KB（{r['memory_entries']} 条，均摊 {r['bytes_per_skill']//1024}KB/载体）",
                       "impact": pts_impact, "frequency": 2, "evidence_strength": 4, "gap_relevance": 3, "verifiability": 4,
                       "source": "task_feedback",
                       "action": "禁再按「主技能数=1」机械交替堆纯外部理论；先审现有唯一载体正文是否有不可执行/未覆盖分支/臃肿稀释触发，做减法或补可验证分支"})
    for p in points:
        p["priority_score"] = compute_priority(p)

    tier_rank = {1: 0, 2: 1, 3: 2}
    points.sort(key=lambda p: (tier_rank.get(p["weakness_tier"], 3), -p["priority_score"]))
    return {
        "generated_at": now_iso(),
        "module_stats": mm_rows,
        "saturated_skills": skill_sat,
        "unproven_deployed_total": unproven_total,
        "priority_rule": "先梯队1（真实行为失败/使用回归/考卷测量盲区）→ 再梯队2（正文缺承诺章节/未PROVEN知识补验）→ 最后梯队3（结构薄载体，且只改具体正文缺口，禁纯理论灌水）",
        "top_weaknesses": points[:top_n],
        "all_count": len(points),
    }


# ---------------------------------------------------------------------------
# 9. 报表（只读真实账本，禁估计数冒充实际统计）与 PROVEN 回访
# ---------------------------------------------------------------------------

def build_report(state_dir: Path, repo: Path, period: str = "daily") -> str:
    state_dir = Path(state_dir)
    ensure_dirs(state_dir)
    events = ledger_events(state_dir)
    now = dt.datetime.now()
    days = {"daily": 1, "weekly": 7, "monthly": 30}.get(period, 1)
    since = (now - dt.timedelta(days=days)).isoformat()
    ev_in = [e for e in events if str(e.get("ts", "")) >= since]
    subs = {e.get("insight_id") for e in ev_in if e.get("event") == "submitted"}
    deps = {e.get("insight_id"): e for e in ev_in if e.get("event") == "deployed"}

    status_counts = {s: 0 for s in sorted(ALLOWED_STATUSES)}
    usage_total, pos_total, reg_total, proven_list = 0, 0, 0, []
    for cd in (state_dir / "candidates").iterdir():
        if not cd.is_dir():
            continue
        st = load_state(state_dir, cd.name)
        s = st.get("status")
        if s in status_counts:
            status_counts[s] += 1
        usage_total += int(st.get("usage_count", 0) or 0)
        pos_total += int(st.get("positive_effect_count", 0) or 0)
        reg_total += int(st.get("regression_count", 0) or 0)
        if s == "PROVEN":
            proven_list.append(cd.name)

    runs = read_jsonl(state_dir / "runs.jsonl")
    run_starts = len({r.get("run_id") for r in runs if r.get("event") == "start" and str(r.get("ts", "")) >= since})
    no_act = sum(1 for r in runs if r.get("event") == "no_actionable_insight" and str(r.get("ts", "")) >= since)
    conflicts = sum(1 for e in ev_in if e.get("to") == "PENDING_CONFLICT")
    rollbacks = sum(1 for e in ev_in if e.get("to") == "ROLLED_BACK")

    milestone = {}
    try:
        R = load_rsi_module()
        milestone = R.v2_milestone_status()
    except Exception as e:
        milestone = {"error": str(e)}

    l = [
        f"# 学习闭环报告（{period} · 真实账本统计）",
        "",
        f"- 统计窗口：自 {since[:19]} 至 {now.isoformat(timespec='seconds')}",
        f"- 数据源：`{state_dir}` 真实 ledger/runs/state + `rsi_eval` 实验账本（无估计值、失败/拒判不隐藏）",
        "",
        "## 一、产出与验证漏斗（当前候选存量 + 窗口内增量）",
        "| 指标 | 数值 |", "|---|---:|",
        f"| 窗口内启动任务 run 数（去重 run_id） | {run_starts} |",
        f"| 窗口内 NO_ACTIONABLE_INSIGHT（合法零产出轮） | {no_act} |",
        f"| 窗口内产生候选知识数（created_count） | {len(subs)} |",
        f"| 窗口内成功入库知识点数（deployed_count） | {len(deps)} |",
        f"| 当前候选状态计数 | {status_counts} |",
        "",
        "## 二、实际使用与效果（非入库即有效）",
        "| 指标 | 数值 |", "|---|---:|",
        f"| 实际任务引用总次数（usage_count 累计） | {usage_total} |",
        f"| 正向效果计数（positive_effect_count） | {pos_total} |",
        f"| 回归次数（regression_count） | {reg_total} |",
        f"| PROVEN 知识数（proven_count，需 ≥3 独立任务正向且 0 回归） | {status_counts['PROVEN']} |",
        f"| 窗口内冲突转 PENDING_CONFLICT | {conflicts} |",
        f"| 窗口内 ROLLED_BACK | {rollbacks} |",
        "",
        "## 三、当前主要薄弱点 Top5（下一轮选题优先从这里取，不是按主技能数机械刷理论）",
        *[f"- [梯队{w['weakness_tier']}·{w['priority_score']}分·{w['kind']}] {w['title']} → {w['action']}" for w in scan_weakness(state_dir, repo, top_n=5)["top_weaknesses"]],
        "",
        "## 四、RSI V2 毕业里程碑（第二篇锐评硬标准：连续 3 个相互独立实验通过独立评估）",
        f"- `{json.dumps(milestone, ensure_ascii=False)}`",
        "",
        "## 五、口径声明",
        "- VALIDATED ≠ PROVEN；DEPLOYED 仅代表进入主库，不代表实际能力提升。",
        "- 入库率越高不必然越好；允许 NO_ACTIONABLE_INSIGHT，不以产量为绩效指标。",
    ]
    txt = "\n".join(l) + "\n"
    fp = state_dir / "reports" / f"{period}_{today_str()}_{int(time.time())}.md"
    fp.write_text(txt, encoding="utf-8", newline="\n")
    return txt


# ---------------------------------------------------------------------------
# selftest（全离线、临时 git origin + 本地克隆 + 复制真实门禁脚本）
# ---------------------------------------------------------------------------

def selftest() -> int:
    checks = []

    def ck(name, cond, info=""):
        checks.append((name, bool(cond), info))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  {str(info)[:900]}" if info and not cond else ""), flush=True)

    with tempfile.TemporaryDirectory(prefix="ll_selftest_") as td:
        t = Path(td)
        origin = t / "origin.git"
        seed = t / "seed"
        state = t / "state"
        seed.mkdir()
        run_cmd(["git", "init", "--bare", "-b", "main", str(origin)])
        run_cmd(["git", "init", "-b", "main", str(seed)])
        git(seed, "config", "user.email", "test@example.com")
        git(seed, "config", "user.name", "selftest")
        # 复制真实门禁脚本与最小工程骨架
        shutil.copytree(HERE, seed / "_tools", ignore=shutil.ignore_patterns("__pycache__", "ledger", "models", "suites", "challenge_suites", "*.json"), dirs_exist_ok=True)
        # 清掉 eval 子目录的非必要内容但保留 rsi_eval.py（validate 测试可用 test_command，不强求 eval suite）
        (seed / "00_总目录_所有AI入口.md")  # 不建 00_总目录 → 跳过 verify_skill_index（真实仓库集成测试另行覆盖）
        skd = seed / "meta" / "demo-skill"
        skd.mkdir(parents=True)
        (skd / "SKILL.md").write_text(
            "---\nname: demo-skill\ndescription: 处理演示任务。适用：演示场景。不适用：其他。\nversion: 1.0.0\nmodule: VI\nmodules: VI\n---\n# demo-skill\n直答。\n",
            encoding="utf-8", newline="\n")
        (skd / "references").mkdir()
        git(seed, "add", "--", ".")
        git(seed, "-c", "core.hooksPath=", "commit", "-m", "r1635 init")
        git(seed, "remote", "add", "origin", str(origin))
        git(seed, "push", "origin", "main")
        # 生产者克隆：与 integrator 共用本地 repo（测试临时 worktree 机制），写授权文件
        repo = t / "repo"
        run_cmd(["git", "clone", str(origin), str(repo)])
        git(repo, "config", "user.email", "test@example.com")
        git(repo, "config", "user.name", "integrator")
        ensure_dirs(state)
        atomic_write_json(writer_file(state), {"authorized_host": socket.gethostname()})

        # 1) 非授权机拒绝 integrate
        r_nonauth = cmd_integrate(argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=None, approve_by=None, ignore_daily_cap=False,
            daily_deploy_limit=3, push=False, dry_run=False, lock_timeout=5, ingest_remote_branches=False,
            allow_nonlocal_writer_for_test=False))
        # 先临时改错授权名验证拒绝
        atomic_write_json(writer_file(state), {"authorized_host": "OTHER_HOST"})
        r_nonauth = cmd_integrate(argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=None, approve_by=None, ignore_daily_cap=False,
            daily_deploy_limit=3, push=False, dry_run=False, lock_timeout=5, ingest_remote_branches=False,
            allow_nonlocal_writer_for_test=False))
        ck("non_authorized_host_cannot_integrate", r_nonauth["decision"] == "REFUSED_NOT_AUTHORIZED_WRITER")
        atomic_write_json(writer_file(state), {"authorized_host": socket.gethostname()})

        # 2) precheck 每日上限 / run_id 幂等 / 时段门禁
        # 时段门禁测试必须与真实运行时刻无关：若在北京时间某个时段窗内（如 14:28~15:13）跑 selftest，
        # p1 会占掉该 slot，后续 pi/out_win 全被判 SKIPPED_SLOT_ALREADY_DONE。这里临时把 now_bj_naive
        # 固定到窗外时刻 03:00（仅 selftest 用，结束后恢复），使「窗内/窗外」断言结果确定。
        _orig_now_bj = globals()["now_bj_naive"]
        globals()["now_bj_naive"] = lambda: _orig_now_bj().replace(hour=3, minute=0, second=0, microsecond=0)

        def ns_pre(**kw):
            d = dict(state_dir=str(state), host="workbuddy", slot=None, slots="08:28,14:28,20:28", grace_minutes=45,
                     ignore_window=True, run_id=None, max_runs_per_day=3, max_insights_per_day=3)
            d.update(kw)
            return argparse.Namespace(**d)

        def finish_ok(rid, outcome="failed"):
            return cmd_finish_run(argparse.Namespace(state_dir=str(state), run_id=rid, outcome=outcome, note="selftest"))

        p1 = cmd_precheck(ns_pre())
        p1_dup = cmd_precheck(ns_pre(run_id=p1["run_id"]))
        finish_ok(p1["run_id"], "no_actionable_insight")
        p1_dup2 = cmd_precheck(ns_pre(run_id=p1["run_id"]))
        out_win = cmd_precheck(ns_pre(ignore_window=False, slot=None))
        for i in range(2):
            pi = cmd_precheck(ns_pre(run_id=str(uuid.uuid4())))
            finish_ok(pi["run_id"], "failed")
        p_over = cmd_precheck(ns_pre(run_id=str(uuid.uuid4())))
        ck("precheck_limits_window_and_idempotency",
           p1["decision"] == "GO" and p1_dup["decision"] == "GO" and p1_dup2["decision"] == "SKIPPED_DUPLICATE"
           and out_win["decision"] == "SKIPPED_OUTSIDE_WINDOW" and p_over["decision"] == "SKIPPED_DAILY_RUN_LIMIT",
           json.dumps({"p1": p1, "p1dup": p1_dup, "p1dup2": p1_dup2, "win": out_win, "over": p_over}, ensure_ascii=False))

        # 间隔模式（取消固定钟表窗口后默认）：按距上次 start 的间隔放行，受容差保护
        state_i = Path(td) / "state_interval"
        ns_i = lambda **kw: argparse.Namespace(
            state_dir=str(state_i), host="interval-host", slot=None, slots="", grace_minutes=45,
            min_interval_hours=2.5, ignore_window=False, run_id=None, max_runs_per_day=10, max_insights_per_day=10, **kw)
        pi1 = cmd_precheck(ns_i())
        cmd_finish_run(argparse.Namespace(state_dir=str(state_i), run_id=pi1["run_id"],
                                          outcome="no_actionable_insight", note="selftest"))
        pi2 = cmd_precheck(ns_i())
        rf = state_i / "runs.jsonl"
        irows = read_jsonl(rf)
        for r in irows:
            if r.get("event") == "start" and r.get("run_id") == pi1["run_id"]:
                r["ts"] = (dt.datetime.now() - dt.timedelta(hours=4)).isoformat(timespec="seconds")
        rf.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in irows) + "\n", encoding="utf-8")
        pi3 = cmd_precheck(ns_i())
        ck("precheck_interval_mode_uses_elapsed_time",
           pi1["slot"] == "interval-2.5h" and pi2["decision"] == "SKIPPED_TOO_SOON" and pi3["decision"] == "GO",
           json.dumps({"pi1": pi1, "pi2": pi2, "pi3": pi3}, ensure_ascii=False))

        # 心跳租约互斥 + 跨进程/跨线程原子 check-and-set（当日 run 上限隔离到独立 host 测）
        ns_host_b = lambda **kw: argparse.Namespace(**{**ns_pre().__dict__, "host": "doubao", **kw})
        ra = cmd_precheck(ns_host_b(run_id="lease-a"))
        p_busy = cmd_precheck(ns_host_b(run_id="lease-b"))
        finish_ok(ra["run_id"], "failed")
        rb = cmd_precheck(ns_host_b(run_id="lease-b"))
        finish_ok(rb["run_id"], "failed")
        # 两线程同时 precheck 同一新 host，只有一个能 GO
        ns_host_c = lambda **kw: argparse.Namespace(**{**ns_pre().__dict__, "host": "workbuddy", **kw})
        import concurrent.futures as _cf
        with _cf.ThreadPoolExecutor(max_workers=2) as ex:
            futs = [ex.submit(cmd_precheck, argparse.Namespace(**{**ns_pre().__dict__, "host": "conc-host", "run_id": f"cc-{i}"}))
                    for i in range(2)]
            cres = [f.result()["decision"] for f in futs]
        for cr in ("cc-0", "cc-1"):
            close_lease(state, cr)
        ck("heartbeat_lease_blocks_and_concurrent_precheck_atomic",
           p_busy["decision"] == "SKIPPED_ALREADY_RUNNING" and rb["decision"] == "GO"
           and sorted(cres) == ["GO", "SKIPPED_ALREADY_RUNNING"], json.dumps({"busy": p_busy, "rb": rb, "cres": cres}, ensure_ascii=False))
        globals()["now_bj_naive"] = _orig_now_bj  # 恢复真实时钟（仅上述时段门禁断言用固定窗外时刻）

        # 3) 问题池评分与权重
        pa = problem_add(state, {"source": "eval_ledger", "target_skill": "demo-skill", "observed_failure": "输出字段遗漏",
                                 "impact": 5, "frequency": 4, "evidence_strength": 5, "gap_relevance": 4, "verifiability": 5})
        pb = problem_add(state, {"source": "external_research", "target_skill": "demo-skill", "observed_failure": "外部统计理论",
                                 "impact": 2, "frequency": 1, "evidence_strength": 3, "gap_relevance": 1, "verifiability": 3})
        plist = list_problems(state)
        ck("problem_pool_priority_and_weights",
           pa["priority_score"] > pb["priority_score"] and plist[0]["problem_id"] == pa["problem_id"]
           and SOURCE_WEIGHTS["eval_ledger"] == 0.40 and SOURCE_WEIGHTS["external_research"] == 0.10)
        prob_id = pa["problem_id"]

        # 4) 1 insight 限制 + submit 幂等 + 测试缺失拒绝 VALIDATED
        base_sha = git(repo, "rev-parse", "origin/main")["stdout"].strip()
        prod_wt = t / "prod_wt"
        git(repo, "worktree", "add", "--detach", str(prod_wt), base_sha)
        (prod_wt / "meta" / "demo-skill" / "SKILL.md").write_text(
            "---\nname: demo-skill\ndescription: 处理演示任务。适用：演示场景。不适用：其他。\nversion: 1.0.1\nmodule: VI\nmodules: VI\n---\n# demo-skill\n直答。\n- 新规则：提交前核对字段完整性。\n",
            encoding="utf-8", newline="\n")
        mjson = t / "m1.json"
        atomic_write_json(mjson, {"run_id": "run-fixed-001", "insight_id": "ins-fixed-001", "insight_count": 1,
                                  "problem_id": prob_id, "base_commit_sha": base_sha, "change_kind": "behavior_rule",
                                  "title": "提交前核对字段完整性", "evidence_refs": ["https://example.com/ref1"],
                                  "evidence_text": "实测发现遗漏必填参数导致执行失败，补充前置字段核对规则。",
                                  "root_cause": "缺少前置参数核对步骤", "proposed_solution": "正文增加字段核对规则"})
        # insight_count=2 拒绝
        m2 = dict(read_json(mjson)); m2["insight_count"] = 2
        atomic_write_json(t / "m_multi.json", m2)
        s_multi2 = submit_candidate(argparse.Namespace(
            state_dir=str(state), manifest=str(t / "m_multi.json"), patch=None, worktree=str(prod_wt), run_id="r-multi2", insight_id=None,
            problem_id=prob_id, base_sha=base_sha, host="workbuddy", change_kind="behavior_rule", source_type="learning",
            title="x", summary="", evidence=[], evidence_text="", root_cause="", proposed_solution="", eval_suite="",
            max_insights_per_day=3))
        s1 = submit_candidate(argparse.Namespace(
            state_dir=str(state), manifest=str(mjson), patch=None, worktree=str(prod_wt), run_id="run-fixed-001", insight_id=None,
            problem_id=prob_id, base_sha=base_sha, host="workbuddy", change_kind="behavior_rule", source_type="learning",
            title="提交前核对字段完整性", summary="", evidence=[], evidence_text="", root_cause="", proposed_solution="", eval_suite="",
            max_insights_per_day=3))
        s1_dup = submit_candidate(argparse.Namespace(
            state_dir=str(state), manifest=str(mjson), patch=None, worktree=str(prod_wt), run_id="run-fixed-001", insight_id=None,
            problem_id=prob_id, base_sha=base_sha, host="workbuddy", change_kind="behavior_rule", source_type="learning",
            title="提交前核对字段完整性", summary="", evidence=[], evidence_text="", root_cause="", proposed_solution="", eval_suite="",
            max_insights_per_day=3))
        ck("submit_enforces_one_insight_and_run_idempotency",
           s_multi2["decision"] == "REJECTED_MULTI_INSIGHT" and s1["accepted"] and s1_dup["decision"] == "SKIPPED_DUPLICATE_RUN"
           and s1["candidate_id"] == s1_dup["candidate_id"])

        cid1 = s1["candidate_id"]
        v_no_test = validate_candidate(argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=cid1, model=None, test_timeout=120))
        ck("behavior_rule_without_test_cannot_be_validated", v_no_test["verdict"] == "REJECTED"
           and "无测试" in str(v_no_test.get("layers", {}).get("L4_execution_effectiveness", {})))

        # 5) 有 test_command 的候选走完整 L1-L5 → VALIDATED（独立验证进程内部执行） → integrate 本地 dry-run/真 commit 到本地 bare origin
        mtest = dict(read_json(mjson))
        mtest["run_id"] = "run-fixed-002"
        mtest["insight_id"] = "ins-fixed-002"
        mtest["test_command"] = [sys.executable, "-c",
                                 "import pathlib,sys; t=pathlib.Path('meta/demo-skill/SKILL.md').read_text(encoding='utf-8'); sys.exit(0 if '核对字段完整性' in t else 1)"]
        atomic_write_json(t / "m2.json", mtest)
        s2 = submit_candidate(argparse.Namespace(
            state_dir=str(state), manifest=str(t / "m2.json"), patch=None, worktree=str(prod_wt), run_id="run-fixed-002", insight_id=None,
            problem_id=prob_id, base_sha=base_sha, host="workbuddy", change_kind="behavior_rule", source_type="learning",
            title="提交前核对字段完整性", summary="", evidence=[], evidence_text="", root_cause="", proposed_solution="", eval_suite="",
            max_insights_per_day=3))
        cid2 = s2["candidate_id"]
        v2 = validate_candidate(argparse.Namespace(state_dir=str(state), repo=str(repo), candidate_id=cid2, model=None, test_timeout=120))
        # 仓库含两个不同版本 demo-skill？只有 demo-skill 一个技能，verify_skill_index 不存在于 fixture 根跳过
        ck("independent_validation_passes_with_real_test", v2["verdict"] == "VALIDATED", json.dumps(v2.get("layers", {}), ensure_ascii=False)[-500:])

        # 未授权 approve-by 的 behavior_rule 被拦截
        int_no_appr = integrate_one(argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=cid2, approve_by=None, ignore_daily_cap=False,
            daily_deploy_limit=3, push=False, dry_run=True, lock_timeout=5), state, repo, cid2)
        ck("integrate_requires_approve_by_for_behavior_rule", int_no_appr.get("decision") == "BLOCKED_NEEDS_APPROVE_BY")

        # dry-run 入库核验（不 push 到 origin）：commit 创建且带正式轮号，候选仍 APPROVED_TO_MERGE
        int_dry = integrate_one(argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=cid2, approve_by="policy:test", ignore_daily_cap=False,
            daily_deploy_limit=3, push=False, dry_run=True, lock_timeout=5), state, repo, cid2)
        ck("integrate_dry_run_assigns_official_round_without_pushing",
           int_dry.get("decision") == "DRY_RUN_VERIFIED" and int_dry.get("round_id") == "r1636", str(int_dry))

        # 真 push 一次到本地 bare origin（测试 ff + ls-remote 核实 + 本地 checkout ff）
        int_push = integrate_one(argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=cid2, approve_by="policy:test", ignore_daily_cap=False,
            daily_deploy_limit=3, push=True, dry_run=False, lock_timeout=5), state, repo, cid2)
        remote_sha = git(repo, "ls-remote", "origin", "refs/heads/main")["stdout"].split()[0]
        origin_co_files = git(repo, "show", "--name-only", "--pretty=format:", remote_sha)["stdout"]
        ck("integrate_push_deploys_once_and_writes_formal_record",
           int_push.get("decision") == "DEPLOYED" and remote_sha == int_push["commit_sha"]
           and "_learning_manifest.json" not in origin_co_files and "memory/co-learn/workbuddy/" in origin_co_files,
           str(int_push))

        # 再次 integrate 同一候选：幂等不新增 commit
        before_sha = git(repo, "ls-remote", "origin", "refs/heads/main")["stdout"].split()[0]
        int_again = integrate_one(argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=cid2, approve_by="policy:test", ignore_daily_cap=False,
            daily_deploy_limit=3, push=True, dry_run=False, lock_timeout=5), state, repo, cid2)
        after_sha = git(repo, "ls-remote", "origin", "refs/heads/main")["stdout"].split()[0]
        ck("integrate_idempotent_no_second_commit",
           before_sha == after_sha and int_again.get("decision") in ("ALREADY_DEPLOYED",), str(int_again))

        # 6) 实际使用追踪：不足 3 独立任务不进 PROVEN；重复同 task_id 不计；≥3 且无回归才进 PROVEN
        _push_sha, _push_rid = int_push["commit_sha"], int_push["round_id"]
        u1 = track_usage(state, "ins-fixed-002", "task-1", "positive", commit_sha=_push_sha, deployment_id=_push_rid)
        u1_rep = track_usage(state, "ins-fixed-002", "task-1", "positive", commit_sha=_push_sha, deployment_id=_push_rid)
        u2 = track_usage(state, "ins-fixed-002", "task-2", "positive", commit_sha=_push_sha, deployment_id=_push_rid)
        u3 = track_usage(state, "ins-fixed-002", "task-3", "positive", commit_sha=_push_sha, deployment_id=_push_rid)
        ck("proven_requires_3_distinct_real_tasks_zero_regression",
           u1["status"] == "DEPLOYED" and u1_rep["usage_count"] == 1 and u2["status"] == "DEPLOYED" and u3["status"] == "PROVEN")

        # 6a) 新增语义：unknown 不计数 / 版本绑定 fail-closed / event_id 与 task_id 幂等 / regression 回退 / trace-proven 只读链路
        synth_sha = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
        synth_rid = "r9001"
        ins_syn = "ins-usage-synth-001"

        def mk_usage_cand(cid, insight_id, status="DEPLOYED", sha=synth_sha, rid=synth_rid):
            cdp = state / "candidates" / cid
            cdp.mkdir(parents=True, exist_ok=True)
            atomic_write_json(cdp / "manifest.json", {"insight_id": insight_id, "title": "usage synth", "created_at": now_iso()})
            atomic_write_json(cdp / "state.json", {
                "insight_id": insight_id, "status": status, "deployment_commit_sha": sha, "round_id": rid,
                "usage_count": 0, "positive_effect_count": 0, "regression_count": 0,
                "task_results": [], "history": []})
            atomic_write_json(cdp / "validation_report.json", {
                "candidate_id": cid, "verdict": "VALIDATED", "ts": now_iso(),
                "independent_from_generator": True, "layers": {}})
            return cdp

        mk_usage_cand("cand-usage-synth", ins_syn)
        r_unk0 = track_usage(state, ins_syn, "syn-unk-0", "unknown", commit_sha=synth_sha, deployment_id=synth_rid)
        r_pos1 = track_usage(state, ins_syn, "syn-t1", "positive", commit_sha=synth_sha, deployment_id=synth_rid)
        r_pos2 = track_usage(state, ins_syn, "syn-t2", "positive", commit_sha=synth_sha, deployment_id=synth_rid)
        r_unk1 = track_usage(state, ins_syn, "syn-unk-1", "unknown", commit_sha=synth_sha, deployment_id=synth_rid)
        ck("usage_unknown_records_event_without_positive_count_or_proven",
           r_unk0["ok"] and r_unk0["positive_effect_count"] == 0 and r_unk0["status"] == "DEPLOYED"
           and r_unk1["ok"] and r_unk1["positive_effect_count"] == 2 and r_unk1["usage_count"] == 2
           and r_unk1["status"] == "DEPLOYED",
           json.dumps({"unk0": r_unk0, "unk1": r_unk1}, ensure_ascii=False)[:600])

        r_bad_c = track_usage(state, ins_syn, "syn-bad-c", "positive", commit_sha="0" * 40, deployment_id=synth_rid)
        r_bad_d = track_usage(state, ins_syn, "syn-bad-d", "positive", commit_sha=synth_sha, deployment_id="r9999")
        r_miss = track_usage(state, ins_syn, "syn-miss", "positive")
        st_rej = load_state(state, "cand-usage-synth")
        ul_syn = [e for e in read_jsonl(state / "usage_ledger.jsonl") if e.get("candidate_id") == "cand-usage-synth"]
        rej_rows = [e for e in ul_syn if e.get("decision") == "REJECTED_BINDING" and e.get("recorded") is False]
        ck("usage_binding_commit_mismatch_rejected",
           r_bad_c["ok"] is False and r_bad_c.get("decision") == "REJECTED_BINDING"
           and r_bad_c.get("error_code") == "REJECTED_COMMIT_MISMATCH"
           and st_rej.get("positive_effect_count") == 2,
           json.dumps(r_bad_c, ensure_ascii=False)[:600])
        ck("usage_binding_deployment_mismatch_rejected",
           r_bad_d["ok"] is False and r_bad_d.get("decision") == "REJECTED_BINDING"
           and r_bad_d.get("error_code") == "REJECTED_DEPLOYMENT_MISMATCH"
           and st_rej.get("positive_effect_count") == 2,
           json.dumps(r_bad_d, ensure_ascii=False)[:600])
        ck("usage_binding_missing_fail_closed_and_ledger_records_reason",
           r_miss["ok"] is False and r_miss.get("decision") == "REJECTED_BINDING"
           and "REJECTED_MISSING_COMMIT_SHA" in r_miss.get("error_codes", [])
           and "REJECTED_MISSING_DEPLOYMENT_ID" in r_miss.get("error_codes", [])
           and st_rej.get("positive_effect_count") == 2 and st_rej.get("usage_count") == 2
           and st_rej.get("status") == "DEPLOYED"
           and len(rej_rows) == 3
           and all(str(e.get("recorded_at", "")).endswith("Z") and e.get("error_code") for e in rej_rows),
           json.dumps({"miss": r_miss, "rej": len(rej_rows)}, ensure_ascii=False)[:600])

        r_ev1 = track_usage(state, ins_syn, "syn-t3", "positive", event_id="ev-dup-1",
                            commit_sha="  " + synth_sha[:12].upper() + " ", deployment_id=synth_rid)
        st_ev1 = load_state(state, "cand-usage-synth")
        ledger_n_after_ev1 = len(read_jsonl(state / "usage_ledger.jsonl"))
        r_ev_dup = track_usage(state, ins_syn, "syn-t3", "positive", event_id="ev-dup-1",
                               commit_sha=synth_sha, deployment_id=synth_rid)
        st_ev_dup = load_state(state, "cand-usage-synth")
        ledger_n_after_dup = len(read_jsonl(state / "usage_ledger.jsonl"))
        ck("usage_prefix_sha_binding_and_event_id_dedup",
           r_ev1["ok"] and r_ev1["status"] == "PROVEN" and r_ev1["positive_effect_count"] == 3
           and r_ev_dup.get("duplicate") is True and r_ev_dup.get("decision") == "DUPLICATE"
           and r_ev_dup.get("duplicate_reason") == "event_id"
           and st_ev_dup.get("positive_effect_count") == 3 and st_ev_dup.get("usage_count") == 3
           and st_ev_dup.get("status") == "PROVEN" and ledger_n_after_dup == ledger_n_after_ev1,
           json.dumps({"ev1": r_ev1, "dup": r_ev_dup}, ensure_ascii=False)[:600])

        r_t_dup = track_usage(state, ins_syn, "syn-t3", "positive", event_id="ev-dup-2",
                              commit_sha=synth_sha, deployment_id=synth_rid)
        st_t_dup = load_state(state, "cand-usage-synth")
        ck("usage_task_id_dedup_no_double_count",
           r_t_dup.get("duplicate") is True and r_t_dup.get("decision") == "DUPLICATE"
           and r_t_dup.get("duplicate_reason") == "task_id"
           and st_t_dup.get("positive_effect_count") == 3 and st_t_dup.get("usage_count") == 3
           and len(read_jsonl(state / "usage_ledger.jsonl")) == ledger_n_after_dup,
           json.dumps(r_t_dup, ensure_ascii=False)[:600])

        r_unk2 = track_usage(state, ins_syn, "syn-unk-2", "unknown", commit_sha=synth_sha, deployment_id=synth_rid)
        st_unk2 = load_state(state, "cand-usage-synth")
        ck("usage_unknown_on_proven_never_changes_status",
           r_unk2["ok"] and r_unk2["status"] == "PROVEN" and r_unk2["positive_effect_count"] == 3
           and st_unk2.get("status") == "PROVEN" and st_unk2.get("positive_effect_count") == 3
           and st_unk2.get("usage_count") == 3,
           json.dumps(r_unk2, ensure_ascii=False)[:600])

        r_reg = track_usage(state, ins_syn, "syn-reg-1", "regression", commit_sha=synth_sha, deployment_id=synth_rid)
        st_reg = load_state(state, "cand-usage-synth")
        ck("usage_regression_rolls_back_proven",
           r_reg["ok"] and r_reg["status"] == "DEPLOYED" and st_reg.get("review_flag") is True
           and st_reg.get("regression_count") == 1 and st_reg.get("positive_effect_count") == 3,
           json.dumps(r_reg, ensure_ascii=False)[:600])

        # trace-proven：已 PROVEN 的 cid2 完整链 + 只读（文件内容与 mtime 不变）
        snap_paths = [cand_dir(state, cid2) / "state.json", state / "usage_ledger.jsonl",
                      cand_dir(state, cid2) / "validation_report.json"]
        before_snap = {str(p): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
                       for p in snap_paths if p.exists()}
        tr_cid2 = trace_proven(state, cid2)
        after_snap = {str(p): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
                      for p in snap_paths if p.exists()}
        tr_steps = {s.get("step"): s.get("ok") for s in tr_cid2.get("chain", [])}
        ck("trace_proven_complete_chain_and_readonly",
           tr_cid2.get("found") is True and tr_cid2.get("trace_complete") is True
           and tr_cid2.get("status") == "PROVEN" and tr_cid2.get("missing_links") == []
           and all(tr_steps.get(k) is True for k in (
               "candidate_id", "commit_sha", "deployment_id(round_id)", "positive_tasks",
               "usage_records", "validation_record", "status"))
           and set(tr_cid2.get("positive_task_ids", [])) == {"task-1", "task-2", "task-3"}
           and tr_cid2.get("deployment_commit_sha") == _push_sha.strip().lower()
           and tr_cid2.get("round_id") == _push_rid
           and before_snap == after_snap,
           json.dumps({"steps": tr_steps, "missing": tr_cid2.get("missing_links")}, ensure_ascii=False)[:600])

        mk_usage_cand("cand-usage-nonproven", "ins-usage-synth-002", status="DEPLOYED", sha=None, rid=None)
        tr_np = trace_proven(state, "cand-usage-nonproven")
        tr_missing = trace_proven(state, "cand-does-not-exist")
        ml = tr_np.get("missing_links") or []
        ck("trace_proven_reports_missing_links_for_non_proven",
           tr_np.get("found") is True and tr_np.get("trace_complete") is False
           and "commit_sha" in ml and any("deployment_id" in x for x in ml)
           and any("positive_tasks" in x for x in ml) and any("usage_record" in x for x in ml)
           and any("status" in x for x in ml)
           and tr_missing.get("found") is False and tr_missing.get("missing_links") == ["candidate_id"],
           json.dumps({"np_missing": ml, "missing": tr_missing}, ensure_ascii=False)[:600])

        # 6b) 红队回归：去重语义/门槛下限/数值校验/regression 绑定与重部署/legacy grandfather/崩溃一致性/歧义/路径安全/unknown staleness
        # R9: 同 event_id 不同 payload → REJECTED_EVENT_CONFLICT，不改 state
        mk_usage_cand("cand-usage-reg", "ins-usage-reg-001")
        r_ev_f = track_usage(state, "ins-usage-reg-001", "T1", "positive", event_id="E-conf",
                             commit_sha=synth_sha, deployment_id=synth_rid)
        st_conf_before = load_state(state, "cand-usage-reg")
        r_conf = track_usage(state, "ins-usage-reg-001", "T2", "positive", event_id="E-conf",
                             commit_sha=synth_sha, deployment_id=synth_rid)
        st_conf_after = load_state(state, "cand-usage-reg")
        ck("usage_event_id_conflict_rejected_no_state_change",
           r_ev_f["ok"] and r_conf.get("ok") is False and r_conf.get("decision") == "REJECTED_EVENT_CONFLICT"
           and r_conf.get("error_code") == "EVENT_CONFLICT"
           and st_conf_after == st_conf_before
           and st_conf_after.get("usage_count") == 1 and len(st_conf_after.get("task_results", [])) == 1,
           json.dumps(r_conf, ensure_ascii=False)[:600])

        # R1c: unknown 先到后同 task positive 必须可记录并计正向（且 unknown 不计 usage_count）
        mk_usage_cand("cand-usage-unkpos", "ins-usage-unkpos-001")
        r_up_unk = track_usage(state, "ins-usage-unkpos-001", "same-task", "unknown",
                               commit_sha=synth_sha, deployment_id=synth_rid)
        r_up_pos = track_usage(state, "ins-usage-unkpos-001", "same-task", "positive",
                               commit_sha=synth_sha, deployment_id=synth_rid)
        st_up = load_state(state, "cand-usage-unkpos")
        ck("usage_unknown_then_same_task_positive_recorded_and_counted",
           r_up_unk["ok"] and r_up_unk["usage_count"] == 0
           and r_up_pos["ok"] and r_up_pos.get("duplicate") is not True
           and r_up_pos["positive_effect_count"] == 1 and r_up_pos["usage_count"] == 1
           and st_up.get("positive_effect_count") == 1 and st_up.get("usage_count") == 1
           and st_up.get("status") == "DEPLOYED",
           json.dumps({"unk": r_up_unk, "pos": r_up_pos}, ensure_ascii=False)[:600])

        # R1: regression 不被同 task_id 去重吞掉，落账并回退；同 event_id 幂等 duplicate；新 event_id 记录不 duplicate
        mk_usage_cand("cand-usage-regrow", "ins-usage-regrow-001")
        for _t in ("T1", "T2", "T3"):
            track_usage(state, "ins-usage-regrow-001", _t, "positive", commit_sha=synth_sha, deployment_id=synth_rid)
        r_rr = track_usage(state, "ins-usage-regrow-001", "T1", "regression", event_id="E-reg-1",
                           commit_sha=synth_sha, deployment_id=synth_rid)
        st_rr1 = load_state(state, "cand-usage-regrow")
        r_rr_dup = track_usage(state, "ins-usage-regrow-001", "T1", "regression", event_id="E-reg-1",
                               commit_sha=synth_sha, deployment_id=synth_rid)
        st_rr2 = load_state(state, "cand-usage-regrow")
        r_rr_new = track_usage(state, "ins-usage-regrow-001", "T1", "regression", event_id="E-reg-2",
                               commit_sha=synth_sha, deployment_id=synth_rid)
        st_rr3 = load_state(state, "cand-usage-regrow")
        ck("usage_regression_not_swallowed_by_task_id_and_new_event_id_records",
           r_rr["ok"] and r_rr.get("duplicate") is not True and r_rr.get("decision") == "ROLLED_BACK_TO_DEPLOYED"
           and st_rr1.get("status") == "DEPLOYED" and st_rr1.get("review_flag") is True
           and st_rr1.get("regression_count") == 1 and st_rr1.get("positive_effect_count") == 3
           and r_rr_dup.get("ok") and r_rr_dup.get("duplicate") is True and r_rr_dup.get("duplicate_reason") == "event_id"
           and st_rr2 == st_rr1
           and r_rr_new["ok"] and r_rr_new.get("duplicate") is not True and r_rr_new.get("decision") == "RECORDED"
           and st_rr3.get("regression_count") == 2 and st_rr3.get("status") == "DEPLOYED",
           json.dumps({"reg": r_rr, "dup": r_rr_dup, "new": r_rr_new}, ensure_ascii=False)[:700])

        # R2: min_proven_tasks 硬下限 3（API / CLI / trace_proven 全部 clamp 为 3）
        mk_usage_cand("cand-usage-minfloor-api", "ins-usage-minfloor-api")
        mf1 = track_usage(state, "ins-usage-minfloor-api", "M1", "positive", min_proven_tasks=1,
                          commit_sha=synth_sha, deployment_id=synth_rid)
        mf2 = track_usage(state, "ins-usage-minfloor-api", "M2", "positive", min_proven_tasks=0,
                          commit_sha=synth_sha, deployment_id=synth_rid)
        st_mf_api = load_state(state, "cand-usage-minfloor-api")
        mk_usage_cand("cand-usage-minfloor-cli", "ins-usage-minfloor-cli")
        cli_mf = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--state-dir", str(state), "track-usage",
             "--insight-id", "ins-usage-minfloor-cli", "--task-id", "M-cli", "--outcome", "positive",
             "--commit-sha", synth_sha, "--deployment-id", synth_rid, "--min-proven-tasks", "1"],
            capture_output=True, text=True, encoding="utf-8")
        st_mf_cli = load_state(state, "cand-usage-minfloor-cli")
        tr_mf = trace_proven(state, "cand-usage-minfloor-cli", min_proven_tasks=1)
        mf_pos_step = next((s for s in tr_mf.get("chain", []) if s.get("step") == "positive_tasks"), {})
        ck("usage_min_proven_tasks_floor_3_api_cli_trace",
           mf1["ok"] and mf1["status"] == "DEPLOYED" and mf1.get("min_proven_tasks") == 3
           and mf2["ok"] and mf2["status"] == "DEPLOYED"
           and st_mf_api.get("status") == "DEPLOYED" and st_mf_api.get("positive_effect_count") == 2
           and cli_mf.returncode == 0 and st_mf_cli.get("status") == "DEPLOYED"
           and st_mf_cli.get("positive_effect_count") == 1
           and mf_pos_step.get("required") == 3 and mf_pos_step.get("count") == 1
           and mf_pos_step.get("ok") is False and tr_mf.get("required_positive_tasks") == 3,
           json.dumps({"mf1": mf1.get("status"), "cli_rc": cli_mf.returncode,
                       "trace_req": mf_pos_step.get("required")}, ensure_ascii=False)[:600])

        # R3: 数值/布尔度量校验：非法类型 REJECTED_INVALID_METRIC，不写 state/ledger；CLI nan/inf/-5 exit 1；atomic_write_json NaN 兜底
        mk_usage_cand("cand-usage-metric", "ins-usage-metric-001")
        sp_metric = cand_dir(state, "cand-usage-metric") / "state.json"
        metric_before = sp_metric.read_text(encoding="utf-8")
        metric_rows_before = len(read_jsonl(state / "usage_ledger.jsonl"))
        bad_metrics = [
            track_usage(state, "ins-usage-metric-001", "bad-tok-nan", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, tokens=float("nan")),
            track_usage(state, "ins-usage-metric-001", "bad-tok-neg", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, tokens=-5),
            track_usage(state, "ins-usage-metric-001", "bad-wall-neg", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, wall_clock_sec=-1.5),
            track_usage(state, "ins-usage-metric-001", "bad-wall-inf", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, wall_clock_sec=float("inf")),
            track_usage(state, "ins-usage-metric-001", "bad-human", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, human_intervention="maybe"),
            track_usage(state, "ins-usage-metric-001", "bad-rework", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, rework=2),
        ]
        metric_after = sp_metric.read_text(encoding="utf-8")
        nan_file = state / "atomic-nan-check.json"
        nan_guard_ok = False
        try:
            atomic_write_json(nan_file, {"x": float("nan")})
        except (ValueError, TypeError):
            nan_guard_ok = True
        ck("usage_invalid_metrics_rejected_without_writes_and_atomic_nan_guard",
           all(x.get("ok") is False and x.get("decision") == "REJECTED_INVALID_METRIC"
               and x.get("error_code") == "INVALID_METRIC" for x in bad_metrics)
           and metric_after == metric_before and "NaN" not in metric_after
           and len(read_jsonl(state / "usage_ledger.jsonl")) == metric_rows_before
           and nan_guard_ok and not nan_file.exists(),
           json.dumps({"decisions": [x.get("decision") for x in bad_metrics],
                       "nan_guard": nan_guard_ok}, ensure_ascii=False)[:600])
        cli_bad_rcs = []
        for _extra in (["--tokens", "nan"], ["--tokens", "-5"], ["--wall-clock-sec", "nan"],
                       ["--wall-clock-sec", "inf"], ["--human-intervention", "maybe"]):
            _cp = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "--state-dir", str(state), "track-usage",
                 "--insight-id", "ins-usage-metric-001", "--task-id", "bad-cli", "--outcome", "positive",
                 "--commit-sha", synth_sha, "--deployment-id", synth_rid, *_extra],
                capture_output=True, text=True, encoding="utf-8")
            cli_bad_rcs.append(_cp.returncode)
        ck("usage_cli_invalid_metrics_exit_1_no_state_change",
           all(rc == 1 for rc in cli_bad_rcs)
           and sp_metric.read_text(encoding="utf-8") == metric_before
           and len(read_jsonl(state / "usage_ledger.jsonl")) == metric_rows_before,
           json.dumps({"cli_rcs": cli_bad_rcs}, ensure_ascii=False)[:300])

        # R8/R4 前置: regression 版本绑定 fail-closed 不降级
        mk_usage_cand("cand-usage-regbind", "ins-usage-regbind-001")
        for _t in ("T1", "T2", "T3"):
            track_usage(state, "ins-usage-regbind-001", _t, "positive", commit_sha=synth_sha, deployment_id=synth_rid)
        rb_bad = track_usage(state, "ins-usage-regbind-001", "R-bad", "regression",
                             commit_sha="f" * 40, deployment_id=synth_rid)
        rb_missing = track_usage(state, "ins-usage-regbind-001", "R-miss", "regression")
        st_rb = load_state(state, "cand-usage-regbind")
        ck("usage_regression_binding_fail_closed_no_demotion",
           rb_bad.get("ok") is False and rb_bad.get("decision") == "REJECTED_BINDING"
           and rb_bad.get("error_code") == "REJECTED_COMMIT_MISMATCH"
           and rb_missing.get("ok") is False and rb_missing.get("decision") == "REJECTED_BINDING"
           and st_rb.get("status") == "PROVEN" and st_rb.get("regression_count") == 0
           and st_rb.get("positive_effect_count") == 3 and st_rb.get("review_flag") is not True,
           json.dumps({"bad": rb_bad, "miss": rb_missing}, ensure_ascii=False)[:600])

        # R4/ATK-05: redeploy 后 regression_count 仅统计当前部署绑定一致的 regression，新证据可重新 PROVEN
        sha_new = "d" * 40
        rid_new = "r9200"
        mk_usage_cand("cand-usage-redeploy", "ins-usage-redeploy-001")
        for _t in ("T1", "T2", "T3"):
            track_usage(state, "ins-usage-redeploy-001", _t, "positive", commit_sha=synth_sha, deployment_id=synth_rid)
        rd_reg = track_usage(state, "ins-usage-redeploy-001", "T-reg", "regression",
                             commit_sha=synth_sha, deployment_id=synth_rid)
        st_rd = load_state(state, "cand-usage-redeploy")
        st_rd["deployment_commit_sha"] = sha_new
        st_rd["round_id"] = rid_new
        atomic_write_json(cand_dir(state, "cand-usage-redeploy") / "state.json", st_rd)
        rd_n1 = track_usage(state, "ins-usage-redeploy-001", "N1", "positive", commit_sha=sha_new, deployment_id=rid_new)
        rd_n2 = track_usage(state, "ins-usage-redeploy-001", "N2", "positive", commit_sha=sha_new, deployment_id=rid_new)
        rd_n3 = track_usage(state, "ins-usage-redeploy-001", "N3", "positive", commit_sha=sha_new, deployment_id=rid_new)
        st_rd_final = load_state(state, "cand-usage-redeploy")
        ck("usage_redeploy_regression_filtered_allows_reproven",
           rd_reg["ok"] and rd_reg.get("decision") == "ROLLED_BACK_TO_DEPLOYED"
           and rd_n1["ok"] and rd_n1.get("regression_count") == 0 and rd_n1.get("positive_effect_count") == 1
           and rd_n2.get("status") == "DEPLOYED" and rd_n2.get("positive_effect_count") == 2
           and rd_n3.get("status") == "PROVEN" and rd_n3.get("positive_effect_count") == 3
           and st_rd_final.get("status") == "PROVEN" and st_rd_final.get("regression_count") == 0
           and st_rd_final.get("positive_effect_count") == 3,
           json.dumps({"reg": rd_reg.get("decision"), "n1": rd_n1, "n3": rd_n3}, ensure_ascii=False)[:700])

        # ATK-06/08（P0-4 改）: legacy PROVEN state 的旧格式行不再计入 PROVEN 正向；trace 单独列出并注明不计入
        def mk_legacy_proven(cid, insight_id, extra_rows=None):
            cdp = state / "candidates" / cid
            cdp.mkdir(parents=True, exist_ok=True)
            legacy_rows = [
                {"task_id": "task-leg-1", "outcome": "positive", "ts": "2026-12-29T12:34:04", "note": "legacy 1"},
                {"task_id": "task-leg-2", "outcome": "positive", "ts": "2026-12-29T12:34:05", "note": "legacy 2"},
                {"task_id": "task-leg-3", "outcome": "positive", "ts": "2026-12-29T12:34:06", "note": "legacy 3"},
            ] + list(extra_rows or [])
            atomic_write_json(cdp / "manifest.json", {
                "schema_version": "wb.learning.manifest.v1", "candidate_id": cid, "insight_id": insight_id,
                "round_id": None, "created_at": "2026-12-29T11:43:53", "title": "legacy shape"})
            atomic_write_json(cdp / "state.json", {
                "status": "PROVEN", "candidate_id": cid, "insight_id": insight_id, "run_id": "legacy-run",
                "usage_count": 3, "positive_effect_count": 3, "regression_count": 0,
                "task_results": legacy_rows, "created_at": "2026-12-29T11:43:53",
                "history": [{"from": "DEPLOYED", "to": "PROVEN", "ts": "2026-12-29T12:34:06",
                             "actor": "usage-tracker", "reason": "legacy"}],
                "round_id": synth_rid, "deployment_commit_sha": synth_sha, "merge_status": "merged",
                "prepared_push": {"commit_sha": synth_sha, "round_id": synth_rid}})
            atomic_write_json(cdp / "validation_report.json", {
                "candidate_id": cid, "verdict": "VALIDATED", "ts": "2026-12-29T12:00:00",
                "independent_from_generator": True})
            return cdp

        cdp_leg = mk_legacy_proven("cand-usage-legacy", "ins-usage-legacy-001")
        sp_leg = cdp_leg / "state.json"
        leg_before_bytes = sp_leg.read_bytes()
        tr_leg_before = trace_proven(state, "cand-usage-legacy")
        leg_after_trace_bytes = sp_leg.read_bytes()
        leg_add = track_usage(state, "ins-usage-legacy-001", "new-bound-task", "positive",
                              commit_sha=synth_sha, deployment_id=synth_rid)
        st_leg = load_state(state, "cand-usage-legacy")
        tr_leg_after = trace_proven(state, "cand-usage-legacy")
        ck("usage_legacy_rows_excluded_from_proven_count_and_trace",
           tr_leg_before.get("trace_complete") is False and tr_leg_before.get("status") == "PROVEN"
           and tr_leg_before.get("positive_task_ids", []) == []
           and set(tr_leg_before.get("legacy_excluded_positive_task_ids", [])) == {"task-leg-1", "task-leg-2", "task-leg-3"}
           and leg_after_trace_bytes == leg_before_bytes
           and leg_add["ok"] and st_leg.get("positive_effect_count") == 1 and st_leg.get("usage_count") == 4
           and tr_leg_after.get("trace_complete") is False
           and set(tr_leg_after.get("positive_task_ids", [])) == {"new-bound-task"},
           json.dumps({"before_missing": tr_leg_before.get("missing_links"),
                       "after": {"pos": st_leg.get("positive_effect_count"),
                                 "missing": tr_leg_after.get("missing_links")}},
                      ensure_ascii=False)[:600])

        mk_legacy_proven("cand-usage-legacy-conflict", "ins-usage-legacy-002", extra_rows=[
            {"task_id": "conflict-row", "outcome": "positive", "ts": "2026-12-29T12:34:07",
             "commit_sha": "f" * 40, "deployment_id": synth_rid}])
        conf_unk = track_usage(state, "ins-usage-legacy-002", "legacy-unk", "unknown",
                               commit_sha=synth_sha, deployment_id=synth_rid)
        st_leg_conf = load_state(state, "cand-usage-legacy-conflict")
        tr_leg_conf = trace_proven(state, "cand-usage-legacy-conflict")
        ck("usage_explicit_conflict_binding_excluded_from_grandfather",
           conf_unk["ok"] and st_leg_conf.get("positive_effect_count") == 0
           and st_leg_conf.get("usage_count") == 3
           and "conflict-row" not in tr_leg_conf.get("positive_task_ids", [])
           and tr_leg_conf.get("trace_complete") is False,
           json.dumps({"pos": st_leg_conf.get("positive_effect_count"),
                       "trace": tr_leg_conf.get("positive_task_ids"),
                       "missing": tr_leg_conf.get("missing_links")}, ensure_ascii=False)[:600])

        # ATK-07 崩溃一致性：ledger 写失败 → 无残留；state 写失败 → 重试从 ledger 补写 state 收敛
        mk_usage_cand("cand-usage-crash-ledger", "ins-usage-crash-ledger")
        _orig_append = globals()["append_jsonl"]
        def _boom_ledger(path, obj):
            if Path(path).name == "usage_ledger.jsonl":
                raise OSError("simulated ledger write crash")
            return _orig_append(path, obj)
        globals()["append_jsonl"] = _boom_ledger
        crashed_l = False
        try:
            track_usage(state, "ins-usage-crash-ledger", "T-crash-l", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, event_id="E-crash-l")
        except OSError:
            crashed_l = True
        finally:
            globals()["append_jsonl"] = _orig_append
        st_cl_mid = load_state(state, "cand-usage-crash-ledger")
        retry_l = track_usage(state, "ins-usage-crash-ledger", "T-crash-l", "positive",
                              commit_sha=synth_sha, deployment_id=synth_rid, event_id="E-crash-l")
        st_cl_end = load_state(state, "cand-usage-crash-ledger")
        ck("usage_crash_on_ledger_write_retry_converges",
           crashed_l and st_cl_mid.get("task_results") == []
           and retry_l["ok"] and retry_l.get("duplicate") is not True
           and len(st_cl_end.get("task_results", [])) == 1
           and st_cl_end.get("positive_effect_count") == 1 and st_cl_end.get("usage_count") == 1,
           json.dumps({"retry": retry_l, "st": st_cl_end.get("usage_count")}, ensure_ascii=False)[:500])

        mk_usage_cand("cand-usage-crash-state", "ins-usage-crash-state")
        _orig_atomic = globals()["atomic_write_json"]
        def _boom_state(path, obj):
            if Path(path).name == "state.json":
                raise OSError("simulated state write crash")
            return _orig_atomic(path, obj)
        globals()["atomic_write_json"] = _boom_state
        crashed_s = False
        try:
            track_usage(state, "ins-usage-crash-state", "T-crash-s", "positive", commit_sha=synth_sha,
                        deployment_id=synth_rid, event_id="E-crash-s")
        except OSError:
            crashed_s = True
        finally:
            globals()["atomic_write_json"] = _orig_atomic
        st_cs_mid = load_state(state, "cand-usage-crash-state")
        ul_cs_mid = [e for e in read_jsonl(state / "usage_ledger.jsonl")
                     if e.get("candidate_id") == "cand-usage-crash-state"]
        retry_s = track_usage(state, "ins-usage-crash-state", "T-crash-s", "positive",
                              commit_sha=synth_sha, deployment_id=synth_rid, event_id="E-crash-s")
        st_cs_end = load_state(state, "cand-usage-crash-state")
        tr_cs = trace_proven(state, "cand-usage-crash-state")
        ul_cs_end = [e for e in read_jsonl(state / "usage_ledger.jsonl")
                     if e.get("candidate_id") == "cand-usage-crash-state"]
        ck("usage_crash_on_state_write_retry_reconciles_from_ledger",
           crashed_s and st_cs_mid.get("task_results") == []
           and len(ul_cs_mid) == 1 and ul_cs_mid[0].get("recorded") is True
           and retry_s["ok"] and retry_s.get("duplicate") is True
           and retry_s.get("duplicate_reason") == "event_id"
           and len(st_cs_end.get("task_results", [])) == 1
           and st_cs_end.get("positive_effect_count") == 1 and st_cs_end.get("usage_count") == 1
           and len(ul_cs_end) == 1
           and not any("usage_record" in m for m in tr_cs.get("missing_links", [])),
           json.dumps({"retry": retry_s, "missing": tr_cs.get("missing_links")},
                      ensure_ascii=False)[:600])

        # 旧实现残留：state 已有事件而 ledger 缺 → duplicate 返回前补写 ledger
        mk_usage_cand("cand-usage-oldstate", "ins-usage-oldstate-001")
        st_os = load_state(state, "cand-usage-oldstate")
        st_os["task_results"] = [{
            "task_id": "T-old", "outcome": "positive", "ts": now_iso(), "note": "",
            "event_id": "E-old", "commit_sha": synth_sha, "deployment_id": synth_rid,
            "binding_ok": True, "binding_status": "matched", "recorded_at": utc_now_iso()}]
        st_os["usage_count"] = 1
        st_os["positive_effect_count"] = 1
        st_os["regression_count"] = 0
        atomic_write_json(cand_dir(state, "cand-usage-oldstate") / "state.json", st_os)
        retry_os = track_usage(state, "ins-usage-oldstate-001", "T-old", "positive",
                               commit_sha=synth_sha, deployment_id=synth_rid, event_id="E-old")
        st_os_end = load_state(state, "cand-usage-oldstate")
        ul_os = [e for e in read_jsonl(state / "usage_ledger.jsonl")
                 if e.get("candidate_id") == "cand-usage-oldstate"]
        ck("usage_state_without_ledger_backfilled_before_duplicate_return",
           retry_os["ok"] and retry_os.get("duplicate") is True
           and retry_os.get("duplicate_reason") == "event_id"
           and len(st_os_end.get("task_results", [])) == 1 and st_os_end.get("positive_effect_count") == 1
           and len(ul_os) == 1 and ul_os[0].get("recorded") is True and ul_os[0].get("task_id") == "T-old",
           json.dumps({"retry": retry_os, "ledger": len(ul_os)}, ensure_ascii=False)[:500])

        # ATK-09: 同 insight_id 多候选 → REJECTED_AMBIGUOUS_INSIGHT，不任取 matches[0]
        mk_usage_cand("cand-usage-amb1", "ins-usage-amb-001")
        mk_usage_cand("cand-usage-amb2", "ins-usage-amb-001")
        _amb_snap = {c: (cand_dir(state, c) / "state.json").read_bytes() for c in ("cand-usage-amb1", "cand-usage-amb2")}
        r_amb = track_usage(state, "ins-usage-amb-001", "T-amb", "positive",
                            commit_sha=synth_sha, deployment_id=synth_rid)
        _amb_snap2 = {c: (cand_dir(state, c) / "state.json").read_bytes() for c in ("cand-usage-amb1", "cand-usage-amb2")}
        _amb_ledger = [e for e in read_jsonl(state / "usage_ledger.jsonl")
                       if e.get("candidate_id") in ("cand-usage-amb1", "cand-usage-amb2")]
        ck("usage_ambiguous_insight_rejected_no_state_change",
           r_amb.get("ok") is False and r_amb.get("decision") == "REJECTED_AMBIGUOUS_INSIGHT"
           and r_amb.get("error_code") == "AMBIGUOUS_INSIGHT"
           and set(r_amb.get("candidate_ids", [])) == {"cand-usage-amb1", "cand-usage-amb2"}
           and _amb_snap == _amb_snap2 and not _amb_ledger,
           json.dumps(r_amb, ensure_ascii=False)[:500])

        # ATK-10: trace_proven candidate_id 路径安全（非法/越界 → found False / CLI exit 2）
        unsafe_traces = [trace_proven(state, x) for x in (
            "../cand-usage-synth", "..\\cand-usage-synth", "a/b", "", "cand-usage-synth/..", "bad:name")]
        cli_unsafe = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--state-dir", str(state),
             "trace-proven", "--candidate-id", "../cand-usage-synth"],
            capture_output=True, text=True, encoding="utf-8")
        ck("trace_proven_rejects_unsafe_candidate_id",
           all(x.get("found") is False and x.get("missing_links") == ["candidate_id"]
               and x.get("read_only") is True for x in unsafe_traces)
           and cli_unsafe.returncode == 2,
           json.dumps({"unsafe": [x.get("found") for x in unsafe_traces],
                       "cli_rc": cli_unsafe.returncode}, ensure_ascii=False)[:400])

        # ATK-11: unknown-only 不算真实 usage：usage_count=0、review_stale 正常 flagged、事件仍写 usage_ledger
        cdp_stale = mk_usage_cand("cand-usage-stale", "ins-usage-stale-001")
        _mf_stale = read_json(cdp_stale / "manifest.json", {})
        _mf_stale["created_at"] = "2020-01-01T00:00:00"
        atomic_write_json(cdp_stale / "manifest.json", _mf_stale)
        r_stale_unk = track_usage(state, "ins-usage-stale-001", "T-stale-unknown", "unknown",
                                  commit_sha=synth_sha, deployment_id=synth_rid)
        st_stale_before = load_state(state, "cand-usage-stale")
        rs_res = review_stale(state, days=0)
        st_stale_after = load_state(state, "cand-usage-stale")
        ul_stale = [e for e in read_jsonl(state / "usage_ledger.jsonl")
                    if e.get("candidate_id") == "cand-usage-stale"]
        ck("usage_unknown_excluded_from_usage_count_and_stale_review",
           r_stale_unk["ok"] and st_stale_before.get("usage_count") == 0
           and st_stale_before.get("positive_effect_count") == 0
           and "cand-usage-stale" in rs_res.get("candidate_ids", [])
           and st_stale_after.get("review_flag") is True
           and len(ul_stale) == 1 and ul_stale[0].get("outcome") == "unknown"
           and ul_stale[0].get("recorded") is True,
           json.dumps({"unk": r_stale_unk, "stale": rs_res.get("candidate_ids")},
                      ensure_ascii=False)[:500])

        # 7) 并发正式轮号唯一性（两线程同时预占不同候选时锁内递增不撞号 —— 直接测 allocate 串行在锁内）
        with OSFileLock(state / "locks" / "round.lock", timeout=5):
            rA, _ = allocate_round_id(repo, state, None)
        # 模拟已入库 r1636：allocate 应 ≥r1637
        ck("round_allocator_monotonic_after_deploy", int(rA[1:]) >= 1637, rA)

        # 8) 冲突保护：候选基于老版本改同一行，远端已前进改同一行 → PENDING_CONFLICT 且原始 patch 保留
        # 先更新 prod_wt 到当前 origin/main 再做一个与远端冲突的改动
        git(repo, "fetch", "origin", "main")
        cur_origin = git(repo, "rev-parse", "origin/main")["stdout"].strip()
        wt_conf = t / "wt_conf"
        git(repo, "worktree", "add", "--detach", str(wt_conf), cur_origin)
        (wt_conf / "meta" / "demo-skill" / "SKILL.md").write_text(
            (wt_conf / "meta" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8").replace("version: 1.0.1", "version: 9.9.9"),
            encoding="utf-8", newline="\n")
        mconf = {"run_id": "run-conf-1", "insight_id": "ins-conf-1", "insight_count": 1, "problem_id": prob_id,
                 "base_commit_sha": cur_origin, "change_kind": "doc_only", "claims_gain": False,
                 "title": "冲突样例", "evidence_refs": ["https://example.com/c"], "evidence_text": "测试冲突保留原始 patch 的机制验证：基于旧版本修改同一行字段，远端同时前进修改同一字段时须进入待冲突态并完整保留原始补丁不覆盖远端。"}
        atomic_write_json(t / "mc.json", mconf)
        sc = submit_candidate(argparse.Namespace(
            state_dir=str(state), manifest=str(t / "mc.json"), patch=None, worktree=str(wt_conf), run_id="run-conf-1", insight_id=None,
            problem_id=prob_id, base_sha=cur_origin, host="workbuddy", change_kind="doc_only", source_type="learning",
            title="冲突样例", summary="", evidence=[], evidence_text="", root_cause="", proposed_solution="", eval_suite="",
            max_insights_per_day=3))
        # 远端同时前进改同一 version 行
        wt_adv = t / "wt_adv"
        git(repo, "worktree", "add", "--detach", str(wt_adv), cur_origin)
        (wt_adv / "meta" / "demo-skill" / "SKILL.md").write_text(
            (wt_adv / "meta" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8").replace("version: 1.0.1", "version: 2.0.0"),
            encoding="utf-8", newline="\n")
        git(wt_adv, "add", "--", "meta/demo-skill/SKILL.md")
        git(wt_adv, "-c", "core.hooksPath=", "commit", "-m", "external advance")
        git(wt_adv, "push", "origin", "HEAD:main")
        vc = validate_candidate(argparse.Namespace(state_dir=str(state), repo=str(repo), candidate_id=sc["candidate_id"], model=None, test_timeout=120))
        patch_still_there = (cand_dir(state, sc["candidate_id"]) / "changes.patch").exists()
        ck("conflict_goes_pending_conflict_and_keeps_patch",
           vc["verdict"] == "PENDING_CONFLICT" and patch_still_there, str(vc.get("verdict")))

        # 9) rescue-audit 只读审计：构造含本地未推提交 + 重复 patch 的库，核对分类与 bundle
        res_repo = t / "rescue_repo"
        run_cmd(["git", "clone", str(origin), str(res_repo)])
        git(res_repo, "config", "user.email", "t@t.com")
        git(res_repo, "config", "user.name", "t")
        (res_repo / "note.md").write_text("hello\n", encoding="utf-8")
        git(res_repo, "add", "--", "note.md")
        git(res_repo, "-c", "core.hooksPath=", "commit", "-m", "local r9999 unpushed")
        diff_unpushed = run_cmd(["git", "-C", str(res_repo), "format-patch", "-1", "--stdout"])["stdout"]
        al = res_repo / "auto-learn"
        al.mkdir()
        (al / "p1.patch").write_text(diff_unpushed, encoding="utf-8", newline="\n")
        (al / "p1_copy.patch").write_text(diff_unpushed, encoding="utf-8", newline="\n")
        (al / "empty.patch").write_text("", encoding="utf-8")
        head_before_rescue = git(res_repo, "rev-parse", "HEAD")["stdout"].strip()
        r_res = cmd_rescue_audit(argparse.Namespace(repo=str(res_repo), auto_learn_dir=None, out=str(t / "res_out"), state_dir=str(state)))
        head_after_rescue = git(res_repo, "rev-parse", "HEAD")["stdout"].strip()
        aj = read_json(Path(r_res["out_dir"]) / "asset_audit.json")
        ck("rescue_audit_classifies_without_touching_repo",
           r_res["bundle_verify_ok"] and head_before_rescue == head_after_rescue
           and aj["patch_category_counts"]["ALREADY_APPLIED"] >= 1 and aj["patch_category_counts"]["DUPLICATE"] == 1
           and aj["patch_category_counts"]["INVALID"] == 1, json.dumps(aj["patch_category_counts"]))

        # 10) 报表与 review_stale 不自动删除
        review_stale(state, days=0)
        rep_md = build_report(state, repo, "daily")
        ck("report_reads_real_ledger_and_stale_never_deletes",
           "无估计值" in rep_md and (cand_dir(state, cid2) / "state.json").exists())

        # 10a) ingest_branch 字段保留与 cmd_integrate --validate-pending 独立子进程验收
        br_patch = '''diff --git a/meta/demo-skill/SKILL.md b/meta/demo-skill/SKILL.md
--- a/meta/demo-skill/SKILL.md
+++ b/meta/demo-skill/SKILL.md
@@ -6,3 +6,4 @@ module: VI
 # demo-skill
 直答。
 - 新规则：提交前核对字段完整性。
+- 补充：测试分支候选追踪。
'''
        # 直接用临时 bare origin 上推一个 learn/cloud-test1 分支（含 _learning_manifest.json）
        wt_br = t / "wt_br"
        git(repo, "fetch", "origin", "main")
        br_base = git(repo, "rev-parse", "origin/main")["stdout"].strip()
        git(repo, "worktree", "add", "--detach", str(wt_br), br_base)
        (wt_br / "meta" / "demo-skill" / "SKILL.md").write_text(
            (wt_br / "meta" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8") + "\n<!-- branch-candidate-marker -->\n",
            encoding="utf-8", newline="\n")
        atomic_write_json(wt_br / "_learning_manifest.json", {
            "run_id": "br-run-001", "insight_id": "br-ins-001", "insight_count": 1, "problem_id": prob_id,
            "change_kind": "doc_only", "claims_gain": False, "title": "分支候选测试", "source_host": "doubao-cloud",
            "evidence_refs": ["https://example.com/br1"],
            "evidence_text": "验证远端候选分支推送后能被正确拉取、剔除 manifest、独立子进程验收并入库。",
            "base_commit_sha": br_base})
        git(wt_br, "add", "--", "meta/demo-skill/SKILL.md", "_learning_manifest.json")
        git(wt_br, "-c", "core.hooksPath=", "commit", "-m", "candidate br1")
        git(wt_br, "push", "origin", "HEAD:refs/heads/learn/cloud-test1")
        git(repo, "worktree", "remove", "--force", str(wt_br))
        ns_ci = argparse.Namespace(
            state_dir=str(state), repo=str(repo), candidate_id=None, approve_by="policy:test", ignore_daily_cap=False,
            daily_deploy_limit=3, push=False, dry_run=True, lock_timeout=10, ingest_remote_branches=True,
            allow_nonlocal_writer_for_test=False, validate_pending=True)
        # ingest 单独调用避免 validate 整目录门禁受 doc_only 影响：先 ingest_branch 再查 manifest 字段
        ing_r = ingest_branch(state, repo, "learn/cloud-test1")
        ing_cid = ing_r.get("candidate_id")
        im = read_json(cand_dir(state, ing_cid) / "manifest.json", {}) if ing_cid else {}
        ck("ingest_branch_keeps_source_branch_and_excludes_manifest",
           bool(ing_cid) and im.get("source_branch") == "learn/cloud-test1" and bool(im.get("source_branch_tip"))
           and "_learning_manifest.json" not in (im.get("target_files") or []) and "_learning_manifest.json" not in (cand_dir(state, ing_cid) / "changes.patch").read_text(encoding="utf-8"),
           json.dumps({"ing": ing_r, "im_src": im.get("source_branch"), "files": im.get("target_files")}, ensure_ascii=False))

        # 10a-2) 新技能硬门字段保留：分支 manifest 的 gh_similar_checked / merge_decision 必须原样进候选 manifest
        wt_br2 = t / "wt_br2"
        git(repo, "worktree", "add", "--detach", str(wt_br2), br_base)
        (wt_br2 / "meta" / "demo-skill" / "SKILL.md").write_text(
            (wt_br2 / "meta" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8") + "\n<!-- gh-gate-marker -->\n",
            encoding="utf-8", newline="\n")
        atomic_write_json(wt_br2 / "_learning_manifest.json", {
            "run_id": "br-run-002", "insight_id": "br-ins-002", "insight_count": 1, "problem_id": prob_id,
            "change_kind": "doc_only", "claims_gain": False, "title": "新技能硬门字段保留测试", "source_host": "doubao-cloud",
            "evidence_refs": ["https://example.com/br2"],
            "evidence_text": "验证候选 manifest 的 gh_similar_checked 与 merge_decision 经 submit 后仍保留，供 validate L2 新技能硬门读取。",
            "gh_similar_checked": "本地 0 同类 + GitHub 外部 0 同类",
            "merge_decision": "与既有技能重叠低于 50%，不合并，新建",
            "base_commit_sha": br_base})
        git(wt_br2, "add", "--", "meta/demo-skill/SKILL.md", "_learning_manifest.json")
        git(wt_br2, "-c", "core.hooksPath=", "commit", "-m", "candidate br2")
        git(wt_br2, "push", "origin", "HEAD:refs/heads/learn/cloud-test2")
        git(repo, "worktree", "remove", "--force", str(wt_br2))
        ing_r2 = ingest_branch(state, repo, "learn/cloud-test2")
        ing_cid2 = ing_r2.get("candidate_id")
        im2 = read_json(cand_dir(state, ing_cid2) / "manifest.json", {}) if ing_cid2 else {}
        ck("submit_keeps_gh_similar_checked_and_merge_decision",
           bool(ing_r2.get("accepted")) and im2.get("gh_similar_checked") == "本地 0 同类 + GitHub 外部 0 同类"
           and im2.get("merge_decision") == "与既有技能重叠低于 50%，不合并，新建",
           json.dumps({"ing2": ing_r2, "im2": {k: im2.get(k) for k in ("gh_similar_checked", "merge_decision")}}, ensure_ascii=False))

        # 10b) 主要学习薄弱点扫描：13 模块统计齐全、梯队排序、来源权重正确
        wk = scan_weakness(state, repo, top_n=20)
        tiers_seq = [w["weakness_tier"] for w in wk["top_weaknesses"]]
        ck("weakness_scan_ranks_tiers_and_live_module_counts",
           len(wk["module_stats"]) == 13 and tiers_seq == sorted(tiers_seq) and wk["module_stats"][1]["main_skills"] >= 0,
           json.dumps(wk["module_stats"], ensure_ascii=False)[:200])

        # 10c) description 解析与承诺断层通用规则回归（stdlib-only）
        fm_edge = {
            "indent_gt2": _frontmatter_description("---\nname: x\ndescription: >2\n  alpha beta\n  gamma delta\nversion: 1.0.0\n---\n正文"),
            "indent_pipe2": _frontmatter_description("---\nname: x\ndescription: |2\n  alpha beta\n  gamma delta\nversion: 1.0.0\n---\n正文"),
            "plain_multiline": _frontmatter_description("---\nname: x\ndescription: alpha beta\n  gamma delta\nversion: 1.0.0\n---\n正文"),
            "bom": _frontmatter_description("\ufeff---\nname: x\ndescription: 处理任务。\nversion: 1.0.0\n---\n正文"),
            "inline_comment": _frontmatter_description("---\nname: x\ndescription: 处理任务。 # 注释\nversion: 1.0.0\n---\n正文"),
        }
        ck("frontmatter_description_handles_indent_plain_bom_comment",
           fm_edge["indent_gt2"] == "alpha beta gamma delta" and "alpha beta" in fm_edge["indent_pipe2"]
           and "gamma delta" in fm_edge["indent_pipe2"] and fm_edge["plain_multiline"] == "alpha beta gamma delta"
           and fm_edge["bom"] == "处理任务。" and fm_edge["inline_comment"] == "处理任务。", json.dumps(fm_edge, ensure_ascii=False))
        g_edge = {
            "ai_kb": _desc_claim_gaps("支持 AI 与 KB。适用：x", "正文无"),
            "api_vs_rapid": _desc_claim_gaps("调用 API。适用：x", "rapid 流程"),
            "api_lower": _desc_claim_gaps("调用 API。适用：x", "api 流程"),
            "nfkc_desc": _desc_claim_gaps("调用 ＡＰＩ。适用：x", "正文无"),
            "nfkc_body": _desc_claim_gaps("调用 API。适用：x", "正文 ＡＰＩ"),
            "proper_names": _desc_claim_gaps("使用 GPTZero 与 McNemar。适用：x", "正文无"),
            "prose_quotes": _desc_claim_gaps("按「复现→最小化→假设→观测→修复→回归」「指令 + 知识 + 工具」「发给谁、要拿回什么」「参数+回吐字节」「会被切片检索、只取一节、只引一句」执行。适用：x", "正文无"),
            "noun_quote": _desc_claim_gaps("按「未核实草稿」处理。适用：x", "正文无"),
        }
        ck("desc_claim_gaps_generic_boundaries_nfkc_and_proper_names",
           g_edge["ai_kb"] == ["AI", "KB"] and g_edge["api_vs_rapid"] == ["API"] and g_edge["api_lower"] == []
           and g_edge["nfkc_desc"] == ["API"] and g_edge["nfkc_body"] == []
           and g_edge["proper_names"] == ["GPTZero", "McNemar"] and g_edge["prose_quotes"] == []
           and g_edge["noun_quote"] == ["未核实草稿"], json.dumps(g_edge, ensure_ascii=False))
        g_alias = {
            "fb_ig_covered": _desc_claim_gaps("检索 FB 与 IG。适用：x", "facebook 与 INSTAGRAM"),
            "fb_ig_missing": _desc_claim_gaps("检索 FB 与 IG。适用：x", "rapid 流程"),
            "fb_boundary": _desc_claim_gaps("使用 FB 检索。适用：x", "正文 Fakebook"),
            "compound_covered": _desc_claim_gaps("基于「神灯·听心格爱」引导。适用：x", "神灯 与 听心格爱 方法"),
            "compound_partial": _desc_claim_gaps("基于「神灯·听心格爱」引导。适用：x", "只含 神灯"),
            "compound_seps_ok": _term_covered("甲/乙+丙&丁", "甲 乙 丙 丁"),
            "compound_seps_missing": _term_covered("甲/乙+丙&丁", "甲 乙 丙"),
            "true_gaps": _desc_claim_gaps("用 BrowserSkill 处理「大脑层」的 RFC、TOCTOU、NTFS、JSON、TTS、GPTZero。适用：x", "正文无"),
        }
        ck("desc_claim_gaps_expands_abbrev_and_splits_compound_names",
           g_alias["fb_ig_covered"] == [] and g_alias["fb_ig_missing"] == ["FB", "IG"]
           and g_alias["fb_boundary"] == ["FB"] and g_alias["compound_covered"] == []
           and g_alias["compound_partial"] == ["神灯·听心格爱"] and g_alias["compound_seps_ok"]
           and not g_alias["compound_seps_missing"]
           and set(g_alias["true_gaps"]) == {"BrowserSkill", "大脑层", "RFC", "TOCTOU", "NTFS", "JSON", "TTS", "GPTZero"},
           json.dumps(g_alias, ensure_ascii=False))

        # 11) 禁用强推字符串检查（源码层面保证不执行 --force push / push -f）
        src_self = Path(__file__).read_text(encoding="utf-8")
        _fp = "--for" + "ce"
        bad_push = [f'push", "origin", "{_fp}', f'push", "{_fp}', "--force-with-" + "lease"]
        ck("no_force_push_in_integrator_code", not any(b in src_self for b in bad_push))

        # P0-7 回归：点目录规范化后仍须禁（旧 lstrip("./") 会剥掉首点放行 .git/.githooks）；候选工具链禁路径
        ck("forbidden_paths_dotdirs_and_candidate_toolchain",
           path_forbidden(".githooks/pre-commit") and path_forbidden(".git/config")
           and path_forbidden(".github/workflows/x.yml")
           and candidate_path_forbidden("_tools/learning_loop.py")
           and candidate_path_forbidden("module-memory/KI/MEMORY.md")
           and candidate_path_forbidden("00_总目录_所有AI入口.md")
           and candidate_path_forbidden("memory/co-learn/doubao/00_做前预读_指针.md")
           and not candidate_path_forbidden("agent/wb-ponytail/SKILL.md")
           and not candidate_path_forbidden("memory/co-learn/workbuddy/2026-12-29/2026-12-29_x.md")
           and not path_forbidden("_tools/learning_loop.py"))

        # MF-1 回归：大小写变体一律禁（NTFS 上 git apply 会把 _Tools/ 落为 _tools/ 真实路径）；主流程语义不变
        ck("candidate_forbidden_case_insensitive_mf1",
           candidate_path_forbidden("_Tools/learning_loop.py")
           and candidate_path_forbidden("Module-memory/KI/MEMORY.md")
           and candidate_path_forbidden("MEMORY/CO-LEARN/DOUBAO/00_做前预读_指针.md")
           and candidate_path_forbidden("00_总目录_所有AI入口.MD")
           and candidate_path_forbidden(".GITHOOKS/pre-commit")
           and candidate_path_forbidden("./_TOOLS/x.py")
           and not candidate_path_forbidden("Agent/wb-ponytail/SKILL.md")
           and not path_forbidden("_Tools/learning_loop.py"))

        # MF-2 回归：真实 git 生成的 core.quotePath 转义头必须提取出真实非 ASCII 名；损坏头 fail-closed
        na1 = repo / "00_测试索引.md"
        na2 = repo / "memory" / "co-learn" / "doubao" / "00_指针.md"
        na1.write_text("# 测试索引\n", encoding="utf-8")
        na2.parent.mkdir(parents=True, exist_ok=True)
        na2.write_text("# 指针\n", encoding="utf-8")
        run_cmd(["git", "-C", str(repo), "add", "-N", "--", "00_测试索引.md", "memory/co-learn/doubao/00_指针.md"])
        na_patch = run_cmd(["git", "-c", "core.quotePath=true", "-C", str(repo), "diff", "--binary", "HEAD"])["stdout"]
        run_cmd(["git", "-C", str(repo), "reset", "-q", "--", "00_测试索引.md", "memory/co-learn/doubao/00_指针.md"])
        na1.unlink(missing_ok=True)
        na2.unlink(missing_ok=True)
        na_files = extract_target_files_from_patch(na_patch)
        ck("extract_quotepath_escaped_headers_mf2",
           "\\346" in na_patch
           and na_files is not None
           and "00_测试索引.md" in na_files
           and "memory/co-learn/doubao/00_指针.md" in na_files
           and all(candidate_path_forbidden(f) for f in na_files))
        broken_hdr = 'diff --git "a/00_\\345\\215 x.md b/00_x.md\n--- a/x\n+++ b/x\n@@ -0,0 +1 @@\n+y\n'
        corrupt_body = "diff --git a/y.md b/y.md\nindex 111..222 100644\n--- a/y.md\n+++ b/y.md\n@@ -0,0 +1,2 @@\n+broken\n"
        bad_patch = t / "bad_failclosed.patch"
        bad_patch.write_text(broken_hdr, encoding="utf-8")
        bad_submit = submit_candidate(argparse.Namespace(
            state_dir=str(state), manifest=None, patch=str(bad_patch), worktree=str(repo), run_id="run-mf2-bad", insight_id="ins-mf2-bad",
            problem_id=prob_id, base_sha=base_sha, host="workbuddy", change_kind="doc_only", source_type="learning",
            title="mf2 fail-closed", summary="", evidence=[], evidence_text="", root_cause="", proposed_solution="", eval_suite="",
            max_insights_per_day=99))
        ck("extract_fail_closed_broken_headers_mf2",
           extract_target_files_from_patch(broken_hdr) is None
           and extract_target_files_from_patch(corrupt_body) is None
           and not bad_submit.get("accepted", False)
           and bad_submit.get("decision") == "REJECTED_FORBIDDEN_PATH", str(bad_submit.get("decision")))

        # SF-7 回归：存量存储计数≠新规则重算 → 只报告一行，不写状态文件（降级由用户裁定）
        sf7_dir = state / "candidates" / "cand-sf7-stale"
        sf7_dir.mkdir(parents=True, exist_ok=True)
        sf7_legacy = [{"task_id": f"sf7-leg-{k}", "outcome": "positive", "ts": "2026-12-29T00:00:00Z", "note": "legacy"} for k in (1, 2, 3)]
        sf7_state = {"insight_id": "ins-sf7", "status": "PROVEN", "commit_sha": "a" * 40,
                     "deployment_id": "r9999", "positive_effect_count": 3, "regression_count": 0,
                     "task_results": sf7_legacy}
        (sf7_dir / "state.json").write_text(json.dumps(sf7_state, ensure_ascii=False), encoding="utf-8")
        (sf7_dir / "manifest.json").write_text(json.dumps({"insight_id": "ins-sf7", "candidate_id": "cand-sf7-stale"}, ensure_ascii=False), encoding="utf-8")
        sf7_bytes_before = (sf7_dir / "state.json").read_bytes()
        sf7_trace = trace_proven(state, "cand-sf7-stale")
        sf7_trace_readonly = (sf7_dir / "state.json").read_bytes() == sf7_bytes_before
        sf7_st_trace = json.loads((sf7_dir / "state.json").read_text(encoding="utf-8"))
        _reconcile_usage_state_ledger(state, "cand-sf7-stale", sf7_state)
        sf7_st_rec = json.loads((sf7_dir / "state.json").read_text(encoding="utf-8"))
        sf7_use = track_usage(state, "ins-sf7", "sf7-new-task", "positive", commit_sha="a" * 40, deployment_id="r9999")
        ck("legacy_recount_mismatch_report_only_sf7",
           sf7_trace.get("legacy_recount_mismatch") is True
           and sf7_trace.get("stored_positive_effect_count") == 3
           and sf7_trace.get("recounted_positive_effect_count") == 0
           and sf7_trace_readonly
           and sf7_st_trace.get("positive_effect_count") == 3
           and sf7_st_rec.get("positive_effect_count") == 3
           and sf7_use.get("legacy_recount_mismatch") is True
           and sf7_use.get("positive_effect_count") == 1, str(sf7_use.get("decision")))
    ok_all = all(c for _, c, _ in checks)
    print(f"\nselftest: {sum(1 for _, c, _ in checks if c)}/{len(checks)} passed")
    return 0 if ok_all else 1


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description="每日学习与 RSI 统一闭环（生产/独立验证/唯一写入三引擎）")
    ap.add_argument("--state-dir", default=str(default_state_dir()))
    ap.add_argument("--repo", default=str(REPO_DEFAULT))
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init-writer", help="把当前机器登记为唯一主库写入者（仅集成机执行）").add_argument("--note", default="")

    p_pre = sub.add_parser("precheck")
    p_pre.add_argument("--host", choices=["workbuddy", "doubao"], required=True)
    p_pre.add_argument("--slot", default=None)
    p_pre.add_argument("--slots", default="", help="固定钟表窗口（如 08:28,14:28）；留空=按间隔放行")
    p_pre.add_argument("--grace-minutes", type=int, default=45)
    p_pre.add_argument("--min-interval-hours", type=float, default=DEFAULT_INTERVAL_HOURS,
                       help="两次触发的最小间隔小时数（默认 2.5，对齐自动化 FREQ=MINUTELY;INTERVAL=150）")
    p_pre.add_argument("--ignore-window", action="store_true")
    p_pre.add_argument("--run-id", default=None)
    p_pre.add_argument("--max-runs-per-day", type=int, default=10)
    p_pre.add_argument("--max-insights-per-day", type=int, default=10)

    p_hb = sub.add_parser("heartbeat")
    p_hb.add_argument("--run-id", required=True)

    p_fr = sub.add_parser("finish-run")
    p_fr.add_argument("--run-id", required=True)
    p_fr.add_argument("--outcome", choices=["no_actionable_insight", "failed"], default="no_actionable_insight")
    p_fr.add_argument("--note", default="")

    p_pb = sub.add_parser("problem")
    psub = p_pb.add_subparsers(dest="sub", required=True)
    pa = psub.add_parser("add")
    pa.add_argument("--json", required=True, help="问题 JSON 文件路径或内联 JSON 字符串")
    pl = psub.add_parser("list")
    pl.add_argument("--status", default=None)
    psub.add_parser("sync-sources")
    p_wk = sub.add_parser("weakness")
    p_wk.add_argument("--top-n", type=int, default=8)
    p_wk.add_argument("--sync", action="store_true", help="同时把薄弱点写入问题池（幂等 problem_id）")

    p_sb = sub.add_parser("submit")
    p_sb.add_argument("--manifest", default=None)
    p_sb.add_argument("--patch", default=None)
    p_sb.add_argument("--worktree", default=None)
    p_sb.add_argument("--run-id", default=None)
    p_sb.add_argument("--insight-id", default=None)
    p_sb.add_argument("--problem-id", default="")
    p_sb.add_argument("--base-sha", default=None)
    p_sb.add_argument("--host", default="workbuddy")
    p_sb.add_argument("--change-kind", default="behavior_rule", choices=sorted(CHANGE_KINDS))
    p_sb.add_argument("--source-type", default="learning")
    p_sb.add_argument("--title", default="")
    p_sb.add_argument("--summary", default="")
    p_sb.add_argument("--evidence", action="append", default=[])
    p_sb.add_argument("--evidence-text", default="")
    p_sb.add_argument("--root-cause", default="")
    p_sb.add_argument("--proposed-solution", default="")
    p_sb.add_argument("--eval-suite", default="")
    p_sb.add_argument("--max-insights-per-day", type=int, default=10)

    p_ib = sub.add_parser("ingest-branch")
    p_ib.add_argument("--branch", required=True)

    p_va = sub.add_parser("validate")
    p_va.add_argument("--candidate-id", required=True)
    p_va.add_argument("--model", default=None)
    p_va.add_argument("--test-timeout", type=int, default=900)

    p_in = sub.add_parser("integrate")
    p_in.add_argument("--candidate-id", default=None)
    p_in.add_argument("--push", action="store_true")
    p_in.add_argument("--dry-run", action="store_true")
    p_in.add_argument("--approve-by", default=None)
    p_in.add_argument("--daily-deploy-limit", type=int, default=3)
    p_in.add_argument("--ignore-daily-cap", action="store_true")
    p_in.add_argument("--lock-timeout", type=float, default=120.0)
    p_in.add_argument("--ingest-remote-branches", action="store_true")
    p_in.add_argument("--allow-nonlocal-writer-for-test", action="store_true")
    p_in.add_argument("--validate-pending", action="store_true", help="集成前用独立子进程先验收所有 DRAFTED 候选")

    p_tu = sub.add_parser("track-usage")
    p_tu.add_argument("--insight-id", required=True)
    p_tu.add_argument("--task-id", required=True)
    p_tu.add_argument("--outcome", choices=list(USAGE_OUTCOMES), required=True)
    p_tu.add_argument("--note", default="")
    p_tu.add_argument("--min-proven-tasks", type=int, default=3, help="PROVEN 门槛；硬下限 3，小于 3 自动 clamp 为 3")
    p_tu.add_argument("--commit-sha", default=None, help="部署 commit_sha（完整或 >=7 位前缀；positive 计入 PROVEN 前须匹配 state.deployment_commit_sha）")
    p_tu.add_argument("--deployment-id", default=None, help="部署标识（须等于候选 state.round_id）")
    p_tu.add_argument("--skill-version", default=None)
    p_tu.add_argument("--model-version", default=None)
    p_tu.add_argument("--tokens", default=None, help="非负有限整数；非法值返回 REJECTED_INVALID_METRIC（exit 1）")
    p_tu.add_argument("--wall-clock-sec", default=None, help="非负有限数；nan/inf/负数返回 REJECTED_INVALID_METRIC（exit 1）")
    p_tu.add_argument("--human-intervention", default=None, help="true/false（可选人工介入标记）")
    p_tu.add_argument("--rework", default=None, help="true/false（可选返工标记）")
    p_tu.add_argument("--evidence-ref", default=None)
    p_tu.add_argument("--event-id", default=None, help="事件幂等键（同候选重复 event_id/task_id 返回 DUPLICATE）")

    p_tp = sub.add_parser("trace-proven", help="只读追踪 PROVEN 证据链；找到候选返回 0（缺环见 missing_links），候选不存在返回 2")
    p_tp.add_argument("--candidate-id", required=True)

    p_rs = sub.add_parser("review-stale")
    p_rs.add_argument("--days", type=int, default=7)

    p_ra = sub.add_parser("rescue-audit")
    p_ra.add_argument("--repo", dest="rescue_repo", default=None, help="要审计的仓库（默认用全局 --repo）")
    p_ra.add_argument("--auto-learn-dir", default=None)
    p_ra.add_argument("--out", default=None)

    p_rp = sub.add_parser("report")
    p_rp.add_argument("--period", choices=["daily", "weekly", "monthly"], default="daily")

    sub.add_parser("selftest")
    args = ap.parse_args()
    state_dir = Path(args.state_dir)
    args.state_dir = str(state_dir)
    if args.cmd not in ("selftest", "trace-proven"):
        ensure_dirs(state_dir)

    if args.cmd == "selftest":
        return selftest()
    if args.cmd == "init-writer":
        atomic_write_json(writer_file(state_dir), {"authorized_host": socket.gethostname(), "set_at": now_iso(),
                                                  "note": args.note or "Windows 本机为唯一 origin/main 写入者",
                                                  "repo": str(Path(args.repo).resolve())})
        out = {"ok": True, "writer": read_json(writer_file(state_dir))}
    elif args.cmd == "precheck":
        out = cmd_precheck(args)
    elif args.cmd == "heartbeat":
        out = cmd_heartbeat(state_dir, args.run_id)
    elif args.cmd == "finish-run":
        out = cmd_finish_run(args)
    elif args.cmd == "weakness":
        out = scan_weakness(state_dir, Path(args.repo), top_n=args.top_n)
        if args.sync:
            saved = []
            for w in out["top_weaknesses"]:
                pr = problem_add(state_dir, {**w, "observed_failure": w["title"], "problem_id": "prob-wk-" + sha256_bytes((w["kind"] + w["title"]).encode("utf-8"))[:10]})
                if pr.get("action") == "SAVED":
                    saved.append(pr["problem_id"])
            out["synced_problem_ids"] = saved
    elif args.cmd == "problem":
        if args.sub == "add":
            raw = args.json
            p = json.loads(Path(raw).read_text(encoding="utf-8")) if Path(raw).is_file() else json.loads(raw)
            out = problem_add(state_dir, p)
        elif args.sub == "list":
            out = {"problems": list_problems(state_dir, args.status)[:30]}
        else:
            out = sync_problems_from_sources(state_dir, Path(args.repo))
    elif args.cmd == "submit":
        out = submit_candidate(args)
    elif args.cmd == "ingest-branch":
        out = ingest_branch(state_dir, Path(args.repo), args.branch)
    elif args.cmd == "validate":
        out = validate_candidate(args)
    elif args.cmd == "integrate":
        out = cmd_integrate(args)
    elif args.cmd == "track-usage":
        out = track_usage(state_dir, args.insight_id, args.task_id, args.outcome, args.note, args.min_proven_tasks,
                          commit_sha=args.commit_sha, deployment_id=args.deployment_id,
                          skill_version=args.skill_version, model_version=args.model_version,
                          tokens=args.tokens, wall_clock_sec=args.wall_clock_sec,
                          human_intervention=_cli_bool_opt(args.human_intervention), rework=_cli_bool_opt(args.rework),
                          evidence_ref=args.evidence_ref, event_id=args.event_id)
    elif args.cmd == "trace-proven":
        out = trace_proven(state_dir, args.candidate_id)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0 if out.get("found") else 2
    elif args.cmd == "review-stale":
        out = review_stale(state_dir, args.days)
    elif args.cmd == "rescue-audit":
        args.repo = args.rescue_repo or args.repo
        out = cmd_rescue_audit(args)
    elif args.cmd == "report":
        print(build_report(state_dir, Path(args.repo), args.period))
        return 0
    else:
        out = {"error": f"unknown cmd {args.cmd}"}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if args.cmd == "track-usage" and isinstance(out, dict) and out.get("ok") is False:
        return 1
    return 0 if not (isinstance(out, dict) and out.get("accepted") is False and str(out.get("decision", "")).startswith("ERROR")) else 1


if __name__ == "__main__":
    sys.exit(main())
