# Boltz2 Examples

Use these examples only for explicit Boltz2 NIM payload or output requests.
A general Docker question or a molecule name alone is outside their scope.
The payloads below are drafts. Keep credentials out of them. Confirm the
destination and input with the user before sending any data.

## Hosted Protein Structure

```python
payload = {
    "polymers": [{
        "id": "A",
        "molecule_type": "protein",
        "sequence": sequence,
    }],
    "recycling_steps": 3,
    "sampling_steps": 50,
    "diffusion_samples": 1,
    "step_scale": 1.638,
    "output_format": "mmcif",
}
```

## Protein-Ligand Affinity

```python
payload = {
    "polymers": [{
        "id": "A",
        "molecule_type": "protein",
        "sequence": protein_sequence,
    }],
    "ligands": [{
        "id": "L1",
        "smiles": ligand_smiles,
        "predict_affinity": True,
    }],
    "sampling_steps_affinity": 200,
    "diffusion_samples_affinity": 5,
    "output_format": "mmcif",
}
```

## Protein Plus DNA With A3M

```python
payload = {
    "polymers": [
        {
            "id": "A",
            "molecule_type": "protein",
            "sequence": protein_sequence,
            "msa": {
                "msa_search": {
                    "a3m": {
                        "alignment": f">query\n{protein_sequence}",
                        "format": "a3m",
                        "rank": 0,
                    }
                }
            },
        },
        {
            "id": "B",
            "molecule_type": "dna",
            "sequence": dna_sequence,
        },
    ],
    "output_format": "mmcif",
}
```

## Save Structures And Affinity

Review an existing response in memory. Match `confidence_scores` to structures
by sample number. For requested `affinities`, look up the ligand ID and report
only the requested fields (`affinity_pic50`, `affinity_pred_value` or
`affinity_probability_binary`). Keep sensitive values out of logs.

Export files only with explicit approval.

1. Confirm a dedicated private directory with the user. Never default to the
   working directory or follow symlinks.
2. Before writing, check that the file count matches the request and the total
   UTF-8 size fits the destination's quota and available space. Stop if either
   check fails.
3. Save only the requested `structure` text from `structures`. Generate names
   from the sample number, such as `boltz2_structure_1.cif`. Never use a path
   supplied by the response.
4. Create each file exclusively (`os.O_CREAT | os.O_EXCL`, mode `0o600` on
   POSIX). Stop on a collision. Keep existing files untouched.
