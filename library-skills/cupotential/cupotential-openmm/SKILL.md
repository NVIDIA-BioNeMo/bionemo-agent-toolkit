---
name: cupotential-openmm
description: OpenMM and cuPotential simulation examples. Individual steps may use CUDA, write a checkpoint or launch a Python subprocess.
license: Apache-2.0
permissions:
  - file_read
  - file_write
  - shell
metadata:
  author: Ohad Mosafi <omosafi@nvidia.com>
  tags: "cupotential, openmm, molecular-dynamics, checkpoints"
  status: alpha
  version: "0.1.0"
---

# OpenMM checkpoint tests and cuPotential conversion guidance

<!-- SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

## Purpose

Select the requested operation before using tools.

| Operation | Execution and side effects |
| --- | --- |
| Convert a supplied system | The Python example works in memory. No checkpoint or subprocess is needed. |
| Test a stock checkpoint | The CPU or Reference runner writes private files and starts a new interpreter. |
| Restore a native checkpoint | The separate CUDA example reads trusted local files and uses a GPU in the current process. |

The bundled Python runner exercises a stock OpenMM CPU or Reference
simulation and writes a checkpoint. It launches another Python process
to restore that checkpoint. This test cannot verify cuPotential or CUDA.
For native work, consult the separate [conversion and restart examples](references/simulation.md).
Use `cupotential-install` for general installation issues.

The upstream library is [NVIDIA/cuPotential](https://github.com/NVIDIA/cuPotential).
This skill was reviewed against [v0.3.5](https://github.com/NVIDIA/cuPotential/tree/v0.3.5);
match version-specific behavior to the user's selected runtime.

## Inputs

- Use the supplied System or model, requested replacements, platform, ensemble
  and preserved settings. Resolve conflicting requirements before conversion.
- For execution, confirm the step count, time limit and output directory. For
  planning only, skip environment changes and simulation runs.

## Prerequisites

Use the selected interpreter. CPU control requires stock OpenMM and a model
matching the bundled synthetic JSON schema. Native runs require a compatible
cuPotential plugin, OpenMM and CUDA. No source checkout is necessary.

## Instructions

**Before execution**, show the commands, CPU or GPU and time limits, resolved
private output path and estimated disk use. Obtain explicit approval for setup,
the run and file creation. The CPU helper saves the input, JSON and XML state,
a checkpoint and logs. It launches a second Python process for restart and
saves its stdout and stderr. These files may contain private data and remain
on disk even after failure. Use a new directory per attempt. The helper refuses
existing paths. Read only approved inputs and trusted restart files.

### Establish the simulation contract

Inventory the input System, coordinates, box, forces, exceptions, constraints,
virtual sites, masses, precision, integration settings, and requested ensemble.
Record timestep, temperature, friction, integrator and velocity seeds explicitly;
do not let a conversion example replace supplied values.
Keep an independent stock System for comparisons. Preserve supplied files.
Determine whether the task requests a force replacement alone or also cuPotential's
integrator and barostat. The blog's example settings describe its benchmark system;
retain the user's timestep and hydrogen-mass/constraint policy.

Read [conversion, execution and restart](references/simulation.md) for the chosen
operation. Confirm the installed release's supported source methods and numerical
settings before converting. The reviewed 0.3.5 API accepts standard PME/LJPME
conversion with its fixed numerical policy; it does not accept arbitrary pinned
meshes or accuracy targets. Explain incompatible requirements before changing
them. Geometry restrictions also need checking for the supplied box and cutoff.

For a supplied JSON contract, explicitly record particle ordering, constraint
count, all supplied seeds and precision settings. Preserve the exception-PBC
flag: `false` means periodic images are not applied to exception distances; it
does not mean minimum-image exceptions. The [OpenMM NonbondedForce API](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.NonbondedForce.html)
documents that flag and PME controls. Do not derive a target PME grid from an
ad hoc spacing formula, infer internal storage precision from a platform label,
or invent exclusion-handling rules. Check the selected runtime's documented
behavior and leave unverified numerical details unresolved.

### CPU reference fallback

When CUDA/cuPotential is unavailable and a CPU fallback is permitted, run a
separate stock OpenMM control on `CPU` or `Reference`, preserving the input model.
Keep the stock integrator, COM remover and, for NPT, stock barostat in that control.
Follow the CPU reference control section of the [simulation guide](references/simulation.md)
to measure energy and forces and test a fresh-process restart.
An isolated stock OpenMM installation is an option when package changes are allowed.

Label its result `CPU_REFERENCE_PASS` or `CPU_REFERENCE_FAILED` and record
cuPotential/CUDA as `NOT_RUN`. A stock checkpoint does not test native cuPotential
serialization, COM transfer or barostat state. Prepare those conversions separately.
If the request requires CUDA, the requested cuPotential execution remains incomplete.
Retain failed attempts; use `python -B` to avoid bytecode cache cleanup.

### Adapt and execute

Construct each replacement before removing its source force, and replace it once.
OpenMM owns and deletes removed forces: extract everything needed from a source
before removal. Preserve untouched forces and particle ordering. Check the final
inventory for omissions and double-counting.

If replacing the integrator, transfer the existing center-of-mass removal policy
explicitly; cuPotential's default frequency can otherwise introduce a change.
If retaining the stock integrator, retain its remover. Use one intended barostat,
preserving pressure, temperature, frequency, and the requested seed policy.

Create the Context only after configuring the System. Observe initial finite
energy/forces, then execute the requested duration with appropriate reporting and
checkpoint output. Global value changes use `Context.setParameter`; supported
particle values use `updateParametersInContext`. Changes to force structure,
expression layout, or certain policies require reinitialization.

## Available Scripts

| Script | Purpose | Arguments |
|---|---|---|
| `scripts/run_cpu_reference.py` | Run stock OpenMM and compare checkpoint state in a second process. | `run --model FILE --output NEW_DIR`, optional `--ensemble`, `--platform`, `--steps`, `--resume-steps`. The runner invokes `restore --output NEW_DIR` itself. |

## Troubleshooting

- If the output directory exists, choose a fresh path to preserve prior results.
- For a failed CPU restart, inspect `subprocess_result.json` and, if available,
  `restoration_comparison.json`. Preserve mismatches and check the OpenMM version
  and platform before retrying.

## Limitations

Check state restoration in a fresh compatible Context when restart is requested.
Distinguish restored positions, velocities, box, time and parameters from identical
future stochastic trajectories, especially for NPT barostat bookkeeping.

## Output Format

Report actual steps and outputs, preserved settings, deliberate changes and
unresolved errors. A running simulation or a restored checkpoint does not establish
numerical accuracy; compare fixed configurations when accuracy is part of the task.
For a preparation-only request, identify which input checks executed and leave
Context construction, energy/force comparison, integration and fresh-process
restart unexecuted. Keep construction and validation of the replacement ahead
of removal of its source in the proposed plan too.
Include a fresh-process checkpoint save/restore and state comparison in a
checkpoint-validation plan, even when those native checks cannot run here.

## Examples

Request: "Convert my periodic OpenMM simulation to cuPotential, retain my NPT
settings, run 1,000 steps, and verify a checkpoint restart."

Use the [conversion and restart procedure](references/simulation.md). Return the
adapted script, before/after force inventory, observed step count and checkpoint
restoration checks from a fresh compatible Context. Preserve the supplied
thermostat, barostat and COM policy unless the request changes them.
