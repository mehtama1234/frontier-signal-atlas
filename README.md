# Frontier Signal Atlas

A first-principles map of where modern AI works and where six hard physical and logical limits stop it — connecting **Academia**, **Industrial Research Labs**, and **Industry Practice** back to foundational course proofs.

## What Is Inside

- **First-Principles Course Graph** (`data/course-graph.json`): Evidence-pinned Why-Ladder and plain-language study briefs harvested from sibling university course repositories and indexed by the **six fundamental limits** (information, waiting or movement, feedback or delay, sample support, boundary constraint, and incentive or proxy gap).
- **Cross-Cutting Themes & Three-Lens Trend Briefs** (`data/taxonomy.json`, `analysis/trends/`): Validated by `scripts/trend_gate.py` (Academia · Industrial Lab · Industry · Gap Diagnosis + 5-Rung Why-Ladder + 3-Layer plain language + SHA-256 provenance), including end-to-end World Models & Control coverage spanning mechanisms, production verticals (Waymo World Model / Genie 3, NVIDIA Cosmos, Wayve GAIA, DeepMind GenCast, AIDO Cell, CWM/WorldCoder), and physics/control evaluation (WorldMark, Physics-IQ Verified, WorldModelBench, WorldScore).
- **End-to-End World Models Radar** (`site/world-models.html`): Single cockpit view unifying world-model themes, three-lens trends, live evidence signals, and collision bets.
- **Meaning-Review & Recall-First Workbench** (`site/workbench.html`, `scripts/review_ledger.py`, `data/review-ledger.json`): Hidden-rubric transfer puzzle attempts, `Accept / Revise / Reject` human review decisions, spaced-revisit queue (`+3d / +14d / +45d`), and CLI export.
- **Live Evidence & Falsification Watchlist** (`site/watchlist.html`, `site/digest.html`, `scripts/signal_cli.py`, `data/signal-ledger.json`): Append-only pinned evidence signals (`baseline | strengthens | weakens | triggers_disproof`) and executive digest.
- **Zero-GPU Interactive Micro-Labs** (`site/labs.html`, `site/labs.js`, embedded in `site/trends/*.html`): Pure JS + SVG live simulators demonstrating each theme's `answer_changing_condition` and `disproof_test`.
- **Limit-Collision Radar & Bet Memos** (`site/opportunities.html`, `analysis/bets/`, `scripts/bet_gate.py`): Structured research and product bet memos crossing colliding fundamental limits with bounding course theorems, two-week prototypes, and explicit kill criteria.

## Workflow & Validation

```bash
python3 scripts/harvest_courses.py          # Refresh the course graph (needs the sibling course repos checked out)
python3 scripts/validate_all.py             # Validate trends, signals, review ledger, bets, and rebuild site/
python3 scripts/e2e_site.py                 # Playwright desktop+mobile interactive E2E test
python3 scripts/review_ledger.py status     # Check human Meaning Review progress
python3 scripts/signal_cli.py add ...       # Append a new pinned evidence signal
```

### Propose Meaning Review ledger changes

The Atlas API keeps ledger export read-only. Create a durable proposal with `POST /api/v1/atlas/reviews/proposals`, then save the proposal response from `GET /api/v1/atlas/reviews/proposals/{id}` as JSON. Validate it in an isolated detached worktree first:

```sh
python3 scripts/publish_review_ledger_proposal.py /path/to/proposal.json
```

The default run is a dry run: it verifies proposal hashes, validates the ledger, regenerates and validates the static site, and refuses changes outside `data/review-ledger.json` and `site/`. To push the deterministic proposal branch and open or reuse a PR, run:

```sh
python3 scripts/publish_review_ledger_proposal.py /path/to/proposal.json --publish
```

Publication requires `origin` to still point at the proposal’s recorded base revision and an authenticated `gh` CLI. A stale base or an existing proposal branch with different content stops the publisher. It never pushes to `main` or merges a pull request.

After opening or reusing a PR, the publisher can append that result to Atlas’s immutable proposal event history. This requires a signed curator token in `ATLAS_PUBLICATION_AUTHORIZATION` and an explicit API origin; the default dry run does not contact Atlas:

```sh
ATLAS_PUBLICATION_AUTHORIZATION="Bearer $ATLAS_CURATOR_TOKEN" \
  python3 scripts/publish_review_ledger_proposal.py /path/to/proposal.json \
  --publish --record-outcome --atlas-api https://atlas.example
```

The event records the signed reporting subject and is labeled `operator_reported`; it does not independently verify that GitHub created the PR. Subsequent check results can be appended to `POST /api/v1/atlas/reviews/proposals/{id}/events` as `checks_observed` events. Those assertions are also operator-reported, tied to the recorded PR URL and commit, and do not certify CI unless separately verified from GitHub. Event history is available from `GET /api/v1/atlas/reviews/proposals/{id}/events`.

To independently verify a recorded PR against GitHub’s public API, append `{"event_type":"github_checks_verified","idempotency_key":"<unique snapshot key>"}` to the same events endpoint. Atlas validates the repository, open PR state, deterministic head branch, exact proposal base/head commits, and captures check runs plus commit statuses. These snapshots are labeled `github_api_verified`; requests are bounded to three seconds each, 100 check runs/statuses, and 1 MB per response. Public API rate limits or incomplete pages return an unavailable response; callers must retry with a new idempotency key to capture a later snapshot. A verified check snapshot is still time-scoped and does not merge the PR or promote claims.
