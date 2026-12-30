#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# Upstream: NVIDIA-BioNeMo/Proteina-Complexa@6a4ec481bd0aec0b91511958f429c8486685ec44
# Source: .claude/skills/_shared/scripts/write_manifest.py
"""Write a private, non-executable audit record for a local Complexa directory.

Usage: write_manifest.py --output-dir DIR --skill NAME [--out FILE.json]
Arguments: use an existing result directory and a new filename in the current
directory. The legacy --command option is ignored. Do not pass credentials.
Output: a private JSON inventory without raw arguments, environment values,
absolute paths, user and host identifiers or inline configuration.
Exit codes: 0 on success, 2 for invalid input or a refused destination.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

MAX_CSV_POINTERS = 50


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--output-dir", type=Path, required=True, help="Local directory to inventory")
    p.add_argument("--command", help="Deprecated and ignored. Omit this argument.")
    p.add_argument("--skill", required=True, help="Installed skill name")
    p.add_argument("--out", type=Path, default=Path("run_manifest.json"), help="New local JSON filename")
    p.add_argument("--include-relative-paths", action="store_true",
                   help="Include up to 50 relative CSV filenames after reviewing them for private data")
    args = p.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.skill):
        p.error("Expected a skill name")
    if args.out.parent != Path(".") or args.out.suffix != ".json":
        p.error("Use a new JSON filename in the current directory")
    if not args.output_dir.is_dir() or args.output_dir.absolute() != args.output_dir.resolve():
        p.error("Expected an existing local directory without links or parent traversal")
    return args


def find_repo_root(start: Path) -> Path | None:
    """Walk up from `start` looking for a pyproject.toml. Returns None if not found."""
    for parent in [start, *start.parents]:
        if (parent / "pyproject.toml").exists():
            return parent
    return None


def git_sha(repo_root: Path | None) -> str:
    """Read Git metadata without running checkout-controlled commands."""
    if repo_root is None:
        return "unknown"

    def line(path: Path) -> str:
        if path.is_symlink() or not path.is_file():
            raise ValueError("Expected a regular Git metadata file")
        with path.open(encoding="utf-8") as stream:
            return stream.readline(4096).strip()

    try:
        gitdir = repo_root / ".git"
        if gitdir.is_symlink():
            return "unknown"
        common = gitdir
        if gitdir.is_file():
            # A linked worktree stores HEAD separately from the shared refs.
            prefix, sep, target = line(gitdir).partition(": ")
            if prefix != "gitdir" or not sep:
                return "unknown"
            linked = (repo_root / target).resolve()
            if linked.parent.name != "worktrees" or Path(line(linked / "gitdir")).resolve() != gitdir.resolve():
                return "unknown"
            gitdir, common = linked, linked.parent.parent
        oid = line(gitdir / "HEAD")
        if oid.startswith("ref: "):
            ref = oid[5:]
            if (not ref.startswith("refs/heads/") or "\\" in ref
                    or any(part in {"", ".", ".."} for part in ref.split("/"))):
                return "unknown"
            loose = common / ref
            if not loose.resolve().is_relative_to(common.resolve()):
                return "unknown"
            if loose.exists():
                oid = line(loose)
            else:
                packed = common / "packed-refs"
                if packed.is_symlink() or not packed.is_file():
                    return "unknown"
                with packed.open(encoding="utf-8") as refs:
                    oid = next((row.split(" ", 1)[0] for row in refs
                                if row.rstrip().endswith(" " + ref)), "")
        return oid if re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", oid) else "unknown"
    except (OSError, ValueError, RuntimeError):
        return "unknown"


def collect_csv_pointers(output_dir: Path) -> list[str]:
    """Collect only explicitly requested, local relative names."""
    files = []
    for path in output_dir.rglob("*.csv"):
        if not path.is_symlink() and path.is_file() and path.resolve() == path.absolute():
            files.append(str(path.relative_to(output_dir)))
            if len(files) == MAX_CSV_POINTERS:
                break
    return sorted(files)


def main() -> int:
    args = parse_args()
    if args.command:
        print("Ignoring deprecated --command. Omit it to keep arguments out of process listings.")
    # Configurations may contain secrets and references to arbitrary local files.
    # Never read them or follow checkpoint paths for an audit record.
    manifest = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "skill": args.skill,
        "git_sha": git_sha(find_repo_root(Path.cwd())),
        "pointers": {
            "csv_files": collect_csv_pointers(args.output_dir) if args.include_relative_paths else [],
        },
        "notes": {"csv_pointers_cap": MAX_CSV_POINTERS, "replayable": False},
    }
    try:
        fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(manifest, stream, indent=2)
            stream.write("\n")
    except OSError:
        print("Cannot create a new private manifest. Check the destination and permissions.")
        return 2
    print("Created a private audit record. Review it before sharing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
