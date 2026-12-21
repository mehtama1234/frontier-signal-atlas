# Digital, Code & Executable World Models for Reasoning Agents

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `emerging` · **Fundamental Limit**: `incentive_or_proxy_gap`

## Provenance

- **Trend ID**: `trend:digital-code-and-agentic-world-models`
- **Theme**: `world_models_industrial_verticals`
- **Primary Anchor Source**: `upenn-cis6280-world-models-concepts-research/analysis/why-ladder/l19-llms-code-executable-world-models.json` (`sha256: 81a2757840a207f8...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Recent LLM-agent research decomposes language models across four world-model roles—state inference, policy, transition prediction, and reward evaluation—showing that verbal chain-of-thought self-evaluation suffers from systematic blind spots unless grounded in executable code or external counterexample checks (WorldCoder, RAP, CWM).
- **Industrial Lab Signal**: Labs train execution-trace models (such as CWM 32B) and code-synthesizing world models that write explicit Python transition simulators, revise them on observed counterexamples, and run tree search inside deterministic sandboxes before touching real software or robot APIs.
- **Industry Deployment Signal**: Coding, browser, and enterprise workflow agents achieve high reliability in reversible, test-verifiable software sandboxes (git repos, containers, unit tests), yet break down in open-ended enterprise workflows where internal state transitions are undocumented and self-judging agents hallucinate task completion.
- **Gap Diagnosis**: Asking an LLM to simulate complex state transitions purely in prose turns every step-by-step trial into an unchecked proxy guess, whereas compiling the agent's beliefs into executable code exposes exact counterexamples—but only in domains whose rules can be cleanly formalized.

## 5-Rung Why-Ladder

1. **What changed**: Instead of letting a language agent hallucinate future environment outcomes in free-form text or grade its own plans, executable world-model systems synthesize explicit code transitions (or train on execution traces) and revise the model whenever real environment feedback produces a counterexample.
2. **Why it helps**: Running an explicit code transition inside a deterministic interpreter catches logical contradictions, state-tracking slips, and invalid actions immediately rather than letting plausible-sounding prose hide a broken mental model.
3. **Why that matters** (`incentive_or_proxy_gap`): Self-evaluation in natural language creates a severe proxy gap: fluent explanations sound convincing even when the predicted next state violates the true rules of the environment.
4. **Simple picture**: Picture checking a tax return by writing a small spreadsheet formula instead of eyeballing a paragraph of math: the moment a real receipt disagrees with the formula, you see the exact bug and fix the rule.
5. **Disproof test**: If an agent that compiles and revises executable world-model code fails to catch state-transition bugs more often than a pure prose chain-of-thought planner on multi-step puzzle or software tasks, then executable grounding is not closing the self-evaluation gap.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `story`, `code`, `check`, `bug`, `rule`, `plan`

**Question & purpose**: Why do language agents often talk themselves into wrong plans, and how does turning their beliefs into runnable code fix it?

**Plain answer**: When a language agent predicts what will happen next as a plain text story, a smooth sentence can hide a broken rule. Worse, if the same agent grades its own story, it rarely spots its own mistake. Writing its mental model down as runnable code changes the game. Every step of a plan can be tested against strict rules before acting in the real world. Whenever real feedback disagrees with the code, the mismatch pinpoints the exact bug so the agent can repair its rule.

**What flips the answer**: This code check stops helping when the real world is messy and unwritten, like human office politics or soft fabrics that cannot be captured in clean rules.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Debugging a board-game strategy by playing it out on an actual board with rule checks, instead of arguing in your head about whether a five-move combo is legal.

**What the analogy does not preserve**: A board game has a fixed, complete rulebook known upfront, whereas an executable code world model like WorldCoder must infer missing rules iteratively from sparse counterexamples while still risking an incomplete model.

**Transfer puzzle**: An enterprise IT agent manages cloud billing permissions. Currently it drafts a step-by-step text explanation of what each API call will change and asks a second prompt to approve the plan, yet it still causes silent permission lockouts. Propose a world-model upgrade that closes this self-approval gap.

- **Strong**: Diagnoses the natural-language self-evaluation proxy gap and proposes an executable state-transition model (a local policy/permission sandbox or synthesized state-machine code) that simulates exact permission diffs before live execution and revises its rules on any dry-run counterexample.
- **Partial**: Suggests adding a dry-run test or stricter prompt rubric, but does not connect fluent text self-approval to the structural proxy gap of unexecuted transition models.
- **Misconception**: Recommends simply prompting the same language model to double-check its text reasoning more carefully without external executable verification.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Executable Code World Model (WorldCoder)` | Writing environment rules as runnable code and fixing bugs on counterexamples | Synthesizes Python transition/reward programs from interaction data and refines them whenever predicted states disagree with observed outcomes. |
| `Execution-Trace World Modeling (CWM)` | Training a model on real step-by-step program runs rather than static text | Grounds code and state-transition prediction in observed interpreter traces so reasoning aligns with real execution semantics. |
| `Self-Evaluation Proxy Gap` | A fluent text story hiding a broken rule when the agent grades itself | Failure mode where LLM reward or transition judges reward plausibility rather than true environment validity. |

**Course-Repo Anchors**:
- `upenn-cis6280-world-models-concepts-research` — `analysis/why-ladder/l19-llms-code-executable-world-models.json`: Analyzes LLMs across four world-model roles (state, policy, transition, evaluation), CWM 32B, WorldCoder, and reward-proxy failures.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/verifier_selection_gap.json`: Quantifies how imperfect proxy verifiers degrade test-time search and self-improvement.

**Scope limits**: Anchor CIS 6280 Lecture 19 grounds executable code world models in discrete/programmatic domains (WorldCoder, CWM 32B, General Game Playing), noting that continuous unstructured physical environments still require learned perceptual simulators.
