# GenMol Examples

Hosted requests transmit SAFE inputs and generation settings to NVIDIA
at `health.api.nvidia.com` using a bearer key and may incur charges.
Check explicit approval for this disclosure before any hosted call.
Keep confidential inputs local. Use only the documented URLs and verify
that localhost serves the intended container. Do not follow redirects or
log secrets, payloads or responses. Reading this guide grants no permission
to run examples, inspect keys or access files.

The first three snippets build payloads or input strings locally. They
make no network calls. The final example writes results from an existing
response to disk.

## Hosted De Novo Generation Payload

```python
payload = {
    "smiles": "[*{20-30}]",
    "num_molecules": 30,
    "temperature": "1",
    "noise": "1",
    "step_size": 1,
    "scoring": "QED",
    "unique": False,
}
```

## Scaffold Decoration

```python
# GenMol input only. This helper returns a masked SAFE string.
import safe as sf

def scaffold_to_safe(smiles: str, frag_min: int, frag_max: int) -> str:
    try:
        safe_str = sf.encode(smiles)
    except sf.SAFEFragmentationError:
        safe_str = smiles
    return f"{safe_str}.[*{{{frag_min}-{frag_max}}}]"

safe_input = scaffold_to_safe("C1CC(=O)NC1", 10, 15)
```

## Lead Optimization Ranked By LogP

```python
# GenMol payload only. Encode and mask a string using the preceding sf import.
hit_smiles = "CC1=CC=C(C=C1)NC(=O)C"
safe_hit = sf.encode(hit_smiles)
safe_input = safe_hit.rsplit(".", 1)[0] + ".[*{5-12}]"

payload = {
    "smiles": safe_input,
    "num_molecules": 30,
    "temperature": "1",
    "noise": "1",
    "scoring": "LogP",
    "unique": True,
}
```

## Save Ranked Results

Confirm approval to create `generated_molecules.smi` in the selected
private working directory. The example refuses to overwrite an existing
file. Choose a new approved path if it exists.

```python
# GenMol export only. Write one new file from an existing result.
if result["status"] != "success":
    raise RuntimeError("GenMol request failed")

molecules = sorted(result["molecules"], key=lambda mol: mol["score"], reverse=True)
with open("generated_molecules.smi", "x", encoding="utf-8") as handle:
    handle.write("smiles\tscore\n")
    for molecule in molecules:
        handle.write(f"{molecule['smiles']}\t{molecule['score']:.4f}\n")
```
