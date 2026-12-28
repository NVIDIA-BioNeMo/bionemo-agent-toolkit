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
