# Primary Source Pin: 2025–2026 Multi-Agent Architecture Convergence

- **Scope**: Cross-source synthesis pinning six verified primary architectural references on production multi-agent systems (2024–2026).
- **Inspection Scope**: `selected_sections_read` (verified architectural theses, failure modes, ledger schemas, handoff contracts, and published token/throughput trade-offs across the six sources below).

## 1. Cognition — Single-Threaded Writes vs. Parallel-Writer Swarms

- **Sources**:
  - Walden Yan, *Don't Build Multi-Agents* (Cognition, June 12, 2025)
  - Walden Yan, *Multi-Agents: What's Actually Working* (Cognition, April 22, 2026)
- **Verified Architectural Findings**:
  - Parallel-writer agent swarms fail on coupled write tasks because concurrent subagents make conflicting implicit write decisions without sharing full decision context.
  - What actually works in production separates mutation from exploration and checking: **single-threaded writes** paired with **parallel read-only intelligence** (subagents gathering context without mutating shared state) and **zero-shared-context review agents** (independent reviewers inspecting diffs/outputs without inheriting the writer's reasoning bias).

## 2. Anthropic — Orchestrator-Worker Parallel Read-Only Research

- **Source**: Anthropic, *How we built our multi-agent research system* (June 2025)
- **Verified Architectural Findings**:
  - Uses an **orchestrator-worker** architecture for parallel **read-only** research tasks where subagents explore distinct search paths concurrently and return compressed findings to the lead orchestrator.
  - Reports a **~15× token multiplier** compared to single-agent chat, making parallel multi-agent execution economically viable primarily when read-only search breadth justifies the higher token spend.

## 3. LangChain — Context-Sharing Boundaries for Multi-Agent Systems

- **Source**: Harrison Chase, *How and when to build multi-agent systems* (LangChain, June 2025)
- **Verified Architectural Findings**:
  - Analyzes when multi-agent decomposition is justified versus when a single agent with full shared context should remain the default, emphasizing explicit context-passing boundaries and state isolation over ad-hoc multi-agent sprawl.

## 4. Microsoft Research — Magentic-One Dual-Ledger Orchestrator

- **Source**: Microsoft Research, *Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks* (`arXiv:2411.04468`)
- **Verified Architectural Findings**:
  - Separates orchestration state into two explicit ledgers maintained by an Orchestrator:
    - **`Task Ledger`** (outer loop): tracks `given_facts`, `facts_to_lookup`, `facts_to_derive`, `educated_guesses`, and the current `plan`.
    - **`Progress Ledger`** (inner loop): tracks step-by-step execution status, detects loops via a **stall counter**, and triggers an **outer-loop replan** (updating the `Task Ledger`) when progress stalls.

## 5. OpenAI — Routines and Typed Stateful Handoffs

- **Source**: OpenAI, *Orchestrating Agents: Routines and Handoffs*
- **Verified Architectural Findings**:
  - Structures multi-agent control around **scoped instructions**, **scoped tools**, and **typed stateful handoffs** so each active agent operates with a narrow, well-defined capability surface while passing structured state explicitly across agent transitions.

## 6. xAI — In-Model Multi-Agent Debate vs. External Single-Writer Orchestration

- **Source**: xAI, *Grok 4.20 Multi-Agent* (`grok-4.20-multi-agent-0309`, 2026)
- **Verified Architectural Findings**:
  - Runs an **in-model 4-agent parallel debate and synthesis** inside a single API call.
  - Published rate-limit/throughput trade-off: **~4× lower throughput** at **9 RPS / 2.5M TPM** compared to **37 RPS / 10M TPM** for single-agent serving.
  - Trade-off vs. external Single-Writer orchestration: in-model debate hides inter-agent state transitions inside an **opaque** single-call black box, whereas external Single-Writer + Dual-Ledger orchestration keeps state ledgers, handoffs, and read/write permissions externally auditable.
