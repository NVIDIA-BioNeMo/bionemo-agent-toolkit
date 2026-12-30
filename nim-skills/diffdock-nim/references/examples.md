# DiffDock Examples

Hosted requests transmit receptor records and ligand data to NVIDIA
at `health.api.nvidia.com` using a bearer key and may incur charges.
Check explicit approval for this disclosure before any hosted call.
Keep confidential inputs local. Use only the documented URLs and verify
that localhost serves the intended container. Do not follow redirects or
log secrets, payloads or responses. Reading this guide grants no permission
to run examples, inspect keys or access files.

The request examples read `protein.pdb` in the current directory.
Confirm the exact file before access. File approval alone does not authorize
the hosted upload.

## Hosted SMILES Request

```python
import os
from pathlib import Path

import requests

protein = "\n".join(
    line for line in Path("protein.pdb").read_text().splitlines()
    if line.startswith("ATOM")
)
if not protein:
    raise ValueError("protein.pdb did not contain ATOM records")

payload = {
    "protein": protein,
    "ligand": "CC(=O)OC1=CC=CC=C1C(=O)O",
    "ligand_file_type": "txt",
    "num_poses": 10,
    "time_divisions": 20,
    "steps": 18,
    "save_trajectory": False,
}
token = os.environ.get("NGC_API_KEY")
if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
    raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
headers = {"Content-Type": "application/json"}
headers["Authorization"] = f"Bearer {token}"
r = requests.post(
    "https://health.api.nvidia.com/v1/biology/mit/diffdock",
    headers=headers,
    allow_redirects=False,
    json=payload,
    timeout=300,
)
r.raise_for_status()
result = r.json()
```

## Local SMILES Request

```python
import requests
from pathlib import Path

protein = "\n".join(
    line for line in Path("protein.pdb").read_text().splitlines()
    if line.startswith("ATOM")
)
payload = {
    "protein": protein,
    "ligand": "c1ccccc1",
    "ligand_file_type": "txt",
    "num_poses": 10,
}
r = requests.post(
    "http://localhost:8000/molecular-docking/diffdock/generate",
    headers={"Content-Type": "application/json"},
    json=payload,
    allow_redirects=False,
    timeout=300,
)
r.raise_for_status()
result = r.json()
```

## Save Ranked Poses

This export uses an existing `result` from an authorized request. It
creates `diffdock_poses/pose_<rank>_conf_<score>.sdf` files and prints scores
and paths. Confirm the output location first. Start in the approved private
directory and stop if the folder already exists.

```python
# DiffDock export only. Write approved SDF files from an existing result.
from pathlib import Path

poses = result["ligand_positions"]
scores = result["position_confidence"]
if len(poses) != len(scores):
    raise ValueError("ligand_positions and position_confidence length mismatch")

out_dir = Path("diffdock_poses")
out_dir.mkdir(mode=0o700, exist_ok=False)
for rank, (pose_sdf, score) in enumerate(zip(poses, scores), start=1):
    path = out_dir / f"pose_{rank:02d}_conf_{float(score):.3f}.sdf"
    with path.open("x", encoding="utf-8") as output:
        output.write(pose_sdf)
    print(f"rank={rank} confidence={float(score):.4f} path={path}")
```

## Hosted SDF Payload

This example only builds a payload from the existing `protein` and an
approved local `ligand.sdf`. It sends no request.

```python
payload = {
    "protein": protein,
    "ligand": Path("ligand.sdf").read_text(),
    "ligand_file_type": "sdf",
    "num_poses": 20,
    "save_trajectory": False,
}
```
