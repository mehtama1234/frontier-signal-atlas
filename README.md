# Frontier Signal Atlas

Cross-domain **Themes, Subthemes & Frontier Trends Atlas** connecting **Academia**, **Industrial Research Labs**, and **Industry Practice** back to first-principles foundations across 10 course repositories.

## What Is Inside

- **Cross-Repo Course Graph** (`data/course-graph.json`): Harvested from 10 first-principles course repositories (`mit-game-theory-concepts-research`, `rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `stanford-aa203-optimal-learning-control-concepts-research`, `stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, `eigensteve-concepts-research`, `lmu-physics-course-concepts-research`, `gravity-light-course-concepts-research`, `topology-geometry-course-concepts-research`) and indexed by the **6 fundamental limits**.
- **6 Cross-Cutting Themes × 18 Subthemes/Trends** (`data/taxonomy.json` & `analysis/trends/`): Each trend brief passes strict automated gates (`scripts/trend_gate.py`) enforcing:
  - 3-Lens Triangulation (`Academia` · `Industrial Lab` · `Industry` · `Gap Diagnosis`)
  - 5-Rung Why-Ladder bottoming out in one of the 6 fundamental limits
  - 3-Layer Mental-Model-Lab (MML) plain-language contract
  - Source SHA-256 pinning and `review_status: "draft_awaiting_meaning_review"` / `claims_allowed: false`
- **Static Editorial Signal Desk** (`site/`):
  - `site/index.html` — Theme & Trend Atlas with interactive Fundamental-Limit and Maturity filters
  - `site/matrix.html` — Academia vs. Industrial Lab vs. Industry Gap Matrix
  - `site/course-bridge.html` — Cross-Repo First-Principles Knowledge Graph
  - `site/trends/<slug>.html` — Deep editorial briefs for all 18 trends

## Workflow

```bash
python3 scripts/harvest_courses.py          # Refresh cross-repo graph when sibling repos are mounted
python3 scripts/trend_gate.py validate-all  # Validate all 18 trend packets (exit 0)
python3 scripts/trend_gate.py render-all    # Render Markdown briefs alongside JSON packets
python3 scripts/build_site.py               # Build static Signal Desk site/
python3 scripts/validate_all.py             # Run full validation suite (CI entrypoint)
```
