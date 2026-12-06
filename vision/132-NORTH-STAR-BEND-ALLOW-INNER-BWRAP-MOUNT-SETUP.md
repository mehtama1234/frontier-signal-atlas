# North Star Bend 132: Allow Bubblewrap to establish its inner mount namespace

The hosted Compose worker probe revealed the actual startup failure: `bwrap: Failed to make / slave: Permission denied`. Bubblewrap had its required Linux capabilities, but Docker's default AppArmor profile denied mount propagation setup before the sandbox could start.

The supported Compose lab-worker now opts out of the container-level AppArmor profile. This setting is narrowly assigned to `lab-worker`; the backend retains its default AppArmor policy. The worker still drops all capabilities by default and adds only the explicit Bubblewrap capability set, runs with a read-only root and repository bind, uses a constrained private `/tmp`, joins only the internal lab RPC network, has no published port, and has CPU/memory/swap ceilings. Within that worker, Bubblewrap applies per-run namespace separation, network isolation, a minimal read-only runtime, scratch-only writable space, resource limits, secret removal, and a privilege drop. The live Compose verifier now requires the AppArmor and seccomp settings expected to make that inner boundary possible.

This change removes Docker's additional AppArmor confinement from the worker container. It increases the impact if the worker service itself is compromised before Bubblewrap starts, so it is limited to the supported local Compose lane and does not establish production container policy. A hardened shared deployment should supply and verify a host-loaded AppArmor profile that permits only Bubblewrap's required mount and namespace operations.

## Validation and limits

- Compose worker security-profile tests pass (15 passed), including rejection when the AppArmor setting required for Bubblewrap is absent.
- The complete local platform suite passes (248 passed, 23 skipped); `make validate`, Python compilation, and `git diff --check` pass.
- Hosted workflow `47644591759` confirmed the root cause on the previous commit. A fresh Compose smoke on this bend must prove startup and the real worker boundary assertions pass; the previous CI status is failure evidence, not proof of the new policy.
- On the AppArmor change, hosted workflow `47645500468` passed startup and mount setup but found a follow-on UID-drop failure from `setpriv` (`setresuid failed: Operation not permitted`). Bend 133 moves the UID/GID and capability drop into Bubblewrap's user namespace rather than granting additional outer-container privileges.
- Local Compose image build still requires Docker trust for this environment's TLS-intercepting CA; hosted CI is the deployment-path verifier.

The persistent platform goal remains active. Isolated execution counts as closed only when the fresh hosted Compose smoke and the full lifecycle regression both pass.
