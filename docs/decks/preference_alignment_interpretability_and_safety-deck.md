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
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for Preference Aggregation, Interpretability & Technical AI Safety. We cover 4 pinned subtopics anchored to 3 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Preference Aggregation, Interpretability & Technical AI Safety

### Plain-English Topic Primer (Zero Background Needed)

Even when an AI program is capable, getting it to follow human rules—and verifying how it reaches an answer—is a separate hard problem. This topic studies what happens when different people disagree on what is best, how to inspect internal number patterns inside a running model. In addition, how to test for hidden dangerous abilities. Training only on human approval ratings can teach a program to sound agreeable instead of being right. Reliable safety combines strict pass-fail checks, layered permission locks, and direct tests that try to break the rules.

**Binding Limits Here:** Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Incentive or Proxy Gap (`incentive_or_proxy_gap`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | RLVR Verifiable Checkers vs. Learned Reward Overoptimization | `inflecting` | `incentive_or_proxy_gap` |
| 2 | Pluralistic Social Choice & Non-Transitive Human Preferences | `emerging` | `incentive_or_proxy_gap` |
| 3 | Superposition, Sparse Autoencoders & Causal Activation Patching | `emerging` | `information` |
| 4 | Defense-in-Depth Capability Locks & Adversarial Elicitation Evals | `bottlenecked` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`stanford-cs336-lm-from-scratch-concepts-research`, `stanford-cs329h-human-preferences-concepts-research`, `ai-safety-mechanistic-interp-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 4 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (1), `boundary_constraint` (1), `incentive_or_proxy_gap` (2) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Preference Aggregation, Interpretability & Technical AI Safety so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (5 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `sae` / `saes` | Sparse Autoencoder, a small side network trained to break dense internal model numbers into a few readable on-off signals at a time. |
| `rlvr` | Reinforcement Learning with Verifiable Rewards, training a program with automatic pass-fail tests instead of loose human style ratings. |
| `superposition` | Packing more distinct concepts into a neural layer than it has dimensions by storing them along overlapping directions. |
| `mechanistic` | Tracing step-by-step internal circuits and number operations inside a model rather than judging it only by outside inputs and outputs. |
| `counterfactual` | A structured what-if test that alters one factor while holding the rest of the scenario fixed to measure its causal effect. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Preference Aggregation, Interpretability & Technical AI Safety slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/4: RLVR Verifiable Checkers vs. Learned Reward Overoptimization
**Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `stanford-cs336-lm-from-scratch-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does training against a real mechanical check beat training against a learned judge?
- **When This Answer Flips:** If the mechanical check only tests easy cases or does not exist for an open-ended task, shortcuts still slip through.
- **What Actually Changes:** Post-training replaces learned human-preference scoring models with deterministic outcome checkers (unit tests, exact symbolic verifiers) wherever answers are mechanically verifiable.
- **Why the Mechanism Works:** Exact outcome checks cannot be fooled by polite formatting or verbose flattery, focusing reinforcement updates on genuine error checking and self-correction.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** Learned preference proxies carry out-of-distribution blind spots that aggressive policy optimization exploits until true quality collapses.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford CS336 (Spring 2026) and CS329H (Autumn 2026) formalize why learned reward models collapse under unconstrained KL drift (Goodhart overoptimization). In contrast, deterministic outcome verifiers eliminate style-hacking inside checkable domains.
  - *Industrial Lab:* Frontier reasoning labs shifted post-training compute from pure preference RLHF toward Reinforcement Learning from Verifiable Rewards (RLVR) on math, code execution, and formal proofs.
  - *Industry:* Enterprise teams deploying RLVR hit a wall on open-ended customer support and design tasks where no deterministic unit test exists. In addition, discover that weak test suites still get reward-hacked.
  - *Gap Diagnosis:* Labs celebrate RLVR reasoning gains on closed math/code suites, while CS329H shows that any partial proxy. Even an incomplete unit-test suite—still suffers Goodhart drift once optimization pressure exceeds verifier coverage.
- **Disproof Test:** If an automated test suite covers only trivial happy paths, policies hack the verifier by hardcoding expected outputs instead of solving general inputs.
- **SHA-256 Source Pin:** `c5d39befa29a7acfac821d93d3c59448255850477bdabb39d9c0b045c0879ddc` (`stanford-cs336-lm-from-scratch-concepts-research` -> `analysis/why-ladder/rlvr-verifiable-rewards.json`)

<!-- Speaker Notes: Direct system explanation for RLVR Verifiable Checkers vs. Learned Reward Overoptimization: A learned judge has blind spots where polished fluff earns high scores even when the answer is wrong. Pushing too hard against that judge causes drift away from real quality. Switching to a real mechanical check closes the fluff shortcut and rewards steps that truly work. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: c5d39befa29a7acf... (claims_allowed: false). -->

---

# Subtopic 2/4: Pluralistic Social Choice & Non-Transitive Human Preferences
**Maturity:** `emerging` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `stanford-cs329h-human-preferences-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does blending feedback from different user groups into one single score often leave every group unhappy?
- **When This Answer Flips:** If everyone agrees on one shared axis—such as faster speed or fewer bugs—no voting loop happens and one shared ranking works cleanly.
- **What Actually Changes:** Alignment design replaces one-size-fits-all scalar preference averaging with steerable, pluralistic, or explicitly policy-scoped preference models.
- **Why the Mechanism Works:** Separating genuinely conflicting user preferences avoids collapsing distinct valid styles into a bland averaged compromise that loses pairwise votes to specialized alternatives.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** Even perfectly rational voters produce cyclic majority loops (A > B > C > A). This proves no single scalar ranking can faithfully represent diverse groups.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford CS329H (Autumn 2026) and MIT 14.12 Game Theory prove. That aggregating conflicting voter rankings into one scalar utility runs directly into Condorcet majority cycles and Arrow's impossibility limits.
  - *Industrial Lab:* Alignment labs are moving beyond single scalar Bradley-Terry reward models toward steerable system prompts, constitutional multi-objective specs, and preference-conditioned policies.
  - *Industry:* Global enterprise deployments hit friction when one default assistant tone satisfies neither terse developers, cautious legal teams, nor exploratory students.
  - *Gap Diagnosis:* Most post-training pipelines still assume human comparisons are noisy samples of one universal scalar utility. Ignoring social-choice cycles that make a single averaged model unsatisfying to every subgroup.
- **Disproof Test:** When all users share single-peaked preferences along one shared axis (like lower latency), a unique Condorcet winner exists and scalar ranking works cleanly.
- **SHA-256 Source Pin:** `94fa69ebdf25a58ce0133599e8fad220c76bead4d450cc241dc41a4b44dec944` (`stanford-cs329h-human-preferences-concepts-research` -> `analysis/why-ladder/social-choice-condorcet-cycles.json`)

<!-- Speaker Notes: Direct system explanation for Pluralistic Social Choice & Non-Transitive Human Preferences: Even when every single person has clear consistent tastes, a group majority vote over three choices can trap itself in a loop. Forcing one single score to blend conflicting tastes creates a mushy middle nobody loves. Letting the system adapt to explicit user rules avoids that trap. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: 94fa69ebdf25a58c... (claims_allowed: false). -->

---

# Subtopic 3/4: Superposition, Sparse Autoencoders & Causal Activation Patching
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `ai-safety-mechanistic-interp-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can auditors tell whether a pattern spotted inside a model actually drives its decision?
- **When This Answer Flips:** If a hidden backup path computes the exact same answer in parallel, swapping only one path hides its role until both paths are tested together.
- **What Actually Changes:** Mechanistic auditing combines overcomplete sparse feature unmixing (SAEs) with counterfactual activation patching instead of inspecting raw neurons or observational probes alone.
- **Why the Mechanism Works:** Unmixing sparse near-orthogonal directions surfaces hidden concepts, while swapping internal states between clean and corrupted runs proves which features actually drive the output.
- **Fundamental Limit (`information` — Information Limit):** Observational probes routinely score 95%+ on passive bystander features that have zero causal effect on model decisions.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Harvard CS 2881 (Fall 2026) and Stanford CS221M establish why single-neuron inspection fails under sparse superposition and why observational linear probes must be validated by counterfactual activation patching.
  - *Industrial Lab:* Interpretability teams scale overcomplete Sparse Autoencoders (SAEs) and transcoders across frontier models to unmix polysemantic activations and steer refusal, deception, and domain features.
  - *Industry:* Applied safety teams still struggle to deploy SAE monitors in production because reconstruction residuals drop subtle signals and causal circuit tracing remains expensive at serving scale.
  - *Gap Diagnosis:* Labs showcase dramatic human-readable SAE feature dashboards, while causal patching theory warns that high probe correlation proves presence rather than causal use. And backup circuits can hide true drivers.
- **Disproof Test:** If ablating a top SAE feature leaves model output unchanged while a backup circuit compensates, the isolated feature is neither necessary nor sufficient on its own.
- **SHA-256 Source Pin:** `0bebfa68c7ba036ae2dd29e0987651b5322ef051a9eb1c004cc3bf4b0865de59` (`ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/causal-activation-patching.json`)

<!-- Speaker Notes: Direct system explanation for Superposition, Sparse Autoencoders & Causal Activation Patching: Because many rare ideas share the same internal wires, looking at one wire alone looks messy. Unmixing those wires into clean signals still only shows what is present, not what controls the answer. Swapping one signal between two contrasting runs and watching whether the answer flips separates a real driver from a passive bystander. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 0bebfa68c7ba036a... (claims_allowed: false). -->

---

# Subtopic 4/4: Defense-in-Depth Capability Locks & Adversarial Elicitation Evals
**Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `ai-safety-mechanistic-interp-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why must safe AI products rely on hard software locks outside the model instead of polite prompt rules alone?
- **When This Answer Flips:** If every guard layer shares the exact same model blind spot and no hard tool lock exists, one trick slips through everything.
- **What Actually Changes:** Safety architecture layers independent deterministic permission locks and private elicitation stress tests outside probabilistic model refusal.
- **Why the Mechanism Works:** Even when an adaptive prompt fools the language model, deterministic least-privilege tool boundaries still physically block unauthorized actions.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Instructions and untrusted external data share one token stream, so soft text guards always retain a non-zero bypass surface.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Harvard CS 2881 (Fall 2026) shows that single-stream instruction/data mixing makes prompt injection structurally impossible to solve by refusal fine-tuning alone, requiring deterministic capability boundaries and elicitation evals.
  - *Industrial Lab:* Safety labs pair refusal training with independent input/output classifiers, private held-out risk suites, and fine-tuned/tool-assisted capability elicitation before weight release.
  - *Industry:* Enterprises connecting agents to email, Slack, and billing APIs keep suffering indirect prompt-injection leaks whenever they rely on system prompts instead of least-privilege sandboxes.
  - *Gap Diagnosis:* Teams treat zero-shot public refusal benchmarks as safety certificates. Ignoring both benchmark contamination and the fact that an adaptive attacker or light fine-tuning bypasses soft text guards unless hard execution locks sit outside the model.
- **Disproof Test:** If all safety layers rely on the exact same base model without deterministic tool boundaries, one shared adversarial string bypasses every layer together.
- **SHA-256 Source Pin:** `b2f259918b01633e02bc49e4df6abc3a7901a1c1774df3120be5df1a8a95fdb1` (`ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json`)

<!-- Speaker Notes: Direct system explanation for Defense-in-Depth Capability Locks & Adversarial Elicitation Evals: An assistant reads your orders and untrusted outside text in the exact same stream, so clever wording can trick any single verbal guard. Adding a hard software lock on real tools—outside the model's text—stops bad actions even if the model is fooled. Private stress tests verify those locks before launch. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: b2f259918b01633e... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 4 subtopics in `preference_alignment_interpretability_and_safety` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `stanford-cs336-lm-from-scratch-concepts-research` -> `analysis/why-ladder/rlvr-verifiable-rewards.json` (`c5d39befa29a7acf...`)
  - `stanford-cs329h-human-preferences-concepts-research` -> `analysis/why-ladder/social-choice-condorcet-cycles.json` (`94fa69ebdf25a58c...`)
  - `ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/causal-activation-patching.json` (`0bebfa68c7ba036a...`)
  - `ai-safety-mechanistic-interp-concepts-research` -> `analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json` (`b2f259918b01633e...`)
- **Companion Whitepaper:** `docs/whitepapers/preference_alignment_interpretability_and_safety.md`

<!-- Speaker Notes: Close the Preference Aggregation, Interpretability & Technical AI Safety deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
