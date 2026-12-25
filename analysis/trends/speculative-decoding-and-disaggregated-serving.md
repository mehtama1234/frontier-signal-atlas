# Draft-and-Check Word Generation, Prefill/Decode Disaggregation & Serving Goodput

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `incentive_or_proxy_gap`

## Provenance

- **Trend ID**: `trend:speculative-decoding-and-disaggregated-serving`
- **Theme**: `efficient_ai_systems_and_hardware_codesign`
- **Primary Anchor Source**: `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/paged-kv-cache-and-serving-memory.json` (`sha256: ef9bf9292b18dfca...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: DistServe (OSDI 2024), DuetServe (ICML 2026), EAGLE-3 (NeurIPS 2025), and DFlash (ICML 2026) formalize why co-locating compute-bound prefill with memory-bound decode causes severe tail-latency interference, and prove lossless draft-and-verify acceleration.
- **Industrial Lab Signal**: Labs ship native Multi-Word piece Prediction (MTP) heads (DeepSeek, Qwen3), EAGLE-3 feature drafters, block-diffusion drafters (DFlash), and disaggregated serving stacks (NVIDIA Dynamo, DeepSeek PD architecture).
- **Industry Deployment Signal**: Production engines (SGLang, vLLM, TensorRT-LLM, llama.cpp) deploy PD disaggregation and MTP/EAGLE-3 to hit strict TTFT and TPOT SLOs—while honestly disabling speculation at high concurrency (batch >= 32) where verification waste drops speed below 1x.
- **Gap Diagnosis**: Optimizing raw word pieces-per-second hides P99 latency spikes and goodput collapse; splitting prefill from decode and speculating word pieces only win inside specific traffic and batch regimes.

## 5-Rung Why-Ladder

1. **What changed**: Separating compute-bound prompt prefill and memory-bound word piece decode onto distinct GPU pools (PD disaggregation) and drafting multiple candidate word pieces per memory fetch for parallel target verification (MTP / EAGLE-3 / DFlash).
2. **Why it helps**: Isolating prefill stops long prompts from stalling active users mid-sentence, while verifying several drafted word pieces in one forward pass turns idle low-batch decode compute into lossless multi-word piece progress.
3. **Why that matters** (`incentive_or_proxy_gap`): Production serving is judged on simultaneous time-to-first-word piece (TTFT) and time-per-output-word piece (TPOT) SLOs (goodput), which naive co-located throughput metrics completely hide.
4. **Simple picture**: Bakery that used to bake giant wedding cakes and hand out single coffees at the same counter (stalling every coffee line), splitting into a cake prep room and an express coffee bar where baristas prep two likely next drinks in parallel.
5. **Disproof test**: If a heavily batched decode server (concurrency >= 32) or a small single-replica cluster sees lower goodput or slower decode with speculation and PD splitting turned on, then the overhead of rejected drafts or KV network transfers outweighs the gain.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `split`, `guess`, `check`, `line`, `pause`, `speed`

**Question & purpose**: Why can a serving setup with great average speed still feel laggy to users, and how do splitting work and guessing ahead fix it?

**Plain answer**: Reading a long prompt uses heavy math, while writing each reply word mostly waits on memory. Mixing both on one chip makes big prompts pause every live reply line, even when average speed looks fine. Splitting those jobs and letting a small helper guess several words for one quick check keeps replies snappy.

**What flips the answer**: If many users already fill the chip math units at high batch size, guessing extra words wastes work on wrong guesses and actually slows replies down.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Putting bulk freight loading and express parcel pickup at separate warehouse docks so one giant truck never blocks twenty fast vans, while express clerks pre-print likely shipping labels.

**What the analogy does not preserve**: Warehouse docks do not have to ship gigabytes of live conversation state between docks, whereas PD disaggregation must stream the entire prompt saved-context over fast NVLink or RDMA before decode can begin.

**Transfer puzzle**: An API team enables EAGLE-3 draft-and-check word generation on a busy 64-user endpoint and sees throughput drop 35%, while a single-user local RTX 5090 sees a 1.7x speedup. Explain the opposite outcomes.

- **Strong**: Explains that batch=1 decode is memory-bandwidth bound with spare compute to verify drafted word pieces almost for free, whereas at concurrency 64 the GPU is already compute-bound so verifying rejected draft word pieces wastes arithmetic and lowers speed.
- **Partial**: Notes that draft-and-check word generation produces larger speedups for small batches than large batches without tying it to memory-bound vs compute-bound roofline regimes.
- **Misconception**: Assumes EAGLE-3 acceptance rates dropped at high concurrency or blames a serving bug instead of compute saturation.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Prefill-Decode (PD) Disaggregation` | Splitting heavy prompt reading and memory-bound word writing onto separate chip pools | Eliminates prefill-induced P99 inter-word piece latency spikes across DistServe, SGLang, vLLM, and NVIDIA Dynamo. |
| `Speculative Decoding (MTP / EAGLE-3 / DFlash)` | Guessing several next words cheaply and checking them all in one pass | Uses lossless rejection sampling to turn idle low-batch decode FLOPs into 1.5x-4x single-user speedup. |
| `Goodput (TTFT + TPOT SLO Compliance)` | Counting only replies that finish fast enough on both start time and steady speed | Exposes tail-latency failures hidden by raw aggregate word pieces-per-second proxies. |

**Course-Repo Anchors**:
- `mit-65940-efficient-ai-concepts-research` — `analysis/why-ladder/paged-kv-cache-and-serving-memory.json`: Establishes saved-context memory-bound decoding, continuous batching, and prefix sharing from MIT 6.5940 Lectures 12-13.

**Scope limits**: Combines MIT 6.5940 Lectures 12-13 with 2024-2026 DistServe, EAGLE-3, DFlash, SGLang, and vLLM production reports; gains reverse at small single-replica scale or high-concurrency saturation.
