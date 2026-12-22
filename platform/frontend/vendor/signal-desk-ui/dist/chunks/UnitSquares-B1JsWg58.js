import { jsxs as c, jsx as e } from "react/jsx-runtime";
import { I as S } from "./icons-CT_oB0DN.js";
import { u as T, c as p } from "./utils-DHSPp2Zo.js";
import { P as j, b as v, c as C, A as P } from "./IconButton-D1ZMSfvC.js";
/* empty css                  */
import { l as W, e as D } from "./words-TLrjDgDv.js";
import { S as F } from "./pattern-words-CxbwLW83.js";
function ee({ title: n, steps: a, showTitle: l, phone: h, className: t }) {
  const d = T(void 0, "chain");
  if (!a.length) throw new j("StepChain", "a chain needs at least one step.");
  let r = 0;
  return /* @__PURE__ */ c("figure", { className: p("sd-pic", "sd-chain", h && "is-phone", t), "aria-labelledby": d, children: [
    /* @__PURE__ */ e(v, { id: d, visible: l, children: n }),
    /* @__PURE__ */ e("ol", { className: "sd-chain__list", children: a.map((s, o) => {
      var f, u;
      const m = s.kind === "limit";
      return m || (r += 1), h ? /* @__PURE__ */ c("li", { className: p("sd-chain__step", "sd-chain__row", `sd-chain__step--${s.kind ?? "sourced"}`, m && "sd-on-sand"), children: [
        m ? /* @__PURE__ */ e(S, { name: "notEstablished", size: 20, strokeWidth: 2.2 }) : /* @__PURE__ */ e("span", { className: "sd-chain__num", "aria-hidden": "true", children: r }),
        /* @__PURE__ */ c("span", { className: "sd-chain__text", children: [
          /* @__PURE__ */ e("b", { children: ((f = s.short) == null ? void 0 : f.title) ?? `${s.title}.` }),
          " ",
          ((u = s.short) == null ? void 0 : u.text) ?? s.text
        ] })
      ] }, o) : /* @__PURE__ */ c("li", { className: p("sd-chain__step", `sd-chain__step--${s.kind ?? "sourced"}`, m && "sd-on-sand"), children: [
        /* @__PURE__ */ c("span", { className: "sd-chain__name", children: [
          m ? /* @__PURE__ */ e(S, { name: "notEstablished", size: 16, strokeWidth: 2.2 }) : s.icon ? /* @__PURE__ */ e("span", { className: p("sd-chain__ring", s.kind === "decides" && "is-filled"), "aria-hidden": "true", children: /* @__PURE__ */ e(S, { name: s.icon, size: 18 }) }) : /* @__PURE__ */ e("span", { className: "sd-chain__num", "aria-hidden": "true", children: r }),
          s.title
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-chain__text", children: s.text }),
        o < a.length - 1 && /* @__PURE__ */ e("span", { className: "sd-chain__arrow", "aria-hidden": "true", children: /* @__PURE__ */ e(S, { name: "arrowRight", size: 20 }) })
      ] }, o);
    }) })
  ] });
}
const G = { sm: { s: 8, g: 2 }, md: { s: 14, g: 3 }, band: { s: 12, g: 4 }, lg: { s: 24, g: 4 } }, K = ["filled", "outline", "missing"];
function O(n, a) {
  if (a === 1) return n.slice();
  const l = n.reduce((s, o) => s + o, 0), h = n.map((s) => s / a), t = h.map(Math.floor);
  let d = Math.ceil(l / a) - t.reduce((s, o) => s + o, 0);
  const r = h.map((s, o) => [s - Math.floor(s), o]).filter(([s]) => s > 0).sort((s, o) => o[0] - s[0]);
  for (const [, s] of r) {
    if (d <= 0) break;
    t[s]++, d--;
  }
  return t;
}
const _ = (n) => D(n), L = (n, a) => n === 1 ? a[0] : a[1];
function Q(n, a, l, h) {
  const t = n.reduce((r, s) => r + s.count, 0), d = n.map((r) => `${_(r.count)} ${r.label}`).join(", ");
  return l === 1 ? `${_(t)} squares, one per ${a[0]}: ${d}.` : `${_(h)} squares, each ${_(l)} ${a[1]}, ${_(t)} in all: ${d}.`;
}
function R({ groups: n, cols: a, size: l, label: h }) {
  const { s: t, g: d } = G[l], r = n.flatMap((u) => Array.from({ length: u.count }, () => u.kind)), s = Math.max(1, Math.ceil(r.length / a)), o = Math.min(a, r.length) * (t + d) - d, m = s * (t + d) - d, f = l === "sm" ? 0.5 : 0.75;
  return /* @__PURE__ */ e("svg", { className: p("sd-sq", `sd-sq--${l}`), width: o, height: m, viewBox: `0 0 ${o} ${m}`, role: "img", "aria-label": h, "data-cols": a, children: r.map((u, b) => {
    const x = b % a * (t + d), k = Math.floor(b / a) * (t + d);
    return u === "filled" ? /* @__PURE__ */ e("rect", { className: "sd-sq__cell sd-sq__cell--filled", x, y: k, width: t, height: t, rx: l === "lg" ? 3 : l === "sm" ? 1 : 2 }, b) : /* @__PURE__ */ e("rect", { className: p("sd-sq__cell", `sd-sq__cell--${u}`), x: x + f, y: k + f, width: t - 2 * f, height: t - 2 * f, rx: l === "lg" ? 3 : 2 }, b);
  }) });
}
function $({ kind: n }) {
  return /* @__PURE__ */ e("svg", { className: "sd-sq sd-swatch", width: "16", height: "16", viewBox: "0 0 16 16", "aria-hidden": "true", focusable: "false", children: n === "filled" ? /* @__PURE__ */ e("rect", { className: "sd-sq__cell sd-sq__cell--filled", x: "0", y: "0", width: "16", height: "16", rx: "2" }) : /* @__PURE__ */ e("rect", { className: `sd-sq__cell sd-sq__cell--${n}`, x: ".75", y: ".75", width: "14.5", height: "14.5", rx: "2" }) });
}
function se({
  title: n,
  unit: a,
  groups: l,
  columns: h = 10,
  narrowColumns: t,
  perSquare: d = "auto",
  size: r = "md",
  legend: s,
  showTitle: o,
  onDark: m,
  emptyLabel: f,
  zeroLabel: u,
  label: b,
  textEquivalent: x,
  showText: k = !0,
  className: E
}) {
  const y = T(void 0, "sq");
  if (l === null)
    return /* @__PURE__ */ c("figure", { className: p("sd-pic", "sd-squares", "sd-pic--empty", E), "aria-labelledby": y, children: [
      /* @__PURE__ */ e(v, { id: y, visible: o, children: n }),
      /* @__PURE__ */ c("p", { className: "sd-pic__empty", children: [
        /* @__PURE__ */ e($, { kind: "missing" }),
        f ?? `${a[1][0].toUpperCase()}${a[1].slice(1)}: ${W.notRecorded}`
      ] })
    ] });
  if (l.forEach((i) => C("UnitSquares", i.count, `The count for "${i.label}"`)), !Number.isInteger(h) || h < 1) throw new j("UnitSquares", "columns must be a whole number from 1.");
  const g = l.map((i, N) => ({ ...i, kind: i.kind ?? K[Math.min(N, 2)] })), q = g.reduce((i, N) => i + N.count, 0), w = d === "auto" ? q <= 100 ? 1 : q <= 1e3 ? 10 : 1e3 : d, I = O(g.map((i) => i.count), w), M = g.map((i, N) => ({ ...i, count: I[N] })), A = b ?? Q(g, a, w, I.reduce((i, N) => i + N, 0)), U = w > 1 ? /* @__PURE__ */ c("p", { className: "sd-squares__key", children: [
    /* @__PURE__ */ e($, { kind: "filled" }),
    /* @__PURE__ */ c("span", { children: [
      "= ",
      _(w),
      " ",
      a[1]
    ] })
  ] }) : null, B = s ?? r !== "sm";
  return /* @__PURE__ */ c("figure", { className: p("sd-pic", "sd-squares", m && "sd-pic--dark", E), "aria-labelledby": y, children: [
    /* @__PURE__ */ e(v, { id: y, visible: o, children: n }),
    q === 0 ? /* @__PURE__ */ e("p", { className: "sd-pic__empty", children: u ?? "None found" }) : /* @__PURE__ */ c("div", { className: p("sd-squares__grids", !!t && "has-narrow", U && "has-key"), children: [
      /* @__PURE__ */ e("div", { className: "sd-squares__wide", children: /* @__PURE__ */ e(R, { groups: M, cols: h, size: r, label: A }) }),
      t && /* @__PURE__ */ e("div", { className: "sd-squares__narrow", children: /* @__PURE__ */ e(R, { groups: M, cols: t, size: r, label: A }) }),
      U
    ] }),
    B && q > 0 && /* @__PURE__ */ e("ul", { className: "sd-legend", children: g.map((i) => /* @__PURE__ */ c("li", { className: "sd-legend__item", children: [
      /* @__PURE__ */ e($, { kind: i.kind }),
      i.label,
      " ",
      /* @__PURE__ */ e("b", { children: _(i.count) })
    ] }, i.label)) }),
    /* @__PURE__ */ e(P, { show: !m && k, children: x ?? /* @__PURE__ */ c("ul", { children: [
      g.map((i) => /* @__PURE__ */ c("li", { children: [
        i.label,
        ": ",
        _(i.count),
        " ",
        L(i.count, a)
      ] }, i.label)),
      /* @__PURE__ */ c("li", { children: [
        "Total: ",
        _(q),
        " ",
        L(q, a)
      ] }),
      w > 1 && /* @__PURE__ */ c("li", { children: [
        "One square is ",
        _(w),
        " ",
        a[1]
      ] })
    ] }) })
  ] });
}
function ae({ className: n, second: a = "outline" }) {
  const l = F;
  return /* @__PURE__ */ c("ul", { className: p("sd-legend", "sd-legend--rules", n), "aria-label": l.rulesLabel, children: [
    /* @__PURE__ */ c("li", { className: "sd-legend__item", children: [
      /* @__PURE__ */ e($, { kind: "filled" }),
      l.filled
    ] }),
    /* @__PURE__ */ c("li", { className: "sd-legend__item", children: [
      /* @__PURE__ */ e($, { kind: a }),
      a === "peach" ? l.peach : l.outline
    ] }),
    /* @__PURE__ */ c("li", { className: "sd-legend__item", children: [
      /* @__PURE__ */ e($, { kind: "missing" }),
      l.missing
    ] })
  ] });
}
export {
  ee as S,
  se as U,
  ae as a,
  $ as b,
  O as s
};
//# sourceMappingURL=UnitSquares-B1JsWg58.js.map
