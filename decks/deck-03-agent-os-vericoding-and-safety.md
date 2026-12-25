# DECK-03: AgentOS: Checked Code Changes and Safe Tool Use

> **Hard permission locks, automatic tests and honest rules for groups of AI agents.**
>
> This talk explains why AI programs that write code fast still leave teams waiting to ship safely. It is for software, agent platform and security teams, with or without a background in formal methods. You will learn which automatic checks and permission limits catch bad changes, where they stop, and which test would prove the idea wrong.
>
> **For:** Software Engineering, Agent Platform & Security Teams · **Length:** about 25 minutes, 11 slides · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` (no claim is approved until a person finishes the Meaning Review)

---
## Slide 1: AgentOS: Checked Code Changes and Safe Tool Use
*Track talk · DECK-03 · about 2.0 minutes*

**Hard permission locks, automatic tests and honest rules for groups of AI agents.**

- Fundamental limit: hard boundaries. Some rules and permissions must never be crossed, so a machine must enforce them.
- This talk covers 2 topics (Measured) and 10 trends with pinned evidence (Measured).
- A laptop lab, `lab03_vericoding_authority_gates`, tests the main idea. The talk also draws on 8 pinned papers (Measured).
- Every claim here is still a draft awaiting human review: `draft_awaiting_meaning_review`, `claims_allowed = false`.

> **Speaker Notes:** Introduce AgentOS to software engineering, agent platform and security teams. AgentOS is this project's platform plan for AI coding agents. A coding agent is an AI program that writes and changes code, and runs tools, on its own. Start with the plain question: why does faster code writing not mean faster safe releases? Pinned evidence means each claim names its source file and a fingerprint code that shows the file has not changed.

---
## Slide 2: Faster Code Generation Floods Review and Tool Risk
*The problem · about 2.5 minutes*

**Why does writing code ten times faster still leave teams stuck waiting to ship safely?**

- Problem: faster code writing moves the wait to broken releases and tired reviewers.
- Why it is hard: people miss quiet rule breaks in huge changes. Tests often check only the easy cases.
- Everyday words in the record: draft, gate, map, cage, proof.

> **Speaker Notes:** Coding programs can write thousands of lines in minutes. Human reviewers then face piles of neat-looking edits with quiet bugs inside. Faster typing alone moves the wait to broken releases and tired reviewers. Without automatic checks and tight permission limits, one bad edit can damage live data or running services.

---
## Slide 3: Five Whys: Why Human Review Alone Misses Automated Bugs
*Root cause, step by step · about 3.0 minutes*

**Five cause-and-effect steps, each one leading to the next.**

- First cause: unchecked code moves the time cost from writing code to finding bugs and fixing outages.
- Second cause: clean formatting hides broken rules across files. Human attention drops on huge changes.
- Third cause: a program can pass three narrow examples and still break unlisted edge cases or security rules.
- Fourth cause: one stray command or database edit can cause damage that cannot be undone.

> **Speaker Notes:** The fifth why names the limit at the bottom: hard boundaries in logic and permissions. Software rules, type checks and permission locks must be enforced by machines, not hoped for. A type check is an automatic test that each value has the expected kind, such as a number or text.

---
## Slide 4: Checks and Locks Catch Bugs
*How the fix works · about 3.0 minutes*

**Strict permission limits cap what any automated tool can touch without human approval.**

- What changed: coding-agent pipelines now run checks before a human sees a change. They use authority maps, sealed replay spaces and formal rule checks.
- Direct cause: automatic boundary checks reject forbidden changes in seconds. That shrinks the part of each change a human must understand.
- Underlying rule: running rule checks and sealed tests on every draft removes broken edits before a reviewer opens the change.

> **Speaker Notes:** Walk across the diagram from left to right. First, write clear rules that a machine can check. An authority map records which parts of the code each change may touch. Second, run compilers, type checks, broad tests and sealed test spaces on every edit. A sealed test space runs the code away from real data and live services. Third, a human reads only the edits that pass. Strict permission limits cap what any automated tool can touch without human approval.

---
## Slide 5: Agents: Theory vs. Live Use
*Three views: universities, research labs, companies · about 3.0 minutes*

**Main gaps across the 10 pinned trends in this area (Measured).**

- Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills: the software around an agent, and tool instructions loaded only when needed. Status: growing fast. Limit: waiting for data to move.
- Context Engineering, Spec-Driven Dev & Authority Maps: choosing what an agent reads, and writing the rules first. Status: in use at companies. Limit: missing or wrong information.
- Agentic Code Review, Security Noise & The Understanding Bottleneck: AI review of code, and humans who cannot keep up. Status: held up by an unsolved problem. Limit: score versus real goal.
- Coding Evals, Benchmark Contamination & Private Repo Regression Suites: tests of coding agents, and test answers leaking into training data. Status: held up by an unsolved problem. Limit: score versus real goal.

> **Speaker Notes:** Gap for agent harnesses (`sha256:0f343391`). Companies first handed every raw tool to the agent at once through MCP, a standard for connecting tools to AI agents. The CS146S course and this project's lab show the cost. Loading 120 always-on tool descriptions used 22,800 tokens per turn (Simulated). Loading skills only when needed used 3,780 tokens per turn (Simulated). A token is a word piece the model reads. Gap for context engineering (`sha256:59a95f9e`). Teams assume an `AGENTS.md` file fixes context errors. The Switchyard codebase from the CS146S course shows the opposite. There, `AGENTS.md` said 'at-most-once' and 'API assigns IDs'. Accepted design records `ADR-0009/0008` required 'at-least-once' and 'router assigns IDs'. An unranked root file then feeds the agent wrong instructions.

---
## Slide 6: Simulated Check: Automatic Gates Cut Escaped Code Bugs in Half
*Lab results (Simulated) · about 2.5 minutes*

**Authority maps and rule checks catch boundary bugs before human review (Simulated). They cut the bugs that slip through.**

- Test bugs planted in the code: 25 (Simulated).
- Bugs missed by human review alone: 10 (Simulated).
- Bugs missed with automatic checks plus review: 5 (Simulated).
- Drop in bugs that slip through: 50.0% (Simulated).

> **Speaker Notes:** Every number on this slide comes from a small laptop simulation. It is not a measurement of a real engineering team. Rerun it with `python3 labs/run_all_labs.py`; it gives the same numbers each time. Planted bugs are known mistakes put in on purpose. Because the lab knows every planted bug, it can count how many each method misses.

---
## Slide 7: AgentOS: Agents Inside Checks and Limited Permissions
*Platform plan · about 2.5 minutes*

**AgentOS runs coding and operations agents inside tool locks with the fewest permissions needed. It adds authority maps, sealed replay spaces that cannot be changed, and formal rule checks.**

- Live workspaces: `/agents`, `/operations`, `/`.
- Failure it avoids: relying on prompts that ask the model to refuse risky actions. A fixed tool lock blocks the same actions every time.
- Next 2-week target (Planning estimate): enforce tool locks, authority maps and TITO checked step logs in long-running AgentOS jobs.

> **Speaker Notes:** AgentOS is this project's platform plan for coding agents. A tool lock with the fewest permissions lets an agent use only the actions its task needs. A sealed replay space records each run so that it can be replayed and checked later. A formal rule check proves that a stated rule still holds after a change. The plan changes review from reading raw changes line by line to checking that stated rules still hold.

---
## Slide 8: Where This Rule Holds, and Where It Stops
*Exact boundary · about 2.0 minutes*

**The direct cause and its limits, with no shortcuts.**

- Where the rule stops: automatic gates catch only rules that someone has written down. Unstated product intent still needs human design review.
- Limit behind this boundary: hard boundaries that software must not cross.
- Linked stress tests: 4 benchmarks recorded in this repo (Measured).

> **Speaker Notes:** Automatic gates check only the rules someone has written down. What the product should do, when nobody has stated it, stays outside their reach. People still need to review the design for that.

---
## Slide 9: What Would Prove This Wrong?
*Disproof test and stop rules · about 2.5 minutes*

**The gate design fails if authority maps and rule checks cut slipped bugs by less than 20% (Planning estimate). It also fails if their upkeep costs more time than review saves.**

- Stop rule: stop writing formal rule checks if upkeep takes more than 3 engineer-days per module (Planning estimate). Also stop if fewer than 60% of rules are proved automatically (Planning estimate).
- Review status: `draft_awaiting_meaning_review` (`claims_allowed = false`). No claim here is approved yet.

> **Speaker Notes:** The disproof test counts the bugs that slip past review, with and without the gates. It also counts the hours spent keeping the gates up to date. If the gates cost more time than they save, the design fails. A module is one separate part of a codebase.

---
## Slide 10: Software Factories Outlook (2026–2031)
*Forecast, 2026–2031 · about 2.5 minutes*

**Forecast: by 2031, routine bug fixes, code moves and test updates may run through automatic checked pipelines. Engineers would focus on system rules, security boundaries and product design.**

- Forecast for 2027–2028: teams may stop reading raw AI changes line by line. They would write change rules, automatic rule checks and locked test spaces that filter drafts.
- Forecast for 2028–2030, the next hard problem: stating exact business intent, and keeping change-rule maps current as products change.
- Likely buyers: mid-size and large software organizations, company IT modernization teams, and security-focused finance, health and infrastructure companies.
- Market view: raw code autocomplete may become built in and cheap.

> **Speaker Notes:** Say plainly that this slide is a forecast and a market view, not a result. Possible products are change-authority mapping tools, automatic rule-test generators, sealed replay spaces for coding agents, and pipelines that move old code to new systems.

---
## Slide 11: Practical Checks Before Adopting Coding and Tool Agents
*Next steps · about 2.0 minutes*

**Full whitepaper: `whitepapers/wp-04-ai-native-software-factories-and-vericoding.md`.**

- Read WP-04: Why Faster Code Generation Stalls Without Hard Checks and Authority Maps.
- Open all 10 trend packets (Measured) and the 8 pinned papers (Measured). A trend packet is the record file for one trend.
- Run the laptop lab `lab03_vericoding_authority_gates` on your own machine. It needs no graphics card.
- Before anyone publishes a claim, complete human Meaning Review in the Workbench.

> **Speaker Notes:** Close with one concrete step. First, run `python3 labs/run_all_labs.py` and check that the lab numbers from this talk come back. Then pick one trend packet and complete its Meaning Review in the Workbench. Meaning Review is a person checking what a claim means before anyone may publish it. Take questions about real release problems where unchecked agent changes caused harm.
