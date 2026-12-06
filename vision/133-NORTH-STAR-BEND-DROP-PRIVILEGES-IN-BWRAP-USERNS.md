# North Star Bend 133: Drop lab privileges inside Bubblewrap's user namespace

After Bend 132 removed the AppArmor mount-propagation denial, hosted Compose reached the next sandbox startup step and failed with `setpriv: setresuid failed: Operation not permitted`. The child command was trying to change UID after Bubblewrap had already constructed the sandbox, but the requested UID transition was not permitted by the child capability state.

The Bubblewrap command now creates a user namespace and selects sandbox UID/GID 65534 itself. It drops all capabilities through Bubblewrap before executing the Python lab and no longer depends on `setpriv` being mounted into the sandbox runtime. The namespace boundary maps the unprivileged job identity locally; the child still receives only the minimal runtime and scratch tree, while the worker container remains read-only, capability-restricted, network-isolated, and resource-capped.

## Validation and limits

- A focused command-construction regression confirms user-namespace isolation, UID/GID 65534, explicit capability drop, and removal of the `setpriv` dependency.
- The full local suite passes (250 passed, 22 skipped); `make validate`, Compose config parsing, Python compilation, and `git diff --check` pass. Host execution cannot prove nested namespace startup because this Cloud worker lacks permission to create the required namespaces.
- Hosted workflow `47645500468` passed Studio and PostgreSQL recovery, but the prior Compose worker probe failed at `setpriv`; a fresh hosted run must exercise this user-namespace path and all worker boundary assertions.
- The Compose worker still opts out of Docker's default AppArmor profile to allow Bubblewrap mount setup. This local deployment tradeoff is documented in [Bend 132](132-NORTH-STAR-BEND-ALLOW-INNER-BWRAP-MOUNT-SETUP.md); shared deployments need their own verified host policy.

The persistent platform goal remains active. The worker isolation acceptance gap is not closed until hosted Compose proves the run identity, zero effective/bounding capabilities, network isolation, read-only host view, scratch-only writes, and resource limits.
