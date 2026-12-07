import { jsxs as s, jsx as e, Fragment as ae } from "react/jsx-runtime";
import { forwardRef as V, useState as z, useRef as P, useEffect as se, createElement as W } from "react";
import { I as g } from "./icons-CT_oB0DN.js";
import { u as L, c as N, a as ne } from "./utils-DHSPp2Zo.js";
import { g as I, F as E } from "./words-TLrjDgDv.js";
import { G as K, F as le } from "./Status-CWRjdk7G.js";
const pe = V(function({ tabs: n, label: d, value: c, defaultValue: r, onChange: l, className: o }, m) {
  var h;
  const v = L(void 0, "tabs"), [_, k] = z(r ?? ((h = n[0]) == null ? void 0 : h.id)), b = c ?? _, i = P([]), t = (u) => {
    c === void 0 && k(u), l == null || l(u);
  }, f = (u, w) => {
    var S;
    const y = n.length, $ = { ArrowRight: (w + 1) % y, ArrowLeft: (w - 1 + y) % y, Home: 0, End: y - 1 }[u.key];
    $ !== void 0 && (u.preventDefault(), (S = i.current[$]) == null || S.focus(), t(n[$].id));
  }, p = n.find((u) => u.id === b) ?? n[0];
  return /* @__PURE__ */ s("div", { ref: m, className: N("sd-tabs", o), children: [
    /* @__PURE__ */ e("div", { className: "sd-tabs__list", role: "tablist", "aria-label": d, children: n.map((u, w) => {
      const y = u.id === p.id;
      return /* @__PURE__ */ e(
        "button",
        {
          ref: ($) => {
            i.current[w] = $;
          },
          type: "button",
          role: "tab",
          id: `${v}-tab-${u.id}`,
          "aria-selected": y,
          "aria-controls": `${v}-panel`,
          tabIndex: y ? 0 : -1,
          className: N("sd-tab", y && "is-on"),
          onClick: () => t(u.id),
          onKeyDown: ($) => f($, w),
          children: u.label
        },
        u.id
      );
    }) }),
    /* @__PURE__ */ e("div", { className: "sd-tabs__panel", role: "tabpanel", id: `${v}-panel`, "aria-labelledby": `${v}-tab-${p.id}`, tabIndex: 0, children: p.content })
  ] });
}), de = 24;
function Ne(a) {
  const { label: n, options: d, className: c } = a, [r, l] = z(
    () => a.multiple ? a.defaultValue ?? [] : a.defaultValue !== void 0 ? [a.defaultValue] : []
  ), o = a.value === void 0 ? r : a.multiple ? a.value : [a.value], m = (i) => {
    var t, f;
    a.value === void 0 && l(i), a.multiple ? (t = a.onChange) == null || t.call(a, i) : (f = a.onChange) == null || f.call(a, i[0]);
  }, v = (i) => {
    a.multiple ? m(o.includes(i) ? o.filter((t) => t !== i) : [...o, i]) : m([i]);
  }, _ = o.length, [k, b] = a.multiple && a.countNoun || ["filter", "filters"];
  return /* @__PURE__ */ s("div", { className: N("sd-chipset", c), children: [
    /* @__PURE__ */ e("div", { className: N("sd-chips", a.solid && "sd-chips--solid"), role: "group", "aria-label": n, children: d.map((i) => {
      const t = o.includes(i.value);
      return /* @__PURE__ */ s("button", { type: "button", className: N("sd-chip", t && "is-on"), "aria-pressed": t, title: i.label.length > de ? i.label : void 0, onClick: () => v(i.value), children: [
        t && /* @__PURE__ */ e(g, { name: "check", size: 16 }),
        /* @__PURE__ */ e("span", { className: "sd-chip__label", children: i.label })
      ] }, i.value);
    }) }),
    a.multiple && a.showCount !== !1 && /* @__PURE__ */ s("div", { className: "sd-chips__count", "aria-live": "polite", children: [
      /* @__PURE__ */ e("span", { className: "sd-chips__n", children: _ === 0 ? `No ${k} filter on` : _ === 1 ? `1 ${k} selected` : `${_} ${b} selected` }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--quiet sd-btn--sm", disabled: _ === 0, onClick: () => m([]), children: "Clear all" })
    ] })
  ] });
}
function be({ children: a, onRemove: n, className: d }) {
  return /* @__PURE__ */ s("button", { type: "button", className: N("sd-chip", "sd-chip--remove", d), "aria-label": `Remove filter: ${a}`, onClick: n, children: [
    a,
    /* @__PURE__ */ e(g, { name: "close" })
  ] });
}
function re(a, n) {
  if (n <= 7) return Array.from({ length: n }, (r, l) => l + 1);
  const d = /* @__PURE__ */ new Set([1, n, a - 1, a, a + 1]), c = [];
  for (let r = 1; r <= n; r++)
    d.has(r) ? c.push(r) : c[c.length - 1] !== "gap" && c.push("gap");
  return c;
}
function ve({ page: a, pageCount: n, onChange: d, label: c = "Pages", className: r }) {
  return /* @__PURE__ */ s("nav", { className: N("sd-pages", r), "aria-label": c, children: [
    /* @__PURE__ */ s("button", { type: "button", className: "sd-page", "aria-label": "Previous page", disabled: a <= 1, onClick: () => d(a - 1), children: [
      /* @__PURE__ */ e(g, { name: "chevronLeft", size: 16 }),
      "Prev"
    ] }),
    re(a, n).map(
      (l, o) => l === "gap" ? /* @__PURE__ */ e("span", { className: "sd-page__gap", "aria-hidden": "true", children: "…" }, `g${o}`) : /* @__PURE__ */ e(
        "button",
        {
          type: "button",
          className: N("sd-page", l === a && "is-on"),
          "aria-current": l === a ? "page" : void 0,
          "aria-label": `Page ${l}`,
          onClick: () => d(l),
          children: l
        },
        l
      )
    ),
    /* @__PURE__ */ s("button", { type: "button", className: "sd-page", "aria-label": "Next page", disabled: a >= n, onClick: () => d(a + 1), children: [
      "Next",
      /* @__PURE__ */ e(g, { name: "chevronRight", size: 16 })
    ] }),
    /* @__PURE__ */ s("span", { className: "sd-pages__text", children: [
      "Page ",
      a,
      " of ",
      n
    ] })
  ] });
}
function ke({ items: a, label: n = "Breadcrumb", layout: d, className: c }) {
  const r = [...a].reverse().find((l, o) => o > 0 && l.href);
  return /* @__PURE__ */ s("nav", { className: N("sd-crumbs", d === "phone" && "sd-crumbs--phone", c), "aria-label": n, children: [
    /* @__PURE__ */ e("ol", { className: "sd-crumbs__full", children: a.map((l, o) => {
      const m = o === a.length - 1;
      return /* @__PURE__ */ s("li", { className: N(m && "sd-crumbs__here"), "aria-current": m ? "page" : void 0, children: [
        !m && l.href ? /* @__PURE__ */ e("a", { href: l.href, children: l.label }) : l.label,
        !m && /* @__PURE__ */ e("span", { className: "sd-crumbs__sep", "aria-hidden": "true", children: "/" })
      ] }, o);
    }) }),
    r && /* @__PURE__ */ s("a", { className: "sd-crumbs__back", href: r.href, children: [
      /* @__PURE__ */ e(g, { name: "chevronLeft", size: 16 }),
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("span", { className: "sd-vh", children: "Back to " }),
        r.label
      ] })
    ] })
  ] });
}
function ce({ name: a, href: n }) {
  return /* @__PURE__ */ s("a", { className: "sd-wordmark", href: n, children: [
    /* @__PURE__ */ e("span", { className: "sd-wordmark__dot", children: /* @__PURE__ */ e(g, { name: "pulse", size: 16 }) }),
    a
  ] });
}
function U({ search: a, id: n, block: d }) {
  const c = (r) => {
    var o;
    r.preventDefault();
    const l = new FormData(r.currentTarget).get("q");
    (o = a.onSubmit) == null || o.call(a, String(l ?? ""));
  };
  return /* @__PURE__ */ s("form", { role: "search", className: N("sd-hsearch", d && "sd-hsearch--block"), onSubmit: c, children: [
    /* @__PURE__ */ e("label", { className: "sd-vh", htmlFor: n, children: a.label }),
    /* @__PURE__ */ e(g, { name: "search" }),
    /* @__PURE__ */ e("input", { className: "sd-hsearch__input", id: n, name: "q", type: "search", placeholder: a.placeholder ?? a.label })
  ] });
}
function ge({ name: a = "Signal Desk", homeHref: n = "#top", links: d, search: c, action: r, tag: l, menuLabels: o = { open: "Open menu", close: "Close menu" }, menuNote: m = "Research notes, not advice.", layout: v, onNavigate: _, className: k }) {
  const [b, i] = z(!1), t = L(void 0, "hdr"), f = P(null), p = P(null);
  return se(() => {
    var u, w;
    if (!b) return;
    (w = (u = p.current) == null ? void 0 : u.querySelector("a,button,input")) == null || w.focus();
    const h = (y) => {
      var $;
      y.key === "Escape" && (i(!1), ($ = f.current) == null || $.focus());
    };
    return document.addEventListener("keydown", h), () => document.removeEventListener("keydown", h);
  }, [b]), /* @__PURE__ */ s("header", { className: N("sd-header", b && "is-open", v === "phone" && "sd-header--phone", k), children: [
    /* @__PURE__ */ s("div", { className: "sd-header__bar", children: [
      /* @__PURE__ */ e(ce, { name: a, href: n }),
      l && /* @__PURE__ */ e("span", { className: "sd-header__tag", children: l }),
      v !== "phone" && /* @__PURE__ */ e("nav", { className: "sd-header__nav", "aria-label": "Main", children: d.map((h, u) => /* @__PURE__ */ e("a", { className: N("sd-navlink", h.current && "is-current"), href: h.href, "aria-current": h.current ? "page" : void 0, "data-force": h.force, tabIndex: h.force ? -1 : void 0, onClick: _ && ((w) => _(u, w)), children: h.label }, `${h.href}-${u}`)) }),
      /* @__PURE__ */ e("span", { className: "sd-header__space" }),
      c && /* @__PURE__ */ e("span", { className: "sd-header__wide", children: /* @__PURE__ */ e(U, { search: c, id: `${t}-s` }) }),
      r && /* @__PURE__ */ e("a", { className: "sd-btn sd-btn--primary sd-header__wide", href: r.href, children: r.label }),
      /* @__PURE__ */ e(
        "button",
        {
          ref: f,
          type: "button",
          className: "sd-ibtn sd-header__menu",
          "aria-label": b ? o.close : o.open,
          "aria-expanded": b,
          "aria-controls": `${t}-menu`,
          onClick: () => i(!b),
          children: /* @__PURE__ */ e(g, { name: b ? "close" : "menu", size: 22 })
        }
      )
    ] }),
    /* @__PURE__ */ s("nav", { ref: p, className: "sd-header__panel", id: `${t}-menu`, "aria-label": "Main, phone", hidden: !b, children: [
      /* @__PURE__ */ e("div", { className: "sd-header__plinks", children: d.map((h, u) => /* @__PURE__ */ s("a", { className: N("sd-plink", h.current && "is-current"), href: h.href, "aria-current": h.current ? "page" : void 0, onClick: (w) => {
        i(!1), _ == null || _(u, w);
      }, children: [
        h.label,
        /* @__PURE__ */ e(g, { name: "chevronRight" })
      ] }, `${h.href}-${u}`)) }),
      c && /* @__PURE__ */ e(U, { search: c, id: `${t}-ps`, block: !0 }),
      r && /* @__PURE__ */ e("a", { className: "sd-btn sd-btn--primary sd-btn--block", href: r.href, children: r.label }),
      m && /* @__PURE__ */ e("p", { className: "sd-header__note", children: m })
    ] })
  ] });
}
function we({
  name: a = "Signal Desk",
  homeHref: n = "#top",
  description: d,
  statusNote: c = "Research notes, not advice",
  columns: r,
  provenance: l,
  backToTopHref: o = "#top",
  layout: m,
  className: v
}) {
  const _ = L(void 0, "ftr"), [k, b] = z(() => r.map((t, f) => f === 0)), i = (t, f) => /* @__PURE__ */ e("ul", { className: "sd-footer__links", id: f, children: t.links.map((p, h) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ e("a", { className: "sd-footer__link", href: p.href, "aria-current": p.current ? "page" : void 0, children: p.label }) }, `${p.href}-${h}`)) });
  return /* @__PURE__ */ s("footer", { className: N("sd-footer", m === "phone" && "sd-footer--phone", v), children: [
    /* @__PURE__ */ s("div", { className: "sd-footer__top", children: [
      /* @__PURE__ */ s("div", { className: "sd-footer__id", children: [
        /* @__PURE__ */ s("a", { className: "sd-wordmark sd-wordmark--dark", href: n, children: [
          /* @__PURE__ */ e("span", { className: "sd-wordmark__dot", children: /* @__PURE__ */ e(g, { name: "pulse", size: 16 }) }),
          a
        ] }),
        d && /* @__PURE__ */ e("p", { className: "sd-footer__desc", children: d })
      ] }),
      c && /* @__PURE__ */ s("span", { className: "sd-footer__status", children: [
        /* @__PURE__ */ e(g, { name: "info", size: 16 }),
        c
      ] })
    ] }),
    m !== "phone" && /* @__PURE__ */ e("nav", { className: "sd-footer__cols", "aria-label": "Footer", children: r.map((t) => /* @__PURE__ */ s("div", { className: "sd-footer__col", children: [
      /* @__PURE__ */ e("h2", { className: "sd-footer__heading", children: t.heading }),
      i(t)
    ] }, t.heading)) }),
    /* @__PURE__ */ e("nav", { className: "sd-footer__fold", "aria-label": "Footer, phone", children: r.map((t, f) => /* @__PURE__ */ s("div", { className: "sd-footer__section", children: [
      /* @__PURE__ */ e("h2", { className: "sd-footer__fh", children: /* @__PURE__ */ s(
        "button",
        {
          type: "button",
          className: "sd-footer__acc",
          "aria-expanded": k[f],
          "aria-controls": `${_}-${f}`,
          onClick: () => b(k.map((p, h) => h === f ? !p : p)),
          children: [
            t.heading,
            /* @__PURE__ */ e(g, { name: k[f] ? "chevronUp" : "chevronDown", size: 20 })
          ]
        }
      ) }),
      /* @__PURE__ */ e("div", { hidden: !k[f], children: i(t, `${_}-${f}`) })
    ] }, t.heading)) }),
    /* @__PURE__ */ s("div", { className: "sd-footer__base", children: [
      l,
      /* @__PURE__ */ s("a", { className: "sd-footer__top-link", href: o, children: [
        /* @__PURE__ */ e(g, { name: "arrowUp", size: 16 }),
        "Back to top"
      ] })
    ] })
  ] });
}
function j() {
  return /* @__PURE__ */ s("span", { className: "sd-card__selected", children: [
    /* @__PURE__ */ e(g, { name: "check", size: 16 }),
    "Selected"
  ] });
}
const ye = V(function({ title: n, children: d, href: c, cta: r, selected: l, headingLevel: o = 2, number: m, icon: v, chips: _, note: k, kicker: b, drawn: i, className: t, ...f }, p) {
  return /* @__PURE__ */ s("article", { ref: p, className: N("sd-card", c && "sd-card--link", l && "is-selected", i && "sd-card--drawn", t), ...f, children: [
    l && /* @__PURE__ */ e(j, {}),
    (m !== void 0 || v) && /* @__PURE__ */ s("div", { className: "sd-card__marks", "aria-hidden": "true", children: [
      m !== void 0 && /* @__PURE__ */ e("span", { className: "sd-card__num", children: m }),
      v && /* @__PURE__ */ e("span", { className: "sd-card__icon", children: /* @__PURE__ */ e(g, { name: v, size: 20 }) })
    ] }),
    b && /* @__PURE__ */ e("p", { className: "sd-card__kicker", children: b }),
    W(
      `h${o}`,
      { className: "sd-card__title" },
      c ? /* @__PURE__ */ e("a", { className: "sd-card__link", href: c, "aria-current": l ? "true" : void 0, children: n }) : n
    ),
    d && /* @__PURE__ */ e("div", { className: "sd-card__body", children: d }),
    _ && _.length > 0 && /* @__PURE__ */ e("ul", { className: "sd-card__chips", "aria-label": "What sits under it", children: _.map((h) => /* @__PURE__ */ e("li", { className: "sd-card__chip", children: h }, h)) }),
    k && /* @__PURE__ */ e("p", { className: "sd-card__note", role: "status", children: k }),
    r && /* @__PURE__ */ e("span", { className: "sd-card__cta", "aria-hidden": "true", children: r })
  ] });
}), ie = 80;
function $e({
  area: a,
  icon: n,
  title: d,
  mark: c,
  tag: r,
  href: l,
  cta: o = "Open the finding",
  selected: m,
  headingLevel: v = 2,
  source: _,
  date: k,
  owner: b,
  gaps: i,
  viewer: t = "reader",
  variant: f = "figure",
  figure: p,
  measures: h,
  scale: u,
  doesNotEstablish: w,
  number: y,
  figureInTitle: $,
  line: S,
  className: J,
  ...H
}) {
  const [R, Q] = z(!1), [X, Y] = z(!1), T = P(null), A = L(void 0, "fcard"), x = typeof d == "string" && d.length > ie;
  if (ne(() => {
    const C = T.current;
    !x || R || !C || !C.clientHeight || Y(C.scrollHeight <= C.clientHeight + 1);
  }, [x, R, d]), _ === null && t === "reader") return null;
  const Z = _ !== void 0 || k !== void 0 || b !== void 0, D = (C, F, ee) => F === void 0 ? null : /* @__PURE__ */ s("span", { className: "sd-card__slot", children: [
    /* @__PURE__ */ s("span", { className: "sd-card__slotlabel", children: [
      C,
      ":"
    ] }),
    " ",
    F === null ? /* @__PURE__ */ e(K, { kind: ee }) : F
  ] }), M = W(
    `h${v}`,
    { className: N("sd-card__title", x && !R && "is-clamped"), ref: T, id: A },
    /* @__PURE__ */ e("a", { className: "sd-card__link", href: l, "aria-current": m ? "true" : void 0, children: d })
  ), O = x && !X && /* @__PURE__ */ e("button", { type: "button", className: "sd-card__full sd-card__raise", "aria-expanded": R, "aria-controls": A, onClick: () => Q(!R), children: R ? I.closeFullTitle : I.fullTitle }), B = Z && /* @__PURE__ */ s("p", { className: "sd-card__slots", children: [
    D(I.source, _, "noSource"),
    D(I.testDate, k, (i == null ? void 0 : i.date) ?? "notChecked"),
    D(I.owner, b, (i == null ? void 0 : i.owner) ?? "notRecorded")
  ] }), q = /* @__PURE__ */ s("div", { className: "sd-card__top", children: [
    /* @__PURE__ */ s("span", { className: "sd-card__area", children: [
      n && /* @__PURE__ */ e("span", { className: "sd-disc sd-disc--md", children: n }),
      /* @__PURE__ */ s("span", { className: "sd-label", children: [
        a,
        y !== void 0 && /* @__PURE__ */ s(ae, { children: [
          " · ",
          E.findingN(y)
        ] })
      ] })
    ] }),
    m && /* @__PURE__ */ e(j, {})
  ] }), G = N("sd-card", "sd-card--link", "sd-card--finding", f === "figure" && "sd-card--figure", m && "is-selected", _ === null && "is-held", J);
  if (f === "figure") {
    const C = p == null, F = !C && ($ ?? (typeof d == "string" && typeof p == "string" && d.includes(p)));
    return /* @__PURE__ */ s("article", { className: G, ...H, children: [
      q,
      C ? /* @__PURE__ */ e("span", { className: "sd-card__nofig", children: /* @__PURE__ */ e(K, { kind: "notStated", children: E.noFigure }) }) : F ? null : /* @__PURE__ */ e("span", { className: "sd-card__fig", children: p }),
      h && /* @__PURE__ */ e("span", { className: N("sd-card__measures", F && "is-lead"), children: h }),
      u ? /* @__PURE__ */ e(le, { size: "card", ...u }) : c && /* @__PURE__ */ e("div", { className: "sd-card__mark", children: c }),
      /* @__PURE__ */ e("div", { className: "sd-card__tag", children: r }),
      M,
      O,
      B,
      w && /* @__PURE__ */ s("p", { className: "sd-card__limit", children: [
        /* @__PURE__ */ e("span", { className: "sd-card__limitlabel", children: E.doesNotEstablish }),
        w
      ] })
    ] });
  }
  return /* @__PURE__ */ s("article", { className: G, ...H, children: [
    q,
    M,
    O,
    S && /* @__PURE__ */ e("p", { className: "sd-card__line", children: S }),
    c && /* @__PURE__ */ e("div", { className: "sd-card__mark", children: c }),
    /* @__PURE__ */ e("div", { className: "sd-card__tag", children: r }),
    B,
    o !== null && /* @__PURE__ */ s("span", { className: "sd-card__cta", "aria-hidden": "true", children: [
      o,
      /* @__PURE__ */ e(g, { name: "arrowRight", size: 16 })
    ] })
  ] });
}
function Ce({ icon: a, title: n, href: d, meta: c, action: r, current: l, className: o, ...m }) {
  return /* @__PURE__ */ s("div", { className: N("sd-row", l && "is-selected", o), ...m, children: [
    l && /* @__PURE__ */ e(g, { name: "check", size: 16, className: "sd-row__tick" }),
    a && /* @__PURE__ */ e("span", { className: "sd-disc sd-disc--md", children: a }),
    /* @__PURE__ */ s("span", { className: "sd-row__text", children: [
      /* @__PURE__ */ e("a", { className: "sd-row__title", href: d, "aria-current": l ? "page" : void 0, children: n }),
      c && /* @__PURE__ */ e("span", { className: "sd-row__meta", children: c })
    ] }),
    r
  ] });
}
function Re({ children: a, label: n, className: d }) {
  return /* @__PURE__ */ e("div", { className: N("sd-rows", d), role: "list", "aria-label": n, children: te(a) });
}
function te(a) {
  return (Array.isArray(a) ? a : [a]).map((n, d) => /* @__PURE__ */ e("div", { role: "listitem", children: n }, d));
}
export {
  ke as B,
  Ne as C,
  $e as F,
  ge as H,
  Ce as L,
  ve as P,
  be as R,
  pe as T,
  ye as a,
  we as b,
  Re as c
};
//# sourceMappingURL=Cards-BaUXtZse.js.map
