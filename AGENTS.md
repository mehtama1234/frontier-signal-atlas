# Agent Working Standard: Frontier Signal Atlas (3-Lens + Why-Ladder + MML)

All theme, subtheme, and trend briefs in `frontier-signal-atlas` MUST follow the **Plain-Language & First-Principles Standard** extended with **3-Lens Triangulation** (`Academia`, `Industrial Lab`, `Industry`).

## 1. Evidence Pinning & Review Gate
- Every trend packet in `analysis/trends/<slug>.json` MUST pin at least one real inspected source (`source_repo`, `source_path`, `source_sha256`, `inspection_scope`).
- Never invent benchmark numbers, paper titles, or unverified claims.
- Keep `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` on every draft until a human completes Meaning Review (`Accept / Revise / Reject`).

## 2. Three-Lens Triangulation (No Mixing Hype With Reality)
Every trend MUST separate:
1. **`academia_signal`** — Theorem, negative result, or formal boundary that sharpens what is possible.
2. **`industrial_lab_signal`** — Scaling, architecture, verifier, or data recipe moving the frontier in research labs.
3. **`industry_signal`** — Production deployment reality (latency, cost, reliability, incentives, and where it currently breaks).
4. **`gap_diagnosis`** — Explicit tension between what labs/industry are shipping and what first-principles theory warns.

## 3. 5-Rung Why-Ladder (Down to the 6 Fundamental Limits)
Every trend must bottom out in one of the **6 fundamental limits**:
`information`, `waiting_or_movement`, `feedback_or_delay`, `sample_support`, `boundary_constraint`, or `incentive_or_proxy_gap`.
- `why_it_helps` MUST NOT use circular result-words (*more robust, more efficient, works better, better performance, higher accuracy, more scalable*).
- `disproof_test` MUST name an observable condition or experiment that would falsify or plateau the trend.

## 4. MML 3-Layer Plain Language (Everyday Words First)
- **Layer 1**: 4–6 declared `everyday_words` (all actually used in Layer 1 prose), zero technical jargon or marketing clichés, average sentence length `<= 26` words, explicit `answer_changing_condition`.
- **Layer 2**: Familiar everyday analogy + explicit `what_analogy_does_not_preserve` + unfamiliar transfer puzzle with `strong / partial / misconception` rubric.
- **Layer 3**: Anchored `precise_terms`, pinned `course_anchors` back to the first-principles course repositories (the course catalog; current count in `data/repo-counts.json`, key `course_constellation_repos`), and explicit `scope_limits`.

## 5. Validation Command
```bash
python3 scripts/validate_all.py
```
