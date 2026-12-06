# North Star Bend 96: Bootstrap a local tenant-safe Compose demo

## North-star connection

Bends 94–95 made Compose settings configurable and added clean-hosted deployment smoke coverage, but a new local operator still had to hand-author multiple random secrets and a multi-principal access policy before the documented stack could exercise authenticated reviewer flows. Unavailable identity services should not block the local lifecycle, while local credentials must remain distinct from real identity.

## Shipped

- `make -C platform init-local` creates a random single-tenant version-2 Atlas policy with separate `local.admin` and `local.reviewer` principals, plus database, Fabric-signing, and GitHub-webhook secrets.
- It writes the Compose environment and bearer-token handoff to Git-ignored files with POSIX mode `0600` and never prints the token values.
- It refuses to overwrite existing files. The caller must move the existing files aside before rotating local credentials.
- README and operations guidance describe the local-only scope and the provider-free startup path.

## Validation and limits

A temporary-directory verification confirmed mode `0600`, distinct reviewer tokens in the same configured tenant, Compose interpolation of the generated policy/password, and overwrite refusal. No credential files were written into the checkout. The generated mapped identities do not prove natural-person identity or substitute for an identity provider. Hosted end-to-end validation of this bootstrap is pending; Bend 98 adds that generated credentials are exercised against the live Compose API in CI.

## Acceptance

- A fresh checkout can create local operator credentials and run authenticated core workflows without an external identity provider or provider key.
- Two different configured principals are available for independent review in one local-only tenant.
- Secrets remain ignored, private on disk, and out of command output and version control.
- Shared and production deployments still require their separately provisioned identity and secret-management controls.
