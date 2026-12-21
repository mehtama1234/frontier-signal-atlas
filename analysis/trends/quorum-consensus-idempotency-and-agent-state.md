# Majority-Vote Consensus, Idempotency Keys & Linearizable Agent State

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `information`

## Provenance

- **Trend ID**: `trend:quorum-consensus-idempotency-and-agent-state`
- **Theme**: `distributed_consensus_parallel_silicon_and_production_ai`
- **Primary Anchor Source**: `mit-65840-distributed-systems-concepts-research/analysis/why-ladder/raft-majority-quorum-split-brain.json` (`sha256: 311e8eda33b8d503...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: MIT 6.5840 (6.824) proves that unreliable networks make dropped requests indistinguishable from dropped replies—requiring majority quorums for split-brain safety, idempotency keys for safe retries, and 2PC/Raft for atomic multi-shard commits.
- **Industrial Lab Signal**: Agent-runtime teams (durable execution engines, MCP tool gateways) adopt idempotent tool-call keys and replicated state logs so long-running multi-step agents survive crashes without double-charging or corrupting state.
- **Industry Deployment Signal**: Production AI agents retrying timed-out billing, email, or ticket APIs without idempotency keys routinely execute duplicate side effects—repeating classic 1990s distributed-systems failures inside modern LLM loops.
- **Gap Diagnosis**: Agent frameworks treat tool calls like reliable local Python functions and add naive retry loops, violating MIT 6.5840 at-most-once semantics and triggering duplicate external actions under network timeouts.

## 5-Rung Why-Ladder

1. **What changed**: Durable agent and storage runtimes attach unique idempotency keys to every side-effecting call and commit shared state through majority-majority-vote replicated logs (Raft).
2. **Why it helps**: Unique request IDs let servers return cached results on retries instead of executing twice, while overlapping majority quorums make split-brain rival leaders impossible.
3. **Why that matters** (`information`): Over real networks, a lost reply looks identical to a lost request, and a cable cut looks identical to a crashed server.
4. **Simple picture**: Writing a unique check number on every bank check so mailing a photocopy twice never pays twice, and needing 3 of 5 board votes so two split rooms cannot pass rival rules.
5. **Disproof test**: If a server wipes its deduplication table after a crash before clients finish retrying, duplicate charges execute a second time.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `stamp`, `retry`, `twice`, `half`, `safe`

**Question & purpose**: Why do simple retry loops in AI agents and cloud apps cause double charges, and how do servers agree without split-brain?

**Plain answer**: When a reply drops over a network, the caller cannot tell whether the job ran or never arrived. Stamping every request with a unique ID lets the server hand back the saved answer on any retry instead of running twice. Requiring more than half of servers to agree guarantees rival halves never split the record, keeping state safe.

**What flips the answer**: If a server forgets its stamp table across a reboot—or if more than half the servers crash—safety or availability breaks until state is recovered.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A concert hand stamp preventing double admission combined with a parliament quorum rule preventing two rival committees from passing conflicting laws.

**What the analogy does not preserve**: Network partitions also trade off speed-of-light waiting: guaranteed fresh global reads pay cross-region round-trip latency compared to fast local copies.

**Transfer puzzle**: An autonomous support agent issues refunds via an HTTP API and retries after a 5-second timeout. During a brief network blip, 14 customers receive double refunds. What protocol change fixes this permanently?

- **Strong**: Adds a client-generated idempotency key per refund intent persisted durably in the server's deduplication table (atomically with the refund write) to enforce at-most-once execution.
- **Partial**: Suggests increasing the HTTP timeout to 30 seconds without solving the lost-reply ambiguity.
- **Misconception**: Thinks TCP delivery guarantees prevent application-level duplicate execution across timeouts and retries.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `At-most-once idempotency key` | Unique request stamp cached durably by the server so retries never execute twice | Essential safety primitive for every side-effecting AI agent tool. |
| `Raft majority quorum` | Requiring >N/2 votes so any two winning groups overlap and prevent split-brain | Provides fault-tolerant linearizable state across crashes and partitions. |

**Course-Repo Anchors**:
- `mit-65840-distributed-systems-concepts-research` — `analysis/why-ladder/raft-majority-quorum-split-brain.json`: Pins MIT 6.5840 majority-quorum split-brain lab.
- `mit-65840-distributed-systems-concepts-research` — `analysis/why-ladder/idempotency-and-duplicate-rpc-detection.json`: Pins MIT 6.5840 40%-reply-loss duplicate-charge lab.

**Scope limits**: Grounded in MIT 6.5840; crash-stop consensus assumes non-malicious servers and requires cross-region RTT for linearizable freshness.
