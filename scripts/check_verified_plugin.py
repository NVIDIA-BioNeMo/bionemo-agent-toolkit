#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Check that the imported release still matches its reviewed snapshot.

This checks bytes, executable modes, package identity and the signed resource
inventory. It does not replace NVIDIA Skills signer trust, evaluation or OSRB review.
"""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys


REPO = Path(__file__).resolve().parents[1]
RECORD = Path('docs/verified-plugins/nvidia-bionemo.json')


def file_inventory(root: Path) -> dict[str, dict]:
    """Reject links and LFS placeholders instead of hashing incomplete packages."""
    if not root.is_dir() or root.is_symlink():
        raise ValueError('The release must be a physical directory')
    files = {}
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValueError(f'Symlink in release: {relative}')
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f'Unsupported filesystem entry: {relative}')
        data = path.read_bytes()
        if data.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
            raise ValueError(f'Unmaterialized LFS object: {relative}')
        files[relative] = {
            'sha256': hashlib.sha256(data).hexdigest(),
            'bytes': len(data),
            'executable': bool(path.stat().st_mode & stat.S_IXUSR),
        }
    return files


def inventory_digest(files: dict) -> str:
    return hashlib.sha256(json.dumps(files, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def evaluation_evidence(root: Path, files: dict, version: str) -> dict:
    """Describe retained evidence without treating a signature as a new eval."""
    benchmark = (root / 'BENCHMARK.md').read_text()
    match = re.search(r'\bv(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)\b', benchmark)
    benchmark_version = match.group(1) if match else None
    result_paths = ('eval-result.json', '.eval-results/eval-result.json',
                    '.eval-results/eval-results.json')
    return {
        'benchmark_version': benchmark_version,
        'benchmark_matches_release': benchmark_version == version,
        'canonical_result_files': [name for name in result_paths if name in files],
    }


def check_release(repo: Path = REPO) -> dict:
    record = json.loads((repo / RECORD).read_text())
    root = repo / record['path']
    files = file_inventory(root)
    if len(files) != record['file_count'] or inventory_digest(files) != record['inventory_sha256']:
        raise ValueError('Release bytes, file set or executable modes differ from the reviewed snapshot')
    for name in ('plugin.json', '.claude-plugin/plugin.json', '.codex-plugin/plugin.json'):
        manifest = json.loads((root / name).read_text())
        if (manifest['name'], manifest['version']) != (record['name'], record['version']):
            raise ValueError(f'Package identity differs from the release record: {name}')
    envelope = json.loads((root / 'plugin.oms.sig').read_text())['dsseEnvelope']
    statement = json.loads(base64.b64decode(envelope['payload'], validate=True))
    resources = statement['predicate']['resources']
    if len(resources) != record['signed_resource_count']:
        raise ValueError('Signed resource population differs from the reviewed snapshot')
    for resource in resources:
        relative = PurePosixPath(resource['name'])
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Signed resource path escapes the release')
        item = files.get(relative.as_posix())
        if (resource['algorithm'] != 'sha256' or item is None
                or item['sha256'] != resource['digest']):
            raise ValueError(f'Signed resource differs from retained bytes: {relative}')
    for name in ('BENCHMARK.md', 'plugin-card.md', 'evals/evals.json',
                 'LICENSE', 'LICENSE-APACHE-2.0',
                 'LICENSE-CC-BY-4.0', 'NOTICE'):
        if name not in files or not files[name]['bytes']:
            raise ValueError(f'Required release evidence or notice is absent: {name}')
    evidence = evaluation_evidence(root, files, record['version'])
    if evidence != record['evaluation_evidence']:
        raise ValueError('Evaluation evidence disclosure differs from the imported package')
    return {'name': record['name'], 'version': record['version'],
            'files': len(files), 'signed_resources': len(resources),
            'source_commit': record['source_commit'], 'status': 'snapshot_matches',
            'evaluation_evidence': evidence}


def main() -> int:
    try:
        print(json.dumps(check_release(), indent=2))
    except (ValueError, KeyError, OSError) as error:
        print(f'Verified release integrity check failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
