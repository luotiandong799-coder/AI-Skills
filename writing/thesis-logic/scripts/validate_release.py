#!/usr/bin/env python3
"""Development checks for the public source package; not scholarly validation."""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

try:
    import yaml
except ImportError as error:
    raise SystemExit('Install development dependencies: python -m pip install -r requirements-dev.txt') from error

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = {'SKILL.md', 'README.md', 'README_EN.md', 'LICENSE', 'CONTRIBUTING.md', 'CHANGELOG.md', 'CITATION.cff', 'requirements-dev.txt', '.gitignore', '.gitattributes'}
SOURCE_DIRS = {'agents', 'references', 'scripts', 'examples', '.github'}
TEXT_SUFFIXES = {'.md', '.txt', '.py', '.yaml', '.yml', '.json', '.cff'}
SKIP_DIRS = {'__pycache__', '.git', '.venv', 'venv', 'dist', 'build'}

def source_files(root: Path = ROOT) -> list[Path]:
    files = []
    for name in sorted(ROOT_FILES):
        path = root / name
        if not path.is_file():
            raise ValueError('Missing public source file: ' + name)
        files.append(path)
    for name in sorted(SOURCE_DIRS):
        folder = root / name
        if not folder.is_dir():
            raise ValueError('Missing public source directory: ' + name)
        for path in sorted(folder.rglob('*')):
            if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
                continue
            if path.is_symlink():
                raise ValueError('Symbolic link in public sources: ' + str(path.relative_to(root)))
            if path.is_file():
                if path.suffix.lower() not in TEXT_SUFFIXES:
                    raise ValueError('Unexpected public file type: ' + str(path.relative_to(root)))
                files.append(path)
    return files

def validate(root: Path = ROOT) -> dict:
    files = source_files(root)
    skill_text = (root / 'SKILL.md').read_text(encoding='utf-8')
    if re.search(r'[\u4e00-\u9fff]', skill_text):
        raise ValueError('SKILL.md must use English instructions.')
    match = re.match(r'^---\s*\n(.*?)\n---', skill_text, re.S)
    if not match:
        raise ValueError('Missing SKILL.md frontmatter')
    skill = yaml.safe_load(match.group(1))
    if skill.get('name') != 'graduate-skills' or not skill.get('description'):
        raise ValueError('Incorrect skill identity')
    version = skill['metadata']['version']
    ui = yaml.safe_load((root / 'agents/openai.yaml').read_text(encoding='utf-8'))
    if ui['interface']['display_name'] != 'Graduate Skills':
        raise ValueError('Incorrect display name')
    if '$graduate-skills' not in ui['interface']['default_prompt']:
        raise ValueError('Default prompt must contain the invocation')
    if not 25 <= len(ui['interface']['short_description']) <= 64:
        raise ValueError('UI short description length must be 25–64 characters')
    if ui.get('policy', {}).get('allow_implicit_invocation', True) is not True:
        raise ValueError('Automatic discovery must remain enabled')
    citation = yaml.safe_load((root / 'CITATION.cff').read_text(encoding='utf-8'))
    if str(citation.get('version')) != str(version) or citation.get('license') != 'MIT':
        raise ValueError('Citation version/license mismatch')
    if citation.get('cff-version') != '1.2.0' or not citation.get('authors'):
        raise ValueError('Incomplete citation metadata')
    if 'MIT License' not in (root / 'LICENSE').read_text(encoding='utf-8'):
        raise ValueError('MIT license missing')
    privacy_patterns = [
        re.compile(r'(?i)\b[A-Z]:[/\\]Users[/\\][^/\\\s]+'),
        re.compile(r'(?i)/(?:home|Users)/[A-Za-z0-9_.-]+/'),
        re.compile(r'\bgh[pousr]_[A-Za-z0-9]{25,}\b'),
        re.compile(r'\bgithub_pat_[A-Za-z0-9_]{25,}\b'),
    ]
    for path in files:
        text = path.read_text(encoding='utf-8-sig')
        relative = str(path.relative_to(root))
        if path.suffix == '.md' and '[TODO:' in text:
            raise ValueError('Unfinished scaffold in ' + relative)
        if any(pattern.search(text) for pattern in privacy_patterns):
            raise ValueError('Possible personal path/token in ' + relative)
        if path.suffix == '.py':
            ast.parse(text, filename=relative)
        elif path.suffix == '.json':
            json.loads(text)
        elif path.suffix in {'.yaml', '.yml'}:
            yaml.safe_load(text)
        if path.suffix == '.md':
            for target in re.findall(r'\]\(([^)]+)\)', text):
                if '://' in target or target.startswith('#'):
                    continue
                target_path = target.split('#', 1)[0]
                if target_path and not (path.parent / target_path).resolve().is_file():
                    raise ValueError('Broken local link in ' + relative + ': ' + target)
    return {'status': 'passed', 'version': version, 'public_source_files': len(files), 'private_project_records_in_package': False, 'external_scientific_verification': False}

if __name__ == '__main__':
    print(json.dumps(validate(), ensure_ascii=False, indent=2))
