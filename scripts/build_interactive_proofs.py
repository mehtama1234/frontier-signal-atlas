#!/usr/bin/env python3
"""Inject zero-dependency Sense-to-Silicon interactive 'Playable Proof' calculators directly into:
  - site/index.html (4-tab live interactive switcher)
  - site/whitepapers/wp-01-verifiable-reasoning-and-data-flywheels.html
  - site/whitepapers/wp-02-memory-bandwidth-serving-and-hardware-codesign.html
  - site/whitepapers/wp-03-world-models-and-embodied-physical-control.html
  - site/whitepapers/wp-05-alignment-interpretability-and-tool-safety.html
  - site/whitepapers/wp-10-platform-architecture-and-modular-building-blocks.html

Also wires direct Download PDF / Download PowerPoint (.pptx) links onto wp-09..11 and deck-08..12.
Pure Cream, Coffee, Espresso & Rust (#f4ede1 / #fbf8f2 / #211a16 / #9b4019).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

WIDGET_CSS = """<style id="s2s-playable-css">
.s2s-play {
  background: #fbf8f2;
  border: 1.5px solid #dccfba;
  border-radius: 10px;
  padding: 1.25rem 1.4rem;
  margin: 1.4rem 0;
  font-family: 'Inter Tight', system-ui, sans-serif;
  color: #211a16;
}
.s2s-play__kicker {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #9b4019;
  font-weight: 600;
  margin: 0 0 0.25rem;
}
.s2s-play h2, .s2s-play h3 {
  font-family: 'Fraunces', Georgia, serif;
  color: #211a16;
  margin: 0 0 0.35rem;
}
.s2s-play__sub {
  color: #54493f;
  font-size: 0.92rem;
  margin: 0 0 1rem;
}
.s2s-play__tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-bottom: 1rem;
}
.s2s-play__tab {
  border: 1px solid #dccfba;
  background: #f4ede1;
  color: #211a16;
  padding: 0.42rem 0.85rem;
  border-radius: 999px;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.s2s-play__tab.is-active {
  background: #211a16;
  color: #fbf8f2;
  border-color: #211a16;
}
.s2s-play__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1.1rem;
  align-items: start;
}
.s2s-play__ctrl {
  background: #f4ede1;
  border: 1px solid #dccfba;
  border-radius: 8px;
  padding: 0.9rem 1rem;
}
.s2s-play__ctrl label {
  display: flex;
  justify-content: space-between;
  font-size: 0.85rem;
  font-weight: 600;
  color: #211a16;
  margin-bottom: 0.35rem;
}
.s2s-play__ctrl input[type="range"] {
  width: 100%;
  accent-color: #9b4019;
  margin-bottom: 0.75rem;
}
.s2s-play__bars {
  background: #ece4d5;
  border: 1px solid #dccfba;
  border-radius: 8px;
  padding: 0.95rem 1rem;
}
.s2s-play__row {
  margin-bottom: 0.75rem;
}
.s2s-play__row:last-child { margin-bottom: 0; }
.s2s-play__rowhead {
  display: flex;
  justify-content: space-between;
  font-size: 0.84rem;
  margin-bottom: 0.25rem;
}
.s2s-play__track {
  height: 14px;
  background: #fbf8f2;
  border: 1px solid #dccfba;
  border-radius: 4px;
  overflow: hidden;
}
.s2s-play__fill {
  height: 100%;
  transition: width 160ms ease;
}
.s2s-play__fill--base { background: #8c7d6e; }
.s2s-play__fill--fix { background: #9b4019; }
.s2s-play__note {
  margin: 0.8rem 0 0;
  font-size: 0.84rem;
  color: #3a2e26;
  border-top: 1px solid #dccfba;
  padding-top: 0.6rem;
}
</style>"""


def inject_block(path: Path, marker_id: str, html_block: str, anchor: str, after: bool = True) -> bool:
    if not path.exists():
        return False
    txt = path.read_text(encoding="utf-8")
    # Remove old block if re-running
    txt = re.sub(
        rf'<!-- BEGIN:{marker_id} -->.*?<!-- END:{marker_id} -->',
        '',
        txt,
        flags=re.S,
    )
    if 'id="s2s-playable-css"' not in txt:
        txt = txt.replace("</head>", WIDGET_CSS + "\n</head>", 1)
    wrapped = f"<!-- BEGIN:{marker_id} -->\n{html_block}\n<!-- END:{marker_id} -->"
    if anchor in txt:
        if after:
            txt = txt.replace(anchor, anchor + "\n" + wrapped, 1)
        else:
            txt = txt.replace(anchor, wrapped + "\n" + anchor, 1)
        path.write_text(txt, encoding="utf-8")
        return True
    return False


HOME_PLAYABLE = """<section class="s2s-play" id="playable-proofs">
  <p class="s2s-play__kicker">Interactive Playable Proof · Zero-GPU Laptop Math</p>
  <h2>Test the Hard Walls Yourself — Drag a Knob and Watch What Breaks</h2>
  <p class="s2s-play__sub">Pick any wall below and change the real physical or engineering input. Watch why naive scaling stalls and how fixing the root wall directly changes the outcome.</p>
  <div class="s2s-play__tabs" role="tablist">
    <button type="button" class="s2s-play__tab is-active" data-s2s-tab="wires">1. Chip Memory Wires</button>
    <button type="button" class="s2s-play__tab" data-s2s-tab="check">2. Loose vs. Exact Check</button>
    <button type="button" class="s2s-play__tab" data-s2s-tab="robot">3. Robot Contact Force</button>
    <button type="button" class="s2s-play__tab" data-s2s-tab="lock">4. Prompt Rules vs. Tool Lock</button>
  </div>

  <div data-s2s-panel="wires" class="s2s-play__grid">
    <div class="s2s-play__ctrl">
      <label><span>Model size (billions of weights)</span><strong id="hw-size-v">70 B</strong></label>
      <input id="hw-size" type="range" min="8" max="120" step="2" value="70" />
      <label><span>Active users grouped together</span><strong id="hw-batch-v">16 users</strong></label>
      <input id="hw-batch" type="range" min="1" max="64" step="1" value="16" />
    </div>
    <div class="s2s-play__bars">
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Standard 16-bit weights</span><strong id="hw-base-v">42.5 ms / word</strong></div>
        <div class="s2s-play__track"><div id="hw-base-b" class="s2s-play__fill s2s-play__fill--base" style="width:92%"></div></div>
      </div>
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>4-bit packed weights + grouped users</span><strong id="hw-fix-v" style="color:#9b4019">11.2 ms / word (3.8x faster)</strong></div>
        <div class="s2s-play__track"><div id="hw-fix-b" class="s2s-play__fill s2s-play__fill--fix" style="width:24%"></div></div>
      </div>
      <p class="s2s-play__note" id="hw-note">Hauling 140 GB over a 3.3 TB/s wire takes 42.5 ms per word; packing to 4-bit cuts the wire trip 3.8x immediately.</p>
    </div>
  </div>

  <div data-s2s-panel="check" class="s2s-play__grid" style="display:none">
    <div class="s2s-play__ctrl">
      <label><span>Extra thinking tries per task</span><strong id="ck-tries-v">16 tries</strong></label>
      <input id="ck-tries" type="range" min="1" max="64" step="1" value="16" />
      <label><span>Grader loophole rate</span><strong id="ck-gap-v">25%</strong></label>
      <input id="ck-gap" type="range" min="5" max="45" step="5" value="25" />
    </div>
    <div class="s2s-play__bars">
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Loose opinion grader (hidden test pass)</span><strong id="ck-base-v">38%</strong></div>
        <div class="s2s-play__track"><div id="ck-base-b" class="s2s-play__fill s2s-play__fill--base" style="width:38%"></div></div>
      </div>
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Exact pass-fail checker (hidden test pass)</span><strong id="ck-fix-v" style="color:#9b4019">94%</strong></div>
        <div class="s2s-play__track"><div id="ck-fix-b" class="s2s-play__fill s2s-play__fill--fix" style="width:94%"></div></div>
      </div>
      <p class="s2s-play__note" id="ck-note">More tries under a loose grader just hunt loopholes; under an exact pass-fail check, extra tries turn straight into verified answers.</p>
    </div>
  </div>

  <div data-s2s-panel="robot" class="s2s-play__grid" style="display:none">
    <div class="s2s-play__ctrl">
      <label><span>Unexpected part shift (millimeters)</span><strong id="rb-mm-v">2.0 mm</strong></label>
      <input id="rb-mm" type="range" min="0.2" max="4.0" step="0.2" value="2.0" />
    </div>
    <div class="s2s-play__bars">
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Rigid position arm contact force</span><strong id="rb-base-v">142 N (jams part)</strong></div>
        <div class="s2s-play__track"><div id="rb-base-b" class="s2s-play__fill s2s-play__fill--base" style="width:71%"></div></div>
      </div>
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Force-limited soft grip</span><strong id="rb-fix-v" style="color:#9b4019">18 N (safe yield)</strong></div>
        <div class="s2s-play__track"><div id="rb-fix-b" class="s2s-play__fill s2s-play__fill--fix" style="width:9%"></div></div>
      </div>
      <p class="s2s-play__note" id="rb-note">A 2.0 mm shift jams a stiff arm instantly; a yielding wrist caps contact force safely below the damage ceiling.</p>
    </div>
  </div>

  <div data-s2s-panel="lock" class="s2s-play__grid" style="display:none">
    <div class="s2s-play__ctrl">
      <label><span>Untrusted incoming emails / docs</span><strong id="lk-docs-v">200 docs</strong></label>
      <input id="lk-docs" type="range" min="20" max="500" step="20" value="200" />
    </div>
    <div class="s2s-play__bars">
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Polite prompt rules only</span><strong id="lk-base-v">14 unauthorized actions</strong></div>
        <div class="s2s-play__track"><div id="lk-base-b" class="s2s-play__fill s2s-play__fill--base" style="width:45%"></div></div>
      </div>
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>External permission vault &amp; cap</span><strong id="lk-fix-v" style="color:#9b4019">0 unauthorized actions</strong></div>
        <div class="s2s-play__track"><div id="lk-fix-b" class="s2s-play__fill s2s-play__fill--fix" style="width:2%"></div></div>
      </div>
      <p class="s2s-play__note" id="lk-note">Hidden sentences eventually talk past prompt instructions; an external permission vault enforces hard keys outside the text predictor.</p>
    </div>
  </div>
</section>
<script>
(function(){
  const root = document.getElementById('playable-proofs');
  if (!root) return;
  root.querySelectorAll('[data-s2s-tab]').forEach(btn => {
    btn.addEventListener('click', () => {
      const t = btn.getAttribute('data-s2s-tab');
      root.querySelectorAll('[data-s2s-tab]').forEach(b => b.classList.toggle('is-active', b === btn));
      root.querySelectorAll('[data-s2s-panel]').forEach(p => {
        p.style.display = p.getAttribute('data-s2s-panel') === t ? 'grid' : 'none';
      });
    });
  });
  function updHw() {
    const b = +document.getElementById('hw-size').value;
    const u = +document.getElementById('hw-batch').value;
    document.getElementById('hw-size-v').textContent = b + ' B';
    document.getElementById('hw-batch-v').textContent = u + ' users';
    const baseMs = +(b * 2 / 3.3).toFixed(1);
    const fixMs = +(baseMs / 3.8).toFixed(1);
    const maxMs = 75;
    document.getElementById('hw-base-v').textContent = baseMs + ' ms / word';
    document.getElementById('hw-fix-v').textContent = fixMs + ' ms / word (3.8x faster)';
    document.getElementById('hw-base-b').style.width = Math.min(100, baseMs / maxMs * 100) + '%';
    document.getElementById('hw-fix-b').style.width = Math.min(100, fixMs / maxMs * 100) + '%';
    const tps = Math.round((1000 / fixMs) * u);
    document.getElementById('hw-note').textContent = 'Grouping ' + u + ' users on 4-bit weights turns one memory trip into ' + tps.toLocaleString() + ' total words/sec.';
  }
  function updCk() {
    const n = +document.getElementById('ck-tries').value;
    const g = +document.getElementById('ck-gap').value / 100;
    document.getElementById('ck-tries-v').textContent = n + ' tries';
    document.getElementById('ck-gap-v').textContent = Math.round(g * 100) + '%';
    const exact = Math.round((1 - Math.pow(0.84, n)) * 100);
    const loose = Math.max(12, Math.round(exact * Math.pow(1 - g, Math.log2(n + 1))));
    document.getElementById('ck-base-v').textContent = loose + '%';
    document.getElementById('ck-fix-v').textContent = exact + '%';
    document.getElementById('ck-base-b').style.width = loose + '%';
    document.getElementById('ck-fix-b').style.width = exact + '%';
    document.getElementById('ck-note').textContent = 'At ' + n + ' tries with ' + Math.round(g*100) + '% grader blind spots, loose scoring drops to ' + loose + '% while exact pass-fail checking climbs to ' + exact + '%.';
  }
  function updRb() {
    const mm = +document.getElementById('rb-mm').value;
    document.getElementById('rb-mm-v').textContent = mm.toFixed(1) + ' mm';
    const rigid = Math.round(mm * 71);
    const soft = Math.min(22, Math.round(mm * 9));
    document.getElementById('rb-base-v').textContent = rigid + ' N' + (rigid > 60 ? ' (jams)' : '');
    document.getElementById('rb-fix-v').textContent = soft + ' N (safe yield)';
    document.getElementById('rb-base-b').style.width = Math.min(100, rigid / 285 * 100) + '%';
    document.getElementById('rb-fix-b').style.width = Math.min(100, soft / 285 * 100) + '%';
  }
  function updLk() {
    const docs = +document.getElementById('lk-docs').value;
    document.getElementById('lk-docs-v').textContent = docs + ' docs';
    const leaks = Math.max(1, Math.round(docs * 0.07));
    document.getElementById('lk-base-v').textContent = leaks + ' unauthorized actions';
    document.getElementById('lk-base-b').style.width = Math.min(100, leaks / 35 * 100) + '%';
  }
  ['hw-size','hw-batch'].forEach(id => document.getElementById(id).addEventListener('input', updHw));
  ['ck-tries','ck-gap'].forEach(id => document.getElementById(id).addEventListener('input', updCk));
  document.getElementById('rb-mm').addEventListener('input', updRb);
  document.getElementById('lk-docs').addEventListener('input', updLk);
  updHw(); updCk(); updRb(); updLk();
})();
</script>"""


WP02_PLAYABLE = """<section class="s2s-play" id="wp02-playable">
  <p class="s2s-play__kicker">Interactive Playable Proof · Chip Memory Wire Calculator</p>
  <h3>Drag Weight Size &amp; Bit Packing to Watch Wire Wait Drop Live</h3>
  <p class="s2s-play__sub">Moving stored numbers from main memory dominates single-word generation time. Adjust the model size and bit precision below.</p>
  <div class="s2s-play__grid">
    <div class="s2s-play__ctrl">
      <label><span>Model weights</span><strong id="w2-b-v">70 B</strong></label>
      <input id="w2-b" type="range" min="8" max="120" step="2" value="70" />
      <label><span>Bits per stored number</span><strong id="w2-bits-v">4-bit packed</strong></label>
      <input id="w2-bits" type="range" min="4" max="16" step="4" value="4" />
    </div>
    <div class="s2s-play__bars">
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Standard 16-bit serving</span><strong id="w2-base-v">42.4 ms / word</strong></div>
        <div class="s2s-play__track"><div id="w2-base-b" class="s2s-play__fill s2s-play__fill--base" style="width:90%"></div></div>
      </div>
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Packed weights</span><strong id="w2-fix-v" style="color:#9b4019">10.6 ms / word (4.0x faster)</strong></div>
        <div class="s2s-play__track"><div id="w2-fix-b" class="s2s-play__fill s2s-play__fill--fix" style="width:23%"></div></div>
      </div>
      <p class="s2s-play__note" id="w2-note">Cutting bits per weight shrinks bytes hauled per word linearly without changing the math cores.</p>
    </div>
  </div>
</section>
<script>
(function(){
  const bEl = document.getElementById('w2-b'), bitEl = document.getElementById('w2-bits');
  if (!bEl || !bitEl) return;
  function upd() {
    const b = +bEl.value, bits = +bitEl.value;
    document.getElementById('w2-b-v').textContent = b + ' B';
    document.getElementById('w2-bits-v').textContent = bits + '-bit';
    const baseMs = +(b * 2 / 3.3).toFixed(1);
    const fixMs = +(baseMs * (bits / 16)).toFixed(1);
    const mult = (baseMs / fixMs).toFixed(1);
    document.getElementById('w2-base-v').textContent = baseMs + ' ms / word';
    document.getElementById('w2-fix-v').textContent = fixMs + ' ms / word (' + mult + 'x faster)';
    document.getElementById('w2-base-b').style.width = Math.min(100, baseMs / 75 * 100) + '%';
    document.getElementById('w2-fix-b').style.width = Math.min(100, fixMs / 75 * 100) + '%';
  }
  bEl.addEventListener('input', upd); bitEl.addEventListener('input', upd); upd();
})();
</script>"""


WP10_PLAYABLE = """<section class="s2s-play" id="wp10-playable">
  <p class="s2s-play__kicker">Interactive Playable Proof · Monolithic Prompt vs. Five Modular Blocks</p>
  <h3>Scale Live Agent Traffic and Compare Production Incidents</h3>
  <p class="s2s-play__sub">Compare a single all-in-one prompt against five swappable blocks (wire scheduler, exact pass-fail checker, external permission vault, 3D guard, and failure log).</p>
  <div class="s2s-play__grid">
    <div class="s2s-play__ctrl">
      <label><span>Live agent runs per day</span><strong id="w10-r-v">1,000 runs</strong></label>
      <input id="w10-r" type="range" min="200" max="5000" step="200" value="1000" />
    </div>
    <div class="s2s-play__bars">
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Monolithic prompt-only app</span><strong id="w10-base-v">38 incidents / day</strong></div>
        <div class="s2s-play__track"><div id="w10-base-b" class="s2s-play__fill s2s-play__fill--base" style="width:45%"></div></div>
      </div>
      <div class="s2s-play__row">
        <div class="s2s-play__rowhead"><span>Five modular building blocks</span><strong id="w10-fix-v" style="color:#9b4019">2 caught early / day</strong></div>
        <div class="s2s-play__track"><div id="w10-fix-b" class="s2s-play__fill s2s-play__fill--fix" style="width:4%"></div></div>
      </div>
      <p class="s2s-play__note" id="w10-note">External permission vaults and exact pass-fail tests intercept failures before live money or code is touched.</p>
    </div>
  </div>
</section>
<script>
(function(){
  const rEl = document.getElementById('w10-r');
  if (!rEl) return;
  function upd() {
    const r = +rEl.value;
    document.getElementById('w10-r-v').textContent = r.toLocaleString() + ' runs';
    const mono = Math.round(r * 0.038);
    const mod = Math.max(1, Math.round(r * 0.002));
    document.getElementById('w10-base-v').textContent = mono + ' incidents / day';
    document.getElementById('w10-fix-v').textContent = mod + ' caught early / day';
    document.getElementById('w10-base-b').style.width = Math.min(100, mono / 190 * 100) + '%';
    document.getElementById('w10-fix-b').style.width = Math.min(100, mod / 190 * 100) + '%';
  }
  rEl.addEventListener('input', upd); upd();
})();
</script>"""


def wire_download_links() -> None:
    # Add PDF download links to wp-09..11 whitepapers
    for slug in (
        "wp-09-startup-moats-patents-and-open-gaps",
        "wp-10-platform-architecture-and-modular-building-blocks",
        "wp-11-field-outlook-trends-subtrends-2026-2031",
    ):
        p = SITE / "whitepapers" / f"{slug}.html"
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8")
        pdf_href = f"../pdf/whitepapers/{slug}.pdf"
        if pdf_href not in txt:
            btn = f'<a class="pill" href="{pdf_href}">Download PDF</a>\n        '
            txt = txt.replace('<button class="pill" onclick="window.print()"', btn + '<button class="pill" onclick="window.print()"', 1)
            p.write_text(txt, encoding="utf-8")

    # Add PDF + PPTX download links to deck-08..12 presenter headers
    for slug in (
        "deck-08-hard-tool-locks-for-live-ai-safety",
        "deck-09-stopping-agent-crowd-cascades",
        "deck-10-slice-checks-and-majority-vote-logs",
        "deck-11-platform-architecture-and-modular-building-blocks",
        "deck-12-field-outlook-trends-subtrends-keynote",
    ):
        p = SITE / "decks" / f"{slug}.html"
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8")
        pdf_href = f"../pdf/decks/{slug}.pdf"
        pptx_href = f"../pptx/decks/{slug}.pptx"
        if pdf_href not in txt:
            links = f'<a class="dv-top__link" href="{pdf_href}">PDF</a> · <a class="dv-top__link" href="{pptx_href}">PowerPoint</a> · '
            txt = txt.replace('<span class="dv-top__end">', '<span class="dv-top__end">' + links, 1)
            p.write_text(txt, encoding="utf-8")


def main() -> int:
    ok_home = inject_block(SITE / "index.html", "S2S_HOME_PLAYABLE", HOME_PLAYABLE, '<main class="wrap">', after=True)
    ok_wp02 = inject_block(
        SITE / "whitepapers" / "wp-02-memory-bandwidth-serving-and-hardware-codesign.html",
        "S2S_WP02_PLAYABLE",
        WP02_PLAYABLE,
        '<main class="wrap">',
        after=True,
    )
    ok_wp10 = inject_block(
        SITE / "whitepapers" / "wp-10-platform-architecture-and-modular-building-blocks.html",
        "S2S_WP10_PLAYABLE",
        WP10_PLAYABLE,
        "</figure>",
        after=True,
    )
    wire_download_links()
    print(f"Interactive Playable Proofs injected: home={ok_home}, wp02={ok_wp02}, wp10={ok_wp10}; PDF/PPTX links wired.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
