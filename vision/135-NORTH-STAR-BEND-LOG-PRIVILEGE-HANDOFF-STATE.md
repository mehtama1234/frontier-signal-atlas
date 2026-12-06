# North Star Bend 135: Log the pre-drop sandbox capability state

Hosted Compose showed the direct Bubblewrap launcher still failed at `setpriv: setresuid failed: Operation not permitted`, while the attempted inner user namespace failed earlier mounting `/proc`. The next decision depends on the actual UID map and capability masks visible to the process inside Bubblewrap.

The direct sandbox command now begins with a tiny trusted Python launcher that records only UID, GID, effective/permitted/bounding capabilities, and `NoNewPrivs` to stderr before executing `setpriv`. The lab runner logs this bounded stderr only when Bubblewrap fails before its readiness marker. Tenant-facing API responses remain generic, and this diagnostic does not grant additional capabilities. This gives the next Compose failure enough evidence to distinguish an absent `CAP_SETUID` from an unmapped target UID.

## Validation and limits

- The focused command regression passes (1 passed) and asserts the diagnostic launcher is present with explicit `CAP_SETUID`/`CAP_SETGID` options.
- The full local platform suite passes (249 passed, 23 skipped); `make validate`, Compose config parsing, Python compilation, and whitespace checks pass.
- Hosted workflow `47649176336` passed Studio and PostgreSQL recovery but failed the worker boundary. Follow-up workflow `47650314855` confirmed the launcher is UID 0 with `CAP_SETUID` and `CAP_SETGID` present in effective and bounding masks, yet `setresuid(65534)` still fails. Bend 136 adds UID/GID map rows to the bounded log to distinguish an unmapped target from another transition constraint.

The persistent platform goal remains active. This is observability progress, not sandbox completion.
