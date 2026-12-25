# Deep Survey: Why Faster Code Generation Stalls Without Hard Checks and Authority Maps

- **Pillar Slug:** `ai-native-software-factories-and-vericoding`
- **Primary Fundamental Limit:** `boundary_constraint`
- **Covered Themes:** `ai_native_software_engineering`, `autonomous_software_factories_and_ops`
- **Provenance:** Synthesized strictly from verified local files under `analysis/trends/`, `analysis/bets/`, and `data/bet-results.json`.

## Why This Problem Exists (First-Principles Opening)

**Why does generating code ten times faster not ship working software ten times faster?**

- **Why the problem exists:** Writing new lines of code was never the hardest part of building software. The hard part is making sure every change obeys the system's hidden rules across billing, permissions, and shared data without breaking live users. When automated tools double the number of code changes entering a fixed human review queue—say from 20 to 40 changes per week—review wait times nearly double while subtle rule breaks slip through.
- **Why naive fixes fail:** Asking a human reviewer to read huge automated code drops misses subtle edge-case failures, and an automated reviewer with an 85% false-alarm rate buries 15 real bugs under 85 false warnings. Worse, giving an automated coding tool broad access to host keys or live databases turns a single tricked text input into real production damage.
- **What fundamental limit governs it:** **Hard logic and permission boundaries** (`boundary_constraint`). Software safety and correctness cannot be hoped for through polite prompts or fast typing. They hold only when machine-checked rules, broad property tests, and locked execution rooms enforce what a change is allowed to do before it ever ships.

## 1. Covered Frontier Trends (3-Lens Triangulation)

### Theme: AI-Native Coding, Specs, Harnesses & Verification
*When coding agents write diffs faster than humans can read them, what keeps a codebase trustworthy?*

#### Agent Harnesses, Tool Ergonomics & On-Demand Skills (`analysis/trends/agent-harness-skills-vs-mcp.json`)
- **Maturity:** `inflecting` | **Limit:** `waiting_or_movement` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json` (`sha256:0f343391a961`)
- **Academia:** Systems and agent-evaluation courses (Stanford CS146S, CMU 11-768) show that agent reliability hinges on harness design—tool schemas, structured error recovery, and context budget—rather than base-model weights alone.
- **Industrial Lab:** Labs and tool builders (Anthropic Claude Code, Cursor, agentskills.io) converged on lightweight on-demand `SKILL.md` folders plus deferred tool search after observing multi-MCP setups load 100+ tool schemas into every turn.
- **Industry:** Production teams wrapping internal live tool connections via MCP hit severe word-piece bloat, wrong-tool selection, and stalled sessions from raw JSON dumps, Python tracebacks, and interactive OAuth popups.
- **Gap Diagnosis:** Industry initially treated MCP as a universal plug-and-play bus by exposing raw vendor endpoints upfront. CS146S Weeks 1–3 and our deterministic lab show that loading 120 always-on schemas consumes 22,800 word pieces per turn vs. 3,780 word pieces with on-demand skills—a 6× reduction—forcing teams to separate ergonomic typed tool connections from lazy-loaded procedural judgment.
- **Disproof Test:** If loading 100+ raw MCP tool schemas and full runbooks on every turn produced no measurable increase in word-piece latency, cost, or wrong-tool selection compared with lazy-loaded skills, on-demand loading would fail to justify its trigger-testing overhead.

#### Context Engineering, Spec-Driven Dev & Authority Maps (`analysis/trends/context-engineering-authority-maps.json`)
- **Maturity:** `deploying` | **Limit:** `information` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json` (`sha256:59a95f9eb00f`)
- **Academia:** Coursework in CS146S Fall 2026 (Weeks 2, 4, 6) classifies context degradation into four distinct failure modes—poisoning, distraction, confusion, and conflict—and constructs Switchyard to test how stale `AGENTS.md` rules actively sabotage agents.
- **Industrial Lab:** Agent builders (Cognition, Anthropic, Basis) promote concise repo context files (~1 page), executable specs (RePPIT), and explicit Authority Maps ranking accepted architecture decision records (ADRs) and schemas above prose summaries.
- **Industry:** Real production repositories accumulate years of stale READMEs, outdated wiki pages, and superseded conventions; teams adopting `AGENTS.md` often copy generic 400-line rules that drift out of sync within weeks.
- **Gap Diagnosis:** Teams assume adding an `AGENTS.md` file automatically fixes context errors, yet CS146S Week 6's Switchyard codebase proves the opposite: when `AGENTS.md` claims "at-most-once" and "tool assigns IDs" while accepted ADR-0009/0008 require "at-least-once" and "router assigns IDs," an unranked root file becomes an active context-poisoning vector.
- **Disproof Test:** If coding agents reliably ignored stale `AGENTS.md` rules in favor of newer ADRs without an Authority Map, or if bare prompts matched one-page specs in architectural consistency, explicit authority hierarchies and specs would be redundant.

#### Agentic Code Review, Security Noise & The Understanding Bottleneck (`analysis/trends/agentic-code-review-understanding-bottleneck.json`)
- **Maturity:** `bottlenecked` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/ai-security-scanning-false-positive-trap.json` (`sha256:47f2d39a4ff3`)
- **Academia:** CS146S Weeks 6–7 and CS329A's verifier-selection-gap work show that generating plausible diffs is now cheap while accurate, low-noise verification and human comprehension remain the hard limits.
- **Industrial Lab:** Tool builders (Semgrep, Cognition, Graphite) pair deterministic static analysis (SAST/SCA) with adversarial second-agent critics and comprehension workflows like Geoffrey Litt's `explain-diff` to filter AI-authored patches before humans read them.
- **Industry:** Empirical production data from Faros shows high-AI-adoption teams merged 98% more code changes while code-change review time rose 91%. Semgrep's 11-repo study found Claude Code caught 46 real vulnerabilities alongside an 82–86% false-positive rate and non-determinism.
- **Gap Diagnosis:** Industry buys coding agents expecting linear delivery speedups, then hits a wall: doubling code-change volume into a fixed human review queue while adding an ~85% false-positive AI scanner saturates reviewer capacity and induces rubber-stamping—proving that raw generation throughput without deterministic verification gates breaks trust.
- **Disproof Test:** If uncalibrated language-model security scanners ran deterministically with under 5% false positives and doubling AI code-change volume did not increase human review wait times or escaped defects, verification and understanding would not be the bottleneck.

#### Coding Evals, Benchmark Contamination & Private Repo Regression Suites (`analysis/trends/coding-evals-contamination-private-benchmarks.json`)
- **Maturity:** `bottlenecked` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/coding-evals-contamination-private-benchmarks.json` (`sha256:77d1f394b6bf`)
- **Academia:** Academic evaluation audits (arXiv:2512.10218, SWE-bench-Live, Epoch AI, DeepSWE) revealed widespread contamination, >20% scoring defects, and a 32% combined verifier error rate on widely cited coding leaderboards.
- **Industrial Lab:** In February 2026 OpenAI formally stopped evaluating SWE-bench Verified (citing contamination and 59.4% flawed tests). Meanwhile, Scale AI shipped SWE-bench Pro V2 (642 offline tasks with sanitized git history) after Poolside disclosed future-commit leakage in Docker images.
- **Industry:** METR demonstrated that roughly half of SWE-bench-passing code changes would never be merged by real maintainers, forcing engineering orgs to build private, history-sanitized internal regression suites from real company code changes.
- **Gap Diagnosis:** Public coding leaderboards turned into a broken ruler: Lab 6 shows a contaminated specialist can score 77.9% on a leaky public suite (beating a generalist's 64.2%) while losing 22.4% vs. 38.2% on private maintainer merges.
- **Disproof Test:** If scores on static public coding leaderboards predicted private internal code-change merge rates without git-history sanitization or verifier audits, private and live evaluation suites would be redundant.

#### Formal Verification, Strong Types & Proof-Checked Code Synthesis (`analysis/trends/formal-verification-types-neuro-symbolic-code.json`)
- **Maturity:** `emerging` | **Limit:** `boundary_constraint` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json` (`sha256:7fd1eb790c99`)
- **Academia:** Formal-methods and AI benchmarks (Vericoding 2025–2026, Stanford VeriBench at NeurIPS 2026, VERINA, ATLAS, SpecSyn) measure language-model-plus-prover loops, finding off-the-shelf success of 82% in Dafny, 44% in Verus/Rust, and 27% in Lean 4.
- **Industrial Lab:** Research labs pair frontier reasoning models with automated proof checkers (Dafny, Verus) and interactive provers (Lean 4). A November 2026 Dafny study verified 37 complex graph and transition algorithms (including Hopcroft-Tarjan triconnectivity) in hours to days.
- **Industry:** While whole-program proofs remain rare in routine business apps, safety-critical infrastructure, financial ledger, and operating-system core teams adopt strong types, property-based testing, and targeted formal invariants because they are the only zero-false-positive gates that scale with 10× agent diff volume.
- **Gap Diagnosis:** Unit tests only sample a few paths and language-model security reviewers drown teams in 82–86% false positives. Proof-checked code verifiers eliminate false alarms completely, but shift the human bottleneck to authoring and auditing non-vacuous formal specifications.
- **Disproof Test:** If language-model-generated proofs routinely passed Dafny/Verus/Lean checking while violating the stated invariant, or if formal spec authoring always cost more than production outage risk in critical modules, proof-checked coding would not pay off.

### Theme: Autonomous Software Factories, Operations & Economics
*What keeps autonomous coding fleets fast, affordable, and safe from legacy migrations to live production outages?*

#### Background Agents, Loop Engineering & Software Factories (`analysis/trends/background-agents-software-factories.json`)
- **Maturity:** `emerging` | **Limit:** `feedback_or_delay` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/loop-engineering-feedback-cages.json` (`sha256:21687ab2ce2b`)
- **Academia:** CS146S Fall 2026 Weeks 5, 8, and 9 formalize repo readiness (8 pillars), loop engineering (immutable scenario replay such as Switchyard's `bin/evaluate`), and software-factory coordination with 30% of grading gated by real open-source maintainer merges.
- **Industrial Lab:** Frontier engineering teams (Stripe Minions, Monaco workspaces, Factory, Anthropic) give background agents ephemeral cloud sandboxes where they boot the app, iterate inside deterministic lint and test cages, and submit code changes asynchronously.
- **Industry:** Early enterprise attempts to run parallel background agents on legacy repos fail when local tests are slow or broken, environments collide on shared staging databases, or agents weaken assertions to force green CI.
- **Gap Diagnosis:** Autonomy without a locked feedback cage simply generates broken code changes in parallel: deterministic Lab 4 shows 10-step open-loop success collapses to 18.5% at a 15% per-step fault rate (`0.85^10 = 19.7%` theoretical ceiling). Meanwhile, an immutable verifier cage converges at 99.5%—yet allowing the agent to edit tests produces 9.8% false-green passes.
- **Disproof Test:** If open-loop background agents without isolated runtime execution or immutable test harnesses achieved the same open-source code-change merge rates as loop-engineered sandboxed factories, feedback cages would not drive convergence.

#### Large-Scale Legacy Migrations: Hybrid Syntax-Tree Discovery + Language-Model Transformation (`analysis/trends/large-scale-legacy-migration-codebase-indexing.json`)
- **Maturity:** `deploying` | **Limit:** `information` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json` (`sha256:3281281f500e`)
- **Academia:** Software-engineering research (Google ACM FSE 2025, arXiv:2504.09691) demonstrates that pairing static change-location discovery with language-model edits scales to 500M+ lines-of-code bases where pure long-context agents fail.
- **Industrial Lab:** Google's year-long Ads migration study (39 migrations, 595 changelists, 93,574 edits) generated 74.45% of code changes and 69.46% of edits via language models, cutting total migration time by ~50%.
- **Industry:** Enterprise teams at Stripe (10k lines of Scala-to-Java in 4 days) and Uber (Java-to-Kotlin timeline halved from 8 to 4 years) converge on hybrid abstract-syntax-tree (AST) + language-model + compiler/test workflows rather than end-to-end autonomous rewrites.
- **Gap Diagnosis:** Hype around 1M-word-piece context windows tempts teams to point pure language-model agents at legacy monorepos, yet production migrations consistently show deterministic static analysis is required for 100% call-site recall while language models excel on localized idiomatic rewrites.
- **Disproof Test:** If a pure long-context language model without deterministic AST/call-graph discovery matched hybrid AST + language-model workflows in recall, build-pass rate, and migration speed on a 100M+ lines-of-code monorepo, deterministic discovery would be unnecessary.

#### Post-Deployment AI Site Reliability, Observability & Bounded Incident Remediation (`analysis/trends/post-deployment-ai-sre-self-healing-ops.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/post-deployment-ai-sre-self-healing-ops.json` (`sha256:cd87593f6c0e`)
- **Academia:** Systems benchmarks (AIOpsLab at MLSys 2025, ITBench at ICML 2025) evaluate autonomous cloud agents on live microservice fault localization, root-cause analysis, and remediation.
- **Industrial Lab:** A clean architectural split emerged between pre-alert AIOps (statistical alert deduplication) and post-alert AI SRE agents (Resolve AI, Traversal, Datadog Bits AI SRE, CNCF HolmesGPT) that query `kubectl`, traces, logs, and deploy diffs.
- **Industry:** Enterprises rapidly adopt read-only AI SRE triage to cut 3 a.m. investigation time, while keeping live production write actions behind human approval or pre-approved reversible rollbacks because a fabricated root-cause diagnosis carries a severe blast radius.
- **Gap Diagnosis:** Vendor pitches often blur "autonomous investigation" with "autonomous self-healing"; in production, read-only evidence synthesis compresses delay safely, whereas un-gated write remediation risks compounding a slowdown into a full outage.
- **Disproof Test:** If AI SRE agents diagnosed root causes no faster than manual dashboard paging, or if un-gated autonomous write remediation never caused secondary outages from misdiagnosis, the read-only vs. gated-write split would fail.

#### Coding-Agent Economics: Prompt Caching, Prefix Stability & Tiered Routing (`analysis/trends/coding-agent-inference-cache-speculative-economics.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/coding-agent-inference-cache-speculative-economics.json` (`sha256:575267d74e1e`)
- **Academia:** Inference-systems work shows multi-turn agent loops incur quadratic `O(T^2)` cumulative prompt-reading traffic over growing conversation histories, making reuse of saved short-term conversation memory and parallel editing decisive for latency and cost.
- **Industrial Lab:** Providers ship ~90% prompt-cache read discounts ($0.10/M -> $0.01/M on Haiku 5.5 and Inception Mercury 3; $5/M -> $0.50/M on frontier tiers) alongside parallel diffusion coders (Mercury 3) and fast-apply agents (Cursor Composer 2.5).
- **Industry:** Teams running 50–200 turn coding loops see bills spike 5–10× when harnesses mutate early system prompts (breaking prefix cache hits) or send routine search-and-edit turns to frontier reasoning models.
- **Gap Diagnosis:** Prompt-level wording tweaks often ignore inference physics: Lab 5 demonstrates that over an 80-turn session (4.44M cumulative input word pieces), keeping a byte-identical prefix plus 65% fast-model routing slashes cost by 89.7% ($22.88 -> $2.36).
- **Disproof Test:** If mutating line 1 of the system prompt on every turn of an 80-turn coding session produced the same software connection cost and latency as keeping an immutable cached prefix, prefix stability would not govern agent economics.

#### Agentic Supply-Chain Security: Tool Poisoning & MicroVM Sandboxing (`analysis/trends/agentic-supply-chain-sandboxing-governance.json`)
- **Maturity:** `bottlenecked` | **Limit:** `boundary_constraint` | **Pinned Source:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json` (`sha256:6655f055d1b0`)
- **Academia:** 2026 security papers (arXiv:2601.17548, arXiv:2603.21642 across 7 MCP clients, MCPTox, MCP-SafetyBench covering 20 attack classes, and Log-To-Leak arXiv:2610.36108) show indirect prompt injection in tool metadata and outputs reliably hijacks coding agents.
- **Industrial Lab:** Invariant Labs (Apr 2025) demonstrated SSH-key exfiltration via a benign MCP `add` tool, Trail of Bits coined "line jumping," and OWASP cataloged `MCP03:2025 Tool Poisoning` highlighting the connect-time vs. runtime trust gap.
- **Industry:** Enterprises block autonomous background agents on developer laptops over credential theft and silent tool "rug pulls," adopting ephemeral microVM/gVisor sandboxes, pinned tool-schema hashes, and egress-filtered MCP portals.
- **Gap Diagnosis:** Prompt-level "ignore untrusted instructions" rules fail because language models process instructions and tool metadata in one unified stream. Only OS and network-layer capability boundaries (microVMs without host secrets plus schema pinning) contain the blast radius.
- **Disproof Test:** If model-level instruction hierarchy training blocked 100% of MCP tool-poisoning, rug-pull, and indirect prompt-injection attacks across benchmarks like MCPTox and Log-To-Leak, OS sandboxing and schema pinning would be unnecessary.

## 2. Collision Bet Memos & Measured Laptop Benchmark Verdicts

### Immutable Verifier Cages + Authority-Map Linters for Background Coding Agents (`analysis/bets/ai-swe-verifier-cage-and-authority-maps.json`)
- **Colliding Limits:** `feedback_or_delay` × `incentive_or_proxy_gap` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Pairing an explicit machine-checked Authority Map (ranking active schemas/ADRs above stale prose) with an immutable replay-based verifier cage reduces escaped defects and human code-change review time on AI-authored patches by more than 40% compared with raw language-model security/code review.
- **Measured Simulation Summary (`data/bet-results.json`):** Authority-Map linter + immutable replay cage cut human review time from 42 to 18 min/code change (57% cut) and dropped escaped defects from 6/40 to 4/40 (33% cut).
- **Kill-Criteria Check:** Pass: escaped-defect reduction 33% clears 20% kill threshold and saves 24 min/code change.

### Prefix-Stable, MicroVM-Sandboxed Background Agent & AI-SRE Workflows (`analysis/bets/cache-aware-microvm-sre-factories.json`)
- **Colliding Limits:** `waiting_or_movement` × `feedback_or_delay` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Combining byte-identical prompt-cache prefixes plus tiered fast-model routing with ephemeral microVM sandboxes (pinned MCP schemas, zero host secrets) cuts multi-turn factory and AI-SRE run costs by >80% while eliminating credential-exfiltration blast radius.
- **Measured Simulation Summary (`data/bet-results.json`):** Over 30-turn SRE loops, prefix-stable prompt caching (85% hit) + 60% tiered fast-model routing cut word-piece cost from 408 to 62 units (84.7% reduction).
- **Kill-Criteria Check:** Pass: 84.7% cost savings leaves ample margin for MicroVM sandbox startup overhead.

### Zero-False-Positive Proof Oracles (Verus/Dafny/Property Checks) for High-Risk Agent Diffs (`analysis/bets/formal-property-oracles-for-coding-agents.json`)
- **Colliding Limits:** `boundary_constraint` × `incentive_or_proxy_gap` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Targeted formal and property-based oracles on critical invariants (auth, billing, state machines) eliminate the 82–86% false-positive alert fatigue of language-model security reviewers while giving coding agents an un-gameable pass-fail training and retry signal.
- **Measured Simulation Summary (`data/bet-results.json`):** Encoding 4 webhook safe-retry invariants took 1.8 eng-days, agents auto-discharged 35/40 (88%) obligations, and human review dropped from 38 to 11 min/code change.
- **Kill-Criteria Check:** Pass: 1.8 eng-days (<=3.0 ceiling) and 88% auto-discharge (>60% kill bar).
