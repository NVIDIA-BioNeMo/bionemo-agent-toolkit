# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Read-only revision discovery in the standalone and shared manifest writers."""

from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "open-models-skills/proteina-complexa"
SCRIPT = ROOT / "complexa-design/scripts/write_manifest.py"


class RevisionTests(unittest.TestCase):
    def test_revision_formats_and_unknown_metadata(self):
        self.assertEqual(SCRIPT.read_bytes(), (ROOT / "_shared/scripts/write_manifest.py").read_bytes())
        git_sha = runpy.run_path(str(SCRIPT))["git_sha"]
        with tempfile.TemporaryDirectory() as tmp, patch("subprocess.Popen", side_effect=AssertionError):
            root = Path(tmp)
            git = root / ".git"
            refs = git / "refs/heads"
            refs.mkdir(parents=True)
            commit = "a" * 40
            self.assertEqual(git_sha(root), "unknown")
            (git / "HEAD").write_text(commit + "\n")
            self.assertEqual(git_sha(root), commit)
            (git / "HEAD").write_text("ref: refs/heads/main\n")
            (refs / "main").write_text(commit)
            self.assertEqual(git_sha(root), commit)
            (refs / "main").unlink()
            (git / "packed-refs").write_text(commit + " refs/heads/main\n")
            self.assertEqual(git_sha(root), commit)
            (git / "HEAD").write_text("ref: refs/heads/../../outside\n")
            (git / "outside").write_text(commit)
            self.assertEqual(git_sha(root), "unknown")
            (git / "HEAD").write_text("invalid")
            self.assertEqual(git_sha(root), "unknown")
            linked = root / "linked"
            linked.mkdir()
            meta = git / "worktrees/linked"
            meta.mkdir(parents=True)
            (linked / ".git").write_text(f"gitdir: {meta}\n")
            (meta / "gitdir").write_text(str(linked / ".git"))
            (meta / "HEAD").write_text("ref: refs/heads/main\n")
            self.assertEqual(git_sha(linked), commit)
