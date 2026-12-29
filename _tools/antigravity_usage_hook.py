#!/usr/bin/env python3
r"""Antigravity Stop-hook usage telemetry (fail-open).

Reads one Stop hook payload JSON object from stdin (bytes decoded UTF-8 with
errors="replace"). Only payloads whose fullyIdle field is JSON boolean true
are recorded. Always emits exactly one JSON line {"decision":"allow"} to
stdout (LF terminated) and exits 0, even on malformed input or internal errors.

Event record (one JSONL line, appended to the events file):
  event_id = sha256(f"{conversationId}\x00{executionNum}") hex; the NUL
  delimiter prevents tuple collisions like ("conv-1", 23) vs ("conv-12", 3).
  outcome is "negative" only when the Stop payload has a non-empty string
  error or terminationReason.casefold() == "error"; otherwise "unknown".
  Transcript ERROR_MESSAGE text is never used for outcome; never "positive".
  Dedupe check + append happen under an exclusive lock (<events>.lock); an
  event_id counts as recorded only after the event line is successfully
  appended. Env/arg overrides:
    --events-path / --events  (ANTIGRAVITY_USAGE_EVENTS_PATH)
    --dedupe-path / --dedupe  (ANTIGRAVITY_USAGE_DEDUPE_PATH; default=events)
    --git-repo / --repo-path  (ANTIGRAVITY_USAGE_GIT_REPO; default <skills-root>)
    ANTIGRAVITY_USAGE_GIT_BIN optionally overrides the git executable.
    ANTIGRAVITY_USAGE_BRIDGE=0 disables the post-append usage_bridge call;
    ANTIGRAVITY_USAGE_BRIDGE_STATE_DIR overrides the bridge state dir (tests).

Skill detection from transcriptPath (JSONL, streamed line-by-line with a
per-line byte cap):
  * Only structured tool_call path arguments are inspected (tool_calls /
    toolCalls arrays, OpenAI function.arguments, Anthropic-style tool_use
    content; path-like arg keys such as Path, path, *_path, file, cwd).
    USER_INPUT / GENERIC / SYSTEM free text, command lines, file contents,
    replacements and other non-path strings are never scanned.
  * Path strings are JSON-decoded up to 3 times when quote-wrapped (handles
    Antigravity's double-encoded Path values), backslashes normalized, and
    relative paths resolved against tool_call cwd or Stop payload cwd
    (falling back to workspacePaths).
  * A path maps to a real skill only under:
      - <skills-root>\<category>\<skill>\...  (this repository)
      - any .workbuddy\skills\<category>\<skill>\... junction alias
      - <data-root>\skills\<category>\<skill>\... mirror alias
    where <category> is one of the 8 skill categories and <category>/<skill>
    contains a real SKILL.md in SKILLS_ROOT. Nested references/ files under a
    skill directory ascend to that skill. Plugin paths (.gemini/config/plugins),
    non-8-category paths, memory, module-memory and _tools are excluded.
  * For each matched skill: repo HEAD and last commit touching the skill
    directory via git -C <repo> log -1 --format=%H -- <rel_dir>. Git runs with
    -c safe.directory=<skills-root>, argv list (no shell), timeout 5s; all
    git output is captured and git stderr is forwarded to our stderr only.
"""

from __future__ import annotations

import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import threading
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

SKILLS_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EVENTS_PATH = Path(
    os.environ.get("ANTIGRAVITY_USAGE_EVENTS_PATH", "").strip()
    or str(SKILLS_ROOT.parent / "WorkBuddy\u6570\u636e" / "learning-loop" / "usage_events.jsonl")
)
SKILL_CATEGORIES = (
    "agent",
    "defaults",
    "engineering",
    "media",
    "meta",
    "research",
    "system",
    "writing",
)
EVENTS_ENV_VARS = ("ANTIGRAVITY_USAGE_EVENTS_PATH", "ANTIGRAVITY_USAGE_EVENTS")
DEDUPE_ENV_VARS = ("ANTIGRAVITY_USAGE_DEDUPE_PATH", "ANTIGRAVITY_USAGE_DEDUPE")
GIT_REPO_ENV_VARS = ("ANTIGRAVITY_USAGE_GIT_REPO", "ANTIGRAVITY_SKILLS_REPO")
GIT_BIN_ENV_VAR = "ANTIGRAVITY_USAGE_GIT_BIN"
BRIDGE_ENV_VAR = "ANTIGRAVITY_USAGE_BRIDGE"
BRIDGE_STATE_ENV_VAR = "ANTIGRAVITY_USAGE_BRIDGE_STATE_DIR"
_BRIDGE_DISABLE_VALUES = {"0", "false", "off", "no"}
ALLOW_JSON = '{"decision":"allow"}'
GIT_TIMEOUT_SECONDS = 5
TRANSCRIPT_MAX_LINE_CHARS = 8 * 1024 * 1024
HOOKS_JSON_D = SKILLS_ROOT.parent / "\u53cd\u91cd\u529bAI\u6570\u636e" / "\u4e3b\u6570\u636e" / "config" / "hooks.json"
# C-side hooks.json: keep only semantic relative parts at import time and resolve
# lazily, because Path.home() raises RuntimeError when USERPROFILE/HOME are absent.
HOOKS_JSON_C_REL = (".gemini", "config", "hooks.json")


def resolve_hooks_json_c() -> Path | None:
    """Return the user-level Gemini hooks.json path, or None if home is unknown."""
    try:
        return Path.home().joinpath(*HOOKS_JSON_C_REL)
    except Exception:
        return None

_REAL_SKILLS_PREFIX = SKILLS_ROOT.as_posix().lower().rstrip("/") + "/"
_WB_SKILLS_MARKER = "/.workbuddy/skills/"
_WORKBUDDY_MAIN_MARKER = (
    SKILLS_ROOT.parent / "WorkBuddy\u6570\u636e" / "\u4e3b\u6570\u636e" / "skills"
).as_posix().lower().rstrip("/") + "/"
_EXCLUDED_HEADS = {"memory", "module-memory", "_tools", ".gemini", "config", "plugins"}
_CWD_KEYS = {"cwd", "workdir", "working_dir", "workingdirectory", "working_directory"}
_PATH_KEYS = {
    "path", "file", "filename", "file_name", "filepath", "file_path",
    "targetfile", "target_file", "absolute_path", "absolutepath",
    "skill_path", "skillpath", "directory", "dir", "folder",
}
_TOOL_CALL_KEYS = ("tool_calls", "toolCalls", "tool_calls_list", "toolCallsList")
_TOOL_USE_TYPES = {"tool_call", "tool_use", "function_call", "toolcall", "tooluse"}


@dataclass(frozen=True)
class Skill:
    name: str
    dir_name: str
    category: str
    rel_dir: str
    rel_path: str


class SkillCatalog:
    def __init__(self, skills: list[Skill]) -> None:
        self.skills = tuple(skills)
        self.by_cat_dir: dict[tuple[str, str], Skill] = {}
        for skill in self.skills:
            self.by_cat_dir[(skill.category.lower(), skill.dir_name.lower())] = skill


@dataclass(frozen=True)
class HookOptions:
    events_path: Path
    dedupe_path: Path | None
    git_repo: Path
    git_bin: str | None = None


def _as_str(value: Any, default: str = "") -> str:
    if value is None:
        return default
    if isinstance(value, str):
        return value
    return str(value)


def _decode_path_value(value: Any) -> str:
    """Decode quote-wrapped / double-JSON-encoded path values."""
    if not isinstance(value, str):
        return ""
    text = value.strip()
    for _ in range(3):
        if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
            try:
                decoded = json.loads(text)
            except Exception:
                decoded = text[1:-1]
            if isinstance(decoded, str) and decoded != text:
                text = decoded.strip()
                continue
        if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
            text = text[1:-1].strip()
            continue
        break
    return text.strip()


def _normalize_path_text(text: str) -> str:
    value = text.strip()
    if not value:
        return ""
    value = value.replace("\\", "/")
    value = re.sub(r"/{2,}", "/", value)
    if value.lower().startswith("file:/"):
        value = value[5:].lstrip("/")
    if value.startswith("~/"):
        try:
            home = Path.home().as_posix().rstrip("/")
        except Exception:
            home = ""
        if home:
            value = home + "/" + value[2:]
    return value


def _resolve_path_values(raw_value: str, base_cwds: list[str]) -> list[str]:
    decoded = _decode_path_value(raw_value)
    if not decoded:
        return []
    value = _normalize_path_text(decoded)
    if not value:
        return []
    if re.match(r"^[A-Za-z]:/", value) or value.startswith("/"):
        return [posixpath.normpath(value)]
    resolved: list[str] = []
    for base in base_cwds:
        base_norm = _normalize_path_text(base)
        if base_norm:
            resolved.append(posixpath.normpath(base_norm.rstrip("/") + "/" + value))
    return resolved


def _canonical_skill_rel(path_abs: str) -> str | None:
    path = posixpath.normpath(path_abs.replace("\\", "/"))
    low = path.lower()
    if "/.gemini/" in low or "/plugins/" in low:
        return None
    rel: str | None = None
    if low.startswith(_REAL_SKILLS_PREFIX):
        rel = path[len(_REAL_SKILLS_PREFIX):]
    else:
        index = low.find(_WB_SKILLS_MARKER)
        if index != -1:
            rel = path[index + len(_WB_SKILLS_MARKER):]
        else:
            index = low.find(_WORKBUDDY_MAIN_MARKER)
            if index != -1:
                rel = path[index + len(_WORKBUDDY_MAIN_MARKER):]
    if not rel:
        return None
    rel = rel.strip("/")
    if not rel:
        return None
    segments = rel.split("/")
    if any(segment in ("", ".", "..") for segment in segments):
        return None
    if len(segments) < 2:
        return None
    category = segments[0].lower()
    if category not in SKILL_CATEGORIES or category in _EXCLUDED_HEADS:
        return None
    skill_dir = segments[1]
    if skill_dir.lower() in _EXCLUDED_HEADS:
        return None
    return category + "/" + skill_dir


def _match_skill(path_abs: str, catalog: SkillCatalog) -> Skill | None:
    rel = _canonical_skill_rel(path_abs)
    if not rel:
        return None
    category, rest = rel.split("/", 1)
    skill_dir = rest.split("/", 1)[0]
    return catalog.by_cat_dir.get((category, skill_dir.lower()))


def load_skill_catalog(root: Path = SKILLS_ROOT) -> SkillCatalog:
    skills: list[Skill] = []
    for category in SKILL_CATEGORIES:
        cat_dir = root / category
        try:
            if not cat_dir.is_dir():
                continue
            entries = sorted(cat_dir.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue
        for entry in entries:
            skill_md = entry / "SKILL.md"
            try:
                if not entry.is_dir() or not skill_md.is_file():
                    continue
            except OSError:
                continue
            skill_name = entry.name
            try:
                head = skill_md.read_text(encoding="utf-8", errors="replace")[:4096]
                match = re.search(r"(?m)^name:\s*[\"']?([^\"'\s#]+)", head)
                if match and match.group(1).strip():
                    skill_name = match.group(1).strip()
            except OSError:
                pass
            skills.append(
                Skill(
                    name=skill_name,
                    dir_name=entry.name,
                    category=category,
                    rel_dir=f"{category}/{entry.name}",
                    rel_path=f"{category}/{entry.name}/SKILL.md",
                )
            )
    return SkillCatalog(skills)


def _maybe_json_container(value: Any) -> Any:
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.startswith("{") or stripped.startswith("["):
            try:
                return json.loads(stripped)
            except Exception:
                return None
    if isinstance(value, (dict, list)):
        return value
    return None


def _iter_tool_calls(obj: dict[str, Any]) -> Iterator[dict[str, Any]]:
    for key in _TOOL_CALL_KEYS:
        value = obj.get(key)
        if isinstance(value, str):
            value = _maybe_json_container(value)
        if isinstance(value, list):
            for item in value:
                parsed = _maybe_json_container(item)
                if isinstance(parsed, dict):
                    yield parsed
    obj_type = str(obj.get("type", "")).lower()
    if obj_type in _TOOL_USE_TYPES:
        yield obj
    content = obj.get("content")
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict):
                item_type = str(item.get("type", "")).lower()
                if item_type in ("tool_use", "tool_call", "function_call"):
                    yield item


def _extract_call_args(call: dict[str, Any]) -> dict[str, Any] | list[Any] | None:
    if not isinstance(call, dict):
        return None
    for key in ("args", "arguments", "input", "parameters", "params"):
        if key in call and call.get(key) is not None:
            parsed = _maybe_json_container(call.get(key))
            if isinstance(parsed, (dict, list)):
                return parsed
    function = call.get("function")
    if isinstance(function, dict):
        for key in ("arguments", "args", "input", "parameters"):
            if key in function and function.get(key) is not None:
                parsed = _maybe_json_container(function.get(key))
                if isinstance(parsed, (dict, list)):
                    return parsed
    return None


def _is_path_key(key: str) -> bool:
    lowered = key.lower().replace("-", "_")
    if lowered in _PATH_KEYS or lowered in _CWD_KEYS:
        return True
    if lowered.endswith("_path") or lowered.endswith("path"):
        return True
    if lowered.endswith("directory") or lowered.endswith("_dir") or lowered.endswith("dir"):
        return True
    return False


def _find_call_cwd(args: Any, depth: int = 0) -> str:
    if depth > 8:
        return ""
    if isinstance(args, dict):
        for key, value in args.items():
            if isinstance(key, str) and key.lower().replace("-", "_") in _CWD_KEYS:
                if isinstance(value, str):
                    decoded = _decode_path_value(value)
                    if decoded:
                        return decoded
        for value in args.values():
            if isinstance(value, (dict, list)):
                found = _find_call_cwd(value, depth + 1)
                if found:
                    return found
    elif isinstance(args, list):
        for item in args:
            if isinstance(item, (dict, list)):
                found = _find_call_cwd(item, depth + 1)
                if found:
                    return found
    return ""


def _iter_arg_path_values(args: Any, depth: int = 0) -> Iterator[str]:
    if depth > 8:
        return
    if isinstance(args, dict):
        for key, value in args.items():
            if not isinstance(key, str):
                continue
            key_lower = key.lower().replace("-", "_")
            if key_lower in _CWD_KEYS:
                continue
            if _is_path_key(key):
                if isinstance(value, str):
                    yield value
                elif isinstance(value, list):
                    for item in value:
                        if isinstance(item, str):
                            yield item
            elif isinstance(value, (dict, list)):
                yield from _iter_arg_path_values(value, depth + 1)
    elif isinstance(args, list):
        for item in args:
            if isinstance(item, (dict, list)):
                yield from _iter_arg_path_values(item, depth + 1)


def _iter_bounded_lines(handle: Any) -> Iterator[str]:
    while True:
        line = handle.readline(TRANSCRIPT_MAX_LINE_CHARS + 1)
        if not line:
            return
        if len(line) > TRANSCRIPT_MAX_LINE_CHARS:
            if not line.endswith("\n"):
                while line and not line.endswith("\n"):
                    line = handle.readline(65536)
            continue
        yield line


def scan_transcript(
    transcript_path: str,
    catalog: SkillCatalog,
    payload_cwd: str = "",
    workspace_paths: list[str] | None = None,
) -> list[Skill]:
    if not transcript_path or not catalog.skills:
        return []
    try:
        path = Path(transcript_path)
        if not path.is_file():
            return []
        matched: set[Skill] = set()
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in _iter_bounded_lines(handle):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    obj = json.loads(stripped)
                except Exception:
                    continue
                if not isinstance(obj, dict):
                    continue
                for call in _iter_tool_calls(obj):
                    args = _extract_call_args(call)
                    if args is None:
                        continue
                    call_cwd = _find_call_cwd(args)
                    bases: list[str] = []
                    for candidate in [call_cwd, payload_cwd, *(workspace_paths or [])]:
                        if candidate and candidate not in bases:
                            bases.append(candidate)
                    for raw_value in _iter_arg_path_values(args):
                        for resolved in _resolve_path_values(raw_value, bases):
                            skill = _match_skill(resolved, catalog)
                            if skill is not None:
                                matched.add(skill)
        return sorted(matched, key=lambda skill: skill.rel_dir.lower())
    except Exception:
        return []


def run_git(args: list[str], repo: Path = SKILLS_ROOT, git_bin: str | None = None) -> str:
    repo_str = str(repo)
    git_exe = git_bin or os.environ.get(GIT_BIN_ENV_VAR, "").strip() or "git"
    skills_root_fwd = SKILLS_ROOT.as_posix()
    command = [git_exe, "-c", "safe.directory=" + skills_root_fwd]
    repo_fwd = repo_str.replace("\\", "/")
    same_repo = os.path.normcase(os.path.normpath(repo_fwd)) == os.path.normcase(
        os.path.normpath(skills_root_fwd)
    )
    if not same_repo:
        command.extend(["-c", "safe.directory=" + repo_fwd])
    command.extend(["-C", repo_str, *args])
    try:
        kwargs: dict[str, Any] = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "timeout": min(GIT_TIMEOUT_SECONDS, 5),
        }
        if os.name == "nt":
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.run(command, **kwargs)
        stderr_bytes = proc.stderr or b""
        if stderr_bytes:
            try:
                sys.stderr.write(stderr_bytes.decode("utf-8", errors="replace"))
                sys.stderr.flush()
            except Exception:
                pass
        if proc.returncode != 0:
            return ""
        return (proc.stdout or b"").decode("utf-8", errors="replace").strip()
    except Exception:
        return ""


def make_event_id(conversation_id: Any, execution_num: Any) -> str:
    conversation_part = "" if conversation_id is None else str(conversation_id)
    execution_part = "" if execution_num is None else str(execution_num)
    raw = f"{conversation_part}\x00{execution_part}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _parse_cli_values(argv: list[str]) -> dict[str, str]:
    aliases = {
        "--events-path": "events",
        "--events": "events",
        "--dedupe-path": "dedupe",
        "--dedupe": "dedupe",
        "--git-repo": "git_repo",
        "--repo-path": "git_repo",
        "--repo": "git_repo",
    }
    values: dict[str, str] = {}
    index = 0
    while index < len(argv):
        arg = argv[index]
        if arg.startswith("--") and "=" in arg:
            key, value = arg.split("=", 1)
            if key in aliases:
                values[aliases[key]] = value
            index += 1
            continue
        if arg in aliases and index + 1 < len(argv):
            values[aliases[arg]] = argv[index + 1]
            index += 2
            continue
        index += 1
    return values


def _first_env(names: tuple[str, ...]) -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return ""


def resolve_options(argv: list[str]) -> HookOptions:
    cli = _parse_cli_values(argv)
    events_value = cli.get("events", "") or _first_env(EVENTS_ENV_VARS)
    events_path = Path(events_value) if events_value else DEFAULT_EVENTS_PATH
    if "dedupe" in cli:
        dedupe_value = cli["dedupe"].strip()
    else:
        dedupe_value = _first_env(DEDUPE_ENV_VARS)
    dedupe_path = Path(dedupe_value) if dedupe_value else None
    git_repo_value = cli.get("git_repo", "") or _first_env(GIT_REPO_ENV_VARS)
    git_repo = Path(git_repo_value) if git_repo_value else SKILLS_ROOT
    git_bin = os.environ.get(GIT_BIN_ENV_VAR, "").strip() or None
    return HookOptions(
        events_path=events_path,
        dedupe_path=dedupe_path,
        git_repo=git_repo,
        git_bin=git_bin,
    )


def _read_event_ids(path: Path) -> set[str]:
    ids: set[str] = set()
    if not path.is_file():
        return ids
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped:
                continue
            if re.fullmatch(r"[0-9a-fA-F]{64}", stripped):
                ids.add(stripped.lower())
                continue
            try:
                obj = json.loads(stripped)
            except Exception:
                continue
            if isinstance(obj, dict) and isinstance(obj.get("event_id"), str):
                ids.add(obj["event_id"])
    return ids


def load_existing_event_ids(events_path: Path, dedupe_path: Path | None = None) -> set[str]:
    ids = _read_event_ids(events_path)
    if dedupe_path is not None and dedupe_path != events_path:
        ids.update(_read_event_ids(dedupe_path))
    return ids


def _append_jsonl_line(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    needs_newline = False
    try:
        if path.is_file() and path.stat().st_size > 0:
            with path.open("rb") as handle:
                handle.seek(-1, os.SEEK_END)
                needs_newline = handle.read(1) != b"\n"
    except OSError:
        needs_newline = False
    line = json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        if needs_newline:
            handle.write("\n")
        handle.write(line)
        handle.flush()


def append_event(events_path: Path, event: dict[str, Any]) -> None:
    _append_jsonl_line(events_path, event)


def append_dedupe_id(dedupe_path: Path, event_id: str) -> None:
    _append_jsonl_line(dedupe_path, {"event_id": event_id})


@contextmanager
def _exclusive_lock(lock_path: Path) -> Iterator[None]:
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    handle = lock_path.open("a+b")
    try:
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            try:
                handle.write(b"\0")
                handle.flush()
            except Exception:
                pass
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                try:
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
                except Exception:
                    pass
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                except Exception:
                    pass
    finally:
        try:
            handle.close()
        except Exception:
            pass


def build_event(
    payload: dict[str, Any],
    event_id: str,
    repo_head: str,
    skill_records: list[dict[str, str]],
) -> dict[str, Any]:
    termination_reason = _as_str(payload.get("terminationReason"), "")
    error = payload.get("error")
    error_nonempty = isinstance(error, str) and error.strip() != ""
    is_negative = error_nonempty or termination_reason.casefold() == "error"
    outcome = "negative" if is_negative else "unknown"
    return {
        "event_id": event_id,
        "source": "antigravity",
        "conversation_id": _as_str(payload.get("conversationId"), ""),
        "execution_num": payload.get("executionNum"),
        "model_version": _as_str(payload.get("modelName"), ""),
        "termination_reason": termination_reason,
        "fully_idle": True,
        "outcome": outcome,
        "evidence_ref": _as_str(payload.get("transcriptPath"), ""),
        "repo_head": repo_head,
        "skills": skill_records,
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def process_event(payload: dict[str, Any], options: HookOptions) -> None:
    conversation_id = _as_str(payload.get("conversationId"), "")
    execution_num = payload.get("executionNum")
    event_id = make_event_id(conversation_id, execution_num)

    try:
        if event_id in load_existing_event_ids(options.events_path, options.dedupe_path):
            return
    except Exception:
        pass

    raw_transcript = _as_str(payload.get("transcriptPath"), "")
    transcript_for_read = _decode_path_value(raw_transcript) or raw_transcript
    payload_cwd = _decode_path_value(_as_str(payload.get("cwd"), ""))
    workspace_paths: list[str] = []
    raw_workspaces = payload.get("workspacePaths")
    if isinstance(raw_workspaces, list):
        for item in raw_workspaces:
            if isinstance(item, str):
                decoded = _decode_path_value(item)
                if decoded:
                    workspace_paths.append(decoded)

    catalog = load_skill_catalog()
    matched_skills = scan_transcript(transcript_for_read, catalog, payload_cwd, workspace_paths)
    repo_head = run_git(["rev-parse", "HEAD"], options.git_repo, options.git_bin)
    skill_records: list[dict[str, str]] = []
    for skill in matched_skills:
        commit_sha = run_git(
            ["log", "-1", "--format=%H", "--", skill.rel_dir],
            options.git_repo,
            options.git_bin,
        )
        skill_records.append(
            {
                "skill": skill.name,
                "skill_path": skill.rel_path,
                "commit_sha": commit_sha,
            }
        )
    event = build_event(payload, event_id, repo_head, skill_records)

    appended = False
    lock_path = Path(str(options.events_path) + ".lock")
    with _exclusive_lock(lock_path):
        if event_id in load_existing_event_ids(options.events_path, options.dedupe_path):
            return
        append_event(options.events_path, event)
        appended = True
        if options.dedupe_path is not None and options.dedupe_path != options.events_path:
            append_dedupe_id(options.dedupe_path, event_id)
    if appended:
        try:
            _call_usage_bridge(event, options)
        except Exception:
            pass


def _is_default_events_path(events_path: Path) -> bool:
    try:
        current = os.path.normcase(str(Path(events_path).resolve())).casefold()
        default = os.path.normcase(str(DEFAULT_EVENTS_PATH.resolve())).casefold()
        return current == default
    except Exception:
        return False


def _call_usage_bridge(event: dict[str, Any], options: HookOptions) -> None:
    try:
        if os.environ.get(BRIDGE_ENV_VAR, "").strip().lower() in _BRIDGE_DISABLE_VALUES:
            return
        state_dir_value = os.environ.get(BRIDGE_STATE_ENV_VAR, "").strip()
        if state_dir_value:
            state_dir = Path(state_dir_value)
        elif _is_default_events_path(options.events_path):
            state_dir = DEFAULT_EVENTS_PATH.parent
        else:
            return
        here = str(Path(__file__).resolve().parent)
        if here not in sys.path:
            sys.path.insert(0, here)
        import usage_bridge  # type: ignore

        usage_bridge.ingest_event(event, state_dir=state_dir)
    except Exception:
        return


def emit_allow() -> None:
    data = (ALLOW_JSON + "\n").encode("utf-8")
    try:
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
    except Exception:
        sys.stdout.write(ALLOW_JSON + "\n")
        sys.stdout.flush()


def run_hook(argv: list[str]) -> int:
    try:
        options = resolve_options(argv)
        raw = sys.stdin.buffer.read()
        payload: Any = {}
        if raw.strip():
            try:
                payload = json.loads(raw.decode("utf-8", errors="replace"))
            except Exception:
                payload = None
        if not isinstance(payload, dict) or payload.get("fullyIdle") is not True:
            emit_allow()
            return 0
        process_event(payload, options)
        emit_allow()
        return 0
    except Exception as exc:
        try:
            print(f"antigravity_usage_hook error: {type(exc).__name__}: {exc}", file=sys.stderr)
        except Exception:
            pass
        try:
            emit_allow()
        except Exception:
            pass
        return 0


def _snapshot(path: Path) -> tuple[bool, int, str]:
    try:
        if not path.exists():
            return (False, 0, "")
        data = path.read_bytes()
        return (True, len(data), hashlib.sha256(data).hexdigest())
    except OSError:
        return (False, 0, "")


def _snapshot_tree(root: Path) -> dict[str, tuple[bool, int, str, int]]:
    result: dict[str, tuple[bool, int, str, int]] = {}
    try:
        if not root.is_dir():
            return result
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            try:
                stat = path.stat()
                result[rel] = (
                    True,
                    stat.st_size,
                    hashlib.sha256(path.read_bytes()).hexdigest(),
                    stat.st_mtime_ns,
                )
            except OSError:
                result[rel] = (False, 0, "", -1)
    except OSError:
        pass
    return result


def run_self_test() -> int:
    script_path = Path(__file__).resolve()
    python_exe = sys.executable
    base_dir = SKILLS_ROOT.parent / "ai_tmp" / "hook-selftest"
    prod_lock = Path(str(DEFAULT_EVENTS_PATH) + ".lock")
    prod_before = (_snapshot(DEFAULT_EVENTS_PATH), _snapshot(prod_lock))
    prod_tree_before = _snapshot_tree(DEFAULT_EVENTS_PATH.parent)
    passed: list[str] = []
    failed: list[str] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        if condition:
            passed.append(name)
        else:
            failed.append(name + (f" ({detail})" if detail else ""))

    def base_env() -> dict[str, str]:
        env = os.environ.copy()
        for var in (*EVENTS_ENV_VARS, *DEDUPE_ENV_VARS, *GIT_REPO_ENV_VARS, GIT_BIN_ENV_VAR, BRIDGE_ENV_VAR, BRIDGE_STATE_ENV_VAR):
            env.pop(var, None)
        return env

    def invoke(
        payload: Any,
        args: list[str] | None = None,
        env: dict[str, str] | None = None,
    ) -> tuple[int, str, str]:
        if isinstance(payload, bytes):
            raw = payload
        elif isinstance(payload, str):
            raw = payload.encode("utf-8")
        else:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        command = [python_exe, str(script_path), *(args or [])]
        run_env = base_env()
        if env:
            run_env.update({key: str(value) for key, value in env.items()})
        proc = subprocess.run(command, input=raw, capture_output=True, timeout=45, env=run_env)
        return (
            proc.returncode,
            proc.stdout.decode("utf-8", errors="replace"),
            proc.stderr.decode("utf-8", errors="replace"),
        )

    def is_allow(returncode: int, stdout: str) -> bool:
        return returncode == 0 and stdout == ALLOW_JSON + "\n"

    def load_events(path: Path) -> list[dict[str, Any]]:
        if not path.is_file():
            return []
        return [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def dq(path: Any) -> str:
        return json.dumps(str(path), ensure_ascii=False)

    if base_dir.exists():
        shutil.rmtree(base_dir, ignore_errors=True)
    base_dir.mkdir(parents=True, exist_ok=True)
    try:
        catalog = load_skill_catalog()
        check("catalog_loaded", len(catalog.skills) >= 4, f"count={len(catalog.skills)}")
        skills = list(catalog.skills)
        if len(skills) >= 4:
            skill_a = next((s for s in skills if s.rel_dir == "agent/agent-guild"), skills[0])
            skill_b = next(
                (s for s in skills if s.rel_dir == "defaults/wb-ponytail" and s.rel_dir != skill_a.rel_dir),
                next(s for s in skills if s.rel_dir != skill_a.rel_dir),
            )
            skill_c = next(s for s in skills if s.rel_dir not in {skill_a.rel_dir, skill_b.rel_dir})
            skill_d = next(
                s for s in skills
                if s.rel_dir not in {skill_a.rel_dir, skill_b.rel_dir, skill_c.rel_dir}
            )
        else:
            skill_a = skill_b = skill_c = skill_d = skills[0]

        home_root = str(Path.home())
        alias_root = home_root + "\\.workbuddy\\skills"
        alias_cwd_c = alias_root + "\\" + skill_c.rel_dir.replace("/", "\\")
        real_a = str(SKILLS_ROOT / skill_a.rel_dir / "SKILL.md")
        alias_b = alias_root + "\\" + skill_b.rel_dir.replace("/", "\\") + "\\SKILL.md"
        real_d = str(SKILLS_ROOT / skill_d.rel_dir / "SKILL.md")
        plugin_d = (
            home_root + "\\.gemini\\config\\plugins\\some-plugin\\skills\\agent\\"
            + skill_d.dir_name + "\\SKILL.md"
        )
        excluded_paths = [
            str(SKILLS_ROOT / "system" / "not-a-real-skill-xyz" / "SKILL.md"),
            str(SKILLS_ROOT / "not-a-category" / skill_a.dir_name / "SKILL.md"),
            str(SKILLS_ROOT / "memory" / "co-learn" / "foo" / "SKILL.md"),
            str(SKILLS_ROOT / "module-memory" / "agent" / skill_a.dir_name / "SKILL.md"),
            str(SKILLS_ROOT / "_tools" / "eval" / skill_a.dir_name / "SKILL.md"),
            plugin_d,
            home_root + "\\.gemini\\config\\plugins\\google-developer-knowledge\\skills\\retrieving-developer-knowledge\\SKILL.md",
        ]
        transcript = base_dir / "transcript_multi.jsonl"
        lines = [
            "{not valid json line",
            json.dumps(
                {
                    "type": "USER_INPUT",
                    "content": "please read " + real_d,
                    "tool_calls": [],
                },
                ensure_ascii=False,
            ),
            json.dumps(
                {"type": "GENERIC", "content": "mentioned skill at " + real_d},
                ensure_ascii=False,
            ),
            json.dumps(
                {"type": "ERROR_MESSAGE", "error": "ERROR", "content": "ERROR_MESSAGE " + real_d},
                ensure_ascii=False,
            ),
            json.dumps(
                {
                    "type": "PLANNER_RESPONSE",
                    "tool_calls": [
                        {"name": "read_file", "args": {"Path": dq(real_a)}},
                        {"name": "read_file", "args": {"Path": dq(alias_b)}},
                        {"name": "read_file", "args": {"Path": dq("references/example.md")}},
                        {"name": "run_command", "args": {"CommandLine": "Get-Content " + real_d}},
                    ]
                    + [
                        {"name": "read_file", "args": {"Path": dq(path)}}
                        for path in excluded_paths
                    ],
                },
                ensure_ascii=False,
            ),
        ]
        transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")

        expected_head = run_git(["rev-parse", "HEAD"])
        expected_sha = {
            skill.rel_dir: run_git(["log", "-1", "--format=%H", "--", skill.rel_dir])
            for skill in (skill_a, skill_b, skill_c)
        }
        check("git_repo_head_available", bool(re.fullmatch(r"[0-9a-f]{40}", expected_head)), expected_head)
        check(
            "git_skill_sha_available",
            all(re.fullmatch(r"[0-9a-f]{40}", sha or "") for sha in expected_sha.values()),
            str(expected_sha),
        )

        events_multi = base_dir / "events_multi.jsonl"
        payload_multi = {
            "conversationId": "conv-selftest-multi",
            "executionNum": 3,
            "transcriptPath": str(transcript),
            "cwd": alias_cwd_c,
            "modelName": "gemini-test-model",
            "terminationReason": "NO_TOOL_CALL",
            "error": "",
            "fullyIdle": True,
        }
        rc, out, err = invoke(payload_multi, args=["--events-path", str(events_multi)])
        check("multi_allow_stdout", is_allow(rc, out), f"rc={rc} out={out!r} err={err[:200]!r}")
        events = load_events(events_multi)
        check("multi_one_event", len(events) == 1, f"len={len(events)}")
        if events:
            ev = events[0]
            required_keys = {
                "event_id", "source", "conversation_id", "execution_num",
                "model_version", "termination_reason", "fully_idle", "outcome",
                "evidence_ref", "repo_head", "skills", "recorded_at",
            }
            check("event_fields_present", required_keys.issubset(ev.keys()), str(sorted(required_keys - set(ev))))
            check(
                "event_core_values",
                ev.get("source") == "antigravity"
                and ev.get("conversation_id") == "conv-selftest-multi"
                and ev.get("execution_num") == 3
                and ev.get("model_version") == "gemini-test-model"
                and ev.get("termination_reason") == "NO_TOOL_CALL"
                and ev.get("fully_idle") is True
                and ev.get("outcome") == "unknown"
                and ev.get("evidence_ref") == str(transcript)
                and ev.get("repo_head") == expected_head,
                json.dumps(ev, ensure_ascii=False)[:500],
            )
            expected_id = hashlib.sha256(b"conv-selftest-multi\x003").hexdigest()
            check("event_id_formula", ev.get("event_id") == expected_id, f"got={ev.get('event_id')} want={expected_id}")
            recorded_at = ev.get("recorded_at", "")
            try:
                datetime.strptime(recorded_at, "%Y-%m-%dT%H:%M:%SZ")
                utc_ok = recorded_at.endswith("Z")
            except Exception:
                utc_ok = False
            check("recorded_at_utc", utc_ok, str(recorded_at))
            got_skills = sorted(
                [
                    (item.get("skill"), item.get("skill_path"), item.get("commit_sha"))
                    for item in ev.get("skills", [])
                    if isinstance(item, dict)
                ],
                key=lambda item: (item[1] or "").lower(),
            )
            expected_skills = sorted(
                [
                    (skill.name, skill.rel_path, expected_sha[skill.rel_dir])
                    for skill in (skill_a, skill_b, skill_c)
                ],
                key=lambda item: item[1].lower(),
            )
            check(
                "double_encoded_alias_relative_references_three_skills",
                got_skills == expected_skills,
                f"got={got_skills} want={expected_skills}",
            )
            check(
                "skill_commit_sha_format",
                all(
                    isinstance(item[2], str) and re.fullmatch(r"[0-9a-f]{40}", item[2])
                    for item in got_skills
                ),
                str(got_skills),
            )
            check(
                "error_message_transcript_keeps_unknown",
                ev.get("outcome") == "unknown",
                str(ev.get("outcome")),
            )

        # Dedupe via CLI then env override.
        rc, out, err = invoke(payload_multi, args=["--events-path", str(events_multi)])
        check("dedupe_cli_allow", is_allow(rc, out), f"rc={rc} out={out!r}")
        check("dedupe_cli_no_duplicate", len(load_events(events_multi)) == 1)
        rc, out, err = invoke(
            payload_multi,
            env={EVENTS_ENV_VARS[0]: str(events_multi)},
        )
        check("dedupe_env_allow", is_allow(rc, out), f"rc={rc} out={out!r}")
        check("dedupe_env_no_duplicate", len(load_events(events_multi)) == 1)

        # Env override for events+dedupe, missing transcript, separate dedupe store.
        events_env = base_dir / "events_env.jsonl"
        dedupe_env = base_dir / "dedupe_env.jsonl"
        missing_transcript = base_dir / "missing_transcript.jsonl"
        payload_env = {
            "conversationId": "conv-selftest-env",
            "executionNum": 1,
            "transcriptPath": str(missing_transcript),
            "modelName": "m",
            "terminationReason": "NO_TOOL_CALL",
            "error": "",
            "fullyIdle": True,
        }
        rc, out, err = invoke(
            payload_env,
            env={
                EVENTS_ENV_VARS[0]: str(events_env),
                DEDUPE_ENV_VARS[0]: str(dedupe_env),
            },
        )
        check("env_override_missing_transcript_allow", is_allow(rc, out), f"rc={rc} out={out!r} err={err[:200]!r}")
        env_events = load_events(events_env)
        check(
            "env_override_events_dedupe_missing_transcript",
            len(env_events) == 1
            and env_events[0].get("skills") == []
            and env_events[0].get("outcome") == "unknown"
            and env_events[0].get("evidence_ref") == str(missing_transcript)
            and len(_read_event_ids(dedupe_env)) == 1,
            str(env_events)[:400],
        )
        rc, out, err = invoke(
            payload_env,
            env={
                EVENTS_ENV_VARS[0]: str(events_env),
                DEDUPE_ENV_VARS[0]: str(dedupe_env),
            },
        )
        check(
            "env_dedupe_store_no_duplicate",
            is_allow(rc, out) and len(load_events(events_env)) == 1 and len(_read_event_ids(dedupe_env)) == 1,
            f"rc={rc} out={out!r}",
        )

        # Delimiter avoids (cid, exec) concatenation collisions.
        events_key = base_dir / "events_key.jsonl"
        p_key1 = {"conversationId": "conv-1", "executionNum": 23, "fullyIdle": True, "transcriptPath": str(missing_transcript)}
        p_key2 = {"conversationId": "conv-12", "executionNum": 3, "fullyIdle": True, "transcriptPath": str(missing_transcript)}
        rc1, out1, _ = invoke(p_key1, args=["--events-path", str(events_key)])
        rc2, out2, _ = invoke(p_key2, args=["--events-path", str(events_key)])
        key_events = load_events(events_key)
        check(
            "dedupe_key_delimiter_no_collision",
            is_allow(rc1, out1)
            and is_allow(rc2, out2)
            and len(key_events) == 2
            and len({ev.get("event_id") for ev in key_events}) == 2
            and key_events[0].get("event_id") == hashlib.sha256(b"conv-1\x0023").hexdigest()
            and key_events[1].get("event_id") == hashlib.sha256(b"conv-12\x003").hexdigest(),
            str([ev.get("event_id") for ev in key_events]),
        )
        rc3, out3, _ = invoke(p_key1, args=["--events-path", str(events_key)])
        check("dedupe_key_repeat_skipped", is_allow(rc3, out3) and len(load_events(events_key)) == 2)

        # fullyIdle strict boolean tests.
        events_false = base_dir / "events_false.jsonl"
        for label, idle_value in (
            ("bool_false", False),
            ("str_false", "false"),
            ("str_true", "true"),
            ("int_one", 1),
        ):
            payload_idle = {
                "conversationId": "conv-idle-" + label,
                "executionNum": 0,
                "fullyIdle": idle_value,
                "terminationReason": "NO_TOOL_CALL",
                "error": "",
            }
            rc, out, _ = invoke(payload_idle, args=["--events-path", str(events_false)])
            check(f"fully_idle_{label}_allow", is_allow(rc, out), f"rc={rc} out={out!r}")
        rc, out, _ = invoke(
            {"conversationId": "conv-idle-missing", "executionNum": 0},
            args=["--events-path", str(events_false)],
        )
        check("fully_idle_missing_allow", is_allow(rc, out), f"rc={rc} out={out!r}")
        check("fully_idle_non_true_no_event", load_events(events_false) == [])

        # Negative outcomes from Stop payload only.
        events_neg = base_dir / "events_neg.jsonl"
        neg_payloads = [
            {
                "conversationId": "conv-neg-error",
                "executionNum": 0,
                "fullyIdle": True,
                "terminationReason": "NO_TOOL_CALL",
                "error": "boom",
            },
            {
                "conversationId": "conv-neg-term",
                "executionNum": 0,
                "fullyIdle": True,
                "terminationReason": "Error",
                "error": "",
            },
            {
                "conversationId": "conv-neg-nonstring",
                "executionNum": 0,
                "fullyIdle": True,
                "terminationReason": "NO_TOOL_CALL",
                "error": 123,
            },
        ]
        for payload_neg in neg_payloads:
            invoke(payload_neg, args=["--events-path", str(events_neg)])
        neg_events = load_events(events_neg)
        check(
            "negative_outcomes_payload_only",
            len(neg_events) == 3
            and [ev.get("outcome") for ev in neg_events] == ["negative", "negative", "unknown"],
            str([ev.get("outcome") for ev in neg_events]),
        )

        # Missing fields still tolerably record an unknown event.
        events_missing = base_dir / "events_missing.jsonl"
        rc, out, err = invoke({"fullyIdle": True}, args=["--events-path", str(events_missing)])
        check("missing_fields_allow", is_allow(rc, out), f"rc={rc} out={out!r}")
        missing_events = load_events(events_missing)
        check(
            "missing_fields_event",
            len(missing_events) == 1
            and missing_events[0].get("skills") == []
            and missing_events[0].get("conversation_id") == ""
            and missing_events[0].get("execution_num") is None
            and missing_events[0].get("outcome") == "unknown"
            and missing_events[0].get("event_id") == hashlib.sha256(b"\x00").hexdigest(),
            str(missing_events)[:400],
        )

        # Bad / empty stdin and invalid UTF-8 still fail open.
        events_bad = base_dir / "events_bad.jsonl"
        for label, raw_data in (
            ("bad_json", b"{not valid json"),
            ("empty", b""),
            ("json_array", b"[]"),
            ("invalid_utf8", b"\xff\xfe\x00"),
        ):
            rc, out, err = invoke(raw_data, args=["--events-path", str(events_bad)])
            check(f"bad_stdin_{label}_allow", is_allow(rc, out), f"rc={rc} out={out!r}")
        check("bad_stdin_no_event", load_events(events_bad) == [])

        # Git repo override to non-repo + missing git executable still no crash.
        fake_repo = base_dir / "not_a_git_repo"
        fake_repo.mkdir(parents=True, exist_ok=True)
        events_git = base_dir / "events_git.jsonl"
        payload_git = {
            "conversationId": "conv-git-fail",
            "executionNum": 2,
            "transcriptPath": str(transcript),
            "cwd": alias_cwd_c,
            "modelName": "m",
            "terminationReason": "NO_TOOL_CALL",
            "error": "",
            "fullyIdle": True,
        }
        rc, out, err = invoke(
            payload_git,
            args=["--events-path", str(events_git), "--git-repo", str(fake_repo)],
        )
        git_events = load_events(events_git)
        check(
            "git_repo_unavailable_still_records",
            is_allow(rc, out)
            and len(git_events) == 1
            and git_events[0].get("repo_head") == ""
            and len(git_events[0].get("skills", [])) == 3
            and all(item.get("commit_sha") == "" for item in git_events[0].get("skills", [])),
            f"rc={rc} out={out!r} ev={str(git_events)[:300]} err={err[:200]!r}",
        )
        events_git_bin = base_dir / "events_git_bin.jsonl"
        rc, out, err = invoke(
            payload_git,
            args=["--events-path", str(events_git_bin)],
            env={GIT_BIN_ENV_VAR: str(base_dir / "missing-git-binary.exe")},
        )
        git_bin_events = load_events(events_git_bin)
        check(
            "git_binary_missing_still_records",
            is_allow(rc, out)
            and len(git_bin_events) == 1
            and git_bin_events[0].get("repo_head") == ""
            and all(item.get("commit_sha") == "" for item in git_bin_events[0].get("skills", [])),
            f"rc={rc} out={out!r} ev={str(git_bin_events)[:300]}",
        )

        # Concurrent dedupe (8 processes, same cid+exec).
        events_conc = base_dir / "events_concurrent.jsonl"
        dedupe_conc = base_dir / "dedupe_concurrent.jsonl"
        payload_conc = {
            "conversationId": "conv-concurrent",
            "executionNum": 7,
            "transcriptPath": str(missing_transcript),
            "modelName": "m",
            "terminationReason": "NO_TOOL_CALL",
            "error": "",
            "fullyIdle": True,
        }
        raw_conc = json.dumps(payload_conc, ensure_ascii=False).encode("utf-8")
        conc_cmd = [
            python_exe, str(script_path),
            "--events-path", str(events_conc),
            "--dedupe-path", str(dedupe_conc),
        ]
        conc_env = base_env()
        procs = [
            subprocess.Popen(
                conc_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=conc_env,
            )
            for _ in range(8)
        ]
        conc_results: list[tuple[int, str, str] | None] = [None] * len(procs)

        def _communicate(index: int, proc: subprocess.Popen[bytes]) -> None:
            try:
                out_b, err_b = proc.communicate(input=raw_conc, timeout=45)
                conc_results[index] = (
                    proc.returncode,
                    out_b.decode("utf-8", errors="replace"),
                    err_b.decode("utf-8", errors="replace"),
                )
            except Exception as exc:
                conc_results[index] = (-1, "", repr(exc))

        threads = [
            threading.Thread(target=_communicate, args=(index, proc), daemon=True)
            for index, proc in enumerate(procs)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=50)
        conc_ok = all(
            result is not None and is_allow(result[0], result[1])
            for result in conc_results
        )
        conc_events = load_events(events_conc)
        conc_dedupe_ids = _read_event_ids(dedupe_conc)
        check(
            "concurrent_dedupe_single_event",
            conc_ok
            and len(conc_events) == 1
            and len(conc_dedupe_ids) == 1
            and conc_events[0].get("event_id") == hashlib.sha256(b"conv-concurrent\x007").hexdigest(),
            f"results={conc_results} events={len(conc_events)} dedupe={len(conc_dedupe_ids)}",
        )

        # usage_bridge hook integration (temp events + temp bridge state only).
        def _write_bridge_state(
            state_root: Path,
            candidate_id: str,
            insight_id: str,
            status: str,
            target_files: list[str],
        ) -> None:
            cand_dir = state_root / "candidates" / candidate_id
            cand_dir.mkdir(parents=True, exist_ok=True)
            (cand_dir / "manifest.json").write_text(
                json.dumps(
                    {
                        "candidate_id": candidate_id,
                        "insight_id": insight_id,
                        "target_files": target_files,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            (cand_dir / "state.json").write_text(
                json.dumps(
                    {
                        "candidate_id": candidate_id,
                        "insight_id": insight_id,
                        "status": status,
                        "validated_files": [],
                        "task_results": [],
                        "usage_count": 0,
                        "positive_effect_count": 0,
                        "regression_count": 0,
                        "history": [],
                        "round_id": "r-" + candidate_id,
                        "deployment_commit_sha": "a" * 40,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        def _read_usage_rows(state_root: Path) -> list[dict[str, Any]]:
            ledger_path = state_root / "usage_ledger.jsonl"
            if not ledger_path.is_file():
                return []
            return [
                json.loads(line)
                for line in ledger_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

        bridge_state = base_dir / "bridge_state"
        _write_bridge_state(
            bridge_state, "cand-selftest-a", "ins-selftest-a", "DEPLOYED", [skill_a.rel_path]
        )
        _write_bridge_state(
            bridge_state, "cand-selftest-b", "ins-selftest-b", "PROVEN", [skill_b.rel_path]
        )
        events_bridge = base_dir / "events_bridge.jsonl"
        expected_bridge_event_id = hashlib.sha256(b"conv-selftest-multi\x003").hexdigest()
        rc, out, err = invoke(
            payload_multi,
            args=["--events-path", str(events_bridge)],
            env={BRIDGE_STATE_ENV_VAR: str(bridge_state)},
        )
        bridge_events = load_events(events_bridge)
        bridge_rows = _read_usage_rows(bridge_state)
        bridge_state_a = json.loads(
            (bridge_state / "candidates" / "cand-selftest-a" / "state.json").read_text(
                encoding="utf-8"
            )
        )
        bridge_state_b = json.loads(
            (bridge_state / "candidates" / "cand-selftest-b" / "state.json").read_text(
                encoding="utf-8"
            )
        )
        bridge_row_a = next(
            (r for r in bridge_rows if r.get("candidate_id") == "cand-selftest-a"), {}
        )
        bridge_row_b = next(
            (r for r in bridge_rows if r.get("candidate_id") == "cand-selftest-b"), {}
        )
        check(
            "hook_bridge_allow_stdout",
            is_allow(rc, out) and len(bridge_events) == 1,
            f"rc={rc} out={out!r} err={err[:200]!r} events={len(bridge_events)}",
        )
        check(
            "hook_bridge_records_unknown_for_matching_candidates",
            len(bridge_rows) == 2
            and bridge_row_a.get("candidate_id") == "cand-selftest-a"
            and bridge_row_a.get("insight_id") == "ins-selftest-a"
            and bridge_row_a.get("outcome") == "unknown"
            and bridge_row_a.get("event_id") == expected_bridge_event_id
            and bridge_row_a.get("task_id") == "antigravity:conv-selftest-multi:3"
            and bridge_row_a.get("model_version") == "gemini-test-model"
            and bridge_row_a.get("note", "").startswith("antigravity hook skill=")
            and "termination_reason=NO_TOOL_CALL" in bridge_row_a.get("note", "")
            and not bridge_row_a.get("commit_sha")
            and not bridge_row_a.get("deployment_id")
            and bridge_row_b.get("candidate_id") == "cand-selftest-b"
            and bridge_row_b.get("outcome") == "unknown"
            and bridge_row_b.get("event_id") == expected_bridge_event_id,
            f"rows={str(bridge_rows)[:700]}",
        )
        check(
            "hook_bridge_never_positive",
            all(r.get("outcome") in ("unknown", "negative") for r in bridge_rows)
            and bridge_state_a.get("status") == "DEPLOYED"
            and bridge_state_b.get("status") == "PROVEN"
            and bridge_state_a.get("positive_effect_count") == 0
            and bridge_state_b.get("positive_effect_count") == 0
            and not any(
                t.get("outcome") == "positive"
                for t in (bridge_state_a.get("task_results") or [])
                + (bridge_state_b.get("task_results") or [])
            ),
            f"rows={str(bridge_rows)[:400]} a={str(bridge_state_a)[:200]} b={str(bridge_state_b)[:200]}",
        )

        rc, out, err = invoke(
            payload_multi,
            args=["--events-path", str(events_bridge)],
            env={BRIDGE_STATE_ENV_VAR: str(bridge_state)},
        )
        bridge_events_again = load_events(events_bridge)
        bridge_rows_again = _read_usage_rows(bridge_state)
        check(
            "hook_bridge_dedupe_does_not_duplicate",
            is_allow(rc, out)
            and len(bridge_events_again) == 1
            and len(bridge_rows_again) == len(bridge_rows),
            f"rc={rc} out={out!r} events={len(bridge_events_again)} rows={len(bridge_rows_again)}",
        )

        bridge_state_disabled = base_dir / "bridge_state_disabled"
        _write_bridge_state(
            bridge_state_disabled,
            "cand-selftest-a",
            "ins-selftest-a",
            "DEPLOYED",
            [skill_a.rel_path],
        )
        events_disabled = base_dir / "events_bridge_disabled.jsonl"
        rc, out, err = invoke(
            payload_multi,
            args=["--events-path", str(events_disabled)],
            env={BRIDGE_STATE_ENV_VAR: str(bridge_state_disabled), BRIDGE_ENV_VAR: "0"},
        )
        check(
            "hook_bridge_disabled_env_skips_bridge",
            is_allow(rc, out)
            and len(load_events(events_disabled)) == 1
            and _read_usage_rows(bridge_state_disabled) == []
            and not (bridge_state_disabled / "locks").exists(),
            f"rc={rc} out={out!r} rows={_read_usage_rows(bridge_state_disabled)}",
        )

        events_no_state = base_dir / "events_bridge_no_state.jsonl"
        rc, out, err = invoke(payload_multi, args=["--events-path", str(events_no_state)])
        check(
            "hook_bridge_nonprod_events_cli_no_prod_state",
            is_allow(rc, out) and len(load_events(events_no_state)) == 1,
            f"rc={rc} out={out!r} err={err[:200]!r}",
        )

        events_env_override = base_dir / "events_bridge_env_override.jsonl"
        rc, out, err = invoke(payload_multi, env={EVENTS_ENV_VARS[0]: str(events_env_override)})
        check(
            "hook_bridge_nonprod_events_env_no_prod_state",
            is_allow(rc, out) and len(load_events(events_env_override)) == 1,
            f"rc={rc} out={out!r} err={err[:200]!r}",
        )

        blocked_state = base_dir / "bridge_state_not_a_directory"
        blocked_state.write_text("not a directory", encoding="utf-8")
        events_badstate = base_dir / "events_bridge_badstate.jsonl"
        rc, out, err = invoke(
            payload_multi,
            args=["--events-path", str(events_badstate)],
            env={BRIDGE_STATE_ENV_VAR: str(blocked_state)},
        )
        check(
            "hook_bridge_bad_state_fail_open",
            is_allow(rc, out) and len(load_events(events_badstate)) == 1,
            f"rc={rc} out={out!r} err={err[:200]!r}",
        )

        import importlib.util
        import types

        hook_spec = importlib.util.spec_from_file_location(
            "antigravity_usage_hook_selftest_mod", script_path
        )
        assert hook_spec is not None and hook_spec.loader is not None
        hook_mod = importlib.util.module_from_spec(hook_spec)
        test_mod_name = "antigravity_usage_hook_selftest_mod"
        sys.modules[test_mod_name] = hook_mod
        hook_spec.loader.exec_module(hook_mod)
        fake_bridge = types.ModuleType("usage_bridge")
        called = {"count": 0}

        def _boom_ingest(*args: Any, **kwargs: Any) -> Any:
            called["count"] += 1
            raise RuntimeError("injected bridge failure")

        fake_bridge.ingest_event = _boom_ingest  # type: ignore[attr-defined]
        old_bridge_module = sys.modules.get("usage_bridge")
        old_bridge_env = os.environ.get(BRIDGE_ENV_VAR)
        old_bridge_state_env = os.environ.get(BRIDGE_STATE_ENV_VAR)
        try:
            sys.modules["usage_bridge"] = fake_bridge
            os.environ.pop(BRIDGE_ENV_VAR, None)
            os.environ[BRIDGE_STATE_ENV_VAR] = str(bridge_state)
            bridge_opts = hook_mod.HookOptions(
                events_path=events_bridge, dedupe_path=None, git_repo=SKILLS_ROOT, git_bin=None
            )
            raised_in_bridge = False
            try:
                hook_mod._call_usage_bridge({"event_id": "injected"}, bridge_opts)
            except Exception:
                raised_in_bridge = True
            check(
                "hook_bridge_exception_swallowed",
                not raised_in_bridge and called["count"] == 1,
                f"raised={raised_in_bridge} called={called['count']}",
            )

            def _boom_helper(*args: Any, **kwargs: Any) -> None:
                raise RuntimeError("injected helper failure")

            hook_mod._call_usage_bridge = _boom_helper  # type: ignore[attr-defined]
            events_failopen = base_dir / "events_bridge_failopen.jsonl"
            failopen_opts = hook_mod.HookOptions(
                events_path=events_failopen, dedupe_path=None, git_repo=SKILLS_ROOT, git_bin=None
            )
            process_raised = False
            try:
                hook_mod.process_event(payload_multi, failopen_opts)
            except Exception:
                process_raised = True
            failopen_events = load_events(events_failopen)
            check(
                "hook_process_event_fail_open_when_bridge_raises",
                not process_raised and len(failopen_events) == 1,
                f"raised={process_raised} events={len(failopen_events)}",
            )
        finally:
            if sys.modules.get(test_mod_name) is hook_mod:
                sys.modules.pop(test_mod_name, None)
            if old_bridge_module is None:
                sys.modules.pop("usage_bridge", None)
            else:
                sys.modules["usage_bridge"] = old_bridge_module
            if old_bridge_env is None:
                os.environ.pop(BRIDGE_ENV_VAR, None)
            else:
                os.environ[BRIDGE_ENV_VAR] = old_bridge_env
            if old_bridge_state_env is None:
                os.environ.pop(BRIDGE_STATE_ENV_VAR, None)
            else:
                os.environ[BRIDGE_STATE_ENV_VAR] = old_bridge_state_env

        # hooks.json validation: official native Stop schema = direct handler.
        hooks_text = HOOKS_JSON_D.read_text(encoding="utf-8") if HOOKS_JSON_D.is_file() else ""
        check("hooks_json_exists", bool(hooks_text), str(HOOKS_JSON_D))
        try:
            hooks_data = json.loads(hooks_text) if hooks_text else None
        except Exception:
            hooks_data = None
        check("hooks_json_parseable", isinstance(hooks_data, dict))
        hook_def = hooks_data.get("dsh-usage-telemetry") if isinstance(hooks_data, dict) else None
        stop_list = hook_def.get("Stop") if isinstance(hook_def, dict) else None
        first = stop_list[0] if isinstance(stop_list, list) and stop_list and isinstance(stop_list[0], dict) else None
        check("hooks_stop_direct_handler", isinstance(first, dict) and "hooks" not in first, str(first))
        check(
            "hooks_handler_fields",
            isinstance(first, dict)
            and first.get("type") == "command"
            and first.get("timeout") == 30,
            str(first),
        )
        command_str = first.get("command", "") if isinstance(first, dict) else ""
        command_paths = re.findall(r'"([^"]+)"', command_str)
        check(
            "hooks_command_paths_exist",
            len(command_paths) == 2
            and Path(command_paths[0]).is_file()
            and Path(command_paths[1]).is_file()
            and Path(command_paths[1]).resolve() == script_path,
            f"paths={command_paths}",
        )
        hooks_json_c = resolve_hooks_json_c()
        if hooks_json_c is None:
            # Home is unknown: D-side hooks.json was validated above; skip the C-side alias.
            c_same = True
            c_detail = "skipped: home unresolved (D-side hooks.json validated above)"
        else:
            try:
                c_same = hooks_json_c.is_file() and hooks_json_c.read_text(encoding="utf-8") == hooks_text
            except OSError:
                c_same = False
            c_detail = str(hooks_json_c)
        check("hooks_json_c_junction_alias", c_same, c_detail)

        # Import must stay safe without USERPROFILE/HOME (Path.home() raises there).
        no_home_env = base_env()
        for var in ("HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH"):
            no_home_env.pop(var, None)
        no_home_code = (
            "import importlib.util, sys; "
            "spec = importlib.util.spec_from_file_location('hook_no_home', sys.argv[1]); "
            "mod = importlib.util.module_from_spec(spec); "
            "sys.modules['hook_no_home'] = mod; "
            "spec.loader.exec_module(mod); "
            "print('IMPORT_OK', mod.resolve_hooks_json_c() is None)"
        )
        no_home_proc = subprocess.run(
            [python_exe, "-c", no_home_code, str(script_path)],
            capture_output=True, timeout=45, env=no_home_env,
        )
        no_home_out = no_home_proc.stdout.decode("utf-8", errors="replace").strip()
        no_home_err = no_home_proc.stderr.decode("utf-8", errors="replace").strip()
        check(
            "import_without_home_env",
            no_home_proc.returncode == 0 and no_home_out == "IMPORT_OK True",
            f"rc={no_home_proc.returncode} out={no_home_out[-200:]} err={no_home_err[-200:]}",
        )

        prod_after = (_snapshot(DEFAULT_EVENTS_PATH), _snapshot(prod_lock))
        check("production_events_untouched", prod_after == prod_before, f"before={prod_before} after={prod_after}")
        prod_tree_after = _snapshot_tree(DEFAULT_EVENTS_PATH.parent)
        changed_tree = sorted(
            key
            for key in set(prod_tree_before) | set(prod_tree_after)
            if prod_tree_before.get(key) != prod_tree_after.get(key)
        )
        check("production_state_tree_untouched", not changed_tree, f"changed={changed_tree[:10]}")
    finally:
        shutil.rmtree(base_dir, ignore_errors=True)

    for name in passed:
        print(f"PASS {name}")
    for name in failed:
        print(f"FAIL {name}")
    if failed:
        print(f"SELF-TEST FAILED ({len(passed)} passed, {len(failed)} failed)")
        return 1
    print(f"SELF-TEST OK ({len(passed)}/{len(passed)}); temp dir cleaned")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("self-test", "--self-test"):
        try:
            return run_self_test()
        except Exception as exc:
            try:
                print(f"antigravity_usage_hook self-test failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            except Exception:
                pass
            return 1
    try:
        return run_hook(args)
    except Exception as exc:
        try:
            print(f"antigravity_usage_hook error: {type(exc).__name__}: {exc}", file=sys.stderr)
        except Exception:
            pass
        try:
            emit_allow()
        except Exception:
            pass
        return 0


if __name__ == "__main__":
    sys.exit(main())
