# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Exercise PR65's reviewed credential flows without services or real keys."""
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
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
        path = ROOT / "nim-skills/proteinmpnn-nim/evals/harbor/proteinmpnn-local-design/tests/grader.py"
        with patch.dict(os.environ, env, clear=True):
            grader = load_script("proteinmpnn_grader", path)
            payload = {"input_pdb": "synthetic backbone", "random_seed": 1}
            with patch.object(grader, "urlopen", return_value=io.BytesIO(b'{"ok":true}')) as opened:
                result = grader.http_json(grader.PREDICT_URL, payload, timeout=4)
        request = opened.call_args.args[0]
        self.assertEqual(result, {"ok": True})
        self.assertEqual(request.full_url, "http://127.0.0.1:8123/biology/ipd/proteinmpnn/predict")
        self.assertEqual(dict(request.header_items()), {"Content-type": "application/json"})
        self.assertEqual(json.loads(request.data), payload)
        self.assertEqual(opened.call_args.kwargs, {"timeout": 4})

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
