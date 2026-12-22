import { jsxs as l, jsx as s, Fragment as M } from "react/jsx-runtime";
import { useState as A, useRef as q } from "react";
import { createPortal as z } from "react-dom";
import { S as w } from "./words-TLrjDgDv.js";
import { D as G } from "./Overlays2-KrhuzRLJ.js";
import { I as X } from "./icons-CT_oB0DN.js";
import { c as d, u as K } from "./utils-DHSPp2Zo.js";
const de = {
  areaLabel: 18,
  title: 54,
  subtitle: 24,
  footer: 18,
  claim: 36,
  keyFigure: 88,
  figureNote: 24,
  chartLabel: 19,
  source: 18,
  heading: 36,
  points: 24,
  tag: 18,
  chartTitle: 18
}, O = 18, R = { width: 13.333, height: 7.5 };
function E({ scale: e = "preview", alt: n, children: i, className: a }) {
  return /* @__PURE__ */ s("section", { className: d("sd-xslide", `sd-xslide--${e}`, a), "aria-label": n, children: i });
}
function oe({ area: e, title: n, subtitle: i, footer: a, ...r }) {
  return /* @__PURE__ */ l(E, { ...r, className: d("sd-xslide--title", r.className), children: [
    /* @__PURE__ */ s("p", { className: "sd-xslide__area", children: e }),
    /* @__PURE__ */ s("h2", { className: "sd-xslide__title", children: n }),
    /* @__PURE__ */ s("p", { className: "sd-xslide__sub", children: i }),
    /* @__PURE__ */ s("p", { className: "sd-xslide__foot", children: a })
  ] });
}
function U({ bars: e, unit: n, lead: i }) {
  const a = e.length * 68 - 20 + 30, r = i ? 6 : 0;
  return /* @__PURE__ */ s("div", { className: "sd-xslide__chart", children: /* @__PURE__ */ l("div", { className: d("sd-xslide__plot", i && "sd-xslide__plot--lead"), children: [
    /* @__PURE__ */ s("svg", { width: "100%", height: "100%", viewBox: `0 ${-r} 1000 ${a + r}`, preserveAspectRatio: "none", "aria-hidden": "true", focusable: "false", children: e.map((t, o) => t.value === null ? /* @__PURE__ */ s("rect", { className: "sd-xslide__track", x: "1", y: o * 68 + 1, width: "998", height: "46" }, t.label) : /* @__PURE__ */ l("g", { children: [
      /* @__PURE__ */ s("rect", { className: "sd-xslide__edge", x: "1", y: o * 68 + 1, width: "998", height: "46" }),
      /* @__PURE__ */ s("rect", { className: "sd-xslide__bar", x: "0", y: o * 68, width: t.value * 10, height: "48" })
    ] }, t.label)) }),
    /* @__PURE__ */ s("ul", { className: "sd-xslide__bars", children: e.map((t) => /* @__PURE__ */ s("li", { className: d("sd-xslide__brow", t.value === null && "is-gap", t.value !== null && t.value < 50 && "is-short"), children: /* @__PURE__ */ l("span", { className: "sd-xslide__blab", children: [
      t.label,
      t.value === null ? " · not measured" : ""
    ] }) }, t.label)) }),
    /* @__PURE__ */ l("p", { className: "sd-xslide__scale", children: [
      "0–100",
      n === "%" ? "%" : ` ${n}`
    ] })
  ] }) });
}
function ce({ claim: e, figure: n, figureNote: i, bars: a, unit: r, status: t, source: o, lead: p, ..._ }) {
  return /* @__PURE__ */ l(E, { ..._, className: d("sd-xslide--chart", p && "sd-xslide--lead", _.className), children: [
    /* @__PURE__ */ s("h2", { className: "sd-xslide__claim", children: e }),
    /* @__PURE__ */ l("p", { className: "sd-xslide__fig", children: [
      /* @__PURE__ */ s("span", { className: "sd-xslide__num", children: n }),
      " ",
      /* @__PURE__ */ s("span", { className: "sd-xslide__fignote", children: i })
    ] }),
    /* @__PURE__ */ s(U, { bars: a, unit: r, status: t, lead: p }),
    /* @__PURE__ */ l("p", { className: "sd-xslide__source", children: [
      /* @__PURE__ */ s("span", { className: d("sd-xslide__tag", `sd-xslide__tag--${t}`), children: w[t] }),
      " Source: ",
      o
    ] })
  ] });
}
function he({ heading: e, points: n, status: i, note: a, ...r }) {
  return /* @__PURE__ */ l(E, { ...r, className: d("sd-xslide--not", r.className), children: [
    /* @__PURE__ */ s("h2", { className: "sd-xslide__heading", children: e }),
    /* @__PURE__ */ s("ul", { className: "sd-xslide__points", children: n.map((t) => /* @__PURE__ */ s("li", { children: t }, t)) }),
    /* @__PURE__ */ l("p", { className: "sd-xslide__source", children: [
      /* @__PURE__ */ s("span", { className: d("sd-xslide__tag", `sd-xslide__tag--${i}`), children: w[i] }),
      " ",
      a
    ] })
  ] });
}
function pe({ claim: e, left: n, right: i, source: a, ...r }) {
  return /* @__PURE__ */ l(E, { ...r, className: d("sd-xslide--two", r.className), children: [
    /* @__PURE__ */ s("h2", { className: "sd-xslide__claim", children: e }),
    /* @__PURE__ */ s("div", { className: "sd-xslide__pair", children: [n, i].map((t) => /* @__PURE__ */ l("div", { className: "sd-xslide__box", children: [
      /* @__PURE__ */ s("p", { className: "sd-xslide__ctitle", children: t.title }),
      /* @__PURE__ */ s(U, { bars: t.bars, unit: t.unit, status: t.status })
    ] }, t.title)) }),
    /* @__PURE__ */ l("p", { className: "sd-xslide__source", children: [
      "Sources: ",
      a
    ] })
  ] });
}
function C(e) {
  const n = new Map(e.map((t) => [t.id, t])), i = /* @__PURE__ */ new Map();
  for (const t of e) t.pairOf && n.has(t.pairOf) && (i.set(t.pairOf, t.id), i.set(t.id, t.pairOf));
  const a = [], r = /* @__PURE__ */ new Set();
  for (const t of e) {
    if (r.has(t.id)) continue;
    const o = i.get(t.id), p = o ? t.pairOf ? [n.get(o), t] : [t, n.get(o)] : [t];
    p.forEach((_) => r.add(_.id)), a.push(p);
  }
  return a;
}
function j(e, n, i) {
  const a = C(e), r = a.findIndex((o) => o.some((p) => p.id === n)), t = r + i;
  return r < 0 || t < 0 || t >= a.length ? e : ([a[r], a[t]] = [a[t], a[r]], a.flat());
}
function Y(e, n) {
  const i = C(e).find((a) => a.some((r) => r.id === n));
  return i ? i.map((a) => a.id) : [];
}
function ue({ deck: e, onChange: n, render: i, aside: a, posNote: r, actionsLabel: t, spread: o, className: p }) {
  var H, W;
  const [_, f] = A(((H = e[1]) == null ? void 0 : H.id) ?? ((W = e[0]) == null ? void 0 : W.id) ?? ""), [u, h] = A(!1), [N, c] = A(null), k = q(null), v = K(void 0, "deck"), g = e.find((m) => m.id === _) ?? e[0];
  if (!g) return /* @__PURE__ */ s("p", { className: "sd-xdeck__empty", children: "No slides in this deck." });
  const x = C(e), b = x.findIndex((m) => m.some((y) => y.id === g.id)), F = x[b].length > 1, $ = e.findIndex((m) => m.id === g.id), L = (m) => {
    var T;
    const y = e.filter((S) => !m.includes(S.id));
    c({ deck: e, said: m.length > 1 ? "Removed both paired slides." : `Removed “${g.name}”.` }), h(!1), n(y), f(((T = y[0]) == null ? void 0 : T.id) ?? "");
  }, P = /* @__PURE__ */ s("div", { ref: k, className: "sd-xdeck__strip", role: "listbox", "aria-label": "Slides in this deck", "aria-orientation": "horizontal", onKeyDown: (m) => {
    var S, D;
    const y = { ArrowRight: $ + 1, ArrowDown: $ + 1, ArrowLeft: $ - 1, ArrowUp: $ - 1, Home: 0, End: e.length - 1 }[m.key];
    if (y === void 0) return;
    m.preventDefault();
    const T = Math.max(0, Math.min(e.length - 1, y));
    f(e[T].id), (D = (S = k.current) == null ? void 0 : S.querySelectorAll('[role="option"]')[T]) == null || D.focus();
  }, children: e.map((m, y) => {
    const T = x.some((S) => S.length > 1 && S.some((D) => D.id === m.id));
    return /* @__PURE__ */ l(
      "button",
      {
        type: "button",
        role: "option",
        "aria-selected": m.id === g.id,
        tabIndex: m.id === g.id ? 0 : -1,
        className: d("sd-xdeck__thumb", T && "is-linked"),
        onClick: () => f(m.id),
        children: [
          m.thumb && /* @__PURE__ */ s("span", { className: "sd-xdeck__pic", "aria-hidden": "true", children: m.thumb }),
          /* @__PURE__ */ l("span", { className: "sd-xdeck__nm", children: [
            y + 1,
            " · ",
            m.name,
            T && /* @__PURE__ */ l(M, { children: [
              " ",
              /* @__PURE__ */ s(X, { name: "link", size: 16, label: "Travels with its pair" })
            ] })
          ] })
        ]
      },
      m.id
    );
  }) });
  return /* @__PURE__ */ l("div", { className: d("sd-xdeck", o && "sd-xdeck--spread", p), children: [
    !o && P,
    /* @__PURE__ */ l("p", { className: "sd-xdeck__pos", id: `${v}-pos`, children: [
      "Slide ",
      $ + 1,
      " · ",
      g.name,
      r ? ` · ${r}` : ""
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-xdeck__stage", tabIndex: 0, role: "region", "aria-label": `Slide ${$ + 1}, scrolls sideways on small screens`, children: i(g.id) }),
    o && P,
    o && /* @__PURE__ */ l("h3", { className: "sd-xdeck__h", children: [
      "Speaker notes · slide ",
      $ + 1
    ] }),
    o && /* @__PURE__ */ s("p", { className: "sd-xdeck__notes", children: g.notes }),
    /* @__PURE__ */ l("div", { className: "sd-xdeck__side", children: [
      !o && /* @__PURE__ */ l("h3", { className: "sd-xdeck__h", children: [
        "Speaker notes · slide ",
        $ + 1
      ] }),
      !o && /* @__PURE__ */ s("p", { className: "sd-xdeck__notes", children: g.notes }),
      t && /* @__PURE__ */ s("p", { className: "sd-xdeck__lab", "aria-hidden": "true", children: t }),
      /* @__PURE__ */ l("div", { className: "sd-xdeck__acts", role: "group", "aria-label": "Slide actions", children: [
        /* @__PURE__ */ s("button", { type: "button", className: "sd-btn sd-btn--secondary", disabled: b <= 0, onClick: () => n(j(e, g.id, -1)), children: "Move earlier" }),
        /* @__PURE__ */ s("button", { type: "button", className: "sd-btn sd-btn--secondary", disabled: b >= x.length - 1, onClick: () => n(j(e, g.id, 1)), children: "Move later" }),
        /* @__PURE__ */ s("button", { type: "button", className: "sd-btn sd-btn--destructive", disabled: e.length <= 1, onClick: () => F ? h(!0) : L([g.id]), children: "Remove from deck" })
      ] }),
      F && /* @__PURE__ */ s("p", { className: "sd-xdeck__pair", children: "This slide is one of a pair: moving it moves both." }),
      N && /* @__PURE__ */ l("p", { className: "sd-xdeck__undo", role: "status", children: [
        N.said,
        " ",
        /* @__PURE__ */ s("button", { type: "button", className: "sd-btn sd-btn--quiet", onClick: () => {
          n(N.deck), c(null);
        }, children: "Undo" })
      ] }),
      a == null ? void 0 : a(g.id, e)
    ] }),
    /* @__PURE__ */ s(G, { contained: !0, open: u, title: "These two slides travel together", keepLabel: "Keep both", confirmLabel: "Remove both", onKeep: () => h(!1), onConfirm: () => L(Y(e, g.id)), children: /* @__PURE__ */ s("p", { children: "The 97.4% slide never goes out without “What it does not show”. Remove both, or keep both." }) })
  ] });
}
function J(e) {
  return `Figures: ${e.categories.map((i, a) => `${i}: ${e.values[a] === null ? "not measured" : `${e.values[a]}${e.unit === "%" ? "%" : ` ${e.unit}`}`}`).join("; ")}. ${w[e.status]}. Source: ${e.source}.`;
}
function me(e, n, i) {
  const a = e.map((r) => {
    const t = n[r.id];
    if (!t) throw new Error(`deckExport: no content for slide "${r.id}".`);
    for (const p of t.text) if (p.pt < O) throw new Error(`deckExport: "${p.text}" is ${p.pt} pt; slides use ${O} pt or more.`);
    const o = t.charts.map(J).join(" ");
    return { id: r.id, ...t, notes: [r.notes, o].filter(Boolean).join(`

`), pairWith: r.pairOf };
  });
  return a.forEach((r, t) => {
    var o;
    if (r.pairWith && ((o = a[t - 1]) == null ? void 0 : o.id) !== r.pairWith) throw new Error(`deckExport: "${r.id}" must follow "${r.pairWith}"; the pair travels together.`);
  }), { widthInches: R.width, heightInches: R.height, slides: a, snapshotDate: i };
}
const ge = [
  { part: "Finding title", style: "Title", why: "One Title per document. It also becomes the PDF document title, so a reader sees the finding, not a file name." },
  { part: "Section heading", style: "Heading 1", why: "Section headings become Heading 1, which builds the outline in Word and the bookmarks in the PDF." },
  { part: "Body text", style: "Normal", why: "Body is Normal in a serif with a Georgia fallback, 11 pt, so it prints the same on any office machine." },
  { part: "Figure", style: "Figure + alt", why: "Figures go in as vector pictures with their alt text set, kept in line with the paragraph that mentions them." },
  { part: "Figure caption", style: "Caption", why: "Captions use the Caption style, so Word can number them and build a list of figures." },
  { part: "Status tag", style: "Tag (char)", why: "Tags print as words in an outline. In greyscale or on a screen reader the word still carries the meaning." },
  { part: "Table header", style: "Header row", why: 'The header row is marked "repeat as header row", so it prints again at the top of page 2. In the PDF the repeat is page furniture, read once.' },
  { part: "Provenance line", style: "Footer", why: "The provenance line runs in the footer of every page, with the page count. It is written once more as real text in the Sources section." }
];
function Q(e, n) {
  const i = e.trim().length >= 12;
  return [
    { label: "Tagged, headings nested, bookmarks", done: !0, by: "export" },
    { label: "Title from the finding", done: !0, by: "export" },
    { label: "Language: English (India)", done: !0, by: "export" },
    { label: "Figure alt text present", done: i, by: "export" },
    { label: "Table headers marked", done: !0, by: "export" },
    { label: "Tags printed as words", done: !0, by: "export" },
    { label: "Fonts embedded", done: !0, by: "export" },
    { label: "Text contrast 4.5:1 or more", done: !0, by: "export" },
    { label: "Reading order matches the page", done: n[0], by: "hand" },
    { label: "Alt text says what the figure shows", done: n[1], by: "hand" },
    { label: "Link words make sense on their own", done: n[2], by: "hand" }
  ];
}
function I(e) {
  return e > 0 ? `Exported with ${e} ${e === 1 ? "check" : "checks"} not done` : null;
}
function V(e, n = "PDF") {
  return e > 0 ? `Export ${n} anyway` : `Export ${n}`;
}
function _e({ area: e, title: n, status: i, sections: a, figure: r, rows: t, limits: o, provenance: p, openChecks: _ = 0, className: f }) {
  const u = I(_);
  return /* @__PURE__ */ l("article", { className: d("sd-exportdoc", f), lang: "en-IN", children: [
    /* @__PURE__ */ l("p", { className: "sd-exportdoc__run", "aria-hidden": "true", children: [
      "Signal Desk · ",
      e
    ] }),
    /* @__PURE__ */ l("h1", { className: "sd-exportdoc__title", children: [
      n,
      " ",
      /* @__PURE__ */ l("span", { className: d("sd-exportdoc__tag", `sd-exportdoc__tag--${i}`), children: [
        "[",
        w[i],
        "]"
      ] })
    ] }),
    u && /* @__PURE__ */ s("p", { className: "sd-exportdoc__anyway", children: u }),
    a.map((h) => /* @__PURE__ */ l("section", { children: [
      /* @__PURE__ */ s("h2", { className: "sd-exportdoc__h", children: h.heading }),
      h.body
    ] }, h.heading)),
    r && /* @__PURE__ */ l("figure", { className: "sd-exportdoc__fig", children: [
      /* @__PURE__ */ s("div", { role: "img", "aria-label": r.alt || "Alt text missing", children: r.picture }),
      /* @__PURE__ */ s("figcaption", { children: r.caption })
    ] }),
    t && /* @__PURE__ */ l(M, { children: [
      /* @__PURE__ */ s("h2", { className: "sd-exportdoc__h", children: "Figures in this document" }),
      /* @__PURE__ */ l("table", { className: "sd-exportdoc__table", children: [
        /* @__PURE__ */ s("thead", { children: /* @__PURE__ */ l("tr", { children: [
          /* @__PURE__ */ s("th", { scope: "col", children: "Figure" }),
          /* @__PURE__ */ s("th", { scope: "col", children: "What" }),
          /* @__PURE__ */ s("th", { scope: "col", children: "Tag" })
        ] }) }),
        /* @__PURE__ */ s("tbody", { children: t.map((h) => /* @__PURE__ */ l("tr", { children: [
          /* @__PURE__ */ s("td", { children: h.figure }),
          /* @__PURE__ */ s("td", { children: h.what }),
          /* @__PURE__ */ s("td", { children: /* @__PURE__ */ l("span", { className: d("sd-exportdoc__tag", `sd-exportdoc__tag--${h.tag}`), children: [
            "[",
            w[h.tag],
            "]"
          ] }) })
        ] }, h.figure + h.what)) })
      ] })
    ] }),
    /* @__PURE__ */ s("h2", { className: "sd-exportdoc__h", children: "What it does not show" }),
    /* @__PURE__ */ s("ul", { className: "sd-exportdoc__limits", children: o.map((h) => /* @__PURE__ */ s("li", { children: h }, h)) }),
    /* @__PURE__ */ s("h2", { className: "sd-exportdoc__h", children: "Sources" }),
    /* @__PURE__ */ s("p", { children: p }),
    /* @__PURE__ */ s("footer", { className: "sd-exportdoc__furniture sd-print__furniture", "aria-hidden": "true", children: p })
  ] });
}
function xe(e) {
  const n = [{ style: "Title", text: e.title }, { style: "Tag (char)", text: w[e.status], status: e.status }];
  for (const i of e.sections) n.push({ style: "Heading 1", text: i.heading }, { style: "Normal", text: i.text });
  return e.figure && n.push({ style: "Figure + alt", id: e.figure.id, alt: e.figure.alt }, { style: "Caption", text: e.figure.caption }), e.rows && n.push({ style: "Heading 1", text: "Figures in this document" }, { style: "Table", headerRow: ["Figure", "What", "Tag"], repeatHeader: !0, rows: e.rows.map((i) => [i.figure, i.what, w[i.tag]]) }), n.push({ style: "Heading 1", text: "What it does not show" }, ...e.limits.map((i) => ({ style: "Normal", text: i }))), n.push({ style: "Heading 1", text: "Sources" }, { style: "Normal", text: e.provenance }), { title: e.title, lang: "en-IN", paper: e.paper ?? "A4", blocks: n, furniture: { footer: e.provenance, header: `Signal Desk · ${e.area}` }, exportedAnyway: I(e.openChecks ?? 0) };
}
function fe({ alt: e, onAltChange: n, hand: i, onHandChange: a, onExport: r, altInto: t, className: o }) {
  const p = K(void 0, "xchk"), _ = Q(e, i), f = _.filter((c) => !c.done).length, u = _.filter((c) => c.by === "export"), h = e.trim().length >= 12, N = /* @__PURE__ */ l("div", { className: "sd-field", children: [
    /* @__PURE__ */ s("label", { className: "sd-field__label", htmlFor: `${p}-alt`, children: "Alt text · Figure 1 · says what it shows" }),
    /* @__PURE__ */ s("textarea", { id: `${p}-alt`, className: d("sd-input sd-textarea", t !== void 0 && "sd-xchk__alt"), rows: 3, value: e, "aria-invalid": !h, "aria-describedby": `${p}-alth`, onChange: (c) => n(c.target.value) }),
    /* @__PURE__ */ s("p", { className: h ? "sd-field__hint" : "sd-field__error", id: `${p}-alth`, children: h ? 'Say the finding the picture shows, not "chart of…".' : "Alt text is missing. Write what the figure shows, in one sentence." })
  ] });
  return /* @__PURE__ */ l("div", { className: d("sd-xchk", o), children: [
    t === void 0 ? N : t && z(N, t),
    /* @__PURE__ */ l("h3", { className: "sd-xchk__h", children: [
      "Accessible PDF checklist · ",
      u.filter((c) => c.done).length,
      " of ",
      u.length,
      " done by the export · ",
      i.filter((c) => !c).length,
      " to check by hand"
    ] }),
    /* @__PURE__ */ s("ul", { className: "sd-xchk__list", children: u.map((c) => /* @__PURE__ */ l("li", { className: c.done ? "is-done" : "is-open", children: [
      c.done ? "✓" : "✗",
      " ",
      c.label,
      c.done ? "" : " · missing"
    ] }, c.label)) }),
    /* @__PURE__ */ l("fieldset", { className: "sd-xchk__hand", children: [
      /* @__PURE__ */ s("legend", { children: "By hand" }),
      _.filter((c) => c.by === "hand").map((c, k) => /* @__PURE__ */ l("label", { className: "sd-check", children: [
        /* @__PURE__ */ s("input", { className: "sd-check__box", type: "checkbox", checked: c.done, onChange: () => {
          const v = [...i];
          v[k] = !v[k], a(v);
        } }),
        " ",
        c.label
      ] }, c.label))
    ] }),
    /* @__PURE__ */ l("div", { className: "sd-xchk__acts", children: [
      /* @__PURE__ */ s("button", { type: "button", className: "sd-btn sd-btn--primary", onClick: () => r("pdf", f), children: V(f) }),
      /* @__PURE__ */ s("button", { type: "button", className: "sd-btn sd-btn--secondary", onClick: () => r("docx", f), children: "Export Word" })
    ] })
  ] });
}
function Z(e) {
  const n = (a) => a.length > 44 ? `${a.slice(0, 43)}…` : a, i = [`Document  title="${n(e.title)}"  lang=${e.lang}`];
  for (const a of e.blocks)
    a.style === "Title" ? i.push(`  H1  (Title)  ${a.text}`) : a.style === "Tag (char)" ? i.push(`  Span  [${a.text}]`) : a.style === "Heading 1" ? i.push(`  H2  (Heading 1)  ${a.text}`) : a.style === "Normal" ? i.push(`  P   ${n(a.text)}`) : a.style === "Caption" ? i.push(`    Caption  ${a.text}`) : a.style === "Figure + alt" ? i.push(`  Figure  alt="${a.alt.trim().length >= 12 ? a.alt : "(missing)"}"`) : a.style === "Table" && (i.push("  Table", `    TR  ${a.headerRow.map((r) => `TH ${r}`).join(" · ")}`), a.rows[0] && i.push(`    TR  ${a.rows[0].map((r) => `TD ${r}`).join(" · ")}`), a.rows.length > 1 && i.push(`    …  ${a.rows.length} rows, each read once`));
  return i.push("Artifact  running header, footer, repeated header row"), i;
}
function be({ doc: e, className: n }) {
  return /* @__PURE__ */ l("figure", { className: d("sd-tagtree", n), children: [
    /* @__PURE__ */ s("figcaption", { children: "What a screen reader gets · tag tree" }),
    /* @__PURE__ */ s("pre", { tabIndex: 0, "aria-label": "Tag tree, one tag a line", children: Z(e).join(`
`) })
  ] });
}
const B = {
  A4: { words: "A4 · 210 × 297 mm", rowsOnFirst: 2, note: "A4 is the default for India; Letter is offered. The table breaks after 2 rows here." },
  Letter: { words: "Letter · 8.5 × 11 in", rowsOnFirst: 1, note: "Letter is shorter, so the table breaks after 1 row and its header repeats on page 2." }
};
function Ne({ area: e, title: n, status: i, rows: a, provenance: r, paper: t, openChecks: o = 0, highlight: p, figureCaption: _, className: f }) {
  const u = (x) => p === x ? "is-hl" : void 0, h = B[t].rowsOnFirst, N = I(o), c = /* @__PURE__ */ s("thead", { children: /* @__PURE__ */ l("tr", { children: [
    /* @__PURE__ */ s("th", { scope: "col", children: "Figure" }),
    /* @__PURE__ */ s("th", { scope: "col", children: "What" }),
    /* @__PURE__ */ s("th", { scope: "col", children: "Tag" })
  ] }) }), k = (x) => /* @__PURE__ */ s("tbody", { children: x.map((b) => /* @__PURE__ */ l("tr", { children: [
    /* @__PURE__ */ s("td", { children: b.figure }),
    /* @__PURE__ */ s("td", { children: b.what }),
    /* @__PURE__ */ s("td", { children: /* @__PURE__ */ s("span", { className: d("sd-xpage__tag", u("tag")), children: w[b.tag] }) })
  ] }, b.figure + b.what)) }), v = (x) => /* @__PURE__ */ s("span", { className: d("sd-xpage__lines", u("body")), "aria-hidden": "true", children: Array.from({ length: x }, (b, F) => /* @__PURE__ */ s("span", {}, F)) }), g = (x) => /* @__PURE__ */ l("p", { className: d("sd-xpage__foot", u("foot")), children: [
    r,
    " · p. ",
    x,
    " of 2"
  ] });
  return /* @__PURE__ */ l("div", { className: d("sd-xpages", f), role: "group", "aria-label": `${B[t].words} · 2 pages`, children: [
    /* @__PURE__ */ l("section", { className: d("sd-xpage", `sd-xpage--${t.toLowerCase()}`), "aria-label": "Page 1", children: [
      /* @__PURE__ */ l("p", { className: "sd-xpage__run", children: [
        "Signal Desk · ",
        e
      ] }),
      /* @__PURE__ */ s("p", { className: d("sd-xpage__title", u("title")), children: n }),
      /* @__PURE__ */ s("p", { className: d("sd-xpage__tag", u("tag")), children: w[i] }),
      /* @__PURE__ */ s("p", { className: d("sd-xpage__h", u("h1")), children: "What was measured" }),
      v(_ ? 2 : t === "A4" ? 4 : 3),
      _ && /* @__PURE__ */ l("div", { className: d("sd-xpage__fig", u("fig")), children: [
        /* @__PURE__ */ s("span", { className: "sd-xpage__bar", "aria-hidden": "true", children: /* @__PURE__ */ s("span", {}) }),
        /* @__PURE__ */ s("p", { className: d("sd-xpage__cap", u("cap")), children: _ })
      ] }),
      /* @__PURE__ */ s("p", { className: d("sd-xpage__h", u("h1")), children: "Figures in this document" }),
      /* @__PURE__ */ l("table", { className: d("sd-xpage__table", u("th")), children: [
        c,
        k(a.slice(0, h))
      ] }),
      g(1)
    ] }),
    /* @__PURE__ */ l("section", { className: d("sd-xpage", `sd-xpage--${t.toLowerCase()}`), "aria-label": "Page 2", children: [
      /* @__PURE__ */ l("p", { className: "sd-xpage__run", children: [
        "Signal Desk · ",
        e
      ] }),
      /* @__PURE__ */ l("table", { className: d("sd-xpage__table", u("th")), children: [
        c,
        k(a.slice(h))
      ] }),
      /* @__PURE__ */ s("p", { className: "sd-xpage__furn", children: "Header repeated · page furniture" }),
      /* @__PURE__ */ s("p", { className: d("sd-xpage__h", u("h1")), children: "What it does not show" }),
      v(2),
      N && /* @__PURE__ */ s("p", { className: "sd-xpage__anyway", children: N }),
      g(2)
    ] })
  ] });
}
export {
  ce as C,
  B as D,
  fe as E,
  _e as P,
  R as S,
  oe as T,
  ge as a,
  Ne as b,
  be as c,
  he as d,
  O as e,
  de as f,
  E as g,
  ue as h,
  pe as i,
  J as j,
  me as k,
  C as l,
  Z as m,
  xe as n,
  V as o,
  Q as p,
  I as q,
  j as r,
  Y as s
};
//# sourceMappingURL=Exports-B4RUK0am.js.map
