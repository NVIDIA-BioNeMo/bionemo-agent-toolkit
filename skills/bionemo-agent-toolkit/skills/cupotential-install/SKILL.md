---
name: cupotential-install
description: Use for individual steps in setting up the cuPotential OpenMM plugin. Local probes, installation and Docker require approval.
license: Apache-2.0
permissions:
  - file_write
  - network
  - shell
metadata:
  author: Ohad Mosafi <omosafi@nvidia.com>
  tags: "cupotential, openmm, cuda, installation, nv_openmm_plugin, diagnostics"
  status: alpha
  version: "0.1.0"
---

# Install and verify cuPotential

<!-- SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

## Purpose

Invoke `$cupotential-install` for a cuPotential plugin setup request or a
specific loader failure. A CUDA mention alone does not call for setup.
Diagnose `nv_openmm_plugin` loading or install the `nv-openmm-plugin`
distribution in the selected environment. General CUDA driver installation
is outside this guide.

The upstream library is [NVIDIA/cuPotential](https://github.com/NVIDIA/cuPotential).
This skill was reviewed against [v0.3.5](https://github.com/NVIDIA/cuPotential/tree/v0.3.5);
match version-specific behavior to the user's selected runtime.

## Inputs

- For a report review, use the supplied error and application details only.
- For local work, confirm the selected interpreter, release, target environment
  and permitted actions. Use the user's constraints before proposing defaults.

## Prerequisites

A report review needs no local tools. The inventory uses Python's standard
library. Check the [release requirements](references/environment.md) before
any installation or CUDA work.

## Instructions

**Before local work**, warn the user that probes execute commands on this
machine and may reveal host details. Setup can download code, write files
and change the Python environment. Verification can occupy a GPU. Show the
exact actions and obtain explicit approval for each before proceeding.

1. For a supplied report, skip all local probes and installs. Separate observed
   failures from proposed next checks for the application owner.
2. For a requested local inventory, resolve the bundled helper from the installed
   skill directory. It lists package and executable locations without importing
   OpenMM. Warn that JSON goes to stdout and can expose private paths. Redact
   identifying details before sharing.
3. Run external tools only with explicit authorization. The optional
   `--probe-tools` flag launches `nvidia-smi` and `nvcc` when found. Verify their
   absolute paths in the inventory first. They can expose device and driver
   details. Neither tool runs the CUDA energy test.
4. Prefer a fresh isolated environment so rollback leaves base packages intact.
   Limit shell use to the approved diagnostics, setup and tests below.

### Choose an installation route

Read [environment and smoke checks](references/environment.md) for the selected
route. Prefer a compatible published package for a consumer installation; use
the release's Docker/source workflow when the user needs a build or an isolated
toolchain. A repository clone is optional for package users. Resolve actual
release assets rather than issuing commands containing documentation placeholders.

Use documentation matching the selected release. The reviewed 0.3.5 source uses
CUDA 13.4; the blog's CUDA 13.1 environment is a different build example. A driver's
reported CUDA ceiling does not identify an installed compiler or the libraries
the selected Python process loads.

An explanation or environment assessment can finish without installing software.
When installation is requested, keep changes in the selected environment and
record the resolved versions and route.

### Verify the result

For a supplied loader report, distinguish observations in that report from
checks proposed for the selected interpreter. Include interpreter-specific
module discovery, OpenMM plugin-load failures and process-level loaded-library
evidence in the next checks; see the reference. An `ldd` listing alone does not
identify the libraries loaded by that Python process. Report missing Context
and energy/force evidence explicitly, without running an unavailable interpreter
or treating a synthetic report as a live probe.

For approved execution tests, check imports, CUDA availability and loader
failures, then run the small energy/force probe in the reference. Successful import and a completed
CUDA evaluation are separate observations. Missing distribution metadata in a
source installation does not itself make a successful import invalid.

## Troubleshooting

For failure, capture the exception and actual module/library locations. Separate
an absent GPU, an unsupported platform, a missing CUDA library, an OpenMM/plugin
version conflict, and a runtime ABI mismatch before choosing a remedy. Use a
matching dependency set instead of globally replacing shared libraries to hide
a loader error.

## Output Format

Return the interpreter, resolved versions, installation command, executed probe
and result, and any remaining limitation. Without CUDA execution, report the
installation or code preparation achieved and leave the GPU probe unverified.

## Limitations

If a CPU fallback is permitted, use a separate stock OpenMM `CPU` or `Reference`
energy/force control to verify the available Python/OpenMM setup. Install stock
OpenMM in a new isolated environment only when allowed. Record its interpreter,
versions, platform and observed numbers separately from the cuPotential install.
Do not replace a requested release or interpreter to make that installation pass.
Report cuPotential installation and CUDA verification independently; a successful
stock CPU control leaves the cuPotential GPU probe unverified. If GPU execution
was required, the original verification remains incomplete.

## Available Scripts

| Script | Purpose | Arguments |
|---|---|---|
| `scripts/inspect_environment.py` | Print JSON with Python, platform, package discovery, tools and CUDA test status. Exit 0 means inventory completed, even with missing packages. | No arguments for discovery. Add `--probe-tools` only for approved local version queries. |

## Examples

Request: "Check whether my selected Python environment can run cuPotential before
installing or changing packages."

Resolve the script in the installed skill. Use the selected interpreter for
the inventory. This prints local paths to stdout and creates no report file.

```bash
python /path/to/cupotential-install/scripts/inspect_environment.py
```

Use the report to select a compatible route. When execution verification is
requested, run the separate [CUDA probe](references/environment.md) and report
its actual result alongside the inventory.
