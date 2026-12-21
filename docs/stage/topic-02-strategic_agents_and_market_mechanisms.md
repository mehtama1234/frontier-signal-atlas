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

<!-- Speaker Notes: Welcome to Topic 2: Strategic Agents, Markets, and Incentive Design. When multiple automated programs interact over shared resources, prices, or messages, each program adapts to the others. Every slide here relies on plain words, real SHA-256 pins, and explicit falsification tests. -->

---

# Start From Zero: When Programs React to Each Other

- A single isolated program solves a fixed puzzle where the rules never push back.
- In markets and networks, many automated programs bid, trade, and send messages at once.
- Changing one program's rule immediately changes every other program's best move.
- Simple historical averages fail because rivals actively adjust to exploit predictable behavior.
- Good mechanism design sets payment, signaling, and memory rules so honesty pays most.
- Poorly designed rules invite bid shading, empty boasts, or quiet price fixing across repeated rounds.

<!-- Speaker Notes: Start from zero background. Multi-agent systems are not static prediction problems. Once automated programs respond to each other's incentives, the rules of the market or protocol decide whether participants tell the truth, lie, or collude. -->

---

# 1. Ad, Attention & Compute Auctions for Automated Bidders

- **Problem:** Can sale rules make selfish buyers report true private values, and when do those rules break?
- **What Changes:** Second-price auction rules decouple winning from payment by charging the winner the runner-up's bid instead of their own.
- **Why It Works:** With private independent values, your bid sets only whether you win, removing any gain from shading below true value.
- **Hard Limit:** `incentive_or_proxy_gap` — Payment decoupling closes the honesty gap only until shared uncertainty, tight budgets, or hidden scores return.
- **Disproof Test:** Under shared uncertain values or tight multi-round budgets, truthful bids lose money or run dry early.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/deep/auctions.json` · SHA-256 `60cfb440e55e35f324d62411e5bd2bc7d57352991850a920786d4febc44d66d1` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Automated Bidder Inputs → Second-Price Clearing Gate → Runner-Up Payment Wire.*

<!-- Speaker Notes: Second-price rules make truthful bidding dominant only under strict conditions. The moment buyers share an uncertain value, face hard daily budgets, or get re-ranked by hidden platform quality scores, strategic shading comes right back. -->

---

# 2. Costly Signaling vs. Cheap Talk in Agent Communication

- **Problem:** When can one automated program trust another program's message, and when are free words empty noise?
- **What Changes:** Protocol design separates free messages from observable actions whose cost differs across hidden sender types.
- **Why It Works:** Checking differential imitation costs shows when honest types separate and when all senders pool on the exact same claim.
- **Hard Limit:** `information` — Private facts cannot cross by mere assertion; information transfers only when costs stop low-quality senders from copying.
- **Disproof Test:** A flat fee or certificate costing low-quality and high-quality agents equally fails to separate them.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/concepts/concept-atlas.json` · SHA-256 `5ab4d99bd0a616b7a562bde88db7ea2d57e03f9b8c3026e8025376c38fefb199` · Maturity: `emerging`

*Visual Cue: 2.5D Isometric Cutaway — Hidden Sender Types → Differential-Cost Verification Barrier → Separated vs. Pooled Receiver Beliefs.*

<!-- Speaker Notes: Free messages carry information only when sender and receiver goals already align. When goals diverge, a receiver can trust a signal only if faking that signal costs an unqualified sender more than it is worth. -->

---

# 3. Repeated Play, Algorithmic Collusion & Reputation Enforcement

- **Problem:** How can repeating the same encounter turn selfish cheaters into steady partners or quiet price-fixers?
- **What Changes:** Agents move from isolated one-shot rounds to repeated play with move memory and contingent punishment rules.
- **Why It Works:** Future rounds act as a self-enforcing lever, weighing today's cheating gain against lost cooperative returns tomorrow.
- **Hard Limit:** `feedback_or_delay` — Penalties arrive only in future rounds, so cooperation holds only when future returns stay visible and valued.
- **Disproof Test:** Dropping patience below the 0.50 Prisoner's Dilemma threshold or hiding who cheated restores immediate defection.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/deep/folk_theorem.json` · SHA-256 `33a5a55d3cb992af1b2e33f451911a56474163525655a731baceaa32a49a669d` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Repeated Round Timeline → Move Memory Ledger → Delayed Punishment Feedback Loop.*

<!-- Speaker Notes: Memory plus repeated interaction creates a double-edged sword. The exact same delayed-punishment mechanism that sustains honest reputation in marketplaces can also sustain tacit price-fixing among automated pricing bots without any explicit agreement. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three subtopics stay in `draft_awaiting_meaning_review` until human sign-off.
- **No Live Market Deployment Benchmarks:** Equilibrium thresholds come from pinned game-theory models, not live ad-exchange or trading telemetry.
- **No Legal or Antitrust Determination:** Algorithmic collusion dynamics describe mathematical feedback conditions, not legal rulings on specific firms.
- **Pinned Anchor Repository:** `mit-game-theory-concepts-research`.

<!-- Speaker Notes: We close by stating what the evidence does not cover. These slides establish the mathematical incentive limits for auctions, signaling, and repeated play, while keeping every claim at claims_allowed: false until human review. Thank you. -->
