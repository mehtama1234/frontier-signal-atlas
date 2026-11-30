# Frontier Signal Desk v2 (`frontier-signal-atlas`)

Cross-domain **Themes, Subthemes & Frontier Trends Decision Engine** connecting **Academia**, **Industrial Research Labs**, and **Industry Practice** back to first-principles foundations across 10 course repositories.

## What Is Inside (v2)

- **10-Repo First-Principles Graph** (`data/course-graph.json`): 343 harvested Why-Ladder & MML packets across 10 sibling course repos, indexed by the **6 fundamental limits**.
- **6 Cross-Cutting Themes × 18 3-Lens Trend Briefs** (`data/taxonomy.json`, `analysis/trends/`): Validated by `scripts/trend_gate.py` (Academia · Industrial Lab · Industry · Gap Diagnosis + 5-Rung Why-Ladder + 3-Layer MML + SHA-256 provenance).
- **Module 1 — Meaning-Review & Recall-First Workbench** (`site/workbench.html`, `scripts/review_ledger.py`, `data/review-ledger.json`): Hidden-rubric transfer puzzle attempts, `Accept / Revise / Reject` review decisions, spaced-revisit queue (`+3d / +14d / +45d`), and CLI export.
- **Module 2 — Live Evidence & Falsification Watchlist** (`site/watchlist.html`, `site/digest.html`, `scripts/signal_cli.py`, `data/signal-ledger.json`): Append-only pinned signal timeline (`baseline | strengthens | weakens | triggers_disproof`) and executive digest.
- **Module 3 — 6 Zero-GPU Interactive Micro-Labs** (`site/labs.html`, `site/labs.js`, embedded in `site/trends/*.html`): Pure JS + SVG live simulators (one per theme) demonstrating each theme's `answer_changing_condition` and `disproof_test`.
- **Module 4 — 6×6 Limit-Collision Radar & Bet Memos** (`site/opportunities.html`, `analysis/bets/`, `scripts/bet_gate.py`): 6 structured Research/Product Bet Memos crossing colliding fundamental limits with bounding course theorems, 2-week prototypes, and explicit kill criteria.

## Workflow & Validation

```bash
python3 scripts/harvest_courses.py          # Refresh 10-repo course graph
python3 scripts/validate_all.py             # Validate trends, signals, review ledger, bets, and rebuild site/
python3 scripts/e2e_site.py                 # Playwright desktop+mobile interactive E2E test
python3 scripts/review_ledger.py status     # Check human Meaning Review progress
python3 scripts/signal_cli.py add ...       # Append a new pinned evidence signal
```
