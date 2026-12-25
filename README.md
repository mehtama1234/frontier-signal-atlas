# Frontier Signal Atlas

**Why impressive AI demos stall in real work — and the six physical, mathematical, and human walls that actually fix them.**

Frontier Signal Atlas connects **academic theory**, **research lab breakthroughs**, and **real-world deployment failures** back to first-principles university foundations. Every briefing is written in plain everyday words, cites verified primary sources, and names the exact disproof test that would falsify its core claim.

## What You Can Explore

- **Six-Wall Whitepapers & Conference Decks** (`whitepapers/`, `decks/`, `site/whitepapers.html`, `site/decks.html`): Plain-language deep dives explaining why chips stall on memory wires, why extra thinking time backfires without exact checks, why polite assistants leak data without hard tool locks, why realistic video is not physics, and why logging failed lab runs beats scraping more published wins.
- **First-Principles Course Library** (`site/course-bridge.html`, `site/graph.html`): Trace any modern AI failure mode straight back to the underlying mathematics, physics, control theory, or systems law that explains it.
- **World Models & Physical AI Radar** (`site/world-models.html`): Separates smooth video demos from real 3D contact control, weather, biology, and autonomous driving deployments.
- **Reproducible Laptop Proof Demos** (`site/labs.html`, `site/prototypes.html`): Pure Python and browser experiments anyone can run without a GPU to watch each failure mode — and its fix — happen live.
- **Startups, Patents & Collision Bets** (`site/startup-landscape.html`, `site/opportunities.html`): Maps where two hard limits collide, where patent walls are dense versus open, and which architecture shifts create durable products.
- **Human Review Workbench & Live Signal Watchlist** (`site/workbench.html`, `site/watchlist.html`): Every draft stays at `claims_allowed: false` until an independent human reviewer verifies the reasoning and disproof criteria.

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
