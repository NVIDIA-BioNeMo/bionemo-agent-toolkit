# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Check the published request examples without making network requests."""

import ast
from pathlib import Path
import re
import unittest


SKILL = Path(__file__).resolve().parents[1] / "nim-skills/boltz2-nim/SKILL.md"


class TransportTests(unittest.TestCase):
    def test_local_container_is_versioned_and_loopback_only(self):
        doc = SKILL.read_text().replace("\\\n", " ")
        launch = next(line for line in doc.splitlines() if line.startswith("docker run "))
        self.assertIn("-p 127.0.0.1:8000:8000", launch)
        self.assertRegex(launch, r"nvcr\.io/nim/mit/boltz2:\d+\.\d+\.\d+$")
        self.assertNotIn("--privileged", launch)

    def test_request_has_no_ambient_credentials_or_redirects(self):
        snippet = re.search(r"### Prediction Request\s+```python\n(.*?)```", SKILL.read_text(), re.S)[1]
        code = ast.parse(snippet)
        self.assertIn("HOSTED = False", snippet)
        self.assertIn("session.trust_env = False", snippet)
        calls = [node for node in ast.walk(code) if isinstance(node, ast.Call)
                 and ast.unparse(node.func) == "session.post"]
        self.assertEqual(len(calls), 1)
        options = {kw.arg: kw.value for kw in calls[0].keywords}
        self.assertIs(ast.literal_eval(options["allow_redirects"]), False)
        self.assertIn("timeout", options)

    def test_cache_checks_precede_login_and_reject_unsafe_mounts(self):
        # A shell function replaces Docker. The snippet never contacts a registry.
        import os
        import stat
        import subprocess
        import tempfile

        shell = re.search(r"```bash\n(.*?)```", SKILL.read_text(), re.S)[1]
        stub = 'docker() { printf "%s\\n" "$1"; if [[ $1 == login ]]; then cat >/dev/null; fi; }\n'
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            shared = root / "shared"
            shared.mkdir()
            shared.chmod(0o755)
            (root / "linked").symlink_to(shared, target_is_directory=True)
            for path in (shared, root / "linked", root / "x:y", "relative", "/", root / "private"):
                accepted = path == root / "private"
                result = subprocess.run(
                    ["/bin/bash", "-c", stub + shell],
                    env={"PATH": os.defpath, "NVIDIA_API_KEY": "test-only", "LOCAL_NIM_CACHE": str(path)},
                    capture_output=True, text=True, timeout=10,
                )
                with self.subTest(path=path):
                    self.assertEqual(result.returncode == 0, accepted)
                    self.assertEqual(result.stdout.splitlines(), ["login", "run"] if accepted else [])
                    self.assertNotIn("test-only", result.stderr)
            self.assertEqual(stat.S_IMODE(shared.stat().st_mode), 0o755)
            self.assertEqual(stat.S_IMODE((root / "private").stat().st_mode), 0o700)

    def test_payload_examples_only_construct_data(self):
        examples = (SKILL.parent / "references/examples.md").read_text()
        blocks = re.findall(r"```python\n(.*?)```", examples, re.S)
        self.assertTrue(blocks)
        for block in blocks:
            with self.subTest(first_line=block.splitlines()[0]):
                tree = ast.parse(block)
                self.assertEqual(len(tree.body), 1)
                self.assertIsInstance(tree.body[0], ast.Assign)
                self.assertIsInstance(tree.body[0].value, ast.Dict)
                self.assertFalse(any(isinstance(node, ast.Call) for node in ast.walk(tree)))

    def test_export_guidance_requires_private_exclusive_files(self):
        guidance = (SKILL.parent / "references/examples.md").read_text().split("## Save Structures And Affinity")[1]
        self.assertIn("os.O_EXCL", guidance)
        self.assertIn("0o600", guidance)
