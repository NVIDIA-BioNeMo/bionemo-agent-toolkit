# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Verify the pinned codonfm-score fixture without network or model access."""

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from codonfm_fixture import verify


class CodonFMProvenanceTests(unittest.TestCase):
    def test_rebuild_matches_both_score_archives(self):
        rebuilt = verify.rebuild()
        for base in (verify.CATALOG, verify.PACKAGE):
            self.assertEqual(rebuilt, (base / verify.FIXTURE).read_bytes())

    def test_rejects_incomplete_inventory_and_changed_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            recipe = Path(tmp)
            shutil.copyfile(verify.HERE / "inspection.patch", recipe / "inspection.patch")
            record = json.loads((verify.HERE / "upstream.json").read_text())
            hashes = record["sha256"]
            hashes.pop("src/runner.py")
            (recipe / "upstream.json").write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "inventory"):
                verify.rebuild(recipe=recipe)

            hashes["src/runner.py"] = "sha256:" + "0" * 64
            (recipe / "upstream.json").write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "digest mismatch for src/runner.py"):
                verify.rebuild(recipe=recipe)

    def test_rejects_incomplete_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            recipe = Path(tmp)
            shutil.copyfile(verify.HERE / "upstream.json", recipe / "upstream.json")
            patch = (verify.HERE / "inspection.patch").read_bytes()
            # An otherwise valid patch that omits the launcher's changes.
            (recipe / "inspection.patch").write_bytes(patch[patch.index(b"diff --git a/src/"):])
            with self.assertRaisesRegex(ValueError, "digest mismatch for run_dev.sh"):
                verify.rebuild(recipe=recipe)

    def test_rejects_changed_archive_before_unpacking(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "changed.zip"
            archive.write_bytes(b"unexpected data")
            with self.assertRaisesRegex(ValueError, "archive digest"):
                verify.rebuild(archive=archive)
