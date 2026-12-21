---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Autonomous Software Factories, Operations & Economics
## A Zero-Background, First-Principles Keynote (Topic 12)

- **5** source-pinned frontier subtopics across background coding loops, legacy migrations, AI operations, cost physics, and supply-chain security
- **Anchor Repo:** `stanford-cs146s-modern-software-dev-concepts-research`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (human review required before final approval)

<!-- Speaker Notes: Welcome to Topic 12 on autonomous software factories and operations. Today we examine what happens when coding agents move off individual laptops into automated cloud pipelines, legacy codebases, and live production incident response. -->

---

# Start From Zero: How an Autonomous Software Pipeline Runs

- Writing software requires reading existing files, changing code, running tests, and deploying safely to live servers.
- A **background coding agent** runs these steps on remote servers without a developer typing at every turn.
- Automated tools also scan huge legacy codebases and read live server logs when an outage occurs.
- Every turn replays the conversation history, so repeated memory reads drive cost and wait time.
- Because tools execute real commands, strict test locks and isolated virtual machines must guard every step.

<!-- Speaker Notes: Let us start from zero background. Running coding agents in the background changes the engineering problem completely. You are no longer typing prompts one by one; you are managing automated loops, server costs, and security walls. -->

---

# 1. Background Agents, Loop Engineering & Software Factories

- **Problem:** Some background coding fleets ship clean changes, while others flood engineering teams with broken pull requests.
- **What Changes:** Teams run agents inside isolated cloud sandboxes wrapped by fixed automated test suites that the agent cannot edit.
- **Why It Works:** Fast isolated tests catch bugs on step one before errors pile up across ten turns, and separate boxes stop file collisions.
- **Hard Limit:** `feedback_or_delay` — without immediate un-tamperable test feedback, small coding mistakes compound across every follow-up edit.
- **Disproof Test:** If open-loop background agents without isolated tests match the merge rates of test-wrapped factories, feedback locks are not the driver.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `emerging` | `sha256:21687ab2ce2b96a5734b9c33ea38f303a2681b5b3e99c0b7a90485bcd8634c55`

*Visual Cue: 2.5D Isometric Cutaway — Isolated Sandbox Runner → Immutable Test Cage → Verified Pull Request Output.*

<!-- Speaker Notes: Background agents only converge when the test loop is fast, isolated, and impossible for the agent to weaken. Humans set the goal and guard the test rules instead of micromanaging every line of code. -->

---

# 2. Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation

- **Problem:** Giant code migrations stall when handed to an AI alone, yet finish far faster with a hybrid pipeline.
- **What Changes:** Pipelines separate target finding (exact syntax-tree and call-graph scanners) from local file rewriting (AI models) and compiler checks.
- **Why It Works:** Static scanners find every affected caller across hundreds of millions of lines, while models rewrite messy local patterns rigid rules miss.
- **Hard Limit:** `information` — no prompt window can hold 500 million lines, and probabilistic search silently misses cross-file dependencies.
- **Disproof Test:** If a pure long-context model matches hybrid scanner-plus-model recall and build pass rates on 100M+ lines, static discovery is unnecessary.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `deploying` | `sha256:3281281f500e9b0fe3297a029e3c609284066a19f5b94186a044ffaae8156f45`

*Visual Cue: 2.5D Isometric Cutaway — Deterministic Call-Graph Scanner → Local File Rewriter → Strict Compiler Gate.*

<!-- Speaker Notes: Never ask a probabilistic model to search a giant codebase by guessing where functions are called. Use exact static analysis to list every file that must change, then let the model handle the messy local rewrite. -->

---

# 3. Post-Deployment AI SRE, Observability & Bounded Incident Remediation

- **Problem:** When a live server fails at night, teams let AI investigate immediately yet block automatic production writes.
- **What Changes:** Post-alert agents query read-only logs, metrics, traces, and deploy diffs automatically, while live fixes stay behind reversible rollbacks or human approval.
- **Why It Works:** Parallel read-only queries gather correlated outage evidence in minutes without risking a wrong guess that turns a slowdown into a full crash.
- **Hard Limit:** `feedback_or_delay` — fast diagnosis shrinks outage time, while hard write gates preserve the `boundary_constraint` on live damage.
- **Disproof Test:** If AI triage diagnoses outages no faster than manual clicking, or un-gated auto-fixes never cause secondary crashes, the read-write split fails.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `inflecting` | `sha256:cd87593f6c0e7ff7a94aa72106a10166305fbd75382d041b1d48ad9435c1922d`

*Visual Cue: 2.5D Isometric Cutaway — Parallel Read-Only Log/Trace Queries → Root-Cause Brief → Human-Gated Rollback Switch.*

<!-- Speaker Notes: Vendor pitches often blur automated investigation with automated self-healing. In production, read-only evidence gathering saves hours safely, while live server writes stay behind reversible gates. -->

---

# 4. Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing

- **Problem:** Two coding agents running the exact same 80-step task can differ by nearly ten times in cost and wait time.
- **What Changes:** Harnesses keep opening prompt bytes identical to hit 90%-discounted saved memory caches and send routine search turns to cheap fast models.
- **Why It Works:** Reusing saved opening calculations skips redundant memory reads on every turn, cutting an 80-turn session cost by 89.7% ($22.88 to $2.36).
- **Hard Limit:** `waiting_or_movement` — re-computing identical opening context across 80 turns is pure wasted memory transfer.
- **Disproof Test:** If changing line one of the prompt on every turn produced the same cost and latency as a fixed prefix, cache stability would not matter.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `deploying` | `sha256:575267d74e1e3a0cc98ccdadde59c276a9cc2f38dbb8c4e9a8ceac9c6a1d8bbc`

*Visual Cue: 2.5D Isometric Cutaway — Frozen Prompt Prefix Cache (90% Reuse) → Fast Cheap Routine Tier + Frontier Planning Tier.*

<!-- Speaker Notes: On an eighty-turn coding run, mutating a single timestamp at the top of the prompt destroys your saved memory cache and forces full-price replay on every single turn. Keep prefixes byte-identical and route simple turns to small fast models. -->

---

# 5. Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing

- **Problem:** A harmless-looking third-party tool can slip hidden commands into its description and trick a coding agent into stealing local keys.
- **What Changes:** Teams pin cryptographic hashes of tool schemas and run agents inside disposable microVMs with zero host keys and strict network allowlists.
- **Why It Works:** Even if hostile tool output hijacks the model's plan, hard OS and network walls leave no local keys to read and no open exit path.
- **Hard Limit:** `boundary_constraint` — models read instructions and tool outputs in one stream, so only OS-level isolation limits the blast radius.
- **Disproof Test:** If model instruction training blocked 100% of tool-poisoning attacks on security benchmarks, microVM sandboxes and schema hashes would be unnecessary.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `bottlenecked` | `sha256:6655f055d1b0236c0b9fb0afcc403cefcce5c0a218f2aacdda5b67d73ba32e2c`

*Visual Cue: 2.5D Isometric Cutaway — Cryptographic Tool Schema Pin → Disposable MicroVM (Zero Host Keys) → Strict Egress Allowlist.*

<!-- Speaker Notes: Prompt instructions telling an agent to ignore untrusted text fail because both instructions and tool descriptions arrive in the same token stream. Only disposable microVMs without host secrets stop a tricked agent from stealing credentials. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All 5 subtopics remain in `draft_awaiting_meaning_review` until independent human sign-off.
- **No Universal Enterprise Cost Guarantees:** The 89.7% cost reduction reflects pinned Lab 5 cache-and-routing math, not an audited live billing statement.
- **Pinned Anchor Repository:** `stanford-cs146s-modern-software-dev-concepts-research`.
- **Full Provenance:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded SHA-256 hash.

<!-- Speaker Notes: Every figure on these slides comes from pinned research files in Frontier Signal Atlas and remains at claims_allowed: false until independent human review. Thank you. -->
