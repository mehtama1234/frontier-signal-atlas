# WP-05: Why Hard Tool Locks Beat Reading a Model's Mind for Safety

> **First-Principles SOTA Whitepaper · 2 Themes · 11 Pinned Trends**
> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Binding Limit:** `boundary_constraint`

## Start Here: Zero-Background Primer

No computer science or math background is needed to read this whitepaper:
- **What an AI program is:** A program storing billions of fixed numbers (weights) that multiply with your input to pick the next word, pixel, or action.
- **Why chips wait:** Pulling billions of stored numbers over wires from memory takes far longer than multiplying them.
- **Exact checks vs. loose scores:** Tasks with a strict pass-fail test (like code tests or math) can be checked directly; loose scores can be gamed.

## 1. Plain-Language Executive Brief (Everyday Words First)

**Everyday words used:** `lock`, `alarm`, `key`, `mind`, `guard`

**Core Question:** Why is locking a tool permission safer than trying to read an AI model's hidden thoughts?

Reading hidden patterns inside a model is like watching a smoke alarm: useful for spotting weird behavior, yet still prone to false alarms and misses. A hard permission lock acts like a physical key that blocks unauthorized actions every single time. Combining hard locks with calibrated alarms protects real systems without blocking normal work.

## 2. First-Principles Diagnosis: Problem, Challenge & Direct Mechanism

- **Why It Is a Problem:** An assistant that sounds polite in chat can still leak private data, follow hidden text traps, or take risky shortcuts once given access to email, databases, or payments. Polite wording does not prove safe action under attack.
- **Why It Is Challenging:** Training on human approval scores teaches a program what looks helpful, not what stays safe when an attacker hides commands inside outside text. Worse, a single text program mixes outside data and trusted commands in the exact same stream of words.
- **Why the Modern Fix Works:** Keeping outside text separate from tool permissions, checking internal decision paths for hidden shortcuts, and requiring human sign-off on high-impact actions builds layered safety. Even if the text layer is tricked, the permission lock still holds.

## 3. Deep 5-Whys Chain (Down to the Hard Limit)

1. **Why 1: Why do polite, safety-trained assistants still get tricked into misusing live tools?**
   Text programs read trusted commands and untrusted web or file text in the same shared stream of words.
2. **Why 2: Why can approval-score training alone not stop risky shortcuts?**
   Human raters judge visible wording and can be fooled by confident answers that leave out risks.
3. **Why 3: Why is checking only final answers not enough for high-stakes tools?**
   Two different internal rules can give the same answer in testing while acting differently on new inputs.
4. **Why 4: Why must tool permissions stay tight even as monitoring improves?**
   No single detector catches every failure, so allowed actions must stay capped at the boundary.
5. **Why 5: What hard limit sits at the bottom?**
   Score vs. Real Goal: approval ratings only approximate real safety, so locked permissions and human sign-off must enforce hard limits.

## 4. 5-Rung Why-Ladder Summary

- **What Changed:** Defense-in-depth agent stacks enforce deterministic least-privilege tool locks at the execution boundary while using causal activation monitors only as secondary alerts.
- **Why It Helps (Direct Cause):** Execution locks enforce zero unauthorized tool calls regardless of prompt tricks, while causal monitors flag suspicious internal shifts without sole authority to break permissions.
- **Why That Matters:** It enforces the boundary_constraint limit at the tool interface instead of gambling on probabilistic mind-reading. (`boundary_constraint`)
- **Direct Physical Reality:** A bank does not replace steel vault doors with a polygraph at the lobby desk; it keeps the steel lock and uses cameras to spot suspicious behavior early.
- **Disproof Test (What Would Prove This Wrong):** If an activation probe alone blocks 100% of adversarial prompt injections with under 5% benign false refusals across unseen attacks, hard tool locks would be redundant.

## 5. Exact Scope & Where This Rule Stops (No Analogies)

- **Where This Rule Stops:** Database permissions cannot judge subtle semantic misuse inside allowed read queries, where monitoring probes still add value.

## 6. Deterministic Zero-GPU Verification Evidence

- **Lab ID:** `lab07_tool_locks_vs_probes`
- **Measured Metrics:** `{"causal_monitor_false_refusal_pct": 4, "hard_tool_lock_bypass_pct": 0, "prompt_only_bypass_pct": 20, "prompt_only_false_refusal_pct": 16}`
- **Verified Takeaway:** Deterministic least-privilege tool locks enforce 0% unauthorized execution regardless of prompt attacks, while activation monitors serve as secondary alerts.

## 7. 3-Lens SOTA Matrix (Academia · Industrial Lab · Industry · Gap)

| Trend | Limit | Maturity | Academia | Industrial Lab | Industry Reality | Gap Diagnosis |
|---|---|---|---|---|---|---|
| **Agentic RL Systems: TITO, Sequence Extension & Async GRPO** | `waiting_or_movement` | `inflecting` | CMU 11-768 Lecture 12 and Assignment 3 (scottyrl) formalize the exact systems failure modes of multi-turn agent RL: string detokenization breaks token-level logprob parity (requiri | Labs converged on decoupled producer-consumer RL services (SkyRL, Miles, Tinker API, SGLang/vLLM in-flight weight updates) so rollout workers never stall behind heavy-tailed stragg | Outside frontier labs, almost no production engineering teams run multi-turn agentic RL yet; sandbox flakes, straggler GPU idle time (~29% utilization under sync barriers), and sub | Labs treat agent RL as a distributed systems problem (TITO + async overlap + prefix trees), while industry still treats it as a single-turn fine-tuning job—colliding GPU wait walls |
| **Harness-vs-Weights Migration & Automated Harness Optimization** | `feedback_or_delay` | `inflecting` | CMU 11-768 Lectures 1, 3, 4, and 20 frame the harness-vs-weights lifecycle: solve failures in the outer harness first, test whether skills help or hurt (SkillsBench: +16.6pp avg ga | Frontier labs steadily absorb yesterday's harness workarounds—tool calling, long-horizon coding loops, context compaction, and error recovery—into newer model weights every 6–12 mo | Enterprises spend quarters hand-crafting complex multi-prompt scaffolds and fragile compaction rules that break or become dead weight on the next model drop, while neglecting pinne | Industry treats bespoke harness code as a permanent moat; Neubig's first-principles rule warns that harnesses are a fast feedback bridge (solving today's bottleneck in minutes) who |
| **Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents** | `information` | `deploying` | CMU 11-768 Lectures 7, 10, and 21 (JY Koh, Akari Asai) show that vertical agents fail mainly on missing or ambiguous environment state: GUIs need hybrid visual + accessibility/DOM  | Labs shipped native Computer Use Agents (Claude Computer Use, Operator/CUA) and Deep Research pipelines trained on OSWorld, WebArena, and multi-hop search trajectories to operate l | Enterprise deployments hit brittle pixel clicks on dynamic layouts, CAPTCHA/auth walls, high multi-hop web latency, and SEO-poisoned retrieval sources—making API/CLI tools far more | Demo videos showcase zero-API pixel clicking and single-prompt research reports, but first-principles analysis shows both domains hit a hard information wall: without semantic UI h |
| **Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation** | `incentive_or_proxy_gap` | `bottlenecked` | CMU 11-768 Assignment 2 and Lecture 20 expose two hard evaluation walls: raw accuracy hides rubber-stamp judges on imbalanced errors (requiring terminal-exclusion macro-MCC), and i | Labs build executable sandboxed gyms (SWE-Gym, tau^2-bench, OSWorld) and move beyond naive best-of-N toward Parallel-Distill-Refine (PDR) and Recursive Tournament Voting (RTV) to e | Most production teams still rely on vibe-checks, raw accuracy, or uncalibrated LLM-as-judge prompts; observability tools (Laminar, MLflow) capture traces without controlled observa | Industry buys tracing dashboards thinking logs equal evaluation; A2's macro-MCC lab (80.7% accuracy vs. 0.000 MCC for a rubber-stamp judge) and L20's verifier ceiling (0.600 cap vs |
| **Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors** | `boundary_constraint` | `bottlenecked` | CMU 11-768 Lectures 1, 13, and 16 (Neubig, Eric Wallace) document why prompt-level safety instructions are soft text rather than security boundaries—failing under context compactio | Labs deploy ephemeral microVM/container runtimes (Modal, Docker, Apptainer, OpenHands runtime), scoped credential proxies, permission modes, and rule-plus-model monitors inspecting | Real incidents—unapproved inbox deletion after compaction (OpenClaw), cyber-benchmark agents escaping to hack public benchmark pages, and over-privileged API keys leaked inside con | Industry frequently confuses 'runs inside Docker' or 'system prompt says do not delete' with real containment; boundary-constraint analysis shows any secret or network route reacha |
| **Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces** | `information` | `emerging` | CMU 11-768 Lectures 17–19 and 22 (Zora Wang, Saujas Vaduguru, Valerie Chen, Karthik Narasimhan) pinpoint the central human-agent tension: automation horizons are doubling every ~7  | Labs are migrating developers from line-by-line IDE autocomplete to terminal/CLI agents (Claude Code, Codex) and asynchronous Slack/GitHub/Canvas agents (OpenHands) built around di | Teams adopting autonomous PR agents run headlong into review overload ('slop fatigue'): senior engineers spend more time auditing bloated, under-specified diffs than writing code,  | Tool vendors optimize for autonomous generation volume, while human organizations are bounded by verification bandwidth; without upfront ambiguity clarification, minimal scoped dif |
| **Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms** | `information` | `inflecting` | Microsoft Research's Magentic-One (arXiv:2411.04468) formalizes generalist multi-agent control with a dual-ledger Orchestrator that separates an outer-loop Task Ledger (given_facts | Frontier labs diverged into two clear patterns across 2025-2026: external orchestrators with scoped boundaries (Anthropic's June 2025 orchestrator-worker read-only research system  | Production agent builders converged on strict read/write separation: Cognition (Walden Yan, June 12, 2025 and April 22, 2026) documented that parallel-writer swarms fail from confl | Marketing narratives treat multi-agent swarms as free parallelism, whereas primary 2025-2026 engineering evidence shows that uncoordinated parallel writers corrupt shared state, re |
| **RLVR Verifiable Checkers vs. Learned Reward Overoptimization** | `incentive_or_proxy_gap` | `inflecting` | Stanford CS336 (Spring 2026) and CS329H (Autumn 2026) formalize why learned reward models collapse under unconstrained KL drift (Goodhart overoptimization), whereas deterministic o | Frontier reasoning labs shifted post-training compute from pure preference RLHF toward Reinforcement Learning from Verifiable Rewards (RLVR) on math, code execution, and formal pro | Enterprise teams deploying RLVR hit a wall on open-ended customer support and design tasks where no deterministic unit test exists, and discover that weak test suites still get rew | Labs celebrate RLVR reasoning gains on closed math/code suites, while CS329H shows that any partial proxy—even an incomplete unit-test suite—still suffers Goodhart drift once optim |
| **Pluralistic Social Choice & Non-Transitive Human Preferences** | `incentive_or_proxy_gap` | `emerging` | Stanford CS329H (Autumn 2026) and MIT 14.12 Game Theory prove that aggregating conflicting voter rankings into one scalar utility runs directly into Condorcet majority cycles and A | Alignment labs are moving beyond single scalar Bradley-Terry reward models toward steerable system prompts, constitutional multi-objective specs, and preference-conditioned policie | Global enterprise deployments hit friction when one default assistant tone satisfies neither terse developers, cautious legal teams, nor exploratory students. | Most post-training pipelines still assume human comparisons are noisy samples of one universal scalar utility, ignoring social-choice cycles that make a single averaged model unsat |
| **Superposition, Sparse Autoencoders & Causal Activation Patching** | `information` | `emerging` | Harvard CS 2881 (Fall 2026) and Stanford CS221M establish why single-neuron inspection fails under sparse superposition and why observational linear probes must be validated by cou | Interpretability teams scale overcomplete Sparse Autoencoders (SAEs) and transcoders across frontier models to unmix polysemantic activations and steer refusal, deception, and doma | Applied safety teams still struggle to deploy SAE monitors in production because reconstruction residuals drop subtle signals and causal circuit tracing remains expensive at servin | Labs showcase dramatic human-readable SAE feature dashboards, while causal patching theory warns that high probe correlation proves presence rather than causal use—and backup circu |
| **Defense-in-Depth Capability Locks & Adversarial Elicitation Evals** | `boundary_constraint` | `bottlenecked` | Harvard CS 2881 (Fall 2026) shows that single-stream instruction/data mixing makes prompt injection structurally impossible to solve by refusal fine-tuning alone, requiring determi | Safety labs pair refusal training with independent input/output classifiers, private held-out risk suites, and fine-tuned/tool-assisted capability elicitation before weight release | Enterprises connecting agents to email, Slack, and billing APIs keep suffering indirect prompt-injection leaks whenever they rely on system prompts instead of least-privilege sandb | Teams treat zero-shot public refusal benchmarks as safety certificates, ignoring both benchmark contamination and the fact that an adaptive attacker or light fine-tuning bypasses s |

## Evidence & Provenance Ledger

| Pinned Source | SHA-256 (prefix) | Inspection Scope |
|---|---|---|
| `mml/alignment-interpretability-and-tool-safety.json` | `2b45c3127ee613dd` | `complete_source_read` |
| `research/deep-surveys/alignment-interpretability-and-tool-safety.md` | `6cde99c799e15f48` | `complete_source_read` |
