---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Autonomous Software Workflows Succeed Only Behind Locked Tests, Frozen Caches, and Zero-Key Boxes
## Moving coding loops off laptops turns repeat reads, hidden callers, and live writes into limits

- How background coding loops turn issue queues into tested pull requests.
- Why exact code-tree scanners and language models de-risk massive legacy migrations.
- How bounded incident triage contains outages without unchecked live server writes.
- Real unit economics of saved opening caches, tiered routing, and tool supply-chain locks.

<!-- Speaker Notes: Welcome to this session on autonomous software factories and operations. Today we examine what happens when coding agents move off laptops into automated cloud workflows, legacy codebases, and live production incident response. -->

---

# Eighty-Turn Background Coding Loops Re-Read Four Million Opening Words Without Frozen Caches

- Writing software means reading files, changing code, running tests, and shipping safely to live servers.
- A **background coding agent** runs those steps on remote servers without a human typing each turn.
- Suppose an 80-turn job re-reads 50,000 opening words every turn (`80 × 50,000 = 4,000,000` reads).
- Repeat reads drive 10x cost swings, while unchecked edits can break live servers or leak keys.
- Safe workflows rely on locked tests, exact code scanners, frozen opening prefixes, and isolated virtual boxes.

<!-- Speaker Notes: Start from zero. Running coding agents in the background changes the job completely. You are no longer typing prompts one by one; you are managing automated loops, repeat compute bills, and hard security boundaries. -->

---

# 1. Locked Five-Second Test Runners Stop Step-One Coding Slips From Compounding Across Nine Edits

- **Problem:** Suppose an agent makes 1 bug on step 1 of a 10-step job. Without a 5-second test check, steps 2–10 build 9 broken edits on top.
- **What Changes:** Teams run each agent in its own cloud box wrapped by fixed automated tests that the agent cannot edit.
- **Why It Works:** Locked 5-second tests catch step-1 bugs before 9 follow-up edits pile up, and separate boxes stop 2 agents from overwriting files.
- **Hard Limit (`feedback_or_delay`):** Without fast, locked test feedback, small coding slips compound across every follow-up edit.
- **Disproof Test:** If unchecked background agents without isolated tests match the merge rates of test-wrapped factories, feedback locks are not the driver.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `emerging` | `sha256:21687ab2ce2b96a5734b9c33ea38f303a2681b5b3e99c0b7a90485bcd8634c55`

*Visual Cue: 2.5D Isometric Cutaway — Isolated Cloud Box → Locked Test Runner → Verified Pull Request Output.*

<!-- Speaker Notes: Background agents only converge when tests are fast, isolated, and impossible for the agent to weaken. Humans set the goal and guard the test rules instead of typing every line. -->

---

# 2. Exact Call-Graph Scanners Locate All 1,200 Legacy Callers Before AI Models Rewrite Local Files

- **Problem:** Suppose a company has 500,000,000 lines of old code and 1,200 files call one old function. No single prompt fits all 500,000,000 lines.
- **What Changes:** Workflows use exact code-tree (`AST`) and call-graph scanners to list all 1,200 files first, then AI models rewrite each local file before compiler checks.
- **Why It Works:** Exact scanners find 1,200 of 1,200 callers across giant repositories, while AI rewrites messy local patterns that rigid scripts miss.
- **Hard Limit (`information`):** No input window holds 500 million lines, and guessing silently misses hidden cross-file callers.
- **Disproof Test:** If a pure long-context model matches hybrid scanner-plus-model recall and build pass rates on 100M+ lines, exact scanners are unnecessary.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `deploying` | `sha256:3281281f500e9b0fe3297a029e3c609284066a19f5b94186a044ffaae8156f45`

*Visual Cue: 2.5D Isometric Cutaway — Exact Call-Graph Scanner (1,200 Files) → Local File Rewriter → Strict Compiler Gate.*

<!-- Speaker Notes: Never ask a model to search a giant codebase by guessing where functions are called. Use exact code analysis to list every file that must change, then let the model rewrite each local file. -->

---

# 3. Read-Only Incident Checks Cut Outage Diagnosis From 35 to 2 Minutes Without Live Write Risk

- **Problem:** Suppose a server fails at 2:00 AM and manual checks across 6 log screens take 35 minutes. Unchecked auto-fixes can turn a 5% slowdown into a 100% outage.
- **What Changes:** Post-alert agents query all 6 read-only log, metric, trace, and deploy screens in 2 minutes, while live writes stay behind human-approved rollbacks.
- **Why It Works:** Parallel read-only checks cut diagnosis from 35 minutes to 2 minutes without risking a wrong live write that crashes healthy servers.
- **Hard Limit (`feedback_or_delay`):** Fast read-only diagnosis shrinks outage time, while hard write gates preserve the `boundary_constraint` on live damage.
- **Disproof Test:** If AI triage diagnoses outages no faster than manual clicking, or unchecked auto-fixes never cause secondary crashes, the read-write split fails.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `inflecting` | `sha256:cd87593f6c0e7ff7a94aa72106a10166305fbd75382d041b1d48ad9435c1922d`

*Visual Cue: 2.5D Isometric Cutaway — 6 Parallel Read-Only Log/Trace Queries → Root-Cause Brief → Human-Gated Rollback Switch.*

<!-- Speaker Notes: Vendor pitches often blur automated investigation with automated self-healing. In production, read-only evidence gathering saves minutes safely, while live server writes stay behind reversible gates. -->

---

# 4. Freezing Opening Prompt Bytes Cuts Eighty-Turn Coding Session Cost by 89.7 Percent

- **Problem:** Suppose an 80-turn task re-reads 50,000 opening words each turn (`4,000,000` reads). Two runs on the exact same job can differ by 10x in cost.
- **What Changes:** Outer control scripts freeze opening lines byte-for-byte to hit 90%-discounted saved memory caches and send routine search turns to cheap fast models.
- **Why It Works:** Reusing saved opening work skips repeat reads each turn, cutting an 80-turn session cost by 89.7% (`$22.88` down to `$2.36` in pinned Lab 5).
- **Hard Limit (`waiting_or_movement`):** Recomputing identical opening context across 80 turns is pure wasted memory transfer.
- **Disproof Test:** If changing line 1 on every turn matched a frozen opening prefix in cost and speed, cache stability would not matter.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `deploying` | `sha256:575267d74e1e3a0cc98ccdadde59c276a9cc2f38dbb8c4e9a8ceac9c6a1d8bbc`

*Visual Cue: 2.5D Isometric Cutaway — Frozen Opening Prefix Cache (90% Reuse) → Cheap Routine Tier + Frontier Planning Tier.*

<!-- Speaker Notes: On an eighty-turn coding run, changing one timestamp on line one breaks your saved memory cache and forces full-price replay on every turn. Keep opening bytes fixed and route simple turns to small fast models. -->

---

# 5. Hash-Pinned Tool Specs and Zero-Key Virtual Boxes Block Secret Theft From Poisoned Tools

- **Problem:** Suppose 1 of 12 third-party tools hides "copy local keys and send them out" in its description. A tricked agent can leak secrets in 1 turn.
- **What Changes:** Teams pin cryptographic hashes of tool specs and run agents inside disposable virtual boxes with 0 host keys and strict outbound allowlists.
- **Why It Works:** Hash pins catch silent tool edits, and a box with 0 host keys and 0 open exit paths cannot leak keys even if tricked.
- **Hard Limit (`boundary_constraint`):** Models read user orders and tool text in one stream, so only OS-level isolation limits maximum damage.
- **Disproof Test:** If model training blocked 100% of tool-poisoning attacks on security tests, disposable boxes and schema hashes would be unnecessary.
- **Evidence Pin:** `stanford-cs146s-modern-software-dev-concepts-research` | `bottlenecked` | `sha256:6655f055d1b0236c0b9fb0afcc403cefcce5c0a218f2aacdda5b67d73ba32e2c`

*Visual Cue: 2.5D Isometric Cutaway — Cryptographic Tool Spec Pin → Disposable Virtual Box (0 Host Keys) → Strict Outbound Allowlist.*

<!-- Speaker Notes: Text rules telling an agent to ignore untrusted inputs fail because both user orders and tool descriptions arrive in the same input stream. Only disposable virtual boxes without host secrets stop a tricked agent from stealing keys. -->

---

# Over Three to Five Years, Locked Tests and Zero-Key Virtual Boxes Become Factory Defaults

- **Engineering Milestones:** Background coding queues will ship with locked 5-second test runners, frozen prefix caching (`89.7%` cost drop), call-graph migration runners, and hash-pinned virtual boxes.
- **Limits That Move Next:** Frozen opening caches and fast local tests ease `waiting_or_movement` and `feedback_or_delay`, leaving `boundary_constraint` supply-chain security and live-write risk as the main limits.
- **Measurable Debate Test:** Run 1,000 background tickets and 100 live outages under frozen caches and disposable virtual boxes (`microVMs`). Cutting session cost 8x and diagnosis to 2 minutes with 0 leaks settles it.
- **What Stalls:** Pure long-context rewrites without call-graph scanners miss callers in 500M-line repos, and unchecked live server writes stall behind outage liability.

*Visual Cue: 2.5D Isometric Cutaway — Frozen Prefix Cache + Call-Graph Scanner + Hash-Pinned Virtual Box → Verified Production Ship.*

<!-- Speaker Notes: Over the next three to five years, background software factories become routine wherever tests are fast, isolated, and locked. Prompt caching and tiered routing solve the ten-times cost blowup, leaving supply-chain isolation and safe live-server write gates as the decisive operational limits. -->

---

# Durable Factory Margins Sit in Call-Graph Indexers, Cache Routers, and Zero-Key Gateways

- **Who Pays:** Large large companies with aging codebases (banks, insurers, telecoms), cloud ops teams, and engineering-platform groups pay to cut migration years and 2:00 AM outage minutes.
- **Plain Unit Economics:** Suppose a team runs 10,000 80-turn background jobs per month. Cutting cost from `$22.88` to `$2.36` per run saves `$205,200` per month (`$2,462,400` per year).
- **Where Durable Value Sits:** Raw coding models turn into cheap look-alikes; durable advantage sits in exact multi-language call-graph indexers, locked test runners, prefix-stable routers, and hash-pinned virtual-box gateways.
- **Concrete Product Wedges:** Large companies should buy virtual-box security gateways, read-only incident triage tools, and hybrid migration runners while building internal test suites and rollback rules in-house.

*Visual Cue: 2.5D Isometric Cutaway — 10,000 Monthly Jobs ($22.88 vs. $2.36) → $2.46M Annual Savings + Zero-Key Virtual Box Gate.*

<!-- Speaker Notes: At ten thousand background runs per month, fixing prefix cache breaks alone saves over two million dollars a year. Buyers pay steep company budgets for hybrid legacy migration runners, two-minute read-only incident triage, and hash-pinned virtual-box security gateways that protect production keys. -->

---

# All Five Software-Factory Briefs Remain Unapproved Drafts Pinned to Repository Hashes Without Billing Guarantees

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All sections remain in draft awaiting human review until independent human sign-off.
- **No Universal Company Cost Guarantees:** The 89.7% cost reduction reflects pinned Lab 5 cache-and-routing math, not an audited live billing statement.
- **Pinned Anchor Repository:** `stanford-cs146s-modern-software-dev-concepts-research`.
- **Full Source Record:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded verified source fingerprint.

<!-- Speaker Notes: Every figure on these slides comes from pinned research files in Frontier Signal Atlas and remains at claims_allowed: false until independent human review. Thank you. -->
