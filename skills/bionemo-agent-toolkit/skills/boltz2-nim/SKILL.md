---
name: boltz2-nim
description: Use only for explicit Boltz2 NIM requests. Review Docker setup, readiness, API payloads, prediction requests and output handling.
license: Apache-2.0 AND CC-BY-4.0
compatibility: "requests>=2.28"
allowed-tools: Read, Write, AskUserQuestion
permissions:
  - env
  - network
metadata:
  author: "NVIDIA BioNeMo <bionemofeedback@nvidia.com>"
  tags: "boltz2, nim, api, docker"
---

# Boltz2 NIM

## Purpose

Help a user review a Boltz2 request or use an approved service. The service
performs prediction. The client examples handle setup, connectivity, request
formatting and local output. Do not trigger on a molecule name, Docker question
or general biology discussion alone.

## Prerequisites

Use a trusted Python environment with Requests for the API example. Local
deployment is an operator task and requires a trusted Docker host. Do not
start processes or install tools on the user's behalf during a review.

## Inputs

Get the endpoint, request data and requested action from the user. An output
directory is optional for a review and required before saving results.
Consult only the relevant references.

- `references/boltz2-api.md`: exact endpoints, schemas, Docker flags, response fields.
- `references/science.md`: purpose, strengths, limitations, and handoffs.
- `references/parameters.md`: prediction, sampling, MSA, template, affinity tuning.
- `references/validation.md`: mmCIF, confidence, affinity, and chemistry checks.
- `references/examples.md`: compact hosted/local payload patterns.

## Instructions

Read credentials from the environment only when needed. Check presence with
`bool(os.getenv("NGC_API_KEY"))`; keep key values and Authorization headers out of
terminal output, logs, saved artifacts, and the final response. Avoid environment
dumps when diagnosing authentication. If the hosted key is absent, report the
missing variable before submitting a request.

Before sending data to a hosted service, confirm that the user approves the
destination and the input. Use the local endpoint for local-only requests.
Ask before logging in to the registry, starting a container or downloading
weights. Environment access does not grant permission to send credentials.

### Choose Mode

Ask only when context is unclear:

> Hosted NVIDIA API or local Docker NIM?

- Hosted: `https://health.api.nvidia.com/v1/biology/mit/boltz2/predict`
- Local: `http://localhost:8000/biology/mit/boltz2/predict`

Hosted requests use `Authorization: Bearer $NGC_API_KEY`. Supported local Docker
startup uses `NGC_API_KEY` (or `NVIDIA_API_KEY` via the preflight) for
registry login, entitlement checks, and first-run model downloads; pass it
into the container with `-e NGC_API_KEY`. Local inference requests use no
auth header after readiness. Warm-cache key-free startup varies by
image/version and should not be assumed.

## Local Docker

The following shell commands are for the operator. The agent has no shell
permission. Obtain approval for registry access, GPU use and the first download
(about 30 GB). Review the image and the bind mount first. The registry client
may save login state. Use a trusted credential store. The container can read
its supplied key and write to the mounted cache.

Use a dedicated, private cache owned by the operator. Never point the mount
at an existing shared directory or credentials. Supply the key and cache
through the process environment. The example maps an exported fallback key
inside a subshell, without reading a configuration file.

```bash
(
set -euo pipefail
set +x  # Keep credentials out of traces.

if [ -z "${NGC_API_KEY:-}" ] && [ -n "${NVIDIA_API_KEY:-}" ]; then
  export NGC_API_KEY="$NVIDIA_API_KEY"
fi
: "${NGC_API_KEY:?Set NGC_API_KEY or NVIDIA_API_KEY}"
: "${LOCAL_NIM_CACHE:?Set LOCAL_NIM_CACHE}"

# Refuse relative paths, mount options and symlinks before logging in.
[[ "$LOCAL_NIM_CACHE" == /* && "$LOCAL_NIM_CACHE" != / && "$LOCAL_NIM_CACHE" != *:* ]]
[[ "$(realpath -m -- "$LOCAL_NIM_CACHE")" == "$LOCAL_NIM_CACHE" ]]
umask 077
mkdir -p -- "$LOCAL_NIM_CACHE"
[[ -O "$LOCAL_NIM_CACHE" && -d "$LOCAL_NIM_CACHE" && ! -L "$LOCAL_NIM_CACHE" ]]
[[ "$(stat -c '%a' -- "$LOCAL_NIM_CACHE")" == 700 ]]

printf '%s\n' "$NGC_API_KEY" | docker login nvcr.io --username '$oauthtoken' --password-stdin

docker run --rm --name boltz2 --gpus all \
  --shm-size=16G \
  -e NGC_API_KEY \
  -v "${LOCAL_NIM_CACHE}:/opt/nim/.cache" \
  -p 127.0.0.1:8000:8000 \
  nvcr.io/nim/mit/boltz2:1.6.0
)
```

Check readiness separately on the Docker host. Use the loopback health URL
`http://127.0.0.1:8000/v1/health/ready` without a proxy, redirects or
credentials. Stop after a bounded wait and report a timeout. A health check
does not submit data or establish that prediction succeeded.

## Examples

### Prediction Request

```python
import os
import requests

HOSTED = False  # Change only after approval to send data to NVIDIA.
url = (
    "https://health.api.nvidia.com/v1/biology/mit/boltz2/predict"
    if HOSTED else "http://localhost:8000/biology/mit/boltz2/predict"
)
headers = {"Content-Type": "application/json"}
if HOSTED:
    token = os.environ.get("NGC_API_KEY")
    if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
        raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
    headers["Authorization"] = f"Bearer {token}"

payload = {
    "polymers": [{
        "id": "A",
        "molecule_type": "protein",
        "sequence": "MTEYKLVVVGACGVGKSALTIQLIQNHFVDEYDPT",
    }],
    "recycling_steps": 3,
    "sampling_steps": 50,
    "diffusion_samples": 1,
    "step_scale": 1.638,
    "output_format": "mmcif",
}
with requests.Session() as session:
    # Ignore ambient proxy and authentication settings. Keep the key on the fixed hosted URL.
    session.trust_env = False
    response = session.post(url, headers=headers, json=payload,
                            allow_redirects=False, timeout=300)
    if 300 <= response.status_code < 400:
        raise RuntimeError("Refusing an endpoint redirect")
    response.raise_for_status()
    result = response.json()
```

Payload essentials:

- Protein polymer: `{"molecule_type": "protein", "sequence": "..."}`.
- DNA/RNA polymer: add another polymer with `molecule_type` `"dna"` or `"rna"`.
- Ligand by SMILES: `{"id": "L1", "smiles": "CC(=O)OC1=CC=CC=C1C(=O)O"}`.
- Ligand by CCD: `{"id": "L1", "ccd": "ATP"}`.
- Affinity: set `"predict_affinity": True` on exactly one ligand; report
  `affinity_pic50`, `affinity_pred_value`, and `affinity_probability_binary`.
- Precomputed A3M MSA goes under the protein polymer. The A3M record uses
  `alignment`, `format`, and `rank`; do not use a stale `data` field.

For an example of a data-only object, see the A3M section in
[the payload examples](references/examples.md).

## Output Format

Results can contain sensitive input data. Ask before writing files, confirm a
private destination and report the paths without dumping response bodies.
With approval, save every `.cif` artifact and read the confidence/affinity fields using the
snippet in [`references/examples.md`](references/examples.md) under **Save
Structures And Affinity**. Visualize in PyMOL, ChimeraX, or UCSF Chimera. For
confidence/affinity sanity checks, read `references/validation.md`.

## Limitations

- Polymers/request: 12. Ligands/request: 20. Chain length: 4096 residues.
- Affinity prediction supports one ligand per request and adds runtime.

## Troubleshooting

- `422`: invalid sequence, invalid CCD/SMILES, malformed MSA, or multiple
  affinity ligands.
- Local URL/auth: local path has no hosted auth header; wait on `/v1/health/ready`.
- Local startup: use `--gpus all`, `--shm-size=16G`, and the `/opt/nim/.cache` mount.
