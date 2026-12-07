import { jsxs as o, jsx as t, Fragment as M } from "react/jsx-runtime";
import { useState as $, useEffect as W } from "react";
import { S as g } from "./Status-CWRjdk7G.js";
import { S as k } from "./parts-DyFCF6pI.js";
import { I as v } from "./icons-CT_oB0DN.js";
import { c as N, u as L } from "./utils-DHSPp2Zo.js";
import { P } from "./IconButton-D1ZMSfvC.js";
/* empty css                  */
import "./words-TLrjDgDv.js";
import { D as _ } from "./display-words-eqk-tFbk.js";
import { u as D, b as I } from "./hooks-PCHJpgDi.js";
import { L as x } from "./layout-words-CWQNl6Mu.js";
function w(e) {
  const n = e.per ?? 1, s = e.count / n, i = (h) => h === 1 ? e.unit[0] : e.unit[1], c = e.icon ? `${s === 1 ? "icon" : "icons"}` : `${s === 1 ? "cell" : "cells"}`, a = n === 1 ? `drawn as ${s} ${c}, one per ${e.unit[0]}` : `drawn as ${s} ${c}, one per ${n} ${i(n)}`;
  return e.whole ? `${e.count} of ${e.whole.total} ${e.title}, ${a}. The ${e.whole.total - e.count} ${e.whole.restLabel} are drawn in outline.` : `${e.count} ${e.title}, ${a} in rows of 10. There is no whole, so there are no empty cells.`;
}
function A(e) {
  var i;
  const n = e.per ?? 1, s = (c) => {
    throw new P("Waffle", c);
  };
  (!Number.isInteger(e.count) || e.count < 0) && s(`"${e.title}" must be a whole count from zero.`), (!Number.isInteger(n) || n < 1) && s(`"${e.title}": one cell must stand for a whole number of ${e.unit[1]}.`), e.count % n && s(`"${e.title}": ${e.count} does not divide by ${n}. A part-filled cell is never drawn; pick a unit that divides the count exactly.`), e.whole && (e.whole.total < e.count && s(`"${e.title}": the whole (${e.whole.total}) is smaller than the count (${e.count}).`), e.whole.total % n && s(`"${e.title}": the whole (${e.whole.total}) does not divide by ${n}.`)), e.icon && (((i = e.whole) == null ? void 0 : i.total) ?? e.count) / n > 50 && s(`"${e.title}": isotype icons are for 50 or fewer; use plain cells.`);
}
function O({ w: e, size: n = 14 }) {
  var l;
  const s = e.per ?? 1, i = e.count / s, c = (((l = e.whole) == null ? void 0 : l.total) ?? e.count) / s, a = c > 100 ? 30 : 10, h = (m) => Math.floor(m / 10) * 4, r = Math.max(2, Math.round(n / 5)), b = Math.ceil(c / a), u = Math.min(c, a) * (n + r) + h(Math.min(c, a) - 1), p = b * (n + r);
  return e.icon ? /* @__PURE__ */ t("div", { className: "sd-waffle__icons", role: "img", "aria-label": w(e), children: Array.from({ length: c }, (m, f) => /* @__PURE__ */ t("span", { className: N("sd-waffle__icon", f < i ? "is-filled" : "is-rest"), children: /* @__PURE__ */ t(v, { name: e.icon, size: n }) }, f)) }) : /* @__PURE__ */ t("svg", { className: "sd-waffle__grid", width: u, height: p, role: "img", "aria-label": w(e), children: Array.from({ length: c }, (m, f) => {
    const d = f % a * (n + r) + h(f % a), C = Math.floor(f / a) * (n + r), y = f < i;
    return /* @__PURE__ */ t("rect", { className: N("sd-waffle__cell", y && !e.outline ? "is-filled" : "is-outline", !y && "is-rest"), x: d + 0.75, y: C + 0.75, width: n - 1.5, height: n - 1.5 }, f);
  }) });
}
function S({ data: e, size: n, className: s }) {
  A(e);
  const i = e.per ?? 1;
  return /* @__PURE__ */ o("figure", { className: N("sd-waffle", s), children: [
    /* @__PURE__ */ o("figcaption", { className: "sd-waffle__head", children: [
      /* @__PURE__ */ t("span", { className: "sd-waffle__big", children: e.whole ? /* @__PURE__ */ o(M, { children: [
        e.count,
        " ",
        /* @__PURE__ */ o("span", { className: "sd-waffle__of", children: [
          "of ",
          e.whole.total
        ] })
      ] }) : e.count }),
      /* @__PURE__ */ t("span", { className: "sd-waffle__what", children: e.whole ? e.title : `${e.count === 1 ? e.unit[0] : e.unit[1]}${e.title.startsWith(e.unit[1]) ? e.title.slice(e.unit[1].length) : ` · ${e.title}`}` }),
      e.status && /* @__PURE__ */ t(g, { kind: e.status })
    ] }),
    i > 1 && /* @__PURE__ */ o("p", { className: "sd-waffle__per", children: [
      "1 cell = ",
      i,
      " ",
      e.unit[1],
      " · ",
      e.count / i,
      " cells"
    ] }),
    /* @__PURE__ */ t(O, { w: e, size: n ?? (e.icon ? 22 : 14) }),
    e.whole && /* @__PURE__ */ o("p", { className: "sd-waffle__key", children: [
      /* @__PURE__ */ t("span", { className: "sd-waffle__sw is-filled", "aria-hidden": "true" }),
      e.whole.countLabel ?? "Counted",
      ", ",
      e.count,
      " ",
      /* @__PURE__ */ t("span", { className: "sd-waffle__sw is-outline", "aria-hidden": "true" }),
      e.whole.restLabel[0].toUpperCase(),
      e.whole.restLabel.slice(1),
      ", ",
      e.whole.total - e.count,
      ", in outline"
    ] })
  ] });
}
function z({ title: e, items: n, pair: s, className: i }) {
  const c = L(void 0, "waffles"), [a, h] = $("pic"), [r, b] = $(0);
  if (s) for (const l of s.options) s.items.forEach((m, f) => A({ ...m, per: l[f] }));
  const u = s ? s.items.map((l, m) => ({ ...l, per: s.options[r][m], outline: m === 1 })) : null, p = [...n, ...u ?? []];
  return /* @__PURE__ */ o("section", { className: N("sd-waffles", i), "aria-labelledby": c, children: [
    /* @__PURE__ */ o("div", { className: "sd-waffles__head", children: [
      /* @__PURE__ */ t("h2", { className: "sd-waffles__title", id: c, children: e }),
      /* @__PURE__ */ t(k, { label: "View", value: a, onChange: (l) => h(l), options: [{ value: "pic", label: "Pictures" }, { value: "text", label: "Text equivalent" }] })
    ] }),
    a === "text" ? /* @__PURE__ */ o("ul", { className: "sd-waffles__text", children: [
      p.map((l) => /* @__PURE__ */ o("li", { children: [
        /* @__PURE__ */ t("span", { children: w(l) }),
        l.status && /* @__PURE__ */ t(g, { kind: l.status })
      ] }, l.title)),
      s && /* @__PURE__ */ t("li", { children: /* @__PURE__ */ o("span", { children: [
        s.items[0].unit[1][0].toUpperCase(),
        s.items[0].unit[1].slice(1),
        " and ",
        s.items[1].unit[1],
        " are different things, so cell counts across the two grids are not comparable."
      ] }) })
    ] }) : /* @__PURE__ */ o("div", { className: "sd-waffles__cards", children: [
      n.map((l) => /* @__PURE__ */ t("div", { className: "sd-waffles__card", children: /* @__PURE__ */ t(S, { data: l }) }, l.title)),
      s && u && /* @__PURE__ */ o("div", { className: "sd-waffles__card sd-waffles__card--pair", children: [
        /* @__PURE__ */ o("div", { className: "sd-waffles__pairhead", children: [
          /* @__PURE__ */ t("p", { className: "sd-waffles__kicker", children: "Two things · two grids" }),
          s.status && /* @__PURE__ */ t(g, { kind: s.status })
        ] }),
        /* @__PURE__ */ t(
          k,
          {
            label: "One cell is",
            value: String(r),
            onChange: (l) => b(Number(l)),
            options: s.options.map((l, m) => ({ value: String(m), label: `${l[0]} ${l[0] === 1 ? s.items[0].unit[0] : s.items[0].unit[1]} · ${l[1]} ${l[1] === 1 ? s.items[1].unit[0] : s.items[1].unit[1]}` }))
          }
        ),
        /* @__PURE__ */ t("div", { className: "sd-waffles__pair", children: u.map((l) => /* @__PURE__ */ t("div", { className: "sd-waffles__pairitem", children: /* @__PURE__ */ t(S, { data: l, size: l.count / (l.per ?? 1) > 200 ? 8 : 14 }) }, l.title)) }),
        /* @__PURE__ */ o("p", { className: "sd-waffles__note", children: [
          s.items[0].unit[1][0].toUpperCase(),
          s.items[0].unit[1].slice(1),
          " and ",
          s.items[1].unit[1],
          " are different things, so cell counts across the two grids are not comparable. The second grid is drawn in outline."
        ] })
      ] })
    ] })
  ] });
}
function J({ defaultDensity: e = "comfortable", defaultContrast: n = "normal", applyTo: s = "scope", children: i, zonesToggle: c = !0, onChange: a, className: h }) {
  const [r, b] = $(e), [u, p] = $(n), [l, m] = $(!1), f = L(void 0, "dopt");
  return W(() => {
    if (a == null || a({ density: r, contrast: u }), s !== "document" || typeof document > "u") return;
    const d = document.documentElement;
    d.setAttribute("data-density", r), u === "normal" ? d.removeAttribute("data-contrast") : d.setAttribute("data-contrast", u);
  }, [r, u, s]), /* @__PURE__ */ o("div", { className: N("sd-dopt", h), children: [
    /* @__PURE__ */ o("div", { className: "sd-dopt__ctl", children: [
      /* @__PURE__ */ o("fieldset", { className: "sd-dopt__fs", children: [
        /* @__PURE__ */ t("legend", { className: "sd-dopt__lg", children: _.density }),
        ["compact", "comfortable", "spacious"].map((d) => /* @__PURE__ */ o("label", { className: "sd-dopt__opt", children: [
          /* @__PURE__ */ t("input", { className: "sd-check__box sd-radio", type: "radio", name: `${f}-d`, checked: r === d, onChange: () => b(d) }),
          " ",
          _.densities[d]
        ] }, d)),
        /* @__PURE__ */ t("p", { className: "sd-dopt__hint", children: _.densityNote })
      ] }),
      /* @__PURE__ */ o("fieldset", { className: "sd-dopt__fs", children: [
        /* @__PURE__ */ t("legend", { className: "sd-dopt__lg", children: _.contrast }),
        ["normal", "more", "auto"].map((d) => /* @__PURE__ */ o("label", { className: "sd-dopt__opt", children: [
          /* @__PURE__ */ t("input", { className: "sd-check__box sd-radio", type: "radio", name: `${f}-c`, checked: u === d, onChange: () => p(d) }),
          " ",
          _.contrasts[d]
        ] }, d)),
        /* @__PURE__ */ t("p", { className: "sd-dopt__hint", children: _.contrastNote })
      ] }),
      c && s === "scope" && /* @__PURE__ */ o("label", { className: "sd-dopt__opt", children: [
        /* @__PURE__ */ t("input", { className: "sd-check__box", type: "checkbox", checked: l, onChange: (d) => m(d.target.checked) }),
        " ",
        _.showZones
      ] })
    ] }),
    s === "scope" && i && /* @__PURE__ */ t("div", { className: N("sd-dopt__preview", l && "sd-dopt__zones"), "data-density": r, "data-contrast": u === "normal" ? void 0 : u, "aria-label": _.preview(_.densities[r], _.contrasts[u]), role: "group", children: i })
  ] });
}
function K({ edge: e = "top", height: n = 44, label: s, children: i, className: c }) {
  return /* @__PURE__ */ t("div", { className: N("sd-sticky", `sd-sticky--${e}`, `sd-sticky--${n}`, c), role: s ? "region" : void 0, "aria-label": s, children: i });
}
function Q({ places: e, current: n, onPick: s, children: i, className: c }) {
  const [a, h] = $(!1), r = D(), b = r === "landscape" || r === "desktop", u = I(64), p = !b && u;
  return /* @__PURE__ */ o("div", { className: N("sd-places", b ? "is-rail" : "is-bar", p && "is-folded", a && "is-open", c), children: [
    /* @__PURE__ */ t("div", { className: "sd-places__main", children: i }),
    /* @__PURE__ */ o("nav", { className: N("sd-places__nav", !p && "sd-sticky--64"), "aria-label": "Places", children: [
      p && /* @__PURE__ */ o("button", { type: "button", className: "sd-places__menu", "aria-expanded": a, onClick: () => h(!a), children: [
        /* @__PURE__ */ t(v, { name: a ? "close" : "menu", size: 20 }),
        a ? x.closeMenu : x.menu
      ] }),
      (!p || a) && /* @__PURE__ */ t("ul", { className: "sd-places__list", children: e.map((l) => {
        const m = l.id === n;
        return /* @__PURE__ */ t("li", { children: /* @__PURE__ */ o("button", { type: "button", className: N("sd-places__i", m && "is-on"), "aria-current": m ? "page" : void 0, onClick: () => {
          s(l.id), h(!1);
        }, children: [
          /* @__PURE__ */ t("span", { className: "sd-places__disc", "aria-hidden": "true", children: /* @__PURE__ */ t(v, { name: l.icon, size: 20 }) }),
          /* @__PURE__ */ t("span", { className: "sd-places__l", children: l.label }),
          !!l.count && !m && /* @__PURE__ */ o("span", { className: "sd-places__n", children: [
            l.count,
            " new"
          ] })
        ] }) }, l.id);
      }) })
    ] })
  ] });
}
export {
  J as D,
  Q as P,
  K as S,
  S as W,
  z as a,
  w
};
//# sourceMappingURL=Responsive-BTetYQu5.js.map
