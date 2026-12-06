# North Star Bend 105: Validate supported Compose runtime mounts

## Why this bend

The Compose file declared source mounts read-only, but no check inspected the running container to confirm the deployment applied those settings or avoided additional host mounts. This left an operator-ready security claim resting on static configuration alone.

## Shipped

- `platform/scripts/verify_compose_mounts.py` resolves the Compose configuration, inspects the running backend container, and compares declared source mounts with runtime mounts.
- The verifier requires exactly the `/repos` and `/experiments` bind mounts, both read-only, rejects extra/named mounts and privileged mode, and emits no secret values.
- The hosted Compose smoke runs the verifier after backend health and local principal checks.
- Focused helper tests cover valid mounts, writable declaration/runtime mounts, unexpected mounts, and privileged mode.

## Validation

The five focused helper tests pass. `make -C platform validate`, `docker compose -f platform/docker-compose.yml config --quiet`, and `git diff --check` pass. Hosted Compose runtime execution remains pending. The live verifier requires a running Compose stack, so the local environment validated fixture logic and Compose configuration but not the backend container's actual mounts.

## Limits

This validates the repository's supported Compose backend only. It does not attest other deployment manifests, host kernel isolation, outbound network boundaries, volume encryption, or production mount policy.

## Acceptance

- The running backend has exactly the declared read-only source binds.
- No unexpected runtime mount or privileged mode is accepted.
- CI checks actual `docker inspect` state, not only YAML.
