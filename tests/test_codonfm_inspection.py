# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Check offline fixture data without importing or running upstream code."""

import ast
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "open-models-skills/codonfm"
BUNDLE = ROOT / "skills/bionemo-agent-toolkit/skills"
SCORE_FILES = Path("codonfm-score/evals/files")
BUILDER = SOURCE / "stage_eval_context.py"


class InspectionArchiveTests(unittest.TestCase):
    def test_score_attribution_ships_with_both_copies(self):
        record = json.loads((ROOT / "scripts/codonfm_fixture/upstream.json").read_text())
        for directory, skills in ((ROOT, SOURCE), (BUNDLE.parent, BUNDLE)):
            with self.subTest(directory=directory):
                notice = (directory / "NOTICE").read_text()
                self.assertIn(record["commit"], notice)
                for name in ("codonfm_source.zip", "codonfm_source.LICENSE", "codonfm_source.NOTICE.txt"):
                    self.assertIn(name, notice)
                    self.assertTrue((skills / SCORE_FILES / name).is_file())

    def test_reviewed_snapshots_and_packaged_copies(self):
        # Check each reviewed archive against its own installed copy.
        notices = sorted(SOURCE.glob("codonfm-*/evals/files/codonfm_source.NOTICE.txt"))
        self.assertIn(SOURCE / SCORE_FILES / "codonfm_source.NOTICE.txt", notices)
        for notice in notices:
            with self.subTest(notice=notice):
                self.check_archive(notice.with_name("codonfm_source.zip"))

    def check_archive(self, path):
        expected = path.read_bytes()
        self.assertEqual((BUNDLE / path.relative_to(SOURCE)).read_bytes(), expected)
        build = runpy.run_path(str(BUILDER))["build_context"]
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(path) as archive:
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

    def test_builder_only_creates_the_requested_new_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Run a copy so a regression that scans adjacent skills cannot touch the checkout.
            script = shutil.copy(BUILDER, root)
            builder = runpy.run_path(str(script))
            source = root / "inputs"
            (source / "src").mkdir(parents=True)
            with zipfile.ZipFile(SOURCE / SCORE_FILES / "codonfm_source.zip") as archive:
                (source / "run_dev.sh").write_bytes(archive.read("run_dev.sh"))
            (source / "src/example.py").write_text("# test input\n")
            archives = {}
            for skill in ("codonfm-score", "codonfm-embed", "codonfm-finetune", "codonfm-setup"):
                path = root / skill / "evals/files/codonfm_source.zip"
                path.parent.mkdir(parents=True)
                (root / skill / "SKILL.md").touch()
                archives[path] = skill.encode()
                path.write_bytes(archives[path])

            args = ["--source-root", str(source)]
            output = root / "candidate.zip"
            with redirect_stdout(io.StringIO()):
                builder["main"]([*args, "--output", str(output)])
            self.assertEqual(output.read_bytes(), builder["build_context"](source))
            for target in (None, *archives):
                with self.subTest(target=target), redirect_stderr(io.StringIO()):
                    extra = ["--output", str(target)] if target else []
                    with self.assertRaises(SystemExit) as error:
                        builder["main"](args + extra)
                    self.assertEqual(error.exception.code, 2)
            for path, original in archives.items():
                self.assertEqual(path.read_bytes(), original)
