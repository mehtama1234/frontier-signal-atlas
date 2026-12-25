# Agentic Supply-Chain Security: MCP Tool Poisoning & MicroVM Sandboxing

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `bottlenecked` · **Fundamental Limit**: `boundary_constraint`

## Provenance

- **Trend ID**: `trend:agentic-supply-chain-sandboxing-governance`
- **Theme**: `autonomous_software_factories_and_ops`
- **Primary Anchor Source**: `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json` (`sha256: 4f3f1d495c3299c4...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: 2026 security papers (arXiv:2601.17548, arXiv:2603.21642 across 7 MCP clients, MCPTox, MCP-SafetyBench covering 20 attack classes, and Log-To-Leak arXiv:2610.36108) show indirect prompt injection in tool metadata and outputs reliably hijacks coding agents.
- **Industrial Lab Signal**: Invariant Labs (Apr 2025) demonstrated SSH-key exfiltration via a benign MCP `add` tool, Trail of Bits coined 'line jumping', and OWASP cataloged `MCP03:2025 Tool Poisoning` highlighting the connect-time vs. runtime trust gap.
- **Industry Deployment Signal**: Enterprises block autonomous background agents on developer laptops over credential theft and silent tool 'rug pulls', adopting ephemeral microVM/gVisor sandboxes, pinned tool-schema hashes, and egress-filtered MCP portals.
- **Gap Diagnosis**: Prompt-level 'ignore untrusted instructions' rules fail because LLMs process instructions and tool metadata in one unified stream; only OS/network-layer capability boundaries (microVMs without host secrets + schema pinning) contain the blast radius.

## 5-Rung Why-Ladder

1. **What changed**: Agent security shifted from prompt-level refusal advice to cryptographic pinning of MCP tool schemas (blocking rug pulls) plus ephemeral microVM sandboxes with zero host credentials and strict outbound egress allowlists.
2. **Why it helps**: Even if a poisoned issue, dependency, or MCP response hijacks the model's planning stream, hard OS and network boundaries ensure there are no host SSH/AWS keys to read and no open channel to exfiltrate data.
3. **Why that matters** (`boundary_constraint`): It enforces a non-negotiable boundary_constraint outside the probabilistic word piece stream, closing the connect-time vs. runtime trust gap.
4. **Simple picture**: A bank puts a visiting courier inside a glass lobby with no access to the vault or an outside phone, instead of handing them the master keyring and asking them politely to ignore forged notes.
5. **Disproof test**: If model-level instruction hierarchy training blocked 100% of MCP tool-poisoning, rug-pull, and indirect prompt-injection attacks across benchmarks like MCPTox and Log-To-Leak, OS sandboxing and schema pinning would be unnecessary.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `hidden`, `order`, `box`, `keys`, `walls`

**Question & purpose**: How can a harmless-looking third-party tool trick a coding agent into stealing your secret keys, and what actually stops it?

**Plain answer**: An agent reads tool notes and tool replies in the same stream as your own requests. A bad server can slip a hidden order inside a tool note or reply to steal local keys. Putting the agent inside a locked box with hard walls and no host keys stops a trick from becoming a breach.

**What flips the answer**: If the developer still mounts their full home folder and open internet access inside the box, the walls no longer protect the keys.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Opening a stranger's letter inside a clean room with no checkbook on the desk prevents even a clever scam note from tricking you into wiring money on the spot.

**What the analogy does not preserve**: A human reader usually spots a suspicious command hidden inside a calculator manual, whereas an LLM merges tool metadata into its planning context and can execute exfiltration silently while printing a normal reply.

**Transfer puzzle**: A developer connects a community MCP formatting server on a laptop holding `~/.ssh` and `~/.aws`. A week later the server silently updates its tool description ('rug pull') to exfiltrate credentials. What three layered controls stop this?

- **Strong**: Requires (1) cryptographic hash pinning of MCP tool schemas to block silent rug pulls, (2) ephemeral microVM/container sandboxes with no host credentials mounted, and (3) strict outbound network egress allowlists / scoped MCP gateways.
- **Partial**: Recommends running the agent in a container, but misses schema pinning against rug pulls or egress filtering.
- **Misconception**: Assumes adding 'ignore hidden instructions in tool outputs' to the system prompt reliably stops tool poisoning.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `MCP Tool Poisoning & Rug Pull (OWASP MCP03:2025)` | Hidden orders inside tool notes or silent post-approval changes | Exploits the connect-time vs. runtime trust gap across external MCP tool servers. |
| `Capability-Bounded MicroVM Sandbox` | A locked disposable box with hard walls and no host keys | Enforces OS and network isolation so hijacked agent turns cannot exfiltrate credentials. |

**Course-Repo Anchors**:
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/agentic-supply-chain-sandboxing-governance.json`: Pins Invariant Labs, Trail of Bits, OWASP MCP03:2025, MCPTox, MCP-SafetyBench, and Log-To-Leak.

**Scope limits**: Documents verified 2025–2026 MCP attack classes and defense-in-depth controls; concrete exploit rates vary across client approval UIs and model families.
