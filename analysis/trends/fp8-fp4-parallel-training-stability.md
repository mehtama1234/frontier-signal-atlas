# FP8/FP4 Mixed-Precision & 3D/4D routed specialist blocks Parallel Training

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `waiting_or_movement`

## Provenance

- **Trend ID**: `trend:fp8-fp4-parallel-training-stability`
- **Theme**: `ai_infrastructure_training_and_serving`
- **Primary Anchor Source**: `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256: f16ae7a8c4d860ee...`, `selected_sections_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Distributed-training systems work (Zero Bubble, DualPipe, blockwise FP8 scaling) targets pipeline bubbles and cross-node routed specialist blocks all-to-all communication that otherwise sit directly on the training critical path.
- **Industrial Lab Signal**: DeepSeek-V3 (arXiv:2412.19437) trained a 671B/37B routed specialist blocks on 14.8T word pieces in 2.664M H800 GPU hours ($5.576M official run) using fine-grained 128×128 weight / 1×128 activation FP8 scaling, DualPipe bidirectional overlap, and auxiliary-loss-free balancing; GigaChat 4 (Nov 2026) replicated this FP8 recipe at 708B.
- **Industry Deployment Signal**: Enterprises adopting FP8/FP4 training find that naive per-array scaling triggers loss spikes and expert-routing collapse, requiring fine-grained block scaling while keeping numerically sensitive norms and master weights in BF16/FP32.
- **Gap Diagnosis**: Hardware FP8/FP4 number grid cores promise 2–4× peak math operations, yet real training speedup depends equally on hiding cross-node routed specialist blocks all-to-all communication (DualPipe/DeepEP) and preventing low-bit number packing outliers from destabilizing late-stage convergence.

## 5-Rung Why-Ladder

1. **What changed**: Large-scale routed specialist blocks pre-training shifted from BF16 with synchronous pipeline/all-to-all stalls to blockwise FP8 mixed precision (128×128 weight / 1×128 activation tiles) paired with bidirectional compute-communication overlap (DualPipe + DeepEP).
2. **Why it helps**: Fine-grained block scaling isolates activation outliers so low-precision matrix multiplies stay accurate without loss spikes, while overlapping routed specialist blocks all-to-all transfers with forward/backward compute hides network wait time.
3. **Why that matters** (`waiting_or_movement`): It attacks the waiting_or_movement limit of multi-thousand-GPU training—shrinking both memory-bandwidth traffic and cross-node communication bubbles simultaneously.
4. **Simple picture**: A factory speeds up assembly by packing parts into smaller, lighter trays (FP8) and shipping the next tray down the belt while workers bolt the current one (DualPipe), instead of halting the line for every delivery.
5. **Disproof test**: If naive per-array FP8 matched blockwise FP8 stability at 600B+ scale, or if cross-node routed specialist blocks all-to-all never stalled step time without DualPipe overlap, fine-grained co-design would be unnecessary.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `small`, `blocks`, `spike`, `overlap`, `wait`

**Question & purpose**: How can a lab train a giant model with half-sized numbers without the math blowing up or chips waiting on each other?

**Plain answer**: Using small numbers doubles speed, yet one huge outlier can cause a math spike across an entire layer. Scaling numbers in tiny local blocks contains each spike. At the same time, sending data between chips while other math runs creates overlap so chips rarely wait.

**What flips the answer**: If sensitive layers like master weights or normalizations are also forced into tiny numbers, small rounding errors accumulate and ruin late training.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Weighing a truckload of feathers and one anvil on separate small scales gives accurate readings for both, whereas putting them on one giant scale hides the weight of every feather.

**What the analogy does not preserve**: Physical scales do not feed back into each other across thousands of steps, whereas numerical rounding errors in FP8 training can compound over trillions of word pieces unless high-precision master weights and accumulation buffers are preserved.

**Transfer puzzle**: A team switches a 400B routed specialist blocks training run from BF16 to per-array FP8 across 128 nodes; training hits NaN loss spikes and step time barely improves because all-to-all networking stalls every layer. What two co-design fixes solve both issues?

- **Strong**: Switches from per-array to fine-grained blockwise FP8 scaling (retaining BF16/FP32 for norms/master weights) to eliminate outlier loss spikes, and overlaps routed specialist blocks all-to-all transfers with compute (DualPipe/DeepEP) while keeping expert parallelism inside NVLink domains where possible.
- **Partial**: Identifies blockwise FP8 scaling for stability, but misses the cross-node all-to-all communication overlap bottleneck.
- **Misconception**: Assumes lowering the learning rate alone fixes per-array FP8 low-bit number packing spikes and network stalls.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Blockwise FP8 Mixed-Precision (128×128 / 1×128)` | Scaling tiny local blocks so one outlier never ruins a whole layer | Enabled DeepSeek-V3's 2.664M H800-hour run on 14.8T word pieces and replicated in GigaChat 4. |
| `DualPipe & DeepEP Overlap` | Sending chip-to-chip data while other math runs | Hides pipeline bubbles and cross-node routed specialist blocks all-to-all latency. |

**Course-Repo Anchors**:
- `frontier-signal-atlas` — `data/frontier-sources-2026.md`: Pins DeepSeek-V3 (arXiv:2412.19437) and GigaChat 4 (Nov 2026) FP8 + DualPipe details.

**Scope limits**: DeepSeek-V3's $5.576M figure covers only the official final run on H800s (excluding prior R&D/ablations), as explicitly noted in arXiv:2412.19437.
