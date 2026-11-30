#!/usr/bin/env python3
"""Strict 3-Lens + 5-Rung Why-Ladder + 3-Layer MML validator & Markdown renderer for Frontier Signal Atlas."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ORG_ROOT = ROOT.parent
TRENDS_DIR = ROOT / "analysis" / "trends"

FUNDAMENTAL_LIMITS = {
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
}

VALID_MATURITY = {"emerging", "inflecting", "deploying", "bottlenecked"}
VALID_SCOPES = {"selected_sections_read", "complete_source_read", "unavailable"}

CIRCULAR_RESULT_WORDS = [
    "more robust",
    "more efficient",
    "works better",
    "better performance",
    "higher accuracy",
    "more scalable",
    "improves performance",
    "performs better",
    "outperforms",
]

MARKETING_CLICHES = [
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "state of the art",
    "holistic",
    "unlocks",
    "seamless",
    "game-changer",
    "game changer",
    "synergy",
    "cutting-edge",
    "cutting edge",
    "next-generation",
]

LAYER1_JARGON = [
    "manifold",
    "equivariance",
    "equivariant",
    "diffeomorphism",
    "homotopy",
    "cohomology",
    "homeomorphism",
    "hamiltonian",
    "lagrangian",
    "eigenvalue",
    "eigenvector",
    "koopman",
    "kalman",
    "bellman",
    "markov",
    "minimax",
    "subgame",
    "bayesian",
    "nash equilibrium",
    "equilibrium",
    "equilibria",
    "riemann",
    "geodesic",
    "covariant",
    "tensor",
    "stochastic",
    "asymptotic",
    "renormalization",
    "bifurcation",
    "isomorphism",
    "backpropagation",
    "gradient descent",
    "regularization",
    "kl divergence",
    "policy gradient",
    "lyapunov",
    "riccati",
    "hilbert space",
    "utility",
    "probability",
    "distribution",
    "matrix",
    "vector",
    "algorithm",
    "derivative",
    "payoff",
    "rlvr",
    "sindy",
]

FALSIFIER_CUES = [
    "if ",
    "when ",
    "whenever ",
    "would ",
    "falsif",
    "disprov",
    "fail",
    "break",
    "refut",
    "contradict",
    "violat",
    "test ",
    "show ",
    "observe ",
    "find ",
    "construct ",
    "watch ",
    "plateau",
    "stall",
    "drop",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def avg_sentence_words(text: str) -> float:
    sents = [p.strip() for p in re.split(r"[.!?]+(?:\s+|$)", text.strip()) if p.strip()]
    if not sents:
        return 0.0
    return sum(len(re.findall(r"[A-Za-z0-9'-]+", s)) for s in sents) / len(sents)


def contains_phrase(text: str, phrase: str) -> bool:
    return re.search(r"\b" + re.escape(phrase.lower()) + r"\b", text.lower()) is not None


def word_used_in_text(word: str, text_lower: str) -> bool:
    w = word.strip().lower()
    if not w:
        return False
    if w in text_lower:
        return True
    stem = w[:-1] if len(w) > 4 and w.endswith(("s", "e", "y")) else w
    return re.search(r"\b" + re.escape(stem) + r"[a-z]*\b", text_lower) is not None


def validate_packet(path: Path) -> list[str]:
    pkt: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []

    for f in ["id", "slug", "theme_id", "title", "source_repo", "source_path", "source_sha256"]:
        if not str(pkt.get(f, "")).strip():
            errors.append(f"{f}: required non-empty field")

    if pkt.get("maturity") not in VALID_MATURITY:
        errors.append(f"maturity: '{pkt.get('maturity')}' not in {sorted(VALID_MATURITY)}")
    if pkt.get("inspection_scope") not in VALID_SCOPES:
        errors.append(f"inspection_scope: invalid value '{pkt.get('inspection_scope')}'")
    if pkt.get("review_status") != "draft_awaiting_meaning_review":
        errors.append("review_status must remain 'draft_awaiting_meaning_review'")
    if pkt.get("claims_allowed") is not False:
        errors.append("claims_allowed must remain false")

    src_path = str(pkt.get("source_path", ""))
    if src_path.startswith(("/home/", "/Users/", "C:\\")):
        errors.append(f"source_path must be repo-relative, got '{src_path}'")
    else:
        sibling = ORG_ROOT / str(pkt.get("source_repo", "")) / src_path
        if sibling.exists() and sibling.is_file():
            actual = sha256_file(sibling)
            if pkt.get("source_sha256") != actual:
                errors.append(f"source_sha256 mismatch against mounted sibling repo ({actual[:12]}...)")

    # 3-Lens Triangulation checks
    lenses = pkt.get("three_lenses", {})
    for key in ["academia_signal", "industrial_lab_signal", "industry_signal", "gap_diagnosis"]:
        val = str(lenses.get(key, "")).strip()
        if len(val.split()) < 12:
            errors.append(f"three_lenses.{key}: must be substantive (>= 12 words)")
        for cliche in MARKETING_CLICHES:
            if contains_phrase(val, cliche):
                errors.append(f"three_lenses.{key}: uses banned cliché '{cliche}'")

    # 5-Rung Why-Ladder checks
    wl = pkt.get("why_ladder", {})
    for key in ["what_changed", "why_it_helps", "why_that_matters", "simple_picture", "disproof_test"]:
        if not str(wl.get(key, "")).strip():
            errors.append(f"why_ladder.{key}: required non-empty field")
    if wl.get("fundamental_limit") not in FUNDAMENTAL_LIMITS:
        errors.append(f"why_ladder.fundamental_limit: invalid '{wl.get('fundamental_limit')}'")
    for bad in CIRCULAR_RESULT_WORDS:
        if contains_phrase(str(wl.get("why_it_helps", "")), bad):
            errors.append(f"why_ladder.why_it_helps: uses circular phrase '{bad}'")
    if not any(cue in str(wl.get("disproof_test", "")).lower() for cue in FALSIFIER_CUES):
        errors.append("why_ladder.disproof_test: must state an observable falsifier/plateau condition")

    # MML Layer 1
    l1 = pkt.get("mml", {}).get("layer_1", {})
    l1_text = " ".join(
        str(l1.get(k, ""))
        for k in ["question_and_purpose", "layer_1_plain_answer", "answer_changing_condition"]
    )
    l1_lower = l1_text.lower()
    ew = l1.get("everyday_words", [])
    if not (4 <= len(ew) <= 6):
        errors.append("mml.layer_1.everyday_words: must have 4 to 6 entries")
    for w in ew:
        if not word_used_in_text(str(w), l1_lower):
            errors.append(f"mml.layer_1.everyday_words: declared word '{w}' is unused in Layer 1")
    avg_w = avg_sentence_words(l1_text)
    if avg_w > 26.0:
        errors.append(f"mml.layer_1: avg sentence length {avg_w:.1f} > 26.0")
    for cliche in MARKETING_CLICHES:
        if contains_phrase(l1_text, cliche):
            errors.append(f"mml.layer_1: uses cliché '{cliche}'")
    for jargon in LAYER1_JARGON:
        if contains_phrase(l1_text, jargon):
            errors.append(f"mml.layer_1: uses technical jargon '{jargon}'")

    # MML Layer 2
    l2 = pkt.get("mml", {}).get("layer_2", {})
    for key in ["familiar_situation", "what_analogy_does_not_preserve"]:
        if not str(l2.get(key, "")).strip():
            errors.append(f"mml.layer_2.{key}: required")
    rubric = l2.get("transfer", {}).get("rubric", {})
    if not str(l2.get("transfer", {}).get("prompt", "")).strip():
        errors.append("mml.layer_2.transfer.prompt: required")
    for band in ["strong", "partial", "misconception"]:
        if not str(rubric.get(band, "")).strip():
            errors.append(f"mml.layer_2.transfer.rubric.{band}: required")

    # MML Layer 3
    l3 = pkt.get("mml", {}).get("layer_3", {})
    if len(l3.get("precise_terms", [])) < 2:
        errors.append("mml.layer_3.precise_terms: need >= 2 anchored terms")
    if len(l3.get("course_anchors", [])) < 1:
        errors.append("mml.layer_3.course_anchors: need >= 1 anchor back to the 10 course repos")
    if not str(l3.get("evidence", {}).get("scope_limits", "")).strip():
        errors.append("mml.layer_3.evidence.scope_limits: required")

    return errors


def render_packet(path: Path) -> str:
    pkt = json.loads(path.read_text(encoding="utf-8"))
    tl = pkt["three_lenses"]
    wl = pkt["why_ladder"]
    l1 = pkt["mml"]["layer_1"]
    l2 = pkt["mml"]["layer_2"]
    l3 = pkt["mml"]["layer_3"]

    lines = [
        f"# {pkt['title']}",
        "",
        f"> **Review Gate**: `review_status: {pkt['review_status']}` · `claims_allowed: {str(pkt['claims_allowed']).lower()}` · **Maturity**: `{pkt['maturity']}` · **Fundamental Limit**: `{wl['fundamental_limit']}`",
        "",
        "## Provenance",
        "",
        f"- **Trend ID**: `{pkt['id']}`",
        f"- **Theme**: `{pkt['theme_id']}`",
        f"- **Primary Anchor Source**: `{pkt['source_repo']}/{pkt['source_path']}` (`sha256: {pkt['source_sha256'][:16]}...`, `{pkt['inspection_scope']}`)",
        "",
        "## Three-Lens Triangulation (Academia · Industrial Lab · Industry)",
        "",
        f"- **Academia Signal**: {tl['academia_signal']}",
        f"- **Industrial Lab Signal**: {tl['industrial_lab_signal']}",
        f"- **Industry Deployment Signal**: {tl['industry_signal']}",
        f"- **Gap Diagnosis**: {tl['gap_diagnosis']}",
        "",
        "## 5-Rung Why-Ladder",
        "",
        f"1. **What changed**: {wl['what_changed']}",
        f"2. **Why it helps**: {wl['why_it_helps']}",
        f"3. **Why that matters** (`{wl['fundamental_limit']}`): {wl['why_that_matters']}",
        f"4. **Simple picture**: {wl['simple_picture']}",
        f"5. **Disproof test**: {wl['disproof_test']}",
        "",
        "## MML 3-Layer Plain-Language Brief",
        "",
        "### Layer 1 — Everyday Words First",
        "",
        f"**Everyday words**: {', '.join(f'`{w}`' for w in l1['everyday_words'])}",
        "",
        f"**Question & purpose**: {l1['question_and_purpose']}",
        "",
        f"**Plain answer**: {l1['layer_1_plain_answer']}",
        "",
        f"**What flips the answer**: {l1['answer_changing_condition']}",
        "",
        "### Layer 2 — Familiar Analogy & Transfer",
        "",
        f"**Familiar situation**: {l2['familiar_situation']}",
        "",
        f"**What the analogy does not preserve**: {l2['what_analogy_does_not_preserve']}",
        "",
        f"**Transfer puzzle**: {l2['transfer']['prompt']}",
        "",
        f"- **Strong**: {l2['transfer']['rubric']['strong']}",
        f"- **Partial**: {l2['transfer']['rubric']['partial']}",
        f"- **Misconception**: {l2['transfer']['rubric']['misconception']}",
        "",
        "### Layer 3 — Precise Terms, Course Anchors & Scope Limits",
        "",
        "| Term | Plain Anchor | Technical Role |",
        "| --- | --- | --- |",
    ]
    for item in l3["precise_terms"]:
        lines.append(f"| `{item['term']}` | {item['plain_anchor']} | {item['role']} |")
    lines.extend(["", "**Course-Repo Anchors**:"])
    for a in l3["course_anchors"]:
        lines.append(f"- `{a['repo']}` — `{a['path']}`: {a['why']}")
    lines.extend(["", f"**Scope limits**: {l3['evidence']['scope_limits']}", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Frontier Signal Atlas 3-Lens Trend Gate CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate-all")
    sub.add_parser("render-all")
    p_val = sub.add_parser("validate")
    p_val.add_argument("packet")
    args = parser.parse_args()

    if args.cmd == "validate":
        p = Path(args.packet)
        errs = validate_packet(p)
        if errs:
            print(f"FAIL {p}:", file=sys.stderr)
            for e in errs:
                print(f"  - {e}", file=sys.stderr)
            return 1
        print(f"VALID {p}")
        return 0

    taxonomy = json.loads((ROOT / "data" / "taxonomy.json").read_text(encoding="utf-8"))
    expected_slugs = [sub["slug"] for t in taxonomy["themes"] for sub in t["subthemes"]]

    if args.cmd == "validate-all":
        failed = 0
        for slug in expected_slugs:
            p = TRENDS_DIR / f"{slug}.json"
            if not p.exists():
                print(f"MISSING {p}", file=sys.stderr)
                failed += 1
                continue
            errs = validate_packet(p)
            if errs:
                failed += 1
                print(f"FAIL {p.name}:", file=sys.stderr)
                for e in errs:
                    print(f"  - {e}", file=sys.stderr)
        if failed:
            print(f"trend_gate: {failed}/{len(expected_slugs)} trends failed", file=sys.stderr)
            return 1
        print(f"trend_gate: all {len(expected_slugs)}/{len(expected_slugs)} trend packets passed (0 errors)")
        return 0

    if args.cmd == "render-all":
        for slug in expected_slugs:
            p = TRENDS_DIR / f"{slug}.json"
            if p.exists():
                p.with_suffix(".md").write_text(render_packet(p), encoding="utf-8")
        print(f"rendered {len(expected_slugs)} Markdown trend briefs")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
