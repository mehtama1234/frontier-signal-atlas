# Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `waiting_or_movement`

## Provenance

- **Trend ID**: `trend:agent-harness-skills-vs-mcp`
- **Theme**: `ai_native_software_engineering`
- **Primary Anchor Source**: `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json` (`sha256: 0f343391a961fc7a...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Systems and agent-evaluation courses (Stanford CS146S, CMU 11-768) show that agent reliability hinges on harness design—tool schemas, structured error recovery, and context budget—rather than base-model weights alone.
- **Industrial Lab Signal**: Labs and tool builders (Anthropic Claude Code, Cursor, agentskills.io) converged on lightweight on-demand SKILL.md folders plus deferred tool search after observing multi-MCP setups load 100+ tool schemas into every turn.
- **Industry Deployment Signal**: Production teams wrapping internal APIs via MCP hit severe word piece bloat, wrong-tool selection, and stalled sessions from raw JSON dumps, Python tracebacks, and interactive OAuth popups.
- **Gap Diagnosis**: Industry initially treated MCP as a universal plug-and-play bus by exposing raw vendor endpoints upfront; CS146S Weeks 1–3 and our deterministic lab show that loading 120 always-on schemas consumes 22,800 word pieces/turn vs. 3,780 word pieces with progressive-disclosure skills, forcing teams to separate ergonomic typed APIs from lazy-loaded procedural judgment.

## 5-Rung Why-Ladder

1. **What changed**: Coding agent harnesses shifted from loading dozens of verbose raw-API tool definitions upfront to pairing typed, minimal-output MCP tools with progressive-disclosure Agent Skills (SKILL.md) that stay tiny until triggered.
2. **Why it helps**: Keeping unused tool schemas and multi-page checklists out of default context eliminates recurring prompt-word piece overhead, lowers tool-selection crowding, and injects exact commands plus decision judgment only when a matching task arrives.
3. **Why that matters** (`waiting_or_movement`): It directly relieves the waiting_or_movement limit of finite context windows and attention budgets: every always-loaded schema pays a word piece latency and confusion tax on every single turn.
4. **Simple picture**: A paramedic carries a small pocket index card of emergencies and opens the heavy trauma binder to one exact page only after seeing the specific injury.
5. **Disproof test**: If loading 100+ raw MCP tool schemas and full runbooks on every turn produced no measurable increase in word piece latency, cost, or wrong-tool selection compared with lazy-loaded skills, progressive disclosure would fail to justify its trigger-testing overhead.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `space`, `crowded`, `trigger`, `short`, `choice`

**Question & purpose**: Why does giving a coding helper fewer tools up front make it pick the right tool and finish faster?

**Plain answer**: Every tool description you load up front fills limited working space on every turn. When that space gets crowded, the helper slows down and makes the wrong choice. Keeping only a short trigger line visible until a matching job arrives keeps the desk clear.

**What flips the answer**: If the short trigger line is written poorly, the helper either misses the right skill or triggers it on near-miss tasks where it does not belong.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A pilot keeps emergency checklists in a tabbed cockpit binder rather than taping every emergency page across the windshield during normal flight.

**What the analogy does not preserve**: A human pilot pulls a specific tab deliberately by hand, whereas an AI agent matches natural-language prompts against short skill descriptions and therefore requires testing both positive triggers and near-miss negative prompts.

**Transfer puzzle**: A platform team connects 14 internal MCP servers (110 tools total) to its coding assistant. Response latency doubles and the assistant keeps calling the wrong billing tool. How should they redesign the tool and workflow surface?

- **Strong**: Separates typed, shaped MCP endpoints from progressive-disclosure SKILL.md workflows so only concise triggers stay in default context, prunes raw JSON outputs, and validates skill descriptions with positive and near-miss trigger tests.
- **Partial**: Recommends removing unused MCP servers to cut word piece count, but misses progressive-disclosure skills and structured error/schema ergonomics.
- **Misconception**: Assumes upgrading to a larger context window eliminates tool-selection crowding and schema word piece overhead.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Progressive-Disclosure Agent Skill (SKILL.md)` | Short trigger line kept visible, full checklist loaded on demand | Portable agentskills.io format that encodes repeatable decision judgment and exact commands without bloating baseline turns. |
| `MCP Agent Ergonomics` | Notched input shapes, trimmed replies, and clear error notes | Using typed Literal constraints, shaped payloads, structured retryable vs. fatal errors, write-tool brakes, and silent OAuth refresh. |

**Course-Repo Anchors**:
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json`: Pins CS146S Fall 2026 Week 3 skill-authoring rubric and near-miss trigger testing.
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/mcp-tool-ergonomics-and-oauth.json`: Pins CS146S Fall 2026 Week 2 MCP ergonomics and silent OAuth lifecycle contract.

**Scope limits**: Grounded in CS146S Fall 2026 Weeks 1–3 assignments and deterministic Lab 2 (22,800 vs. 3,780 word pieces at 120 capabilities); real latency savings depend on provider prompt-caching rules.
