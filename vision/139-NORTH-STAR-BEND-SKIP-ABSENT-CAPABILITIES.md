# Bend 139: Skip capabilities already outside the bounding set

## Finding

Hosted Compose workflow `47652719517` reached the new trusted launcher and reported the expected UID/GID maps and capability masks. The first `PR_CAPBSET_DROP` call failed with `EPERM`: capability 0 was already absent from the inherited `CapBnd` mask. Linux rejects attempts to drop a capability that is not currently in the bounding set.

## Change

The launcher parses the captured `CapBnd` mask and invokes `PR_CAPBSET_DROP` only for capability bits that are present. This retains fail-closed behavior for errors while dropping existing bounding-set capabilities. It then proceeds with the same supplementary-group clearing, UID/GID transition, capset clearing, `NoNewPrivs`, and process limit.

## Local evidence

- Focused launcher command regression: **1 passed**.
- Full backend and frozen experiment suite: **249 passed, 23 skipped**.
- `make validate`, Compose config parsing, Python compilation, and `git diff --check`: passed.
- Hosted verification for this adjustment: pending.

## Acceptance

The Compose worker probe must confirm UID/GID 65534, zero effective and bounding capability sets, process and resource limits, hidden host state and repository mounts, read-only filesystem, writable scratch only, and isolated network. The persistent goal remains active.
