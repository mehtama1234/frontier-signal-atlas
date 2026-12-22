"use client";
import { jsxs as o, jsx as t, Fragment as O } from "react/jsx-runtime";
import { useState as j } from "react";
import { S as W } from "../chunks/Status-CWRjdk7G.js";
import { G as q, F as H } from "../chunks/Flow-XqaKZFqt.js";
import { r as h } from "../chunks/core-BxmGU17i.js";
import { u as J, c as K } from "../chunks/utils-DHSPp2Zo.js";
import "../chunks/charts3-DU0U8PEW.js";
const m = {
  outside: { word: "Outside source", icon: "source", meaning: "not ours; we do not control it" },
  role: { word: "Role", icon: "person", meaning: "a person by role, never by name" },
  service: { word: "Service", icon: "node", meaning: "a part we run that does work" },
  store: { word: "Store", icon: "layers", meaning: "where things are kept" }
};
function P(w, d) {
  const a = (n) => d.find((c) => c.blocks.includes(n)) ?? null;
  return w.map((n) => ({ f: n, a: a(n.from), b: a(n.to) })).filter((n) => {
    var c, u;
    return ((c = n.a) == null ? void 0 : c.id) !== ((u = n.b) == null ? void 0 : u.id);
  }).map((n) => ({ ...n, outsideText: !n.a || n.a.trust === "untrusted" || !!n.f.both && (!n.b || n.b.trust === "untrusted") }));
}
function te({ title: w, blocks: d, flows: a, zones: n = [], system: c, example: u = !0, height: E = 520, className: I }) {
  const l = /* @__PURE__ */ new Set();
  for (const e of d)
    l.has(e.id) && h("ArchitectureDiagram", `the block id "${e.id}" is used twice.`), l.add(e.id);
  for (const e of a)
    (!l.has(e.from) || !l.has(e.to)) && h("ArchitectureDiagram", `the flow "${e.what}" names a block that is not drawn (${l.has(e.from) ? e.to : e.from}).`), e.from === e.to && h("ArchitectureDiagram", `the flow "${e.what}" goes from a block to itself; describe it in the block instead.`), e.what.trim() || h("ArchitectureDiagram", `the flow from ${e.from} to ${e.to} needs words for what passes.`);
  const v = /* @__PURE__ */ new Map();
  for (const e of n) for (const i of e.blocks)
    l.has(i) || h("ArchitectureDiagram", `the zone "${e.name}" names the block "${i}", which is not drawn.`), v.has(i) && h("ArchitectureDiagram", `the block "${i}" sits in two zones ("${v.get(i)}" and "${e.name}"); a block has one trust level.`), v.set(i, e.name);
  const $ = J(void 0, "arch"), [p, S] = j(null), [f, z] = j(!1), C = d.map((e) => ({ id: e.id, x: e.x, y: e.y, title: e.name, kind: m[e.kind].word, icon: m[e.kind].icon, body: e.does })), B = a.map((e, i) => ({ id: `a${i}`, from: e.from, to: e.to, label: e.what, arrow: e.both ? "both" : "open" })), _ = (e) => d.find((i) => i.id === e).name, s = p ? d.find((e) => e.id === p) ?? null : null, D = s ? a.filter((e) => e.to === s.id || e.both && e.from === s.id) : [], A = s ? a.filter((e) => e.from === s.id || e.both && e.to === s.id) : [], F = (e) => e.from === (s == null ? void 0 : s.id) ? e.to : e.from, k = P(a, n), T = (e) => (e == null ? void 0 : e.name) ?? "outside every zone", M = q(C[0] ?? {}, "icon"), G = (e, i) => /* @__PURE__ */ t(O, { children: n.map((b) => {
    const g = d.filter((r) => b.blocks.includes(r.id));
    if (!g.length) return null;
    const y = 22, [N, x] = e(Math.min(...g.map((r) => r.x)) - y, Math.min(...g.map((r) => r.y)) - y - 26), [L, R] = e(Math.max(...g.map((r) => r.x + M.w)) + y, Math.max(...g.map((r) => r.y + M.h)) + y);
    return /* @__PURE__ */ o("g", { className: K("sd-arch__zone", `is-${b.trust}`), "data-zone": b.id, children: [
      /* @__PURE__ */ t("rect", { x: N, y: x, width: L - N, height: R - x, rx: 8 * i }),
      i >= 0.6 && /* @__PURE__ */ t("text", { x: N + 10, y: x + 20, children: b.name })
    ] }, b.id);
  }) });
  return /* @__PURE__ */ o("section", { className: K("sd-arch sd-v3", I), "aria-labelledby": $, children: [
    /* @__PURE__ */ o("div", { className: "sd-v3__head", children: [
      /* @__PURE__ */ t("h2", { className: "sd-v3__title", id: $, children: w }),
      u && /* @__PURE__ */ t(W, { kind: "illustrative", children: "Example system" })
    ] }),
    /* @__PURE__ */ o("div", { className: "sd-chart__controls", children: [
      /* @__PURE__ */ o("button", { type: "button", className: "sd-v3__btn", "aria-pressed": f, onClick: () => z(!f), children: [
        f && /* @__PURE__ */ t("span", { "aria-hidden": "true", children: "✓ " }),
        "Trust boundaries"
      ] }),
      /* @__PURE__ */ t("button", { type: "button", className: "sd-v3__btn", disabled: !p, onClick: () => S(null), children: "Clear selection" })
    ] }),
    /* @__PURE__ */ o("ul", { className: "sd-v3__key", "aria-label": "Key: each kind of block", children: [
      Object.keys(m).map((e) => /* @__PURE__ */ o("li", { children: [
        /* @__PURE__ */ t("strong", { children: m[e].word }),
        " ",
        m[e].meaning
      ] }, e)),
      /* @__PURE__ */ o("li", { children: [
        /* @__PURE__ */ t("svg", { width: 30, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ t("rect", { className: "sd-arch__keyzone", x: 1, y: 1, width: 28, height: 12, rx: 3 }) }),
        /* @__PURE__ */ t("strong", { children: "Trust boundary" }),
        " ",
        c ? `${c}: ` : "",
        "anything crossing it is checked at the line"
      ] })
    ] }),
    /* @__PURE__ */ o("div", { className: "sd-v3__body", children: [
      /* @__PURE__ */ t(H, { label: w, nodes: C, edges: B, onNodesChange: () => {
      }, onEdgesChange: () => {
      }, nodeStyle: "icon", connectable: !1, selected: p, onSelect: S, height: E, minimap: !1, example: u, underlay: f ? G : void 0 }),
      /* @__PURE__ */ o("div", { className: "sd-v3__side", children: [
        /* @__PURE__ */ t("div", { className: "sd-v3__box", "aria-live": "polite", children: s ? /* @__PURE__ */ o(O, { children: [
          /* @__PURE__ */ t("p", { className: "sd-v3__kicker", children: m[s.kind].word }),
          /* @__PURE__ */ t("strong", { children: s.name }),
          /* @__PURE__ */ t("p", { className: "sd-chart__note", children: s.does }),
          /* @__PURE__ */ t("p", { className: "sd-v3__kicker", children: "Flows in" }),
          /* @__PURE__ */ t("ul", { children: D.length ? D.map((e, i) => /* @__PURE__ */ o("li", { children: [
            /* @__PURE__ */ t("strong", { children: _(F(e)) }),
            " ",
            e.what,
            e.both ? " (both ways)" : ""
          ] }, i)) : /* @__PURE__ */ t("li", { children: "Nothing flows in." }) }),
          /* @__PURE__ */ t("p", { className: "sd-v3__kicker", children: "Flows out" }),
          /* @__PURE__ */ t("ul", { children: A.length ? A.map((e, i) => /* @__PURE__ */ o("li", { children: [
            /* @__PURE__ */ t("strong", { children: _(F(e)) }),
            " ",
            e.what,
            e.both ? " (both ways)" : ""
          ] }, i)) : /* @__PURE__ */ t("li", { children: "Nothing flows out." }) })
        ] }) : /* @__PURE__ */ t("p", { className: "sd-chart__note", children: "Select a block to see what flows in and out of it." }) }),
        f && /* @__PURE__ */ o("div", { className: "sd-v3__box", children: [
          /* @__PURE__ */ o("p", { className: "sd-v3__kicker", children: [
            "Flows that cross a boundary (",
            k.length,
            ")"
          ] }),
          /* @__PURE__ */ o("ul", { children: [
            k.map((e, i) => /* @__PURE__ */ o("li", { children: [
              /* @__PURE__ */ o("strong", { children: [
                _(e.f.from),
                " → ",
                _(e.f.to)
              ] }),
              " ",
              e.f.what,
              ": ",
              T(e.a),
              " to ",
              T(e.b),
              ".",
              e.outsideText ? " Outside text comes in here; it is checked at the line." : ""
            ] }, i)),
            !k.length && /* @__PURE__ */ t("li", { children: "No flow crosses a boundary." })
          ] })
        ] })
      ] })
    ] })
  ] });
}
export {
  te as ArchitectureDiagram,
  m as BLOCK_KINDS,
  P as boundaryCrossings
};
//# sourceMappingURL=Architecture.js.map
