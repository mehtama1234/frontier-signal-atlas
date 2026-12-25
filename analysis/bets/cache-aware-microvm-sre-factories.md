# Prefix-Stable, MicroVM-Sandboxed Background Agent & AI-SRE Pipelines

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `waiting_or_movement` × `feedback_or_delay`

**Hypothesis**: Combining byte-identical KV prompt-cache prefixes + tiered fast-model routing with ephemeral microVM sandboxes (pinned MCP schemas, zero host secrets) cuts multi-turn factory & AI-SRE run costs by >80% while eliminating credential-exfiltration blast radius.

**Why this is white space**: Teams optimize either inference cost (ad-hoc model switching that breaks KV prefix caches) or security (blocking agents entirely) without co-designing prefix stability, tiered routing, and capability-bounded sandboxes.

**Course mechanisms bounding the bet**:
- `stanford-cs146s-modern-software-dev-concepts-research` — **Quadratic O(T^2) uncached loop replay vs. 90% prefix-state cache discount & OWASP MCP03:2025 connect-vs-runtime trust gap**: Early-prefix mutation destroys cache hits across 80+ turns, while un-pinned tool schemas allow silent rug-pull exfiltration.
- `stanford-course-concepts-research` — **Long-context attention KV memory-movement wall**: Re-prefilling unchanged repository text units on every turn is strictly memory-bandwidth bound.

**2-Week Falsifiable Prototype**: Instrument an 80-turn coding/RCA harness with (A) dynamic line-1 metadata & direct host execution vs. (B) immutable cached prefix, 65% fast-model search routing, schema-hash pinning, and ephemeral container with egress allowlist; measure $/task, latency, and simulated MCP rug-pull containment.

**Kill Criteria (Disproof Test)**: Kill the bet if tiered routing degrades task solve rate by >5 percentage points or if microVM cold-start latency adds >30 seconds per turn.
