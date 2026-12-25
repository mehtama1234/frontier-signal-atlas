# Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `waiting_or_movement`

## Provenance

- **Trend ID**: `trend:sparse-moe-routing-and-expert-parallelism`
- **Theme**: `efficient_ai_systems_and_hardware_codesign`
- **Primary Anchor Source**: `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (`sha256: 551788f7f4ea6958...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Conditional computation theory shows that activating only top-k experts per word piece decouples total parameter capacity from per-piece math operations, yet imbalanced routing collapses capacity onto a few hot experts.
- **Industrial Lab Signal**: Frontier labs (DeepSeek-V3/V4, `Qwen3-MoE`, Llama-4, gpt-oss-120b) pair auxiliary-loss-free load balancing with dedicated All-to-All Expert Parallelism chip programs (DeepEP) and native FP8/MXFP4 expert weights.
- **Industry Deployment Signal**: Large-scale serving stacks (SGLang DP+EP on 96 H100s, vLLM, TensorRT-LLM) achieve massive word-piece throughput on routed-specialist models, but small single-user batches still suffer because all expert weights must sit in high-bandwidth memory (HBM) even when few are active.
- **Gap Diagnosis**: Routed specialist blocks cut active math per word piece dramatically, yet shifts the bottleneck directly into high-bandwidth memory (HBM) capacity for dormant experts and cross-GPU All-to-All dispatch/combine network traffic.

## 5-Rung Why-Ladder

1. **What changed**: Replacing dense feed-forward layers (where every word piece uses 100% of weights) with routed Sparse Mixture-of-Experts sharded across GPUs via Expert Parallelism and overlapped All-to-All communication (DeepEP).
2. **Why it helps**: Routing each word piece to a tiny subset of specialist experts slashes active arithmetic per piece while keeping total stored knowledge huge, and dedicated All-to-All chip programs overlap piece dispatch with local expert math.
3. **Why that matters** (`waiting_or_movement`): Even though active math shrinks, every GPU must still hold large dormant expert weights in high-bandwidth memory (HBM) and shuffle word pieces across interconnects whenever experts live on different chips.
4. **Simple picture**: A giant clinic with sixty specialist doctors where each patient only sees two doctors: each visit is fast, unless everyone lines up at one overloaded doctor or wastes twenty minutes walking between buildings.
5. **Disproof test**: If doubling the number of routed experts across nodes leaves All-to-All dispatch time negligible and single-user high-bandwidth memory (HBM) footprint flat, then expert movement and capacity walls are not binding.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `route`, `crowd`, `walk`, `room`, `active`, `wait`

**Question & purpose**: How can a model hold hundreds of billions of weights while doing the math of a much smaller model, and what slows it down?

**Plain answer**: A sparse expert model routes each word to just a few small specialist blocks instead of running every weight. Active math drops sharply, but all inactive specialists still take up memory room. If too many words crowd one expert or walk across chips to reach it, the whole step must wait.

**What flips the answer**: If all experts fit inside one fast chip with balanced traffic, cross-chip walking disappears and active math stays tiny.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A food hall with thirty stalls where each diner visits only two stalls: service is quick as long as lines stay balanced and stalls are close together.

**What the analogy does not preserve**: Human diners can switch stalls when they see a long line, whereas learned router gates must be balanced during training or via runtime expert replication so no GPU straggler delays the batch barrier.

**Transfer puzzle**: A team deploys a 120B routed-specialist model (6B active per word piece) across 8 GPUs using Expert Parallelism. Single-user chat speed barely beats a 30B dense model, and latency spikes under domain-specific prompts. Explain why.

- **Strong**: Explains that single-user decoding still pays cross-GPU All-to-All dispatch/combine latency and holds all 120B weights in HBM, while domain-specific prompts skew routing onto hot experts creating straggler stalls.
- **Partial**: Notes communication overhead or unbalanced experts, without connecting HBM capacity for dormant experts and batch-1 All-to-All latency.
- **Misconception**: Assumes a 6B-active routed-specialist model should automatically run 5x faster than a 30B dense model at batch size 1 regardless of chip sharding.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Expert Parallelism (EP) & All-to-All Dispatch` | Placing different specialist blocks on different chips and walking words between them | Shards massive routed-specialist weight tables across GPUs using high-throughput All-to-All chip programs like DeepEP. |
| `Routing Load Balance / Hot-Expert Straggler` | When too many words crowd one specialist and make every other chip wait | Mitigated via auxiliary-loss-free bias balancing during training and dynamic expert replication in serving. |
| `Active vs. Total Parameter Decoupling` | Storing huge total memory room while running only a small active slice per word | Cuts math operations per word piece linearly with sparsity while HBM footprint scales with total parameters. |

**Course-Repo Anchors**:
- `mit-65940-efficient-ai-concepts-research` — `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json`: Establishes multi-GPU sharding, collective communication latency, and interconnect placement fundamentals from MIT 6.5940 Lecture 19.

**Scope limits**: Combines MIT 6.5940 Lecture 19 distributed communication fundamentals with 2025-2026 DeepEP and SGLang DP+EP serving reports; optimal EP vs TP split depends on batch size and NVLink domain size.
