# Repeated Play, Algorithmic Collusion & Reputation Enforcement

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `feedback_or_delay`

## Provenance

- **Trend ID**: `trend:repeated-trust-reputation-collusion`
- **Theme**: `strategic_agents_and_market_mechanisms`
- **Primary Anchor Source**: `mit-game-theory-concepts-research/analysis/deep/folk_theorem.json` (`sha256: 33a5a55d3cb992af...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Repeated-game theory (the Folk Theorem) proves that when players value future rounds enough and can monitor past actions, credible punishment threats can sustain a wide set of outcomes—from mutual cooperation to tacit price collusion—without naming which one will emerge.
- **Industrial Lab Signal**: Multi-agent RL and economic AI labs test autonomous pricing and trading agents in repeated environments, observing that adaptive agents can spontaneously learn retaliatory strategies that sustain supra-competitive prices or fragile trust without explicit communication.
- **Industry Deployment Signal**: E-commerce marketplaces, dynamic pricing software, and automated agent ecosystems face a dual challenge: building reputation systems that deter one-shot cheating while monitoring for unintended tacit collusion among automated repricers.
- **Gap Diagnosis**: Engineers often assume repeated interaction automatically produces healthy cooperation, ignoring that the exact same future-punishment mechanism sustains cartels and that noisy monitoring or short-term impatience collapses trust back to one-shot defection.

## 5-Rung Why-Ladder

1. **What changed**: Agents move from isolated one-shot encounters to infinitely or indefinitely repeated interactions with memory of past moves, allowing contingent strategies (like grim-trigger or Tit-for-Tat) to punish betrayal in later rounds.
2. **Why it helps**: Memory plus future interaction turns future rounds into a self-enforcing lever: a short-term gain from cheating today is weighed against the loss of ongoing cooperative returns tomorrow.
3. **Why that matters** (`feedback_or_delay`): It is governed by the feedback_or_delay limit: punishment arrives only in future rounds, so cooperation or collusion holds only when agents discount future feedback slowly enough and observe deviations clearly enough for the delayed penalty to outweigh today's temptation.
4. **Simple picture**: Imagine two neighborhood coffee shops that see each other's prices every morning; neither slashes prices to steal one day of customers because both know a price war starting tomorrow will wipe out months of steady profit.
5. **Disproof test**: If the discount factor drops below the critical patience threshold (0.50 in the standard Prisoner's Dilemma model in folk_theorem.json) or players cannot observe who cheated, cooperation breaks down and defection returns as the dominant response.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `memory`, `tomorrow`, `temptation`, `punishment`, `patience`

**Question & purpose**: How can repeating the same encounter turn selfish cheaters into steady partners—or into quiet price-fixers—without any signed contract?

**Plain answer**: In a single meeting, cheating pays more today and ends the story. Repeat the meeting with memory, and tomorrow enters the deal. If your partner promises to hit back after a betrayal, a one-day temptation loses its shine. With enough patience, the threat of future punishment keeps both sides in line without any referee. Yet that same patience can lock in either helpful teamwork or unfair price-fixing, because repetition opens many stable patterns.

**What flips the answer**: Cooperation flips back to immediate cheating whenever patience drops too low, tomorrow feels too far away, or players cannot tell who broke the rule.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Two wholesale suppliers trade with the same grocer every week for years; neither slips rotten fruit into a crate because losing every future weekly order costs far more than one cheap trick.

**What the analogy does not preserve**: Human suppliers can talk over misunderstandings and rely on community norms or courts, whereas repeated-game models show that even silent, purely self-interested rules can sustain many different splits—including harmful cartels—without telling you which split will arise.

**Transfer puzzle**: Two automated airline pricing agents update ticket fares every hour on the same route and can observe each other's posted fares. Neither agent was programmed to collude, yet both keep fares high and immediately match any price cut for several days. Explain this behavior and state what market change would break it.

- **Strong**: Recognizes repeated-game enforcement: fast, visible feedback and high effective patience let retaliatory price-matching outweigh the one-hour temptation to undercut, sustaining tacit collusion; notes that hiding rival prices, adding long reporting delays, or lowering patience/frequency breaks the punishment threat.
- **Partial**: Identifies that the agents are punishing each other's price cuts over repeated rounds, but does not explain the role of the patience threshold or monitoring visibility.
- **Misconception**: Claims the agents must be secretly sharing messages or that repeated play only produces socially beneficial cooperation.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Folk Theorem & discount factor (delta)` | Patience threshold where tomorrow's punishment outweighs today's temptation | In folk_theorem.json's repeated Prisoner's Dilemma (T=5, R=3, P=1, S=0), grim-trigger cooperation becomes a Nash equilibrium at delta >= 0.50, expanding the supported set to feasible payoffs strictly above minmax. |
| `Reciprocity vs. blind cooperation (invasion test)` | Punishing cheaters resists takeover while blind niceness gets wiped out | In the repo's evolutionary invasion run, Tit-for-Tat natives (2.81/round) beat invading defectors (1.16/round), whereas All-Cooperate natives (3.02/round) lose to defectors (4.86/round). |

**Course-Repo Anchors**:
- `mit-game-theory-concepts-research` — `analysis/deep/folk_theorem.json`: Documents the repeated Prisoner's Dilemma discount-factor threshold (delta = 0.50), the equilibrium selection limit of the Folk Theorem, and the Tit-for-Tat vs. All-Cooperate evolutionary invasion numbers.

**Scope limits**: Computed thresholds (delta >= 0.50 for grim-trigger Nash equilibrium; Tit-for-Tat 2.81 vs. 1.16 and All-Cooperate 3.02 vs. 4.86 invasion scores) come from the specific Prisoner's Dilemma and population model in folk_theorem.json and do not predict which equilibrium a real market selects.
