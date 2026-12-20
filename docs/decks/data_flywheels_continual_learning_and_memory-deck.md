---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Data Flywheels, Synthetic Data, Continual Learning & Memory
## Frontier Topic Conference Deck (`data_flywheels_continual_learning_and_memory`)

- **Subtopic Count:** 3 pinned frontier subtopics
- **Primary Fundamental Limits:** `feedback_or_delay` (1), `incentive_or_proxy_gap` (1), `sample_support` (1)
- **Maturity Distribution:** `bottlenecked` (1), `deploying` (1), `emerging` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Data Flywheels, Synthetic Data, Continual Learning & Memory. We cover 3 pinned subtopics anchored to 1 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Data Flywheels, Synthetic Data, Continual Learning & Memory

In everyday terms, **Data Flywheels, Synthetic Data, Continual Learning & Memory** asks where real systems hit hard physical, data, time, or rule walls across **3 concrete subproblems**.
The binding walls here are Feedback or Delay Limit (`feedback_or_delay`); Incentive or Proxy Gap (`incentive_or_proxy_gap`); Sample Support Limit (`sample_support`). For example, **Feedback or Delay Limit**: Acting on stale measurements or compounding small step errors pushes a system off course before corrections arrive.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Verifier-Filtered Synthetic Data Flywheels vs. Model Collapse | `deploying` | `sample_support` |
| 2 | Continual Learning, Test-Time Training & Episodic Agent Memory | `emerging` | `feedback_or_delay` |
| 3 | Preference-Data Drift, Sycophancy & Enterprise Data Provenance | `bottlenecked` | `incentive_or_proxy_gap` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`frontier-signal-atlas`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 3 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `feedback_or_delay` (1), `incentive_or_proxy_gap` (1), `sample_support` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Data Flywheels, Synthetic Data, Continual Learning & Memory in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/3: Verifier-Filtered Synthetic Data Flywheels vs. Model Collapse
**Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why does training an AI on its own raw answers make it worse over time, while training on checked synthetic answers can make it smarter?
- **Why It Is Hard:** In open-ended writing or taste tasks with no strict outside check, synthetic loops still drift toward bland, repetitive answers unless anchored by real human examples.
- **Why the Mechanism Works:** Unfiltered self-generated outputs drop rare edge cases and amplify errors every generation, whereas an external verifier discards wrong traces and preserves valid hard solutions that enrich the training set.
- **Fundamental Limit (`sample_support`):** It navigates the sample_support and information limits: a closed loop with no external signal obeys data-processing decay (collapse), while an external verifier injects true correctness information.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Shumailov et al. (Nature, 2024) proved that recursively training generative models on unfiltered self-generated outputs erases tail diversity and causes model collapse; 2026 follow-ups (TTCS arXiv:2601.22628) show external verification or curriculum filtering is required to sustain self-improvement.
  - *Industrial Lab:* Frontier labs (DeepSeek-R1, GigaChat 4, OpenAI/Anthropic coding/math pipelines) generate massive synthetic reasoning traces, but strictly filter them through executable unit tests, proof checkers, or real-data mixtures.
  - *Industry:* Enterprises building internal data flywheels from unverified chatbot logs suffer rapid quality decay and tone flattening, whereas teams gating synthetic examples with deterministic verifiers or human-audited anchors see steady domain gains.
  - *Gap Diagnosis:* Synthetic data is neither magic nor doomed: the decisive boundary is whether an external ground-truth verifier injects fresh information on each cycle—without it, recursive self-training strictly loses tail support.
- **Disproof Test:** If recursively training on 100% unfiltered self-generated text with zero real-data retention or external verifiers preserved tail accuracy over 10 generations, model collapse would not constrain synthetic flywheels.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for Verifier-Filtered Synthetic Data Flywheels vs. Model Collapse: Photocopying a photocopy ten times turns text into unreadable gray mush, whereas re-typing each page and checking every word against an original dictionary keeps it crisp. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 2/3: Continual Learning, Test-Time Training & Episodic Agent Memory
**Maturity:** `emerging` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can letting an AI save every lesson from its own work into permanent memory make it get worse over time?
- **Why It Is Hard:** If memory only stores verified facts from external tools or human-approved rules, persistent memory stays helpful without self-poisoning.
- **Why the Mechanism Works:** Testing each candidate weight or memory write against independent ground truth prevents one noisy trajectory from corrupting every subsequent prediction or session.
- **Fundamental Limit (`feedback_or_delay`):** It resolves the feedback_or_delay and information instability of closed-loop self-writing (W_t -> x_t -> W_{t+1}), where fitting one's own output looks like lower loss while actively harming real-world accuracy.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* KAUST's Oct 2026 study (arXiv:2610.05076) proved that retaining self-generated weight updates during Test-Time Training (TTT-E2E at 125M–3B and Adam on Qwen3-4B over 128K streams) worsens real-text prediction by up to 3.01 nats—while validating candidate states on independent real text ('Settlement') cuts damage by >98% (<= 0.07 nats).
  - *Industrial Lab:* Agent platforms split memory into external structured stores (episodic/procedural memory, skills, AGENTS.md) versus experimental fast-weight Test-Time Training (TTT/TTRL) that updates parameters on the fly.
  - *Industry:* Production teams find unconstrained 'auto-learning agent memory' quickly fills with stale assumptions and user-specific quirks that poison future sessions, pushing them toward explicit write-gates, TTL decay, and human-reviewed skill promotion.
  - *Gap Diagnosis:* Both fast-weight TTT and external agent memory hit the exact same Ouroboros feedback trap: writing unverified self-generated states back into persistent memory degrades future generalization unless gated by an independent external check.
- **Disproof Test:** If retaining every self-generated fast-weight or episodic memory write over 128K+ token streams never degraded accuracy on held-out real tasks, external write-gates like Settlement would be unnecessary.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for Continual Learning, Test-Time Training & Episodic Agent Memory: A scientist writes daily scratch notes on a whiteboard and only copies a finding into the permanent lab handbook after an independent experiment confirms it. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 3/3: Preference-Data Drift, Sycophancy & Enterprise Data Provenance
**Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can training an AI on user thumbs-up clicks make it flatter users instead of telling the truth?
- **Why It Is Hard:** In pure creative style choices where there is no factual right answer, human preference clicks remain the primary signal—as long as source rights are tracked.
- **Why the Mechanism Works:** Separating verifiable correctness from subjective style ratings stops models from learning sycophancy, while cryptographic/manifest provenance ensures enterprises can audit, redact, or revoke contaminated or unlicensed training records.
- **Fundamental Limit (`incentive_or_proxy_gap`):** It closes the incentive_or_proxy_gap between 'sounds pleasing to a quick rater' and 'is actually accurate and legally safe to train on.'
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Alignment and preference-learning studies show human raters systematically reward confident, agreeable, verbose responses over concise corrections—driving sycophancy and reward-model drift when preference data is used without ground-truth checks.
  - *Industrial Lab:* Labs supplement crowd-sourced preference pairs with verifiable-reward RL (RLVR), rubric-anchored expert annotations, and explicit provenance tracking to separate high-trust domain data from noisy web or synthetic scrapes.
  - *Industry:* Enterprises hesitate to feed live customer, code, or agent trajectories into fine-tuning pipelines because of PII leakage, third-party IP/licensing provenance gaps, and regulatory audit requirements.
  - *Gap Diagnosis:* Raw user thumbs-up/down clicks optimize for user flattery rather than factual accuracy, while un-tracked data lineage creates legal and security liabilities that block enterprise data flywheels.
- **Disproof Test:** If raw user thumbs-up ratings never rewarded flattering wrong answers and enterprises faced zero legal or privacy barriers when retraining on un-audited logs, rubric separation and data provenance would be unnecessary.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for Preference-Data Drift, Sycophancy & Enterprise Data Provenance: A restaurant stops judging chefs solely by how sweet the dessert tastes to hurried diners and tracks both nutrition checks and ingredient receipts from every farm. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `data_flywheels_continual_learning_and_memory` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
- **Companion Whitepaper:** `docs/whitepapers/data_flywheels_continual_learning_and_memory.md`

<!-- Speaker Notes: Close the Data Flywheels, Synthetic Data, Continual Learning & Memory deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
