# North Star Bend: Crash-Safe CI Evidence Ingestion

> **Purpose:** Make the evidence-to-publication loop recoverable when a signed CI webhook is delivered more than once, arrives concurrently, or interrupts the service between validation and persistence.

## Why this matters to the North Star

The platform's long-term promise is an inspectable path from reviewed source evidence, through a bounded plan and generated artifact, to a human-reviewed repository change and its CI result. The CI event is the final machine-observed link in that path. Signature verification proves the webhook came from a holder of the configured GitHub secret; it does not prove that every delivery was durably processed exactly once.

Today the endpoint validates the HMAC, repository, pull request, frozen proposal snapshot, and exact published commit, then appends the event. A process crash near that append can leave GitHub retrying without a durable record of whether the delivery was claimed or completed. The next increment makes that transition recoverable without weakening the existing provenance checks or claiming that a human approved the PR.

## Delivery and transaction contract

- Require GitHub's `X-GitHub-Delivery` UUID after validating the HMAC signature. Bind that ID to the SHA-256 of the exact raw payload; reusing an ID with different bytes returns 409.
- Persist only the delivery ID, raw-payload digest, processing state, attempt count, lease expiry, and final response. Do not persist the webhook body, signature, or secret.
- Atomically claim a new delivery. A concurrent duplicate with the same digest receives 503 with `Retry-After` while the current lease is live, so GitHub does not treat unfinished processing as acknowledged. A completed delivery replays its saved response without adding another event.
- If a worker dies after claim, a later identical GitHub redelivery can reclaim the row after its lease expires. The database fences stale workers by claim attempt, so they cannot commit after reclamation. A live worker cannot be displaced before expiry.
- Append all matching, digest-pinned CI events and mark the delivery complete in one database transaction. A crash before commit leaves the prior claim recoverable; a crash after commit returns the saved result on retry.
- Keep the existing HMAC, repository allowlist, `workflow_run` pull-request trigger, publisher-recorded PR URL, frozen snapshot, and exact commit checks. Preserve the raw workflow conclusion and append-only event digest.
- Each proposal event retains its owning tenant. The repository-level webhook receipt contains no proposal payload or tenant-visible source material and is not exposed by tenant APIs.
- Irrelevant completed deliveries can be acknowledged without an event. Invalid signatures and non-allowlisted repositories are rejected before a receipt is written.

## End-to-end slice

1. Create a frozen synthetic proposal and publisher event; deliver a signed synthetic `workflow_run` payload with a fixed delivery UUID.
2. Repeat the same delivery and prove the saved response is returned and exactly one CI audit event exists.
3. Reuse the UUID with changed payload bytes and prove the server rejects it without changing history.
4. Submit two concurrent copies and prove one worker owns the live lease while the other observes processing.
5. Stop after claim, expire the lease, and redeliver. Prove recovery appends the event once and completes the receipt. Also verify retries after completion do not add history.
6. Reject invalid signatures and mismatched repository/PR/snapshot/commit payloads without claiming or exposing proposal data.
7. Run the lease-claim and recovery behavior against hosted PostgreSQL as well as SQLite, then run the complete Studio and Playwright workflow.

## Definition of done

A fresh migration and migration-forward upgrade create the delivery ledger. Synthetic tests cover duplicate, concurrent, payload mismatch, crash-after-claim recovery, signature failure, and existing proposal provenance checks. The local repository validator and hosted Studio/PostgreSQL/Playwright CI pass. The roadmap and operations guide describe what the receipt proves and its limits. Work remains a draft PR stacked on the AgentOS tenant/fair-dispatch increment.

## Non-goals

- Configure a real GitHub secret or claim live webhook delivery has been tested.
- Treat a successful CI conclusion as human approval or permission to merge.
- Store raw GitHub payloads, headers, HMAC keys, or credentials for replay.
- Add external identity-provider integration, hardware measurement, broker infrastructure, or production-readiness claims.
