---
name: cupotential-validate
description: Two cuPotential validation tools. An OpenMM example collects a snapshot with optional JSON export. A separate CLI compares saved files.
license: Apache-2.0
permissions:
  - file_read
  - file_write
metadata:
  author: Ohad Mosafi <omosafi@nvidia.com>
  tags: "cupotential, openmm, numerical-validation, forces"
  status: alpha
  version: "0.1.0"
---

# Compare saved cuPotential and OpenMM results

<!-- SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

## Purpose

Use `$cupotential-validate` for a specific cuPotential/OpenMM numerical check.
Compare saved snapshots and explain what the measured differences establish.
Compute a snapshot only on request. Export to JSON requires separate approval.
Use the [reference protocols](references/protocols.md) for separate model,
finite-difference and trajectory checks. Route simulation force conversion
to `cupotential-openmm` and performance questions to `cupotential-benchmark`.

The upstream library is [NVIDIA/cuPotential](https://github.com/NVIDIA/cuPotential).
This skill was reviewed against [v0.3.5](https://github.com/NVIDIA/cuPotential/tree/v0.3.5);
match version-specific behavior to the user's selected runtime.

## Inputs

- For comparison, use only the supplied candidate and reference JSON files with
  the same canonical particle order, coordinates and box. Keep originals unchanged.
- For a new snapshot, confirm the separate OpenMM Context, canonical geometry
  and permission to compute. Agree on a private destination before export.
- Use the predeclared budgets and units. If none are supplied, report diagnostic
  metrics only. Do not infer tolerances from the observed differences.

## Prerequisites

The bundled comparator needs only Python's standard library. It reads the
specified files and prints JSON to stdout. It does not run a simulation.
Separate example code in the reference can write a snapshot in an existing
OpenMM environment. It keeps results in memory unless file export is approved. If only JSON inputs are available, keep the task to comparison.

## Instructions

Snapshot comparison and analytic checks can run on CPU. If generating a stock
OpenMM reference on `CPU` or `Reference`, record that platform explicitly and
keep it separate from cuPotential CUDA results. Missing candidate GPU results
remain unavailable; CPU reference success cannot establish candidate agreement.

### Choose the question and reference

Separate preservation of the requested physical model, numerical evaluation
accuracy, and physical/statistical validity of a trajectory. Establish the
installed versions and the smallest faithful reproduction before changing a run.
Preserve the failing inputs and original observations.

Read [reference protocols and snapshot format](references/protocols.md). Match
coordinates, particle order, box, units, exceptions, switching and tail conventions.
For electrostatic accuracy, assess stock and cuPotential against an appropriately
converged reference. Default Prolate and stock PME can have different approximation
errors. For truncated LJ, keep the same physical cutoff and correction model.
Higher precision alone does not prove reference convergence.

Select checks and budgets before examining candidate results, according to the
user's requested claim and independently assessed reference/precision error.
Retain a failed required check. A later calibration is a separately documented
protocol change, not a reinterpretation of the original pass/fail outcome.

### Measure and investigate

Use fixed configurations first. Report absolute energy difference, force RMS,
largest force-component difference, and a defined relative-force metric when
appropriate. Avoid relative normalization by zero or a nearly cancelling energy
without an absolute budget. The bundled `scripts/compare_snapshots.py` checks
canonical JSON snapshots without importing OpenMM. With no thresholds it produces
diagnostics; with thresholds it judges only those declared checks.
Compute each budget-exceedance ratio from that metric and its own tolerance;
an energy ratio cannot stand in for a force ratio. Include units and distinguish
a model/parameter mismatch from a numerical evaluator error.

For custom interactions, compare finite differences across step sizes away from
nonsmooth boundaries, then inspect cutoff behavior separately. For unstable
trajectories, investigate units, overlapping particles, forces, constraints and
integration settings. A deliberate diagnostic change should retain a baseline
and should not silently alter the production model.

Use NVE conservation/timestep diagnostics for a suitable constant-energy test,
and ensemble/kinetic checks for thermostatted or barostatted simulations. A stable
temperature or matching checkpoint state is only evidence for that observation.
Statistical conclusions require adequate equilibrated, effectively independent data.

## Troubleshooting

- For invalid input check schema, finite values and canonical geometry. Preserve
  the failed comparison and request corrected inputs.
- A zero reference force norm makes relative force error undefined. Keep that
  result inconclusive. Evaluate an absolute budget separately if supplied.

## Limitations

Snapshot differences cannot establish model equivalence, reference convergence,
energy drift, finite-difference agreement or GPU execution. Mark each of those
checks unverified unless supported by separate evidence.

## Output Format

Label the result as a comparison of saved values. Report the platform
and software versions from supplied provenance, or mark them unknown.
A successful comparison cannot verify that a GPU job ran.

Record JSON `status`, metrics, budgets, individual checks and coverage. Invalid
input reports `status` and `error`. The collection example returns one
snapshot, optionally writes it to disk and has no acceptance verdict.

| Comparison exit code | Meaning |
| --- | --- |
| 0 | Diagnostic with no budgets, or all requested checks passed |
| 1 | At least one requested check failed |
| 2 | Invalid input or arguments, or a requested check could not be evaluated |

For an automated
acceptance test, use `--require-budgets`, verify the full requested budget set
and require `status` to equal `passed`.

Return commands, input/build identities, reference construction, metrics, budgets,
and passed, failed or unavailable checks. Do not score skipped tests or empty test
selections as executed coverage. CPU analysis of saved arrays can establish their
numeric differences; it does not establish that a GPU execution occurred.

## Available Scripts

| Script | Purpose | Arguments |
|---|---|---|
| `scripts/compare_snapshots.py` | Compare snapshots on CPU and print JSON. Exit 0 for diagnostics or pass, 1 for a failed check, 2 for invalid or inconclusive input. | Candidate and reference paths, optional budget flags and `--require-budgets`. See the [snapshot contract](references/protocols.md). |

## Examples

Request: "Compare these saved candidate and reference snapshots and explain what
the differences establish. I have not selected acceptance budgets yet."

```bash
python /path/to/cupotential-validate/scripts/compare_snapshots.py candidate.json reference.json
```

This produces diagnostics, not a passing accuracy test. To judge a declared
protocol, supply its preselected budget flags; use `--help` and the
[metric definitions](references/protocols.md) to match their units. Keep reference
convergence, model equivalence and GPU execution evidence separate from this
array comparison.

When supplied arrays are synthetic isolated-contribution inputs, label them
as such in both the saved diagnosis and final answer. Their CPU comparison
does not validate GPU execution, a complete System or a trajectory.
