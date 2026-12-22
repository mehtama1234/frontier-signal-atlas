import { jsxs as n, jsx as a, Fragment as q } from "react/jsx-runtime";
import { useState as ve } from "react";
import { u as ke, c as N } from "./utils-DHSPp2Zo.js";
import { r as $, u as He } from "./core-BxmGU17i.js";
import { S as ne } from "./ScrollFrame-CCLk9mps.js";
import { a as he, T as ie, P as Me, C as de, H as re, b as Ae } from "./parts-DyFCF6pI.js";
/* empty css              */
import { r as Ge } from "./words-TLrjDgDv.js";
const Se = { 1: [3], 2: [2, 5], 3: [2, 4, 6], 4: [2, 3, 5, 6], 5: [2, 3, 4, 5, 6] };
function Pe(V) {
  const { drawn: G, title: _, subtitle: j, status: I, example: D, source: J, textEquivalent: Q, showText: X, className: U, rows: d, columns: r, values: w, unit: S, unitSingular: Y, bands: g, levels: h, nullLabel: p = "Not recorded", initial: oe, numberFormat: ce = "international", legendCounts: W = !0, nullMeaning: Z = "off the ladder", pickable: B = !0 } = V;
  (!d.length || !r.length) && $("HeatGrid", "no rows or columns to draw."), (w.length !== d.length || w.some((e) => e.length !== r.length)) && $("HeatGrid", `values must be ${d.length} rows of ${r.length} cells, one per row and column.`), !!h == !!g && $("HeatGrid", "give either bands (counts in one unit) or levels (an ordered ladder), not both and not neither.");
  const y = h ?? g;
  if ((y.length < 1 || y.length > 5) && $("HeatGrid", `use one to five shades (got ${y.length}); more cannot be told apart.`), g) {
    S || $("HeatGrid", 'counts need their one unit ("posts").');
    for (let e = 0; e < g.length - 1; e++)
      g[e].below === void 0 && $("HeatGrid", 'every band but the last needs its upper bound ("below").'), e > 0 && !(g[e].below > g[e - 1].below) && $("HeatGrid", "bands must climb.");
  }
  w.forEach((e, t) => e.forEach((l, s) => {
    l !== null && ((typeof l != "number" || !Number.isFinite(l)) && $("HeatGrid", `the cell ${d[t]} × ${r[s]} must be a number or null.`), l < 0 && $("HeatGrid", `the cell ${d[t]} × ${r[s]} is below zero (${l}); a heat grid counts from zero.`), h && (!Number.isInteger(l) || l >= h.length) && $("HeatGrid", `the cell ${d[t]} × ${r[s]} must be a level from 0 to ${h.length - 1}.`));
  }));
  const v = ke(void 0, "heat"), ee = `${v}-readout`, [me, ge] = He(640), [c, z] = ve(oe ?? null), F = Se[y.length], C = (e) => {
    if (e === null) return -1;
    if (h) return e;
    const t = g.findIndex((l) => l.below !== void 0 && e < l.below);
    return t === -1 ? g.length - 1 : t;
  }, ue = V.showValues ?? !!g, L = (e) => Ge(e, ce), fe = (e) => e === null ? p : h ? h[e].label : `${L(e)} ${e === 1 && Y ? Y : S}`, E = Math.min(220, Math.max(...d.map((e) => e.length)) * 7.4 + 14), _e = (e) => {
    const t = e.split(" ");
    if (t.length < 2 || e.length < 9) return [e];
    let l = 1;
    for (let s = 1; s < t.length; s++) Math.abs(t.slice(0, s).join(" ").length - e.length / 2) < Math.abs(t.slice(0, l).join(" ").length - e.length / 2) && (l = s);
    return [t.slice(0, l).join(" "), t.slice(l).join(" ")];
  }, P = r.map(_e), we = Math.max(...P.flat().map((e) => e.length)), u = Math.max(46, we * 6.8 + 12, Math.min(84, Math.floor((ge - E - 4) / r.length))), x = 40, K = P.some((e) => e.length > 1) ? 46 : 30, pe = E + r.length * u + 2, be = K + d.length * x + 2, $e = (e) => {
    const t = e.key, [l, s] = c ?? [-1, -1];
    let i = null;
    if (t === "ArrowRight") i = c ? [l, Math.min(r.length - 1, s + 1)] : [0, 0];
    else if (t === "ArrowLeft") i = c ? [l, Math.max(0, s - 1)] : [0, 0];
    else if (t === "ArrowDown") i = c ? [Math.min(d.length - 1, l + 1), s] : [0, 0];
    else if (t === "ArrowUp") i = c ? [Math.max(0, l - 1), s] : [0, 0];
    else if (t === "Home") i = [l < 0 ? 0 : l, 0];
    else if (t === "End") i = [l < 0 ? 0 : l, r.length - 1];
    else if (t === "Escape") {
      if (!c) return;
      z(null), e.preventDefault();
      return;
    } else return;
    e.preventDefault(), z(i);
  }, te = y.map((e, t) => w.flat().filter((l) => C(l) === t).length), k = w.flat().filter((e) => e === null).length, R = c ? w[c[0]][c[1]] : void 0, xe = c ? {
    value: fe(R ?? null),
    label: `${d[c[0]]} · ${r[c[1]]}`,
    status: D ? "illustrative" : I,
    statusText: D ? "Example" : void 0,
    extra: R === null ? `${p}: off the ladder, not a low score.` : g ? `Band: ${y[C(R)].label}.` : h[R].meaning
  } : null;
  if (G) {
    const e = !!G.mini, t = 3, l = e ? 26 : 58, s = e ? 20 : 28, i = e ? 76 : 150, M = e ? [] : P, H = e ? 0 : 36, T = i + r.length * (l + t), A = H + d.length * (s + t) + 0, O = `${v}-hd`, le = /* @__PURE__ */ a("defs", { children: /* @__PURE__ */ n("pattern", { id: O, width: 7, height: 7, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)", children: [
      /* @__PURE__ */ a("rect", { className: "sd-heat__hb", width: 7, height: 7 }),
      /* @__PURE__ */ a("line", { className: "sd-heat__hl", x1: 0, y1: 0, x2: 0, y2: 7 })
    ] }) }), Ne = (m, o, f, b) => m < 0 ? /* @__PURE__ */ a("rect", { className: "sd-heat__hatch", x: o, y: f, width: l, height: s, rx: e ? 2 : 3, fill: `url(#${O})` }, b) : /* @__PURE__ */ a("rect", { className: N("sd-tile__fill", `sd-shade-${F[m]}`), x: o, y: f, width: l, height: s, rx: e ? 2 : 3 }, b), ae = /* @__PURE__ */ n(
      "svg",
      {
        className: N("sd-heat__svg", e && "is-mini"),
        width: T,
        height: A,
        viewBox: `0 0 ${T} ${A}`,
        role: "img",
        "aria-label": `${_}. ${d.length} rows by ${r.length} columns; ${k} ${p.toLowerCase()}.`,
        children: [
          le,
          M.map((m, o) => /* @__PURE__ */ a("text", { className: "sd-heat__col", x: i + t + o * (l + t) + l / 2, y: 14, textAnchor: "middle", children: m.map((f, b) => /* @__PURE__ */ a("tspan", { x: i + t + o * (l + t) + l / 2, dy: b ? 15 : 0, children: f }, b)) }, o)),
          d.map((m, o) => /* @__PURE__ */ n("g", { children: [
            /* @__PURE__ */ a("text", { className: "sd-heat__row", x: 0, y: H + o * (s + t) + s / 2 + 4.5, textAnchor: "start", children: m }),
            w[o].map((f, b) => /* @__PURE__ */ n("g", { className: "sd-tile sd-heat__cell", "data-band": C(f), children: [
              Ne(C(f), i + t + b * (l + t), H + o * (s + t) + (e ? 0 : t), b),
              /* @__PURE__ */ a("rect", { className: "sd-tile__edge", x: i + t + b * (l + t), y: H + o * (s + t) + (e ? 0 : t), width: l, height: s, rx: e ? 2 : 3 })
            ] }, b))
          ] }, m))
        ]
      }
    );
    if (e) return /* @__PURE__ */ a("div", { className: N("sd-heat sd-heat--drawn sd-heat--mini", U), children: ae });
    const se = (m) => /* @__PURE__ */ n("svg", { className: "sd-heat__sw", width: 44, height: 24, viewBox: "0 0 44 24", "aria-hidden": "true", focusable: "false", children: [
      m < 0 ? /* @__PURE__ */ n(q, { children: [
        le,
        /* @__PURE__ */ a("rect", { className: "sd-heat__hatch", x: 0.75, y: 0.75, width: 42.5, height: 22.5, rx: 3, fill: `url(#${O})` })
      ] }) : /* @__PURE__ */ a("rect", { className: N("sd-tile__fill", `sd-shade-${F[m]}`), x: 0.75, y: 0.75, width: 42.5, height: 22.5, rx: 3 }),
      /* @__PURE__ */ a("rect", { className: "sd-tile__edge", x: 0.75, y: 0.75, width: 42.5, height: 22.5, rx: 3 })
    ] }), ye = /* @__PURE__ */ n("div", { className: "sd-heat__key", "aria-label": "Shades, lightest to darkest", children: [
      /* @__PURE__ */ a("span", { className: "sd-chart__dlabel", children: G.keyLabel }),
      /* @__PURE__ */ n("div", { className: "sd-heat__krow", children: [
        se(-1),
        /* @__PURE__ */ n("span", { children: [
          /* @__PURE__ */ a("b", { children: p }),
          " ",
          /* @__PURE__ */ n("span", { className: "sd-heat__kd", children: [
            "· ",
            Z
          ] })
        ] })
      ] }),
      /* @__PURE__ */ n("div", { className: "sd-heat__ladder", "aria-hidden": "true", children: [
        /* @__PURE__ */ a("svg", { width: 20, height: 20, viewBox: "0 0 24 24", children: /* @__PURE__ */ a("path", { d: "M12 4v16M6 14l6 6 6-6" }) }),
        /* @__PURE__ */ a("span", { className: "sd-heat__kd", children: G.ladderNote })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-heat__krow is-ladder", children: y.map((m, o) => /* @__PURE__ */ n("span", { className: "sd-heat__krow", children: [
        se(o),
        /* @__PURE__ */ n("span", { children: [
          /* @__PURE__ */ a("b", { children: m.label }),
          " ",
          /* @__PURE__ */ a("span", { className: "sd-heat__kd", children: h && h[o].meaning ? `· ${h[o].meaning}` : "" })
        ] })
      ] }, m.label)) })
    ] });
    return /* @__PURE__ */ a(
      he,
      {
        tid: v,
        title: _,
        subtitle: j,
        status: I,
        example: D,
        source: J,
        showText: X,
        className: N("sd-heat", "sd-heat--drawn", U),
        text: Q ?? /* @__PURE__ */ a(ie, { caption: `${_}${S ? `, ${S}` : ""}. ${k ? `${p}: ${k}.` : ""}`, columns: ["", ...r], rows: d.map((m, o) => [m, ...w[o].map((f) => f === null ? p : h ? h[f].label : L(f))]) }),
        drawn: { label: G.label ?? "", lead: /* @__PURE__ */ a("p", { className: "sd-heat__h", children: _ }), side: ye, sideEnd: G.sideEnd },
        after: j ? /* @__PURE__ */ a("p", { className: "sd-heat__sub", children: j }) : void 0,
        children: /* @__PURE__ */ a(ne, { label: `${_}, scrolls sideways`, className: "sd-frame--flat", children: ae })
      }
    );
  }
  return /* @__PURE__ */ a(
    he,
    {
      tid: v,
      title: _,
      subtitle: j,
      status: I,
      example: D,
      source: J,
      showText: X,
      className: N("sd-heat", U),
      text: Q ?? /* @__PURE__ */ a(ie, { caption: `${_}${S ? `, ${S}` : ""}. ${k ? `${p}: ${k}.` : ""}`, columns: ["", ...r], rows: d.map((e, t) => [e, ...w[t].map((l) => l === null ? p : h ? h[l].label : L(l))]) }),
      after: /* @__PURE__ */ n(q, { children: [
        /* @__PURE__ */ n("ul", { className: "sd-tilemap__legend", "aria-label": "Shades, lightest to darkest, with the count of cells in each", children: [
          y.map((e, t) => /* @__PURE__ */ n("li", { children: [
            /* @__PURE__ */ a("svg", { width: "28", height: "20", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ a("rect", { className: N("sd-tile__fill", `sd-shade-${F[t]}`), x: "1", y: "1", width: "26", height: "18", rx: "3" }) }),
            /* @__PURE__ */ a("span", { className: "sd-tilemap__lw", children: e.label }),
            /* @__PURE__ */ n("span", { className: "sd-tilemap__lr", children: [
              h && h[t].meaning ? `${h[t].meaning}${W ? " · " : ""}` : "",
              W ? `${te[t]} ${te[t] === 1 ? "cell" : "cells"}` : ""
            ] })
          ] }, e.label)),
          /* @__PURE__ */ n("li", { children: [
            /* @__PURE__ */ n("svg", { width: "28", height: "20", "aria-hidden": "true", focusable: "false", children: [
              /* @__PURE__ */ a(de, { id: `${v}-k` }),
              /* @__PURE__ */ a(re, { id: `${v}-k`, x: 1, y: 1, width: 26, height: 18 })
            ] }),
            /* @__PURE__ */ a("span", { className: "sd-tilemap__lw", children: p }),
            /* @__PURE__ */ n("span", { className: "sd-tilemap__lr", children: [
              Z,
              W ? ` · ${k} ${k === 1 ? "cell" : "cells"}` : ""
            ] })
          ] })
        ] }),
        B && /* @__PURE__ */ a(Ae, { mode: "panel", id: ee, data: xe, hint: "Pick a cell to read it. Arrow keys move between cells once the grid has focus." })
      ] }),
      children: /* @__PURE__ */ a(ne, { label: `${_}, scrolls sideways`, className: "sd-heat__frame", children: /* @__PURE__ */ a(Me, { plotRef: me, label: _, onKeyDown: B ? $e : void 0, describedBy: B ? ee : void 0, className: "sd-heat__plot", children: /* @__PURE__ */ n("svg", { width: pe, height: be, role: "img", "aria-label": `${_}. ${d.length} rows by ${r.length} columns; ${k} ${p.toLowerCase()}.`, children: [
        /* @__PURE__ */ a(de, { id: v }),
        P.map((e, t) => /* @__PURE__ */ a("text", { className: "sd-heat__col", x: E + t * u + u / 2, y: e.length > 1 ? 18 : 20, textAnchor: "middle", children: e.map((l, s) => /* @__PURE__ */ a("tspan", { x: E + t * u + u / 2, dy: s ? 16 : 0, children: l }, s)) }, t)),
        d.map((e, t) => /* @__PURE__ */ n("g", { children: [
          /* @__PURE__ */ a("text", { className: "sd-heat__row", x: E - 10, y: K + t * x + x / 2 + 4.5, textAnchor: "end", children: e }),
          w[t].map((l, s) => {
            const i = E + s * u + 1, M = K + t * x + 1, H = C(l), T = !!c && c[0] === t && c[1] === s, A = l === null || h ? "" : L(l);
            return /* @__PURE__ */ n("g", { className: N("sd-tile", "sd-heat__cell", T && "is-on"), "data-band": H, onClick: B ? () => z(T ? null : [t, s]) : void 0, children: [
              H < 0 ? /* @__PURE__ */ a(re, { id: v, x: i, y: M, width: u - 2, height: x - 2 }) : /* @__PURE__ */ a("rect", { className: N("sd-tile__fill", `sd-shade-${F[H]}`), x: i, y: M, width: u - 2, height: x - 2, rx: "2" }),
              /* @__PURE__ */ a("rect", { className: "sd-tile__edge", x: i, y: M, width: u - 2, height: x - 2, rx: "2" }),
              ue && A && /* @__PURE__ */ n(q, { children: [
                /* @__PURE__ */ a("rect", { className: "sd-tile__chip", x: i + (u - 2) / 2 - (A.length * 4.5 + 6), y: M + (x - 2) / 2 - 10, width: A.length * 9 + 12, height: 20, rx: "3" }),
                /* @__PURE__ */ a("text", { className: "sd-tile__code", x: i + (u - 2) / 2, y: M + (x - 2) / 2 + 4.5, textAnchor: "middle", children: A })
              ] })
            ] }, s);
          })
        ] }, e))
      ] }) }) })
    }
  );
}
export {
  Pe as H
};
//# sourceMappingURL=HeatGrid-kfmA2AzE.js.map
