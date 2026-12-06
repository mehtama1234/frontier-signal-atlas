# North Star Bend 134: Drop setup capabilities before lab execution

The user-namespace attempt in Bend 133 selected UID/GID 65534 inside Bubblewrap and dropped all capabilities at parse time. Hosted workflow `47646614674` showed that this removed the capability Bubblewrap needed before it finished setup: `bwrap: Can't mount proc on /proc: Operation not permitted`. Restoring a direct `setpriv` transition also failed: workflow `47647748459` reported `setpriv: setresuid failed: Operation not permitted` after Bubblewrap setup.

The worker now gives Bubblewrap a user namespace with only `CAP_SYS_ADMIN` and `CAP_SETPCAP` available for namespace and mount setup. Bubblewrap selects UID/GID 65534 inside that namespace. A small trusted Python bootstrap then drops every capability from the bounding set, clears effective/permitted/inheritable sets with `capset`, and sets `no_new_privs` before it prints the readiness marker or loads the tenant lab. The untrusted lab therefore starts only after the capability cleanup.

## Validation and limits

- A focused command regression confirms the user namespace, UID/GID 65534, setup-only capability set, and bootstrap capability clearing.
- The complete local platform suite passes (250 passed, 22 skipped); `make validate`, Compose config parsing, Python compilation, and `git diff --check` pass. Host execution still cannot start the required nested sandbox namespace.
- Workflow `47646614674` passed Studio and PostgreSQL recovery; its Compose probe failed at Bubblewrap's `/proc` mount before lab execution. Workflow `47647748459` passed Studio and PostgreSQL recovery but failed the direct UID transition. These failures apply to prior iterations, not this bootstrap.
- The next hosted Compose smoke must prove the final process has UID 65534, empty capability sets, isolated network, read-only host state, scratch-only writes, and applied resource limits.

The persistent platform goal remains active; the isolated worker acceptance is open until the hosted boundary probe passes.
