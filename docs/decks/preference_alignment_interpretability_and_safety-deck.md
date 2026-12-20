---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Preference Aggregation, Interpretability & Technical AI Safety
## Frontier Topic Conference Deck (`preference_alignment_interpretability_and_safety`)

- **Subtopic Count:** 4 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `boundary_constraint` (1), `incentive_or_proxy_gap` (2)
- **Maturity Distribution:** `bottlenecked` (1), `emerging` (2), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Preference Aggregation, Interpretability & Technical AI Safety. We cover 4 pinned subtopics anchored to 3 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Preference Aggregation, Interpretability & Technical AI Safety

In everyday terms, **Preference Aggregation, Interpretability & Technical AI Safety** asks where real systems hit hard physical, data, time, or rule walls across **4 concrete subproblems**.
The binding walls here are Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Incentive or Proxy Gap (`incentive_or_proxy_gap`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | RLVR Verifiable Checkers vs. Learned Reward Overoptimization | `inflecting` | `incentive_or_proxy_gap` |
| 2 | Pluralistic Social Choice & Non-Transitive Human Preferences | `emerging` | `incentive_or_proxy_gap` |
| 3 | Superposition, Sparse Autoencoders & Causal Activation Patching | `emerging` | `information` |
| 4 | Defense-in-Depth Capability Locks & Adversarial Elicitation Evals | `bottlenecked` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`stanford-cs336-lm-from-scratch-concepts-research`, `stanford-cs329h-human-preferences-concepts-research`, `ai-safety-mechanistic-interp-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 4 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (1), `boundary_constraint` (1), `incentive_or_proxy_gap` (2) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Preference Aggregation, Interpretability & Technical AI Safety in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/4: RLVR Verifiable Checkers vs. Learned Reward Overoptimization
**Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `stanford-cs336-lm-from-scratch-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does training against a real mechanical check beat training against a learned judge?
- **Why It Is Hard:** If the mechanical check only tests easy cases or does not exist for an open-ended task, shortcuts still slip through.
- **Why the Mechanism Works:** Exact outcome checks cannot be fooled by polite formatting or verbose flattery, focusing reinforcement updates on genuine error checking and self-correction.
- **Fundamental Limit (`incentive_or_proxy_gap`):** Learned preference proxies carry out-of-distribution blind spots that aggressive policy optimization exploits until true quality collapses.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford CS336 (Spring 2026) and CS329H (Autumn 2026) formalize why learned reward models collapse under unconstrained KL drift (Goodhart overoptimization), whereas deterministic outcome verifiers eliminate style-hacking inside checkable domains.
  - *Industrial Lab:* Frontier reasoning labs shifted post-training compute from pure preference RLHF toward Reinforcement Learning from Verifiable Rewards (RLVR) on math, code execution, and formal proofs.
  - *Industry:* Enterprise teams deploying RLVR hit a wall on open-ended customer support and design tasks where no deterministic unit test exists, and discover that weak test suites still get reward-hacked.
  - *Gap Diagnosis:* Labs celebrate RLVR reasoning gains on closed math/code suites, while CS329H shows that any partial proxy—even an incomplete unit-test suite—still suffers Goodhart drift once optimization pressure exceeds verifier coverage.
- **Disproof Test:** If an automated test suite covers only trivial happy paths, policies hack the verifier by hardcoding expected outputs instead of solving general inputs.
- **SHA-256 Source Pin:** `c5d39befa29a7acfac821d93d3c59448255850477bdabb39d9c0b045c0879ddc` (`stanford-cs336-lm-from-scratch-concepts-research` -> `analysis/why-ladder/rlvr-verifiable-rewards.json`)

<!-- Speaker Notes: Everyday picture for RLVR Verifiable Checkers vs. Learned Reward Overoptimization: Testing a bridge by driving a real loaded truck across it instead of grading how convincing the architect's presentation slides look. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: c5d39befa29a7acf... (claims_allowed: false). -->

---

# Subtopic 2/4: Pluralistic Social Choice & Non-Transitive Human Preferences
**Maturity:** `emerging` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `stanford-cs329h-human-preferences-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does blending feedback from different user groups into one single score often leave every group unhappy?
- **Why It Is Hard:** If everyone agrees on one shared axis—such as faster speed or fewer bugs—no voting loop happens and one shared ranking works cleanly.
- **Why the Mechanism Works:** Separating genuinely conflicting user preferences avoids collapsing distinct valid styles into a bland averaged compromise that loses pairwise votes to specialized alternatives.
- **Fundamental Limit (`incentive_or_proxy_gap`):** Even perfectly rational voters produce cyclic majority loops (A > B > C > A), proving no single scalar ranking can faithfully represent diverse groups.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford CS329H (Autumn 2026) and MIT 14.12 Game Theory prove that aggregating conflicting voter rankings into one scalar utility runs directly into Condorcet majority cycles and Arrow's impossibility limits.
  - *Industrial Lab:* Alignment labs are moving beyond single scalar Bradley-Terry reward models toward steerable system prompts, constitutional multi-objective specs, and preference-conditioned policies.
  - *Industry:* Global enterprise deployments hit friction when one default assistant tone satisfies neither terse developers, cautious legal teams, nor exploratory students.
  - *Gap Diagnosis:* Most post-training pipelines still assume human comparisons are noisy samples of one universal scalar utility, ignoring social-choice cycles that make a single averaged model unsatisfying to every subgroup.
- **Disproof Test:** When all users share single-peaked preferences along one shared axis (like lower latency), a unique Condorcet winner exists and scalar ranking works cleanly.
- **SHA-256 Source Pin:** `94fa69ebdf25a58ce0133599e8fad220c76bead4d450cc241dc41a4b44dec944` (`stanford-cs329h-human-preferences-concepts-research` -> `analysis/why-ladder/social-choice-condorcet-cycles.json`)

<!-- Speaker Notes: Everyday picture for Pluralistic Social Choice & Non-Transitive Human Preferences: Three friends voting on dinner where pizza beats sushi, sushi beats tacos, and tacos beat pizza—averaging all three into one blended smoothie pleases nobody. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 94fa69ebdf25a58c... (claims_allowed: false). -->

---

# Subtopic 3/4: Superposition, Sparse Autoencoders & Causal Activation Patching
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `ai-safety-mechanistic-interp-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can auditors tell whether a pattern spotted inside a model actually drives its decision?
- **Why It Is Hard:** If a hidden backup path computes the exact same answer in parallel, swapping only one path hides its role until both paths are tested together.
- **Why the Mechanism Works:** Unmixing sparse near-orthogonal directions surfaces hidden concepts, while swapping internal states between clean and corrupted runs proves which features actually drive the output.
- **Fundamental Limit (`information`):** Observational probes routinely score 95%+ on passive bystander features that have zero causal effect on model decisions.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Harvard CS 2881 (Fall 2026) and Stanford CS221M establish why single-neuron inspection fails under sparse superposition and why observational linear probes must be validated by counterfactual activation patching.
  - *Industrial Lab:* Interpretability teams scale overcomplete Sparse Autoencoders (SAEs) and transcoders across frontier models to unmix polysemantic activations and steer refusal, deception, and domain features.
  - *Industry:* Applied safety teams still struggle to deploy SAE monitors in production because reconstruction residuals drop subtle signals and causal circuit tracing remains expensive at serving scale.
  - *Gap Diagnosis:* Labs showcase dramatic human-readable SAE feature dashboards, while causal patching theory warns that high probe correlation proves presence rather than causal use—and backup circuits can hide true drivers.
- **Disproof Test:** If ablating a top SAE feature leaves model output unchanged while a backup circuit compensates, the isolated feature is neither necessary nor sufficient on its own.
- **SHA-256 Source Pin:** `0bebfa68c7ba036ae2dd29e0987651b5322ef051a9eb1c004cc3bf4b0865de59` (`ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/causal-activation-patching.json`)

<!-- Speaker Notes: Everyday picture for Superposition, Sparse Autoencoders & Causal Activation Patching: Flipping individual circuit breakers to prove which switch actually turns off the kitchen light instead of merely checking which breakers feel warm. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 0bebfa68c7ba036a... (claims_allowed: false). -->

---

# Subtopic 4/4: Defense-in-Depth Capability Locks & Adversarial Elicitation Evals
**Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `ai-safety-mechanistic-interp-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why must safe AI products rely on hard software locks outside the model instead of polite prompt rules alone?
- **Why It Is Hard:** If every guard layer shares the exact same model blind spot and no hard tool lock exists, one trick slips through everything.
- **Why the Mechanism Works:** Even when an adaptive prompt fools the language model, deterministic least-privilege tool boundaries still physically block unauthorized actions.
- **Fundamental Limit (`boundary_constraint`):** Instructions and untrusted external data share one token stream, so soft text guards always retain a non-zero bypass surface.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Harvard CS 2881 (Fall 2026) shows that single-stream instruction/data mixing makes prompt injection structurally impossible to solve by refusal fine-tuning alone, requiring deterministic capability boundaries and elicitation evals.
  - *Industrial Lab:* Safety labs pair refusal training with independent input/output classifiers, private held-out risk suites, and fine-tuned/tool-assisted capability elicitation before weight release.
  - *Industry:* Enterprises connecting agents to email, Slack, and billing APIs keep suffering indirect prompt-injection leaks whenever they rely on system prompts instead of least-privilege sandboxes.
  - *Gap Diagnosis:* Teams treat zero-shot public refusal benchmarks as safety certificates, ignoring both benchmark contamination and the fact that an adaptive attacker or light fine-tuning bypasses soft text guards unless hard execution locks sit outside the model.
- **Disproof Test:** If all safety layers rely on the exact same base model without deterministic tool boundaries, one shared adversarial string bypasses every layer together.
- **SHA-256 Source Pin:** `b2f259918b01633e02bc49e4df6abc3a7901a1c1774df3120be5df1a8a95fdb1` (`ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json`)

<!-- Speaker Notes: Everyday picture for Defense-in-Depth Capability Locks & Adversarial Elicitation Evals: Putting both a guard at the vault door and a steel key-lock on the safe inside so sweet-talking the guard still cannot open the safe. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: b2f259918b01633e... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 4 subtopics in `preference_alignment_interpretability_and_safety` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `stanford-cs336-lm-from-scratch-concepts-research` -> `analysis/why-ladder/rlvr-verifiable-rewards.json` (`c5d39befa29a7acf...`)
  - `stanford-cs329h-human-preferences-concepts-research` -> `analysis/why-ladder/social-choice-condorcet-cycles.json` (`94fa69ebdf25a58c...`)
  - `ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/causal-activation-patching.json` (`0bebfa68c7ba036a...`)
  - `ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json` (`b2f259918b01633e...`)
- **Companion Whitepaper:** `docs/whitepapers/preference_alignment_interpretability_and_safety.md`

<!-- Speaker Notes: Close the Preference Aggregation, Interpretability & Technical AI Safety deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
