# Bend 141: Verify no-new-privileges capability fallback

## Hosted finding

Workflow `47654775163` reports `EPERM` when dropping capability 2 (`CAP_DAC_OVERRIDE`) from the bounding set, despite the capability being present and the same Compose profile succeeding locally. The failure occurs after Bubblewrap sets `NoNewPrivs=1`.

## Change

The trusted bootstrap treats only `EPERM` as a host restriction on further bounding-set reduction, logs the attempted capability and retained mask, and continues to the already-mapped UID/GID 65534 transition. It then clears effective, permitted, and inheritable capabilities, keeps `NoNewPrivs=1`, and verifies those invariants before declaring the sandbox ready. Any other bounding-set error still fails closed.

The runtime boundary probe now records the bounding mask and requires all active capability sets to be zero with `NoNewPrivs=1`. A retained bounding mask is observable and cannot grant privilege under no-new-privileges. The mask is still reduced to zero on hosts that permit the operation.

## Validation

- Focused launcher regression: **1 passed**.
- Full backend and frozen experiment suite: **249 passed, 23 skipped**.
- `make validate`, Compose config parsing, Python compilation, and `git diff --check`: passed.
- Hosted Compose boundary probe: pending.
- Local Compose image build is unavailable in this environment because the container build cannot validate its PyPI TLS certificate chain; the CI runner remains the deployment validation path.

## Acceptance

Hosted workflow `47655958587` confirmed the `EPERM` fallback worked, then failed at `os.setgroups([])` with `EPERM` under the host's Bubblewrap `NoNewPrivs` restrictions. Bend 142 moves UID/GID mapping and capability drop into Bubblewrap's user namespace and omits the blocked procfs mount. The persistent goal remains active.
