# Environment selection and execution probe

<!-- SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

Use this reference for cuPotential 0.3.5 OpenMM plugin setup, failed
`nv_openmm_plugin` imports or plugin CUDA Context failures. For other releases
check the matching documentation. Skip setup and execution for report reviews.

## Routes and compatibility

For the reviewed release, prebuilt OpenMM plugin packages target Linux x86-64,
Python 3.12, OpenMM 8.4 with CUDA support, and supported NVIDIA GPUs. The source
documents CUDA 13.4 and SM 75/80/86/89/90/100/103/120. Driver R615 or newer is the
direct compatibility route. Supported data-center/professional GPUs can also use
the documented CUDA forward-compatibility route on selected older driver
branches. Check the current installation and NVIDIA compatibility guides for the
particular GPU/driver combination; a container does not supply a host GPU driver.

Only install on request in an approved isolated environment. Warn that pip
can download and execute package code, modify dependencies and use disk space.
Use a trusted package source and the project's locked requirements if supplied.
For the reviewed release, preview dependency changes with pip's `--dry-run`
before installing. A preview can still access the network and cache packages.

```bash
python -m pip install --dry-run 'nv-openmm-plugin==0.3.5'
```

Check the proposed changes before proceeding with the approved installation.

```bash
python -m pip install 'nv-openmm-plugin==0.3.5'
```

Pin the requested verified release when reproducibility requires it. For an
existing environment, inspect its constraints before changing OpenMM or CUDA
dependencies. A successful pip resolver is not an execution test.

For an explicitly requested source build, get approval before cloning or
launching Docker. Cloning writes files. Docker may pull images, run code and
mount host directories or devices. Verify the release revision, wrapper,
mounts and image source before launching. Use an approved destination.

```bash
git clone --branch v0.3.5 https://github.com/NVIDIA/cuPotential.git
cd cuPotential
```

For an approved compiler check, use a trusted local cuPotential development
image. Verify the image source and SHA-256 digest independently and set
`IMAGE_TAG` to that exact reference. Show the command and obtain approval
before starting this disposable container. It runs only the version query.

```bash
if [[ ! ${IMAGE_TAG:-} =~ ^[a-z0-9][a-z0-9./:_-]*@sha256:[a-f0-9]{64}$ ]]; then
    echo "A verified image digest is required" >&2
    exit 2
fi
docker run --rm --pull=never --network=none --read-only --cap-drop=ALL \
    --security-opt=no-new-privileges --entrypoint nvcc "$IMAGE_TAG" --version
```

For a source build, reuse a verified checkout when available. Inspect its
`run_docker` and Dockerfile before use. Some versions add `SYS_ADMIN`, share
host IPC, copy host account information, mount writable source and cache
directories or expose all GPUs. Review the exact image digest, command,
capabilities, mounts and devices with the user. Stop if access exceeds the
approved scope. Keep credentials outside mounted paths.

Never invoke the wrapper without a command. It may default to an interactive
shell. Only if the user explicitly requests and approves interactive access
after this review may they start a shell with `./run_docker bash` in that
checkout. Keep the approved build, installation and verification in one
session because container-local changes are discarded on exit.

Resolve release filenames from the actual release; source docs containing
`@RELEASE_VERSION@` are templates. Follow the matching release's build workflow
instead of patching a build helper from an older blog snippet.

## Read-only inventory

Run the bundled inspector with the target interpreter:

```bash
python /path/to/cupotential-install/scripts/inspect_environment.py
```

The JSON on stdout can contain private paths. Review and redact before sharing.
The default inventory checks metadata and module discovery without importing
the GPU libraries or launching NVIDIA tools. After reviewing the discovered
paths, an approved `--probe-tools` run can query GPU, driver and compiler details.
No distribution metadata can be normal for an SDK/source path. Check the actual
import next; distinguish its failure from missing wheel metadata.

### Assess a supplied loader report

When the affected application is elsewhere, propose these checks for its owner;
do not run them against the support-report analysis host. Use the owner's exact
interpreter, for example `APP_PYTHON=/absolute/application-env/bin/python`.
This optional owner-run probe loads native libraries. Its output can reveal
usernames, search paths, mount points and library names. Keep the full log
private and redact it before sharing. Only set `APP_INCLUDE_MAPS=1` for the
command with approval to inspect this process's Linux library mappings.
The probe creates no Context and performs no CUDA energy/force calculation.

```bash
"${APP_PYTHON:?Set to the affected application interpreter}" -B - <<'PY'
import importlib
import importlib.util
import os
from pathlib import Path
import sys

print("interpreter:", sys.executable)
print("module search paths:", sys.path)
for name in ("openmm", "nv_openmm_plugin"):
    try:
        spec = importlib.util.find_spec(name)
        print(name, "discovery:", None if spec is None else spec.origin)
        module = importlib.import_module(name)
        print(name, "loaded:", getattr(module, "__file__", None))
        if name == "openmm":
            print("OpenMM version:", module.__version__)
            print("plugin load failures:", module.Platform.getPluginLoadFailures())
    except Exception as error:
        print(name, "import failure:", type(error).__name__, str(error))
if os.environ.get("APP_INCLUDE_MAPS") == "1":
    try:
        paths = {line.split(maxsplit=5)[-1] for line in Path("/proc/self/maps").read_text().splitlines()
                 if "/" in line and any(part in line.lower()
                     for part in ("openmm", "cuda", "nvjitlink", "nvrtc", "cufft"))}
        print("loaded library paths:", sorted(paths))
    except OSError as error:
        print("loaded library inventory unavailable:", str(error))
PY
```

Use `ldd` on the resolved extension/plugin files in that same application
environment to investigate an unresolved dependency. Its resolution is separate
from the loaded-object inventory above. If a sandbox disallows process metadata,
leave that evidence unavailable and request an owner-run probe. Preserve the
reported error and unknown compatible library versions; do not prescribe a
symlink or a global library-path change from discovery alone.

## Minimal CUDA execution check

This optional runtime test loads native libraries, creates a CUDA Context
and uses GPU resources for an energy and force calculation. Confirm permission
and device allocation before running. It establishes basic execution only.
Keep private library paths out of shared error logs.

```python
import math
import openmm as mm
from openmm import unit
import nv_openmm_plugin as nv

system = mm.System()
stock = mm.NonbondedForce()
stock.setNonbondedMethod(mm.NonbondedForce.PME)
stock.setCutoffDistance(0.9 * unit.nanometer)
stock.setEwaldErrorTolerance(5e-4)
for charge in (0.1, -0.1, 0.1, -0.1):
    system.addParticle(39.9 * unit.dalton)
    stock.addParticle(charge, 0.30, 0.20)
system.setDefaultPeriodicBoxVectors(
    mm.Vec3(3.6, 0, 0), mm.Vec3(0, 3.6, 0), mm.Vec3(0, 0, 3.6))
system.addForce(nv.NonbondedForce(stock))
integrator = mm.VerletIntegrator(0.001 * unit.picosecond)
context = mm.Context(system, integrator,
                     mm.Platform.getPlatformByName("CUDA"), {"Precision": "mixed"})
context.setPositions(unit.Quantity(
    [(0.4, 0.4, 0.4), (0.9, 0.4, 0.4),
     (0.4, 1.0, 0.4), (0.9, 1.0, 0.4)], unit.nanometer))
state = context.getState(getEnergy=True, getForces=True)
energy = state.getPotentialEnergy().value_in_unit(unit.kilojoule_per_mole)
forces = state.getForces().value_in_unit(unit.kilojoule_per_mole / unit.nanometer)
assert math.isfinite(energy)
assert all(math.isfinite(component) for force in forces for component in force)
assert any(abs(component) > 0 for force in forces for component in force)
print("CUDA energy/force evaluation completed:", energy, "kJ/mol")
```

If this fails, record `mm.Platform.getPluginLoadFailures()` when OpenMM imports,
the exception, imported module paths and selected environment. Inspect the
OpenMM CUDA plugin, cuPotential runtime, cuFFT/NVRTC/nvJitLink dependency set and
driver as indicated by the error. Avoid assuming that a library visible in a
different environment is loaded by this interpreter.

Sources: [installation](https://docs.nvidia.com/cuda/cupotential/install),
[CUDA forward compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/forward-compatibility.html),
and the selected release's `Dockerfile`, `.cuda-version` and Python package metadata.
