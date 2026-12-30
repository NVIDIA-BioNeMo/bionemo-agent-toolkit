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

- Decline clinical diagnosis, treatment recommendations, and variant interpretation.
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
If no inspectable workflow is available, ask for the path and framework.
Use `parabricks` for individual tool commands.

Keep inspection and report-only requests read-only. Before editing, explain
which files may be created or overwritten, show the proposed changes and
confirm authorization for that scope. Work only within the approved repository.
Recommend a branch or backup and preserve existing edits. Use a fresh output
location for any requested report and confirm before replacing an existing file.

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

### 5. Report format

For inspection/report-only requests, **do not edit files**. Return:

- workflow path and detected framework
- runtime readiness and intended GPU target when known
- mapping table:

| Step ID | Current tool | Parabricks target | Integration | GPU notes | Parity risk |

- proposed **toggle name**, default (`false`/off), and branching approach
- **consolidation opportunities** (e.g. BWA + MarkDuplicates → single fq2bam on GPU branch)
- next step: wire optional GPU steps in place, then compare toggle off vs on

For workflow-specific performance requests, include GPU cost and runtime
tradeoffs. Distinguish estimated savings from observed timings.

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

Response: map BWA/MarkDuplicates/HaplotypeCaller to nf-core modules, propose
`params.use_parabricks` default false, note fq2bam consolidation and symlink/copy
constraint, reference nf-core docs. Do not modify files.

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
