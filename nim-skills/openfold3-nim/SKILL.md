---
name: openfold3-nim
description: >
  OpenFold3 NIM examples for separate tasks. Review Docker deployment,
  send a local or hosted API request, or export an existing result to files.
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

# OpenFold3 NIM

## Purpose

Use for specific OpenFold3 NIM requests about biomolecular structure
prediction. Skip this guide for general API or Docker questions.
The examples are executable. A hosted call uploads data to NVIDIA and
may incur charges. Local deployment authenticates to the NVIDIA registry
and starts a GPU container. Verify approval for the selected action first.

## Examples

Consult only the references needed for the requested task.

- `references/api.md`: exact endpoints, schemas, Docker flags, response fields.
- `references/science.md`: purpose, strengths, limitations, and model handoffs.
- `references/parameters.md`: molecule fields, MSAs, templates, samples, tuning.
- `references/validation.md`: artifact checks and scientific sanity checks.
- `references/examples.md`: compact hosted and local request patterns.

## Instructions

Start with guidance. The declared tools cover reading approved files,
writing requested artifacts and asking questions. The code examples require
a separately authorized runtime. A request for a plan, payload or script
does not authorize secret access, network calls, installation or deployment.

### Access by example

The permissions above describe possible runtime access. Use only what the
user approved for the selected action.

- Preparation can read selected local files. Exports write PDB or CIF
  files to the approved directory and may print scores.
- A live request contacts the selected server. Hosted mode sends the
  full payload to NVIDIA at `health.api.nvidia.com` with a bearer key
  from the environment. The service may charge for the request.
- Optional Docker setup uses a shell, authenticates to `nvcr.io` with
  an environment key, starts a container and mounts a writable cache.
  The readiness example only contacts the local health endpoint.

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

## Inputs

Use only the files and data supplied or approved for this task. The
single-protein example uses an in-memory sequence. The complex examples
in `references/examples.md` only modify a payload.

## Plan Local Files

Resolve the user's output directory before creating files. Put request payloads,
validation helpers, command examples and reports inside that directory. A helper
script needs the same writable scope as the deliverables it validates. Before
each Write, Edit or shell redirect, check its destination against the selected
output root; do not place a helper in the project or workspace parent.
In a sandbox with read-only inputs, use the assigned output directory or a fresh
child of the exact runtime-assigned `TMPDIR`. Shared `/tmp` and a parent of the
assigned output directory are not substitutes. If the assigned location cannot
be used, report the access blocker without probing another directory with writes.
For local request validation, use standard-library code without calling the API
or loading model dependencies. Preparation requests end with the validated
payload and commands; run inference only when requested and prerequisites exist.

## Choose Mode

Use the requested mode. If unclear, ask the user.

> Hosted NVIDIA API or local Docker NIM?

- Hosted URL: `https://health.api.nvidia.com/v1/biology/openfold/openfold3/predict`
- Local URL: `http://localhost:8000/biology/openfold/openfold3/predict`
- Local readiness: `http://localhost:8000/v1/health/ready`

Mode difference: the local prediction path has no `/v1/` prefix. Hosted requests use `Authorization: Bearer $NGC_API_KEY`. Supported local Docker
startup uses `NGC_API_KEY` (or `NVIDIA_API_KEY` via the preflight) for
registry login, entitlement checks, and first-run model downloads; pass it
into the container with `-e NGC_API_KEY`. Local inference requests use no
auth header after readiness, so bind the host port to loopback with
`-p 127.0.0.1:8000:8000`. Warm-cache key-free startup varies by image version
and should not be assumed.

## Auth And Environment

Use credentials already supplied in the environment or injected by a secret
manager. Do not load credential files, print keys, or enable shell tracing.
Confirm keys exist with shell tests.

Hosted needs `NGC_API_KEY` in the request header. Local startup needs
`NGC_API_KEY`, or `NVIDIA_API_KEY` as a fallback, plus `LOCAL_NIM_CACHE`.

## Local Docker

Use the official OpenFold3 NIM image and mount `LOCAL_NIM_CACHE` at
`/opt/nim/.cache`. Before executing setup, explain that registry authentication
sends the key to the NVIDIA registry at https://nvcr.io and first startup
downloads about 10–15 GB of model weights into the cache. Run deployment only
when requested; for a setup guide, provide the commands without running them.

When writing local setup commands, copy the preflight below exactly. Do not
replace it with a simple `: "${NGC_API_KEY:?Set NGC_API_KEY}"` check, do not
drop `NVIDIA_API_KEY`, and do not invent a default `LOCAL_NIM_CACHE`; those
lines are the repo's local NIM env contract. The default single-GPU launch
should show the literal `--gpus "device=0"`; choose a different device only
when the user asks.

Run the setup in a fresh Bash session, with explicit approval for registry
login, model downloads, GPU use and the writable cache mount.
Docker login reads the key from standard input and can retain credentials.
The container starts only after login succeeds.
Use a credential helper and short-lived secrets. Never paste
keys into commands or logs. Docker administrators can inspect the container
environment. Choose a dedicated, trusted cache directory with permissions
for the container user. Do not relax permissions on an existing directory.

The documented `:latest` tag can change. Supply the approved OpenFold3
image digest as 64 lowercase hexadecimal digits in `OPENFOLD3_IMAGE_SHA256`
from a trusted release record. Stop if it cannot be verified.

**Before running this block**, confirm authorization to send the key to
`nvcr.io`, download the image and run the container with the selected cache.

```bash
# OpenFold3 Docker setup only. Requires separate deployment approval.
set +x
set -e
[[ "${OPENFOLD3_IMAGE_SHA256:-}" =~ ^[a-f0-9]{64}$ ]] || exit 1

if [ -z "${NGC_API_KEY:-}" ] && [ -n "${NVIDIA_API_KEY:-}" ]; then
  NGC_API_KEY="$NVIDIA_API_KEY"
fi
: "${NGC_API_KEY:?Set NGC_API_KEY or NVIDIA_API_KEY}"
export NGC_API_KEY
: "${LOCAL_NIM_CACHE:?Set LOCAL_NIM_CACHE}"

[[ "$LOCAL_NIM_CACHE" = /* && "$LOCAL_NIM_CACHE" != / && ! -L "$LOCAL_NIM_CACHE" ]] || exit 1
mkdir -p -m 700 -- "$LOCAL_NIM_CACHE"

printf '%s\n' "$NGC_API_KEY" | \
  docker login nvcr.io --username '$oauthtoken' --password-stdin && \
docker run --rm --name openfold3 \
  --runtime=nvidia \
  --gpus "device=0" \
  --shm-size=16g \
  -e NGC_API_KEY \
  -v "${LOCAL_NIM_CACHE}:/opt/nim/.cache" \
  -p 127.0.0.1:8000:8000 \
  "nvcr.io/nim/openfold/openfold3@sha256:${OPENFOLD3_IMAGE_SHA256}"
```

Readiness check:

```bash
# OpenFold3 readiness only. Poll the approved local container without credentials.
until curl -sf --noproxy localhost --max-time 5 http://localhost:8000/v1/health/ready; do sleep 5; done
```

## Request Pattern

The example stops before credential access or transmission until a
destination is selected. After verifying approval for the exact payload
and destination, set `approved_mode` to `"local"` for a ready local service
or `"hosted"` for NVIDIA. A successful request returns JSON in memory.
Export requires a separate decision.

**Hosted upload.** Choosing hosted mode sends
the sequence and any included alignments, ligand data and identifiers to
NVIDIA at `health.api.nvidia.com`. Remove unnecessary confidential metadata.
Verify explicit approval for the exact endpoint and payload before use.
The mode flag does not establish permission.

```python
# OpenFold3 single-protein request only. Requires explicit transfer approval.
import os
import requests

approved_mode = None  # Set only after confirming the payload and destination.
if approved_mode not in ("local", "hosted"):
    raise SystemExit("No approved destination. Request cancelled.")
hosted = approved_mode == "hosted"
url = (
    "https://health.api.nvidia.com/v1/biology/openfold/openfold3/predict"
    if hosted
    else "http://localhost:8000/biology/openfold/openfold3/predict"
)
headers = {"Content-Type": "application/json"}
if hosted:
    token = os.environ.get("NGC_API_KEY")
    if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
        raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
    headers["Authorization"] = f"Bearer {token}"

seq = "MKTVRQERLKSIVR"
payload = {
    "inputs": [{
        "input_id": "prediction_1",
        "output_format": "pdb",
        "molecules": [{
            "type": "protein",
            "id": "A",
            "sequence": seq,
            "diffusion_samples": 1,
            "msa": {
                "main": {
                    "a3m": {
                        "alignment": f">query\n{seq}",
                        "format": "a3m"
                    }
                }
            }
        }]
    }]
}

response = requests.post(url, headers=headers, allow_redirects=False, json=payload, timeout=300)
if response.status_code != 200:
    raise RuntimeError(f"HTTP {response.status_code}. No result used.")
result = response.json()
```

Payload gotchas:

- Top level is `{"inputs": [...]}` and OpenFold3 accepts exactly one input.
- `molecules` can contain 1-32 objects with `type`: `protein`, `dna`, `rna`,
  or `ligand`.
- Protein/RNA MSAs are optional but, when supplied, `alignment` must start with
  a FASTA header such as `>query\nSEQUENCE`.
- Ligands use either `smiles` or `ccd_codes`, for example
  `{"type": "ligand", "id": "L", "ccd_codes": "ATP"}`.
- DNA/RNA entities use `sequence`, for example
  `{"type": "dna", "id": "B", "sequence": "ATCGATCG"}`.
- `diffusion_samples` is 1-5. `output_format` is `pdb` or `cif`.

## Save And Interpret Output

This export uses an existing `result["outputs"][0]["structures_with_scores"]`
from the authorized request. It writes `openfold3_structure_<index>.pdb` or
`.cif` files and prints scores. Confirm permission for the files and use the
selected private output directory as the working directory. Check the
response format and available storage before writing. If a file already
exists, stop and report any partial output. Set `export_approved` to
`True` only for the agreed output directory and files.

```python
# OpenFold3 export only. Write approved files from a previously obtained result.
export_approved = False
if not export_approved:
    raise SystemExit("No export approved. No files written.")
output = result["outputs"][0]
for i, sample in enumerate(output["structures_with_scores"], start=1):
    fmt = sample["format"]
    if fmt not in ("pdb", "cif"):
        raise ValueError("Unexpected output format")
    with open(f"openfold3_structure_{i}.{fmt}", "x", encoding="utf-8") as fh:
        fh.write(sample["structure"])
    print("confidence_score", sample.get("confidence_score"))
    print("complex_plddt_score", sample.get("complex_plddt_score"))
    print("ptm_score", sample.get("ptm_score"))
    print("iptm_score", sample.get("iptm_score"))
    print("complex_pde_score", sample.get("complex_pde_score"))
```

Higher `confidence_score`, `complex_plddt_score`, `ptm_score`, and `iptm_score`
are generally better; lower `complex_pde_score` is generally better. Treat toy
or very short sequences as API smoke tests, not meaningful structural biology.
For why and when OpenFold3 is scientifically appropriate, read
`references/science.md`.

## Common Limits

- Inputs per request: 1.
- Molecules per input: 1-32.
- Diffusion samples: 1-5.
- TensorRT path supports shorter sequences; PyTorch path can support longer
  sequences, but long inputs need much more GPU memory.
- Sequences over roughly 1800 residues require at least 80 GB GPU memory.
- Local NIM is single-GPU only; choose the target device in the Docker flag.

## Troubleshooting

- `401`: missing, expired, or unauthorized NGC API key.
- `422`: invalid molecule type, invalid sequence characters, bad MSA shape, or
  `diffusion_samples` outside 1-5.
- MSA errors: ensure the alignment starts with `>query\n`.
- Local `404`: remove `/v1/` from the prediction URL.
- Local startup stalls: first run may be downloading 10-15 GB of model weights
  into `LOCAL_NIM_CACHE`.
- Memory errors: shorten the sequence, reduce samples, or use a larger GPU.
