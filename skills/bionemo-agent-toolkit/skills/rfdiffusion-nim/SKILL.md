---
name: rfdiffusion-nim
description: >
  RFDiffusion NIM executable examples. Get approval for shell or Docker use,
  API calls with environment keys, and file reads or writes.
license: Apache-2.0 AND CC-BY-4.0
compatibility: "requests>=2.28"
allowed-tools: Read, Write, AskUserQuestion
permissions:
  - file_read
  - file_write
  - env
  - network
  - shell
---

# RFDiffusion NIM

## Purpose

Use only for an explicit RFDiffusion NIM request. The snippets have
separate purposes. The placeholder, payload examples and readiness check
do not submit a job.

## Examples

- `references/api.md`: exact endpoints, schemas, Docker flags, response fields.
- `references/science.md`: design modes, strengths, limits, and handoffs.
- `references/parameters.md`: contigs, hotspots, steps, and seeds.
- `references/validation.md`: PDB, contig, and artifact sanity checks.
- `references/examples.md`: compact hosted/local request patterns.

## Instructions

**The shell and Python examples are executable.** Explain their effects
and verify explicit approval for the selected action before running them.
Use only the permissions available in the authorized runtime. If a needed
permission is missing, stop at guidance and report the limitation.

### Access by example

- The placeholder example assigns a literal in memory. Local payload
  examples may read `target.pdb`. Verify the selected file before access.
- Optional Docker setup uses a shell and an environment key to log in
  to `nvcr.io`, launch a GPU container and mount a writable cache. The
  readiness check only polls the local endpoint.
- The live request sends data to the chosen service and writes a new
  PDB file. Hosted mode transmits the input and settings to NVIDIA at
  `health.api.nvidia.com` with a bearer key from the environment.
- The export in [local examples](references/examples.md#save-pdb)
  requires permission to create a file from a previous response.

### Approval before execution

These examples do not prompt. Verify explicit user approval for the
specific action, data, destination, potential cost and files before use.
When asked for code or an explanation, provide guidance only.
Keep confidential inputs local. Reject redirects, endpoint overrides
and unapproved changes of mode. Do not log keys, payloads or responses.

## Choose Mode

Ask only when context is unclear:

> Hosted NVIDIA API or local Docker NIM?

- Hosted: `https://health.api.nvidia.com/v1/biology/ipd/rfdiffusion/generate`
- Local: `http://localhost:8000/biology/ipd/rfdiffusion/generate`

Local inference paths do not include `/v1/`. Hosted requests use `Authorization: Bearer $NGC_API_KEY`. Supported local Docker
startup uses `NGC_API_KEY` (or `NVIDIA_API_KEY` via the preflight) for
registry login, entitlement checks, and first-run model downloads; pass it
into the container with `-e NGC_API_KEY`. Local inference requests use no
auth header after readiness. Warm-cache key-free startup varies by
image/version and should not be assumed.

## Local Docker

The setup can persist registry credentials, mount a writable cache,
download about 15 GB and use a GPU. Verify authorization for each effect,
the image digest and the dedicated cache path before deployment. Registry
login sends a key to `nvcr.io` and the container environment can expose
it to administrators. Inject a short-lived key through a secret manager.
Keep keys, headers and data out of logs. Run setup in a fresh Bash session.

The example uses a mutable major version tag. For an authorized deployment,
verify the digest against a trusted release record and use the approved
digest. Stop if it cannot be verified or if it changes without review.

For local setup answers, copy the preflight below exactly before `docker login`,
`docker run`, readiness, and the no-auth local request. Do not replace it with a
simple `: "${NGC_API_KEY:?Set NGC_API_KEY}"` check, do not invent a cache
default, and do not drop the `NVIDIA_API_KEY` fallback. Default setup is single
GPU `device=0`.

**Before running this block**, confirm approval for registry login with
the environment key, image download, GPU use and the writable cache.

```bash
# RFDiffusion Docker setup. Requires deployment approval.
set +x
set -e

if [ -z "${NGC_API_KEY:-}" ] && [ -n "${NVIDIA_API_KEY:-}" ]; then
  export NGC_API_KEY="$NVIDIA_API_KEY"
fi
: "${NGC_API_KEY:?Set NGC_API_KEY or NVIDIA_API_KEY}"
: "${LOCAL_NIM_CACHE:?Set LOCAL_NIM_CACHE}"

printf '%s\n' "$NGC_API_KEY" | docker login nvcr.io --username '$oauthtoken' --password-stdin

[[ "$LOCAL_NIM_CACHE" = /* && "$LOCAL_NIM_CACHE" != / && ! -L "$LOCAL_NIM_CACHE" ]] || exit 1
mkdir -p -m 700 -- "$LOCAL_NIM_CACHE"

docker run -it \
  --runtime=nvidia \
  --gpus "device=0" \
  -e NGC_API_KEY \
  -v "${LOCAL_NIM_CACHE}:/opt/nim/.cache" \
  -p 127.0.0.1:8000:8000 \
  nvcr.io/nim/ipd/rfdiffusion:2
```

**Local readiness check.** Confirm permission to poll the selected
service on loopback before running this shell command.

```bash
# RFDiffusion readiness only. Poll the verified local service without credentials.
until curl -sf http://localhost:8000/v1/health/ready; do sleep 5; done
```

## Inputs

Confirm access to `target.pdb` before any local read. Reading the file
does not authorize sending its contents to a service.

### Contigs DSL

`contigs` defines what to keep and what to generate. For the full pattern
syntax (fixed length, ranges, kept chain segments, chain breaks), see
[`references/api.md`](references/api.md) under **Contigs Language Reference**.

Design modes:

- De novo: `contigs="80-120"`; live hosted validation requires a non-empty
  `input_pdb` or `input_pdb_asset`, so inline requests should include the dummy
  PDB below.
- Motif scaffolding: read `target.pdb`, pass `input_pdb`, use a contig like
  `"A25-35/0 50-80"`.
- Binder design: pass target `input_pdb`, contig with target and binder segment,
  and `hotspot_res=["A50", "A51", ...]` in ChainResidue string format.

```python
# RFDiffusion example data only. This assigns a literal in memory.
DUMMY_PDB = (
    "CRYST1    1.000    1.000    1.000  90.00  90.00  90.00 P 1           1\n"
    "ATOM      1  CA  ALA A   1       0.000   0.000   0.000  1.00  0.00           C\n"
    "END\n"
)
```

## Request Pattern

**Live request and local write.** This example defaults to hosted mode.
It uploads the full `input_pdb` and settings to NVIDIA at
`health.api.nvidia.com` with a bearer key. Local mode contacts the
approved loopback container. Use only those destinations and reject
redirects. Verify approval for the transfer and for creation of
`designed_backbone.pdb` before running the block. Use the approved
private working directory with `umask 077`. Stop on an existing file.

```python
import os
from pathlib import Path
import requests

HOSTED = True
url = (
    "https://health.api.nvidia.com/v1/biology/ipd/rfdiffusion/generate"
    if HOSTED else "http://localhost:8000/biology/ipd/rfdiffusion/generate"
)
headers = {"Content-Type": "application/json"}
if HOSTED:
    token = os.environ.get("NGC_API_KEY")
    if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
        raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
    headers["Authorization"] = f"Bearer {token}"

payload = {
    "input_pdb": DUMMY_PDB,
    "contigs": "80-120",
    "diffusion_steps": 50,
}
response = requests.post(url, headers=headers, allow_redirects=False, json=payload, timeout=300)
response.raise_for_status()
result = response.json()
with Path("designed_backbone.pdb").open("x", encoding="utf-8") as output:
    output.write(result["output_pdb"])
```

The next two snippets only read an approved local file and construct
payloads in memory. Neither sends data.

**Motif scaffold**

```python
payload = {
    "input_pdb": Path("target.pdb").read_text(),
    "contigs": "A25-35/0 50-80",
    "diffusion_steps": 50,
}
```

Binder design:

```python
payload = {
    "input_pdb": Path("target.pdb").read_text(),
    "contigs": "A1-100/0 50-100",
    "hotspot_res": ["A50", "A51", "A52", "A53", "A54"],
    "diffusion_steps": 50,
}
```

## Save And Interpret Output

With approval, save `result["output_pdb"]` and report `elapsed_ms` when
present. Generated backbones are not final proteins; feed them to ProteinMPNN
for sequence design, then validate sequences/structures with Boltz2 or
OpenFold3. For PDB and contig checks, read `references/validation.md`.

## Troubleshooting

- `diffusion_steps`: 1-50; 50 is maximum quality, fewer is faster.
- Single GPU; minimum GPU VRAM is about 12 GB.
- `hotspot_res` uses strings like `"A50"`, not tuples.
- `422` usually means chain IDs in `contigs`/`hotspot_res` do not match
  `input_pdb`, a malformed contig, or omitted `input_pdb` for hosted de novo.
- Local URL 404 usually means an accidental `/v1/` prefix.
