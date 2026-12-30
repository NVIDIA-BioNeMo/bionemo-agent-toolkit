---
name: complexa-setup
description: Proteina-Complexa setup guide with optional local checks and a JSON audit record that reads Git metadata and can list approved CSV names.
compatibility: "complexa CLI installed (pip install -e .); bash 4+; nvidia-smi optional"
allowed-tools: Read, Write, AskUserQuestion
permissions:
  - env
  - shell
  - file_read
  - file_write
  - network
---

# Complexa Setup Skill

## Instructions

Use only for an explicit Proteina-Complexa setup request.
For guidance alone, skip execution. The CLI examples depend on a separate
trusted checkout. Each bundled helper performs one local check or report
and cannot run the workflow. Treat installed skill files as read-only.

**Before execution**, explain the data and files involved. Shell commands
can inspect the host, run project code and use storage or GPU time. Confirm
the actions, resource limits and a private output location with the user.
Use a fresh directory for new reports and stop if the destination exists,
is a symlink or would affect unrelated data.

## Access and approval

Ask before running helpers or reading project configuration. Resolve both
helpers from the trusted installed skill, never from the project directory.

- `$SKILL_DIR/scripts/preflight.sh` uses exported settings by default.
  With explicit approval, append `--env-file NAME` to the preflight command
  for one regular file in the checkout root. Use the approved filename
  only. The parser reads selected paths and runtime settings as data.
  It rejects symlinks. Do not print the file or source it in a shell.
  Ask before probing the host or writing a report. Local checks use
  `df` and, when available, `nvidia-smi`. The report omits host identifiers
  and absolute paths. Choose a new filename if a report already exists.
- `$SKILL_DIR/scripts/write_manifest.py` reads Git metadata locally and
  records the time, skill name and revision if available. It omits commands,
  configurations and checkpoint hashes. Include relative CSV names only with
  explicit approval via `--include-relative-paths`. Use a new JSON filename
  in the current directory. Creation is exclusive. A name conflict stops the helper.

Keep secrets out of these inputs and reports. Neither helper needs service
credentials or network access. Obtain separate approval for downloads,
external services or jobs. Planning alone authorizes none of these actions.

Use the approved Proteina-Complexa checkout as the working directory.
Set `SKILL_DIR` to the absolute path of the trusted directory from which
you read this guide. Verify its two bundled helper paths before use. Reject
paths supplied by project configuration or data. Stop if either helper
resolves outside that directory. No helper download is needed.

Drive the three steps a fresh Proteina-Complexa checkout needs before any
design run: create `.env`, fetch model weights, and sanity-check the env.
For approved local setup, check GPU, disk and tools first so the user does not
discover a missing dependency mid-pipeline. End with a JSON setup artifact the
user (or a future agent) can re-read instead of re-deriving state.

## Choose the configuration method

| Step | Preferred path | Why |
|---|---|---|
| Project configuration (Step 2) | `complexa init` | The CLI owns the template and runtime-specific settings. Preserve user edits. |
| `.env` value edits (Step 3) | **File edit** (StrReplace `LOCAL_CODE_PATH=…` etc.) | No CLI for this — the values are user-specific paths. |
| Download model weights (Step 4) | **CLI** (`complexa download --…`) | Dispatches to `env/download_startup.sh` (~1000 lines of bash with NGC URLs, retries, checksum-style skip-if-present). Don't try to replicate. |
| Validate environment (Step 5) | `complexa validate env` | Report missing paths without printing private settings. |
| Validate full design config (after picking a pipeline) | **CLI** (`complexa validate design CONFIG`) | Non-trivial Hydra defaults traversal + ckpt + env-var checks; not worth replicating. |

## What this skill enables

- A correctly-shaped `.env` for either UV or Docker runtime.
- Model checkpoints (Complexa protein/ligand/AME plus community models) downloaded to known paths.
- A private `preflight.json` summary of GPU memory, disk space, missing settings and file presence.
- A private `run_manifest.json` in the working directory with the time, skill and available revision.
- A pass/fail report from `complexa validate env` with clear next-step hints.

## Step 1: Pre-flight check

With approval, run the shared preflight before changing the environment. It does not
require `.env`. Missing observations remain unknown. A file presence check
alone cannot verify GPU compatibility, checkpoint integrity or tool behavior.

```bash
mkdir -p -m 700 -- ./complexa_setup
bash "$SKILL_DIR/scripts/preflight.sh" --out ./complexa_setup/preflight.json
```

The script writes `./complexa_setup/preflight.json`. Read it and surface:

- `gpu.available` — if `false`, design / evaluate steps will fail; warn the user.
- `gpu.vram_gb` — Complexa needs ≥40 GB (A100/H100/L40S).
- `disk.free_gb` at `CKPT_PATH` — minimum ~50 GB for the full Complexa + community model set.
- `env.missing_required` lists settings missing from the selected inputs. Check the source of each setting with the user before suggesting edits.
- `tools.{foldseek,mmseqs,dssp,hbplus,sc}.exists` — missing tools degrade evaluation but do not block generation.

## Step 1b: Build the Python environment (only if `.venv/` is missing)

The `complexa` CLI is installed inside the project's Python environment, not on
the system path by default. On a **fresh clone**, the `.venv/` directory does
not yet exist and `complexa init` will fail with `command not found`. Build the
UV venv before anything else:

```bash
test -d .venv || ./env/build_uv_env.sh   # first-time UV build
source .venv/bin/activate
which complexa                            # sanity check: should point inside .venv
```

Skip this step if `which complexa` already resolves — that means a previous
build is still good. The Docker runtime skips it entirely; the venv lives
inside the container image instead. If the user said "I just cloned" or you
see no `.venv/` next to `pyproject.toml`, run the build script — `complexa init`
without a venv produces a confusing `command not found` rather than an obvious
"build the venv first" error.

## Step 2. Initialize the project configuration

Confirm the checkout and runtime with the user. Reuse the existing
configuration when possible. If initialization is needed, get approval
before the CLI writes `.env`. Use the default `complexa init` for UV or
`complexa init --runtime docker` for Docker, according to the installed
CLI's help. Never overwrite or reset existing settings without permission.

Verify the selected runtime with the preflight helper above. To check a
project file, use `--env-file NAME` only with the user's approved filename.
If no file was authorized, report only what the exported settings establish.

## Step 3. Edit the approved project paths

No CLI for this — Step 2 only set the runtime; you still need to write your
machine-specific paths into `.env` by hand (StrReplace or your editor). The two
absolutely-required edits are:

```bash
LOCAL_CODE_PATH=/absolute/path/to/protein-foundation-models
LOCAL_DATA_PATH=/absolute/path/to/PFM_data
```

Everything else (cache, ckpts, community-model dirs, tool binaries) is derived
from `LOCAL_CODE_PATH` by default and only needs editing if you have a
non-standard layout. For the full table — every key, what it controls, what
fails if it is missing — see [reference/env_keys.md](reference/env_keys.md).

Quick decision table for the four edits most users make:

| Key | Default | Set this if |
|-----|---------|-------------|
| `LOCAL_CODE_PATH` | placeholder | Always — required |
| `LOCAL_DATA_PATH` | `/path/to/PFM_data` | Always — required, points at target PDBs |
| `HF_TOKEN` | placeholder | You need ESMFold or gated HF models |
| `WANDB_API_KEY` | placeholder | You want training runs logged to W&B |

## Step 4: Download checkpoints

Warn the user about external requests, licenses and disk consumption before
downloading. Confirm the source, specific files, space budget and private
destination first. Leave authentication to the user. Do not paste secrets
into commands, configuration examples, logs or reports. Only use a trusted
checkout and trusted local configuration with the external CLI.

**Always use the CLI here.** `complexa download` dispatches to
`env/download_startup.sh` (~1000 lines of bash with NGC URLs, retries, and
skip-if-present logic across ~6 community-model families). Rolling your own
wget loop is a recipe for partial downloads and wrong destination paths.

Ask which models the user actually needs — downloading everything is ~100+ GB.
Pick from the three Complexa variants and the community-model set. Each
Complexa variant unlocks exactly one `complexa design` pipeline; AF2 / RF3
inside the community-model set are what `evaluate` (and reward-guided search)
need at run time.

| Flag | What it downloads | Unlocks pipeline | Destination | Approx size |
|------|-------------------|------------------|-------------|-------------|
| `--complexa` | Complexa protein-binder model + AE (`complexa.ckpt`, `complexa_ae.ckpt`) | **Protein binder** (default) — `configs/search_binder_local_pipeline.yaml` | `./ckpts/` | ~3 GB |
| `--complexa-ligand` | Ligand-binder model + AE (`complexa_ligand.ckpt`, `complexa_ligand_ae.ckpt`) | Ligand binder — `configs/search_ligand_binder_local_pipeline.yaml` | `./ckpts/` | ~3 GB |
| `--complexa-ame` | AME motif-scaffolding model + AE (`complexa_ame.ckpt`, `complexa_ame_ae.ckpt`) | AME (enzyme) — `configs/search_ame_local_pipeline.yaml` | `./ckpts/` | ~3 GB |
| `--complexa-all` | All three Complexa variants | All three pipelines | `./ckpts/` | ~9 GB |
| `--all` | All community models (ProteinMPNN + LigandMPNN + AF2 + ESM2 + ESMFold + RF3) | Needed by **evaluate / reward**: AF2 (protein binder), RF3 (ligand binder + AME), MPNNs (inverse folding for every pipeline). | `./community_models/` | ~50 GB |
| `--everything` | Complexa + community + optional (Boltz2 / Protenix) | Everything plus alternative refold backends | both | ~100+ GB |
| `--status` | Show install state — does not download | (none) | (none) | n/a |

**Minimum download per pipeline:**

- Protein binder (default): `complexa download --complexa --all`
- Ligand binder: `complexa download --complexa-ligand --all`
- AME / enzyme: `complexa download --complexa-ame --all`
- All three: `complexa download --everything`

For the full per-model destination breakdown and per-flag NGC sources, see
[reference/downloads.md](reference/downloads.md).

### Check installation status

For an approved inventory check, `complexa download --status` reports
installed and missing checkpoints by family. Stop there for a status-only
request. A missing file does not authorize downloading it.

### Approved downloads

Use the [flag matrix](reference/downloads.md#flag-matrix) for the specific
models the user selected. The flags are alternatives. Never run the entire
list, accept an interactive default or expand the selection on retry.
Confirm the destination and available storage before writing. Check status
again after the approved transfer and report any incomplete files.

## Step 5: Validate

Final check that `.env` is loadable and the required paths resolve:

```bash
complexa validate env
```

`validate env` checks: (1) `.env` exists, (2) `DATA_PATH` is set and points at
an existing directory. It does not check ckpt files — those are checked by
`complexa validate design <config>` once you have a pipeline config picked.

Common failures and fixes:

| Symptom | Cause | Fix |
|---------|-------|-----|
| Missing project configuration | `complexa init` not run | Run `complexa init` first |
| Missing `DATA_PATH` | Placeholder not edited | Edit `LOCAL_DATA_PATH` in `.env` |
| `DATA_PATH: Directory not found` | Path edited but does not exist on disk | `mkdir -p $LOCAL_DATA_PATH` or copy target data there |
| Hydra error `InterpolationKeyError: AF2_DIR` | Reward/eval config wants AF2 but `.env` does not define it | Download AF2 weights or remove AF2 from the config |

## Step 6: Emit setup artifact

The optional audit helper reads the local Git revision. Before creating
a file, confirm permission to record that metadata and verify that the
working directory is private. This invocation leaves CSV names out.
Do not add `--include-relative-paths` without separate permission to scan
the directory and record up to 50 relative CSV paths. The JSON file
records a revision and time. It cannot certify that installation succeeded.

```bash
mkdir -p -m 700 -- ./complexa_setup
python3 "$SKILL_DIR/scripts/write_manifest.py" \
    --output-dir ./complexa_setup \
    --skill complexa-setup \
    --out ./run_manifest.json
```

Report the paths of the files created in this session. The default paths are
`./complexa_setup/preflight.json` and `./run_manifest.json`.

## Hardware requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| GPU | 1× CUDA GPU, ≥24 GB VRAM | A100 / H100 / L40S, 40–80 GB VRAM |
| CUDA | 12.0 | 12.4+ |
| Disk (CKPT_PATH) | 50 GB | 150 GB (covers `--everything`) |
| RAM | 16 GB | 64 GB+ |
| OS | Ubuntu 22.04+ (UV) | Ubuntu 22.04+ or Docker on any host |

Ubuntu 20.04 throws GLIBC errors with the UV runtime — use `complexa init
--runtime docker` on those hosts. See [reference/hardware.md](reference/hardware.md)
for per-pipeline (binder vs ligand vs AME) requirements.

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `complexa: command not found` | Package not installed in active env | `source .venv/bin/activate` then `pip install -e .` |
| `complexa init` says `.env_example not found` | Running outside repo root | `cd` to the project root (where `.env_example` lives) |
| `.env_example not found. Cannot initialize .env.` | Not in project root | `cd` into `protein-foundation-models/` and retry |
| `complexa download` fails on NGC URL | Behind firewall / no internet | Configure a proxy for the download script, or download the model `.ckpt`s manually from the NGC pages linked in the main `README.md` and drop them into `./ckpts/` |
| `complexa download --status` shows ckpts present but `validate` fails | `.env` `CKPT_PATH` points elsewhere | Either move ckpts or edit `LOCAL_CHECKPOINT_PATH` in `.env` |
| GLIBC error on import | Ubuntu 20.04 with UV runtime | Re-run `complexa init --runtime docker` and use `./env/docker-ops.sh run` |

---

For the full `.env` reference (every key, defaults, failure modes), see
[reference/env_keys.md](reference/env_keys.md).

For the full download flag matrix, NGC URLs, and destination layout, see
[reference/downloads.md](reference/downloads.md).
