# Parabricks runtime readiness (workflow acceleration)

Use supplied evidence first. Review and authorized edits can continue if the
target host is unavailable. A CPU/GPU comparison requires a GPU environment.

## Quick check

For a requested host check, explain the commands and obtain approval before
execution. Output may disclose local paths, hardware and driver details.
Review and redact any logs before sharing. Keep an unverified host marked
unknown. Never infer permission to run containers or download images.

| Check | Command / action | Pass signal |
|-------|------------------|-------------|
| NVIDIA driver + GPU visible | `nvidia-smi` | Lists GPU(s), driver version |
| Parabricks CLI | `pbrun --version` or `pbrun version` | Version string, no "command not found" |
| Container (optional) | Run `pbrun --version` inside the approved GPU container only with explicit execution permission. | Record the version and image digest. |

Verify the image against the trusted NVIDIA registry or approved mirror.
Use the release's published SHA-256 digest, verify its signature where
available and confirm the GPU allocation. If a pull is needed, obtain
authorization for the network transfer and disk use first.

Record in the report: `Runtime: local ready | local not ready | unknown (not checked)`.

**Not runnable here** if: no GPU in `nvidia-smi`, no `pbrun`, no working Parabricks container, or user states laptop/CI without GPU.

## If not runnable — ask the user

Do not skip inspection; separate **design** from **where to run**.

Ask whether the user has GPU resources elsewhere: shared HPC, cloud (AWS/GCP/Azure/OCI), both, or not yet. Record where GPU runs will happen when known.

## Detailed runtime assessment

For full GPU/driver/Docker/container/storage readiness, installation guidance, and
per-tool commands, consult the `parabricks` skill. Review its runtime
environment guide before using its optional readiness
helper. Host inspection and Docker probes have separate permission scopes.

## Document in deliverables

In **ACCELERATION.md**:

```markdown
## Runtime target
- Local Parabricks ready: yes/no
- Intended execution: HPC | AWS | GCP | Azure | other | TBD
- Notes: partition, region, image tag, executor profile name
```

## Agent behavior

| Situation | Behavior |
|-----------|----------|
| Local ready | Propose a local comparison within the approved scope |
| Local not ready, user has HPC/cloud | Confirm the target and required administrator checks before proposing edits |
| Local not ready, no GPU access | Complete the review and mark execution pending |
| User declines checks | Mark `unknown`; still ask HPC vs cloud if they plan to run accelerated workflow |

Do not install Parabricks cluster-wide without explicit user request. Do not store cloud credentials in the repo.
