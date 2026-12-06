# North Star Bend 131: Surface isolated worker startup diagnostics

The hosted Compose smoke exposed a remaining gap in Bend 130's worker boundary verification. Bubblewrap stderr was captured, but only as a structured logging extra; the Compose log output did not render that field, leaving the operator with the same generic 503 and no explanation of why the namespace failed to start.

The worker now appends at most 500 characters of stderr to its server-side warning message. The API still returns the generic tenant-facing startup error, avoiding implementation details in the request response. This is a diagnostic change only: it does not broaden worker privileges or claim the boundary is working.

## Validation and limits

- The full local platform suite passes: 247 passed, 23 skipped.
- The focused host sandbox test passes when selected (1 passed); this Cloud host skips namespace-dependent execution, so it does not prove real isolation.
- A regression now asserts the bounded stderr appears in the rendered warning message (`namespace unavailable`) while the API error remains generic.
- `make validate` and `git diff --check` pass.
- Hosted workflow `47643891718` passed Studio (247 passed, 23 skipped) and PostgreSQL recovery. Compose startup, health, principal/auth, and filesystem checks passed; the direct worker boundary probe still failed with a generic 503. The bounded stderr was not visible because the Compose logging formatter omitted its structured extra field.
- Follow-up workflow `47644591759` passed Studio and PostgreSQL recovery, then surfaced the specific failure: `bwrap: Failed to make / slave: Permission denied`. The default container AppArmor policy blocks Bubblewrap's mount-propagation setup.
- Bend 132 adjusts the isolated worker's container AppArmor setting so Bubblewrap can establish its inner mount namespace. The Compose smoke remains the decisive hosted boundary test for this security-sensitive change.

The persistent platform goal remains active. Completion still requires a fresh-checkout lifecycle run with isolated execution and reviewed recovery paths working end to end.
