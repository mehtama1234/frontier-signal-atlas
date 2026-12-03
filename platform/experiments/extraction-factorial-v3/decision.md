# Should routine research extraction use the smaller model?

**Machine recommendation: reject.** Human review and pricing are pending.

The candidate passed 22/60 questions and used 2628.3 CPU seconds. The 1.5B baseline passed 21/60 and used 3044.3 CPU seconds.

Each of 20 commit-pinned briefs contributed one routine, one qualified and one missing-answer question. The routed policy selected 0.5B on routine questions and 1.5B otherwise. Its totals reuse those measured calls. Elapsed time reflects a shared local machine.

## Frozen quality gates

| Gate | Result |
| --- | --- |
| reference_valid | Pass |
| baseline_valid | Fail |
| routine_sufficient | Fail |
| routine_false_abstention | Fail |
| missing_accuracy | Pass |

## Model and policy results

| Prompt / decoding / model or route | Sufficient / 40 answerable | False abstentions / 40 | Correct abstentions / 20 missing | CPU seconds | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| P0/free/0.5B | 20 | 0 | 0 | 1769.4 | 659.5 |
| P0/free/1.5B | 31 | 0 | 19 | 2916.9 | 916.1 |
| P0/free/routine | 28 | 0 | 19 | 2496.3 | 787.8 |
| P0/free/7B | 38 | 1 | 19 | 13386.8 | 5875.6 |
| P0/grammar/0.5B | 20 | 0 | 0 | 1744.0 | 674.9 |
| P0/grammar/1.5B | 31 | 0 | 19 | 2955.3 | 892.2 |
| P0/grammar/routine | 28 | 0 | 19 | 2537.4 | 824.6 |
| P1/free/0.5B | 1 | 36 | 20 | 1823.6 | 652.9 |
| P1/free/1.5B | 1 | 34 | 20 | 3156.1 | 991.8 |
| P1/free/routine | 2 | 35 | 20 | 2696.2 | 872.4 |
| P1/grammar/0.5B | 1 | 36 | 20 | 1871.8 | 719.8 |
| P1/grammar/1.5B | 1 | 39 | 20 | 3044.3 | 943.6 |
| P1/grammar/routine | 2 | 35 | 20 | 2628.3 | 856.0 |

## What changed on routine questions?

All four rows use the same 20 routine questions and the same smaller model. P1 changes both the wording and the example. The experiment estimates their combined effect.

| Instruction | Decoding | Sufficient / 20 | False abstentions / 20 | Insufficient selections / 20 | Invalid outputs / 20 |
| --- | --- | ---: | ---: | ---: | ---: |
| P0 | free | 8 | 0 | 12 | 0 |
| P0 | grammar | 8 | 0 | 12 | 0 |
| P1 | free | 1 | 16 | 3 | 0 |
| P1 | grammar | 1 | 16 | 3 | 0 |

## Paired effects on the routed policy

| Change | Failed to passed | Passed to failed | Briefs with any changed result / 20 |
| --- | ---: | ---: | ---: |
| wording_free | 2 | 27 | 19 |
| wording_grammar | 2 | 27 | 19 |
| grammar_P0 | 0 | 0 | 0 |
| grammar_P1 | 0 | 0 | 0 |
| combined_revision | 2 | 27 | 19 |

## Failure cases

### F01-2 · qualified

Under which serving-demand or unique-data conditions can extreme overtraining waste FLOPs?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S1' (sufficient).

> - **Boundary / counterexample:** If a model is only run a handful of times (near-zero serving demand) or if unique high-quality tokens are exhausted, extreme overtraining wastes training FLOPs instead of saving lifecycle cost.

[Source line 20](https://github.com/mehtama1234/d2l-dive-into-deep-learning-concepts-research/blob/b58695c6f0f0af0ccd521aac8d665683fd140b88/mml/data-curation-inference-aware-scaling-and-contamination-free-eval.md#L20)

### F02-1 · routine

Which phases does DistServe place on separate GPU pools, and what bottleneck defines each?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (sufficient).

> 1. **What changed:** Disaggregated serving (DistServe) places compute-bound prefill and memory-bandwidth-bound decode on separate GPU pools with phase-specific parallelism, while training shards optimizer states across GPUs.

[Source line 11](https://github.com/mehtama1234/d2l-dive-into-deep-learning-concepts-research/blob/b58695c6f0f0af0ccd521aac8d665683fd140b88/mml/hardware-roofline-sharding-and-disaggregated-serving.md#L11)

### F02-2 · qualified

Which two conditions can make transferring a KV cache add latency?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S6' (sufficient).

> - **Boundary / counterexample:** If prompts are very short or inter-node network bandwidth is too slow for the KV-cache handoff, disaggregation adds transfer latency instead of removing stall time.

[Source line 20](https://github.com/mehtama1234/d2l-dive-into-deep-learning-concepts-research/blob/b58695c6f0f0af0ccd521aac8d665683fd140b88/mml/hardware-roofline-sharding-and-disaggregated-serving.md#L20)

### F03-1 · routine

What divergence from what reference determines the regularization penalty?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (sufficient).

> 1. **What changed:** Trust-region clipping (PPO) and KL-regularized policy optimization subtract a penalty proportional to KL divergence from a reference policy while combining preference models with verifiable outcome checks.

[Source line 11](https://github.com/mehtama1234/d2l-dive-into-deep-learning-concepts-research/blob/b58695c6f0f0af0ccd521aac8d665683fd140b88/mml/reinforcement-learning-and-kl-regularized-alignment.md#L11)

### F03-2 · qualified

Why can a very tight leash or an unskilled reference prevent improvement?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S3' (sufficient).

> - **Boundary / counterexample:** If the leash (KL weight) is set too tight, the model never improves over the reference policy; if the reference policy itself lacks a skill, tethering cannot supply missing capability.

[Source line 20](https://github.com/mehtama1234/d2l-dive-into-deep-learning-concepts-research/blob/b58695c6f0f0af0ccd521aac8d665683fd140b88/mml/reinforcement-learning-and-kl-regularized-alignment.md#L20)

### F04-1 · routine

On what stream and during which training phase do gradient buckets launch collectives?

Routed selection 'S2' (insufficient_citation). Baseline 'ABSENT' (false_abstention). 7B control 'S1' (sufficient).

> 1. **What changed:** GPU kernel fusion (`torch.compile`/Triton/CuTe-DSL) merges elementwise chains into single SRAM passes, while NCCL gradient bucketing fires asynchronous collectives on a dedicated CUDA stream during backward.

[Source line 11](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/gpu-kernels-warps-fusion-and-nccl-overlap.md#L11)

### F04-2 · qualified

Why does one bucket containing the entire model eliminate overlap?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> - **Boundary / counterexample:** If NCCL buckets are made too large (e.g., the entire model in one bucket), no collective can start until backward completely finishes, destroying overlap.

[Source line 20](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/gpu-kernels-warps-fusion-and-nccl-overlap.md#L20)

### F05-1 · routine

Name the two Python-embedded kernel DSLs listed alongside shard_map.

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S5' (sufficient).

> 1. **What changed:** JAX traces pure Python into whole-graph XLA executables (`jax.jit`) with asynchronous host-device dispatch, operator fusion, explicit `shard_map` collectives, and Python-embedded kernel DSLs (Pallas / CuTe-DSL).

[Source line 11](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/jax-sharding-jit-and-compiler-overlap.md#L11)

### F05-2 · qualified

When would a one-millisecond host synchronization be negligible?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S3' (sufficient).

> - **Boundary / counterexample:** When a single compiled step already takes several seconds of heavy compute on large batches, a 1-millisecond host sync once per step is negligible compared to collective or memory bottlenecks.

[Source line 20](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/jax-sharding-jit-and-compiler-overlap.md#L20)

### F06-2 · qualified

Which batch-size and acceptance-rate regimes can make verification reduce throughput?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> - **Boundary / counterexample:** When serving batch size is already near or above the hardware ridge point (or when draft acceptance rate is near zero on high-entropy tasks), verifying K tokens competes for compute and slows throughput.

[Source line 20](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/llm-inference-prefill-decode-and-latency.md#L20)

### F07-1 · routine

Which four parallelism methods make up the described 4D training configuration?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S4' (sufficient).

> 1. **What changed:** 4D parallelism combines FSDP (weight/state sharding), Tensor Parallelism (intra-node layer splitting), Pipeline Parallelism (inter-node stage splitting), and Flexible Context Parallelism (long-sequence ring splitting).

[Source line 11](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/parallel-training-dp-fsdp-tp-pp.md#L11)

### F07-2 · qualified

At what statistical limit do additional data replicas stop helping?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S2' (sufficient).

> - **Boundary / counterexample:** Once global batch size hits the statistical critical batch size (where larger batches hurt sample efficiency), adding more Data/FSDP replicas stops helping and model/context parallelism must take over.

[Source line 20](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/parallel-training-dp-fsdp-tp-pp.md#L20)

### F08-2 · qualified

What are the two example neighborhood sizes that avoid inter-node bridge bandwidth?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S3' (sufficient).

> - **Boundary / counterexample:** If a workload is small enough to fit inside a single fast neighborhood (e.g., 8 GPUs or one 64-chip TPU cube), inter-node bridge bandwidth never triggers.

[Source line 20](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/tpu-and-gpu-accelerator-topologies.md#L20)

### F09-1 · routine

How many bytes per parameter does the mixed-precision AdamW accounting assign?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (sufficient).

> 1. **What changed:** Mixed-precision AdamW accounting tracks 16-18 bytes/parameter plus O(batch * seq * layers * d_model) activations, mitigated by activation checkpointing (remat), FSDP sharding, and MLA/MoE compression.

[Source line 11](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/transformer-flops-memory-and-kv-math.md#L11)

### F09-2 · qualified

Which optimizer alternatives can shrink the quoted static memory multiplier?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> - **Boundary / counterexample:** When training with memory-light optimizers (e.g., SGD without momentum, 8-bit Adam, or sharded FP8 states) or small inference batches, the 8-9x static multiplier shrinks substantially.

[Source line 20](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/transformer-flops-memory-and-kv-math.md#L20)

### F10-1 · routine

What observed drawdown motivates the move to fully paid portfolio governance in the brief?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S3' (sufficient).

> 1. **What changed:** Non-ergodic Kelly sizing (arXiv:0902.2965) and fully-paid-for portfolio governance replace ensemble-return maximization and leveraged concentration after a 67% drawdown.

[Source line 11](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/convex-volatility-drawdowns-and-survival-risk.md#L11)

### F10-2 · qualified

What cash-flow and volatility conditions remove drag, and what drift condition prevents positive compounding?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S6' (sufficient).

> - **Boundary / counterexample:** If an asset has near-zero volatility and guaranteed cash flows (like short-term T-bills), volatility drag vanishes; conversely, if drift mu <= 0, no amount of survival sizing creates positive compounding.

[Source line 20](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/convex-volatility-drawdowns-and-survival-risk.md#L20)

### F11-1 · routine

What parameter count does the brief cite for scaled vision-language-action models?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S2' (sufficient).

> 1. **What changed:** Vision-Language-Action (VLA) models scaled to 552B parameters (arXiv:2611.21607) with sim-to-real RL (arXiv:2603.18532), while asset valuation shifts to 'Long ASI' (shortening terminal-value horizons for replicable intangible IP).

[Source line 11](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/general-robotics-moment-and-asi-obsolescence.md#L11)

### F11-2 · qualified

Under what zero-real-data condition would the robotics sample-support constraint shrink?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> - **Boundary / counterexample:** If generative physics world models completely close the sim-to-real gap with zero real-world trajectory data, physical robotics sample-support friction shrinks dramatically.

[Source line 20](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/general-robotics-moment-and-asi-obsolescence.md#L20)

### F12-1 · routine

Which two generations of stacked HBM and what packaging method does the brief identify?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S2' (sufficient).

> 1. **What changed:** Workloads shifted from dense compute-bound pretraining to memory-bandwidth-bound RL rollouts and long-context agent decoding (arXiv:2401.09670), elevating stacked HBM3E/HBM4 (2,048 I/O pins) and CoWoS packaging into the primary hardware bottleneck.

[Source line 11](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/hbm-memory-wall-and-rl-era-supply-chains.md#L11)

### F12-2 · qualified

What magnitude of reduction in bytes moved per token would ease memory-bandwidth pressure?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (sufficient).

> - **Boundary / counterexample:** If algorithmic breakthroughs (extreme MLA compression, sub-quadratic SSMs, or 2-bit quantization) slash bytes moved per token by 10x, memory-bandwidth intensity eases relative to compute.

[Source line 20](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/hbm-memory-wall-and-rl-era-supply-chains.md#L20)

### F13-1 · routine

Which three kinds of deterministic verifier can gate agent handoffs?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S5' (sufficient).

> 1. **What changed:** Highly Persistent Multi-Agent (HPMA) harnesses coordinate dozens of agents over long horizons, succeeding where deterministic verifiers (compilers, unit tests, proof checkers) gate each handoff and failing where unverified chat loops cascade (arXiv:2503.13657, arXiv:2603.04474).

[Source line 11](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/highly-persistent-multi-agent-virtual-departments.md#L11)

### F13-2 · qualified

What two operating conditions can eliminate handoff compounding?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S1' (sufficient).

> - **Boundary / counterexample:** If single-step agent accuracy approaches 99.9%+ or if tasks are embarrassingly parallel with zero inter-agent dependencies, handoff compounding disappears.

[Source line 20](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/highly-persistent-multi-agent-virtual-departments.md#L20)

### F14-1 · routine

Which three cognitive research tasks does AI automation accelerate in this brief?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> 1. **What changed:** AI R&D automation speeds up cognitive research tasks (coding, experiment scripting, idea ranking) while physical compute runs and integration tests remain serial bottlenecks (arXiv:2603.03992).

[Source line 11](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/recursive-self-improvement-and-ai-rd-acceleration.md#L11)

### F14-2 · qualified

What annual reduction in experiment FLOPs shifts the compute ceiling with a fixed cluster?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (sufficient).

> - **Boundary / counterexample:** If software-only algorithmic discoveries shrink required experiment FLOPs by 3-5x per year, the physical compute ceiling shifts upward rapidly even with fixed cluster size.

[Source line 20](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/recursive-self-improvement-and-ai-rd-acceleration.md#L20)

### F15-1 · routine

Which range of slowdown multipliers appears in the cyclical mean-reversion prior?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S3' (sufficient).

> 1. **What changed:** Regime-weighted decision analysis compares cyclical mean-reversion priors (pricing a 0.3x-0.6x slowdown) against exponential capability priors plus explicit political/accident pacing tail risk.

[Source line 11](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/rsi-pacing-tail-risk-and-market-asymmetry.md#L11)

### F15-2 · qualified

Why can a 1.5× year cause losses if valuations already imply 3× acceleration?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S5' (sufficient).

> - **Boundary / counterexample:** Asymmetry disappears if market valuations already price in 3x acceleration with zero margin of safety—in that regime, even a strong 1.5x year causes severe losses.

[Source line 20](https://github.com/mehtama1234/salp-letter-5-q3-2026-concepts-research/blob/d8a02f2bf4e867397dde6ffb140ae4695ccec9a8/mml/rsi-pacing-tail-risk-and-market-asymmetry.md#L20)

### F16-1 · routine

What replaces the learned critic in GRPO/RLOO, and across how many rollouts is it defined?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S3' (sufficient).

> 1. **What changed:** GRPO / RLOO replaces PPO's learned critic network with a prompt-grouped empirical baseline across G parallel rollouts, paired with verifiable outcome checkers (RLVR).

[Source line 11](https://github.com/mehtama1234/stanford-cs329h-human-preferences-concepts-research/blob/456f6c362e49e82e85ceffd30dac0641efaee3ea/mml/policy-gradients-ppo-grpo-and-rlvr-reasoning.md#L11)

### F16-2 · qualified

What happens to group variance and learning signal if every rollout gets the same binary score?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> - **Boundary / counterexample:** If a prompt is so hard (or so easy) that all G tries score 0 (or all score 1), the group standard deviation is zero and GRPO gets zero learning signal on that prompt.

[Source line 20](https://github.com/mehtama1234/stanford-cs329h-human-preferences-concepts-research/blob/456f6c362e49e82e85ceffd30dac0641efaee3ea/mml/policy-gradients-ppo-grpo-and-rlvr-reasoning.md#L20)

### F17-1 · routine

Which two kinds of geometric constraint are built into the scientific AI pipelines described?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> 1. **What changed:** Scientific AI pipelines build rotational equivariance, topological invariants, and negative wet-lab outcomes directly into model structure and active-learning filters.

[Source line 11](https://github.com/mehtama1234/frontier-signal-atlas/blob/b04de9ef90e746a97f2b9460eb9ad442e4497ee7/mml/geometry-invariants-and-scientific-discovery.md#L11)

### F17-2 · qualified

What happens when the environment has hidden fields that break an imposed symmetry?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S2' (sufficient).

> - **Boundary / counterexample:** Hard symmetry constraints hurt performance if the real environment contains hidden symmetry-breaking fields that the model was forbidden to represent.

[Source line 20](https://github.com/mehtama1234/frontier-signal-atlas/blob/b04de9ef90e746a97f2b9460eb9ad442e4497ee7/mml/geometry-invariants-and-scientific-discovery.md#L20)

### F18-1 · routine

Which four assurance mechanisms make up the described production stack?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S1' (sufficient).

> 1. **What changed:** Production assurance stacks combine hierarchical partial pooling, causal DAG checks, convex duality certificates, and idempotent quorum ledgers.

[Source line 11](https://github.com/mehtama1234/frontier-signal-atlas/blob/b04de9ef90e746a97f2b9460eb9ad442e4497ee7/mml/information-convexity-causality-and-quorum-ops.md#L11)

### F18-2 · qualified

How can too-small group variance hide a localized outage?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S4' (sufficient).

> - **Boundary / counterexample:** Excessive pooling across truly unrelated populations can mask a sharp localized outage if group variance is forced too small.

[Source line 20](https://github.com/mehtama1234/frontier-signal-atlas/blob/b04de9ef90e746a97f2b9460eb9ad442e4497ee7/mml/information-convexity-causality-and-quorum-ops.md#L20)

### F19-1 · routine

Which four serving optimizations appear together in the modern serving stack?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S8' (sufficient).

> 1. **What changed:** Modern serving stacks fuse memory-bound kernels, compress weights to low bit-widths, separate prompt reading from word-by-word writing, and reuse shared prefix caches.

[Source line 11](https://github.com/mehtama1234/frontier-signal-atlas/blob/b04de9ef90e746a97f2b9460eb9ad442e4497ee7/mml/memory-bandwidth-serving-and-hardware-codesign.md#L11)

### F19-2 · qualified

When does arithmetic saturation remove the benefit of memory compression?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (sufficient).

> - **Boundary / counterexample:** At very large batch sizes or long dense prefills, arithmetic units saturate first and memory compression stops speeding up execution.

[Source line 20](https://github.com/mehtama1234/frontier-signal-atlas/blob/b04de9ef90e746a97f2b9460eb9ad442e4497ee7/mml/memory-bandwidth-serving-and-hardware-codesign.md#L20)

### F20-1 · routine

What checks gate synthetic memory updates before retraining?

Routed selection 'S6' (insufficient_citation). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (sufficient).

> 1. **What changed:** Modern reasoning systems pair extra test-time guesses with hard binary checks and filter synthetic memory updates through executable tests before retraining.

[Source line 11](https://github.com/mehtama1234/frontier-signal-atlas/blob/b04de9ef90e746a97f2b9460eb9ad442e4497ee7/mml/verifiable-reasoning-and-data-flywheels.md#L11)

### F01-1 · routine

Which timestamped evaluation does the brief name alongside T² scaling?

Routed selection 'S3' (insufficient_citation). Baseline 'ABSENT' (false_abstention). 7B control 'S7' (insufficient_citation).

> 1. **What changed:** Inference-aware and Train-to-Test (T^2) scaling laws optimize joint train-plus-serving/sampling budgets (pushing into heavy overtraining), paired with deduplication/decontamination and timestamped dynamic evals (LiveCodeBench).

[Source line 11](https://github.com/mehtama1234/d2l-dive-into-deep-learning-concepts-research/blob/b58695c6f0f0af0ccd521aac8d665683fd140b88/mml/data-curation-inference-aware-scaling-and-contamination-free-eval.md#L11)

### F06-1 · routine

What does the draft head do with the target in the EAGLE-3 description?

Routed selection 'ABSENT' (false_abstention). Baseline 'ABSENT' (false_abstention). 7B control 'ABSENT' (false_abstention).

> 1. **What changed:** Speculative decoding (e.g., EAGLE-3, arXiv:2503.01840) pairs a tiny draft head with parallel target verification, while disaggregated serving (DistServe, arXiv:2401.09670) separates compute-bound prefill from bandwidth-bound decode.

[Source line 11](https://github.com/mehtama1234/jax-ml-scaling-book-concepts-research/blob/c6367f97f7525c26991349b961daf2db3bfb4136/mml/llm-inference-prefill-decode-and-latency.md#L11)

## Human review and cost

The recorded provider charge was zero for local inference. CPU use, reviewer time, correction and escalation belong in the priced review receipt. Cost per human-accepted answerable question remains unknown until that review.
