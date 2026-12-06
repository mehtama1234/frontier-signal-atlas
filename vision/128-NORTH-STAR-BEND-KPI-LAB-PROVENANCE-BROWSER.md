# North Star Bend 128: Operate KPI-to-lab provenance end to end

Bend 127 added the tenant-scoped provenance link and its Operations control, but only the write API was exercised end to end. A browser flow exposed a read projection defect: the link digest was stored and verified, and the creation response returned it, but KPI listing omitted `link_sha256`, which caused the Operations card to fail while rendering the pinned chain.

The KPI listing now returns the computed link digest alongside the separately pinned packet, packet review, KPI outcome, and KPI review digests. The clean-checkout browser flow now creates and independently reviews a synthetic lab packet with separate principals, links it to an accepted local KPI outcome through Operations, verifies the packet deep link and both evidence labels, and checks the integrity-valid persisted readback. The browser suite covers the same Atlas → Fabric → AgentOS → KPI reopening path after this link is created.

The packet and KPI evidence classes remain separate. Synthetic audit data is used only for local workflow proof. No KPI metric is derived from lab simulation.

## Validation and limits

All seven Studio browser surfaces pass with zero console, page, or HTTP errors. Focused migration, packet, and KPI tests pass (22 passed in the latest migration/packet run; the direct link regression was included in the previous 24-test run). `make validate`, the production frontend build, Python compilation, and `git diff --check` pass. An optional PostgreSQL trigger regression was added; it is skipped locally because this workspace has no `TEST_POSTGRES_URL`, so PostgreSQL trigger execution remains CI evidence to collect.

This establishes the UI and SQLite-backed local path only. It does not attest a natural-person identity, synthetic packet truth, physical hardware performance, public claim eligibility, or production deployment.
