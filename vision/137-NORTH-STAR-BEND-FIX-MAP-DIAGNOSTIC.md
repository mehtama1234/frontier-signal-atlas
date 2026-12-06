# North Star Bend 137: Fix the generated UID/GID map diagnostic

The first hosted run of Bend 136 failed before printing container ID maps because the launcher embedded a literal newline inside a Python string: `SyntaxError: unterminated string literal`. No UID/GID map evidence was collected.

The launcher now flattens `/proc/self/uid_map` and `/proc/self/gid_map` using `chr(10)` so the generated script remains valid. The regression compiles the exact inline launcher source as well as checking the two map fields are present.

## Validation and limits

- Focused launcher regression: 1 passed.
- The full suite passed before this small diagnostic correction (249 passed, 23 skipped); current changes are limited to diagnostic source generation and its compile assertion.
- Hosted workflow `47650944151` passed Studio and PostgreSQL recovery, but its Compose worker smoke failed on the malformed diagnostic before mapping evidence was available. A new hosted run is required.
- The corrected hosted run `47651547564` emitted full UID/GID maps (`0 0 4294967295`) and showed effective `CAP_SETUID`/`CAP_SETGID`; the separate `setpriv` exec still failed at UID transition with `NoNewPrivs=1`. Bend 138 removes that extra exec boundary.

The persistent platform goal remains active. This fixes observability only; the isolated worker boundary is still open.
