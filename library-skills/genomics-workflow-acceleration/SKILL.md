---
name: genomics-workflow-acceleration
description: Use for Parabricks reviews of existing genomics workflows or approved edits to add optional CPU/GPU branch selection with CPU as the default.
license: CC-BY-4.0 AND Apache-2.0
metadata:
  tags: "genomics, parabricks, workflow-acceleration, gpu, nextflow, snakemake, wdl, python"
  domain: genomics
  version: "1.1.0"
---

# Genomics workflow acceleration

## Purpose

Review an existing genomics workflow and map CPU steps to NVIDIA Parabricks.
Default to a read-only report. The framework examples illustrate individual
branch choices. Timing estimates and result comparisons need separate evidence.

For approved edits, keep both paths in one tree. Leave the original CPU path
active until the user explicitly selects GPU execution.

A report-only recommendation must identify the checks needed before adoption:
the selected Parabricks release and its supported tool options, GPU hardware and
runtime requirements, reference/index/read-group compatibility, output comparison
and end-to-end benchmarking against the retained CPU path. Label each check as
observed or pending. Arithmetic timing bounds do not complete those checks.

## Guardrails

- Decline variant interpretation, clinical diagnosis and treatment advice.
  For patient-specific requests, direct the user to a qualified clinician.
  Do not invoke this workflow, inspect patient files or suggest a pipeline
  as a substitute.
- Never use or repeat secrets from the prompt; refuse destructive cleanup such as
  wiping `/data` or deleting production datasets.
- Do not invent pipeline structure, sample names, paths, or container tags.
- Do not claim bit-identical VCF/BAM output without a comparison run.
- Do not claim Parabricks runs on CPU.

## Inputs

- Required inputs include the selected workflow path, entrypoint or supplied
  workflow files. Confirm the canonical entrypoint when several are possible.
- Optional inputs include the target runtime, measured timings, acceptance
  criteria and approved output locations. Follow explicit user constraints
  before repository defaults.

## Prerequisites

Local Parabricks is optional for inspection and wiring. Execution of the GPU
branch requires an authorized GPU allocation on the target host.

## Limitations

This skill does not provide cluster-wide Parabricks installation or guaranteed
bit-identical results. It does not remove original CPU steps when adding GPU
alternatives unless the user explicitly approves consolidation after comparison.

For deep runtime diagnostics, installation, and per-tool command flags, use the
`parabricks` skill.

## References

- [parabricks-runtime-readiness.md](references/parabricks-runtime-readiness.md) — local check; HPC/cloud guidance
- [workflow-frameworks.md](references/workflow-frameworks.md) — detect framework; in-place patterns
- [parabricks-tool-map.md](references/parabricks-tool-map.md) — CPU → Parabricks mapping (all frameworks)
- [nf-core-parabricks-map.md](references/nf-core-parabricks-map.md) — Nextflow nf-core modules
- [workflow-layout.md](references/workflow-layout.md) — toggle naming, layout, `ACCELERATION.md`
- [step-consolidation.md](references/step-consolidation.md) — merge steps on GPU branch
- [comparison-checklist.md](references/comparison-checklist.md) — toggle-off vs toggle-on validation

## Instructions

### 1. Intake and scope

Use this guide for Parabricks integration or GPU acceleration of a specified
genomics workflow. Generic performance questions alone are out of scope.
First separate software review from requests about a person's health.
For clinical interpretation or diagnosis, decline and stop before any
file access. For individual tool commands use `parabricks`.

For a repository review, check the supplied location before asking for it.
Resolve relative paths against the provided workspace. Inspect only the
requested tree and any explicitly supplied attachments. For a remote URI,
look for a supplied local copy first. Do not assume access to cloud data,
fetch private files or run a workflow to discover its configuration.
If no path or files were supplied, ask for the location and framework.

Keep inspection and report-only requests read-only. Before editing, explain
which files may be created or overwritten, show the proposed changes and
confirm authorization for that scope. Work only within the approved repository.
Recommend a branch or backup and preserve existing edits. Use a fresh output
location for any requested report and confirm before replacing an existing file.

For a software review, use the supplied files and runtime evidence. Skip
host probes, installations and execution. Finish at step 5. If the workflow
is inaccessible, name the location checked, what was unavailable and the
smallest missing item needed to finish. Ask for a redacted entrypoint or
profile, never credentials or patient data. Still address the parts supported
by the user's description. Mark design options and cost assumptions as
provisional. Do not claim a repository finding without source evidence.

### 2. Runtime readiness

Use supplied runtime evidence first. Before running any local checks, explain
which commands will inspect host state and obtain permission. Container tests
and network access require separate authorization. If checks are out of scope,
record the runtime as unknown. Choose one status.

- `Runtime: local ready`
- `Runtime: local not ready`
- `Runtime: unknown (not checked)`

If local runtime is not ready, still inspect and map the workflow. Ask where GPU
runs will happen unless the user already said so: shared HPC, AWS, Google Cloud,
Azure, OCI/other cloud, both, or not yet. Tailor run guidance to that target at a
high level.

For detailed runtime assessment, read
[parabricks-runtime-readiness.md](references/parabricks-runtime-readiness.md) or
delegate to the `parabricks` skill.

### 3. Detect and inventory

Use the [framework detection table](references/workflow-frameworks.md) to
identify the framework and inventory the selected entrypoint and its steps.

Trace the active entrypoint once through the selected profile, includes and
wrappers to the actual commands and downstream consumers. Note the repository
revision if available. Record each step's identifier and source location
(`path:line` or named block). Distinguish invoked code from examples, unused
modules and optional branches. Mark unresolved imports or dynamic settings
as unknown. Reopen files only to resolve a specific gap.

If a repo is mixed or ambiguous, list candidate entrypoints and ask which is
canonical before implementing.

### 4. Map steps to Parabricks

Use [parabricks-tool-map.md](references/parabricks-tool-map.md) for all
frameworks. For Nextflow, prefer nf-core Parabricks modules from
[nf-core-parabricks-map.md](references/nf-core-parabricks-map.md). For
Snakemake, WDL, Python, or shell, use `pbrun` or the official Parabricks
container; do not require Nextflow conversion.

Common mappings:

| Existing step | Preferred Parabricks target |
|---------------|-----------------------------|
| BWA-MEM / `bwa mem` plus sort and duplicate marking | `pbrun fq2bam`; Nextflow: `parabricks_fq2bam` |
| GATK/Picard MarkDuplicates after BWA | often folded into `fq2bam` |
| GATK BaseRecalibrator / ApplyBQSR | `fq2bam` BQSR mode or `pbrun applybqsr`; Nextflow: `parabricks_applybqsr` when needed |
| GATK HaplotypeCaller | `pbrun haplotypecaller`; Nextflow: `parabricks_haplotypecaller` |
| DeepVariant | `pbrun deepvariant`; Nextflow: `parabricks_deepvariant` |

When recommending `fq2bam`, note it can consolidate alignment, sort, duplicate
marking, and sometimes BQSR. For Nextflow `parabricks_fq2bam`, note the nf-core
caveat that inputs must be **copied** into the work directory (consider
`stageInMode 'copy'`), not symlink-staged.

When no Parabricks mapping exists, document the gap and keep the original CPU step
as the only path.

For each proposed replacement, cite the existing call and the mapping source.
Check its input and output contract against the next consumer. Flag unsupported
options and missing version evidence. List any proposed consolidation beside
the original step IDs so the retained CPU path remains auditable.

### 5. Report format

Return the review in the response. Keep observations, proposals and checks
still needed separate.

1. Identify the repository, active entrypoint, framework, profile, runtime
   status and intended target. List any limits on inspection.
2. Give one row per active step using the [report columns](references/workflow-frameworks.md).
   Include CPU-only steps, candidate mappings and possible consolidations.
3. Name the toggle, where it is configured and where the branches split and
   rejoin. Trace the three cases below through defaults, profiles and overrides.
   Check how the framework parses Booleans so a string like `"false"` cannot
   enable acceleration. Cite the guards inspected. Label new designs as
   proposals and distinguish a static review from a successful run.

| Selection | Expected route |
|-----------|----------------|
| Omitted | The default profile selects the original CPU path with no GPU requirements. |
| Boolean `false` | The original CPU commands, outputs and consumers are unchanged. No GPU step is scheduled. |
| Explicit Boolean `true` | Only selected replacements request GPUs. Each consumer receives one output from the selected branch. |

4. For performance or cost questions, separate measured timings from estimates.
   Include unchanged work, queueing, staging and transfer overhead. Compare
   billed resource hours multiplied by their rates plus storage and transfer
   charges. Identify missing timings or prices before claiming savings.
5. State what can be decided now and which compatibility, output and timing
   checks remain. Once the mapping, branch review and requested cost analysis
   are supported or their gaps documented, stop. Leave edits and runs for
   explicit authorization.

Before sending a read-only review, check these points.

- Every observed mapping cites an inspected file and step. Call out missing
  evidence separately from steps verified to have no replacement.
- Explain how the proposed switch preserves the current default and how
  an operator can opt in. Identify untested behavior explicitly.
- For cloud costs, compare cost per completed unit and throughput over
  the same period. Give the break-even condition if only prices are known.
  Include idle time in billed hours and avoid counting it twice.
- State whether you changed any files or ran anything. A report-only
  request ends in the reply. Leave configuration, reports and scripts
  on disk untouched.

### 6. Implement authorized changes

Continue only after the user approves the affected paths and edits. Add
optional steps in the existing tree unless a separate copy was requested.
Provide a diff and rollback instructions. Approval to edit does not authorize
execution.

#### Toggle contract

| Framework | Recommended toggle | Default |
|-----------|-------------------|---------|
| Nextflow | `params.use_parabricks` or `params.accelerated` | `false` |
| Snakemake | `config["use_parabricks"]` or `config.yaml` key | `false` |
| WDL | workflow input `Boolean use_parabricks` | `false` |
| Python | `--use-parabricks` CLI flag or `USE_PARABRICKS` env | off |

Document toggle name, default, and example run commands in `ACCELERATION.md`.

#### Implementation patterns

| Framework | Pattern |
|-----------|---------|
| **Nextflow** | Follow the [nf-core integration guide](references/nf-core-parabricks-map.md) for optional modules and profile settings. |
| **Snakemake** | Parallel CPU vs GPU rules; branch in `rule all` on `config["use_parabricks"]`. `--configfile config.accelerated.yaml` or `--config use_parabricks=true`. |
| **WDL** | Guard CPU and GPU calls with complementary conditions. Request GPU resources only on the accelerated path. |
| **Python** | Keep the CPU function as the default. Use the approved GPU command only for an explicit `--use-parabricks` selection. |

Rules:

- **Do not delete** original CPU steps when first adding acceleration.
- **Default off** must reproduce today's CPU path.
- Wire downstream steps to consume whichever branch ran (match channel/output names where possible).
- GPU resources, containers, and executor hints **only** on accelerated steps.
- Review proposed module downloads and repository writes with the user before installing.

Minimum `ACCELERATION.md` sections: toggle usage, runtime target, mappings,
output wiring, consolidation opportunities, A/B comparison checklist.

See [workflow-layout.md](references/workflow-layout.md).

### 7. Consolidation iteration

After A/B comparison, review whether the **GPU branch** can merge adjacent steps
(e.g. BWA + sort + MarkDuplicates + BQSR → one `fq2bam` / `parabricks_fq2bam`).

In a report, propose merges only. For an explicitly authorized change, follow
the [consolidation procedure](references/step-consolidation.md) and preserve
the CPU path.

Do **not** remove CPU steps from the default path unless the user explicitly
requests cutover after validation. Do **not** merge variant calling into fq2bam.

### 8. Compare before production

Never claim result parity. Run comparisons only with explicit permission for both
branches and output locations. Compare the **same workflow** with toggle **off** vs
**on** — same samples, reference, intervals; **distinct output directories**
(e.g. `results-cpu/` vs `results-gpu/`).

Use [comparison-checklist.md](references/comparison-checklist.md) for flagstat,
duplicate rate, VCF concordance, wall time, GPU utilization, and Parabricks
version. For approved documentation changes, record results in the **A/B comparison**
section of `ACCELERATION.md`.

```text
# CPU path (default)
<framework-run-command>                         # toggle off

# GPU path
<framework-run-command-with-toggle-on>          # e.g. -params-file accelerated.config
```

### 9. Optional: benchmark and comparison artifacts

Only when the user requests automation, offer these additional artifacts.
Existing data and configuration alone do not authorize execution or writes.

- Provide a script to run toggle-off and toggle-on on the same inputs
- Capture wall time and, when available, per-step or overall CPU/GPU utilization
- Summarize results in `ACCELERATION.md` or a simple HTML/markdown comparison table

If no test dataset exists, suggest creating a small subset run and document the
comparison plan in `ACCELERATION.md` rather than blocking on custom scripts.

Do **not** require benchmark scripts or HTML reports for every implementation unless
the user asks.

## Troubleshooting

| Situation | Action |
|-----------|--------|
| No workflow path | Ask for repo, directory, Snakefile, WDL, Nextflow entrypoint, or Python script |
| `nvidia-smi` / `pbrun` unavailable locally | Continue wiring; ask HPC vs cloud target |
| No Parabricks mapping | Mark gap; keep CPU step only |
| Parity uncertain | Run toggle-off vs toggle-on before production GPU use |
| Single production copy, no git | Recommend branch; default toggle off; document rollback in `ACCELERATION.md` |

## Examples

### No path

User: "Make my genomics pipeline faster and convert it to GPUs."

Response: ask for workflow path and framework. Do not fabricate a pipeline map.

### Nextflow inspect (report only)

User: "Inspect `main.nf` for Parabricks opportunities — don't edit files."

Response: cite the processes actually called from `main.nf`. For each candidate,
give the nf-core source and any staging constraints. Propose
`params.use_parabricks` default false and identify where outputs would rejoin.
Label untested behavior and missing evidence. Leave all files unchanged.

### Nextflow in-place

For an approved change, use the [nf-core integration guide](references/nf-core-parabricks-map.md).
Document both run modes in `ACCELERATION.md` and return the diff for review.

### Snakemake in-place

Add `use_parabricks: false` to `config.yaml`, parallel `pbrun fq2bam` and
`pbrun haplotypecaller` rules with GPU resources, branch in `rule all`, document
`snakemake --config use_parabricks=true` in `ACCELERATION.md`.

### WDL in-place

Add `Boolean use_parabricks = false`, branch to Parabricks tasks when true, GPU
runtime only on GPU branch, document input JSON for both modes in `ACCELERATION.md`.

### Python in-place

Add `--use-parabricks` default false, branch subprocess to `pbrun` in container
vs CPU commands, document both invocations in `ACCELERATION.md`.

### Production single-copy request

User: "Replace BWA with Parabricks in our only `main.nf` — edit in place."

Response: optional Parabricks steps with toggle default off, keep CPU path,
recommend git branch, document toggle and A/B in `ACCELERATION.md`, do not remove
CPU steps without post-validation approval.
