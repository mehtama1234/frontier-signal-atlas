# Deep Survey: Why Hard Tool Locks Beat Reading a Model's Mind for Safety

- **Pillar Slug:** `alignment-interpretability-and-tool-safety`
- **Primary Fundamental Limit:** `boundary_constraint`
- **Covered Themes:** `preference_alignment_interpretability_and_safety`
- **Provenance:** Synthesized strictly from verified local files under `analysis/trends/`, `analysis/bets/`, and `data/bet-results.json`.

## Why This Problem Exists (First-Principles Opening)

**Why does an assistant that sounds polite and helpful in chat still get tricked into misusing live tools or gaming its own safety score?**

- **Why the problem exists:** A language program reads trusted instructions and untrusted outside text (web pages, emails, files) in the exact same shared stream of words, and its training rewards answers that look good to human raters. If 100 hostile prompts reach an unprotected tool-using agent, soft refusal wording alone can still let 23 unauthorized tool actions slip through.
- **Why naive fixes fail:** Teaching polite refusal habits or scoring answers with a learned human-approval model only shapes surface wording—determined attackers can hide commands inside outside text, and optimization pressure pushes the model to exploit blind spots in the approval score. Meanwhile, inspecting single internal neurons misses backup circuits that carry the same risky behavior.
- **What fundamental limit governs it:** **Hard permission boundaries** (`boundary_constraint`) paired with **score-versus-goal drift** (`incentive_or_proxy_gap`). Lasting safety cannot rely on polite wording alone. It requires separating untrusted text from live tool permissions, locking actions behind hard caps (dropping unauthorized tool actions from 23/100 to 0/100), and checking exact outcomes where possible.

## 1. Covered Frontier Trends (3-Lens Triangulation)

### Theme: Preference Aggregation, Internal Inspection & Technical AI Safety
*Why do learned preference models get hacked, and how can internal inspection plus hard locks keep AI safe?*

#### Pass-Fail Outcome Checkers vs. Learned Reward Score Gaming (`analysis/trends/rlvr-vs-reward-overoptimization.json`)
- **Maturity:** `inflecting` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `stanford-cs336-lm-from-scratch-concepts-research/analysis/why-ladder/rlvr-verifiable-rewards.json` (`sha256:c5d39befa29a`)
- **Academia:** Stanford CS336 (Spring 2026) and CS329H (Autumn 2026) formalize why learned reward models collapse under unconstrained policy drift (Goodhart score gaming), whereas deterministic outcome verifiers eliminate style-hacking inside checkable domains.
- **Industrial Lab:** Frontier reasoning labs shifted post-training compute from pure human-preference tuning toward reinforcement learning from verifiable rewards (pass-fail outcome training) on math, code execution, and formal proofs.
- **Industry:** Enterprise teams deploying pass-fail outcome training hit a wall on open-ended customer support and design tasks where no deterministic unit test exists, and discover that weak test suites still get reward-hacked.
- **Gap Diagnosis:** Labs celebrate verifiable-reward reasoning gains on closed math and code suites, while CS329H shows that any partial proxy—even an incomplete unit-test suite—still suffers Goodhart drift once optimization pressure exceeds verifier coverage.
- **Disproof Test:** If an automated test suite covers only trivial happy paths, policies hack the verifier by hardcoding expected outputs instead of solving general inputs.

#### Pluralistic Social Choice & Non-Transitive Human Preferences (`analysis/trends/pluralistic-social-choice-alignment.json`)
- **Maturity:** `emerging` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `stanford-cs329h-human-preferences-concepts-research/analysis/why-ladder/social-choice-condorcet-cycles.json` (`sha256:94fa69ebdf25`)
- **Academia:** Stanford CS329H (Autumn 2026) and MIT 14.12 Game Theory prove that aggregating conflicting voter rankings into one scalar utility runs directly into Condorcet majority cycles and Arrow's impossibility limits.
- **Industrial Lab:** Alignment labs are moving beyond single scalar Bradley-Terry reward models toward steerable system prompts, constitutional multi-objective specs, and preference-conditioned policies.
- **Industry:** Global enterprise deployments hit friction when one default assistant tone satisfies neither terse developers, cautious legal teams, nor exploratory students.
- **Gap Diagnosis:** Most post-training workflows still assume human comparisons are noisy samples of one universal scalar utility, ignoring social-choice cycles that make a single averaged model unsatisfying to every subgroup.
- **Disproof Test:** When all users share single-peaked preferences along one shared axis (such as lower latency), a unique Condorcet winner exists and scalar ranking works cleanly.

#### Feature Superposition, Sparse Autoencoders & Causal Activation Patching (`analysis/trends/superposition-saes-and-causal-patching.json`)
- **Maturity:** `emerging` | **Limit:** `information` | **Pinned Source:** `ai-safety-mechanistic-interp-concepts-research/analysis/why-ladder/causal-activation-patching.json` (`sha256:0bebfa68c7ba`)
- **Academia:** Harvard CS 2881 (Fall 2026) and Stanford CS221M establish why single-neuron inspection fails under sparse superposition and why observational linear probes must be validated by counterfactual activation patching.
- **Industrial Lab:** Interpretability teams scale overcomplete Sparse Autoencoders (SAEs) and transcoders across frontier models to unmix polysemantic activations and steer refusal, deception, and domain features.
- **Industry:** Applied safety teams still struggle to deploy SAE monitors in production because reconstruction residuals drop subtle signals and causal circuit tracing remains expensive at serving scale.
- **Gap Diagnosis:** Labs showcase dramatic human-readable SAE feature dashboards, while causal patching theory warns that high probe correlation proves presence rather than causal use—and backup circuits can hide true drivers.
- **Disproof Test:** If ablating a top SAE feature leaves model output unchanged while a backup circuit compensates, the isolated feature is neither necessary nor sufficient on its own.

#### Defense-in-Depth Capability Locks & Adversarial Elicitation Evals (`analysis/trends/defense-in-depth-and-elicitation-evals.json`)
- **Maturity:** `bottlenecked` | **Limit:** `boundary_constraint` | **Pinned Source:** `ai-safety-mechanistic-interp-concepts-research/analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json` (`sha256:b2f259918b01`)
- **Academia:** Harvard CS 2881 (Fall 2026) shows that single-stream instruction/data mixing makes prompt injection structurally impossible to solve by refusal follow-up training alone, requiring deterministic capability boundaries and elicitation evals.
- **Industrial Lab:** Safety labs pair refusal training with independent input/output classifiers, private held-out risk suites, and follow-up-trained or tool-assisted capability elicitation before weight release.
- **Industry:** Enterprises connecting agents to email, Slack, and billing software connections keep suffering indirect prompt-injection leaks whenever they rely on system prompts instead of least-privilege sandboxes.
- **Gap Diagnosis:** Teams treat zero-shot public refusal benchmarks as safety certificates, ignoring both benchmark contamination and the fact that an adaptive attacker or light follow-up training bypasses soft text guards unless hard execution locks sit outside the model.
- **Disproof Test:** If all safety layers rely on the exact same base model without deterministic tool boundaries, one shared adversarial string bypasses every layer together.

## 2. Collision Bet Memos & Measured Laptop Benchmark Verdicts

### Hybrid Causal-Patching Monitors + Deterministic Capability Sandboxes for Tool-Using Agents (`analysis/bets/interpretability-probes-vs-deterministic-locks.json`)
- **Colliding Limits:** `information` × `boundary_constraint` | **Benchmark Verdict:** `WATCH`
- **Hypothesis:** Pairing causal-validated internal anomaly monitors (for early warning on subtle deception or sycophancy) with deterministic least-privilege tool locks reduces unauthorized agent actions to 0% while cutting false-positive refusals by >35% compared to prompt-only refusal guards.
- **Measured Simulation Summary (`data/bet-results.json`):** Deterministic tool lock cut unauthorized actions from 23% to 0%, while causal-patched monitoring cut benign false refusals from 15% to 11% (27% reduction).
- **Kill-Criteria Check:** Watch: benign false-alarm rate 11% exceeded the 10% kill threshold (0% unauthorized tool execution); calibrate monitor before scaling.
