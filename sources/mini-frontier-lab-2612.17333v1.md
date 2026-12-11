# Primary Source Pin: Mini-Frontier-Lab (`arXiv:2612.17333v1`)

- **Title**: *Mini-Frontier-Lab: Can Agents Automate AI Research and Train Language Models from Scratch?*
- **Identifier**: `arXiv:2612.17333v1` (December 10, 2026)
- **Authors / Affiliations**: Jiacheng Zhu et al. (Meta FAIR / Meta TBD, Stanford, UC Berkeley, Princeton, UW)
- **Code Repository**: https://github.com/facebookresearch/mini-frontier-lab
- **Project Site**: https://mini-frontier-lab.ai
- **Inspection Scope**: `selected_sections_read` (verified benchmark design, headline Frontier pass@1 / score table, behavioral rerun-vs-pivot analysis, per-task capability split, and `full-loop` terminal evaluation results)

## 1. Benchmark Setup & Compute Envelope

- **Core Suite**: 29 long-horizon, open-ended LLM R&D tasks executed on 1 node of 8×H100 or 8×H200 GPUs.
- **Horizon & Scale**: Runs up to 14 hours per task, training checkpoints in the 9B–36B parameter range and serving models up to 763B parameters.
- **Software Stacks**: `verl`, `slime`, `vLLM`, `SGLang`, and `Harbor`.
- **Chain-of-Environments**: 2 chained multi-stage environments, including `full-loop`:
  - 5 sequential stages: `Pretrain -> Midtrain -> SFT -> RL -> RLHF`
  - 54 agent hours, `1.5e21` FLOP compute budget
  - Trains a finished chat language model from random weights.

## 2. Headline Empirical Results (8 Frontier Models)

- Across 8 frontier models evaluated on the suite, the best agents reach the Frontier bar at **3.4% pass@1**, closing less than half the gap from baseline to Frontier:
  - `Fable 5.2`: **3.4% pass@1**, **40.4% Frontier score** at **46.7M tokens/run**
  - `Gemini 4 Neon`: **3.4% pass@1**, **35.6% Frontier score**
  - `gpt-6-2-astra`: **1.7% pass@1**, **43.7% Frontier score** at **142.0M tokens/run**

## 3. Behavioral Root Cause: The Rerun-vs-Pivot Gap

- After inspecting an experiment result, agents rerun a variant of the same idea **~5× as often** as they pivot to a new idea.
- Those same-idea reruns rarely improve outcomes, burning long-horizon GPU hours and token budgets without escaping failed hypotheses.

## 4. Capability Split: Systems Execution vs. Structural Discovery

- **High scores on systems / recipe execution**:
  - `mfl14` (stale INT4 async RL): **100%**
  - `mfl42` (763B serving): **100%**
  - `mfl16` (scaling-law forecast): **98.7%**
  - `mfl02` (1M-context LoRA): **93.9%**
- **Low scores on structural / algorithmic discovery**:
  - `mfl11` (cross-tokenizer distillation): **0.0%**
  - `mfl21` (closed-book fresh news): **10.4%**
  - `mfl20` (smallest LM): **20.2%**
- **End-to-end `full-loop` terminal capability**:
  - **0 of 2,349 terminal attempts (TB-Lite)** were solved by any `full-loop` agent-trained language model.
