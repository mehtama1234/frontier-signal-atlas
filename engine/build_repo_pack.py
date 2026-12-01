#!/usr/bin/env python3
"""Canonical Target-Aware Repo Pack Builder (NotebookLM packs + site/learn.html workbench).

Run against ANY repository without copying scripts:
    python3 /path/to/frontier-signal-atlas/engine/build_repo_pack.py --target .
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path, default: Any = None) -> Any:
    if not path.is_file():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def build_workbench_html(domain_id: str, packets: list[dict[str, Any]], labs: list[dict[str, Any]]) -> str:
    data_blob = json.dumps({"domain_id": domain_id, "packets": packets, "labs": labs}, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{domain_id} — Active Learning Workbench</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 920px; margin: 2rem auto; padding: 0 1rem; color: #1a1a1a; background: #faf9f6; line-height: 1.55; }}
  h1 {{ font-size: 1.6rem; margin-bottom: .25rem; }}
  .meta {{ color: #555; font-size: .9rem; margin-bottom: 1.5rem; }}
  .card {{ background: #fff; border: 1px solid #e5e2dc; border-radius: 10px; padding: 1.25rem; margin-bottom: 1.25rem; box-shadow: 0 1px 3px rgba(0,0,0,.04); }}
  .pill {{ display: inline-block; background: #eef2ff; color: #3730a3; padding: .15rem .55rem; border-radius: 999px; font-size: .8rem; font-weight: 600; }}
  details {{ margin-top: .75rem; background: #f8f7f3; padding: .75rem 1rem; border-radius: 8px; }}
  summary {{ cursor: pointer; font-weight: 600; }}
  textarea {{ width: 100%; min-height: 64px; margin-top: .5rem; padding: .5rem; border: 1px solid #d4d0c8; border-radius: 6px; font-family: inherit; }}
</style>
</head>
<body>
<h1>{domain_id} — First-Principles Active Learning Workbench</h1>
<div class="meta">Generated {utc_now_iso()[:10]} · {len(packets)} validated MML packets · {len(labs)} Zero-GPU labs · Recall-First Mode</div>
<div id="app"></div>
<script>
const DATA = {data_blob};
const app = document.getElementById("app");
if (!DATA.packets.length) {{
  app.innerHTML = '<div class="card">No validated MML packets in <code>mml/*.json</code> yet. Run Wave 1 from <code>data/exports/BACKFILL-QUEUE.md</code>.</div>';
}} else {{
  DATA.packets.forEach((p, idx) => {{
    const wl = p.why_ladder || {{}};
    const fam = p.familiar_situation || {{}};
    const tr = p.transfer || {{}};
    const rb = p.rubric || {{}};
    const div = document.createElement("div");
    div.className = "card";
    div.innerHTML = `
      <div><span class="pill">${{wl.fundamental_limit || 'limit'}}</span> <strong>#${{idx+1}}</strong></div>
      <h2 style="margin:.4rem 0">${{p.title || p.id}}</h2>
      <p><strong>Puzzle:</strong> ${{p.question_and_purpose || ''}}</p>
      <p>${{p.layer_1_plain_answer || ''}}</p>
      <details><summary>5-Rung Why-Ladder & Analogy Boundary</summary>
        <ol>
          <li><strong>What changed:</strong> ${{wl.what_changed || ''}}</li>
          <li><strong>Why it helps:</strong> ${{wl.why_it_helps || ''}}</li>
          <li><strong>Why that matters:</strong> ${{wl.why_that_matters || ''}}</li>
          <li><strong>Simple picture:</strong> ${{wl.simple_picture || ''}}</li>
          <li><strong>Disproof test:</strong> ${{wl.disproof_test || ''}}</li>
        </ol>
        <p><strong>Analogy:</strong> ${{fam.example || ''}}<br><strong>Where it breaks:</strong> ${{fam.what_analogy_does_not_preserve || ''}}</p>
      </details>
      <details><summary>Transfer Check (Answer Before Expanding Rubric)</summary>
        <p><strong>Scenario:</strong> ${{tr.scenario || ''}}<br><em>${{tr.question || ''}}</em></p>
        <textarea placeholder="Write your answer in plain words first..."></textarea>
        <details><summary>Reveal Grading Rubric</summary>
          <p><strong>Strong:</strong> ${{rb.strong || ''}}</p>
          <p><strong>Partial:</strong> ${{rb.partial || ''}}</p>
          <p><strong>Misconception:</strong> ${{rb.misconception || ''}}</p>
        </details>
      </details>`;
    app.appendChild(div);
  }});
}}
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build standalone NotebookLM packs and site/learn.html for any Signal-Desk repo.")
    parser.add_argument("--target", default=".", help="Target repository directory")
    args = parser.parse_args()

    root = Path(args.target).resolve()
    manifest = load_json(root / "signal-desk.json", default={})
    domain_id = manifest.get("domain_id") or root.name
    mml_dir = root / "mml"
    surveys_dir = root / "research" / "deep-surveys"
    nb_dir = root / "data" / "exports" / "notebooklm"
    nb_dir.mkdir(parents=True, exist_ok=True)

    labs_payload = load_json(root / "data" / "exports" / "lab-verification-results.json", default={"labs": []})
    labs = labs_payload.get("labs") or []

    packets: list[dict[str, Any]] = []
    index_lines = [
        f"# {domain_id} — NotebookLM Source & First-Principles Companion Index",
        "",
        f"Generated: `{utc_now_iso()[:10]}` | Drive subfolder: `Signal-Desk-NotebookLM/{manifest.get('drive_subfolder', domain_id)}/`",
        "",
        "| Slug | Fundamental Limit | NotebookLM Source | Custom Host Prompt | Clean 3-Min Writeup |",
        "| --- | --- | --- | --- | --- |",
    ]

    if mml_dir.exists():
        for jf in sorted(mml_dir.glob("*.json")):
            pkt = load_json(jf, default={})
            if not pkt or not pkt.get("why_ladder"):
                continue
            packets.append(pkt)
            slug = jf.stem
            wl = pkt.get("why_ladder") or {}
            fam = pkt.get("familiar_situation") or {}
            tr = pkt.get("transfer") or {}
            rb = pkt.get("rubric") or {}
            title = pkt.get("title") or slug

            survey_path = surveys_dir / f"{slug}.md"
            mml_md_path = mml_dir / f"{slug}.md"
            survey_text = survey_path.read_text(encoding="utf-8").strip() if survey_path.is_file() else ""
            mml_md_text = mml_md_path.read_text(encoding="utf-8").strip() if mml_md_path.is_file() else ""

            src_lines = [f"# {domain_id} — {title}", ""]
            if survey_text:
                src_lines.extend([survey_text, "", "---", ""])
            if mml_md_text:
                src_lines.extend([mml_md_text, ""])
            else:
                src_lines.extend([
                    f"**Puzzle:** {pkt.get('question_and_purpose', '')}",
                    "",
                    pkt.get("layer_1_plain_answer", ""),
                    "",
                ])
            src_name = f"{slug}-notebooklm-source.md"
            (nb_dir / src_name).write_text("\n".join(src_lines), encoding="utf-8")

            prompt_text = (
                f"Host a sharp, zero-fluff 10-to-14 minute first-principles podcast episode on '{title}'. "
                "No hype, no buzzwords, and no circular explanations like 'more robust' or 'more efficient'. "
                f"Start with the everyday puzzle, walk down the 5-Rung Why-Ladder to the `{wl.get('fundamental_limit', '')}` limit, "
                "explain the analogy and where it breaks, test the listener with the transfer scenario, "
                "and close with the exact Disproof Test."
            )
            prompt_name = f"{slug}-podcast-prompt.txt"
            (nb_dir / prompt_name).write_text(prompt_text + "\n", encoding="utf-8")

            writeup_lines = [
                f"# {title} — Clean Companion Writeup",
                "",
                f"> **Domain:** `{domain_id}` · **Fundamental Limit:** `{wl.get('fundamental_limit', '')}` · **Status:** `{(pkt.get('revision_data') or {}).get('review_status', 'draft_awaiting_meaning_review')}`",
                "",
                "## 1. Plain-Language Takeaway",
                f"**Puzzle:** {pkt.get('question_and_purpose', '')}",
                "",
                pkt.get("layer_1_plain_answer", ""),
                "",
                "## 2. 5-Rung Why-Ladder",
                f"1. **What changed:** {wl.get('what_changed', '')}",
                f"2. **Why it helps:** {wl.get('why_it_helps', '')}",
                f"3. **Why that matters:** {wl.get('why_that_matters', '')}",
                f"4. **Simple picture:** {wl.get('simple_picture', '')}",
                f"5. **What would disprove it:** {wl.get('disproof_test', '')}",
                "",
                "## 3. Analogy & Where It Breaks",
                f"- **Familiar example:** {fam.get('example', '')}",
                f"- **Where it breaks:** {fam.get('what_analogy_does_not_preserve', '')}",
                "",
                "## 4. Active-Recall Transfer Check",
                f"- **Scenario:** {tr.get('scenario', '')}",
                f"- **Question:** *{tr.get('question', '')}*",
                f"- **Strong answer:** {rb.get('strong', '')}",
                f"- **Common misconception:** {rb.get('misconception', '')}",
                "",
            ]
            writeup_name = f"{slug}-clean-writeup.md"
            (nb_dir / writeup_name).write_text("\n".join(writeup_lines), encoding="utf-8")

            index_lines.append(
                f"| `{slug}` | `{wl.get('fundamental_limit', '')}` | [`{src_name}`]({src_name}) | [`{prompt_name}`]({prompt_name}) | [`{writeup_name}`]({writeup_name}) |"
            )

    (nb_dir / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    site_dir = root / "site"
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "learn.html").write_text(build_workbench_html(domain_id, packets, labs), encoding="utf-8")

    print(json.dumps({
        "domain_id": domain_id,
        "packets_built": len(packets),
        "labs_embedded": len(labs),
        "notebooklm_dir": str(nb_dir),
        "workbench": str(site_dir / "learn.html"),
    }, indent=2))


if __name__ == "__main__":
    main()
