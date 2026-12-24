---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI-Native Coding, Specs, Harnesses & Verification
## A plain-words slide deck on one frontier topic (`ai_native_software_engineering`)

This deck explains what changes when AI programs write a large share of a team's code. It is for anyone who must decide how far to trust that code, with or without a technical background. You will learn how teams check AI-written code, where each check fails, and which test would show that it fails.

- **Subtopics in this deck:** 5 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Boundary Constraint (`boundary_constraint`): 1
  - Waiting or Movement Limit (`waiting_or_movement`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 2
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 2
  - `deploying`, in use in real company systems: 1
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `22bdcbe6939f3132`.

<!-- Speaker Notes: This deck covers AI-Native Coding, Specs, Harnesses & Verification. It holds 5 subtopics (Measured). They draw on 1 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: AI-Native Coding, Specs, Harnesses & Verification

### Plain-English Topic Primer (Zero Background Needed)

Writing real software means more than typing code. It means reading large existing folders, obeying project rules, running tests and preventing security bugs. This topic studies how to wrap AI coding programs in strict file rules, sealed test environments and automatic pass-fail checks. Without those checks, an AI program can write thousands of lines of believable code. It writes them faster than people can check them. So the human job moves from reading raw code to writing clear rules and running strict automatic tests.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills | `inflecting` | Waiting or Movement Limit (`waiting_or_movement`) |
| 2 | Context Engineering, Spec-Driven Dev & Authority Maps | `deploying` | Information Limit (`information`) |
| 3 | Agentic Code Review, Security Noise & The Understanding Bottleneck | `bottlenecked` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 4 | Coding Evals, Benchmark Contamination & Private Repo Regression Suites | `bottlenecked` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 5 | Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding) | `emerging` | Boundary Constraint (`boundary_constraint`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`stanford-cs146s-modern-software-dev-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 5 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (4 terms)

| Word or term | What it means |
| --- | --- |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |
| `sast` | Static Application Security Testing, an automated scanner that inspects source code for security bugs without executing the program. |
| `smt` | Satisfiability Modulo Theories, an automated logic solver that checks whether math and software constraints can ever be violated. |
| `formal verification` | Using machine-checked mathematical proofs to guarantee that critical code satisfies its safety rules for every allowed input. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 5: Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** A coding agent is an AI program that reads and edits code, runs commands and calls tools to finish a task. A harness is the code around the model that decides which tools and instructions it sees. This subtopic asks why showing the agent fewer tools at the start helps it pick the right one and finish sooner.
- **Why It Is a Problem:** The model's limited working space is called its context window. Every tool description loaded at the start takes up part of it, on every turn. When that space is crowded, the agent slows down and picks the wrong tool.
- **When This Answer Flips:** The method depends on a short trigger line that says when each skill applies. If that line is badly written, the agent misses the right skill. Or it uses the skill on nearby tasks where it does not belong.
- **What teams change:** Teams used to load dozens of long tool descriptions at the start of every session. MCP, the Model Context Protocol, is a standard way to connect a model to outside tools. Now teams keep a few typed MCP tools that return short outputs. They add Agent Skills: folders with a SKILL.md file of steps. Only a skill's short trigger line stays visible until a matching task arrives.
- **Why the Mechanism Works:** A token is a word or a piece of a word, and the model pays for every token it reads. Unused tool descriptions and long checklists stay out of the context window by default. So the agent does not pay for them on every turn. Fewer visible tools also means fewer near-matches to confuse the choice. When a matching task arrives, the skill loads the exact commands and the judgement needed for it.
- **The limit underneath (Waiting or Movement Limit):** The context window and the model's attention are finite. Every tool description that is always loaded costs reading time on every turn. It also adds room for confusion on every turn.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* University courses on agent systems at Stanford and CMU make one point. Agent reliability depends on harness design: the tool descriptions, how errors are handled and how much context is spent. The model's trained internal numbers, called weights, do not decide it alone.
  - *Research labs:* Labs and tool builders settled on the same design; the source names Anthropic Claude Code, Cursor and agentskills.io. They use small SKILL.md folders that load on demand, plus a tool search that runs only when needed. They moved there after seeing setups with several MCP servers load 100+ tool descriptions into every turn (Assumed: the source reports it, not checked here).
  - *Companies:* Company teams that wrapped their internal services in MCP hit several problems. Raw data dumps, long Python error traces and pop-up login windows filled the context window. Sessions used too many tokens, picked the wrong tools or stalled.
  - *The gap between them:* Companies first treated MCP as a universal plug that exposes every raw service at the start. A course and a lab named in the source tested this. The lab is deterministic: it gives the same result on every run. Loading 120 always-on tool descriptions used 22,800 tokens per turn (Assumed: the source reports it, not checked here). Skills that show only a trigger line until needed used 3,780 tokens (Assumed). So teams now separate typed tools from step-by-step judgement that loads only when needed.
- **Disproof Test:** how to prove it wrong. Load every raw MCP tool description and full runbook on every turn. Then compare with skills that load only when needed. If token wait time, cost and wrong-tool choices do not rise measurably, loading on demand is not worth the extra work of testing trigger lines.
- **Source file and its SHA-256 fingerprint:** `0f343391a961fc7ad6289a89d27aae60a579fd497cb60edba785f76c4395edf5` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json`)

<!-- Speaker Notes: Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills. Every tool description loaded at the start fills limited working space on every turn. When that space is crowded, the agent slows down and chooses wrong. Keeping only a short trigger line visible until a matching job arrives keeps that space clear. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 0f343391a961fc7a (claims_allowed: false). -->

---

# Subtopic 2 of 5: Context Engineering, Spec-Driven Dev & Authority Maps
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** Context engineering is the work of choosing which files and instructions a coding agent reads. A coding agent is an AI program that reads and edits code. An Authority Map is a short written ranking that says which document wins when two documents disagree.
- **Why It Is a Problem:** Real codebases hold old notes that nobody cleaned up. A top-level guide and a newer decision record can give opposite rules. The agent often obeys the wrong one, because it trusts whichever file it sees first.
- **When This Answer Flips:** No ranking rule helps if the human team has not agreed which document is current. Someone must first settle the question and delete the stale rule.
- **What teams change:** Teams used to give ad-hoc chat prompts and trust whatever the top-level README file said. Now they write a spec before coding starts: a one-page plan of what to build, its limits and its non-goals. They add an Authority Map. It ranks running contracts, tests and dated, accepted ADRs above prose summaries. An ADR, or architecture decision record, is a dated note of one design decision.
- **Why the Mechanism Works:** Naming which file wins in a clash stops the agent from following stale instructions. A short spec fixes the limits and non-goals before the agent starts editing many files.
- **The limit underneath (Information Limit):** The context the agent reads contradicts itself. Without a clear rule of which file ranks first, the agent treats a prominent but stale instruction file as the truth.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* A Stanford course, CS146S in Fall 2026, sorts context failures into four kinds: poisoning, distraction, confusion and conflict. It built a practice codebase called Switchyard. An AGENTS.md file is a file of instructions for coding agents at the top of a project. Switchyard tests how stale rules in such a file mislead agents.
  - *Research labs:* Agent builders promote short repository context files of about 1 page (Assumed: the source reports it, not checked here). The source names Cognition, Anthropic and Basis. They also promote executable specs, named RePPIT in the source. And they promote Authority Maps that rank accepted ADRs and data schemas above prose summaries.
  - *Companies:* Real company codebases collect years of stale README files, old wiki pages and replaced conventions. Teams adopting AGENTS.md often copy generic 400-line rule files (Assumed: the source reports it, not checked here). These files drift out of step with the code within weeks.
  - *The gap between them:* Teams assume that adding an AGENTS.md file fixes context errors. The Switchyard course codebase shows the opposite. Its AGENTS.md says messages arrive at most once and that the API assigns IDs. Accepted records ADR-0009/0008 require at-least-once delivery and say the router assigns IDs. An unranked top-level file then actively misleads the agent.
- **Disproof Test:** how to prove it wrong. Run coding agents on a codebase with stale AGENTS.md rules and newer ADRs, but no Authority Map. If they reliably follow the newer ADRs anyway, explicit rankings are not needed. The same holds if bare prompts match one-page specs in design consistency.
- **Source file and its SHA-256 fingerprint:** `59a95f9eb00f81f79d72fceb0db185f8c8760e90654e419bdaa6fca95e621820` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json`)

<!-- Speaker Notes: Context Engineering, Spec-Driven Dev & Authority Maps. Every ageing project holds stale notes. When a top-level guide and a newer decision record clash, an agent trusts whichever file it sees first. A clear ranking of which file is true, and a short plan up front, stop the agent from building on old rules. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 59a95f9eb00f81f7 (claims_allowed: false). -->

---

# Subtopic 3 of 5: Agentic Code Review, Security Noise & The Understanding Bottleneck
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** Code review is the step where a person reads a proposed change before it joins the main code. A proposed change is sent as a pull request, or PR. This subtopic asks why AI-written code makes review slower and still lets bugs through.
- **Why It Is a Problem:** AI tools now write neat-looking code fast. The same human reviewers must check all of it. Reviews take longer and still miss bugs.
- **When This Answer Flips:** People do not need to read every line by hand in one case. The change is isolated behind complete automated checks that prove every real behaviour.
- **What teams change:** Teams used to run AI security scanners that block a change on any warning. Now they split checking into three parts. First come deterministic checks, which give the same result every run. These are SAST, which scans code for known flaw patterns, SCA, which checks outside libraries, and locked tests. Second, a separate AI critic attacks the change, and only findings with evidence pass. Third, a person shows they understand the change, with a tool such as explain-diff.
- **Why the Mechanism Works:** Taking 80%+ of the false alarms out of the blocking path keeps reviewers from tuning warnings out (Assumed: the source reports it, not checked here). Smaller changes shorten the human review queue. Short quizzes that walk through the change's behaviour reveal side effects the reviewer did not understand. They catch these before the change is merged.
- **The limit underneath (Incentive or Proxy Gap):** Neat AI code and noisy scanners are stand-ins for real safety, and they give a false sense of it. That sense fails in real outages unless deterministic rules and real human ownership check the code.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* University courses, Stanford CS146S and CS329A, find that writing plausible changes is now cheap. Accurate, low-noise checking and human understanding remain the hard limits.
  - *Research labs:* Tool builders pair deterministic SAST and SCA checks with a second AI agent that attacks each change. The source names Semgrep, Cognition and Graphite. They add workflows that test human understanding, such as explain-diff. These filter AI-written changes before people read them.
  - *Companies:* Data from Faros shows that teams using a lot of AI merged 98% more PRs (Assumed: the source reports it, not checked here). Their PR review time rose 91% (Assumed). A Semgrep study of 11 code repositories found that Claude Code caught 46 real security flaws (Assumed). It also had a false-alarm rate of 82–86% (Assumed), and its results changed between runs.
  - *The gap between them:* Companies buy coding agents expecting delivery to speed up in step with code output. Instead they hit a limit. Doubling the PRs sent to a fixed group of reviewers fills all their time. An AI scanner with about 85% false alarms adds to the load (Assumed: the source reports it, not checked here). Tired reviewers start approving without reading. Raw code output without deterministic checks breaks trust.
- **Disproof Test:** how to prove it wrong. Run AI security scanners deterministically with under 5% false alarms (Assumed: the source reports it, not checked here). Then double the number of AI-written PRs. If human review wait times and missed defects do not rise, checking and understanding are not what holds teams back.
- **Source file and its SHA-256 fingerprint:** `47f2d39a4ff38f17bc8fb959a9b5b3b2e32cd71fccb50d5b2acb95f3d1098440` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/ai-security-scanning-false-positive-trap.json`)

<!-- Speaker Notes: Agentic Code Review, Security Noise & The Understanding Bottleneck. Sending twice as many changes into the same review queue makes work pile up. Noisy AI security tools raise many false alarms. That breaks trust and pushes tired people to skim neat changes. Steady rule checks and short understanding quizzes keep real flaws from slipping through. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 47f2d39a4ff38f17 (claims_allowed: false). -->

---

# Subtopic 4 of 5: Coding Evals, Benchmark Contamination & Private Repo Regression Suites
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** A coding benchmark is a fixed set of programming tasks used to score AI coding agents. SWE-bench is a well-known public one, built from real bug reports. This subtopic asks why a high public score does not mean an agent's real changes get accepted.
- **Why It Is a Problem:** A pull request is a proposed code change sent for review. A coding agent can top a famous public leaderboard and still fail half its real pull requests at work.
- **When This Answer Flips:** A public benchmark stays useful for tracking broad progress under three conditions. It keeps adding brand-new issues. It removes code history from after each issue. And it audits its grading checks.
- **What teams change:** Teams used to score agents on fixed public sets of issues, such as SWE-bench Verified. Now they use three other kinds of test. SWE-bench-Live keeps adding fresh tasks. SWE-bench Pro V2 runs in sealed offline software boxes, called containers, with the code history cleaned. And teams build private test suites from their own past PRs.
- **Why the Mechanism Works:** Teams remove leaked commits, which are saved code changes that can hold the answer. They audit the scripts that grade each answer. They test on private code that no public index holds. Together these stop memorised fixes and loose grading from hiding poor real-world results.
- **The limit underneath (Incentive or Proxy Gap):** The benchmark score is a stand-in for real usefulness. If the benchmark is leaked or broken, tuning against it picks models that pass toy checks. Those models still fail review by the people who maintain the code.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Academic audits found leaked tasks across widely cited coding leaderboards. The source names arXiv:2512.10218, SWE-bench-Live, Epoch AI and DeepSWE. They found scoring defects in more than 20% of cases (Assumed: the source reports it, not checked here). They found a combined error rate of 32% in the grading checks (Assumed).
  - *Research labs:* In February 2026, OpenAI stopped reporting SWE-bench Verified scores. It cited leaked tasks and 59.4% flawed tests (Assumed: the source reports it, not checked here). Scale AI released SWE-bench Pro V2 with 642 offline tasks and cleaned code history (Assumed). This followed Poolside's report that future code changes had leaked into Docker images, which are packaged software environments.
  - *Companies:* METR showed that about half of the PRs that pass SWE-bench would never be merged by real maintainers. So engineering teams build private test suites from real company PRs, with the code history cleaned.
  - *The gap between them:* Public coding leaderboards no longer measure real skill. A practice lab named in the source, Lab 6, shows this. A specialist trained on leaked tasks scored 77.9% on the leaky public suite (Assumed: the source reports it, not checked here). A generalist scored 64.2% (Assumed). On private maintainer merges, the specialist lost: 22.4% against 38.2% for the generalist (Assumed).
- **Disproof Test:** how to prove it wrong. Compare scores on fixed public leaderboards with private PR merge rates. Use no cleaning of code history and no audit of the grading checks. If the public scores still predict the private merge rates, private and live test suites are not needed.
- **Source file and its SHA-256 fingerprint:** `77d1f394b6bfc37a9390b8b2905293ef9877b9648fee4ed62d89be9207fa38a4` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-evals-contamination-private-benchmarks.json`)

<!-- Speaker Notes: Coding Evals, Benchmark Contamination & Private Repo Regression Suites. Public tests leak into training data, and their grading is often broken. An agent can recall old fixes or slip past loose checks. Its score climbs, though real teams would never merge the change. Only fresh private tests with audited checks measure real skill. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 77d1f394b6bfc37a (claims_allowed: false). -->

---

# Subtopic 5 of 5: Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding)
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **What this is:** Formal verification checks code with a mathematical proof that it obeys a written rule on every possible input. Vericoding is the source's name for having AI write both the code and its proof. A proof checker then accepts or rejects the proof.
- **Why It Is a Problem:** Coding agents can write code ten times faster. Teams need a way to check critical logic that raises no false alarms at all.
- **When This Answer Flips:** A valid proof shows only that the code meets the written rules. If those rules are too weak or leave out a real requirement, the proof still approves the wrong behaviour.
- **What teams change:** Teams used to rely on sample tests and AI reviewers. Now they pair AI code writers with machine proof checkers in a repair loop. The source names Dafny, Verus for Rust, and Lean 4. Some of these use SMT solvers, programs that decide automatically whether logical conditions can hold. The AI tries a proof, reads the checker's error, and tries again.
- **Why the Mechanism Works:** A formal verifier is a program that checks proofs. It rejects every invalid proof and never raises a false alarm. So cheap AI retries end in a guarantee that covers all inputs. Sample unit tests and noisy AI critiques give no such guarantee.
- **The limit underneath (Boundary Constraint):** This is a hard boundary: the checker accepts only code that provably obeys the rules. The checker never tires or approves without reading, however much code agents write. People must still check that the formal rules match what they actually want.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Benchmarks from formal methods and machine learning measure loops of AI models plus proof checkers. The source names Vericoding 2025–2026, Stanford VeriBench at NeurIPS 2026, VERINA, ATLAS and SpecSyn. Off-the-shelf success was 82% in Dafny (Assumed: the source reports it, not checked here). It was 44% in Verus for Rust (Assumed) and 27% in Lean 4 (Assumed).
  - *Research labs:* Research labs pair strong reasoning models with automatic verifiers, such as Dafny and Verus, and with interactive provers, such as Lean. A November 2026 Dafny study verified 37 complex graph and transition algorithms in hours to days (Assumed: the source reports it, not checked here). One of them was Hopcroft-Tarjan triconnectivity.
  - *Companies:* Whole-program proofs are still rare in ordinary business apps that store and edit records. Teams building safety-critical infrastructure, ledgers and operating-system kernels use other checks. Strong types are rules the compiler enforces about what kind of data each value holds. Property-based tests try many generated inputs against a stated rule. Teams also add targeted formal rules. The source calls these the only zero-false-alarm checks that scale with 10× more agent changes (Assumed: the source reports it, not checked here).
  - *The gap between them:* Unit tests check only a few paths through the code. AI security reviewers raise 82–86% false alarms (Assumed: the source reports it, not checked here). Neuro-symbolic verifiers pair a learned model with exact logic rules, and they remove false alarms completely. But the hard human work moves to writing and auditing formal rules that actually constrain the code.
- **Disproof Test:** how to prove it wrong. Watch for AI-written proofs that pass Dafny, Verus or Lean checking while breaking the stated rule. If that happens routinely, vericoding fails. It also fails if writing the formal rules always costs more than the outage risk in critical code.
- **Source file and its SHA-256 fingerprint:** `7fd1eb790c998125192ac2835db9f36578bcae556fd52b1b17b956d63401d7a6` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json`)

<!-- Speaker Notes: Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding). Sample tests miss rare cases, and AI reviewers raise many false alarms. A formal check makes the agent supply a step-by-step proof that its code obeys every rule on every input. People then check the rules instead of hunting bugs line by line. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 7fd1eb790c998125 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 5 subtopics in `ai_native_software_engineering` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `22bdcbe6939f3132248f463f`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json` (fingerprint starts `0f343391a961fc7a`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json` (fingerprint starts `59a95f9eb00f81f7`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/ai-security-scanning-false-positive-trap.json` (fingerprint starts `47f2d39a4ff38f17`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-evals-contamination-private-benchmarks.json` (fingerprint starts `77d1f394b6bfc37a`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json` (fingerprint starts `7fd1eb790c998125`)
- **The longer write-up of this topic:** `docs/whitepapers/ai_native_software_engineering.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
