# North Star Bend 134: Drop setup capabilities before lab execution (not closed)

The user-namespace attempt in Bend 133 selected UID/GID 65534 inside Bubblewrap and dropped all capabilities at parse time. Hosted workflow `47646614674` showed that this removed the capability Bubblewrap needed before it finished setup: `bwrap: Can't mount proc on /proc: Operation not permitted`. Restoring a direct `setpriv` transition also failed: workflow `47647748459` reported `setpriv: setresuid failed: Operation not permitted` after Bubblewrap setup.

The worker tried giving Bubblewrap a user namespace with `CAP_SYS_ADMIN` and `CAP_SETPCAP` available for namespace and mount setup. Bubblewrap would select UID/GID 65534 inside that namespace, then a trusted Python bootstrap would drop every capability before loading the tenant lab. The hosted probe disproved this setup: Bubblewrap still could not mount `/proc`, so no claims are made that this variant works.

## Validation and limits

- A focused command regression confirms the attempted user namespace and capability cleanup command.
- The complete local suite passed on this attempt (250 passed, 22 skipped), but hosted integration rejected the runtime path; local unit tests cannot substitute for the worker boundary test.
- Workflow `47646614674` passed Studio and PostgreSQL recovery; its Compose probe failed at Bubblewrap's `/proc` mount before lab execution. Workflow `47647748459` passed Studio and PostgreSQL recovery but failed the direct UID transition. These failures apply to prior iterations, not this bootstrap.
- The next hosted Compose smoke must prove the final process has UID 65534, empty capability sets, isolated network, read-only host state, scratch-only writes, and applied resource limits.

The persistent platform goal remains active; the isolated worker acceptance is open until the hosted boundary probe passes.
