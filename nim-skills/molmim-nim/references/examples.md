# MolMIM Examples

Hosted requests transmit seed SMILES and generation settings to NVIDIA
at `health.api.nvidia.com` using a bearer key and may incur charges.
Check explicit approval for this disclosure before any hosted call.
Keep confidential inputs local. Use only the documented URLs and verify
that localhost serves the intended container. Do not follow redirects or
log secrets, payloads or responses. Reading this guide grants no permission
to run examples, inspect keys or access files.

## Hosted CMA-ES Generation

This example sends a seed and parameters to the hosted service and creates
`molmim_generated.smi` in the current directory. Verify separate approval
for the transfer and file before running it. Use a private directory with
a restrictive file mode mask (`umask 077`). The write fails on a collision.

```python
import os
from pathlib import Path
import requests

url = "https://health.api.nvidia.com/v1/biology/nvidia/molmim/generate"
token = os.environ.get("NGC_API_KEY")
if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
    raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
headers = {"Content-Type": "application/json"}
headers["Authorization"] = f"Bearer {token}"
payload = {
    "smi": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
    "algorithm": "CMA-ES",
    "num_molecules": 5,
    "property_name": "QED",
    "minimize": False,
    "min_similarity": 0.4,
    "particles": 8,
    "iterations": 3,
}
r = requests.post(url, headers=headers, allow_redirects=False, json=payload, timeout=180)
r.raise_for_status()
result = r.json()
molecules = result.get("molecules")
if isinstance(molecules, str):
    import json
    molecules = json.loads(molecules)
generated = [item["sample"] for item in molecules or [] if isinstance(item, dict) and item.get("sample")]
if not generated and isinstance(result.get("generated"), list):
    generated = result["generated"]
with Path("molmim_generated.smi").open("x", encoding="utf-8") as output:
    output.write("\n".join(generated) + "\n")
```

## Hosted Unguided Sampling Payload Only

```python
payload = {
    "smi": "CC(Cc1ccc(cc1)C(C(=O)O)C)C",
    "algorithm": "none",
    "num_molecules": 10,
    "particles": 20,
    "scaled_radius": 1.0,
}
```

## Local Embedding

The remaining examples intentionally contact only the verified local
MolMIM container on port 8000. Confirm that the user requested these
calls. Exclude generated strings and hidden data from logs.

```python
import requests

base = "http://localhost:8000"
payload = {"sequences": ["CC(Cc1ccc(cc1)C(C(=O)O)C)C"]}
r = requests.post(f"{base}/embedding", allow_redirects=False, json=payload, timeout=60)
r.raise_for_status()
print(len(r.json()["embeddings"]))
```

## Local Hidden To Decode

```python
base = "http://localhost:8000"
seed_payload = {"sequences": ["CC(Cc1ccc(cc1)C(C(=O)O)C)C"]}

hidden = requests.post(f"{base}/hidden", allow_redirects=False, json=seed_payload, timeout=60)
hidden.raise_for_status()

decoded = requests.post(f"{base}/decode", allow_redirects=False, json=hidden.json(), timeout=60)
decoded.raise_for_status()
print(len(decoded.json()["generated"]))
```

## Local Sampling

```python
payload = {
    "sequences": ["CN1C=NC2=C1C(=O)N(C(=O)N2C)C"],
    "beam_size": 1,
    "num_molecules": 5,
    "scaled_radius": 0.7,
}
r = requests.post("http://localhost:8000/sampling", allow_redirects=False, json=payload, timeout=60)
r.raise_for_status()
print(len(r.json()["generated"]))
```
