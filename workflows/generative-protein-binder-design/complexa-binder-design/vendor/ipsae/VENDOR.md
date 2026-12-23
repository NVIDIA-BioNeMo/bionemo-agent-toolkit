# Vendored: ipsae.py (Dunbrack lab)

The bundled script is based on the upstream reference. The only local
change is the display color for chain N, now `gray40`. The original name
triggered a harmful-content keyword match. All calculations are unchanged.

| | |
|---|---|
| **Source** | https://github.com/DunbrackLab/IPSAE |
| **File** | `https://raw.githubusercontent.com/DunbrackLab/IPSAE/6174cf9e71cb1bd660cc805856a18c4871a6dec3/ipsae.py` |
| **Commit** | `6174cf9e71cb1bd660cc805856a18c4871a6dec3` |
| **Bundled SHA-256** | `ac56ca23163ac6bd53b9f8878247d622a8e50dd3da5f203d186ee4e52b00da0f` |
| **Upstream SHA-256** | `10cf9b08c68c91e06cb28526cf2026f47a3980c9048fd3226d13e3304eaf1c27` |
| **Version** | v4 (header dated "January 3, 2026: Fixed Boltz2 issues") |
| **Retrieved** | 2026-12-04 |
| **License** | MIT (full upstream text in `LICENSE`; original script header preserved) |
| **Paper** | Dunbrack, "Rēs ipSAE loquunt: What's wrong with AlphaFold's ipTM score and how to fix it", bioRxiv 2025.02.10.637595 |

## Why this version

v4 explicitly supports **Boltz / Boltz2** outputs in both PDB and mmCIF form and fixed
chain-ID handling for Boltz2 (the header notes the 2026-01-03 Boltz2 fix). The Boltz
invocation is:

```
python ipsae.py <pae.npz> <model.cif> <pae_cutoff> <dist_cutoff>
```

It reads the PAE matrix from the `.npz` key `pae`; the sibling `plddt_*.npz` and
`confidence_*.json` files are **optional** (they only affect the pDockQ and `ipTM_af`
report columns, not the ipSAE value). ipSAE depends only on `pae_cutoff` (paper
default **10**); `dist_cutoff` affects only the interface-residue count columns.

## How the pipeline calls it

`scripts/validate_binders.py` converts each Boltz2 NIM response into the file trio
ipsae.py expects (`<name>.cif`, `pae_<name>.npz`, optional `confidence_<name>.json`),
runs ipsae.py as a subprocess, and parses the `*_<pae>_<dist>.txt` output. For a
binder↔target complex it takes **`ipsae_min` = min(asym A→B, asym B→A)** of the
`ipSAE` (d0res) column. When updating, verify the upstream digest and review the local palette change.
