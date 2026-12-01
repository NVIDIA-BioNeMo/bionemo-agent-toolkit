# NVIDIA BioNeMo Agent Toolkit

Install name: `nvidia-bionemo`. Plugin version: `0.2.3`.

This release candidate contains 43 life-science skills for structure prediction,
molecular docking, generative chemistry, genomics, protein design, simulation,
and biomarker workflows. Each skill includes its supporting resources.
Scientific tools can require separate API credentials, dependencies, datasets,
model weights or GPU compute; installation does not provide those resources.

## Release scope

The local RFD4 open-model skills and the complete Studio integration are deferred.
This package contains no Studio MCP server, frontend, WebAssembly, model runtime
recipe or model checkpoints. The separate `rfd4-proteina-nim` service client is
included; it uses Python's standard library to communicate with an existing NIM.
ClawHub is outside this release's distribution scope.

## Agent support

- Open Agent Plugins, Codex and Cursor: root `plugin.json` and `skills/`.
- Claude Code and NVCARPS: `.claude-plugin/plugin.json` and `skills/`.
- Native Codex compatibility: `.codex-plugin/plugin.json` and `skills/`.

Repository marketplaces retain the `bionemo-agent-toolkit` marketplace name;
the plugin entry is `nvidia-bionemo`. Registration in NVIDIA/skills and marketplace
publication require verification and release approval. Users of the previous
`bionemo-agent-toolkit` plugin entry should select `nvidia-bionemo` when upgrading.

## Evaluation and verification

The root `evals/evals.json` defines 26 representative offline tasks for Codex and
Claude, each with plugin and baseline variants. Bundled member suites remain
available; the root suite replaces automatic member-suite fallback.

This candidate requires fresh evaluation and signing. Historical generated
plugin evidence from 0.2.1 was removed from this candidate; it remains available
in the repository history. Changed member attestations were also removed.
CI generates BENCHMARK.md, plugin-card.md and plugin.oms.sig after verification.
See [the evaluation scope](evals/README.md) for coverage and limitations.

## Licenses and notices

See [LICENSE](LICENSE), [Apache 2.0](LICENSE-APACHE-2.0),
[CC BY 4.0](LICENSE-CC-BY-4.0), and the path-specific exceptions in [NOTICE](NOTICE).
Nested skill and vendor declarations remain applicable. The cuPotential skills
intentionally retain their inherited Apache-2.0 documentation declarations.
The CodonFM preprocessing sample is authored synthetic data; its labels are
not biological measurements. External software, services, weights and data
retain their own terms.

## External materials

NOTICE AND DISCLAIMER: This software automatically retrieves, accesses or interacts with external materials.  Those retrieved materials are not distributed with this software and are governed solely by separate terms, conditions and licenses.  You are solely responsible for finding, reviewing and complying with all applicable terms, conditions, and licenses, and for verifying the security, integrity and suitability of any retrieved materials for your specific use case. This software is provided "AS IS", without warranty of any kind. The author makes no representations or warranties regarding any retrieved materials, and assumes no liability for any losses, damages, liabilities or legal consequences from your use or inability to use this software or any retrieved materials. Use this software and the retrieved materials at your own risk.

## Included skills

- [boltz2-nim](skills/boltz2-nim/SKILL.md)
- [codonfm-embed](skills/codonfm-embed/SKILL.md)
- [codonfm-finetune](skills/codonfm-finetune/SKILL.md)
- [codonfm-score](skills/codonfm-score/SKILL.md)
- [codonfm-setup](skills/codonfm-setup/SKILL.md)
- [complexa-binder-design](skills/complexa-binder-design/SKILL.md)
- [complexa-design](skills/complexa-design/SKILL.md)
- [complexa-evaluate-pdbs](skills/complexa-evaluate-pdbs/SKILL.md)
- [complexa-setup](skills/complexa-setup/SKILL.md)
- [complexa-sweep](skills/complexa-sweep/SKILL.md)
- [complexa-target](skills/complexa-target/SKILL.md)
- [cuequivariance](skills/cuequivariance/SKILL.md)
- [cuequivariance-jax](skills/cuequivariance-jax/SKILL.md)
- [cuequivariance-torch](skills/cuequivariance-torch/SKILL.md)
- [cupotential-benchmark](skills/cupotential-benchmark/SKILL.md)
- [cupotential-custom-potentials](skills/cupotential-custom-potentials/SKILL.md)
- [cupotential-install](skills/cupotential-install/SKILL.md)
- [cupotential-openmm](skills/cupotential-openmm/SKILL.md)
- [cupotential-validate](skills/cupotential-validate/SKILL.md)
- [diffdock-nim](skills/diffdock-nim/SKILL.md)
- [drug-discovery-pipeline](skills/drug-discovery-pipeline/SKILL.md)
- [evo2-nim](skills/evo2-nim/SKILL.md)
- [genmol-nim](skills/genmol-nim/SKILL.md)
- [genomics-workflow-acceleration](skills/genomics-workflow-acceleration/SKILL.md)
- [kermt-add-cmim-pretrain](skills/kermt-add-cmim-pretrain/SKILL.md)
- [kermt-continue-pretrain](skills/kermt-continue-pretrain/SKILL.md)
- [kermt-embed](skills/kermt-embed/SKILL.md)
- [kermt-finetune](skills/kermt-finetune/SKILL.md)
- [kermt-infer](skills/kermt-infer/SKILL.md)
- [kermt-monitor](skills/kermt-monitor/SKILL.md)
- [kermt-pretrain-scratch](skills/kermt-pretrain-scratch/SKILL.md)
- [kermt-setup](skills/kermt-setup/SKILL.md)
- [molmim-nim](skills/molmim-nim/SKILL.md)
- [msa-search-nim](skills/msa-search-nim/SKILL.md)
- [msa-structure-prediction-pipeline](skills/msa-structure-prediction-pipeline/SKILL.md)
- [nvmolkit-usage](skills/nvmolkit-usage/SKILL.md)
- [openfold2-nim](skills/openfold2-nim/SKILL.md)
- [openfold3-nim](skills/openfold3-nim/SKILL.md)
- [parabricks](skills/parabricks/SKILL.md)
- [protein-binder-design](skills/protein-binder-design/SKILL.md)
- [proteinmpnn-nim](skills/proteinmpnn-nim/SKILL.md)
- [rfd4-proteina-nim](skills/rfd4-proteina-nim/SKILL.md)
- [rfdiffusion-nim](skills/rfdiffusion-nim/SKILL.md)
