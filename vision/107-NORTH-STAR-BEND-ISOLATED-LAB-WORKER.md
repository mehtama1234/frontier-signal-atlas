# North Star Bend 107: Isolate Compose lab execution in a dedicated worker

The previous local Compose stack exposed an API path that could not complete a bubblewrap lab under Docker's default capability profile. The route correctly failed closed, but health and authentication checks alone could not prove that the full lab execution lifecycle worked. This bend closes that local runtime gap with a dedicated worker and an authenticated API smoke.

## Implementation

- Compose runs `lab-worker` with its own CPU, memory, and swap limits, a read-only root filesystem, a bounded no-exec `/tmp` tmpfs, and only a read-only `/repos` bind.
- The worker joins only the private internal RPC network. The backend is the only peer that can reach it; worker requests require a random token generated in the ignored mode-0600 local environment.
- The worker has no database URL, reviewer tokens, webhook secret, Fabric signing secret, backup key, or model-provider credentials. It validates source paths against the repository `labs/` directory before dispatch.
- Docker drops every default capability and adds only `SYS_ADMIN`, `NET_ADMIN`, `SETUID`, `SETGID`, `SETFCAP`, `SETPCAP`, and `DAC_READ_SEARCH`. The worker uses `seccomp=unconfined` because the host default profile blocks the nested namespace setup. Bubblewrap creates network, PID, IPC, and UTS namespaces, builds a temporary root with read-only runtime mounts, and mounts a staged source read-only. A minimal `setpriv` wrapper drops the capability bounding, inheritable, and ambient sets, switches to UID/GID 65534, and sets no-new-privileges before lab code runs.
- The backend worker client ignores proxy environment variables for its private service call. The sandbox sets the runtime shared-library path explicitly, keeps the interpreter environment minimal, and preserves execution and resource limits.
- The live Compose verifier checks the applied worker capability set, no-privilege setting, seccomp profile, root filesystem, repository mount, scratch tmpfs, internal-only network, absent credentials, unpublished API port, and resource limits.
- The generated local-auth smoke checks both configured principals, invalid-token rejection, then runs the first allowlisted lab through the public API. The API persists the tenant-owned execution record.

## Validation evidence

- Focused Compose isolation, worker API, and bootstrap regression suites: 18 passed.
- The sandbox boundary regression executed inside the built worker image: 1 passed. It verified UID/GID 65534, dropped provider secret, private network/PID/mount namespaces, read-only runtime, writable scratch only, and resource/process limits.
- `make -C platform validate`: passed.
- `docker compose -f platform/docker-compose.yml config --quiet`: passed.
- Live Compose worker verifier: passed across all five services.
- Live authenticated smoke: both local principals authenticated; an invalid credential was rejected; an allowlisted deterministic lab completed through the public API and isolated worker.
- The frontend image built as part of the full local Compose stack. The build reports the repository's existing npm audit findings; dependency remediation is outside this bend.

## Remaining boundary

This is evidence for the supported local Compose setup, not proof of production-grade sandboxing. The worker still runs with powerful Linux capabilities and an unconfined seccomp profile inside its container; those capabilities are needed for nested bubblewrap setup in this Cloud Docker runtime. The worker has no database/provider secrets and is reachable only over an internal network, while each lab process runs with all capabilities dropped and a private network namespace. Production still needs a reviewed host-level worker identity, stronger syscall policy, target-runtime smoke evidence, and independent network/escape testing. Only trusted repository labs should run in the local profile.

## Acceptance map

- [x] A dedicated Compose worker has bounded resources, no backend/provider credentials, read-only repository input, bounded scratch, and a private RPC route.
- [x] The worker requires an authenticated caller and rejects paths outside allowlisted repository labs.
- [x] The worker executes a real lab through the authenticated public API and records the tenant-owned result.
- [x] The live runtime verifier checks Docker's applied worker isolation profile.
- [ ] A production target supplies host-level worker identity and independently validated namespace, syscall, and network policy.

The local sandbox-runtime gap is closed; production deployment gates and the broader Atlas/Fabric/AgentOS feedback loop remain open. Keep the persistent platform goal active.
