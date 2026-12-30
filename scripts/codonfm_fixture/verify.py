# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Reproduce the signed codonfm-score inspection ZIP without executing its contents."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile


HERE = Path(__file__).resolve().parent
TOOLKIT = HERE.parents[1]
CATALOG = TOOLKIT / "open-models-skills/codonfm"
PACKAGE = TOOLKIT / "skills/bionemo-agent-toolkit/skills"
FIXTURE = Path("codonfm-score/evals/files/codonfm_source.zip")


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def git(root, *args):
    # Read local objects only. Keep patch application in the temporary directory
    # even when the caller places TMPDIR inside a checkout.
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_CEILING_DIRECTORIES=str(root.parent))
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(key, None)
    executable = shutil.which("git")
    if not executable:
        raise ValueError("Git is required to verify the inspection patch")
    result = subprocess.run(
        [str(Path(executable).resolve()), "--no-replace-objects", "-c", "protocol.allow=never", *args],
        cwd=root, env=env, capture_output=True,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip())
    return result.stdout


def pack(root, record):
    """Reproduce the reviewed ZIP format independently of any vendored scripts."""
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("Unexpected symlink in the inspection snapshot")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = path.read_bytes()
    if files.keys() != record["sha256"].keys():
        raise ValueError("Patch changed the inspection file inventory")
    manifest = {
        "repository": record["repository"],
        "purpose": record["archive_purpose"],
        "sha256": {name: digest(files[name]) for name in sorted(files)},
    }
    files["source-manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in sorted(files):
            entry = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, files[name], compress_type=zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def rebuild(upstream=None, *, recipe=HERE, archive=CATALOG / FIXTURE):
    """Start from a local Git commit, or reverse the patch for an offline check."""
    recipe = recipe.resolve()
    record = json.loads((recipe / "upstream.json").read_text(encoding="utf-8"))
    commit = record["commit"]
    hashes = record["sha256"]
    patch = recipe / "inspection.patch"
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("Expected a full upstream Git commit ID")
    if len(hashes) != 44 or "run_dev.sh" not in hashes or any(
        name != "run_dev.sh" and not re.fullmatch(r"src/(?:\w+/)*\w+\.py", name)
        for name in hashes
    ):
        raise ValueError("Invalid inspection file inventory")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        if upstream is not None:
            upstream = upstream.resolve()
            if git(upstream, "cat-file", "-t", commit).strip() != b"commit":
                raise ValueError("The upstream revision must be a commit")
            names = git(upstream, "ls-tree", "-r", "--name-only", commit, "--", "src", "run_dev.sh")
            if set(names.decode().splitlines()) != set(hashes):
                raise ValueError("Upstream inventory differs from upstream.json")
            for name in hashes:
                data = git(upstream, "cat-file", "blob", f"{commit}:{name}")
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        else:
            # Reconstruct the original snapshot without fetching upstream in CI.
            if digest(archive.read_bytes()) != record["archive_digest"]:
                raise ValueError("Unexpected inspection archive digest")
            with zipfile.ZipFile(archive) as fixture:
                if sorted(fixture.namelist()) != sorted([*hashes, "source-manifest.json"]):
                    raise ValueError("Inspection archive inventory differs from upstream.json")
                for name in hashes:
                    target = root / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(fixture.read(name))
            # Preserve trailing spaces in the original sources on reverse application.
            git(root, "apply", "--reverse", "--whitespace=warn", str(patch))

        for name, expected in hashes.items():
            path = root / name
            if path.is_symlink() or digest(path.read_bytes()) != expected:
                raise ValueError(f"Upstream digest mismatch for {name}")

        git(root, "apply", "--whitespace=error", str(patch))
        rebuilt = pack(root, record)
        if digest(rebuilt) != record["archive_digest"]:
            raise ValueError("Rebuilt archive differs from the reviewed ZIP")
        return rebuilt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, help="Local CodonFM repository containing the pinned commit")
    parser.add_argument("--output", type=Path, help="Save the verified ZIP to a new file")
    args = parser.parse_args()
    try:
        data = rebuild(args.upstream)
        if args.output:
            with args.output.open("xb") as output:
                output.write(data)
            print(f"Wrote {args.output} ({digest(data)})")
            return
        for path in (CATALOG / FIXTURE, PACKAGE / FIXTURE):
            if path.read_bytes() != data:
                raise ValueError(f"Rebuilt ZIP differs from {path}")
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    method = "pinned Git commit" if args.upstream else "offline patch round trip"
    print(f"Verified both codonfm-score copies ({method}). {digest(data)}")


if __name__ == "__main__":
    main()
