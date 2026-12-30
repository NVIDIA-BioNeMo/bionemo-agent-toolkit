---
name: protein-binder-design
description: >
  Use for one part of a protein binder workflow. Each example covers a local
  utility, file operation or NIM readiness check in isolation.
license: Apache-2.0
compatibility: "numpy>=1.24; requests>=2.28"
allowed-tools: Read, Write, WebFetch, AskUserQuestion
permissions:
  - file_read
  - file_write
  - network  # approved endpoints and local checks
  - shell    # local setup and checks
---

# Protein Binder Design (workflow)

## Instructions

Use only for an explicit protein binder workflow request. Handle general
container questions and individual service requests separately. The local
utilities are independent. They do not submit a campaign or contact a service.

**File access.** Ask before opening user files. Keep local records in a
private, user-approved workspace. Keep installed skill files read-only.
The manifest helper updates the run’s JSON record in place.
For a new run, use a fresh directory. For a resume, verify the record and
existing files first. Treat stored paths as untrusted data. Use a new CSV name
for each export and confirm the available space. Never store credentials.

## Access and approval

Only run shell commands after the user approves local execution.
Planning does not authorize a registry login, downloads, container changes
or network requests. Confirm the destination before sending user data.
The bundled analysis helpers need no credentials. Leave registry login to
the operator in their own shell. Never request the key in chat.

This guide documents coordination between individual NIM skills. It describes
handoff contracts, filtering, validation and local records. The separate NIM
skills own their network clients. Review the access rules of each service
before sharing any data.

Even a plan-only deliverable needs two explicit fields: a pre-launch mapping of
target/epitope author chain and residue IDs to sequence indices, and a future
refold-versus-designed-backbone self-consistency measure. Keep that measure
separate from ProteinMPNN sequence scores and interface confidence. Unknown
mappings block launch; unexecuted scores remain pending in the proposed manifest.

## Composed skills

| Step | Skill | Owns |
|---|---|---|
| Backbones | `rfdiffusion-nim` | binder backbone PDBs (contigs + hotspots) |
| Sequences | `proteinmpnn-nim` | sequences for each backbone |
| Co-fold / score | `boltz2-nim` or `openfold3-nim` | binder–target complex + confidence / ipTM |
| MSA (optional) | `msa-search-nim` | target A3M for higher-quality folding |

The atomic NIM skills are recommended companions (one per NIM, from the BioNeMo
NIM skill set). They are **not required**: `references/pipeline.md` carries the
concrete request shape for every NIM call, so an agent with NIM access can follow
this skill standalone. For endpoints/auth see **Configuration** below.

## Pipeline

1. **Target prep** — get the target PDB + epitope; map epitope/hotspot author
   residue numbers to RFdiffusion `hotspot_res` strings; optionally build a
   target MSA with `msa-search-nim`.
2. **Backbones** (`rfdiffusion-nim`) — binder contig + `hotspot_res`; N backbones.
3. **Sequences** (`proteinmpnn-nim`) — k sequences per backbone; drop the
   native/WT row from `mfasta`.
4. **Co-fold + score** (`boltz2-nim` / `openfold3-nim`) — co-fold binder+target;
   collect interface confidence (ipTM) and binder pLDDT.
5. **Self-consistency** — CA-RMSD between the RFdiffusion backbone and the
   predicted binder (`scripts/metrics.py`).
6. **Filter + rank** — apply thresholds; rank survivors; write manifest + CSV.

Full handoff contracts, branching, and the cost funnel: `references/pipeline.md`.

## Handoff contracts (the fragile glue)

For a preparation-only plan, retain these contracts in the proposed manifest
even when no NIM runs: source-chain and author-residue-to-sequence-index mapping,
backbone-to-designed-sequence lineage, and a future refold-versus-parent-backbone
self-consistency RMSD separate from sequence scores and interface confidence.
Mark every unexecuted score as pending rather than filling it with a default.

- RFdiffusion `output_pdb` → ProteinMPNN `input_pdb` (inline PDB text).
- ProteinMPNN `mfasta` → Boltz2 binder polymer `sequence` (exclude the
  native/WT row; pair scores only with designed rows).
- Epitope author residue numbers → 1-based sequence indices: remap with
  `scripts/pdb_utils.py:remap_to_seq_index`. RFdiffusion `hotspot_res` uses
  chain+author strings like `"A50"`; Boltz2 pocket/contacts use 1-based indices.
- Boltz2 complex `.cif` → binder chain → self-consistency RMSD vs the backbone.

## Run manifest (reproducibility backbone)

Every campaign writes `manifest.json` (+ `candidates.csv`) under a run dir via
`scripts/manifest.py`. It records lineage, params, scores, artifacts, filter
status, and controls — enabling ranking, resumability, validation, and the
final report. Schema and usage: `references/manifest.md`.

## Filters (defaults)

- ipTM ≥ 0.8, binder pLDDT ≥ 80, self-consistency RMSD ≤ 2.0 Å.
- Override per campaign and record overrides in the manifest `filters`.

## Validation

Always run controls and report a **success rate**, not just top scores.
Negative controls via `scripts/controls.py` (scrambled sequences); positive
controls = published binders re-scored through the same pipeline. Benchmark
targets live in `assets/targets.json` (`scripts/registry.py`). Methodology and
metric definitions: `references/validation.md`.

## Human-in-the-loop + cost

- Confirm target, epitope/hotspots, binder length range, and hosted-vs-local
  with the user before generating backbones (AskUserQuestion).
- Co-folding is the expensive stage: co-fold a capped shortlist, review, then
  expand. State hosted vs local once and reuse it across all NIM calls.

## Responsible use

De novo binder design is dual-use. Decline requests aimed at enhancing pathogen
fitness, toxin potency, or bioweapon function; keep designs to legitimate
research and therapeutic intent.

## Configuration (NIM access)

A plan requires no service access. Before any request, verify the data,
trusted origin, credential scope, output location and cost with the user.
Obtain separate approval for public data retrieval and for each service.
Use the individual service's documented hosted HTTPS origin and its own
authentication contract. Never forward a credential across a redirect or
to a local service. Keep secrets out of command arguments, files and logs.

For operator-managed local services, review the
[local deployment checklist](references/local-nim-setup.md). Keep
unauthenticated listeners on loopback. Changing service or mode requires fresh approval.

See the [handoff examples](references/pipeline.md) for the individual steps.

## Examples

For a read-only review, use the approved local records and skip service
checks. For an export, confirm the exact destination and request a new
filename on any conflict. The [readiness examples](references/local-nim-setup.md#readiness-checks)
contact only the three indicated loopback ports.

## Scripts

- `scripts/manifest.py` — campaign manifest (create / load / score / filter / rank / CSV).
- `scripts/pdb_utils.py` — PDB parse, chain extract, sequence, residue remap, CA coords.
- `scripts/metrics.py` — Kabsch CA-RMSD for self-consistency.
- `scripts/controls.py` — scrambled negative controls.
- `scripts/registry.py` + `assets/targets.json` — **example** benchmark target
  registry (illustrative epitopes — verify against the cited structure before a
  real campaign). Replace with your own targets.
