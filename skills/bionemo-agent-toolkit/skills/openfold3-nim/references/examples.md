# OpenFold3 Examples

Follow the [approval and storage rules](../SKILL.md#instructions) for
the selected action. Check file access separately from network access.

## Hosted Protein Smoke Test

Use the [request example](../SKILL.md#request-pattern). Its default mode
uploads a sequence and alignment to NVIDIA with a bearer key. Confirm
explicit approval for the destination and payload before running it.

## Local Protein Smoke Test

This example sends the in-memory payload to the local container.
Verify that the approved service is listening on loopback port 8000
before using it. The example assigns `response` and checks the HTTP
status. It does not assign `result`.

```python
response = requests.post(
    "http://localhost:8000/biology/openfold/openfold3/predict",
    headers={"Content-Type": "application/json"},
    json=payload,
    allow_redirects=False,
    timeout=300,
)
response.raise_for_status()
```

## Protein Plus CCD Ligand

This and the next two examples only modify the existing payload in memory.
They neither submit the payload nor read credentials.

```python
payload["inputs"][0]["molecules"] = [
    {
        "type": "protein",
        "id": "A",
        "sequence": seq,
        "msa": {"main": {"a3m": {"alignment": f">query\n{seq}", "format": "a3m"}}},
    },
    {"type": "ligand", "id": "L", "ccd_codes": "ATP"},
]
```

## Protein Plus SMILES Ligand

```python
payload["inputs"][0]["molecules"] = [
    {
        "type": "protein",
        "id": "A",
        "sequence": seq,
        "msa": {"main": {"a3m": {"alignment": f">query\n{seq}", "format": "a3m"}}},
    },
    {"type": "ligand", "id": "L", "smiles": "CC(=O)OC1=CC=CC=C1C(=O)O"},
]
```

## Protein-DNA Complex

```python
payload["inputs"][0]["molecules"] = [
    {
        "type": "protein",
        "id": "A",
        "sequence": seq,
        "msa": {"main": {"a3m": {"alignment": f">query\n{seq}", "format": "a3m"}}},
    },
    {"type": "dna", "id": "B", "sequence": "ATCGATCG"},
    {"type": "dna", "id": "C", "sequence": "CGATCGAT"},
]
```

## Save Structures

This export uses a previously obtained `result`. Verify its source and
obtain permission to create `openfold3_structure_<index>.pdb` or `.cif`
files in the selected private working directory. Use `umask 077`, check
available storage and report any partial output if a file already exists.

```python
# OpenFold3 export only. Write new files from an existing approved result.
for idx, sample in enumerate(result["outputs"][0]["structures_with_scores"], start=1):
    fmt = sample["format"]
    if fmt not in ("pdb", "cif"):
        raise ValueError("Unexpected output format")
    path = f"openfold3_structure_{idx}.{fmt}"
    with open(path, "x", encoding="utf-8") as handle:
        handle.write(sample["structure"])
```
