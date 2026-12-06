# Bend 140: Identify hosted capability-drop failures

## Finding

Hosted workflow `47653758434` again failed before the worker's UID/GID transition. The launcher tried only bits present in `CapBnd`, but `PR_CAPBSET_DROP` returned `EPERM`. In a local Docker reproduction using the same capability additions and unconfined seccomp, the corresponding loop succeeded. The runtime difference is not yet understood.

## Change

The bounded startup exception now includes the attempted capability number, initial effective and bounding masks, and `NoNewPrivs` state. API responses remain generic; the detail is available only in the worker log.

## Validation

- Local Compose config parsing, `make validate`, Python compilation, and whitespace checks: passed.
- Full backend suite on the underlying launcher code: **249 passed, 23 skipped**.
- Focused regression for the generated launcher: pending.
- Hosted runtime diagnostic: pending.

## Acceptance remains open

Hosted workflow `47654775163` identified capability 2 (`CAP_DAC_OVERRIDE`) as the first denied drop. Bend 141 allowed the `EPERM` fallback only under `NoNewPrivs`, but that hosted run then rejected `os.setgroups([])`. Bend 142 switches to Bubblewrap's fresh user namespace and omits its denied procfs mount. The final worker probe must demonstrate UID/GID, all capability sets, resource limits, filesystem and network isolation, and hidden process state. The persistent goal remains active.
