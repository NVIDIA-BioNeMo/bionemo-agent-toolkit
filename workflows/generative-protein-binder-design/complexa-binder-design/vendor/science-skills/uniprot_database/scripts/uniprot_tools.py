# SPDX-FileCopyrightText: Copyright 2026 Google LLC
# SPDX-License-Identifier: Apache-2.0
# Modified 2026-11-23: added upstream SPDX annotations; see substantive NVIDIA changes below.
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# NVIDIA contributions: standalone urllib HTTP compatibility shim; see modification notes below.

"""Limited UniProtKB lookup helper for the Complexa binder workflow.

Ask before transmitting identifiers or search terms to rest.uniprot.org.
Only a single entry or a single search result is in scope.
"""
# MODIFIED by NVIDIA 2026-12-28: removed bulk, mapping, alternate databases,
# SPARQL and pagination operations. Restricted the public query interface.

# MODIFIED for bionemo-nim-skills (2026-06-11): replaced the
# `scienceskillscommon.http_client` import (installed via `uv` inline-script
# metadata) with the small stdlib-`urllib` shim below, aliased as `http_client`
# for the remaining requests. Original: google-deepmind/science-skills (Apache-2.0).

from __future__ import annotations

import argparse
import gzip
import json
import re
import types
from typing import Any, Iterator
import urllib.error
import urllib.parse
import urllib.request


class _HttpError(Exception):
  """Stand-in for scienceskillscommon.http_client.HttpError."""

  def __init__(self, message, status_code=None):
    super().__init__(message)
    self.status_code = status_code


class _HttpResponse:
  """Minimal response: .headers (case-insensitive), .data (bytes), .encoding."""

  def __init__(self, headers, data, encoding="utf-8"):
    self.headers = headers
    self.data = data
    self.encoding = encoding


class _HttpClient:
  """Stdlib shim for the subset used here: fetch."""

  def __init__(self, base_url, qps=1.0):
    self.base_url = base_url
    self._ua = {"User-Agent": "bionemo-nim-skills-uniprot/1.0"}

  def _request(self, url, headers=None, method="GET", data=None):
    hdrs = dict(self._ua)
    if headers:
      hdrs.update(headers)
    body = data.encode() if isinstance(data, str) else data
    return urllib.request.Request(url, headers=hdrs, method=method, data=body)

  def fetch(self, url, headers=None, method="GET", data=None):
    try:
      with urllib.request.urlopen(self._request(url, headers, method, data), timeout=120) as r:  # nosec B310 - UniProt https API, scheme fixed by caller
        charset = r.headers.get_content_charset() or "utf-8"
        return _HttpResponse(r.headers, r.read(), charset)
    except urllib.error.HTTPError as e:
      raise _HttpError(str(e), status_code=e.code) from e
    except urllib.error.URLError as e:
      raise _HttpError(str(e)) from e


http_client = types.SimpleNamespace(
    HttpClient=_HttpClient, HttpResponse=_HttpResponse, HttpError=_HttpError
)


class UniProtError(Exception):
  """Custom exception for UniProt tool errors."""


BASE_URL = "https://rest.uniprot.org"
CLIENT = http_client.HttpClient(BASE_URL, qps=1.0)


def _add_params_to_url(url: str, params: dict[str, Any] | None = None) -> str:
  """Adds URL parameters to a URL."""
  if params:
    sep = "&" if "?" in url else "?"
    url += f"{sep}{urllib.parse.urlencode(params, doseq=True)}"
  return url


def _get_header(resp: http_client.HttpResponse, header_name: str) -> str:
  """Returns the value of a given header, checking both lower and upper case."""
  return resp.headers.get(header_name) or resp.headers.get(header_name.lower())


def _get_decompressed_data(resp: http_client.HttpResponse) -> str:
  """Decompresses gzipped data from a response if necessary and decodes it."""
  data = resp.data
  # UniProt sometimes double-gzips content.
  if data.startswith(b"\x1f\x8b"):
    data = gzip.decompress(data)
  return data.decode(resp.encoding)


def _fetch(
    url: str, method="GET", headers=None, data=None, *, as_json=False
) -> dict[str, Any] | str:
  """Fetch JSON and parse, handling server double-gzipping content."""
  if not headers:
    headers = {}
  if as_json:
    headers |= {"Accept": "application/json"}
  response = CLIENT.fetch(url, headers=headers, method=method, data=data)
  decoded_data = _get_decompressed_data(response)
  if as_json:
    return json.loads(decoded_data)
  else:
    return decoded_data


def search_proteins(
    query: str,
    dataset: str = "uniprotkb",
    output_format: str = "json",
    limit: int = 1,
    fields: list[str] | None = None,
) -> Iterator[dict[str, Any] | str]:
  """Request at most one result. Reject bulk requests before any network access."""
  if dataset != "uniprotkb" or limit != 1 or output_format != "json":
    raise ValueError("Only single-result UniProtKB JSON searches are allowed")
  params = {"query": query, "format": output_format, "size": 1}
  if fields:
    params["fields"] = ",".join(fields)
  url = _add_params_to_url(f"{BASE_URL}/uniprotkb/search", params)
  yield _fetch(url, as_json=True)


def get_entry(
    accession: str,
    dataset: str = "uniprotkb",
    output_format: str = "json",
) -> dict[str, Any] | str:
  """Retrieve a single UniProt entry."""
  if dataset != "uniprotkb" or output_format != "json" or not re.fullmatch(
      r"[A-Za-z0-9]+(?:-[0-9]+)?", accession
  ):
    raise ValueError("Expected a single UniProtKB accession and JSON output")
  url = f"{BASE_URL}/uniprotkb/{accession}"
  params = {"format": output_format}
  full_url = _add_params_to_url(url, params)
  return _fetch(full_url, as_json=(output_format == "json"))


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description=__doc__)
  subparsers = parser.add_subparsers(dest="command", required=True)

  # Search command
  s_parser = subparsers.add_parser("search", help="Search proteins")
  s_parser.add_argument("query", help="Query string")
  s_parser.add_argument(
      "--dataset",
      default="uniprotkb",
      choices=["uniprotkb"],
  )
  s_parser.add_argument(
      "--limit", type=int, choices=[1], default=1
  )
  s_parser.add_argument("--format", default="json", choices=["json"])
  s_parser.add_argument("--fields")

  # Get command
  g_parser = subparsers.add_parser("get", help="Get protein entry")
  g_parser.add_argument("accession")
  g_parser.add_argument(
      "--dataset",
      default="uniprotkb",
      choices=["uniprotkb"],
  )
  g_parser.add_argument("--format", default="json", choices=["json"])

  args = parser.parse_args()

  if args.command == "search":
    search_fields = args.fields.split(",") if args.fields else None
    result_iterator = search_proteins(
        args.query,
        args.dataset,
        output_format=args.format,
        limit=args.limit,
        fields=search_fields,
    )
    for page in result_iterator:
      if args.format == "json":
        print(json.dumps(page, indent=2))
      else:
        print(page)
  elif args.command == "get":
    result = get_entry(
        args.accession,
        args.dataset,
        output_format=args.format,
    )
    if args.format == "json":
      print(json.dumps(result, indent=2))
    else:
      print(result)
