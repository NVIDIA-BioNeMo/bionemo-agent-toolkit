# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Check offline fixture data without importing or running upstream code."""

import ast
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "open-models-skills/codonfm"
BUNDLE = ROOT / "skills/bionemo-agent-toolkit/skills"


class InspectionArchiveTests(unittest.TestCase):
    def test_reviewed_snapshots_and_packaged_copies(self):
        # Legacy skills acquire the source notice as each individual PR lands.
        notices = sorted(SOURCE.glob("codonfm-*/evals/files/codonfm_source.NOTICE.txt"))
        self.assertTrue(notices)
        archives = [p.with_name("codonfm_source.zip") for p in notices]
        expected = archives[0].read_bytes()
        for path in archives:
            self.assertEqual(path.read_bytes(), expected)
            self.assertEqual((BUNDLE / path.relative_to(SOURCE)).read_bytes(), expected)
        build = runpy.run_path(str(SOURCE / "stage_eval_context.py"))["build_context"]
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(archives[0]) as archive:
            root = Path(tmp)
            contents = json.loads(archive.read("source-manifest.json"))["sha256"]
            self.assertCountEqual(archive.namelist(), [*contents, "source-manifest.json"])
            self.assertIn("run_dev.sh", contents)
            for name, digest in contents.items():
                self.assertNotIn("..", Path(name).parts)
                self.assertNotIn("\\", name)
                data = archive.read(name)
                self.assertEqual("sha256:" + hashlib.sha256(data).hexdigest(), digest)
                if name != "run_dev.sh":
                    self.assertTrue(name.startswith("src/") and name.endswith(".py"))
                    for call in ast.walk(ast.parse(data, filename=name)):
                        if not isinstance(call, ast.Call):
                            continue
                        options = {kw.arg: kw.value for kw in call.keywords}
                        if ast.unparse(call.func) == "torch.load":
                            self.assertIs(ast.literal_eval(options["weights_only"]), True)
                        if ast.unparse(call.func) in {"np.load", "numpy.load"} and "allow_pickle" in options:
                            self.assertIs(ast.literal_eval(options["allow_pickle"]), False)
                dest = root / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            (root / "requirements.txt").touch()
            (root / "Dockerfile").touch()
            self.assertEqual(build(root), expected)
            (root / "run_dev.sh").write_text("not the reviewed launcher")
            with self.assertRaises(ValueError):
                build(root)
