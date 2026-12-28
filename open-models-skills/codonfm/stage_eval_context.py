# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

"""Repack a reviewed, expanded inspection fixture without running its code.

Use --source-root for the directory containing src/ and the reviewed run_dev.sh.
The public checkout's default launcher and dependency files are not eval inputs.
"""

import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile


SKILLS = Path(__file__).resolve().parent
LAUNCHER_SHA256 = "7abe9097378ac763c67dbf593a116ff5327c3f882bb53eb11af965183060f684"


def build_context(root: Path) -> bytes:
    source = root / "src"
    if source.is_symlink() or not source.is_dir():
        raise ValueError("Expected a regular src directory")
    paths = sorted(source.rglob("*.py"))
    if not paths or any(p.is_symlink() or not p.is_file() for p in paths):
        raise ValueError("Expected regular Python source files")
    launcher = root / "run_dev.sh"
    if launcher.is_symlink() or not launcher.is_file():
        raise ValueError("Expected a reviewed launcher")
    contents = {"run_dev.sh": launcher.read_bytes()}
    if hashlib.sha256(contents["run_dev.sh"]).hexdigest() != LAUNCHER_SHA256:
        raise ValueError("Review changes to the launcher before updating its digest")
    for path in paths:
        contents[path.relative_to(root).as_posix()] = path.read_bytes()
    contents["source-manifest.json"] = (json.dumps({
        "repository": "https://github.com/NVIDIA-BioNeMo/CodonFM",
        "purpose": ("Offline inspection only. The launcher and selected Python sources are "
                    "security-adapted. Build files, dependency manifests and weights are omitted."),
        "sha256": {name: "sha256:" + hashlib.sha256(data).hexdigest()
                   for name, data in sorted(contents.items())},
    }, indent=2) + "\n").encode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(contents.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = build_context(args.source_root)
    except ValueError as exc:
        parser.error(str(exc))
    for descriptor in sorted(SKILLS.glob("codonfm-*/SKILL.md")):
        dest = descriptor.parent / "evals/files/codonfm_source.zip"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(f"{dest.relative_to(SKILLS)}: {len(data)} bytes")


if __name__ == "__main__":
    main()
