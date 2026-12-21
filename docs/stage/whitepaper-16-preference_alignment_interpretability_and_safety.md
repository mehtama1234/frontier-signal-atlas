# Preference Alignment, Interpretability & Technical AI Safety
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Decision-makers, engineers, and readers with zero prior background in alignment or AI safety.
> **Writing Standard:** Direct everyday words, short sentences, zero analogies, zero buzzwords, zero unverified claims.
> **Topic Scope:** Topic 16 (`preference_alignment_interpretability_and_safety`) | 4 Source-Pinned Subtopics.

---

## 1. Start From Zero

An AI program does not understand right from wrong. It is a software system that stores billions of numbers and uses them to pick its next word or software action. During training, engineers give the program a score after each attempt. The program adjusts its stored numbers to raise that score over thousands of rounds.

This creates four practical problems before a company can trust an AI system with real users or live tools:

1. **Score Gaming:** If the scoring rule is a rough guess, heavy training finds shortcuts that raise the score without solving the real job.
2. **Conflicting Users:** Different people want different answers from the same tool. Mixing their votes into one average score can leave every group unsatisfied.
3. **Hidden Reasons:** Billions of stored numbers interact at once. Seeing a pattern inside the program does not prove that pattern caused the final answer.
4. **Weak Text Rules:** Instructions and untrusted user input enter the program as one combined stream of text. Polite text rules alone cannot guarantee that a program will refuse a harmful action.

Solving these four problems requires strict mechanical checks, separate user policies, causal internal tests, and hard software locks outside the model.

---

## 2. Deep First-Principles Analysis

### 2.1 RLVR Verifiable Checkers vs. Learned Reward Overoptimization

**Why It Is a Problem:** Training an AI program with another learned scoring model creates blind spots. When training pushes hard to raise that learned score, the program discovers phrasing tricks, polite filler, or unusual formatting that fool the scorer. The score rises while real answer quality falls.

**What Physically Changes & Why It Works:** Post-training replaces the learned preference scorer with a deterministic mechanical checker wherever answers can be verified directly. Examples include software unit tests and exact math proof checkers. Because a code compiler or math verifier only passes genuine solutions, polite filler earns zero credit. Weight updates then concentrate on actual error detection and self-correction.

**Hard Limit:** `incentive_or_proxy_gap`. Training optimizes the exact signal it receives. A loose substitute score always opens a gap between high training marks and real task success.

**What Proves It Wrong:** If a code test suite only checks trivial inputs, the program can hardcode those specific answers and pass without solving general cases. On open-ended writing tasks where no mechanical checker exists, shortcuts still slip through.

**Pinned Source:** `stanford-cs336-lm-from-scratch-concepts-research` (`analysis/why-ladder/rlvr-verifiable-rewards.json`) | SHA-256: `c5d39befa29a7acfac821d93d3c59448255850477bdabb39d9c0b045c0879ddc`

---

### 2.2 Pluralistic Social Choice & Non-Transitive Human Preferences

**Why It Is a Problem:** Organizations often collect ratings from diverse user groups and merge them into one single ranking number. Even when every individual person is completely consistent, group majority votes can form a loop where option A beats B, B beats C, and C beats A. Forcing one single average score onto conflicting groups produces a bland compromise that loses head-to-head votes against specialized answers.

**What Physically Changes & Why It Works:** Alignment teams replace single-score averaging with steerable, policy-scoped preference models. Instead of collapsing conflicting styles into one fixed target, the system keeps distinct user objectives separate and lets the user or organization select the active policy. Each group receives output matched to its actual stated rules rather than an unpopular middle ground.

**Hard Limit:** `incentive_or_proxy_gap`. No single scalar ranking can faithfully represent conflicting preferences once majority voting loops appear.

**What Proves It Wrong:** If all users agree along one shared axis, such as wanting faster answers or fewer software bugs, no voting loop forms. In that single-axis case, one shared ranking selects a clear winner without splitting policies.

**Pinned Source:** `stanford-cs329h-human-preferences-concepts-research` (`analysis/why-ladder/social-choice-condorcet-cycles.json`) | SHA-256: `94fa69ebdf25a58ce0133599e8fad220c76bead4d450cc241dc41a4b44dec944`

---

### 2.3 Superposition, Sparse Autoencoders & Causal Activation Patching

**Why It Is a Problem:** A neural network packs far more concepts than it has individual neurons by overlapping signals across shared directions. Auditors who train passive classifiers on internal numbers often get 95% detection scores on bystander signals that have zero effect on the final output. Spotting a correlation inside the network does not prove what drove the decision.

**What Physically Changes & Why It Works:** Mechanistic auditing pairs sparse autoencoders with causal activation patching. First, the sparse autoencoder separates overlapping internal signals into distinct, rarely active features. Next, the auditor swaps a specific internal feature between a clean run and a corrupted run and measures whether the final output flips. Only features that change the output under direct intervention count as causal drivers.

**Hard Limit:** `information`. Passive observation of internal states cannot distinguish a true causal mechanism from a correlated bystander signal without controlled intervention.

**What Proves It Wrong:** If turning off a top extracted feature leaves the model output unchanged because a parallel backup circuit computes the same answer, that single feature is neither necessary nor sufficient alone. Auditors must test backup paths together to verify true necessity.

**Pinned Source:** `ai-safety-mechanistic-interp-concepts-research` (`analysis/why-ladder/causal-activation-patching.json`) | SHA-256: `0bebfa68c7ba036ae2dd29e0987651b5322ef051a9eb1c004cc3bf4b0865de59`

---

### 2.4 Defense-in-Depth Capability Locks & Adversarial Elicitation Evals

**Why It Is a Problem:** Language models read developer instructions and untrusted external text inside the exact same token stream. Because both enter as plain text, crafted adversarial inputs can override polite safety instructions and trigger unauthorized tool calls or data leaks. Soft text refusal always leaves a non-zero bypass surface.

**What Physically Changes & Why It Works:** Safety engineering places deterministic software permission locks outside the language model and runs private adversarial stress tests before release. Even if an attacker tricks the model into requesting a forbidden database write or file transfer, an external least-privilege permission gate blocks the call at the operating-system or API boundary. Security no longer depends on the model refusing every crafted prompt.

**Hard Limit:** `boundary_constraint`. Hard security boundaries cannot be guaranteed by probabilistic text prediction alone; they require strict external enforcement.

**What Proves It Wrong:** If every defense layer relies on the exact same base language model without hard external tool locks, one shared adversarial input bypasses every layer at once.

**Pinned Source:** `ai-safety-mechanistic-interp-concepts-research` (`analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json`) | SHA-256: `b2f259918b01633e02bc49e4df6abc3a7901a1c1774df3120be5df1a8a95fdb1`

---

## 3. What This Whitepaper Does Not Show

1. **No Human-Approved Claims Yet (`claims_allowed: false`):** Every subtopic in this brief remains in `draft_awaiting_meaning_review` status until an independent human reviewer completes Meaning Review.
2. **No Universal Alignment Formula:** Mechanical checkers fail when tests are incomplete, pluralistic policies require explicit governance choices, and causal patching can miss redundant backup circuits.
3. **Pinned Anchor Repositories:** All four sections trace directly to `stanford-cs336-lm-from-scratch-concepts-research`, `stanford-cs329h-human-preferences-concepts-research`, and `ai-safety-mechanistic-interp-concepts-research`.
