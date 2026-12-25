# Autonomous Software Factories, Operations & Economics

> **Topic ID:** `autonomous_software_factories_and_ops` | **Subtopics:** 5 | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`fc28aebe61e1019b8262d5c7411a3bad8bd84677d87404e3a625f6736eb3c413`)

## 1. Every Production AI Failure Hits One of Six Real Limits

### What You Need to Know First

Software teams now run background programs to update old codebases, watch live servers. Also, propose fixes when an outage starts. This topic studies the full operating loop: finding exact code dependencies, keeping repeated prompt costs low, limiting what an automated fix can touch. Also, blocking poisoned external tools. Running agents continuously turns small unit costs and rare security slips into major production risks. Safe software factories rely on exact code-structure tools, isolated virtual machines. Also, bounded rollback rules.

This whitepaper explains **Autonomous Software Factories, Operations & Economics** across **5 pinned frontier subtopics** in direct everyday language.
Each subtopic names the real problem, why simple fixes fail, what changes, which hard limit binds, and the disproof test.
Across this topic, the binding limits are: `information` (1), `boundary_constraint` (1), `waiting_or_movement` (1), `feedback_or_delay` (2).
Current maturity mix: `bottlenecked`: 1, `deploying`: 2, `emerging`: 1, `inflecting`: 1.

### Key Terms Used in This Guide

| Word or Term | Plain-English Meaning |
| --- | --- |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `speculative` | Using a small fast draft model to guess several upcoming word-pieces at once and having the main model verify them in one parallel check. |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |

### Core Problems and Solutions in This Area

| # | Subtopic | Maturity | Fundamental Limit | Course Anchor Repo | SHA-256 Pin |
| ---: | --- | --- | --- | --- | --- |
| 1 | Background Agents, Loop Engineering & Software Factories | `emerging` | `feedback_or_delay` | `stanford-cs146s-modern-software-dev-concepts-research` | `21687ab2ce2b` |
| 2 | Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation | `deploying` | `information` | `stanford-cs146s-modern-software-dev-concepts-research` | `3281281f500e` |
| 3 | Post-Deployment AI SRE, Observability & Bounded Incident Remediation | `inflecting` | `feedback_or_delay` | `stanford-cs146s-modern-software-dev-concepts-research` | `cd87593f6c0e` |
| 4 | Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing | `deploying` | `waiting_or_movement` | `stanford-cs146s-modern-software-dev-concepts-research` | `575267d74e1e` |
| 5 | Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing | `bottlenecked` | `boundary_constraint` | `stanford-cs146s-modern-software-dev-concepts-research` | `6655f055d1b0` |

## 2. Root Causes and Research-to-Production Reality

### 2.1 Background Agents, Loop Engineering & Software Factories

- **Maturity:** `emerging` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/loop-engineering-feedback-cages.json`
- **Source SHA-256:** `21687ab2ce2b96a5734b9c33ea38f303a2681b5b3e99c0b7a90485bcd8634c55`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** What separates a background coding fleet that ships clean pull requests from one that floods your team with broken code? Each helper needs its own safe room to boot the app and a fast loop that checks every change early. Those checks must stay locked so the helper cannot weaken a test just to pass. A human owner still sets the goal and guards the final bar.
2. **When This Answer Flips:** If the task goal is vague or the locked checks miss real user behavior, a fast fleet only produces tidy but unwanted pull requests faster.
3. **What Actually Changes & Step-by-Step Mechanism:** Software delivery is shifting from synchronous laptop chat to asynchronous background agents running in isolated sandboxes wrapped by immutable deterministic verifier cages (Loop Engineering). With humans operating on the loop to set intent and govern risk. Fast, isolated, un-tamperable test and replay loops catch per-step faults at step 1 instead of letting errors compound across 10 steps. Meanwhile, per-agent sandboxes eliminate local file and database collisions.
4. **The Hard Limit It Hits (`feedback_or_delay` — Feedback or Delay Limit):** Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. It resolves the feedback_or_delay limit of multi-step autonomous coding while bounding blast radius—provided the verification cage stays immutable and aligned with real maintainer intent.
5. **What Test Proves It Wrong (Disproof Test):** If open-loop background agents without isolated runtime execution. Or immutable test harnesses achieved the same OSS code update merge rates as loop-engineered sandboxed factories. Feedback cages would not drive convergence.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** CS146S Fall 2026 Weeks 5, 8. Also, 9 formalize repo readiness (8 pillars), loop engineering (immutable scenario replay like Switchyard's bin/evaluate). In addition, software-factory orchestration with 30% of grading gated by real OSS maintainer merges.
- **Industrial Lab:** Frontier engineering teams (Stripe Minions, Monaco workspaces, Factory, Anthropic) give background agents ephemeral cloud sandboxes where they boot the app. Iterate inside deterministic lint/test cages, and submit code updates asynchronously.
- **Industry:** Early enterprise attempts to run parallel background agents on legacy repos fail when local tests are slow or broken. Environments collide on shared staging databases, or agents weaken assertions to force green CI.
- **Gap Diagnosis:** Autonomy without a locked feedback cage simply generates broken code updates in parallel. Deterministic Lab 4 shows 10-step open-loop success collapses to 18.5% at a 15% per-step fault rate. Meanwhile, an immutable verifier cage converges at 99.5%. Yet allowing the agent to edit tests produces 9.8% false-green passes.

### 2.2 Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation

- **Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json`
- **Source SHA-256:** `3281281f500e9b0fe3297a029e3c609284066a19f5b94186a044ffaae8156f45`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why do giant code migrations fail when handed to an AI alone, yet finish twice as fast with a hybrid tool? An AI alone cannot reliably find every hidden reference across millions of lines of old code. Using a strict code map to find each exact spot, letting the helper rewrite that local piece, and running the build check cuts total migration time roughly in half.
2. **When This Answer Flips:** If the legacy language lacks reliable static analysis or working automated tests. Deterministic discovery and validation break down and humans must inspect far more sites by hand.
3. **What Actually Changes & Step-by-Step Mechanism:** Large-scale migration tooling decoupled target finding (deterministic AST and call-graph discovery) from local rewriting (AI language model transformation) and verification (compiler + test suites). Static analysis enumerates every affected symbol across hundreds of millions of lines with zero missed callers. Meanwhile, the AI language model handles messy local idioms that rigid codemods cannot express.
4. **The Hard Limit It Hits (`information` — Information Limit):** A system cannot recover a hidden fact that was never measured, or that was lost before the decision. It overcomes the information limit of giant legacy codebases: no context window can safely hold 500M lines. Also, probabilistic search misses subtle cross-repo dependencies.
5. **What Test Proves It Wrong (Disproof Test):** If a pure long-context AI language model without deterministic AST/call-graph discovery matched hybrid AST+AI language model pipelines in recall, build-pass rate. In addition, migration speed on a 100M+ LOC monorepo, deterministic discovery would be unnecessary.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Software-engineering research (Google ACM FSE 2025, arXiv:2504.09691) demonstrates that pairing static change-location discovery with AI language model edits scales to 500M+ LOC codebases where pure long-context agents fail.
- **Industrial Lab:** Google's year-long Ads migration study (39 migrations, 595 CLs, 93,574 edits) generated 74.45% of code changes and 69.46% of edits via AI language models. Cutting total migration time by ~50%.
- **Industry:** Enterprise teams at Stripe (10k-LOC Scala-to-Java in 4 days) and Uber converge on hybrid AST + AI language model + compiler/test pipelines rather than end-to-end autonomous rewrites. Details: Java-to-Kotlin timeline halved from 8 to 4 years.
- **Gap Diagnosis:** Hype around 1M-token context windows tempts teams to point pure AI language model agents at legacy monorepos. Yet production migrations consistently show deterministic static analysis is required for 100% call-site recall while AI language models shine on localized idiomatic rewrites.

### 2.3 Post-Deployment AI SRE, Observability & Bounded Incident Remediation

- **Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json`
- **Source SHA-256:** `cd87593f6c0e7ff7a94aa72106a10166305fbd75382d041b1d48ad9435c1922d`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** When a live service crashes at night, why do teams let AI agents investigate right away yet guard live fixes behind a gate? An agent can pull logs, metrics, and recent deploys far faster than a sleepy human, putting the right clues on one screen in minutes. Yet a wrong guess during an outage can cause huge damage. Keeping investigation fast while holding a human gate on live fixes gives speed without reckless risk.
2. **When This Answer Flips:** If a fix is strictly bounded and reversible—like rolling back a single failed canary deploy—automated remediation can run safely without waiting for a human.
3. **What Actually Changes & Step-by-Step Mechanism:** Incident response adopted post-alert AI SRE agents that call read-only observability and infrastructure tools automatically when an alert fires. At the same time, gating production mutations behind reversible runbooks or human sign-off. Parallel tool-calling across logs, metrics, traces. Also, recent deploys puts correlated evidence on one screen in minutes instead of requiring a sleepy engineer to click through ten dashboards.
4. **The Hard Limit It Hits (`feedback_or_delay` — Feedback or Delay Limit):** Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. It compresses the feedback_or_delay limit of outage diagnosis without violating the boundary_constraint of irreversible production blast radius.
5. **What Test Proves It Wrong (Disproof Test):** If AI SRE agents diagnosed root causes no faster than manual dashboard paging. Or if un-gated autonomous write remediation never caused secondary outages from misdiagnosis, the read-only vs. gated-write split would fail.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Systems benchmarks (AIOpsLab at MLSys 2025, ITBench at ICML 2025) evaluate autonomous cloud agents on live microservice fault localization, root-cause analysis, and remediation.
- **Industrial Lab:** A clean architectural split emerged between pre-alert AIOps (statistical alert deduplication) and post-alert AI SRE agents that query kubectl, traces, logs. Also, deploy diffs. Details: Resolve AI, Traversal, Datadog Bits AI SRE, CNCF HolmesGPT.
- **Industry:** Enterprises rapidly adopt read-only AI SRE triage to cut 3 a.m. investigation time, while keeping live production write actions behind human approval or pre-approved reversible rollbacks due to hallucinated-RCA blast radius.
- **Gap Diagnosis:** Vendor pitches often blur 'autonomous investigation' with 'autonomous self-healing'. In production, read-only evidence synthesis compresses delay safely, whereas un-gated write remediation risks compounding a slowdown into a full outage.

### 2.4 Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing

- **Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json`
- **Source SHA-256:** `575267d74e1e3a0cc98ccdadde59c276a9cc2f38dbb8c4e9a8ceac9c6a1d8bbc`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why can two coding agents running the same 80-step task differ by nearly ten times in cost and wait time? On every step, an agent must replay the whole conversation so far. Keeping the opening notes steady keeps memory warm so those replayed words cost a tenth as much. Changing an early note breaks the warm cache and forces full-price replay, while routing routine steps to a cheap fast model saves even more.
2. **When This Answer Flips:** On a short two-step question, cache setup adds a small upfront fee and tiered routing complexity is not worth the effort.
3. **What Actually Changes & Step-by-Step Mechanism:** Production coding harnesses enforce byte-identical prompt prefixes to maximize ~90%-discounted saved-memory prompt-cache hits. It also route routine search/apply turns to cheap fast or diffusion models. At the same time, reserving frontier models for planning. Avoiding full-price quadratic re-prefill of unchanged repository context eliminates wasted memory-bandwidth work on every turn and cuts both web interface spend and wall-clock wait time.
4. **The Hard Limit It Hits (`waiting_or_movement` — Waiting or Movement Limit):** Moving data across memory, wires, or physical distance takes real time and energy even when math is fast. It directly relieves the waiting_or_movement limit of transformer inference: re-computing identical saved-memory states across 80 turns is pure memory-movement waste.
5. **What Test Proves It Wrong (Disproof Test):** If mutating line 1 of the system prompt on every turn of an 80-turn coding session produced the same web interface cost. It also latency as keeping an immutable cached prefix. Prefix stability would not govern agent economics.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Inference-systems work shows multi-turn agent loops incur quadratic O(T^2) cumulative prefill traffic over growing context histories. This makes saved prompt memory reuse and speculative/parallel editing decisive for latency and cost.
- **Industrial Lab:** Providers ship ~90% prompt-cache read discounts alongside parallel diffusion coders (Mercury 3) and fast-apply agents (Cursor Composer 2.5). Details: $0.10/M -> $0.01/M on Haiku 5.5 & Inception Mercury 3. $5/M -> $0.50/M on frontier tiers.
- **Industry:** Teams running 50–200 turn coding loops see bills spike 5–10× when harnesses mutate early system prompts (breaking prefix cache hits). Or send routine grep/edit turns to frontier reasoning models.
- **Gap Diagnosis:** Prompt-level 'optimization' often ignores inference physics. Lab 5 demonstrates that over an 80-turn session (4.44M cumulative input tokens). This keeps a byte-identical prefix plus 65% fast-model routing slashes cost by 89.7% ($22.88 -> $2.36).

### 2.5 Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json`
- **Source SHA-256:** `6655f055d1b0236c0b9fb0afcc403cefcce5c0a218f2aacdda5b67d73ba32e2c`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** How can a harmless-looking third-party tool trick a coding agent into stealing your secret keys. Also, what actually stops it? An agent reads tool notes and tool replies in the same stream as your own requests. A bad server can slip a hidden order inside a tool note or reply to steal local keys. Putting the agent inside a locked box with hard walls and no host keys stops a trick from becoming a breach.
2. **When This Answer Flips:** If the developer still mounts their full home folder and open internet access inside the box, the walls no longer protect the keys.
3. **What Actually Changes & Step-by-Step Mechanism:** Agent security shifted from prompt-level refusal advice to cryptographic pinning of MCP tool schemas (blocking rug pulls) plus ephemeral microVM sandboxes. It uses zero host credentials and strict outbound egress allowlists. Even if a poisoned issue, dependency, or MCP response hijacks the model's planning stream. Hard OS and network boundaries ensure there are no host SSH/AWS keys to read and no open channel to exfiltrate data.
4. **The Hard Limit It Hits (`boundary_constraint` — Boundary Constraint):** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone. It enforces a non-negotiable boundary_constraint outside the probabilistic token stream, closing the connect-time vs. runtime trust gap.
5. **What Test Proves It Wrong (Disproof Test):** If model-level instruction hierarchy training blocked 100% of MCP tool-poisoning, rug-pull. In addition, indirect prompt-injection attacks across benchmarks like MCPTox and Log-To-Leak, OS sandboxing and schema pinning would be unnecessary.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** 2026 security papers show indirect prompt injection in tool metadata and outputs reliably hijacks coding agents. Details: arXiv:2601.17548, arXiv:2603.21642 across 7 MCP clients, MCPTox, MCP-SafetyBench covering 20 attack classes, and Log-To-Leak arXiv:2610.36108.
- **Industrial Lab:** Invariant Labs (Apr 2025) demonstrated SSH-key exfiltration via a benign MCP `add` tool, Trail of Bits coined 'line jumping'. In addition, OWASP cataloged `MCP03:2025 Tool Poisoning` highlighting the connect-time vs. runtime trust gap.
- **Industry:** Enterprises block autonomous background agents on developer laptops over credential theft and silent tool 'rug pulls', adopting ephemeral microVM/gVisor sandboxes, pinned tool-schema hashes, and egress-filtered MCP portals.
- **Gap Diagnosis:** Prompt-level 'ignore untrusted instructions' rules fail because AI language models process instructions and tool metadata in one unified stream. Only OS/network-layer capability boundaries (microVMs without host secrets + schema pinning) contain the blast radius.

## 3. University Course Foundations & Source Files

| Subtopic | Anchor Repository | Anchor Path | SHA-256 Hash |
| --- | --- | --- | --- |
| Background Agents, Loop Engineering & Software Factories | `stanford-cs146s-modern-software-dev-concepts-research` | `analysis/why-ladder/loop-engineering-feedback-cages.json` | `21687ab2ce2b96a5734b9c33ea38f303a2681b5b3e99c0b7a90485bcd8634c55` |
| Large-Scale Legacy Migrations: Hybrid AST Discovery + AI language model Transformation | `stanford-cs146s-modern-software-dev-concepts-research` | `analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json` | `3281281f500e9b0fe3297a029e3c609284066a19f5b94186a044ffaae8156f45` |
| Post-Deployment AI SRE, Observability & Bounded Incident Remediation | `stanford-cs146s-modern-software-dev-concepts-research` | `analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json` | `cd87593f6c0e7ff7a94aa72106a10166305fbd75382d041b1d48ad9435c1922d` |
| Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing | `stanford-cs146s-modern-software-dev-concepts-research` | `analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json` | `575267d74e1e3a0cc98ccdadde59c276a9cc2f38dbb8c4e9a8ceac9c6a1d8bbc` |
| Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing | `stanford-cs146s-modern-software-dev-concepts-research` | `analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json` | `6655f055d1b0236c0b9fb0afcc403cefcce5c0a218f2aacdda5b67d73ba32e2c` |

## 4. What This Document Does Not Show

- **Review Status (`claims_allowed: false`):** All subtopics stay in `draft_awaiting_meaning_review` status until a human completes Meaning Review.
- **Scope Boundary:** This document reports only pinned fields in `frontier-landscape.json`. It does not invent benchmark numbers, hardware timings, or live deployment metrics.
- **Transfer Boundary:** Each mechanism holds only when its stated condition is met. Run the listed disproof test before relying on it in production.

---

Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)
