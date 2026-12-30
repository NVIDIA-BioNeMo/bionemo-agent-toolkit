# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Exercise credential and destination boundaries without real keys or external services."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "nim-skills"
COMPLEXA = ROOT / "workflows/generative-protein-binder-design/complexa-binder-design/scripts"


def load_script(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CredentialBoundaryTests(unittest.TestCase):
    def test_harbor_replay_does_not_forward_environment_secrets(self):
        env = {"NGC_API_KEY": "synthetic-ngc-secret", "NVIDIA_API_KEY": "synthetic-nvidia-secret",
               "PROTEINMPNN_BASE_URL": "http://127.0.0.1:8123"}
        path = SKILLS / "proteinmpnn-nim/evals/harbor/proteinmpnn-local-design/tests/grader.py"
        with patch.dict(os.environ, env, clear=True):
            grader = load_script("proteinmpnn_grader", path)
            payload = {"input_pdb": "synthetic backbone", "random_seed": 1}
            with patch.object(grader.http_client, "HTTPConnection") as factory:
                conn = factory.return_value
                response = conn.getresponse.return_value.__enter__.return_value
                response.status = 200
                response.read.return_value = b'{"ok":true}'
                result = grader.http_json(payload, timeout=4)
        factory.assert_called_once_with("127.0.0.1", 8123, timeout=4)
        self.assertEqual(result, {"ok": True})
        conn.request.assert_called_once_with("POST", "/biology/ipd/proteinmpnn/predict",
                                             body=json.dumps(payload).encode("utf-8"),
                                             headers={"Content-Type": "application/json"})
        conn.close.assert_called_once_with()

    def test_grader_rejects_non_loopback_services_and_redirects(self):
        path = SKILLS / "proteinmpnn-nim/evals/harbor/proteinmpnn-local-design/tests/grader.py"
        with patch.dict(os.environ, {}, clear=True):
            grader = load_script("local_grader", path)
        for url in ("https://example.invalid", "http://127.0.0.1.example.invalid",
                    "http://user@localhost", "http://localhost/redirect", "file:///local"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                grader.loopback_origin(url)
        with patch.dict(os.environ, {}, clear=True), patch.object(grader.http_client, "HTTPConnection") as factory:
            conn = factory.return_value
            conn.getresponse.return_value.__enter__.return_value.status = 302
            with self.assertRaises(ValueError):
                grader.http_json()
            conn.request.assert_called_once_with("GET", "/v1/health/ready")
            conn.close.assert_called_once_with()

    def test_complexa_prefers_environment_without_reading_credential_files(self):
        with patch.object(sys, "path", [str(COMPLEXA), *sys.path]):
            validator = load_script("complexa_validator", COMPLEXA / "validate_binders.py")
        with patch.dict(os.environ, {"NVIDIA_API_KEY": "synthetic-nvidia-key",
                                     "NGC_API_KEY": "synthetic-ngc-key"}, clear=True), \
                patch.object(Path, "read_text", side_effect=AssertionError("Unexpected file read")):
            self.assertEqual(validator.load_api_key([Path("not-used")]), "synthetic-nvidia-key")

    def test_complexa_dotenv_selects_only_supported_keys_without_executing_content(self):
        with patch.object(sys, "path", [str(COMPLEXA), *sys.path]):
            validator = load_script("complexa_validator", COMPLEXA / "validate_binders.py")
        with tempfile.TemporaryDirectory() as temporary, patch.dict(os.environ, {}, clear=True):
            path = Path(temporary) / "user-selected-config"
            marker = Path(temporary) / "should-not-exist"
            path.write_text(f"UNRELATED_SECRET=not-a-nim-key\nAF2_DIR=/models/af2\n"
                            f"touch {marker}\nNGC_API_KEY='synthetic-file-key'\n")
            self.assertEqual(validator.load_api_key([path]), "synthetic-file-key")
            self.assertFalse(marker.exists())
            path.write_text("UNRELATED_SECRET=not-a-nim-key\nAF2_DIR=/models/af2\n")
            self.assertIsNone(validator.load_api_key([path]))


if __name__ == "__main__":
    unittest.main()
