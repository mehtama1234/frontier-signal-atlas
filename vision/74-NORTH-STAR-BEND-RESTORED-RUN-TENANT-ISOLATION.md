# Bend 74 — Verify restored-run tenant isolation in the browser

## North-star connection

Bend 73 joined backup restore with the operator view, but only demonstrated the owning tenant's successful read. Tenant-safe operations also require that a deep link to restored state discloses nothing to a different tenant. The backend already scopes run detail reads by tenant; the full-stack rehearsal should make that boundary observable from the operator surface.

## Shipped locally

- The browser rehearsal first opens the restored AgentOS run as its owner and confirms the verified history is present.
- It then connects through the isolated E2E credential adapter as another tenant and opens the same deep link.
- The different tenant receives `Unknown run`; the durable history panel is absent. The browser returns to the owning principal before the six-surface error-free journey begins, so the expected authorization `404` is not misclassified as an application error.

## Validation and limits

`python -m py_compile e2e/test_studio_v4_e2e.py` and `make e2e` pass. The full browser journey reports zero console, page, and HTTP errors after the isolated expected-denial probe. `make north-star-e2e` also passes (1 passed). Synthetic principals exercise the tenant map; this is not validation of an external identity provider.

## Next acceptance

Continue auditing the complete restored lifecycle for actor attribution and tenant isolation at each persisted boundary, then keep closing the remaining fresh-checkout end-state criteria. The persistent goal remains active.
