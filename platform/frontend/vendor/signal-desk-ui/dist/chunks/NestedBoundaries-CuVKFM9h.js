import { jsx as e, jsxs as d, Fragment as P } from "react/jsx-runtime";
import { u as R, c as b } from "./utils-DHSPp2Zo.js";
import { P as D, A as L, b as f } from "./IconButton-D1ZMSfvC.js";
/* empty css                  */
const S = ["sd-nest__ring--a", "sd-nest__ring--b", "sd-nest__ring--c"];
function C(n, a) {
  return `Nested boundaries. Centre, solid: measured ${n.value}${n.label ? `, ${n.label}` : ""}. ` + a.map((t, r) => `${r === 0 ? "First" : r === 1 ? "Second" : "Third"} dashed ring: ${t.name}, ${t.status}.`).join(" ") + " Rings are not to scale; their order is.";
}
function w({ cx: n, cy: a, inner: t, outer: r, rings: c, dash: x }) {
  const o = c.length, m = (i) => t + (r - t) * i / o;
  return /* @__PURE__ */ d(P, { children: [
    c.map((i, v) => {
      const h = o - 1 - v, u = m(h + 1), _ = x + h * 2;
      return /* @__PURE__ */ e("circle", { className: b("sd-nest__ring", S[h]), cx: n, cy: a, r: u, strokeDasharray: `${_} ${Math.max(3, _ - 2)}` }, h);
    }),
    /* @__PURE__ */ e("circle", { className: "sd-nest__centre", cx: n, cy: a, r: t })
  ] });
}
function B({ centre: n, rings: a, label: t }) {
  const r = a.length, c = 23, x = 87, o = (m) => c + (x - c) * m / r;
  return /* @__PURE__ */ d("div", { className: "sd-nest__md", children: [
    /* @__PURE__ */ d("svg", { width: "180", height: "180", viewBox: "0 0 180 180", role: "img", "aria-label": t, className: "sd-nest__svg", children: [
      /* @__PURE__ */ e(w, { cx: 90, cy: 90, inner: c, outer: x, rings: a, dash: 3 }),
      /* @__PURE__ */ e("text", { className: "sd-nest__value sd-nest__value--md", x: "90", y: "95", textAnchor: "middle", children: n.value }),
      a.map((m, i) => {
        const v = (o(i) + o(i + 1)) / 2;
        return /* @__PURE__ */ e("text", { className: "sd-nest__n", x: "90", y: 90 - v + 5, textAnchor: "middle", children: i + 1 }, i);
      })
    ] }),
    /* @__PURE__ */ e("ol", { className: "sd-nest__legend", children: a.map((m, i) => /* @__PURE__ */ d("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-nest__num", "aria-hidden": "true", children: i + 1 }),
      m.name,
      ": ",
      m.status
    ] }, i)) })
  ] });
}
function G({
  title: n,
  centre: a,
  rings: t,
  size: r = "lg",
  notes: c,
  caption: x,
  showTitle: o,
  textEquivalent: m,
  showText: i = !0,
  pictureLabel: v,
  className: h
}) {
  const u = R(void 0, "nest");
  if (t.length < 1 || t.length > 3) throw new D("NestedBoundaries", "draw one to three rings; put any further boundary in the text.");
  const _ = v ?? C(a, t), $ = /* @__PURE__ */ e(L, { show: r !== "sm" && i, children: m ?? /* @__PURE__ */ d("ul", { children: [
    /* @__PURE__ */ d("li", { children: [
      "Measured (centre): ",
      a.value,
      a.label ? `, ${a.label}` : ""
    ] }),
    t.map((s, l) => /* @__PURE__ */ d("li", { children: [
      "Ring ",
      l + 1,
      ": ",
      s.name,
      ", ",
      s.status
    ] }, l))
  ] }) });
  if (r === "sm")
    return /* @__PURE__ */ d("figure", { className: b("sd-pic", "sd-nest", "sd-nest--sm", h), "aria-labelledby": u, children: [
      /* @__PURE__ */ e(f, { id: u, visible: o, children: n }),
      /* @__PURE__ */ d("div", { className: "sd-nest__smrow", children: [
        /* @__PURE__ */ e("svg", { width: "64", height: "64", viewBox: "0 0 64 64", role: "img", "aria-label": _, className: "sd-nest__svg", children: /* @__PURE__ */ e(w, { cx: 32, cy: 32, inner: 8, outer: 31, rings: t, dash: 2 }) }),
        /* @__PURE__ */ e("p", { className: "sd-nest__caption", children: x ?? /* @__PURE__ */ d(P, { children: [
          /* @__PURE__ */ d("b", { children: [
            a.value,
            " measured"
          ] }),
          ", with ",
          t.length === 1 ? "one limit" : `${t.length === 2 ? "two" : "three"} limits`,
          " outside it"
        ] }) })
      ] })
    ] });
  if (r === "md")
    return /* @__PURE__ */ d("figure", { className: b("sd-pic", "sd-nest", "sd-nest--md", h), "aria-labelledby": u, children: [
      /* @__PURE__ */ e(f, { id: u, visible: o, children: n }),
      /* @__PURE__ */ e(B, { centre: a, rings: t, label: _ }),
      $
    ] });
  const g = t.length, N = 160, p = 160, y = 40, F = 155, M = (s) => y + (F - y) * s / g, j = g === 1 ? [60] : g === 2 ? [45, 115] : [45, 85, 125], I = t.map((s, l) => ({ r: s, k: l, mid: (M(l) + M(l + 1)) / 2 })).reverse().map((s, l) => {
    const A = j[l] * Math.PI / 180;
    return { ...s, x: N + s.mid * Math.sin(A), y: p - s.mid * Math.cos(A) };
  });
  return /* @__PURE__ */ d("figure", { className: b("sd-pic", "sd-nest", "sd-nest--lg", h), "aria-labelledby": u, children: [
    /* @__PURE__ */ e(f, { id: u, visible: o, children: n }),
    /* @__PURE__ */ e("div", { className: "sd-nest__wide", children: /* @__PURE__ */ d("svg", { width: "580", height: "320", viewBox: "0 0 580 320", role: "img", "aria-label": _, className: "sd-nest__svg", children: [
      /* @__PURE__ */ e(w, { cx: N, cy: p, inner: y, outer: F, rings: t, dash: 4 }),
      /* @__PURE__ */ e("text", { className: "sd-nest__value", x: N, y: p + 1, textAnchor: "middle", children: a.value }),
      /* @__PURE__ */ e("text", { className: "sd-nest__sub", x: N, y: p + 19, textAnchor: "middle", children: "measured" }),
      I.map((s) => /* @__PURE__ */ d("g", { children: [
        /* @__PURE__ */ e("path", { className: "sd-nest__leader", d: `M${s.x.toFixed(1)} ${s.y.toFixed(1)} H336` }),
        /* @__PURE__ */ e("circle", { className: "sd-nest__pin", cx: s.x.toFixed(1), cy: s.y.toFixed(1), r: "3" }),
        /* @__PURE__ */ e("text", { className: "sd-nest__name", x: "344", y: (s.y - 3).toFixed(1), children: s.r.name }),
        /* @__PURE__ */ e("text", { className: "sd-nest__status", x: "344", y: (s.y + 15).toFixed(1), children: s.r.status })
      ] }, s.k)),
      c == null ? void 0 : c.map((s, l) => s && /* @__PURE__ */ e("text", { className: "sd-nest__status", x: "344", y: 262 + l * 18, children: s }, l))
    ] }) }),
    /* @__PURE__ */ e("div", { className: "sd-nest__narrow", children: /* @__PURE__ */ e(B, { centre: a, rings: t, label: _ }) }),
    $
  ] });
}
export {
  G as N
};
//# sourceMappingURL=NestedBoundaries-CuVKFM9h.js.map
