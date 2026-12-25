# Context Engineering, Spec-Driven Dev & Authority Maps

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `information`

## Provenance

- **Trend ID**: `trend:context-engineering-authority-maps`
- **Theme**: `ai_native_software_engineering`
- **Primary Anchor Source**: `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json` (`sha256: 59a95f9eb00f81f7...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Coursework in CS146S Fall 2026 (Weeks 2, 4, 6) classifies context degradation into four distinct failure modes—poisoning, distraction, confusion, and conflict—and constructs Switchyard to test how stale AGENTS.md rules actively sabotage agents.
- **Industrial Lab Signal**: Agent builders (Cognition, Anthropic, Basis) promote concise repo context files (~1 page), executable specs (RePPIT), and explicit Authority Maps ranking accepted ADRs and schemas above prose summaries.
- **Industry Deployment Signal**: Real production repositories accumulate years of stale READMEs, outdated wiki pages, and superseded conventions; teams adopting AGENTS.md often copy generic 400-line rules that drift out of sync within weeks.
- **Gap Diagnosis**: Teams assume adding an AGENTS.md file automatically fixes context errors, yet CS146S Week 6's Switchyard codebase proves the opposite: when AGENTS.md claims 'at-most-once' and 'API assigns IDs' while accepted ADR-0009/0008 require 'at-least-once' and 'router assigns IDs', an unranked root file becomes an active context-poisoning vector.

## 5-Rung Why-Ladder

1. **What changed**: Engineering workflows shifted from ad-hoc chat prompts and unverified root READMEs to spec-driven development plus explicit Authority Maps that rank runtime contracts, tests, and dated accepted ADRs above prose summaries.
2. **Why it helps**: Naming which artifact wins when documents disagree stops the agent from obeying stale instructions, while short one-page specs lock constraints and non-goals before multi-file generation starts.
3. **Why that matters** (`information`): It resolves the information limit of contradictory context: without an explicit precedence rule, an agent treats a prominent stale instruction file as ground truth.
4. **Simple picture**: A hospital posts one clear rule on every chart rack: a signed doctor's order from today always overrides last week's printed handover sheet.
5. **Disproof test**: If coding agents reliably ignored stale AGENTS.md rules in favor of newer ADRs without an Authority Map, or if bare prompts matched one-page specs in architectural consistency, explicit authority hierarchies and specs would be redundant.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `stale`, `clash`, `rank`, `plan`, `truth`

**Question & purpose**: When two files in a real codebase give opposite rules, why does a coding helper often obey the wrong one?

**Plain answer**: Every aging project holds stale notes that no one cleaned up. When a top-level guide and a newer decision record clash, a helper trusts whichever file sits first in view. Setting a clear rank of truth and a short plan up front stops the helper from building on old rules.

**What flips the answer**: If the human team itself has not agreed which document is current, no ranking rule can resolve the clash until someone settles and prunes the stale rule.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A construction crew checks the dated change order signed this morning before cutting beams, rather than trusting the original design plan printed months earlier.

**What the analogy does not preserve**: Experienced builders know instinctively to check dated change orders first, whereas a coding agent loads root AGENTS.md automatically and treats its imperative rules as binding unless told how to verify conflicts.

**Transfer puzzle**: A payments service has a root AGENTS.md forbidding webhook retries, a README listing four retry delays, and a dated accepted ADR switching to six retries after merchant complaints. An agent deletes retry logic. What failed and how do you fix the repo permanently?

- **Strong**: Diagnoses stale-doc context conflict, introduces an explicit Authority Map ranking active contracts/tests and dated accepted ADRs above prose guides, and prunes or updates the stale AGENTS.md rule.
- **Partial**: Fixes the stale line in AGENTS.md, but fails to establish a general source-of-truth precedence rule for future drift.
- **Misconception**: Assumes AGENTS.md should always take precedence because it was written specifically for coding agents.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Authority Map` | Explicit rank telling the helper which file holds current truth | Ranks executable tests, schemas, and dated accepted ADRs ahead of stale READMEs or legacy summaries. |
| `Context Conflict & Poisoning` | Clashing or wrong notes that stay in view and steer edits wrong | Directly demonstrated in Switchyard (week6/app/AGENTS.md vs. docs/adr/0009-at-least-once-delivery.md). |

**Course-Repo Anchors**:
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json`: Pins Switchyard's exact AGENTS.md vs. ADR-0008/0009 contradictions.
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/four-context-failure-modes.json`: Pins poisoning, distraction, confusion, and conflict diagnosis.

**Scope limits**: Directly verified in Switchyard (week6/app/) and deterministic Lab 1 (13.6% vs. 90.8% accuracy at 30 distracting files); real-world conflict rates vary with codebase age and doc hygiene.
