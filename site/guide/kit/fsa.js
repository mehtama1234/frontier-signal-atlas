/* Frontier Signal Atlas prototype v1 — behaviour. Built on the house drawing kit (drawing-kit.js). Pages declare <body data-page="…">. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var qs = new URLSearchParams(location.search);
  var D = window.FSA, TR = window.FSA_TRENDS || [], C = D.counts || {};
  /* Kit labels at 12 px are lifted to 13 px. */
  var up13 = function (s) { return s.replace(/font-size="12"/g, 'font-size="13"'); };
  var draw = function (part, o) { return up13(DrawKit.svg(part, o)); };

  /* ---------- test state: window.name survives page changes in this tab ---------- */
  var store = {
    all: function () { try { var o = JSON.parse(window.name || '{}'); return o && o.fsa ? o.fsa : {}; } catch (e) { return {}; } },
    get: function (k) { var v = store.all()[k]; return v === undefined ? null : v; },
    set: function (k, v) { var a = store.all(); a[k] = v; try { window.name = JSON.stringify({ fsa: a }); } catch (e) { /* ignore */ } }
  };
  var TASKS = {
    1: 'From the scale model on the home page, open the station where a person decides.',
    2: 'Find the file and line that show how many human reviews have been recorded.',
    3: 'In the review queue, show only drafts that bottom out in incentive_or_proxy_gap, then open “Verifier Selection Gaps & Reward Hacking”.',
    4: 'Record a Revise decision with a partial grade on any draft. Fix anything the form flags.',
    5: 'The review queue failed to load. Get it back.'
  };
  if (qs.get('task') && TASKS[qs.get('task')]) store.set('task', +qs.get('task'));
  function done(n) {
    if (store.get('task') !== n) return;
    var res = store.get('results') || {}; res[n] = 'pass'; store.set('results', res); store.set('task', null);
    var b = $('.task-banner'); if (b) b.remove();
    var t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status');
    t.innerHTML = '<span>Task ' + n + ' complete.</span><a href="test.html">Back to the tasks</a>';
    document.body.appendChild(t);
  }
  function taskBanner() {
    var n = store.get('task'); if (!n || document.body.dataset.page === 'test') return;
    var b = document.createElement('div'); b.className = 'notice ghostbox task-banner'; b.setAttribute('role', 'note');
    b.style.cssText = 'margin:12px auto 0;max-width:1248px;width:calc(100% - 32px)';
    b.innerHTML = '<span><span class="mono" style="font-size:13px">TASK ' + n + ' · </span>' + esc(TASKS[n]) + '</span><a href="test.html">Leave task</a>';
    var m = $('main'); if (m) m.insertBefore(b, m.firstChild);
  }

  /* ---------- chrome ---------- */
  function chrome() {
    var btn = $('.menu-btn'), nav = $('#nav');
    if (btn && nav) btn.addEventListener('click', function () { var o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', String(o)); btn.textContent = o ? 'Close' : 'Menu'; });
    $$('[data-tb]').forEach(tbDraw);
    if (window.ResizeObserver) { var tro = new ResizeObserver(function (es) { es.forEach(function (e) { tbDraw(e.target); }); }); $$('[data-tb]').forEach(function (el) { tro.observe(el.parentElement); }); }
    $$('[data-draw]').forEach(function (el) { var o = JSON.parse(el.dataset.draw); el.classList.add('part-' + o.part); el.innerHTML = draw(o.part, o); });
    taskBanner();
  }

  /* Title block: the kit drawing when it fits at 1:1, else the same four cells as a 2×2 block (labels stay 13 px). */
  function tbDraw(el) {
    el = el.matches && el.matches('[data-tb]') ? el : $('[data-tb]', el); if (!el) return;
    var d = el.dataset, w = +d.w || 400, room = el.parentElement.clientWidth, mode = room >= w || !room ? 'svg' : 'html';
    if (el.dataset.mode === mode) return; el.dataset.mode = mode;
    if (mode === 'svg') { el.innerHTML = draw('titleblock', { dwg: d.tb, rev: d.rev || 'A', scale: d.scale || 'NTS', status: d.status || 'DRAFT', w: w }); return; }
    el.innerHTML = '<dl class="tb-html" aria-label="Title block">' + [['DWG', d.tb], ['REV', d.rev || 'A'], ['SCALE', d.scale || 'NTS'], ['STATUS', d.status || 'DRAFT']].map(function (c) { return '<div><dt>' + c[0] + '</dt><dd>' + esc(c[1]) + '</dd></div>'; }).join('') + '</dl>';
  }

  /* Keep every SVG label at 13 px or more once the drawing is scaled to its box. */
  function fitLabels(svg) {
    if (!svg || !svg.viewBox || !svg.viewBox.baseVal) return;
    var vb = svg.viewBox.baseVal, w = svg.getBoundingClientRect().width; if (!w || !vb.width) return;
    var s = Math.min(w / vb.width, svg.getBoundingClientRect().height / vb.height || Infinity);
    $$('text', svg).forEach(function (t) {
      var base = +t.dataset.fs || +t.getAttribute('font-size') || 13; t.dataset.fs = base;
      t.setAttribute('font-size', String(Math.max(base, Math.ceil(13 / s * 10) / 10)));
    });
  }

  /* ---------- the scale model ---------- */
  function rows() {
    var S = D.stations;
    var st = function (i, v, extra) { var s = S[i]; return Object.assign({ variant: v, tag: s.tag, name: s.name, href: s.href }, extra || {}); };
    return [
      [st(0, 'sheets'), st(1, 'container'), st(2, 'press'), st(3, 'gate', { focus: true, name: 'Meaning review, in focus' })],
      [st(4, 'dish'), st(5, 'flask'), { ghost: true, tag: '··', name: 'Allowed claims: ghost, no source' }]
    ];
  }
  var LEADERS = [
    { n: '01', label: 'Drafts at the gate', value: C.awaiting + ' waiting', x: 68, y: 26, z: 56, dx: 58, dy: -66, len: 14 },
    { n: '02', label: 'Reviews recorded', value: C.reviewed + (C.entries ? ' recorded' : ' · ledger empty'), x: 68, y: 26, z: 40, dx: 58, dy: -12, len: 14 },
    { n: '03', label: 'Decisions offered', value: 'accept · revise · reject', x: 68, y: 26, z: 20, dx: 58, dy: 40, len: 14 },
    { n: '04', label: 'Step that allows claims', value: D.promotion ? D.promotion : '— · not found in code', x: 68, y: 26, z: 2, dx: 58, dy: 92, len: 14 }
  ];
  var BASE = { cols: 4, G: 96, padL: 16, padR: 16, padTop: 44 };
  function floorSvg(opts) { return up13(DrawKit.floor(Object.assign({ rows: rows() }, BASE, opts))); }
  function ghostTag(svg) {
    /* Name the missing source on the ghost station. */
    var g = $$('.ds-ghost', svg)[0]; if (!g || D.promotion) return;
    var bb = g.getBBox(), ns = 'http://www.w3.org/2000/svg', t = document.createElementNS(ns, 'g');
    t.setAttribute('class', 'ds-tag');
    var x = bb.x + bb.width / 2 - 40, y = bb.y + bb.height + 4;
    t.innerHTML = '<path d="M' + (x - 6) + ' ' + y + 'h172v22h-172Z" fill="#f4ede1" stroke="#8f7d69" stroke-width="1.5" stroke-dasharray="4 3"/><text x="' + x + '" y="' + (y + 16) + '" font-family="\'JetBrains Mono\', monospace" font-size="13" fill="#54493f">source: none in code</text>';
    svg.appendChild(t);
  }
  function rmRange() { var v = Object.keys(D.readmeLines || {}).map(function (k) { return D.readmeLines[k]; }).filter(Boolean); return v.length ? ':' + Math.min.apply(null, v) + '–' + Math.max.apply(null, v) : ''; }
  function homePage() {
    var desk = $('#floor'), crop = $('#floorCrop'), ov = $('#floorOv');
    desk.innerHTML = floorSvg({ leaders: LEADERS, extraR: 290, alt: 'Scale model of the review pipeline: six stations and one ghost on one plate. Station 04, the meaning-review gate, is in rust with four leaders: ' + C.awaiting + ' drafts waiting, ' + C.reviewed + ' reviews recorded, decisions accept, revise or reject, and ' + (D.promotion ? 'the code step that allows claims.' : 'no code step that allows claims.') });
    var box = { l: 90, t: 96, w: 300, h: 250 };
    crop.innerHTML = floorSvg({ leaders: LEADERS.map(function (l) { return Object.assign({}, l, { label: '', value: '', dx: 40, len: 8 }); }), crop: box, cls: 'ds-crop', alt: 'Detail A at 2 to 1: the meaning-review gate in rust with leaders 01 to 04.' });
    ov.innerHTML = floorSvg({ leaders: null, detailBox: box, alt: 'Overview of the whole floor: a dashed rust box marks detail A around the review gate.' });
    var ovSvg = $('svg', ov); $$('text,.ds-tag', ovSvg).forEach(function (t) { t.parentNode.removeChild(t); });
    var dsv = $('svg', desk); ghostTag(dsv);
    var fit = function () { fitLabels(dsv); fitLabels($('svg', crop)); };
    if (window.ResizeObserver) { var ro = new ResizeObserver(fit); ro.observe(desk); ro.observe(crop); } else window.addEventListener('resize', fit);
    fit();
    /* legend + signature toggle */
    var lg = $('#legend'), mode = 'repo';
    function render() {
      lg.innerHTML = D.stations.map(function (s) {
        var v = s[mode], diff = s.repo !== s.readme && mode === 'readme' && /\d/.test(s.readme);
        return '<li' + (s.focus ? ' class="focus"' : '') + '><a href="' + s.href + '"><span class="tg">' + s.tag + '</span><span>' + esc(s.name) + '</span></a><span class="v' + (diff ? ' conflict' : '') + '">' + esc(v) + '</span></li>';
      }).join('') + '<li><span style="display:flex;gap:8px"><span class="tg">··</span><span>Allowed claims</span></span><span class="v">— <span class="sr-only">unknown</span></span></li>';
      $$('#countSeg button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.mode === mode)); });
      $('#countNote').textContent = mode === 'repo' ? 'Counted from the data files.' : 'As README.md' + rmRange() + ' states them. Double underline: disagrees with the data.';
    }
    $$('#countSeg button').forEach(function (b) { b.addEventListener('click', function () { mode = b.dataset.mode; render(); }); });
    render();
  }

  /* ---------- how it works ---------- */
  var SHORT = { information: 'information', boundary_constraint: 'boundary', waiting_or_movement: 'waiting/moving', feedback_or_delay: 'feedback/delay', sample_support: 'sample support', incentive_or_proxy_gap: 'incentive/proxy' };
  function howPage() {
    var el = $('#route');
    el.innerHTML = up13(DrawKit.floor({ cols: 7, G: 92, padL: 16, padR: 16, padTop: 96, rows: [[
      { variant: 'sheets', tag: '1', name: 'Harvest course packets', href: '#step-1' },
      { variant: 'container', tag: '2', name: 'Write trend drafts', href: '#step-2' },
      { variant: 'press', tag: '3', name: 'Format gate', href: '#step-3' },
      { variant: 'gate', tag: '4', name: 'Meaning review, in focus', focus: true, href: '#step-4' },
      { variant: 'dish', tag: '5', name: 'Watch evidence signals', href: '#step-5' },
      { variant: 'flask', tag: '6', name: 'Bet memos', href: '#step-6' },
      { ghost: true, tag: '··', name: 'Allowed claims: ghost' }
    ]], alt: 'The route: seven stations in one row. Step 4, meaning review, is in rust. The last station is a ghost: no step allows claims yet.' }));
    var sv = $('svg', el), fit = function () { fitLabels(sv); };
    if (window.ResizeObserver) new ResizeObserver(fit).observe(el); fit();
    $('#limits').innerHTML = D.limits.map(function (l, i) { return draw('bar', { label: SHORT[l[0]], value: l[1], max: 240, evidence: 'sourced', w: 220, focus: i === 0, note: 'sourced · line ' + l[2].split(':')[1] }); }).join('');
  }

  /* ---------- evidence ---------- */
  function evidencePage() {
    var body = $('#cbody'), sel = qs.get('n') || 'N-25';
    if (!D.numbers.some(function (n) { return n.id === sel; })) sel = 'N-01';
    var counts = {}; D.numbers.forEach(function (c) { counts[c.ev] = (counts[c.ev] || 0) + 1; });
    $('#evbars').innerHTML = ['sourced', 'worked out', 'conflict', 'unknown'].map(function (k) {
      return draw('bar', { label: k[0].toUpperCase() + k.slice(1), value: counts[k] || 0, max: 16, evidence: k, focus: k === 'unknown', unit: 'numbers', w: 200, note: k });
    }).join('');
    function render(focusIns) {
      body.innerHTML = D.numbers.map(function (c) {
        return '<tr class="' + (c.id === sel ? 'sel' : '') + (c.id === 'N-25' ? ' focusrow' : '') + '"><td data-l="ID"><button class="rowbtn" type="button" data-id="' + c.id + '" aria-pressed="' + (c.id === sel) + '" aria-controls="ins">' + c.id + '</button></td><td class="n" data-l="Number">' + esc(c.v) + '</td><td data-l="What">' + esc(c.what) + '</td><td class="src" data-l="Source">' + esc(c.src) + '</td><td data-l="How"><span class="evk">' + draw('evidence', { kind: c.ev, label: false }) + '<span>' + c.ev + '</span></span></td></tr>';
      }).join('');
      var c = D.numbers.filter(function (x) { return x.id === sel; })[0];
      $('#ins').innerHTML = '<p class="eyebrow">Number inspector · ' + c.id + '</p><div class="num" style="font:400 48px/1 Fraunces,serif;margin-top:8px' + (c.ev === 'unknown' ? ';color:#54493f' : '') + '">' + esc(c.v) + '</div><p style="font-weight:500;margin:8px 0 0">' + esc(c.what) + '</p>' +
        (c.ev === 'unknown' ? '<p style="margin:10px 0 0"><span class="ghost-tag">ghost · missing source: promotion code</span></p>' : '') +
        '<dl class="kv"><dt>SOURCE</dt><dd class="mono">' + esc(c.src) + '</dd><dt>HOW</dt><dd>' + esc(c.ev) + '</dd>' + (c.note ? '<dt>NOTE</dt><dd>' + esc(c.note) + '</dd>' : '') + '</dl>';
      $$('.rowbtn', body).forEach(function (b) { b.addEventListener('click', function () { sel = b.dataset.id; render(true); if (sel === 'N-02') done(2); }); });
      if (focusIns) $('#ins').focus();
    }
    render(false);
    if (sel === 'N-02' && qs.get('n')) done(2);
  }

  /* ---------- app: meaning-review queue ---------- */
  var LIMITS = ['information', 'waiting_or_movement', 'feedback_or_delay', 'sample_support', 'boundary_constraint', 'incentive_or_proxy_gap'];
  function appPage() {
    if (qs.get('from') === 'model') done(1);
    var state = qs.get('state') || 'populated', tab = qs.get('tab') === 'reviewed' ? 'reviewed' : 'waiting', lim = qs.get('limit') || 'all', cur = qs.get('t') || null, list = $('#qlist'), status = $('#qstatus'), q = $('#qq');
    $$('.tabs a').forEach(function (a) { a.setAttribute('aria-current', a.dataset.tab === tab ? 'page' : 'false'); });
    $('#qlim').innerHTML = '<option value="all">All six limits</option>' + LIMITS.map(function (l) { return '<option value="' + l + '">' + l + '</option>'; }).join('');
    $('#qlim').value = LIMITS.indexOf(lim) > -1 ? lim : 'all'; lim = $('#qlim').value;
    $('#qstate').value = state;
    function rowsFor() {
      var term = (q.value || '').trim().toLowerCase();
      return TR.filter(function (t) { return (lim === 'all' || t.limit === lim) && (!term || (t.title + ' ' + t.theme + ' ' + t.slug).toLowerCase().indexOf(term) > -1); });
    }
    function detail(t) {
      var p = $('#qdetail');
      if (!t) { p.innerHTML = '<p class="eyebrow">Draft</p><p style="margin:8px 0 0">Pick a draft from the list to read it and record a decision.</p>'; return; }
      p.innerHTML = '<p class="eyebrow">Draft · ' + esc(t.maturity) + '</p><h2 style="margin-top:6px">' + esc(t.title) + '</h2>' +
        '<dl class="kv"><dt>THEME</dt><dd>' + esc(t.theme) + '</dd><dt>LIMIT</dt><dd class="mono">' + esc(t.limit) + '</dd><dt>STATUS</dt><dd class="mono">' + esc(t.status) + '</dd><dt>CLAIMS</dt><dd class="mono">claims_allowed: ' + String(t.claims) + '</dd><dt>SOURCE</dt><dd class="mono">' + esc(t.file) + ':' + t.lStatus + '</dd></dl>' +
        '<p class="eyebrow" style="margin-top:16px">Disproof test · draft text, not reviewed</p><p style="margin:6px 0 0;font-size:15px">' + esc(t.disproof) + '</p><p class="mono" style="font-size:13px;color:#54493f;margin:4px 0 0">' + esc(t.file) + ':' + t.lDisproof + '</p>' +
        '<form id="dform" novalidate style="margin-top:20px;border-top:1px solid #dccfba;padding-top:16px"><p class="eyebrow">Record a decision</p>' +
        '<div class="notice" id="dsum" role="alert" tabindex="-1" hidden style="margin-top:10px"></div>' +
        '<div class="form-grid"><fieldset id="decision"><legend>Decision</legend><div class="radios">' + ['accept', 'revise', 'reject'].map(function (d) { return '<label><input type="radio" name="decision" id="d-' + d + '" value="' + d + '"> ' + d[0].toUpperCase() + d.slice(1) + '</label>'; }).join('') + '</div><p class="err" id="decision-err"></p></fieldset>' +
        '<fieldset id="grade"><legend>Self-grade on the transfer puzzle</legend><div class="radios">' + ['strong', 'partial', 'misconception'].map(function (d) { return '<label><input type="radio" name="grade" id="g-' + d + '" value="' + d + '"> ' + d + '</label>'; }).join('') + '</div><p class="err" id="grade-err"></p></fieldset>' +
        '<div class="field"><label for="note">Reviewer note</label><textarea id="note" name="note" aria-describedby="note-hint note-err"></textarea><span class="hint" id="note-hint">What would change your answer? 20 characters or more.</span><p class="err" id="note-err"></p></div>' +
        '<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center"><button class="cta" type="submit">Record decision</button><span class="sent-tag">prototype · nothing sent</span></div></div></form>' +
        '<div class="done-box" id="ddone" tabindex="-1" hidden></div>' +
        '<div class="figfoot"><div style="display:flex;gap:12px;align-items:flex-end"><div style="width:120px;flex:none" aria-hidden="true">' + draw('station', { variant: 'gate', focus: true }) + '</div><p class="cap">FIG. 4 — This draft at the review gate. Rust: the gate.</p></div><div class="tb">' + draw('titleblock', { dwg: 'FSA-APP-04', rev: 'A', scale: 'NTS', status: 'DRAFT', w: 340 }) + '</div></div>';
      wireForm(t);
    }
    function wireForm(t) {
      var f = $('#dform');
      var rules = {
        decision: function () { return $('input[name=decision]:checked', f) ? '' : 'Pick accept, revise or reject.'; },
        grade: function () { return $('input[name=grade]:checked', f) ? '' : 'Pick how your transfer-puzzle answer graded.'; },
        note: function () { return $('#note').value.trim().length >= 20 ? '' : 'Write at least 20 characters: what would change your answer?'; }
      };
      function check(k) { var m = rules[k](), e = $('#' + k + '-err'); e.textContent = m; var tgt = k === 'note' ? $('#note') : $('#' + k); if (k === 'note') tgt.setAttribute('aria-invalid', m ? 'true' : 'false'); else $$('input', tgt).forEach(function (i) { i.setAttribute('aria-invalid', m ? 'true' : 'false'); }); return !m; }
      $$('input', f).forEach(function (i) { i.addEventListener('change', function () { check(i.name); }); });
      $('#note').addEventListener('input', function () { if ($('#note').getAttribute('aria-invalid') === 'true') check('note'); });
      $('#note').addEventListener('blur', function () { if ($('#note').value) check('note'); });
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var bad = ['decision', 'grade', 'note'].filter(function (k) { return !check(k); }), sum = $('#dsum');
        if (bad.length) {
          sum.hidden = false;
          sum.innerHTML = '<span><strong>' + bad.length + (bad.length > 1 ? ' fields need' : ' field needs') + ' a fix.</strong> ' + bad.map(function (k) { var id = k === 'note' ? 'note' : (k === 'decision' ? 'd-accept' : 'g-strong'); return '<a href="#' + id + '">' + { decision: 'Decision', grade: 'Self-grade', note: 'Reviewer note' }[k] + '</a>'; }).join(' · ') + '</span>';
          sum.focus(); return;
        }
        var dec = $('input[name=decision]:checked', f).value, gr = $('input[name=grade]:checked', f).value, days = D.revisit[gr];
        var dt = new Date(); dt.setDate(dt.getDate() + days);
        var ds = dt.getFullYear() + '-' + String(dt.getMonth() + 1).padStart(2, '0') + '-' + String(dt.getDate()).padStart(2, '0');
        sum.hidden = true; f.hidden = true;
        var ok = $('#ddone'); ok.hidden = false;
        ok.innerHTML = '<p class="sent-tag" style="display:inline-block;margin:0">prototype · nothing sent</p><p style="margin:12px 0 0"><strong>Would record: ' + esc(dec) + ' (' + esc(gr) + ') for trend:' + esc(t.slug) + '.</strong> Next revisit in ' + days + ' days, on ' + ds + ' <span class="mono" style="font-size:13px">(data/review-ledger.json:' + D.revisitLines[gr] + ')</span>.</p>' +
          '<p style="margin:10px 0 0;font-size:15px">In the repo this appends one ledger entry (' + esc(D.recorderRef) + '). ' + (dec === 'accept' ? (D.promotion ? 'An accept then promotes the draft (' + esc(D.promotion) + ').' : 'It would <strong>not</strong> flip claims_allowed: no code does that yet.') : 'claims_allowed stays false.') + '</p>' +
          '<button class="cta ghost" type="button" id="dagain" style="margin-top:12px">Record another</button>';
        ok.focus();
        $('#dagain').addEventListener('click', function () { detail(t); $('#d-accept').focus(); });
        if (dec === 'revise' && gr === 'partial') done(4);
      });
    }
    function render() {
      $('#qlim').value = lim;
      if (state === 'loading') { status.textContent = 'Loading drafts…'; list.innerHTML = '<div class="qhead"><span>Loading</span></div>' + new Array(7).join('<div class="skel-row" aria-hidden="true"></div>'); detail(null); return; }
      if (state === 'error') {
        status.textContent = '';
        list.innerHTML = '<div class="notice" role="alert" style="border:0;border-radius:0;flex-direction:column;align-items:flex-start"><span><strong>The draft list did not load.</strong> The queue request failed (prototype: simulated). No decision is lost; none has been recorded.</span><button class="cta" type="button" id="retry">Try again</button></div>';
        detail(null);
        $('#retry').addEventListener('click', function () { state = 'loading'; render(); setTimeout(function () { state = 'populated'; $('#qstate').value = state; render(); done(5); var r = $('.qrow'); if (r) r.focus(); }, 700); });
        return;
      }
      if (tab === 'reviewed') {
        status.textContent = D.reviews.length + ' decisions recorded';
        if (D.reviews.length) { list.innerHTML = '<div class="qhead"><span>Packet</span><span>Decision</span></div>' + D.reviews.map(function (e) { return '<div class="qrow" style="cursor:default"><span class="t">' + esc(e.packet_id) + '</span><span class="s">' + esc(e.decision) + ' · ' + esc(e.self_grade) + '</span><span class="m"><span>' + esc(e.timestamp_utc) + '</span><span>next ' + esc(e.next_revisit_utc) + '</span></span></div>'; }).join(''); detail(null); return; }
        list.innerHTML = '<div class="notice ghostbox" style="border:0;border-radius:0;flex-direction:column;align-items:flex-start"><div>' + draw('ghost', { a: 64, b: 48, h: 36, label: 'No reviews yet', source: D.ledgerRef }) + '</div><p style="margin:0"><strong>Nobody has reviewed a draft yet.</strong> The ledger holds no entries, so every draft still has claims_allowed: false.</p><span class="ghost-tag">ghost · missing source: a first human review</span><a class="cta ghost" href="app.html">Go to the ' + C.awaiting + ' waiting</a></div>';
        detail(null); return;
      }
      var r = state === 'empty' ? [] : rowsFor();
      status.textContent = r.length + ' of ' + TR.length + ' drafts shown · ' + C.awaiting + ' waiting';
      if (!r.length) {
        list.innerHTML = '<div class="notice ghostbox" style="border:0;border-radius:0;flex-direction:column;align-items:flex-start"><div>' + draw('ghost', { a: 60, b: 48, h: 36, label: 'No draft matches', source: state === 'empty' ? 'state: empty' : 'search: ' + (q.value || lim).slice(0, 24) }) + '</div><p style="margin:0"><strong>No draft matches.</strong> Try a plain word such as <em>control</em>, <em>trust</em> or <em>verifier</em>, or pick all six limits.</p><button class="cta ghost" type="button" id="clear">Clear the filters</button></div>';
        $('#clear').addEventListener('click', function () { q.value = ''; lim = 'all'; state = 'populated'; $('#qstate').value = state; render(); q.focus(); });
        detail(null); return;
      }
      list.innerHTML = '<div class="qhead"><span>Draft</span><span>Status</span></div>' + r.map(function (t) {
        return '<button class="qrow" type="button" data-slug="' + t.slug + '" aria-current="' + (t.slug === cur) + '"><span class="t">' + esc(t.title) + '</span><span class="s">awaiting review</span><span class="m"><span>' + esc(t.limit) + '</span><span>' + esc(t.maturity) + '</span></span></button>';
      }).join('');
      $$('.qrow', list).forEach(function (b) { b.addEventListener('click', function () { cur = b.dataset.slug; $$('.qrow', list).forEach(function (x) { x.setAttribute('aria-current', String(x === b)); }); var t = TR.filter(function (x) { return x.slug === cur; })[0]; detail(t); if (cur === 'verifier-proxy-hacking' && lim === 'incentive_or_proxy_gap') done(3); if (window.innerWidth < 1000) $('#qdetail').scrollIntoView({ block: 'start' }); $('#qdetail h2').setAttribute('tabindex', '-1'); $('#qdetail h2').focus({ preventScroll: window.innerWidth >= 1000 }); }); });
      detail(TR.filter(function (x) { return x.slug === cur && r.indexOf(x) > -1; })[0] || null);
    }
    $('#qlim').addEventListener('change', function (e) { lim = e.target.value; if (state === 'populated' || state === 'empty') render(); });
    q.addEventListener('input', function () { if (state === 'populated') render(); });
    $('#qstate').addEventListener('change', function (e) { state = e.target.value; render(); });
    render();
  }

  /* ---------- deck: 16:9 at every width ---------- */
  /* Large drawn models with no text inside, so they read at any size. */
  function noTags(svg) { return svg.replace(/<g class="ds-tag">[\s\S]*?<\/g>/g, ''); }
  function deckArt(kind) {
    if (kind === 'floor') return noTags(up13(DrawKit.floor(Object.assign({ rows: rows() }, BASE, { padTop: 24, leaders: null, alt: '' }))));
    if (kind === 'route') return noTags(up13(DrawKit.floor({ cols: 7, G: 92, padL: 16, padR: 16, padTop: 24, alt: '', rows: [[
      { variant: 'sheets', tag: '1' }, { variant: 'container', tag: '2' }, { variant: 'press', tag: '3' }, { variant: 'gate', tag: '4', focus: true },
      { variant: 'dish', tag: '5' }, { variant: 'flask', tag: '6' }, { ghost: true, tag: '·' }]] })));
    if (kind === 'pairs') {
      var P = D.pairs;
      return '<div class="pairs">' + P.map(function (p) {
        var hd = Math.round(200 * p[1] / p[1]), hr = Math.max(6, Math.round(200 * p[0] / p[1]));
        return '<div class="pair">' + DrawKit.svg('block', { a: 70, b: 56, h: hr, sx: 2, sy: 2, sz: 1, shadow: true }).replace(/stroke="#211a16"/g, 'stroke="#211a16" stroke-dasharray="1.5 3.5"') + DrawKit.svg('block', { a: 70, b: 56, h: hd, sx: 2, sy: 2, sz: 4, focus: p[2] }) + '</div>';
      }).join('') + '</div>';
    }
    if (kind === 'gap') return '<div class="duo">' + DrawKit.svg('station', { variant: 'gate', focus: true }) + DrawKit.svg('station', { variant: 'ghost' }) + '</div>';
    return '<div class="duo one">' + DrawKit.svg('station', { variant: 'gate', focus: true }) + '</div>';
  }
  /* README and data blocks share one drawing scale: each svg's height follows its own viewBox height. */
  function sizePairs(el) {
    var svs = $$('.pair svg', el); if (!svs.length) return;
    var hs = svs.map(function (sv) { return sv.viewBox.baseVal.height; }), mx = Math.max.apply(null, hs);
    svs.forEach(function (sv, k) { sv.style.setProperty('height', (hs[k] / mx * 100) + '%', 'important'); });
  }
  function deckPage() {
    var shell = $('.deck-shell'), stage = $('.stage'), sbox = $('.stage-box'), slides = $$('.slide'), dots = $('.dots'), notes = $$('.slide-note'), full = $('#dfull');
    var i = Math.max(0, Math.min(slides.length - 1, (parseInt(location.hash.slice(2), 10) || 1) - 1));
    $$('.s-art', stage).forEach(function (el) { el.innerHTML = deckArt(el.dataset.art); sizePairs(el); $$('svg', el).forEach(function (sv) { sv.setAttribute('aria-hidden', 'true'); sv.removeAttribute('role'); }); });
    dots.innerHTML = slides.map(function (s, k) { return '<button class="dot" type="button" aria-label="Slide ' + (k + 1) + ': ' + esc(s.dataset.title) + '">' + (k + 1) + '</button>'; }).join('');
    function fit() {
      var on = shell.classList.contains('full');
      if (on) {
        var W = window.innerWidth, H = window.innerHeight, rot = H > W, long = rot ? H : W, short = rot ? W : H;
        var w = Math.min(long - 24, (short - 24) * 16 / 9), h = w * 9 / 16;
        sbox.style.cssText = 'position:fixed;left:50%;top:50%;width:' + w + 'px;height:' + h + 'px;max-width:none;transform:translate(-50%,-50%)' + (rot ? ' rotate(90deg)' : '') + ';z-index:101';
      } else sbox.style.cssText = '';
      var bw = sbox.offsetWidth; stage.style.transform = 'scale(' + (bw / 1280) + ')';
      sbox.classList.toggle('phone', bw < 700 && !on);
      shell.classList.toggle('phone', bw < 700 && !on);
    }
    function go(k, quiet) {
      i = Math.max(0, Math.min(slides.length - 1, k));
      slides.forEach(function (s, n) { s.classList.toggle('on', n === i); s.setAttribute('aria-hidden', String(n !== i)); $$('a,button', s).forEach(function (a) { a.tabIndex = n === i ? 0 : -1; }); });
      notes.forEach(function (s, n) { s.hidden = n !== i; });
      $$('.dot', dots).forEach(function (d, n) { d.setAttribute('aria-current', String(n === i)); });
      $('#dcount').textContent = (i + 1) + ' / ' + slides.length;
      $('#dprev').disabled = i === 0; $('#dnext').disabled = i === slides.length - 1;
      if (!quiet) history.replaceState(null, '', '#s' + (i + 1));
    }
    function setFull(on) {
      shell.classList.toggle('full', on); full.setAttribute('aria-pressed', String(on)); full.textContent = on ? 'Exit full screen' : 'Full screen';
      /* Real full screen and landscape lock where the browser allows them; the CSS overlay with rotation works either way. */
      try { if (on && shell.requestFullscreen && !document.fullscreenElement) shell.requestFullscreen().then(function () { if (screen.orientation && screen.orientation.lock) screen.orientation.lock('landscape').catch(function () {}); }).catch(function () {}); } catch (e) { /* ignore */ }
      try { if (!on && document.fullscreenElement) document.exitFullscreen().catch(function () {}); } catch (e) { /* ignore */ }
      fit(); full.focus();
    }
    full.addEventListener('click', function () { setFull(!shell.classList.contains('full')); });
    document.addEventListener('fullscreenchange', function () { if (!document.fullscreenElement && shell.classList.contains('full')) setFull(false); });
    $('#dprev').addEventListener('click', function () { go(i - 1); });
    $('#dnext').addEventListener('click', function () { go(i + 1); });
    $$('.dot', dots).forEach(function (d, n) { d.addEventListener('click', function () { go(n); }); });
    document.addEventListener('keydown', function (e) {
      var tg = e.target.tagName; if (/INPUT|TEXTAREA|SELECT/.test(tg)) return;
      if (e.key === 'ArrowRight' || e.key === 'PageDown') { go(i + 1); e.preventDefault(); }
      if (e.key === 'ArrowLeft' || e.key === 'PageUp') { go(i - 1); e.preventDefault(); }
      if (e.key === 'Home' && tg !== 'A') { go(0); e.preventDefault(); }
      if (e.key === 'End' && tg !== 'A') { go(slides.length - 1); e.preventDefault(); }
      if (e.key === 'Escape' && shell.classList.contains('full')) setFull(false);
    });
    if (window.ResizeObserver) new ResizeObserver(fit).observe(document.body);
    window.addEventListener('resize', fit);
    fit(); go(i, true);
  }

  /* ---------- test ---------- */
  function testPage() {
    var res = store.get('results') || {}, n = 0, total = Object.keys(TASKS).length;
    $$('[data-task]').forEach(function (row) { var k = row.dataset.task, s = $('.st', row); if (res[k] === 'pass') { n++; s.textContent = 'pass'; s.style.fontWeight = '600'; } else { s.textContent = '—'; } });
    var need = Math.ceil(total * 0.7);
    $('#tdial').innerHTML = draw('dial', { label: 'Tasks passed', value: n, flip: need, min: 0, max: total, unit: 'of ' + total, decimals: 0, flipLabel: 'bar', holds: 'BELOW BAR', flips: 'CLEARS BAR', focus: true });
    $('#tneed').textContent = need + ' of ' + total;
    $('#treset').addEventListener('click', function () { store.set('results', {}); store.set('task', null); location.reload(); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    chrome();
    var pg = document.body.dataset.page;
    ({ home: homePage, how: howPage, evidence: evidencePage, app: appPage, deck: deckPage, test: testPage }[pg] || function () {})();
    document.documentElement.setAttribute('data-ready', pg);
  });
})();
