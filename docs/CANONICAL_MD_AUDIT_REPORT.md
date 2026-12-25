# Recursive First-Principles Markdown Audit Report

> **Review Gate:** `claims_allowed: false` · Generated automatically by `scripts/canonical_first_principles_md.py`.

## Before vs. After Deep Recursive Clean-Up

| Check | Before Recursive Audit | After Recursive Audit | Status |
| --- | ---: | ---: | --- |
| Canonical `.md` documents audited | 130 | 130 | PASS |
| Marketing clichés in visible prose | 0 | 0 | PASS |
| Circular why-words in visible prose | 0 | 0 | PASS |
| Unexplained jargon acronyms in visible prose | 45 | 0 | PASS |
| Deep technical jargon words in prose (18 terms) | 34 | 0 | PASS |
| Analogy / metaphor leaks in prose | 0 | 0 | PASS |
| Documents missing deep Why-Questions | 0 | 0 | PASS |

## Downstream Pull Pipeline
1. `python3 scripts/export_stage_distribution.py` pulls all 46 HTML decks & whitepapers in `site/stage/` and `platform/frontend/public/stage/` directly from `docs/stage/*.md`.
2. `python3 scripts/polish_flagship_editorial.py` syncs all 24 flagship decks, whitepapers, explorer, and handout with Sense-to-Silicon fonts, palette, and 2.5D hardware plates.
3. `python3 scripts/audit_public_editorial.py` and `python3 scripts/validate_site.py` verify 0 clichés, 0 unexplained acronyms, and 0 broken links.
