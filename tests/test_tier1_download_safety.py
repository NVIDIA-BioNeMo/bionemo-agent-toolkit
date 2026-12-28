# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Exercise only file and network boundaries with dummy data and a mock transport."""

import importlib.util
import io
import json
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

SCRIPT = (Path(__file__).resolve().parents[1] /
          "open-models-skills/codonfm/codonfm-finetune/scripts/prepare_ribonn.py")
SPEC = importlib.util.spec_from_file_location("input_helper", SCRIPT)
helper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(helper)


class DownloadSafetyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.src = self.root / "private.tsv"
        self.src.write_text("placeholder")
        self.output = self.root / "new.csv"
        self.sidecar = self.output.with_suffix(".metadata.json")
        net = patch.object(helper.http.client, "HTTPSConnection")
        self.network = net.start()
        self.addCleanup(net.stop)

    def invoke(self, *args):
        argv = ["helper", "--output", str(self.output), *map(str, args)]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stderr(io.StringIO()), redirect_stdout(out):
            helper.main()
        return out.getvalue()

    def test_no_implicit_download_or_fallback(self):
        for args in ((), ("--input", self.src, "--download"), ("--input", self.root / "missing")):
            with self.assertRaises(SystemExit):
                self.invoke(*args)
        self.network.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_local_output_is_private_without_source_path(self):
        with patch.object(helper, "prepare", return_value=([], {"rows_written": 0})):
            out = self.invoke("--input", self.src)
        self.network.assert_not_called()
        self.assertNotIn(str(self.src), out)
        self.assertEqual(json.loads(out), json.loads(self.sidecar.read_text()))
        for path in (self.output, self.sidecar):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_consent_cannot_be_abbreviated(self):
        with self.assertRaises(SystemExit) as error:
            self.invoke("--down")
        self.assertEqual(error.exception.code, 2)
        self.network.assert_not_called()

    def test_shared_output_directory_rejected_before_contact(self):
        self.root.chmod(0o770)
        with self.assertRaises(SystemExit):
            self.invoke("--download")
        self.network.assert_not_called()

    def test_errors_do_not_print_private_paths(self):
        private = self.root / "private-identifier.tsv"
        err = io.StringIO()
        with patch.object(sys, "argv", ["helper", "--input", str(private), "--output", str(self.output)]), \
                redirect_stderr(err), self.assertRaises(SystemExit):
            helper.main()
        self.assertIn("FileNotFoundError", err.getvalue())
        self.assertNotIn(str(private), err.getvalue())
        self.assertNotIn(private.name, err.getvalue())
        self.network.assert_not_called()

    def test_unsafe_destinations_rejected_before_contact(self):
        self.sidecar.symlink_to(self.src)
        with self.assertRaises(SystemExit):
            self.invoke("--download")
        self.assertEqual(self.src.read_text(), "placeholder")
        self.assertFalse(self.output.exists())
        self.network.assert_not_called()

    def test_rollback_preserves_an_existing_sidecar(self):
        self.sidecar.write_text("keep")
        with self.assertRaises(FileExistsError):
            helper._write_outputs(self.output, self.sidecar, [], "{}")
        self.assertFalse(self.output.exists())
        self.assertEqual(self.sidecar.read_text(), "keep")

    def test_explicit_request_refuses_redirects(self):
        connection = self.network.return_value
        connection.getresponse.return_value.__enter__.return_value.status = 302
        with self.assertRaises(SystemExit):
            self.invoke("--download")
        self.network.assert_called_once_with("raw.githubusercontent.com", timeout=helper.READ_TIMEOUT_SECONDS)
        connection.request.assert_called_once_with("GET", helper.DATA_PATH)
        self.assertFalse(self.output.exists())
