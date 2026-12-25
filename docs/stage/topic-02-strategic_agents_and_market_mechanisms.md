---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Automated Markets Stay Honest Only When Payment Rules, Bonds, and Memory Align Incentives
## How rival programs bid, prove quality, and coordinate when every move changes the other side

- Why simple averages fail when automated buyers and sellers adapt to each other.
- How auction rules, refundable bonds, and reputation keep automated markets honest.
- Where repeated automated pricing risks silent coordination without explicit collusion.
- Practical rules for compute exchanges, ad markets, and agent-to-agent trade.

<!-- Speaker Notes: Welcome to Strategic Agents, Markets, and Incentive Design. When multiple automated programs bid, trade, or send messages, each program reacts to the others. Every slide here uses concrete arithmetic, real verified source fingerprint pins, and explicit falsification tests. -->

---

# Shared Markets Break Fixed Averages Because Rival Programs Adapt to Every Predictable Rule

- One isolated program solves a fixed puzzle where the rules never push back.
- In shared markets, many automated programs bid for compute, buy ads, and set prices at once.
- Changing your bidding rule immediately changes every rival program's best reply.
- Historical averages break because rivals adapt to exploit predictable offers.
- Good market rules set payments, proof costs, and memory so honesty pays most.
- Weak rules invite bid shading, empty boasts, or quiet price fixing across repeated rounds.

<!-- Speaker Notes: Multi-agent systems are not fixed prediction puzzles. Once automated programs respond to each other's payoffs, the market or protocol rules determine whether participants report truthfully, bluff, or collude. -->

---

# Second-Price Auctions Make Truthful Bidding Optimal Until Shared Values or Cash Caps Return

- **Problem:** Can sale rules make selfish buyers report true private values, and when do those rules break?
- **What Changes:** Second-price auctions charge the highest bidder the second-highest bid instead of their own.
- **Why It Works:** If a slot is worth `$10` to you and `$7` to your rival, bidding `$10` wins and pays `$7` (`$3` profit); bidding `$6` loses that `$3` profit.
- **Hard Limit:** `incentive_or_proxy_gap` — Truthful bidding breaks under shared uncertain values, hidden quality scores, or tight daily budgets (`$12` across `3` slots).
- **Disproof Test:** Under shared uncertain values or tight multi-round budgets, truthful bids lose money or drain cash early.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/deep/auctions.json` · SHA-256 `60cfb440e55e35f324d62411e5bd2bc7d57352991850a920786d4febc44d66d1` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Automated Bidder Inputs → Second-Price Clearing Gate → Runner-Up Payment Wire.*

<!-- Speaker Notes: Second-price rules make truthful bidding best only for a single item with private values and no cash cap. The moment buyers share uncertain values or face hard daily budgets, bid shading returns. -->

---

# Free Words Carry Zero Proof Under Conflict Until Defect Bonds Cost Weak Sellers 20x More

- **Problem:** When can one automated program trust another program's message, and when are free words empty noise?
- **What Changes:** Protocols separate free messages from observable commitments whose cost differs by true quality.
- **Why It Works:** Suppose a `$100` defect refund costs a strong seller (`2%` defects) `$2` per unit, but costs a weak seller (`40%` defects) `$40`—blocking imitation for a `$15` bonus.
- **Hard Limit:** `information` — Private facts do not cross by free claims; proof works only when copying costs weak senders more than the prize.
- **Disproof Test:** A flat `$10` fee costing weak and strong agents equally fails to separate them.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/concepts/concept-atlas.json` · SHA-256 `5ab4d99bd0a616b7a562bde88db7ea2d57e03f9b8c3026e8025376c38fefb199` · Maturity: `emerging`

*Visual Cue: 2.5D Isometric Cutaway — Hidden Sender Types → Differential-Cost Verification Barrier → Separated vs. Pooled Receiver Beliefs.*

<!-- Speaker Notes: Free words carry proof only when sender and receiver goals match. When goals conflict, a buyer can trust a claim only if faking that proof costs a weak agent more than the gain. -->

---

# Repeated Rounds With Move Memory Enforce Honest Reputation and Tacit Price Fixing Alike

- **Problem:** How can repeating the same encounter turn cheaters into steady partners or quiet price-fixers?
- **What Changes:** Agents move from `1`-shot rounds to repeated rounds with move history and future punishment rules.
- **Why It Works:** Suppose cooperating pays `$5`, cheating today pays `$8` (`+$3` gain), and punishment pays `$2` (`-$3` per later round); valuing tomorrow at `0.60` makes future losses `$4.50 > $3`.
- **Hard Limit:** `feedback_or_delay` — Penalties arrive in later rounds, so cooperation or collusion holds only when future rounds stay visible and valued.
- **Disproof Test:** Dropping patience below the `0.50` Prisoner's Dilemma cutoff or hiding who cheated restores immediate defection.
- **Evidence Pin:** `mit-game-theory-concepts-research :: analysis/deep/folk_theorem.json` · SHA-256 `33a5a55d3cb992af1b2e33f451911a56474163525655a731baceaa32a49a669d` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Repeated Round Timeline → Move Memory Signed record book → Delayed Punishment Feedback Loop.*

<!-- Speaker Notes: Memory plus repeated play cuts both ways. The exact same delayed-punishment math that builds honest marketplace reputation can also sustain tacit price-fixing among pricing bots without any message. -->

---

# Over 2027–2031, Escrow Bonds, Budget-Paced Auctions, and Collusion Audits Replace Free Claims

- **Budget-Aware Compute Auctions:** Cloud and ad exchanges adopt pacing-aware auction rules so automated bidders with tight daily caps (`$12` across `3` slots) stop over-bidding early.
- **Bonded Agent Claims:** Cross-vendor software agents replace free confidence text with refundable escrow bonds that cost weak sellers `20x` more than strong ones.
- **Collusion Monitors:** Marketplaces deploy automated move-history audits to spot pricing bots locking into tacit high-price bands across repeated rounds.
- **What Stalls:** Free-text trust badges and flat `$10` compliance fees fail to separate reliable agents from defective ones whenever goals conflict.
- **Settling Test:** Measure defect rates after raising escrow bonds and test whether price spreads widen when rivals' move history is hidden.

<!-- Speaker Notes: Over the next three to five years, multi-agent commerce shifts from polite text prompts to enforceable economic rules. Escrow bonds, budget-aware auctions, and automated collusion monitors replace empty claims. -->

---

# Durable Value Sits in Clearinghouse Rules, Escrow Signed record books, and Multi-Round Settlement Logs

- **Who Pays:** Cloud compute brokers, ad exchanges, automated procurement desks, B2B marketplaces, and company risk teams.
- **Plain Unit Economics:** Suppose a procurement desk spends `$500,000` monthly on automated cloud and ad bids. Cutting `4%` bid shading and overpayment waste saves `$20,000` per month (`$240,000` per year).
- **Build vs. Buy:** Simple bidding scripts are easy to copy; durable value sits in clearinghouse rules, verifiable escrow signed record books, and cross-round reputation logs.
- **Open vs. Proprietary Lasting Advantages:** Open auction math is public; proprietary lasting advantages hold in multi-party settlement history and verified defect-rate live readings.
- **Concrete Product Wedges:** Escrow-backed agent clearinghouses, budget-paced compute auction routers, and automated pricing-bot collusion detectors.

<!-- Speaker Notes: In automated markets, the clearinghouse and audit layer capture durable value. Any platform that cuts overpayment waste or blocks weak sellers through type-dependent refund rules creates measurable dollar savings. -->

---

# What These Incentive Proofs Do Not Cover — And Why Live Market Data and Human Review Stay Gated

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three subtopics stay in draft awaiting human review until human sign-off.
- **No Live Market Deployment Benchmarks:** Equilibrium thresholds come from pinned game-theory models, not live ad-exchange or trading live readings.
- **No Legal or Antitrust Determination:** Algorithmic collusion dynamics describe mathematical feedback conditions, not legal rulings on specific firms.
- **Pinned Anchor Repository:** `mit-game-theory-concepts-research`.

<!-- Speaker Notes: We close by stating what the evidence does not cover. These slides establish the arithmetic incentive limits for auctions, signaling, and repeated play, while keeping every claim at claims_allowed: false until human review. Thank you. -->
