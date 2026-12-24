---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Strategic Agents, Markets & Incentive Design
## A plain-words slide deck on one frontier topic (`strategic_agents_and_market_mechanisms`)

This deck explains how to write rules for markets and messages where automated programs act for different owners. It is for anyone who designs, uses or oversees such a market, with or without a technical background. Across 3 subtopics (Measured), you will learn which rules make honesty pay, when they break, and which test would show it.

- **Subtopics in this deck:** 3 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Feedback or Delay Limit (`feedback_or_delay`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 1
- **How far each subtopic has come (Measured):**
  - `deploying`, in use in real company systems: 1
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `22bdcbe6939f3132`.

<!-- Speaker Notes: This deck covers Strategic Agents, Markets & Incentive Design. It holds 3 subtopics (Measured). They draw on 1 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Strategic Agents, Markets & Incentive Design

### Plain-English Topic Primer (Zero Background Needed)

Automated programs now bid for ad space, computing time and other shared resources. Each program changes its move based on what the other programs do. This topic studies how to write market rules and message rules for them. The aim is that no program gains by hiding facts, faking signals or quietly raising prices together. Simple averages fail here. When one player's rule changes, every other player's best move shifts. The core design goal is to make honest behaviour the most profitable move for every participant.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Ad, Attention & Compute Auctions for Automated Bidders | `deploying` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 2 | Costly Signaling vs. Cheap Talk in Agent Communication | `emerging` | Information Limit (`information`) |
| 3 | Repeated Play, Algorithmic Collusion & Reputation Enforcement | `inflecting` | Feedback or Delay Limit (`feedback_or_delay`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`mit-game-theory-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 3 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (4 terms)

| Word or term | What it means |
| --- | --- |
| `vickrey` | A sealed-bid auction rule where the highest bidder wins the item but pays the second-highest bid instead of their own bid. |
| `cheap talk` | Zero-cost messages between agents that carry no financial penalty for lying, so listeners cannot verify honesty by message cost alone. |
| `costly signaling` | An observable action whose real cost differs by hidden sender quality, allowing trustworthy senders to separate themselves from bluffers. |
| `grim-trigger` | A repeated-game rule that cooperates until any partner cheats once, then switches permanently to non-cooperation. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 3: Ad, Attention & Compute Auctions for Automated Bidders
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `mit-game-theory-concepts-research` | `claims_allowed: false`

- **What this is:** An auction is a set of rules for selling something to the highest bidder. This subtopic covers auctions where automated programs bid for ad space, user attention or computing time. It asks which rules make honest bids the safest choice.
- **Why It Is a Problem:** Can a seller write simple sale rules so selfish buyers state what an item is truly worth to them? And when do those rules break?
- **When This Answer Flips:** Honest bidding stops being the safest move in three cases. In the first, the item has one shared but uncertain value for everyone. In the second, buyers face tight budgets. In the third, the platform mixes bids with hidden quality scores.
- **What teams change:** In a first-price auction, the winner pays its own bid. Designers change who sets the price. In a Vickrey auction, the highest bid still wins, but the winner pays the runner-up's bid. Platforms also add quality scores and minimum prices to decide who wins.
- **Why the Mechanism Works:** Take one item, where each buyer privately knows its own value. If the winner pays the runner-up's price, a buyer's bid decides only whether it wins. The bid does not change what it pays when it wins. So there is no reason to guess rivals' bids and bid below true value.
- **The limit underneath (Incentive or Proxy Gap):** This targets the gap between a buyer's private value and the bid it reports. Bid shading means bidding below true value on purpose. The same theory proves that changing the payment rule, the value setup or the budget limits brings back bid shading.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Mechanism design is the study of writing rules so that self-interested players reach a wanted outcome. It shows how payment rules shape bidding. For one item with private values, the second-price rule makes honest bidding weakly dominant. That means honest bidding is never worse than any other bid. Shared values, budgets and scoring for several ad slots break this.
  - *Research labs:* Economics and AI research groups build automated bidding agents and auction simulators. They test how learning bidders behave under first-price, second-price and quality-weighted ranking rules. They also add budget limits over repeated rounds.
  - *Companies:* Digital ad exchanges and cloud spot markets for computing run automated auctions in real time. They combine bids with quality scores, minimum prices and budget pacing. Budget pacing spreads spending across a period. So advertisers and workload schedulers must deploy automated agents that shade their bids.
  - *The gap between them:* Teams often cite the textbook result that second-price auctions reward honesty. They then assume any platform called an auction is honest. Real ad and compute markets mix quality scores, several slots, shared uncertainty and budgets. There, automated bidders must shade bids or risk paying too much.
- **Disproof Test:** how to prove it wrong. The claim under test is that second-price wording alone enforces honesty. Test bidders who share one uncertain value, such as an oil lease. Or test bidders with tight budgets over many rounds and quality multipliers. The winner's curse is when the winner is the bidder who overestimated the shared value most. If honest bidders lose money to it, or run out of budget early, the claim fails.
- **Source file and its SHA-256 fingerprint:** `60cfb440e55e35f324d62411e5bd2bc7d57352991850a920786d4febc44d66d1` (`mit-game-theory-concepts-research` -> `analysis/deep/auctions.json`)

<!-- Speaker Notes: Ad, Attention & Compute Auctions for Automated Bidders. When you pay your own winning bid, bidding your true value leaves you no gain. So careful buyers bid lower and try to guess what rivals will offer. Change one rule: the highest bid still wins, but the winner pays the runner-up's price. Now your bid decides only whether you win, not what you pay. With private values, honesty becomes the safest move, because shading only risks losing a good deal. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 60cfb440e55e35f3 (claims_allowed: false). -->

---

# Subtopic 2 of 3: Costly Signaling vs. Cheap Talk in Agent Communication
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `mit-game-theory-concepts-research` | `claims_allowed: false`

- **What this is:** Agents here are AI programs that act for different owners and send each other messages. Cheap talk means free messages that cost nothing to send. Costly signaling means an action whose cost differs between honest and dishonest senders. This subtopic asks when a message can be trusted.
- **Why It Is a Problem:** When can one agent trust what another agent says? When are free words empty noise?
- **When This Answer Flips:** Free talk turns useless once the speaker's hidden bias grows large. Then the speaker wants to push the listener one way, whatever the truth is.
- **What teams change:** Message design separates two kinds of message. Free messages are cheap talk. Costly signals are visible actions whose cost differs across hidden sender types. The test is whether each type prefers its own message over copying another type's message.
- **Why the Mechanism Works:** Check two things: whether copying costs weak senders more, and whether goals line up. This predicts when a receiver can safely update its beliefs from a message. It also predicts when all sender types will make the exact same claim. That saves systems from trusting empty boasts.
- **The limit underneath (Information Limit):** A private fact cannot cross from sender to receiver by mere claim. Information moves only when incentives separate honest senders from imitators.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Models of strategic communication separate costly signaling from cheap talk. A costly action reveals a hidden type only if copying it costs more for weaker types. Free messages carry rough information only when sender and receiver goals stay closely aligned.
  - *Research labs:* Multi-agent AI labs test language-model agents that negotiate, debate or hand off tasks. They check whether the agents exchange trustworthy messages. The alternative is that messages collapse into empty chatter and strategic bluffing when incentives pull apart.
  - *Companies:* A trust boundary is a line between parties that do not fully trust each other. Company frameworks that coordinate many agents often let agents pass free-text confidence claims or tool summaries across trust boundaries. Teams find that unchecked claims fail whenever an outside vendor or sub-agent has a conflicting goal.
  - *The gap between them:* Builders treat messages between agents as open sharing of information. They overlook that free text is cheap talk. Without aligned goals, a receiver has no rational reason to trust self-reported claims. The same holds without a cost that depends on the sender's type, such as a stake, proof or warranty.
- **Disproof Test:** how to prove it wrong. Require a costly action, such as a flat fee or a certificate. Make it cost low-quality and high-quality agents the same amount relative to their gain. The prediction is that both types then pay it. The receiver then fails to tell them apart.
- **Source file and its SHA-256 fingerprint:** `5ab4d99bd0a616b7a562bde88db7ea2d57e03f9b8c3026e8025376c38fefb199` (`mit-game-theory-concepts-research` -> `analysis/concepts/concept-atlas.json`)

<!-- Speaker Notes: Costly Signaling vs. Cheap Talk in Agent Communication. An agent with a secret can always make a free claim about it. Free words earn trust only when speaker and listener want closely matching outcomes. Once their goals pull apart, a weak agent will copy the strong agent's claim. To prove a secret when goals conflict, the sender must take an action that is much harder for a faker to copy. A high cost alone is not enough if every type pays it equally. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 5ab4d99bd0a616b7 (claims_allowed: false). -->

---

# Subtopic 3 of 3: Repeated Play, Algorithmic Collusion & Reputation Enforcement
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `mit-game-theory-concepts-research` | `claims_allowed: false`

- **What this is:** This subtopic covers agents that meet again and again and remember past moves. Repetition can make selfish agents cooperate. Collusion means competitors keeping prices high together. Repetition can also let pricing programs collude without any agreement. A reputation system records past behaviour so others can see it.
- **Why It Is a Problem:** Repeating the same encounter can turn selfish cheaters into steady partners. It can also turn them into quiet price-fixers. Neither needs a signed contract. The question is how this happens.
- **When This Answer Flips:** Cooperation falls back to immediate cheating in three cases. Players are too impatient. Tomorrow feels too far away. Or players cannot tell who broke the rule.
- **What teams change:** Agents move from single, isolated meetings to repeated meetings with no known last round. They remember past moves. So they can use strategies that punish betrayal in later rounds. Grim-trigger punishes forever after one betrayal. Tit-for-Tat copies the other player's last move.
- **Why the Mechanism Works:** Memory plus future meetings makes the deal enforce itself. A player weighs today's gain from cheating against tomorrow's lost returns from cooperation. If the future loss is larger, cheating does not pay.
- **The limit underneath (Feedback or Delay Limit):** Punishment arrives only in later rounds. So cooperation, or collusion, holds only under two conditions. Agents must value future rounds enough. They must also see cheating clearly enough for the late penalty to outweigh today's gain.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Repeated-play theory, known as the Folk Theorem, proves a broad result. Players must value future rounds enough and be able to see past actions. Then believable threats of punishment can hold many outcomes in place. These range from mutual cooperation to silent price collusion. The theory does not say which outcome will appear.
  - *Research labs:* Reinforcement learning is training by trial and reward. Labs that study it with many agents, and economics AI labs, test automated pricing and trading agents in repeated settings. They observe that adaptive agents can learn to retaliate on their own. This can hold prices above the competitive level, or keep fragile trust, without any explicit communication.
  - *Companies:* Online marketplaces, dynamic pricing software and automated agent ecosystems face two tasks at once. They must build reputation systems that stop one-time cheating. They must also watch for unintended silent collusion among automated repricing programs.
  - *The gap between them:* Engineers often assume repeated meetings automatically produce healthy cooperation. They ignore that the same threat of future punishment also holds cartels together. A cartel is a group of firms that fix prices together. They also ignore that noisy monitoring or short-term impatience collapses trust back to one-time cheating.
- **Disproof Test:** how to prove it wrong. The Prisoner's Dilemma is a two-player setup where each gains by cheating, but both lose if both cheat. Patience is measured by the discount factor: how much a player values the next round. In the standard model in folk_theorem.json, the critical patience level is 0.50 (Assumed: the source reports it, not checked here). If patience drops below that level, or players cannot see who cheated, cooperation breaks down. Cheating then returns as the best response.
- **Source file and its SHA-256 fingerprint:** `33a5a55d3cb992af1b2e33f451911a56474163525655a731baceaa32a49a669d` (`mit-game-theory-concepts-research` -> `analysis/deep/folk_theorem.json`)

<!-- Speaker Notes: Repeated Play, Algorithmic Collusion & Reputation Enforcement. In a single meeting, cheating pays more today and nothing follows. If the meeting repeats and players remember, tomorrow becomes part of the deal. If your partner will hit back after a betrayal, a one-day gain from cheating is no longer worth it. With enough patience, the threat of future punishment keeps both sides cooperating without any referee. That same patience can hold in place helpful teamwork or unfair price-fixing, because repetition allows many stable patterns. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: 33a5a55d3cb992af (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 3 subtopics in `strategic_agents_and_market_mechanisms` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `22bdcbe6939f3132248f463f`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `mit-game-theory-concepts-research` -> `analysis/deep/auctions.json` (fingerprint starts `60cfb440e55e35f3`)
  - `mit-game-theory-concepts-research` -> `analysis/concepts/concept-atlas.json` (fingerprint starts `5ab4d99bd0a616b7`)
  - `mit-game-theory-concepts-research` -> `analysis/deep/folk_theorem.json` (fingerprint starts `33a5a55d3cb992af`)
- **The longer write-up of this topic:** `docs/whitepapers/strategic_agents_and_market_mechanisms.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
