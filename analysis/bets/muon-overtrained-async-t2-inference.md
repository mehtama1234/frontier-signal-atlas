# Muon-Overtrained Compact Models on Async Shard-Map Pods for T2 Test-Time Inference

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `boundary_constraint` × `feedback_or_delay`

**Hypothesis**: Training an overtrained compact model (D >> 20N) with Muon Newton-Schulz orthogonalization inside an explicit shard_map async-dispatch loop cuts pretraining FLOPs by ~2x without distributed all-gather stalls, unlocking >2x more test-time pass@k samples per total lifecycle FLOP under T2 scaling.

**Why this is white space**: Optimizer researchers benchmark Muon on single-cluster FLOP curves, compiler teams tune shard_map overlap on standard AdamW recipes, and scaling-law teams evaluate T2 overtraining without co-designing the optimizer and collective overlap needed to reach extreme word piece-to-parameter ratios.

**Course mechanisms bounding the bet**:
- `d2l-dive-into-deep-learning-concepts-research` — **Muon Newton-Schulz matrix orthogonalization (arXiv:2502.16982)**: Equalizes singular-value updates on 2D weight tables (~2x FLOP savings), but stalls if distributed momentum all-gathers are exposed.
- `jax-ml-scaling-book-concepts-research` — **Async host-device dispatch & explicit shard_map collective overlap**: Hides Python host-sync latency and overlaps Newton-Schulz sharded collectives with forward/backward matmuls.
- `berkeley-ee290-scalable-ai-concepts-research` — **T2 joint train + test-time scaling (arXiv:2604.01411v1)**: Under fixed combined training + inference FLOP budgets, smaller overtrained models outperform Chinchilla-optimal models across repeated pass@k sampling.

**2-Week Falsifiable Prototype**: Run a controlled 1B-vs-3B pretraining + test-time pass@k benchmark comparing (A) Chinchilla-optimal AdamW with eager logging vs. (B) overtrained 1B Muon with async host dispatch and overlapped shard_map collectives; measure total lifecycle FLOPs, MFU, and downstream pass@16 accuracy.

**Kill Criteria (Disproof Test)**: Kill the bet if Newton-Schulz all-gather collectives reduce cluster MFU by >15% despite shard_map overlap, or if overtrained Muon fails to beat the Chinchilla-optimal baseline on pass@16 at matched total lifecycle FLOPs.
