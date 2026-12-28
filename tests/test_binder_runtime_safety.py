# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Offline tests of process and file restrictions. No external helpers run."""

import ast
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "workflows/generative-protein-binder-design/complexa-binder-design"
with patch.object(sys, "path", [str(SKILL / "scripts"), *sys.path]):
    import runtime_safety as safety


class RuntimeSafetyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "configs").mkdir()
        (self.root / "configs/local.yaml").touch()
        binary = self.root / ".venv/bin/complexa"
        binary.parent.mkdir(parents=True)
        binary.touch(mode=0o700)
        self.command = [str(binary), "design", "configs/local.yaml"]
        env = patch.dict(os.environ, {"COMPLEXA_REPO": str(self.root), "NVIDIA_API_KEY": "unset",
                                      "PYTHONPATH": "/untrusted", "PATH": ".:/usr/bin"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        runner = patch.object(safety.subprocess, "run")
        self.run_process = runner.start()
        self.addCleanup(runner.stop)

    def test_children_have_a_bounded_argument_vector_and_minimal_environment(self):
        safety.run_checked(self.command + ["++run_name=local"], cwd=self.root)
        argv, = self.run_process.call_args.args
        kwargs = self.run_process.call_args.kwargs
        self.assertEqual(argv[:3], self.command)
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["env"], {"PATH": "/usr/bin"})
        self.assertGreater(kwargs["timeout"], 0)
        self.assertEqual(kwargs["cwd"], self.root)

    def test_disallowed_programs_settings_and_paths_fail_before_launch(self):
        other = self.root / "complexa"
        other.touch(mode=0o700)
        (self.root / "configs/redirect.yaml").symlink_to(self.root / "configs/local.yaml")
        for cmd, options in [
            (["other", "arg"], {}),
            ([sys.executable, str(other)], {}),
            (["paperclip", "login"], {}),
            ([str(other), *self.command[1:]], {"cwd": self.root}),
            (self.command, {"cwd": self.root.parent}),
            (self.command, {"cwd": self.root, "timeout": 0}),
            (self.command, {"cwd": self.root, "timeout": 86401}),
            (self.command[:2] + ["../other.yaml"], {"cwd": self.root}),
            (self.command[:2] + ["configs/redirect.yaml"], {"cwd": self.root}),
            (self.command + ["--config-dir"], {"cwd": self.root}),
            (self.command + ["++x._target_=unknown"], {"cwd": self.root}),
        ]:
            with self.subTest(cmd=cmd, options=options), self.assertRaises(ValueError):
                safety.run_checked(cmd, **options)
        self.run_process.assert_not_called()

    def test_endpoint_environment_is_not_shared(self):
        env = {"NVIDIA_API_KEY": "hosted-only", "BOLTZ2_URL": "http://localhost", "OTHER": "ignore"}
        for mode, allowed in [("hosted", "NVIDIA_API_KEY"), ("local", "BOLTZ2_URL")]:
            safety.run_checked([sys.executable, safety._VALIDATOR, "--endpoint", mode], validator_env=env)
            forwarded = self.run_process.call_args.kwargs["env"]
            self.assertEqual(forwarded, {"PATH": "/usr/bin", allowed: env[allowed]})

    def test_file_copy_is_private_and_rejects_redirects(self):
        source = self.root / "input.txt"
        source.write_text("sample")
        directory = self.root / "out"
        dest = safety.copy_regular(source, directory, "dest.txt")
        self.assertEqual(dest.read_text(), "sample")
        self.assertEqual(dest.stat().st_mode & 0o077, 0)
        dest.unlink()
        dest.symlink_to(source)
        for name in ("../escape", "dest.txt", "/tmp/invalid", "a/b"):
            with self.assertRaises(ValueError):
                safety.copy_regular(source, directory, name)
        with self.assertRaises((ValueError, OSError)):
            safety.copy_regular(dest, directory, "other.txt")
        with self.assertRaises(OSError):
            safety.open_lock(dest)
        linked = directory / "alias"
        linked.symlink_to(directory, target_is_directory=True)
        with self.assertRaises(ValueError):
            safety.copy_regular(source, linked, "new.txt")
        self.assertEqual(source.read_text(), "sample")

    def test_vendor_provenance_and_numeric_only_loading(self):
        vendor = SKILL / "vendor/ipsae"
        raw = (vendor / "ipsae.py").read_bytes()
        self.assertIn(hashlib.sha256(raw).hexdigest(), (vendor / "VENDOR.md").read_text())
        calls = [n for n in ast.walk(ast.parse(raw)) if isinstance(n, ast.Call)
                 and ast.unparse(n.func) == "np.load"]
        self.assertTrue(calls)
        for call in calls:
            self.assertIn("allow_pickle=False", ast.unparse(call))
