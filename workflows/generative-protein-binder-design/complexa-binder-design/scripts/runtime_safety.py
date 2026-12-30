# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Process and filesystem checks for operator-approved local operations."""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from boltz2_endpoint import child_environment

_ROOT = Path(__file__).resolve().parents[1]
_VALIDATOR = _ROOT / "scripts/validate_binders.py"
_DOWNLOAD_HELPERS = {
    _ROOT / "vendor/science-skills/uniprot_database/scripts/uniprot_tools.py",
    _ROOT / "vendor/science-skills/alphafold_database_fetch_and_analyze/scripts/fetch_structure.py",
}
_HELPERS = {
    *_DOWNLOAD_HELPERS,
    _VALIDATOR,
    _ROOT / "scripts/fetch_target_msa_colabfold.py",
    _ROOT / "vendor/ipsae/ipsae.py",
}


def local_path(root: Path, *parts: str) -> Path:
    """Resolve a descendant of a trusted directory, rejecting symlink redirects."""
    root = root.expanduser().absolute()
    path = root.joinpath(*parts)
    if (root == root.parent or not path.is_relative_to(root) or ".." in path.parts or path == root
            or path.resolve() != path):
        raise ValueError(f"Expected a path inside {root} with no symlinks")
    return path


def checkout() -> Path:
    value = os.environ.get("COMPLEXA_REPO")
    if not value:
        raise ValueError("Set COMPLEXA_REPO to a trusted, local checkout")
    root = Path(value).expanduser()
    if (not root.is_absolute() or root == root.parent
            or not local_path(root, "configs").is_dir()):
        raise ValueError("COMPLEXA_REPO needs an absolute checkout path with configs/")
    return root


def checked_name(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", value):
        raise ValueError("Expected a simple local name, without path separators")
    return value


def output_label(stem: str) -> str:
    """Keep the input path intact and derive one bounded output component."""
    if len(stem) <= 100 and re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", stem):
        return stem
    # Keep distinct names distinct when normalization removes characters.
    prefix = re.sub(r"[^A-Za-z0-9]+", "_", stem).strip("_")[:80] or "input"
    suffix = hashlib.sha256(os.fsencode(stem)).hexdigest()[:12]
    return f"{prefix}_{suffix}"


def copy_regular(source: Path, directory: Path, name: str) -> Path:
    """Copy data only. Never follow an output link or inherit executable bits."""
    dest = local_path(directory, checked_name(name))
    source = Path(source)
    with os.fdopen(os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("Expected a regular input file")
        if dest == source.absolute():
            return dest
        directory.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(dir=directory)
        try:
            with os.fdopen(fd, "wb") as tmp:
                shutil.copyfileobj(stream, tmp)
            os.replace(temporary, dest)
        finally:
            Path(temporary).unlink(missing_ok=True)
    return dest


def open_lock(path: Path):
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Expected a regular lock file with one link")
        return os.fdopen(fd, "r+")
    except BaseException:
        os.close(fd)
        raise


def _executable(value: str, expected: str) -> str:
    # Resolve before changing directory. Do not use relative PATH entries.
    search = os.pathsep.join(p for p in os.get_exec_path() if os.path.isabs(p))
    installed = shutil.which(expected, path=search)
    choices = {Path(installed)} if installed else set()
    if expected == "complexa":
        choices.add(checkout() / ".venv/bin/complexa")
    path = Path(installed or "") if value == expected else Path(value)
    if (path not in choices or not path.is_absolute() or not path.is_file()
            or not os.access(path, os.X_OK) or path.resolve().name != expected
            or any(p.stat().st_mode & stat.S_IWOTH for p in
                   (path, path.parent, path.resolve().parent))):
        raise ValueError(f"Expected a trusted {expected} executable")
    return str(path)


def _download_proxies() -> dict[str, str]:
    """Forward only opt-in proxy settings to the two public download helpers."""
    if os.environ.get("COMPLEXA_USE_PROXY") != "1":
        return {}
    proxies = {}
    for key in ("http_proxy", "https_proxy", "no_proxy"):
        # Match urllib's lowercase precedence and ignore CGI's HTTP_PROXY header.
        value = os.environ.get(key)
        if value is None and not (key == "http_proxy" and "REQUEST_METHOD" in os.environ):
            value = os.environ.get(key.upper())
        if not value:
            continue
        if key != "no_proxy":
            try:
                url = urlsplit(value)
                valid = (url.scheme in {"http", "https"} and url.hostname and url.port != 0
                         and url.username is None and url.path in {"", "/"}
                         and not url.query and not url.fragment
                         and not re.search(r"[\x00-\x20\x7f\\]", value))
            except ValueError:
                valid = False
            if not valid:
                raise ValueError(f"Expected an HTTP(S) proxy without credentials in {key}")
        proxies[key] = value
    return proxies


def run_checked(cmd, *, cwd=None, timeout=1800, capture=True, validator_env=None):
    """Run a known helper with separate arguments and a minimal environment."""
    argv = [str(arg) for arg in cmd]
    if len(argv) < 2 or type(timeout) is not int or not 1 <= timeout <= 86400:
        raise ValueError("Expected a helper and a timeout between 1 and 86400 seconds")
    env = child_environment()
    env["PATH"] = os.pathsep.join(p for p in os.get_exec_path() if os.path.isabs(p))
    if cwd is not None:
        cwd = Path(cwd)
        if (cwd != checkout() or argv[1] not in {"design", "generate"}
                or len(argv) < 3 or argv[2].startswith("-")):
            raise ValueError("Expected an approved checkout and Complexa subcommand")
        argv[0] = _executable(argv[0], "complexa")
        config = local_path(cwd / "configs", str(cwd / argv[2]))
        if config.suffix not in {".yaml", ".yml"} or not config.is_file():
            raise ValueError("Expected a regular YAML configuration under configs/")
        if any(not re.fullmatch(r"\+\+[A-Za-z0-9_.-]+=.+", item) or "${" in item
               or "_target_" in item for item in argv[3:]):
            raise ValueError("Expected explicit ++key=value arguments without interpolation")
        for key in ("AF2_DIR", "CUDA_VISIBLE_DEVICES", "VIRTUAL_ENV",
                    "MMSEQS_EXEC", "DSSP_EXEC", "SC_EXEC"):
            if key in os.environ:
                env[key] = os.environ[key]
    elif argv[0] == sys.executable:
        script = Path(argv[1])
        if script not in _HELPERS or local_path(_ROOT, str(script)) != script or not script.is_file():
            raise ValueError("Only regular bundled helpers are allowed")
        if script in _DOWNLOAD_HELPERS:
            env.update(_download_proxies())
        if validator_env is not None:
            if script != _VALIDATOR or argv.count("--endpoint") != 1 or argv[-1] == "--endpoint":
                raise ValueError("Only the validator accepts endpoint settings")
            mode = argv[argv.index("--endpoint") + 1]
            if mode not in {"local", "hosted"} or any(a.startswith("--endpoint=") for a in argv):
                raise ValueError("Invalid validator endpoint")
            if mode == "hosted" and "NVIDIA_API_KEY" in validator_env:
                env["NVIDIA_API_KEY"] = validator_env["NVIDIA_API_KEY"]
            elif mode == "local" and "BOLTZ2_URL" in validator_env:
                env["BOLTZ2_URL"] = validator_env["BOLTZ2_URL"]
    elif argv[0] == "paperclip" and argv[1] in {"search", "map", "cat"}:
        argv[0] = _executable(argv[0], "paperclip")
    else:
        raise ValueError("Unexpected external program")
    # Pass an argument vector, never a command string or the parent environment.
    return subprocess.run(argv, cwd=cwd, shell=False, env=env, stdin=subprocess.DEVNULL,
                          capture_output=capture, text=True, timeout=timeout)
