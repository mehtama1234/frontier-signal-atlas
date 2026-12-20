---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Strategic Agents, Markets & Incentive Design
## Frontier Topic Conference Deck (`strategic_agents_and_market_mechanisms`)

- **Subtopic Count:** 3 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (1)
- **Maturity Distribution:** `deploying` (1), `emerging` (1), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Strategic Agents, Markets & Incentive Design. We cover 3 pinned subtopics anchored to 1 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Strategic Agents, Markets & Incentive Design

In everyday terms, **Strategic Agents, Markets & Incentive Design** asks where real systems hit hard physical, data, time, or rule walls across **3 concrete subproblems**.
The binding walls here are Information Limit (`information`); Feedback or Delay Limit (`feedback_or_delay`); Incentive or Proxy Gap (`incentive_or_proxy_gap`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Ad, Attention & Compute Auctions for Automated Bidders | `deploying` | `incentive_or_proxy_gap` |
| 2 | Costly Signaling vs. Cheap Talk in Agent Communication | `emerging` | `information` |
| 3 | Repeated Play, Algorithmic Collusion & Reputation Enforcement | `inflecting` | `feedback_or_delay` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`mit-game-theory-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 3 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Strategic Agents, Markets & Incentive Design in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/3: Ad, Attention & Compute Auctions for Automated Bidders
**Maturity:** `deploying` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `mit-game-theory-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Can a seller write simple sale rules so selfish buyers tell the truth about what an item is worth to them, and when do those rules break?
- **Why It Is Hard:** Honesty stops being the safest move as soon as the item has one shared uncertain value, buyers face tight budgets, or the platform mixes bids with hidden quality scores.
- **Why the Mechanism Works:** In the single-item private-value setting, charging the runner-up's price means a bidder's own number decides only whether they win, not what they pay conditional on winning, removing the incentive to guess rivals' bids and shade below true value.
- **Fundamental Limit (`incentive_or_proxy_gap`):** It directly addresses the incentive_or_proxy_gap between a bidder's private valuation and their reported bid, while proving that any change to the payment rule, value structure, or budget constraint reopens strategic shading.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Academic mechanism design studies how payment rules shape strategic bidding, showing that single-item private-value second-price rules make truthful bidding weakly dominant while common values, budgets, and multi-slot scoring break simple truthfulness.
  - *Industrial Lab:* Economics and AI research groups build automated bidding agents and auction simulators to test how learning bidders behave under first-price, second-price, and quality-weighted ranking rules with repeated budget constraints.
  - *Industry:* Digital ad exchanges and cloud spot-compute markets run automated real-time auctions combining bids with quality scores, reserve thresholds, and budget pacing, forcing advertisers and workload schedulers to deploy automated bid-shading agents.
  - *Gap Diagnosis:* Teams routinely cite textbook second-price truthfulness as if calling a platform an auction guarantees honesty, yet real ad and compute markets combine quality scores, multiple slots, shared uncertainty, and budgets where automated bidders must shade bids or risk overpaying.
- **Disproof Test:** If bidders share a common uncertain value (like an oil lease) or face tight multi-round budgets and quality multipliers, truthful bidding will fail by losing money to the winner's curse or exhausting budgets early, disproving the claim that second-price wording alone enforces honesty.
- **SHA-256 Source Pin:** `60cfb440e55e35f324d62411e5bd2bc7d57352991850a920786d4febc44d66d1` (`mit-game-theory-concepts-research` -> `analysis/deep/auctions.json`)

<!-- Speaker Notes: Everyday picture for Ad, Attention & Compute Auctions for Automated Bidders: Imagine a sealed-bid bake sale where the highest bidder wins the cake but pays only what the second-highest bidder wrote down; lying low risks losing a cake you wanted at a bargain, and lying high risks paying more than the cake is worth to you. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 60cfb440e55e35f3... (claims_allowed: false). -->

---

# Subtopic 2/3: Costly Signaling vs. Cheap Talk in Agent Communication
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `mit-game-theory-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** When can one agent trust what another agent says, and when are free words just empty noise?
- **Why It Is Hard:** Free talk flips from informative to useless as soon as the speaker's hidden bias grows large enough that they want to push the listener regardless of the true state.
- **Why the Mechanism Works:** Checking differential imitation costs or goal alignment predicts when a receiver can safely update beliefs from a sender's message and when all sender types will pool on the exact same claim, saving systems from trusting empty boasts.
- **Fundamental Limit (`information`):** It hits the fundamental information limit: private facts cannot cross from sender to receiver by mere assertion; information transfers only when incentives separate honest senders from imitators.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Game-theoretic communication models separate costly signaling (where an action reveals hidden type only if imitation costs more for weaker types) from cheap talk (where free messages convey coarse information only when sender and receiver goals stay closely aligned).
  - *Industrial Lab:* Multi-agent AI labs test whether LLM agents negotiating, debating, or delegating tasks exchange trustworthy natural-language messages or collapse into uninformative chatter and strategic bluffing when incentives diverge.
  - *Industry:* Enterprise multi-agent orchestration frameworks often let agents pass free-text confidence claims or tool summaries across trust boundaries, discovering that unverified claims fail whenever an external vendor or sub-agent has a conflicting objective.
  - *Gap Diagnosis:* Builders treat agent-to-agent natural language as transparent information sharing, overlooking that free text is cheap talk: without aligned goals or a type-dependent cost (such as a stake, proof, or warranty), receivers have no rational reason to trust self-reported claims.
- **Disproof Test:** If a required costly action (such as a flat fee or certificate) costs low-quality and high-quality agents the exact same amount relative to their gain, both types will pool on paying it and the receiver will fail to separate them.
- **SHA-256 Source Pin:** `5ab4d99bd0a616b7a562bde88db7ea2d57e03f9b8c3026e8025376c38fefb199` (`mit-game-theory-concepts-research` -> `analysis/concepts/concept-atlas.json`)

<!-- Speaker Notes: Everyday picture for Costly Signaling vs. Cheap Talk in Agent Communication: Imagine two used-car sellers who both claim their car runs great; the free claim tells you nothing, but offering a one-year repair warranty separates them because fixing a lemon costs the bad-car seller far more. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 5ab4d99bd0a616b7... (claims_allowed: false). -->

---

# Subtopic 3/3: Repeated Play, Algorithmic Collusion & Reputation Enforcement
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `mit-game-theory-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can repeating the same encounter turn selfish cheaters into steady partners—or into quiet price-fixers—without any signed contract?
- **Why It Is Hard:** Cooperation flips back to immediate cheating whenever patience drops too low, tomorrow feels too far away, or players cannot tell who broke the rule.
- **Why the Mechanism Works:** Memory plus future interaction turns future rounds into a self-enforcing lever: a short-term gain from cheating today is weighed against the loss of ongoing cooperative returns tomorrow.
- **Fundamental Limit (`feedback_or_delay`):** It is governed by the feedback_or_delay limit: punishment arrives only in future rounds, so cooperation or collusion holds only when agents discount future feedback slowly enough and observe deviations clearly enough for the delayed penalty to outweigh today's temptation.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Repeated-game theory (the Folk Theorem) proves that when players value future rounds enough and can monitor past actions, credible punishment threats can sustain a wide set of outcomes—from mutual cooperation to tacit price collusion—without naming which one will emerge.
  - *Industrial Lab:* Multi-agent RL and economic AI labs test autonomous pricing and trading agents in repeated environments, observing that adaptive agents can spontaneously learn retaliatory strategies that sustain supra-competitive prices or fragile trust without explicit communication.
  - *Industry:* E-commerce marketplaces, dynamic pricing software, and automated agent ecosystems face a dual challenge: building reputation systems that deter one-shot cheating while monitoring for unintended tacit collusion among automated repricers.
  - *Gap Diagnosis:* Engineers often assume repeated interaction automatically produces healthy cooperation, ignoring that the exact same future-punishment mechanism sustains cartels and that noisy monitoring or short-term impatience collapses trust back to one-shot defection.
- **Disproof Test:** If the discount factor drops below the critical patience threshold (0.50 in the standard Prisoner's Dilemma model in folk_theorem.json) or players cannot observe who cheated, cooperation breaks down and defection returns as the dominant response.
- **SHA-256 Source Pin:** `33a5a55d3cb992af1b2e33f451911a56474163525655a731baceaa32a49a669d` (`mit-game-theory-concepts-research` -> `analysis/deep/folk_theorem.json`)

<!-- Speaker Notes: Everyday picture for Repeated Play, Algorithmic Collusion & Reputation Enforcement: Imagine two neighborhood coffee shops that see each other's prices every morning; neither slashes prices to steal one day of customers because both know a price war starting tomorrow will wipe out months of steady profit. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 33a5a55d3cb992af... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `strategic_agents_and_market_mechanisms` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `mit-game-theory-concepts-research` -> `analysis/deep/auctions.json` (`60cfb440e55e35f3...`)
  - `mit-game-theory-concepts-research` -> `analysis/concepts/concept-atlas.json` (`5ab4d99bd0a616b7...`)
  - `mit-game-theory-concepts-research` -> `analysis/deep/folk_theorem.json` (`33a5a55d3cb992af...`)
- **Companion Whitepaper:** `docs/whitepapers/strategic_agents_and_market_mechanisms.md`

<!-- Speaker Notes: Close the Strategic Agents, Markets & Incentive Design deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
