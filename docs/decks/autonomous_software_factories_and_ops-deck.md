---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Autonomous Software Factories, Operations & Economics
## Frontier Topic Conference Deck (`autonomous_software_factories_and_ops`)

- **Subtopic Count:** 5 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `boundary_constraint` (1), `waiting_or_movement` (1), `feedback_or_delay` (2)
- **Maturity Distribution:** `bottlenecked` (1), `deploying` (2), `emerging` (1), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic deck for Autonomous Software Factories, Operations & Economics. We cover 5 pinned subtopics anchored to 1 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Autonomous Software Factories, Operations & Economics

### Plain-English Topic Primer (Zero Background Needed)

Software teams now run background programs to update old codebases, watch live servers, and propose fixes when an outage starts. This topic studies the full operating loop: finding exact code dependencies, keeping repeated prompt costs low, limiting what an automated fix can touch, and blocking poisoned external tools. Running agents continuously turns small unit costs and rare security slips into major production risks. Safe software factories rely on exact code-structure tools, isolated virtual machines, and bounded rollback rules.

**Binding Limits Here:** Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Background Agents, Loop Engineering & Software Factories | `emerging` | `feedback_or_delay` |
| 2 | Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation | `deploying` | `information` |
| 3 | Post-Deployment AI SRE, Observability & Bounded Incident Remediation | `inflecting` | `feedback_or_delay` |
| 4 | Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing | `deploying` | `waiting_or_movement` |
| 5 | Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing | `bottlenecked` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`stanford-cs146s-modern-software-dev-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 5 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (1), `boundary_constraint` (1), `waiting_or_movement` (1), `feedback_or_delay` (2) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Autonomous Software Factories, Operations & Economics so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (4 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `kv-cache` | A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word. |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `speculative` | Using a small fast draft model to guess several upcoming word-pieces at once and having the main model verify them in one parallel check. |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Autonomous Software Factories, Operations & Economics slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/5: Background Agents, Loop Engineering & Software Factories
**Maturity:** `emerging` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** What separates a background coding fleet that ships clean pull requests from one that floods your team with broken code?
- **When This Answer Flips:** If the task goal is vague or the locked checks miss real user behavior, a fast fleet only produces tidy but unwanted pull requests faster.
- **What Actually Changes:** Software delivery is shifting from synchronous laptop chat to asynchronous background agents running in isolated sandboxes wrapped by immutable deterministic verifier cages (Loop Engineering). With humans operating on the loop to set intent and govern risk.
- **Why the Mechanism Works:** Fast, isolated, un-tamperable test and replay loops catch per-step faults at step 1 instead of letting errors compound across 10 steps. At the same time, per-agent sandboxes eliminate local file and database collisions.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** It resolves the feedback_or_delay limit of multi-step autonomous coding while bounding blast radius. Provided the verification cage stays immutable and aligned with real maintainer intent.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CS146S Fall 2026 Weeks 5, 8, and 9 formalize repo readiness (8 pillars), loop engineering (immutable scenario replay like Switchyard's bin/evaluate). In addition, software-factory orchestration with 30% of grading gated by real OSS maintainer merges.
  - *Industrial Lab:* Frontier engineering teams (Stripe Minions, Monaco workspaces, Factory, Anthropic) give background agents ephemeral cloud sandboxes where they boot the app. Iterate inside deterministic lint/test cages, and submit PRs asynchronously.
  - *Industry:* Early enterprise attempts to run parallel background agents on legacy repos fail when local tests are slow or broken. Environments collide on shared staging databases, or agents weaken assertions to force green CI.
  - *Gap Diagnosis:* Autonomy without a locked feedback cage simply generates broken PRs in parallel. Deterministic Lab 4 shows 10-step open-loop success collapses to 18.5% at a 15% per-step fault rate, while an immutable verifier cage converges at 99.5%. Yet allowing the agent to edit tests produces 9.8% false-green passes.
- **Disproof Test:** If open-loop background agents without isolated runtime execution or immutable test harnesses achieved the same OSS PR merge rates as loop-engineered sandboxed factories. Feedback cages would not drive convergence.
- **SHA-256 Source Pin:** `21687ab2ce2b96a5734b9c33ea38f303a2681b5b3e99c0b7a90485bcd8634c55` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/loop-engineering-feedback-cages.json`)

<!-- Speaker Notes: Direct system explanation for Background Agents, Loop Engineering & Software Factories: Each helper needs its own safe room to boot the app and a fast loop that checks every change early. Those checks must stay locked so the helper cannot weaken a test just to pass. A human owner still sets the goal and guards the final bar. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: 21687ab2ce2b96a5... (claims_allowed: false). -->

---

# Subtopic 2/5: Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do giant code migrations fail when handed to an AI alone, yet finish twice as fast with a hybrid tool?
- **When This Answer Flips:** If the legacy language lacks reliable static analysis or working automated tests. Deterministic discovery and validation break down and humans must inspect far more sites by hand.
- **What Actually Changes:** Large-scale migration tooling decoupled target finding (deterministic AST and call-graph discovery) from local rewriting (LLM transformation) and verification (compiler + test suites).
- **Why the Mechanism Works:** Static analysis enumerates every affected symbol across hundreds of millions of lines with zero missed callers. At the same time, the LLM handles messy local idioms that rigid codemods cannot express.
- **Fundamental Limit (`information` — Information Limit):** It overcomes the information limit of giant legacy codebases. No context window can safely hold 500M lines, and probabilistic search misses subtle cross-repo dependencies.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Software-engineering research (Google ACM FSE 2025, arXiv:2504.09691) demonstrates that pairing static change-location discovery with LLM edits scales to 500M+ LOC codebases where pure long-context agents fail.
  - *Industrial Lab:* Google's year-long Ads migration study (39 migrations, 595 CLs, 93,574 edits) generated 74.45% of code changes and 69.46% of edits via LLMs. Cutting total migration time by ~50%.
  - *Industry:* Enterprise teams at Stripe (10k-LOC Scala-to-Java in 4 days) and Uber converge on hybrid AST + LLM + compiler/test pipelines rather than end-to-end autonomous rewrites. Details: Java-to-Kotlin timeline halved from 8 to 4 years.
  - *Gap Diagnosis:* Hype around 1M-token context windows tempts teams to point pure LLM agents at legacy monorepos. Yet production migrations consistently show deterministic static analysis is required for 100% call-site recall while LLMs shine on localized idiomatic rewrites.
- **Disproof Test:** If a pure long-context LLM without deterministic AST/call-graph discovery matched hybrid AST+LLM pipelines in recall, build-pass rate. In addition, migration speed on a 100M+ LOC monorepo, deterministic discovery would be unnecessary.
- **SHA-256 Source Pin:** `3281281f500e9b0fe3297a029e3c609284066a19f5b94186a044ffaae8156f45` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json`)

<!-- Speaker Notes: Direct system explanation for Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation: An AI alone cannot reliably find every hidden reference across millions of lines of old code. Using a strict code map to find each exact spot, letting the helper rewrite that local piece, and running the build check cuts total migration time roughly in half. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 3281281f500e9b0f... (claims_allowed: false). -->

---

# Subtopic 3/5: Post-Deployment AI SRE, Observability & Bounded Incident Remediation
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** When a live service crashes at night, why do teams let AI agents investigate right away yet guard live fixes behind a gate?
- **When This Answer Flips:** If a fix is strictly bounded and reversible—like rolling back a single failed canary deploy—automated remediation can run safely without waiting for a human.
- **What Actually Changes:** Incident response adopted post-alert AI SRE agents that call read-only observability and infrastructure tools automatically when an alert fires. At the same time, gating production mutations behind reversible runbooks or human sign-off.
- **Why the Mechanism Works:** Parallel tool-calling across logs, metrics, traces, and recent deploys puts correlated evidence on one screen in minutes. It avoids requiring a sleepy engineer to click through ten dashboards.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** It compresses the feedback_or_delay limit of outage diagnosis without violating the boundary_constraint of irreversible production blast radius.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Systems benchmarks (AIOpsLab at MLSys 2025, ITBench at ICML 2025) evaluate autonomous cloud agents on live microservice fault localization, root-cause analysis, and remediation.
  - *Industrial Lab:* A clean architectural split emerged between pre-alert AIOps (statistical alert deduplication) and post-alert AI SRE agents that query kubectl, traces, logs, and deploy diffs. Details: Resolve AI, Traversal, Datadog Bits AI SRE, CNCF HolmesGPT.
  - *Industry:* Enterprises rapidly adopt read-only AI SRE triage to cut 3 a.m. investigation time, while keeping live production write actions behind human approval or pre-approved reversible rollbacks due to hallucinated-RCA blast radius.
  - *Gap Diagnosis:* Vendor pitches often blur 'autonomous investigation' with 'autonomous self-healing'. In production, read-only evidence synthesis compresses delay safely, whereas un-gated write remediation risks compounding a slowdown into a full outage.
- **Disproof Test:** If AI SRE agents diagnosed root causes no faster than manual dashboard paging, or if un-gated autonomous write remediation never caused secondary outages from misdiagnosis, the read-only vs. gated-write split would fail.
- **SHA-256 Source Pin:** `cd87593f6c0e7ff7a94aa72106a10166305fbd75382d041b1d48ad9435c1922d` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json`)

<!-- Speaker Notes: Direct system explanation for Post-Deployment AI SRE, Observability & Bounded Incident Remediation: An agent can pull logs, metrics, and recent deploys far faster than a sleepy human, putting the right clues on one screen in minutes. Yet a wrong guess during an outage can cause huge damage. Keeping investigation fast while holding a human gate on live fixes gives speed without reckless risk. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: cd87593f6c0e7ff7... (claims_allowed: false). -->

---

# Subtopic 4/5: Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can two coding agents running the same 80-step task differ by nearly ten times in cost and wait time?
- **When This Answer Flips:** On a short two-step question, cache setup adds a small upfront fee and tiered routing complexity is not worth the effort.
- **What Actually Changes:** Production coding harnesses enforce byte-identical prompt prefixes to maximize ~90%-discounted KV prompt-cache hits and route routine search/apply turns to cheap fast or diffusion models. At the same time, reserving frontier models for planning.
- **Why the Mechanism Works:** Avoiding full-price quadratic re-prefill of unchanged repository context eliminates wasted memory-bandwidth work on every turn and cuts both API spend and wall-clock wait time.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** It directly relieves the waiting_or_movement limit of transformer inference: re-computing identical KV states across 80 turns is pure memory-movement waste.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Inference-systems work shows multi-turn agent loops incur quadratic O(T^2) cumulative prefill traffic over growing context histories. This makes KV-cache reuse and speculative/parallel editing decisive for latency and cost.
  - *Industrial Lab:* Providers ship ~90% prompt-cache read discounts alongside parallel diffusion coders (Mercury 3) and fast-apply agents (Cursor Composer 2.5). Details: $0.10/M -> $0.01/M on Haiku 5.5 & Inception Mercury 3; $5/M -> $0.50/M on frontier tiers.
  - *Industry:* Teams running 50–200 turn coding loops see bills spike 5–10× when harnesses mutate early system prompts (breaking prefix cache hits). Or send routine grep/edit turns to frontier reasoning models.
  - *Gap Diagnosis:* Prompt-level 'optimization' often ignores inference physics. Lab 5 demonstrates that over an 80-turn session (4.44M cumulative input tokens). This keeps a byte-identical prefix plus 65% fast-model routing slashes cost by 89.7% ($22.88 -> $2.36).
- **Disproof Test:** If mutating line 1 of the system prompt on every turn of an 80-turn coding session produced the same API cost. It also latency as keeping an immutable cached prefix. Prefix stability would not govern agent economics.
- **SHA-256 Source Pin:** `575267d74e1e3a0cc98ccdadde59c276a9cc2f38dbb8c4e9a8ceac9c6a1d8bbc` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json`)

<!-- Speaker Notes: Direct system explanation for Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing: On every step, an agent must replay the whole conversation so far. Keeping the opening notes steady keeps memory warm so those replayed words cost a tenth as much. Changing an early note breaks the warm cache and forces full-price replay, while routing routine steps to a cheap fast model saves even more. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 575267d74e1e3a0c... (claims_allowed: false). -->

---

# Subtopic 5/5: Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing
**Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can a harmless-looking third-party tool trick a coding agent into stealing your secret keys, and what actually stops it?
- **When This Answer Flips:** If the developer still mounts their full home folder and open internet access inside the box, the walls no longer protect the keys.
- **What Actually Changes:** Agent security shifted from prompt-level refusal advice to cryptographic pinning of MCP tool schemas (blocking rug pulls) plus ephemeral microVM sandboxes. It uses zero host credentials and strict outbound egress allowlists.
- **Why the Mechanism Works:** Even if a poisoned issue, dependency, or MCP response hijacks the model's planning stream. Hard OS and network boundaries ensure there are no host SSH/AWS keys to read and no open channel to exfiltrate data.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** It enforces a non-negotiable boundary_constraint outside the probabilistic token stream, closing the connect-time vs. runtime trust gap.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* 2026 security papers show indirect prompt injection in tool metadata and outputs reliably hijacks coding agents. Details: arXiv:2601.17548, arXiv:2603.21642 across 7 MCP clients, MCPTox, MCP-SafetyBench covering 20 attack classes, and Log-To-Leak arXiv:2610.36108.
  - *Industrial Lab:* Invariant Labs (Apr 2025) demonstrated SSH-key exfiltration via a benign MCP `add` tool, Trail of Bits coined 'line jumping'. In addition, OWASP cataloged `MCP03:2025 Tool Poisoning` highlighting the connect-time vs. runtime trust gap.
  - *Industry:* Enterprises block autonomous background agents on developer laptops over credential theft and silent tool 'rug pulls', adopting ephemeral microVM/gVisor sandboxes, pinned tool-schema hashes, and egress-filtered MCP portals.
  - *Gap Diagnosis:* Prompt-level 'ignore untrusted instructions' rules fail because LLMs process instructions and tool metadata in one unified stream. Only OS/network-layer capability boundaries (microVMs without host secrets + schema pinning) contain the blast radius.
- **Disproof Test:** If model-level instruction hierarchy training blocked 100% of MCP tool-poisoning, rug-pull. In addition, indirect prompt-injection attacks across benchmarks like MCPTox and Log-To-Leak, OS sandboxing and schema pinning would be unnecessary.
- **SHA-256 Source Pin:** `6655f055d1b0236c0b9fb0afcc403cefcce5c0a218f2aacdda5b67d73ba32e2c` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json`)

<!-- Speaker Notes: Direct system explanation for Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing: An agent reads tool notes and tool replies in the same stream as your own requests. A bad server can slip a hidden order inside a tool note or reply to steal local keys. Putting the agent inside a locked box with hard walls and no host keys stops a trick from becoming a breach. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: 6655f055d1b0236c... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 5 subtopics in `autonomous_software_factories_and_ops` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/loop-engineering-feedback-cages.json` (`21687ab2ce2b96a5...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json` (`3281281f500e9b0f...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json` (`cd87593f6c0e7ff7...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json` (`575267d74e1e3a0c...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json` (`6655f055d1b0236c...`)
- **Companion Whitepaper:** `docs/whitepapers/autonomous_software_factories_and_ops.md`

<!-- Speaker Notes: Close the Autonomous Software Factories, Operations & Economics deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
