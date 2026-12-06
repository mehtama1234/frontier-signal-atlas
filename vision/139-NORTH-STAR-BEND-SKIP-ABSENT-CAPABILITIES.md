# Bend 139: Skip capabilities already outside the bounding set

## Finding

Hosted Compose workflow `47652719517` reached the new trusted launcher and reported the expected UID/GID maps and capability masks. Its first `PR_CAPBSET_DROP` call failed with `EPERM` for capability 0, which was absent from the inherited `CapBnd` mask. The launcher was changed to skip absent bits. Hosted workflow `47653758434` still failed with `EPERM` on a capability present in `CapBnd`, even though a local Docker reproduction with the same Compose capability profile dropped all listed bits successfully. The precise capability and hosted syscall restriction were not yet identified.

## Change

The launcher parses the captured `CapBnd` mask and invokes `PR_CAPBSET_DROP` only for capability bits that are present. This retains fail-closed behavior for errors while dropping existing bounding-set capabilities. A local Docker reproduction using the Compose `cap_drop`/`cap_add`, unconfined seccomp, and the same Bubblewrap capability additions successfully cleared all listed bits; the hosted runner still rejects a present bit.

## Local evidence

- Focused launcher command regression: **1 passed**.
- Full backend and frozen experiment suite: **249 passed, 23 skipped**.
- `make validate`, Compose config parsing, Python compilation, and `git diff --check`: passed.
- Hosted verification for this adjustment: pending.

## Acceptance

The next bend adds the attempted capability number and masks to the bounded startup failure so the hosted restriction can be identified. The Compose worker probe must confirm UID/GID 65534, zero effective and bounding capability sets, process and resource limits, hidden host state and repository mounts, read-only filesystem, writable scratch only, and isolated network. The persistent goal remains active.
