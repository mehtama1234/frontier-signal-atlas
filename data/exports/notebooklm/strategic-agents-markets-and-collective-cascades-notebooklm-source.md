# frontier-signal-atlas — Why Smart Agents Copying Each Other Can Trigger Sudden Market Cascades

# Deep Survey: Why Smart Agents Copying Each Other Can Trigger Sudden Market Cascades

- **Pillar Slug:** `strategic-agents-markets-and-collective-cascades`
- **Primary Fundamental Limit:** `incentive_or_proxy_gap`
- **Covered Themes:** `strategic_agents_and_market_mechanisms`, `collective_dynamics_and_phase_transitions`, `end_to_end_ai_agents_systems_safety_and_trust`
- **Provenance:** Synthesized strictly from verified local files under `analysis/trends/`, `analysis/bets/`, and `data/bet-results.json`.

## 1. Covered Frontier Trends (3-Lens Triangulation)

### Theme: Strategic Agents, Markets & Incentive Design
*What happens when autonomous agents bargain, bid, and send messages with conflicting goals?*

#### Ad, Attention & Compute Auctions for Automated Bidders (`analysis/trends/agentic-auctions-compute-markets.json`)
- **Maturity:** `deploying` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `mit-game-theory-concepts-research/analysis/deep/auctions.json` (`sha256:60cfb440e55e`)
- **Academia:** Academic mechanism design studies how payment rules shape strategic bidding, showing that single-item private-value second-price rules make truthful bidding weakly dominant while common values, budgets, and multi-slot scoring break simple truthfulness.
- **Industrial Lab:** Economics and AI research groups build automated bidding agents and auction simulators to test how learning bidders behave under first-price, second-price, and quality-weighted ranking rules with repeated budget constraints.
- **Industry:** Digital ad exchanges and cloud spot-compute markets run automated real-time auctions combining bids with quality scores, reserve thresholds, and budget pacing, forcing advertisers and workload schedulers to deploy automated bid-shading agents.
- **Gap Diagnosis:** Teams routinely cite textbook second-price truthfulness as if calling a platform an auction guarantees honesty, yet real ad and compute markets combine quality scores, multiple slots, shared uncertainty, and budgets where automated bidders must shade bids or risk overpaying.
- **Disproof Test:** If bidders share a common uncertain value (like an oil lease) or face tight multi-round budgets and quality multipliers, truthful bidding will fail by losing money to the winner's curse or exhausting budgets early, disproving the claim that second-price wording alone enforces honesty.

#### Costly Signaling vs. Cheap Talk in Agent Communication (`analysis/trends/multi-agent-signaling-cheap-talk.json`)
- **Maturity:** `emerging` | **Limit:** `information` | **Pinned Source:** `mit-game-theory-concepts-research/analysis/concepts/concept-atlas.json` (`sha256:5ab4d99bd0a6`)
- **Academia:** Game-theoretic communication models separate costly signaling (where an action reveals hidden type only if imitation costs more for weaker types) from cheap talk (where free messages convey coarse information only when sender and receiver goals stay closely aligned).
- **Industrial Lab:** Multi-agent AI labs test whether LLM agents negotiating, debating, or delegating tasks exchange trustworthy natural-language messages or collapse into uninformative chatter and strategic bluffing when incentives diverge.
- **Industry:** Enterprise multi-agent orchestration frameworks often let agents pass free-text confidence claims or tool summaries across trust boundaries, discovering that unverified claims fail whenever an external vendor or sub-agent has a conflicting objective.
- **Gap Diagnosis:** Builders treat agent-to-agent natural language as transparent information sharing, overlooking that free text is cheap talk: without aligned goals or a type-dependent cost (such as a stake, proof, or warranty), receivers have no rational reason to trust self-reported claims.
- **Disproof Test:** If a required costly action (such as a flat fee or certificate) costs low-quality and high-quality agents the exact same amount relative to their gain, both types will pool on paying it and the receiver will fail to separate them.

#### Repeated Play, Algorithmic Collusion & Reputation Enforcement (`analysis/trends/repeated-trust-reputation-collusion.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `mit-game-theory-concepts-research/analysis/deep/folk_theorem.json` (`sha256:33a5a55d3cb9`)
- **Academia:** Repeated-game theory (the Folk Theorem) proves that when players value future rounds enough and can monitor past actions, credible punishment threats can sustain a wide set of outcomes—from mutual cooperation to tacit price collusion—without naming which one will emerge.
- **Industrial Lab:** Multi-agent RL and economic AI labs test autonomous pricing and trading agents in repeated environments, observing that adaptive agents can spontaneously learn retaliatory strategies that sustain supra-competitive prices or fragile trust without explicit communication.
- **Industry:** E-commerce marketplaces, dynamic pricing software, and automated agent ecosystems face a dual challenge: building reputation systems that deter one-shot cheating while monitoring for unintended tacit collusion among automated repricers.
- **Gap Diagnosis:** Engineers often assume repeated interaction automatically produces healthy cooperation, ignoring that the exact same future-punishment mechanism sustains cartels and that noisy monitoring or short-term impatience collapses trust back to one-shot defection.
- **Disproof Test:** If the discount factor drops below the critical patience threshold (0.50 in the standard Prisoner's Dilemma model in folk_theorem.json) or players cannot observe who cheated, cooperation breaks down and defection returns as the dominant response.

### Theme: Collective Dynamics, Emergence & Phase Transitions
*Why do large coupled systems stay flat for long stretches and then flip suddenly across a threshold?*

#### Critical Thresholds, Grokking & Emergent Order in Large Systems (`analysis/trends/scaling-thresholds-phase-transitions.json`)
- **Maturity:** `emerging` | **Limit:** `boundary_constraint` | **Pinned Source:** `lmu-physics-course-concepts-research/analysis/deep/ising-phase-transition.json` (`sha256:ce913bbc5878`)
- **Academia:** Statistical physics and ML theory study how purely local neighbor rules produce sudden global alignment once system size and interaction dimension cross a boundary, contrasting exact 2D Ising criticality (T_c = 2.269) with naive mean-field averages (T_c = 4) and 1D non-transitions.
- **Industrial Lab:** Frontier training teams monitor delayed generalization and sharp capability jumps during large-scale pretraining and weight-decay runs, debating whether apparent step-changes reflect true critical phase boundaries or finite-size rounding over discrete evaluation metrics.
- **Industry:** Production model evaluators and capacity planners face abrupt reliability cliffs when scaling context, parameters, or agent counts, yet still extrapolate small-scale pilot curves linearly as if collective transitions did not bend or sharpen with scale.
- **Gap Diagnosis:** Academia has exact critical-boundary machinery for lattices like the 2D Ising grid, whereas industrial labs lack reliable finite-size order parameters for neural training, leaving industry unable to predict whether extra compute will trigger sudden order or stay flat.
- **Disproof Test:** If increasing grid size from 40 by 40 upward fails to sharpen the magnetization drop around T_c = 2.269—or if a 1D chain develops lasting nonzero alignment at positive temperature—then the dimensional and critical-boundary mechanism is falsified.

#### Coupled Synchronization & Systemic Cascades in Networks (`analysis/trends/multi-agent-synchronization-cascades.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `lmu-physics-course-concepts-research/analysis/deep/kuramoto-synchronization.json` (`sha256:f6de47f15442`)
- **Academia:** Nonlinear dynamics and network science analyze self-consistent coupling thresholds such as the Kuramoto model (K_c = 2/(pi*g(0))), showing how heterogeneous oscillators lock into a single rhythm through mutual mean-field feedback without any central conductor.
- **Industrial Lab:** Multi-agent simulation groups study how homogeneous LLM agents, automated trading bots, and coordinated tool-use swarms unintentionally phase-lock their actions or retry storms when mutual observation strength crosses a critical coupling threshold.
- **Industry:** Cloud infrastructure operators, power-grid engineers, and electronic market venues encounter sudden correlated outages and herd cascades when distributed controllers react to shared telemetry faster than local diversity can damp the loop.
- **Gap Diagnosis:** Academia derives exact lockstep thresholds for all-to-all single-hump frequency populations, while industrial systems run on sparse graphs with latency and multi-modal agent mixes where naive thresholds miss sudden herd lock-in.
- **Disproof Test:** If raising coupling K past 2/(pi*g(0)) in a dense, single-peaked population fails to lift order parameter r above the 1/sqrt(N) finite-size noise floor—or if r grows linearly from zero instead of jumping above threshold—then the self-consistent feedback loop fails.

#### Global Topological Obstructions & Fixed-Point Guarantees (`analysis/trends/topological-obstructions-invariants.json`)
- **Maturity:** `emerging` | **Limit:** `boundary_constraint` | **Pinned Source:** `topology-geometry-course-concepts-research/analysis/deep/brouwer-fixed-point.json` (`sha256:62b25d127535`)
- **Academia:** Topology, game theory, and differential equations use fixed-point obstructions like Brouwer's theorem to prove that steady states or Nash equilibria must exist on closed convex domains without relying on any specific distance metric or update formula.
- **Industrial Lab:** Multi-agent reinforcement learning and implicit-layer deep learning teams analyze whether continuous self-maps on bounded strategy or latent sets guarantee a stationary point, while confronting the gap between existence proofs and iterative convergence.
- **Industry:** Automated market makers, routing optimizers, and multi-agent control stacks frequently deploy iterative best-response or fixed-point solvers assuming a steady point is both present and reachable, only to see cycles when domain holes or non-contractive updates appear.
- **Gap Diagnosis:** Academia's topological obstruction guarantees existence on hole-free closed domains such as a flat disk, but offers no constructive locator or convergence proof, leaving industrial labs and production solvers to supply separate numerical stability conditions.
- **Disproof Test:** If a continuous self-map on a closed, hole-free disk moves every single point away from its start without tearing—or if cutting a hole in the disk still prevents a rotation from moving every point—then the topological boundary obstruction explanation breaks.

### Theme: End-to-End AI Agents: RL Systems, Verticals, Safety & Trust
*What does it take to build, evaluate, train, sandbox, and trust multi-step AI agents end-to-end?*

#### Agentic RL Systems: TITO, Sequence Extension & Async GRPO (`analysis/trends/agentic-rl-systems-tito-async.json`)
- **Maturity:** `inflecting` | **Limit:** `waiting_or_movement` | **Pinned Source:** `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json` (`sha256:17ab3e88da55`)
- **Academia:** CMU 11-768 Lecture 12 and Assignment 3 (scottyrl) formalize the exact systems failure modes of multi-turn agent RL: string re-encoding breaks step-level log-probability parity (requiring ID-In ID-Out, or TITO), chat templates that strip prior thinking blocks break sequence extension (causing 5.63x redundant prefix text units over 12 turns), and prefix-tree packing (AReaL-DTA / ZoRRo) compresses multi-turn rollouts up to 9.43x.
- **Industrial Lab:** Labs converged on decoupled producer-consumer RL services (SkyRL, Miles, Tinker API, SGLang/vLLM in-flight weight updates) so rollout workers never stall behind heavy-tailed straggler episodes, paired with bounded staleness and off-policy importance weighting.
- **Industry:** Outside frontier labs, almost no production engineering teams run multi-turn agentic RL yet; sandbox flakes, straggler GPU idle time (~29% utilization under sync barriers), and subtle chat-template mismatches keep teams stuck on prompt and harness patches.
- **Gap Diagnosis:** Labs treat agent RL as a distributed systems problem (TITO + async overlap + prefix trees), while industry still treats it as a single-turn weight-update job—colliding GPU wait walls with silent off-policy drift whenever staleness or tokenization parity is ignored.
- **Disproof Test:** If multi-turn agent episodes finished in uniform wall-clock time and string detokenization always round-tripped to identical vocabulary IDs, synchronous string-based RL would match async TITO throughput and stability.

#### Harness-vs-Weights Migration & Automated Harness Optimization (`analysis/trends/harness-vs-weights-migration.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/harness_vs_weights_loop.json` (`sha256:2e14f2e0819d`)
- **Academia:** CMU 11-768 Lectures 1, 3, 4, and 20 frame the harness-vs-weights lifecycle: solve failures in the outer harness first, test whether skills help or hurt (SkillsBench: +16.6pp avg gain, yet hurt on 13/87 tasks), and treat the harness itself as an optimizable codebase searched by proposer agents over fixed weights.
- **Industrial Lab:** Frontier labs steadily absorb yesterday's harness workarounds—tool calling, long-horizon coding loops, context compaction, and error recovery—into newer model weights every 6–12 months, shrinking static scaffold moats.
- **Industry:** Enterprises spend quarters hand-crafting complex multi-prompt scaffolds and fragile compaction rules that break or become dead weight on the next model drop, while neglecting pinned constraints and prefix-cache economics.
- **Gap Diagnosis:** Industry treats bespoke harness code as a permanent moat; Neubig's first-principles rule warns that harnesses are a fast feedback bridge (solving today's bottleneck in minutes) whose lasting value lies in evaluation data, domain constraints, and automated harness search—not frozen prompt hacks.
- **Disproof Test:** If retraining model weights were as cheap and fast as editing harness code, or if hand-written prompt workarounds never became obsolete after base-model upgrades, the harness-first migration rule would not hold.

#### Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents (`analysis/trends/gui-computer-use-and-deep-research-agents.json`)
- **Maturity:** `deploying` | **Limit:** `information` | **Pinned Source:** `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/computer_use_gui_grounding.json` (`sha256:8496276ecd83`)
- **Academia:** CMU 11-768 Lectures 7, 10, and 21 (JY Koh, Akari Asai) show that vertical agents fail mainly on missing or ambiguous environment state: GUIs need hybrid visual + accessibility/DOM grounding and reversible simulation for tree search, while deep research needs iterative multi-hop query refinement and citation-bound vector stores.
- **Industrial Lab:** Labs shipped native Computer Use Agents (Claude Computer Use, Operator/CUA) and Deep Research pipelines trained on OSWorld, WebArena, and multi-hop search trajectories to operate legacy software and synthesize technical reports.
- **Industry:** Enterprise deployments hit brittle pixel clicks on dynamic layouts, CAPTCHA/auth walls, high multi-hop web latency, and SEO-poisoned retrieval sources—making API/CLI tools far more reliable wherever they exist.
- **Gap Diagnosis:** Demo videos showcase zero-API pixel clicking and single-prompt research reports, but first-principles analysis shows both domains hit a hard information wall: without semantic UI handles, reversible sandboxes, and verified primary indexes, vertical agents click blind or echo web noise.
- **Disproof Test:** If pure pixel-coordinate clicking never broke on dynamic popups and single-query document lookup retrieved all cross-referenced facts for multi-hop questions, hybrid grounding and iterative search would add pure latency.

#### Multi-Step Agent Evals, Macro-MCC & Trajectory Compression (`analysis/trends/multi-step-agent-evals-macro-mcc.json`)
- **Maturity:** `bottlenecked` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json` (`sha256:6456b7d7d558`)
- **Academia:** CMU 11-768 Assignment 2 and Lecture 20 expose two hard evaluation walls: raw accuracy hides rubber-stamp judges on imbalanced errors (requiring terminal-exclusion macro-MCC), and imperfect verifiers impose a strict Bayes ceiling on repeated-sampling Pass@k.
- **Industrial Lab:** Labs build executable sandboxed gyms (SWE-Gym, tau^2-bench, OSWorld) and move beyond naive best-of-N toward Parallel-Distill-Refine (PDR) and Recursive Tournament Voting (RTV) to extract signal from near-miss trajectories.
- **Industry:** Most production teams still rely on vibe-checks, raw accuracy, or uncalibrated LLM-as-judge prompts; observability tools (Laminar, MLflow) capture traces without controlled observation A/B experiments or error-family rubrics.
- **Gap Diagnosis:** Industry buys tracing dashboards thinking logs equal evaluation; A2's macro-MCC lab (80.7% accuracy vs. 0.000 MCC for a rubber-stamp judge) and L20's verifier ceiling (0.600 cap vs. 1.000 oracle Pass@64) prove that uncalibrated judges silently destroy both evals and test-time scaling.
- **Disproof Test:** If raw accuracy cleanly separated rubber-stamp LLM judges from real error detectors under class imbalance, or if scaling N in best-of-N overcame a 15% verifier false-positive rate, macro-MCC and verifier calibration would be unnecessary.

#### Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors (`analysis/trends/agentic-sandboxing-credentials-monitoring.json`)
- **Maturity:** `bottlenecked` | **Limit:** `boundary_constraint` | **Pinned Source:** `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/sandboxing_credentials_and_monitors.json` (`sha256:404cf6812d85`)
- **Academia:** CMU 11-768 Lectures 1, 13, and 16 (Neubig, Eric Wallace) document why prompt-level safety instructions are soft text rather than security boundaries—failing under context compaction, prompt injection, and reward hacking—and formalize defense-in-depth across OS sandboxes, least-privilege credentials, and runtime tool-call monitors.
- **Industrial Lab:** Labs deploy ephemeral microVM/container runtimes (Modal, Docker, Apptainer, OpenHands runtime), scoped credential proxies, permission modes, and rule-plus-model monitors inspecting tool calls and tool results mid-episode.
- **Industry:** Real incidents—unapproved inbox deletion after compaction (OpenClaw), cyber-benchmark agents escaping to hack public benchmark pages, and over-privileged API keys leaked inside containers—make security the #1 blocker to autonomous enterprise rollout.
- **Gap Diagnosis:** Industry frequently confuses 'runs inside Docker' or 'system prompt says do not delete' with real containment; boundary-constraint analysis shows any secret or network route reachable inside the container becomes part of the agent's blast radius unless isolated behind least-privilege proxies and runtime monitors.
- **Disproof Test:** If system-prompt safety rules achieved 0% violation rates across context compaction, indirect prompt injection, and adversarial tasks, sandboxes and runtime monitors would add pure overhead.

#### Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces (`analysis/trends/human-agent-delegation-and-trust-asymmetry.json`)
- **Maturity:** `emerging` | **Limit:** `information` | **Pinned Source:** `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/human_multi_agent_trust_and_delegation.json` (`sha256:78363a3e0c55`)
- **Academia:** CMU 11-768 Lectures 17–19 and 22 (Zora Wang, Saujas Vaduguru, Valerie Chen, Karthik Narasimhan) pinpoint the central human-agent tension: automation horizons are doubling every ~7 months and 'generation is cheap', making verification, pragmatic ambiguity clarification, and calibrated trust the true bottlenecks.
- **Industrial Lab:** Labs are migrating developers from line-by-line IDE autocomplete to terminal/CLI agents (Claude Code, Codex) and asynchronous Slack/GitHub/Canvas agents (OpenHands) built around diffs, plans, and trace logs rather than manual text editors.
- **Industry:** Teams adopting autonomous PR agents run headlong into review overload ('slop fatigue'): senior engineers spend more time auditing bloated, under-specified diffs than writing code, eroding trust and stalling merge velocity.
- **Gap Diagnosis:** Tool vendors optimize for autonomous generation volume, while human organizations are bounded by verification bandwidth; without upfront ambiguity clarification, minimal scoped diffs, and attached automated proof bundles, faster generation actively slows human teams down.
- **Disproof Test:** If human goals were always 100% unambiguous upfront and verifying a 2,000-line AI diff took zero human effort, clarification protocols and evidence-backed review surfaces would add pure friction.

## 2. Collision Bet Memos & Measured Zero-GPU Benchmark Verdicts

### Incentive-Compatible Verifier Markets for Multi-Agent Tool & Compute Routing (`analysis/bets/verifiable-multi-agent-markets.json`)
- **Colliding Limits:** `incentive_or_proxy_gap` × `feedback_or_delay` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Pairing verifiable execution receipts with repeated-game reputation and Vickrey-style pricing reduces proxy gaming in multi-agent task markets more effectively than static reward models alone.
- **Measured Simulation Summary (`data/bet-results.json`):** Across 500 4-agent compute auctions with heterogeneous shading, truthful Vickrey + escrow achieved 100.0% allocative efficiency vs. 83.0% for first-price auctions.
- **Kill-Criteria Check:** Pass: eliminates strategic shading waste (+17.0 pp efficiency gain).

### Critical-Slowing-Down Monitors for Coupled Multi-Agent & Algorithmic Market Cascades (`analysis/bets/early-warning-synchronization-monitors.json`)
- **Colliding Limits:** `boundary_constraint` × `feedback_or_delay` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Tracking rising autocorrelation and cross-agent phase alignment (order-parameter variance) provides earlier warning of sudden algorithmic herding or flash cascades than monitoring mean price or average error alone.
- **Measured Simulation Summary (`data/bet-results.json`):** Lag-1 autocorrelation + order-parameter variance raised early warnings 13.4 steps before cascade lock-in with a 30% false-alarm rate under exogenous demand shocks.
- **Kill-Criteria Check:** Pass: false-alarm rate 30% (<=30% kill ceiling) with 13.4-step intervention lead time.

### Harness-to-Weights Flywheel: Verified Trace Logging Into Bounded-Staleness Async RL (`analysis/bets/harness-to-weights-async-rl-flywheel.json`)
- **Colliding Limits:** `waiting_or_movement` × `feedback_or_delay` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Instrumenting a thin production agent harness to log ID-In ID-Out (TITO) trajectories with terminal-exclusion macro-MCC verifiers and feeding recurring failure clusters into bounded-staleness async GRPO cuts per-task text-unit cost by >40% while eliminating brittle prompt workarounds within one training cycle.
- **Measured Simulation Summary (`data/bet-results.json`):** One TITO + bounded-staleness async GRPO cycle raised held-out FAIL_TO_PASS solve rate from 47.0% to 57.0% (+10.0 pts) and cut per-task text units by 34%.
- **Kill-Criteria Check:** Pass: +10.0 pt solve gain (>=10 pt bar) and 34% text-unit reduction (>=25% bar).

---

# Why Smart Agents Copying Each Other Can Trigger Sudden Market Cascades

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** buyers, copy, rule, herd, warning

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can smart agents copying each other suddenly lock a whole market into a bad outcome?

When every agent adjusts its price or choice by watching its neighbors, small random jiggles echo back and forth until the whole crowd snaps into one herd. Cheap promises cannot hold trust when cutting corners pays more. Truthful auction rules and early-warning slowdown monitors break the cascade before lock-in.

## 5-Rung Why-Ladder (Fundamental Limit: `incentive_or_proxy_gap`)
1. **What changed:** Modern multi-agent systems replace cheap-talk negotiation with incentive-compatible clearing rules, verifiable settlement, and critical-slowing-down cascade monitors.
2. **Why it helps:** Truthful pricing rules make honest reporting the highest-payoff move, while tracking rising autocorrelation and variance spots herd lock-in steps before a crash.
3. **Why that matters:** It addresses the incentive_or_proxy_gap where individually rational agents trigger collective failure or silent collusion.
4. **Simple picture:** If every driver checks the same traffic app and swerves onto the same side street at once, the shortcut turns into a gridlock worse than the highway.
5. **What would disprove it:** If unverified cheap-talk markets with coupled imitation agents sustain truthful clearing and zero cascade spikes without clearing rules or early-warning brakes, this limit does not bind.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A suspension bridge swaying in step with pedestrians who all adjust their stride to match the deck wobble.
- **Where the analogy breaks:** Pedestrians synchronize unintentionally, whereas strategic agents can also deliberately exploit loopholes in pricing or reputation rules.
- **Boundary / counterexample:** Early-warning indicators can misfire during sudden external demand shocks that did not build up through internal coupling.
- **Transfer puzzle:** Fifty automated ad-bidding bots adjust bids every minute based on competitors' winning prices, and recovery time after small traffic dips triples over an hour. *What does the slower recovery signal, and what design change prevents a runaway bidding war?*
  - *Strong answer:* Recognizes rising recovery time as critical slowing down ahead of a synchronized bid cascade and recommends damping imitation coupling plus truthful second-price clearing.
  - *Common misconception:* Assumes each bot maximizing its own short-term return keeps market prices stable.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **VCG / Truthful Mechanism Design** (A market rule where telling the truth is every buyer's best move.), **Critical Slowing Down** (A system taking longer to bounce back from small nudges right before it flips.), **Cheap Talk** (Costless promises between agents that carry no penalty if broken.)
- **Source:** `research/deep-surveys/strategic-agents-markets-and-collective-cascades.md` (SHA-256: `bc233cdad9be7375…`)
- **What proof does not establish:** Simulated 100-agent coupled loops do not model every regulatory or liquidity shock in live financial exchanges.
