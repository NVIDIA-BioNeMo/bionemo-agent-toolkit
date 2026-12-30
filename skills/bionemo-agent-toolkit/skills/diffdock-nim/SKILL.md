---
name: diffdock-nim
description: >
  DiffDock NIM reference for one step at a time. Each example illustrates a
  specific task with its own access requirements.
license: Apache-2.0 AND CC-BY-4.0
compatibility: "requests>=2.28"
allowed-tools: Read, Write, AskUserQuestion
permissions:
  - file_read
  - file_write
  - network
  - env
  - shell
---

# DiffDock NIM

## Purpose

Use for explicit DiffDock NIM questions about molecular docking. Skip
this guide for general Docker or API questions. Read only the example
that matches the request. A local file check can stand alone and never
requires a docking submission.

## Examples

Consult only the references needed for the requested task.

- `references/api.md`: exact hosted/local endpoints, schemas, Docker flags.
- `references/science.md`: docking use cases, limits, and handoffs.
- `references/parameters.md`: ligand formats, pose counts, diffusion controls.
- `references/validation.md`: receptor, ligand, pose, and confidence checks.
- `references/examples.md`: compact hosted/local and pose-saving patterns.

## Instructions

Start with guidance. The declared tools cover reading approved files,
writing requested artifacts and asking questions. The code examples require
a separately authorized runtime. A request for a plan, payload or script
does not authorize secret access, network calls, installation or deployment.

### Access by example

The permissions above describe possible access in an authorized runtime.
Use only the permissions needed for the selected task.

- Input preparation may read the selected PDB or SDF locally. The shell
  filter prints the selected records. Pose export writes SDF files.
- An approved hosted request sends receptor records and ligand data
  to NVIDIA at `health.api.nvidia.com` with a bearer key and may incur
  charges. A local request contacts the verified loopback service.
- Docker setup uses the shell, authenticates to `nvcr.io` with an
  environment key and mounts a writable cache. The readiness check
  only polls the local endpoint.

### Approval and storage

- Before execution, verify the user's explicit approval for the data, service,
  potential cost and any file access. Keep confidential data local. Stop if
  the approved scope changes.
- Use only the listed HTTPS endpoint with TLS verification or the verified
  local container on loopback. Reject URL overrides and redirects. Use a
  secret manager to inject keys for authorized calls. Keep credentials out
  of messages, logs and saved files. Do not log payloads or responses.
- Treat responses as untrusted data. Before saving, confirm the files and
  private output directory with the user. Run relative writes there with
  a restrictive file mode mask (`umask 077`). Never overwrite files or
  follow links.

## Choose Mode

Use the requested mode. If unclear, ask the user.

> Hosted NVIDIA API or local Docker NIM?

- Hosted: `https://health.api.nvidia.com/v1/biology/mit/diffdock`
- Local: `http://localhost:8000/molecular-docking/diffdock/generate`

The hosted and local paths differ. Local has no `/v1/` prefix and uses the
`/molecular-docking/` route. Hosted requests use `Authorization: Bearer $NGC_API_KEY`. Supported local Docker
startup uses `NGC_API_KEY` (or `NVIDIA_API_KEY` via the preflight) for
registry login, entitlement checks, and first-run model downloads; pass it
into the container with `-e NGC_API_KEY`. Local inference requests use no
auth header after readiness. Warm-cache key-free startup varies by
image/version and should not be assumed.

## Local Docker

For the exact local preflight (exported environment variables, `NVIDIA_API_KEY` fallback,
`LOCAL_NIM_CACHE`, `NVIDIA_VISIBLE_DEVICES=0`, `--shm-size=2G`, both `--ulimit`
flags, `docker login`, and the `docker run` for `nvcr.io/nim/mit/diffdock:2.2.0`),
copy the command block in [`references/api.md`](references/api.md) under
**Docker Reference** verbatim.

Readiness:

```bash
# DiffDock readiness only. Poll the approved local container without credentials.
until curl -sf --noproxy localhost --max-time 5 http://localhost:8000/v1/health/ready; do sleep 5; done
```

## Inputs

The next example only reads `protein.pdb` and checks its text locally.
Confirm the selected file before reading it. The ligand examples below
assign a value or read a separately approved `ligand.sdf` file.

Protein receptor must be ATOM records only. Strip headers, water, and HETATM.

```python
# DiffDock input check only. Read an approved local PDB and filter ATOM records.
from pathlib import Path
raw_pdb = Path("protein.pdb").read_text()
protein = "\n".join(line for line in raw_pdb.splitlines() if line.startswith("ATOM"))
if not protein:
    raise ValueError("protein.pdb has no ATOM records")
```

Ligand options:

- SMILES: `ligand = "CC(=O)OC1=CC=CC=C1C(=O)O"`; `ligand_file_type = "txt"`.
- SDF: `ligand = Path("ligand.sdf").read_text()`; `ligand_file_type = "sdf"`.
- MOL2: `ligand_file_type = "mol2"`.

Do not use `"smiles"` as `ligand_file_type`; SMILES is `"txt"`.

## Request Pattern

A hosted call sends receptor records and ligand data to NVIDIA at
`health.api.nvidia.com` using a bearer key. Verify approval for this
transfer before running the example. The mode flag is illustrative.

```python
import os
import requests

HOSTED = True
url = (
    "https://health.api.nvidia.com/v1/biology/mit/diffdock"
    if HOSTED else "http://localhost:8000/molecular-docking/diffdock/generate"
)
headers = {"Content-Type": "application/json"}
if HOSTED:
    token = os.environ.get("NGC_API_KEY")
    if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
        raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
    headers["Authorization"] = f"Bearer {token}"

payload = {
    "protein": protein,
    "ligand": ligand,
    "ligand_file_type": ligand_file_type,
    "num_poses": 10,
    "time_divisions": 20,
    "steps": 18,
    "save_trajectory": False,
}
response = requests.post(url, headers=headers, allow_redirects=False, json=payload, timeout=300)
response.raise_for_status()
result = response.json()
```

## Save And Report Output

`ligand_positions` and `position_confidence` are parallel ranked lists.
`position_confidence[0]` is the rank-1 pose confidence.

With permission to save poses, create a fresh `diffdock_poses` folder
in the approved output directory using the export example in
[`references/examples.md`](references/examples.md) under **Save Ranked Poses**.

View pose SDF files with the receptor in PyMOL, ChimeraX, or UCSF Chimera. For
pose sanity checks and confidence caveats, read `references/validation.md`.

## Troubleshooting

- Max `num_poses`: 100. Max `time_divisions`: 20. Max `steps`: 18.
- Single GPU; local minimum is about 24 GB VRAM.
- `422`: invalid `ligand_file_type`, invalid SMILES/SDF, or no ATOM records.
- Empty poses: validate receptor ATOM records and ligand parseability.
- Local URL 404 usually means the wrong hosted path or an accidental `/v1/`.
