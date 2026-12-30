# CodonFM score inspection fixture

The [evaluation archive](../../open-models-skills/codonfm/codonfm-score/evals/files/codonfm_source.zip)
contains an adapted snapshot of [NVIDIA-BioNeMo/CodonFM at
`9960b99adad4e98e4c7e344bc2f3864de8db41d6`](https://github.com/NVIDIA-BioNeMo/CodonFM/tree/9960b99adad4e98e4c7e344bc2f3864de8db41d6).
Use it only for offline source inspection. Its behavior can differ from upstream.
See the accompanying [notice](../../open-models-skills/codonfm/codonfm-score/evals/files/codonfm_source.NOTICE.txt)
and [Apache 2.0 license](../../open-models-skills/codonfm/codonfm-score/evals/files/codonfm_source.LICENSE).

[upstream.json](upstream.json) pins the commit, the SHA-256 of each of the
43 original Python files under `src/`, the original `run_dev.sh`, and the
final ZIP digest. [inspection.patch](inspection.patch) is the complete
unified diff from those originals. The 35 remaining Python files are unchanged.
The archive adds a generated `source-manifest.json` with post-patch hashes.
No build inputs, dependencies or weights are packaged.

## Reproduce from Git

From the toolkit root, use Python 3 and Git with a local CodonFM repository
that already contains the pinned commit. The verifier reads Git objects
directly. It leaves both checkouts and their current branches alone.

```sh
python3 scripts/codonfm_fixture/verify.py --upstream /path/to/CodonFM
```

The verifier checks the upstream file set and hashes, applies the patch in
a temporary directory, and rebuilds the manifest and ZIP. It checks the
result against the pinned digest and both the catalog and installed archives.
Neither verification mode imports or executes Python or shell files from
CodonFM.

For an independent rebuild, only `verify.py`, `upstream.json`, `inspection.patch`
and the pinned Git repository are needed. From the directory containing
the three files, run the following command. It checks the pinned ZIP digest
and writes a new file without reading either packaged archive. It refuses
to overwrite an existing destination.

```sh
python3 verify.py --upstream /path/to/CodonFM --output rebuilt.zip
```

## Verify without an upstream checkout

```sh
python3 scripts/codonfm_fixture/verify.py
```

This offline check reverses the patch on a temporary copy, checks each
original hash, reapplies the patch and compares both ZIPs byte for byte.
Use the Git-based check to independently establish that the originals
match the upstream commit. These checks cover the `codonfm-score` fixture
only. Signature verification and live model evaluation are separate.

## Stage an expanded fixture for review

The toolkit maintains the CodonFM skills. The pinned model repository supplies
the original source files for this fixture. To repack an already adapted
`src/` tree and reviewed `run_dev.sh`, choose a new output file.

```sh
python3 open-models-skills/codonfm/stage_eval_context.py \
    --source-root /path/to/expanded-fixture --output candidate.zip
```

The builder only creates the requested file and refuses to overwrite an
existing path. It checks the launcher and packages the supplied Python files.
Use the Git-based verification above to establish provenance. Review each
skill's archive independently before changing any signed files.

## Changes from the pinned commit

| File | Adaptation |
| --- | --- |
| `run_dev.sh` | Checks mount paths, preserves existing containers, removes host credentials and port publishing, isolates networking and IPC, and selects the local build by image ID. |
| `src/config.py` | Uses explicit imports for the supported dataset classes. |
| `src/data/codon_memmap_dataset.py` | Disables pickle for the affected NumPy cache reads and writes. |
| `src/data/preprocess/mutation_pred.py` | Reformats a call and removes trailing whitespace. The Python syntax tree is unchanged. |
| `src/inference/encodon.py` | Restricts two checkpoint loads to weights only. |
| `src/models/encodon_pl.py` | Uses fixed attribute names and skips absent or null values. |
| `src/models/utils.py` | Reads configuration data fields instead of traversing arbitrary attributes. |
| `src/tasks.py` | Restricts three checkpoint loads to weights only. |
| `src/utils/nemorun_utils.py` | Reads stored argument values directly. |

The patch includes whitespace from upstream on removed lines. Preserve it
when editing. Forward application rejects new whitespace errors. For a future
revision, review the input inventory, patch, notice and expected digest together.
Changes inside the signed skill require fresh validation and signing.
