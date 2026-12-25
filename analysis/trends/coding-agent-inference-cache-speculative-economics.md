# Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `waiting_or_movement`

## Provenance

- **Trend ID**: `trend:coding-agent-inference-cache-speculative-economics`
- **Theme**: `autonomous_software_factories_and_ops`
- **Primary Anchor Source**: `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json` (`sha256: 575267d74e1e3a0c...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Inference-systems work shows multi-turn agent loops incur quadratic O(T^2) cumulative prefill traffic over growing context histories, making saved prompt memory reuse and speculative/parallel editing decisive for latency and cost.
- **Industrial Lab Signal**: Providers ship ~90% prompt-cache read discounts ($0.10/M -> $0.01/M on Haiku 5.5 & Inception Mercury 3; $5/M -> $0.50/M on frontier tiers) alongside parallel diffusion coders (Mercury 3) and fast-apply agents (Cursor Composer 2.5).
- **Industry Deployment Signal**: Teams running 50–200 turn coding loops see bills spike 5–10× when harnesses mutate early system prompts (breaking prefix cache hits) or send routine grep/edit turns to frontier reasoning models.
- **Gap Diagnosis**: Prompt-level 'optimization' often ignores inference physics: Lab 5 demonstrates that over an 80-turn session (4.44M cumulative input word pieces), keeping a byte-identical prefix plus 65% fast-model routing slashes cost by 89.7% ($22.88 -> $2.36).

## 5-Rung Why-Ladder

1. **What changed**: Production coding harnesses enforce byte-identical prompt prefixes to maximize ~90%-discounted KV prompt-cache hits and route routine search/apply turns to cheap fast or diffusion models while reserving frontier models for planning.
2. **Why it helps**: Avoiding full-price quadratic re-prefill of unchanged repository context eliminates wasted memory-bandwidth work on every turn and cuts both API spend and wall-clock wait time.
3. **Why that matters** (`waiting_or_movement`): It directly relieves the waiting_or_movement limit of modern sequence network inference: re-computing identical KV states across 80 turns is pure memory-movement waste.
4. **Simple picture**: A baker who keeps an oven preheated bakes 50 trays cheaply and fast, whereas turning the oven off and reheating from cold before every single cookie triples the gas bill and wait time.
5. **Disproof test**: If mutating line 1 of the system prompt on every turn of an 80-turn coding session produced the same API cost and latency as keeping an immutable cached prefix, prefix stability would not govern agent economics.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `replay`, `warm`, `break`, `cheap`, `steps`

**Question & purpose**: Why can two coding agents running the same 80-step task differ by nearly ten times in cost and wait time?

**Plain answer**: On every step, an agent must replay the whole conversation so far. Keeping the opening notes steady keeps memory warm so those replayed words cost a tenth as much. Changing an early note breaks the warm cache and forces full-price replay, while routing routine steps to a cheap fast model saves even more.

**What flips the answer**: On a short two-step question, cache setup adds a small upfront fee and tiered routing complexity is not worth the effort.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A librarian keeps your stack of reference books open on the study table all afternoon instead of reshelving and fetching every volume from the basement before each paragraph you write.

**What the analogy does not preserve**: A human reader can ignore a tiny timestamp added to page one without losing their place, whereas modern sequence network KV prompt caching is strictly prefix-based—mutating one early word piece invalidates the entire cached suffix.

**Transfer puzzle**: A custom coding agent injects `current_time` on line 1 of its system prompt every turn and uses a frontier model for every file read. Monthly bills jump 8x. What two fixes slash cost without hurting quality?

- **Strong**: Moves dynamic metadata out of the opening prefix to restore ~90% prompt-cache hits, and routes routine search/apply turns to a cheaper fast/diffusion model while keeping frontier models for planning.
- **Partial**: Routes routine turns to a cheaper model, but misses how line-1 timestamp mutation destroys prompt-cache prefix hits.
- **Misconception**: Assumes prompt caching works regardless of where dynamic per-turn fields are inserted.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `KV Prompt-Cache Prefix Stability` | Keeping opening notes steady so memory stays warm | Preserves ~90% input word-piece discounts across 50–200 turn coding sessions. |
| `Tiered & Diffusion Code Routing` | Sending routine steps to a cheap fast model | Pairs cheap parallel/diffusion coders (e.g., Mercury 3) or small models with frontier planners. |

**Course-Repo Anchors**:
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json`: Pins 2026 provider cache pricing, Mercury 3 / Haiku tiers, and Lab 5 ($22.88 -> $2.36) calculation.
- `stanford-course-concepts-research` — `analysis/lectures/cme295-01.md`: Grounds Saved Short-Term Memory reuse in modern sequence network memory-movement physics.

**Scope limits**: Pricing reflects public Nov 2026 provider rates and deterministic Lab 5 / Lab 8; real savings depend on cache TTL windows and turn pacing.
