# Running the BioNeMo NIMs locally (self-hosted)

Use this checklist when the user explicitly requests a local deployment
review. The workflow assumes an operator-managed service. Leave registry
login, image pulls and container creation to the operator. Never request,
print or save a key. Docker administrators can inspect container settings
and environment variables, and registry login can persist credentials.

## Prerequisites

- Confirm the operator, Docker context, NVIDIA runtime and GPU allocation.
- Require approval for resource downloads, persistent storage and port use.
- Verify the release and image digest against an approved registry record.
  The repository names below are identifiers only. Avoid floating tags.
- Use a short-lived registry credential and a configured credential helper.
  Local health checks need no registry or hosted API credentials.

## Images

| NIM | Repository | Idle GPU | Serves |
|---|---|---|---|
| RFdiffusion | `nvcr.io/nim/ipd/rfdiffusion` | ~24 GB | `:8000/v1/biology/ipd/rfdiffusion/generate` |
| ProteinMPNN | `nvcr.io/nim/ipd/proteinmpnn` | ~1.5 GB | `:8000/v1/biology/ipd/proteinmpnn/predict` |
| Boltz2 | `nvcr.io/nim/mit/boltz2` | ~8 GB | `:8000/biology/mit/boltz2/predict` |

Treat memory estimates as approximate and verify resource limits separately.

## Launch pattern

Review the individual service deployment instructions for the approved
release. Confirm an immutable image reference, one private cache per service
and the intended device and port. Mount only the approved cache. Reject
symlinked caches and unexpected owners. Never change permissions on groups of
matching paths. Keep published ports on `127.0.0.1` and reject external
bindings. Remote deployments require an authenticated TLS gateway and
restricted network access.

## Readiness checks

Only with user approval, check the configured local health endpoints.
These examples assume the operator assigned the three ports below. Verify
the bindings first. They perform bounded local reads and discard the body.

```bash
curl --noproxy '*' --max-time 5 -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8081/v1/health/ready
curl --noproxy '*' --max-time 5 -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8082/v1/health/ready
curl --noproxy '*' --max-time 5 -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8083/v1/health/ready
```

Check each exit status and require HTTP 200. Stop on redirects or failures.
Report the failing service and status without exposing local paths or keys.

## GPU profile selection

Profile availability depends on the release and device. If a service reports
`NIMProfileIDNotFound`, ask the operator to check the supported hardware and
profile for the verified image. Do not copy an identifier from another host.

## Local access

Verify the local base URLs with the user. Keep hosted authorization headers
out of local requests. Refer to the [workflow access rules](../SKILL.md#access-and-approval)
before sharing any inputs.
