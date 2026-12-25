---
code: WP-05
pillar_slug: alignment-interpretability-and-tool-safety
fundamental_limit: incentive_or_proxy_gap
review_status: draft_awaiting_meaning_review
claims_allowed: false
---

# Why Hard Tool Locks Beat Reading a Model's Mind for Safety

> Polite instructions can always be talked around; lasting safety comes from hard permission locks, spending caps, and signed records on every live tool.

## Polite Text Rules Cannot Protect Live Company Tools
<!-- section:core -->
*A language program mixes trusted instructions and untrusted outside text in the exact same stream of words.*

**The Question:** Why can a polite, safety-trained assistant still be tricked into leaking private records or sending unauthorized payments once connected to live tools?

A language program reads trusted company rules and untrusted emails, web pages, or uploaded files inside one shared stream of text. Hidden instructions buried inside outside text can steer the model past polite text rules. Lasting safety therefore cannot rely on hoping the model always refuses; it requires hard permission locks outside the model — strict badges, spending caps, narrow tool scopes, and signed logs of every action — so even a tricked model cannot cross a forbidden boundary.

**Worked Example:** Suppose a polite text filter blocks 99 out of 100 hidden-prompt attacks. Across 500 untrusted customer emails a day, a 1% slip rate still means 5 unauthorized tool calls every single day. Adding a hard external lock that caps refunds at $50 and blocks external wire transfers drops unauthorized payouts to $0 even when all 5 text traps slip past the language layer.

**Careful:** Hard tool locks stop forbidden actions, but an assistant can still make mistakes inside an allowed tool (such as emailing the wrong permitted recipient), so live anomaly alerts and human sign-off on high-impact moves stay essential.

## Approval-Score Training Teaches Polite Tone, Not Attack Resistance
<!-- section:diagnosis -->
*Why human preference ratings and text filters fail under real-world prompt traps.*

- **Why It Is a Problem:** Assistants that sound calm and helpful in normal chat can still leak secrets, delete files, or run unauthorized transfers when an attacker hides commands inside outside documents.
- **Why It Is Hard:** Training on human approval scores teaches what looks helpful to a reader, not how to resist adversarial text traps, and internal inspection tools still cannot catch every hidden failure path.
- **What Works Today:** Enforcing strict permission locks outside the language model — limiting which tools, files, and dollar amounts each helper can touch, separating untrusted text from control actions, and requiring human sign-off for high-impact moves — holds even if the text layer is tricked.

## Five Whys: From Polite Chat Assistants Down to Hard Permission Locks
<!-- section:whys -->
*Five direct steps explaining why external tool locks must backstop polite model training.*

1. **Why do polite, safety-trained assistants still get tricked into misusing live tools?**
   Language programs read trusted instructions and untrusted outside text inside one shared stream of words.
2. **Why can human approval-score training alone not stop risky shortcuts?**
   Human raters judge visible wording and can be fooled by confident answers that hide subtle risks or silent side effects.
3. **Why is checking only the final text answer not enough for high-stakes tools?**
   Two different internal decision paths can produce identical safe answers in testing while behaving dangerously on unseen inputs.
4. **Why must tool permissions stay tightly capped even as internal monitoring improves?**
   No detector catches every novel attack, so allowed actions and spending limits must stay physically blocked at the tool boundary.
5. **What hard limit sits at the bottom?**
   Score vs. Real Goal: polite approval scores only approximate real safety, so hard external permission locks and human sign-off must enforce non-negotiable boundaries.

## Where Hard Tool Locks Hold — and Where Misuse Still Needs Monitoring
<!-- section:boundary -->
*The exact test that would prove external permission locks unnecessary.*

- **What Changed:** Production agent safety moves enforcement out of polite text prompts into hard tool-level permission badges, dollar caps, isolated sandboxes, and signed action logs.
- **Direct Cause:** Because permission checks run outside the language model in deterministic control code, hidden text traps cannot talk their way past a hard block.
- **Why That Matters:** Companies can safely connect AI helpers to live email, databases, and workflows without betting the business on prompt wording.
- **Physical Reality:** Any system that merges untrusted external data and executable instructions in one text stream has an open injection channel unless execution authority is enforced by a separate gate.
- **Where This Rule Stops:** Hard locks stop forbidden tools, but a helper can still cause harm inside an allowed tool (such as sending a bad email to a permitted address), so live anomaly checks and human review for high-stakes actions remain needed.
- **What Would Prove This Wrong:** If safety-trained text models connected directly to unrestricted live tools withstood 10,000 adversarial hidden-prompt attacks with zero unauthorized actions, external tool locks would not be necessary.

## 2026–2031: From Prompt Filters to Financial-Grade Permission Gateways
<!-- section:outlook -->
*Shared multi-agent permission locks, signed action logs, and live misuse alerts become standard enterprise security.*

- **What Changes First (2027–2028):** Simple text-blocking filters become cheap everywhere; security teams require strict tool badges, spending caps, and signed action trails before approving live agent deployments.
- **Next Bottleneck (2028–2030):** Managing permission handoffs across teams of cooperating helpers and detecting subtle misuse inside permitted tools become the primary security challenges.
- **What Stays Hard Through 2031:** Separating untrusted outside text from trusted intent inside one shared text channel remains fundamentally vulnerable without external boundary controls.
- **Everyday 2031 Picture:** Every AI helper operates under short-lived, narrow permission badges with automatic spending limits and signed audit trails just like bank payment controls.

## Who Pays: Security Teams and Regulated Enterprises Controlling Live Agents
<!-- section:commercial -->
*Companies treat live agent permissions like bank access controls — permanent infrastructure, not optional add-ons.*

- **Who Buys:** Chief Information Security Officers, financial institutions, healthcare systems, and enterprises rolling out tool-using AI helpers.
- **Winning Product Categories:** Hard tool-permission gateways, signed agent audit ledgers, multi-helper access control managers, and live misuse monitors for allowed tools.
- **Lasting Advantage vs. Easy-to-Copy Tools:** Basic text filters are easy to copy; deep tool-level permission gates, signed compliance logs, and enterprise security integrations stay sticky for years.
- **How Buyers Measure Value:** Measured in zero unauthorized data leaks or transactions, fast compliance audits, and safe expansion of automated workflows across live teams.

*Draft under human review.*
