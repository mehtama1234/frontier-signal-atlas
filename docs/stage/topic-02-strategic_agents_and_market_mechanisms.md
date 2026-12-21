---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Strategic Agents, Markets & Incentive Design
## A Zero-Background, First-Principles Stage Keynote

- **Topic 02** | **3** source-pinned frontier subtopics
- **Hard Limits Hit:** Incentive/Proxy Gap (1) · Information (1) · Feedback/Delay (1)
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 2: Strategic Agents, Markets, and Incentive Design. When multiple automated programs bid, trade, or send messages, each program reacts to the others. Every slide here uses concrete arithmetic, real SHA-256 pins, and explicit falsification tests. -->

---

# Start From Zero: When Programs React to Each Other

- One isolated program solves a fixed puzzle where the rules never push back.
- In shared markets, many automated programs bid for compute, buy ads, and set prices at once.
- Changing your bidding rule immediately changes every rival program's best reply.
- Historical averages break because rivals adapt to exploit predictable offers.
- Good market rules set payments, proof costs, and memory so honesty pays most.
- Weak rules invite bid shading, empty boasts, or quiet price fixing across repeated rounds.

<!-- Speaker Notes: Multi-agent systems are not fixed prediction puzzles. Once automated programs respond to each other's payoffs, the market or protocol rules determine whether participants report truthfully, bluff, or collude. -->

---

# 1. Ad, Attention & Compute Auctions for Automated Bidders

- **Problem:** Can sale rules make selfish buyers report true private values, and when do those rules break?
- **What Changes:** Second-price auctions charge the highest bidder the second-highest bid instead of their own.
- **Why It Works:** If a slot is worth `$10` to you and `$7` to your rival, bidding `$10` wins and pays `$7` (`$3` profit); bidding `$6` loses that `$3` profit.
- **Hard Limit:** `incentive_or_proxy_gap` — Truthful bidding breaks under shared uncertain values, hidden quality scores, or tight daily budgets (`$12` across `3` slots).
- **Disproof Test:** Under shared uncertain values or tight multi-round budgets, truthful bids lose money or drain cash early.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/deep/auctions.json` · SHA-256 `60cfb440e55e35f324d62411e5bd2bc7d57352991850a920786d4febc44d66d1` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Automated Bidder Inputs → Second-Price Clearing Gate → Runner-Up Payment Wire.*

<!-- Speaker Notes: Second-price rules make truthful bidding best only for a single item with private values and no cash cap. The moment buyers share uncertain values or face hard daily budgets, bid shading returns. -->

---

# 2. Costly Signaling vs. Cheap Talk in Agent Communication

- **Problem:** When can one automated program trust another program's message, and when are free words empty noise?
- **What Changes:** Protocols separate free messages from observable commitments whose cost differs by true quality.
- **Why It Works:** Suppose a `$100` defect refund costs a strong seller (`2%` defects) `$2` per unit, but costs a weak seller (`40%` defects) `$40`—blocking imitation for a `$15` bonus.
- **Hard Limit:** `information` — Private facts do not cross by free claims; signals work only when copying costs weak senders more than the prize.
- **Disproof Test:** A flat `$10` fee costing weak and strong agents equally fails to separate them.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/concepts/concept-atlas.json` · SHA-256 `5ab4d99bd0a616b7a562bde88db7ea2d57e03f9b8c3026e8025376c38fefb199` · Maturity: `emerging`

*Visual Cue: 2.5D Isometric Cutaway — Hidden Sender Types → Differential-Cost Verification Barrier → Separated vs. Pooled Receiver Beliefs.*

<!-- Speaker Notes: Free words carry proof only when sender and receiver goals match. When goals conflict, a buyer can trust a claim only if faking that proof costs a weak agent more than the gain. -->

---

# 3. Repeated Play, Algorithmic Collusion & Reputation Enforcement

- **Problem:** How can repeating the same encounter turn cheaters into steady partners or quiet price-fixers?
- **What Changes:** Agents move from `1`-shot rounds to repeated rounds with move history and future punishment rules.
- **Why It Works:** Suppose cooperating pays `$5`, cheating today pays `$8` (`+$3` gain), and punishment pays `$2` (`-$3` per later round); valuing tomorrow at `0.60` makes future losses `$4.50 > $3`.
- **Hard Limit:** `feedback_or_delay` — Penalties arrive in later rounds, so cooperation or collusion holds only when future rounds stay visible and valued.
- **Disproof Test:** Dropping patience below the `0.50` Prisoner's Dilemma cutoff or hiding who cheated restores immediate defection.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/deep/folk_theorem.json` · SHA-256 `33a5a55d3cb992af1b2e33f451911a56474163525655a731baceaa32a49a669d` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Repeated Round Timeline → Move Memory Ledger → Delayed Punishment Feedback Loop.*

<!-- Speaker Notes: Memory plus repeated play cuts both ways. The exact same delayed-punishment math that builds honest marketplace reputation can also sustain tacit price-fixing among pricing bots without any message. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three subtopics stay in `draft_awaiting_meaning_review` until human sign-off.
- **No Live Market Deployment Benchmarks:** Equilibrium thresholds come from pinned game-theory models, not live ad-exchange or trading telemetry.
- **No Legal or Antitrust Determination:** Algorithmic collusion dynamics describe mathematical feedback conditions, not legal rulings on specific firms.
- **Pinned Anchor Repository:** `mit-game-theory-concepts-research`.

<!-- Speaker Notes: We close by stating what the evidence does not cover. These slides establish the arithmetic incentive limits for auctions, signaling, and repeated play, while keeping every claim at claims_allowed: false until human review. Thank you. -->
