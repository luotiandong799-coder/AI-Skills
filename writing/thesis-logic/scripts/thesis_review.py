#!/usr/bin/env python3
"""Offline, advisory checks for declared thesis structure, prose and project lessons.

This tool does not infer argument validity, verify sources, train a model or edit
manuscripts. Successful processing returns 0; invalid input or an I/O failure
returns 2 with a typed JSON error. Outputs must be JSON files distinct from inputs.
Learning reports use new batch paths and never replace an existing output.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

MAX_INPUT_BYTES = 16 * 1024 * 1024
FLAGS = {"external_verification_performed": False, "semantic_review_required": True}


class InputError(ValueError):
    def __init__(self, code: str, message: str, location: str | None = None):
        super().__init__(message)
        self.code, self.location = code, location


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise InputError("cli_error", message)


def report(command: str, status: str, **fields: Any) -> dict:
    return {"schema_version": 1, "command": command, "status": status, **FLAGS, **fields}


def read_bytes(path: Path) -> bytes:
    try:
        with path.open("rb") as stream:
            content = stream.read(MAX_INPUT_BYTES + 1)
    except OSError as error:
        raise InputError("input_io_error", str(error)) from error
    if len(content) > MAX_INPUT_BYTES:
        raise InputError("input_too_large", f"Input exceeds {MAX_INPUT_BYTES} bytes.")
    return content


def decode(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise InputError("invalid_encoding", "Input must be UTF-8 text.") from error


def unique_pairs(pairs: list[tuple[str, Any]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("invalid_json", "Duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise InputError("invalid_json", "Non-finite JSON numbers are not supported: " + value)


def read_json(content: bytes) -> dict:
    try:
        data = json.loads(decode(content), object_pairs_hook=unique_pairs, parse_constant=reject_constant)
    except json.JSONDecodeError as error:
        raise InputError("invalid_json", error.msg, f"line {error.lineno}, column {error.colno}") from error
    except RecursionError as error:
        raise InputError("invalid_json", "JSON nesting is too deep.") from error
    if not isinstance(data, dict):
        raise InputError("schema_error", "The input must be a JSON object.", "$")
    if "schema_version" in data and (type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise InputError("schema_error", "Only schema_version 1 is supported.", "schema_version")
    pending = [data]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            pending.extend(item.keys())
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, str):
            try:
                item.encode("utf-8")
            except UnicodeEncodeError as error:
                raise InputError("invalid_json_unicode", "JSON contains an unpaired Unicode surrogate.") from error
    return data


def string(data: dict, key: str, location: str, *, optional: bool = False) -> str | None:
    if optional and key not in data:
        return None
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InputError("schema_error", "Expected a non-empty string.", location + "." + key)
    return value.strip()


def strings(data: dict, key: str, location: str, *, default: bool = False) -> list[str]:
    value = data.get(key, [] if default else None)
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise InputError("schema_error", "Expected an array of non-empty strings.", location + "." + key)
    values = [x.strip() for x in value]
    if len(values) != len(set(values)):
        raise InputError("schema_error", "Duplicate list entries are ambiguous.", location + "." + key)
    return values


def check_output(output: Path, source: Path, command: str) -> None:
    if output.suffix.lower() != ".json":
        raise InputError("unsafe_output", "Output must use the .json extension.")
    resolved, input_resolved = output.resolve(), source.resolve()
    same = os.path.normcase(str(resolved)) == os.path.normcase(str(input_resolved))
    if output.exists() and source.exists():
        same = same or os.path.samefile(output, source)
    if same:
        raise InputError("output_conflict", "Output must not overwrite the input file.")
    if output.is_symlink():
        raise InputError("unsafe_output", "Refusing to replace an output symbolic link.")
    if command == "learn":
        roots = [Path.home() / ".codex/skills", Path.home() / ".agents/skills"]
        if os.environ.get("CODEX_HOME"):
            roots.append(Path(os.environ["CODEX_HOME"]).expanduser() / "skills")
        if any(resolved.is_relative_to(root.resolve()) for root in roots):
            raise InputError("unsafe_output", "Project lessons cannot be written into a global skills directory.")
        if output.exists():
            raise InputError("existing_lesson_output", "The learning output already exists. Choose a new batch JSON path; existing history is not merged or replaced.")


def write_json(output: Path, data: dict, *, exclusive: bool = False) -> None:
    temporary = None
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=output.parent, prefix=".thesis-review-", suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        if exclusive:
            try:
                os.link(temporary, output)
            except FileExistsError as error:
                raise InputError("existing_lesson_output", "The learning output already exists. Choose a new batch JSON path; existing history is not merged or replaced.") from error
        else:
            os.replace(temporary, output)
            temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def dependency_cycles(graph: dict[str, list[str]]) -> list[list[str]]:
    """Return observed DFS back-edge cycles, without claiming exhaustive enumeration."""
    color = {node: 0 for node in graph}
    cycles, observed = [], set()
    for root in graph:
        if color[root]:
            continue
        path, positions = [root], {root: 0}
        color[root] = 1
        stack = [(root, iter(graph[root]))]
        while stack:
            node, children = stack[-1]
            child = next(children, None)
            if child is None:
                stack.pop()
                color[node] = 2
                positions.pop(node)
                path.pop()
            elif color[child] == 0:
                color[child] = 1
                positions[child] = len(path)
                path.append(child)
                stack.append((child, iter(graph[child])))
            elif color[child] == 1:
                cycle = path[positions[child]:]
                signature = min(tuple(cycle[i:] + cycle[:i]) for i in range(len(cycle)))
                if signature not in observed:
                    observed.add(signature)
                    cycles.append(list(signature) + [signature[0]])
    return cycles


def outline(data: dict) -> dict:
    project = string(data, "project_id", "$", optional=True)
    supplied = set(strings(data, "available_inputs", "$", default=True))
    chapters = data.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        raise InputError("schema_error", "chapters must be a non-empty array.", "chapters")
    nodes = {}
    for index, chapter in enumerate(chapters):
        location = f"chapters[{index}]"
        if not isinstance(chapter, dict):
            raise InputError("schema_error", "Each chapter must be an object.", location)
        identity = string(chapter, "id", location)
        if identity in nodes:
            raise InputError("schema_error", "Chapter IDs must be unique.", location + ".id")
        nodes[identity] = {"id": identity, "question": string(chapter, "question", location), "purpose": string(chapter, "purpose", location)}
        for key in ["requires", "provides", "depends_on", "handoff_to"]:
            nodes[identity][key] = strings(chapter, key, location)
        if "title" in chapter:
            nodes[identity]["title"] = string(chapter, "title", location)
    issues, requirements, handoffs = [], [], []
    for chapter in nodes.values():
        identity = chapter["id"]
        for field in ["depends_on", "handoff_to"]:
            for other in chapter[field]:
                if other not in nodes:
                    issues.append({"code": "unknown_chapter", "chapter": identity, "field": field, "target": other})
        for requirement in chapter["requires"]:
            providers = [other for other in chapter["depends_on"] if other in nodes and requirement in nodes[other]["provides"]]
            if requirement in supplied:
                providers.append("project.available_inputs")
            requirements.append({"chapter": identity, "requires": requirement, "providers": providers})
            if not providers:
                issues.append({"code": "unresolved_requirement", "chapter": identity, "requires": requirement, "unconnected_providers": [other for other, value in nodes.items() if requirement in value["provides"]]})
        for target in chapter["handoff_to"]:
            if target not in nodes:
                continue
            shared = sorted(set(chapter["provides"]) & set(nodes[target]["requires"]))
            handoffs.append({"from": identity, "to": target, "matching_declared_items": shared})
            if not shared:
                issues.append({"code": "handoff_without_matching_requirement", "chapter": identity, "target": target})
            if identity not in nodes[target]["depends_on"]:
                issues.append({"code": "handoff_missing_dependency", "chapter": identity, "target": target})
    graph = {identity: [other for other in chapter["depends_on"] if other in nodes] for identity, chapter in nodes.items()}
    cycles = dependency_cycles(graph)
    issues.extend({"code": "dependency_cycle", "chapters": cycle} for cycle in cycles)
    return report("outline", "issues_found" if issues else "no_declared_structure_issues_found", project_id=project, chapters=len(nodes), checked_structure=list(nodes.values()), requirements=requirements, handoffs=handoffs, issues=issues, cycles_exhaustively_enumerated=False, interpretation="Checks exact declared items and dependency links only. A clean report does not establish argument validity, complete coverage or chapter coherence.")


VAGUE_PHRASES = [
    ("generic_significance", r"具有重要意义|发挥(?:着|了)?重要作用|产生(?:了)?积极影响|在一定程度上"),
    ("unspecified_performance", r"显著提高(?:了)?(?:系统|整体)?性能"),
    ("generic_significance", r"\b(?:plays? an important role|has important implications|has a positive impact)\b"),
    ("unspecified_performance", r"\bsignificantly improves? (?:overall |system )?performance\b"),
]
QUESTIONS = {
    "object": "Which object, actor, institution, text, system or process is meant?",
    "relation": "What specific action, relationship, comparison or interpretation is asserted?",
    "conditions": "Which context, scope or conditions materially affect this statement?",
    "evidence": "Which supplied data, derivation, document or source location supports the wording? Use numbers only when applicable and supported.",
}


def precision(text: str) -> dict:
    if not text.strip():
        raise InputError("schema_error", "The draft must contain text.")
    candidates, fence, offset = [], None, 0
    for line_number, line in enumerate(text.splitlines(keepends=True), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if fence is None:
                fence = marker.group(1)[0]
            elif marker.group(1)[0] == fence:
                fence = None
            offset += len(line)
            continue
        if fence is None:
            for code, pattern in VAGUE_PHRASES:
                for match in re.finditer(pattern, line, re.I):
                    candidates.append({"code": code, "line": line_number, "column": match.start() + 1, "start_character": offset + match.start(), "end_character": offset + match.end(), "matched_phrase": match.group(), "rewriting_questions": dict(QUESTIONS)})
        offset += len(line)
    candidates.sort(key=lambda item: item["start_character"])
    return report("precision", "candidates_found" if candidates else "no_listed_phrase_candidates_found", candidate_count=len(candidates), candidates=candidates, automatic_rewrites_performed=False, location_units="Unicode character offsets; line and column are one-based", interpretation="Candidates are prompts for contextual review, not errors or scores. Listed phrases may be justified; absence of matches does not establish precise prose. No universal numerical reporting requirement applies.")


def learn(data: dict, source_hash: str) -> dict:
    if data.get("scope") != "project":
        raise InputError("unsupported_scope", "Only project-scoped feedback is supported.", "scope")
    project = string(data, "project_id", "$")
    entries = data.get("feedback")
    if not isinstance(entries, list) or not entries:
        raise InputError("schema_error", "feedback must be a non-empty array.", "feedback")
    lessons, seen = [], set()
    for index, entry in enumerate(entries):
        location = f"feedback[{index}]"
        if not isinstance(entry, dict):
            raise InputError("schema_error", "Each feedback item must be an object.", location)
        if entry.get("scope", "project") != "project":
            raise InputError("unsupported_scope", "Feedback cannot promote a global rule.", location + ".scope")
        accepted = entry.get("author_accepted", False)
        if type(accepted) is not bool:
            raise InputError("schema_error", "author_accepted must be a Boolean declaration.", location + ".author_accepted")
        identity = string(entry, "id", location, optional=True) or f"L{index + 1:03d}"
        if identity in seen:
            raise InputError("schema_error", "Feedback IDs must be unique.", location + ".id")
        seen.add(identity)
        lesson = {"id": identity, "scope": "project", "project_id": project, "status": "author_accepted" if accepted else "candidate", "author_accepted": accepted, "acceptance_basis": "input_declaration_not_independently_verified" if accepted else "not_declared_accepted", "source_sha256": source_hash}
        for key in ["issue", "lesson", "applies_when", "source"]:
            lesson[key] = string(entry, key, location)
        if "revision" in entry:
            lesson["revision"] = string(entry, "revision", location)
        lessons.append(lesson)
    return report("learn", "project_lessons_recorded", project_id=project, scope="project", feedback_source_sha256=source_hash, lessons=lessons, author_acceptance_independently_verified=False, global_skill_modified=False, model_training_performed=False, interpretation="This file records supplied feedback and acceptance declarations. Code cannot verify authorship, approval truth, scientific correctness or suitability outside this project. It never promotes rules into global skill instructions.")


def make_parser() -> Parser:
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)
    for name, flag in [("outline", "--map"), ("precision", "--draft"), ("learn", "--feedback")]:
        command = commands.add_parser(name)
        command.add_argument(flag, dest="source", type=Path, required=True)
        command.add_argument("--out", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args, safe_output = None, None
    try:
        args = make_parser().parse_args(argv)
        check_output(args.out, args.source, args.command)
        safe_output = args.out
        content = read_bytes(args.source)
        if args.command == "outline":
            result = outline(read_json(content))
        elif args.command == "precision":
            result = precision(decode(content))
        else:
            result = learn(read_json(content), hashlib.sha256(content).hexdigest())
        result["input_sha256"] = hashlib.sha256(content).hexdigest()
        write_json(args.out, result, exclusive=args.command == "learn")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (InputError, OSError) as error:
        if isinstance(error, InputError) and error.code == "existing_lesson_output":
            safe_output = None
        message = str(error).encode("utf-8", errors="replace").decode("utf-8")
        result = report(args.command if args else "unknown", "input_error", error={"code": error.code if isinstance(error, InputError) else "output_io_error", "message": message, "location": error.location if isinstance(error, InputError) else None})
        if safe_output is not None:
            try:
                write_json(safe_output, result, exclusive=args.command == "learn")
            except (InputError, OSError):
                pass
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
