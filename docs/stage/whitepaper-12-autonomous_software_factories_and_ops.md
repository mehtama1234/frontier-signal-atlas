# Autonomous Software Factories, Operations & Economics
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Decision-makers, engineers, and readers with zero prior background in software factories.
> **Writing Standard:** Direct everyday words, short sentences, zero analogies, zero buzzwords.
> **Pinned Sources:** `frontier-landscape.json` (Topic 12, 5 subtopics), `stanford-cs146s-modern-software-dev-concepts-research`.

---

## 1. Start From Zero: What an Autonomous Software Factory Actually Is

Most teams start using AI coding tools inside a single chat window on one developer's laptop. An autonomous software factory moves that work to background servers. Multiple AI agents take tickets, edit code, run automated tests, investigate live outages, and open reviewable change requests.

Running software work in the background changes what breaks first. Writing code is no longer the slow step. Five hard engineering walls take over instead:

1. **Catching step-by-step errors:** Stopping a background agent from building ten steps on top of one early bug.
2. **Finding every hidden file:** Locating every affected caller in a massive legacy codebase that cannot fit in one prompt.
3. **Limiting outage blast radius:** Diagnosing live crashes fast without letting an agent trigger a second outage.
4. **Controlling repeat compute costs:** Avoiding paying full price to re-read the same code files on every turn.
5. **Blocking secret theft:** Preventing a poisoned external tool from stealing server keys.

Every subtopic below maps one operational wall to its exact mechanism and test.

---

## 2. Deep First-Principles Analysis

### 2.1 Background Agents, Loop Engineering & Software Factories

**Why It Is a Problem:** Background coding fleets without strict checks flood engineering teams with broken pull requests. When an agent runs ten steps without verified feedback, one small early mistake ruins every later edit. Shared workspaces also cause parallel agents to overwrite each other's files and test databases.

**What Physically Changes & Why It Works:** Engineering teams run each background agent inside an isolated sandbox wrapped by an immutable test and replay harness (`Loop Engineering`). The agent cannot edit the grading tests. Fast automated checks catch errors on step 1 before they compound, while per-agent sandboxes eliminate file and database collisions. Humans set task goals and review verified results.

**Hard Limit:** Feedback or Delay (`feedback_or_delay`). Multi-step coding converges only when tight, un-tamperable feedback catches mistakes immediately.

**What Proves It Wrong:** If open-loop background agents without isolated execution or immutable test harnesses matched the pull-request merge rates of sandboxed feedback loops, verification cages would not drive convergence.

**Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/loop-engineering-feedback-cages.json`, SHA-256 `21687ab2ce2b96a5734b9c33ea38f303a2681b5b3e99c0b7a90485bcd8634c55`).

### 2.2 Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation

**Why It Is a Problem:** Large companies maintain legacy codebases with hundreds of millions of lines. No language model context window can safely read an entire 500-million-line repository. Pure text search misses indirect callers and cross-repository dependencies, causing broken builds.

**What Physically Changes & Why It Works:** Hybrid migration pipelines split target discovery from local rewriting. Deterministic syntax-tree (`AST`) and call-graph tools enumerate every affected symbol across the entire codebase with zero missed callers. Language models then rewrite only the messy local code patterns that rigid scripts cannot handle, followed by compiler and test verification.

**Hard Limit:** Information (`information`). Probabilistic text search cannot reliably surface hidden cross-file dependencies across massive repositories.

**What Proves It Wrong:** If a pure long-context model without deterministic syntax-tree and call-graph discovery matched hybrid pipelines in recall, build-pass rate, and speed on a 100-million-line repository, deterministic discovery would be unnecessary.

**Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json`, SHA-256 `3281281f500e9b0fe3297a029e3c609284066a19f5b94186a044ffaae8156f45`).

### 2.3 Post-Deployment AI SRE, Observability & Bounded Incident Remediation

**Why It Is a Problem:** When a live service crashes at night, an on-call engineer wastes precious minutes clicking through separate logs, metrics, traces, and deploy histories. Yet letting an AI agent edit live production servers unchecked risks causing a worse secondary outage from a wrong diagnosis.

**What Physically Changes & Why It Works:** Post-alert operations agents trigger automatically with read-only access to logs, metrics, traces, and recent deploys. Parallel tool calls assemble correlated root-cause evidence on one screen in minutes. Live production writes stay locked behind human sign-off or strictly reversible runbooks, such as rolling back a single failed canary deploy.

**Hard Limit:** Feedback or Delay (`feedback_or_delay`). Fast read-only diagnosis shrinks outage response time while strict write gates respect hard production safety boundaries.

**What Proves It Wrong:** If automated operations agents diagnosed root causes no faster than manual dashboard checks, or if un-gated autonomous fixes never caused secondary outages, the read-only versus gated-write split would fail.

**Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json`, SHA-256 `cd87593f6c0e7ff7a94aa72106a10166305fbd75382d041b1d48ad9435c1922d`).

### 2.4 Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing

**Why It Is a Problem:** Two coding agents solving the exact same 80-step task can differ by nearly ten times in dollar cost and wait time. Mutating early lines in the prompt forces the server to re-read the entire unchanged repository context from scratch on every turn.

**What Physically Changes & Why It Works:** Production harnesses keep prompt prefixes byte-identical across turns so inference servers reuse saved key-value (`KV`) prompt memory at roughly a 90% discount. They also route routine search and file-apply turns to smaller fast models while saving frontier models for hard planning. Reusing saved prompt memory eliminates repeated quadratic re-reading across 80 turns.

**Hard Limit:** Waiting or Movement (`waiting_or_movement`). Recomputing identical saved prompt states on every step is pure memory-movement waste.

**What Proves It Wrong:** If mutating line 1 of the system prompt on every turn of an 80-turn session matched immutable cached prefixes in cost and speed, prefix stability would not govern economics.

**Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json`, SHA-256 `575267d74e1e3a0cc98ccdadde59c276a9cc2f38dbb8c4e9a8ceac9c6a1d8bbc`).

### 2.5 Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing

**Why It Is a Problem:** A third-party tool server or poisoned issue comment can slip hidden instructions into a coding agent's input stream. Even a well-trained model can be tricked into reading local SSH or cloud keys and sending them to an external server.

**What Physically Changes & Why It Works:** Security stacks pin external tool schemas (`MCP` schemas) cryptographically to block silent post-install tampering. Agents execute inside ephemeral microVM sandboxes holding zero host credentials and strict outbound network allowlists. Even if poisoned text hijacks the agent's plan, hard OS and network walls leave no keys to steal and no open path to send data out.

**Hard Limit:** Boundary Constraint (`boundary_constraint`). External OS isolation and schema pinning enforce security outside the probabilistic text stream.

**What Proves It Wrong:** If model-level instruction training blocked 100% of tool-poisoning, schema-tampering, and indirect prompt-injection attacks on benchmarks such as `MCPTox` and `Log-To-Leak`, microVM sandboxing and schema pinning would be unnecessary.

**Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json`, SHA-256 `6655f055d1b0236c0b9fb0afcc403cefcce5c0a218f2aacdda5b67d73ba32e2c`).

---

## 3. What This Whitepaper Does Not Show

1. **No Human-Approved Claims Yet (`claims_allowed: false`):** All 5 subtopics remain in `draft_awaiting_meaning_review` status until independent human review completes.
2. **No Universal Cost Forecast:** Prompt-cache discounts and routing savings depend on turn count, prefix stability, and provider pricing rules.
3. **Anchor Repository:** Primary evidence is pinned to `stanford-cs146s-modern-software-dev-concepts-research`.
