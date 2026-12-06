# Bend 143: Accept only sandbox-mapped supplementary groups

## Finding

Hosted workflow `47657570352` successfully built the new user-namespace sandbox and reached the runtime probe, but the Studio suite failed its optional worker test because Bubblewrap reports five supplementary groups, each mapped to GID 65534. The local environment reports an empty group list. No privileged group ID was present.

## Change

The operator probe and local sandbox regression accept an empty supplementary-group list or any list whose entries all equal 65534. Other group IDs still fail. The end-state acceptance map records the same contract.

## Validation

- Focused worker command and sandbox tests: pending.
- Full backend suite on Bend 142: **250 passed, 22 skipped**; the hosted run's only backend failure was the supplementary-group count assertion.
- Hosted Compose boundary verification after this adjustment: pending.

## Acceptance

Hosted workflow `47658163179` passed Studio tests after the group assertion change, but Compose failed during Bubblewrap startup because `--disable-userns` tried to access `/proc/sys/user/max_user_namespaces` on a read-only proc mount. Bend 144 removes the optional flag while retaining the enclosing user namespace, capability drop, and `NoNewPrivs`. The persistent goal remains active.
