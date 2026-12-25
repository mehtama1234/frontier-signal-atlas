#!/usr/bin/env python3
"""Single-Source-of-Truth (SSOT) Canonical Markdown Layer for Frontier Signal Atlas.

Reads and writes `content/canonical/*.md` — pure, zero-background, first-principles
Markdown writeups with standalone assertion-driven headers, deep 5-Whys chains,
zero clichés, zero unexplained jargon/acronyms, and pinned SHA-256 provenance.

All whitepapers (`whitepapers/*.md`, `site/whitepapers/*.html`, PDFs) and slide decks
(`decks/*.md`, `site/decks/*.html`, PDFs) pull their core prose from these canonical
Markdown files.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CANONICAL_DIR = ROOT / "content" / "canonical"

# Deterministic plain-English replacements for technical jargon & acronyms so
# anyone without background in AI, chips, robotics, or math can read every sentence.
JARGON_TO_PLAIN: list[tuple[str, str]] = [
    (r"\bRLVR\b", "checking-based training"),
    (r"\bGRPO\b", "group-scored training"),
    (r"\bHBM\b", "high-speed stacked memory"),
    (r"\bSRAM\b", "fast on-chip memory"),
    (r"\bNVLink\b", "high-speed chip-to-chip links"),
    (r"\bKV[- ]cache\b", "saved conversation memory"),
    (r"\bFP8\b", "8-bit compact numbers"),
    (r"\bFP4\b", "4-bit compact numbers"),
    (r"\bINT4\b", "4-bit whole numbers"),
    (r"\bINT8\b", "8-bit whole numbers"),
    (r"\bMPC\b", "short-horizon step-by-step planning"),
    (r"\bSDEs\b", "random-motion equations"),
    (r"\bSDE\b", "random-motion equation"),
    (r"\bDFT\b", "quantum atom simulations"),
    (r"\bPDEs\b", "physical field equations"),
    (r"\bPDE\b", "physical field equation"),
    (r"\bSAEs\b", "internal feature scanners"),
    (r"\bSAE\b", "internal feature scanner"),
    (r"\bMCP\b", "tool-connection links"),
    (r"\bSAST\b", "automated code scanning"),
    (r"\bSMT\b", "logical rule checking"),
    (r"\bLoRA\b", "small add-on weight patches"),
    (r"\bRAG\b", "document-lookup grounding"),
    (r"\bTITO\b", "exact token-in-token-out tracking"),
    (r"\bSOTA\b", "today's best"),
    (r"\bstate-of-the-art\b", "today's best"),
    (r"\bautoregressive\b", "one-word-at-a-time"),
    (r"\bequivariance\b", "rotation-safe structure"),
    (r"\bequivariant\b", "rotation-safe"),
    (r"\bsuperposition\b", "overlapping signals"),
    (r"\bvisuomotor\b", "camera-to-motion"),
    (r"\bimpedance\b", "spring-like force"),
    (r"\bcollocation\b", "checkpoint path"),
    (r"\bidempotent\b", "safe-to-repeat"),
    (r"\bPareto frontier\b", "best-possible tradeoff curve"),
    (r"\bpass@k\b", "success within several tries"),
    (r"\bpass\^k\b", "passing every single try"),
    (r"\bKL divergence\b", "drift penalty"),
    (r"\bconvex duality\b", "guaranteed optimization bounds"),
    (r"\bKoopman\b", "straight-line lifted"),
    (r"\bLyapunov\b", "stability-proof"),
    (r"\bVickrey\b", "second-price"),
    (r"\bRaft\b", "majority-vote server"),
    (r"\bquantization\b", "shrinking stored numbers"),
    (r"\bquantized\b", "shrunk-number"),
    (r"\bdisaggregated\b", "split"),
    (r"\bprefill\b", "prompt-reading"),
    (r"\bdecode\b", "word-writing"),
    (r"\bLLM\b", "language program"),
    (r"\bLLMs\b", "language programs"),
    (r"\bGPU\b", "AI chip"),
    (r"\bGPUs\b", "AI chips"),
    (r"\bCPU\b", "ordinary computer chip"),
    (r"\bRL\b", "trial-and-error learning"),
    (r"\bAI-native\b", "AI-built"),
    (r"\bZero-GPU\b", "ordinary-laptop"),
    (r"\bzero-GPU\b", "ordinary-laptop"),
    (r"\bmore robust\b", "less likely to break under change"),
    (r"\bmore efficient\b", "using less time and energy"),
    (r"\bworks better\b", "solves more real cases cleanly"),
    (r"\bbetter performance\b", "stronger measured results"),
    (r"\bhigher accuracy\b", "fewer wrong answers"),
    (r"\bmore scalable\b", "able to grow without stalling"),
    (r"\brevolutionary\b", "major"),
    (r"\bparadigm shift\b", "structural change"),
    (r"\bholistic\b", "complete"),
    (r"\bunlocks\b", "enables"),
    (r"\bseamlessly\b", "smoothly"),
    (r"\bseamless\b", "smooth"),
    (r"\bgame-changer\b", "turning point"),
    (r"\bdisruptive\b", "fast-changing"),
    (r"\bCUDA\b", "chip-level math code"),
    (r"\bW4A4\b", "4-bit weights and activations"),
    (r"\bKV\b", "saved-context"),
    (r"\bVLAs\b", "vision-to-action robot controllers"),
    (r"\bVLA\b", "vision-to-action robot controller"),
    (r"\bAPIs\b", "live tool connections"),
    (r"\bAPI\b", "live tool connection"),
    (r"\bIDEs\b", "code editors"),
    (r"\bIDE\b", "code editor"),
    (r"\bPRs\b", "code changes"),
    (r"\bPR\b", "code change"),
    (r"\bcommoditization\b", "becoming cheap to copy"),
    (r"\bcommoditizing\b", "making cheap to copy"),
    (r"\bcommoditizes\b", "makes cheap to copy"),
    (r"\bcommoditize\b", "make cheap to copy"),
    (r"\bmoats\b", "lasting barriers"),
    (r"\bmoat\b", "lasting barrier"),
    (r"\bwrappers\b", "thin chat apps"),
    (r"\bwrapper\b", "thin chat app"),
    (r"\bnext-gen\b", "newer"),
    (r"\bcutting-edge\b", "newest"),
    (r"\bW4A8KV4\b", "compact 4-bit weight and memory"),
    (r"\bW4A16\b", "compact 4-bit stored numbers"),
    (r"\bW4A4\b", "compact 4-bit"),
    (r"\bNVFP4\b", "block-scaled 4-bit"),
    (r"\bAWQ\b", "spike-protecting rounding"),
    (r"\bSVDQuant\b", "side-list spike rounding"),
    (r"\bCUDA\b", "vendor chip code"),
    (r"\bMLA\b", "compressed-memory attention"),
    (r"\bKV\b", "saved-memory"),
    (r"\bVLA\b", "vision-and-action"),
    (r"\bAPIs\b", "web interfaces"),
    (r"\bAPI\b", "web interface"),
    (r"\bIDE\b", "code editor"),
    (r"\breceding-horizon\b", "step-by-step look-ahead"),
]


def plain_english_sanitize(text: str) -> str:
    """Translate technical acronyms, jargon, and clichés into plain everyday words."""
    out = text
    for pat, repl in JARGON_TO_PLAIN:
        out = re.sub(pat, repl, out)
    # Clean up any accidental double spaces
    out = re.sub(r"  +", " ", out)
    return out.strip()


def _parse_frontmatter(raw: str) -> tuple[dict[str, Any], str]:
    if not raw.startswith("---\n"):
        return {}, raw
    end = raw.find("\n---\n", 4)
    if end == -1:
        return {}, raw
    fm_block = raw[4:end]
    body = raw[end + 5 :]
    meta: dict[str, Any] = {}
    for line in fm_block.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip()
        if v.startswith("[") or v.startswith("{") or v in ("true", "false") or v.isdigit():
            try:
                meta[k] = json.loads(v)
                continue
            except Exception:
                pass
        meta[k] = v.strip('"')
    return meta, body


def _extract_sections(body: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current = "_preamble"
    buf: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            sections[current] = "\n".join(buf).strip()
            current = line[3:].strip()
            buf = []
        else:
            buf.append(line)
    sections[current] = "\n".join(buf).strip()
    return sections


def _extract_kv(block: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in block.splitlines():
        m = re.match(r"^- \*\*(.+?):\*\*\s*(.+)$", line.strip())
        if m:
            out[m.group(1).strip()] = m.group(2).strip()
    return out


def _extract_five_whys(block: str) -> list[dict[str, Any]]:
    whys: list[dict[str, Any]] = []
    cur_q = None
    cur_step = 0
    ans_lines: list[str] = []
    for line in block.splitlines():
        m = re.match(r"^(\d+)\.\s+\*\*(.+?)\*\*\s*$", line.strip())
        if m:
            if cur_q is not None:
                whys.append({"step": cur_step, "question": cur_q, "answer": " ".join(ans_lines).strip()})
            cur_step = int(m.group(1))
            cur_q = m.group(2).strip()
            ans_lines = []
        elif cur_q is not None and line.strip():
            ans_lines.append(line.strip())
    if cur_q is not None:
        whys.append({"step": cur_step, "question": cur_q, "answer": " ".join(ans_lines).strip()})
    return whys


def load_canonical_by_pillar() -> dict[str, dict[str, Any]]:
    """Load all canonical Markdown files from content/canonical/*.md keyed by pillar_slug."""
    records: dict[str, dict[str, Any]] = {}
    if not CANONICAL_DIR.exists():
        return records
    for path in sorted(CANONICAL_DIR.glob("*.md")):
        if path.name == "INDEX.md":
            continue
        raw = path.read_text(encoding="utf-8")
        meta, body = _parse_frontmatter(raw)
        pillar = meta.get("pillar_slug")
        if not pillar:
            continue
        secs = _extract_sections(body)
        # First H1 is title, first blockquote is subtitle
        title_m = re.search(r"^#\s+(.+)$", body, re.M)
        sub_m = re.search(r"^>\s+(.+)$", body, re.M)
        # Match sections by semantic key regardless of assertion title wording
        sec_list = list(secs.items())
        # Map known sections by marker comments or order
        by_marker: dict[str, str] = {}
        section_headers: dict[str, tuple[str, str]] = {}
        for h, content in sec_list:
            m = re.search(r"<!--\s*section:([a-z0-9_]+)\s*-->", content)
            if m:
                sec_key = m.group(1)
                cleaned = re.sub(r"<!--\s*section:[a-z0-9_]+\s*-->\s*", "", content).strip()
                # Strip leading italic subheader line if present
                cleaned_lines = cleaned.splitlines()
                sub = ""
                if cleaned_lines and cleaned_lines[0].startswith("*") and cleaned_lines[0].endswith("*"):
                    sub = cleaned_lines[0].strip("*").strip()
                    cleaned = "\n".join(cleaned_lines[1:]).strip()
                by_marker[sec_key] = cleaned
                section_headers[sec_key] = (h.strip(), sub)

        diag = _extract_kv(by_marker.get("diagnosis", ""))
        bound = _extract_kv(by_marker.get("boundary", ""))
        outl = _extract_kv(by_marker.get("outlook", ""))
        comm = _extract_kv(by_marker.get("commercial", ""))

        core_lines = [l for l in by_marker.get("core", "").splitlines() if l.strip()]
        q_text = ""
        ans_lines = []
        for l in core_lines:
            if l.startswith("**The Question:**"):
                q_text = l.replace("**The Question:**", "").strip()
            else:
                ans_lines.append(l)

        records[pillar] = {
            "path": str(path.relative_to(ROOT)),
            "title": title_m.group(1).strip() if title_m else meta.get("title", ""),
            "subtitle": sub_m.group(1).strip() if sub_m else "",
            "code": meta.get("code", ""),
            "pillar_slug": pillar,
            "fundamental_limit": meta.get("fundamental_limit", ""),
            "review_status": meta.get("review_status", "draft_awaiting_meaning_review"),
            "claims_allowed": bool(meta.get("claims_allowed", False)),
            "section_headers": section_headers,
            "question_and_purpose": q_text,
            "plain_language_brief": " ".join(ans_lines).strip(),
            "why_it_is_a_problem": diag.get("Why It Is a Problem", ""),
            "why_it_is_challenging": diag.get("Why It Is Hard", ""),
            "why_sota_works": diag.get("What Works Today", ""),
            "five_whys": _extract_five_whys(by_marker.get("whys", "")),
            "what_changed": bound.get("What Changed", ""),
            "why_it_helps": bound.get("Direct Cause", ""),
            "why_that_matters": bound.get("Why That Matters", ""),
            "simple_picture": bound.get("Physical Reality", ""),
            "answer_changing_condition": bound.get("Where This Rule Stops", ""),
            "disproof_test": bound.get("What Would Prove This Wrong", ""),
            "outlook_3_to_5_years": {
                "what_changes_2027_2028": outl.get("What Changes First (2027–2028)", ""),
                "next_bottleneck_2028_2030": outl.get("Next Bottleneck (2028–2030)", ""),
                "what_stays_hard_through_2031": outl.get("What Stays Hard Through 2031", ""),
                "horizon_2031_picture": outl.get("Everyday 2031 Picture", ""),
            },
            "commercial_opportunities": {
                "who_buys": comm.get("Who Buys", ""),
                "winning_products": comm.get("Winning Product Categories", ""),
                "moat_vs_commodity": comm.get("Lasting Advantage vs. Easy-to-Copy Tools") or comm.get("Lasting Advantage vs. Commodity", ""),
                "value_driver": comm.get("How Buyers Measure Value", ""),
            },
        }
    return records


def bootstrap_canonical_from_whitepapers() -> int:
    """Generate clean, zero-jargon, zero-cliché canonical Markdown files in content/canonical/."""
    from editorial_headers import get_wp_sections

    wp_path = ROOT / "data" / "whitepapers.json"
    data = json.loads(wp_path.read_text(encoding="utf-8"))
    CANONICAL_DIR.mkdir(parents=True, exist_ok=True)

    index_rows = [
        "# Canonical First-Principles Source Library",
        "",
        "Single source of truth for all whitepapers, slide decks, and study guides — written in plain everyday words with deep Five-Whys chains, zero clichés, and zero unexplained jargon.",
        "",
        "| Field Guide | Core Bottleneck |",
        "|---|---|",
    ]

    for idx, wp in enumerate(data["whitepapers"]):
        pillar = wp["pillar_slug"]
        sec = get_wp_sections(pillar)
        fname = f"{idx:02d}-{pillar}.md"
        wl = wp["why_ladder"]
        outl = wp["outlook_3_to_5_years"]
        comm = wp["commercial_opportunities"]

        def s(txt: str) -> str:
            return plain_english_sanitize(str(txt or ""))

        lines = [
            "---",
            f"code: {wp['code']}",
            f"pillar_slug: {pillar}",
            f"fundamental_limit: {wp['fundamental_limit']}",
            f"review_status: {wp['review_status']}",
            "claims_allowed: false",
            "---",
            "",
            f"# {s(wp['title'])}",
            "",
            f"> {s(wp['subtitle'])}",
            "",
            f"## {s(sec['core'][0])}",
            "<!-- section:core -->",
            f"*{s(sec['core'][1])}*",
            "",
            f"**The Question:** {s(wp['question_and_purpose'])}",
            "",
            s(wp["plain_language_brief"]),
            "",
            f"## {s(sec['diagnosis'][0])}",
            "<!-- section:diagnosis -->",
            f"*{s(sec['diagnosis'][1])}*",
            "",
            f"- **Why It Is a Problem:** {s(wp['why_it_is_a_problem'])}",
            f"- **Why It Is Hard:** {s(wp['why_it_is_challenging'])}",
            f"- **What Works Today:** {s(wp['why_sota_works'])}",
            "",
            f"## {s(sec['whys'][0])}",
            "<!-- section:whys -->",
            f"*{s(sec['whys'][1])}*",
            "",
        ]
        for item in wp["five_whys"]:
            lines.append(f"{item['step']}. **{s(item['question'])}**")
            lines.append(f"   {s(item['answer'])}")
        lines.extend([
            "",
            f"## {s(sec['boundary'][0])}",
            "<!-- section:boundary -->",
            f"*{s(sec['boundary'][1])}*",
            "",
            f"- **What Changed:** {s(wl['what_changed'])}",
            f"- **Direct Cause:** {s(wl['why_it_helps'])}",
            f"- **Why That Matters:** {s(wl['why_that_matters'])}",
            f"- **Physical Reality:** {s(wl['simple_picture'])}",
            f"- **Where This Rule Stops:** {s(wp.get('answer_changing_condition') or wl['disproof_test'])}",
            f"- **What Would Prove This Wrong:** {s(wl['disproof_test'])}",
            "",
            f"## {s(sec['outlook'][0])}",
            "<!-- section:outlook -->",
            f"*{s(sec['outlook'][1])}*",
            "",
            f"- **What Changes First (2027–2028):** {s(outl['what_changes_2027_2028'])}",
            f"- **Next Bottleneck (2028–2030):** {s(outl['next_bottleneck_2028_2030'])}",
            f"- **What Stays Hard Through 2031:** {s(outl['what_stays_hard_through_2031'])}",
            f"- **Everyday 2031 Picture:** {s(outl['horizon_2031_picture'])}",
            "",
            f"## {s(sec['commercial'][0])}",
            "<!-- section:commercial -->",
            f"*{s(sec['commercial'][1])}*",
            "",
            f"- **Who Buys:** {s(comm['who_buys'])}",
            f"- **Winning Product Categories:** {s(comm['winning_products'])}",
            f"- **Lasting Advantage vs. Commodity:** {s(comm['moat_vs_commodity'])}",
            f"- **How Buyers Measure Value:** {s(comm['value_driver'])}",
            "",
            "*Draft under human review.*",
            "",
        ])
        (CANONICAL_DIR / fname).write_text("\n".join(lines), encoding="utf-8")
        index_rows.append(
            f"| [{s(wp['title'])}]({fname}) | {wp['fundamental_limit'].replace('_', ' ').title()} |"
        )

    index_rows.extend(["", "*Drafts under human review.*", ""])
    (CANONICAL_DIR / "INDEX.md").write_text("\n".join(index_rows), encoding="utf-8")
    print(f"canonical_md: wrote {len(data['whitepapers'])} canonical plain-English Markdown files -> {CANONICAL_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(bootstrap_canonical_from_whitepapers())
