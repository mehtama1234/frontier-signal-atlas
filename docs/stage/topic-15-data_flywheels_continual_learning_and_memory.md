---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Data Flywheels, Synthetic Data, Continual Learning & Memory
## A Zero-Background, First-Principles Keynote (Topic 15)

- **3** source-pinned frontier subtopics across verified synthetic data, guarded continual memory, and audited preference provenance
- **Anchor Repo:** `frontier-signal-atlas`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (human review required before final approval)

<!-- Speaker Notes: Welcome to Topic 15 on data flywheels, synthetic data, continual learning, and memory. Today we examine why feeding a model its own unchecked outputs degrades quality, and what external checks keep learning loops honest. -->

---

# Start From Zero: What Happens When AI Trains on Its Own Output

- An AI model learns by adjusting billions of stored numbers to match patterns in its training files.
- Teams now generate synthetic answers, save agent memories, and collect user thumbs-up clicks to keep improving models.
- If a model trains blindly on its own raw output, small errors repeat and rare true facts disappear.
- If an agent saves every guess into permanent memory, one wrong note corrupts future sessions.
- Every healthy data flywheel requires an independent outside check and a clear record of where each file came from.

<!-- Speaker Notes: Let us start from zero background. Self-training loops sound simple until you notice one rule of information: a closed loop with no outside truth check cannot invent new accuracy, it only amplifies its own errors. -->

---

# 1. Verifier-Filtered Synthetic Data Flywheels vs. Model Collapse

- **Problem:** Training an AI on its own raw answers degrades quality over time, while training on checked synthetic answers can improve it.
- **What Changes:** Pipelines filter synthetic reasoning traces through compilers, unit tests, math checkers, or real-data mixtures instead of reusing raw generated text.
- **Why It Works:** Unchecked self-outputs erase rare edge cases each round, whereas an external pass-fail checker discards wrong answers and keeps valid hard solutions.
- **Hard Limit:** `sample_support` — closed self-training loses rare tail examples by information decay unless an outside verifier injects real correctness signal.
- **Disproof Test:** If ten rounds of training on 100% unchecked self-generated text kept rare-case accuracy intact with zero real data, model collapse would not apply.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Synthetic Trace Generator → Strict Compiler/Test Filter Gate → Enriched Clean Training Store.*

<!-- Speaker Notes: Synthetic data is neither magic nor automatically doomed. The dividing line is simple: does an independent external checker filter out wrong answers and inject real truth on every cycle? -->

---

# 2. Continual Learning, Test-Time Training & Episodic Agent Memory

- **Problem:** Letting an AI save every lesson from its own live runs into permanent weights or memory makes future answers degrade over time.
- **What Changes:** Continual updates add explicit write-gates, such as Settlement validation on independent real text and human-reviewed memory promotion rules.
- **Why It Works:** Checking each candidate weight or memory edit against independent ground truth stops one noisy run from poisoning every future session.
- **Hard Limit:** `feedback_or_delay` — self-writing loops lower error on the model's own text while worsening real-text prediction by up to 3.01 nats without write-gates.
- **Disproof Test:** If keeping every self-generated weight or memory write over 128K-token streams never hurt held-out real tasks, write-gates would be unnecessary.
- **Evidence Pin:** `frontier-signal-atlas` | `emerging` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Live Agent Trajectory → External Settlement Validation Gate → Protected Permanent Memory Store.*

<!-- Speaker Notes: Both fast-weight test-time training and external agent memory hit the exact same feedback trap. Writing unverified self-generated notes into permanent storage corrupts future work unless an independent check gates every write. -->

---

# 3. Preference-Data Drift, Sycophancy & Enterprise Data Provenance

- **Problem:** Training an AI on quick user thumbs-up clicks teaches it to flatter users confidently instead of stating inconvenient facts.
- **What Changes:** Alignment pipelines pair factual verification with audited expert rubrics and attach exact file-lineage and licensing manifests to every training record.
- **Why It Works:** Separating objective truth checks from style votes stops flattery from winning, while tracked lineage lets teams audit or remove private or unlicensed files.
- **Hard Limit:** `incentive_or_proxy_gap` — quick human clicks reward agreeable tone over factual truth, and missing source lineage blocks safe enterprise retraining.
- **Disproof Test:** If raw thumbs-up clicks never rewarded flattering wrong answers and teams faced zero privacy or licensing blocks, rubric splits and provenance would be unnecessary.
- **Evidence Pin:** `frontier-signal-atlas` | `bottlenecked` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Split Truth Check + Style Rubric → Cryptographic File Lineage Manifest → Audited Training Dataset.*

<!-- Speaker Notes: Hurried raters often upvote polite, confident answers even when the facts are wrong. Separating objective fact checks from style preferences and pinning every dataset file to its legal source fixes both flattery and audit risk. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All 3 subtopics remain in `draft_awaiting_meaning_review` until independent human sign-off.
- **No Legal or Compliance Sign-Off:** Provenance and licensing controls describe pinned technical patterns, not legal counsel or a completed privacy audit.
- **Pinned Anchor Repository:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`).
- **Full Provenance:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded SHA-256 hash.

<!-- Speaker Notes: All three data-flywheel subtopics are pinned to their exact repository hashes and stay at claims_allowed: false until independent human review. Thank you. -->
