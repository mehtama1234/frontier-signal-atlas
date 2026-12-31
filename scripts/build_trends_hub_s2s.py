#!/usr/bin/env python3
"""Build the Sense-to-Silicon Deep Trends & Sub-Trends Hub (site/trends/index.html)."""
from __future__ import annotations

from pathlib import Path

ATLAS = Path(__file__).resolve().parents[1]
OUT = ATLAS / "site" / "trends" / "index.html"
OUT.parent.mkdir(parents=True, exist_ok=True)

HTML = """<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Deep Trends &amp; Sub-Trends · Sense-to-Silicon Research Atlas</title>
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <style>
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }

    :root {
      --page:#f4ede1; --paper:#fbf8f2; --sand:#ece4d5; --line:#dccfba;
      --ink:#211a16; --muted:#54493f; --espresso:#3a2e26; --rust:#9b4019;
      --crema:#e3b98f; --peach:#f7ebe3;
    }
    * { box-sizing:border-box; }
    html, body {
      margin:0; padding:0; background:var(--page); color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif; line-height:1.58; overflow-x:hidden;
    }
    .topbar {
      background:var(--espresso); color:var(--page); min-height:52px; padding:10px 20px;
      display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px 18px;
    }
    .topbar__brand {
      font-family:'Fraunces',Georgia,serif; font-size:1.05rem; color:var(--paper);
      text-decoration:none; white-space:nowrap;
    }
    .topbar nav {
      display:flex; flex-wrap:wrap; gap:8px 16px;
      font-family:'JetBrains Mono',ui-monospace,monospace; font-size:0.78rem;
    }
    .topbar nav a { color:var(--crema); text-decoration:none; padding:2px 0; }
    .topbar nav a:hover { color:var(--paper); text-decoration:underline; text-underline-offset:4px; }
    .topbar nav a.active { color:var(--paper); border-bottom:2px solid var(--rust); }

    .wrap { max-width:1160px; margin:0 auto; padding:28px 20px 68px; }
    .hero {
      background:var(--paper); border:1.5px solid var(--line); border-top:5px solid var(--rust);
      border-radius:8px; padding:26px 28px; margin-bottom:24px;
    }
    .eyebrow {
      font-family:'JetBrains Mono',ui-monospace,monospace; font-size:0.74rem;
      letter-spacing:0.09em; text-transform:uppercase; color:var(--rust); font-weight:600; margin:0 0 8px;
    }
    h1 {
      font-family:'Fraunces',Georgia,serif; font-weight:400;
      font-size:clamp(1.7rem,3.1vw,2.45rem); line-height:1.15; margin:0 0 12px; color:var(--ink);
    }
    .hero__lede { font-size:1.03rem; color:var(--muted); max-width:74ch; margin:0 0 18px; }
    .hero__actions { display:flex; flex-wrap:wrap; gap:10px; }
    .btn {
      display:inline-flex; align-items:center; gap:7px; padding:9px 15px; border-radius:6px;
      font-family:'Inter Tight',sans-serif; font-size:0.9rem; font-weight:600;
      text-decoration:none; border:1.5px solid var(--espresso); color:var(--espresso); background:var(--paper);
    }
    .btn--primary { background:var(--rust); border-color:var(--rust); color:var(--paper); }
    .btn--primary:hover { background:var(--espresso); border-color:var(--espresso); }
    .btn:hover { background:var(--sand); }
    .btn--primary:hover { color:var(--paper); }

    .trend-block {
      background:var(--paper); border:1.5px solid var(--line); border-radius:8px;
      padding:22px 24px; margin-bottom:20px;
    }
    .trend-block--live { border-left:5px solid var(--rust); }
    .trend-head {
      display:flex; flex-wrap:wrap; align-items:baseline; justify-content:space-between; gap:8px 16px;
      margin-bottom:10px;
    }
    .trend-head h2 {
      font-family:'Fraunces',Georgia,serif; font-weight:400; font-size:1.42rem; margin:0; color:var(--ink);
    }
    .badge {
      font-family:'JetBrains Mono',ui-monospace,monospace; font-size:0.72rem;
      padding:3px 9px; border-radius:4px; border:1px solid var(--line); background:var(--sand); color:var(--espresso);
    }
    .badge--live { background:var(--peach); border-color:var(--rust); color:var(--rust); font-weight:600; }
    .trend-why { margin:0 0 16px; color:var(--muted); font-size:0.96rem; max-width:78ch; }

    .grid {
      display:grid; grid-template-columns:repeat(auto-fit,minmax(290px,1fr)); gap:14px;
    }
    .card {
      background:var(--page); border:1px solid var(--line); border-radius:6px; padding:16px 18px;
      display:flex; flex-direction:column; justify-content:space-between; gap:12px;
    }
    .card__code {
      font-family:'JetBrains Mono',ui-monospace,monospace; font-size:0.74rem; color:var(--rust); font-weight:600;
    }
    .card h3 {
      font-family:'Fraunces',Georgia,serif; font-weight:400; font-size:1.14rem; margin:4px 0 6px; color:var(--ink);
    }
    .card p { margin:0; font-size:0.91rem; color:var(--muted); }
    .card__links { display:flex; flex-wrap:wrap; gap:8px; margin-top:4px; }
    .pill {
      display:inline-block; padding:6px 11px; border-radius:5px; font-size:0.82rem; font-weight:600;
      text-decoration:none; border:1px solid var(--espresso); color:var(--espresso); background:var(--paper);
    }
    .pill--rust { background:var(--rust); border-color:var(--rust); color:var(--paper); }
    .pill:hover { background:var(--sand); }
    .pill--rust:hover { background:var(--espresso); border-color:var(--espresso); color:var(--paper); }

    .foot {
      margin-top:28px; padding-top:16px; border-top:1px solid var(--line);
      font-family:'JetBrains Mono',ui-monospace,monospace; font-size:0.76rem; color:var(--muted);
      display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px 16px;
    }
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="../index.html">Frontier Signal Atlas</a>
    <nav aria-label="Main navigation">
      <a href="../index.html">Home</a>
      <a href="../master-keynote.html">Visionary Keynote</a>
      <a href="../master-whitepaper.html">Master Whitepaper</a>
      <a class="active" href="index.html">Deep Trends</a>
      <a href="../constellation.html">14-Site Explorer</a>
      <a href="../wall-map.html">Root Walls</a>
      <a href="../compare.html">Compare</a>
      <a href="../conference-kit.html">Print Kit</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero">
      <p class="eyebrow">Six Major Shifts · Eighteen Focused Dossiers</p>
      <h1>Deep Research Dossiers and Visual Keynote Decks for Every Major Shift</h1>
      <p class="hero__lede">Generating drafts is getting cheap while proving they work in the physical and logical world now builds lasting value. Each focused dossier below explains why the problem is hard, compares leading research approaches, maps active startups and open gaps, and links directly to a handcrafted visual keynote deck.</p>
      <div class="hero__actions">
        <a class="btn btn--primary" href="../master-keynote.html">Open Visionary Master Keynote (20 Slides)</a>
        <a class="btn" href="../master-whitepaper.html">Read Master Whitepaper</a>
        <a class="btn" href="../wall-map.html">View Six Universal Root Walls</a>
      </div>
    </section>

    <section class="trend-block trend-block--live">
      <div class="trend-head">
        <h2>Trend 1 · From Guessing Answers to Outside Checking</h2>
        <span class="badge badge--live">3 Deep Dossiers &amp; 3 Visual Decks Live</span>
      </div>
      <p class="trend-why">Language models guess smoothly even when a rule is missing. Replacing human thumbs-up ratings with exact compilers, bounded workflows, and live probes turns fragile demos into dependable engineering tools.</p>
      <div class="grid">
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 1A · 12 SLIDES + DOSSIER</div>
            <h3>Exact Code and Math Checkers</h3>
            <p>Why group scoring, unit-test harnesses, and formal proof checkers beat human preference ratings — and where weak test suites still break.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-1a-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-1a-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 1B · 12 SLIDES + DOSSIER</div>
            <h3>Bounded Agent Workflows and Safety Gates</h3>
            <p>Why multiplying step errors break open-ended agent loops, and how narrow step graphs, capability isolation, and pre-run locks protect live systems.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-1b-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-1b-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 1C · 12 SLIDES + DOSSIER</div>
            <h3>Continuous Safety Probing and Anti-Gaming Audits</h3>
            <p>Why static public exams saturate fast, how models hide abilities or flatter users, and how rotated unseen tests keep measurement honest.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-1c-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-1c-brief.html">Read Full Dossier</a>
          </div>
        </article>
      </div>
    </section>

    <section class="trend-block trend-block--live">
      <div class="trend-head">
        <h2>Trend 2 · From Software Speed to Physical Power, Heat and Light</h2>
        <span class="badge badge--live">3 Deep Dossiers &amp; 3 Visual Decks Live</span>
      </div>
      <p class="trend-why">Software improves in weeks while electrical copper limits, liquid cooling, laser links, and local power substations hit hard physics and multi-year construction timelines.</p>
      <div class="grid">
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 2A · 12 SLIDES + DOSSIER</div>
            <h3>High-Voltage Racks and Liquid Cooling</h3>
            <p>Moving past 250-kilowatt cabinets with 800-volt power rails, direct-to-chip liquid plates, and grid-aware load shaping.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-2a-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-2a-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 2B · 12 SLIDES + DOSSIER</div>
            <h3>Moving Data With Light and Tightly Packed Chiplets</h3>
            <p>Why copper wires hit an energy wall per bit moved, driving co-packaged lasers, optical switches, and shared chiplet packages.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-2b-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-2b-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 2C · 12 SLIDES + DOSSIER</div>
            <h3>Hardware-Aware Compact Models</h3>
            <p>Designing low-bit math and fast local memory layouts together so smaller models run fast without waiting on memory chips.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-2c-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-2c-brief.html">Read Full Dossier</a>
          </div>
        </article>
      </div>
    </section>

    <section class="trend-block trend-block--live">
      <div class="trend-head">
        <h2>Trend 3 · From Screen Intelligence to Physical-World Control</h2>
        <span class="badge badge--live">3 Deep Dossiers &amp; 3 Visual Decks Live</span>
      </div>
      <p class="trend-why">Screens forgive small errors, while physical robot hands, aircraft parts, and factories fail or cause harm when friction, gravity, or collision rules drift.</p>
      <div class="grid">
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 3A · 12 SLIDES + DOSSIER</div>
            <h3>Robot Manipulation and Real-World Contact Feedback</h3>
            <p>Closing the gap between computer physics simulators and real grippers using live force, touch, and rapid online adaptation.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-3a-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-3a-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 3B · 12 SLIDES + DOSSIER</div>
            <h3>Physics-Checked World Models</h3>
            <p>Pairing fast visual environment predictors with hard conservation-law and solid-collision checks before planning actions.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-3b-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-3b-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 3C · 12 SLIDES + DOSSIER</div>
            <h3>Certified Engineering Simulation</h3>
            <p>Moving industrial physics tools from lifelike pictures to fast solvers backed by strict error bounds that factories can trust.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-3c-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-3c-brief.html">Read Full Dossier</a>
          </div>
        </article>
      </div>
    </section>

    <section class="trend-block trend-block--live">
      <div class="trend-head">
        <h2>Trend 4 · From Dry Biology Predictions to Closed-Loop Wet Labs</h2>
        <span class="badge badge--live">3 Deep Dossiers &amp; 3 Visual Decks Live</span>
      </div>
      <p class="trend-why">Predicting a shape on a computer screen is quick, yet real water chemistry, unseen human tissues, and noisy lab benches decide whether a drug actually works.</p>
      <div class="grid">
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 4A · 12 SLIDES + DOSSIER</div>
            <h3>Protein and Molecule Design With Binding Checks</h3>
            <p>Moving beyond static shapes to account for real water binding energy, chemical synthesis steps, and off-target safety.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-4a-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-4a-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 4B · 12 SLIDES + DOSSIER</div>
            <h3>Virtual Cells Tested on Unseen Human Tissues</h3>
            <p>Proving biological models predict true cause-and-effect on brand-new cell types with spotless sample-origin records.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-4b-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-4b-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 4C · 12 SLIDES + DOSSIER</div>
            <h3>Robotic Wet Labs That Log Every Dead End</h3>
            <p>Connecting automated lab benches straight back into candidate search so both failures and hits sharpen the next cycle.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-4c-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-4c-brief.html">Read Full Dossier</a>
          </div>
        </article>
      </div>
    </section>

    <section class="trend-block trend-block--live">
      <div class="trend-head">
        <h2>Trend 5 · From Fragile Hardware to Fault-Tolerant Quantum Computing</h2>
        <span class="badge badge--live">3 Deep Dossiers &amp; 3 Visual Decks Live</span>
      </div>
      <p class="trend-why">Tiny stray heat and radio waves flip fragile quantum states faster than machines can finish useful work unless active error correction stays ahead of noise.</p>
      <div class="grid">
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 5A · 12 SLIDES + DOSSIER</div>
            <h3>Active Quantum Error Correction Below Threshold</h3>
            <p>Spreading one protected unit across many physical ones so larger grids shrink errors instead of multiplying them.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-5a-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-5a-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 5B · 12 SLIDES + DOSSIER</div>
            <h3>Microsecond Real-Time Decoders</h3>
            <p>Running classical error-finding decoders fast enough to keep up with hardware cycles before noise snowballs.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-5b-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-5b-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 5C · 12 SLIDES + DOSSIER</div>
            <h3>Hardware and Code Co-Design</h3>
            <p>Matching compact error-correction codes directly to superconducting, neutral-atom, and trapped-ion chip layouts.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-5c-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-5c-brief.html">Read Full Dossier</a>
          </div>
        </article>
      </div>
    </section>

    <section class="trend-block trend-block--live">
      <div class="trend-head">
        <h2>Trend 6 · Next-Wave Physical Frontiers: Materials, Hardware Security and Edge Silicon</h2>
        <span class="badge badge--live">3 Deep Dossiers &amp; 3 Visual Decks Live</span>
      </div>
      <p class="trend-why">Beyond data-center models and biology, real-world adoption depends on cooking new energy materials in furnaces, locking down chips with hardware cryptography, and running milliwatt event-driven silicon at the physical edge.</p>
      <div class="grid">
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 6A · 12 SLIDES + DOSSIER</div>
            <h3>AI-Driven Materials and Energy Chemistry</h3>
            <p>Bridging generative crystal discovery and fast atomic-force simulators with automated furnace synthesis and diffraction verification.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-6a-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-6a-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 6B · 12 SLIDES + DOSSIER</div>
            <h3>Hardware Root-of-Trust and AI Security</h3>
            <p>Replacing fragile software promises and pixel watermarks with encrypted chip enclaves, hardware-signed receipts, and cryptographic origin signing.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-6b-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-6b-brief.html">Read Full Dossier</a>
          </div>
        </article>
        <article class="card">
          <div>
            <div class="card__code">SUB-TREND 6C · 12 SLIDES + DOSSIER</div>
            <h3>Ultra-Low-Power Edge and Event-Driven Silicon</h3>
            <p>Pairing event-based cameras with spiking and near-memory chips that sleep at microwatts until a real physical change occurs.</p>
          </div>
          <div class="card__links">
            <a class="pill pill--rust" href="trend-6c-deck.html">Open Visual Deck</a>
            <a class="pill" href="trend-6c-brief.html">Read Full Dossier</a>
          </div>
        </article>
      </div>
    </section>

    <footer class="foot">
      <span>Status: Draft awaiting human meaning review · Patent notes await Patent Counsel</span>
      <span>Every deck and brief renders directly from audited plain-English Markdown</span>
    </footer>
  </main>

  <script src="../s2s/kit/s2s-jump.js"></script>
</body>
</html>
"""

OUT.write_text(HTML, encoding="utf-8")
print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")
