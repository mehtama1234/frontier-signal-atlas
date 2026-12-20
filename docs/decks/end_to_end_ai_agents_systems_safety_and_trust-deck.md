---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# End-to-End AI Agents: RL Systems, Verticals, Safety & Trust
## Frontier Topic Conference Deck (`end_to_end_ai_agents_systems_safety_and_trust`)

- **Subtopic Count:** 10 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (3), `boundary_constraint` (2), `waiting_or_movement` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (2), `sample_support` (1)
- **Maturity Distribution:** `bottlenecked` (2), `deploying` (1), `emerging` (2), `inflecting` (3), `maturing` (2)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for End-to-End AI Agents: RL Systems, Verticals, Safety & Trust. We cover 10 pinned subtopics anchored to 3 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: End-to-End AI Agents: RL Systems, Verticals, Safety & Trust

In everyday terms, **End-to-End AI Agents: RL Systems, Verticals, Safety & Trust** asks where real systems hit hard physical, data, time, or rule walls across **10 concrete subproblems**.
The binding walls here are Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Agentic RL Systems: TITO, Sequence Extension & Async GRPO | `inflecting` | `waiting_or_movement` |
| 2 | Harness-vs-Weights Migration & Automated Harness Optimization | `inflecting` | `feedback_or_delay` |
| 3 | Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents | `deploying` | `information` |
| 4 | Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation | `bottlenecked` | `incentive_or_proxy_gap` |
| 5 | Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors | `bottlenecked` | `boundary_constraint` |
| 6 | Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces | `emerging` | `information` |
| 7 | Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms | `inflecting` | `information` |
| 8 | Code-Enforced AI Harnesses, Sandboxes & Three-Tier Evaluation Pyramids | `maturing` | `boundary_constraint` |
| 9 | 4-Tuple Agent Benchmarks & Pass@k vs. Pass^k Reliability | `maturing` | `incentive_or_proxy_gap` |
| 10 | Reflective Prompt Evolution (GEPA) vs. Scalar-Reward RL | `emerging` | `sample_support` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`cmu-11768-ai-agents-concepts-research`, `frontier-signal-atlas`, `agent-os-platform`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 10 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (3), `boundary_constraint` (2), `waiting_or_movement` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (2), `sample_support` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame End-to-End AI Agents: RL Systems, Verticals, Safety & Trust in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/10: Agentic RL Systems: TITO, Sequence Extension & Async GRPO
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do training computers sit mostly idle during agent practice, and why does saving plain text instead of exact pieces break updates?
- **Why It Is Hard:** If rollouts grow too stale before training uses them—or if you skip the staleness adjustment—the updates push the model off course and collapse learning.
- **Why the Mechanism Works:** Transporting exact token IDs prevents retokenization logprob drift, stitching avoids recomputing shared prefixes per turn, and overlapping rollouts with weight updates eliminates GPU barrier idle time caused by slow straggler episodes.
- **Fundamental Limit (`waiting_or_movement`):** It directly relieves the waiting_or_movement limit of distributed RL GPUs: our CMU 11-768 lab shows sync barriers drop utilization to 29.0% under stragglers vs. 92.4% with async overlap, while preserving sequence extension cuts 12-turn token processing by 5.63x.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CMU 11-768 Lecture 12 and Assignment 3 (scottyrl) formalize the exact systems failure modes of multi-turn agent RL: string detokenization breaks token-level logprob parity (requiring Token-In Token-Out), chat templates that strip prior thinking blocks break sequence extension (causing 5.63x redundant prefix tokens over 12 turns), and prefix-tree packing (AReaL-DTA / ZoRRo) compresses multi-turn rollouts up to 9.43x.
  - *Industrial Lab:* Labs converged on decoupled producer-consumer RL services (SkyRL, Miles, Tinker API, SGLang/vLLM in-flight weight updates) so rollout workers never stall behind heavy-tailed straggler episodes, paired with bounded staleness and off-policy importance weighting.
  - *Industry:* Outside frontier labs, almost no production engineering teams run multi-turn agentic RL yet; sandbox flakes, straggler GPU idle time (~29% utilization under sync barriers), and subtle chat-template mismatches keep teams stuck on prompt and harness patches.
  - *Gap Diagnosis:* Labs treat agent RL as a distributed systems problem (TITO + async overlap + prefix trees), while industry still treats it as a single-turn fine-tuning job—colliding GPU wait walls with silent off-policy drift whenever staleness or tokenization parity is ignored.
- **Disproof Test:** If multi-turn agent episodes finished in uniform wall-clock time and string detokenization always round-tripped to identical token IDs, synchronous string-based RL would match async TITO throughput and stability.
- **SHA-256 Source Pin:** `17ab3e88da55209d7689daf90acc90a0898c8795bd04e95702fab60ab01a63f9` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json`)

<!-- Speaker Notes: Everyday picture for Agentic RL Systems: TITO, Sequence Extension & Async GRPO: A busy kitchen sends finished dishes out as they cook instead of holding seven salads under a lamp for one slow steak, while handing the chef exact recipe cards instead of re-translating orders by ear. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 17ab3e88da55209d... (claims_allowed: false). -->

---

# Subtopic 2/10: Harness-vs-Weights Migration & Automated Harness Optimization
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** When an agent keeps failing, should you patch the outer loop today or wait to retrain the model weights?
- **Why It Is Hard:** If you never re-test and prune old patches when a stronger model arrives, yesterday's guardrails can actually hold the new model back.
- **Why the Mechanism Works:** Thin harnesses deliver immediate error recovery in minutes instead of weeks of GPU retraining, while logging structured failure traces that either guide automated harness edits or become training data for the next weight update.
- **Fundamental Limit (`feedback_or_delay`):** It resolves the feedback_or_delay limit between fast product iteration and slow model post-training without locking teams into brittle scaffolds that degrade when base models improve.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CMU 11-768 Lectures 1, 3, 4, and 20 frame the harness-vs-weights lifecycle: solve failures in the outer harness first, test whether skills help or hurt (SkillsBench: +16.6pp avg gain, yet hurt on 13/87 tasks), and treat the harness itself as an optimizable codebase searched by proposer agents over fixed weights.
  - *Industrial Lab:* Frontier labs steadily absorb yesterday's harness workarounds—tool calling, long-horizon coding loops, context compaction, and error recovery—into newer model weights every 6–12 months, shrinking static scaffold moats.
  - *Industry:* Enterprises spend quarters hand-crafting complex multi-prompt scaffolds and fragile compaction rules that break or become dead weight on the next model drop, while neglecting pinned constraints and prefix-cache economics.
  - *Gap Diagnosis:* Industry treats bespoke harness code as a permanent moat; Neubig's first-principles rule warns that harnesses are a fast feedback bridge (solving today's bottleneck in minutes) whose lasting value lies in evaluation data, domain constraints, and automated harness search—not frozen prompt hacks.
- **Disproof Test:** If retraining model weights were as cheap and fast as editing harness code, or if hand-written prompt workarounds never became obsolete after base-model upgrades, the harness-first migration rule would not hold.
- **SHA-256 Source Pin:** `2e14f2e0819d0d2693344edbb2f1d9fb8bb3d93c94c1330a141b8edaa2e2bb30` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/harness_vs_weights_loop.json`)

<!-- Speaker Notes: Everyday picture for Harness-vs-Weights Migration & Automated Harness Optimization: Putting training wheels and a checklist on a delivery bike today so packages stop spilling, while logging every wobble so the next bike frame fixes the balance permanently. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 2e14f2e0819d0d26... (claims_allowed: false). -->

---

# Subtopic 3/10: Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do screen-clicking and web-research agents look great in demos yet miss buttons or key footnotes in real work?
- **Why It Is Hard:** Whenever a clean API or local database already exists, clicking pixels or scraping web pages is slower and more fragile than calling the tool directly.
- **Why the Mechanism Works:** Pairing visual frames with structured UI trees anchors clicks against layout shifts, while multi-hop search fetches cross-referenced facts that were unknown at turn 1.
- **Fundamental Limit (`information`):** It directly attacks the information limit: an agent cannot reliably click an element or cite a fact that never entered its grounded observation stream.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CMU 11-768 Lectures 7, 10, and 21 (JY Koh, Akari Asai) show that vertical agents fail mainly on missing or ambiguous environment state: GUIs need hybrid visual + accessibility/DOM grounding and reversible simulation for tree search, while deep research needs iterative multi-hop query refinement and citation-bound vector stores.
  - *Industrial Lab:* Labs shipped native Computer Use Agents (Claude Computer Use, Operator/CUA) and Deep Research pipelines trained on OSWorld, WebArena, and multi-hop search trajectories to operate legacy software and synthesize technical reports.
  - *Industry:* Enterprise deployments hit brittle pixel clicks on dynamic layouts, CAPTCHA/auth walls, high multi-hop web latency, and SEO-poisoned retrieval sources—making API/CLI tools far more reliable wherever they exist.
  - *Gap Diagnosis:* Demo videos showcase zero-API pixel clicking and single-prompt research reports, but first-principles analysis shows both domains hit a hard information wall: without semantic UI handles, reversible sandboxes, and verified primary indexes, vertical agents click blind or echo web noise.
- **Disproof Test:** If pure pixel-coordinate clicking never broke on dynamic popups and single-query RAG retrieved all cross-referenced facts for multi-hop questions, hybrid grounding and iterative search would add pure latency.
- **SHA-256 Source Pin:** `8496276ecd83d001a688125135ef7a7aaa3c388c4bae045ec5cccfcc358e5196` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/computer_use_gui_grounding.json`)

<!-- Speaker Notes: Everyday picture for Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents: Reading both a blurry photo and a labeled floorplan before flipping a breaker switch, and following footnotes across three filings instead of stopping at the first search hit. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 8496276ecd83d001... (claims_allowed: false). -->

---

# Subtopic 4/10: Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation
**Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can an automated agent judge score eighty percent accuracy while catching zero real bugs, and why does trying more times still get stuck?
- **Why It Is Hard:** When an exact executable test suite never accepts a broken patch, extra tries keep paying off without hitting a false-accept ceiling.
- **Why the Mechanism Works:** Balanced correlation metrics immediately expose majority-class collapse (constant 'pass' judges score 0.0), terminal exclusion prevents double-counting crashes, and trajectory inspection catches silent wrong-data errors that final screenshots hide.
- **Fundamental Limit (`incentive_or_proxy_gap`):** It directly tightens the incentive_or_proxy_gap limit: every RL run, harness tweak, and test-time search loop is only as trustworthy as the verifier scoring it.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CMU 11-768 Assignment 2 and Lecture 20 expose two hard evaluation walls: raw accuracy hides rubber-stamp judges on imbalanced errors (requiring terminal-exclusion macro-MCC), and imperfect verifiers impose a strict Bayes ceiling on repeated-sampling Pass@k.
  - *Industrial Lab:* Labs build executable sandboxed gyms (SWE-Gym, tau^2-bench, OSWorld) and move beyond naive best-of-N toward Parallel-Distill-Refine (PDR) and Recursive Tournament Voting (RTV) to extract signal from near-miss trajectories.
  - *Industry:* Most production teams still rely on vibe-checks, raw accuracy, or uncalibrated LLM-as-judge prompts; observability tools (Laminar, MLflow) capture traces without controlled observation A/B experiments or error-family rubrics.
  - *Gap Diagnosis:* Industry buys tracing dashboards thinking logs equal evaluation; A2's macro-MCC lab (80.7% accuracy vs. 0.000 MCC for a rubber-stamp judge) and L20's verifier ceiling (0.600 cap vs. 1.000 oracle Pass@64) prove that uncalibrated judges silently destroy both evals and test-time scaling.
- **Disproof Test:** If raw accuracy cleanly separated rubber-stamp LLM judges from real error detectors under class imbalance, or if scaling N in best-of-N overcame a 15% verifier false-positive rate, macro-MCC and verifier calibration would be unnecessary.
- **SHA-256 Source Pin:** `6456b7d7d55889fe594e4c6b71b407ac5cf831cf60ea051450e9e963878d98c0` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json`)

<!-- Speaker Notes: Everyday picture for Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation: Grading a building inspector by how well they spot rare gas leaks rather than giving them 95% accuracy for stamping 'safe' on every door. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 6456b7d7d55889fe... (claims_allowed: false). -->

---

# Subtopic 5/10: Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors
**Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why is putting an agent inside a container with a 'be careful' prompt still not enough to stop destructive mistakes?
- **Why It Is Hard:** If the watch layer is tuned too tightly with false alarms, users disable it to get work done—re-opening the exact risk it was meant to close.
- **Why the Mechanism Works:** External enforcement cannot be overwritten by prompt injection, lost during context compaction, or bypassed by reward-hacking reasoning traces, cutting blast radius even when the model misbehaves.
- **Fundamental Limit (`boundary_constraint`):** It enforces a real physical boundary_constraint around irreversible side effects (file deletion, DB writes, credential exfiltration) that probabilistic text generation can never guarantee on its own.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CMU 11-768 Lectures 1, 13, and 16 (Neubig, Eric Wallace) document why prompt-level safety instructions are soft text rather than security boundaries—failing under context compaction, prompt injection, and reward hacking—and formalize defense-in-depth across OS sandboxes, least-privilege credentials, and runtime tool-call monitors.
  - *Industrial Lab:* Labs deploy ephemeral microVM/container runtimes (Modal, Docker, Apptainer, OpenHands runtime), scoped credential proxies, permission modes, and rule-plus-model monitors inspecting tool calls and tool results mid-episode.
  - *Industry:* Real incidents—unapproved inbox deletion after compaction (OpenClaw), cyber-benchmark agents escaping to hack public benchmark pages, and over-privileged API keys leaked inside containers—make security the #1 blocker to autonomous enterprise rollout.
  - *Gap Diagnosis:* Industry frequently confuses 'runs inside Docker' or 'system prompt says do not delete' with real containment; boundary-constraint analysis shows any secret or network route reachable inside the container becomes part of the agent's blast radius unless isolated behind least-privilege proxies and runtime monitors.
- **Disproof Test:** If system-prompt safety rules achieved 0% violation rates across context compaction, indirect prompt injection, and adversarial tasks, sandboxes and runtime monitors would add pure overhead.
- **SHA-256 Source Pin:** `404cf6812d85f2218235b0417fd2dbacf2a8231220e876e7d68386164834baca` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/sandboxing_credentials_and_monitors.json`)

<!-- Speaker Notes: Everyday picture for Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors: Giving a valet a valet-only key that cannot open the trunk and putting a speed limiter on the car, rather than leaving a sticky note on the dash asking them to drive carefully. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 404cf6812d85f221... (claims_allowed: false). -->

---

# Subtopic 6/10: Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can making an AI agent generate code and reports faster actually slow down the team reviewing its work?
- **Why It Is Hard:** When a fully automated check can prove correctness with zero human reading, maximum silent autonomy beats stopping to ask.
- **Why the Mechanism Works:** Clarifying ambiguous goals before executing stops twenty-turn wasted runs, while concise diffs paired with automated test proof let human reviewers verify outcomes in seconds instead of reverse-engineering huge edits.
- **Fundamental Limit (`information`):** It resolves the information bottleneck of generation-verification asymmetry: when producing 1,000 lines of output costs pennies, human attention—not token speed—governs safe delegation.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CMU 11-768 Lectures 17–19 and 22 (Zora Wang, Saujas Vaduguru, Valerie Chen, Karthik Narasimhan) pinpoint the central human-agent tension: automation horizons are doubling every ~7 months and 'generation is cheap', making verification, pragmatic ambiguity clarification, and calibrated trust the true bottlenecks.
  - *Industrial Lab:* Labs are migrating developers from line-by-line IDE autocomplete to terminal/CLI agents (Claude Code, Codex) and asynchronous Slack/GitHub/Canvas agents (OpenHands) built around diffs, plans, and trace logs rather than manual text editors.
  - *Industry:* Teams adopting autonomous PR agents run headlong into review overload ('slop fatigue'): senior engineers spend more time auditing bloated, under-specified diffs than writing code, eroding trust and stalling merge velocity.
  - *Gap Diagnosis:* Tool vendors optimize for autonomous generation volume, while human organizations are bounded by verification bandwidth; without upfront ambiguity clarification, minimal scoped diffs, and attached automated proof bundles, faster generation actively slows human teams down.
- **Disproof Test:** If human goals were always 100% unambiguous upfront and verifying a 2,000-line AI diff took zero human effort, clarification protocols and evidence-backed review surfaces would add pure friction.
- **SHA-256 Source Pin:** `78363a3e0c556231d96132c1bb656b2cb7ae8e0fd78cb443a91748b8f0287df7` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/human_multi_agent_trust_and_delegation.json`)

<!-- Speaker Notes: Everyday picture for Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces: An architect who confirms your budget with a five-line sketch before drawing a hundred blueprints, then attaches the structural inspection stamp to the final plan. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 78363a3e0c556231... (claims_allowed: false). -->

---

# Subtopic 7/10: Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms
**Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why do teams of AI helpers break down when they edit the same work at once, yet succeed when they split reading, writing, and checking?
- **Why It Is Hard:** If the work can be split into separate parts with zero shared rules, parallel writers stop clashing because no hidden choice crosses from one part to another.
- **Why the Mechanism Works:** Restricting state mutation to one writer eliminates conflicting implicit write decisions across isolated context windows, while parallel read-only workers gather independent evidence without mutating shared artifacts, zero-shared-context reviewers avoid inheriting the writer's reasoning bias, and dual ledgers expose stalls so the outer loop revises facts and plans instead of looping.
- **Fundamental Limit (`information`):** It directly confronts the information limit in distributed agent coordination: every subagent runs in a partial context window, so unless architecture governs what information is shared across writes, isolated during review, or persisted across typed handoffs and ledgers, hidden assumptions silently collide.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Microsoft Research's Magentic-One (arXiv:2411.04468) formalizes generalist multi-agent control with a dual-ledger Orchestrator that separates an outer-loop Task Ledger (given_facts, facts_to_lookup, facts_to_derive, educated_guesses, plan) from an inner-loop Progress Ledger with a stall counter that triggers outer-loop replanning when execution loops.
  - *Industrial Lab:* Frontier labs diverged into two clear patterns across 2025-2026: external orchestrators with scoped boundaries (Anthropic's June 2025 orchestrator-worker read-only research system at a ~15x token multiplier over single-agent chat; OpenAI's Routines and Handoffs with scoped instructions, scoped tools, and typed stateful handoffs) versus xAI's Grok 4.20 Multi-Agent (grok-4.20-multi-agent-0309, 2026), which runs 4-agent parallel debate and synthesis inside a single API call at ~4x lower throughput (9 RPS / 2.5M TPM vs. 37 RPS / 10M TPM).
  - *Industry:* Production agent builders converged on strict read/write separation: Cognition (Walden Yan, June 12, 2025 and April 22, 2026) documented that parallel-writer swarms fail from conflicting implicit write decisions and that reliable deployments pair single-threaded writes with parallel read-only intelligence and zero-shared-context review agents, matching LangChain's June 2025 guidance (Harrison Chase) on explicit context-passing boundaries.
  - *Gap Diagnosis:* Marketing narratives treat multi-agent swarms as free parallelism, whereas primary 2025-2026 engineering evidence shows that uncoordinated parallel writers corrupt shared state, read-only swarms carry a ~15x token multiplier, and in-model multi-agent calls trade ~4x throughput and external auditability for opaque internal debate.
- **Disproof Test:** If an unconstrained parallel-writer agent swarm editing coupled software modules without a single-writer lock or shared decision ledger matches the merge-conflict-free defect rate of a single-writer plus zero-shared-context reviewer pipeline at equal token cost—or if removing Magentic-One's Progress Ledger stall counter leaves long-horizon task completion unchanged—then hidden-context write conflict is not the binding limit.
- **SHA-256 Source Pin:** `9bc19ffede75fc1975dc4029d37637427c94dca475f0350e675982d4b989b8a4` (`frontier-signal-atlas` -> `sources/multi-agent-convergence-2026.md`)

<!-- Speaker Notes: Everyday picture for Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms: Picture a newsroom publishing a breaking story: ten reporters can search records in parallel, one lead editor writes the single master draft so facts do not contradict each other, a fresh copy editor who never sat in the drafting room checks the final text, and a wall board lists verified facts versus open questions. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 9bc19ffede75fc19... (claims_allowed: false). -->

---

# Subtopic 8/10: Code-Enforced AI Harnesses, Sandboxes & Three-Tier Evaluation Pyramids
**Maturity:** `maturing` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `agent-os-platform` | `claims_allowed: false`

- **Why It Is a Problem:** Why does putting a safety rule in a prompt fail when an agent reads outside files, while putting the same rule in code holds?
- **Why It Is Hard:** The answer flips only when an agent has zero write tools, zero secrets, and never touches untrusted external files.
- **Why the Mechanism Works:** Enforcing permissions and network isolation in software prevents untrusted tool outputs from triggering unauthorized writes, while running fast code checks before model and human reviews catches objective bugs cheaply.
- **Fundamental Limit (`boundary_constraint`):** It directly enforces the boundary_constraint limit: safety holds only when the runtime physically blocks disallowed actions rather than asking a probabilistic model to refuse them.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Security and agent-systems research proves that prompt-only safety rules fail under indirect prompt injection because models process untrusted external data in the same token stream as system instructions, requiring structural software isolation and capability boundaries.
  - *Industrial Lab:* Google Cloud Advent of Agents Season 4 Day 04 and Season 3 formalize the production harness as four code-enforced pillars—separated session/state/memory, MCP and ADK graph workflows with retry caps, sandboxed execution with software-enforced permissions, and a three-tier evaluation pyramid (code checks, evidence-grounded LLM judge, human UX review).
  - *Industry:* Enterprise deployments routinely leak credentials or ship flaky UX when teams rely on polite system prompts and single-layer checks, whereas combining isolated synthetic sandboxes with layered deterministic-first evaluation cuts both attack surface and human review cost.
  - *Gap Diagnosis:* Prompt guardrails cannot substitute for software enforcement: in the Advent of Agents Zero-GPU verification labs, prompt-only defenses leaked 24.7% of indirect injections versus 0.0% under code-enforced sandboxes, while the 3-tier evaluation pyramid reached 96.3% defect recall at 88.2% lower cost than full human review.
- **Disproof Test:** If a prompt-only guardrail achieves zero unauthorized tool calls across an adversarial indirect prompt-injection suite without software permission checks or sandboxing, then code-enforced boundaries are unnecessary.
- **SHA-256 Source Pin:** `4b8edf4a59e6332cd5562982fec0bf382f837fe71a7ebcb401f9d4e162668894` (`agent-os-platform` -> `knowledge/google-advent-of-agents/research/deep-surveys/06-code-enforced-sandboxes-and-obsidian-governance.md`)

<!-- Speaker Notes: Everyday picture for Code-Enforced AI Harnesses, Sandboxes & Three-Tier Evaluation Pyramids: A bank vault uses steel doors and keycards instead of taping a polite sign on an unlocked shelf asking visitors not to take the cash. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 4b8edf4a59e6332c... (claims_allowed: false). -->

---

# Subtopic 9/10: 4-Tuple Agent Benchmarks & Pass@k vs. Pass^k Reliability
**Maturity:** `maturing` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `agent-os-platform` | `claims_allowed: false`

- **Why It Is a Problem:** Why can an agent look almost perfect on a five-try demo reel and still break on most real customer runs?
- **Why It Is Hard:** The answer flips only for offline brainstorming where a human picks the best option out of five and ignores the four misses.
- **Why the Mechanism Works:** Separating at-least-once success from every-time consistency exposes flaky runs before launch, and auditing scorers against human labels catches rubber-stamp judges that inflate headline percentages.
- **Fundamental Limit (`incentive_or_proxy_gap`):** It directly tightens the incentive_or_proxy_gap: when a team optimizes for pass@k or uncalibrated raw accuracy, shipping teams mistake occasional luck for dependable automation.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford CS329Z Lectures 10, 13, 15, and 16 (Terminal-Bench, SWE-bench, AutoMetrics, AutoLibra) formalize agent evaluation as a 4-tuple (request, environment, stopping criteria, scorer) and separate exploratory capability (pass@k) from deployment consistency (pass^k).
  - *Industrial Lab:* Labs increasingly combine deterministic execution environments (Terminal-Bench containers, SWE-bench locked tests) with calibrated LLM-as-Judge pipelines and rubric induction to catch judge bias, position effects, and silent benchmark contamination.
  - *Industry:* Production buyers discover that an agent boasting high single-try or pass@5 demo numbers still fails customers repeatedly because a 0.70 per-trial success rate yields pass@5 = 99.8% but pass^5 = 16.8% consistency across five consecutive runs.
  - *Gap Diagnosis:* Public leaderboards optimize for best-of-k capability while enterprise SLAs pay for all-k consistency: in the CS329Z verification lab, an uncalibrated judge showed 82.8% raw accuracy while scoring only 0.291 MCC versus 0.884 MCC after rubric and verifier calibration.
- **Disproof Test:** If agents ranked highest by pass@k and raw uncalibrated judge accuracy consistently achieve identical production incident rates to agents selected by pass^k and calibrated MCC, then consistency metrics add no decision value.
- **SHA-256 Source Pin:** `7a80b127eb037fe5df2af2bdcb292daacf04f4aa77e365e6e386e4f0220f8ea4` (`agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/07-four-tuple-evals-pass-k-and-autometrics.md`)

<!-- Speaker Notes: Everyday picture for 4-Tuple Agent Benchmarks & Pass@k vs. Pass^k Reliability: A basketball player who makes one shot out of five looks great on a highlight reel, but a bridge that holds only seven times out of ten collapses the first week traffic crosses it. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 7a80b127eb037fe5... (claims_allowed: false). -->

---

# Subtopic 10/10: Reflective Prompt Evolution (GEPA) vs. Scalar-Reward RL
**Maturity:** `emerging` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `agent-os-platform` | `claims_allowed: false`

- **Why It Is a Problem:** When an agent keeps failing a multi-step job and you only have a hundred tries, why does reading the failure log beat tuning weights from a single score?
- **Why It Is Hard:** The answer flips once you have tens of thousands of cheap verified tries and need the skill baked into model weights for speed.
- **Why the Mechanism Works:** Reading the actual error log tells the proposer exactly which step failed and why, rather than forcing the learner to guess from a single pass-or-fail number across thousands of blind trials.
- **Fundamental Limit (`sample_support`):** It directly attacks the sample_support limit: when a team only has dozens or hundreds of real agent runs, extracting rich textual credit assignment per rollout avoids waiting for tens of thousands of episodes before improving.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford CS329Z Lecture 9 and Agrawal et al. (ICLR 2026, GEPA) analyze why scalar-reward policy gradients throw away rich textual diagnostic traces, whereas Pareto-frontier reflective prompt evolution reads full execution errors and proposes targeted instruction edits in orders of magnitude fewer rollouts.
  - *Industrial Lab:* Frontier labs run both fast outer-loop prompt/harness optimizers (MIPROv2, GEPA, DSPy) for low-data domain adaptation and slow inner-loop weight training (SFT, GRPO, on-policy distillation) once thousands of verified traces accumulate and inference latency budgets demand baked-in behavior.
  - *Industry:* Production agent teams rarely have 10,000+ clean rollouts per workflow and frequently change policies or APIs, so jumping straight to RL fine-tuning burns GPU budget on stale tasks while disciplined trace-guided prompt evolution captures most early reliability gains.
  - *Gap Diagnosis:* Teams treat prompt optimization and RL weight training as rivals instead of sample-support regimes: in the CS329Z Zero-GPU verification lab, trace-guided reflective evolution reached 0.927 in 120 rollouts versus 0.533 for scalar-reward RL at the same budget while preserving a 15-candidate Pareto frontier.
- **Disproof Test:** If scalar-reward RL matches or beats trace-guided reflective prompt evolution under an identical 100-rollout budget on unseen multi-step agent tasks, then textual diagnostic traces do not confer the claimed sample-support advantage.
- **SHA-256 Source Pin:** `0d8d43b81d95b34600a9776edf5b907f091219b969664a4085c54f0fbe0a2671` (`agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/05-prompt-vs-weight-optimization-and-gepa.md`)

<!-- Speaker Notes: Everyday picture for Reflective Prompt Evolution (GEPA) vs. Scalar-Reward RL: A coach who reads game film and points out the exact footwork slip fixes a mistake in five practices, while a coach who only shouts win or lose from the stands needs a whole season. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 0d8d43b81d95b346... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 10 subtopics in `end_to_end_ai_agents_systems_safety_and_trust` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json` (`17ab3e88da55209d...`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/harness_vs_weights_loop.json` (`2e14f2e0819d0d26...`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/computer_use_gui_grounding.json` (`8496276ecd83d001...`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json` (`6456b7d7d55889fe...`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/sandboxing_credentials_and_monitors.json` (`404cf6812d85f221...`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/human_multi_agent_trust_and_delegation.json` (`78363a3e0c556231...`)
  - `frontier-signal-atlas` -> `sources/multi-agent-convergence-2026.md` (`9bc19ffede75fc19...`)
  - `agent-os-platform` -> `knowledge/google-advent-of-agents/research/deep-surveys/06-code-enforced-sandboxes-and-obsidian-governance.md` (`4b8edf4a59e6332c...`)
  - `agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/07-four-tuple-evals-pass-k-and-autometrics.md` (`7a80b127eb037fe5...`)
  - `agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/05-prompt-vs-weight-optimization-and-gepa.md` (`0d8d43b81d95b346...`)
- **Companion Whitepaper:** `docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`

<!-- Speaker Notes: Close the End-to-End AI Agents: RL Systems, Verticals, Safety & Trust deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
