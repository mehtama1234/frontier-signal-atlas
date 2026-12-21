# AI-Native Coding, Specs, Harnesses & Verification
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Engineering leaders, developers, and decision-makers with zero prior background in AI coding agents.
> **Writing Standard:** Direct everyday words, short sentences, zero analogies, zero buzzwords, zero unverified claims.
> **Pinned Sources:** `frontier-landscape.json` (Topic 7, 5 subtopics), `stanford-cs146s-modern-software-dev-concepts-research`.

---

## 1. Start From Zero

An AI coding agent is a program that reads code files, runs terminal commands, and edits software on a developer's behalf. Writing code lines is now cheap and fast. Shipping reliable software has not become equally fast.

When an agent edits a real codebase, five bottlenecks replace raw typing speed. Loading too many tool manuals crowds its working context. Contradictory repository documents push it toward stale rules. Noisy security alerts exhaust human reviewers. Public coding leaderboards leak past solutions, and sampled unit tests still miss rare edge cases.

Modern AI-native software engineering focuses on the harness around the model rather than raw generation speed. Teams strip unused tool definitions, rank authoritative documents, filter review noise, evaluate on private repositories, and verify critical logic with mathematical proof checkers.

---

## 2. Deep First-Principles Analysis

### 2.1 Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills

**Why It Is a Problem:** Many coding harnesses dump dozens of verbose tool definitions and full runbooks into every prompt. On every turn, the model must read thousands of unused tokens before choosing a single action. Crowded context increases latency, raises token cost, and causes wrong tool selections.

**What Physically Changes & Why It Works:** Harnesses pair compact, typed tool interfaces with progressive-disclosure skill files that stay tiny until triggered. The default context holds only short trigger descriptions. When a matching task arrives, the harness loads the exact commands and judgment rules for that task alone.

**Hard Limit (`waiting_or_movement`):** Every always-loaded schema pays a repeated token-movement and attention tax on every turn inside a finite context window. Poorly written trigger lines flip this benefit by missing the right skill or firing on unrelated tasks.

**What Proves It Wrong:** Load 100 or more raw tool schemas and full runbooks on every turn. If token latency, compute cost, and wrong-tool rates do not increase compared with lazy-loaded skills, progressive disclosure does not justify its trigger-testing overhead.

- **Anchor Repo:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json`)
- **Pinned SHA-256:** `0f343391a961fc7ad6289a89d27aae60a579fd497cb60edba785f76c4395edf5`

### 2.2 Context Engineering, Spec-Driven Dev & Authority Maps

**Why It Is a Problem:** Real codebases accumulate outdated README files, old design notes, and newer architecture decisions that contradict one another. Without a rule for resolving clashes, a coding agent treats any prominent stale instruction file as ground truth and writes code against obsolete assumptions.

**What Physically Changes & Why It Works:** Teams replace open-ended chat prompts with short one-page specifications and explicit Authority Maps. The Authority Map ranks runtime contracts, passing tests, and dated accepted decision records strictly above prose summaries. Locking constraints and non-goals before multi-file edits stops the agent from obeying stale files.

**Hard Limit (`information`):** Contradictory context destroys certainty about which rule is true. No ranking map can resolve a conflict if the human engineering team itself has not agreed which document is current and pruned the stale rule.

**What Proves It Wrong:** Give coding agents a repository containing a stale root instruction file and a newer decision record. If agents reliably obey the newer record without an Authority Map, or if bare prompts match one-page specs in consistency, explicit rankings are redundant.

- **Anchor Repo:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json`)
- **Pinned SHA-256:** `59a95f9eb00f81f79d72fceb0db185f8c8760e90654e419bdaa6fca95e621820`

### 2.3 Agentic Code Review, Security Noise & The Understanding Bottleneck

**Why It Is a Problem:** AI agents generate clean-looking pull requests twice as fast, yet human reviews take longer and still miss production bugs. Blocking pull requests with uncalibrated LLM security scanners floods engineers with over 80% false alarms, causing alert fatigue and rubber-stamping.

**What Physically Changes & Why It Works:** Review pipelines separate deterministic low-noise checks (static analysis, dependency scans, and locked tests) from evidence-filtered AI critique. Smaller diffs cut queue wait times. Active comprehension checks require reviewers to verify behavioral side effects before merging instead of skimming raw generated code.

**Hard Limit (`incentive_or_proxy_gap`):** Clean syntax and noisy proxy scanners create a false appearance of safety. Only when a change sits behind complete automated checks that prove every real behavior can humans skip line-by-line review safely.

**What Proves It Wrong:** Run uncalibrated LLM security scanners deterministically on doubled AI pull-request volume. If false positives stay below 5% and neither human review wait times nor escaped production defects rise, verification noise is not the bottleneck.

- **Anchor Repo:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/ai-security-scanning-false-positive-trap.json`)
- **Pinned SHA-256:** `47f2d39a4ff38f17bc8fb959a9b5b3b2e32cd71fccb50d5b2acb95f3d1098440`

### 2.4 Coding Evals, Benchmark Contamination & Private Repo Regression Suites

**Why It Is a Problem:** A coding agent can rank first on a famous public leaderboard and still fail half of its real pull requests inside a company. Public benchmarks leak git history into training data, and loose test scripts reward memorized patches that fail real maintainer review.

**What Physically Changes & Why It Works:** Evaluation moves from static public issue sets to continuously refreshed tasks, history-sanitized offline containers, and private internal pull-request regression suites. Stripping leaked commits and auditing test verifiers ensures that scores measure real problem solving rather than recall.

**Hard Limit (`incentive_or_proxy_gap`):** Optimizing models against a contaminated or loose benchmark selects agents that pass narrow checks while breaking real repositories. Public benchmarks stay trustworthy only when they pull fresh issues, strip future git history, and audit grading scripts.

**What Proves It Wrong:** Measure static public leaderboard scores alongside private internal pull-request merge rates. If static public scores predict real private merge rates without git-history sanitization or verifier audits, private and live evaluation suites are unnecessary.

- **Anchor Repo:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/coding-evals-contamination-private-benchmarks.json`)
- **Pinned SHA-256:** `77d1f394b6bfc37a9390b8b2905293ef9877b9648fee4ed62d89be9207fa38a4`

### 2.5 Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding)

**Why It Is a Problem:** When agents write code ten times faster, human reviewers and sampled unit tests cannot verify every critical edge case. Noisy LLM reviewers miss logic flaws and tire out engineers with false warnings.

**What Physically Changes & Why It Works:** Vericoding pairs LLM code generators with machine-checked proof assistants and automated formal verifiers such as Dafny, Verus for Rust, and Lean 4. The verifier rejects every invalid proof with zero false positives. Cheap agent retries turn into mathematical guarantees across all possible inputs.

**Hard Limit (`boundary_constraint`):** The formal checker enforces an exact mathematical boundary and never fatigues. However, if humans write weak rules or omit a real requirement, a valid proof still certifies the wrong program behavior.

**What Proves It Wrong:** Run LLM-generated proofs through Dafny, Verus, or Lean checkers on critical modules. If invalid code routinely passes verification while breaking its stated rule, or if writing specs always costs more than outage risk, vericoding does not pay off.

- **Anchor Repo:** `stanford-cs146s-modern-software-dev-concepts-research` (`analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json`)
- **Pinned SHA-256:** `7fd1eb790c998125192ac2835db9f36578bcae556fd52b1b17b956d63401d7a6`

---

## 3. What This Whitepaper Does Not Show

1. **No Human-Approved Claims Yet (`claims_allowed: false`):** All 5 subtopics remain in `draft_awaiting_meaning_review` status until an independent human reviewer completes review.
2. **No Universal Harness Formula:** Every safeguard depends on clean human specifications, active pruning of stale rules, and audited pass-fail tests.
3. **Pinned Course Anchor:** All 5 subtopics above are anchored to `stanford-cs146s-modern-software-dev-concepts-research`.
