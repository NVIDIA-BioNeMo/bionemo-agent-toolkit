# Vendored: google-deepmind/science-skills (Stage-1 target + hotspot tooling)

Two DeepMind skills are vendored to make pipeline **Stage 1** executable in this
repo: resolve a target structure from AFDB and read UniProt features for hotspots.

| | |
|---|---|
| **Source** | https://github.com/google-deepmind/science-skills |
| **Retrieved** | 2026-06-11 (raw from `main`) |
| **License** | Apache-2.0 (see `LICENSE` in this directory) |
| **Skills** | `alphafold_database_fetch_and_analyze/`, `uniprot_database/` |

## What each provides

- `alphafold_database_fetch_and_analyze/scripts/fetch_structure.py` — UniProt ID
  → AFDB model (mmCIF, pLDDT in B-factor) + PAE JSON + metadata, via the AFDB
  prediction API (`/api/prediction/<acc>`, which resolves the current model
  version — the legacy `…model_v4.cif` path is stale; models are now v6).
- `alphafold_database_fetch_and_analyze/scripts/analyze_plddt.py`,
  `analyze_pae.py` — confidence / domain-boundary analysis. Executable code unchanged;
  pure stdlib (`dependencies = []`), run with `python3` directly. SPDX annotations
  were added on 2026-11-23; their original Google copyright/license notices and
  executable statements are retained.
- `uniprot_database/scripts/uniprot_tools.py` provides single-result UniProtKB
  requests. The toolkit removed bulk operations, alternate databases, mapping,
  pagination, SPARQL and the unused streaming client on 2026-12-28.

## Modifications (Apache-2.0 §4: changes are stated in-file)

The upstream scripts depend on an internal `scienceskillscommon.http_client`
package installed via `uv` inline-script metadata. To run standalone here with
**no `uv` and no extra packages**, in `fetch_structure.py` and `uniprot_tools.py`:

- the `# /// script … ///` `uv` block and the
  `from science_skills…scienceskillscommon import http_client` import were removed;
- a small standard-library HTTP client implements the required requests.

Each modified file
carries a `# MODIFIED for bionemo-nim-skills` note. On 2026-11-23 all four scripts
received SPDX copyright/license annotations and an in-file modification notice.
`analyze_*.py` otherwise retain their original contents.

## Structural changes

The two libraries contain scoped README files in place of the original skill
manifests. Retain the user notification requirements and the restrictions on
external access when updating these helpers.

## Historical verification before the restrictions (2026-06-11)

- `fetch_structure.py P04637 -o …` and `P00533 -o …` → downloaded v6 cif + PAE.
- `uniprot_tools.py get P00533` → 321 features; hotspot candidates Asp837
  (Active site) + ATP-pocket Binding sites.
- AFDB numbering == UniProt numbering (AFDB res 837 = ASP837), so UniProt
  feature positions map onto the AFDB model directly; verify identity in the cif.
  Experimental PDBs (RCSB) still need SIFTS/alignment remapping.

## NVIDIA contribution attribution (2026-11-30)

The original Google license blocks are retained. `fetch_structure.py` and
`uniprot_tools.py` carry the NVIDIA Apache-2.0 contribution header directly below
those blocks for the documented standalone urllib changes. Preserve this ordering
and both authorship records when refreshing the vendor snapshot.
