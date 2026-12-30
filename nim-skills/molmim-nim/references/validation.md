# MolMIM Validation Guide

These records can contain sensitive inputs and results. Save only requested
files after confirming the private output directory and retention policy.
Create new files with owner-only access. Omit credentials and headers,
redact sensitive content before sharing and keep raw data out of logs.

## Request Checks

- `smi` or `sequences` contains valid SMILES.
- `algorithm` is `"CMA-ES"` or `"none"`.
- `property_name` is `"QED"` or `"plogP"`.
- `num_molecules`, `iterations`, `particles`, `min_similarity`, and
  `scaled_radius` are within documented ranges.
- Hosted requests use Bearer auth.
- Local requests do not include auth headers.
- Local Docker mounts `LOCAL_NIM_CACHE` to `/home/nvs/.cache/nim`.

## Response Checks

For `/generate`:

- Hosted responses may use `molecules`, a JSON-encoded list of `{sample, score}`
  objects; local responses may use `generated`. Extract SMILES from both shapes.
- Each generated SMILES parses with RDKit when available.
- Generated list is unique or duplicates are reported.
- For seed-constrained generation, compute similarity to the seed if RDKit is
  available.
- If both files are authorized, save `molmim_response.json` and
  `molmim_generated.smi` in the selected directory.

For `/embedding`:

- `embeddings` exists.
- Embeddings are numeric arrays with finite values.
- Number of embeddings matches number of input `sequences`.

For `/hidden`:

- `hiddens` and `mask` exist.
- Numeric hidden values are finite.
- The mask shape is compatible with the hidden representation.

For `/decode`:

- `generated` exists.
- Decoded SMILES parse with RDKit when available.

## Suggested Live Validation

This portable skill collection does not include live hosted/local validation harnesses. Apply the checks above to authorized results and keep only the requested artifacts.

## Scientific Caveats

Passing API validation is not medicinal-chemistry validation. For prioritized
lead lists, add RDKit property checks, diversity/novelty checks, PAINS or alert
filters, seed-similarity checks, and downstream docking/affinity assessment.
