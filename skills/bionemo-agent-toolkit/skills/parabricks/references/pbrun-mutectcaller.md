# Parabricks mutectcaller

## First Steps

Follow the [somatic input checklist](command-conventions.md#somatic-input-checklist).
Confirm the BAM/CRAM inputs, explicit sample names and tumor/normal labels.
Record the output VCF and any required germline resource, panel of normals or
intervals for the selected version.

## Command Shape

This operation reads sensitive tumor and normal inputs and writes a VCF. Keep
output and logs private and confirm the VCF path is unused.

```bash
pbrun mutectcaller \
  --ref /workdir/<reference.fa> \
  <version-specific-tumor-normal-inputs> \
  --out-vcf /outputdir/<somatic.vcf.gz>
```

Verify exact tumor/normal, resource, interval, and filtering flags against the
selected version.

For a panel of normals, follow
[prepon](pbrun-prepon.md) for contig-header validation and the required `.pon`
resource. Pass the prepared **VCF.GZ** to `--pon`, then use
[postpon](pbrun-postpon.md) for PON INFO annotation of the caller's VCF.
A `.tbi` alone does not replace the preprocessing resource.

## Mutect2 Option Mapping

Use this mapping when translating a GATK `Mutect2` command to
`pbrun mutectcaller`. Parabricks documents `mutectcaller` as the
accelerated GATK Mutect2 counterpart; the core tumor/normal flags map directly,
but common GATK engine and Java controls do not.

| GATK option | `pbrun mutectcaller` equivalent | Notes |
| --- | --- | --- |
| `--input`, `-I` for tumor | `--in-tumor-bam` | Tumor BAM/CRAM input. |
| `--input`, `-I` for normal | `--in-normal-bam` | Normal BAM/CRAM input when running paired mode. |
| `--tumor-sample` | `--tumor-name` | Must match the sample name in the BAM header. |
| `--normal-sample` | `--normal-name` | Must match the sample name in the normal BAM header. |
| `--output`, `-O` | `--out-vcf` | Output somatic VCF. |
| `--germline-resource` | `--mutect-germline-resource` | Germline resource VCF when used. |
| `--panel-of-normals`, `--pon` | `--pon` | Use `prepon` first when the selected workflow requires a PON index. |
| `--alleles` | `--mutect-alleles` | Force-call allele VCF input. |
| `--intervals`, `-L` | `--interval` or `--interval-file` | Parabricks separates inline intervals from interval files. |
| `--interval-padding`, `-ip` | `--interval-padding`, `-ip` | Same padding role when documented. |
| `--java-options`, `--native-pair-hmm-threads`, GATK engine/common flags | No direct equivalent | Not exposed as GATK engine controls by current Parabricks docs. |

## mutectcaller Options Without Mutect2 Equivalents

| `pbrun mutectcaller` option | Why it has no GATK Mutect2 equivalent |
| --- | --- |
| PON index handoff from `prepon` / `postpon` workflow flags | Parabricks decomposes PON handling into preprocessing, calling, and postprocessing steps. |
| Parabricks-specific filtering or compatibility flags documented for the selected version | These are wrapper-specific controls; verify current docs before use. |
| `--num-streams-per-gpu`, `--mutect-low-memory`, `--run-partition` | Parabricks GPU/partition performance controls. `--num-streams-per-gpu` defaults to `auto`. |

## Validation

- Tumor and normal labels are explicit and correct.
- Resources match the reference build.
- Output VCF exists and is indexed when requested.

## Guardrails

- Do not use for germline calling.
- Do not invent panel-of-normals or germline-resource files.
- Do not skip sample-label confirmation for tumor/normal workflows.
