# AgentOS: Checked Code Changes and Safe Tool Use

> Hard permission limits, automatic tests, and clear change rules keep fast AI coding agents safe to ship.
>
> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`
>
> This talk explains why AI programs that write code fast still leave engineering teams waiting to ship safely. It is written for software, agent platform, and security teams, with or without a background in formal verification.

---
## 1. Hard Permission Limits and Automatic Checks Keep Coding Agents Safe
*AgentOS Architecture Brief*

**Why does generating code ten times faster still fail to speed up safe software releases?**

Because generating code is only half the job; without automatic rule checks and strict permission limits, human reviewers get buried in huge changes while subtle bugs and unsafe tool commands slip into live systems.

- Binding limit: hard boundaries in software rules and tool permissions that machines must enforce automatically.
- This synthesis covers 2 core topics, 10 evidence-pinned trends, and 8 pinned research papers.
- A exact, repeatable laptop simulation tests human review alone against automatic rule checks and authority maps on 25 planted bugs.
- Every claim stays at `review_status: draft_awaiting_meaning_review` and `claims_allowed: false` until a human completes Meaning Review.

> **Speaker Notes:** Introduce AgentOS to software engineering, agent platform, and security teams. AgentOS is this project's platform plan for AI coding agents—programs that write code and run tools on their own. Pinned evidence means each claim names its source file and a SHA-256 fingerprint that changes if the file changes.

---
## 2. Why Faster Code Writing Moves the Slowest step to Review and Outages
*The Verification Slowest step*

**Why does writing code ten times faster still leave teams stuck waiting to ship safely?**

When an AI program produces thousands of lines of clean-looking code in minutes, human attention drops on huge diffs and existing tests check only easy cases, shifting the delay from typing to broken releases and tired reviewers.

- Faster code generation moves the wait from writing lines to finding bugs and fixing outages.
- Human reviewers miss quiet rule breaks buried inside large, neatly formatted changes.
- Without tight permission limits, a single stray command can damage live data or running services.

> **Speaker Notes:** Explain that coding programs write thousands of lines quickly, leaving reviewers with piles of neat-looking edits that hide quiet bugs. Faster typing alone simply moves the delay to broken releases and exhausted reviewers.

---
## 3. Five Causal Steps From Fast Generation to Production Outages
*Root Cause Chain*

**Why do neat-looking AI code changes still cause silent outages after passing basic tests?**

1. **Why does unchecked speed create more rework later?**
   Unverified edits shift time cost from initial writing to debugging broken releases.
2. **Why do human reviewers miss bugs in AI-written code?**
   Clean formatting hides broken cross-file rules, and human attention drops across huge changes.
3. **Why do basic unit tests fail to catch those bugs?**
   A program can pass three narrow examples while breaking unlisted edge cases or security boundaries.
4. **Why can one mistake cause irreversible harm?**
   An agent with broad tool permissions can run a stray delete or database edit that cannot be undone.
5. **Why does this hit a hard boundary limit?**
   Software rules, type checks, and permission limits must be enforced mechanically by machines, not hoped for from polite instructions.

> **Speaker Notes:** Highlight the fifth step: hard boundaries in logic and permissions. A type check is an automatic test confirming each value has the expected kind, such as a number or text. Machines must enforce these boundaries at every step.

---
## 4. Authority Maps and Sealed Replay Spaces Filter Bad Edits Before Review
*How Checked Code Pipelines Work*

**Why do strict permission limits and pre-review checks shrink the burden on human reviewers?**

Running compilers, type checks, authority maps, and sealed tests on every edit rejects broken changes in seconds, so humans only read edits that already satisfy the system's core rules.

- Modern coding-agent pipelines check every draft using authority maps (rules stating which files each change may touch), sealed replay spaces, and formal rule checks.
- Automatic boundary checks reject forbidden changes before a human ever opens the review screen.
- Running rule checks and isolated tests on every draft removes broken edits early, cutting the surface a human must inspect.

> **Speaker Notes:** Walk through the flow from left to right. First, write clear rules that a machine can check, including an authority map of allowed code areas. Second, run compilers, type checks, and isolated tests away from live data. Third, a human reads only the edits that pass every automatic gate.

---
## 5. Where Universities, Research Labs, and Companies Diverge on Coding Agents
*Three-Angle Reality Across field findings*

**Why do coding agents that look great in short demos still stumble on large company codebases?**

Handing an agent hundreds of always-on tool instructions floods its context window, while conflicting project docs and leaky benchmarks hide real failure rates.

> **Speaker Notes:** Gap for agent test setups (`sha256:0f343391`). Companies first handed every raw tool to the agent at once through tool-connection links, a standard for connecting tools to AI agents. The CS146S course and this project's lab show the cost. Loading 120 always-on tool descriptions used 22,800 word pieces per turn (Simulated). Loading skills only when needed used 3,780 word pieces per turn (Simulated). Gap for context engineering (`sha256:59a95f9e`). Teams assume an `AGENTS.md` file fixes context errors. The Switchyard codebase from the CS146S course shows the opposite. There, `AGENTS.md` said 'at-most-once' and 'live tool connection assigns IDs'. Accepted design records `ADR-0009/0008` required 'at-least-once' and 'router assigns IDs'. An unranked root file then feeds the agent wrong instructions.

---
## 6. Authority Maps and Rule Checks Cut Escaped Bugs by Half
*Laptop Simulation Results*

**Why do automatic boundary checks cut escaped bugs by 50% compared with human review alone?**

Because exact, repeatable rule checks catch structural and permission violations consistently across every line, leaving human reviewers to focus on unstated product logic.

- Known test bugs planted in the code: 25.
- Bugs missed by human review alone: 10.
- Bugs missed when combining automatic checks with human review: 5—a 50.0% drop in escaped bugs.

> **Speaker Notes:** State clearly that every number here comes from a small exact, repeatable laptop simulation, not a measurement of a live engineering team. Anyone can rerun `python3 labs/run_all_labs.py` to reproduce these exact counts.

---
## 7. AgentOS Runs Agents Inside Least-Privilege Tool Boundaries
*Platform System design*

**Why does AgentOS enforce hard tool permissions outside the model instead of asking the model to be careful?**

- Live workspaces: `/agents`, `/operations`, `/`.
- Failure it avoids: relying on prompts that ask the model to refuse risky actions. A fixed tool lock blocks the same actions every time.
- Next 2-week target (Planning estimate): enforce tool locks, authority maps and exact word-piece-in-word-piece-out tracking checked step logs in long-running AgentOS jobs.

- Live workspace views cover coding agents, production operations, and the main overview.
- This avoids relying on prompt-only refusals, replacing them with fixed permission limits on every tool.
- Near-term engineering plan: enforce tool locks, authority maps, and exact word-ID-in-word-ID-out step logs in long-running AgentOS jobs within two weeks.

> **Speaker Notes:** Explain that least-privilege tool boundaries let an agent use only the exact actions its task requires. A sealed replay space records each run so it can be replayed identically, shifting review from reading every raw line to verifying that core rules still hold.

---
## 8. Where Automatic Code Gates Stop Working
*Exact Causal Boundary*

**Why can automatic gates not catch a feature that violates unstated product intent?**

Automatic gates can only check rules that someone has explicitly written down; if nobody wrote down what the product should do in a new edge case, a human designer must still review the behavior.

- Automatic gates catch only explicitly written rules and boundaries.
- Unstated product intent still requires human design review.
- Four stress-test benchmarks in this repository record where formal gates stop.

> **Speaker Notes:** Be clear about the boundary: machines enforce written rules reliably, while unwritten product intent remains a human responsibility.

---
## 9. How to Disprove This Authority-Gate Thesis
*Disproof Test and Stop Rules*

**Why would measuring both escaped bugs and gate upkeep hours falsify this approach?**

If authority maps and rule checks cut escaped bugs by less than 20%, or if keeping the rules updated costs more engineering hours than review saves, then the gate design fails in practice.

- Disproof test: measure bugs escaping past review and total upkeep time; the design fails if escaped bugs drop by less than 20% or upkeep exceeds time saved.
- Operational stop rule: stop writing formal rule checks if upkeep takes more than 3 engineer-days per module, or if fewer than 60% of rules can be proved automatically.
- All findings remain `review_status: draft_awaiting_meaning_review` with `claims_allowed: false` until human sign-off.

> **Speaker Notes:** Walk through the disproof test: count slipped bugs with and without the gates alongside the hours spent maintaining the rules. If upkeep costs more than it saves, stop using heavy formal gates on that module.

---
## 10. How Software Engineering Workflows Evolve From 2026 to 2031
*Five-Year Forecast*

**Why will engineers shift from reading raw AI diffs line by line to maintaining change rules and replay spaces?**

As raw code generation becomes cheap and built-in, the scarce engineering work moves to specifying exact system boundaries, security rules, and automated acceptance tests.

- **2027–2028:** Teams stop reading raw AI changes line by line and instead write change rules, automatic checks, and locked test spaces that filter drafts.
- **2028–2030:** Stating exact business intent and keeping authority maps current as products evolve becomes the central challenge.
- **Likely buyers:** Mid-size and large software teams, company modernization groups, and security-sensitive finance, health, and infrastructure companies.
- **Market structure:** Raw code autocomplete becomes a built-in commodity, while authority-mapping tools, rule-test generators, and sealed replay spaces hold lasting value.

> **Speaker Notes:** State plainly that this slide is a forecast and market view, not a measured result. Highlight that routine fixes, code migrations, and test updates will flow through checked pipelines while engineers focus on system design and boundaries.

---
## 11. Reproducing the Checked-Code Simulation and Reviewing One Packet
*Practical Next Steps*

**Why should engineering leads run the checked-code simulation before rolling out autonomous coding agents?**

Inspecting how automatic gates cut escaped bugs and reviewing one pinned trend packet establishes a concrete baseline before giving agents live repository access.

- Read the companion whitepaper on AI-native software factories and checked code.
- Inspect the tracked failure modes packets and primary papers findings.
- Run the checked-code laptop simulation on your own machine with no graphics card needed.
- Complete Meaning Review in the checklist before publishing or citing any claim.

> **Speaker Notes:** Close with one concrete action: run `python3 labs/run_all_labs.py` to reproduce the exact simulation numbers, then complete Meaning Review on one trend packet in the Workbench.

---

*Draft under human review (`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`).*
