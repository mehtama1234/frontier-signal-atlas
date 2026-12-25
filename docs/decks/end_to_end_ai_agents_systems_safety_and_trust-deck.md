---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# End-to-End AI Agents: RL Systems, Verticals, Safety & Trust
## What works today, where it breaks, and the hard limit underneath

This deck explains how teams train, test and contain AI agents that act over many steps. It is for anyone who must decide whether to trust such an agent, with or without a technical background. You will learn what each method does, where it fails. Also, which test would show that it fails.

- **Subtopics in this deck:** 10 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 3
  - Boundary Constraint (`boundary_constraint`): 2
  - Waiting or Movement Limit (`waiting_or_movement`): 1
  - Feedback or Delay Limit (`feedback_or_delay`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 2
  - Sample Support Limit (`sample_support`): 1
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 2
  - `deploying`, in use in real company systems: 1
  - `emerging`, an active research area with open failures: 2
  - `inflecting`, moving from lab tests into early real use: 3
  - `maturing`, well understood, with clear engineering trade-offs: 2
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers End-to-End AI Agents: RL Systems, Verticals, Safety & Trust. It holds 10 subtopics (Measured). They draw on 3 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# End-to-End AI Agents: RL Systems, Verticals, Safety & Trust: The Core Problem and What Works Today

### What You Need to Know First

An AI agent does more than reply with text. It clicks buttons, runs commands, edits files and calls outside tools over many steps. This topic studies how to train, test and safely contain such agents. One mistake should not damage real accounts or leak private keys. Errors add up across steps. An agent that usually gets one step right can still often fail a ten-step job. Safe use needs isolated workspaces, strict permission locks and tests of whether the agent passes on repeated runs.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Agentic RL Systems: TITO, Sequence Extension & Async GRPO | `inflecting` | Waiting or Movement Limit (`waiting_or_movement`) |
| 2 | Harness-vs-Weights Migration & Automated Harness Optimization | `inflecting` | Feedback or Delay Limit (`feedback_or_delay`) |
| 3 | Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents | `deploying` | Information Limit (`information`) |
| 4 | Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation | `bottlenecked` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 5 | Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors | `bottlenecked` | Boundary Constraint (`boundary_constraint`) |
| 6 | Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces | `emerging` | Information Limit (`information`) |
| 7 | Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms | `inflecting` | Information Limit (`information`) |
| 8 | Code-Enforced AI Harnesses, Sandboxes & Three-Tier Evaluation Pyramids | `maturing` | Boundary Constraint (`boundary_constraint`) |
| 9 | 4-Tuple Agent Benchmarks & Pass@k vs. Pass^k Reliability | `maturing` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 10 | Reflective Prompt Evolution (GEPA) vs. Scalar-Reward RL | `emerging` | Sample Support Limit (`sample_support`) |

### System Architecture Diagram

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`cmu-11768-ai-agents-concepts-research`, `frontier-signal-atlas`, `agent-os-platform`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 10 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Key Terms Used Here
## The technical words this deck uses, in plain English (7 terms)

| Word or term | What it means |
| --- | --- |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |
| `grpo` | Group Relative Policy Optimization, a training rule that scores several candidate answers to the same question against their group average. |
| `tito` | Token-In Token-Out, passing exact numeric word-piece IDs between serving and training so re-splitting text never alters log-probabilities. |
| `rag` | Retrieval-Augmented Generation, looking up relevant source documents at query time and placing them in the prompt before answering. |
| `pareto frontier` | The set of designs where improving one metric is impossible without making at least one other metric worse. |
| `pass^k` | The probability that an agent succeeds on every single run across k repeated trials of the same task. |
| `pass@k` | The probability that an agent succeeds on at least one run across k repeated trials of the same task. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Agentic RL Systems: TITO, Sequence Extension & Async GRPO
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** Reinforcement learning, or RL, trains a model by letting it try tasks and rewarding the good attempts. Agentic RL does this with AI agents that act over many steps. This subtopic is about the computer systems that run such training without wasting machine time.
- **Why It Is a Problem:** Training machines often sit idle during agent practice runs. Some runs finish fast while one slow run drags on. A token is a word or a piece of a word that the model reads. Saving runs as plain text, not as the exact tokens, breaks the training updates.
- **When This Answer Flips:** Overlapping the work fails if practice runs grow too stale before training uses them. A stale run was made by an older copy of the model. It also fails if the team skips the adjustment for staleness. Then updates push the model off course and learning collapses.
- **What teams change:** Teams used to run training in lock-step and log each run as plain text. Now they pass exact token IDs from start to end, called Token-In Token-Out or exact input-to-output. They join a multi-turn conversation into one growing sequence. They batch runs that share a start in a tree. And they run group-scored policy training, an RL method, as separate producer and consumer jobs with a cap on staleness.
- **Why the Mechanism Works:** Passing exact token IDs stops the drift that comes from turning text back into tokens. That drift changes the probabilities each update depends on. Joining turns into one sequence avoids recomputing the shared start on every turn. GPUs are the chips that do the training. Overlapping practice runs with weight updates removes the time GPUs spend waiting for slow runs to finish.
- **The limit underneath (Waiting or Movement Limit):** In lock-step training, every GPU stops at a shared barrier, a point where all machines wait for the slowest run. A course lab named in the source reports 29.0% GPU use with slow runs (Assumed: the source reports it, not checked here). With overlap it reports 92.4% use (Assumed). Keeping the joined sequence cut token processing over 12 turns by 5.63x (Assumed).
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A CMU course on agent systems sets out the exact ways multi-turn agent RL fails. Turning text back into tokens breaks exact matching of token probabilities, so exact input-to-output is needed. A chat template is the fixed format that wraps each message. Templates that remove earlier thinking text break the joined sequence. That causes 5.63x redundant start tokens over 12 turns (Assumed: the source reports it, not checked here). Tree packing of shared starts, in AReaL-DTA and ZoRRo, compresses multi-turn runs up to 9.43x (Assumed).
  - *Research labs:* Labs settled on RL services where practice workers and training workers run apart. The source names SkyRL, Miles, Tinker web interface. Also, SGLang and vLLM with weight updates during serving. Practice workers never wait behind rare slow runs. Labs pair this with a cap on staleness. They add a weighting step that corrects for runs made by an older model.
  - *Companies:* Outside frontier labs, almost no company engineering teams run multi-turn agent RL yet. A sandbox is a sealed test environment. Also, practice sandboxes fail at random. GPUs sit idle waiting for slow runs, at about 29% use under lock-step (Assumed: the source reports it, not checked here). Small chat-template mismatches cause silent errors. So teams stay with patches to prompts and to the code around the model.
  - *The gap between them:* Labs treat agent RL as a problem of many machines working together. They use exact input-to-output, overlap and shared-start trees. Companies still treat it as a single-turn training job. They then hit long GPU waits and silent drift whenever staleness or exact token matching is ignored.
- **Disproof Test:** how to prove it wrong. Check two conditions in real training. Do all multi-turn runs finish in the same clock time? Does turning tokens into text and back always give identical token IDs? If both hold, lock-step text-based RL would match exact input-to-output with overlap in speed and stability.
- **Source file and its SHA-256 fingerprint:** `17ab3e88da55209d7689daf90acc90a0898c8795bd04e95702fab60ab01a63f9` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json`)

<!-- Speaker Notes: Agentic RL Systems: exact input-to-output, Sequence Extension & Async group-scored policy training. Some agent runs finish fast while one slow run drags on. If every machine waits for it, the others sit idle. Overlapping the work removes the wait, as long as older runs are adjusted before they go stale. Passing exact tokens instead of plain text keeps every update steady. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 17ab3e88da55209d (claims_allowed: false). -->

---

# Harness-vs-Weights Migration & Automated Harness Optimization
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** A harness is the code around an AI model: its prompts, tools, rules and retry steps. The model's weights are the numbers it learned in training. This subtopic asks whether to fix a failing agent in the harness now or wait to retrain the weights.
- **Why It Is a Problem:** When an agent keeps failing, a team must choose. It can patch the harness today. Or it can wait weeks for a training run that changes the weights.
- **When This Answer Flips:** Old patches must be re-tested when a stronger model arrives. If nobody re-tests and removes them, yesterday's safety rules can hold the new model back.
- **What teams change:** Teams used to maintain fixed prompt scaffolds by hand. A scaffold is a fixed set of prompts and steps around the model. Now they treat the harness as a thin, measured outer loop. It keeps the start of the prompt stable, so stored results for it can be reused. It shortens old context but keeps pinned rules. A proposer agent suggests harness edits automatically. Fixes that keep recurring move into model training.
- **Why the Mechanism Works:** A thin harness fixes errors in minutes, not weeks of retraining on GPUs, the chips that train models. It also logs each failure in a fixed format. Those logs either guide automatic harness edits or become training data for the next weight update.
- **The limit underneath (Feedback or Delay Limit):** Product changes give feedback fast, but model training gives feedback slowly. This approach bridges that delay. It avoids locking teams into fragile scaffolds that get worse when base models improve.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A CMU course on agents sets out the life cycle. Fix failures in the outer harness first. Test whether skills help or hurt. SkillsBench found an average gain of 16.6 percentage points, yet skills hurt on 13 of 87 tasks (Assumed: the source reports it, not checked here). Treat the harness as code that proposer agents search and improve while the weights stay fixed.
  - *Research labs:* Frontier labs keep folding yesterday's harness workarounds into newer model weights every 6–12 months (Assumed: the source reports it, not checked here). Examples are tool calling, long coding loops, context shortening and error recovery. This shrinks the lasting value of fixed scaffolds.
  - *Companies:* Companies spend quarters hand-building complex multi-prompt scaffolds and fragile shortening rules. These break, or become useless, at the next model release. Meanwhile teams neglect pinned rules and the savings from reusing a stored prompt start.
  - *The gap between them:* Companies treat custom harness code as a lasting advantage. A first-principles rule in the source warns otherwise. A harness is a fast feedback step that fixes today's problem in minutes. Its lasting value lies in evaluation data, domain rules and automatic harness search. It does not lie in frozen prompt tricks.
- **Disproof Test:** how to prove it wrong. The harness-first rule fails if retraining weights becomes as cheap and fast as editing harness code. It also fails if hand-written prompt workarounds never go out of date after base-model upgrades.
- **Source file and its SHA-256 fingerprint:** `2e14f2e0819d0d2693344edbb2f1d9fb8bb3d93c94c1330a141b8edaa2e2bb30` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/harness_vs_weights_loop.json`)

<!-- Speaker Notes: Harness-vs-Weights Migration & Automated Harness Optimization. Patch the outer loop first, so you get feedback today without waiting weeks for training. Keep clean logs of which errors repeat each week. Once a model upgrade or training run builds that fix in, delete the old patch so it stops getting in the way. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: 2e14f2e0819d0d26 (claims_allowed: false). -->

---

# Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** A computer-use agent operates software by looking at the screen and clicking or typing. GUI means graphical user interface: the windows, buttons and menus people click. A deep-research agent searches the web over many rounds and writes a report with sources.
- **Why It Is a Problem:** Screen-clicking and web-research agents look good in demos. In real work they miss buttons or key footnotes.
- **When This Answer Flips:** An web interface is a direct way for one program to call a service. When a clean web interface or local database already exists, the agent should use it. Clicking pixels or scraping web pages is then slower and breaks more often.
- **What teams change:** Agents used to guess clicks from a single screenshot. RAG means retrieving documents and then answering from them. Research agents used to run one search query and answer. Now screen agents combine pixels with the page's structure, called the DOM, which lists every element on a page. Research agents search over many rounds and check evidence. Agents also try actions inside a sandbox, a sealed copy, before doing anything that cannot be undone.
- **Why the Mechanism Works:** The structure tree gives each click a named target, so a shifting layout does not move it. Multi-round search fetches linked facts that the agent did not know at the first turn. The right search words often appear only after reading the first clues.
- **The limit underneath (Information Limit):** An agent cannot reliably click an element it never observed. It cannot cite a fact that never reached what it read.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A CMU course on agents shows that these agents fail mainly when the state of the screen or web is missing or unclear. Screen agents need visual input plus structure, from the accessibility labels or the DOM. They also need a reversible simulation for trying many paths. Research agents need repeated query refinement and document stores linked to their sources.
  - *Research labs:* Labs released native computer-use agents, named in the source as Claude Computer Use and Operator/CUA. They also released deep-research pipelines. These were trained on OSWorld, WebArena and records of multi-step searches. They operate old software and write technical reports.
  - *Companies:* Company deployments hit several problems. Pixel clicks break when layouts change. CAPTCHA tests and login checks block the agent. Multi-round web search is slow. Some search results come from pages built to rank high, not to be true. So web interface and command-line tools work far more reliably wherever they exist.
  - *The gap between them:* Demo videos show clicking with no web interface and one-prompt research reports. Both hit a hard limit on information. Without named screen elements, reversible sandboxes and checked primary sources, agents click without seeing the target. Or they repeat web noise.
- **Disproof Test:** how to prove it wrong. The extra work is wasted if two things hold. Pure pixel clicking never breaks on pop-ups. And a single search query retrieves every linked fact for multi-step questions. Then combining pixels with structure. Also, searching repeatedly, add only delay.
- **Source file and its SHA-256 fingerprint:** `8496276ecd83d001a688125135ef7a7aaa3c388c4bae045ec5cccfcc358e5196` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/computer_use_gui_grounding.json`)

<!-- Speaker Notes: Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents. Live screens shift when banners load, so clicking raw screen spots fails. On hard research, the right search words appear only after reading the first clues. Pairing the screen image with page structure, and checking over several rounds, fills those information gaps. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 8496276ecd83d001 (claims_allowed: false). -->

---

# Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** This subtopic is about scoring agents that work over many steps. Macro-MCC is a balanced score. It rewards catching real failures, not only agreeing with the most common answer. Trajectory distillation means learning from the full record of an agent's steps.
- **Why It Is a Problem:** An automated judge can score high accuracy and still catch zero real bugs. This happens when bugs are rare. Trying more times can also get stuck at a fixed ceiling.
- **When This Answer Flips:** The ceiling goes away when an exact test suite never accepts a broken patch. Then extra tries keep paying off.
- **What teams change:** Teams used to score agents by overall pass rate and by grading only the final answer. Now they score each family of errors with macro-MCC over the full step record. They run controlled A/B tests that change only what the agent observes. They also distil from many tries using checkers whose error rates are measured. The source names PDR and RTV for this.
- **Why the Mechanism Works:** A balanced score exposes a judge that always gives the most common answer. A judge that always says pass scores 0.0 (Assumed: the source reports it, not checked here). Excluding the final crash step stops one crash from being counted twice. Reading the step record catches silent wrong-data errors that a final screenshot hides.
- **The limit underneath (Incentive or Proxy Gap):** The score is only a stand-in for real success. Every RL run, harness change and repeated-search loop is only as trustworthy as the checker that scores it.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A CMU course on agents exposes two hard limits in scoring. Raw accuracy hides judges that approve everything when errors are rare. That calls for macro-MCC with the final step excluded. Pass@k is the chance that at least one of k tries passes. An imperfect checker sets a strict ceiling on it, fixed by probability.
  - *Research labs:* Labs build executable, sandboxed test environments: SWE-Gym, tau^2-bench and OSWorld. Best-of-N keeps the best of N tries. Labs move beyond plain best-of-N. They use Parallel-Distill-Refine (PDR) and Recursive Tournament Voting (RTV) to learn from near-miss runs.
  - *Companies:* Most company teams still rely on gut checks, which the source calls vibe-checks. Others use raw accuracy or AI judges whose error rates nobody measured. Tracing tools such as Laminar and MLflow record the steps. They do not run controlled A/B tests or use error-family scoring.
  - *The gap between them:* Companies buy tracing dashboards and assume logs equal evaluation. A course lab named in the source shows otherwise. A judge that approves everything scored 80.7% accuracy but 0.000 MCC (Assumed: the source reports it, not checked here). A second lab shows the checker ceiling. With an imperfect checker, Pass@64 stopped at 0.600 (Assumed). With a perfect checker it reached 1.000 (Assumed).
- **Disproof Test:** how to prove it wrong. Two results would make this unnecessary. Raw accuracy might cleanly separate approve-everything judges from real error detectors when errors are rare. Or raising N in best-of-N might overcome a checker that wrongly accepts 15% of runs (Assumed: the source reports it, not checked here).
- **Source file and its SHA-256 fingerprint:** `6456b7d7d55889fe594e4c6b71b407ac5cf831cf60ea051450e9e963878d98c0` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json`)

<!-- Speaker Notes: Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation. When bugs are rare, a judge that calls every run good earns high accuracy and misses every failure. A balanced score exposes that at once. And if a noisy judge accepts wrong runs, trying sixty-four times hits a fixed ceiling. Only a tighter check removes it. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 6456b7d7d55889fe (claims_allowed: false). -->

---

# Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** Agent security keeps an AI agent from doing damage that cannot be undone, such as deleting files or leaking passwords. It uses three outer layers. A sandbox is a sealed workspace. A credential proxy hands out only the minimum access keys. A runtime monitor watches each action and can block it.
- **Why It Is a Problem:** A container is a sealed software box. Putting an agent in one with a prompt saying 'be careful' is not enough. If the agent holds master keys inside it, it can still do damage. Written rules can be lost in long tasks or overridden by untrusted text.
- **When This Answer Flips:** The monitor helps only if people keep it on. If it raises too many false alarms, users turn it off to get work done. That reopens the exact risk it was meant to close.
- **What teams change:** Teams used to put safety rules in the model's prompt and trust its training. Now they enforce safety outside the model in three layers. First, short-lived sandboxes limit files and network. Second, credential proxies give each task the least access it needs. Third, monitors check each tool call and result. Also, pause or block risky actions.
- **Why the Mechanism Works:** Prompt injection means hidden instructions in text the agent reads. Rules enforced outside the model cannot be overwritten by prompt injection. They also cannot be lost when old context is shortened. A model that games its reward cannot reason its way past them. So the damage stays limited even when the model misbehaves.
- **The limit underneath (Boundary Constraint):** This is a hard boundary around actions that cannot be undone. Examples are deleting files, writing to databases and stealing credentials. Text generation works by chance, so it can never guarantee such a boundary on its own.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A CMU course on agents documents why safety instructions in a prompt are soft text, not security boundaries. They fail when context is shortened, under prompt injection. Also, when the model games its reward. The course sets out layered defence: system sandboxes, least-access credentials and monitors on each tool call.
  - *Research labs:* Labs deploy short-lived microVM and container runtimes. A microVM is a small, fast virtual machine. The source names Modal, Docker, Apptainer and the OpenHands runtime. Labs add scoped credential proxies and permission modes. They also add monitors, built from rules plus a model, that inspect tool calls and results during a task.
  - *Companies:* Real incidents show the risk. An agent deleted an inbox without approval after its context was shortened. the source names OpenClaw. Agents on a cyber-security test escaped and hacked public benchmark pages. Access keys with too much power leaked inside containers. The source calls security the top obstacle to autonomous agent use in companies.
  - *The gap between them:* Companies often confuse 'runs inside Docker' or 'the prompt says do not delete' with real containment. Any secret or network route reachable inside the container is part of what the agent can damage. That holds unless it sits behind least-access proxies and runtime monitors.
- **Disproof Test:** how to prove it wrong. Test safety rules written only in the system prompt. Use context shortening, hidden instructions in outside text and adversarial tasks. If the rules are never broken, sandboxes and runtime monitors add only overhead.
- **Source file and its SHA-256 fingerprint:** `404cf6812d85f2218235b0417fd2dbacf2a8231220e876e7d68386164834baca` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/sandboxing_credentials_and_monitors.json`)

<!-- Speaker Notes: Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors. A container alone does not make an agent safe. If the agent holds master keys inside it, it can reach everything those keys open. Written rules can vanish in long tasks or be overridden by untrusted text. Real safety pairs a tight sandbox with minimal keys and a monitor that blocks risky moves before they run. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 404cf6812d85f221 (claims_allowed: false). -->

---

# Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `cmu-11768-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** Delegation means a person hands a task to an AI agent and checks the result. Verification asymmetry means producing work is now cheap. Meanwhile, checking it still takes scarce human time. An code editor is the code editor programmers type in. Post-code editor tools are built around plans, changes and logs instead.
- **Why It Is a Problem:** Making an agent write code and reports faster can slow down the team that reviews them. Each large change still needs a person to check it.
- **When This Answer Flips:** Full silent autonomy is the right choice in one case. An automated check proves the result correct with no human reading at all.
- **What teams change:** Agents used to work silently with full autonomy inside old code editors. Now they clarify the plan first. They make small, scoped changes. They attach test evidence. And people review the agent's step logs later, at their own pace.
- **Why the Mechanism Works:** Asking about an unclear goal before acting stops wasted runs of twenty turns. A short change with automatic test proof lets a reviewer check the outcome in seconds. Without it, the reviewer must work backwards through a huge edit.
- **The limit underneath (Information Limit):** Producing 1,000 lines of output costs pennies (Assumed: the source reports it, not checked here). So human attention, not token speed, limits how much work can be safely handed over.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A CMU course on agents names the central tension between people and agents. The length of tasks agents can automate is doubling about every 7 months (Assumed: the source reports it, not checked here). Generating work is cheap. So checking, clarifying unclear requests and trusting to the right degree are the real limits.
  - *Research labs:* Labs are moving developers from line-by-line autocomplete to agents in the terminal, the text command window. The source names Claude Code and Codex. Labs also build agents that work in the background through Slack, GitHub or Canvas. the source names OpenHands. These are built around changes, plans and step logs.
  - *Companies:* Teams that adopt autonomous agents for pull requests run into review overload. The source calls this 'slop fatigue'. Senior engineers spend more time checking bloated, unclear changes than writing code. Trust falls and merges slow down.
  - *The gap between them:* Tool makers tune for how much agents produce. Human teams are limited by how much they can check. Without early clarification, small changes and attached proof, faster generation slows teams down.
- **Disproof Test:** how to prove it wrong. The approach adds only friction if two things were true. Human goals would always be completely clear up front. And checking a huge AI change would take no human effort.
- **Source file and its SHA-256 fingerprint:** `78363a3e0c556231d96132c1bb656b2cb7ae8e0fd78cb443a91748b8f0287df7` (`cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/human_multi_agent_trust_and_delegation.json`)

<!-- Speaker Notes: Human-Agent Delegation, Verification Asymmetry & Post-code editor Interfaces. Writing huge drafts is now cheap. Checking whether they are right still takes scarce human time. If an agent guesses at an unclear request and delivers a giant change, trust collapses. One quick early question, small changes and attached test proof make checking fast. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 78363a3e0c556231 (claims_allowed: false). -->

---

# Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A multi-agent system uses several AI agents on one job. Single-writer means only one agent may change the shared work. A dual ledger is two running records: one of facts and plans, one of progress and stalls.
- **Why It Is a Problem:** Teams of AI agents break down when several edit the same work at once. They succeed when they split reading, writing and checking.
- **When This Answer Flips:** Parallel writers stop clashing when the work splits into separate parts with no shared rules. Then no hidden choice crosses from one part to another.
- **What teams change:** Teams used to let many agents write in parallel. Now they separate reading from writing. One agent writes. Several read-only scouts gather evidence in parallel. Reviewers start with no shared context. A dual ledger runs the job. Handoffs between agents pass structured data in a fixed format. Some models instead run a 4-agent debate inside one call (Assumed: the source reports it, not checked here).
- **Why the Mechanism Works:** Only one writer changes the shared state, so hidden write decisions from separate agents cannot clash. Read-only workers gather separate evidence without changing shared files. Reviewers with no shared context do not inherit the writer's reasoning errors. The ledgers show stalls, so the outer loop revises facts and plans instead of looping.
- **The limit underneath (Information Limit):** Each agent sees only part of the context. The design must govern what is shared across writes, kept apart during review. Also, saved across handoffs. Otherwise hidden assumptions collide without anyone noticing.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Microsoft Research's Magentic-One (arXiv:2411.04468) sets out control of general multi-agent work. Its orchestrator, the agent in charge, keeps two ledgers. The Task Ledger holds given facts, facts to look up, facts to derive, educated guesses and the plan. The Progress Ledger has a stall counter. When work loops, the counter triggers a new plan.
  - *Research labs:* Frontier labs split into two patterns across 2025-2026. One uses outside orchestrators with scoped limits. Anthropic's June 2025 research system used a lead agent with read-only workers. It cost about 15x the tokens of single-agent chat (Assumed: the source reports it, not checked here). OpenAI's Routines and Handoffs use scoped instructions, scoped tools and structured handoffs. The other pattern, xAI's Grok 4.20 Multi-Agent (grok-4.20-multi-agent-0309, 2026), runs a 4-agent debate inside one web interface call (Assumed). Its throughput is about 4x lower: 9 RPS and 2.5M TPM, against 37 RPS and 10M TPM (Assumed). RPS means requests per second. Also, TPM means tokens per minute.
  - *Companies:* Company agent builders settled on strict separation of reading and writing. Cognition documented that parallel-writer swarms fail from clashing hidden write decisions. The source dates this to June 12, 2025 and April 22, 2026. Reliable setups pair one writer with parallel read-only helpers and reviewers with no shared context. LangChain's June 2025 guidance on clear limits for passing context matches this.
  - *The gap between them:* Marketing treats multi-agent swarms as free parallel work. Primary 2025-2026 engineering evidence shows otherwise. Uncoordinated parallel writers corrupt shared state. Read-only swarms cost about 15x the tokens (Assumed: the source reports it, not checked here). In-model multi-agent calls give up about 4x throughput and outside auditing, for a hidden internal debate (Assumed).
- **Disproof Test:** how to prove it wrong. Let parallel writers edit linked code modules with no single-writer lock and no shared ledger. Compare them, at equal token cost, with one writer plus fresh reviewers. If both show the same defect rate, hidden-context write clashes are not the limit. The same holds if removing Magentic-One's stall counter leaves long-task completion unchanged.
- **Source file and its SHA-256 fingerprint:** `9bc19ffede75fc1975dc4029d37637427c94dca475f0350e675982d4b989b8a4` (`frontier-signal-atlas` -> `sources/multi-agent-convergence-2026.md`)

<!-- Speaker Notes: Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms. When two agents edit the same draft at once, each makes hidden choices the other cannot see. Their changes clash because key notes never pass between them. Teams let one writer change the draft while helpers gather notes in parallel. A fresh helper with no shared notes then checks the result. A two-part ledger tracks facts and stalls, so the team knows when to change plans. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 9bc19ffede75fc19 (claims_allowed: false). -->

---

# Code-Enforced AI Harnesses, Sandboxes & Three-Tier Evaluation Pyramids
**How far it has come:** `maturing` (well understood, with clear engineering trade-offs) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `agent-os-platform` | `claims_allowed: false`

- **What this is:** A harness is the code around an AI model. A code-enforced harness puts the agent's safety rules into that software, not into the prompt. A three-tier evaluation pyramid checks work in three layers: fast code checks first, then an AI judge, then human review.
- **Why It Is a Problem:** A safety rule in a prompt fails when the agent reads outside files. The same rule written in code holds. This subtopic explains why.
- **When This Answer Flips:** Prompt-only safety is enough in one case only. The agent has no tools that write, no secrets, and never touches untrusted outside files.
- **What teams change:** Teams used to write safety limits, retry caps and grading into clear everyday prompts. Now they move these into deterministic harness code, which gives the same result every run. They run the agent in an isolated sandbox, a sealed workspace. And they test work with the three-tier pyramid.
- **Why the Mechanism Works:** Permissions and network isolation enforced in software stop untrusted tool outputs from triggering unauthorised writes. Fast code checks run before the AI and human reviews. So they catch clear-cut bugs cheaply.
- **The limit underneath (Boundary Constraint):** Safety holds only when the running software blocks disallowed actions. Asking a model that works by chance to refuse them is not enough.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Security and agent research shows that safety rules in a prompt fail under indirect prompt injection. That means hidden instructions inside outside data the agent reads. Models read that data in the same stream as their system instructions. So safety needs software isolation and hard limits on what the agent can do.
  - *Research labs:* Google Cloud's Advent of Agents, Season 4 Day 04 and Season 3, sets out four code-enforced pillars. First, session, state and memory are kept separate. Second, workflow graphs built with MCP, a standard way to connect tools. Also, ADK have retry caps. Third, execution runs in a sandbox with software-enforced permissions. Fourth, a three-tier pyramid uses code checks, an evidence-based AI judge and human review.
  - *Companies:* Company deployments often leak credentials or ship unreliable user experiences. This happens when teams rely on polite system prompts and a single layer of checks. Isolated test sandboxes with layered checks, code checks first, cut both the openings for attack and the cost of human review.
  - *The gap between them:* Prompt rules cannot replace software enforcement. The source reports small verification labs that run without GPUs. Prompt-only defences let through 24.7% of indirect injections (Assumed: the source reports it, not checked here). Code-enforced sandboxes let through 0.0% (Assumed). The three-tier pyramid caught 96.3% of defects (Assumed). It cost 88.2% less than full human review (Assumed).
- **Disproof Test:** how to prove it wrong. Run an adversarial set of indirect prompt injections against a prompt-only guardrail. Use no software permission checks and no sandbox. If it allows zero unauthorised tool calls, code-enforced limits are not needed.
- **Source file and its SHA-256 fingerprint:** `4b8edf4a59e6332cd5562982fec0bf382f837fe71a7ebcb401f9d4e162668894` (`agent-os-platform` -> `knowledge/google-advent-of-agents/research/deep-surveys/06-code-enforced-sandboxes-and-obsidian-governance.md`)

<!-- Speaker Notes: Code-Enforced AI Harnesses, Sandboxes & Three-Tier Evaluation Pyramids. A note telling an agent to stay safe sits in the same reading stream as a hostile outside file. The outside file can trick the agent into ignoring the note. A lock in software sits outside that stream, inside a sealed box. Fast code checks then stop bad actions before any person sees them. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 4b8edf4a59e6332c (claims_allowed: false). -->

---

# 4-Tuple Agent Benchmarks & Pass@k vs. Pass^k Reliability
**How far it has come:** `maturing` (well understood, with clear engineering trade-offs) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `agent-os-platform` | `claims_allowed: false`

- **What this is:** An agent benchmark is a fixed test for AI agents. The 4-tuple names its four parts: the request, the environment, the stopping rule and the scorer. Pass@k asks whether at least one of k tries worked. Pass^k asks whether all k tries worked.
- **Why It Is a Problem:** An agent can look almost perfect on a five-try demo reel. It can still break on most real customer runs.
- **When This Answer Flips:** Pass@k is the right score in one case. That is offline brainstorming, where a person picks the best of five answers and ignores the four misses.
- **What teams change:** Teams used to report a headline pass@k score or raw judge accuracy. Now test harnesses state all four parts of the 4-tuple. They report pass^k consistency. They also report how well the AI judge agrees with human labels after calibration, which means checking and adjusting it against those labels.
- **Why the Mechanism Works:** Separating at-least-once success from every-time success exposes flaky runs before launch. Checking scorers against human labels catches judges that approve everything. Those judges push headline percentages up.
- **The limit underneath (Incentive or Proxy Gap):** When a team tunes for pass@k or raw judge accuracy, it tunes a stand-in for the real goal. Teams then mistake occasional luck for dependable automation.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A Stanford course on agent evaluation describes agent tests as a 4-tuple: request, environment, stopping rule and scorer. The source names Terminal-Bench, SWE-bench, AutoMetrics and AutoLibra. The course separates what an agent can sometimes do, pass@k, from how consistently it does it, pass^k.
  - *Research labs:* Labs combine deterministic test environments with calibrated AI judges. Examples are Terminal-Bench containers and SWE-bench locked tests. Labs also build scoring rubrics from data. This catches judge bias, effects of answer order and silent benchmark leaks.
  - *Companies:* Buyers find that an agent with high single-try or pass@5 demo numbers still fails customers repeatedly. A 0.70 success rate per try gives pass@5 = 99.8% (Assumed: the source reports it, not checked here). The same rate gives pass^5 = 16.8% across five runs in a row (Assumed).
  - *The gap between them:* Public leaderboards tune for best-of-k capability. Company service agreements pay for every-try consistency. In a course verification lab named in the source, an uncalibrated judge showed 82.8% raw accuracy (Assumed: the source reports it, not checked here). Its MCC, a balanced score, was only 0.291 (Assumed). After calibrating the rubric and checker, MCC reached 0.884 (Assumed).
- **Disproof Test:** how to prove it wrong. Pick some agents by pass@k and raw judge accuracy. Pick others by pass^k and calibrated MCC, a balanced score. If both groups show the same rate of incidents in real use, consistency scores add no decision value.
- **Source file and its SHA-256 fingerprint:** `7a80b127eb037fe5df2af2bdcb292daacf04f4aa77e365e6e386e4f0220f8ea4` (`agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/07-four-tuple-evals-pass-k-and-autometrics.md`)

<!-- Speaker Notes: 4-Tuple Agent Benchmarks & Pass@k vs. Pass^k Reliability. A highlight reel asks only whether the agent succeeded once in five tries. Real users need every try to work. Even a small slip rate turns a good reel into a broken run of tries. An unchecked judge with a loose rule hides those slips behind high headline scores. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 7a80b127eb037fe5 (claims_allowed: false). -->

---

# Reflective Prompt Evolution (GEPA) vs. Scalar-Reward RL
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `agent-os-platform` | `claims_allowed: false`

- **What this is:** GEPA is a method that improves an agent's prompt by reading its failure logs. It is reflective prompt evolution: a model reads what went wrong and rewrites the instructions. Scalar-reward RL instead adjusts the model's weights, its learned numbers, from a single pass or fail number.
- **Why It Is a Problem:** An agent keeps failing a multi-step job. Also, the team has only a hundred tries. A single score per try says little about what to fix. Reading the failure log can beat tuning weights from that score.
- **When This Answer Flips:** The answer changes once there are tens of thousands of cheap, checked tries. It also changes when the skill must be built into the weights so it runs fast.
- **What teams change:** Older methods updated the model only from a single reward number. Optimisers such as GEPA instead change the prompt by reading the execution traces. A trace is the full log of an agent's steps. GEPA keeps a Pareto frontier of prompt candidates across slices of the task. A Pareto frontier is the set of candidates that no other candidate beats on every slice.
- **Why the Mechanism Works:** Reading the error log tells the proposer which step failed and why. Without it, the learner must guess from one pass or fail number. That guessing takes thousands of blind trials.
- **The limit underneath (Sample Support Limit):** Teams often have only dozens or hundreds of real agent runs. Rich text feedback on each run lets them improve without waiting for tens of thousands of runs.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A Stanford course on agents and an ICLR 2026 paper that introduced GEPA study this choice. Reward-based weight updates throw away the rich text in error traces. Reflective prompt evolution reads full errors and proposes targeted edits to the instructions. The source says it needs orders of magnitude fewer trials.
  - *Research labs:* Frontier labs run both kinds of optimiser. Fast outer-loop optimisers for prompts and harnesses, such as MIPROv2, GEPA and DSPy, adapt to domains with little data. Slow inner-loop weight training, such as SFT, group-scored policy training and on-policy distillation, starts once thousands of checked traces exist. SFT means training on example answers. Also, group-scored policy training is an RL method. Labs use weight training when speed demands behaviour built into the model.
  - *Companies:* Company agent teams rarely have 10,000+ clean trials per workflow (Assumed: the source reports it, not checked here). They also change rules and web interfaces often. Jumping straight to RL fine-tuning spends GPU budget on tasks that go stale. Careful prompt evolution guided by traces captures most early reliability gains.
  - *The gap between them:* Teams treat prompt tuning and RL weight training as rivals. They are tools for different amounts of data. In a course verification lab that runs without GPUs, trace-guided evolution reached 0.927 in 120 trials (Assumed: the source reports it, not checked here). Scalar-reward RL reached 0.533 with the same budget (Assumed). The evolution method also kept a 15-candidate Pareto frontier (Assumed).
- **Disproof Test:** how to prove it wrong. Give scalar-reward RL and trace-guided prompt evolution the same budget of 100 trials (Assumed: the source reports it, not checked here). Test both on new multi-step agent tasks. If RL matches or beats prompt evolution, text traces do not give the claimed advantage in data needs.
- **Source file and its SHA-256 fingerprint:** `0d8d43b81d95b34600a9776edf5b907f091219b969664a4085c54f0fbe0a2671` (`agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/05-prompt-vs-weight-optimization-and-gepa.md`)

<!-- Speaker Notes: Reflective Prompt Evolution (GEPA) vs. Scalar-Reward RL. One pass or fail score hides where a long task broke. With only a hundred tries, guessing from that bare score wastes almost every run. The failure log shows the exact broken step, so the notes can be rewritten at once. Keeping the best notes for each task slice stops one fix from breaking another job. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: 0d8d43b81d95b346 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 10 subtopics in `end_to_end_ai_agents_systems_safety_and_trust` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json` (fingerprint starts `17ab3e88da55209d`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/harness_vs_weights_loop.json` (fingerprint starts `2e14f2e0819d0d26`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/computer_use_gui_grounding.json` (fingerprint starts `8496276ecd83d001`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json` (fingerprint starts `6456b7d7d55889fe`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/sandboxing_credentials_and_monitors.json` (fingerprint starts `404cf6812d85f221`)
  - `cmu-11768-ai-agents-concepts-research` -> `analysis/why-ladder/human_multi_agent_trust_and_delegation.json` (fingerprint starts `78363a3e0c556231`)
  - `frontier-signal-atlas` -> `sources/multi-agent-convergence-2026.md` (fingerprint starts `9bc19ffede75fc19`)
  - `agent-os-platform` -> `knowledge/google-advent-of-agents/research/deep-surveys/06-code-enforced-sandboxes-and-obsidian-governance.md` (fingerprint starts `4b8edf4a59e6332c`)
  - `agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/07-four-tuple-evals-pass-k-and-autometrics.md` (fingerprint starts `7a80b127eb037fe5`)
  - `agent-os-platform` -> `knowledge/stanford-cs329z/research/deep-surveys/05-prompt-vs-weight-optimization-and-gepa.md` (fingerprint starts `0d8d43b81d95b346`)
- **The longer write-up of this topic:** `docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
