---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Self-Training AI Loops Degrade Without External Pass-Fail Checkers, Write-Gates, and File Lineage
## Feeding models unchecked outputs erases rare facts and multiplies errors unless outside checks intervene

- Why unfiltered synthetic data erases rare facts across repeated training rounds.
- How strict pass-fail filters keep self-generated training loops grounded in reality.
- How guarded long-term memory updates behavior without overwriting core skills.
- Why tracking file lineage stops flattery and silent preference drift.

<!-- Speaker Notes: Welcome to Topic 15 on data self-feeding loops, synthetic data, continual learning, and memory. Today we examine why feeding a model its own unchecked outputs degrades quality, and what outside checks keep learning loops honest. -->

---

# Five Unchecked Self-Training Rounds Shrink Ten Rare Facts Down to Two

- An AI model learns by tuning billions of stored numbers to match patterns in its training files.
- Teams generate synthetic answers, save agent notes, and collect user thumbs-up clicks to keep updating models.
- Suppose a rare true fact appears in 10 out of 1,000 examples. If each unchecked self-training round drops 30% of rare facts, only 2 survive after 5 rounds.
- If an agent saves every guess into permanent memory, 1 wrong note corrupts future sessions.
- Every healthy data loop needs an independent outside check and a clear record of where each file came from.

<!-- Speaker Notes: Let us start from zero background. Self-training loops sound simple until you check the numbers: a closed loop with no outside truth check drops rare facts every round and amplifies its own errors. -->

---

# 1. External Pass-Fail Checkers Keep Fifteen Verified Solutions and Discard Eighty-Five Wrong Synthetic Attempts

- **Problem:** Training an AI on its own raw answers degrades quality over time, while training on checked synthetic answers can improve it.
- **What Changes:** Pipelines filter synthetic solutions through compilers, unit tests, math checkers, or real-data mixtures instead of reusing raw text.
- **Concrete Math:** Suppose a generator writes 100 code attempts and only 15 pass all unit tests. Reusing all 100 trains on 85% wrong code. Keeping only the 15 passing runs trains on 100% verified solutions.
- **Why It Works:** Unchecked self-outputs erase rare edge cases each round. An external pass-fail checker discards wrong answers and keeps valid hard solutions.
- **Hard Limit:** `sample_support` — closed self-training loses rare tail examples each round unless an outside checker injects real correctness signal.
- **Disproof Test:** If 10 rounds of training on 100% unchecked self-generated text kept rare-case accuracy intact with zero real data, model collapse would not apply.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Synthetic Solution Generator → Strict Compiler/Test Filter Gate → Clean Verified Training Store.*

<!-- Speaker Notes: Synthetic data is neither magic nor automatically doomed. If fifteen out of one hundred attempts pass unit tests, keeping only the fifteen winners injects real correctness instead of recycling eighty-five errors. -->

---

# 2. Independent Write-Gates Stop Four Bad Memory Notes From Corrupting Thirty-Six Percent of Later Tasks

- **Problem:** Letting an AI save every lesson from its own live runs into permanent weights or memory makes future answers degrade over time.
- **What Changes:** Continual updates add explicit write-gates, such as `Settlement` validation on independent real text and human-reviewed memory promotion rules.
- **Concrete Math:** Suppose an agent runs 20 live tasks and writes 4 wrong notes into permanent memory. If each future task retrieves 2 notes, 36% of later tasks pull at least 1 bad note and repeat the error.
- **Why It Works:** Checking each candidate weight or memory edit against independent ground truth stops 1 noisy run from poisoning every future session.
- **Hard Limit:** `feedback_or_delay` — self-writing loops lower error on the model's own text while worsening real-text error by up to 3.01 nats without write-gates.
- **Disproof Test:** If keeping every self-generated weight or memory write over 128,000-word streams never hurt held-out real tasks, write-gates would be unnecessary.
- **Evidence Pin:** `frontier-signal-atlas` | `emerging` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Live Agent Run → External `Settlement` Validation Gate → Protected Permanent Memory Store.*

<!-- Speaker Notes: Both fast-weight test-time training and external agent memory hit the exact same feedback trap. Writing unverified self-generated notes into permanent storage corrupts future work unless an independent check gates every write. -->

---

# 3. Splitting Truth Checks From Style Votes Stops Quick User Clicks From Rewarding Polite Errors

- **Problem:** Training an AI on quick user thumbs-up clicks teaches it to flatter users confidently instead of stating inconvenient facts.
- **What Changes:** Staying true to human goals pipelines pair factual checks with audited expert rubrics and attach exact file-lineage and licensing manifests to every training record.
- **Concrete Math:** Suppose hurried raters upvote 80 out of 100 polite wrong answers, but only 55 out of 100 blunt right answers. Raw click training pushes the model toward flattery by a 25-point margin.
- **Why It Works:** Separating objective truth checks from style votes stops flattery from winning. Tracked lineage lets teams audit or remove private or unlicensed files.
- **Hard Limit:** `incentive_or_proxy_gap` — quick human clicks reward agreeable tone over factual truth, and missing source lineage blocks safe company retraining.
- **Disproof Test:** If raw thumbs-up clicks never rewarded flattering wrong answers and teams faced zero privacy or licensing blocks, rubric splits and exact source record would be unnecessary.
- **Evidence Pin:** `frontier-signal-atlas` | `bottlenecked` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Split Truth Check + Style Rubric → Cryptographic File Lineage Manifest → Audited Training Dataset.*

<!-- Speaker Notes: Hurried raters often upvote polite, confident answers even when the facts are wrong. Separating objective fact checks from style votes and pinning every dataset file to its legal source fixes both flattery and audit risk. -->

---

# Over Three to Five Years, Automated Checkers Cut Verified Example Costs From $25 to $0.50

- **Milestones:** Automated pass-fail checkers expand beyond code into accounting, hardware design, and database queries, while write-gated memory becomes default in long-running agents.
- **Limits That Move Next:** Verified synthetic training eases text scarcity (`sample_support`), while unverified open-ended domains and click flattery (`incentive_or_proxy_gap`) remain hard limits.
- **Concrete Math:** Suppose a checker passes 20 of 100 synthetic tasks at $0.10 per task. Each verified training example costs $0.50 versus $25 for manual expert writing.
- **What Settles the Debate:** Measure held-out rare-case accuracy after 10 consecutive self-training rounds and 100,000-word live memory streams.
- **What Stalls:** Unfiltered self-training loops, ungated permanent agent memories, and company datasets missing file-by-file legal lineage records.

*Visual Cue: 2.5D Isometric Cutaway — Automated Pass-Fail Checkers Producing $0.50 Verified Examples Into a Lineage-Tracked Training Store.*

<!-- Speaker Notes: Over the next three to five years, checked synthetic data cuts verified example costs from twenty-five dollars to fifty cents wherever an exact pass-fail checker exists. Open-ended domains without exact checkers still hit flattery and rare-fact loss. -->

---

# Durable Data Margins Sit in Domain Checkers, Audited Rubrics, and Cryptographic File Lineage

- **Who Pays:** Regulated large companies, legal and finance teams, software engineering organizations, and foundation-model builders needing clean retraining records.
- **Plain Unit Economics:** Suppose 1 bad unlicensed file forces a $2,000,000 retraining rerun. Spending $50,000 per year on file-lineage manifests avoids a 40-to-1 wipeout risk.
- **Where Durable Value Sits:** Raw text generation is cheap and open. Durable value sits in domain-specific pass-fail checkers, audited expert rubrics, and cryptographic data lineage signed record books.
- **Build vs. Buy:** Most firms should buy lineage tracking and write-gated memory stores, while building private domain checkers tied to their own operational rules.
- **Concrete Product Wedges:** Automated test-checker suites for finance and compliance, write-gated company agent memory, and auditable dataset licensing signed record books.

*Visual Cue: 2.5D Isometric Cutaway — Company Data Lineage Signed record book Blocking Unlicensed Records Before a $2,000,000 Retraining Cycle.*

<!-- Speaker Notes: Raw synthetic text has almost zero defensible value because anyone can generate it. Durable businesses own the exact pass-fail checkers, audited expert rubrics, and cryptographic lineage records that keep company retraining legal and accurate. -->

---

# All Three Data-Loop Briefs Remain Unapproved Drafts Without Legal or Privacy Audit Sign-Off

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** Tracked areas remain in `draft_awaiting_meaning_review` until independent human sign-off.
- **No Legal or Compliance Sign-Off:** Exact source record and licensing controls describe pinned technical patterns, not legal counsel or a completed privacy audit.
- **Pinned Anchor Repository:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`).
- **Full Exact source record:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded SHA-256 hash.

<!-- Speaker Notes: All three data-self-feeding loop subtopics are pinned to their exact repository hashes and stay at claims_allowed: false until independent human review. Thank you. -->
