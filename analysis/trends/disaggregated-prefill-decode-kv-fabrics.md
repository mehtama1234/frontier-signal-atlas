# Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `waiting_or_movement`

## Provenance

- **Trend ID**: `trend:disaggregated-prefill-decode-kv-fabrics`
- **Theme**: `ai_infrastructure_training_and_serving`
- **Primary Anchor Source**: `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256: f16ae7a8c4d860ee...`, `selected_sections_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: DistServe (Zhong et al., 2024) proved that separating compute-bound prefill from memory-bandwidth-bound decode serves up to 7.4× more requests or meets 12.6× tighter SLOs while keeping >90% of requests inside latency targets.
- **Industrial Lab Signal**: Mooncake (FAST 2025 Best Paper, arXiv:2407.00079) turned saved prompt memory pooling into a first-class fabric for Kimi, and DeepSeek deployed large-scale PD disaggregation across SGLang and custom transfer engines.
- **Industry Deployment Signal**: By 2026 NVIDIA Dynamo, vLLM, SGLang, llm-d, and Ray Serve ship disaggregated prefill/decode with Mooncake/LMCache stores—yet small clusters find KV-transfer networking overhead outweighs gains below high-concurrency long-prompt thresholds.
- **Gap Diagnosis**: Colocating prefill and decode causes long prompts to stall every concurrent user's word piece stream; disaggregation eliminates interference but trades GPU contention for high-speed RDMA/NVLink KV-transfer bandwidth.

## 5-Rung Why-Ladder

1. **What changed**: LLM serving engines split prompt reading (prefill) and word piece generation (decode) onto dedicated GPU pools connected by a distributed saved prompt memory transfer fabric (Mooncake, LMCache, NVIDIA Dynamo).
2. **Why it helps**: Prefill saturates matrix-multiply compute while decode waits on high-bandwidth memory (HBM) bandwidth; putting them on separate GPUs stops one heavy prompt from freezing the word-piece generation pace of every active user on the same chip.
3. **Why that matters** (`waiting_or_movement`): It resolves the waiting_or_movement interference wall between two mismatched workloads, lifting tail-latency goodput dramatically once traffic and prompt lengths are large enough to amortize KV transfer.
4. **Simple picture**: A busy coffee shop stops making the same barista both roast big bean batches and pour single espressos, putting roasting in the back room and passing warm beans to the front counter.
5. **Disproof test**: If colocated prefill and decode matched disaggregated pools in P99 time-between-word-pieces under mixed 32K-prompt and short-chat traffic without stalling active streams, splitting GPU pools would add pure network overhead.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `heavy`, `quick`, `split`, `wait`, `pipe`

**Question & purpose**: Why does one long prompt freeze replies for everyone else sharing the same AI server, and how does splitting the work fix it?

**Plain answer**: Reading a huge prompt is heavy math work, while typing each reply word is quick memory work. Running both on one chip makes quick replies wait behind every heavy read. Splitting them onto separate chips linked by a fast pipe keeps replies smooth.

**What flips the answer**: If prompts are short or the network pipe between chips is slow, copying saved memory across the pipe costs more time than keeping both steps on one chip.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A supermarket opens express lanes for basket shoppers so one customer with three overflowing carts does not freeze the entire checkout line.

**What the analogy does not preserve**: Express checkout customers never hand off half-scanned carts between lanes, whereas disaggregated serving must stream gigabytes of Saved Short-Term Memory state from prefill GPUs to decode GPUs over RDMA/NVLink.

**Transfer puzzle**: A SaaS startup runs 2 GPUs over standard 10Gbps Ethernet serving short 400-word-piece customer chats and plans to deploy disaggregated prefill/decode. Should they split or stay colocated, and when does the answer flip?

- **Strong**: Recommends staying colocated on 2 GPUs with slow Ethernet and short prompts because KV-transfer latency would exceed any interference savings, and explains the flip happens at high concurrency, long prompts, and high-bandwidth RDMA/NVLink interconnects.
- **Partial**: Advises staying colocated due to small scale, but omits the networking/KV-transfer bandwidth threshold.
- **Misconception**: Assumes disaggregated prefill/decode is always faster regardless of prompt length or interconnect bandwidth.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Prefill-Decode Disaggregation (DistServe / Dynamo)` | Splitting heavy prompt reading and quick word typing onto separate chips | Eliminates TTFT/TPOT interference (up to 7.4× higher goodput in DistServe). |
| `KVCache Transfer Fabric (Mooncake / LMCache)` | Fast pipe carrying saved prompt memory between chips | Streams attention KV number grids across pools and enables cross-request prefix reuse. |

**Course-Repo Anchors**:
- `frontier-signal-atlas` — `data/frontier-sources-2026.md`: Pins DistServe (7.4× requests / 12.6× tighter SLO) and Mooncake (FAST 2025 Best Paper).
- `stanford-course-concepts-research` — `analysis/lectures/cme295-01.md`: Grounds prefill compute-bound vs. decode memory-bandwidth-bound physics.

**Scope limits**: DistServe 7.4× goodput numbers come from mixed long-prompt SLO benchmarks; benefits vanish on small clusters with slow interconnects.
