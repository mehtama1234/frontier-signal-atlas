# Harness-vs-Weights Migration & Automated Harness Optimization

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `feedback_or_delay`

## Provenance

- **Trend ID**: `trend:harness-vs-weights-migration`
- **Theme**: `end_to_end_ai_agents_systems_safety_and_trust`
- **Primary Anchor Source**: `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/harness_vs_weights_loop.json` (`sha256: 2e14f2e0819d0d26...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: CMU 11-768 Lectures 1, 3, 4, and 20 frame the harness-vs-weights lifecycle: solve failures in the outer harness first, test whether skills help or hurt (SkillsBench: +16.6pp avg gain, yet hurt on 13/87 tasks), and treat the harness itself as an optimizable codebase searched by proposer agents over fixed weights.
- **Industrial Lab Signal**: Frontier labs steadily absorb yesterday's harness workarounds—tool calling, long-horizon coding loops, context compaction, and error recovery—into newer model weights every 6–12 months, shrinking static scaffold moats.
- **Industry Deployment Signal**: Enterprises spend quarters hand-crafting complex multi-prompt scaffolds and fragile compaction rules that break or become dead weight on the next model drop, while neglecting pinned constraints and prefix-cache economics.
- **Gap Diagnosis**: Industry treats bespoke harness code as a permanent moat; Neubig's first-principles rule warns that harnesses are a fast feedback bridge (solving today's bottleneck in minutes) whose lasting value lies in evaluation data, domain constraints, and automated harness search—not frozen prompt hacks.

## 5-Rung Why-Ladder

1. **What changed**: Engineering teams shifted from hand-maintaining static prompt scaffolds to treating the harness as a thin, measurable outer loop—with stable KV prefixes, pinned-rule compaction, and automated proposer-agent harness optimization—designed to hand off recurring fixes into model training.
2. **Why it helps**: Thin harnesses deliver immediate error recovery in minutes instead of weeks of GPU retraining, while logging structured failure traces that either guide automated harness edits or become training data for the next weight update.
3. **Why that matters** (`feedback_or_delay`): It resolves the feedback_or_delay limit between fast product iteration and slow model post-training without locking teams into brittle scaffolds that degrade when base models improve.
4. **Simple picture**: Putting training wheels and a checklist on a delivery bike today so packages stop spilling, while logging every wobble so the next bike frame fixes the balance permanently.
5. **Disproof test**: If retraining model weights were as cheap and fast as editing harness code, or if hand-written prompt workarounds never became obsolete after base-model upgrades, the harness-first migration rule would not hold.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `loop`, `patch`, `fast`, `habit`, `logs`

**Question & purpose**: When an agent keeps failing, should you patch the outer loop today or wait to retrain the model weights?

**Plain answer**: Patch the outer loop first so you get fast feedback today without waiting weeks for a training run. Keep clean logs of which errors repeat every week. Once a model upgrade or training run turns that patch into a built-in habit, delete the old patch so it stops getting in the way.

**What flips the answer**: If you never re-test and prune old patches when a stronger model arrives, yesterday's guardrails can actually hold the new model back.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Adding a temporary ramp over a broken curb today so carts can roll, then removing the ramp once the city pours a smooth concrete curb.

**What the analogy does not preserve**: A physical ramp is obviously redundant once the curb is fixed, whereas an outdated prompt rule or skill silently displaces a newer model's better default strategy unless measured on an eval suite.

**Transfer puzzle**: A startup built 40 custom prompt rules and a 4-stage retry scaffold for a 2025 model. After upgrading to a 2026 frontier model, task completion barely improves and latency doubles. Why, and what should they do?

- **Strong**: Diagnoses scaffold drag (old workarounds displacing better native model habits and adding turns/word pieces), ablates the harness on their eval suite, strips redundant rules, and keeps only domain-specific constraints and verifiers.
- **Partial**: Suggests simplifying prompts for speed without running controlled ablations to see which harness rules now hurt.
- **Misconception**: Assumes every harness guardrail that helped an older model automatically helps a newer model.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Harness-to-Weights Migration` | Patching in the outer loop first, then absorbing stable fixes into model weights | Explains why harness advantages are a time-bounded window unless backed by proprietary evals and data flywheels. |
| `Automated Harness Optimization` | Using a coding agent to edit the outer loop based on logged traces and scores | CMU 11-768 Lecture 20 pattern optimizing harness code over fixed model weights. |

**Course-Repo Anchors**:
- `cmu-11768-ai-agents-concepts-research` — `analysis/why-ladder/harness_vs_weights_loop.json`: Pins CMU 11-768 Lecture 1 harness-vs-training thesis and Assignment 1 ReAct scaffold.
- `cmu-11768-ai-agents-concepts-research` — `analysis/why-ladder/kv_cache_prefix_and_context_compaction.json`: Pins Lecture 3 Saved Short-Term Memory prefix stability and 6k-word-piece pinned-rule compaction.

**Scope limits**: Grounded in CMU 11-768 Lectures 1, 3, 4, and 20 plus deterministic Labs 1 and 2; the exact half-life of a harness patch varies by domain specificity.
