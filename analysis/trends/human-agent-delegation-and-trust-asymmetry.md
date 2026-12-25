# Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `emerging` · **Fundamental Limit**: `information`

## Provenance

- **Trend ID**: `trend:human-agent-delegation-and-trust-asymmetry`
- **Theme**: `end_to_end_ai_agents_systems_safety_and_trust`
- **Primary Anchor Source**: `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/human_multi_agent_trust_and_delegation.json` (`sha256: 78363a3e0c556231...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: CMU 11-768 Lectures 17–19 and 22 (Zora Wang, Saujas Vaduguru, Valerie Chen, Karthik Narasimhan) pinpoint the central human-agent tension: automation horizons are doubling every ~7 months and 'generation is cheap', making verification, pragmatic ambiguity clarification, and calibrated trust the true bottlenecks.
- **Industrial Lab Signal**: Labs are migrating developers from line-by-line IDE autocomplete to terminal/CLI agents (Claude Code, Codex) and asynchronous Slack/GitHub/Canvas agents (OpenHands) built around diffs, plans, and trace logs rather than manual text editors.
- **Industry Deployment Signal**: Teams adopting autonomous PR agents run headlong into review overload ('slop fatigue'): senior engineers spend more time auditing bloated, under-specified diffs than writing code, eroding trust and stalling merge velocity.
- **Gap Diagnosis**: Tool vendors tune for autonomous generation volume, while human organizations are bounded by verification bandwidth; without upfront ambiguity clarification, minimal scoped diffs, and attached automated proof bundles, faster generation actively slows human teams down.

## 5-Rung Why-Ladder

1. **What changed**: Agent interfaces and collaboration protocols shifted from silent full-autonomy generation inside legacy IDEs to plan-first clarification, minimal scoped diffs, attached verification evidence, and async trace-review surfaces.
2. **Why it helps**: Clarifying ambiguous goals before executing stops twenty-turn wasted runs, while concise diffs paired with automated test proof let human reviewers verify outcomes in seconds instead of reverse-engineering huge edits.
3. **Why that matters** (`information`): It resolves the information bottleneck of generation-verification asymmetry: when producing 1,000 lines of output costs pennies, human attention—not word piece speed—governs safe delegation.
4. **Simple picture**: An architect who confirms your budget with a five-line sketch before drawing a hundred design plans, then attaches the structural inspection stamp to the final plan.
5. **Disproof test**: If human goals were always 100% unambiguous upfront and verifying a 2,000-line AI diff took zero human effort, clarification protocols and evidence-backed review surfaces would add pure friction.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `cheap`, `check`, `ask`, `small`, `trust`

**Question & purpose**: Why can making an AI agent generate code and reports faster actually slow down the team reviewing its work?

**Plain answer**: Generating huge drafts is now cheap, while checking whether they are right still takes scarce human time. If a helper guesses on an unclear request and dumps a giant change, trust collapses. Asking one quick question early, keeping changes small, and attaching test proof makes checking fast.

**What flips the answer**: When a fully automated check can prove correctness with zero human reading, maximum silent autonomy beats stopping to ask.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A junior analyst who checks the exact question in a two-minute chat and sends a one-page summary with source links, versus one who disappears for a day and emails a forty-page unverified deck.

**What the analogy does not preserve**: A human analyst gradually absorbs team norms over months of informal conversations, whereas agents need explicit plan modes, memory, and review rubrics to avoid repeating the same misunderstandings.

**Transfer puzzle**: After enabling background coding agents on GitHub, a team's PR volume triples but weekly merged features drop 20% as senior engineers burn out reviewing 800-line diffs. What workflow changes restore velocity?

- **Strong**: Identifies generation-verification asymmetry, introduces upfront plan/ambiguity approval before large edits, caps diff scope, and requires automated test/evidence bundles attached to every PR before requesting human review.
- **Partial**: Suggests limiting how many PRs the agent can open per day without fixing upfront clarification or automated verification evidence.
- **Misconception**: Assumes higher PR generation volume automatically translates into higher software delivery speed.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Generation-Verification Asymmetry` | Cheap, fast output generation colliding with scarce human checking time | Karthik Narasimhan's Lecture 22 framing ('Generation is cheap') explaining why trust and verification gate delegation. |
| `Post-IDE Async Agent Interface` | Supervising agents through plans, small diffs, and trace logs instead of editing every line by hand | CMU 11-768 Lecture 14–15 & 19 shift from IDEs to CLI, Slack, GitHub, and observability canvases. |

**Course-Repo Anchors**:
- `cmu-11768-ai-agents-concepts-research` — `analysis/why-ladder/human_multi_agent_trust_and_delegation.json`: Pins CMU 11-768 Lectures 17, 18, 19, and 22 on future of work, multi-agent interaction, human-AI collaboration, and trust.
- `cmu-11768-ai-agents-concepts-research` — `analysis/why-ladder/agent_frameworks_and_interface_shift.json`: Pins Lectures 14 and 15 on OpenHands, workflow vs. open-loop structure, and post-IDE interfaces.

**Scope limits**: Grounded in CMU 11-768 Lectures 14, 15, 17–19, and 22 slide archives; optimal clarification frequency varies by task reversibility and reviewer expertise.
