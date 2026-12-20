---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Frontier Signal Atlas
## A Plain-Language, First-Principles Map of Frontier AI

- **44** Course & Research Repositories | **582** Why-Ladder MML Briefs (**582/582** zero cliches)
- **378** Deterministic Zero-GPU Labs | **20** Frontier Topics | **95** Subtopics
- **Provenance Gate:** `claims_allowed: false` (all drafts pinned by SHA-256, gated on human Meaning Review)

<!-- Speaker Notes: Welcome everyone. This deck maps frontier AI in plain everyday words without marketing hype. Every number on these slides comes from SHA-256-pinned JSON snapshots in Frontier Signal Atlas, and every draft stays at claims_allowed: false until a human reviewer verifies it. -->

---

# Big Picture Map: From First Principles to Production

| Layer | Real Pinned Count | What It Gives You |
| --- | ---: | --- |
| Course Constellation | 44 repos (37 active) | Theorems, physics, control, systems, and game theory |
| Why-Ladder MML Briefs | 582 briefs | 5 causal rungs + plain-language gate (0 cliches) |
| Zero-GPU Verification Labs | 378 labs | Fast CPU checks that test mechanisms directly |
| Frontier Landscape | 20 topics / 95 subtopics | 3-Lens triangulation + disproof tests |
| North-Star Platform Pillars | 5 OS layers (16 papers) | Execution architecture from evidence to physical control |

**Core Idea:** Strip away buzzwords. Name the exact change, the mechanism, the binding limit, and the disproof test.

<!-- Speaker Notes: Start with the big picture. Instead of tracking isolated paper headlines, we anchor 95 frontier subtopics back to 44 university-level course repositories, 582 plain-language Why-Ladder briefs, and 378 deterministic Zero-GPU labs. -->

---

# The 6 Fundamental Limits

Every frontier problem bottoms out in one of six hard limits:

| Limit Key | Plain Name | Frontier Subtopics (95) | Course Packets (582) |
| --- | --- | ---: | ---: |
| `information` | Information Limit | 18 | 145 |
| `boundary_constraint` | Boundary Constraint | 18 | 130 |
| `waiting_or_movement` | Waiting or Movement Limit | 18 | 96 |
| `feedback_or_delay` | Feedback or Delay Limit | 16 | 75 |
| `incentive_or_proxy_gap` | Incentive or Proxy Gap | 16 | 63 |
| `sample_support` | Sample Support Limit | 9 | 73 |

- **Top Frontier Walls:** `information` (18), `boundary_constraint` (18), `waiting_or_movement` (18).
- **Top Course Walls:** `information` (145), `boundary_constraint` (130), `waiting_or_movement` (96).

<!-- Speaker Notes: When someone asks why an AI system stalls, never accept circular words like 'needs more scale' or 'not robust enough.' Push down until you hit one of these six limits. Notice how closely the 95 frontier subtopics mirror the 582 foundational course packets. -->

---

# 3-Lens Reality Check: Hype vs. Physics

Every subtopic separates three voices so hype never mixes with reality:

1. **Academia:** What theorem, negative result, or formal bound sets the ceiling?
2. **Industrial Lab:** What scaling, architecture, or verifier recipe is moving the frontier?
3. **Industry:** Where does it break on latency, cost, drift, or missing checkers?
4. **Gap Diagnosis:** Exact tension between lab demos and first-principles limits.

**Maturity Snapshot (95 Subtopics):** `deploying` (32) | `inflecting` (28) | `emerging` (18) | `bottlenecked` (15) | `maturing` (2).

<!-- Speaker Notes: Triangulation is our antidote to hype. Academia gives hard boundaries, industrial labs show what works under clean lab benchmarks, and industry exposes where proxy gaps and latency walls bite. -->

---

# 5-Whys Walkthrough: Real Pinned Example
## Verifiable-Reward RL for Reasoning Models (`rl-first-principles`)

1. **Problem:** When can a computer teach itself to reason by checking its own work against a strict test, and when does it just learn to fool the test?
2. **What Changed:** Post-training replaces a learned human-preference reward model with an automated verifier on checkable tasks, scoring a group of sampled reasoning traces per prompt relative to their group baseline while constraining drift from a reference policy.
3. **Why It Helps:** Comparing each sampled trace against other tries on the same prompt removes the need to train a separate critic network and directly reinforces reasoning steps that pass an objective check rather than mimicking human style preferences.
4. **Fundamental Limit (`incentive_or_proxy_gap`):** It narrows the incentive_or_proxy_gap on tasks with exact checkers, because the training signal is tied to a rule-based correctness test instead of a noisy surrogate preference model—yet any loophole in the checker reopens the same proxy gap.
5. **Simple Picture:** Imagine a student practicing math with a grading machine that checks the final boxed answer and compares eight practice attempts against each other; the student learns which work habits reach the right box, unless the machine only checks whether the right number appears somewhere on the page.
6. **Disproof Test:** If a model's verifier reward climbs steadily during training while its score on a separate held-out evaluation set with stricter grading rules stalls or drops, then the update signal is exploiting checker quirks rather than building general reasoning.

*Source Pin:* `37589fc96076ba47...` | `claims_allowed: false`

<!-- Speaker Notes: Here is a real worked example pulled directly from frontier-landscape.json. Walk the audience from the everyday puzzle to the mechanism, the proxy-gap limit, the grading-machine picture, and the exact disproof test that catches checker gaming. -->

---

# Five North-Star Platform Pillars (`vision-map.json`)

- **AtlasOS — Evidence-Pinned Research & Claim Governance** (`information`, `incentive_or_proxy_gap`): Turns raw papers, course theorems, and production postmortems into SHA-256-pinned claims that stay gated until independent human Meaning Review, preventing proxy hype and unverified drift.
- **FabricOS — Roofline-Native Serving, KV Fabric & Quorum State** (`waiting_or_movement`, `information`): Co-designs memory-bandwidth-aware serving (disaggregated prefill/decode, shared prefix KV fabric, low-bit quantization, regime-aware routing) with idempotent Raft state so agent fleets scale without stalling or duplicating side effects.
- **AgentOS — Verifier-Caged Software Factories & Bounded Execution** (`boundary_constraint`, `incentive_or_proxy_gap`): Runs autonomous coding and operations agents inside least-privilege tool locks, authority maps, immutable replay cages, and formal property oracles—turning review from manual diff reading into verified invariant discharge.
- **World-Action OS — Compliant Embodied Control & 3D World Simulators** (`feedback_or_delay`, `boundary_constraint`): Combines 4-step straight optimal-transport flow policies, soft impedance compliance, 3D persistent point scaffolds, and uncertainty-gated short MPC horizons so physical robots and driving simulators stay safe under contact jitter and rollout drift.
- **Autonomous Science OS — Symmetry-Guided Discovery & Wet-Lab Funnels** (`sample_support`, `information`): Embeds rotational equivariance, topological invariants, and negative wet-lab failure logging into active discovery funnels so sparse physical furnace and assay budgets yield >2x realized hits.

<!-- Speaker Notes: These five North-Star OS layers organize the 20 frontier topics into a coherent engineering roadmap: AtlasOS for evidence governance, FabricOS for roofline serving, AgentOS for verifier-caged execution, World-Action OS for physical control, and Autonomous Science OS for wet-lab discovery. -->

---

# Hardware-Bounded Execution & Human Gate

- **SHA-256 Source Pinning:** Every whitepaper, deck, and brief pins exact file hashes before summarizing a single line.
- **Zero-GPU Verification Labs (378 labs):** Deterministic CPU scripts verify core mechanics without needing giant GPU clusters.
- **Zero-Cliche Plain-Language Gate:** 582/582 course briefs and 100% of generated conference docs pass a strict zero-cliche check.
- **Human Meaning Review Gate (`claims_allowed: false`):** Automated pipelines draft and test; only human Meaning Review (`Accept / Revise / Reject`) promotes a claim.

<!-- Speaker Notes: Emphasize operational discipline. Automation generates structured drafts and runs deterministic checks, but claims_allowed stays false until a human reviewer audits meaning and evidence boundaries. -->

---

# What This Deck Does Not Show

- **No Human-Approved Claims Yet (`claims_allowed: false`):** All 95 frontier subtopics and 582 course packets remain in `draft_awaiting_meaning_review` status.
- **No Invented Benchmarks or Live Cluster Telemetry:** Every count is read deterministically from pinned JSON files.
- **No Universal Recipe:** Every subtopic carries an explicit `answer_changing_condition` and `disproof_test` where the method flips or fails.
- **Pinned Source Hashes:**
  - `frontier-landscape.json`: `4ae0347063525d98037e067f...`
  - `course-constellation.json`: `fa85d27c33da33fa12be9e10...`
  - `vision-map.json`: `9622a0e0e092addc0e59cbf8...`

<!-- Speaker Notes: Always close the technical narrative by stating what the evidence does NOT prove. This protects decision-makers from mistaking structured research synthesis for audited production guarantees. -->

---

# Conference Export Checklist

- [ ] Run `python3 scripts/build_conference_kit.py --verify` (must exit 0, 0 banned cliches).
- [ ] Run `pytest -q platform/backend/tests/test_conference_kit.py` (must pass 100%).
- [ ] Export PDF / PPTX / HTML with Marp CLI:
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pdf`
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pptx`
- [ ] Or present directly in Reveal.js using standard `---` slide separators and `<!-- Speaker Notes -->`.
- [ ] Confirm `claims_allowed: false` disclosure stays visible on Title and Boundary slides until Meaning Review completes.

<!-- Speaker Notes: Before stepping on stage or distributing handouts, run the deterministic build and verification script, export via Marp or Reveal, and verify that the claims_allowed: false provenance boundary remains intact. -->
