# Platform Vision: The Closed-Loop First-Principles AI Platform

> **Shared end-to-end platform north star:** [The Closed-Loop AI Systems Operating Platform](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/main/vision/platform-north-star.md). That document is the umbrella vision across AtlasOS, FabricOS/RooflineOS, and AgentOS: mission contracts, evidence-grounded planning, verified execution, measured outcomes, and reviewed learning. This repository owns AtlasOS evidence and decision workflows; it does not own Fabric deployment controls or AgentOS runtime authority. Atlas's implementation sequence and acceptance gates are in the [End-to-End Roadmap](06-NORTH-STAR-END-TO-END-ROADMAP.md).

> **Persistent execution charter:** [Reach the Signal Atlas Platform End State](14-PERSISTENT-PLATFORM-END-STATE.md). This long-horizon program stays active across successive bends until the local-first closed loop and operator-ready software gates are complete; individual features and draft PRs are milestones, not the end state.

> **Current implementation bend:** [Bend 146: Enforce the worker process ceiling](146-NORTH-STAR-BEND-ENFORCE-WORKER-PROCESS-CEILING.md) completes the hosted sandbox boundary probe with a kernel-enforced process ceiling on the dedicated lab worker. Studio, PostgreSQL recovery, Playwright, and Compose smoke pass on the draft PR. This validates the declared local Compose profile, not arbitrary production hosts or a per-job cgroup when worker concurrency is increased.

> **Core Thesis:** The platform uses six recurring physical, information, feedback, sample-support, boundary, and incentive limits as a disciplined analysis framework. They help explain why a proposed system succeeds or fails; they are not asserted to exhaust every possible cause. The platform connects three cooperating North Star products through versioned evidence, mission, plan, experiment, and decision records.

---

## 1. The Unified Flywheel (How the 3 North Stars Come Together)

```
┌────────────────────────────────────────────────────────────────────────────┐
│                    NORTH STAR 3: ATLAS OS (Decision & Signal Radar)         │
│  Ingests papers/filings/telemetry -> Red-Team Audits -> 2D Phase-Transition│
│  Simulators -> Live 2027 Watchlist -> Non-Ergodic Risk & Capital Sizing    │
└──────────────────────────────────┬─────────────────────────────────────────┘
                                   │ Identifies binding bottlenecks & SOTA recipes
                                   ▼
┌────────────────────────────────────────────────────────────────────────────┐
│              NORTH STAR 2: FABRIC OS (Memory-First Train & Serve Engine)   │
│  Disaggregated Prefill/Decode + MLA KV Compression + EAGLE-3 Speculation   │
│  + Block-FP8 + WSD Annealing + Critic-Free GRPO/RLVR + KL Over-Opt Guards  │
└──────────────────────────────────┬─────────────────────────────────────────┘
                                   │ Delivers cheap, fast, aligned intelligence
                                   ▼
┌────────────────────────────────────────────────────────────────────────────┐
│              NORTH STAR 1: AGENT OS (Verifiable Virtual Department OS)     │
│  Persistent Multi-Agent DAGs where EVERY handoff is gated by deterministic │
│  verifiers/schemas + local retry repeaters + /think vs /no_think routing   │
└──────────────────────────────────┬─────────────────────────────────────────┘
                                   │ Telemetry, failure modes & real unit economics
                                   └──────────────────────────────────────────► Feeds back into AtlasOS
```

---

## 2. Theme → Fundamental Limit → SOTA Approach → Product North Star Mapping

| Theme / Subtheme | Fundamental Limit | SOTA Mechanism (Pinned Evidence) | North Star Owner |
|---|---|---|---|
| **Persistent Multi-Agent Workflows** (`HPMA`, long-horizon coding/research) | `feedback_or_delay` | Deterministic handoff verifiers + local retry repeaters (`arXiv:2503.13657`, `2603.04474`, `salp lab02`) + `/think` vs `/no_think` routing (`cs336 lab04`) | **North Star 1: AgentOS** |
| **Long-Context Recall & State Compression** (`Transformers` vs `SSM/Mamba-3`) | `information` | Hybrid SSM + periodic full-attention lookup (`arXiv:2402.01032`, `2603.15569`, `d2l lab04`) | **North Star 1 & 2** |
| **RL Rollouts & Long-Context Serving** (`KV cache`, `HBM4`, `TTFT/TPOT`) | `waiting_or_movement` | Prefill-Decode disaggregation (`DistServe`, `2401.09670`) + MLA 28x KV compression (`2412.19437`) + `EAGLE-3` speculation (`2503.01840`) + `FA-4` (`2603.05451`) | **North Star 2: FabricOS** |
| **Cluster Training & Quantization** (`5D Parallelism`, `Zig-Zag CP`, `FP8`, `Muon`) | `boundary_constraint` & `waiting_or_movement` | Zig-Zag Ring Attention (`scaling-book lab10`), FP8 block scaling (`lab11`), NCCL bucketing (`lab12`), `Muon` (`2502.16982`), `WSD` (`cs336 lab03`) | **North Star 2: FabricOS** |
| **Post-Training Alignment & Evals** (`GRPO/RLVR`, `DPO`, `Goodhart`) | `incentive_or_proxy_gap` & `sample_support` | Critic-free `GRPO/RLOO` (`cs329h lab02`), KL-peak early stopping (`lab04`), continuous ablation sensors (`cs336 lab01`), `LiveCodeBench` (`2403.07974`) | **North Star 2: FabricOS** |
| **AI R&D Automation, Macro & Survival** (`RSI`, `Spot $/kWh`, `Kelly`) | `boundary_constraint` & `incentive_or_proxy_gap` | Claim-by-claim Red-Team audits, 2D phase-transition flip matrices (`salp lab09`), live 2027 KPIs, non-ergodic fractional-Kelly sizing (`arXiv:0902.2965`) | **North Star 3: AtlasOS** |
| **Strategic Agents, Mechanisms & Market Design** (`VCG/GSP`, `Signaling`, `Cheap Talk`, `Folk Theorem`) | `incentive_or_proxy_gap` & `information` | Second-price/VCG routing & revenue equivalence (`mit-game-theory lab07`), repeated-game patience thresholds (`lab05`), costly signaling vs. cheap-talk bias bounds (`lab08`), adversarial minimax floors (`lab03`) | **North Star 1 & 3 (AgentOS & AtlasOS)** |

> **Canonical Paper Findings Registry:** See [`data/paper-findings.json`](../data/paper-findings.json), [`research/paper-findings/INDEX.md`](../research/paper-findings/INDEX.md), and the `/papers` Studio workspace for the unified paper-to-North-Star index.

---

## 3. Why This Platform Is Defensible (The Architectural Wedge)

1. **Against Generic Agent Frameworks (LangGraph / CrewAI wrappers):** They let agents chat in unverified loops—causing $p^H$ exponential failure (`21%` end-to-end reliability at 25 handoffs). **AgentOS** enforces *verified state transitions* and *adaptive reasoning budgets* as first-class primitives.
2. **Against Generic GPU Clouds:** They rent raw GPU-hours while leaving 40–70% of HBM bandwidth and cluster FLOPs on the table. **FabricOS** co-designs serving, RL rollouts, and training around the exact roofline ridge point (`DistServe` + `EAGLE-3` + `MLA` + `GRPO/WSD`).
3. **Against Static Research / Equity Dashboards:** They summarize consensus narratives without falsification gates or non-ergodic risk math. **AtlasOS** pins every claim to primary SHA-256 evidence, computes exact 2D flip thresholds, and ties thesis conviction directly to survival-bounded sizing.
