#!/usr/bin/env python3
"""Build a source ZIP from the reviewed public file set only."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from validate_release import ROOT, source_files, validate

def build(out: Path) -> dict:
    report = validate()
    out = out.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    archive = out / ('graduate-skills-v' + report['version'] + '.zip')
    files = source_files()
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for path in files:
            relative = path.relative_to(ROOT)
            name = (Path('graduate-skills') / relative).as_posix()
            z.write(path, name)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError('Archive integrity check failed')
        for path in files:
            name = (Path('graduate-skills') / path.relative_to(ROOT)).as_posix()
            if hashlib.sha256(z.read(name)).digest() != hashlib.sha256(path.read_bytes()).digest():
                raise ValueError('Archive content differs from source: ' + name)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (out / (archive.name + '.sha256')).write_text(digest + '  ' + archive.name + '\n', encoding='utf-8')
    return {'archive': str(archive), 'files': len(files), 'sha256': digest, 'integrity': 'passed'}

if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, default=ROOT / 'dist')
    args = cli.parse_args()
    print(json.dumps(build(args.out), ensure_ascii=False, indent=2))
