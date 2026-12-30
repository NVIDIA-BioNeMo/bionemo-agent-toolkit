# OpenFold3 Examples

Follow the [approval and storage rules](../SKILL.md#instructions) for
the selected action. Check file access separately from network access.

## Hosted Protein Smoke Test

Use the [request example](../SKILL.md#request-pattern) in hosted mode
only after confirming the upload to NVIDIA with the user. The example
leaves the destination unset by default.

## Local Protein Smoke Test

Use the [request example](../SKILL.md#request-pattern) in local mode only
after confirming the payload and verifying the approved service on
loopback port 8000. Keep the hosted credential out of the local request.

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

For an existing result, follow the [file export example](../SKILL.md#save-and-interpret-output).
It requires separate authorization to create files and stops on a collision.
