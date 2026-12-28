# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Privacy regression checks. Only fixture paths and mock host tools are used."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1] / "open-models-skills/proteina-complexa"
SCRIPTS = BASE / "complexa-design/scripts"


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.cwd = self.root / "private"
        self.cwd.mkdir()
        tools = self.cwd / "tools"
        tools.mkdir()
        (tools / "python3").symlink_to(sys.executable)
        for name in ["nvidia-smi", "git"]:
            path = tools / name
            path.write_text("#!/bin/sh\nexit 1\n")
            path.chmod(0o700)
        self.env = {"PATH": str(tools) + ":" + os.defpath,
                    "LOCAL_DATA_PATH": "/sensitive/entry", "COMPLEXA_RUNTIME": "private-identifier"}
        self.preflight = ["/bin/bash", SCRIPTS / "preflight.sh", "--quiet"]
        self.manifest = [sys.executable, "-I", SCRIPTS / "write_manifest.py",
                         "--output-dir", ".", "--skill", "complexa-design"]

    def call(self, args):
        return subprocess.run(args, env=self.env, cwd=self.cwd, timeout=12, capture_output=True, text=True)

    def test_writers_are_private_and_refuse_overwrite(self):
        (self.cwd / ".hydra").mkdir()
        (self.cwd / ".hydra/config.yaml").write_text("api_key: private-identifier\n")
        (self.cwd / "private-identifier.csv").touch()
        for args, name in [(self.preflight, "preflight.json"),
                           (self.manifest + ["--command", "private-identifier"], "run_manifest.json")]:
            with self.subTest(out=name):
                out = self.cwd / name
                proc = self.call(args)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                content = out.read_text()
                self.assertIsInstance(json.loads(content), dict)
                for secret in ("private-identifier", str(self.root), "/sensitive/entry"):
                    self.assertNotIn(secret, content + proc.stdout + proc.stderr)
                self.assertEqual(stat.S_IMODE(out.stat().st_mode), 0o600)
                self.assertNotEqual(self.call(args).returncode, 0)
                self.assertEqual(out.read_text(), content)

    def test_relative_path_opt_in_cannot_be_abbreviated(self):
        result = self.call(self.manifest + ["--inc"])
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.cwd / "run_manifest.json").exists())

    def test_destinations_are_bounded(self):
        outside = self.root / "outside.json"
        (self.cwd / "link.json").symlink_to(outside)
        (self.cwd / "complexa_setup").symlink_to(self.root)
        for args in (self.preflight, self.manifest):
            for value in ("../outside.json", str(outside), "link.json", "complexa_setup/outside.json"):
                with self.subTest(path=value):
                    self.assertNotEqual(self.call(args + ["--out", value]).returncode, 0)
                    self.assertFalse(outside.exists())

    def test_shared_sources_match(self):
        for filename in ("preflight.sh", "write_manifest.py"):
            self.assertEqual((SCRIPTS / filename).read_bytes(),
                             (BASE / "_shared/scripts" / filename).read_bytes())
