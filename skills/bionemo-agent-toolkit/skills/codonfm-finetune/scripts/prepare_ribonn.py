#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

"""Prepare a local RiboNN file for a CodonFM input review.

Usage: prepare_ribonn.py --input FILE --output NEW.csv
Arguments: choose one local file or an explicit --download request. Download
contacts raw.githubusercontent.com over HTTPS and discloses network metadata.
Obtain approval for that host and revision before choosing the remote source.
Output: create a new private CSV and metadata file. Report counts on stdout.
Exit codes: 0 success, 1 input or I/O failure, 2 invalid command line.
"""

import argparse
import csv
import http.client
import io
import json
import math
import os
import sys
import time
from collections import Counter
from contextlib import ExitStack, closing
from pathlib import Path


DEFAULT_ROW_LIMIT = 8
DEFAULT_MAX_CODONS = 2046
READ_TIMEOUT_SECONDS = 10
DOWNLOAD_BUDGET_SECONDS = 60
HTTP_OK = 200
DATA_REVISION = "512fca642b6b7b61ae494ad83cfc2b72831636d2"
DATA_HOST = "raw.githubusercontent.com"
DATA_PATH = (
    f"/CenikLab/TE_classic_ML/{DATA_REVISION}"
    "/data/data_with_human_TE_cellline_all_NA_plain.csv"
)
DATA_URL = f"https://{DATA_HOST}{DATA_PATH}"


def prepare(handle, max_rows_per_split=DEFAULT_ROW_LIMIT, max_codons=DEFAULT_MAX_CODONS, deadline=None):
    """Slice CDSs and keep source folds: 0-7 train, 8 val, 9 test.

    The upstream file is TSV despite its .csv suffix. A capped subset is a
    preparation/smoke example, not the notebook's full cross-validation study.
    """
    if max_rows_per_split < 0 or max_codons < 1:
        raise ValueError("Row cap must be non-negative and max_codons must be positive")
    reader = csv.DictReader(handle, delimiter="\t")
    required = {"transcript_id", "tx_sequence", "utr5_size", "cds_size", "mean_te", "fold"}
    if not required <= set(reader.fieldnames or []):
        raise ValueError("Expected RiboNN TSV columns: " + ", ".join(sorted(required)))
    rows, seen_ids, sequence_splits = [], set(), {}
    counts, skipped = Counter(), Counter()
    examined = 0
    for raw in reader:
        examined += 1
        if deadline is not None and time.monotonic() > deadline:
            raise TimeoutError("Dataset preparation exceeded the network time budget; use --input for an offline file")
        try:
            start, length, fold = int(raw["utr5_size"]), int(raw["cds_size"]), int(raw["fold"])
            value = float(raw["mean_te"])
            transcript = raw["tx_sequence"].upper().replace("U", "T")
            row_id = raw["transcript_id"].strip()
        except (TypeError, ValueError, AttributeError):
            skipped["invalid_metadata"] += 1
            continue
        if not row_id or start < 0 or length <= 0 or start + length > len(transcript) or length % 3:
            skipped["invalid_cds_bounds_or_id"] += 1
            continue
        sequence = transcript[start:start + length]
        if set(sequence) - set("ACGT") or not math.isfinite(value) or fold not in range(10):
            skipped["invalid_sequence_label_or_fold"] += 1
            continue
        if length // 3 > max_codons:
            skipped["cds_exceeds_context"] += 1
            continue
        split = "val" if fold == 8 else "test" if fold == 9 else "train"
        if row_id in seen_ids:
            skipped["duplicate_transcript"] += 1
            continue
        if sequence in sequence_splits and sequence_splits[sequence] != split:
            raise ValueError("Identical CDS appears in different source folds; resolve split leakage before training")
        seen_ids.add(row_id)
        sequence_splits[sequence] = split
        if max_rows_per_split and counts[split] >= max_rows_per_split:
            continue
        rows.append({"id": row_id, "ref_seq": sequence, "value": value, "split": split})
        counts[split] += 1
        if max_rows_per_split and all(counts[s] >= max_rows_per_split for s in ("train", "val", "test")):
            break
    if not all(counts[s] for s in ("train", "val", "test")):
        raise ValueError("Prepared data must have non-empty train, val, and test splits; check source folds 0-9")
    return rows, {
        "rows_examined": examined, "rows_written": len(rows), "split_counts": dict(counts),
        "skipped": dict(skipped), "label": "mean_te (unchanged)",
        "fold_mapping": {"train": list(range(8)), "val": [8], "test": [9]},
        "max_rows_per_split": max_rows_per_split, "max_codons": max_codons,
        "purpose": "input preparation; a capped subset is not a scientific benchmark",
    }


def _private_create(path):
    # O_EXCL rejects existing files and dangling symlinks, including races.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    return os.fdopen(fd, "w", newline="", encoding="utf-8")


def _write_outputs(output, metadata, rows, summary):
    # Register cleanup only after exclusive creation of each new file.
    with ExitStack() as rollback:
        with _private_create(output) as handle:
            rollback.callback(output.unlink, missing_ok=True)
            with _private_create(metadata) as sidecar:
                rollback.callback(metadata.unlink, missing_ok=True)
                writer = csv.DictWriter(handle, fieldnames=["id", "ref_seq", "value", "split"])
                writer.writeheader()
                writer.writerows(rows)
                sidecar.write(summary + "\n")
        rollback.pop_all()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="Use a local TSV without network access")
    source.add_argument("--download", action="store_true",
                        help=f"Allow one HTTPS GET from {DATA_HOST} for revision {DATA_REVISION}")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-rows-per-split", type=int, default=DEFAULT_ROW_LIMIT, help="Default 8 for a small example; 0 processes all rows")
    parser.add_argument("--max-codons", type=int, default=DEFAULT_MAX_CODONS)
    args = parser.parse_args()
    output = args.output.absolute()
    metadata = output.with_suffix(".metadata.json")
    if output.suffix != ".csv":
        parser.error("Choose a new .csv output file")
    if (output.parent == output.parent.parent or output.parent.resolve() != output.parent
            or not output.parent.is_dir()):
        parser.error("Choose an existing output directory without symlinks")
    parent = output.parent.stat()
    if parent.st_uid != os.geteuid() or parent.st_mode & 0o022:
        parser.error("Choose an output directory you own that other users cannot write to")
    if any(os.path.lexists(path) for path in (output, metadata)):
        parser.error("Output and metadata must both be new files")
    if args.max_rows_per_split < 0 or args.max_codons < 1:
        parser.error("Invalid row or length limit")
    try:
        if args.input:
            with args.input.open(encoding="utf-8-sig", newline="") as handle:
                rows, report = prepare(handle, args.max_rows_per_split, args.max_codons)
        elif args.download:
            print(f"Requesting public data from {DATA_HOST} at {DATA_REVISION}", file=sys.stderr)
            # Fixed HTTPS endpoint with default certificate verification; no redirects or retries.
            deadline = time.monotonic() + DOWNLOAD_BUDGET_SECONDS
            with closing(http.client.HTTPSConnection(DATA_HOST, timeout=READ_TIMEOUT_SECONDS)) as connection:
                connection.request("GET", DATA_PATH)
                with connection.getresponse() as response:
                    if response.status != HTTP_OK:
                        raise ValueError(f"Dataset download returned HTTP {response.status}; expected 200 without redirects")
                    with io.TextIOWrapper(response, encoding="utf-8-sig", newline="") as handle:
                        rows, report = prepare(handle, args.max_rows_per_split, args.max_codons, deadline)
        report["source"] = "local" if args.input else DATA_URL
        if args.download:
            report["revision"] = DATA_REVISION
        summary = json.dumps(report, indent=2)
        _write_outputs(output, metadata, rows, summary)
    except (ValueError, OSError, csv.Error, http.client.HTTPException) as exc:
        # I/O and decoding exceptions may contain private paths or input bytes.
        parser.exit(1, f"Preparation failed ({type(exc).__name__}). Check the source and destination.\n")
    print(summary)


if __name__ == "__main__":
    main()
