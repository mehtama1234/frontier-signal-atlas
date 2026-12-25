# Large-Scale Legacy Migrations: Hybrid AST Discovery + LLM Transformation

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `information`

## Provenance

- **Trend ID**: `trend:large-scale-legacy-migration-codebase-indexing`
- **Theme**: `autonomous_software_factories_and_ops`
- **Primary Anchor Source**: `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json` (`sha256: 3281281f500e9b0f...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Software-engineering research (Google ACM FSE 2025, arXiv:2504.09691) demonstrates that pairing static change-location discovery with LLM edits scales to 500M+ LOC codebases where pure long-context agents fail.
- **Industrial Lab Signal**: Google's year-long Ads migration study (39 migrations, 595 CLs, 93,574 edits) generated 74.45% of code changes and 69.46% of edits via LLMs, cutting total migration time by ~50%.
- **Industry Deployment Signal**: Enterprise teams at Stripe (10k-LOC Scala-to-Java in 4 days) and Uber (Java-to-Kotlin timeline halved from 8 to 4 years) converge on hybrid AST + LLM + compiler/test pipelines rather than end-to-end autonomous rewrites.
- **Gap Diagnosis**: Hype around 1M-word piece context windows tempts teams to point pure LLM agents at legacy monorepos, yet production migrations consistently show deterministic static analysis is required for 100% call-site recall while LLMs shine on localized idiomatic rewrites.

## 5-Rung Why-Ladder

1. **What changed**: Large-scale migration tooling decoupled target finding (deterministic AST and call-graph discovery) from local rewriting (LLM transformation) and verification (compiler + test suites).
2. **Why it helps**: Static analysis enumerates every affected symbol across hundreds of millions of lines with zero missed callers, while the LLM handles messy local idioms that rigid codemods cannot express.
3. **Why that matters** (`information`): It overcomes the information limit of giant legacy codebases: no context window can safely hold 500M lines, and probabilistic search misses subtle cross-repo dependencies.
4. **Simple picture**: A city upgrading 10,000 buried water meters uses an exact utility map to pinpoint every pipe before sending skilled plumbers to adapt each quirky basement fitting.
5. **Disproof test**: If a pure long-context LLM without deterministic AST/call-graph discovery matched hybrid AST+LLM pipelines in recall, build-pass rate, and migration speed on a 100M+ LOC monorepo, deterministic discovery would be unnecessary.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `map`, `find`, `local`, `check`, `half`

**Question & purpose**: Why do giant code migrations fail when handed to an AI alone, yet finish twice as fast with a hybrid tool?

**Plain answer**: An AI alone cannot reliably find every hidden reference across millions of lines of old code. Using a strict code map to find each exact spot, letting the helper rewrite that local piece, and running the build check cuts total migration time roughly in half.

**What flips the answer**: If the legacy language lacks reliable static analysis or working automated tests, deterministic discovery and validation break down and humans must inspect far more sites by hand.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Updating a legal clause across 5,000 contracts works best when exact database search pulls every matching paragraph before a lawyer rewords each one cleanly.

**What the analogy does not preserve**: Contracts lack a compiler that immediately flags broken cross-file types, whereas software migrations depend on automated build and test checks after every generated changelist.

**Transfer puzzle**: A company must migrate 1,200 microservices off an old logging library. Pointing a coding agent at the monorepo root misses 30% of callers and breaks builds. How should they architect the migration?

- **Strong**: Uses deterministic AST/call-graph discovery to enumerate every call site, sends localized slices to the LLM for idiomatic rewrites, and gates every changelist with automated build/test checks.
- **Partial**: Splits the work service by service, but still relies on the LLM to search for callers instead of deterministic static discovery.
- **Misconception**: Assumes a 1M-word piece context window lets the LLM scan and migrate all 1,200 services reliably in one pass.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Hybrid AST + LLM Migration` | Strict code map to find spots, helper to rewrite each local piece | Architecture proven in Google's ACM FSE 2025 study (74.45% of changes LLM-generated, ~50% time reduction). |
| `Change-Location Discovery` | Finding every single affected reference with zero misses | Deterministic static analysis pass that prevents silent partial migrations. |

**Course-Repo Anchors**:
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/large-scale-legacy-migration-codebase-indexing.json`: Pins Google ACM FSE 2025 (arXiv:2504.09691) plus Stripe and Uber hybrid migration case studies.

**Scope limits**: Google's 50% time reduction comes from 39 structured migrations inside Google's strongly tested monorepo; dynamic or untested legacy repos see higher manual verification costs.
