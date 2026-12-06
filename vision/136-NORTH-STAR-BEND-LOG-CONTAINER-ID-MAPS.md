# North Star Bend 136: Log container UID and GID mappings

Hosted workflow `47650314855` captured the pre-drop state: the sandbox launcher runs as UID 0, with `CAP_SETUID` and `CAP_SETGID` in its effective and bounding masks, but `setresuid(65534)` is still rejected. This rules out a missing capability and points to the container's UID/GID mapping or another namespace transition constraint.

The failure-only launcher diagnostic now includes `/proc/self/uid_map` and `/proc/self/gid_map` alongside UID/GID, capability masks, and `NoNewPrivs`. The log remains bounded to 500 characters, is emitted only on Bubblewrap startup failure, and does not alter the generic API error or worker policy.

## Validation and limits

- The focused command regression passes and asserts that both map files are included in the launch diagnostic.
- The full local suite passed on the prior diagnostic version (249 passed, 23 skipped); the only new behavior here is additional failure-only map text.
- Hosted workflow `47650944151` reached the Compose probe but the diagnostic launcher had an escaping error (`SyntaxError: unterminated string literal`), so no map evidence was collected. Bend 137 fixes the generated Python string and adds a compile regression. The next run showed a full UID/GID map (`0 0 4294967295`), with both `CAP_SETUID` and `CAP_SETGID` effective, yet a separate `setpriv` exec still lost the ability to switch UID while `NoNewPrivs=1`.
- Bend 138 performs UID/GID transition and capability cleanup in the already-running trusted Python launcher before any further exec, avoiding the `setpriv` exec boundary.
- A fresh hosted Compose run must expose the actual maps and use them to choose whether UID 65534 is available in the container namespace. No identity mapping or privilege change is inferred before that evidence.

The persistent platform goal remains active. The worker boundary acceptance is still open.
