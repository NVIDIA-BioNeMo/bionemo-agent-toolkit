# Workflow framework detection and in-place acceleration

Use this guide for a supplied genomics workflow and an explicit Parabricks
or GPU integration request. A general request to speed up a pipeline is
insufficient. Confirm the workflow location and entrypoint before inspection.

## 1. Detect framework

| Framework | Typical markers | Inventory focus |
|-----------|-----------------|-----------------|
| **Nextflow** | `main.nf`, `nextflow.config`, `modules/`, `include {` | Processes, channels, nf-core paths |
| **Snakemake** | `Snakefile`, `rules/`, `config.yaml` | Rules, `wrapper:` / `container:` / `conda:`, `resources:` |
| **WDL** | `*.wdl`, `workflow {`, `call`, `import` | Tasks, runtime blocks, docker strings |
| **Python** | `*.py`, `pyproject.toml`, pipeline entrypoints | Subprocess/shell calls, tool CLIs, config dicts |
| **Mixed** | Multiple markers in one repo | List each sub-pipeline; accelerate per subtree |

If ambiguous, ask which entrypoint is canonical.

## 2. Map steps (all frameworks)

1. List computational steps (not config-only files).
2. For each step, identify the **tool** (shell block, container, or conda env).
3. Look up [parabricks-tool-map.md](parabricks-tool-map.md).
4. **Nextflow only:** prefer [nf-core-parabricks-map.md](nf-core-parabricks-map.md).

## 3. Review proposed changes by framework

Start with a read-only report. Implementation may write workflow code,
configuration and `ACCELERATION.md`. Show the proposed changes first, confirm
the permitted paths and use a branch or backup to protect existing work.
Follow the [layout guide](workflow-layout.md) for approved edits only.
Examples below illustrate control flow and depend on the selected project.

### Nextflow / nf-core

See [nf-core module integration](nf-core-parabricks-map.md) for the guards,
configuration, GPU labels, staging requirements and example include.

### Snakemake

- Add parallel GPU rules alongside existing CPU rules; branch in `rule all` on `config["use_parabricks"]`.
- Default `use_parabricks: false` in `config.yaml`; optional `config.accelerated.yaml` overlay.
- Define the default target before any GPU rules. In this Snakefile fragment,
  `cpu_targets` and `gpu_targets` stand for the project's distinct output sets.
  Only the Boolean value `true` selects the GPU branch.

```snakemake
rule all:
    input:
        gpu_targets if config.get("use_parabricks", False) is True else cpu_targets

if config.get("use_parabricks", False) is True:
    rule fq2bam_gpu:
        resources:
            gpu=1
        container:
            config["verified_parabricks_image"]
        shell:
            "pbrun fq2bam ..."
```

- The ellipsis denotes the existing project's arguments. Check the approved
  image registry and immutable SHA-256 digest before enabling container use.
- Do not remove or rewrite CPU rules when first adding acceleration.

### WDL

- Use complementary guards for the existing workflow input and call names.
  This fragment assumes the project supplies both tasks and their inputs.

```wdl
input {
  Boolean use_parabricks = false
}
if (!use_parabricks) {
  call CpuTask
}
if (use_parabricks) {
  call GpuTask
}
```

- Keep `gpuCount: 1` and the verified image digest inside the GPU task's
  runtime block where supported.
- Cromwell vs Terra backends differ — ask which executor if GPU keys vary.

### Pure Python

- Add `--use-parabricks` (default off) or `USE_PARABRICKS` env.
- Branch subprocess calls; keep original CPU functions as default path.

```python
def run_haplotypecaller(bam, ref, out_vcf, *, use_parabricks: bool = False) -> None:
    # Adapt the existing argument lists before use. Both calls are illustrative.
    if use_parabricks is True:
        run(["pbrun", "haplotypecaller", ...])
    else:
        run(["gatk", "HaplotypeCaller", ...])
```

## 4. Acceleration report columns

| Column | Content |
|--------|---------|
| Step ID | Active rule, task or function and repository path with line number or named block |
| Framework | nextflow / snakemake / wdl / python |
| Current tool | Observed CPU command or wrapper and its input and output names |
| Parabricks | Candidate subcommand or module with source, or keep CPU and explain why |
| Integration | module install / rule branch / WDL if / Python flag |
| GPU | Resource requirements |
| Parity risk | Downstream consumer, unresolved contract differences and comparison needed |

## 5. When nf-core modules do not apply

Snakemake/WDL/Python do not import nf-core modules directly:

1. Use **pbrun** (or official Parabricks container) with equivalent flags.
2. Cite nf-core module pages as **optional I/O templates**.
3. Record "no nf-core wrapper" in `ACCELERATION.md` — not a blocker.

## 6. Comparison (same workflow, toggle off vs on)

See the [comparison checklist](comparison-checklist.md) for per-framework
examples. Confirm compute and output authorization before either run.

Use distinct `--outdir` values (e.g. `results-cpu/` vs `results-gpu/`) to avoid overwriting.
