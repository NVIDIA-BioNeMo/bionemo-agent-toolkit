# Signed BioNeMo plugin imports

`verified-plugins/nvidia-bionemo/` contains the complete release snapshot imported from
[verification playground MR !9](https://gitlab-master.nvidia.com/ai_tools/verified-plugins-playground/-/merge_requests/9),
at commit `c4bb9e44ca989a04a20748c418630f135843abcd`. Its identity is
`nvidia-bionemo`, version `0.2.3`. The provenance and full-tree fingerprint are in
[`verified-plugins/nvidia-bionemo.json`](verified-plugins/nvidia-bionemo.json).

The snapshot contains 600 files: 43 bundled skills and their resources, plugin
manifests, license texts and third-party notices, the Plugin Card, benchmark
and signature. The signature covers 594 resources. It excludes Studio and its
MCP server, frontend and runtime, the nine local RFD4 skill bundles, and the
RFD4 Studio chat skill. The separate `rfd4-proteina-nim` service client remains.
The source update also replaces the RiboNN sample with authored synthetic data
and updates headers, license disclosures and notices.

## Evaluation evidence retained by the source

The source's `BENCHMARK.md` still labels its assessment **v0.2.1**, with 28 tasks.
The 0.2.3 evaluation suite has 26 tasks. The raw `.eval-results/` export was
removed in the source update, and no replacement canonical result is included.
The Plugin Card also identifies its recorded assessment as v0.2.1. These files
are imported exactly as supplied; their historical scores do not establish
performance of 0.2.3. A new signature establishes neither a fresh evaluation
nor completion of release approval.

The integrity check reports this mismatch and the absent result explicitly in
`evaluation_evidence`. It confirms migration integrity and does not substitute
for the NVCARPS evaluation/merge decision. Do not restore raw results from an
older release or relabel historical scores as a new run. Obtain release-matched
evidence or an explicit acceptance decision from NVCARPS before publication.

## Repository layout and sync

The existing `skills/bionemo-agent-toolkit/` aggregate is generated from the
grouped source skill directories. Existing consumers and per-skill catalog
registrations continue to use it. `scripts/plugin_sync.py` and nightly source
sync retain their existing behavior.

The signed snapshot is a separate physical directory,
`verified-plugins/nvidia-bionemo/`. It is not a generator output or a symlink into
changing source directories. The repository's Claude marketplace includes
both plugin entries and resolves each to its own physical directory.

This layout preserves the existing `plugins -> skills` compatibility link.
The reusable NVSkills CI workflow treats `skills/` and `team-skills/` changes
as standalone skill submissions; plugin-specific detection uses a physical
`plugins/<name>/` tree, which conflicts with that existing compatibility link.
The imported package therefore lives under `verified-plugins/`, with its
playground verification retained and a dedicated offline integrity check in
this repository. The existing NVSkills CI workflow is unchanged. Future
package verification and signing remain with NVCARPS before import.

## Check an imported release

```bash
python scripts/check_verified_plugin.py
python scripts/plugin_sync.py --check
python -m unittest discover -s tests -p test_verified_plugin.py -v
```

The release checker compares every file, executable mode and signed resource
hash with the retained import identity. It rejects missing files, added files,
links and unmaterialized Git LFS pointers. It is an offline integrity guard;
NVCARPS remains responsible for signer trust and evaluation verification.
The evidence disclosure is checked against the provenance record too. A
successful snapshot match does not imply that fresh evaluation evidence is
available. These checks do not execute skill evaluations or scientific workloads.

The imported files use ordinary Git blobs. The largest file is below GitHub's
file-size limit, so GitLab's 5 MiB LFS workaround is not required here. Keeping
the assets materialized also supports normal Git plugin installs. Repository
attributes preserve the signed files' exact line endings and whitespace.

## Register the plugin in NVIDIA/skills

After product release and OSRB clearance, add a plugin registration to the
NVIDIA/skills catalog. Existing BioNeMo components register individual skills;
they do not by themselves register this plugin. A dedicated entry can be:

```yaml
name: BioNeMo Verified Plugin
repo: NVIDIA-BioNeMo/bionemo-agent-toolkit
ref: main
description: BioNeMo skills for biomolecular, genomics and simulation workflows.
plugins:
  - path: verified-plugins/nvidia-bionemo/
    catalog_dir: nvidia-bionemo
```

`catalog_dir` matches the name in `plugin.json`. Keep the source path stable.
Once that catalog entry is merged and the release satisfies the catalog's
checks, subsequent verified updates can sync from this repository. A successful
integrity check is not publication approval. Distribution targets must match
the approved product release scope.

## Change a release

Do not regenerate this directory from the grouped catalog or edit the signed
manifests in place. Both the portable OpenAI extension and the Codex manifest
are covered by the retained signature. URL, icon or other metadata changes
therefore require a newly reviewed and signed package too.

Prepare the next package separately, bump its version, retain the required
license texts and notices, and complete the applicable IP/OSRB review. Run the
NVCARPS workflow and import the full resulting package with its generated
evidence, benchmark, card and signature. Update the provenance record and
fingerprint in the same change, then rerun the checks above.

For Codex submissions, listing settings belong in
`extensions.com.openai.interface` in `plugin.json` and in `interface` in
`.codex-plugin/plugin.json`. The inline portable extension takes precedence;
updating only the compatibility manifest does not update portable loading.
Use the current [submission requirements](https://developers.openai.com/plugins/deploy/submission#codex-format)
and [packaging rules](https://developers.openai.com/plugins/build/plugins).
