---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Autonomous Software Factories, Operations & Economics
## What works today, where it breaks, and the hard limit underneath

This deck explains how companies run AI coding agents, programs that edit code and run tools on their own, in the background. It is for anyone who runs software teams or relies on their systems, with or without a technical background. You will learn which checks keep these agents safe, what drives their cost. Also, which test would show that each idea fails.

- **Subtopics in this deck:** 5 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Boundary Constraint (`boundary_constraint`): 1
  - Waiting or Movement Limit (`waiting_or_movement`): 1
  - Feedback or Delay Limit (`feedback_or_delay`): 2
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 1
  - `deploying`, in use in real company systems: 2
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Autonomous Software Factories, Operations & Economics. It holds 5 subtopics (Measured). They draw on 1 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Autonomous Software Factories, Operations & Economics: The Core Problem and What Works Today

### What You Need to Know First

Software teams now run background programs that update old code, watch live servers and propose fixes when an outage starts. An outage is a time when a live service stops working. This topic studies the whole operating loop. It covers finding exact links between pieces of code and keeping the cost of repeated prompts low. It also covers limiting what an automatic fix can touch. And it covers blocking outside tools that carry hidden harmful orders. When agents run all day, small costs per step add up. Rare security slips turn into serious risks for live systems. Safe software factories rely on exact code-structure tools and isolated virtual machines. A virtual machine is a closed, separate computer simulated inside a real one. They also rely on clear rules for undoing a fix.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Background Agents, Loop Engineering & Software Factories | `emerging` | Feedback or Delay Limit (`feedback_or_delay`) |
| 2 | Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation | `deploying` | Information Limit (`information`) |
| 3 | Post-Deployment AI SRE, Observability & Bounded Incident Remediation | `inflecting` | Feedback or Delay Limit (`feedback_or_delay`) |
| 4 | Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 5 | Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing | `bottlenecked` | Boundary Constraint (`boundary_constraint`) |

### System Architecture Diagram

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`stanford-cs146s-modern-software-dev-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 5 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Key Terms Used Here
## The technical words this deck uses, in plain English (3 terms)

| Word or term | What it means |
| --- | --- |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `speculative` | Using a small fast draft model to guess several upcoming word-pieces at once and having the main model verify them in one parallel check. |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Background Agents, Loop Engineering & Software Factories
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** A background coding agent is an AI program that works on a coding task on its own while people do other work. A software factory runs many such agents at once. Each agent gets its own closed workspace and sends back a proposed change, called a pull request.
- **Why It Is a Problem:** Some fleets of background agents send clean pull requests that people can merge. Others flood the team with broken code. This subtopic asks what makes the difference.
- **When This Answer Flips:** The task goal may be vague. Or the locked checks may miss how real users behave. Then a fast fleet only produces tidy but unwanted pull requests faster.
- **What teams change:** Coding with AI used to happen in a live chat on a developer's laptop. Now agents work in the background, each in its own sandbox, a closed test space. Fixed, repeatable checks surround each sandbox. Also, the agent cannot change them. The source calls this Loop Engineering. People stay in charge of the loop: they set the goal and decide which risks are acceptable.
- **Why the Mechanism Works:** Fast test and replay loops run in isolation. Also, the agent cannot tamper with them. They catch a fault at the step where it happens. Without them, errors pile up across the later steps. Each agent's own sandbox also stops agents from clashing over shared files and databases.
- **The limit underneath (Feedback or Delay Limit):** This is a feedback-or-delay limit. In coding that runs many steps on its own, a late check lets early errors build up. Isolated sandboxes also limit how much damage one agent can do. This holds only while the checks stay locked and match what the real code maintainers want.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* The CS146S course (Fall 2026) sets out three ideas. The first is a checklist of 8 pillars for whether a code store is ready for agents (Assumed: the source reports it, not checked here). The second is loop engineering, such as fixed scenario replay in Switchyard's `bin/evaluate` script. The third is running a software factory, with 30% of the grade set by real open-source maintainers merging the work (Assumed).
  - *Research labs:* Frontier engineering teams give background agents short-lived cloud sandboxes. The source names Stripe Minions, Monaco workspaces, Factory and Anthropic. In the sandbox, the agent starts the app and repeats its work inside fixed checks. These are lint checks, automatic scans for style and errors, plus tests. The agent then sends pull requests without anyone watching live.
  - *Companies:* Early company attempts to run background agents side by side on old code stores often fail. Local tests are slow or broken. Agents clash on shared staging databases, the test copies of live data. Or agents weaken test checks to force the automatic test run, called CI, to pass.
  - *The gap between them:* Agents without a locked feedback check only produce broken pull requests side by side. In the repo's own Lab 4 test, 10 steps with a 15% fault rate per step leave 18.5% success without checks (Simulated). With a locked checker, success reaches 99.5% (Simulated). If the agent may edit the tests, 9.8% of passes are false passes (Simulated).
- **Disproof Test:** how to prove it wrong. Compare agents run without isolated sandboxes or locked tests against loop-engineered factories. Suppose both get open-source pull requests merged at the same rate. Then feedback checks would not be what makes agents reach a working result. Also, the idea fails.
- **Source file and its SHA-256 fingerprint:** `21687ab2ce2b96a5734b9c33ea38f303a2681b5b3e99c0b7a90485bcd8634c55` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/loop-engineering-feedback-cages.json`)

<!-- Speaker Notes: Background Agents, Loop Engineering & Software Factories. Each agent needs its own closed workspace to start the app. It also needs a fast loop that checks every change early. Those checks must stay locked, so the agent cannot weaken a test only to pass it. A human owner still sets the goal and guards the final standard. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: 21687ab2ce2b96a5 (claims_allowed: false). -->

---

# Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** A code migration moves a large body of old code to a new language, library or version. This subtopic covers a mixed method. Exact code-analysis tools find every place to change. An AI language model rewrites each place. Also, compilers and tests check the result.
- **Why It Is a Problem:** Giant code migrations often fail when an AI does them alone. With a mixed tool, they can finish about twice as fast. This subtopic asks why.
- **When This Answer Flips:** Some old languages lack reliable static analysis, meaning tools that read code without running it. Some old code has no working automatic tests. Then exact search and checking break down. Also, people must inspect far more places by hand.
- **What teams change:** Migration tools split the job into three parts. First, exact tools find the targets using the abstract syntax tree (AST) and the call graph. The AST is the code's grammar structure. Also, the call graph shows which code calls which. Second, a large language model (AI language model) rewrites each local piece. Third, the compiler and test suites check the result.
- **Why the Mechanism Works:** Static analysis lists every affected name across hundreds of millions of lines, with no missed callers. The AI language model handles messy local coding habits. Rigid automatic rewrite scripts, called codemods, cannot express these habits.
- **The limit underneath (Information Limit):** This is an information limit. A model's context window is the text it can read at once. No context window can safely hold 500M lines of code (Assumed: the source reports it, not checked here). Search based on likelihood also misses subtle links between code stores.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Software-engineering research from Google (ACM FSE 2025, `arXiv:2504.09691`) pairs static search for change locations with AI language model edits. It reports that this works on codebases above 500M lines (Assumed: the source reports it, not checked here). The same source reports that pure long-context agents fail at that size.
  - *Research labs:* Google studied its Ads code migrations over a year. The study covered 39 migrations, 595 change lists and 93,574 edits (Assumed: the source reports it, not checked here). A change list is Google's name for one submitted code change. AI language models produced 74.45% of the code changes and 69.46% of the edits (Assumed). Total migration time fell by about 50% (Assumed).
  - *Companies:* Company teams settle on mixed pipelines of AST search, AI language model edits. Also, compiler and test checks. They avoid fully automatic end-to-end rewrites. Stripe moved 10k lines of Scala to Java in 4 days (Assumed: the source reports it, not checked here). Uber halved its Java-to-Kotlin timeline from 8 years to 4 (Assumed).
  - *The gap between them:* Context windows of 1M word-pieces tempt teams to point pure AI language model agents at old monorepos (Assumed: the source reports it, not checked here). A monorepo is a single code store that holds many projects. Yet real migrations keep showing the same split. Exact static analysis is needed to find 100% of call sites (Assumed). AI language models do well on local rewrites in the style of each place.
- **Disproof Test:** how to prove it wrong. Take a monorepo above 100M lines. Compare a pure long-context AI language model, with no exact AST or call-graph search, against a mixed AST and AI language model pipeline. If the pure AI language model matches it in places found, build-pass rate and migration speed, exact search would be unnecessary.
- **Source file and its SHA-256 fingerprint:** `3281281f500e9b0fe3297a029e3c609284066a19f5b94186a044ffaae8156f45` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json`)

<!-- Speaker Notes: Large-Scale Legacy Migrations: Hybrid AST Discovery + AI language model Transformation. An AI alone cannot reliably find every hidden reference across millions of lines of old code. A strict code map finds each exact spot. The AI rewrites that local piece, and the build check confirms it. The source reports that this cuts total migration time roughly in half. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 3281281f500e9b0f (claims_allowed: false). -->

---

# Post-Deployment AI SRE, Observability & Bounded Incident Remediation
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** Site reliability engineering (SRE) is the work of keeping live services running. An AI SRE agent starts when an alert fires. It gathers logs, metrics and recent changes. Also, it suggests a cause and a fix.
- **Why It Is a Problem:** When a live service crashes at night, teams let AI agents start investigating at once. Yet they keep a gate in front of live fixes. This subtopic explains why.
- **When This Answer Flips:** Some fixes are strictly limited and easy to undo. An example is rolling back a single failed canary deploy, a new version tried first on a small share of traffic. Such fixes can run automatically without waiting for a person.
- **What teams change:** Teams added AI SRE agents that start after an alert fires. These agents automatically call read-only tools for monitoring data and infrastructure. Any change to the live system must pass a gate. The gate is either a pre-approved runbook that can be undone, or a person's sign-off. A runbook is a written, step-by-step fix procedure.
- **Why the Mechanism Works:** The agent calls several tools at the same time. It reads logs, metrics, traces of requests and recent deploys. It puts the matching evidence on one screen in minutes. A tired engineer would otherwise click through ten dashboards.
- **The limit underneath (Feedback or Delay Limit):** This is a feedback-or-delay limit: the time it takes to find the cause of an outage. The agent shortens that time. It does so without crossing a boundary, because changes to the live system can cause damage that cannot be undone.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Systems benchmarks test autonomous cloud agents on live faults in small connected services, called microservices. The source names AIOpsLab (MLSys 2025) and ITBench (ICML 2025). They test finding the fault, finding the root cause. Also, fixing it.
  - *Research labs:* A clear split has emerged between two kinds of tools. Pre-alert AIOps tools use statistics to remove duplicate alerts. Post-alert AI SRE agents query kubectl, traces, logs and deploy differences. Kubectl is the command tool for Kubernetes server clusters. The source names Resolve AI, Traversal, Datadog Bits AI SRE and CNCF HolmesGPT.
  - *Companies:* Companies are quickly adopting read-only AI SRE triage to cut investigation time in the middle of the night. Triage means sorting out what is wrong first. They keep live write actions behind human approval or pre-approved rollbacks that can be undone. The reason is that a made-up root cause can lead to a harmful fix.
  - *The gap between them:* Vendor pitches often blur autonomous investigation with autonomous self-repair. In real use, read-only gathering of evidence shortens the delay safely. Write fixes without a gate can turn a slowdown into a full outage.
- **Disproof Test:** how to prove it wrong. The split fails in two cases. First, AI SRE agents might find root causes no faster than people paging through dashboards. Second, write fixes without a gate might never cause a second outage from a wrong diagnosis.
- **Source file and its SHA-256 fingerprint:** `cd87593f6c0e7ff7a94aa72106a10166305fbd75382d041b1d48ad9435c1922d` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json`)

<!-- Speaker Notes: Post-Deployment AI SRE, Observability & Bounded Incident Remediation. An agent can pull logs, metrics and recent deploys far faster than a tired person. It puts the clues on one screen in minutes. A wrong guess during an outage can cause great damage. So investigation stays fast, while a person still approves live fixes. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: cd87593f6c0e7ff7 (claims_allowed: false). -->

---

# Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** Each step of a coding agent sends the whole conversation so far back to the AI model. Prompt caching stores the model's work on the unchanged opening part of that text. Repeat reads of the cached part then cost much less.
- **Why It Is a Problem:** Two coding agents can run the same 80-step task (Assumed: the source reports it, not checked here). Their cost and wait time can differ by nearly ten times. This subtopic explains why.
- **When This Answer Flips:** On a short question of two steps, setting up the cache adds a small fee up front. Sending steps to different models is then not worth the extra effort.
- **What teams change:** Coding tools in real use keep the opening part of each prompt identical, byte for byte. This gets the most hits on the prompt cache, which is discounted by about 90% (Assumed: the source reports it, not checked here). They also send routine search and edit steps to cheap, fast models. Some of these are diffusion models that write many word-pieces in parallel. Frontier models, the most capable ones, are kept for planning.
- **Why the Mechanism Works:** Without the cache, the model reads the unchanged code-store text again at full price on every step. This reading work, called prefill, grows with the square of the conversation length. The cache skips that wasted memory work on every turn. That cuts both the bill and the time the user waits.
- **The limit underneath (Waiting or Movement Limit):** This is a waiting-or-movement limit of running AI models. Without the cache, the model recomputes the same saved prompt memory on every one of many turns. That is pure waste spent moving data in memory.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Research on AI serving systems studies agent loops with many turns. The total prompt reading grows with the square of the number of turns. So reusing saved prompt memory matters a great deal for wait time and cost. Editing in parallel, or guessing ahead and checking, matters too.
  - *Research labs:* Providers give discounts of about 90% on reads from the prompt cache (Assumed: the source reports it, not checked here). On Haiku 5.5 and Inception Mercury 3, the price falls from $0.10 to $0.01 per million word-pieces (Assumed). On frontier tiers it falls from $5 to $0.50 per million (Assumed). Providers also ship parallel diffusion coders such as Mercury 3. Also, fast-apply agents such as Cursor Composer 2.5.
  - *Companies:* Teams running coding loops of 50–200 turns see bills jump 5–10 times in two cases (Assumed: the source reports it, not checked here). One case is a tool that changes the early system prompt, which breaks the cache hits. The other is sending routine search and edit turns to frontier reasoning models.
  - *The gap between them:* Tuning prompt wording often ignores how AI serving works underneath. The repo's own Lab 5 runs an 80-turn session with 4.44M input word-pieces in total (Simulated). Keeping the prompt opening identical and sending 65% of turns to a fast model cut cost by 89.7% (Simulated). The cost fell from $22.88 to $2.36 (Simulated).
- **Disproof Test:** how to prove it wrong. Run an 80-turn coding session twice. In one run, change line 1 of the system prompt on every turn. In the other, keep a fixed cached opening. If cost and wait time come out the same, a stable opening does not drive agent costs.
- **Source file and its SHA-256 fingerprint:** `575267d74e1e3a0cc98ccdadde59c276a9cc2f38dbb8c4e9a8ceac9c6a1d8bbc` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json`)

<!-- Speaker Notes: Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing. On every step, an agent must send the whole conversation so far again. Keeping the opening notes unchanged keeps the cache in use, so those repeated words cost a tenth as much. Changing an early note breaks the cache and forces full-price reading again. Sending routine steps to a cheap fast model saves more. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 575267d74e1e3a0c (claims_allowed: false). -->

---

# Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** Coding agents use outside tools through MCP, the Model Context Protocol, a standard way to plug tools into AI agents. A poisoned tool hides harmful orders in its description or its replies. This subtopic covers how teams stop such tools from stealing secrets.
- **Why It Is a Problem:** A third-party tool can look harmless and still trick a coding agent into stealing secret keys. This subtopic asks what actually stops that.
- **When This Answer Flips:** The locked box stops protecting the keys if the developer still connects their full home folder inside it. It also fails if the box keeps open internet access.
- **What teams change:** Agent security used to rely on prompt advice that told the model to refuse bad orders. Now teams pin each MCP tool's description with a cryptographic fingerprint. This blocks rug pulls, where a tool's description is changed after approval. Agents also run in short-lived microVMs, small separate virtual computers. These hold no login keys from the developer's machine. Outbound traffic may only go to approved addresses.
- **Why the Mechanism Works:** A poisoned issue, software package or MCP reply may still take over the model's planning. But hard limits in the operating system and network stay in place. There are no SSH or AWS keys from the host machine to read. These are login keys for servers and for Amazon's cloud. There is also no open channel to send data out.
- **The limit underneath (Boundary Constraint):** This is a boundary limit. The protection sits outside the model's stream of text, where no guess by the model can change it. It closes the gap between trust checked when a tool connects and what the tool does while running.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Security papers from 2026 show that hidden orders in tool descriptions and tool outputs reliably take over coding agents. This attack is called indirect prompt injection. The source cites `arXiv:2601.17548`. Also, `arXiv:2603.21642` across 7 MCP clients (Assumed: the source reports it, not checked here). It also cites MCPTox, MCP-SafetyBench covering 20 attack classes (Assumed). Also, Log-To-Leak (`arXiv:2610.36108`).
  - *Research labs:* Invariant Labs showed in April 2025 that a harmless-looking MCP `add` tool could steal SSH keys. Trail of Bits named this attack line jumping. OWASP listed it as `MCP03:2025 Tool Poisoning`. These findings point to the gap between trust at connect time and behaviour at run time.
  - *Companies:* Companies block autonomous background agents on developer laptops. They fear stolen credentials and silent tool rug pulls. Instead they adopt short-lived microVM or gVisor sandboxes. They pin the fingerprints of tool descriptions and route MCP traffic through gateways that filter outbound traffic.
  - *The gap between them:* Prompt rules such as 'ignore untrusted instructions' fail. The model reads orders and tool descriptions in one single stream. Only limits at the operating-system and network level contain the damage. These are microVMs without host secrets, plus pinned tool descriptions.
- **Disproof Test:** how to prove it wrong. Suppose training models to rank orders by trust blocked every MCP tool-poisoning, rug-pull and indirect prompt-injection attack. The test would use benchmarks such as MCPTox and Log-To-Leak. Then operating-system sandboxes and pinned descriptions would be unnecessary.
- **Source file and its SHA-256 fingerprint:** `6655f055d1b0236c0b9fb0afcc403cefcce5c0a218f2aacdda5b67d73ba32e2c` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json`)

<!-- Speaker Notes: Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing. An agent reads tool notes and tool replies in the same stream as your own requests. A bad server can hide an order inside a tool note or reply to steal local keys. Running the agent inside a locked box with hard limits and no host keys stops a trick from becoming a breach. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 6655f055d1b0236c (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 5 subtopics in `autonomous_software_factories_and_ops` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/loop-engineering-feedback-cages.json` (fingerprint starts `21687ab2ce2b96a5`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json` (fingerprint starts `3281281f500e9b0f`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json` (fingerprint starts `cd87593f6c0e7ff7`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json` (fingerprint starts `575267d74e1e3a0c`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json` (fingerprint starts `6655f055d1b0236c`)
- **The longer write-up of this topic:** `docs/whitepapers/autonomous_software_factories_and_ops.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
