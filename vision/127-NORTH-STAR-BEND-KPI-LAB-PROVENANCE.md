# North Star Bend 127: Carry reviewed lab provenance into KPI investigations

Bend 126 made reviewed lab packet provenance inspectable from Labs history. The tenant-local KPI investigation still had no explicit way to connect an independently accepted lab packet to a separately reviewed measured planner outcome.

This bend adds a tenant-scoped, append-only relation between those existing records. Linking requires a valid KPI outcome and independent acceptance, plus a verified packet whose latest independent review accepts it for internal review. The link pins the packet archive/report/review, KPI outcome/review, actor, timestamp, and link digest. Operations renders both records' evidence labels and digest chain, with a deep link to the retained packet.

The relation is contextual provenance only. Deterministic lab simulation remains `deterministic_local_lab_simulation`; the KPI remains `local_measured_unattested`. Packet metrics do not become KPI inputs, change thresholds, resolve a follow-up, or authorize claims. SQLite/PostgreSQL migration triggers and ORM hooks make links append-only.

## Validation and limits

The focused migration, packet, and KPI suites passed (24 passed); the packet-link API regression passed independently (1 passed). `make -C platform validate`, the Next.js production build, and the seven-surface browser suite passed with zero console, page, or HTTP errors. The browser suite covered the surrounding packet-review, packet-to-disposition, and KPI-replan workflows; direct KPI-to-packet linking is covered by the authenticated API regression. SQLite migration and immutability checks passed; PostgreSQL trigger behavior was not exercised in this bend.

This bend does not establish external identity, archive authenticity, physical measurement, public claims, or production deployment. Packet selection currently uses the newest 20 tenant packets exposed by Operations; older retained packets are not selectable from this UI panel.

## Next gap

Close the remaining durable AgentOS lifecycle gaps against the charter acceptance map, then demonstrate the full fresh-checkout Watchlist/KPI-to-reviewed-Fabric-plan-to-measurement-to-resolution journey with strict tenant boundaries and recovery evidence.
