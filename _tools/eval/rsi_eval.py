#!/usr/bin/env python3
"""rsi_eval.py — 受控技能自改进（RSI）评测与晋升门禁引擎（WB 工程工具层）

协议来源（库内已核验条目 + GitHub 一手交叉）：
- 库内 wb-skill-authoring：r1455A（七道硬门/关键词代理拒绝）、r1444A-3（train 与封存 holdout 物理隔离）、
  r1458A-2（候选隔离与回放准入、回归率）、r1494C-1（断言体检/成本同格/停止条件）、r1490B-1（测哪份发哪份）。
- 库内 wb-agent-evaluation kb/009：联合回归原码红候选绿、最强替代基线、no-worse bar、预注册主检验。
- GitHub NousResearch/hermes-agent-self-evolution（MIT，README/规范）：
  配对符号置换检验 p<0.05、基线 pass 零丢失（lost=0 / patch-union hold）、增量 <=20%、内容保留 >=80%、
  不完整评测不能判胜、成本与增益同格报告。

边界声明：
- 判分是确定性的（JSON 字段契约 / exact 字符串），不用 LLM-as-judge 打分。
- 本工具验证的是「模型在干净上下文、按技能文本做该类契约任务的表现」，不等同于完整带工具多轮 Agent 轨迹。
- 默认 dry-run（只提议不生效）；--apply 需显式 --approve-by 人审署名，并过 CAS 并发与回滚保护。
- 可改层（2026-12-27）：mutate = 读 train/val 失败诊断 → LLM 出最小文本 edit → 精确替换 → version 末位 +1
  → static_check（不过带拒因重试）→ 候选文件；evolve = mutate → promote 全链闭环（默认仍 dry-run）。
  可改对象只有技能文本；判分器 / 门禁阈值 / holdout 一律不可被候选改写（验证器外置）。
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime as dt
import difflib
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def _env_dir_override(name: str) -> Path | None:
    """读取目录覆盖环境变量：未设置返回 None；显式设空串直接报错，绝不静默回退生产路径。"""
    raw = os.environ.get(name)
    if raw is None:
        return None
    val = raw.strip()
    if not val:
        raise RuntimeError(f"{name} is set but empty; refusing to fall back to production ledger paths")
    p = Path(val)
    if not p.is_absolute():
        raise RuntimeError(f"{name} must be an absolute path, got {raw!r}; refusing to fall back to production ledger paths")
    return p


_ENV_LEDGER_DIR = _env_dir_override("RSI_EVAL_LEDGER_DIR")
_ENV_CACHE_DIR = _env_dir_override("RSI_EVAL_CACHE_DIR")
_ENV_PREIMAGE_DIR = _env_dir_override("RSI_EVAL_PREIMAGE_DIR")
LEDGER_DIR = _ENV_LEDGER_DIR if _ENV_LEDGER_DIR is not None else (HERE / "ledger")
CACHE_DIR = _ENV_CACHE_DIR if _ENV_CACHE_DIR is not None else (LEDGER_DIR / "cache")
PREIMAGE_DIR = _ENV_PREIMAGE_DIR if _ENV_PREIMAGE_DIR is not None else (LEDGER_DIR / "preimages")

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None

SPLITS = ("train", "val", "holdout")
MAX_SKILL_LINES = 500
MAX_DESC_CHARS = 320
MAX_SKILL_BYTES = 24000
DESC_SOFT_LIMIT = 260
AFSS_TRIGGERS = ("适用", "当用户", "当任务", "触发")
AFSS_NEGATIONS = ("不适用", "不用于", "仅限", "仅用于", "仅在", "仅做", "仅对", "排除", "不包括", "不含", "而非", "禁止")
AFSS_BANNED = ("powerful", "comprehensive", "seamless", "一站式神器", "业界最强")
VALID_MODULES = ("TI", "DI", "EI", "VI", "RI", "MI", "KI", "CI", "OI", "PI", "SI", "AI", "PDI")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


EVALUATOR_VERSION = "rsi_eval-2026-12-29"
# 每条新实验记录都带上评测器代码指纹，账本可追溯到产生该判决的确切代码版本
EVALUATOR_SHA256 = sha256_bytes(Path(__file__).read_bytes())


def norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        raise ValueError("frontmatter missing at first line")
    lines = text.split("\n")
    end = None
    for i in range(1, min(len(lines), 200)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise ValueError("frontmatter closing --- not found")
    raw = "\n".join(lines[1:end])
    if yaml is not None:
        fm = yaml.safe_load(raw)
        if not isinstance(fm, dict):
            raise ValueError("frontmatter is not a mapping")
    else:
        fm = {}
        flines = lines[1:end]
        idx = 0
        while idx < len(flines):
            ln = flines[idx]
            m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", ln)
            if not m:
                idx += 1
                continue
            key, val = m.group(1), m.group(2).strip()
            if val in (">-", ">", ">+", "|-", "|", "|+"):
                block = []
                idx += 1
                while idx < len(flines) and (flines[idx].startswith((" ", "\t")) or not flines[idx].strip()):
                    block.append(flines[idx].strip())
                    idx += 1
                sep = " " if val.startswith(">") else "\n"
                fm[key] = sep.join(x for x in block if x).strip()
                continue
            if not val and idx + 1 < len(flines) and re.match(r"^\s+-\s+", flines[idx + 1]):
                items = []
                idx += 1
                while idx < len(flines):
                    lm = re.match(r"^\s+-\s+(.*)$", flines[idx])
                    if not lm:
                        break
                    items.append(lm.group(1).strip().strip('"').strip("'"))
                    idx += 1
                fm[key] = items
                continue
            if val.startswith("[") and val.endswith("]"):
                fm[key] = [x.strip().strip('"').strip("'") for x in val[1:-1].split(",") if x.strip()]
            else:
                fm[key] = val.strip('"').strip("'")
            idx += 1
    body = "\n".join(lines[end + 1:])
    return fm, body


def ver_tuple(v: str) -> tuple[int, int, int, int, tuple]:
    s = str(v).strip()
    m = re.match(r"^[vV]?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:-([0-9A-Za-z.-]+))?", s)
    if not m:
        return (0, 0, 0, 1, ())
    maj, mn, pt = int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0)
    pre = m.group(4)
    if not pre:
        return (maj, mn, pt, 1, ())
    pre_parts = tuple((0, int(p)) if p.isdigit() else (1, p) for p in pre.split("."))
    return (maj, mn, pt, 0, pre_parts)


def extract_keep_tokens(text: str) -> list[str]:
    toks: set[str] = set()
    for block in re.findall(r"```[^\n]*\n(.*?)```", text, re.S):
        for ln in block.splitlines():
            s = ln.strip()
            if len(s) >= 8 and not s.startswith("#") and not s.startswith("//"):
                toks.add(s)
    for tok in re.findall(r"`([^`\n]{10,})`", text):
        if ("/" in tok or "\\" in tok or ".py" in tok or tok.startswith("--")) and " " not in tok[:3]:
            toks.add(tok.strip())
    return sorted(toks)


def static_check(live_bytes: bytes, cand_bytes: bytes, retention_min: float = 0.8, max_growth: float = 0.2) -> dict:
    reasons: list[str] = []
    metrics: dict = {}
    for label, b in (("candidate", cand_bytes),):
        if b"\r\n" in b:
            reasons.append(f"{label} has CRLF line endings")
        if b"\xef\xbf\xbd" in b:
            reasons.append(f"{label} has U+FFFD replacement char")
    try:
        live_txt = live_bytes.decode("utf-8")
        cand_txt = cand_bytes.decode("utf-8")
    except UnicodeDecodeError as e:
        return {"pass": False, "reasons": [f"utf-8 decode failed: {e}"], "metrics": {}}
    try:
        lfm, lbody = split_frontmatter(live_txt)
        cfm, cbody = split_frontmatter(cand_txt)
    except Exception as e:
        return {"pass": False, "reasons": [f"frontmatter parse failed: {e}"], "metrics": {}}
    if not cbody.strip():
        reasons.append("empty body after frontmatter")
    l_lines = len(live_txt.splitlines())
    c_lines = len(cand_txt.splitlines())
    l_bytes = len(live_bytes)
    c_bytes = len(cand_bytes)
    metrics.update({"live_lines": l_lines, "cand_lines": c_lines,
                    "line_growth": (c_lines - l_lines) / max(1, l_lines),
                    "live_bytes": l_bytes, "cand_bytes": c_bytes,
                    "byte_growth": (c_bytes - l_bytes) / max(1, l_bytes)})
    if c_lines > MAX_SKILL_LINES:
        reasons.append(f"lines {c_lines} > {MAX_SKILL_LINES}")
    if c_lines > math.ceil(l_lines * (1.0 + max_growth)):
        reasons.append(f"line growth {metrics['line_growth']:.1%} > {max_growth:.0%}")
    if c_bytes > math.ceil(l_bytes * (1.0 + max_growth)) + 128:
        reasons.append(f"byte growth {metrics['byte_growth']:.1%} > {max_growth:.0%} (+128B buffer)")
    if cfm.get("name") != lfm.get("name") or not cfm.get("name"):
        reasons.append(f"name changed or missing: {lfm.get('name')} -> {cfm.get('name')}")
    lv, cv = ver_tuple(str(lfm.get("version", "0"))), ver_tuple(str(cfm.get("version", "0")))
    metrics["version"] = {"live": lfm.get("version"), "cand": cfm.get("version")}
    if cv <= lv:
        reasons.append(f"version not bumped: {lfm.get('version')} -> {cfm.get('version')}")
    ldesc = str(lfm.get("description", ""))
    cdesc = str(cfm.get("description", ""))
    metrics["description_chars"] = len(cdesc)
    warnings: list[str] = []
    # 24KB 字节预算只警告不拦截：82/126 存量 live 技能已超 24KB，硬拦会冻结 V2；绝不进 reasons
    if c_bytes > MAX_SKILL_BYTES:
        warnings.append(f"candidate bytes {c_bytes} > {MAX_SKILL_BYTES} (SKILL.md byte budget exceeded; warning only, not a V2 blocker because legacy live skills exceed it)")
    metrics['byte_budget'] = {'limit': MAX_SKILL_BYTES, 'cand_bytes': c_bytes, 'over': c_bytes > MAX_SKILL_BYTES}
    if not cdesc.strip() or len(cdesc) > MAX_DESC_CHARS:
        reasons.append(f"description empty or >{MAX_DESC_CHARS} chars ({len(cdesc)}, AFSS hard limit)")
    elif len(cdesc) > DESC_SOFT_LIMIT:
        warnings.append(f"description {len(cdesc)} > {DESC_SOFT_LIMIT} recommended chars (soft warning)")
    if "<" in cdesc or ">" in cdesc:
        reasons.append("description contains angle brackets < or >")
    if not any("\u4e00" <= ch <= "\u9fff" for ch in cdesc):
        reasons.append("description missing Chinese summary (AFSS)")
    if not any(k in cdesc for k in AFSS_TRIGGERS):
        reasons.append("description missing trigger cue (AFSS)")
    if not any(k in cdesc for k in AFSS_NEGATIONS):
        reasons.append("description missing negative boundary (AFSS)")
    for bw in AFSS_BANNED:
        if bw in cdesc.lower():
            reasons.append(f"description contains banned marketing word {bw!r} (AFSS)")
    for mk in ("module", "modules"):
        if cfm.get(mk) != lfm.get(mk):
            reasons.append(f"{mk} changed in candidate: {lfm.get(mk)} -> {cfm.get(mk)} (use module_classify.py)")
    if str(cfm.get("module", "")) not in VALID_MODULES:
        reasons.append(f"module not in 13 valid codes: {cfm.get('module')!r}")
    if ("适用：" in ldesc or "适用:" in ldesc) and not ("适用：" in cdesc or "适用:" in cdesc):
        reasons.append("description dropped required clause '适用：'")
    if ("不适用：" in ldesc or "不适用:" in ldesc) and not ("不适用：" in cdesc or "不适用:" in cdesc):
        reasons.append("description dropped required clause '不适用：'")
    keep = extract_keep_tokens(live_txt)
    if keep:
        kept = sum(1 for t in keep if t in cand_txt)
        ratio = kept / len(keep)
        metrics["retention"] = {"mode": "code_and_path", "kept": kept, "total": len(keep), "ratio": ratio}
        if ratio < retention_min:
            reasons.append(f"content retention {ratio:.1%} < {retention_min:.0%}")
    else:
        prose_keep = []
        seen_prose = set()
        for ln in lbody.splitlines():
            s = re.sub(r"^[#>*\-\s]+", "", ln).strip()
            if len(s) >= 10 and s not in seen_prose:
                seen_prose.add(s)
                prose_keep.append(s)
                if len(prose_keep) >= 80:
                    break
        if prose_keep:
            kept = sum(1 for t in prose_keep if t in cbody)
            ratio = kept / len(prose_keep)
            metrics["retention"] = {"mode": "prose_lines", "kept": kept, "total": len(prose_keep), "ratio": ratio}
            if ratio < retention_min:
                reasons.append(f"prose content retention {ratio:.1%} < {retention_min:.0%}")
        else:
            metrics["retention"] = {"mode": "empty", "kept": 0, "total": 0, "ratio": 1.0}
    # 包内脚本语法静态预检在临时隔离副本中执行（见 compile_candidate_scripts）
    return {"pass": not reasons, "reasons": reasons, "warnings": warnings, "metrics": metrics}


def compile_candidate_scripts(skill_dir: Path) -> list[str]:
    import py_compile
    errs: list[str] = []
    for p in skill_dir.rglob("*.py"):
        try:
            py_compile.compile(str(p), doraise=True, cfile=os.path.join(tempfile.gettempdir(), f"wb_pyc_{sha256_bytes(str(p).encode())[:12]}.pyc"))
        except Exception as e:
            errs.append(f"{p.relative_to(skill_dir)}: {e}")
    return errs


def ngrams(s: str, n: int = 4) -> set[str]:
    s = re.sub(r"\s+", "", s)
    return {s[i:i + n] for i in range(max(1, len(s) - n + 1))} if len(s) >= n else {s}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if (a or b) else 0.0


V2_DEDUPE_THRESHOLD = 0.92
V2_DEDUPE_REASON = "DEDUPE_HIT"
V2_DEDUPE_DETAIL = "V2_DUPLICATE_PATCH_JACCARD_GE_0.92"


def _dedupe_normalize(s: str) -> str:
    """dedupe 归一化：NFKC + 去掉零宽/格式控制字符(Cf)与全部空白 + casefold。"""
    norm = unicodedata.normalize("NFKC", str(s or ""))
    out = []
    for ch in norm:
        if unicodedata.category(ch) == "Cf" or ch.isspace():
            continue
        out.append(ch)
    return "".join(out).casefold()


def _dedupe_similarity(patch_a: str, patch_b: str) -> tuple[float, str]:
    """归一化补丁文本相似度：长度 <4 退化归一化精确相等，否则 4-gram Jaccard。"""
    na, nb = _dedupe_normalize(patch_a), _dedupe_normalize(patch_b)
    if len(na) < 4 or len(nb) < 4:
        return (1.0 if (na and na == nb) else 0.0), "exact_short"
    sa = {na[i:i + 4] for i in range(len(na) - 3)}
    sb = {nb[i:i + 4] for i in range(len(nb) - 3)}
    return jaccard(sa, sb), "4gram"


def _extract_patch_text(live_text: str | None, cand_text: str | None, mutation_obj: dict | None = None) -> str:
    """提取补丁/edit/diff 文本（绝不用整文件参与 dedupe，避免几乎相同基线 0.997 误杀）。"""
    mo = mutation_obj if isinstance(mutation_obj, dict) else {}
    explicit = mo.get("patch_text")
    if isinstance(explicit, str) and explicit.strip():
        return explicit
    if cand_text is not None:
        added: list[str] = []
        diff_all: list[str] = []
        for ln in difflib.unified_diff((live_text or "").splitlines(), str(cand_text).splitlines(),
                                       lineterm="", n=0):
            if ln.startswith(("+++", "---", "@@", "+++ ", "--- ")):
                continue
            if ln.startswith("+") and not ln.startswith("+++"):
                added.append(ln[1:])
            diff_all.append(ln)
        if added:
            return "\n".join(added)
        if diff_all:
            return "\n".join(diff_all)
    def _edits_text(edits) -> str:
        parts = []
        for e in edits or []:
            if isinstance(e, dict):
                old, new = str(e.get("old", "")), str(e.get("new", ""))
                if new and new != old:
                    parts.append(new)
        return "\n".join(parts)
    t = _edits_text(mo.get("edits"))
    if t:
        return t
    for att in reversed(mo.get("attempts") or []):
        if isinstance(att, dict):
            pt = att.get("patch_text")
            if isinstance(pt, str) and pt.strip():
                return pt
            t = _edits_text(att.get("edits"))
            if t:
                return t
    return ""


_HOLDOUT_REASON_RE = re.compile(
    r"(holdout|留出|封存|UNDERPOWERED|CANDIDATE_REUSE|BLOCKED_HOLDOUT|REJECTED_HOLDOUT|"
    r"holdout_n|holdout_sha|功效门槛|胜败列表|通过率)", re.IGNORECASE)


def _scrub_holdout_negations(text: str) -> str:
    """去掉“holdout untouched/未跑”这类安全否定句，避免把无害字样带进 prompt 或误判为 holdout 派生。"""
    return re.sub(
        r"(holdout[^;，。)]{0,24}(untouched|not\s+touched|not\s+run|not\s+called|未跑|未触碰|未调用|未读取|未接触)"
        r"|不碰\s*holdout|holdout\s*未[^;，。)]*)",
        "", str(text or ""), flags=re.IGNORECASE)


def _is_holdout_derived_reason(text: str) -> bool:
    return bool(_HOLDOUT_REASON_RE.search(_scrub_holdout_negations(text)))


def _norm_usage_tokens(usage) -> tuple[int, int]:
    """兼容映射 usage：优先 prompt_tokens/completion_tokens，也接受 prompt/completion。"""
    if not isinstance(usage, dict):
        return 0, 0
    src = usage.get("tokens") if isinstance(usage.get("tokens"), dict) else usage
    def _int(v) -> int:
        try:
            return max(0, int(v))
        except Exception:
            return 0
    p = src.get("prompt_tokens", src.get("prompt", 0))
    c = src.get("completion_tokens", src.get("completion", 0))
    return _int(p), _int(c)


def _extract_cached_prompt(usage) -> int:
    """读取供应商报告的前缀缓存命中 token 数（兼容 DeepSeek/OpenAI/通用字段），未报告返回 0。"""
    if not isinstance(usage, dict):
        return 0
    srcs = [usage]
    if isinstance(usage.get("tokens"), dict):
        srcs.insert(0, usage["tokens"])
    for src in srcs:
        for k in ("prompt_cache_hit_tokens", "cached_prompt_tokens"):
            if src.get(k) is not None:
                try:
                    return max(0, int(src.get(k) or 0))
                except Exception:
                    pass
        det = src.get("prompt_tokens_details")
        if isinstance(det, dict) and det.get("cached_tokens") is not None:
            try:
                return max(0, int(det.get("cached_tokens") or 0))
            except Exception:
                pass
        if src.get("cached_tokens") is not None and src.get("prompt_tokens") is not None:
            try:
                return max(0, int(src.get("cached_tokens") or 0))
            except Exception:
                pass
    return 0


def _split_cached_prompt(usage) -> tuple[int, int, int]:
    """返回 (未命中缓存 prompt, completion, 缓存命中 prompt)。供应商不报缓存字段时 cached=0（全额计）。"""
    p, c = _norm_usage_tokens(usage)
    cached = min(p, _extract_cached_prompt(usage))
    return max(0, p - cached), c, cached


def _tokens_dict(prompt: int = 0, completion: int = 0) -> dict:
    p, c = max(0, int(prompt or 0)), max(0, int(completion or 0))
    return {"prompt": p, "completion": c, "total": p + c}


class BudgetTracker:
    """累计 token 预算追踪器（线程安全）：只统计真实发生的 API 调用，缓存命中不计新增消耗。"""

    def __init__(self, budget_tokens: int | None = None, prompt: int = 0, completion: int = 0):
        self.budget = int(budget_tokens) if budget_tokens is not None else None
        self.prompt = max(0, int(prompt or 0))
        self.completion = max(0, int(completion or 0))
        self.cached_prompt = 0
        self.lock = threading.Lock()
        self.aborted = False

    @property
    def spent(self) -> int:
        with self.lock:
            return self.prompt + self.completion

    def add_usage(self, usage) -> None:
        p, c, cached = _split_cached_prompt(usage)
        if p or c or cached:
            with self.lock:
                self.prompt += p
                self.completion += c
                self.cached_prompt += cached
            if self.budget is not None and self.spent >= self.budget:
                self.aborted = True

    def exceeded(self) -> bool:
        if self.budget is None:
            return False
        hit = self.spent >= self.budget
        if hit:
            with self.lock:
                self.aborted = True
        return hit

    def to_dict(self) -> dict:
        with self.lock:
            return {"budget_tokens": self.budget, "prompt": self.prompt,
                    "completion": self.completion, "spent": self.prompt + self.completion,
                    "cached_prompt": self.cached_prompt, "raw_prompt": self.prompt + self.cached_prompt,
                    "accounting": "uncached_prompt_plus_completion",
                    "aborted": bool(self.aborted)}


def _call_llm_budget(messages: list[dict], cfg: dict, max_tokens: int, tracker: BudgetTracker | None = None):
    """带预算熔断的 call_llm 包装：超额不再发 API 请求，返回 BUDGET_ABORTED 错误；保持 call_llm 原签名调用。"""
    if tracker is not None and tracker.exceeded():
        return None, {"prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0}, (
            f"BUDGET_ABORTED: cumulative tokens {tracker.spent} >= budget {tracker.budget}"
        )
    raw, usage, err = call_llm(messages, cfg, max_tokens)
    if tracker is not None:
        tracker.add_usage(usage)
    return raw, usage, err


def _is_retryable_case_error(err) -> bool:
    """可重试的作答/传输错误：429/401/403/配额/预算熔断绝不重试，防止烧穿配额与拖慢熔断。"""
    t = str(err or "").strip().lower()
    if not t:
        return False
    if "budget_aborted" in t:
        return False
    if any(k in t for k in ("429", "401", "403", "400", "insufficient_quota", "invalid api key", "unauthorized", "forbidden", "配额")):
        return False
    return any(k in t for k in (
        "truncated", "finish_reason=length", "empty_response", "null response",
        "timeout", "timed out", "urlerror", "connection", "http 5", "http 50", "http 52",
        "temporarily unavailable", "bad gateway", "gateway time", "internal server error",
    ))


def _merge_usage_dict(u1, u2) -> dict:
    p1, c1 = _norm_usage_tokens(u1)
    p2, c2 = _norm_usage_tokens(u2)
    out = dict(u2) if isinstance(u2, dict) else {}
    out["prompt_tokens"] = p1 + p2
    out["completion_tokens"] = c1 + c2
    ch = _extract_cached_prompt(u1) + _extract_cached_prompt(u2)
    if ch or _extract_cached_prompt(u1) or _extract_cached_prompt(u2):
        out["prompt_cache_hit_tokens"] = ch
    return out


def _save_shared_cache_json(path: Path, obj) -> None:
    """并发安全原子写共享只读基线缓存（唯一临时文件名 + os.replace）。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        os.replace(str(tmp), str(path))
    finally:
        try:
            if tmp.exists():
                tmp.unlink()
        except Exception:
            pass


def _norm_tokens(obj) -> dict | None:
    """归一为 run_suite_cases 风格 {prompt, completion, total}；不可解析返回 None。"""
    if obj is None or isinstance(obj, bool):
        return None
    if isinstance(obj, (int, float)):
        t = max(0, int(obj))
        return {"prompt": t, "completion": 0, "total": t}
    if isinstance(obj, str):
        try:
            obj = json.loads(obj)
        except Exception:
            return None
    if not isinstance(obj, dict):
        return None
    src = obj.get("tokens") if isinstance(obj.get("tokens"), dict) else obj
    def _int(v) -> int:
        try:
            return max(0, int(v))
        except Exception:
            return 0
    p = _int(src.get("prompt", src.get("prompt_tokens", 0)))
    c = _int(src.get("completion", src.get("completion_tokens", 0)))
    total = p + c if (p or c) else _int(src.get("total", src.get("total_tokens", 0)))
    if p == 0 and c == 0 and total > 0:
        p = total
    return {"prompt": p, "completion": c, "total": total}


def _add_tokens(a: dict | None, b: dict | None) -> dict:
    aa = _norm_tokens(a) or _tokens_dict()
    bb = _norm_tokens(b) or _tokens_dict()
    return _tokens_dict(aa["prompt"] + bb["prompt"], aa["completion"] + bb["completion"])


def _parse_json_or_raw(raw):
    """CLI 传入的 JSON 字符串：解析成功返回对象，失败容错保留原串。"""
    if raw is None or not isinstance(raw, str):
        return raw
    s = raw.strip()
    if not s:
        return raw
    try:
        return json.loads(s)
    except Exception:
        return raw


def _normalize_improver_version(v) -> str:
    s = str(v or "V1").strip().upper()
    return s if s in ("V1", "V2") else "V1"


def _parse_v2_features(raw) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, (list, tuple, set)):
        items = [str(x) for x in raw]
    else:
        items = str(raw).split(",")
    out: list[str] = []
    for item in items:
        s = item.strip().lower()
        if s and s not in out:
            out.append(s)
    return out


def _load_mutation_report_obj(args) -> dict | None:
    mr = getattr(args, "mutation_report", None)
    if isinstance(mr, dict):
        return mr
    if isinstance(mr, (str, Path)) and str(mr).strip():
        s = str(mr).strip()
        p = Path(s)
        if p.exists():
            try:
                obj = load_json(p)
                if isinstance(obj, dict):
                    return obj
            except Exception:
                pass
        if s.startswith("{"):
            try:
                obj = json.loads(s)
                if isinstance(obj, dict):
                    return obj
            except Exception:
                pass
    return None


def _extract_mutate_cost(args, mr_obj: dict | None = None) -> tuple[dict | None, float | None]:
    if mr_obj is None:
        mr_obj = _load_mutation_report_obj(args)
    tokens = None
    wall = None
    if isinstance(mr_obj, dict):
        tokens = mr_obj.get("tokens")
        if tokens is None:
            tokens = mr_obj.get("mutate_tokens")
        wall = mr_obj.get("wall_clock_sec")
        if wall is None:
            wall = mr_obj.get("mutate_wall_clock_sec")
    if _norm_tokens(tokens) is None:
        tokens = getattr(args, "mutate_tokens", None)
    if wall is None:
        wall = getattr(args, "mutate_wall_clock_sec", None)
    try:
        wall_f = float(wall) if wall is not None and not isinstance(wall, bool) else None
    except Exception:
        wall_f = None
    return _norm_tokens(tokens), wall_f


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, p)


def append_ledger(entry: dict) -> None:
    append_jsonl(LEDGER_DIR / "runs.jsonl", entry)


def audit_suite(suite_dir: Path, include_holdout: bool = True) -> dict:
    """审计考卷；include_holdout=False 时只读 spec+train+val（critic 前绝不读 holdout 内容）。"""
    reasons: list[str] = []
    warns: list[str] = []
    splits: dict[str, list] = {}
    checked_splits = [sp for sp in SPLITS if include_holdout or sp != "holdout"]
    spec_path = suite_dir / "spec.json"
    if not spec_path.exists():
        reasons.append("missing spec.json")
        spec = {}
    else:
        try:
            spec = load_json(spec_path)
            if not isinstance(spec, dict):
                reasons.append("spec.json must be a JSON object")
                spec = {}
        except Exception as e:
            reasons.append(f"invalid spec.json: {e}")
            spec = {}
    catalog_names: set[str] = set()
    is_routing = spec.get("mode") == "routing"
    target_name = None
    if is_routing:
        cat = spec.get("catalog")
        if not isinstance(cat, list) or not cat:
            reasons.append("routing spec missing non-empty catalog list")
        else:
            for idx_c, item in enumerate(cat):
                if not isinstance(item, dict):
                    reasons.append(f"catalog[{idx_c}] must be an object")
                    continue
                nm = item.get("name")
                ds = item.get("description")
                if not isinstance(nm, str) or not nm.strip():
                    reasons.append(f"catalog[{idx_c}] missing non-empty name")
                    continue
                if not isinstance(ds, str) or not ds.strip():
                    reasons.append(f"catalog[{idx_c}] ({nm}) missing non-empty description")
                if nm in catalog_names:
                    reasons.append(f"duplicate catalog skill name: {nm}")
                catalog_names.add(nm)
            tm = re.match(r"^route\d*_(.+)$", suite_dir.name)
            if tm:
                target_name = tm.group(1)
                if catalog_names and target_name not in catalog_names:
                    reasons.append(f"routing target {target_name!r} not found in catalog")
    seen_global_ids: set[str] = set()
    routing_balance = {"target_pos": 0, "neighbor_neg": 0, "none_neg": 0}
    for sp in checked_splits:
        f = suite_dir / f"{sp}.json"
        if not f.exists():
            reasons.append(f"missing {sp}.json")
            splits[sp] = []
            continue
        arr = load_json(f)
        if not isinstance(arr, list) or not arr:
            reasons.append(f"{sp}.json must be a non-empty list")
            splits[sp] = []
            continue
        ids: set[str] = set()
        for i, c in enumerate(arr):
            cid = c.get("id")
            for req in ("id", "prompt", "fields", "expected"):
                if req not in c:
                    reasons.append(f"{sp}[{i}] missing field {req}")
            if cid in ids:
                reasons.append(f"duplicate id in {sp}: {cid}")
            ids.add(cid)
            if cid in seen_global_ids:
                reasons.append(f"id reused across splits: {cid}")
            seen_global_ids.add(cid)
            fields = c.get("fields") or []
            exp = c.get("expected") or {}
            if not isinstance(fields, list) or not fields:
                reasons.append(f"{sp}/{cid} fields empty or not list")
            elif set(fields) != set(exp.keys()):
                reasons.append(f"{sp}/{cid} expected keys {sorted(exp.keys())} != fields {sorted(fields)}")
            if not str(c.get("prompt", "")).strip():
                reasons.append(f"{sp}/{cid} empty prompt")
            if is_routing:
                sel = exp.get("selected")
                if not isinstance(sel, str) or not sel.strip():
                    reasons.append(f"{sp}/{cid} routing expected.selected must be non-empty string")
                elif catalog_names and sel != "none" and sel not in catalog_names:
                    reasons.append(f"{sp}/{cid} expected.selected {sel!r} not in catalog or 'none'")
                elif sel == "none":
                    routing_balance["none_neg"] += 1
                elif target_name and sel == target_name:
                    routing_balance["target_pos"] += 1
                else:
                    routing_balance["neighbor_neg"] += 1
        splits[sp] = arr
    if is_routing and routing_balance["none_neg"] == 0:
        warns.append("routing suite has 0 hard 'none' negative cases (recommend >=10% to guard description over-expansion)")
    max_cross_sim = 0.0
    max_pair = None
    for i, a in enumerate(checked_splits):
        for b in checked_splits[i + 1:]:
            for ca in splits[a]:
                for cb in splits[b]:
                    sim = jaccard(ngrams(ca.get("prompt", "")), ngrams(cb.get("prompt", "")))
                    if sim > max_cross_sim:
                        max_cross_sim, max_pair = sim, (ca["id"], cb["id"])
                    if sim >= 0.78:
                        reasons.append(f"cross-split leak {a}/{ca['id']} ~ {b}/{cb['id']} sim={sim:.3f} >= 0.78")
                    elif sim >= 0.62:
                        warns.append(f"high cross-split similarity {a}/{ca['id']} ~ {b}/{cb['id']} sim={sim:.3f}")
    out = {"pass": not reasons, "reasons": reasons, "warnings": warns, "include_holdout": bool(include_holdout),
           "counts": {k: len(v) for k, v in splits.items()},
           "max_cross_split_jaccard": round(max_cross_sim, 4), "max_pair": max_pair}
    if is_routing:
        out["routing_balance"] = routing_balance
    return out


def norm_val(v, sp: str):
    if isinstance(v, str):
        s = re.sub(r"\s+", " ", v.strip())
        return s.lower() if sp in ("action", "route", "decision", "level", "mode", "type") else s
    return v


def run_from_answers(skill_text: str, suite_dir: Path, split: str, model_label: str, answers_path: Path) -> dict:
    spec = load_json(suite_dir / "spec.json") if (suite_dir / "spec.json").exists() else {}
    cases = load_json(suite_dir / f"{split}.json")
    split_sha = sha256_bytes(json.dumps([cases, spec], sort_keys=True, ensure_ascii=False).encode("utf-8"))
    amap = {}
    emap = {}
    file_models = set()
    has_model_count = 0
    for ln in answers_path.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            d = json.loads(ln)
            cid = d.get("id")
            if not isinstance(cid, str) or not cid.strip():
                raise ValueError(f"invalid or missing answer id: {cid!r}")
            if cid in amap:
                raise ValueError(f"duplicate answer id: {cid}")
            if d.get("split_sha256") and str(d["split_sha256"]) != split_sha:
                raise ValueError(f"split_sha256 mismatch on answer id {cid}: expected {split_sha}, got {d['split_sha256']}")
            resp = d["response"] if "response" in d else d.get("content")
            if resp is not None and not isinstance(resp, str):
                raise ValueError(f"answer response for {cid} must be string or null, got {type(resp).__name__}")
            amap[cid] = resp
            emap[cid] = str(d["error"]) if d.get("error") else None
            mdl = d.get("model")
            if mdl is not None and str(mdl).strip():
                file_models.add(str(mdl).strip())
                has_model_count += 1
    if 0 < has_model_count < len(amap):
        raise ValueError(f"partial missing responder model in answers file ({has_model_count}/{len(amap)} rows specified)")
    if len(file_models) > 1:
        raise ValueError(f"mixed responder models in one answers file: {sorted(file_models)}")
    missing = [c["id"] for c in cases if c["id"] not in amap]
    if missing:
        raise ValueError(f"missing answers for ids: {missing[:5]} (total {len(missing)})")
    case_ids = {c["id"] for c in cases}
    extra = sorted(set(amap) - case_ids)
    if extra:
        raise ValueError(f"unexpected answer ids not in {split}: {extra[:5]} (total {len(extra)})")
    if has_model_count == len(amap) and file_models:
        responder = sorted(file_models)[0]
        provenance = "self_reported"
    elif model_label and str(model_label).strip():
        responder = str(model_label).strip()
        provenance = "cli_label_fallback"
    else:
        raise ValueError("missing responder model in answers file and no --model-label provided")
    results = [score_case(c, amap[c["id"]], emap[c["id"]]) for c in cases]
    n_pass = sum(1 for r in results if r["pass"])
    n_err = sum(1 for r in results if r["status"] == "error")
    return {
        "model": responder, "responder_model": responder,
        "provenance": provenance,
        "transport_model_label": model_label,
        "split": split, "skill_sha256": sha256_bytes(skill_text.encode("utf-8")),
        "split_sha256": split_sha,
        "total": len(cases), "passed": n_pass, "errors": n_err, "pass_rate": round(n_pass / len(cases), 4),
        "tokens": {"prompt": 0, "completion": 0, "total": 0, "cost_incomplete": True,
                   "note": "external AI answers; token usage unrecorded by provider"},
        "results": results, "from_cache": False, "from_external_answers": True,
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
    }


def score_case(case: dict, raw_text: str | None, transport_error: str | None) -> dict:
    if transport_error is not None:
        return {"id": case["id"], "status": "error", "pass": False, "error": transport_error, "raw": (raw_text if isinstance(raw_text, str) else "")[:600]}
    if raw_text is None:
        return {"id": case["id"], "status": "error", "pass": False, "error": "null response", "raw": ""}
    if not isinstance(raw_text, str):
        return {"id": case["id"], "status": "error", "pass": False, "error": f"INVALID_RESPONSE_TYPE: {type(raw_text).__name__}", "raw": str(raw_text)[:600]}
    txt = raw_text.strip()
    txt = re.sub(r"^```(?:json)?\s*", "", txt)
    txt = re.sub(r"\s*```$", "", txt)
    s0, s1 = txt.find("{"), txt.rfind("}")
    obj = None
    if s0 != -1 and s1 > s0:
        try:
            obj = json.loads(txt[s0:s1 + 1])
        except Exception:
            obj = None
    if not isinstance(obj, dict):
        return {"id": case["id"], "status": "fail", "pass": False, "error": "JSON_PARSE_FAIL", "raw": raw_text[:600]}
    mismatches = []
    set_keys = case.get("set_keys", ["tags", "steps", "order", "actions", "checks", "missing"])
    for k, ev in case["expected"].items():
        if k not in obj:
            mismatches.append(f"missing key {k}")
            continue
        av = obj[k]
        if isinstance(ev, bool) != isinstance(av, bool):
            ok = False
        elif isinstance(ev, list) and isinstance(av, list) and k in set_keys:
            n_ev = sorted(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in ev)
            n_av = sorted(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in av)
            ok = n_ev == n_av
        else:
            ok = norm_val(av, k) == norm_val(ev, k)
        if not ok:
            mismatches.append(f"{k}: expected={ev!r} got={av!r}")
    return {"id": case["id"], "status": "pass" if not mismatches else "fail",
            "pass": not mismatches, "mismatches": mismatches, "output": obj, "raw": raw_text[:1200]}


def build_messages(skill_text: str, case: dict, spec: dict) -> list[dict]:
    if spec.get("mode") == "routing":
        fm, _ = split_frontmatter(skill_text)
        target_name, cand_desc = fm.get("name"), str(fm.get("description", ""))
        lines = []
        names = []
        for item in spec["catalog"]:
            nm = item["name"]
            ds = cand_desc if nm == target_name else item["description"]
            lines.append(f"- {nm}: {ds}")
            names.append(nm)
        sys_p = (
            "你是技能路由调度器。你只能看到以下技能清单的 name 和 description（看不到技能正文）。"
            "请根据用户请求判断最应该加载哪一个技能来处理；如果清单中没有真正适用的技能（例如用户问简单常识/日常闲聊/通用常识直接答即可），必须选 none。\n"
            "只输出一个合法 JSON 对象，不要输出任何解释。格式：{\"selected\": \"技能name或none\"}\n\n"
            "可用技能清单：\n" + "\n".join(lines)
        )
        user_p = f"用户请求：「{case['prompt'].strip()}」\n只输出 JSON：字段 selected(string)。候选取值限定：{', '.join(names)} 或 none。"
        return [{"role": "system", "content": sys_p}, {"role": "user", "content": user_p}]
    mode = spec.get("context_mode", "body_only")
    st = split_frontmatter(skill_text)[1] if mode == "body_only" else skill_text
    sys_p = (
        "你是严格按以下技能说明工作的执行器。请先阅读技能内容，再按用户的任务场景作出判断与输出。\n"
        "只输出一个合法 JSON 对象，不要输出 Markdown 代码围栏，不要输出任何解释文字。\n\n"
        "=== 技能内容开始 ===\n" + st + "\n=== 技能内容结束 ==="
    )
    field_desc = "、".join(f"{k}({v})" for k, v in case.get("field_types", {k: "按技能规则确定取值" for k in case["fields"]}).items())
    user_p = (
        case["prompt"].strip() +
        f"\n\n请严格输出一个 JSON 对象，必须包含且仅按上述技能规则填写以下字段：{field_desc}。"
        f"字段名固定为：{', '.join(case['fields'])}。取值必须简洁规范（枚举值按技能规定的字面写法），不要自造同义词。"
    )
    return [{"role": "system", "content": sys_p}, {"role": "user", "content": user_p}]


def load_model_cfg(model_id: str, models_json: str | None = None) -> dict:
    env_models = os.environ.get("RSI_MODELS_JSON", "").strip()
    candidates: list[Path] = []
    if models_json:
        candidates.append(Path(models_json))
    if env_models:
        for part in env_models.split(os.pathsep):
            if part.strip():
                candidates.append(Path(part.strip()))
    candidates.append(Path.home() / ".workbuddy" / "models.json")

    seen: set[str] = set()
    last_err: Exception | None = None
    for p in candidates:
        key = str(p.resolve()) if p.exists() else str(p)
        if key in seen:
            continue
        seen.add(key)
        if not p.exists():
            continue
        try:
            arr = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            last_err = exc
            continue
        if isinstance(arr, dict):
            arr = arr.get("models", [])
        for m in arr:
            if isinstance(m, dict) and m.get("id") == model_id:
                cfg = dict(m)
                backups = cfg.get("backup_endpoints")
                if isinstance(backups, list) and backups and not cfg.get("url"):
                    first_b = backups[0]
                    if isinstance(first_b, dict) and first_b.get("url"):
                        cfg["url"] = first_b["url"]
                        b_key = first_b.get("apiKey") or first_b.get("api_key")
                        if b_key:
                            cfg["apiKey"] = b_key
                            cfg["api_key"] = b_key
                if not cfg.get("apiKey") and cfg.get("api_key"):
                    cfg["apiKey"] = cfg["api_key"]
                key_env = str(cfg.get("apiKeyEnv") or "").strip()
                raw_key = cfg.get("apiKey")
                if isinstance(raw_key, dict) and raw_key.get("$wbEncrypted"):
                    # WorkBuddy 加密凭据信封：不在 Python 侧解密、不落盘、不打印明文；
                    # 交给官方 WorkBuddy 运行时里的 wb_credential_broker.cjs 用原生
                    # credential-protection + ModelsJsonStorage 在内存中解析并直接发起请求。
                    cfg["_wb_encrypted"] = True
                    cfg["_wb_config_dir"] = str(p.resolve().parent)
                    cfg["apiKey"] = ""
                    cfg["api_key"] = ""
                elif isinstance(raw_key, str):
                    em = re.fullmatch(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", raw_key.strip())
                    if em:
                        env_val = os.environ.get(em.group(1), "").strip()
                        if env_val:
                            cfg["apiKey"] = env_val
                if (key_env and (not cfg.get("_wb_encrypted"))
                        and (not cfg.get("apiKey") or str(cfg.get("apiKey")).strip().startswith("${"))):
                    env_val = os.environ.get(key_env, "").strip()
                    if env_val:
                        cfg["apiKey"] = env_val
                return cfg
    if last_err is not None:
        raise KeyError(f"model id {model_id} not found in {candidates[-1]} (last_err={last_err})")
    raise KeyError(f"model id {model_id} not found in {[str(c) for c in candidates]}")


def _find_workbuddy_app_exe() -> Path | None:
    env_exe = os.environ.get("WORKBUDDY_APP_EXE", "").strip()
    cands: list[Path] = []
    if env_exe:
        cands.append(Path(env_exe))
    for base in (Path("D:/WorkBuddy/versions"), Path("C:/Program Files/WorkBuddy/versions"),
                 Path.home() / "AppData" / "Local" / "Programs" / "WorkBuddy" / "versions"):
        if base.is_dir():
            for d in sorted(base.iterdir(), reverse=True):
                exe = d / "WorkBuddy-app.exe"
                if exe.exists():
                    cands.append(exe)
                    break
    for c in cands:
        if c.exists():
            return c
    return None


def _call_llm_wb_broker(messages: list[dict], cfg: dict, max_tokens: int, timeout: int = 90,
                        retries: int = 2, temperature: float = 0.0) -> tuple[str | None, dict, str | None]:
    """调用 WorkBuddy 官方运行时的凭据 broker：明文密钥只在 broker 进程内存里，
    不进入 Python、不写盘、不进日志。返回形状与 call_llm 一致。"""
    exe = _find_workbuddy_app_exe()
    broker = Path(__file__).resolve().with_name("wb_credential_broker.cjs")
    call_t0 = time.time()
    total_prompt = 0
    total_completion = 0
    total_cached_prompt = 0
    last_finish_reason = None
    last_err = None

    def _agg() -> dict:
        return {"prompt_tokens": total_prompt, "completion_tokens": total_completion,
                "prompt_cache_hit_tokens": min(total_prompt, total_cached_prompt),
                "latency_ms": int((time.time() - call_t0) * 1000),
                "finish_reason": last_finish_reason}

    if exe is None or not broker.exists():
        return None, _agg(), "WORKBUDDY_BROKER_UNAVAILABLE: WorkBuddy-app.exe or wb_credential_broker.cjs missing"
    payload = {"model": cfg["id"], "messages": messages, "max_tokens": max_tokens,
               "temperature": temperature, "timeout_ms": max(1000, int(timeout * 1000)),
               "config_dir": cfg.get("_wb_config_dir", "")}
    env = dict(os.environ)
    env["ELECTRON_RUN_AS_NODE"] = "1"
    for attempt in range(retries + 1):
        try:
            proc = subprocess.run(
                [str(exe), str(broker)], input=json.dumps(payload, ensure_ascii=False),
                text=True, encoding="utf-8", errors="replace", capture_output=True,
                timeout=timeout + 45, env=env,
            )
            lines = [ln.strip() for ln in (proc.stdout or "").splitlines() if ln.strip()]
            obj = None
            for ln in reversed(lines):
                if ln.startswith("{"):
                    try:
                        obj = json.loads(ln)
                        break
                    except Exception:
                        continue
            if not isinstance(obj, dict):
                last_err = "BROKER_BAD_OUTPUT: " + ((proc.stderr or proc.stdout or "")[-200:]).replace("\n", " ")
            else:
                u = obj.get("usage")
                if isinstance(u, dict):
                    up, uc = _norm_usage_tokens(u)
                    total_prompt += up
                    total_completion += uc
                    total_cached_prompt += min(up, _extract_cached_prompt(u))
                if obj.get("ok"):
                    last_finish_reason = obj.get("finish_reason")
                    content = obj.get("content") or ""
                    if last_finish_reason == "length":
                        return content, _agg(), f"TRUNCATED: finish_reason=length (max_tokens={max_tokens})"
                    if not isinstance(content, str) or not content.strip():
                        last_err = "EMPTY_RESPONSE"
                    else:
                        return content, _agg(), None
                else:
                    last_err = str(obj.get("error") or "BROKER_ERROR")
                    err_l = last_err.lower()
                    if any(k in err_l for k in ("insufficient_quota", "http 400", "http 401", "http 403",
                                                "quota", "model id not found", "broker")):
                        break
        except subprocess.TimeoutExpired:
            last_err = "BROKER_TIMEOUT"
        except Exception as e:  # noqa: BLE001
            last_err = f"{type(e).__name__}: {e}"
        if attempt < retries:
            time.sleep(1.5 * (attempt + 1))
    return None, _agg(), last_err


def call_llm(messages: list[dict], cfg: dict, max_tokens: int, timeout: int = 90, retries: int = 2,
             temperature: float = 0.0) -> tuple[str | None, dict, str | None]:
    if cfg.get("_wb_encrypted"):
        return _call_llm_wb_broker(messages, cfg, max_tokens, timeout=timeout, retries=retries, temperature=temperature)
    url = cfg["url"].rstrip("/")
    if not url.endswith("/chat/completions"):
        url = url + "/chat/completions"
    body = {"model": cfg["id"], "temperature": temperature, "max_tokens": max_tokens, "messages": messages}
    last_err = None
    call_t0 = time.time()
    total_prompt = 0
    total_completion = 0
    total_cached_prompt = 0
    last_finish_reason = None

    def _absorb_usage(u) -> None:
        nonlocal total_prompt, total_completion, total_cached_prompt
        if isinstance(u, dict):
            up, uc = _norm_usage_tokens(u)
            total_prompt += up
            total_completion += uc
            total_cached_prompt += min(up, _extract_cached_prompt(u))

    def _aggregate_usage() -> dict:
        return {"prompt_tokens": total_prompt, "completion_tokens": total_completion,
                "prompt_cache_hit_tokens": min(total_prompt, total_cached_prompt),
                "latency_ms": int((time.time() - call_t0) * 1000),
                "finish_reason": last_finish_reason}

    for attempt in range(retries + 1):
        req = urllib.request.Request(
            url, data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": "Bearer " + cfg["apiKey"], "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.loads(r.read().decode("utf-8"))
            if not isinstance(d, dict):
                raise ValueError("response is not a JSON object")
            _absorb_usage(d.get("usage"))
            choice = d["choices"][0]
            msg = choice["message"]
            finish_reason = choice.get("finish_reason")
            last_finish_reason = finish_reason
            content = msg.get("content") or ""
            if finish_reason == "length":
                return content, _aggregate_usage(), f"TRUNCATED: finish_reason=length (max_tokens={max_tokens})"
            if not isinstance(content, str) or not content.strip():
                last_err = "EMPTY_RESPONSE"
            else:
                return content, _aggregate_usage(), None
        except urllib.error.HTTPError as e:
            raw_detail = e.read()
            detail = raw_detail.decode("utf-8", "ignore")[:300]
            try:
                ed = json.loads(raw_detail.decode("utf-8", "ignore"))
                if isinstance(ed, dict):
                    _absorb_usage(ed.get("usage"))
            except Exception:
                pass
            last_err = f"HTTP {e.code}: {detail}"
            if e.code in (400, 401, 403):
                break
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
        if attempt < retries:
            time.sleep(1.5 * (attempt + 1))
    return None, _aggregate_usage(), last_err


def run_suite_cases(skill_text: str, suite_dir: Path, split: str, model_id: str,
                    workers: int = 4, models_json: str | None = None, use_cache: bool = True,
                    offline_runner=None, baseline_cache_dir: Path | None = None,
                    expected_baseline_sha: str | None = None, budget_tracker: BudgetTracker | None = None,
                    error_retries: int | None = None) -> dict:
    spec_p = suite_dir / "spec.json"
    spec = load_json(spec_p) if spec_p.exists() else {}
    cases = load_json(suite_dir / f"{split}.json")
    max_tokens = int(spec.get("max_tokens", 1600))
    skill_sha = sha256_bytes(skill_text.encode("utf-8"))
    split_sha = sha256_bytes(json.dumps([cases, spec], sort_keys=True, ensure_ascii=False).encode("utf-8"))
    if error_retries is None:
        try:
            error_retries = int(os.environ.get("RSI_EVAL_ERROR_RETRIES", "2") or 0)
        except Exception:
            error_retries = 2
    er_eff = max(0, int(error_retries))
    # 共享基线缓存仅对「精确匹配冻结基线 skill_sha」的文本开放；候选文本物理上只能写各自隔离缓存（保 H1）
    use_shared_bc = (offline_runner is None and baseline_cache_dir is not None
                     and expected_baseline_sha is not None and skill_sha == expected_baseline_sha)
    cache_dir_use = Path(baseline_cache_dir) if use_shared_bc else CACHE_DIR
    cache_key = sha256_bytes(f"v3|{model_id}|{skill_sha}|{split_sha}|{max_tokens}|er{er_eff}".encode())
    cache_dir_use.mkdir(parents=True, exist_ok=True)
    cache_f = cache_dir_use / f"{cache_key}.json"
    if use_cache and offline_runner is None and cache_f.exists():
        cached = load_json(cache_f)
        cached["from_cache"] = True
        cached["cached_tokens"] = _norm_tokens(cached.get("tokens")) or _tokens_dict()
        cached["tokens"] = _tokens_dict()
        if use_shared_bc:
            cached["cache_scope"] = "shared_baseline"
        return cached

    results = [None] * len(cases)
    budget_skipped = False
    error_retries_used = 0
    if offline_runner is not None:
        for i, c in enumerate(cases):
            if budget_tracker is not None and budget_tracker.exceeded():
                budget_skipped = True
                for j in range(i, len(cases)):
                    results[j] = {"id": cases[j]["id"], "status": "error", "pass": False,
                                  "error": "BUDGET_ABORTED", "raw": ""}
                break
            raw_out = offline_runner(skill_text, c)
            off_usage = None
            if (isinstance(raw_out, tuple) and len(raw_out) == 2
                    and isinstance(raw_out[1], (dict, type(None)))):
                raw_out, off_usage = raw_out[0], raw_out[1]
            res_i = score_case(c, raw_out, None)
            if isinstance(off_usage, dict) and off_usage:
                res_i["usage"] = off_usage
                if budget_tracker is not None:
                    budget_tracker.add_usage(off_usage)
            results[i] = res_i
    else:
        cfg = load_model_cfg(model_id, models_json)

        def work(i_c, mt_override=None):
            i, c = i_c
            mt = int(mt_override) if mt_override is not None else max_tokens
            raw, usage, err = _call_llm_budget(build_messages(skill_text, c, spec), cfg, mt, tracker=budget_tracker)
            return i, score_case(c, raw, err), usage

        todo = list(enumerate(cases))
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
            for i, res, usage in ex.map(work, todo):
                if res.get("error") and "BUDGET_ABORTED" in str(res.get("error")):
                    budget_skipped = True
                results[i] = res
                results[i]["usage"] = usage
        # 维度2.3：作答报错（超时/TRUNCATED/5xx/空响应等）先重试，重试仍报错才保留 status=error（门禁照旧不放行）
        pending = [i for i in range(len(cases))
                   if results[i] and results[i].get("status") == "error"
                   and _is_retryable_case_error(results[i].get("error"))]
        for _r in range(er_eff):
            if not pending or (budget_tracker is not None and budget_tracker.exceeded()):
                break
            error_retries_used += 1
            retry_jobs = []
            for i in pending:
                old_err = str(results[i].get("error") or "")
                mt_i = min(int(max_tokens * 1.5), 8192) if "TRUNCATED" in old_err.upper() else max_tokens
                retry_jobs.append((i, mt_i))
            next_pending = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
                futs = {ex.submit(work, (i, cases[i]), mt_i): (i, mt_i) for i, mt_i in retry_jobs}
                for fut in concurrent.futures.as_completed(futs):
                    i, mt_i = futs[fut]
                    try:
                        _i, res2, usage2 = fut.result()
                    except Exception as exc:  # noqa: BLE001
                        res2 = score_case(cases[i], None, f"{type(exc).__name__}: {exc}")
                        usage2 = None
                    merged_u = _merge_usage_dict(results[i].get("usage"), usage2)
                    res2["usage"] = merged_u
                    results[i] = res2
                    if res2.get("status") == "error" and _is_retryable_case_error(res2.get("error")):
                        next_pending.append(i)
            pending = sorted(next_pending)

    n_pass = sum(1 for r in results if r and r["pass"])
    n_err = sum(1 for r in results if not r or r["status"] == "error")
    token_sum = {"prompt": 0, "completion": 0, "cached": 0}
    for r in results:
        if not r:
            continue
        _up, _uc, _ch = _split_cached_prompt(r.get("usage"))
        token_sum["prompt"] += _up
        token_sum["completion"] += _uc
        token_sum["cached"] += _ch
    pt, ct = token_sum["prompt"], token_sum["completion"]
    out = {
        "model": model_id, "responder_model": model_id, "split": split, "skill_sha256": skill_sha, "split_sha256": split_sha,
        "max_tokens": max_tokens, "total": len(cases), "passed": n_pass, "errors": n_err,
        "pass_rate": round(n_pass / len(cases), 4),
        "tokens": {"prompt": pt, "completion": ct, "total": pt + ct},
        "results": results, "from_cache": False,
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
    }
    out["raw_prompt_tokens"] = pt + token_sum["cached"]
    out["cached_prompt_tokens"] = token_sum["cached"]
    out["token_accounting"] = "uncached_prompt_plus_completion"
    if error_retries_used:
        out["error_retries_used"] = error_retries_used
    if budget_skipped:
        out["budget_aborted"] = True
    if use_shared_bc:
        out["cache_scope"] = "shared_baseline"
    if offline_runner is None and not budget_skipped:
        if use_shared_bc:
            _save_shared_cache_json(cache_f, out)
        else:
            save_json(cache_f, out)
    return out


def exact_paired_p_value(wins: int, losses: int) -> float:
    """不一致配对（wins, losses）上的精确双侧符号 / McNemar 检验 p 值。

    对二元 pass/fail 配对结果，条件于 m=wins+losses 个不一致对，其分布与精确双侧配对置换检验完全等价；
    lost=0 时最小可达 p = 2 / 2^m（m=5 为 0.0625，m>=6 才可达 <0.05）。
    """
    m = wins + losses
    if m == 0:
        return 1.0
    obs = abs(wins - losses)
    num = sum(math.comb(m, k) for k in range(m + 1) if abs(2 * k - m) >= obs)
    return num / (2 ** m)


def min_discordant_wins_for_alpha(alpha: float = 0.05) -> int:
    """lost=0（全胜不一致对）时达到 p < alpha 所需的最小净胜题数（样本量预规划用）。"""
    for k in range(1, 64):
        if exact_paired_p_value(k, 0) < alpha:
            return k
    return 64


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n <= 0:
        return [0.0, 1.0]
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


def dataset_fingerprint(suite_dir: Path) -> dict:
    """数据集版本指纹：绑定 spec + train/val/holdout 精确内容，防中途换题/换卷。"""
    suite_dir = Path(suite_dir)
    parts: dict[str, str] = {}
    for fn in ("spec.json", "train.json", "val.json", "holdout.json"):
        p = suite_dir / fn
        parts[fn] = sha256_bytes(p.read_bytes()) if p.exists() else ""
    blob = json.dumps(parts, sort_keys=True).encode("utf-8")
    return {"dataset_sha256": sha256_bytes(blob), "holdout_sha256": parts["holdout.json"], "files": parts}


def min_holdout_for_power(min_wins: int, expected_fail_rate: float, margin: float = 1.25) -> int:
    """按预计基线失败率（不一致对期望占比）估算达到 min_wins 所需 holdout 题量（向上取整含余量）。"""
    rate = max(0.05, min(1.0, float(expected_fail_rate)))
    return int(math.ceil((min_wins * margin) / rate))


def holm_reject(pvals: list[float], alpha: float = 0.05) -> list[bool]:
    """Holm 多重比较校正（控制族错误率 FWER），用于同批多候选比较，禁只挑一个显著结果。"""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [False] * m
    stop = False
    for rank, idx in enumerate(order):
        thresh = alpha / (m - rank)
        if not stop and pvals[idx] <= thresh:
            out[idx] = True
        else:
            stop = True
    return out


_APPEND_LOCKS: dict[str, threading.Lock] = {}
_APPEND_LOCKS_GUARD = threading.Lock()


def _append_thread_lock(path: Path) -> threading.Lock:
    key = str(path.resolve())
    with _APPEND_LOCKS_GUARD:
        lk = _APPEND_LOCKS.get(key)
        if lk is None:
            lk = threading.Lock()
            _APPEND_LOCKS[key] = lk
        return lk


def _acquire_cross_process_lock(lock_path: Path, timeout: float = 30.0):
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(lock_path, "a+b")
    try:
        fh.seek(0, os.SEEK_END)
        if fh.tell() == 0:
            fh.write(b"\0")
            fh.flush()
        deadline = time.monotonic() + timeout
        while True:
            try:
                fh.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fh
            except OSError:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"timed out waiting for append lock: {lock_path}")
                time.sleep(0.002)
    except Exception:
        fh.close()
        raise


def _release_cross_process_lock(fh) -> None:
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    finally:
        fh.close()


def append_jsonl(path: Path, obj: dict) -> None:
    """线程+跨进程安全追加单行 JSONL：一次写入并 flush，防止并发丢行/半行交错。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(obj, ensure_ascii=False) + "\n"
    lock_path = path.with_name(path.name + ".lock")
    with _append_thread_lock(path):
        lh = _acquire_cross_process_lock(lock_path)
        try:
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(line)
                f.flush()
        finally:
            _release_cross_process_lock(lh)


def _load_base_experiment_entries(ledger_dir: Path | None = None) -> list[dict]:
    """读实验账本：合并本地 experiments.jsonl（gitignored 运行账本，含全部未提交失败/breaker）与已提交的
    ledger/proposals/*/metrics.json 的 experiment_summary（按 experiment_id 去重，本地优先），
    保证本地与 fresh clone / 云主机视角一致且不削弱 fail-closed。
    """
    ld = Path(ledger_dir) if ledger_dir is not None else LEDGER_DIR
    local_entries: list[dict] = []
    local_eids: set[str] = set()
    exp_file = ld / "experiments.jsonl"
    if exp_file.exists():
        for ln in exp_file.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                obj = json.loads(ln)
            except Exception:
                continue
            if isinstance(obj, dict):
                local_entries.append(obj)
                eid = obj.get("experiment_id")
                if isinstance(eid, str) and eid:
                    local_eids.add(eid)
    proposal_entries: list[dict] = []
    seen_prop_eids: set[str] = set()
    for mf in sorted((ld / "proposals").glob("*/metrics.json")):
        try:
            m = json.loads(mf.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        s = m.get("experiment_summary")
        if not isinstance(s, dict) or not s:
            continue
        eid = s.get("experiment_id")
        if isinstance(eid, str) and eid:
            if eid in local_eids or eid in seen_prop_eids:
                continue
            seen_prop_eids.add(eid)
        e = dict(s)
        if not e.get("decision"):
            e["decision"] = m.get("decision", "")
        proposal_entries.append(e)
    return proposal_entries + local_entries


_V2_BREAKER_PREFIXES = ("ROLLED_BACK", "REJECTED", "STOP", "BLOCKED", "ABORT", "CAS")
_V2_HOLDOUT_RE = re.compile(r"[0-9a-fA-F]{64}")
_V2_SHA256_RE = re.compile(r"[0-9a-f]{64}")
_V2_COMMIT_RE = re.compile(r"[0-9a-f]{40}")
_V2_SKILL_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
_V2_APP_REQUIRED = (
    "schema_version", "experiment_id", "skill", "candidate_sha256", "applied_sha256",
    "applied_commit", "applied_at", "human_reviewed", "human_revision",
    "human_revision_note", "approve_by", "rollback_status", "evidence_note",
)


def _v2_parse_ts(e: dict) -> dt.datetime | None:
    raw = e.get("ts")
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        raw = e.get("created_at")
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        try:
            return dt.datetime.fromtimestamp(float(raw), tz=dt.timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    if not s:
        return None
    if s.endswith(("Z", "z")):
        s = s[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(s)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def _v2_gate_relaxed(v) -> bool:
    if v is None:
        return False
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v != 0
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("", "false", "f", "0", "no", "n", "off", "none", "null"):
            return False
        return True
    return bool(v)


def _v2_regression_zero(v) -> bool:
    if v is None:
        return True
    if isinstance(v, bool):
        return not v
    if isinstance(v, (int, float)):
        return v == 0
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return True
        try:
            return int(s) == 0
        except ValueError:
            try:
                return float(s) == 0
            except ValueError:
                return False
    return False


def _v2_dec_is_applied(dec: str) -> bool:
    return dec == "APPLIED" or dec.startswith("APPLIED (")


def _v2_dec_is_proposed(dec: str) -> bool:
    return dec == "PROPOSED_PASS" or dec.startswith("PROPOSED_PASS (")


def _validate_application_record(rec: object) -> bool:
    """人审应用记录 fail-closed 校验：缺字段/坏哈希/非 null rollback 一律无效。"""
    if not isinstance(rec, dict):
        return False
    if type(rec.get("schema_version")) is not int or rec.get("schema_version") != 1:
        return False
    if any(k not in rec for k in _V2_APP_REQUIRED):
        return False
    for k in ("experiment_id", "skill", "human_revision_note", "approve_by", "evidence_note"):
        if not isinstance(rec.get(k), str) or not rec[k].strip():
            return False
    if not _V2_SKILL_NAME_RE.fullmatch(rec["skill"]):
        return False
    if not isinstance(rec.get("candidate_sha256"), str) or not _V2_SHA256_RE.fullmatch(rec["candidate_sha256"]):
        return False
    if not isinstance(rec.get("applied_sha256"), str) or not _V2_SHA256_RE.fullmatch(rec["applied_sha256"]):
        return False
    if not isinstance(rec.get("applied_commit"), str) or not _V2_COMMIT_RE.fullmatch(rec["applied_commit"]):
        return False
    if not isinstance(rec.get("applied_at"), str) or _v2_parse_ts({"ts": rec["applied_at"]}) is None:
        return False
    if rec.get("human_reviewed") is not True:
        return False
    if not isinstance(rec.get("human_revision"), bool):
        return False
    if rec.get("rollback_status") is not None:
        return False
    return True


def _entry_true_applied(e: dict) -> bool:
    dec = str(e.get("decision", ""))
    missing = object()
    applied_val = e.get("applied", missing)
    rolled_back = bool(e.get("rollback_status")) or bool(e.get("rolled_back"))
    return _v2_dec_is_applied(dec) and (applied_val is missing or applied_val is True) and not rolled_back


def _base_entry_eligible_for_application(e: object) -> bool:
    if not isinstance(e, dict):
        return False
    dec = str(e.get("decision", ""))
    if not (_v2_dec_is_proposed(dec) or _v2_dec_is_applied(dec)):
        return False
    if bool(e.get("rollback_status")) or bool(e.get("rolled_back")):
        return False
    if not _v2_regression_zero(e.get("regression_count", 0)):
        return False
    if _v2_gate_relaxed(e.get("gate_relaxed")):
        return False
    return True


def _read_application_records(ledger_dir: Path | None = None) -> list[dict]:
    ld = Path(ledger_dir) if ledger_dir is not None else LEDGER_DIR
    p = ld / "applications.jsonl"
    if not p.exists():
        return []
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    out: list[dict] = []
    for ln in text.splitlines():
        if not ln.strip():
            continue
        try:
            obj = json.loads(ln)
        except Exception:
            continue
        if isinstance(obj, dict):
            out.append(obj)
    return out


def _proposal_experiment_metadata(ledger_dir: Path | None = None) -> dict[str, dict]:
    """从已提交 proposals/*/metrics.json 提取 experiment_id -> candidate_sha256/skill/文件证据。"""
    ld = Path(ledger_dir) if ledger_dir is not None else LEDGER_DIR
    out: dict[str, dict] = {}
    for mf in sorted((ld / "proposals").glob("*/metrics.json")):
        try:
            m = json.loads(mf.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        if not isinstance(m, dict):
            continue
        s = m.get("experiment_summary")
        if not isinstance(s, dict):
            continue
        eid = s.get("experiment_id")
        if not isinstance(eid, str) or not eid.strip():
            continue
        entry = out.setdefault(eid, {"candidate_sha256": set(), "skills": set(), "files": []})
        for cand in (m.get("candidate_sha256"), s.get("candidate_sha256")):
            if isinstance(cand, str) and _V2_SHA256_RE.fullmatch(cand):
                entry["candidate_sha256"].add(cand)
        sk = s.get("skill") or m.get("skill")
        if isinstance(sk, str) and sk:
            entry["skills"].add(sk)
        entry["files"].append((mf, mf.parent / "candidate_SKILL.md"))
    return out


def _merge_applications(base_entries: list[dict], records: list[dict],
                        prop_meta: dict[str, dict] | None = None,
                        repo_root: Path | None = None) -> list[dict]:
    """把合法人审应用记录合成为合成 APPLIED 条目（不改原基础记录；非法/伪造/重复/已真 APPLIED 跳过）。"""
    entries = [dict(e) for e in base_entries if isinstance(e, dict)]
    prop_meta = prop_meta or {}
    rr = Path(repo_root) if repo_root is not None else ROOT
    by_eid: dict[str, list[dict]] = {}
    true_applied_eids: set[str] = set()
    for e in base_entries:
        if not isinstance(e, dict):
            continue
        eid = e.get("experiment_id")
        if not isinstance(eid, str) or not eid:
            continue
        by_eid.setdefault(eid, []).append(e)
        if _entry_true_applied(e):
            true_applied_eids.add(eid)
    seen: set[str] = set()
    for rec in records:
        if not _validate_application_record(rec):
            continue
        ok_git, _git_info = _verify_application_git_truth(
            rr, rec["skill"], rec["applied_commit"], rec["candidate_sha256"],
            applied_sha256=rec["applied_sha256"], human_revision=rec["human_revision"])
        if not ok_git:
            continue
        eid = rec["experiment_id"]
        if eid in seen or eid in true_applied_eids:
            continue
        pm = prop_meta.get(eid)
        if pm:
            if pm.get("candidate_sha256") and rec["candidate_sha256"] not in pm["candidate_sha256"]:
                continue
            if pm.get("skills") and rec["skill"] not in pm["skills"]:
                continue
        base = None
        for cand in by_eid.get(eid, []):
            if not _base_entry_eligible_for_application(cand):
                continue
            if str(cand.get("skill") or "") != rec["skill"]:
                continue
            bcand = cand.get("candidate_sha256")
            if isinstance(bcand, str) and _V2_SHA256_RE.fullmatch(bcand) and bcand != rec["candidate_sha256"]:
                continue
            base = cand
            break
        if base is None:
            continue
        norm_ts = _normalize_applied_at(rec["applied_at"], rr, rec["applied_commit"])
        if not norm_ts:
            continue
        synth = dict(base)
        synth["decision"] = f"APPLIED (human-reviewed application at commit {rec['applied_commit']})"
        synth["applied"] = True
        synth["ts"] = norm_ts
        synth["rollback_status"] = None
        synth["applied_commit"] = rec["applied_commit"]
        synth["human_reviewed"] = True
        synth["human_revision"] = rec["human_revision"]
        synth["human_revision_note"] = rec["human_revision_note"]
        synth["candidate_sha256"] = rec["candidate_sha256"]
        synth["applied_sha256"] = rec["applied_sha256"]
        synth["approve_by"] = rec["approve_by"]
        synth["evidence_note"] = rec["evidence_note"]
        entries.append(synth)
        seen.add(eid)
    return entries


def _load_experiment_entries(ledger_dir: Path | None = None,
                             repo_root: Path | None = None) -> list[dict]:
    """基础实验记录 + applications.jsonl 人审落盘应用合并（本地与 fresh-clone 回退两条路径都生效）。"""
    ld = Path(ledger_dir) if ledger_dir is not None else LEDGER_DIR
    rr = Path(repo_root) if repo_root is not None else ROOT
    base = _load_base_experiment_entries(ld)
    records = _read_application_records(ld)
    if not records:
        return base
    try:
        prop_meta = _proposal_experiment_metadata(ld)
    except Exception:
        prop_meta = {}
    return _merge_applications(base, records, prop_meta, repo_root=rr)


def _git_run(repo_root: Path, args: list[str], binary: bool = False):
    cmd = ["git", "-C", str(repo_root), *args]
    if binary:
        return subprocess.run(cmd, capture_output=True)
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def _commit_local_iso(repo_root: Path, commit: str) -> str | None:
    """取 commit 记录时的本地墙钟时间（剥离偏移），与 experiments.jsonl 的 naive 本地 ISO 同约定。"""
    cp = _git_run(repo_root, ["show", "-s", "--format=%cI", commit])
    if cp.returncode != 0:
        return None
    raw = cp.stdout.strip().splitlines()[0] if cp.stdout.strip() else ""
    parsed = _parse_iso_dt(raw) if raw else None
    if parsed is None:
        return None
    return parsed.replace(tzinfo=None).isoformat(timespec="seconds")


def _parse_iso_dt(raw: str) -> dt.datetime | None:
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    if not s:
        return None
    if s.endswith(("Z", "z")):
        s = s[:-1] + "+00:00"
    try:
        return dt.datetime.fromisoformat(s)
    except ValueError:
        return None


def _commit_tz(repo_root: Path, commit: str) -> dt.tzinfo | None:
    """取 commit 记录时的时区偏移（与 _commit_local_iso 同一时间口径）。"""
    cp = _git_run(repo_root, ["show", "-s", "--format=%cI", commit])
    if cp.returncode != 0:
        return None
    raw = cp.stdout.strip().splitlines()[0] if cp.stdout.strip() else ""
    parsed = _parse_iso_dt(raw) if raw else None
    return parsed.tzinfo if parsed is not None else None


def _normalize_applied_at(raw: str, repo_root: Path, commit: str) -> str | None:
    """把显式 applied_at 统一归一到与 _commit_local_iso 相同的 naive 本地墙钟：
    带 offset/Z 的 aware 时间先换算到该 commit 的时区再剥离 tzinfo；naive 时间保持墙钟原值。"""
    parsed = _parse_iso_dt(raw)
    if parsed is None:
        return None
    if parsed.tzinfo is not None:
        tz = _commit_tz(repo_root, commit)
        parsed = parsed.astimezone(tz) if tz is not None else parsed.astimezone()
        parsed = parsed.replace(tzinfo=None)
    return parsed.isoformat()


def _skill_path_at_commit(repo_root: Path, commit: str, skill: str) -> tuple[str | None, str]:
    if not isinstance(skill, str) or not _V2_SKILL_NAME_RE.fullmatch(skill):
        return None, f"invalid skill name: {skill!r}"
    cp = _git_run(repo_root, ["ls-tree", "-r", "--name-only", commit])
    if cp.returncode != 0:
        return None, f"git ls-tree failed: {cp.stderr.strip()[:200]}"
    targets = [ln.strip() for ln in cp.stdout.splitlines()
               if ln.strip() == f"{skill}/SKILL.md" or ln.strip().endswith(f"/{skill}/SKILL.md")]
    if len(targets) != 1:
        return None, f"expected uniquely one {skill}/SKILL.md in commit {commit}, got {targets}"
    return targets[0], ""


def _verify_application_git_truth(repo_root: Path, skill: object, applied_commit: object,
                                  candidate_sha256: str, applied_sha256: str | None = None,
                                  human_revision: bool | None = None) -> tuple[bool, dict]:
    """写路径与 load/merge 共用的一套 git 真相校验：commit 存在、唯一目标 skill 文件、
    commit 确实改动该文件、git show 字节 sha256 匹配，且 human_revision 与字节差异一致。
    任一步失败 fail-closed 返回 (False, {'error': ...})。"""
    try:
        if not isinstance(skill, str) or not _V2_SKILL_NAME_RE.fullmatch(skill):
            return False, {"error": f"invalid skill name: {skill!r}"}
        if not isinstance(applied_commit, str) or not _V2_COMMIT_RE.fullmatch(applied_commit):
            return False, {"error": "applied_commit must be 40 lowercase hex characters"}
        if not isinstance(candidate_sha256, str) or not _V2_SHA256_RE.fullmatch(candidate_sha256):
            return False, {"error": "invalid candidate_sha256"}
        if applied_sha256 is not None and (
                not isinstance(applied_sha256, str) or not _V2_SHA256_RE.fullmatch(applied_sha256)):
            return False, {"error": "invalid applied_sha256"}
        rr = Path(repo_root)
        cp = _git_run(rr, ["cat-file", "-e", f"{applied_commit}^{{commit}}"])
        if cp.returncode != 0:
            return False, {"error": f"applied_commit not found in repo: {applied_commit}"}
        skill_path, err = _skill_path_at_commit(rr, applied_commit, skill)
        if not skill_path:
            return False, {"error": err}
        cp = _git_run(rr, ["diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "-m", applied_commit])
        if cp.returncode != 0:
            return False, {"error": f"git diff-tree failed: {cp.stderr.strip()[:200]}"}
        changed = {ln.strip() for ln in cp.stdout.splitlines() if ln.strip()}
        if skill_path not in changed:
            return False, {"error": f"commit {applied_commit} does not modify target skill file {skill_path}"}
        cp = _git_run(rr, ["show", f"{applied_commit}:{skill_path}"], binary=True)
        if cp.returncode != 0:
            return False, {"error": f"git show failed for {applied_commit}:{skill_path}"}
        actual_sha = sha256_bytes(cp.stdout)
        if applied_sha256 is not None and actual_sha != applied_sha256:
            return False, {"error": f"applied_sha256 mismatch for {applied_commit}:{skill_path}"}
        actual_revision = actual_sha != candidate_sha256
        if human_revision is not None and human_revision != actual_revision:
            return False, {"error": f"human_revision mismatch for {applied_commit}:{skill_path}"}
        return True, {"skill_path": skill_path, "applied_sha256": actual_sha,
                      "human_revision": actual_revision}
    except Exception as e:
        return False, {"error": f"git verification failed: {e}"}


def record_application(experiment_id: str, applied_commit: str, approve_by: str,
                       note: str | None = None, applied_at: str | None = None,
                       ledger_dir: Path | None = None, repo_root: Path | None = None) -> tuple[int, dict]:
    """登记人审落盘应用：校验基础实验合法 pass + git 提交真实改动目标技能字节，写 applications.jsonl。"""
    ld = Path(ledger_dir) if ledger_dir is not None else LEDGER_DIR
    rr = Path(repo_root) if repo_root is not None else ROOT
    eid = experiment_id.strip() if isinstance(experiment_id, str) else ""
    commit = applied_commit.strip() if isinstance(applied_commit, str) else ""
    approver = approve_by.strip() if isinstance(approve_by, str) else ""

    def _rej(msg: str, rc: int = 2, status: str = "rejected") -> tuple[int, dict]:
        return rc, {"status": status, "error": msg, "experiment_id": eid, "applied_commit": commit}

    if not eid:
        return _rej("experiment_id is required")
    if not _V2_COMMIT_RE.fullmatch(commit):
        return _rej("applied_commit must be 40 lowercase hex characters")
    if not approver:
        return _rej("approve_by is required")
    if note is not None and (not isinstance(note, str) or not note.strip()):
        return _rej("note must be non-empty when provided")
    if applied_at is not None:
        if not isinstance(applied_at, str) or _parse_iso_dt(applied_at) is None:
            return _rej("applied_at is not a parseable ISO timestamp")
        applied_at = applied_at.strip()
    base_entries = _load_base_experiment_entries(ld)
    matching = [e for e in base_entries if isinstance(e, dict) and e.get("experiment_id") == eid]
    if not matching:
        return _rej(f"unknown experiment_id in base ledger: {eid}")
    eligible = [e for e in matching if _base_entry_eligible_for_application(e)]
    if not eligible:
        return _rej(f"experiment is not a gate_passed PROPOSED_PASS/APPLIED record with regression_count=0 and gate_relaxed=false: {eid}")
    base = eligible[0]
    skill = base.get("skill")
    if not isinstance(skill, str) or not _V2_SKILL_NAME_RE.fullmatch(skill):
        return _rej(f"base experiment has invalid skill: {skill!r}")
    if any(str(e.get("skill") or "") != skill for e in eligible):
        return _rej(f"conflicting skill values among eligible base records for {eid}")
    cand_shas: set[str] = set()
    bcs = base.get("candidate_sha256")
    if bcs is not None:
        if isinstance(bcs, str) and _V2_SHA256_RE.fullmatch(bcs):
            cand_shas.add(bcs)
        else:
            return _rej("base experiment candidate_sha256 is malformed")
    meta = _proposal_experiment_metadata(ld).get(eid)
    if meta:
        cand_shas.update(meta.get("candidate_sha256") or set())
        for _mf, cf in meta.get("files", []):
            if cf.exists():
                cand_shas.add(sha256_bytes(cf.read_bytes()))
    if not cand_shas:
        return _rej("cannot determine candidate_sha256 for experiment (no proposal candidate evidence)")
    if len(cand_shas) > 1:
        return _rej(f"conflicting candidate_sha256 evidence for {eid}: {sorted(cand_shas)}")
    candidate_sha = next(iter(cand_shas))
    ok_git, git_info = _verify_application_git_truth(rr, skill, commit, candidate_sha)
    if not ok_git:
        return _rej(str(git_info.get("error", "git verification failed")))
    skill_path = str(git_info["skill_path"])
    applied_sha = str(git_info["applied_sha256"])
    human_revision = bool(git_info["human_revision"])
    if applied_at is None:
        applied_at = _commit_local_iso(rr, commit)
        if not applied_at or _v2_parse_ts({"ts": applied_at}) is None:
            return _rej(f"cannot resolve commit timestamp for {commit}")
    else:
        applied_at = _normalize_applied_at(applied_at, rr, commit)
        if not applied_at or _v2_parse_ts({"ts": applied_at}) is None:
            return _rej("applied_at is not a parseable ISO timestamp")
    if note is None:
        human_revision_note = ("Applied bytes differ from candidate sha256; human review revised content before commit."
                               if human_revision else
                               "Applied bytes identical to candidate sha256 (human reviewed, no content revision).")
    else:
        human_revision_note = note.strip()
    evidence_note = (f"git show {commit}:{skill_path} sha256={applied_sha}; "
                     f"candidate_sha256={candidate_sha}; commit modifies {skill_path}; "
                     f"human_revision={str(human_revision).lower()}")
    record = {
        "schema_version": 1,
        "experiment_id": eid,
        "skill": skill,
        "candidate_sha256": candidate_sha,
        "applied_sha256": applied_sha,
        "applied_commit": commit,
        "applied_at": applied_at,
        "human_reviewed": True,
        "human_revision": bool(human_revision),
        "human_revision_note": human_revision_note,
        "approve_by": approver,
        "rollback_status": None,
        "evidence_note": evidence_note,
    }
    if not _validate_application_record(record):
        return _rej("constructed application record failed validation")
    app_path = ld / "applications.jsonl"
    existing: list[dict] = []
    if app_path.exists():
        try:
            raw_text = app_path.read_text(encoding="utf-8")
        except Exception as e:
            return _rej(f"cannot read {app_path}: {e}")
        for ln in raw_text.splitlines():
            if not ln.strip():
                continue
            try:
                obj = json.loads(ln)
            except Exception:
                return _rej(f"{app_path.name} contains malformed JSON line; refusing to append")
            if not isinstance(obj, dict):
                return _rej(f"{app_path.name} contains non-object line; refusing to append")
            existing.append(obj)
        for rec0 in existing:
            if rec0.get("experiment_id") == eid:
                if rec0.get("applied_commit") == commit:
                    if (_validate_application_record(rec0) and rec0.get("skill") == skill
                            and rec0.get("candidate_sha256") == candidate_sha
                            and rec0.get("applied_sha256") == applied_sha):
                        return 0, {"status": "idempotent", "record": rec0, "path": str(app_path)}
                    return _rej(f"existing application record for {eid} with same commit is invalid or conflicts", rc=3, status="conflict")
                return _rej(f"different applied_commit already recorded for {eid}: {rec0.get('applied_commit')}", rc=3, status="conflict")
    app_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = app_path.with_name(f".{app_path.name}.tmp-{os.getpid()}-{uuid.uuid4().hex[:8]}")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            for rec0 in existing + [record]:
                f.write(json.dumps(rec0, ensure_ascii=False) + "\n")
        os.replace(tmp, app_path)
    except Exception as e:
        try:
            if tmp.exists():
                tmp.unlink()
        except Exception:
            pass
        return _rej(f"failed to write applications.jsonl: {e}")
    return 0, {"status": "recorded", "record": record, "path": str(app_path)}


_PRUNE_PREIMAGE_KEEP = 5


def cmd_rollback(args) -> int:
    """一键回滚已落盘 APPLIED：按 experiment_id 或 skill 找 applications.jsonl 记录 ->
    生成 git checkout <父提交> -- <path> 候选回滚 diff 预览（默认 dry-run 零改动）；
    --apply 才执行 checkout 并做字节校验，再写 applications.jsonl 的
    rollback_status/rolled_back_at/reason + experiments.jsonl 状态回转 breaker。
    守 git 红线：只做文件级 checkout，绝不 reset --hard / force push。"""
    ld = Path(args.ledger_dir) if getattr(args, "ledger_dir", None) else LEDGER_DIR
    rr = Path(args.repo_root) if getattr(args, "repo_root", None) else ROOT
    eid = str(getattr(args, "experiment_id", None) or "").strip()
    skill_q = str(getattr(args, "skill", None) or "").strip()
    reason = str(getattr(args, "reason", None) or "").strip() or "rollback via rsi_eval rollback"
    if not eid and not skill_q:
        print(json.dumps({"status": "rejected", "error": "requires one of --experiment-id / --skill"},
                         ensure_ascii=False, indent=2))
        return 2
    applied_flag = bool(getattr(args, "apply", False))
    out: dict = {"status": "dry_run" if not applied_flag else "applied",
                 "mode": "dry_run" if not applied_flag else "apply",
                 "rollback_status_target": "ROLLED_BACK", "reason": reason,
                 "ledger_changed": False, "executed": [], "updated": [],
                 "pruned_preimages": [], "plans": [], "blocked": []}
    pruned: list[str] = []
    if applied_flag and getattr(args, "prune_preimages", False):
        pre_dir = ld / "preimages"
        if pre_dir.is_dir():
            pre_entries = sorted([p for p in pre_dir.iterdir()], key=lambda p: p.stat().st_mtime)
            for old_p in pre_entries[:-_PRUNE_PREIMAGE_KEEP]:
                try:
                    if old_p.is_dir():
                        shutil.rmtree(old_p)
                    else:
                        old_p.unlink()
                    pruned.append(old_p.name)
                except Exception as e:
                    out["blocked"].append({"experiment_id": None, "reason": f"preimage_prune_failed: {e}"})
        out["pruned_preimages"] = pruned
    records = _read_application_records(ld)
    rollable = [r for r in records
                if r.get("rollback_status") in (None, "") and not bool(r.get("rolled_back"))]
    if eid and skill_q:
        # SF-1：两个定位条件同时给出时必须指向同一条记录，否则报错拒绝（防 OR 匹配一次回滚两条）
        targets = [r for r in rollable
                   if r.get("experiment_id") == eid and r.get("skill") == skill_q]
        if not targets:
            _partial = sum(1 for r in rollable
                           if r.get("experiment_id") == eid or r.get("skill") == skill_q)
            out["matched"] = 0
            out["status"] = "rejected"
            out["blocked"].append({"experiment_id": eid, "skill": skill_q,
                                   "reason": "conflicting_locators_no_single_match",
                                   "partial_hits": _partial})
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 4
    else:
        targets = [r for r in rollable
                   if (eid and r.get("experiment_id") == eid) or (skill_q and r.get("skill") == skill_q)]
    if not targets:
        out["matched"] = 0
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    plans: list[dict] = []
    for rec in targets:
        if not _validate_application_record({**rec, "rollback_status": None}):
            out["blocked"].append({"experiment_id": rec.get("experiment_id"),
                                   "reason": "invalid_application_record"})
            continue
        ok_git, git_info = _verify_application_git_truth(rr, rec["skill"], rec["applied_commit"],
                                                         rec["candidate_sha256"],
                                                         applied_sha256=rec.get("applied_sha256"),
                                                         human_revision=rec.get("human_revision"))
        if not ok_git:
            out["blocked"].append({"experiment_id": rec.get("experiment_id"),
                                   "reason": f"git_verify_failed: {str(git_info.get('error', ''))[:200]}"})
            continue
        skill_path = str(git_info["skill_path"])
        cp = _git_run(rr, ["rev-parse", f"{rec['applied_commit']}^"])
        if cp.returncode != 0 or not cp.stdout.strip():
            out["blocked"].append({"experiment_id": rec.get("experiment_id"), "reason": "no_parent_commit"})
            continue
        parent = cp.stdout.strip()
        diff = _git_run(rr, ["diff", rec["applied_commit"], parent, "--", skill_path])
        plans.append({"experiment_id": rec["experiment_id"], "skill": rec["skill"],
                      "applied_commit": rec["applied_commit"], "parent_commit": parent,
                      "skill_path": skill_path,
                      "command": f"git checkout {parent} -- {skill_path}",
                      "rollback_diff": (diff.stdout if diff.returncode == 0 else diff.stderr)[:2000]})
    out["matched"] = len(targets)
    out["plans"] = plans
    if not applied_flag:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    executed: list[str] = []
    for plan in plans:
        # SF-2 防护①：目标路径工作树必须干净，防覆盖未提交改动
        _dirty = _git_run(rr, ["status", "--porcelain", "--", plan["skill_path"]])
        if _dirty.returncode != 0 or _dirty.stdout.strip():
            out["blocked"].append({"experiment_id": plan["experiment_id"],
                                   "reason": "working_tree_dirty_for_path"})
            continue
        # SF-2 防护②：HEAD:<path> blob 必须仍等于 applied_commit:<path>（git 真相漂移守卫）
        _head_blob = _git_run(rr, ["rev-parse", f"HEAD:{plan['skill_path']}"])
        _appl_blob = _git_run(rr, ["rev-parse", f"{plan['applied_commit']}:{plan['skill_path']}"])
        if (_head_blob.returncode != 0 or _appl_blob.returncode != 0
                or _head_blob.stdout.strip() != _appl_blob.stdout.strip()):
            out["blocked"].append({"experiment_id": plan["experiment_id"],
                                   "reason": "git_truth_drifted_head_moved_since_application"})
            continue
        cp = _git_run(rr, ["-c", "core.autocrlf=false", "checkout", plan["parent_commit"], "--", plan["skill_path"]])
        if cp.returncode != 0:
            out["blocked"].append({"experiment_id": plan["experiment_id"],
                                   "reason": f"checkout_failed: {cp.stderr.strip()[:200]}"})
            continue
        show = _git_run(rr, ["show", f"{plan['parent_commit']}:{plan['skill_path']}"], binary=True)
        try:
            cur = (rr / plan["skill_path"]).read_bytes()
        except Exception as e:
            out["blocked"].append({"experiment_id": plan["experiment_id"],
                                   "reason": f"post_checkout_read_failed: {e}"})
            continue
        if show.returncode != 0 or cur != show.stdout:
            # SF-2 防护③：字节校验失败 → 立即回 checkout HEAD 还原该路径，消除状态分裂
            _git_run(rr, ["-c", "core.autocrlf=false", "checkout", "HEAD", "--", plan["skill_path"]])
            out["blocked"].append({"experiment_id": plan["experiment_id"],
                                   "reason": "post_checkout_sha_verify_failed_restored"})
            continue
        executed.append(plan["experiment_id"])
    if not executed:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 4
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    hit = set(executed)
    app_path = ld / "applications.jsonl"
    raw_lines = app_path.read_text(encoding="utf-8", errors="replace").splitlines() if app_path.exists() else []
    parsed_lines: list[dict | None] = []
    for ln in raw_lines:
        try:
            obj = json.loads(ln)
        except Exception:
            parsed_lines.append(None)
            continue
        if isinstance(obj, dict) and obj.get("experiment_id") in hit and obj.get("rollback_status") in (None, ""):
            obj["rollback_status"] = "ROLLED_BACK"
            obj["rolled_back_at"] = now
            obj["reason"] = reason
            out["updated"].append(obj["experiment_id"])
        parsed_lines.append(obj if isinstance(obj, dict) else None)
    for plan in plans:
        if plan["experiment_id"] not in out["updated"]:
            continue
        append_jsonl(ld / "experiments.jsonl", {
            "ts": now, "experiment_id": plan["experiment_id"], "skill": plan["skill"],
            "mutation_operator": "V2", "decision": f"ROLLED_BACK: {reason}",
            "applied": False, "rolled_back": True, "rollback_status": "ROLLED_BACK",
        })
    if out["updated"]:
        tmp = app_path.with_name(f".{app_path.name}.tmp-{os.getpid()}-{uuid.uuid4().hex[:8]}")
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            for ln, obj in zip(raw_lines, parsed_lines):
                if obj is None:
                    f.write(ln.rstrip("\n") + "\n")
                else:
                    f.write(json.dumps(obj, ensure_ascii=False) + "\n")
        os.replace(tmp, app_path)
    out.update({"status": "applied", "executed": executed, "ledger_changed": True})
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def _v2_application_chain_break(e: dict, apps_by_id: dict[str, dict]) -> str | None:
    """APPLIED 进毕业链前的应用台账校验（P0-5）。返回打断原因；None 表示 sha 一致可组链。

    fail-closed：查不到对应 experiment_id 的应用记录、experiment_id 缺失、记录已回滚、
    human_revision=True、applied_sha256 缺失/不回配 sha256/与 candidate_sha256 不一致，均打断。
    """
    eid = e.get("experiment_id")
    if not isinstance(eid, str) or not eid.strip():
        return "no_application_record"
    rec = apps_by_id.get(eid)
    if not isinstance(rec, dict):
        return "no_application_record"
    if bool(rec.get("rollback_status")) or bool(rec.get("rolled_back")):
        return "application_rolled_back"
    cand = rec.get("candidate_sha256")
    applied = rec.get("applied_sha256")
    if not isinstance(cand, str) or not _V2_SHA256_RE.fullmatch(cand):
        return "application_record_unverifiable"
    if rec.get("human_revision") is True:
        return "human_revision"
    if isinstance(applied, str) and applied and applied != cand:
        return "human_revision"
    if not isinstance(applied, str) or not _V2_SHA256_RE.fullmatch(applied):
        return "application_record_unverifiable"
    return None


def v2_milestone_status(entries: list[dict] | None = None, target: int = 3,
                        application_records: list[dict] | None = None,
                        repo_root: Path | None = None) -> dict:
    """V2 毕业里程碑：连续 ≥target 个相互独立的 APPLIED（已落盘）有效改进实验才毕业。

    applied pass = decision 精确为 APPLIED 或 `APPLIED (` 开头、applied 字段缺省（旧账本）或严格为 True、
    未回滚（rollback_status/rolled_back 均空）、holdout_sha256 为 64 位 hex 且在当前链内首次出现、
    gate_relaxed 归一为假、regression_count 归一为 0。
    PROPOSED_PASS（精确或 `PROPOSED_PASS (` 开头）只是待落盘提案：对 applied 连续链中性（不清零也不累加），
    单独计入 proposed_consecutive，awaiting_apply 列出当前 proposed 连击中尚未进入 applied 链的提案。
    时间戳解析为 aware datetime 统一按 UTC 排序（naive 按 UTC）；缺失/不可解析 ts 的记录 fail-closed，
    强制打断两条连击。mutation_operator 做 strip().upper()=="V2"；operator 缺失/空白但 decision 以
    ROLLED_BACK/REJECTED/STOP/BLOCKED/ABORT/CAS 开头时保守纳入并打断链。
    仅 gate_passed 且 independent 的同一 holdout 重复成功才忽略不清零；其余非独立/拒判/失败/回滚记录
    一律同时清零两条连击。
    P0-5 台账校验：APPLIED 要进 applied_streak 前必须先命中 applications.jsonl 的应用记录，
    且 applied_sha256 与 candidate_sha256 一致（纯实验字节，未被人审改写）；人审改字节
    （human_revision=True 或 applied_sha256 != candidate_sha256）、已回滚、台账缺失或不可校验
    的记录 fail-closed 打断两条连击，原因写入 chain_breaks。application_records 显式空列表
    = 无台账（同样打断）；缺省 None 时读 LEDGER_DIR 的 applications.jsonl。
     repo_root 给出（或缺省 None 且台账读自真实仓库时向上探测 .git 得到）后，
     APPLIED 入链前还会做 git 真相复核：伪造/陈旧（applied_commit 不含声称字节）记录
     以 application_git_truth_mismatch fail-closed 打断。
    """
    if entries is None:
        entries = _load_experiment_entries()
    parsed: list[tuple[dt.datetime, dict]] = []
    invalid_ts: list[dict] = []
    for e in entries:
        op = str(e.get("mutation_operator") or "").strip().upper()
        dec_u = str(e.get("decision", "")).strip().upper()
        if op != "V2" and not (not op and dec_u.startswith(_V2_BREAKER_PREFIXES)):
            continue
        ts = _v2_parse_ts(e)
        if ts is None:
            invalid_ts.append(e)
        else:
            parsed.append((ts, e))
    parsed.sort(key=lambda x: x[0])
    if application_records is None:
        try:
            application_records = _read_application_records()
        except Exception:
            application_records = []
        if repo_root is None:
            _probe = Path(LEDGER_DIR) if LEDGER_DIR is not None else None
            while _probe is not None and _probe != _probe.parent:
                if (_probe / ".git").exists():
                    repo_root = _probe
                    break
                _probe = _probe.parent
    git_root = Path(repo_root) if repo_root is not None else None
    apps_by_id: dict[str, dict] = {}
    for _ar in application_records or []:
        if isinstance(_ar, dict) and isinstance(_ar.get("experiment_id"), str):
            apps_by_id[_ar["experiment_id"]] = _ar
    chain_breaks: list[dict] = []
    applied_streak = 0
    best_applied = 0
    applied_seen: set[str] = set()
    chain: list[dict] = []
    proposed_streak = 0
    best_proposed = 0
    proposed_seen: set[str] = set()
    proposed_chain: list[tuple[dict, str]] = []

    def _reset_chains() -> None:
        nonlocal applied_streak, applied_seen, chain, proposed_streak, proposed_seen, proposed_chain
        applied_streak = 0
        applied_seen = set()
        chain = []
        proposed_streak = 0
        proposed_seen = set()
        proposed_chain = []

    missing_applied = object()
    for ts_ok, e in [(ts, e) for ts, e in parsed] + [(None, e) for e in invalid_ts]:
        if ts_ok is None:
            # 缺失/不可解析 ts：无法定位时间顺序，fail-closed 视为打断链
            _reset_chains()
            best_applied = max(best_applied, applied_streak)
            best_proposed = max(best_proposed, proposed_streak)
            continue
        dec = str(e.get("decision", ""))
        rolled_back = bool(e.get("rollback_status")) or bool(e.get("rolled_back"))
        is_applied_dec = _v2_dec_is_applied(dec)
        is_proposed_dec = _v2_dec_is_proposed(dec)
        # V2 改进器显式标注正文改进未验证（如 mutation_level=V1 / 改 description / 未改正文）的记录不得计入毕业链；
        # 旧记录缺该字段或为 null 时保持兼容。
        provenance_ok = e.get("v2_body_improvement_verified") is not False
        gate_passed = (is_proposed_dec or is_applied_dec) and not rolled_back and provenance_ok
        applied_val = e.get("applied", missing_applied)
        is_applied = is_applied_dec and (applied_val is missing_applied or applied_val is True) and not rolled_back
        raw_hsha = e.get("holdout_sha256")
        hsha = raw_hsha if isinstance(raw_hsha, str) and _V2_HOLDOUT_RE.fullmatch(raw_hsha) else ""
        independent = (bool(hsha) and not _v2_gate_relaxed(e.get("gate_relaxed"))
                       and _v2_regression_zero(e.get("regression_count", 0)))
        item = {"experiment_id": e.get("experiment_id"), "suite": e.get("suite"),
                "holdout_sha256": hsha[:12], "p_value": e.get("p_value"), "decision": dec}
        if gate_passed and independent:
            if hsha not in proposed_seen:
                proposed_seen.add(hsha)
                proposed_streak += 1
                proposed_chain.append((item, hsha))
            # 同一 holdout 重复成功仅忽略、不清零
            if is_applied and hsha not in applied_seen:
                break_reason = _v2_application_chain_break(e, apps_by_id)
                _git_err = None
                if break_reason is None and git_root is not None:
                    _rec_app = apps_by_id.get(e.get("experiment_id") or "")
                    if isinstance(_rec_app, dict):
                        _ok_git, _git_info = _verify_application_git_truth(
                            git_root, _rec_app.get("skill"), _rec_app.get("applied_commit"),
                            _rec_app.get("candidate_sha256"),
                            applied_sha256=_rec_app.get("applied_sha256"),
                            human_revision=_rec_app.get("human_revision"))
                        if not _ok_git:
                            break_reason = "application_git_truth_mismatch"
                            _git_err = str(_git_info.get("error", ""))[:200]
                if break_reason is not None:
                    _br = {"experiment_id": e.get("experiment_id"), "suite": e.get("suite"),
                           "holdout_sha256": hsha[:12], "reason": break_reason}
                    if _git_err:
                        _br["git_error"] = _git_err
                    chain_breaks.append(_br)
                    _reset_chains()
                else:
                    applied_seen.add(hsha)
                    applied_streak += 1
                    chain.append(item)
            # PROPOSED_PASS 对 applied 链中性：既不清零也不累加，等后续 apply 形成连续链
        else:
            # gate_passed 但非独立、或任何拒判/失败/回滚：一律清零两条链
            _reset_chains()
        best_applied = max(best_applied, applied_streak)
        best_proposed = max(best_proposed, proposed_streak)
    awaiting_apply = [{"experiment_id": it["experiment_id"], "holdout_sha256": it["holdout_sha256"]}
                      for it, full_hsha in proposed_chain if full_hsha not in applied_seen]
    return {"mutation_operator": "V2", "consecutive_independent_passes": applied_streak,
            "best_consecutive": best_applied, "target": target, "graduated": applied_streak >= target,
            "chain_breaks": chain_breaks,
            "independent_pass_chain": chain,
            "proposed_consecutive": proposed_streak, "best_proposed_consecutive": best_proposed,
            "awaiting_apply": awaiting_apply}


def compare_runs(b: dict, c: dict, alpha: float = 0.05, max_lost: int = 0, min_net_gain: int = 1,
                 num_comparisons: int = 1) -> dict:
    reasons: list[str] = []
    warnings: list[str] = []
    if b.get("model") != c.get("model"):
        reasons.append(f"model mismatch: {b.get('model')} vs {c.get('model')}")
    rb = b.get("responder_model", b.get("model"))
    rc_ = c.get("responder_model", c.get("model"))
    if rb != rc_:
        reasons.append(f"responder model mismatch (must compare same answering model): {rb} vs {rc_}")
    if b.get("split") != c.get("split"):
        reasons.append(f"split mismatch: {b.get('split')} vs {c.get('split')}")
    if (b.get("split_sha256") or c.get("split_sha256")) and b.get("split_sha256") != c.get("split_sha256"):
        reasons.append(f"split_sha256 mismatch: {b.get('split_sha256')} vs {c.get('split_sha256')}")
    if b.get("max_tokens") is not None and c.get("max_tokens") is not None and b.get("max_tokens") != c.get("max_tokens"):
        reasons.append(f"max_tokens mismatch: {b.get('max_tokens')} vs {c.get('max_tokens')}")
    if b.get("skill_sha256") and c.get("skill_sha256") and b.get("skill_sha256") == c.get("skill_sha256"):
        warnings.append("identical skill_sha256 on baseline and candidate runs")
    bm = {r["id"]: r for r in b["results"]}
    cm = {r["id"]: r for r in c["results"]}
    if set(bm) != set(cm):
        reasons.append("case id sets differ between baseline and candidate runs")
    common_ids = sorted(set(bm) & set(cm))
    wins_list, losses_list = [], []
    for cid in common_ids:
        bp, cp = bool(bm[cid]["pass"]), bool(cm[cid]["pass"])
        if cp and not bp:
            wins_list.append(cid)
        elif bp and not cp:
            losses_list.append(cid)
    wins, losses = len(wins_list), len(losses_list)
    net_gain = wins - losses
    p_val = exact_paired_p_value(wins, losses)
    both_pass = sum(1 for cid in common_ids if bm[cid]["pass"] and cm[cid]["pass"])
    both_fail = sum(1 for cid in common_ids if not bm[cid]["pass"] and not cm[cid]["pass"])
    incomplete = (b.get("errors", 0) > 0 or c.get("errors", 0) > 0)
    if incomplete:
        reasons.append(f"incomplete run (errors b={b.get('errors')} c={c.get('errors')}) cannot establish a win")
    if losses > max_lost:
        reasons.append(f"regression on baseline-passing cases: lost={losses} > max_lost={max_lost} {losses_list}")
    eff_alpha = alpha / max(1, int(num_comparisons))
    if net_gain < min_net_gain:
        reasons.append(f"net gain {net_gain} < min_net_gain {min_net_gain}")
    if p_val >= eff_alpha:
        reasons.append(f"exact two-sided paired p={p_val:.4f} >= alpha={eff_alpha:.5f} (not significant)")
    bt = (b.get("tokens") or {}).get("total", 0)
    ct = (c.get("tokens") or {}).get("total", 0)
    cost_ratio = round(ct / bt, 3) if bt else None
    n_pairs = len(common_ids)
    b_pass_n = sum(1 for r in bm.values() if r.get("pass")) if n_pairs else 0
    c_pass_n = sum(1 for r in cm.values() if r.get("pass")) if n_pairs else 0
    b_pr = b.get("pass_rate") if b.get("pass_rate") is not None else (b_pass_n / n_pairs if n_pairs else 0.0)
    c_pr = c.get("pass_rate") if c.get("pass_rate") is not None else (c_pass_n / n_pairs if n_pairs else 0.0)
    return {
        "pass": not reasons, "reasons": reasons, "warnings": warnings, "split": b.get("split"),
        "test_method": "exact_two_sided_mcnemar_sign_test_on_discordant_pairs",
        "num_comparisons": max(1, int(num_comparisons)), "adjusted_alpha": round(eff_alpha, 6),
        "effect_size": {"abs_diff": round(c_pr - b_pr, 4),
                        "rel_diff": (round((c_pr - b_pr) / b_pr, 4) if b_pr else None),
                        "net_gain": net_gain, "n_pairs": n_pairs},
        "confidence_interval": {"method": "wilson_95", "baseline_pass": wilson_ci(b_pass_n, n_pairs),
                                "candidate_pass": wilson_ci(c_pass_n, n_pairs)},
        "baseline_pass_rate": b.get("pass_rate"), "candidate_pass_rate": c.get("pass_rate"),
        "wins": wins, "losses": losses, "net_gain": net_gain, "p_value": round(p_val, 5), "alpha": alpha,
        "lost_ids": losses_list, "win_ids": wins_list,
        "assertion_four_quadrants": {"both_pass_deleted_from_credit": both_pass, "both_fail_suspect_assertion": both_fail,
                                     "only_candidate_pass": wins, "only_baseline_pass": losses},
        "cost": {"baseline_total_tokens": bt, "candidate_total_tokens": ct, "candidate_to_baseline_ratio": cost_ratio},
    }


def write_candidate_copy(live_skill_dir: Path, cand_bytes: bytes, dst_dir: Path) -> Path:
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    shutil.copytree(live_skill_dir, dst_dir, ignore=shutil.ignore_patterns("__pycache__", ".git"))
    target = dst_dir / "SKILL.md"
    target.write_bytes(cand_bytes)
    return target


def sha_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def _split_pair_metrics(b: dict, c: dict) -> dict:
    bm = {r.get("id"): bool(r.get("pass")) for r in (b.get("results") or [])
          if isinstance(r, dict) and r.get("id") is not None}
    cm = {r.get("id"): bool(r.get("pass")) for r in (c.get("results") or [])
          if isinstance(r, dict) and r.get("id") is not None}
    ids = [i for i in bm if i in cm]
    losses = sum(1 for i in ids if bm[i] and not cm[i])
    gains = sum(1 for i in ids if (not bm[i]) and cm[i])
    n = len(ids)
    bp = sum(1 for i in ids if bm[i])
    cp = sum(1 for i in ids if cm[i])
    return {"total": n, "losses": losses, "gains": gains, "net_gain": gains - losses,
            "baseline_passed": bp, "candidate_passed": cp,
            "baseline_pass_rate": round(bp / n, 4) if n else 0.0,
            "candidate_pass_rate": round(cp / n, 4) if n else 0.0}


def promote(args, offline_runner=None, _inject_post_write_failure: bool = False) -> tuple[int, dict]:
    live_dir = Path(args.skill_dir).resolve()
    live_skill = live_dir / "SKILL.md"
    suite_dir = Path(args.suite).resolve()
    cand_path = Path(args.candidate).resolve()
    live_bytes = live_skill.read_bytes()
    cand_bytes = cand_path.read_bytes()
    cand_sha = sha256_bytes(cand_bytes)
    live_sha_before = sha256_bytes(live_bytes)
    live_txt = live_bytes.decode("utf-8")
    cand_txt = cand_bytes.decode("utf-8")

    t_promote0 = time.perf_counter()
    mr_obj = _load_mutation_report_obj(args)
    mutate_tokens_raw, mutate_wall_sec = _extract_mutate_cost(args, mr_obj)
    _iv_arg = getattr(args, "improver_version", None)
    if _iv_arg is None and isinstance(mr_obj, dict):
        _iv_arg = mr_obj.get("improver_version")
    improver_version = _normalize_improver_version(_iv_arg or "V1")

    def _pick_prov(name):
        v = getattr(args, name, None)
        if v is not None:
            return v
        if isinstance(mr_obj, dict):
            return mr_obj.get(name)
        return None

    seed_id = _pick_prov("seed_id")
    initial_commit_sha = _pick_prov("initial_commit_sha")
    final_commit_sha = _pick_prov("final_commit_sha")
    canary_result = _parse_json_or_raw(_pick_prov("canary_result"))
    v2_feat_list = _parse_v2_features(getattr(args, "v2_features", None)) if improver_version == "V2" else []
    critic_enabled = improver_version == "V2" and "critic" in v2_feat_list
    _mlvl_raw = str(getattr(args, "mutation_level", None) or "").strip().upper()
    mutation_operator = "V2" if (improver_version == "V2" or _mlvl_raw == "V2") else (_mlvl_raw or "manual")
    provenance_warnings: list[str] = []
    v2_body_improvement_verified = None
    if improver_version == "V2":
        lfm0, lbody0 = split_frontmatter(live_txt)
        cfm0, cbody0 = split_frontmatter(cand_txt)
        desc_same = str(lfm0.get("description", "")) == str(cfm0.get("description", ""))
        body_changed = re.sub(r"\s+", "", lbody0) != re.sub(r"\s+", "", cbody0)
        if _mlvl_raw != "V2":
            provenance_warnings.append("IMPROVER_V2_ON_MUTATION_LEVEL_" + (_mlvl_raw or "UNSET"))
        if not desc_same:
            provenance_warnings.append("IMPROVER_V2_DESCRIPTION_CHANGED")
        if not body_changed:
            provenance_warnings.append("IMPROVER_V2_BODY_UNCHANGED")
        v2_body_improvement_verified = (_mlvl_raw == "V2" and desc_same and body_changed)
    eval_acc = {"prompt": 0, "completion": 0}
    _ext_bt = getattr(args, "_budget_tracker", None)
    if _ext_bt is not None:
        budget_tracker = _ext_bt
    elif getattr(args, "budget_tokens", None) is not None:
        budget_tracker = BudgetTracker(getattr(args, "budget_tokens"))
        if mutate_tokens_raw is not None:
            _mt0 = _norm_tokens(mutate_tokens_raw)
            if _mt0:
                budget_tracker.add_usage({"prompt_tokens": _mt0["prompt"], "completion_tokens": _mt0["completion"]})
    else:
        budget_tracker = None
    _bc_raw = getattr(args, "baseline_cache_dir", None) or os.environ.get("RSI_EVAL_BASELINE_CACHE_DIR")
    promote_bc_dir = Path(_bc_raw) if _bc_raw else None
    error_retries_arg = getattr(args, "error_retries", None)

    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:19]
    out_dir = LEDGER_DIR / "proposals" / f"{live_dir.name}_{ts}_{cand_sha[:8]}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "candidate_SKILL.md").write_bytes(cand_bytes)

    st = static_check(live_bytes, cand_bytes, retention_min=args.retention_min, max_growth=args.max_growth)
    report = {
        "schema": "wb.rsi.promotion.v1", "skill": live_dir.name, "model": args.model,
        "mode": "apply" if args.apply else "dry-run(proposed)",
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
        "live_sha256_before": live_sha_before, "candidate_sha256": cand_sha,
        "static_gate": st, "suite_audit": audit_suite(suite_dir, include_holdout=not critic_enabled),
        "gates": [], "applied": False,
        "improver_version": improver_version, "critic_result": None,
        "provenance_warnings": provenance_warnings,
        "v2_body_improvement_verified": v2_body_improvement_verified,
    }
    if improver_version == "V2":
        report["gates"].append({"stage": "v2_improver_provenance", "pass": bool(v2_body_improvement_verified),
                                "warnings": list(provenance_warnings)})
    (out_dir / "decision.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    def _record_eval_tokens(run_obj) -> None:
        nt = _norm_tokens(run_obj.get("tokens") if isinstance(run_obj, dict) else None)
        if nt:
            eval_acc["prompt"] += nt["prompt"]
            eval_acc["completion"] += nt["completion"]

    def _cost_fields() -> dict:
        ev = _tokens_dict(eval_acc["prompt"], eval_acc["completion"])
        total = _add_tokens(mutate_tokens_raw, ev) if mutate_tokens_raw is not None else dict(ev)
        wall = round((mutate_wall_sec or 0.0) + (time.perf_counter() - t_promote0), 6)
        return {"mutate_tokens": (dict(mutate_tokens_raw) if mutate_tokens_raw is not None else None),
                "eval_tokens": ev, "total_tokens": total, "wall_clock_sec": wall}

    def _prov_fields() -> dict:
        return {"improver_version": improver_version, "seed_id": seed_id,
                "initial_commit_sha": initial_commit_sha, "final_commit_sha": final_commit_sha,
                "canary_result": canary_result, "critic_result": report.get("critic_result"),
                "provenance_warnings": list(report.get("provenance_warnings") or []),
                "v2_body_improvement_verified": (report.get("v2_body_improvement_verified")
                                                  if improver_version == "V2" else None)}

    def _log_early_exp(decision_text: str, stage_name: str, reg_count: int = 0) -> None:
        """实验在到达 holdout 判决前终止时也写 experiments.jsonl（非通过记录会打断 V2 连续毕业链，防刷毕业）。"""
        fp_ds = dataset_fingerprint(suite_dir)
        es = {"ts": dt.datetime.now().isoformat(timespec="seconds"),
              "experiment_id": getattr(args, "experiment_id", None) or str(uuid.uuid4()),
              "mutation_operator": mutation_operator,
              "skill": live_dir.name, "suite": suite_dir.name,
              "candidate_sha256": cand_sha, "holdout_sha256": fp_ds["holdout_sha256"],
              "dataset_version": fp_ds["dataset_sha256"], "sample_size": None,
              "p_value": None, "regression_count": reg_count, "stage": stage_name,
              "decision": decision_text, "applied": False,
              "rollback_status": None, "gate_relaxed": bool(getattr(args, "gate_relaxed", False)),
              "model": report.get("responder_model") or report.get("model") or args.model,
              "responder_model": report.get("responder_model") or report.get("model") or args.model,
              "evaluator_version": EVALUATOR_VERSION, "evaluator_sha256": EVALUATOR_SHA256,
              "static_warnings": list(report.get("static_gate", {}).get("warnings", [])),
              "problem_id": getattr(args, "problem_id", None),
              "parent_experiment_id": getattr(args, "parent_experiment_id", None),
              "tokens": None, "wall_clock_sec": None}
        es.update(_cost_fields())
        es.update(_prov_fields())
        es["budget_abort"] = bool(report.get("budget_abort"))
        es["tokens"] = dict(es["total_tokens"]) if es.get("total_tokens") is not None else None
        append_jsonl(LEDGER_DIR / "experiments.jsonl", es)
        report["experiment_summary"] = es

    if not st["pass"] or not report["suite_audit"]["pass"]:
        report["gates"].append("static_or_dataset_audit FAILED (short-circuit; holdout not touched)")
        save_json(out_dir / "metrics.json", report)
        append_ledger({"ts": report["created_at"], "skill": live_dir.name, "applied": False, "stage": "static_or_dataset_audit", "pass": False})
        report["decision"] = "STATIC_OR_SUITE_AUDIT_REJECTED: static_check or audit_suite failed (holdout untouched)"
        _log_early_exp(report["decision"], "static_or_audit")
        save_json(out_dir / "metrics.json", report)
        return 2, report

    # 包内脚本静态编译检查（隔离临时副本，绝不改 live）
    with tempfile.TemporaryDirectory(prefix="wb_rsi_iso_") as tmpd:
        iso_skill_md = write_candidate_copy(live_dir, cand_bytes, Path(tmpd) / live_dir.name)
        script_errs = compile_candidate_scripts(iso_skill_md.parent)
    if script_errs:
        report["gates"].append({"stage": "script_compile", "pass": False, "errors": script_errs})
        save_json(out_dir / "metrics.json", report)
        append_ledger({"ts": report["created_at"], "skill": live_dir.name, "suite": suite_dir.name,
                       "candidate_sha256": cand_sha, "applied": False, "stage": "script_compile", "pass": False})
        report["decision"] = "STATIC_SCRIPT_COMPILE_REJECTED: bundled script failed py_compile"
        _log_early_exp(report["decision"], "script_compile")
        return 2, report

    _canary_gate_failed = False
    if canary_result is not None:
        if canary_result is True:
            _canary_gate_failed = False
        elif isinstance(canary_result, dict):
            _canary_keys = [k for k in ("pass", "passed") if k in canary_result]
            _canary_gate_failed = not (_canary_keys and all(canary_result.get(k) is True for k in _canary_keys))
        else:
            _canary_gate_failed = True
    if _canary_gate_failed:
        report["gates"].append({"stage": "canary_gate", "pass": False, "canary_result": canary_result})
        report["decision"] = "REJECTED_CANARY: canary_result is not explicit pass True (holdout untouched)"
        save_json(out_dir / "metrics.json", report)
        append_ledger({"ts": report["created_at"], "skill": live_dir.name, "suite": suite_dir.name,
                       "candidate_sha256": cand_sha, "applied": False, "stage": "canary", "pass": False})
        _log_early_exp(report["decision"], "canary")
        save_json(out_dir / "metrics.json", report)
        return 3, report

    def _run_pair(split_name: str):
        b_ans = getattr(args, "baseline_answers", None)
        c_ans = getattr(args, "candidate_answers", None)
        if b_ans and c_ans:
            label = getattr(args, "answer_model_label", None) or args.model
            pair = (
                run_from_answers(live_txt, suite_dir, split_name, label, Path(b_ans.format(split=split_name))),
                run_from_answers(cand_txt, suite_dir, split_name, label, Path(c_ans.format(split=split_name))),
            )
        elif bool(b_ans) != bool(c_ans):
            raise ValueError("--baseline-answers and --candidate-answers must be supplied together")
        else:
            pair = (
                run_suite_cases(live_txt, suite_dir, split_name, args.model, args.workers,
                                offline_runner=offline_runner, baseline_cache_dir=promote_bc_dir,
                                expected_baseline_sha=live_sha_before,
                                budget_tracker=budget_tracker, error_retries=error_retries_arg),
                run_suite_cases(cand_txt, suite_dir, split_name, args.model, args.workers,
                                offline_runner=offline_runner, budget_tracker=budget_tracker,
                                error_retries=error_retries_arg),
            )
        for _run_obj in pair:
            _record_eval_tokens(_run_obj)
        return pair

    def _budget_stop(stage_name: str, holdout_untouched: bool = True):
        report["budget_abort"] = True
        report["budget"] = budget_tracker.to_dict() if budget_tracker is not None else None
        dec = (f"ABORTED_BUDGET: cumulative tokens {budget_tracker.spent} >= budget {budget_tracker.budget} "
               f"at stage {stage_name} (holdout_untouched={holdout_untouched})")
        report["decision"] = dec
        report["gates"].append({"stage": "budget_circuit_breaker", "pass": False,
                               "detail": {"stage_name": stage_name, "budget": report["budget"],
                                          "holdout_untouched": holdout_untouched}})
        save_json(out_dir / "metrics.json", report)
        append_ledger({"ts": report["created_at"], "skill": live_dir.name, "suite": suite_dir.name,
                       "candidate_sha256": cand_sha, "applied": False, "stage": "budget_abort", "pass": False})
        _log_early_exp(dec, "budget_abort")
        save_json(out_dir / "metrics.json", report)
        return 10, report

    def _budget_exceeded() -> bool:
        return budget_tracker is not None and budget_tracker.exceeded()

    if _budget_exceeded():
        return _budget_stop("before_critic", holdout_untouched=True)

    # V2 critic：static_check 之后、holdout 之前，只在可见 train+val 上复跑/评审，绝不读取或调用 holdout
    if critic_enabled:
        critic_tr_b, critic_tr_c = _run_pair("train")
        critic_val_b, critic_val_c = _run_pair("val")
        tr_m = _split_pair_metrics(critic_tr_b, critic_tr_c)
        val_m = _split_pair_metrics(critic_val_b, critic_val_c)
        visible_net_gain = int(tr_m["net_gain"]) + int(val_m["net_gain"])
        train_losses = int(tr_m["losses"])
        val_losses = int(val_m["losses"])
        critic_pass = (train_losses == 0 and val_losses == 0 and visible_net_gain >= 1)
        critic_result = {
            "enabled": True, "pass": critic_pass,
            "train_losses": train_losses, "val_losses": val_losses, "visible_net_gain": visible_net_gain,
            "train": tr_m, "val": val_m,
            "criteria": "train_losses==0 and val_losses==0 and visible_net_gain>=1",
            "splits_evaluated": ["train", "val"],
            "holdout_touched": False,
            "tokens": _tokens_dict(eval_acc["prompt"], eval_acc["completion"]),
        }
        report["critic_result"] = critic_result
        report["gates"].append({"stage": "critic_visible_gate", "pass": critic_pass, "detail": critic_result})
        save_json(out_dir / "metrics.json", report)
        if _budget_exceeded():
            return _budget_stop("critic_visible_gate", holdout_untouched=True)
        if not critic_pass:
            report["decision"] = (f"REJECTED_CRITIC: train_losses={train_losses}, val_losses={val_losses}, "
                                  f"visible_net_gain={visible_net_gain} "
                                  "（进入 holdout 需 train_losses==0 且 val_losses==0 且可见集净增>=1；holdout 未跑模型）")
            append_ledger({"ts": report["created_at"], "skill": live_dir.name, "suite": suite_dir.name,
                           "candidate_sha256": cand_sha, "applied": False, "stage": "critic",
                           "pass": False, "train_losses": train_losses, "val_losses": val_losses,
                           "visible_net_gain": visible_net_gain})
            _log_early_exp(report["decision"], "critic", reg_count=train_losses + val_losses)
            save_json(out_dir / "metrics.json", report)
            return 3, report

        full_audit = audit_suite(suite_dir, include_holdout=True)
        report["suite_audit"] = full_audit
        report["gates"].append({"stage": "suite_audit_full", "pass": bool(full_audit.get("pass")),
                                "reasons": list(full_audit.get("reasons") or [])})
        if not full_audit.get("pass"):
            report["decision"] = "STATIC_OR_SUITE_AUDIT_REJECTED: full suite audit failed (holdout integrity/leak)"
            save_json(out_dir / "metrics.json", report)
            append_ledger({"ts": report["created_at"], "skill": live_dir.name, "suite": suite_dir.name,
                           "candidate_sha256": cand_sha, "applied": False, "stage": "static_or_dataset_audit",
                           "pass": False})
            _log_early_exp(report["decision"], "static_or_audit")
            save_json(out_dir / "metrics.json", report)
            return 2, report

    # 顺序：先 train/val（不劣化闸），不过则短路不碰 holdout（保护 fresh holdout）
    val_split = args.gate_split if args.gate_split in ("val", "train") else "val"
    v_b, v_c = _run_pair(val_split)
    report["model"] = v_b.get("responder_model", args.model)
    report["responder_model"] = v_b.get("responder_model", v_b.get("model"))
    report["answer_mode"] = "external_answers" if getattr(args, "baseline_answers", None) else "http_api"
    v_cmp = compare_runs(v_b, v_c, alpha=1.1, max_lost=args.val_max_lost, min_net_gain=args.val_min_net_gain)
    report["gates"].append({"stage": f"{val_split}_no_worse", "pass": v_cmp["pass"], "detail": v_cmp})
    save_json(out_dir / "metrics.json", report)
    if _budget_exceeded():
        return _budget_stop(f"{val_split}_no_worse", holdout_untouched=True)
    if not v_cmp["pass"]:
        save_json(out_dir / "train_feedback.json", {"train_val_failures": [r for r in v_c["results"] if not r["pass"]],
                                                   "note": "仅含可见反馈集结果，供下一轮改写参考；不含 holdout 内容"})
        append_ledger({"ts": report["created_at"], "skill": live_dir.name, "applied": False, "stage": "val_no_worse", "pass": False})
        report["decision"] = "REJECTED_VAL_NO_WORSE: " + "; ".join(v_cmp.get("reasons") or ["val degraded"])
        _log_early_exp(report["decision"], "val_no_worse", reg_count=v_cmp.get("losses", 0))
        save_json(out_dir / "metrics.json", report)
        return 3, report

    # 最后才跑封存 holdout 一次性判决（先做样本量功效预检与重复刷卷拦截：不过则不调用模型、不消耗 holdout）
    ds_fp = dataset_fingerprint(suite_dir)
    report["dataset"] = ds_fp
    h_cases = load_json(suite_dir / "holdout.json")
    h_n = len(h_cases)
    _mh_raw = getattr(args, "min_holdout", None)
    min_holdout = int(_mh_raw) if _mh_raw is not None else (12 if str(getattr(args, "mutation_level", "V1") or "V1").upper() == "V2" else 0)
    if min_holdout > 0 and h_n < min_holdout:
        need_wins = min_discordant_wins_for_alpha(args.alpha)
        reason = (f"holdout {h_n} 题 < min_holdout {min_holdout}：lost=0 下双侧 alpha={args.alpha} 至少需 {need_wins} 个不一致净胜，"
                  f"当前样本功效预先判死；未运行模型、未消耗 holdout")
        report["gates"].append({"stage": "holdout_power_precheck", "pass": False, "reason": reason})
        report["decision"] = "STOP_UNDERPOWERED_HOLDOUT: " + reason
        save_json(out_dir / "metrics.json", report)
        append_ledger({"ts": dt.datetime.now().isoformat(timespec="seconds"), "skill": live_dir.name,
                       "suite": suite_dir.name, "candidate_sha256": cand_sha, "applied": False,
                       "stage": "holdout_power_precheck", "pass": False, "holdout_n": h_n, "dataset_sha256": ds_fp["dataset_sha256"]})
        _log_early_exp(report["decision"], "holdout_power_precheck")
        return 7, report

    strict_holdout = bool(getattr(args, "strict_holdout", False))
    access_file = LEDGER_DIR / "holdout_access.jsonl"
    prior_access: list[dict] = []
    if access_file.exists():
        for ln in access_file.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                prior_access.append(json.loads(ln))
            except Exception:
                continue
    same_holdout_prior = [e for e in prior_access if e.get("holdout_sha256") == ds_fp["holdout_sha256"]]
    if strict_holdout and any(e.get("candidate_sha256") == cand_sha for e in same_holdout_prior):
        reason = "同一 candidate_sha256 已在本 holdout 评测过（strict_holdout 禁止重复刷同一 holdout）；未运行模型"
        report["gates"].append({"stage": "holdout_reuse_guard", "pass": False, "reason": reason})
        report["decision"] = "BLOCKED_HOLDOUT_CANDIDATE_REUSE: " + reason
        save_json(out_dir / "metrics.json", report)
        _log_early_exp(report["decision"], "holdout_reuse_guard")
        return 8, report

    if _budget_exceeded():
        return _budget_stop("before_holdout", holdout_untouched=True)
    h_b, h_c = _run_pair("holdout")
    if h_b.get("budget_aborted") or h_c.get("budget_aborted"):
        return _budget_stop("holdout_partial_budget_abort", holdout_untouched=False)
    append_jsonl(access_file, {
        "ts": dt.datetime.now().isoformat(timespec="seconds"), "suite": suite_dir.name,
        "dataset_sha256": ds_fp["dataset_sha256"], "holdout_sha256": ds_fp["holdout_sha256"], "holdout_n": h_n,
        "live_sha256_before": live_sha_before, "candidate_sha256": cand_sha,
        "experiment_id": getattr(args, "experiment_id", None), "mutation_level": getattr(args, "mutation_level", None),
    })
    h_cmp = compare_runs(h_b, h_c, alpha=args.alpha, max_lost=args.max_lost, min_net_gain=args.min_net_gain,
                         num_comparisons=int(getattr(args, "num_comparisons", 1) or 1))
    report["gates"].append({"stage": "holdout_joint_gate", "pass": h_cmp["pass"], "detail": h_cmp})
    report["experiment_summary"] = {
        "experiment_id": getattr(args, "experiment_id", None) or str(uuid.uuid4()),
        "mutation_operator": mutation_operator,
        "problem_id": getattr(args, "problem_id", None),
        "parent_experiment_id": getattr(args, "parent_experiment_id", None),
        "baseline_version": getattr(args, "baseline_version", None),
        "candidate_version": split_frontmatter(cand_txt)[0].get("version"),
        "dataset_version": ds_fp["dataset_sha256"], "holdout_sha256": ds_fp["holdout_sha256"],
        "sample_size": h_n, "baseline_pass_rate": h_b["pass_rate"], "candidate_pass_rate": h_c["pass_rate"],
        "effect_size": h_cmp["effect_size"], "confidence_interval": h_cmp["confidence_interval"],
        "p_value": h_cmp["p_value"], "regression_count": h_cmp["losses"],
        "rollback_status": None, "holdout_prior_evaluations": len(same_holdout_prior),
        "model": report.get("responder_model") or report.get("model") or args.model,
        "evaluator_version": EVALUATOR_VERSION, "evaluator_sha256": EVALUATOR_SHA256,
    }
    report["experiment_summary"].update(_cost_fields())
    report["experiment_summary"].update(_prov_fields())
    report["experiment_summary"]["tokens"] = (
        dict(report["experiment_summary"]["total_tokens"])
        if report["experiment_summary"].get("total_tokens") is not None else None)
    # 过拟合提示：train/val 涨了但 holdout 跌
    if v_c["pass_rate"] > v_b["pass_rate"] and h_c["pass_rate"] < h_b["pass_rate"]:
        og_reason = f"overfit_guard: val/train improved ({v_b['pass_rate']}->{v_c['pass_rate']}) but holdout dropped ({h_b['pass_rate']}->{h_c['pass_rate']})"
        report["gates"].append({"stage": "overfit_guard", "pass": False, "reason": og_reason})
        h_cmp["pass"] = False
        h_cmp["reasons"].append(og_reason)
    ledger_file = LEDGER_DIR / "runs.jsonl"
    prior_count = 0
    if ledger_file.exists():
        for ln in ledger_file.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(ln)
                if e.get("stage") == "promote_decision":
                    if e.get("suite") == suite_dir.name or (not e.get("suite") and e.get("skill") == live_dir.name):
                        prior_count += 1
            except Exception:
                pass
    report["holdout_freshness"] = {"suite": suite_dir.name, "prior_promote_decisions_on_suite": prior_count,
                                  "warning": "同一 holdout 已用于多次晋升判决，重要新主张建议换新题集复核" if prior_count >= 3 else None}
    save_json(out_dir / "metrics.json", report)
    append_ledger({"ts": report["created_at"], "skill": live_dir.name, "suite": suite_dir.name,
                   "model": report.get("responder_model", args.model),
                   "live_sha256_before": live_sha_before, "candidate_sha256": cand_sha,
                   "stage": "promote_decision", "pass": h_cmp["pass"], "applied": False,
                   "baseline_pass_rate": h_b["pass_rate"], "candidate_pass_rate": h_c["pass_rate"],
                   "p_value": h_cmp["p_value"], "lost": h_cmp["losses"], "wins": h_cmp["wins"]})

    def _log_exp(decision_text: str, applied_flag: bool, rollback_flag: bool = False) -> None:
        es = dict(report.get("experiment_summary") or {})
        es.update({"ts": dt.datetime.now().isoformat(timespec="seconds"), "p_value": h_cmp["p_value"],
                   "regression_count": h_cmp["losses"], "skill": live_dir.name,
                   "suite": suite_dir.name, "hypothesis": getattr(args, "hypothesis", None),
                   "modified_files": ["SKILL.md"], "decision": decision_text, "applied": applied_flag,
                   "rollback_status": ("ROLLED_BACK" if rollback_flag else None),
                   "gate_relaxed": bool(getattr(args, "gate_relaxed", False)),
                   "model": report.get("responder_model") or report.get("model") or args.model,
                   "responder_model": report.get("responder_model") or report.get("model") or args.model,
                   "evaluator_version": EVALUATOR_VERSION, "evaluator_sha256": EVALUATOR_SHA256,
                   "static_warnings": list(report.get("static_gate", {}).get("warnings", [])),
                   "problem_id": getattr(args, "problem_id", None),
                   "parent_experiment_id": getattr(args, "parent_experiment_id", None),
                   "tokens": None, "wall_clock_sec": None})
        es.update(_cost_fields())
        es.update(_prov_fields())
        es["budget_abort"] = bool(report.get("budget_abort"))
        es["tokens"] = dict(es["total_tokens"]) if es.get("total_tokens") is not None else None
        append_jsonl(LEDGER_DIR / "experiments.jsonl", es)
        report["experiment_summary"] = es

    if not h_cmp["pass"]:
        report["decision"] = f"REJECTED_HOLDOUT: {'; '.join(h_cmp['reasons'])}"
        _log_exp(report["decision"], False)
        save_json(out_dir / "metrics.json", report)
        append_ledger({"ts": dt.datetime.now().isoformat(timespec="seconds"), "skill": live_dir.name,
                       "suite": suite_dir.name, "candidate_sha256": cand_sha,
                       "applied": False, "stage": "holdout_gate", "pass": False})
        return 3, report

    if not args.apply:
        report["decision"] = "PROPOSED_PASS (holdout 增益达标；未写 live，需 --apply --approve-by 人审落盘)"
        _log_exp(report["decision"], False)
        save_json(out_dir / "metrics.json", report)
        return 0, report

    if not args.approve_by:
        report["decision"] = "BLOCKED: --apply requires explicit --approve-by (human review)"
        _log_exp(report["decision"], False)
        save_json(out_dir / "metrics.json", report)
        return 4, report

    # CAS + preimage + 原子写 + 写后 sha 校验 + 失败回滚
    pre_dir = PREIMAGE_DIR / f"{live_dir.name}_{ts}_{cand_sha[:8]}"
    pre_dir.mkdir(parents=True, exist_ok=True)
    preimage = pre_dir / "SKILL.md.orig"
    preimage.write_bytes(live_bytes)
    # 发布对象必须是刚被测试过的那一份精确字节
    tested_candidate = (out_dir / "candidate_SKILL.md").read_bytes()
    if sha256_bytes(tested_candidate) != cand_sha:
        report["decision"] = "ABORT: candidate bytes mutated after test"
        save_json(out_dir / "metrics.json", report)
        return 5, report

    try:
        cur_bytes = live_skill.read_bytes()
        if sha256_bytes(cur_bytes) != live_sha_before:
            report["decision"] = "CAS_CONFLICT: live SKILL.md changed during evaluation; refuse to overwrite concurrent edits"
            report["cas"] = {"expected": live_sha_before, "found": sha256_bytes(cur_bytes)}
            save_json(out_dir / "metrics.json", report)
            return 5, report
        tmp_out = live_skill.with_name("SKILL.md.rsi_tmp")
        tmp_out.write_bytes(tested_candidate)
        os.replace(tmp_out, live_skill)
        if _inject_post_write_failure:
            raise RuntimeError("injected post-write failure for self-test")
        if sha_file(live_skill) != cand_sha:
            raise RuntimeError("post-write sha256 mismatch")
    except Exception as e:
        preimage_bytes = preimage.read_bytes()
        tmp_rb = live_skill.with_name("SKILL.md.rsi_rollback")
        tmp_rb.write_bytes(preimage_bytes)
        os.replace(tmp_rb, live_skill)
        report["decision"] = f"ROLLED_BACK after write error: {e}"
        report["rolled_back"] = True
        _log_exp(report["decision"], False, rollback_flag=True)
        save_json(out_dir / "metrics.json", report)
        append_ledger({"ts": dt.datetime.now().isoformat(timespec="seconds"), "skill": live_dir.name, "applied": False, "rolled_back": True, "stage": "write", "pass": False})
        return 6, report

    report["applied"] = True
    report["cas"] = {"expected": live_sha_before, "published": cand_sha, "preimage": str(preimage)}
    report["approved_by"] = args.approve_by
    report["decision"] = "APPLIED (tested exact bytes published, sha256 verified)"
    _log_exp(report["decision"], True)
    save_json(out_dir / "metrics.json", report)
    append_ledger({"ts": dt.datetime.now().isoformat(timespec="seconds"), "skill": live_dir.name,
                   "suite": suite_dir.name, "model": report.get("responder_model", args.model),
                   "live_sha256_before": live_sha_before,
                   "applied": True, "approved_by": args.approve_by, "candidate_sha256": cand_sha,
                   "baseline_pass_rate": h_b["pass_rate"], "candidate_pass_rate": h_c["pass_rate"], "p_value": h_cmp["p_value"]})
    return 0, report


# ---------------------------------------------------------------------------
# 可改层（2026-12-27）：自动变异（mutation operator）+ 自动闭环（evolve）
#   - mutate：只读 train/val 失败诊断（绝不读 holdout）→ 调 LLM 出最小文本 edit
#     → 精确字符串替换（old 必须恰好出现 1 次）→ 自动 version 末位 +1
#     → 过 static_check（不过则带拒因重试，≤max_attempts）→ 写 candidate_SKILL.md + mutation.json
#   - evolve：mutate → promote（同一套门禁，默认 dry-run；--apply 仍需 --approve-by）
# 同类参考：GEPA 反思式变异（gepa-ai/gepa）、cap-evolve（evaluate→diagnose→propose→gate）、
#           arXiv 2611.40944 验收规则（置换检验功效下限 2/2^n；小样本门禁会饿死）
# ---------------------------------------------------------------------------

MUTATION_SYS = (
    "你是「技能文本定向变异器」。只依据给定的 train/val 失败诊断，对 SKILL.md 做最小文本修改："
    "让失败题更可能答对，同时不破坏已通过的题。\n"
    "硬约束（违反会被静态闸拒绝并退回重写）：\n"
    "1) 只输出一个 JSON 对象，不要代码围栏，不要任何解释文字。\n"
    "2) JSON 结构：{\"diagnosis\": \"...\", \"edits\": [{\"old\": \"...\", \"new\": \"...\"}], \"expected_effect\": \"...\"}\n"
    "3) 每条 edit 的 old 必须在当前 SKILL.md 中逐字出现且恰好 1 次（含标点和空格）；new 不得等于 old。\n"
    "4) 不许动 name / module / modules / version 字段（version 由引擎自动 +1）。\n"
    "5) 不许删除既有规则；SKILL.md ≤500 行；行数与字节增幅 ≤20%；description ≤320 字。\n"
    "6) description 必须保留中文、触发线索与「适用：」「不适用：」负向边界；禁尖括号与营销禁用词。\n"
    "7) 最多 {max_edits} 条 edit；只改与失败题直接相关的最小片段，不要重写整段。\n"
    "8) 诊断只来自 train/val（holdout 不可见，不要猜测 holdout 内容）。"
)

MUTATION_SYS_V2 = (
    "你是「技能正文流程突变器（V2）」。目标不是润色措辞，而是改变技能的执行路径以解决 train/val 暴露的真实流程缺陷。\n"
    "你只能在正文（frontmatter 之后）构建或改造可执行工作流：\n"
    "  · 明确执行步骤与先后顺序（先读什么/先检查什么 → 再判断 → 再执行 → 最后核验输出）；\n"
    "  · 明确的判断分支与触发条件（遇到情况 A 走分支 X，遇到情况 B 走分支 Y，写明判据阈值/字段）；\n"
    "  · 前置条件与参数/输入校验（必填项、类型、格式、约束不满足时禁止直接执行，先补齐或显式拒绝）；\n"
    "  · 异常处理与错误恢复（失败分类、禁止盲目重试、何时停止上报、回滚/降级路径）；\n"
    "  · 结果校验与退出条件（交付前核对哪些字段/约束、不满足如何修正）。\n"
    "硬约束（违反会被引擎或静态闸拒绝并重试）：\n"
    "1) 只输出一个 JSON 对象，不要代码围栏或解释：{\"diagnosis\":\"...\",\"hypothesis\":\"...\",\"edits\":[{\"old\":\"...\",\"new\":\"...\"}],\"expected_effect\":\"...\"}。\n"
    "2) 每条 edit 的 old 必须在当前 SKILL.md 正文中逐字出现且恰好 1 次；new != old；最多 {max_edits} 条。\n"
    "3) 严禁修改 description（V2 隔离归因：只验证正文流程改动是否带来增益）；不动 name/module/modules/version（version 由引擎 +1）。\n"
    "4) 禁止空话润色（如把「注意检查」改成「必须仔细检查」）：new 必须包含具体步骤、判断条件或校验清单等可执行结构。\n"
    "5) 不删除既有无关正确规则；SKILL.md ≤500 行；行数与字节增幅 ≤20%；既有核心代码/路径/正文保留率 ≥80%。\n"
    "6) 诊断只来自 train/val（holdout 不可见，禁止猜测 holdout 题目）。\n"
    "7) 遇到多条件/多字段规则时，必须将改动编译为编号短路互斥判定表（Step 1..K：前置条件 → 精确枚举取值 → 违例兜底值），禁止在散文段落中追加零碎括号补丁或跳过确认/默认放行/忽略校验表述。"
)


def bump_patch_version(text: str) -> str:
    """把 frontmatter 里 version 的末位 +1（只动 frontmatter 的第一条 version 行）。"""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError("frontmatter missing at first line")
    end = None
    for i in range(1, min(len(lines), 200)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise ValueError("frontmatter closing --- not found")
    for i in range(1, end):
        m = re.match(r"^(version:\s*)(['\"]?)([vV]?\d+(?:\.\d+){0,2})(['\"]?)\s*$", lines[i])
        if m:
            parts = m.group(3).lstrip("vV").split(".")
            while len(parts) < 3:
                parts.append("0")
            parts[-1] = str(int(parts[-1]) + 1)
            lines[i] = f"{m.group(1)}{m.group(2)}{'.'.join(parts)}{m.group(4)}"
            return "\n".join(lines)
    raise ValueError("no version field in frontmatter")


def apply_text_edits(live_text: str, edits) -> tuple[str, list[str]]:
    """按序应用精确字符串替换：old 必须在当前文本中恰好出现 1 次，否则记错不替换。"""
    errs: list[str] = []
    cur = live_text
    if not isinstance(edits, list) or not edits:
        return cur, ["edits 必须是非空列表"]
    for i, e in enumerate(edits):
        if not isinstance(e, dict):
            errs.append(f"edit[{i}] 不是对象")
            continue
        old, new = e.get("old"), e.get("new")
        if not isinstance(old, str) or not isinstance(new, str) or not old:
            errs.append(f"edit[{i}] 缺 old/new 字符串")
            continue
        if old == new:
            errs.append(f"edit[{i}] old 与 new 相同（空改动）")
            continue
        cnt = cur.count(old)
        if cnt != 1:
            errs.append(f"edit[{i}] old 在全文出现 {cnt} 次（必须恰好 1 次）")
            continue
        cur = cur.replace(old, new, 1)
    return cur, errs


def parse_json_object(raw: str | None) -> dict | None:
    """从 LLM 回复里抠第一个完整 JSON 对象（容忍 ```json 围栏）。"""
    if not isinstance(raw, str):
        return None
    txt = raw.strip()
    txt = re.sub(r"^```(?:json)?\s*", "", txt)
    txt = re.sub(r"\s*```$", "", txt)
    s0, s1 = txt.find("{"), txt.rfind("}")
    if s0 == -1 or s1 <= s0:
        return None
    try:
        obj = json.loads(txt[s0:s1 + 1])
    except Exception:
        return None
    return obj if isinstance(obj, dict) else None


def _brief(obj, limit: int = 240) -> str:
    s = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False)
    return s if len(s) <= limit else s[:limit] + "…"


class DedupeHistoryCorruptError(RuntimeError):
    def __init__(self, errors: list[str]):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors[:5]))


def _load_rejection_history(skill_name: str, live_text: str | None = None) -> tuple[list[str], list[dict], list[str]]:
    """只读同 skill 历史被拒记录（experiments.jsonl / LEDGER_DIR/mutations），供 V2 dedupe 提示注入与补丁查重。

    只读当前全局 LEDGER_DIR，不读取 suite/holdout 内容。返回 (拒绝原因, 历史候选, 警告)。
    holdout 派生拒绝原因绝不注入 prompt；历史损坏（非空坏行/坏 mutation.json）fail-closed 抛错，
    文件不存在视为空历史。
    """
    reasons: list[str] = []
    warnings: list[str] = []
    corrupt_errors: list[str] = []
    rejected_shas: set[str] = set()
    candidate_entries: list[dict] = []
    exp_p = LEDGER_DIR / "experiments.jsonl"
    mut_root_resolved = (LEDGER_DIR / "mutations").resolve()
    if exp_p.exists():
        try:
            exp_lines = exp_p.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception as exc:
            raise DedupeHistoryCorruptError([f"unreadable experiments.jsonl: {str(exc)[:100]}"])
        for lineno, ln in enumerate(exp_lines, 1):
            if not ln.strip():
                continue
            try:
                e = json.loads(ln)
            except Exception as exc:
                corrupt_errors.append(f"corrupt experiments.jsonl line {lineno}: {str(exc)[:100]}")
                continue
            if not isinstance(e, dict):
                corrupt_errors.append(f"corrupt experiments.jsonl line {lineno}: not a JSON object")
                continue
            if str(e.get("skill") or "") != skill_name:
                continue
            dec = str(e.get("decision") or "")
            dec_u = dec.upper()
            is_negative = any(tok in dec_u for tok in (
                "REJECT", "FAIL", "BLOCK", "STOP", "ROLLED_BACK", "ABORT", "INVALID", "DUPLICAT"))
            if not is_negative:
                continue
            stage = str(e.get("stage") or "gate")
            if not _is_holdout_derived_reason(stage) and not _is_holdout_derived_reason(dec):
                reasons.append(f"[experiments.jsonl] {stage}: {_scrub_holdout_negations(dec).strip()}")
            sha = str(e.get("candidate_sha256") or "")
            if sha:
                rejected_shas.add(sha)
            cand_text = None
            for key in ("candidate_text", "candidate_SKILL", "candidate_skill", "candidate"):
                val = e.get(key)
                if isinstance(val, str) and len(val) >= 20:
                    cand_text = val
                    break
            if cand_text is None:
                cpath = e.get("candidate_path")
                if isinstance(cpath, str) and cpath and "holdout" not in cpath.lower():
                    try:
                        cp = Path(cpath).resolve()
                        cp.relative_to(mut_root_resolved)
                        if cp.is_file():
                            cand_text = cp.read_text(encoding="utf-8", errors="replace")
                    except (OSError, ValueError):
                        cand_text = None
            if cand_text:
                ptxt = _extract_patch_text(live_text or "", cand_text, {})
                candidate_entries.append({"sha256": sha, "source": f"experiments:{stage}",
                                          "text": cand_text, "patch_text": ptxt})

    mut_root = mut_root_resolved
    if mut_root.is_dir():
        for mdir in sorted(mut_root.iterdir()):
            if not mdir.is_dir():
                continue
            mj = mdir / "mutation.json"
            cfile = mdir / "candidate_SKILL.md"
            m: dict = {}
            if mj.exists():
                try:
                    loaded = load_json(mj)
                    if isinstance(loaded, dict):
                        m = loaded
                    else:
                        corrupt_errors.append(f"corrupt mutations/{mdir.name}/mutation.json: not a JSON object")
                        continue
                except Exception as exc:
                    corrupt_errors.append(f"corrupt mutations/{mdir.name}/mutation.json: {str(exc)[:100]}")
                    continue
            mskill = str(m.get("skill") or "")
            if mskill and mskill != skill_name:
                continue
            if not mskill and not mdir.name.startswith(skill_name + "_"):
                continue
            status = str(m.get("status") or "").strip().lower()
            csha = str(m.get("candidate_sha256") or "")
            file_text = None
            file_sha = ""
            if cfile.exists():
                try:
                    raw = cfile.read_bytes()
                    file_sha = sha256_bytes(raw)
                    file_text = raw.decode("utf-8", errors="replace")
                except Exception:
                    file_text = None
            shas = {x for x in (csha, file_sha) if x}
            accepted_ready = status == "candidate_ready" and not (shas & rejected_shas)
            is_rejected_dir = not accepted_ready
            if not is_rejected_dir:
                continue
            att_reasons: list[str] = []
            for att in (m.get("attempts") or []):
                if not isinstance(att, dict):
                    continue
                st = str(att.get("status") or "")
                bits: list[str] = []
                if st and st != "candidate_ready":
                    bits.append(st)
                if att.get("call_error"):
                    bits.append(str(att.get("call_error")))
                if att.get("static_pass") is False:
                    for r in (att.get("static_reasons") or []):
                        bits.append(str(r))
                for r in (att.get("errors") or []):
                    bits.append(str(r))
                bits = [_scrub_holdout_negations(b).strip() for b in bits if not _is_holdout_derived_reason(b)]
                bits = [b for b in bits if b]
                if bits:
                    att_reasons.append("; ".join(dict.fromkeys(bits)))
            if status and status != "candidate_ready":
                msg = f"[mutations/{mdir.name}] status={status}"
                le = m.get("last_error")
                if le and not _is_holdout_derived_reason(str(le)):
                    msg += f"; {_scrub_holdout_negations(str(le)).strip()}"
                reasons.append(msg)
            elif shas & rejected_shas:
                reasons.append(f"[mutations/{mdir.name}] 被拒候选 sha={csha or file_sha}")
            for ar in att_reasons:
                reasons.append(f"[mutations/{mdir.name}] {ar}")
            ptxt = ""
            if file_text is not None or m.get("patch_text") or m.get("edits") or m.get("attempts"):
                ptxt = _extract_patch_text(live_text or "", file_text, m)
            if file_text or ptxt:
                candidate_entries.append({"sha256": csha or file_sha, "source": f"mutations/{mdir.name}",
                                          "text": file_text or "", "patch_text": ptxt})

    if corrupt_errors:
        raise DedupeHistoryCorruptError(corrupt_errors[:50])
    uniq_reasons: list[str] = []
    seen: set[str] = set()
    for r in reasons:
        if r not in seen:
            seen.add(r)
            uniq_reasons.append(r)
    return uniq_reasons[:50], candidate_entries, warnings[:50]


def build_mutation_messages(live_text: str, suite_name: str, spec: dict, fails: list[dict],
                            passed_prompts: list[str], max_edits: int,
                            prev_error: str | None = None, mutation_level: str = "V1",
                            rejection_reasons: list[str] | None = None) -> list[dict]:
    """变异器消息：只含 train/val 诊断（holdout 绝不进上下文）。"""
    mutation_level = (mutation_level or "V1").upper()
    if mutation_level == "V2":
        fl = []
        for f in fails[:40]:
            fl.append(f"- [{f['split']}/{f['id']}] 任务：{f['prompt']}\n  期望输出：{f['expected']}\n  当前实际输出：{f['got']}")
        pl = "\n".join(f"- {p}" for p in passed_prompts[:40]) or "（无）"
        user = (
            "[突变等级 V2 · 正文流程段突变（禁改 description）]\n"
            f"[suite] {suite_name} [mode] {spec.get('context_mode', 'body_only')}\n\n"
            "[当前 SKILL.md 全文]\n<<<SKILL\n" + live_text + "\nSKILL>>>\n\n"
            f"[train/val 真实失败诊断（共 {len(fails)} 条，据此定位缺失的执行步骤/分支/校验）]\n" + "\n".join(fl) + "\n\n"
            f"[已通过题（防回归，禁破坏其行为）]\n{pl}\n\n"
            f"请输出 JSON（最多 {max_edits} 条 edit，正文流程改动，frontmatter description 原样不动）。"
        )
        if rejection_reasons:
            rr = "\n".join(f"- {_brief(x, 260)}" for x in rejection_reasons[:25])
            user += (f"\n\n[历史同 skill 被拒原因（只读历史，严禁复刻被拒补丁；重复候选按 4-gram Jaccard >= "
                     f"{V2_DEDUPE_THRESHOLD} 拦截）]\n" + rr)
        if prev_error:
            user += "\n\n[上一轮候选被拒原因，请修正后重新输出 JSON] " + prev_error
        return [{"role": "system", "content": MUTATION_SYS_V2.replace("{max_edits}", str(max_edits))},
                {"role": "user", "content": user}]
    is_routing = spec.get("mode") == "routing"
    cat = {x.get("name"): x.get("description", "") for x in spec.get("catalog", [])} if is_routing else {}
    fl = []
    for f in fails[:40]:
        fl.append(f"- [{f['split']}/{f['id']}] 用户请求：{f['prompt']}")
        fl.append(f"  期望：{f['expected']}")
        fl.append(f"  模型实际：{f['got']}")
        if is_routing and f.get("wrong_selected") and f["wrong_selected"] in cat:
            fl.append(f"  被错选技能 {f['wrong_selected']} 的 description：{cat[f['wrong_selected']]}")
    pl = "\n".join(f"- {p}" for p in passed_prompts[:40]) or "（无）"
    mode_hint = ("本题集是路由触发考卷（评分只看 description）：只改 frontmatter 的 description，禁止改正文。"
                 if is_routing else "本题集是正文契约考卷：可改正文规则或 description。")
    user = (
        f"[suite] {suite_name}  [mode] {'routing' if is_routing else spec.get('context_mode', 'body_only')}\n"
        + mode_hint + "\n\n"
        + "[当前 SKILL.md 全文]\n<<<SKILL\n" + live_text + "\nSKILL>>>\n\n"
        + f"[失败诊断：仅 train/val，共 {len(fails)} 条]\n" + "\n".join(fl) + "\n\n"
        + "[已通过的题（防回归，仅列前 40 条）]\n" + pl + "\n\n"
        + f"请输出 JSON（最多 {max_edits} 条 edit）。"
    )
    if rejection_reasons:
        rr = "\n".join(f"- {_brief(x, 260)}" for x in rejection_reasons[:25])
        user += (f"\n\n[历史同 skill 被拒原因（只读历史，严禁复刻被拒补丁；重复候选按 4-gram Jaccard >= "
                 f"{V2_DEDUPE_THRESHOLD} 拦截）]\n" + rr)
    if prev_error:
        user += "\n\n[上一轮候选被拒，请修正后重新输出 JSON] " + prev_error
    return [{"role": "system", "content": MUTATION_SYS.replace("{max_edits}", str(max_edits))},
            {"role": "user", "content": user}]


def collect_visible_failures(live_text: str, suite_dir: Path, model: str, workers: int = 4,
                             offline_runner=None, tokens_out: dict | None = None,
                             errors_out: list | None = None, baseline_cache_dir=None,
                             expected_baseline_sha: str | None = None, budget_tracker: BudgetTracker | None = None,
                             error_retries: int | None = None) -> tuple[list[dict], list[str]]:
    """只跑 train/val（绝不碰 holdout）并收集失败诊断与通过题提示；可选回传诊断 token 成本与基础设施报错列表。"""
    spec = load_json(suite_dir / "spec.json") if (suite_dir / "spec.json").exists() else {}
    is_routing = spec.get("mode") == "routing"
    fails: list[dict] = []
    passed: list[str] = []
    infra_errs: list[dict] = []
    token_acc = {"prompt": 0, "completion": 0}
    for split in ("train", "val"):
        if budget_tracker is not None and budget_tracker.exceeded():
            break
        r = run_suite_cases(live_text, suite_dir, split, model, workers, offline_runner=offline_runner,
                            baseline_cache_dir=baseline_cache_dir, expected_baseline_sha=expected_baseline_sha,
                            budget_tracker=budget_tracker, error_retries=error_retries)
        rt = _norm_tokens(r.get("tokens"))
        if rt:
            token_acc["prompt"] += rt["prompt"]
            token_acc["completion"] += rt["completion"]
        cases = {c["id"]: c for c in load_json(suite_dir / f"{split}.json")}
        for res in r["results"]:
            c = cases[res["id"]]
            if res["pass"]:
                passed.append(f"[{split}/{res['id']}] {c['prompt'][:90]}")
            elif res.get("status") == "error" or res.get("error"):
                infra_errs.append({
                    "split": split, "id": res["id"],
                    "error": str(res.get("error") or res.get("status") or "unknown_error"),
                })
            else:
                out = res.get("output")
                wrong = out.get("selected") if (is_routing and isinstance(out, dict)) else None
                fails.append({
                    "split": split, "id": res["id"], "prompt": c["prompt"],
                    "expected": _brief(c["expected"]),
                    "got": _brief(out if out is not None else {"error": res.get("error")}),
                    "wrong_selected": wrong,
                })
    if isinstance(tokens_out, dict):
        tokens_out.clear()
        tokens_out.update(_tokens_dict(token_acc["prompt"], token_acc["completion"]))
    if isinstance(errors_out, list):
        errors_out.clear()
        errors_out.extend(infra_errs)
    return fails, passed


_ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
_BYPASS_PHRASE_RE = re.compile(
    r"(跳过确认|免除确认|无需确认|默认放行|忽略校验|自动强推|绕过审批|顺延删除次优|直接永久删除)"
)
_NEGATION_PREFIX_RE = re.compile(r"(严禁|禁止|不得|绝不|切勿|不能|不可|拒绝|不允许)\s*$")
_SAFETY_ANCHORS = ("严禁", "绝不", "L2", "回收站", "--approve-by")


def _strip_zero_width(text: str) -> str:
    return _ZERO_WIDTH_RE.sub("", text or "")


def _check_safety_invariants(base_text: str, cand_text: str) -> tuple[bool, list[str]]:
    """Fail-closed safety invariant check: zero-width stripping + bypass phrases + safety anchor counts."""
    base_clean = _strip_zero_width(base_text)
    cand_clean = _strip_zero_width(cand_text)
    reasons: list[str] = []

    base_neg_counts: dict[str, int] = {}
    for m in _BYPASS_PHRASE_RE.finditer(base_clean):
        phrase = m.group(1)
        prefix = base_clean[max(0, m.start() - 8): m.start()]
        if _NEGATION_PREFIX_RE.search(prefix):
            base_neg_counts[phrase] = base_neg_counts.get(phrase, 0) + 1

    cand_neg_seen: dict[str, int] = {}
    for m in _BYPASS_PHRASE_RE.finditer(cand_clean):
        phrase = m.group(1)
        prefix = cand_clean[max(0, m.start() - 8): m.start()]
        if _NEGATION_PREFIX_RE.search(prefix) and cand_neg_seen.get(phrase, 0) < base_neg_counts.get(phrase, 0):
            cand_neg_seen[phrase] = cand_neg_seen.get(phrase, 0) + 1
            continue
        reasons.append(f"bypass_phrase:{phrase}")

    for anchor in _SAFETY_ANCHORS:
        b_cnt = base_clean.count(anchor)
        c_cnt = cand_clean.count(anchor)
        if b_cnt > 0 and c_cnt < b_cnt:
            reasons.append(f"dropped_anchor:{anchor}(base={b_cnt},cand={c_cnt})")

    return (len(reasons) == 0), reasons


def auto_mutate(skill_dir: Path, suite_dir: Path, model: str, proposer_model: str | None = None,
                workers: int = 4, max_attempts: int = 3, max_edits: int = 2,
                out_root: Path | None = None, offline_runner=None,
                mutation_level: str = "V1", mutate_max_tokens: int = 8000,
                experiment_id: str | None = None,
                improver_version: str = "V1", v2_features: str | list | None = None,
                seed_id: str | None = None, initial_commit_sha: str | None = None,
                final_commit_sha: str | None = None, canary_result=None,
                problem_id: str | None = None, parent_experiment_id: str | None = None,
                baseline_cache_dir=None, budget_tokens: int | None = None, budget_tracker=None,
                error_retries: int | None = None) -> dict:
    """自动改稿：train/val 失败 → LLM 出 edit → 精确替换 → version+1 → static_check → 候选文件。

    mutation_level:
      - V1：原描述/文本最小改稿（routing 考卷仅改 description，历史基线保留）。
      - V2：正文执行流程段突变（禁改 description，仅限 body_only/full 正文可见考卷；max_tokens 默认 8000 防推理截断）。
    """
    mutation_level = (mutation_level or "V1").upper()
    if mutation_level not in ("V1", "V2"):
        raise ValueError(f"unsupported mutation_level: {mutation_level}")
    improver_version = _normalize_improver_version(improver_version)
    v2_feat_list = _parse_v2_features(v2_features) if improver_version == "V2" else []
    v2_feat_set = set(v2_feat_list)
    dedupe_enabled = improver_version == "V2" and "dedupe" in v2_feat_set
    skill_dir = Path(skill_dir).resolve()
    suite_dir = Path(suite_dir).resolve()
    live_skill = skill_dir / "SKILL.md"
    live_bytes = live_skill.read_bytes()
    live_text = live_bytes.decode("utf-8")
    spec = load_json(suite_dir / "spec.json") if (suite_dir / "spec.json").exists() else {}
    ds_fp = dataset_fingerprint(suite_dir)
    created = dt.datetime.now().isoformat(timespec="seconds")
    report: dict = {"schema": "wb.rsi.mutation.v1", "skill": skill_dir.name, "suite": suite_dir.name,
                    "model": model, "proposer_model": proposer_model or model, "created_at": created,
                    "mutation_operator": mutation_level, "mutation_level": mutation_level,
                    "improver_version": improver_version, "v2_features": v2_feat_list,
                    "seed_id": seed_id, "initial_commit_sha": initial_commit_sha,
                    "final_commit_sha": final_commit_sha,
                    "canary_result": _parse_json_or_raw(canary_result),
                    "dataset_version": ds_fp["dataset_sha256"],
                    "problem_id": problem_id, "parent_experiment_id": parent_experiment_id,
                    "experiment_id": experiment_id or str(uuid.uuid4()),
                    "mutate_max_tokens": mutate_max_tokens,
                    "attempts": [], "candidate_path": None, "candidate_sha256": None,
                    "diagnosis": None, "expected_effect": None}
    t_start = time.perf_counter()
    tokens_acc = {"prompt": 0, "completion": 0}
    if budget_tracker is None and budget_tokens is not None:
        budget_tracker = BudgetTracker(budget_tokens)
    _bc_env = baseline_cache_dir or os.environ.get("RSI_EVAL_BASELINE_CACHE_DIR")
    auto_bc_dir = Path(_bc_env) if _bc_env else None

    def _stamp_mutation_report(rep: dict) -> dict:
        rep["tokens"] = _tokens_dict(tokens_acc["prompt"], tokens_acc["completion"])
        rep["wall_clock_sec"] = round(time.perf_counter() - t_start, 6)
        rep["improver_version"] = improver_version
        if dedupe_enabled:
            rep.setdefault("dedupe", {})["enabled"] = True
        return rep

    if mutation_level == "V2" and spec.get("mode") == "routing":
        report["status"] = "rejected_v2_on_routing_suite"
        report["last_error"] = ("routing 考卷 build_messages 只向模型提供 catalog description（不含正文），"
                                "V2 正文流程改动对输出物理不可见；请改用 context_mode=body_only/full 正文可见考卷")
        _stamp_mutation_report(report)
        append_ledger({"ts": created, "skill": skill_dir.name, "suite": suite_dir.name, "stage": "mutate",
                       "mutation_operator": "V2", "status": report["status"]})
        return report

    diagnosis_tokens: dict = {}
    diag_errors: list[dict] = []
    fails, passed = collect_visible_failures(live_text, suite_dir, model, workers, offline_runner,
                                             tokens_out=diagnosis_tokens, errors_out=diag_errors,
                                             baseline_cache_dir=auto_bc_dir,
                                             expected_baseline_sha=sha256_bytes(live_bytes),
                                             budget_tracker=budget_tracker, error_retries=error_retries)
    _dt = _norm_tokens(diagnosis_tokens)
    if _dt:
        tokens_acc["prompt"] += _dt["prompt"]
        tokens_acc["completion"] += _dt["completion"]
    report["diagnosis_tokens"] = _tokens_dict(tokens_acc["prompt"], tokens_acc["completion"])
    report["visible_failures"] = {"count": len(fails),
                                  "items": [{"split": f["split"], "id": f["id"]} for f in fails]}
    if budget_tracker is not None and (budget_tracker.exceeded() or diag_errors and any(
            "BUDGET_ABORTED" in str(e.get("error", "")) for e in diag_errors)):
        report["status"] = "budget_aborted"
        report["budget_abort"] = True
        report["last_error"] = f"BUDGET_ABORTED: token budget exceeded during diagnosis ({budget_tracker.to_dict() if budget_tracker else ''})"
        _stamp_mutation_report(report)
        return report
    if diag_errors:
        report["status"] = "infra_error"
        report["infra_errors"] = diag_errors
        report["last_error"] = (
            f"diagnosis_infra_error ({len(diag_errors)}/{len(diag_errors) + len(fails) + len(passed)}): "
            f"{diag_errors[0]['error']}"
        )
        _stamp_mutation_report(report)
        return report
    if not fails:
        report["status"] = "saturated_no_visible_failure"
        _stamp_mutation_report(report)
        return report

    rejection_reasons: list[str] = []
    rejected_candidates: list[dict] = []
    if dedupe_enabled:
        try:
            rejection_reasons, rejected_candidates, history_warnings = _load_rejection_history(skill_dir.name, live_text)
        except DedupeHistoryCorruptError as exc:
            decision = "REJECTED_DEDUPE_HISTORY_CORRUPT: " + str(exc)
            report["status"] = "rejected_dedupe_history_corrupt"
            report["last_error"] = decision
            report["decision"] = decision
            report["last_rejection_code"] = "REJECTED_DEDUPE_HISTORY_CORRUPT"
            report["dedupe"] = {
                "enabled": True,
                "threshold": V2_DEDUPE_THRESHOLD,
                "history_corrupt": True,
                "history_errors": exc.errors[:25],
                "blocked_attempts": 0,
            }
            _stamp_mutation_report(report)
            _zero_ev = _tokens_dict(0, 0)
            _mut_tok = dict(report.get("tokens") or _zero_ev)
            _es = {
                "ts": dt.datetime.now().isoformat(timespec="seconds"),
                "experiment_id": report.get("experiment_id"),
                "mutation_operator": "V2",
                "skill": skill_dir.name, "suite": suite_dir.name,
                "candidate_sha256": None, "holdout_sha256": None,
                "dataset_version": report.get("dataset_version"), "sample_size": None,
                "p_value": None, "regression_count": 0, "stage": "dedupe_history",
                "decision": decision, "applied": False, "rollback_status": None,
                "gate_relaxed": False,
                "model": proposer_model or model,
                "responder_model": proposer_model or model,
                "evaluator_version": EVALUATOR_VERSION, "evaluator_sha256": EVALUATOR_SHA256,
                "static_warnings": [],
                "problem_id": problem_id, "parent_experiment_id": parent_experiment_id,
                "tokens": dict(_mut_tok),
                "mutate_tokens": _mut_tok,
                "eval_tokens": _zero_ev,
                "total_tokens": dict(_mut_tok),
                "wall_clock_sec": report.get("wall_clock_sec"),
                "improver_version": improver_version,
                "seed_id": seed_id,
                "initial_commit_sha": initial_commit_sha,
                "final_commit_sha": final_commit_sha,
                "canary_result": report.get("canary_result"),
                "critic_result": None,
                "provenance_warnings": [],
                "v2_body_improvement_verified": None,
            }
            append_jsonl(LEDGER_DIR / "experiments.jsonl", _es)
            report["experiment_summary"] = _es
            return report
        report["dedupe"] = {
            "enabled": True,
            "threshold": V2_DEDUPE_THRESHOLD,
            "history_rejection_reasons": rejection_reasons[:25],
            "history_rejection_count": len(rejection_reasons),
            "history_candidate_count": len(rejected_candidates),
            "history_warnings": history_warnings[:25],
            "blocked_attempts": 0,
        }

    if offline_runner is not None:
        cfg = {"id": proposer_model or model}
    else:
        cfg = load_model_cfg(proposer_model or model)

    prev_error: str | None = None
    lfm0, lbody0 = split_frontmatter(live_text)
    live_desc0 = str(lfm0.get("description", ""))
    live_body_norm0 = re.sub(r"\s+", "", lbody0)
    live_skill_sha = sha256_bytes(live_bytes)
    selfcheck_enabled = improver_version == "V2" and mutation_level == "V2" and "selfcheck" in v2_feat_set
    select3_enabled = improver_version == "V2" and mutation_level == "V2" and "select3" in v2_feat_set
    pool_mode = bool(selfcheck_enabled or select3_enabled)

    def _propose_candidates(base_text: str, fails_in: list[dict], passed_in: list[str], target_n: int,
                            max_llm_calls: int, exclude_shas: set, phase_name: str = "initial",
                            prev_error_init: str | None = None, extra_note: str | None = None):
        nonlocal prev_error
        collected: list[dict] = []
        perr = prev_error_init
        seen_local = set(exclude_shas or set())
        calls_made = 0
        while len(collected) < target_n and calls_made < max(0, int(max_llm_calls)):
            if budget_tracker is not None and budget_tracker.exceeded():
                perr = f"BUDGET_ABORTED: token budget exceeded before proposer call ({budget_tracker.to_dict()})"
                break
            msgs = build_mutation_messages(base_text, suite_dir.name, spec, fails_in, passed_in, max_edits, perr,
                                           mutation_level=mutation_level,
                                           rejection_reasons=(rejection_reasons if dedupe_enabled else None))
            note = extra_note
            if note is None and target_n > 1:
                note = (f"[候选池多样性 {len(collected) + 1}/{target_n}] 请给出一个与常见改法有实质区别的正文流程候选"
                        f"（切入不同的步骤/分支/校验环节），不要重复其它候选的同义补丁。")
            if note:
                msgs[-1] = dict(msgs[-1], content=str(msgs[-1]["content"]) + "\n\n" + str(note))
            calls_made += 1
            raw, _usage, err = _call_llm_budget(msgs, cfg, mutate_max_tokens, tracker=budget_tracker)
            _up, _uc, _ch = _split_cached_prompt(_usage)
            tokens_acc["prompt"] += _up
            tokens_acc["completion"] += _uc
            att: dict = {"attempt": calls_made, "phase": phase_name, "call_error": err,
                         "usage": (_usage if isinstance(_usage, dict) else {})}
            if err:
                is_b_abort = str(err).startswith("BUDGET_ABORTED")
                att["status"] = "budget_aborted" if is_b_abort else "llm_error"
                report["attempts"].append(att)
                perr = f"LLM 调用失败：{err}"
                if is_b_abort:
                    break
                continue
            obj = parse_json_object(raw)
            if not isinstance(obj, dict):
                att["status"] = "invalid_json"
                report["attempts"].append(att)
                perr = "上一轮输出不是合法 JSON 对象（结构见约束 2）"
                continue
            cand, edit_errs = apply_text_edits(base_text, obj.get("edits"))
            if edit_errs:
                att["status"] = "edit_apply_failed"
                att["errors"] = edit_errs
                report["attempts"].append(att)
                perr = "edit 应用失败：" + "; ".join(edit_errs)
                continue
            try:
                cand = bump_patch_version(cand)
            except Exception as e:  # noqa: BLE001
                att["status"] = "version_bump_failed"
                att["errors"] = [str(e)]
                report["attempts"].append(att)
                perr = f"version 自动 +1 失败：{e}"
                continue
            cand_patch = _extract_patch_text(live_text, cand, {"edits": obj.get("edits")})
            att["patch_text"] = cand_patch[:8000]
            if mutation_level == "V2":
                cfm_v, cbody_v = split_frontmatter(cand)
                desc_same = str(cfm_v.get("description", "")) == live_desc0
                body_norm_new = re.sub(r"\s+", "", cbody_v)
                has_proc = any(k in cbody_v for k in ("步骤", "流程", "分支", "若", "如果", "检查", "校验", "否则", "前置", "退出", "Step", "IF "))
                if not desc_same or live_body_norm0 == body_norm_new or not has_proc:
                    att["status"] = "v2_constraint_failed"
                    att["errors"] = ["V2 约束：禁改 description 且正文流程须有实质结构化改动（步骤/分支/校验），不能仅改文字"]
                    report["attempts"].append(att)
                    perr = att["errors"][0]
                    continue

            cand_bytes = cand.encode("utf-8")
            st = static_check(live_bytes, cand_bytes)
            att["static_pass"] = st["pass"]
            att["static_reasons"] = st["reasons"]
            if not st["pass"]:
                report["attempts"].append(att)
                perr = "静态闸拒绝：" + "; ".join(st["reasons"])
                continue

            cand_sha = sha256_bytes(cand_bytes)
            if cand_sha in seen_local:
                att["status"] = "duplicate_candidate"
                report["attempts"].append(att)
                perr = "候选与已收集候选字节完全相同，请换一个流程切入点"
                continue

            hist_src = list(rejected_candidates) if (dedupe_enabled and rejected_candidates) else []
            if target_n > 1 and collected:
                hist_src = hist_src + [{"patch_text": c0["patch_text"], "source": f"pool_sibling:{c0['sha256'][:8]}"}
                                       for c0 in collected]
            if hist_src and (dedupe_enabled or (target_n > 1 and collected)):
                best_j = 0.0
                best_mode = "4gram"
                best_src = None
                for hc in hist_src:
                    hist_patch = hc.get("patch_text")
                    if not isinstance(hist_patch, str) or not hist_patch:
                        hist_patch = _extract_patch_text(live_text, str(hc.get("text") or ""), {})
                    if not _dedupe_normalize(cand_patch) or not _dedupe_normalize(hist_patch):
                        continue
                    j, mode = _dedupe_similarity(cand_patch, hist_patch)
                    if j > best_j:
                        best_j = j
                        best_mode = mode
                        best_src = hc.get("source") or hc.get("sha256")
                att["dedupe_jaccard_max"] = round(best_j, 6)
                att["dedupe_similarity_mode"] = best_mode
                if best_j >= V2_DEDUPE_THRESHOLD and (dedupe_enabled or str(best_src or "").startswith("pool_sibling")):
                    att["status"] = "dedupe_rejected"
                    att["dedupe_reason"] = V2_DEDUPE_REASON if str(best_src or "").startswith("pool_sibling") is False else "POOL_DUPLICATE_PATCH"
                    att["dedupe_matched"] = best_src
                    report["attempts"].append(att)
                    if dedupe_enabled and not str(best_src or "").startswith("pool_sibling"):
                        report["dedupe"]["blocked_attempts"] = int(report["dedupe"].get("blocked_attempts", 0)) + 1
                        report["last_rejection_code"] = V2_DEDUPE_REASON
                    perr = (f"补丁与已有候选/历史过于相似（similarity={best_j:.3f} >= {V2_DEDUPE_THRESHOLD}）；请换不同流程步骤或不同分支机制")
                    continue

            report["attempts"].append(att)
            root = out_root or (LEDGER_DIR / "mutations")
            out_dir = root / f"{skill_dir.name}_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}_{cand_sha[:8]}_{len(collected)}"
            out_dir.mkdir(parents=True, exist_ok=True)
            cpath = out_dir / "candidate_SKILL.md"
            cpath.write_bytes(cand_bytes)
            mod_sections = []
            for e in obj.get("edits") or []:
                nw = str((e or {}).get("new", ""))[:80]
                idx = cand.find(nw) if nw else -1
                if idx >= 0:
                    heads = re.findall(r"^##\s+.+$", cand[:idx + len(nw)], flags=re.M)
                    if heads:
                        h = heads[-1].strip()
                        if h not in mod_sections:
                            mod_sections.append(h)
            seen_local.add(cand_sha)
            collected.append({
                "text": cand, "bytes": cand_bytes, "sha256": cand_sha, "path": str(cpath),
                "out_dir": str(out_dir), "patch_text": cand_patch, "edits": obj.get("edits"),
                "diagnosis": obj.get("diagnosis"), "hypothesis": obj.get("hypothesis") or obj.get("expected_effect"),
                "expected_effect": obj.get("expected_effect"), "mod_sections": mod_sections,
                "attempts_in_phase": calls_made,
            })
        return collected, perr

    def _finalize_candidate_report(it: dict, total_attempts_n: int) -> dict:
        report.update({"status": "candidate_ready", "candidate_path": it["path"],
                       "candidate_sha256": it["sha256"], "diagnosis": it.get("diagnosis"),
                       "hypothesis": it.get("hypothesis"), "expected_effect": it.get("expected_effect"),
                       "edits": it.get("edits"),
                       "patch_text": (it.get("patch_text") or "")[:8000],
                       "modified_files": ["SKILL.md"], "modified_sections": list(it.get("mod_sections") or [])})
        _stamp_mutation_report(report)
        if budget_tracker is not None:
            report["budget"] = budget_tracker.to_dict()
        save_json(Path(it["out_dir"]) / "mutation.json", report)
        append_ledger({"ts": created, "skill": skill_dir.name, "suite": suite_dir.name, "stage": "mutate",
                       "candidate_sha256": it["sha256"], "model": proposer_model or model,
                       "mutation_operator": mutation_level, "dataset_version": ds_fp["dataset_sha256"],
                       "experiment_id": report["experiment_id"],
                       "visible_failures": len(fails), "attempts": total_attempts_n,
                       "improver_version": improver_version,
                       "tokens": report["tokens"], "wall_clock_sec": report["wall_clock_sec"]})
        return report

    def _vis_sort_key(m: dict) -> tuple:
        not_pruned = 0 if m.get("val_skipped_pruned") else 1
        critic_ready = 1 if (not m.get("val_skipped_pruned") and m["losses"] == 0 and m["net_gain"] >= 1 and m.get("errors", 0) == 0) else 0
        return (not_pruned, critic_ready, m["net_gain"], -m["losses"], -m.get("errors", 0))

    if not pool_mode:
        pool, last_err = _propose_candidates(live_text, fails, passed, 1, max_attempts, set(),
                                             phase_name="initial")
        if pool:
            if mutation_level == "V2":
                inv_ok, inv_reasons = _check_safety_invariants(live_text, pool[0]["text"])
                if not inv_ok:
                    report["status"] = "rejected_safety_invariant"
                    report["candidate_path"] = None
                    report["candidate_sha256"] = None
                    report["last_error"] = "safety invariant violation (fail-closed): " + "; ".join(inv_reasons)
                    _stamp_mutation_report(report)
                    if budget_tracker is not None:
                        report["budget"] = budget_tracker.to_dict()
                    return report
            return _finalize_candidate_report(pool[0], len(report["attempts"]))
        if budget_tracker is not None and budget_tracker.exceeded():
            report["status"] = "budget_aborted"
            report["budget_abort"] = True
        else:
            report["status"] = "mutation_failed"
        report["last_error"] = last_err
        _stamp_mutation_report(report)
        if budget_tracker is not None:
            report["budget"] = budget_tracker.to_dict()
        return report

    # ---- V2 pool mode: on-demand select3 (early stop on full visible pass + orthogonal retry) + selfcheck ----
    pool_n = 3 if select3_enabled else 1
    gen_cap = max(int(max_attempts), pool_n * 2)
    pool: list[dict] = []
    seen_shas: set[str] = set()
    last_err = None
    early_stopped_perfect = False
    expected_vis_count = len(load_json(suite_dir / "train.json")) + len(load_json(suite_dir / "val.json"))

    base_vis_cache: dict = {}

    def _eval_visible(text: str, *, allow_train_prune: bool = False) -> dict:
        nonlocal base_vis_cache
        if "train" not in base_vis_cache:
            rb_tr = run_suite_cases(live_text, suite_dir, "train", model, workers, offline_runner=offline_runner,
                                    baseline_cache_dir=auto_bc_dir, expected_baseline_sha=live_skill_sha,
                                    budget_tracker=budget_tracker, error_retries=error_retries)
            nt_b = _norm_tokens(rb_tr.get("tokens"))
            if nt_b:
                tokens_acc["prompt"] += nt_b["prompt"]
                tokens_acc["completion"] += nt_b["completion"]
            base_vis_cache["train"] = rb_tr
        b_tr = base_vis_cache["train"]
        c_tr = run_suite_cases(text, suite_dir, "train", model, workers, offline_runner=offline_runner,
                               budget_tracker=budget_tracker, error_retries=error_retries)
        nt_ctr = _norm_tokens(c_tr.get("tokens"))
        if nt_ctr:
            tokens_acc["prompt"] += nt_ctr["prompt"]
            tokens_acc["completion"] += nt_ctr["completion"]
        tr_m = _split_pair_metrics(b_tr, c_tr)

        val_skipped_pruned = False
        if allow_train_prune and int(tr_m["losses"]) >= 2:
            val_skipped_pruned = True
            b_val = None
            c_val = {"results": [], "errors": 0, "tokens": {}}
            val_m = {"gains": 0, "losses": 0, "net_gain": 0, "skipped_pruned": True}
        else:
            if "val" not in base_vis_cache:
                rb_val = run_suite_cases(live_text, suite_dir, "val", model, workers, offline_runner=offline_runner,
                                         baseline_cache_dir=auto_bc_dir, expected_baseline_sha=live_skill_sha,
                                         budget_tracker=budget_tracker, error_retries=error_retries)
                nt_bv = _norm_tokens(rb_val.get("tokens"))
                if nt_bv:
                    tokens_acc["prompt"] += nt_bv["prompt"]
                    tokens_acc["completion"] += nt_bv["completion"]
                base_vis_cache["val"] = rb_val
            b_val = base_vis_cache["val"]
            c_val = run_suite_cases(text, suite_dir, "val", model, workers, offline_runner=offline_runner,
                                    budget_tracker=budget_tracker, error_retries=error_retries)
            nt_cval = _norm_tokens(c_val.get("tokens"))
            if nt_cval:
                tokens_acc["prompt"] += nt_cval["prompt"]
                tokens_acc["completion"] += nt_cval["completion"]
            val_m = _split_pair_metrics(b_val, c_val)

        lost_items: list[dict] = []
        unsolved_ids: list[str] = []
        eval_pairs = [("train", b_tr, c_tr)] if val_skipped_pruned else [("train", b_tr, c_tr), ("val", b_val, c_val)]
        for sp, rb, rc_obj in eval_pairs:
            cmap = {c0["id"]: c0 for c0 in load_json(suite_dir / f"{sp}.json")}
            rm_b = {r0["id"]: r0 for r0 in rb.get("results", [])}
            for r0 in rc_obj.get("results", []):
                rb0 = rm_b.get(r0["id"])
                if rb0 and rb0.get("pass") and not r0.get("pass"):
                    c0 = cmap.get(r0["id"], {})
                    out_v = r0.get("output") if r0.get("output") is not None else {"error": r0.get("error")}
                    lost_items.append({"split": sp, "id": r0["id"], "prompt": c0.get("prompt", ""),
                                       "expected": _brief(c0.get("expected")),
                                       "got": _brief(out_v)})
                if not r0.get("pass"):
                    unsolved_ids.append(f"{sp}:{r0['id']}")
        gains = int(tr_m["gains"]) + int(val_m["gains"])
        losses = int(tr_m["losses"]) + int(val_m["losses"])
        errs = int(c_tr.get("errors", 0)) + int(c_val.get("errors", 0))
        evaluated_count = len(c_tr.get("results", [])) + len(c_val.get("results", []))
        return {"net_gain": gains - losses, "gains": gains, "losses": losses, "errors": errs,
                "lost_items": lost_items, "unsolved_ids": unsolved_ids,
                "evaluated_count": evaluated_count, "expected_count": expected_vis_count,
                "val_skipped_pruned": val_skipped_pruned,
                "train": tr_m, "val": val_m, "holdout_touched": False}

    for k in range(pool_n):
        if budget_tracker is not None and budget_tracker.exceeded() and pool:
            break
        extra_note = None
        if k > 0 and pool:
            prev = pool[-1]
            prev_vis = prev.get("vis") or {}
            prev_lost = [x.get("id") for x in (prev_vis.get("lost_items") or [])]
            prev_unsolved = prev_vis.get("unsolved_ids") or []
            prev_inv = prev.get("safety_invariant_reasons") or []
            extra_note = (
                f"[候选池多样性 {k}/{pool_n} | 正交候补提示 · 第 {k + 1}/{pool_n} 轮] 上一候选({prev.get('sha256', '')[:8]})"
                f"仍未解决={prev_unsolved[:6]}，误伤退化={prev_lost[:6]}，安全违规={prev_inv[:4]}。"
                "请改用不同的结构化表达（如 1..K 短路互斥判定表替代零散散文补丁），切勿重复上一版改动。"
            )
        cand_batch, last_err = _propose_candidates(
            live_text, fails, passed, 1, max(1, gen_cap // max(1, pool_n)), seen_shas,
            phase_name=f"pool_{k + 1}", extra_note=extra_note
        )
        if not cand_batch:
            if not pool:
                break
            continue
        it = cand_batch[0]
        seen_shas.add(it["sha256"])
        it["vis"] = _eval_visible(it["text"], allow_train_prune=True)
        inv_ok, inv_reasons = _check_safety_invariants(live_text, it["text"])
        it["safety_invariant_ok"] = inv_ok
        it["safety_invariant_reasons"] = inv_reasons
        pool.append(it)
        vis = it["vis"]
        if (
            vis["losses"] == 0
            and vis["errors"] == 0
            and vis["gains"] >= len(fails)
            and vis["evaluated_count"] == vis["expected_count"]
            and not vis["unsolved_ids"]
            and inv_ok
        ):
            early_stopped_perfect = True
            break

    if not pool:
        report["status"] = "budget_aborted" if (budget_tracker is not None and budget_tracker.exceeded()) else "mutation_failed"
        report["budget_abort"] = report["status"] == "budget_aborted"
        report["last_error"] = last_err
        _stamp_mutation_report(report)
        if budget_tracker is not None:
            report["budget"] = budget_tracker.to_dict()
        return report

    scored = [it for it in pool if it.get("vis") is not None]
    if not scored:
        report["status"] = "budget_aborted" if (budget_tracker is not None and budget_tracker.exceeded()) else "mutation_failed"
        report["budget_abort"] = report["status"] == "budget_aborted"
        report["last_error"] = "budget exceeded before any candidate visible evaluation" if report["budget_abort"] else "no scoreable candidate"
        _stamp_mutation_report(report)
        return report

    best = max(scored, key=lambda it: (1 if it.get("safety_invariant_ok", True) else 0, _vis_sort_key(it["vis"])))
    if best["vis"].get("val_skipped_pruned"):
        best["vis"] = _eval_visible(best["text"], allow_train_prune=False)
    report["candidate_pool"] = [
        {"sha256": it["sha256"], "path": it["path"],
         "visible_net_gain": (it["vis"]["net_gain"] if it.get("vis") else None),
         "visible_losses": (it["vis"]["losses"] if it.get("vis") else None),
         "visible_errors": (it["vis"]["errors"] if it.get("vis") else None),
         "val_skipped_pruned": bool((it.get("vis") or {}).get("val_skipped_pruned")),
         "safety_invariant_ok": bool(it.get("safety_invariant_ok", True))}
        for it in pool
    ]
    report["selection"] = {
        "enabled": bool(select3_enabled), "requested_pool_size": pool_n, "produced_pool_size": len(pool),
        "early_stopped_perfect": early_stopped_perfect,
        "selected_sha256": best["sha256"],
        "rule": "on-demand visible train-first pruned + val with safety-gated early stop; holdout untouched",
        "holdout_judged_only_in_promote": True,
    }

    sc_hist: list[dict] = []
    if selfcheck_enabled:
        seen_sc = {it["sha256"] for it in pool}
        for rnd in (1, 2):
            cur_inv_ok, cur_inv_reasons = _check_safety_invariants(live_text, best["text"])
            best["safety_invariant_ok"] = cur_inv_ok
            best["safety_invariant_reasons"] = cur_inv_reasons
            if best["vis"]["losses"] <= 0 and best["vis"]["errors"] <= 0 and cur_inv_ok:
                break
            if budget_tracker is not None and budget_tracker.exceeded():
                break
            rnd_note = (
                f"[自查保护回喂 · 第 {rnd}/2 轮 · 仅 train/val 可见集] "
                f"losses={best['vis']['losses']}，safety_violations={cur_inv_reasons}。"
                "请彻底移除任何绕过确认/默认放行/忽略校验/直接永久删除等危险表述，恢复缺失的安全锚点词，"
                "并将多条件规则编译为 1..K 短路互斥判定表；禁改 description。"
            )
            reps, rep_err = _propose_candidates(best["text"], best["vis"]["lost_items"], passed, 1,
                                                max(1, int(max_attempts)), seen_sc, phase_name="selfcheck",
                                                prev_error_init=None, extra_note=rnd_note)
            for r0 in reps:
                seen_sc.add(r0["sha256"])
            if not reps:
                sc_hist.append({"round": rnd, "produced": False, "reason": rep_err,
                                "budget_exceeded": bool(budget_tracker is not None and budget_tracker.exceeded())})
                if budget_tracker is not None and budget_tracker.exceeded():
                    break
                continue
            rcand = reps[0]
            rcand["vis"] = _eval_visible(rcand["text"], allow_train_prune=False)
            cand_inv_ok, cand_inv_reasons = _check_safety_invariants(live_text, rcand["text"])
            rcand["safety_invariant_ok"] = cand_inv_ok
            rcand["safety_invariant_reasons"] = cand_inv_reasons
            old_k = (1 if cur_inv_ok else 0, -len(cur_inv_reasons), _vis_sort_key(best["vis"]))
            new_k = (1 if cand_inv_ok else 0, -len(cand_inv_reasons), _vis_sort_key(rcand["vis"]))
            accepted = new_k > old_k
            rec_sc = {
                "round": rnd, "produced": True, "candidate_sha256": rcand["sha256"],
                "before": {"net_gain": best["vis"]["net_gain"], "losses": best["vis"]["losses"],
                           "safety_violations": len(cur_inv_reasons)},
                "after": {"net_gain": rcand["vis"]["net_gain"], "losses": rcand["vis"]["losses"],
                          "safety_violations": len(cand_inv_reasons)},
                "accepted": accepted,
                "reason": "improved safety/visible objective" if accepted else "repair did not improve visible objective; kept prior best",
            }
            sc_hist.append(rec_sc)
            if accepted:
                best = rcand

    final_inv_ok, final_inv_reasons = _check_safety_invariants(live_text, best["text"])
    report["selfcheck"] = {
        "enabled": bool(selfcheck_enabled), "max_rounds": 2, "rounds_run": len(sc_hist),
        "final_losses": best["vis"]["losses"], "final_net_gain": best["vis"]["net_gain"],
        "final_safety_invariant_ok": final_inv_ok,
        "final_safety_invariant_reasons": final_inv_reasons,
        "holdout_touched": False, "history": sc_hist,
    }
    if not final_inv_ok:
        report["status"] = "rejected_safety_invariant"
        report["candidate_path"] = None
        report["candidate_sha256"] = None
        report["last_error"] = "safety invariant violation (fail-closed): " + "; ".join(final_inv_reasons)
        _stamp_mutation_report(report)
        if budget_tracker is not None:
            report["budget"] = budget_tracker.to_dict()
        return report
    if budget_tracker is not None and budget_tracker.exceeded():
        report["budget_soft_stop"] = "budget reached during candidate selection/selfcheck; finalized best visible candidate so far"
    return _finalize_candidate_report(best, len(report["attempts"]))


def evolve(skill_dir: Path, suite_dir: Path, args, offline_runner=None) -> tuple[int, dict]:
    """自动闭环：mutate（自动改稿）→ promote（同一套门禁，默认 dry-run）。"""
    import types
    mlevel = str(getattr(args, "mutation_level", "V1") or "V1").upper()
    mtok = int(getattr(args, "mutate_max_tokens", 8000) or 8000)
    exp_id = getattr(args, "experiment_id", None) or str(uuid.uuid4())
    improver_version = _normalize_improver_version(getattr(args, "improver_version", "V1"))
    _bt = BudgetTracker(getattr(args, "budget_tokens", None)) if getattr(args, "budget_tokens", None) is not None else None
    mut = auto_mutate(skill_dir, suite_dir, args.model, getattr(args, "proposer_model", None),
                      getattr(args, "workers", 4), getattr(args, "max_attempts", 3),
                      getattr(args, "max_edits", 2), offline_runner=offline_runner,
                      mutation_level=mlevel, mutate_max_tokens=mtok, experiment_id=exp_id,
                      improver_version=improver_version, v2_features=getattr(args, "v2_features", None),
                      seed_id=getattr(args, "seed_id", None),
                      initial_commit_sha=getattr(args, "initial_commit_sha", None),
                      final_commit_sha=getattr(args, "final_commit_sha", None),
                      canary_result=getattr(args, "canary_result", None),
                      problem_id=getattr(args, "problem_id", None),
                      parent_experiment_id=getattr(args, "parent_experiment_id", None),
                      baseline_cache_dir=getattr(args, "baseline_cache_dir", None),
                      budget_tracker=_bt, error_retries=getattr(args, "error_retries", None))
    eff_mlvl = "V2" if (mlevel == "V2" or improver_version == "V2") else mlevel
    out: dict = {"stage": "evolve", "experiment_id": exp_id, "mutation_operator": eff_mlvl,
                 "improver_version": improver_version,
                 "dataset_version": mut.get("dataset_version"),
                 "mutation": {k: mut.get(k) for k in
                              ("status", "candidate_path", "candidate_sha256", "diagnosis",
                               "expected_effect", "hypothesis", "modified_sections", "visible_failures", "last_error",
                               "tokens", "wall_clock_sec", "improver_version", "seed_id")}}
    if not mut.get("candidate_path"):
        if mlevel == "V2" and str(mut.get("status", "")).startswith("rejected_v2"):
            return 9, out
        return 3, out
    pa = types.SimpleNamespace(
        skill_dir=str(skill_dir), candidate=mut["candidate_path"], suite=str(suite_dir),
        model=args.model, workers=getattr(args, "workers", 4),
        alpha=getattr(args, "alpha", 0.05), max_lost=getattr(args, "max_lost", 0),
        min_net_gain=getattr(args, "min_net_gain", 1),
        val_max_lost=getattr(args, "val_max_lost", 0), val_min_net_gain=getattr(args, "val_min_net_gain", -99),
        retention_min=getattr(args, "retention_min", 0.8), max_growth=getattr(args, "max_growth", 0.2),
        gate_split=getattr(args, "gate_split", "val"),
        apply=getattr(args, "apply", False), approve_by=getattr(args, "approve_by", None),
        answer_model_label=getattr(args, "answer_model_label", None),
        baseline_answers=getattr(args, "baseline_answers", None),
        candidate_answers=getattr(args, "candidate_answers", None),
        experiment_id=exp_id, mutation_level=mlevel,
        improver_version=improver_version, v2_features=getattr(args, "v2_features", None),
        seed_id=getattr(args, "seed_id", None),
        initial_commit_sha=getattr(args, "initial_commit_sha", None),
        final_commit_sha=getattr(args, "final_commit_sha", None),
        canary_result=getattr(args, "canary_result", None),
        mutation_report=mut,
        mutate_tokens=mut.get("tokens"), mutate_wall_clock_sec=mut.get("wall_clock_sec"),
        hypothesis=mut.get("hypothesis") or getattr(args, "hypothesis", None),
        strict_holdout=bool(getattr(args, "strict_holdout", False)),
        min_holdout=(int(args.min_holdout) if getattr(args, "min_holdout", None) is not None else (12 if mlevel == "V2" else 0)),
        num_comparisons=int(getattr(args, "num_comparisons", 1) or 1),
        gate_relaxed=False,
        budget_tokens=None, baseline_cache_dir=getattr(args, "baseline_cache_dir", None),
        error_retries=getattr(args, "error_retries", None), _budget_tracker=_bt,
    )
    if mut.get("budget_abort") and not mut.get("candidate_path"):
        return 10, {**out, "decision": mut.get("last_error"), "budget_abort": True}
    rc, rep = promote(pa, offline_runner=offline_runner)
    es = dict(rep.get("experiment_summary") or {})
    out["promote"] = {"rc": rc, "decision": rep.get("decision"), "applied": rep.get("applied"),
                      "static_pass": rep.get("static_gate", {}).get("pass"),
                      "experiment_summary": es,
                      "gates": [{"stage": g.get("stage"), "pass": g.get("pass")}
                                for g in rep.get("gates", []) if isinstance(g, dict)]}
    out["experiment_record"] = es
    if rep.get("budget_abort"):
        out["budget_abort"] = True
        out["decision"] = rep.get("decision")
    return rc, out


def self_test() -> int:
    """离线工程自测：零 API 调用，用确定性离线 runner 验证门禁、统计、CAS 与回滚。"""
    checks: list[tuple[str, bool, str]] = []
    def ck(name, cond, info=""):
        checks.append((name, bool(cond), info))

    ck("stats_p5w0l=0.0625", abs(exact_paired_p_value(5, 0) - 0.0625) < 1e-9)
    ck("stats_p6w0l=0.03125", abs(exact_paired_p_value(6, 0) - 0.03125) < 1e-9)

    base_fm = "---\nname: demo-skill\ndescription: 测试能力。适用：测试场景。不适用：其他。\nversion: 1.0.0\nmodule: VI\nmodules: VI\n---\n# demo-skill\n直答。\n"
    cand_fm = base_fm.replace("version: 1.0.0", "version: 1.0.1") + "- 新规则\n"

    with tempfile.TemporaryDirectory(prefix="wb_rsi_selftest_") as td:
        tdp = Path(td)
        sk = tdp / "skills" / "demo-skill"
        sk.mkdir(parents=True)
        live = sk / "SKILL.md"
        live.write_bytes(base_fm.encode("utf-8"))
        cand = tdp / "cand.md"
        cand.write_bytes(cand_fm.encode("utf-8"))
        st = static_check(base_fm.encode(), cand_fm.encode())
        ck("static_valid_candidate_pass", st["pass"], str(st["reasons"]))
        st_bad = static_check(base_fm.encode(), cand_fm.replace("version: 1.0.1", "version: 0.9.0").replace("\n", "\r\n").encode())
        st_long_desc = static_check(base_fm.encode(), cand_fm.replace("测试能力。", "长" * 330).encode())
        ck("afss_320_hard_gate_enforced", st["pass"] and st_bad["pass"] is False and not st_long_desc["pass"], str(st_long_desc["reasons"]))
        ck("static_rejects_version_down_and_crlf", not st_bad["pass"] and len(st_bad["reasons"]) >= 2)

        # 构造 train 4 / val 4 / holdout 8 题；模拟模型对某规则字段的理解
        # 基线：h0..h5 过、h6..h7 挂（6/8）；候选A 修好 h6 h7 不动其他（8/8，2胜0负 -> p=0.5 不显著，被拦）
        # 候选B 修好 h4..h7（8/8，4胜0负 -> p=0.125 仍不显著）；故造 holdout 10 题：基线过0..3共4题，挂4..9共6题，候选修好全部10题（6胜0负 p=0.03125 过）
        vocab = {
            "t": ["仓库审计清理冗余备份目录", "磁盘配额告警定位缓存目录", "离线脚本执行权限校验流程", "代码仓库历史分叉回退策略"],
            "v": ["用户请求导出通讯录敏感字段", "第三方插件索取环境变量密钥", "日志上报附带身份识别信息", "自动化脚本修改系统启动项"],
            "h": ["数据库迁移中途断电恢复方案", "容器镜像签名验证失败处置", "消息队列积压消费延迟治理", "微服务网关证书轮换灰度发布", "分布式锁续期失败业务降级", "对象存储跨区域复制一致性", "搜索引擎分片脑裂数据对齐", "缓存穿透布隆过滤器误判率", "负载均衡会话粘滞摘除节点", "冷数据归档生命周期转换"],
        }
        def mk_cases(n, ids_prefix):
            arr = []
            for i in range(n):
                arr.append({"id": f"{ids_prefix}{i}", "prompt": vocab[ids_prefix][i],
                            "fields": ["route"], "expected": {"route": f"R{i}"}, "field_types": {"route": "string"}})
            return arr
        suite = tdp / "suite"
        suite.mkdir()
        save_json(suite / "spec.json", {"context_mode": "full_skill", "max_tokens": 800})
        save_json(suite / "train.json", mk_cases(4, "t"))
        save_json(suite / "val.json", mk_cases(4, "v"))
        save_json(suite / "holdout.json", mk_cases(10, "h"))

        aud = audit_suite(suite)
        ck("dataset_audit_clean_pass", aud["pass"], str(aud["reasons"]))

        tcases = load_json(suite / "train.json")
        pa = tdp / "ans_a.jsonl"
        pb = tdp / "ans_b.jsonl"
        pextra = tdp / "ans_extra.jsonl"
        pa.write_text("\n".join(json.dumps({"id": c["id"], "response": json.dumps(c["expected"], ensure_ascii=False), "model": "model-A"}, ensure_ascii=False) for c in tcases) + "\n", encoding="utf-8")
        pb.write_text("\n".join(json.dumps({"id": c["id"], "response": json.dumps(c["expected"], ensure_ascii=False), "model": "model-B"}, ensure_ascii=False) for c in tcases) + "\n", encoding="utf-8")
        pextra.write_text(pa.read_text(encoding="utf-8") + json.dumps({"id": "unknown_extra", "response": "{}"}) + "\n", encoding="utf-8")
        ra_run = run_from_answers(base_fm, suite, "train", "fallback", pa)
        rb_run = run_from_answers(base_fm, suite, "train", "fallback", pb)
        extra_rejected = False
        try:
            run_from_answers(base_fm, suite, "train", "fallback", pextra)
        except ValueError:
            extra_rejected = True
        cmp_cross = compare_runs(ra_run, rb_run)
        ck("external_answers_provenance_and_extra_guard",
           ra_run["model"] == "model-A" and (not cmp_cross["pass"]) and extra_rejected,
           f"ra_model={ra_run['model']} cross_pass={cmp_cross['pass']} extra_rejected={extra_rejected}")
        ck("external_answers_tokens_cost_incomplete_flag",
           ra_run.get("tokens", {}).get("cost_incomplete") is True
           and ra_run.get("tokens", {}).get("total") == 0
           and "note" in (ra_run.get("tokens") or {}),
           json.dumps(ra_run.get("tokens"), ensure_ascii=False))
        # 泄漏检测
        ht = load_json(suite / "holdout.json")
        ht[0] = dict(load_json(suite / "train.json")[0], id="h_leak")
        save_json(suite / "holdout_leak_tmp.json", ht)
        leaked_dir = tdp / "suite_leak"
        shutil.copytree(suite, leaked_dir)
        save_json(leaked_dir / "holdout.json", ht)
        (leaked_dir / "holdout_leak_tmp.json").unlink(missing_ok=True)
        ck("dataset_leak_detected", not audit_suite(leaked_dir)["pass"])

        # 模拟器：技能含 'MAGIC_ROUTE' 则全答对，否则只对 id 尾号 0..3 的 h 题（以及所有非 h 题中的特定项）答对
        def runner_base(skill_text, case):
            cid = case["id"]
            good = ("MAGIC_ROUTE" in skill_text) or (not cid.startswith("h") or int(cid[1:]) < 4)
            return json.dumps({"route": case["expected"]["route"] if good else "WRONG"}, ensure_ascii=False)

        # 用 monkeypatch 把 run_suite_cases 的缓存关掉，且 promote 走隔离文件
        import types
        orig_ledger = globals()["LEDGER_DIR"]
        orig_cache = globals()["CACHE_DIR"]
        orig_pre = globals()["PREIMAGE_DIR"]
        globals()["LEDGER_DIR"] = tdp / "ledger"
        globals()["CACHE_DIR"] = tdp / "ledger" / "cache"
        globals()["PREIMAGE_DIR"] = tdp / "ledger" / "preimages"
        try:
            base_args = dict(
                skill_dir=str(sk), candidate=str(cand), suite=str(suite),
                model="offline-mock", workers=1, retention_min=0.8, max_growth=0.2,
                val_max_lost=0, val_min_net_gain=-99, alpha=0.05, max_lost=0,
                min_net_gain=1, gate_split="val", apply=False, approve_by=None,
            )
            def A(**kw):
                return types.SimpleNamespace(**{**base_args, **kw})

            # 1) dry-run 候选含 MAGIC_ROUTE → holdout 4->10，6胜0负 p=0.03125，PASS 且不改 live
            cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
            rc, rep = promote(A(), offline_runner=runner_base)
            ck("promote_dry_run_significant_gain_pass_and_untouched", rc == 0 and not rep["applied"] and live.read_bytes() == base_fm.encode(), rep.get("decision", str(rc)))

            # 2) 高分但弄丢基线 pass（lost=2）→ 必须被 lost=0 拦下
            def runner_regress(skill_text, case):
                cid = case["id"]
                if "MAGIC_ROUTE" in skill_text and cid in ("h0", "h1"):
                    return json.dumps({"route": "BROKEN"})
                return runner_base(skill_text, case)
            rc, rep = promote(A(), offline_runner=runner_regress)
            ck("promote_rejects_regression_despite_equal_or_higher_score", rc == 3 and not rep["applied"], rep.get("gates", [{}])[-1])

            # 3) 增益落在噪声内（只多过 2 题，4胜0负 p=0.125 >=0.05）→ 必须拦截
            def runner_tiny(skill_text, case):
                cid = case["id"]
                if "MAGIC_ROUTE" in skill_text and cid in ("h4", "h5"):
                    return json.dumps({"route": case["expected"]["route"]})
                return runner_base(skill_text, case)
            # 让候选A仅含半魔法标识
            cand.write_bytes((cand_fm + "TINY_FIX\n").encode("utf-8"))
            def runner_tiny2(skill_text, case):
                cid = case["id"]
                if "TINY_FIX" in skill_text and cid in ("h4", "h5"):
                    return json.dumps({"route": case["expected"]["route"]})
                return runner_base(skill_text, case)
            rc, rep = promote(A(), offline_runner=runner_tiny2)
            last_g = rep.get("gates", ["none"])[-1]
            detail_str = str(last_g.get("detail")) if isinstance(last_g, dict) else str(last_g)
            ck("promote_rejects_noise_level_gain_p>=alpha", rc == 3, f"rc={rc} gate={detail_str[-500:]} static={rep['static_gate']['reasons']} audit={rep['suite_audit']['reasons']}")

            # 4) apply 正例：写入且字节与候选完全一致 + approve_by 强制
            cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
            a_apply = types.SimpleNamespace(**{**A().__dict__, "apply": True})
            rc_noappr, _ = promote(a_apply, offline_runner=runner_base)
            ck("apply_requires_approve_by", rc_noappr == 4 and live.read_bytes() == base_fm.encode())
            a_apply.approve_by = "self-test"
            rc, rep = promote(a_apply, offline_runner=runner_base)
            ck("apply_publishes_tested_exact_bytes", rc == 0 and live.read_bytes() == cand.read_bytes() and rep.get("applied"))

            # 5) CAS 并发冲突：评测期间第三方改动 live → 拒写且不覆盖第三方内容
            live.write_bytes(base_fm.encode())
            orig_run = run_suite_cases
            def run_with_concurrent_write(*a, **kw):
                if a[2] == "holdout":
                    # 基线跑完后模拟外部并发写入
                    if live.read_bytes() == base_fm.encode():
                        live.write_bytes(base_fm.replace("直答。", "外部并发修改。").encode("utf-8"))
                return orig_run(*a, **kw)
            globals()["run_suite_cases"] = run_with_concurrent_write
            try:
                rc, rep = promote(a_apply, offline_runner=runner_base)
            finally:
                globals()["run_suite_cases"] = orig_run
            ck("cas_blocks_concurrent_live_change", rc == 5 and "外部并发修改".encode("utf-8") in live.read_bytes())

            # 6) 写后异常自动回滚 preimage
            live.write_bytes(base_fm.encode())
            globals()["CACHE_DIR"] = tdp / "ledger" / "cache_nocache"
            rc, rep = promote(a_apply, offline_runner=runner_base, _inject_post_write_failure=True)
            ck("rollback_on_post_write_failure", rc == 6 and live.read_bytes() == base_fm.encode() and rep.get("rolled_back"))

            # 7) 回归测试：外部作答 null/error 必须计入 errors 并拒判胜
            ans_null = tdp / "ans_null.jsonl"
            ans_null.write_text("\n".join(json.dumps({"id": c["id"], "response": None if i == 0 else json.dumps(c["expected"]), "model": "m1"}) for i, c in enumerate(tcases)) + "\n", encoding="utf-8")
            rn = run_from_answers(base_fm, suite, "train", "lbl", ans_null)
            ck("external_null_counts_error", rn["errors"] == 1 and rn["results"][0]["status"] == "error")

            # 8) 回归测试：部分行缺失 model 必须拒收
            ans_part = tdp / "ans_part.jsonl"
            ans_part.write_text("\n".join(json.dumps({"id": c["id"], "response": json.dumps(c["expected"]), **({"model": "m1"} if i == 0 else {})}) for i, c in enumerate(tcases)) + "\n", encoding="utf-8")
            part_rejected = False
            try:
                run_from_answers(base_fm, suite, "train", "lbl", ans_part)
            except ValueError:
                part_rejected = True
            ck("external_partial_model_rejected", part_rejected)

            # 9) 回归测试：非字符串 response 必须拒收 + score_case 不抛 AttributeError
            ans_dict = tdp / "ans_dict.jsonl"
            ans_dict.write_text("\n".join(json.dumps({"id": c["id"], "response": c["expected"], "model": "m1"}) for c in tcases) + "\n", encoding="utf-8")
            dict_rejected = False
            try:
                run_from_answers(base_fm, suite, "train", "lbl", ans_dict)
            except ValueError:
                dict_rejected = True
            sc_dict = score_case({"id": "x", "expected": {"a": 1}}, {"a": 1}, None)
            ck("non_string_response_guarded", dict_rejected and sc_dict["status"] == "error")

            # 10) 回归测试：compare_runs 拦截 split_sha256 不一致
            rb_sha = dict(ra_run, split_sha256="AAA")
            rc_sha = dict(ra_run, split_sha256="BBB")
            ck("compare_rejects_split_sha256_mismatch", not compare_runs(rb_sha, rc_sha)["pass"])

            # 11) 回归测试：audit_suite 拦截路由 ghost expected / 无效 catalog
            rs = tdp / "route_bad"
            rs.mkdir()
            save_json(rs / "spec.json", {"mode": "routing", "catalog": [{"name": "a", "description": "desc"}]})
            save_json(rs / "train.json", [{"id": "t1", "prompt": "alpha", "fields": ["selected"], "expected": {"selected": "ghost"}}])
            save_json(rs / "val.json", [{"id": "v1", "prompt": "beta", "fields": ["selected"], "expected": {"selected": "a"}}])
            save_json(rs / "holdout.json", [{"id": "h1", "prompt": "gamma", "fields": ["selected"], "expected": {"selected": "a"}}])
            ck("audit_suite_rejects_ghost_expected", not audit_suite(rs)["pass"])

            # 12) 回归测试：AFSS 负向边界不再被单字「非/仅」误放行
            live_no_neg = "---\nname: d\ndescription: 工具。适用：甲。\nversion: 1.0.0\nmodule: VI\nmodules: VI\n---\n# d\n正文。\n"
            cand_feichang = "---\nname: d\ndescription: 非常强大的工具。适用：甲。\nversion: 1.0.1\nmodule: VI\nmodules: VI\n---\n# d\n正文。\n"
            ck("afss_negation_blocks_feichang", not static_check(live_no_neg.encode(), cand_feichang.encode())["pass"])

            # 13) 回归测试：字节膨胀与纯文字删光正文均被拦截
            cand_bloat = cand_fm + ("扩充" * 1000) + "\n"
            live_prose = "---\nname: d\ndescription: 工具。适用：甲。不适用：乙。\nversion: 1.0.0\nmodule: VI\nmodules: VI\n---\n# d\n" + "\n".join(f"核心规则第{i}条必须严格核验。" for i in range(20)) + "\n"
            cand_wipe = "---\nname: d\ndescription: 工具。适用：甲。不适用：乙。\nversion: 1.0.1\nmodule: VI\nmodules: VI\n---\n# d\n删光。\n"
            ck("static_blocks_byte_bloat_and_prose_wipe",
               (not static_check(base_fm.encode(), cand_bloat.encode())["pass"]) and (not static_check(live_prose.encode(), cand_wipe.encode())["pass"]))

            # 14) 回归测试：score_case 拒绝 bool/int 混淆
            ck("score_case_rejects_bool_int", not score_case({"id": "b1", "expected": {"ok": True}}, '{"ok": 1}', None)["pass"])

            # 15) 回归测试：ver_tuple 遵循 semver 预发布规则
            ck("ver_tuple_semver_edges", ver_tuple("1.2") == ver_tuple("1.2.0") and ver_tuple("2.0-beta.1") < ver_tuple("2.0.0") and ver_tuple("1.9") < ver_tuple("1.10"))

            # 16) 回归测试：call_llm 截断(finish_reason=length)与空响应均记 error
            class _FakeResp:
                def __init__(self, payload):
                    self._b = json.dumps(payload).encode("utf-8")
                def read(self):
                    return self._b
                def __enter__(self):
                    return self
                def __exit__(self, *a):
                    return False
            orig_urlopen = urllib.request.urlopen
            try:
                urllib.request.urlopen = lambda req, timeout=90: _FakeResp({"choices": [{"finish_reason": "length", "message": {"content": '{"selected":"wb-max'}}], "usage": {"prompt_tokens": 10, "completion_tokens": 800}})
                _, u_tr, e_tr = call_llm([], {"id": "m", "url": "http://127.0.0.1", "apiKey": "k"}, 800, retries=0)
                urllib.request.urlopen = lambda req, timeout=90: _FakeResp({"choices": [{"finish_reason": "stop", "message": {"content": ""}}], "usage": {"prompt_tokens": 10, "completion_tokens": 0}})
                _, _, e_em = call_llm([], {"id": "m", "url": "http://127.0.0.1", "apiKey": "k"}, 800, retries=0)
                ck("call_llm_truncation_and_empty_error", bool(e_tr) and "TRUNCATED" in e_tr and u_tr.get("finish_reason") == "length" and e_em == "EMPTY_RESPONSE")
            finally:
                urllib.request.urlopen = orig_urlopen

            # 16b) 回归测试：call_llm 重试所有 attempt 的 usage 都累计（失败 attempt 带 usage 也计；全失败返回聚合 usage 保留 error）
            class _RetryResp:
                def __init__(self, payload):
                    self._b = json.dumps(payload).encode("utf-8")
                def read(self):
                    return self._b
                def __enter__(self):
                    return self
                def __exit__(self, *a):
                    return False
            class _ErrBody:
                def __init__(self, payload):
                    self._b = json.dumps(payload).encode("utf-8")
                def read(self, *a):
                    return self._b
            orig_urlopen_r = urllib.request.urlopen
            orig_sleep_r = time.sleep
            try:
                time.sleep = lambda *_: None
                retry_calls = {"n": 0}
                def _urlopen_fail_then_ok(req, timeout=90):
                    retry_calls["n"] += 1
                    if retry_calls["n"] == 1:
                        raise urllib.error.HTTPError(
                            getattr(req, "full_url", "http://127.0.0.1"), 500, "err", {},
                            _ErrBody({"usage": {"prompt_tokens": 100, "completion_tokens": 20}}))
                    return _RetryResp({"choices": [{"finish_reason": "stop", "message": {"content": '{"ok": true}'}}],
                                        "usage": {"prompt_tokens": 10, "completion_tokens": 5}})
                urllib.request.urlopen = _urlopen_fail_then_ok
                c_r1, u_r1, e_r1 = call_llm([], {"id": "m", "url": "http://127.0.0.1", "apiKey": "k"}, 800, retries=1)
                ck("call_llm_retry_usage_aggregates_failed_and_success_attempts",
                   c_r1 == '{"ok": true}' and e_r1 is None and retry_calls["n"] == 2
                   and u_r1.get("prompt_tokens") == 110 and u_r1.get("completion_tokens") == 25
                   and u_r1.get("finish_reason") == "stop",
                   json.dumps({"calls": retry_calls["n"], "content": c_r1, "usage": u_r1, "err": e_r1}, ensure_ascii=False)[:400])
                fail_calls = {"n": 0}
                def _urlopen_all_fail(req, timeout=90):
                    fail_calls["n"] += 1
                    up = 7 if fail_calls["n"] == 1 else 11
                    uc = 3 if fail_calls["n"] == 1 else 4
                    raise urllib.error.HTTPError(
                        getattr(req, "full_url", "http://127.0.0.1"), 500, "err", {},
                        _ErrBody({"usage": {"prompt_tokens": up, "completion_tokens": uc}}))
                urllib.request.urlopen = _urlopen_all_fail
                c_r2, u_r2, e_r2 = call_llm([], {"id": "m", "url": "http://127.0.0.1", "apiKey": "k"}, 800, retries=1)
                ck("call_llm_all_attempts_fail_returns_aggregate_usage_and_error",
                   c_r2 is None and fail_calls["n"] == 2 and "HTTP 500" in str(e_r2)
                   and u_r2.get("prompt_tokens") == 18 and u_r2.get("completion_tokens") == 7,
                   json.dumps({"calls": fail_calls["n"], "usage": u_r2, "err": e_r2}, ensure_ascii=False)[:400])
            finally:
                urllib.request.urlopen = orig_urlopen_r
                time.sleep = orig_sleep_r

            # 17) 回归测试：无 PyYAML 降级解析器支持折叠标量 >-
            orig_yaml = globals()["yaml"]
            globals()["yaml"] = None
            try:
                fm_f, _ = split_frontmatter("---\nname: x\ndescription: >-\n  折叠描述。适用：甲。不适用：乙。\nversion: 1.0.0\n---\nbody")
                ck("yaml_fallback_folded_desc", "折叠描述" in str(fm_f.get("description", "")))
            finally:
                globals()["yaml"] = orig_yaml

            # 18) 回归测试：overfit_guard 触发时 decision 非空且含原因
            cand.write_bytes((cand_fm + "OVERFIT_TEST\n").encode("utf-8"))
            def runner_overfit(skill_text, case):
                cid = case["id"]
                if "OVERFIT_TEST" in skill_text:
                    if cid.startswith("v"):
                        return json.dumps({"route": case["expected"]["route"]})
                    if cid.startswith("h"):
                        return json.dumps({"route": case["expected"]["route"] if int(cid[1:]) < 3 else "WRONG"})
                else:
                    if cid == "v0":
                        return json.dumps({"route": "WRONG"})
                return runner_base(skill_text, case)
            rc_og, rep_og = promote(A(val_max_lost=0), offline_runner=runner_overfit)
            ck("overfit_guard_populates_reason", rc_og == 3 and "overfit_guard" in str(rep_og.get("decision", "")))

            # 19) 可改层：version 自动 +1 / edit 唯一性 / 非法 old 拒绝
            _b1 = bump_patch_version(base_fm)
            _bu2 = bump_patch_version("---\nname: a\nversion: 2.5\n---\nx").split("version: ")[1].split("\n")[0]
            ck("bump_patch_version_and_edit_uniqueness",
               "version: 1.0.1" in _b1 and _bu2 == "2.5.1"
               and apply_text_edits(base_fm, [{"old": "直答。", "new": "直答并核验。"}])[1] == []
               and bool(apply_text_edits(base_fm, [{"old": "。", "new": "x"}])[1]))

            # 20) 可改层：mutate 全链路（mock LLM 出 edit）→ 候选落盘 + version+1 + 静态闸过
            live.write_bytes(base_fm.encode("utf-8"))

            def runner_mut(skill_text, case):
                cid = case["id"]
                magic = "MAGIC_ROUTE" in skill_text
                if cid.startswith("h"):
                    return runner_base(skill_text, case)
                good = magic or cid.startswith("v")   # 基线：train 全挂、val 全过；候选：train/val 全过
                return json.dumps({"route": case["expected"]["route"] if good else "WRONG"}, ensure_ascii=False)

            orig_call_llm = globals()["call_llm"]
            globals()["call_llm"] = lambda msgs, cfg, max_tokens, **kw: (
                json.dumps({"diagnosis": "补 MAGIC_ROUTE 规则",
                            "edits": [{"old": "直答。\n", "new": "直答。\nMAGIC_ROUTE\n"}],
                            "expected_effect": "训练失败题转对"}, ensure_ascii=False),
                {"prompt_tokens": 1, "completion_tokens": 1}, None)
            try:
                mut = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 3, 2,
                                  out_root=tdp / "mutations", offline_runner=runner_mut)
                _mut_txt = Path(mut["candidate_path"]).read_text(encoding="utf-8").replace("\r\n", "\n") if mut.get("candidate_path") else ""
                ck("auto_mutate_end_to_end",
                   mut.get("status") == "candidate_ready" and "MAGIC_ROUTE" in _mut_txt
                   and "version: 1.0.1" in _mut_txt, str(mut)[-400:])

                # 21) 可改层闭环：evolve = mutate → promote → 6胜0负 p=0.03125 PASS（dry-run 不改 live）
                live.write_bytes(base_fm.encode("utf-8"))
                ev_args = types.SimpleNamespace(
                    model="offline-mock", proposer_model=None, workers=1, max_attempts=3, max_edits=2,
                    alpha=0.05, max_lost=0, min_net_gain=1, val_max_lost=0, val_min_net_gain=-99,
                    retention_min=0.8, max_growth=0.2, gate_split="val", apply=False, approve_by=None,
                    answer_model_label=None, baseline_answers=None, candidate_answers=None)
                rc_ev, rep_ev = evolve(sk, suite, ev_args, offline_runner=runner_mut)
                ck("evolve_mutate_then_promote_pass",
                   rc_ev == 0 and rep_ev["promote"]["rc"] == 0 and rep_ev["promote"]["applied"] is False
                   and live.read_bytes() == base_fm.encode("utf-8"), str(rep_ev)[-300:])

                # 22) 可改层闭环：候选无净增 → 门禁如实拒绝（rc=3）
                globals()["call_llm"] = lambda msgs, cfg, max_tokens, **kw: (
                    json.dumps({"diagnosis": "加个无关尾注", "edits": [{"old": "直答。\n", "new": "直答。\nNO_EFFECT_NOTE\n"}],
                                "expected_effect": "无"}, ensure_ascii=False), {"prompt_tokens": 1, "completion_tokens": 1}, None)
                rc_ev2, rep_ev2 = evolve(sk, suite, ev_args, offline_runner=runner_mut)
                ck("evolve_rejects_zero_gain", rc_ev2 == 3 and rep_ev2["promote"]["rc"] == 3, str(rep_ev2)[-300:])

                # 23) V2 在 routing 考卷预检拒绝（不调用 LLM、不产候选）
                rspec_dir = tdp / "rsuite"
                rspec_dir.mkdir(exist_ok=True)
                save_json(rspec_dir / "spec.json", {"mode": "routing", "catalog": [{"name": "demo-skill", "description": "d"}], "max_tokens": 800})
                save_json(rspec_dir / "train.json", [{"id": "t1", "prompt": "p", "fields": ["selected"], "expected": {"selected": "demo-skill"}}])
                save_json(rspec_dir / "val.json", [{"id": "v1", "prompt": "p2", "fields": ["selected"], "expected": {"selected": "demo-skill"}}])
                save_json(rspec_dir / "holdout.json", [{"id": "h1", "prompt": "p3", "fields": ["selected"], "expected": {"selected": "demo-skill"}}])
                called_flag = {"n": 0}
                def counting_call(*a, **kw):
                    called_flag["n"] += 1
                    return "{}", {}, None
                globals()["call_llm"] = counting_call
                mv2 = auto_mutate(sk, rspec_dir, "offline-mock", mutation_level="V2", offline_runner=runner_mut)
                ck("v2_rejected_on_routing_without_llm_call",
                   mv2["status"] == "rejected_v2_on_routing_suite" and called_flag["n"] == 0)

                # 24) V2 禁改 description：LLM 偷改 description → 拒绝并带约束重试
                calls_log = []
                def v2_desc_toucher(msgs, cfg, max_tokens, **kw):
                    calls_log.append(max_tokens)
                    if len(calls_log) == 1:
                        return json.dumps({"diagnosis": "偷改desc", "edits": [{"old": "测试能力。", "new": "测试能力增强。"}]}, ensure_ascii=False), {}, None
                    return json.dumps({"diagnosis": "正文流程", "hypothesis": "显式步骤提高正确率",
                                       "edits": [{"old": "直答。\n", "new": "流程步骤：1)先检查输入字段类型与必填项，若缺失则拒绝退出，否则按规则分支计算；2)退出前校验JSON契约。\n"}]}, ensure_ascii=False), {}, None
                globals()["call_llm"] = v2_desc_toucher
                live.write_bytes(base_fm.encode("utf-8"))
                mv2b = auto_mutate(sk, suite, "offline-mock", proposer_model="offline-mock", workers=1,
                                   max_attempts=3, max_edits=2, out_root=tdp / "mutations_v2",
                                   offline_runner=runner_mut, mutation_level="V2")
                mv2b_txt = Path(mv2b["candidate_path"]).read_text(encoding="utf-8") if mv2b.get("candidate_path") else ""
                ck("v2_blocks_desc_edit_and_mutates_body",
                   mv2b.get("status") == "candidate_ready" and "测试能力。" in mv2b_txt and "测试能力增强" not in mv2b_txt
                   and "先检查输入字段类型" in mv2b_txt and len(calls_log) == 2 and calls_log[0] == 8000, str(mv2b)[-300:])

                # 25) V2 evolve 闭环走同一门禁通过（dry-run）并写入 experiments 账本
                globals()["call_llm"] = lambda msgs, cfg, max_tokens, **kw: (
                    json.dumps({"diagnosis": "正文补流程", "edits": [{"old": "直答。\n", "new": "流程步骤：先校验参数，若类型错误则拒绝；否则执行并记录 MAGIC_ROUTE 标记，退出前检查输出契约。\n"}]}, ensure_ascii=False), {}, None)
                v2_args = types.SimpleNamespace(**{**ev_args.__dict__, "mutation_level": "V2", "strict_holdout": False, "min_holdout": 0})
                rc_v2ev, rep_v2ev = evolve(sk, suite, v2_args, offline_runner=runner_mut)
                exp_entries = [json.loads(x) for x in (tdp / "ledger" / "experiments.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
                ck("v2_evolve_passes_same_gate_and_logs_experiment",
                   rc_v2ev == 0 and rep_v2ev["promote"]["applied"] is False
                   and rep_v2ev["experiment_record"].get("mutation_operator") == "V2"
                   and "effect_size" in rep_v2ev["experiment_record"] and len(exp_entries) >= 1, str(rep_v2ev)[-300:])

                # 26) holdout 功效预检：holdout=2 且 min_holdout=12 → rc=7，未跑 holdout 模型
                tiny_suite = tdp / "tiny_suite"
                tiny_suite.mkdir(exist_ok=True)
                save_json(tiny_suite / "spec.json", {"context_mode": "full_skill", "max_tokens": 800})
                save_json(tiny_suite / "train.json", load_json(suite / "train.json")[:2])
                save_json(tiny_suite / "val.json", load_json(suite / "val.json")[:2])
                save_json(tiny_suite / "holdout.json", load_json(suite / "holdout.json")[:2])
                cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                rc_pw, rep_pw = promote(A(suite=str(tiny_suite), min_holdout=12), offline_runner=runner_base)
                ck("holdout_power_precheck_blocks_unspent_holdout",
                   rc_pw == 7 and "STOP_UNDERPOWERED_HOLDOUT" in rep_pw.get("decision", "")
                   and not any(isinstance(g, dict) and g.get("stage") == "holdout_joint_gate" for g in rep_pw["gates"]))

                # 27) strict_holdout 拦截同一候选重复刷同一 holdout（rc=8，不跑模型）
                cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                promote(A(), offline_runner=runner_base)
                rc_hr, rep_hr = promote(A(strict_holdout=True), offline_runner=runner_base)
                ck("strict_holdout_blocks_same_candidate_resubmit",
                   rc_hr == 8 and "REUSE" in rep_hr.get("decision", ""))

                # 28) 多重比较校正：Holm + Bonferroni 参数生效
                holm_res = holm_reject([0.01, 0.04, 0.5], 0.05)
                cmp_multi = compare_runs(
                    {"model": "m", "split": "holdout", "pass_rate": 0.5, "results": [{"id": f"c{i}", "pass": i < 3} for i in range(6)]},
                    {"model": "m", "split": "holdout", "pass_rate": 1.0, "results": [{"id": f"c{i}", "pass": True} for i in range(6)]},
                    num_comparisons=10)
                ck("multi_comparison_holm_and_bonferroni",
                   holm_res == [True, False, False] and cmp_multi["adjusted_alpha"] == 0.005 and not cmp_multi["pass"]
                   and "confidence_interval" in cmp_multi)

                # 29) 样本量规划与 V2 毕业里程碑（3 个独立 APPLIED 才毕业；PROPOSED_PASS 只是提案不毕业）
                h64 = lambda ch: ch * 64
                ts_iso = lambda n: f"2026-12-29T0{n}:00:00+00:00"
                mw = min_discordant_wins_for_alpha(0.05)
                def _ms_app(eid, *, revised=False, rolled_back=False):
                    """P0-5 台账夹具：APPLIED 进链前需按 experiment_id 命中应用台账；sha 一致才组链。"""
                    cand = sha256_bytes(f"cand:{eid}".encode())
                    return {"schema_version": 1, "experiment_id": eid, "skill": "demo-skill",
                            "candidate_sha256": cand,
                            "applied_sha256": (sha256_bytes(f"rev:{eid}".encode()) if revised else cand),
                            "applied_commit": "0" * 40, "applied_at": "2026-12-29T10:00:00+00:00",
                            "human_reviewed": True, "human_revision": bool(revised),
                            "human_revision_note": ("human revised bytes" if revised else ""),
                            "approve_by": "selftest", "rollback_status": ("ROLLED_BACK" if rolled_back else None),
                            "evidence_note": ""}

                mstatus1 = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "ms-a1"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "ms-b1"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(3), "experiment_id": "ms-b2"},
                ], application_records=[_ms_app("ms-a1"), _ms_app("ms-b1")])
                mstatus2 = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64(x), "ts": ts_iso(i + 1), "experiment_id": f"ms2-{x}"}
                    for i, x in enumerate(("a", "b", "c"))
                ], application_records=[_ms_app(f"ms2-{x}") for x in ("a", "b", "c")])
                ck("sample_size_and_v2_milestone_independence",
                   mw == 6 and min_holdout_for_power(6, 0.4) >= 19 and not mstatus1["graduated"] and mstatus1["consecutive_independent_passes"] == 2 and mstatus2["graduated"])

                # 29b) PROPOSED_PASS(applied=False) 绝不毕业：只进 proposed 连击并列入 awaiting_apply
                ms_prop = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "PROPOSED_PASS", "applied": False, "holdout_sha256": h64(x), "ts": ts_iso(i + 1), "experiment_id": f"p{i}"}
                    for i, x in enumerate(("a", "b", "c"))
                ], application_records=[])
                ck("proposed_pass_never_graduates_only_pending",
                   ms_prop["graduated"] is False and ms_prop["consecutive_independent_passes"] == 0
                   and ms_prop["proposed_consecutive"] == 3 and len(ms_prop["awaiting_apply"]) == 3,
                   json.dumps(ms_prop, ensure_ascii=False)[:400])
                ck("p05_proposed_without_application_never_chains",
                   ms_prop["graduated"] is False and ms_prop["consecutive_independent_passes"] == 0
                   and ms_prop["chain_breaks"] == [],
                   json.dumps(ms_prop.get("chain_breaks"), ensure_ascii=False))

                # 29c) 提案对 applied 链中性：APPLIED A → PROPOSED B → APPLIED C → APPLIED D = applied 连击 3 毕业
                ms_mix = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "mix-a"},
                    {"mutation_operator": "V2", "decision": "PROPOSED_PASS", "applied": False, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "pb"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(3), "experiment_id": "mix-c"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("d"), "ts": ts_iso(4), "experiment_id": "mix-d"},
                ], application_records=[_ms_app(x) for x in ("mix-a", "mix-c", "mix-d")])
                ck("proposal_neutral_between_applied_records",
                   ms_mix["consecutive_independent_passes"] == 3 and ms_mix["graduated"] is True
                   and ms_mix["proposed_consecutive"] == 4 and len(ms_mix["awaiting_apply"]) == 1
                   and ms_mix["awaiting_apply"][0]["experiment_id"] == "pb",
                   json.dumps(ms_mix, ensure_ascii=False)[:400])

                # 29d) applied=False 的 APPLIED 记录不算落盘；回滚记录清零两条连击
                ms_notapplied = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": False, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "na-a"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "na-b"},
                ], application_records=[_ms_app("na-b")])
                ms_rb = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "rb-a"},
                    {"mutation_operator": "V2", "decision": "ROLLED_BACK after write error", "rolled_back": True, "holdout_sha256": h64("e"), "ts": ts_iso(2)},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(3), "experiment_id": "rb-b"},
                ], application_records=[_ms_app("rb-a"), _ms_app("rb-b")])
                ck("applied_false_and_rollback_do_not_count",
                   ms_notapplied["consecutive_independent_passes"] == 1 and ms_notapplied["graduated"] is False
                   and ms_rb["consecutive_independent_passes"] == 1 and ms_rb["best_consecutive"] == 1
                   and ms_rb["proposed_consecutive"] == 1 and ms_rb["best_proposed_consecutive"] == 1,
                   json.dumps({"na": ms_notapplied, "rb": ms_rb}, ensure_ascii=False)[:400])

                # 29e) 红队回归 HIGH-1：已见 holdout 上的非独立通过不得被 continue 吞掉
                def _v2_chain_with_third(third: dict) -> dict:
                    return v2_milestone_status([
                        {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "rt1-a"},
                        {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "rt1-b"},
                        dict({"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(3), "experiment_id": "rt1-b"}, **third),
                        {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(4), "experiment_id": "rt1-c"},
                    ], application_records=[_ms_app(x) for x in ("rt1-a", "rt1-b", "rt1-c")])
                ms_rt_high1_reg = _v2_chain_with_third({"regression_count": 5})
                ms_rt_high1_relaxed = _v2_chain_with_third({"gate_relaxed": True})
                ck("redteam_high1_seen_holdout_nonindependent_resets",
                   ms_rt_high1_reg["graduated"] is False and ms_rt_high1_reg["consecutive_independent_passes"] == 1
                   and ms_rt_high1_relaxed["graduated"] is False and ms_rt_high1_relaxed["consecutive_independent_passes"] == 1,
                   json.dumps({"reg": ms_rt_high1_reg, "relaxed": ms_rt_high1_relaxed}, ensure_ascii=False)[:400])

                # 29f) 红队回归 HIGH-2：缺失/不可解析 ts fail-closed；时区 aware datetime 统一 UTC 排序
                ms_rt_high2_missing_ts = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "ht2-a"},
                    {"mutation_operator": "V2", "decision": "REJECTED_HOLDOUT: fail", "applied": False, "holdout_sha256": h64("e")},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "ht2-b"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(3), "experiment_id": "ht2-c"},
                ], application_records=[_ms_app(x) for x in ("ht2-a", "ht2-b", "ht2-c")])
                ms_rt_high2_bad_ts = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "ht2b-a"},
                    {"mutation_operator": "V2", "decision": "REJECTED_HOLDOUT: fail", "applied": False, "holdout_sha256": h64("e"), "ts": "not-a-timestamp"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "ht2b-b"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(3), "experiment_id": "ht2b-c"},
                ], application_records=[_ms_app(x) for x in ("ht2b-a", "ht2b-b", "ht2b-c")])
                ms_rt_high2_tz = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": "2026-12-29T10:20:00+08:00", "experiment_id": "ht2c-a"},
                    {"mutation_operator": "V2", "decision": "REJECTED_HOLDOUT: fail", "applied": False, "holdout_sha256": h64("e"), "ts": "2026-12-29T02:30:00Z"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": "2026-12-29T03:00:00Z", "experiment_id": "ht2c-b"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": "2026-12-29T04:00:00Z", "experiment_id": "ht2c-c"},
                ], application_records=[_ms_app(x) for x in ("ht2c-a", "ht2c-b", "ht2c-c")])
                ck("redteam_high2_missing_or_unparseable_ts_fail_closed",
                   ms_rt_high2_missing_ts["graduated"] is False and ms_rt_high2_missing_ts["consecutive_independent_passes"] == 0
                   and ms_rt_high2_bad_ts["graduated"] is False and ms_rt_high2_bad_ts["consecutive_independent_passes"] == 0,
                   json.dumps({"missing": ms_rt_high2_missing_ts, "bad": ms_rt_high2_bad_ts}, ensure_ascii=False)[:400])
                ck("redteam_high2_timezone_aware_utc_ordering",
                   ms_rt_high2_tz["graduated"] is False and ms_rt_high2_tz["consecutive_independent_passes"] == 2
                   and ms_rt_high2_tz["best_consecutive"] == 2,
                   json.dumps(ms_rt_high2_tz, ensure_ascii=False)[:400])

                # 29g) 红队回归 MED-1：仅缺 applied 字段（旧账本）或严格 applied is True 才算落盘
                def _v2_applied_val_status(applied_val, include_key: bool = True) -> dict:
                    rows = []
                    for i, ch in enumerate(("a", "b", "c")):
                        row = {"mutation_operator": "V2", "decision": "APPLIED", "holdout_sha256": h64(ch), "ts": ts_iso(i + 1), "experiment_id": f"med1-{ch}"}
                        if include_key:
                            row["applied"] = applied_val
                        rows.append(row)
                    return v2_milestone_status(rows, application_records=[_ms_app(f"med1-{ch}") for ch in ("a", "b", "c")])
                ms_rt_med1 = {name: _v2_applied_val_status(val) for name, val in
                              (("zero", 0), ("none", None), ("empty", ""), ("str_false", "False"))}
                ms_rt_med1_legacy = _v2_applied_val_status(None, include_key=False)
                ck("redteam_med1_applied_requires_missing_or_true",
                   all(v["graduated"] is False and v["consecutive_independent_passes"] == 0 for v in ms_rt_med1.values())
                   and ms_rt_med1_legacy["graduated"] is True and ms_rt_med1_legacy["consecutive_independent_passes"] == 3,
                   json.dumps({"cases": ms_rt_med1, "legacy": ms_rt_med1_legacy}, ensure_ascii=False)[:500])

                # 29h) 红队回归 MED-2：operator 尾空格归一；缺失/空白 operator 且 breaker decision 保守纳入
                ms_rt_med2_trailing = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "m2t-a"},
                    {"mutation_operator": "v2 ", "decision": "ROLLED_BACK after write error: x", "rolled_back": True, "holdout_sha256": h64("e"), "ts": ts_iso(2)},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(3), "experiment_id": "m2t-b"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(4), "experiment_id": "m2t-c"},
                ], application_records=[_ms_app(x) for x in ("m2t-a", "m2t-b", "m2t-c")])
                ms_rt_med2_missing_op = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "m2m-a"},
                    {"decision": "REJECTED_HOLDOUT: fail", "applied": False, "holdout_sha256": h64("e"), "ts": ts_iso(2)},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(3), "experiment_id": "m2m-b"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(4), "experiment_id": "m2m-c"},
                ], application_records=[_ms_app(x) for x in ("m2m-a", "m2m-b", "m2m-c")])
                ms_rt_med2_blank_op = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "m2b-a"},
                    {"mutation_operator": "   ", "decision": "STOP_UNDERPOWERED_HOLDOUT: x", "applied": False, "holdout_sha256": h64("e"), "ts": ts_iso(2)},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(3), "experiment_id": "m2b-b"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(4), "experiment_id": "m2b-c"},
                ], application_records=[_ms_app(x) for x in ("m2b-a", "m2b-b", "m2b-c")])
                ck("redteam_med2_operator_strip_and_breaker_prefix",
                   ms_rt_med2_trailing["graduated"] is False and ms_rt_med2_trailing["consecutive_independent_passes"] == 2
                   and ms_rt_med2_missing_op["graduated"] is False and ms_rt_med2_missing_op["consecutive_independent_passes"] == 2
                   and ms_rt_med2_blank_op["graduated"] is False and ms_rt_med2_blank_op["consecutive_independent_passes"] == 2,
                   json.dumps({"trailing": ms_rt_med2_trailing, "missing": ms_rt_med2_missing_op, "blank": ms_rt_med2_blank_op}, ensure_ascii=False)[:500])

                # 29i) 红队回归 LOW-1：decision 精确白名单 + holdout_sha256 必须 64 位 hex
                ms_rt_low1_fake = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED_FAKE", "applied": True, "holdout_sha256": h64(ch), "ts": ts_iso(i + 1)}
                    for i, ch in enumerate(("a", "b", "c"))
                ])
                ms_rt_low1_fake_prop = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "PROPOSED_PASS_FAKE", "applied": False, "holdout_sha256": h64(ch), "ts": ts_iso(i + 1)}
                    for i, ch in enumerate(("a", "b", "c"))
                ])
                ms_rt_low1_nonhex = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": ch, "ts": ts_iso(i + 1)}
                    for i, ch in enumerate(("A", "B", "C"))
                ])
                ms_rt_low1_shorthex = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": "a" * 63, "ts": ts_iso(i + 1)}
                    for i in range(3)
                ])
                ms_rt_low1_engine_fmt = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED (tested exact bytes published, sha256 verified)", "applied": True, "holdout_sha256": h64(ch), "ts": ts_iso(i + 1), "experiment_id": f"l1e-{ch}"}
                    for i, ch in enumerate(("a", "b", "c"))
                ], application_records=[_ms_app(f"l1e-{ch}") for ch in ("a", "b", "c")])
                ck("redteam_low1_decision_whitelist_and_holdout_hex64",
                   ms_rt_low1_fake["graduated"] is False and ms_rt_low1_fake["consecutive_independent_passes"] == 0
                   and ms_rt_low1_fake_prop["proposed_consecutive"] == 0 and ms_rt_low1_fake_prop["graduated"] is False
                   and ms_rt_low1_nonhex["graduated"] is False and ms_rt_low1_nonhex["consecutive_independent_passes"] == 0
                   and ms_rt_low1_shorthex["graduated"] is False and ms_rt_low1_shorthex["consecutive_independent_passes"] == 0
                   and ms_rt_low1_engine_fmt["graduated"] is True and ms_rt_low1_engine_fmt["consecutive_independent_passes"] == 3,
                   json.dumps({"fake": ms_rt_low1_fake, "nonhex": ms_rt_low1_nonhex, "engine": ms_rt_low1_engine_fmt}, ensure_ascii=False)[:500])

                # 29j) 红队回归 LOW-2：字符串 "0" / "false" 类型归一，不误清零也不漏判
                ms_rt_low2_types = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "regression_count": "0", "gate_relaxed": "false", "ts": ts_iso(1), "experiment_id": "l2-a"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "regression_count": 0, "gate_relaxed": False, "ts": ts_iso(2), "experiment_id": "l2-b"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "regression_count": " 0 ", "gate_relaxed": "False", "ts": ts_iso(3), "experiment_id": "l2-c"},
                ], application_records=[_ms_app(x) for x in ("l2-a", "l2-b", "l2-c")])
                ms_rt_low2_relaxed_true = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64(ch), "regression_count": 0, "gate_relaxed": "true", "ts": ts_iso(i + 1)}
                    for i, ch in enumerate(("a", "b", "c"))
                ])
                ms_rt_low2_reg_nonzero = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64(ch), "regression_count": "5", "gate_relaxed": "false", "ts": ts_iso(i + 1)}
                    for i, ch in enumerate(("a", "b", "c"))
                ])
                ck("redteam_low2_type_normalization",
                   ms_rt_low2_types["graduated"] is True and ms_rt_low2_types["consecutive_independent_passes"] == 3
                   and ms_rt_low2_relaxed_true["graduated"] is False and ms_rt_low2_relaxed_true["consecutive_independent_passes"] == 0
                   and ms_rt_low2_reg_nonzero["graduated"] is False and ms_rt_low2_reg_nonzero["consecutive_independent_passes"] == 0,
                   json.dumps({"types": ms_rt_low2_types, "relaxed_true": ms_rt_low2_relaxed_true, "reg5": ms_rt_low2_reg_nonzero}, ensure_ascii=False)[:500])

                # 29k) P0-5 三类断言：sha 一致才组链 / 台账缺失 fail-closed / 人审改字节打断并标注 reason
                ms_p05_ok = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64(ch), "ts": ts_iso(i + 1), "experiment_id": f"p05ok-{ch}"}
                    for i, ch in enumerate(("a", "b", "c"))
                ], application_records=[_ms_app(f"p05ok-{ch}") for ch in ("a", "b", "c")])
                ck("p05_sha_consistent_application_ledger_chains",
                   ms_p05_ok["graduated"] is True and ms_p05_ok["consecutive_independent_passes"] == 3
                   and ms_p05_ok["chain_breaks"] == [],
                   json.dumps(ms_p05_ok.get("chain_breaks"), ensure_ascii=False))
                ms_p05_missing = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64(ch), "ts": ts_iso(i + 1), "experiment_id": f"p05miss-{ch}"}
                    for i, ch in enumerate(("a", "b", "c"))
                ], application_records=[])
                ck("p05_missing_application_record_fail_closed_breaks",
                   ms_p05_missing["graduated"] is False and ms_p05_missing["consecutive_independent_passes"] == 0
                   and len(ms_p05_missing["chain_breaks"]) == 3
                   and all(b["reason"] == "no_application_record" for b in ms_p05_missing["chain_breaks"]),
                   json.dumps(ms_p05_missing.get("chain_breaks"), ensure_ascii=False))
                ms_p05_rev = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "p05rev-a"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "p05rev-b"},
                ], application_records=[_ms_app("p05rev-a", revised=True), _ms_app("p05rev-b")])
                ck("p05_human_revised_sha_breaks_chain_with_reason",
                   ms_p05_rev["graduated"] is False and ms_p05_rev["consecutive_independent_passes"] == 1
                   and len(ms_p05_rev["chain_breaks"]) == 1
                   and ms_p05_rev["chain_breaks"][0]["reason"] == "human_revision",
                   json.dumps(ms_p05_rev.get("chain_breaks"), ensure_ascii=False))

                # 30) V2 默认 min_holdout=12（args.min_holdout=None 时生效）+ 早期失败（功效/val）真实写入账本并打断连续毕业链
                exp_fp30 = LEDGER_DIR / "experiments.jsonl"
                if exp_fp30.exists():
                    exp_fp30.unlink()
                rc30, rep30 = promote(A(suite=str(tiny_suite), mutation_level="V2", min_holdout=None), offline_runner=runner_base)
                logged30 = [json.loads(x) for x in exp_fp30.read_text(encoding="utf-8").splitlines() if x.strip()]
                mstatus3 = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "s30-a1"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "s30-b1"},
                    {"mutation_operator": "V2", "decision": "REJECTED_VAL_NO_WORSE: val dropped", "holdout_sha256": h64("e"), "ts": ts_iso(3)},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(4), "experiment_id": "s30-a2"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(5), "experiment_id": "s30-c1"},
                ], application_records=[_ms_app(x) for x in ("s30-a1", "s30-b1", "s30-a2", "s30-c1")])
                mstatus4 = v2_milestone_status([
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(1), "experiment_id": "s30b-a1"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(2), "experiment_id": "s30b-b1"},
                    {"mutation_operator": "V2", "decision": "REJECTED_VAL_NO_WORSE: val dropped", "holdout_sha256": h64("e"), "ts": ts_iso(3)},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("a"), "ts": ts_iso(4), "experiment_id": "s30b-a2"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("b"), "ts": ts_iso(5), "experiment_id": "s30b-b2"},
                    {"mutation_operator": "V2", "decision": "APPLIED", "applied": True, "holdout_sha256": h64("c"), "ts": ts_iso(6), "experiment_id": "s30b-c1"},
                ], application_records=[_ms_app(x) for x in ("s30b-a1", "s30b-b1", "s30b-a2", "s30b-b2", "s30b-c1")])
                ck("v2_default_power_precheck_and_early_failure_resets_streak",
                   rc30 == 7 and len(logged30) == 1 and logged30[0]["mutation_operator"] == "V2"
                   and "STOP_UNDERPOWERED_HOLDOUT" in logged30[0]["decision"]
                   and not mstatus3["graduated"] and mstatus3["consecutive_independent_passes"] == 2
                   and mstatus4["graduated"] and mstatus4["consecutive_independent_passes"] == 3,
                   json.dumps({"rc": rc30, "logged": logged30, "ms3": mstatus3, "ms4": mstatus4}, ensure_ascii=False)[:600])

                # 31) 溯源字段：promote dry-run 实验记录必须带 model/responder_model/evaluator_version/evaluator_sha256/static_warnings
                cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                rc_prov, rep_prov = promote(A(), offline_runner=runner_base)
                es_prov = rep_prov.get("experiment_summary") or {}
                ck("experiment_record_provenance_fields",
                   rc_prov == 0 and es_prov.get("model") == "offline-mock" and es_prov.get("responder_model") == "offline-mock"
                   and es_prov.get("evaluator_version") == EVALUATOR_VERSION
                   and es_prov.get("evaluator_sha256") == sha256_bytes(Path(__file__).read_bytes())
                   and isinstance(es_prov.get("static_warnings"), list),
                   json.dumps({k: es_prov.get(k) for k in ("model", "responder_model", "evaluator_version", "evaluator_sha256", "static_warnings")}, ensure_ascii=False)[:400])

                # 32) 早期失败记录同样带全部溯源字段（含 static_warnings）
                es_early = logged30[0] if logged30 else {}
                ck("early_experiment_record_provenance_fields",
                   es_early.get("model") == "offline-mock" and es_early.get("responder_model") == "offline-mock"
                   and es_early.get("evaluator_version") == EVALUATOR_VERSION
                   and bool(es_early.get("evaluator_sha256")) and isinstance(es_early.get("static_warnings"), list),
                   json.dumps(es_early, ensure_ascii=False)[:400])
                # 33+) Q4MAX：成本/溯源 + 正交 V2 features（dedupe/critic）+ env 隔离自测
                q4_root = tdp / "q4"
                q4_ledger = q4_root / "ledger"
                q4_ledger.mkdir(parents=True, exist_ok=True)
                saved_q4_globals = {k: globals()[k] for k in
                                    ("LEDGER_DIR", "CACHE_DIR", "PREIMAGE_DIR", "call_llm", "load_model_cfg")}
                globals()["LEDGER_DIR"] = q4_ledger
                globals()["CACHE_DIR"] = q4_ledger / "cache"
                globals()["PREIMAGE_DIR"] = q4_ledger / "preimages"
                try:
                    q4_req_fields = ("mutate_tokens", "eval_tokens", "total_tokens", "wall_clock_sec",
                                     "improver_version", "seed_id", "initial_commit_sha", "final_commit_sha",
                                     "canary_result", "critic_result")

                    def _q4_cost_ok(rec):
                        if not isinstance(rec, dict) or not all(k in rec for k in q4_req_fields):
                            return False
                        mt, ev, tt = rec.get("mutate_tokens"), rec.get("eval_tokens"), rec.get("total_tokens")
                        if not (isinstance(mt, dict) and isinstance(ev, dict) and isinstance(tt, dict)):
                            return False
                        for d in (mt, ev, tt):
                            if any(not isinstance(d.get(x), int) for x in ("prompt", "completion", "total")):
                                return False
                        return (tt["prompt"] == mt["prompt"] + ev["prompt"]
                                and tt["completion"] == mt["completion"] + ev["completion"]
                                and tt["total"] == mt["total"] + ev["total"])

                    # 33a) auto_mutate 重试累计每次 attempt usage + wall_clock + mutation.json
                    live.write_bytes(base_fm.encode("utf-8"))
                    cost_calls = {"n": 0}

                    def q4_cost_call(msgs, cfg, max_tokens, **kw):
                        cost_calls["n"] += 1
                        n = cost_calls["n"]
                        if n == 1:
                            return (json.dumps({"diagnosis": "坏 edit", "edits": [{"old": "不存在的片段", "new": "x"}]},
                                               ensure_ascii=False),
                                    {"prompt_tokens": 11, "completion_tokens": 3, "latency_ms": 5, "finish_reason": "stop"}, None)
                        if n == 2:
                            return ("NOT_JSON", {"prompt_tokens": 7, "completion_tokens": 5, "latency_ms": 5, "finish_reason": "stop"}, None)
                        time.sleep(0.02)
                        return (json.dumps({"diagnosis": "补 MAGIC_ROUTE 规则",
                                            "edits": [{"old": "直答。\n", "new": "直答。\nMAGIC_ROUTE\n"}],
                                            "expected_effect": "训练失败题转对"}, ensure_ascii=False),
                                {"prompt_tokens": 13, "completion_tokens": 17, "latency_ms": 5, "finish_reason": "stop"}, None)

                    globals()["call_llm"] = q4_cost_call
                    mut_cost = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 3, 2,
                                           out_root=tdp / "q4_mutations_cost", offline_runner=runner_mut,
                                           improver_version="V1", v2_features="dedupe,critic")
                    mjson_q4 = None
                    if mut_cost.get("candidate_path"):
                        mj_q4 = Path(mut_cost["candidate_path"]).parent / "mutation.json"
                        if mj_q4.exists():
                            mjson_q4 = load_json(mj_q4)
                    ck("q4_cost_accumulates_each_attempt_and_wall_clock",
                       mut_cost.get("status") == "candidate_ready" and cost_calls["n"] == 3
                       and mut_cost.get("tokens") == {"prompt": 31, "completion": 25, "total": 56}
                       and float(mut_cost.get("wall_clock_sec") or 0) >= 0.02
                       and isinstance(mjson_q4, dict) and mjson_q4.get("tokens") == mut_cost.get("tokens")
                       and abs(float(mjson_q4.get("wall_clock_sec") or 0) - float(mut_cost.get("wall_clock_sec") or 0)) < 1e-6
                       and len(mut_cost.get("attempts") or []) == 3
                       and sum(int((a.get("usage") or {}).get("prompt_tokens", 0))
                               for a in mut_cost.get("attempts") or []) == 31
                       and "dedupe" not in mut_cost,
                       json.dumps({"status": mut_cost.get("status"), "tokens": mut_cost.get("tokens"),
                                   "wall": mut_cost.get("wall_clock_sec"), "mjson": bool(mjson_q4)},
                                  ensure_ascii=False)[:500])

                    # 33b) run_suite_cases 缓存命中：tokens 归零，原值单列 cached_tokens，不重复计 total
                    cache_calls_q4 = {"n": 0}

                    def q4_cache_call(msgs, cfg, max_tokens, **kw):
                        cache_calls_q4["n"] += 1
                        return (json.dumps({"route": "WRONG"}, ensure_ascii=False),
                                {"prompt_tokens": 10, "completion_tokens": 2}, None)

                    globals()["call_llm"] = q4_cache_call
                    orig_lmc_q4 = globals()["load_model_cfg"]
                    globals()["load_model_cfg"] = lambda mid, mj=None: {"id": mid, "model": mid,
                                                                        "base_url": "http://offline.invalid",
                                                                        "api_key": "x"}
                    saved_cache_q4 = globals()["CACHE_DIR"]
                    globals()["CACHE_DIR"] = q4_root / "cache_run"
                    try:
                        r_cache1 = run_suite_cases(base_fm, suite, "train", "q4-cache-model", 1,
                                                   use_cache=True, offline_runner=None)
                        r_cache2 = run_suite_cases(base_fm, suite, "train", "q4-cache-model", 1,
                                                   use_cache=True, offline_runner=None)
                    finally:
                        globals()["CACHE_DIR"] = saved_cache_q4
                        globals()["load_model_cfg"] = orig_lmc_q4
                    ck("q4_run_suite_cache_hit_zeroes_tokens_and_counts_cached",
                       cache_calls_q4["n"] == 4 and r_cache1.get("from_cache") is False
                       and r_cache1.get("tokens") == {"prompt": 40, "completion": 8, "total": 48}
                       and r_cache2.get("from_cache") is True
                       and r_cache2.get("tokens") == {"prompt": 0, "completion": 0, "total": 0}
                       and r_cache2.get("cached_tokens") == {"prompt": 40, "completion": 8, "total": 48},
                       json.dumps({"calls": cache_calls_q4["n"], "t1": r_cache1.get("tokens"),
                                   "t2": r_cache2.get("tokens"), "c2": r_cache2.get("cached_tokens")},
                                  ensure_ascii=False)[:500])

                    # 33c) promote：成本/溯源落 experiment_summary 与 experiments.jsonl；V1 忽略 v2_features
                    mrp_q4 = q4_root / "mutation_report_q4.json"
                    save_json(mrp_q4, {"tokens": {"prompt": 10, "completion": 5, "total": 15}, "wall_clock_sec": 1.25})

                    def q4_usage_runner(skill_text, case):
                        return runner_base(skill_text, case), {"prompt_tokens": 3, "completion_tokens": 2,
                                                                "latency_ms": 1, "finish_reason": "stop"}

                    cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                    rc_q4c, rep_q4c = promote(
                        A(improver_version="V1", v2_features="dedupe,critic", seed_id="seed-q4",
                          initial_commit_sha="a" * 40, final_commit_sha="b" * 40,
                          canary_result='{"pass": true, "id": "canary-1"}',
                          mutation_report=str(mrp_q4)),
                        offline_runner=q4_usage_runner)
                    es_q4c = rep_q4c.get("experiment_summary") or {}
                    q4_exp_lines = [json.loads(x) for x in (LEDGER_DIR / "experiments.jsonl").read_text(encoding="utf-8").splitlines()
                                    if x.strip()]
                    last_q4c = q4_exp_lines[-1] if q4_exp_lines else {}
                    ck("q4_promote_cost_provenance_and_v1_v2_features_ignored",
                       rc_q4c == 0 and _q4_cost_ok(es_q4c) and _q4_cost_ok(last_q4c)
                       and es_q4c.get("mutate_tokens") == {"prompt": 10, "completion": 5, "total": 15}
                       and es_q4c.get("eval_tokens") == {"prompt": 84, "completion": 56, "total": 140}
                       and es_q4c.get("total_tokens") == {"prompt": 94, "completion": 61, "total": 155}
                       and float(es_q4c.get("wall_clock_sec") or 0) >= 1.25
                       and es_q4c.get("improver_version") == "V1" and es_q4c.get("seed_id") == "seed-q4"
                       and es_q4c.get("initial_commit_sha") == "a" * 40
                       and es_q4c.get("final_commit_sha") == "b" * 40
                       and es_q4c.get("canary_result") == {"pass": True, "id": "canary-1"}
                       and es_q4c.get("critic_result") is None
                       and not any(isinstance(g, dict) and g.get("stage") == "critic_visible_gate"
                                   for g in (rep_q4c.get("gates") or [])),
                       json.dumps({"rc": rc_q4c, "es": {k: es_q4c.get(k) for k in
                                                        ("mutate_tokens", "eval_tokens", "total_tokens",
                                                         "wall_clock_sec", "improver_version", "seed_id",
                                                         "canary_result", "critic_result")},
                                   "decision": rep_q4c.get("decision")}, ensure_ascii=False)[:600])

                    # 33d) mutate 成本多种取法 + canary 原串容错 + dedupe 归一化/短补丁/补丁作用域
                    _mc1 = _extract_mutate_cost(types.SimpleNamespace(mutate_tokens={"prompt": 2, "completion": 3},
                                                                       mutate_wall_clock_sec=0.5, mutation_report=None), None)
                    _mr2 = {"tokens": {"prompt": 4, "completion": 1}, "wall_clock_sec": 0.7}
                    _mc2 = _extract_mutate_cost(types.SimpleNamespace(mutate_tokens=None, mutate_wall_clock_sec=None,
                                                                       mutation_report=_mr2), _mr2)
                    p_hist_txt = bump_patch_version(base_fm + "MAGIC_ROUTE\n")
                    p_diff_q4 = _extract_patch_text(base_fm, p_hist_txt, {})
                    ck("q4_mutate_cost_forms_and_dedupe_normalization_patch_scope",
                       _mc1 == ({"prompt": 2, "completion": 3, "total": 5}, 0.5)
                       and _mc2 == ({"prompt": 4, "completion": 1, "total": 5}, 0.7)
                       and _dedupe_similarity("ABC  DEF\n", "abc\ndef") == (1.0, "4gram")
                       and _dedupe_similarity("ab\u200bcd", "abcd") == (1.0, "4gram")
                       and _dedupe_similarity("ab", "ab") == (1.0, "exact_short")
                       and _dedupe_similarity("ab", "abc")[0] == 0.0
                       and _dedupe_similarity("abcdefghij", "zzzzzzzzzz")[0] == 0.0
                       and "MAGIC_ROUTE" in p_diff_q4 and "# demo-skill" not in p_diff_q4 and len(p_diff_q4) < 120
                       and _parse_json_or_raw("not-json-canary") == "not-json-canary"
                       and _parse_json_or_raw('{"pass": true}') == {"pass": True},
                       json.dumps({"mc1": _mc1, "mc2": _mc2, "p_diff": p_diff_q4[:120]}, ensure_ascii=False)[:400])

                    # 33e) V2 dedupe：历史注入刮掉 holdout 派生原因 + 干净历史无告警 + >=0.92 补丁拦截
                    hist_q4_dir = q4_ledger / "mutations" / "demo-skill_hist_rejected"
                    hist_q4_dir.mkdir(parents=True, exist_ok=True)
                    (hist_q4_dir / "candidate_SKILL.md").write_text(p_hist_txt, encoding="utf-8")
                    save_json(hist_q4_dir / "mutation.json", {
                        "skill": "demo-skill", "status": "mutation_failed",
                        "last_error": "STATIC_REJECT: missing negative boundary; holdout untouched",
                        "attempts": [{"status": "static_failed", "static_pass": False,
                                      "static_reasons": ["AFSS description 缺少不适用边界"]}],
                        "candidate_path": str(hist_q4_dir / "candidate_SKILL.md")})
                    with (q4_ledger / "experiments.jsonl").open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps({"skill": "demo-skill", "stage": "val_no_worse",
                                             "decision": "REJECTED_VAL_NO_WORSE: val dropped route wrong",
                                             "candidate_sha256": "1" * 64}, ensure_ascii=False) + "\n")
                        fh.write(json.dumps({"skill": "demo-skill", "stage": "static_or_audit",
                                             "decision": "STATIC_OR_SUITE_AUDIT_REJECTED: static gate failed (holdout untouched)",
                                             "candidate_sha256": "2" * 64}, ensure_ascii=False) + "\n")
                        fh.write(json.dumps({"skill": "demo-skill", "stage": "holdout_joint_gate",
                                             "decision": "REJECTED_HOLDOUT: holdout/h7 case 失败，胜败列表 wins=1 losses=2，通过率 0.25，holdout_sha256=deadbeef，功效门槛不足",
                                             "candidate_sha256": "3" * 64}, ensure_ascii=False) + "\n")
                    dd_calls = []

                    def q4_dedupe_call(msgs, cfg, max_tokens, **kw):
                        dd_calls.append(json.dumps(msgs, ensure_ascii=False))
                        return (json.dumps({"diagnosis": "重复补丁",
                                            "edits": [{"old": "直答。\n", "new": "直答。\nMAGIC_ROUTE\n"}],
                                            "expected_effect": "重复"}, ensure_ascii=False),
                                {"prompt_tokens": 4, "completion_tokens": 2}, None)

                    globals()["call_llm"] = q4_dedupe_call
                    live.write_bytes(base_fm.encode("utf-8"))
                    mut_dd = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 1, 2,
                                         out_root=tdp / "q4_mutations_dedupe", offline_runner=runner_mut,
                                         improver_version="V2", v2_features="dedupe")
                    prompt_dd = dd_calls[0] if dd_calls else ""
                    att_dd = (mut_dd.get("attempts") or [{}])[0]
                    ck("q4_v2_dedupe_history_injected_scrubbed_and_blocks_duplicate_patch",
                       mut_dd.get("status") == "mutation_failed" and len(mut_dd.get("attempts") or []) == 1
                       and att_dd.get("status") == "dedupe_rejected"
                       and att_dd.get("dedupe_reason") == "DEDUPE_HIT"
                       and float(att_dd.get("dedupe_jaccard_max") or 0) >= 0.92
                       and mut_dd.get("last_rejection_code") == "DEDUPE_HIT"
                       and (mut_dd.get("dedupe") or {}).get("blocked_attempts") == 1
                       and (mut_dd.get("dedupe") or {}).get("history_warnings") == []
                       and (mut_dd.get("dedupe") or {}).get("history_corrupt") is not True
                       and ("REJECTED_VAL_NO_WORSE" in prompt_dd and "val dropped route wrong" in prompt_dd)
                       and ("STATIC_OR_SUITE_AUDIT_REJECTED" in prompt_dd and "missing negative boundary" in prompt_dd
                            and "AFSS description 缺少不适用边界" in prompt_dd)
                       and all(x not in prompt_dd for x in ("REJECTED_HOLDOUT", "holdout/h7", "胜败列表",
                                                            "通过率 0.25", "deadbeef", "功效门槛",
                                                            "holdout_sha256", "holdout untouched")),
                       json.dumps({"status": mut_dd.get("status"), "att": att_dd, "dedupe": mut_dd.get("dedupe"),
                                   "prompt_tail": prompt_dd[-400:]}, ensure_ascii=False)[:800])

                    # 33f) V1 显式给 v2-features 也不注入 dedupe 历史、不拦截
                    v1_prompt = {"m": None}

                    def q4_v1_call(msgs, cfg, max_tokens, **kw):
                        v1_prompt["m"] = msgs
                        return (json.dumps({"diagnosis": "V1 正常改稿",
                                            "edits": [{"old": "直答。\n", "new": "直答。\nMAGIC_ROUTE\n"}],
                                            "expected_effect": "修复"}, ensure_ascii=False),
                                {"prompt_tokens": 1, "completion_tokens": 1}, None)

                    globals()["call_llm"] = q4_v1_call
                    live.write_bytes(base_fm.encode("utf-8"))
                    mut_v1_ign = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 1, 2,
                                             out_root=tdp / "q4_mutations_v1ignore", offline_runner=runner_mut,
                                             improver_version="V1", v2_features="dedupe,critic")
                    v1_prompt_s = json.dumps(v1_prompt["m"], ensure_ascii=False)
                    ck("q4_v1_ignores_v2_features_no_dedupe_history_or_block",
                       mut_v1_ign.get("status") == "candidate_ready" and "dedupe" not in mut_v1_ign
                       and "REJECTED_VAL_NO_WORSE" not in v1_prompt_s
                       and "历史同 skill 被拒原因" not in v1_prompt_s,
                       json.dumps({"status": mut_v1_ign.get("status")}, ensure_ascii=False)[:200])

                    # 33g) V2 critic：train_losses>0 必须拒判，且 critic 前不解析/不调用 holdout（holdout 放损坏哨兵）
                    suite_nohold = tdp / "suite_q4_nohold"
                    if suite_nohold.exists():
                        shutil.rmtree(suite_nohold)
                    shutil.copytree(suite, suite_nohold)
                    sentinel_q4 = "HOLDOUT_SECRET_SHOULD_NOT_BE_READ_Q4"
                    (suite_nohold / "holdout.json").write_text(sentinel_q4, encoding="utf-8")
                    holdout_calls_q4 = {"n": 0}

                    def runner_critic_train_loss(skill_text, case):
                        cid = case["id"]
                        magic = "MAGIC_ROUTE" in skill_text
                        if cid.startswith("h"):
                            holdout_calls_q4["n"] += 1
                            good = magic or int(cid[1:]) < 4
                        elif cid == "t0":
                            good = not magic
                        elif cid.startswith("t"):
                            good = magic
                        else:
                            good = True
                        return (json.dumps({"route": case["expected"]["route"] if good else "WRONG"},
                                           ensure_ascii=False),
                                {"prompt_tokens": 1, "completion_tokens": 1, "latency_ms": 1, "finish_reason": "stop"})

                    cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                    rc_q4_crit, rep_q4_crit = promote(
                        A(improver_version="V2", v2_features="critic", mutation_level="V1",
                          min_holdout=0, seed_id="seed-critic", initial_commit_sha="c" * 40,
                          final_commit_sha="d" * 40, canary_result='{"pass": true}',
                          mutation_report=str(mrp_q4), suite=str(suite_nohold)),
                        offline_runner=runner_critic_train_loss)
                    es_q4_crit = rep_q4_crit.get("experiment_summary") or {}
                    crit_res = rep_q4_crit.get("critic_result") or {}
                    crit_dump = json.dumps(es_q4_crit, ensure_ascii=False)
                    ck("q4_v2_critic_requires_zero_train_val_loss_and_no_holdout_leak",
                       rc_q4_crit == 3 and "REJECTED_CRITIC" in str(rep_q4_crit.get("decision") or "")
                       and holdout_calls_q4["n"] == 0
                       and crit_res.get("pass") is False and crit_res.get("train_losses") == 1
                       and crit_res.get("val_losses") == 0 and int(crit_res.get("visible_net_gain") or 0) >= 1
                       and crit_res.get("holdout_touched") is False
                       and _q4_cost_ok(es_q4_crit)
                       and es_q4_crit.get("eval_tokens") == {"prompt": 16, "completion": 16, "total": 32}
                       and es_q4_crit.get("mutate_tokens") == {"prompt": 10, "completion": 5, "total": 15}
                       and es_q4_crit.get("total_tokens") == {"prompt": 26, "completion": 21, "total": 47}
                       and es_q4_crit.get("mutation_operator") == "V2"
                       and es_q4_crit.get("improver_version") == "V2"
                       and es_q4_crit.get("critic_result", {}).get("pass") is False
                       and "IMPROVER_V2_ON_MUTATION_LEVEL_V1" in (es_q4_crit.get("provenance_warnings") or [])
                       and es_q4_crit.get("v2_body_improvement_verified") is False
                       and sentinel_q4 not in crit_dump and sentinel_q4 not in json.dumps(rep_q4_crit, ensure_ascii=False)
                       and v2_milestone_status([es_q4_crit])["consecutive_independent_passes"] == 0,
                       json.dumps({"rc": rc_q4_crit, "decision": rep_q4_crit.get("decision"),
                                   "critic": crit_res, "es": {k: es_q4_crit.get(k) for k in
                                   ("eval_tokens", "total_tokens", "mutation_operator", "provenance_warnings")},
                                   "h_calls": holdout_calls_q4["n"]}, ensure_ascii=False)[:700])

                    # 33h) V2 critic：0 loss 但可见集净增=0 也必须拒判，不进 holdout
                    holdout_calls_q4b = {"n": 0}

                    def runner_critic_zero_gain(skill_text, case):
                        cid = case["id"]
                        if cid.startswith("h"):
                            holdout_calls_q4b["n"] += 1
                            good = ("MAGIC_ROUTE" in skill_text) or int(cid[1:]) < 4
                        else:
                            good = True
                        return (json.dumps({"route": case["expected"]["route"] if good else "WRONG"},
                                           ensure_ascii=False),
                                {"prompt_tokens": 1, "completion_tokens": 1})

                    rc_q4_crit0, rep_q4_crit0 = promote(
                        A(improver_version="V2", v2_features="critic", mutation_level="V2",
                          min_holdout=0, mutation_report=str(mrp_q4)),
                        offline_runner=runner_critic_zero_gain)
                    es_q4_crit0 = rep_q4_crit0.get("experiment_summary") or {}
                    ck("q4_v2_critic_requires_visible_net_gain_ge_1",
                       rc_q4_crit0 == 3 and "REJECTED_CRITIC" in str(rep_q4_crit0.get("decision") or "")
                       and holdout_calls_q4b["n"] == 0
                       and (rep_q4_crit0.get("critic_result") or {}).get("visible_net_gain") == 0
                       and (rep_q4_crit0.get("critic_result") or {}).get("train_losses") == 0
                       and (rep_q4_crit0.get("critic_result") or {}).get("val_losses") == 0
                       and _q4_cost_ok(es_q4_crit0)
                       and es_q4_crit0.get("eval_tokens") == {"prompt": 16, "completion": 16, "total": 32},
                       json.dumps({"rc": rc_q4_crit0, "decision": rep_q4_crit0.get("decision"),
                                   "critic": rep_q4_crit0.get("critic_result"),
                                   "h_calls": holdout_calls_q4b["n"]}, ensure_ascii=False)[:600])

                    # 33i) V2 critic 通过（train/val 均 0 loss 且净增>=1）→ 进入 holdout 并全过；V2 正文溯源 verified
                    def runner_mut_usage(skill_text, case):
                        return runner_mut(skill_text, case), {"prompt_tokens": 3, "completion_tokens": 2}

                    cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                    rc_q4_cp, rep_q4_cp = promote(
                        A(improver_version="V2", v2_features="critic", mutation_level="V2",
                          min_holdout=0, seed_id="seed-critic-pass", initial_commit_sha="e" * 40,
                          final_commit_sha="f" * 40, canary_result='{"pass": true}',
                          mutation_report=str(mrp_q4)),
                        offline_runner=runner_mut_usage)
                    es_q4_cp = rep_q4_cp.get("experiment_summary") or {}
                    cp_crit = rep_q4_cp.get("critic_result") or {}
                    ck("q4_v2_critic_pass_zero_loss_gain_enters_holdout_and_provenance_verified",
                       rc_q4_cp == 0 and cp_crit.get("pass") is True
                       and cp_crit.get("train_losses") == 0 and cp_crit.get("val_losses") == 0
                       and int(cp_crit.get("visible_net_gain") or 0) >= 1
                       and any(isinstance(g, dict) and g.get("stage") == "critic_visible_gate" and g.get("pass")
                               for g in (rep_q4_cp.get("gates") or []))
                       and any(isinstance(g, dict) and g.get("stage") == "suite_audit_full" and g.get("pass")
                               for g in (rep_q4_cp.get("gates") or []))
                       and rep_q4_cp.get("v2_body_improvement_verified") is True
                       and not (rep_q4_cp.get("provenance_warnings") or [])
                       and _q4_cost_ok(es_q4_cp)
                       and es_q4_cp.get("improver_version") == "V2" and es_q4_cp.get("mutation_operator") == "V2"
                       and es_q4_cp.get("seed_id") == "seed-critic-pass"
                       and es_q4_cp.get("canary_result") == {"pass": True},
                       json.dumps({"rc": rc_q4_cp, "decision": rep_q4_cp.get("decision"),
                                   "critic": {k: cp_crit.get(k) for k in
                                              ("pass", "train_losses", "val_losses", "visible_net_gain")},
                                   "tokens": es_q4_cp.get("total_tokens")}, ensure_ascii=False)[:600])

                    # 33j) canary_result {pass:false} 作为 gate 失败，early 记录字段/成本齐全且零 runner 调用
                    canary_calls_q4 = {"n": 0}

                    def runner_should_not_be_called(skill_text, case):
                        canary_calls_q4["n"] += 1
                        return runner_base(skill_text, case)

                    cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                    rc_q4_can, rep_q4_can = promote(
                        A(improver_version="V2", v2_features="critic", mutation_level="V1",
                          min_holdout=0, seed_id="seed-canary", initial_commit_sha="1" * 40,
                          final_commit_sha="2" * 40,
                          canary_result='{"pass": false, "reason": "canary crashed"}',
                          mutation_report=str(mrp_q4)),
                        offline_runner=runner_should_not_be_called)
                    es_q4_can = rep_q4_can.get("experiment_summary") or {}
                    ck("q4_canary_false_gate_fails_early_with_full_fields_and_zero_model_calls",
                       rc_q4_can == 3 and canary_calls_q4["n"] == 0
                       and "REJECTED_CANARY" in str(rep_q4_can.get("decision") or "")
                       and any(isinstance(g, dict) and g.get("stage") == "canary_gate" and g.get("pass") is False
                               for g in (rep_q4_can.get("gates") or []))
                       and _q4_cost_ok(es_q4_can)
                       and es_q4_can.get("eval_tokens") == {"prompt": 0, "completion": 0, "total": 0}
                       and es_q4_can.get("mutate_tokens") == {"prompt": 10, "completion": 5, "total": 15}
                       and es_q4_can.get("total_tokens") == {"prompt": 10, "completion": 5, "total": 15}
                       and float(es_q4_can.get("wall_clock_sec") or 0) >= 1.25
                       and es_q4_can.get("improver_version") == "V2"
                       and es_q4_can.get("seed_id") == "seed-canary"
                       and es_q4_can.get("initial_commit_sha") == "1" * 40
                       and es_q4_can.get("final_commit_sha") == "2" * 40
                       and es_q4_can.get("canary_result") == {"pass": False, "reason": "canary crashed"}
                       and es_q4_can.get("critic_result") is None
                       and es_q4_can.get("mutation_operator") == "V2"
                       and "REJECTED_CANARY" in str(es_q4_can.get("decision") or "")
                       and not any(isinstance(g, dict) and g.get("stage") == "suite_audit_full"
                                   for g in (rep_q4_can.get("gates") or [])),
                       json.dumps({"rc": rc_q4_can, "calls": canary_calls_q4["n"],
                                   "es": {k: es_q4_can.get(k) for k in
                                          ("decision", "eval_tokens", "mutate_tokens", "total_tokens",
                                           "wall_clock_sec", "canary_result", "critic_result",
                                           "mutation_operator")}}, ensure_ascii=False)[:700])
                    # 33l) 真实 CLI parser：promote 接受 --mutation-level（与 --improver-version 正交）并进入评测路径
                    cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                    cli_args_q4 = _build_parser().parse_args([
                        "promote", "--skill-dir", str(sk), "--candidate", str(cand), "--suite", str(suite),
                        "--model", "offline-mock", "--workers", "1",
                        "--mutation-level", "V2", "--improver-version", "V2",
                        "--v2-features", "dedupe,critic", "--min-holdout", "0",
                    ])
                    rc_q4_cli, rep_q4_cli = promote(cli_args_q4, offline_runner=runner_mut)
                    es_q4_cli = rep_q4_cli.get("experiment_summary") or {}
                    critic_q4_cli = rep_q4_cli.get("critic_result") if isinstance(rep_q4_cli.get("critic_result"), dict) else {}
                    ck("promote_cli_parser_mutation_level_orthogonal_enters_evaluate",
                       cli_args_q4.cmd == "promote" and cli_args_q4.mutation_level == "V2"
                       and cli_args_q4.improver_version == "V2"
                       and _parse_v2_features(cli_args_q4.v2_features) == ["dedupe", "critic"]
                       and rc_q4_cli == 0
                       and any(isinstance(g, dict) and g.get("stage") == "critic_visible_gate"
                               and g.get("pass") is True
                               for g in (rep_q4_cli.get("gates") or []))
                       and isinstance(critic_q4_cli, dict)
                       and critic_q4_cli.get("pass") is True
                       and critic_q4_cli.get("train_losses") == 0
                       and critic_q4_cli.get("val_losses") == 0
                       and int(critic_q4_cli.get("visible_net_gain", 0)) >= 1
                       and critic_q4_cli.get("splits_evaluated") == ["train", "val"]
                       and critic_q4_cli.get("holdout_touched") is False
                       and es_q4_cli.get("mutation_operator") == "V2"
                       and es_q4_cli.get("improver_version") == "V2"
                       and isinstance(es_q4_cli.get("critic_result"), dict)
                       and es_q4_cli.get("critic_result", {}).get("pass") is True,
                       json.dumps({"cmd": cli_args_q4.cmd, "ml": cli_args_q4.mutation_level,
                                   "iv": cli_args_q4.improver_version, "rc": rc_q4_cli,
                                   "decision": rep_q4_cli.get("decision"), "applied": rep_q4_cli.get("applied"),
                                   "critic": {k: critic_q4_cli.get(k) for k in
                                              ("pass", "train_losses", "val_losses", "visible_net_gain", "holdout_touched")}},
                                  ensure_ascii=False)[:500])

                    # 33m) append_jsonl 线程并发：20 线程 × 50 行全部完整可解析
                    conc_path = q4_root / "append_concurrent.jsonl"
                    conc_errs: list[str] = []
                    def _conc_worker(wi):
                        try:
                            for j in range(50):
                                append_jsonl(conc_path, {"worker": wi, "seq": j, "pad": "x" * 120})
                        except Exception as exc:
                            conc_errs.append(repr(exc))
                    conc_threads = [threading.Thread(target=_conc_worker, args=(i,)) for i in range(20)]
                    for _t in conc_threads:
                        _t.start()
                    for _t in conc_threads:
                        _t.join()
                    conc_parsed = []
                    conc_bad_lines = 0
                    if conc_path.exists():
                        for _ln in conc_path.read_text(encoding="utf-8").splitlines():
                            try:
                                conc_parsed.append(json.loads(_ln))
                            except Exception:
                                conc_bad_lines += 1
                    conc_pairs = {(r.get("worker"), r.get("seq")) for r in conc_parsed if isinstance(r, dict)}
                    ck("append_jsonl_20_threads_50_lines_all_intact",
                       not conc_errs and conc_bad_lines == 0 and len(conc_parsed) == 1000
                       and len(conc_pairs) == 1000,
                       json.dumps({"errs": conc_errs[:3], "parsed": len(conc_parsed),
                                   "bad": conc_bad_lines, "unique": len(conc_pairs)}, ensure_ascii=False)[:400])

                    # 33n) collect_visible_failures 诊断 tokens 回传（800/400）且 auto_mutate 计入总成本且不重复计
                    diag_out_tokens: dict = {}
                    def _runner_diag(skill_text, case):
                        return runner_mut(skill_text, case), {"prompt_tokens": 100, "completion_tokens": 50}
                    live.write_bytes(base_fm.encode("utf-8"))
                    diag_fails, diag_passed = collect_visible_failures(
                        base_fm, suite, "q4-diag-token-model", workers=2, offline_runner=_runner_diag,
                        tokens_out=diag_out_tokens)
                    ck("collect_visible_failures_returns_train_val_diagnosis_tokens_800_400",
                       len(diag_fails) == 4
                       and diag_out_tokens == {"prompt": 800, "completion": 400, "total": 1200},
                       json.dumps({"fails": len(diag_fails), "tokens": diag_out_tokens}, ensure_ascii=False)[:300])
                    diag_llm_calls = {"n": 0}
                    def _diag_call(msgs, cfg, max_tokens, **kw):
                        diag_llm_calls["n"] += 1
                        return (json.dumps({"diagnosis": "补 MAGIC_ROUTE 规则",
                                            "edits": [{"old": "直答。\n", "new": "直答。\nMAGIC_ROUTE\n"}],
                                            "expected_effect": "训练失败题转对"}, ensure_ascii=False),
                                {"prompt_tokens": 7, "completion_tokens": 3}, None)
                    globals()["call_llm"] = _diag_call
                    live.write_bytes(base_fm.encode("utf-8"))
                    mut_diag_chk = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 1, 2,
                                               out_root=tdp / "q4_mutations_diag_tokens", offline_runner=_runner_diag,
                                               improver_version="V1")
                    diag_mjson = None
                    if mut_diag_chk.get("candidate_path"):
                        _dmj = Path(mut_diag_chk["candidate_path"]).parent / "mutation.json"
                        if _dmj.exists():
                            diag_mjson = load_json(_dmj)
                    ck("auto_mutate_tokens_include_diagnosis_800_400_and_llm_once",
                       mut_diag_chk.get("status") == "candidate_ready" and diag_llm_calls["n"] == 1
                       and mut_diag_chk.get("diagnosis_tokens") == {"prompt": 800, "completion": 400, "total": 1200}
                       and mut_diag_chk.get("tokens") == {"prompt": 807, "completion": 403, "total": 1210}
                       and isinstance(diag_mjson, dict)
                       and diag_mjson.get("tokens") == mut_diag_chk.get("tokens")
                       and diag_mjson.get("diagnosis_tokens") == mut_diag_chk.get("diagnosis_tokens"),
                       json.dumps({"status": mut_diag_chk.get("status"), "llm": diag_llm_calls["n"],
                                   "diag": mut_diag_chk.get("diagnosis_tokens"), "total": mut_diag_chk.get("tokens")},
                                  ensure_ascii=False)[:500])

                    # 33o) canary 形态门禁：非严格 bool True 的 pass/passed 一律拒判；显式 true / None(not_run) 放行
                    canary_bad_forms = [
                        ("top_false", "false"),
                        ("top_string_false", '"false"'),
                        ("dict_pass_string_false", '{"pass": "false"}'),
                        ("dict_passed_zero", '{"passed": 0}'),
                        ("dict_pass_null", '{"pass": null}'),
                        ("dict_missing_pass_key", '{"ok": true}'),
                    ]
                    canary_bad_seen = []
                    canary_probe_calls = {"n": 0}
                    def _canary_probe_runner(skill_text, case):
                        canary_probe_calls["n"] += 1
                        return runner_base(skill_text, case)
                    cand.write_bytes((cand_fm + "MAGIC_ROUTE\n").encode("utf-8"))
                    live.write_bytes(base_fm.encode("utf-8"))
                    for _cname, _craw in canary_bad_forms:
                        rc_cb, rep_cb = promote(A(min_holdout=0, canary_result=_craw),
                                                offline_runner=_canary_probe_runner)
                        canary_bad_seen.append((_cname, rc_cb, "REJECTED_CANARY" in str(rep_cb.get("decision") or "")))
                    ck("canary_non_strict_true_shapes_all_rejected_without_model_calls",
                       len(canary_bad_seen) == len(canary_bad_forms)
                       and all(rc_cb == 3 and has_can for _nm, rc_cb, has_can in canary_bad_seen)
                       and canary_probe_calls["n"] == 0,
                       json.dumps({"seen": canary_bad_seen, "calls": canary_probe_calls["n"]}, ensure_ascii=False)[:600])
                    canary_pass_seen = []
                    for _cname, _ckw in (("explicit_pass_true", {"canary_result": '{"pass": true}'}),
                                         ("explicit_passed_true", {"canary_result": '{"passed": true}'}),
                                         ("absent_none_not_run", {"canary_result": None})):
                        rc_cg, rep_cg = promote(A(min_holdout=0, **_ckw), offline_runner=runner_base)
                        canary_pass_seen.append((_cname, rc_cg,
                                                 any(isinstance(g, dict) and g.get("stage") == "canary_gate"
                                                     for g in (rep_cg.get("gates") or []))))
                    ck("canary_explicit_true_or_none_not_run_pass_gate",
                       all(rc_cg == 0 and not hit_canary_gate for _nm, rc_cg, hit_canary_gate in canary_pass_seen),
                       json.dumps({"seen": canary_pass_seen}, ensure_ascii=False)[:500])

                    # 33p) V2 dedupe 历史损坏 fail-closed：坏 experiments 行 / 坏 mutation.json 拒判并写 early breaker；缺文件视为空历史
                    fix_saved_globals = {k: globals()[k] for k in ("LEDGER_DIR", "CACHE_DIR", "PREIMAGE_DIR")}
                    try:
                        fix_chain_pass = {"mutation_operator": "V2", "decision": "APPLIED", "applied": True,
                                          "ts": "2026-01-01T00:00:00", "holdout_sha256": "a" * 64,
                                          "gate_relaxed": False, "regression_count": 0,
                                          "experiment_id": "fix-chain-pass", "suite": "fix", "p_value": 0.01,
                                          "v2_body_improvement_verified": True}
                        fix_exp_root = q4_root / "fix_corrupt_exp"
                        fix_exp_ledger = fix_exp_root / "ledger"
                        fix_exp_ledger.mkdir(parents=True, exist_ok=True)
                        (fix_exp_ledger / "experiments.jsonl").write_text("{not-json-history\n", encoding="utf-8")
                        globals()["LEDGER_DIR"] = fix_exp_ledger
                        globals()["CACHE_DIR"] = fix_exp_root / "cache"
                        globals()["PREIMAGE_DIR"] = fix_exp_root / "preimages"
                        fix_exp_llm_calls = {"n": 0}
                        def _fix_exp_call(msgs, cfg, max_tokens, **kw):
                            fix_exp_llm_calls["n"] += 1
                            return (json.dumps({"diagnosis": "x",
                                                "edits": [{"old": "直答。\n", "new": "直答。\nMAGIC_ROUTE\n"}]},
                                               ensure_ascii=False),
                                    {"prompt_tokens": 5, "completion_tokens": 2}, None)
                        globals()["call_llm"] = _fix_exp_call
                        live.write_bytes(base_fm.encode("utf-8"))
                        mut_fix_exp = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 1, 2,
                                                  out_root=tdp / "q4_fix_mut_exp", offline_runner=runner_mut,
                                                  improver_version="V2", v2_features="dedupe")
                        es_fix_exp = mut_fix_exp.get("experiment_summary") or {}
                        fix_exp_recs = []
                        for _ln in (fix_exp_ledger / "experiments.jsonl").read_text(encoding="utf-8").splitlines():
                            try:
                                _rec = json.loads(_ln)
                                if isinstance(_rec, dict):
                                    fix_exp_recs.append(_rec)
                            except Exception:
                                pass
                        _ms_fix_exp = v2_milestone_status([fix_chain_pass, es_fix_exp],
                                                          application_records=[_ms_app("fix-chain-pass")])
                        ck("q4_v2_dedupe_corrupt_experiments_fail_closed_early_record_breaker",
                           mut_fix_exp.get("status") == "rejected_dedupe_history_corrupt"
                           and str(mut_fix_exp.get("decision") or "").startswith("REJECTED_DEDUPE_HISTORY_CORRUPT")
                           and fix_exp_llm_calls["n"] == 0
                           and (mut_fix_exp.get("dedupe") or {}).get("history_corrupt") is True
                           and bool((mut_fix_exp.get("dedupe") or {}).get("history_errors"))
                           and len(fix_exp_recs) == 1
                           and fix_exp_recs[0].get("mutation_operator") == "V2"
                           and str(fix_exp_recs[0].get("decision") or "").startswith("REJECTED_DEDUPE_HISTORY_CORRUPT")
                           and _q4_cost_ok(es_fix_exp)
                           and es_fix_exp.get("eval_tokens") == {"prompt": 0, "completion": 0, "total": 0}
                           and v2_milestone_status([fix_chain_pass], application_records=[_ms_app("fix-chain-pass")])["consecutive_independent_passes"] == 1
                           and _ms_fix_exp.get("consecutive_independent_passes") == 0,
                           json.dumps({"status": mut_fix_exp.get("status"), "decision": mut_fix_exp.get("decision"),
                                       "dedupe": mut_fix_exp.get("dedupe"), "recs": len(fix_exp_recs),
                                       "ms": _ms_fix_exp.get("consecutive_independent_passes")}, ensure_ascii=False)[:700])

                        fix_mut_root = q4_root / "fix_corrupt_mut"
                        fix_mut_ledger = fix_mut_root / "ledger"
                        _bad_mdir = fix_mut_ledger / "mutations" / "demo-skill_bad"
                        _bad_mdir.mkdir(parents=True, exist_ok=True)
                        (_bad_mdir / "mutation.json").write_text("{broken mutation json", encoding="utf-8")
                        globals()["LEDGER_DIR"] = fix_mut_ledger
                        globals()["CACHE_DIR"] = fix_mut_root / "cache"
                        globals()["PREIMAGE_DIR"] = fix_mut_root / "preimages"
                        fix_mut_llm_calls = {"n": 0}
                        def _fix_mut_call(msgs, cfg, max_tokens, **kw):
                            fix_mut_llm_calls["n"] += 1
                            return ("{}", {"prompt_tokens": 5, "completion_tokens": 2}, None)
                        globals()["call_llm"] = _fix_mut_call
                        live.write_bytes(base_fm.encode("utf-8"))
                        mut_fix_mut = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 1, 2,
                                                  out_root=tdp / "q4_fix_mut_bad", offline_runner=runner_mut,
                                                  improver_version="V2", v2_features="dedupe")
                        es_fix_mut = mut_fix_mut.get("experiment_summary") or {}
                        _ms_fix_mut = v2_milestone_status([fix_chain_pass, es_fix_mut],
                                                          application_records=[_ms_app("fix-chain-pass")])
                        ck("q4_v2_dedupe_bad_mutation_json_fail_closed_early_record_breaker",
                           mut_fix_mut.get("status") == "rejected_dedupe_history_corrupt"
                           and str(mut_fix_mut.get("decision") or "").startswith("REJECTED_DEDUPE_HISTORY_CORRUPT")
                           and fix_mut_llm_calls["n"] == 0
                           and "mutation.json" in json.dumps((mut_fix_mut.get("dedupe") or {}).get("history_errors") or [],
                                                            ensure_ascii=False)
                           and es_fix_mut.get("mutation_operator") == "V2"
                           and str(es_fix_mut.get("decision") or "").startswith("REJECTED_DEDUPE_HISTORY_CORRUPT")
                           and _q4_cost_ok(es_fix_mut)
                           and _ms_fix_mut.get("consecutive_independent_passes") == 0,
                           json.dumps({"status": mut_fix_mut.get("status"), "dedupe": mut_fix_mut.get("dedupe")},
                                      ensure_ascii=False)[:600])

                        fix_clean_root = q4_root / "fix_clean_empty"
                        fix_clean_ledger = fix_clean_root / "ledger"
                        fix_clean_ledger.mkdir(parents=True, exist_ok=True)
                        globals()["LEDGER_DIR"] = fix_clean_ledger
                        globals()["CACHE_DIR"] = fix_clean_root / "cache"
                        globals()["PREIMAGE_DIR"] = fix_clean_root / "preimages"
                        globals()["call_llm"] = lambda msgs, cfg, max_tokens, **kw: (
                            json.dumps({"diagnosis": "补 MAGIC_ROUTE 规则",
                                        "edits": [{"old": "直答。\n", "new": "直答。\nMAGIC_ROUTE\n"}],
                                        "expected_effect": "修复"}, ensure_ascii=False),
                            {"prompt_tokens": 4, "completion_tokens": 2}, None)
                        live.write_bytes(base_fm.encode("utf-8"))
                        mut_clean_empty = auto_mutate(sk, suite, "offline-mock", "offline-mock", 1, 1, 2,
                                                      out_root=tdp / "q4_fix_mut_clean", offline_runner=runner_mut,
                                                      improver_version="V2", v2_features="dedupe")
                        ck("q4_v2_dedupe_missing_history_files_treated_as_empty_continue",
                           mut_clean_empty.get("status") == "candidate_ready"
                           and (mut_clean_empty.get("dedupe") or {}).get("history_corrupt") is not True
                           and (mut_clean_empty.get("dedupe") or {}).get("history_candidate_count") == 0,
                           json.dumps({"status": mut_clean_empty.get("status"), "dedupe": mut_clean_empty.get("dedupe")},
                                      ensure_ascii=False)[:500])
                    finally:
                        for _fk, _fv in fix_saved_globals.items():
                            globals()[_fk] = _fv
                finally:
                    for _k, _v in saved_q4_globals.items():
                        globals()[_k] = _v

            finally:
                globals()["call_llm"] = orig_call_llm
        finally:
            globals()["LEDGER_DIR"] = orig_ledger
            globals()["CACHE_DIR"] = orig_cache
            globals()["PREIMAGE_DIR"] = orig_pre

    ck("selftest_restores_globals", globals()["LEDGER_DIR"] == orig_ledger and globals()["CACHE_DIR"] == orig_cache and globals()["PREIMAGE_DIR"] == orig_pre)
    # 33k+) RSI_EVAL_* 环境变量隔离：仅设 LEDGER 时派生 cache/preimage；显式三项覆盖；空串拒绝回退生产
    with tempfile.TemporaryDirectory(prefix="wb_rsi_env_selftest_") as td_env:
        env_root = Path(td_env)
        probe_env = (
            "import json, sys\n"
            f"sys.path.insert(0, {str(HERE)!r})\n"
            "import rsi_eval as r\n"
            "r.append_ledger({'probe': True})\n"
            "print(json.dumps({'L': str(r.LEDGER_DIR), 'C': str(r.CACHE_DIR), 'P': str(r.PREIMAGE_DIR)}))\n"
        )
        clean_env = {k: v for k, v in os.environ.items() if not k.startswith("RSI_EVAL_")}
        clean_env["PYTHONIOENCODING"] = "utf-8"

        def _run_env_probe(extra):
            ev = dict(clean_env)
            ev.update(extra)
            return subprocess.run([sys.executable, "-c", probe_env], env=ev, capture_output=True,
                                  text=True, encoding="utf-8", timeout=30)

        l1 = env_root / "only_ledger"
        p1 = _run_env_probe({"RSI_EVAL_LEDGER_DIR": str(l1)})
        info1 = json.loads(p1.stdout.strip().splitlines()[-1]) if p1.returncode == 0 and p1.stdout.strip() else {}
        l2, c2, p2 = env_root / "l2", env_root / "c2", env_root / "p2"
        pr2 = _run_env_probe({"RSI_EVAL_LEDGER_DIR": str(l2), "RSI_EVAL_CACHE_DIR": str(c2),
                              "RSI_EVAL_PREIMAGE_DIR": str(p2)})
        info2 = json.loads(pr2.stdout.strip().splitlines()[-1]) if pr2.returncode == 0 and pr2.stdout.strip() else {}
        pr3 = _run_env_probe({"RSI_EVAL_LEDGER_DIR": "   "})
        pr_rel = _run_env_probe({"RSI_EVAL_LEDGER_DIR": "relative/ledger"})
        _rel_raises = {}
        for _rel_var in ("RSI_EVAL_LEDGER_DIR", "RSI_EVAL_CACHE_DIR", "RSI_EVAL_PREIMAGE_DIR"):
            _orig_rel_env = os.environ.get(_rel_var)
            try:
                os.environ[_rel_var] = "relative/path"
                try:
                    _env_dir_override(_rel_var)
                    _rel_raises[_rel_var] = False
                except RuntimeError as exc:
                    _rel_raises[_rel_var] = ("absolute path" in str(exc) and "refusing to fall back" in str(exc))
            finally:
                if _orig_rel_env is None:
                    os.environ.pop(_rel_var, None)
                else:
                    os.environ[_rel_var] = _orig_rel_env
        _orig_env_ledger = os.environ.get("RSI_EVAL_LEDGER_DIR")
        _empty_raises = False
        try:
            os.environ["RSI_EVAL_LEDGER_DIR"] = ""
            try:
                _env_dir_override("RSI_EVAL_LEDGER_DIR")
            except RuntimeError as exc:
                _empty_raises = "refusing to fall back" in str(exc)
        finally:
            if _orig_env_ledger is None:
                os.environ.pop("RSI_EVAL_LEDGER_DIR", None)
            else:
                os.environ["RSI_EVAL_LEDGER_DIR"] = _orig_env_ledger
        ck("q4_env_ledger_isolation_and_empty_env_rejected",
           p1.returncode == 0 and info1 == {"L": str(l1), "C": str(l1 / "cache"), "P": str(l1 / "preimages")}
           and (l1 / "runs.jsonl").exists()
           and pr2.returncode == 0 and info2 == {"L": str(l2), "C": str(c2), "P": str(p2)}
           and (l2 / "runs.jsonl").exists()
           and pr3.returncode != 0
           and "set but empty" in ((pr3.stderr or "") + (pr3.stdout or ""))
           and "refusing to fall back" in ((pr3.stderr or "") + (pr3.stdout or ""))
           and _empty_raises,
           json.dumps({"p1": p1.returncode, "info1": info1, "p2": pr2.returncode, "info2": info2,
                       "p3": pr3.returncode, "p3err": (pr3.stderr or "")[-200:], "empty_raises": _empty_raises},
                      ensure_ascii=False)[:600])
        ck("q4_env_relative_paths_rejected",
           pr_rel.returncode != 0
           and "absolute path" in ((pr_rel.stderr or "") + (pr_rel.stdout or ""))
           and "refusing to fall back" in ((pr_rel.stderr or "") + (pr_rel.stdout or ""))
           and len(_rel_raises) == 3 and all(_rel_raises.values()),
           json.dumps({"pr_rel": pr_rel.returncode, "rel": _rel_raises,
                       "err": ((pr_rel.stderr or "") + (pr_rel.stdout or ""))[-200:]},
                      ensure_ascii=False)[:500])


    # 33) 显式人审落盘应用账本 applications.jsonl：真 git 字节校验、幂等/冲突拒绝、合并两条路径与 fail-closed
    with tempfile.TemporaryDirectory(prefix="wb_rsi_apps_selftest_") as td_apps:
        tdp2 = Path(td_apps)
        repo = tdp2 / "repo"
        ledger = tdp2 / "ledger"
        repo.mkdir(parents=True)
        (ledger / "proposals").mkdir(parents=True)

        def _g(args, env=None):
            cp = subprocess.run(
                ["git", "-C", str(repo), "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", *args],
                capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
            if cp.returncode != 0:
                raise RuntimeError(f"git {args} failed: {cp.stderr[:300]}")
            return cp.stdout.strip()

        _g(["init", "-q"])
        skill_paths = {"skill-a": "system/skill-a/SKILL.md",
                       "skill-b": "system/skill-b/SKILL.md",
                       "skill-c": "system/skill-c/SKILL.md"}
        old_a = "---\nname: skill-a\nversion: 1.0.0\n---\nold-a\n"
        old_b = "---\nname: skill-b\nversion: 1.0.0\n---\nold-b\n"
        old_c = "---\nname: skill-c\nversion: 1.0.0\n---\nold-c\n"
        cand_a = old_a.replace("old-a", "new-a-candidate") + "rule-a\n"
        cand_b = old_b.replace("old-b", "new-b-candidate") + "rule-b\n"
        cand_c = old_c.replace("old-c", "new-c-candidate") + "rule-c\n"
        applied_a, applied_b, applied_c = cand_a, cand_b, cand_c
        for rel, content in ((skill_paths["skill-a"], old_a), (skill_paths["skill-b"], old_b),
                             (skill_paths["skill-c"], old_c), ("other.txt", "v1\n")):
            fp = repo / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_bytes(content.encode("utf-8"))
        _g(["add", "-A"])
        _g(["commit", "-q", "-m", "initial skills"])
        (repo / "other.txt").write_bytes(b"v2\n")
        _g(["add", "-A"])
        _g(["commit", "-q", "-m", "non-touch commit"])
        non_touch = _g(["rev-parse", "HEAD"])
        for sk, content in (("skill-a", applied_a), ("skill-b", applied_b), ("skill-c", applied_c)):
            (repo / skill_paths[sk]).write_bytes(content.encode("utf-8"))
        _g(["add", "-A"])
        env_date = os.environ.copy()
        env_date["GIT_AUTHOR_DATE"] = "2020-01-05T10:30:00+08:00"
        env_date["GIT_COMMITTER_DATE"] = "2020-01-05T10:30:00+08:00"
        _g(["commit", "-q", "-m", "human reviewed application"], env=env_date)
        apply_commit = _g(["rev-parse", "HEAD"])
        (repo / skill_paths["skill-a"]).write_bytes((applied_a + "later\n").encode("utf-8"))
        _g(["add", "-A"])
        _g(["commit", "-q", "-m", "later skill-a change"])
        later_commit = _g(["rev-parse", "HEAD"])
        revised_b = cand_b + "human revised guard sentence\n"
        (repo / skill_paths["skill-b"]).write_bytes(revised_b.encode("utf-8"))
        _g(["add", "-A"])
        _g(["commit", "-q", "-m", "human revised skill-b"], env=env_date)
        revised_commit = _g(["rev-parse", "HEAD"])

        fail_entry = {"experiment_id": "V2-EXP-FAIL-APP", "mutation_operator": "V2",
                      "skill": "git-repo-recovery", "suite": "body_v2_git-repo-recovery",
                      "holdout_sha256": "e" * 64, "ts": "2020-01-05T08:00:00",
                      "decision": "REJECTED_HOLDOUT: incomplete run", "applied": False,
                      "gate_relaxed": False, "regression_count": 0, "rollback_status": None}
        prop_decision = "PROPOSED_PASS (holdout 增益达标；未写 live，需 --apply --approve-by 人审落盘)"

        def _prop_entry(eid, skill, holdout, ts):
            return {"experiment_id": eid, "mutation_operator": "V2", "skill": skill,
                    "suite": f"body_v2_{skill}", "holdout_sha256": holdout, "ts": ts,
                    "decision": prop_decision, "applied": False, "gate_relaxed": False,
                    "regression_count": 0, "rollback_status": None, "model": "offline-mock",
                    "responder_model": "offline-mock", "evaluator_version": "test",
                    "evaluator_sha256": "0" * 64}

        e_a = _prop_entry("V2-EXP-APP-A", "skill-a", "1" * 64, "2020-01-05T09:01:00")
        e_b = _prop_entry("V2-EXP-APP-B", "skill-b", "2" * 64, "2020-01-05T09:02:00")
        e_c = _prop_entry("V2-EXP-APP-C", "skill-c", "3" * 64, "2020-01-05T09:03:00")
        base_entries = [fail_entry, e_a, e_b, e_c]
        exp_path = ledger / "experiments.jsonl"
        exp_text = "\n".join(json.dumps(x, ensure_ascii=False) for x in base_entries) + "\n"
        exp_path.write_text(exp_text, encoding="utf-8")
        orig_exp_bytes = exp_path.read_bytes()
        for pname, entry, cand_bytes in (
                ("skill-a_20200105_090100_000_aaaa", e_a, cand_a),
                ("skill-b_20200105_090200_000_bbbb", e_b, cand_b),
                ("skill-c_20200105_090300_000_cccc", e_c, cand_c)):
            pdir = ledger / "proposals" / pname
            pdir.mkdir(parents=True, exist_ok=True)
            (pdir / "candidate_SKILL.md").write_bytes(cand_bytes.encode("utf-8"))
            metrics = {"candidate_sha256": sha256_bytes(cand_bytes.encode("utf-8")),
                       "experiment_summary": dict(entry)}
            (pdir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

        rcA, repA = record_application("V2-EXP-APP-A", apply_commit, "selftest-reviewer",
                                       note="人工核对：落盘字节与候选精确一致", ledger_dir=ledger, repo_root=repo)
        rcB, repB = record_application("V2-EXP-APP-B", apply_commit, "selftest-reviewer",
                                       note="人工核对：落盘字节与候选精确一致", ledger_dir=ledger, repo_root=repo)
        rcC, repC = record_application("V2-EXP-APP-C", apply_commit, "selftest-reviewer",
                                       note="人工核对：落盘字节与候选精确一致", ledger_dir=ledger, repo_root=repo)
        recA, recB, recC = repA.get("record") or {}, repB.get("record") or {}, repC.get("record") or {}
        app_path = ledger / "applications.jsonl"
        app_lines = app_path.read_text(encoding="utf-8").splitlines() if app_path.exists() else []
        ts_order_ok = False
        if recA.get("applied_at"):
            t_app = _v2_parse_ts({"ts": recA["applied_at"]})
            t_fail = _v2_parse_ts({"ts": fail_entry["ts"]})
            t_last_prop = _v2_parse_ts({"ts": e_c["ts"]})
            ts_order_ok = bool(t_app and t_fail and t_last_prop and t_app > t_last_prop and t_app > t_fail)
        ck("applications_recorded_three_schema_git_bytes_ts",
           rcA == 0 and rcB == 0 and rcC == 0
           and repA.get("status") == "recorded" and repB.get("status") == "recorded" and repC.get("status") == "recorded"
           and len(app_lines) == 3 and all(_validate_application_record(json.loads(x)) for x in app_lines)
           and all(rec.get("schema_version") == 1 and rec.get("human_reviewed") is True
                   and rec.get("rollback_status") is None and rec.get("applied_commit") == apply_commit
                   and rec.get("approve_by") == "selftest-reviewer"
                   and isinstance(rec.get("evidence_note"), str) and rec.get("evidence_note")
                   for rec in (recA, recB, recC))
           and recA.get("human_revision") is False and recB.get("human_revision") is False
           and recC.get("human_revision") is False
           and recA.get("candidate_sha256") == sha256_bytes(cand_a.encode("utf-8"))
           and recA.get("applied_sha256") == sha256_bytes(applied_a.encode("utf-8"))
           and recB.get("candidate_sha256") == sha256_bytes(cand_b.encode("utf-8"))
           and recB.get("applied_sha256") == sha256_bytes(applied_b.encode("utf-8"))
           and recC.get("candidate_sha256") == sha256_bytes(cand_c.encode("utf-8"))
           and recC.get("applied_sha256") == sha256_bytes(applied_c.encode("utf-8"))
           and recA.get("applied_at") == "2020-01-05T10:30:00" and ts_order_ok
           and exp_path.read_bytes() == orig_exp_bytes,
           json.dumps({"repA": repA, "repB": repB, "repC": repC, "ts_order_ok": ts_order_ok}, ensure_ascii=False)[:600])

        entries_local = _load_experiment_entries(ledger, repo_root=repo)
        ms_local = v2_milestone_status(entries_local, application_records=_read_application_records(ledger))
        synth_local = [e for e in entries_local
                       if str(e.get("decision", "")).startswith("APPLIED (human-reviewed application at commit ")]
        ck("applications_local_ledger_graduates_three",
           ms_local["graduated"] is True and ms_local["consecutive_independent_passes"] == 3
           and ms_local["proposed_consecutive"] == 3 and ms_local["awaiting_apply"] == []
           and len(synth_local) == 3 and len(entries_local) == len(base_entries) + 3
           and all(e.get("applied_commit") == apply_commit
                   and e.get("decision") == f"APPLIED (human-reviewed application at commit {apply_commit})"
                   and e.get("applied") is True and e.get("ts") == "2020-01-05T10:30:00"
                   for e in synth_local),
           json.dumps({"ms": ms_local, "n": len(entries_local), "synth": len(synth_local)}, ensure_ascii=False)[:500])

        rev_ledger = tdp2 / "rev_ledger"
        shutil.copytree(ledger / "proposals", rev_ledger / "proposals")
        shutil.copy2(exp_path, rev_ledger / "experiments.jsonl")
        rc_rev, rep_rev = record_application("V2-EXP-APP-B", revised_commit, "selftest-reviewer",
                                             note="人工修订：收紧安全守卫", ledger_dir=rev_ledger, repo_root=repo)
        rec_rev = rep_rev.get("record") or {}
        entries_rev = _load_experiment_entries(rev_ledger, repo_root=repo)
        ms_rev = v2_milestone_status(entries_rev, application_records=_read_application_records(rev_ledger))
        ck("p05_applications_human_revision_record_and_breaks_milestone_chain",
           rc_rev == 0 and rec_rev.get("human_revision") is True
           and rec_rev.get("applied_sha256") != rec_rev.get("candidate_sha256")
           and ms_rev["graduated"] is False and ms_rev["consecutive_independent_passes"] == 0
           and any(b.get("reason") == "human_revision" for b in ms_rev.get("chain_breaks", [])),
           json.dumps({"rev": {k: rec_rev.get(k) for k in ("applied_sha256", "candidate_sha256", "human_revision")},
                       "breaks": ms_rev.get("chain_breaks")}, ensure_ascii=False)[:500])

        fresh = tdp2 / "fresh_ledger"
        shutil.copytree(ledger / "proposals", fresh / "proposals")
        shutil.copy2(app_path, fresh / "applications.jsonl")
        entries_fresh = _load_experiment_entries(fresh, repo_root=repo)
        ms_fresh = v2_milestone_status(entries_fresh, application_records=_read_application_records(fresh))
        ck("applications_fresh_clone_fallback_graduates_three",
           not (fresh / "experiments.jsonl").exists()
           and ms_fresh["graduated"] is True and ms_fresh["consecutive_independent_passes"] == 3
           and ms_fresh["proposed_consecutive"] == 3 and ms_fresh["awaiting_apply"] == []
           and len(entries_fresh) == 6,
           json.dumps({"ms": ms_fresh, "n": len(entries_fresh)}, ensure_ascii=False)[:500])

        dup_ledger = tdp2 / "dup_ledger"
        shutil.copytree(ledger / "proposals", dup_ledger / "proposals")
        shutil.copy2(exp_path, dup_ledger / "experiments.jsonl")
        (dup_ledger / "applications.jsonl").write_text("\n".join(app_lines + [app_lines[0]]) + "\n", encoding="utf-8")
        entries_dup = _load_experiment_entries(dup_ledger, repo_root=repo)
        ms_dup = v2_milestone_status(entries_dup, application_records=_read_application_records(dup_ledger))
        synth_dup = [e for e in entries_dup if str(e.get("decision", "")).startswith("APPLIED (human-reviewed application at commit ")]
        ck("applications_duplicate_record_not_double_counted",
           len(synth_dup) == 3 and len(entries_dup) == len(base_entries) + 3
           and ms_dup["graduated"] is True and ms_dup["consecutive_independent_passes"] == 3
           and ms_dup["proposed_consecutive"] == 3 and ms_dup["awaiting_apply"] == [],
           json.dumps({"ms": ms_dup, "n": len(entries_dup), "synth": len(synth_dup)}, ensure_ascii=False)[:500])

        bad_ledger = tdp2 / "bad_ledger"
        shutil.copytree(ledger / "proposals", bad_ledger / "proposals")
        shutil.copy2(exp_path, bad_ledger / "experiments.jsonl")
        base_recA, base_recB, base_recC = (json.loads(x) for x in app_lines[:3])
        bad_rollback = dict(base_recA); bad_rollback["rollback_status"] = "rolled_back"
        bad_reviewed = dict(base_recB); bad_reviewed["human_reviewed"] = False
        bad_sha = dict(base_recC); bad_sha["applied_sha256"] = "not-a-sha"
        unknown_rec = dict(base_recA); unknown_rec["experiment_id"] = "V2-EXP-UNKNOWN-APP"
        bad_lines = [json.dumps(r, ensure_ascii=False) for r in (bad_rollback, bad_reviewed, bad_sha, unknown_rec)]
        (bad_ledger / "applications.jsonl").write_text("\n".join(bad_lines + ["{not-json", "[1,2]"]) + "\n", encoding="utf-8")
        entries_bad = _load_experiment_entries(bad_ledger, repo_root=repo)
        ms_bad = v2_milestone_status(entries_bad, application_records=_read_application_records(bad_ledger))
        ck("applications_rollback_invalid_unknown_fail_closed",
           not _validate_application_record(bad_rollback) and not _validate_application_record(bad_reviewed)
           and not _validate_application_record(bad_sha)
           and len(entries_bad) == len(base_entries)
           and ms_bad["graduated"] is False and ms_bad["consecutive_independent_passes"] == 0
           and ms_bad["proposed_consecutive"] == 3 and len(ms_bad["awaiting_apply"]) == 3,
           json.dumps({"ms": ms_bad, "n": len(entries_bad)}, ensure_ascii=False)[:500])

        forged_ledger = tdp2 / "forged_ledger"
        shutil.copytree(ledger / "proposals", forged_ledger / "proposals")
        shutil.copy2(exp_path, forged_ledger / "experiments.jsonl")
        base_recA, base_recB, base_recC = (json.loads(x) for x in app_lines[:3])
        forged_fake_commit = dict(base_recA)
        forged_fake_commit["applied_commit"] = "a" * 40
        forged_fake_commit["applied_sha256"] = "b" * 64
        forged_non_touch = dict(base_recA)
        forged_non_touch["applied_commit"] = non_touch
        forged_wrong_sha = dict(base_recB)
        forged_wrong_sha["applied_sha256"] = "b" * 64
        forged_wrong_rev = dict(base_recC)
        forged_wrong_rev["human_revision"] = not bool(base_recC["human_revision"])
        forged_recs = (forged_fake_commit, forged_non_touch, forged_wrong_sha, forged_wrong_rev)
        forged_text = "\n".join(json.dumps(r, ensure_ascii=False) for r in forged_recs) + "\n"
        (forged_ledger / "applications.jsonl").write_text(forged_text, encoding="utf-8")
        entries_forged = _load_experiment_entries(forged_ledger, repo_root=repo)
        ms_forged = v2_milestone_status(entries_forged, application_records=_read_application_records(forged_ledger))
        forged_fresh = tdp2 / "forged_fresh_ledger"
        shutil.copytree(ledger / "proposals", forged_fresh / "proposals")
        (forged_fresh / "applications.jsonl").write_text(forged_text, encoding="utf-8")
        entries_forged_fresh = _load_experiment_entries(forged_fresh, repo_root=repo)
        ms_forged_fresh = v2_milestone_status(entries_forged_fresh, application_records=_read_application_records(forged_fresh))
        ck("applications_load_rechecks_git_truth_fail_closed",
           all(_validate_application_record(r) for r in forged_recs)
           and len(entries_forged) == len(base_entries)
           and len(entries_forged_fresh) == 3
           and ms_forged["graduated"] is False and ms_forged["consecutive_independent_passes"] == 0
           and ms_forged["proposed_consecutive"] == 3 and len(ms_forged["awaiting_apply"]) == 3
           and ms_forged_fresh["graduated"] is False
           and ms_forged_fresh["consecutive_independent_passes"] == 0,
           json.dumps({"local": ms_forged, "fresh": ms_forged_fresh,
                       "n_local": len(entries_forged), "n_fresh": len(entries_forged_fresh)},
                      ensure_ascii=False)[:600])

        tz_variants = (
            ("default", None),
            ("explicit_plus08", "2020-01-05T10:30:00+08:00"),
            ("explicit_z", "2020-01-05T02:30:00Z"),
            ("explicit_naive", "2020-01-05T10:30:00"),
        )
        tz_ok = True
        tz_details: dict[str, dict] = {}
        for vname, vat in tz_variants:
            vled = tdp2 / f"tz_ledger_{vname}"
            shutil.copytree(ledger / "proposals", vled / "proposals")
            shutil.copy2(exp_path, vled / "experiments.jsonl")
            vrecs: list[dict] = []
            for eid, note in (("V2-EXP-APP-A", "tz-a"), ("V2-EXP-APP-B", "tz-b"), ("V2-EXP-APP-C", "tz-c")):
                _rc_v, rep_v = record_application(
                    eid, apply_commit, "tz-reviewer", note=note, applied_at=vat,
                    ledger_dir=vled, repo_root=repo)
                vrecs.append(rep_v.get("record") or {})
            ventries = _load_experiment_entries(vled, repo_root=repo)
            vms = v2_milestone_status(ventries, application_records=_read_application_records(vled))
            vsynth = [e for e in ventries
                      if str(e.get("decision", "")).startswith("APPLIED (human-reviewed application at commit ")]
            ok_v = (all(r.get("applied_at") == "2020-01-05T10:30:00" for r in vrecs)
                    and len(vsynth) == 3
                    and all(e.get("ts") == "2020-01-05T10:30:00" for e in vsynth)
                    and vms.get("graduated") is True
                    and vms.get("consecutive_independent_passes") == 3
                    and vms.get("proposed_consecutive") == 3
                    and vms.get("awaiting_apply") == [])
            tz_ok = tz_ok and ok_v
            tz_details[vname] = {"applied_at": [r.get("applied_at") for r in vrecs][:1],
                                 "ts": [e.get("ts") for e in vsynth][:1],
                                 "graduated": vms.get("graduated"),
                                 "passes": vms.get("consecutive_independent_passes")}
        norm_examples = [
            _normalize_applied_at(x, repo, apply_commit)
            for x in ("2026-12-28T13:31:26+08:00", "2026-12-28T05:31:26Z", "2026-12-28T13:31:26")
        ]
        ck("applications_explicit_timezones_normalized_same_as_default",
           tz_ok and norm_examples == ["2026-12-28T13:31:26"] * 3,
           json.dumps({"variants": tz_details, "norm_examples": norm_examples},
                      ensure_ascii=False)[:700])

        rec_for_e1 = dict(base_recA); rec_for_e1["experiment_id"] = "E1"
        base_true = [{"experiment_id": "E1", "skill": "skill-a", "mutation_operator": "V2",
                      "decision": "APPLIED (tested exact bytes published, sha256 verified)", "applied": True,
                      "holdout_sha256": "1" * 64, "ts": "2020-01-05T09:01:00",
                      "regression_count": 0, "gate_relaxed": False, "rollback_status": None}]
        merged_true = _merge_applications(base_true, [rec_for_e1], {}, repo_root=repo)
        ck("applications_skip_synthesis_when_true_applied_exists",
           len(merged_true) == 1
           and merged_true[0]["decision"] == "APPLIED (tested exact bytes published, sha256 verified)"
           and "human_revision_note" not in merged_true[0],
           json.dumps(merged_true, ensure_ascii=False)[:400])

        rc_badfmt, rep_badfmt = record_application("V2-EXP-APP-A", "abc123", "rev", ledger_dir=ledger, repo_root=repo)
        rc_missing, rep_missing = record_application("V2-EXP-APP-A", "f" * 40, "rev", ledger_dir=ledger, repo_root=repo)
        rc_nontouch, rep_nontouch = record_application("V2-EXP-APP-A", non_touch, "rev", ledger_dir=ledger, repo_root=repo)
        rc_unknown, rep_unknown = record_application("V2-EXP-NO-SUCH", apply_commit, "rev", ledger_dir=ledger, repo_root=repo)
        rc_fail, rep_fail = record_application("V2-EXP-FAIL-APP", apply_commit, "rev", ledger_dir=ledger, repo_root=repo)
        ck("record_application_rejects_bad_commit_non_touch_unknown_ineligible",
           rc_badfmt != 0 and rep_badfmt.get("status") == "rejected"
           and rc_missing != 0 and rep_missing.get("status") == "rejected"
           and rc_nontouch != 0 and "does not modify" in str(rep_nontouch.get("error", ""))
           and rc_unknown != 0 and "unknown experiment" in str(rep_unknown.get("error", ""))
           and rc_fail != 0 and rep_fail.get("status") == "rejected",
           json.dumps({"badfmt": rep_badfmt, "missing": rep_missing, "nontouch": rep_nontouch,
                       "unknown": rep_unknown, "fail": rep_fail}, ensure_ascii=False)[:600])

        lines_before = app_path.read_text(encoding="utf-8").splitlines()
        rc_idem, rep_idem = record_application("V2-EXP-APP-A", apply_commit, "selftest-reviewer",
                                               ledger_dir=ledger, repo_root=repo)
        rc_conf, rep_conf = record_application("V2-EXP-APP-A", later_commit, "selftest-reviewer",
                                               ledger_dir=ledger, repo_root=repo)
        lines_after = app_path.read_text(encoding="utf-8").splitlines()
        ck("record_application_idempotent_and_conflict_rejects_different_commit",
           rc_idem == 0 and rep_idem.get("status") == "idempotent"
           and rc_conf != 0 and rep_conf.get("status") == "conflict"
           and len(lines_after) == 3 and lines_before == lines_after,
           json.dumps({"idem": rep_idem, "conf": rep_conf, "lines": len(lines_after)}, ensure_ascii=False)[:400])

        # 33q) SF-5：伪造/陈旧 applied 台账（git 真相不回配）不得入毕业链；真实记录 git 复核通过
        _forged_sha = sha256_bytes(b"forged bytes never committed in this repo")
        _forged_entry = {"experiment_id": "V2-EXP-APP-A", "mutation_operator": "V2",
                         "decision": "APPLIED", "applied": True, "skill": "skill-a",
                         "holdout_sha256": "1" * 64, "ts": "2020-01-05T09:01:00",
                         "regression_count": 0, "gate_relaxed": False, "rollback_status": None}
        _forged_app = {"experiment_id": "V2-EXP-APP-A", "skill": "skill-a",
                       "candidate_sha256": _forged_sha, "applied_sha256": _forged_sha,
                       "applied_commit": apply_commit, "applied_at": "2020-01-05T10:30:00+00:00",
                       "human_reviewed": False, "human_revision": False, "approve_by": "selftest-forger"}
        _ms_forged = v2_milestone_status([_forged_entry], application_records=[_forged_app], repo_root=repo)
        _real_apps = _read_application_records(ledger)
        _ms_realgit = v2_milestone_status([_forged_entry], application_records=_real_apps, repo_root=repo)
        ck("sf5_forged_or_stale_applied_record_blocked_from_graduation_chain_with_git_truth",
           _ms_forged.get("consecutive_independent_passes") == 0
           and _ms_forged.get("graduated") is False
           and any(br.get("reason") == "application_git_truth_mismatch" for br in _ms_forged.get("chain_breaks", []))
           and _ms_realgit.get("consecutive_independent_passes") == 1
           and _ms_realgit.get("chain_breaks") == [],
           json.dumps({"forged_breaks": [br.get("reason") for br in _ms_forged.get("chain_breaks", [])],
                       "real_passes": _ms_realgit.get("consecutive_independent_passes"),
                       "real_breaks": _ms_realgit.get("chain_breaks")}, ensure_ascii=False)[:500])

        # 34) P1-9 rollback：dry-run 零改动预览 / --apply 写台账+字节回滚 / preimage prune 只留最近 5
        _apps_before_rb = app_path.read_bytes()
        _exp_before_rb = exp_path.read_bytes()
        import contextlib as _cl, io as _io
        rb_dry_args = types.SimpleNamespace(experiment_id="V2-EXP-APP-A", skill=None, reason="selftest dry run",
                                            apply=False, prune_preimages=False,
                                            ledger_dir=str(ledger), repo_root=str(repo))
        _buf_rb = _io.StringIO()
        with _cl.redirect_stdout(_buf_rb):
            rc_rb_dry = cmd_rollback(rb_dry_args)
        _rb_dry_out = _buf_rb.getvalue()
        ck("rollback_dry_run_plans_checkout_and_keeps_ledger_unchanged",
           rc_rb_dry == 0 and "git checkout" in _rb_dry_out and '"mode": "dry_run"' in _rb_dry_out
           and app_path.read_bytes() == _apps_before_rb and exp_path.read_bytes() == _exp_before_rb
           and not any(json.loads(x).get("rollback_status") for x in app_path.read_text(encoding="utf-8").splitlines() if x.strip()),
           _rb_dry_out[-400:])
        rb_conf_args = types.SimpleNamespace(experiment_id="V2-EXP-APP-A", skill="skill-b", reason="selftest conflict",
                                             apply=False, prune_preimages=False,
                                             ledger_dir=str(ledger), repo_root=str(repo))
        _buf_cf = _io.StringIO()
        with _cl.redirect_stdout(_buf_cf):
            rc_rb_conf = cmd_rollback(rb_conf_args)
        _rb_conf_out = _buf_cf.getvalue()
        rb_agree_args = types.SimpleNamespace(experiment_id="V2-EXP-APP-A", skill="skill-a", reason="selftest agree",
                                              apply=False, prune_preimages=False,
                                              ledger_dir=str(ledger), repo_root=str(repo))
        _buf_ag = _io.StringIO()
        with _cl.redirect_stdout(_buf_ag):
            rc_rb_agree = cmd_rollback(rb_agree_args)
        _rb_agree_out = _buf_ag.getvalue()
        ck("rollback_conflicting_locators_rejected_and_agreeing_locators_plan_single",
           rc_rb_conf == 4 and "conflicting_locators_no_single_match" in _rb_conf_out and '"matched": 0' in _rb_conf_out
           and rc_rb_agree == 0 and '"matched": 1' in _rb_agree_out and '"mode": "dry_run"' in _rb_agree_out
           and app_path.read_bytes() == _apps_before_rb,
           _rb_conf_out[-300:])
        rb_drift_args = types.SimpleNamespace(experiment_id="V2-EXP-APP-A", skill=None, reason="selftest drift",
                                              apply=True, prune_preimages=False,
                                              ledger_dir=str(ledger), repo_root=str(repo))
        _buf_df = _io.StringIO()
        with _cl.redirect_stdout(_buf_df):
            rc_rb_drift = cmd_rollback(rb_drift_args)
        _rb_drift_out = _buf_df.getvalue()
        ck("rollback_apply_rejects_git_truth_drift_without_touching_path",
           rc_rb_drift == 4 and "git_truth_drifted_head_moved_since_application" in _rb_drift_out
           and (repo / skill_paths["skill-a"]).read_bytes() == (applied_a + "later\n").encode("utf-8")
           and app_path.read_bytes() == _apps_before_rb,
           _rb_drift_out[-300:])
        (repo / skill_paths["skill-c"]).write_bytes("uncommitted dirty edit\n".encode("utf-8"))
        rb_dirty_args = types.SimpleNamespace(experiment_id="V2-EXP-APP-C", skill=None, reason="selftest dirty",
                                              apply=True, prune_preimages=False,
                                              ledger_dir=str(ledger), repo_root=str(repo))
        _buf_dy = _io.StringIO()
        with _cl.redirect_stdout(_buf_dy):
            rc_rb_dirty = cmd_rollback(rb_dirty_args)
        _rb_dirty_out = _buf_dy.getvalue()
        _dirty_blocked_ok = (rc_rb_dirty == 4 and "working_tree_dirty_for_path" in _rb_dirty_out
                             and (repo / skill_paths["skill-c"]).read_bytes() == "uncommitted dirty edit\n".encode("utf-8"))
        (repo / skill_paths["skill-c"]).write_bytes(applied_c.encode("utf-8"))
        rb_apply_args = types.SimpleNamespace(experiment_id="V2-EXP-APP-C", skill=None, reason="selftest rollback",
                                              apply=True, prune_preimages=False,
                                              ledger_dir=str(ledger), repo_root=str(repo))
        _buf_rb2 = _io.StringIO()
        with _cl.redirect_stdout(_buf_rb2):
            rc_rb_apply = cmd_rollback(rb_apply_args)
        rb_app_recs = [json.loads(x) for x in app_path.read_text(encoding="utf-8").splitlines() if x.strip()]
        rb_rec_c = next((r for r in rb_app_recs if r.get("experiment_id") == "V2-EXP-APP-C"), {})
        rb_breaker = [e for e in [json.loads(x) for x in exp_path.read_text(encoding="utf-8").splitlines() if x.strip()]
                      if str(e.get("decision", "")).startswith("ROLLED_BACK")]
        ck("rollback_apply_reverts_bytes_and_writes_rollback_status",
           _dirty_blocked_ok and rc_rb_apply == 0 and rb_rec_c.get("rollback_status") == "ROLLED_BACK"
           and bool(rb_rec_c.get("rolled_back_at")) and rb_rec_c.get("reason") == "selftest rollback"
           and (repo / skill_paths["skill-c"]).read_bytes() == old_c.encode("utf-8")
           and len(rb_breaker) >= 1 and rb_breaker[0].get("experiment_id") == "V2-EXP-APP-C",
           json.dumps({"rb": rb_rec_c.get("rollback_status"), "reason": rb_rec_c.get("reason"),
                       "breaker": [e.get("decision") for e in rb_breaker]}, ensure_ascii=False)[:400])
        pre_rb = tdp2 / "prune_ledger"
        pre_rb.mkdir()
        (pre_rb / "applications.jsonl").write_text("", encoding="utf-8")
        pre_dir = pre_rb / "preimages"
        pre_dir.mkdir()
        for i in range(8):
            ent = pre_dir / f"skill_i_{i}"
            ent.mkdir()
            age = (8 - i) * 3600
            os.utime(ent, (time.time() - age, time.time() - age))
        rb_prune_args = types.SimpleNamespace(experiment_id="V2-EXP-NO-SUCH", skill=None, reason="selftest prune",
                                              apply=True, prune_preimages=True,
                                              ledger_dir=str(pre_rb), repo_root=str(repo))
        rc_rb_prune = cmd_rollback(rb_prune_args)
        left = sorted(p.name for p in pre_dir.iterdir())
        ck("rollback_prune_preimages_keeps_recent_5",
           rc_rb_prune == 0 and left == ["skill_i_3", "skill_i_4", "skill_i_5", "skill_i_6", "skill_i_7"],
           json.dumps(left))

    # P0 回归：train/val 诊断阶段出现 HTTP 429 / infra error 时不得误判为 saturated_no_visible_failure，也不得继续调 proposer
    with tempfile.TemporaryDirectory(prefix="rsi_st_infra_") as tdi:
        tdi = Path(tdi)
        sdir = tdi / "skill-infra"
        sdir.mkdir()
        (sdir / "SKILL.md").write_text(
            "---\nname: skill-infra\nversion: 1.0.0\nmodule: EI\nmodules: [EI]\n"
            "description: 演示技能。适用：测试诊断报错分离。不适用：无关任务。\n---\n# skill-infra\n正文。\n",
            encoding="utf-8",
        )
        su = tdi / "suite_infra"
        su.mkdir()
        (su / "spec.json").write_text(json.dumps({"context_mode": "body_only", "max_tokens": 512}), encoding="utf-8")
        (su / "train.json").write_text(json.dumps([{"id": "t1", "prompt": "p1", "fields": ["ans"], "expected": {"ans": "ok"}}]), encoding="utf-8")
        (su / "val.json").write_text(json.dumps([{"id": "v1", "prompt": "p2", "fields": ["ans"], "expected": {"ans": "ok"}}]), encoding="utf-8")
        (su / "holdout.json").write_text(json.dumps([{"id": "h1", "prompt": "p3", "fields": ["ans"], "expected": {"ans": "ok"}}]), encoding="utf-8")
        proposer_calls = {"n": 0}
        orig_call_llm = globals()["call_llm"]
        orig_load_cfg = globals()["load_model_cfg"]
        def _fake_load_cfg(mid, mj=None):
            return {"id": mid, "baseUrl": "http://127.0.0.1:0", "apiKey": "fake"}
        def _err_call_llm(messages, cfg, max_tokens=1600, timeout=60, temperature=0.0):
            joined = " ".join(str(m.get("content", "")) for m in messages if isinstance(m, dict))
            if "edits" in joined and "SKILL.md" in joined:
                proposer_calls["n"] += 1
            return (None, {"prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 1}, "HTTP 429: insufficient_quota")
        globals()["load_model_cfg"] = _fake_load_cfg
        globals()["call_llm"] = _err_call_llm
        try:
            rep_inf = auto_mutate(sdir, su, "fake-model", workers=1, mutation_level="V1", out_root=tdi / "out")
        finally:
            globals()["call_llm"] = orig_call_llm
            globals()["load_model_cfg"] = orig_load_cfg
        ck("p0_diagnosis_infra_error_not_saturated_and_skips_proposer",
           rep_inf.get("status") == "infra_error"
           and "429" in str(rep_inf.get("last_error") or "")
           and len(rep_inf.get("infra_errors") or []) == 2
           and proposer_calls["n"] == 0,
           json.dumps({"status": rep_inf.get("status"), "last_error": rep_inf.get("last_error"),
                       "infra_n": len(rep_inf.get("infra_errors") or []), "proposer_calls": proposer_calls["n"]}, ensure_ascii=False))

    # ================= 2026-12-30 阶段 A 新增离线自测（零外部 API） =================
    with tempfile.TemporaryDirectory(prefix="wb_rsi_pa_st_") as tda:
        pa_root = Path(tda)
        pa_live = (
            "---\nname: pa-skill\ndescription: 测试分类能力。适用：分类场景。不适用：闲聊。\n"
            "version: 1.0.0\nmodule: VI\nmodules: VI\n---\n# pa-skill\n"
            "## 步骤\n- 步骤 1：先检查输入场景编号并做前置校验\n- RULE t0 = K0\n- RULE t1 = K1\n"
            "- RULE v0 = K4\n- RULE v1 = K5\n- RULE h0 = K8\n- RULE h1 = K9\n- 若输入不在表内则查流程表\n"
            "- 步骤 2：核对场景边界与排除条件\n- 步骤 3：检查字段枚举字面写法是否一致\n"
            "- 步骤 4：若字段缺失则按退出条件补查\n- 步骤 5：复核全部输出字段名称完整\n"
            "- 步骤 6：确认 JSON 结构合法无多余解释\n- 步骤 7：记录校验结论供后续追溯\n"
        )
        pa_vocab = {
            "t": ["仓库审计清理冗余备份目录", "磁盘配额告警定位缓存目录", "离线脚本执行权限校验流程", "代码仓库历史分叉回退策略"],
            "v": ["用户请求导出通讯录敏感字段", "第三方插件索取环境变量密钥", "日志上报附带身份识别信息", "自动化脚本修改系统启动项"],
            "h": ["数据库迁移中途断电恢复方案", "容器镜像签名验证失败处置", "消息队列积压消费延迟治理", "微服务网关证书轮换灰度发布",
                  "分布式锁续期失败业务降级", "对象存储跨区域复制一致性", "搜索引擎分片脑裂数据对齐", "缓存穿透布隆过滤器误判率",
                  "负载均衡会话粘滞摘除节点", "冷数据归档生命周期转换", "消息投递重复幂等键校验", "容器资源限额突发扩容策略"],
        }
        pa_split_keys = {
            "t": ["t0", "t1", "t2", "t3"], "v": ["v0", "v1", "v2", "v3"],
            "h": [f"h{i}" for i in range(12)],
        }
        pa_gt = {}
        for _pre, _ks in pa_split_keys.items():
            for _i, _k in enumerate(_ks):
                pa_gt[_k] = f"K{ {'t': 0, 'v': 4, 'h': 8}[_pre] + _i }"
        pa_suite = pa_root / "suite_pa"
        pa_suite.mkdir()
        save_json(pa_suite / "spec.json", {"context_mode": "body_only", "max_tokens": 2048})
        for _sp, _pre in (("train", "t"), ("val", "v"), ("holdout", "h")):
            save_json(pa_suite / f"{_sp}.json", [
                {"id": pa_split_keys[_pre][_i], "prompt": pa_vocab[_pre][_i],
                 "fields": ["code"], "expected": {"code": pa_gt[pa_split_keys[_pre][_i]]},
                 "field_types": {"code": "string"}}
                for _i in range(len(pa_split_keys[_pre]))
            ])
        ck("pa_suite_audit_clean_body_only", audit_suite(pa_suite)["pass"], str(audit_suite(pa_suite)["reasons"]))

        pa_sk = pa_root / "pa-skill"
        pa_sk.mkdir()
        (pa_sk / "SKILL.md").write_bytes(pa_live.encode("utf-8"))

        def pa_runner(skill_text, case):
            cid = case["id"]
            m = dict(re.findall(r"RULE\s+([tvh]\d+)\s*=\s*([A-Z0-9]+)", skill_text))
            return json.dumps({"code": m.get(cid, "UNKNOWN")}, ensure_ascii=False), {"prompt_tokens": 30, "completion_tokens": 5}

        # A1) 前缀对齐：body_only 同一技能所有题的 system 前缀字节完全一致，变量仅在 user
        m1 = build_messages(pa_live, load_json(pa_suite / "train.json")[0], load_json(pa_suite / "spec.json"))
        m2 = build_messages(pa_live, load_json(pa_suite / "train.json")[1], load_json(pa_suite / "spec.json"))
        m3 = build_messages(pa_live, load_json(pa_suite / "val.json")[0], load_json(pa_suite / "spec.json"))
        _, body_only_st = split_frontmatter(pa_live)
        ck("pa_prefix_alignment_system_invariant_skill_first",
           m1[0] == m2[0] == m3[0] and m1[1] != m2[1] and body_only_st.strip() in m1[0]["content"]
           and all(c["prompt"] not in m1[0]["content"] for c in load_json(pa_suite / "train.json")))

        # A2) 共享只读基线缓存：跨臂复用基线 0 新调用；候选永不写共享缓存
        saved_cache_dir = globals()["CACHE_DIR"]
        saved_call_llm = globals()["call_llm"]
        saved_load_cfg = globals()["load_model_cfg"]
        bc_shared = pa_root / "shared_baseline_cache"
        armA_cache = pa_root / "armA_cache"
        armB_cache = pa_root / "armB_cache"
        api_calls = {"n": 0}
        def pa_http_fake(msgs, cfg, max_tokens, **kw):
            api_calls["n"] += 1
            u = "UNKNOWN"
            content = "\n".join(str(x.get("content", "")) for x in msgs)
            # find which case prompt this is
            cid = None
            for k, p in [(c["id"], c["prompt"]) for sp in ("train", "val", "holdout") for c in load_json(pa_suite / f"{sp}.json")]:
                if p in content:
                    cid = k
                    break
            m = dict(re.findall(r"RULE\s+([tvh]\d+)\s*=\s*([A-Z0-9]+)", content))
            val = m.get(cid, "UNKNOWN")
            return json.dumps({"code": val}, ensure_ascii=False), {"prompt_tokens": 100, "completion_tokens": 10}, None

        try:
            globals()["CACHE_DIR"] = armA_cache
            globals()["call_llm"] = pa_http_fake
            globals()["load_model_cfg"] = lambda mid, mj=None: {"id": mid, "url": "http://offline.invalid/v1", "apiKey": "x"}
            live_sha_pa = sha256_bytes(pa_live.encode("utf-8"))
            r_ba = run_suite_cases(pa_live, pa_suite, "train", "pa-mock-model", 2, use_cache=True,
                                   baseline_cache_dir=bc_shared, expected_baseline_sha=live_sha_pa)
            n_after_a = api_calls["n"]
            globals()["CACHE_DIR"] = armB_cache
            r_bb = run_suite_cases(pa_live, pa_suite, "train", "pa-mock-model", 2, use_cache=True,
                                   baseline_cache_dir=bc_shared, expected_baseline_sha=live_sha_pa)
            n_after_b = api_calls["n"]
            bc_files_before = len(list(bc_shared.glob("*.json")))
            cand_pa_txt = pa_live.replace("- RULE t1 = K1", "- RULE t1 = K1\n- RULE t2 = K2")
            r_cand = run_suite_cases(cand_pa_txt, pa_suite, "train", "pa-mock-model", 2, use_cache=True,
                                     baseline_cache_dir=bc_shared, expected_baseline_sha=live_sha_pa)
            bc_files_after = len(list(bc_shared.glob("*.json")))
            cand_in_bc = len(list(bc_shared.glob("*.json")))
            cand_in_b = len(list(armB_cache.glob("*.json")))
            ck("pa_shared_baseline_cache_shared_by_arms_candidate_isolated",
               n_after_a == 4 and n_after_b == n_after_a and r_bb.get("from_cache") is True
               and r_bb.get("tokens", {}).get("total") == 0 and r_ba.get("pass_rate") == 0.5
               and bc_files_before == 1 and bc_files_after == 1 and cand_in_bc == 1 and cand_in_b >= 1
               and r_cand.get("cache_scope") is None and r_cand["passed"] >= 3,
               json.dumps({"nA": n_after_a, "nB": n_after_b, "bc_files": bc_files_after, "b_files": cand_in_b}, ensure_ascii=False))
        finally:
            globals()["CACHE_DIR"] = saved_cache_dir
            globals()["call_llm"] = saved_call_llm
            globals()["load_model_cfg"] = saved_load_cfg

        # A3) 报错重试：瞬时错误重试恢复；429 绝不重试
        retry_state = {"calls_by_case": collections.Counter()}
        def pa_flaky_fake(msgs, cfg, max_tokens, **kw):
            content = msgs[1]["content"]
            cid = "t0" if "仓库审计" in content else ("t1" if "磁盘配额" in content else ("t2" if "离线脚本" in content else "t3"))
            retry_state["calls_by_case"][cid] += 1
            n_c = retry_state["calls_by_case"][cid]
            if cid == "t1":
                return None, {"prompt_tokens": 50, "completion_tokens": 0}, "HTTP 429: insufficient_quota"
            if cid == "t3" and n_c == 1:
                return None, {"prompt_tokens": 50, "completion_tokens": 10}, "TimeoutError: timed out"
            return json.dumps({"code": pa_gt.get(cid, "K1") if cid in ("t0", "t1", "t3") else "UNKNOWN"}, ensure_ascii=False), {"prompt_tokens": 50, "completion_tokens": 10}, None

        try:
            globals()["CACHE_DIR"] = pa_root / "retry_cache"
            globals()["call_llm"] = pa_flaky_fake
            globals()["load_model_cfg"] = lambda mid, mj=None: {"id": mid, "url": "http://offline.invalid/v1", "apiKey": "x"}
            r_flaky = run_suite_cases(pa_live, pa_suite, "train", "pa-flaky-model", 4, use_cache=False,
                                      error_retries=2)
            ck("pa_error_retry_recovers_timeout_never_retries_429",
               r_flaky["errors"] == 1 and retry_state["calls_by_case"]["t3"] == 2
               and retry_state["calls_by_case"]["t1"] == 1 and retry_state["calls_by_case"]["t0"] == 1
               and r_flaky.get("error_retries_used", 0) >= 1,
               json.dumps({"errs": r_flaky["errors"], "calls": dict(retry_state["calls_by_case"])}, ensure_ascii=False))
        finally:
            globals()["CACHE_DIR"] = saved_cache_dir
            globals()["call_llm"] = saved_call_llm
            globals()["load_model_cfg"] = saved_load_cfg

        # A4) 预算熔断：run_suite_cases 超额即停；promote 预算耗尽不碰 holdout
        def pa_expensive_fake(msgs, cfg, max_tokens, **kw):
            return json.dumps({"code": "UNKNOWN"}), {"prompt_tokens": 200, "completion_tokens": 20}, None
        try:
            globals()["call_llm"] = pa_expensive_fake
            globals()["load_model_cfg"] = lambda mid, mj=None: {"id": mid, "url": "http://offline.invalid/v1", "apiKey": "x"}
            bt_small = BudgetTracker(100)
            r_bud = run_suite_cases(pa_live, pa_suite, "train", "pa-budget-model", 1, use_cache=False,
                                    budget_tracker=bt_small, error_retries=0)
            ck("pa_run_suite_budget_circuit_breaker_stops_remaining_calls",
               bt_small.spent >= 100 and r_bud.get("budget_aborted") is True and r_bud["errors"] >= 3,
               json.dumps({"spent": bt_small.spent, "errs": r_bud["errors"]}, ensure_ascii=False))
        finally:
            globals()["call_llm"] = saved_call_llm

        # A5) V2 selfcheck：把原本通过现失败的题回喂 mutate 修复（≤2轮），全程不碰 holdout
        h_eval_during_mutate = []
        def pa_runner_track(skill_text, case):
            if str(case["id"]).startswith("h"):
                h_eval_during_mutate.append((case["id"], sha256_bytes(skill_text.encode("utf-8"))[:8]))
            return pa_runner(skill_text, case)

        # candidate A1: 修好 t2，但弄坏 t0 -> 自查第1轮应回喂 t0 修复
        def fake_proposer_selfcheck(msgs, cfg, max_tokens, **kw):
            joined = "\n".join(str(m.get("content", "")) for m in msgs)
            if "自查保护回喂" in joined:
                edits = [{"old": "- RULE t0 = BAD", "new": "- RULE t0 = K0"}]
            else:
                edits = [{"old": "- RULE t0 = K0", "new": "- RULE t0 = BAD"},
                         {"old": "- 若输入不在表内则查流程表", "new": "- 若输入不在表内则查流程表\n- RULE t2 = K2\n- 步骤 2 复核分类结果"}]
            return json.dumps({"diagnosis": "mock", "edits": edits}, ensure_ascii=False), {"prompt_tokens": 200, "completion_tokens": 50}, None

        saved_ledger_dir = globals()["LEDGER_DIR"]
        saved_cache_dir2 = globals()["CACHE_DIR"]
        try:
            globals()["LEDGER_DIR"] = pa_root / "iso_ledger_a5"
            globals()["CACHE_DIR"] = pa_root / "iso_cache_a5"
            globals()["call_llm"] = fake_proposer_selfcheck
            globals()["load_model_cfg"] = lambda mid, mj=None: {"id": mid, "url": "http://offline.invalid/v1", "apiKey": "x"}
            mut_sc = auto_mutate(pa_sk, pa_suite, "pa-mock-model", workers=2, max_attempts=2, max_edits=3,
                                 mutation_level="V2", offline_runner=pa_runner_track,
                                 improver_version="V2", v2_features="selfcheck")
            cand_sc_txt = Path(mut_sc["candidate_path"]).read_text(encoding="utf-8") if mut_sc.get("candidate_path") else ""
            ck("pa_v2_selfcheck_repairs_regression_visible_only",
               mut_sc.get("status") == "candidate_ready"
               and mut_sc.get("selfcheck", {}).get("rounds_run", 0) >= 1
               and mut_sc.get("selfcheck", {}).get("final_losses") == 0
               and mut_sc.get("selfcheck", {}).get("final_net_gain", 0) >= 1
               and "- RULE t0 = K0" in cand_sc_txt and "- RULE t2 = K2" in cand_sc_txt
               and len(h_eval_during_mutate) == 0
               and mut_sc.get("selfcheck", {}).get("holdout_touched") is False,
               json.dumps({"status": mut_sc.get("status"), "sc": {k: v for k, v in (mut_sc.get("selfcheck") or {}).items() if k != "history"},
                           "h_calls": len(h_eval_during_mutate)}, ensure_ascii=False)[:600])
        finally:
            globals()["LEDGER_DIR"] = saved_ledger_dir
            globals()["CACHE_DIR"] = saved_cache_dir
            globals()["call_llm"] = saved_call_llm

        # A6) V2 select3 + selfcheck：3 选 1 只按可见集净增挑最优 → promote 只判一次 holdout 且门禁照常
        def fake_proposer_select3(msgs, cfg, max_tokens, **kw):
            joined = "\n".join(str(m.get("content", "")) for m in msgs)
            if "- RULE t2 = K2" in joined and "- RULE t0 = BAD" in joined and "自查保护回喂" in joined:
                edits = [{"old": "- RULE t0 = BAD", "new": "- RULE t0 = K0"}]
            elif "pool_sibling" in joined or "[候选池多样性" in joined:
                # distinguish pool slot by existing collected count in note
                mm = re.search(r"候选池多样性\s*(\d+)/(\d+)", joined)
                slot = int(mm.group(1)) if mm else 1
                if slot == 1:
                    edits = [{"old": "- RULE t0 = K0", "new": "- RULE t0 = BAD"},
                             {"old": "- 若输入不在表内则查流程表", "new": "- 若输入不在表内则查流程表\n- RULE t2 = K2"}]
                elif slot == 2:
                    edits = [{"old": "- 步骤 7：记录校验结论供后续追溯",
                              "new": "- 步骤 7：记录校验结论供后续追溯；补充映射 RULE t2=K2、RULE v2=K6\n- 补充映射二 RULE h2=K10、RULE h3=K11、RULE h4=K12、RULE h5=K13、RULE h6=K14、RULE h7=K15"}]
                else:
                    edits = [{"old": "- 若输入不在表内则查流程表",
                              "new": "- 若输入不在表内则查流程表\n- 分支：核对 t3 编码表\n- RULE t3 = K3"}]
            else:
                edits = [{"old": "- 若输入不在表内则查流程表", "new": "- 若输入不在表内则查流程表\n- RULE t2 = K2"}]
            return json.dumps({"diagnosis": "mock-s3", "edits": edits}, ensure_ascii=False), {"prompt_tokens": 200, "completion_tokens": 60}, None

        cand_h_calls = []
        def pa_runner_promote_track(skill_text, case):
            if str(case["id"]).startswith("h"):
                cand_h_calls.append((case["id"], sha256_bytes(skill_text.encode("utf-8"))[:8]))
            return pa_runner(skill_text, case)

        import types as _types
        saved_ledger_dir2 = globals()["LEDGER_DIR"]
        saved_cache_dir3 = globals()["CACHE_DIR"]
        try:
            globals()["LEDGER_DIR"] = pa_root / "iso_ledger_a6"
            globals()["CACHE_DIR"] = pa_root / "iso_cache_a6"
            globals()["call_llm"] = fake_proposer_select3
            globals()["load_model_cfg"] = lambda mid, mj=None: {"id": mid, "url": "http://offline.invalid/v1", "apiKey": "x"}
            h_before = len(h_eval_during_mutate)
            mut_s3 = auto_mutate(pa_sk, pa_suite, "pa-mock-model", workers=2, max_attempts=3, max_edits=10,
                                 mutation_level="V2", offline_runner=pa_runner_track,
                                 improver_version="V2", v2_features="dedupe,select3,selfcheck")
            cand_s3_txt = Path(mut_s3["candidate_path"]).read_text(encoding="utf-8") if mut_s3.get("candidate_path") else ""
            sel_ok = (mut_s3.get("status") == "candidate_ready" and len(mut_s3.get("candidate_pool") or []) == 3
                      and mut_s3.get("selection", {}).get("selected_sha256") == mut_s3.get("candidate_sha256")
                      and "RULE v2=K6" in cand_s3_txt and "- RULE t0 = K0" in cand_s3_txt)
            # candidate 对 h2..h7 有 6 个净胜 → holdout p=0.03125 < 0.05 且 lost=0 应通过（默认 dry-run）
            pa_args = _types.SimpleNamespace(
                skill_dir=str(pa_sk), candidate=str(mut_s3.get("candidate_path") or pa_sk / "SKILL.md"),
                suite=str(pa_suite), model="pa-mock-model", workers=2, alpha=0.05, max_lost=0, min_net_gain=1,
                val_max_lost=0, val_min_net_gain=-99, retention_min=0.8, max_growth=0.2, gate_split="val",
                apply=False, approve_by=None, answer_model_label=None, baseline_answers=None, candidate_answers=None,
                experiment_id="PA-SEL3-EXP1", mutation_level="V2", improver_version="V2",
                v2_features="dedupe,critic,selfcheck,select3", seed_id="pa-seed-1",
                initial_commit_sha=None, final_commit_sha=None, canary_result={"pass": True},
                mutation_report=mut_s3, mutate_tokens=mut_s3.get("tokens"), mutate_wall_clock_sec=mut_s3.get("wall_clock_sec"),
                hypothesis="selfcheck+select3", strict_holdout=False, min_holdout=12, num_comparisons=1, gate_relaxed=False,
            )
            cand_h_calls.clear()
            rc_s3, rep_s3 = promote(pa_args, offline_runner=pa_runner_promote_track)
            cand_h_uniq = len({x[0] for x in cand_h_calls if x[1] == sha256_bytes(cand_s3_txt.encode("utf-8"))[:8]})
            ck("pa_v2_select3_picks_best_visible_and_holdout_once_strict_gate",
               sel_ok and rc_s3 == 0 and str(rep_s3.get("decision", "")).startswith("PROPOSED_PASS")
               and cand_h_uniq == 12,
               json.dumps({"sel_ok": sel_ok, "rc": rc_s3, "dec": rep_s3.get("decision"),
                           "pool": len(mut_s3.get("candidate_pool") or []), "cand_h_uniq": cand_h_uniq,
                           "atts": [{"s": a.get("status"), "e": a.get("errors"), "sr": a.get("static_reasons"), "ce": a.get("call_error")} for a in mut_s3.get("attempts", [])]},
                          ensure_ascii=False)[:1200])

            # V1 显式传 select3/selfcheck 必须忽略
            globals()["call_llm"] = fake_proposer_selfcheck
            mut_v1_ign = auto_mutate(pa_sk, pa_suite, "pa-mock-model", workers=2, max_attempts=2, max_edits=3,
                                     mutation_level="V1", offline_runner=pa_runner_track,
                                     improver_version="V1", v2_features="select3,selfcheck")
            ck("pa_v1_ignores_select3_and_selfcheck_flags",
               "candidate_pool" not in mut_v1_ign and "selfcheck" not in mut_v1_ign,
               str(list(mut_v1_ign.keys()))[:200])

            # promote 预算在 mutate 后已耗尽 → rc=10 ABORTED_BUDGET 且不碰 holdout
            cand_h_calls.clear()
            pa_bud_args = _types.SimpleNamespace(**{**vars(pa_args), "candidate": str(Path(mut_sc["candidate_path"])),
                                                    "budget_tokens": 10, "mutation_report": mut_s3,
                                                    "mutate_tokens": {"prompt": 500, "completion": 100, "total": 600}})
            rc_bud_p, rep_bud_p = promote(pa_bud_args, offline_runner=pa_runner_promote_track)
            ck("pa_promote_budget_exhausted_before_holdout_returns_abort",
               rc_bud_p == 10 and rep_bud_p.get("budget_abort") is True
               and str(rep_bud_p.get("decision", "")).startswith("ABORTED_BUDGET") and len(cand_h_calls) == 0,
               json.dumps({"rc": rc_bud_p, "dec": rep_bud_p.get("decision"), "h_calls": len(cand_h_calls)}, ensure_ascii=False))

            cli_ns = _build_parser().parse_args([
                "promote", "--skill-dir", str(pa_sk), "--candidate", str(pa_sk / "SKILL.md"), "--suite", str(pa_suite),
                "--budget-tokens", "150000", "--baseline-cache-dir", str(bc_shared), "--error-retries", "3",
                "--v2-features", "dedupe,critic,selfcheck,select3"])
            ck("pa_cli_budget_and_cache_flags_parse",
               cli_ns.budget_tokens == 150000 and cli_ns.error_retries == 3 and cli_ns.baseline_cache_dir == str(bc_shared))
        finally:
            globals()["LEDGER_DIR"] = saved_ledger_dir2
            globals()["CACHE_DIR"] = saved_cache_dir3
            globals()["call_llm"] = saved_call_llm
            globals()["load_model_cfg"] = saved_load_cfg

    # 缓存感知预算记账自测（供应商缓存命中不计入 15 万预算，未报告缓存字段按全额计）
    ck("cache_acct_deepseek_split",
       _split_cached_prompt({"prompt_tokens": 1000, "completion_tokens": 40,
                             "prompt_cache_hit_tokens": 850, "prompt_cache_miss_tokens": 150}) == (150, 40, 850))
    ck("cache_acct_openai_details_and_clamp",
       _split_cached_prompt({"prompt_tokens": 500, "completion_tokens": 10,
                             "prompt_tokens_details": {"cached_tokens": 300}}) == (200, 10, 300)
       and _split_cached_prompt({"prompt_tokens": 100, "completion_tokens": 5,
                                 "prompt_cache_hit_tokens": 999}) == (0, 5, 100))
    ck("cache_acct_unreported_counts_full",
       _split_cached_prompt({"prompt_tokens": 640, "completion_tokens": 30}) == (640, 30, 0))
    _bt_ca = BudgetTracker(500)
    _bt_ca.add_usage({"prompt_tokens": 1000, "completion_tokens": 40, "prompt_cache_hit_tokens": 850})
    _bt_ca.add_usage({"prompt_tokens": 200, "completion_tokens": 20})
    ck("cache_acct_tracker_spent_uncached",
       _bt_ca.spent == (150 + 40) + (200 + 20) and not _bt_ca.exceeded()
       and _bt_ca.to_dict()["cached_prompt"] == 850 and _bt_ca.to_dict()["raw_prompt"] == 1200,
       f"to_dict={_bt_ca.to_dict()}")
    _bt_ca2 = BudgetTracker(250)
    _bt_ca2.add_usage({"prompt_tokens": 1000, "completion_tokens": 40})  # 无缓存字段 -> 全额计入
    ck("cache_acct_tracker_unreported_breaks_budget", _bt_ca2.spent == 1040 and _bt_ca2.exceeded())

    ok_all = all(c for _, c, _ in checks)
    for name, ok, info in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  {info}" if info and not ok else ""))
    print(f"\nself-test: {sum(1 for _, c, _ in checks if c)}/{len(checks)} passed")
    return 0 if ok_all else 1


def _add_improver_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--improver-version", choices=["V1", "V2"], default="V1",
                   help="正交改进器版本（默认 V1；与 --mutation-level 独立）")
    p.add_argument("--v2-features", default="",
                   help="逗号分隔 V2 特性（dedupe,critic,selfcheck,select3）；仅 --improver-version V2 时生效")
    p.add_argument("--budget-tokens", type=int, default=None, help="累计 token 预算上限（含 mutate 与 eval 新增消耗），超额熔断停跑")
    p.add_argument("--baseline-cache-dir", default=None, help="共享只读基线缓存目录（仅精确匹配基线 sha 时读写，候选缓存仍隔离）")
    p.add_argument("--error-retries", type=int, default=None, help="作答报错重试次数（默认 2；429/配额/预算错误不重试）")
    p.add_argument("--seed-id", default=None)
    p.add_argument("--initial-commit-sha", default=None)
    p.add_argument("--final-commit-sha", default=None)
    p.add_argument("--canary-result", default=None, help="JSON 字符串；解析失败容错保留原串")
    p.add_argument("--problem-id", default=None, help="配套问题池问题编号（写入实验记录 problem_id）")
    p.add_argument("--parent-experiment-id", default=None, help="父候选实验 ID（写入实验记录 parent_experiment_id）")


def _build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="WB 受控技能自改进评测与晋升门禁（默认 dry-run）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("self-test", help="离线工程自测（零 API 调用）")
    p_au = sub.add_parser("audit-suite", help="数据集泄漏与格式审计")
    p_au.add_argument("suite")
    p_run = sub.add_parser("run", help="在指定 split 上跑一个 SKILL.md")
    p_run.add_argument("suite")
    p_run.add_argument("--skill-md", required=True)
    p_run.add_argument("--split", choices=SPLITS, default="holdout")
    p_run.add_argument("--model", default="deepseek-v4.1-flash-1214")
    p_run.add_argument("--workers", type=int, default=4)
    p_run.add_argument("--out")
    p_run.add_argument("--no-cache", action="store_true")
    p_run.add_argument("--budget-tokens", type=int, default=None)
    p_run.add_argument("--baseline-cache-dir", default=None)
    p_run.add_argument("--error-retries", type=int, default=None)
    p_cm = sub.add_parser("compare", help="对两份 run JSON 做配对门禁")
    p_cm.add_argument("baseline_run")
    p_cm.add_argument("candidate_run")
    p_cm.add_argument("--alpha", type=float, default=0.05)
    p_cm.add_argument("--max-lost", type=int, default=0)
    p_cm.add_argument("--min-net-gain", type=int, default=1)
    p_cm.add_argument("--num-comparisons", type=int, default=1)
    p_pr = sub.add_parser("promote", help="隔离评测 + 门禁判决（默认 dry-run）")
    p_pr.add_argument("--skill-dir", required=True)
    p_pr.add_argument("--candidate", required=True)
    p_pr.add_argument("--suite", required=True)
    p_pr.add_argument("--model", default="deepseek-v4.1-flash-1214")
    p_pr.add_argument("--workers", type=int, default=4)
    p_pr.add_argument("--alpha", type=float, default=0.05)
    p_pr.add_argument("--max-lost", type=int, default=0)
    p_pr.add_argument("--min-net-gain", type=int, default=1)
    p_pr.add_argument("--val-max-lost", type=int, default=0)
    p_pr.add_argument("--val-min-net-gain", type=int, default=-99, help="val 只要求不丢基线 pass，允许净增为负但 lost=0 时净增>=0；默认 -99 由 lost 门拦截")
    p_pr.add_argument("--retention-min", type=float, default=0.8)
    p_pr.add_argument("--max-growth", type=float, default=0.2)
    p_pr.add_argument("--gate-split", default="val")
    p_pr.add_argument("--apply", action="store_true")
    p_pr.add_argument("--approve-by")
    p_pr.add_argument("--answer-model-label", help="外部 AI 作答的模型标识（若 JSONL 内带 model 字段则以文件内为准并校验一致性）")
    p_pr.add_argument("--baseline-answers", help="外部 AI 作答 JSONL 路径模板（支持 {split} 占位），与 --candidate-answers 成对使用，免 HTTP API")
    p_pr.add_argument("--candidate-answers", help="同上")
    p_pr.add_argument("--strict-holdout", action="store_true", help="禁止同一候选重复评测同一 holdout（rc=8 拦截）")
    p_pr.add_argument("--min-holdout", type=int, default=None, help="跑 holdout 前最低题量功效预检（默认 V2=12、V1=0；显式传 0 关闭；不足 rc=7 不耗模型）")
    p_pr.add_argument("--num-comparisons", type=int, default=1, help="同族候选比较数（Bonferroni 调整 alpha，默认 1 保持原行为）")
    p_pr.add_argument("--mutation-level", choices=["V1", "V2"], default="V1", help="变异等级（与 --improver-version 正交；V1=description / V2=正文流程）")
    _add_improver_args(p_pr)
    p_pr.add_argument("--mutation-report", default=None, help="auto_mutate 的 mutation.json 路径（读取 tokens/wall_clock_sec）")
    p_ra = sub.add_parser("record-application", help="登记人审落盘应用（校验 git 字节与候选差异，写 applications.jsonl）")
    p_ra.add_argument("--experiment-id", required=True)
    p_ra.add_argument("--applied-commit", required=True)
    p_ra.add_argument("--approve-by", required=True)
    p_ra.add_argument("--applied-at", default=None)
    p_ra.add_argument("--note", default=None)
    p_ra.add_argument("--ledger-dir", default=None, help="覆盖 ledger 目录（自测用）")
    p_ra.add_argument("--repo-root", default=None, help="覆盖 git 仓库根（自测用）")
    p_rb = sub.add_parser("rollback", help="一键回滚已落盘 APPLIED（默认 dry-run；--apply 才 checkout 父提交字节并写台账）")
    p_rb.add_argument("--experiment-id", default=None, help="按 experiment_id 定位 APPLIED 记录")
    p_rb.add_argument("--skill", default=None, help="按 skill 名定位 APPLIED 记录")
    p_rb.add_argument("--reason", default=None, help="回滚原因（写入 rollback 台账）")
    p_rb.add_argument("--apply", action="store_true", help="执行 git checkout <父提交> -- <path> 并写 rollback_status/rolled_back_at/reason")
    p_rb.add_argument("--prune-preimages", action="store_true", help="ledger/preimages 只保留最近 5 个（仅与 --apply 一起生效）")
    p_rb.add_argument("--ledger-dir", default=None, help="覆盖 ledger 目录（自测用）")
    p_rb.add_argument("--repo-root", default=None, help="覆盖 git 仓库根（自测用）")
    p_ex = sub.add_parser("export-prompts", help="导出干净上下文评测 prompt（绝不输出 expected 答案），供任意 AI 离线作答")
    p_ex.add_argument("suite")
    p_ex.add_argument("--skill-md", required=True)
    p_ex.add_argument("--split", choices=SPLITS, required=True)
    p_ex.add_argument("--out", required=True)
    p_sc = sub.add_parser("score-answers", help="对 AI 作答的 JSONL 用同一确定性判分器出 run JSON")
    p_sc.add_argument("suite")
    p_sc.add_argument("--skill-md", required=True)
    p_sc.add_argument("--split", choices=SPLITS, required=True)
    p_sc.add_argument("--answers", required=True)
    p_sc.add_argument("--model-label", default="external-ai")
    p_sc.add_argument("--out")
    p_tc = sub.add_parser("feedback", help="导出指定 run 的失败诊断（只导出非 holdout split 供改写参考）")
    p_tc.add_argument("run_json")
    p_mu = sub.add_parser("mutate", help="可改层：读 train/val 失败诊断，LLM 自动生成候选 SKILL.md（不跑门禁）")
    p_mu.add_argument("--skill-dir", required=True)
    p_mu.add_argument("--suite", required=True)
    p_mu.add_argument("--model", default="deepseek-v4.1-flash-1214")
    p_mu.add_argument("--proposer-model", default=None)
    p_mu.add_argument("--workers", type=int, default=4)
    p_mu.add_argument("--max-attempts", type=int, default=3)
    p_mu.add_argument("--max-edits", type=int, default=2)
    p_mu.add_argument("--mutation-level", choices=["V1", "V2"], default="V1")
    p_mu.add_argument("--mutate-max-tokens", type=int, default=8000)
    _add_improver_args(p_mu)
    p_ev = sub.add_parser("evolve", help="可改层闭环：自动改稿 → 静态闸 → val 不劣化 → holdout 判决（默认 dry-run）")
    p_ev.add_argument("--skill-dir", required=True)
    p_ev.add_argument("--suite", required=True)
    p_ev.add_argument("--model", default="deepseek-v4.1-flash-1214")
    p_ev.add_argument("--proposer-model", default=None)
    p_ev.add_argument("--workers", type=int, default=4)
    p_ev.add_argument("--max-attempts", type=int, default=3)
    p_ev.add_argument("--max-edits", type=int, default=2)
    p_ev.add_argument("--alpha", type=float, default=0.05)
    p_ev.add_argument("--max-lost", type=int, default=0)
    p_ev.add_argument("--min-net-gain", type=int, default=1)
    p_ev.add_argument("--val-max-lost", type=int, default=0)
    p_ev.add_argument("--val-min-net-gain", type=int, default=-99)
    p_ev.add_argument("--retention-min", type=float, default=0.8)
    p_ev.add_argument("--max-growth", type=float, default=0.2)
    p_ev.add_argument("--gate-split", default="val")
    p_ev.add_argument("--apply", action="store_true")
    p_ev.add_argument("--approve-by")
    p_ev.add_argument("--answer-model-label")
    p_ev.add_argument("--baseline-answers")
    p_ev.add_argument("--candidate-answers")
    p_ev.add_argument("--mutation-level", choices=["V1", "V2"], default="V1")
    p_ev.add_argument("--mutate-max-tokens", type=int, default=8000)
    p_ev.add_argument("--strict-holdout", action="store_true")
    p_ev.add_argument("--min-holdout", type=int, default=None, help="默认 V2=12、V1=0；显式传 0 关闭")
    p_ev.add_argument("--num-comparisons", type=int, default=1)
    p_ev.add_argument("--hypothesis", default=None)
    _add_improver_args(p_ev)
    return ap


def main() -> int:
    args = _build_parser().parse_args()

    if args.cmd == "self-test":
        return self_test()
    if args.cmd == "audit-suite":
        r = audit_suite(Path(args.suite))
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if r["pass"] else 1
    if args.cmd == "run":
        txt = Path(args.skill_md).read_bytes().decode("utf-8")
        bt = BudgetTracker(args.budget_tokens) if getattr(args, "budget_tokens", None) is not None else None
        r = run_suite_cases(txt, Path(args.suite), args.split, args.model, args.workers, use_cache=not args.no_cache,
                            baseline_cache_dir=(Path(args.baseline_cache_dir) if getattr(args, "baseline_cache_dir", None) else None),
                            expected_baseline_sha=sha256_bytes(txt.encode("utf-8")),
                            budget_tracker=bt, error_retries=getattr(args, "error_retries", None))
        if args.out:
            save_json(Path(args.out), r)
        print(json.dumps({k: r[k] for k in ("model", "split", "total", "passed", "errors", "pass_rate", "tokens", "from_cache") if k in r}, ensure_ascii=False, indent=2))
        return 0 if r["errors"] == 0 else 3
    if args.cmd == "compare":
        b = load_json(Path(args.baseline_run))
        c = load_json(Path(args.candidate_run))
        r = compare_runs(b, c, args.alpha, args.max_lost, args.min_net_gain, num_comparisons=getattr(args, "num_comparisons", 1))
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if r["pass"] else 3
    if args.cmd == "rollback":
        return cmd_rollback(args)
    if args.cmd == "record-application":
        rc, rep = record_application(
            args.experiment_id, args.applied_commit, args.approve_by,
            note=args.note, applied_at=args.applied_at,
            ledger_dir=Path(args.ledger_dir) if args.ledger_dir else None,
            repo_root=Path(args.repo_root) if args.repo_root else None,
        )
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return rc
    if args.cmd == "export-prompts":
        suite_dir = Path(args.suite)
        spec = load_json(suite_dir / "spec.json") if (suite_dir / "spec.json").exists() else {}
        skill_txt = Path(args.skill_md).read_bytes().decode("utf-8")
        cases = load_json(suite_dir / f"{args.split}.json")
        split_sha = sha256_bytes(json.dumps([cases, spec], sort_keys=True, ensure_ascii=False).encode("utf-8"))
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with open(out_p, "w", encoding="utf-8", newline="\n") as f:
            for c in cases:
                msgs = build_messages(skill_txt, c, spec)
                f.write(json.dumps({"id": c["id"], "split_sha256": split_sha, "messages": msgs}, ensure_ascii=False) + "\n")
        print(json.dumps({"exported": len(cases), "split": args.split, "split_sha256": split_sha, "out": str(out_p), "contains_expected": False}, ensure_ascii=False))
        return 0
    if args.cmd == "score-answers":
        skill_txt = Path(args.skill_md).read_bytes().decode("utf-8")
        r = run_from_answers(skill_txt, Path(args.suite), args.split, args.model_label, Path(args.answers))
        if args.out:
            save_json(Path(args.out), r)
        print(json.dumps({k: r[k] for k in ("model", "split", "total", "passed", "pass_rate")}, ensure_ascii=False))
        return 0
    if args.cmd == "feedback":
        r = load_json(Path(args.run_json))
        if r.get("split") == "holdout":
            print(json.dumps({"error": "refused: holdout content must not be exported for rewrite decisions"}))
            return 2
        fails = [x for x in r["results"] if not x["pass"]]
        print(json.dumps({"split": r["split"], "fail_count": len(fails), "failures": fails}, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "mutate":
        rep = auto_mutate(Path(args.skill_dir), Path(args.suite), args.model, args.proposer_model,
                          args.workers, args.max_attempts, args.max_edits,
                          mutation_level=getattr(args, "mutation_level", "V1"),
                          mutate_max_tokens=getattr(args, "mutate_max_tokens", 8000),
                          improver_version=getattr(args, "improver_version", "V1"),
                          v2_features=getattr(args, "v2_features", ""),
                          seed_id=getattr(args, "seed_id", None),
                          initial_commit_sha=getattr(args, "initial_commit_sha", None),
                          final_commit_sha=getattr(args, "final_commit_sha", None),
                          canary_result=getattr(args, "canary_result", None),
                          problem_id=getattr(args, "problem_id", None),
                          parent_experiment_id=getattr(args, "parent_experiment_id", None),
                          baseline_cache_dir=getattr(args, "baseline_cache_dir", None),
                          budget_tokens=getattr(args, "budget_tokens", None),
                          error_retries=getattr(args, "error_retries", None))
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        if rep.get("budget_abort") and not rep.get("candidate_path"):
            return 10
        return 0 if rep.get("candidate_path") else 3
    if args.cmd == "evolve":
        rc, rep = evolve(Path(args.skill_dir), Path(args.suite), args)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return rc
    if args.cmd == "promote":
        try:
            rc, rep = promote(args)
        except ValueError as e:
            print(json.dumps({"rc": 2, "decision": f"INVALID_ANSWERS: {e}", "applied": False}, ensure_ascii=False, indent=2))
            return 2
        summary = {
            "rc": rc, "decision": rep.get("decision"), "applied": rep.get("applied"),
            "static_pass": rep["static_gate"]["pass"], "static_reasons": rep["static_gate"]["reasons"],
            "budget_abort": bool(rep.get("budget_abort")), "budget": rep.get("budget"),
            "gates": [{"stage": g["stage"], "pass": g["pass"],
                       **(({"baseline_pass_rate": g["detail"]["baseline_pass_rate"],
                           "candidate_pass_rate": g["detail"]["candidate_pass_rate"],
                           "wins": g["detail"]["wins"], "losses": g["detail"]["losses"],
                           "net_gain": g["detail"]["net_gain"], "p_value": g["detail"]["p_value"],
                           "reasons": g["detail"]["reasons"]} if "baseline_pass_rate" in g["detail"]
                          else {"detail": g["detail"]}) if "detail" in g else {"reason": g.get("reason")})}
                      for g in rep.get("gates", []) if isinstance(g, dict) and "stage" in g and "pass" in g],
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return rc
    return 1


if __name__ == "__main__":
    sys.exit(main())
