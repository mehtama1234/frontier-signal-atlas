# North Star Bend 134: Drop setup capabilities at the child exec boundary

The user-namespace attempt in Bend 133 selected UID/GID 65534 inside Bubblewrap and dropped all capabilities at parse time. Hosted workflow `47646614674` showed that this removed the capability Bubblewrap needed before it finished setup: `bwrap: Can't mount proc on /proc: Operation not permitted`.

This iteration removes the user namespace and keeps Bubblewrap's normal setup sequence. The bwrap command explicitly requests `CAP_SETUID` and `CAP_SETGID` for its child launcher, then runs `setpriv` as the first child command. `setpriv` changes to UID/GID 65534, clears supplementary groups and capability bounding/inheritable/ambient sets, and sets `no_new_privs` before executing Python. The real boundary smoke already checks that the lab process has UID 65534 and empty effective and bounding capability sets.

## Validation and limits

- A focused command regression confirms the explicit `CAP_SETUID`/`CAP_SETGID` grant and the `setpriv` transition to UID/GID 65534.
- The complete local platform suite passes (249 passed, 23 skipped); `make validate`, Compose config parsing, Python compilation, and `git diff --check` pass. Host execution still cannot start the required nested sandbox namespace.
- Workflow `47646614674` passed Studio and PostgreSQL recovery; its Compose probe failed at Bubblewrap's `/proc` mount before lab execution. That result applies to Bend 133, not this command.
- The next hosted Compose smoke must prove the final process has UID 65534, empty capability sets, isolated network, read-only host state, scratch-only writes, and applied resource limits.

The persistent platform goal remains active; the isolated worker acceptance is open until the hosted boundary probe passes.
