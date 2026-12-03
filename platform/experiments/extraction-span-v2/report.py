"""Render a standalone decision packet from a scored experiment and the desk receipt."""
import json
from html import escape
from pathlib import Path
from sys import argv

folder = Path(argv[1])
def read(name):
    return json.loads((folder/name).read_bytes())
plan = json.loads(Path(__file__).with_name("preregistration.json").read_bytes())
results, receipt = read("results.json"), read("unsigned-run.json")
assessment = receipt["evidence"]["assessment"]
rows = results["measurements"]
policies = {(r["arm"], r["policy"]): r for r in results["totals"]}
candidate, baseline = (policies["revised", p] for p in ("routine", "baseline"))
baseline_abstentions = sum(r["answer"]=="ABSENT" for r in rows if r["arm"]=="revised" and r["model"]=="1.5B")
def e(s):
    return escape(str(s))
def details(c):
    key = f"L{c['gold_line']}" if c["gold_line"] else "ABSENT"
    evidence = {f"L{s['line']}": s["text"] for s in c["spans"]}
    items = [r for r in rows if r["case"]==c["id"]]
    answers = "".join(f"<tr><td>{e(r['arm'])}</td><td>{e(r['model'])}</td><td>{e(r['answer'])}</td><td>{'Pass' if r['passed'] else 'Fail'}</td></tr>" for r in items)
    packet = "".join(f"<p><b>{line}</b> {e(text)}</p>" for line,text in evidence.items())
    return f"<details><summary>{e(c['id'])} · {e(c['question'])}</summary><p>Frozen key <b>{e(key)}</b></p><table><tr><th>Format</th><th>Model</th><th>Output</th><th>Check</th></tr>{answers}</table>{packet}<a href='{e(c['source'])}'>Committed brief</a></details>"
counter = next((c for c in plan["cases"] if c["id"]==assessment["case_id"]), None)
counter_html = ""
if counter:
    chosen = next(r for r in receipt["evidence"]["rows"] if r["id"]==counter["id"])
    answer = chosen["candidate"]["text"]
    expected = chosen["span_key"]["sufficient_line"] or "ABSENT"
    lines = chosen["span_key"]["lines"]
    counter_html = f"<h2>Counterexample · {e(counter['id'])}</h2><p>{e(counter['question'])}</p><p>Candidate returned <b>{e(answer)}</b>. Baseline returned <b>{e(chosen['baseline']['text'])}</b>. The frozen answer is <b>{e(expected)}</b>.</p>"
    size = "0.5B" if chosen["candidate"]["route"] == "cheap" else "1.5B"
    control = next(r for r in rows if r["model"] == size and r["case"] == counter["id"] and r["arm"] == "previous")
    counter_html += f"<p>On the same packet, the same model with the previous prompt returned {e(control['answer'])} ({'pass' if control['passed'] else 'fail'}).</p>"
    if answer in lines:
        counter_html += "<p>Selected line</p><blockquote>"+e(lines[answer])+"</blockquote>"
    if expected in lines:
        counter_html += "<p>Sufficient line</p><blockquote>"+e(lines[expected])+"</blockquote>"
    elif expected=="ABSENT":
        counter_html += "<p>The packet supplies no team measurement answering this question.</p>"
summary_rows = "".join(f"<tr><td>{e(t['arm'])}</td><td>{e(t['policy'])}</td><td>{t['by_slice']['single_source']}/2</td><td>{t['by_slice']['contested']}/2</td><td>{t['by_slice']['insufficient']}/2</td><td>{t['cpu_s']:.1f}</td><td>{t['elapsed_s']:.1f}</td></tr>" for t in results["totals"])
html=f"""<!doctype html><html lang="en"><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Signal-Desk · Revised extraction route</title><style>body{{max-width:910px;margin:auto;padding:5vw;background:#f4f1ea;color:#132b28;font:17px/1.55 system-ui}}h1,h2{{font-family:Georgia,serif;line-height:1.13}}h1{{font-size:clamp(36px,6vw,60px)}}table{{width:100%;border-collapse:collapse}}td,th{{text-align:left;padding:.45em;border-bottom:1px solid #bbc6ba}}section{{overflow-x:auto}}summary{{cursor:pointer;font-weight:650}}details{{padding:1em 0;border-bottom:1px solid #a9b8ae}}a{{color:#006652}}blockquote{{border-left:3px solid #648776;padding-left:1em}}small{{color:#475d54}}</style><main><small>SIGNAL-DESK STUDIO / AWAITING REVIEW</small><h1>{e(assessment['action'].capitalize())} the revised extraction route</h1><p>{e(assessment['reason'])} The revised candidate passed {candidate['passed']}/6. Always using 1.5B passed {baseline['passed']}/6 and returned ABSENT on {baseline_abstentions}/6. The candidate correctly answered {candidate['by_slice']['single_source'] + candidate['by_slice']['contested']}/4 answerable questions.</p><p>Following the prior rejection, we removed the example label from the prompt, asked for evidence specific to the question and constrained the output to a supplied label or ABSENT. The grammar has access to every label in the packet and never receives the answer key. This tests the combined change. A single deterministic run per condition and six hand-selected briefs limit generalization.</p>{counter_html}<h2>Paired results on six unseen briefs</h2><p>The routine policy selects 0.5B for two single-source questions and 1.5B for the four remaining questions. Each policy total sums the selected calls from 24 measured completions.</p><section><table><tr><th>Format</th><th>Policy</th><th>Routine</th><th>Qualifier</th><th>Abstain</th><th>CPU s</th><th>Elapsed s</th></tr>{summary_rows}</table></section><p>CPU seconds are server process time. Elapsed seconds sum warm loopback requests. Local provider fees were $0 for every call. Human correction time, power consumption and allocated hardware costs were unmeasured. Total cost per human-accepted brief is unknown.</p><h2>Inspect the evidence</h2>{''.join(details(c) for c in plan['cases'])}<h2>Decision and reopening</h2><p>This run is open for review. The previous delegated rejection remains recorded. Reconsider a pilot only if a fresh preregistered run passes every cheaply routed question, retains quality in every slice and demonstrates lower total cost per human-accepted brief including timed corrections. No production routing was changed.</p><p><a href="unsigned-run.json">Decision desk record</a> · <a href="raw-trials.json">Original requests and responses</a> · <a href="results.json">Scores and metering</a> · <a href="../frontier-signal-atlas/platform/experiments/extraction-span-v2/preregistration.json">Frozen plan</a> · <a href="../extraction-span-review/decision-review.html">Previous decision</a></p></main></html>"""
(folder/"decision-review.html").write_text(html,encoding="utf-8")
