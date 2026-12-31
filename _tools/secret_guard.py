#!/usr/bin/env python3
"""Pre-commit guard: block API keys, passwords, tokens from entering GitHub."""
import re
import subprocess
import sys
from pathlib import Path

EXIT_OK = 0
EXIT_BLOCK = 1

PATTERNS = [
    ("private key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("OpenAI-style key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{30,}\.[A-Za-z0-9_-]{20,}\.")),
]

ASSIGN = re.compile(
    r"(?i)\b(api[_-]?key|secret[_-]?key|client[_-]?secret|password|passwd|access[_-]?token|auth[_-]?token|bearer[_-]?token)\b"
    r"\s*[:=]\s*['\"]?([A-Za-z0-9_\-./+=]{16,})['\"]?"
)
PLACEHOLDER = re.compile(
    r"(?i)(your|example|placeholder|changeme|dummy|fake|test|redacted|sample|ph_[a-z0-9]|xxx|todo|<.*>|\$\{|\{\{|\*\*\*)"
)
SKIP_NAMES = re.compile(r"(?i)(\.example$|\.sample$|^secret_guard\.py$|^desensitize_repo\.py$)")
ALLOW_MARK = re.compile(r"(?i)(desensitize:fake|自测假令牌|fake[_-]?token|fake[_-]?key)")


def staged_files():
    out = subprocess.check_output(
        ["git", "-c", "core.quotepath=false", "diff", "--cached",
         "--name-only", "--diff-filter=ACM"],
        text=True, errors="replace",
    )
    return [line.strip() for line in out.splitlines() if line.strip()]


def staged_content(path):
    try:
        return subprocess.check_output(
            ["git", "show", f":{path}"], text=True, errors="replace"
        )
    except subprocess.CalledProcessError:
        return ""


def scan(path, text):
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARK.search(line):
            continue
        for label, pat in PATTERNS:
            if pat.search(line):
                hits.append((i, label))
                break
        else:
            m = ASSIGN.search(line)
            if m:
                val = m.group(2)
                if not PLACEHOLDER.search(val) and not PLACEHOLDER.search(line):
                    hits.append((i, f"credential assignment: {m.group(1)}"))
    return hits


def main():
    files = staged_files()
    findings = []
    for path in files:
        if SKIP_NAMES.search(path):
            continue
        for lineno, label in scan(path, staged_content(path)):
            findings.append(f"  {path}:{lineno}  [{label}]")
    if findings:
        print("BLOCKED: potential API key / password / token in staged files:")
        print("\n".join(findings[:30]))
        print("Remove the secret or move it to an untracked local file (.env is gitignored).")
        return EXIT_BLOCK
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
