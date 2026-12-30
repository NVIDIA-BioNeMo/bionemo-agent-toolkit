# OpenFold2 Validation Guide

These records can contain sensitive inputs and results. Save only requested
files after confirming the private output directory and retention policy.
Create new files with owner-only access. Omit credentials and headers,
redact sensitive content before sharing and keep raw data out of logs.

## Request Checks

- `sequence` contains only valid amino-acid symbols.
- `input_id` is stable and file-name safe.
- `selected_models` contains integers from 1 to 5.
- A3M alignments start with `>` and include the query sequence.
- mmCIF templates start with `data_` and contain `_atom_site` records.
- Local requests do not include `Authorization`.

## Response Checks

For approved exports, confirm which of these files to retain in the
selected private directory. Keep the response separate from a shared report.

- `openfold2_request.json`
- `openfold2_response.json`
- Every PDB/mmCIF structure artifact found in the response.

Scientific checks:

- Structure artifact is parseable as PDB or mmCIF.
- Residue count approximately matches the input sequence length.
- Backbone atoms are present for most modeled residues.
- Any confidence/ranking fields are finite and recorded.
- Predictions from multiple selected models are compared, not silently mixed.

## Toy Input Caveat

Short sequences and single-sequence MSAs are valid smoke tests. They are not
evidence that a predicted fold is useful. For meaningful validation, use a
sequence with a realistic domain boundary, a non-trivial MSA, and relevant
templates only when justified.

## Suggested Live Validation

This portable skill collection does not include live hosted/local validation harnesses. Apply the checks above to authorized results and keep only the requested artifacts.

If local validation is unavailable, record the missing dependency by name.
Never print values, environment dumps or private paths. Possible blockers
include Docker,
NVIDIA Container Toolkit, supported GPU, `NGC_API_KEY`/`NVIDIA_API_KEY`, or
`LOCAL_NIM_CACHE`.
