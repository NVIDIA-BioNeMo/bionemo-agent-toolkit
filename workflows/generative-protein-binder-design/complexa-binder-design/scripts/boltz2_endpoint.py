#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Boltz-2 NIM endpoint resolution shared by the design scripts.

Centralized here so ``boltz2_refold.py`` and ``validate_binders.py`` don't each
carry their own copy of the endpoint logic. The local host/port is overridable
via ``$BOLTZ2_URL`` (e.g. a NIM on another container/host).
"""
from __future__ import annotations

import os
import urllib.parse
import urllib.request

HOSTED_URL = "https://health.api.nvidia.com/v1/biology/mit/boltz2/predict"


def _local_boltz2_url() -> str:
    """Resolve the local NIM endpoint (override via $BOLTZ2_URL)."""
    return os.environ.get("BOLTZ2_URL", "http://localhost:8000/biology/mit/boltz2/predict")


LOCAL_URL = _local_boltz2_url()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never replay an authenticated request or its data to a redirect target.
        return None


def open_request(request: urllib.request.Request, timeout: float):
    """Send directly to the chosen service. Only the fixed hosted URL may receive a key."""
    url = request.full_url
    parsed = urllib.parse.urlsplit(url)
    if (parsed.scheme not in ("http", "https") or not parsed.hostname
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment):
        raise ValueError("Expected an HTTP(S) endpoint without credentials, query or fragment")
    if request.has_header("Authorization") and url != HOSTED_URL:
        raise ValueError("Refusing to send credentials to a custom URL")
    # A caller-approved local request must not follow ambient proxy settings.
    opener = urllib.request.build_opener(_NoRedirect(), urllib.request.ProxyHandler({}))
    return opener.open(request, timeout=timeout)


def child_environment() -> dict[str, str]:
    """Do not forward the calling shell's credentials or Python startup overrides."""
    names = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT",
             "SSL_CERT_DIR", "SSL_CERT_FILE")
    return {key: os.environ[key] for key in names if key in os.environ}
