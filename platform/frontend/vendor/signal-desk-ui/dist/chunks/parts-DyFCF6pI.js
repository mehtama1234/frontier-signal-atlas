import { jsx as e, jsxs as d, Fragment as I } from "react/jsx-runtime";
import { lazy as G, useState as j, useRef as D, Suspense as V } from "react";
import { S as k } from "./Status-CWRjdk7G.js";
import { A as R, I as B } from "./IconButton-D1ZMSfvC.js";
import { I as O } from "./icons-CT_oB0DN.js";
import { S as J } from "./ScrollFrame-CCLk9mps.js";
import { c as N, u as Q } from "./utils-DHSPp2Zo.js";
import { w as X, S as F } from "./words-TLrjDgDv.js";
import { u as Y } from "./hooks-PCHJpgDi.js";
import { r as U, u as Z, j as K, a as ee, C as q, t as H, S as P } from "./core-BxmGU17i.js";
/* empty css                  */
import { L as E } from "./layout-words-CWQNl6Mu.js";
function se({ shape: s, x: a, y: l, r: t = 4.5, className: r }) {
  const c = N("sd-mark", s === "ring" && "sd-mark--ring", r);
  return s === "square" ? /* @__PURE__ */ e("rect", { className: c, x: a - t, y: l - t, width: t * 2, height: t * 2 }) : s === "triangle" ? /* @__PURE__ */ e("path", { className: c, d: `M${a} ${l - t * 1.15}L${a + t * 1.1} ${l + t * 0.85}L${a - t * 1.1} ${l + t * 0.85}Z` }) : s === "diamond" ? /* @__PURE__ */ e("path", { className: c, d: `M${a} ${l - t * 1.3}L${a + t * 1.1} ${l}L${a} ${l + t * 1.3}L${a - t * 1.1} ${l}Z` }) : /* @__PURE__ */ e("circle", { className: c, cx: a, cy: l, r: s === "ring" ? t - 0.75 : t });
}
function ae(s) {
  return s === "other" ? "sd-cother" : `sd-c${s}`;
}
function te(s) {
  return s === "other" ? "square" : q[s - 1].shape;
}
function le(s) {
  return s === "other" ? "solid" : q[s - 1].dash;
}
function $e({ id: s }) {
  return /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("pattern", { id: `${s}-hatch`, patternUnits: "userSpaceOnUse", width: "6", height: "6", patternTransform: "rotate(45)", children: /* @__PURE__ */ e("line", { className: "sd-hatch", x1: "0", y1: "0", x2: "0", y2: "6" }) }) });
}
function ye({ id: s, x: a, y: l, width: t, height: r, className: c }) {
  return /* @__PURE__ */ d("g", { className: N("sd-hatchrect", c), children: [
    /* @__PURE__ */ e("rect", { className: "sd-hatchrect__bg", x: a, y: l, width: Math.max(0, t), height: Math.max(0, r) }),
    /* @__PURE__ */ e("rect", { className: "sd-hatchrect__fg", x: a, y: l, width: Math.max(0, t), height: Math.max(0, r), fill: `url(#${s}-hatch)` })
  ] });
}
function Me({ chart: s, orient: a, scale: l, ticks: t, format: r, kind: c = "line", skipZero: n, at: i, grid: o = 0, title: m, short: u, currency: f }) {
  const g = u ? X(t, u, f) : null, v = g && (g.word || f) ? g.label : r, p = g ? g.title(m) : m, [M, A] = l.domain, [$, h] = l.range, x = M > 0 || A < 0;
  c === "bar" && M !== 0 && U(s, `bars start at zero; this scale starts at ${M}. Bar length is the number, so the base cannot be cut.`), x && n !== !1 && !n && U(s, `the scale starts at ${M}, not zero. Say so: pass skipZero, for example "Starts at ${v(M)}".`);
  const w = Math.min(M, A), L = Math.max(M, A);
  t.some((_) => _ < w - 1e-9 || _ > L + 1e-9) && U(s, "every tick must lie on the scale.");
  const b = x;
  return a === "bottom" ? /* @__PURE__ */ d("g", { className: "sd-axis sd-axis--bottom", "aria-hidden": "true", children: [
    o > 0 && t.map((_) => /* @__PURE__ */ e("line", { className: "sd-axis__grid", x1: l(_), x2: l(_), y1: i - o, y2: i }, `g${_}`)),
    /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: b ? $ + 16 : $, x2: h, y1: i, y2: i }),
    b && /* @__PURE__ */ e("path", { className: "sd-axis__zig", d: `M${$} ${i}h4l2 -5l4 10l2 -5h4` }),
    t.map((_, C) => {
      const S = l(_), T = C === 0 && Math.abs(S - $) < 1 ? "start" : C === t.length - 1 && Math.abs(S - h) < 1 ? "end" : "middle";
      return /* @__PURE__ */ d("g", { children: [
        /* @__PURE__ */ e("line", { className: "sd-axis__tick", x1: S, x2: S, y1: i, y2: i + 6 }),
        /* @__PURE__ */ e("text", { className: "sd-axis__label", x: S, y: i + 21, textAnchor: T, children: v(_) })
      ] }, _);
    }),
    b && n && /* @__PURE__ */ e("text", { className: "sd-axis__skip", x: $, y: i + 39, children: n }),
    p && /* @__PURE__ */ e("text", { className: "sd-axis__title", x: h, y: i + (b && n ? 57 : 39), textAnchor: "end", children: p })
  ] }) : /* @__PURE__ */ d("g", { className: "sd-axis sd-axis--left", "aria-hidden": "true", children: [
    o > 0 && t.map((_) => /* @__PURE__ */ e("line", { className: "sd-axis__grid", x1: i, x2: i + o, y1: l(_), y2: l(_) }, `g${_}`)),
    /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: i, x2: i, y1: b ? $ - 16 : $, y2: h }),
    b && /* @__PURE__ */ e("path", { className: "sd-axis__zig", d: `M${i} ${$}v-4l-5 -2l10 -4l-5 -2v-4` }),
    t.map((_) => /* @__PURE__ */ d("g", { children: [
      /* @__PURE__ */ e("line", { className: "sd-axis__tick", x1: i - 6, x2: i, y1: l(_), y2: l(_) }),
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: i - 9, y: l(_) + 4.5, textAnchor: "end", children: v(_) })
    ] }, _)),
    p && /* @__PURE__ */ e("text", { className: "sd-axis__title", x: i - 6, y: h - 12, children: p }),
    b && n && /* @__PURE__ */ e("text", { className: "sd-axis__skip", x: Math.max(0, i - 30), y: $ + 40, children: n })
  ] });
}
function Se({ x: s, y: a, markY: l, text: t, value: r, anchor: c = "start", className: n }) {
  const i = l !== void 0 && Math.abs(l - a) > 2, o = c === "start" ? s - 6 : s + 6;
  return /* @__PURE__ */ d("g", { className: N("sd-dlabel", n), children: [
    i && /* @__PURE__ */ e("path", { className: "sd-dlabel__leader", d: `M${o - (c === "start" ? 6 : -6)} ${l}L${o} ${a - 4}` }),
    /* @__PURE__ */ d("text", { x: s, y: a, textAnchor: c, children: [
      /* @__PURE__ */ e("tspan", { className: "sd-dlabel__name", children: t }),
      r && /* @__PURE__ */ e("tspan", { className: "sd-dlabel__value", dx: "6", children: r })
    ] })
  ] });
}
function ie({ item: s }) {
  if (s.status) {
    const t = P[s.status];
    return /* @__PURE__ */ e("svg", { className: "sd-lswatch", width: "28", height: "16", "aria-hidden": "true", focusable: "false", children: s.kind === "line" ? /* @__PURE__ */ e("line", { className: N("sd-sline", `sd-ln-${s.status}`), x1: "1", x2: "27", y1: "8", y2: "8" }) : /* @__PURE__ */ e("rect", { className: N("sd-sfill", `sd-st-${s.status}`), x: "1", y: "2", width: "26", height: "12", rx: "2", "data-line": t }) });
  }
  const a = s.slot ?? 1, l = ae(a);
  return a === "other" ? /* @__PURE__ */ e("svg", { className: "sd-lswatch", width: "28", height: "16", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-other-swatch", x: "1", y: "2", width: "26", height: "12", rx: "2" }) }) : /* @__PURE__ */ e("svg", { className: N("sd-lswatch", l), width: "28", height: "16", "aria-hidden": "true", focusable: "false", children: s.kind === "fill" ? /* @__PURE__ */ e("rect", { className: N("sd-sfill sd-sfill--cat", s.edge && `sd-sedge sd-ln-${s.edge}`), x: "1", y: "2", width: "26", height: "12", rx: "2", "data-line": s.edge ? P[s.edge] : void 0 }) : /* @__PURE__ */ d(I, { children: [
    s.kind !== "dot" && /* @__PURE__ */ e("line", { className: N("sd-sline", `sd-d-${le(a)}`, a === 4 && "has-casing"), x1: "1", x2: "27", y1: "8", y2: "8" }),
    /* @__PURE__ */ e(se, { shape: te(a), x: 14, y: 8, r: 4 })
  ] }) });
}
function ke({ items: s, label: a = "Key", onPick: l, picked: t = null, dimOthers: r = !0, onPoint: c, className: n }) {
  return /* @__PURE__ */ d("div", { className: N("sd-ckey", n), children: [
    /* @__PURE__ */ e("span", { className: "sd-ckey__label", children: a }),
    /* @__PURE__ */ e("ul", { className: "sd-ckey__list", children: s.map((i, o) => {
      const m = i.status && !i.kind ? /* @__PURE__ */ e(k, { kind: i.status, children: i.label }) : /* @__PURE__ */ d(I, { children: [
        /* @__PURE__ */ e(ie, { item: i }),
        /* @__PURE__ */ d("span", { children: [
          i.label,
          i.status && i.label !== F[i.status] ? ` · ${F[i.status]}` : ""
        ] }),
        i.note && /* @__PURE__ */ e("span", { className: "sd-ckey__note", children: i.note })
      ] });
      return /* @__PURE__ */ e("li", { className: N("sd-ckey__item", r && t !== null && t !== o && "is-dim"), children: l ? /* @__PURE__ */ e(
        "button",
        {
          type: "button",
          className: "sd-ckey__btn",
          "aria-pressed": t === o,
          onClick: () => l(t === o ? null : o),
          onPointerEnter: c ? (u) => {
            u.pointerType === "mouse" && c(o);
          } : void 0,
          onPointerLeave: c ? () => c(null) : void 0,
          onFocus: c ? () => c(o) : void 0,
          onBlur: c ? () => c(null) : void 0,
          children: m
        }
      ) : m }, o);
    }) })
  ] });
}
function Le(s) {
  if (s.mode === "tooltip") return /* @__PURE__ */ e(re, { ...s });
  const { data: a, id: l, pinned: t, onClose: r, hint: c = "Pick a mark to read it here.", hidden: n, live: i = !0 } = s;
  return /* @__PURE__ */ e("div", { className: N("sd-readout", n && "sd-vh", !a && "is-empty"), id: l, role: i ? "status" : void 0, "aria-live": i ? "polite" : void 0, children: a ? /* @__PURE__ */ d(I, { children: [
    /* @__PURE__ */ d("div", { className: "sd-readout__main", children: [
      /* @__PURE__ */ e("p", { className: "sd-readout__value", children: a.value }),
      /* @__PURE__ */ e("p", { className: "sd-readout__label", children: a.label }),
      a.status && /* @__PURE__ */ e(k, { kind: a.status, children: a.statusText }),
      a.source && /* @__PURE__ */ d("p", { className: "sd-readout__source", children: [
        "Source: ",
        a.source
      ] }),
      a.extra && /* @__PURE__ */ e("div", { className: "sd-readout__extra", children: a.extra })
    ] }),
    t && r && !n && /* @__PURE__ */ e(B, { label: "Unpin this readout", icon: /* @__PURE__ */ e(O, { name: "close" }), variant: "plain", onClick: r })
  ] }) : /* @__PURE__ */ e("p", { className: "sd-readout__hint", children: c }) });
}
function re({ data: s, at: a, bounds: l }) {
  if (!s || !a || !l) return null;
  const t = s.status ? s.statusText ?? F[s.status] : "", r = [
    { t: s.value, cls: "sd-tip__value", size: 15 },
    { t: s.label, cls: "sd-tip__label", size: 13 }
  ];
  s.source && typeof s.source == "string" && r.push({ t: `Source: ${s.source}`, cls: "sd-tip__source", size: 13 });
  const c = t ? H(t.toUpperCase(), 13) + 16 : 0, n = Math.min(Math.max(...r.map((p) => H(p.t, p.size)), c) + 20, Math.max(120, l.width - 8)), i = 14 + r.length * 19 + (t ? 26 : 0), o = 8;
  let m = a.x - n / 2, u = a.y - o - 7 - i, f = "above";
  u < 0 ? (f = a.x + o + 7 + n <= l.width ? "right" : "left", m = f === "right" ? a.x + o + 7 : a.x - o - 7 - n, u = Math.max(0, Math.min(l.height - i, a.y - i / 2))) : m = Math.max(0, Math.min(l.width - n, m));
  const g = f === "above" ? `M${a.x - 7} ${u + i}L${a.x} ${u + i + 7}L${a.x + 7} ${u + i}Z` : f === "right" ? `M${m} ${a.y - 7}L${m - 7} ${a.y}L${m} ${a.y + 7}Z` : `M${m + n} ${a.y - 7}L${m + n + 7} ${a.y}L${m + n} ${a.y + 7}Z`;
  let v = u + 8;
  return /* @__PURE__ */ d("g", { className: "sd-tip", "aria-hidden": "true", "data-side": f, children: [
    /* @__PURE__ */ e("rect", { className: "sd-tip__box", x: m, y: u, width: n, height: i, rx: "4" }),
    /* @__PURE__ */ e("path", { className: "sd-tip__box sd-tip__pointer", d: g }),
    r.slice(0, 2).map((p) => (v += 19, /* @__PURE__ */ e("text", { className: p.cls, x: m + 10, y: v - 4, children: p.t }, p.cls))),
    t && /* @__PURE__ */ d("g", { children: [
      /* @__PURE__ */ e("rect", { className: N("sd-tip__tag", `sd-tip__tag--${s.status}`), x: m + 10, y: v + 4, width: c, height: 20, rx: "10" }),
      /* @__PURE__ */ e("text", { className: "sd-tip__tagtext", x: m + 18, y: v + 18.5, children: t.toUpperCase() })
    ] }),
    r.slice(2).map((p) => /* @__PURE__ */ e("text", { className: p.cls, x: m + 10, y: v + (t ? 26 : 0) + 15, children: p.t }, p.cls))
  ] });
}
function Ce({ onPrev: s, onNext: a, onClear: l, what: t = "item", canClear: r, labels: c }) {
  return /* @__PURE__ */ d("div", { className: "sd-pickctl", children: [
    /* @__PURE__ */ e(B, { label: (c == null ? void 0 : c[0]) ?? `Previous ${t}`, icon: /* @__PURE__ */ e(O, { name: "chevronLeft" }), onClick: s }),
    /* @__PURE__ */ e(B, { label: (c == null ? void 0 : c[1]) ?? `Next ${t}`, icon: /* @__PURE__ */ e(O, { name: "chevronRight" }), onClick: a }),
    l && /* @__PURE__ */ e("button", { type: "button", className: "sd-pickctl__clear", onClick: l, disabled: !r, children: "Clear" })
  ] });
}
function Te({ label: s, value: a, options: l, onChange: t }) {
  return /* @__PURE__ */ d("div", { className: "sd-seg", role: "group", "aria-label": s, children: [
    /* @__PURE__ */ e("span", { className: "sd-seg__label", "aria-hidden": "true", children: s }),
    /* @__PURE__ */ e("div", { className: "sd-seg__row", children: l.map((r) => /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", "aria-pressed": a === r.value, onClick: () => t(r.value), children: r.label }, r.value)) })
  ] });
}
function Ae({ caption: s, columns: a, rows: l }) {
  return /* @__PURE__ */ e("div", { className: "sd-ttwrap", children: /* @__PURE__ */ d("table", { className: "sd-ttable", children: [
    s && /* @__PURE__ */ e("caption", { children: s }),
    /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ e("tr", { children: a.map((t, r) => t === "" ? /* @__PURE__ */ e("td", {}, `blank${r}`) : /* @__PURE__ */ e("th", { scope: "col", children: t }, t)) }) }),
    /* @__PURE__ */ e("tbody", { children: l.map((t, r) => /* @__PURE__ */ e("tr", { children: t.map((c, n) => n === 0 ? /* @__PURE__ */ e("th", { scope: "row", children: c }, n) : /* @__PURE__ */ e("td", { children: c }, n)) }, r)) })
  ] }) });
}
const ce = (s) => {
  s == null || s.setAttribute("inert", "");
}, de = G(() => import("./ChartExport-DsGXKOzX.js"));
function we({ tid: s, title: a, subtitle: l, status: t, statuses: r, tags: c, example: n, controls: i, children: o, after: m, text: u, showText: f = !0, source: g, className: v, hideHead: p, exportable: M, csv: A, temporal: $ = !1, drawn: h, card: x }) {
  const w = Y(), L = w === "phone" && f === !0, [b, _] = j(!1), C = D(null), S = /* @__PURE__ */ d("div", { className: "sd-chart__body", children: [
    o,
    m
  ] }), T = M ? /* @__PURE__ */ e(V, { fallback: null, children: /* @__PURE__ */ e(de, { title: a, csv: A, source: g, plot: () => {
    var y;
    return ((y = C.current) == null ? void 0 : y.querySelector(".sd-chart__plot svg")) ?? null;
  }, drawn: !L || b }) }) : null, z = c ? /* @__PURE__ */ e("span", { className: "sd-chart__tags", children: c }) : (t || n || !!(r != null && r.length)) && /* @__PURE__ */ d("span", { className: "sd-chart__tags", children: [
    t && /* @__PURE__ */ e(k, { kind: t }),
    r == null ? void 0 : r.filter((y) => y !== t).map((y) => /* @__PURE__ */ e(k, { kind: y }, y)),
    n && t !== "illustrative" && /* @__PURE__ */ e(k, { kind: "illustrative" })
  ] });
  return h && !L ? /* @__PURE__ */ d("figure", { ref: C, className: N("sd-chart", "is-drawn", v), "aria-labelledby": s, children: [
    /* @__PURE__ */ d("figcaption", { className: "sd-chart__head sd-vh", children: [
      /* @__PURE__ */ e("span", { className: "sd-chart__title", id: s, children: a }),
      l && /* @__PURE__ */ e("span", { className: "sd-chart__sub", children: l })
    ] }),
    (i || h.barStart || z && !h.tagsInCard) && /* @__PURE__ */ d("div", { className: "sd-chart__bar", children: [
      h.barStart,
      i && /* @__PURE__ */ e("div", { className: "sd-chart__controls", children: i }),
      !h.tagsInCard && z
    ] }),
    $ && /* @__PURE__ */ e("p", { className: "sd-chart__ltr", children: W }),
    /* @__PURE__ */ d("div", { className: "sd-chart__dgrid", children: [
      /* @__PURE__ */ d("div", { className: "sd-chart__dmain", children: [
        h.above,
        /* @__PURE__ */ d("div", { className: "sd-chart__dcard", children: [
          /* @__PURE__ */ d("div", { className: "sd-chart__dhead", children: [
            /* @__PURE__ */ e("span", { className: "sd-chart__dlabel", children: h.label }),
            h.note && /* @__PURE__ */ e("span", { className: "sd-chart__dnote", children: h.note }),
            h.tagsInCard && z
          ] }),
          h.lead,
          o,
          m
        ] }),
        h.below
      ] }),
      (h.aside || h.side || h.sideEnd) && /* @__PURE__ */ d("div", { className: "sd-chart__dside", children: [
        h.side,
        h.aside && /* @__PURE__ */ d("div", { className: "sd-chart__dsidein", "aria-hidden": w === "phone" ? void 0 : !0, ref: w === "phone" ? void 0 : ce, children: [
          h.asideLabel && /* @__PURE__ */ e("span", { className: "sd-chart__dlabel", children: h.asideLabel }),
          h.aside
        ] }),
        h.sideEnd
      ] })
    ] }),
    /* @__PURE__ */ e(R, { show: f, children: u }),
    T,
    g && /* @__PURE__ */ d("p", { className: "sd-chart__source", children: [
      "Source: ",
      g
    ] })
  ] }) : /* @__PURE__ */ d("figure", { ref: C, className: N("sd-chart", L && "is-narrow", x && "is-card", (x == null ? void 0 : x.top) && "is-top", v), "aria-labelledby": s, children: [
    x && /* @__PURE__ */ e("p", { className: "sd-chart__eyebrow", children: x.eyebrow }),
    /* @__PURE__ */ d("figcaption", { className: N("sd-chart__head", p && "sd-vh"), children: [
      /* @__PURE__ */ e("span", { className: "sd-chart__title", id: s, children: a }),
      l && /* @__PURE__ */ e("span", { className: "sd-chart__sub", children: l }),
      c ? /* @__PURE__ */ e("span", { className: "sd-chart__tags", children: c }) : (t || n || !!(r != null && r.length)) && /* @__PURE__ */ d("span", { className: "sd-chart__tags", children: [
        t && /* @__PURE__ */ e(k, { kind: t }),
        r == null ? void 0 : r.filter((y) => y !== t).map((y) => /* @__PURE__ */ e(k, { kind: y }, y)),
        n && t !== "illustrative" && /* @__PURE__ */ e(k, { kind: "illustrative" })
      ] })
    ] }),
    i && /* @__PURE__ */ e("div", { className: "sd-chart__controls", children: i }),
    $ && /* @__PURE__ */ e("p", { className: "sd-chart__ltr", children: W }),
    L ? /* @__PURE__ */ d(I, { children: [
      /* @__PURE__ */ d("div", { className: "sd-chart__twin", children: [
        /* @__PURE__ */ e("p", { className: "sd-chart__twinh", children: E.textInPlace }),
        u
      ] }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-chart__show", "aria-expanded": b, onClick: () => _(!b), children: b ? E.hideChart : E.showChart }),
      b && /* @__PURE__ */ e("div", { className: "sd-chart__box", role: "region", tabIndex: 0, "aria-label": `${a}. ${E.chartBox}`, children: /* @__PURE__ */ e("div", { className: "sd-chart__boxin", children: S }) }),
      T
    ] }) : /* @__PURE__ */ d(I, { children: [
      x ? /* @__PURE__ */ e(J, { label: `${a}, scrolls sideways`, className: "sd-frame--flat", children: S }) : S,
      T ? /* @__PURE__ */ d("div", { className: "sd-chart__tools", children: [
        /* @__PURE__ */ e(R, { show: f, children: u }),
        T
      ] }) : /* @__PURE__ */ e(R, { show: f, children: u })
    ] }),
    g && /* @__PURE__ */ d("p", { className: "sd-chart__source", children: [
      "Source: ",
      g
    ] }),
    (x == null ? void 0 : x.foot) && /* @__PURE__ */ e("div", { className: "sd-chart__foot", children: x.foot })
  ] });
}
const W = "Time runs left to right", ne = "Arrow keys move between marks, Enter pins the readout, Escape clears it.";
function Ie({ plotRef: s, label: a, onKeyDown: l, describedBy: t, children: r, className: c }) {
  return /* @__PURE__ */ e(
    "div",
    {
      ref: s,
      className: N("sd-chart__plot", c),
      tabIndex: l ? 0 : void 0,
      role: l ? "group" : void 0,
      "aria-label": l ? `${a}. ${ne}` : void 0,
      "aria-describedby": t,
      onKeyDown: l,
      children: r
    }
  );
}
function Ee(s, a = "auto", l = 640, t = "chart", r = null) {
  const c = Q(void 0, t), [n, i] = Z(l), o = K(a), m = ee(s, r);
  return { tid: c, rid: `${c}-readout`, plotRef: n, width: i, mode: o, pick: m };
}
function ze(s, a) {
  return {
    onPointerEnter: (l) => {
      l.pointerType === "mouse" && s.point(a);
    },
    onPointerLeave: (l) => {
      l.pointerType === "mouse" && s.point(null);
    },
    onClick: () => s.pin(a)
  };
}
export {
  Me as A,
  $e as C,
  Se as D,
  ye as H,
  ke as L,
  se as M,
  Ie as P,
  Te as S,
  Ae as T,
  we as a,
  Le as b,
  Ce as c,
  ae as d,
  te as e,
  ze as m,
  le as s,
  Ee as u
};
//# sourceMappingURL=parts-DyFCF6pI.js.map
