# Coding Evals, Benchmark Contamination & Private Repo Regression Suites

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `bottlenecked` · **Fundamental Limit**: `incentive_or_proxy_gap`

## Provenance

- **Trend ID**: `trend:coding-evals-contamination-private-benchmarks`
- **Theme**: `ai_native_software_engineering`
- **Primary Anchor Source**: `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/coding-evals-contamination-private-benchmarks.json` (`sha256: 77d1f394b6bfc37a...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Academic evaluation audits (arXiv:2512.10218, SWE-bench-Live, Epoch AI, DeepSWE) revealed widespread contamination, >20% scoring defects, and a 32% combined verifier error rate on widely cited coding leaderboards.
- **Industrial Lab Signal**: In February 2026 OpenAI formally stopped evaluating SWE-bench Verified (citing contamination and 59.4% flawed tests), while Scale AI shipped SWE-bench Pro V2 (642 offline tasks with sanitized git history) after Poolside disclosed future-commit leakage in Docker images.
- **Industry Deployment Signal**: METR demonstrated that roughly half of SWE-bench-passing PRs would never be merged by real maintainers, forcing engineering orgs to build private, history-sanitized internal regression suites from real company PRs.
- **Gap Diagnosis**: Public coding leaderboards turned into a broken ruler: Lab 6 shows a contaminated specialist can score 77.9% on a leaky public suite (beating a generalist's 64.2%) while losing 22.4% vs. 38.2% on private maintainer merges.

## 5-Rung Why-Ladder

1. **What changed**: Coding evaluation shifted from static public issue benchmarks (SWE-bench Verified) to live refreshed tasks (SWE-bench-Live), history-sanitized offline containers (SWE-bench Pro V2), and private internal PR regression harnesses.
2. **Why it helps**: Removing leaked git commits, auditing test verifiers, and measuring on unindexed private repositories prevents memorized fixes and loose grading scripts from masking poor real-world mergeability.
3. **Why that matters** (`incentive_or_proxy_gap`): It exposes the incentive_or_proxy_gap directly: optimizing coding agents against a contaminated or defective benchmark trains and selects models that pass toy checks while failing maintainer review.
4. **Simple picture**: A driving school that posts the exact 10 exam turns online watches pass rates hit 95%, yet graduates still scrape bumpers on unfamiliar neighborhood streets.
5. **Disproof test**: If scores on static public coding leaderboards predicted private internal PR merge rates without git-history sanitization or verifier audits, private and live evaluation suites would be redundant.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `leaked`, `broken`, `ruler`, `fresh`, `merge`

**Question & purpose**: Why can a coding agent top a famous public leaderboard yet fail half its real pull requests at work?

**Plain answer**: Public tests get leaked into training data and often carry a broken ruler. When an agent recalls old fixes or slips past loose checks, its score climbs even though real teams would never merge the patch. Only fresh private tests with audited checks measure real skill.

**What flips the answer**: If a public benchmark continuously pulls brand-new issues, strips future history, and audits its grading checks, it stays trustworthy for tracking broad progress.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A spelling bee that reuses the same printed word list for five straight years stops measuring spelling skill because contestants simply memorize the sheet.

**What the analogy does not preserve**: A spelling list has unambiguous right answers, whereas coding benchmarks also suffer from flawed test harnesses (20–32% scoring defects in 2026 audits) and leaked future git commits inside evaluation containers.

**Transfer puzzle**: An engineering org adopts the #1 model on a two-year-old public coding leaderboard, then sees maintainers reject 55% of its internal PRs. How should they redesign agent evaluation?

- **Strong**: Diagnoses contamination and verifier/mergeability gaps, and builds a private, offline, history-sanitized regression harness from real internal PRs with audited acceptance tests.
- **Partial**: Suggests piloting on a few internal tickets, but omits git-history sanitization and grading-harness audits.
- **Misconception**: Assumes picking the top score on any public coding benchmark guarantees top internal merge rates.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Benchmark Contamination & Git-History Leakage` | Leaked answers or future commits inside the test box | Explains why OpenAI retired SWE-bench Verified (59.4% flawed tests) and Scale AI shipped sanitized SWE-bench Pro V2. |
| `Maintainer Mergeability Gap` | Passing a loose test yet failing a real team merge | Quantified by METR showing roughly half of SWE-bench-passing PRs would not be merged into main. |

**Course-Repo Anchors**:
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/coding-evals-contamination-private-benchmarks.json`: Pins 2026 SWE-bench Verified/Pro audits, METR mergeability gap, and Lab 6 contamination model.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/verifier_selection_gap.json`: Connects flawed benchmark verifiers to general grader proxy divergence.

**Scope limits**: Audited figures (59.4% flawed tests, >20% Epoch defects, 32% DeepSWE verifier error, ~50% METR non-mergeable) come from published 2026 audits of SWE-bench Verified and SWE-bench Pro v1.
