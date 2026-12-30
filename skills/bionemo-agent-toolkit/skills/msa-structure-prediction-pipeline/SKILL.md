---
name: msa-structure-prediction-pipeline
description: >
  MSA structure prediction pipeline reference. Each example shows one step with
  its own data access requirements.
license: Apache-2.0 AND CC-BY-4.0
allowed-tools: Read, Write, AskUserQuestion
permissions:
  - file_read
  - file_write
  - env
  - network
---

# MSA Structure Prediction Pipeline

## Purpose

Use this guide for explicit requests involving the handoff between
MSA-Search and OpenFold3. For a single service use its own guide.
The diagram shows how the stages relate. The live examples share
variables and each sends a request to just the named service. The
short payload examples only assign values in memory.

```
Step 1: MSA-Search  →  Step 2: OpenFold3
(Search homologs)       (Predict structure with MSA)
```

---

## Overview

Why chain these NIMs?
- **MSA-Search** finds evolutionary homologs in UniRef30 and ColabFold databases using GPU-accelerated MMSeqs2. The resulting alignment provides crucial evolutionary information.
- **OpenFold3** uses the MSA to improve structure prediction accuracy — especially for sequences where no close homolog exists in PDB.
- Running MSA-Search first means OpenFold3 gets the full evolutionary context rather than a single-sequence prediction.

---

## Instructions

### Access by example

The permissions describe potential access by an authorized runtime.
They do not grant approval. The declared tools cover questions and
approved file access. Execution with network or environment access
requires separate authorization.

- For planning or review, read only the supplied inputs. The minimal
  A3M and paired payload snippets only construct in-memory values.
  They require no authentication, network or filesystem access.
- Each live example makes an HTTP request and writes local files.
  Hosted execution uses a bearer key from `NGC_API_KEY` in the runtime
  environment. The second example uses the headers and alignment
  already in memory. A saved alignment can contain identifying data.

### Approval before execution

Default to a plan. The examples do not prompt. Before any live call,
verify explicit consent for the exact data, endpoint, cost and files.
Check that the approval covers the selected stage. Stop if any part is
unclear. The illustrative `HOSTED = True` value grants no permission.
For confidential data, keep execution on an approved local service.

Verify the local container or use only the named NVIDIA HTTPS endpoint
with TLS verification. Reject redirects. Inject keys from a secret store.
Never log headers, raw sequences, alignments or responses.

Use a private, approved working directory with `umask 077`. The examples
create new files only. Stop on a collision or failure and identify any
partial output. Do not silently retry or switch to another service.

## Inputs

Hosted calls send protein sequences, retrieved alignments and the bearer
credential to NVIDIA endpoints. Use local NIM containers for confidential data.
For offline validation or a handoff plan, inspect only the supplied inputs,
prepare requests and report blockers without reading keys or making calls.
Validate the sequence before either stage and preserve its chain identity in
the A3M and folding payload. Delegate service-specific schemas to the companion
skills while keeping the complete handoff in this workflow.

Confirm with the user:
1. **Query sequence**: amino acid sequence to predict
2. **MSA depth**: how many sequences to retrieve (default 500; more = slower but more context)
3. **API mode**: hosted or local Docker?

Local MSA-Search requires 1.4 TB of database storage. A storage
constraint does not authorize a hosted transfer.

For local Docker, do not assume MSA-Search and OpenFold3 are both on
`localhost:8000` concurrently. Run one container at a time and hand off the A3M
file, or start each NIM on a distinct host port and set the URLs explicitly.

---

## Examples

### Step 1: Search for MSA with MSA-Search

This example submits only an MSA-Search request and creates
`query_msa.a3m`. Confirm authorization for both actions. Hosted mode sends
the query sequence to NVIDIA at `health.api.nvidia.com` with a bearer key.
Local mode sends it to the selected local service without that key.

```python
# Live MSA-Search example. Requires approval for the transfer and A3M file.
import requests, json, os
from pathlib import Path

HOSTED = True

query_sequence = "<YOUR_PROTEIN_SEQUENCE>"

if HOSTED:
    msa_url = "https://health.api.nvidia.com/v1/biology/colabfold/msa-search/predict"
    token = os.environ.get("NGC_API_KEY")
    if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
        raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
    headers = {"Content-Type": "application/json"}
    headers["Authorization"] = f"Bearer {token}"
else:
    msa_url = "http://localhost:8000/biology/colabfold/msa-search/predict"
    headers = {"Content-Type": "application/json"}

payload = {
    "sequence": query_sequence,
    "databases": ["Uniref30_2302", "colabfold_envdb_202108"],
    "e_value": 0.0001,
    "output_alignment_formats": ["a3m"],
}

r = requests.post(msa_url, headers=headers, allow_redirects=False, json=payload, timeout=300)
r.raise_for_status()
msa_result = r.json()

# Extract the A3M alignment
a3m_alignment = msa_result["alignments"]["Uniref30_2302"]["a3m"]["alignment"]

# Save for reference
with open("query_msa.a3m", "x", encoding="utf-8") as f:
    f.write(a3m_alignment)

# Count sequences in alignment
n_seqs = a3m_alignment.count(">")
print(f"Step 1 complete: found {n_seqs} homologous sequences")
print(f"MSA saved to query_msa.a3m")
```

---

### Step 2: Predict structure with OpenFold3

This example assumes an existing alignment. It makes a separate OpenFold3
request, prints scores and writes `predicted_structure_<index>.pdb` or
`.cif` files. Verify permission for those files and for forwarding the
sequence and alignment to the approved local service or to NVIDIA at
`health.api.nvidia.com` with the bearer key. Approval for the first call
alone does not cover this transfer.

```python
# Live OpenFold3 example. Requires separate approval for transmission and files.
if HOSTED:
    of3_url = "https://health.api.nvidia.com/v1/biology/openfold/openfold3/predict"
else:
    of3_url = "http://localhost:8000/biology/openfold/openfold3/predict"

# Build the OpenFold3 MSA structure from the retrieved alignment
msa_data = {
    "uniref30": {
        "a3m": {
            "alignment": a3m_alignment,
            "format": "a3m"
        }
    }
}

# Optionally also include colabfold_envdb alignment if requested
# env_alignment = msa_result["alignments"]["colabfold_envdb"]["a3m"]["alignment"]
# msa_data["colabfold_env"] = {"a3m": {"alignment": env_alignment, "format": "a3m"}}

payload = {
    "inputs": [{
        "input_id": "prediction_with_msa",
        "output_format": "pdb",
        "molecules": [
            {
                "type": "protein",
                "sequence": query_sequence,
                "diffusion_samples": 1,
                "msa": msa_data
            }
        ]
    }]
}

r = requests.post(of3_url, headers=headers, allow_redirects=False, json=payload, timeout=300)
r.raise_for_status()
result = r.json()

output = result["outputs"][0]
for i, sample in enumerate(output["structures_with_scores"]):
    fmt = sample["format"]
    if fmt not in ("pdb", "cif"):
        raise ValueError("Unexpected output format")
    filename = f"predicted_structure_{i+1}.{fmt}"
    with open(filename, "x", encoding="utf-8") as f:
        f.write(sample["structure"])
    print(f"\nStep 2 complete: {filename} saved")
    print(f"  Confidence:  {sample['confidence_score']:.4f}")
    print(f"  pLDDT:       {sample['complex_plddt_score']:.4f}")
    print(f"  pTM:         {sample['ptm_score']:.4f}")
```

---

## Comparing single-sequence vs MSA-informed prediction

This snippet only creates an in-memory example. Comparing results from
two live requests requires approval for both transfers and their cost.

```python
# Offline A3M example. No request or file write.
# Minimal MSA (single sequence — same as no MSA context):
minimal_msa = {
    "main": {
        "a3m": {
            "alignment": f">query\n{query_sequence}",
            "format": "a3m"
        }
    }
}
```

A larger, higher-quality MSA typically yields higher pLDDT and lower pDE, especially for proteins with many known homologs.

---

## For protein complexes

Use the `/paired/predict` endpoint of MSA-Search to get paired alignments for multi-chain complexes, then pass each chain's alignment into the corresponding molecule's `msa` field and `paired_msa` fields:

```python
# Offline paired payload example. Sets a URL and data only.
# Paired MSA search endpoint for complexes:
msa_paired_url = "https://health.api.nvidia.com/v1/biology/colabfold/msa-search/paired/predict"
paired_payload = {
    "sequences": [chain_A_sequence, chain_B_sequence],
    "e_value": 0.0001,
}
```

---

## Quick reference — skill dependencies

| Step | Skill | Key endpoint |
|---|---|---|
| MSA search | `msa-search-nim` | `/biology/colabfold/msa-search/predict` |
| Structure prediction | `openfold3-nim` | `/biology/openfold/openfold3/predict` |
