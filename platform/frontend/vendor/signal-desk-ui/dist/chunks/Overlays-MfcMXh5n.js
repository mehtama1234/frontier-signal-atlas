import { jsxs as i, jsx as n } from "react/jsx-runtime";
import { forwardRef as M, useState as K, useRef as $, useEffect as R } from "react";
import { I as S } from "./icons-CT_oB0DN.js";
import { u as T, b as O, a as H, c as N } from "./utils-DHSPp2Zo.js";
import { S as q } from "./Status-CWRjdk7G.js";
import { b as C, c as P } from "./display-words-eqk-tFbk.js";
import { p as z, u as B } from "./Overlays2-KrhuzRLJ.js";
const J = M(function({ label: d, title: s, children: b, side: p, defaultOpen: u = !1, triggerLabel: _, tag: v, closeLabel: a = C.closeNote, className: t }, g) {
  const l = T(void 0, "pop"), [m, h] = K(u), E = $(!1), [y, A] = K(p ?? "below"), f = $(null), c = O(f, g), e = $(null), r = (o = !0) => {
    var w;
    h(!1), o && ((w = f.current) == null || w.focus());
  };
  return H(() => {
    if (!m || p || !f.current || typeof window > "u") return;
    const o = f.current.getBoundingClientRect();
    A(z({ below: window.innerHeight - o.bottom, above: o.top, right: window.innerWidth - o.right, left: o.left }, { height: 180, width: 232 }));
  }, [m, p]), B(e, m && (y === "below" || y === "above") && typeof window < "u" && window.innerWidth >= 600, [y]), R(() => {
    var w;
    if (!m) return;
    E.current && ((w = e.current) == null || w.focus());
    const o = (x) => {
      var k, I;
      !((k = e.current) != null && k.contains(x.target)) && !((I = f.current) != null && I.contains(x.target)) && r(!1);
    };
    return document.addEventListener("mousedown", o), () => document.removeEventListener("mousedown", o);
  }, [m]), /* @__PURE__ */ i("span", { className: N("sd-pop", t), children: [
    /* @__PURE__ */ n("button", { ref: c, type: "button", className: N("sd-pop__trig", _ && "is-icon"), "aria-label": _, "aria-expanded": m, "aria-controls": `${l}-b`, onClick: () => {
      E.current = !0, m ? r() : h(!0);
    }, children: d }),
    m && /* @__PURE__ */ i("div", { ref: e, id: `${l}-b`, role: "dialog", "aria-labelledby": v ? void 0 : `${l}-t`, "aria-label": v ? s : void 0, tabIndex: -1, className: N("sd-pop__body", `is-${y}`), onKeyDown: (o) => {
      o.key === "Escape" && (o.stopPropagation(), r());
    }, children: [
      /* @__PURE__ */ n("span", { className: "sd-pop__arrow", "aria-hidden": "true" }),
      v ? /* @__PURE__ */ n(q, { kind: v, children: s }) : /* @__PURE__ */ n("p", { className: "sd-pop__t", id: `${l}-t`, children: s }),
      /* @__PURE__ */ n("div", { className: "sd-pop__c", children: b }),
      a !== !1 && /* @__PURE__ */ n("button", { type: "button", className: "sd-btn sd-btn--quiet sd-btn--sm", onClick: () => r(), children: /* @__PURE__ */ n("span", { className: "sd-btn__label", children: a }) })
    ] })
  ] });
}), Q = M(function({ href: d, children: s, card: b, className: p }, u) {
  const _ = T(void 0, "hc"), [v, a] = K(!1), t = $(void 0), g = $(null);
  B(g, v);
  const l = () => {
    t.current && clearTimeout(t.current);
  };
  return R(() => l, []), /* @__PURE__ */ i("span", { className: N("sd-hcard", p), onMouseEnter: () => {
    l(), t.current = setTimeout(() => a(!0), 300);
  }, onMouseLeave: () => {
    l(), a(!1);
  }, children: [
    /* @__PURE__ */ n("a", { ref: u, href: d, "aria-describedby": v ? `${_}-c` : void 0, onFocus: () => a(!0), onBlur: () => a(!1), onKeyDown: (m) => {
      m.key === "Escape" && a(!1);
    }, children: s }),
    v && /* @__PURE__ */ n("span", { ref: g, className: "sd-hcard__card", id: `${_}-c`, role: "tooltip", children: b })
  ] });
}), X = M(function({ open: d, onClose: s, title: b, side: p = "right", closeLabel: u, children: _, contained: v, closeIconLabel: a, autoFocus: t = !0, className: g }, l) {
  const m = T(void 0, "dr"), h = $(null), E = O(h, l), y = $(null);
  if (R(() => {
    var f, c;
    if (!(!d || !t))
      return y.current = document.activeElement, (c = (f = h.current) == null ? void 0 : f.querySelector("button")) == null || c.focus(), () => {
        var e, r;
        (r = (e = y.current) == null ? void 0 : e.focus) == null || r.call(e);
      };
  }, [d, t]), !d) return null;
  const A = (f) => {
    if (f.key === "Escape") {
      f.stopPropagation(), s();
      return;
    }
    if (f.key !== "Tab" || !h.current) return;
    const c = [...h.current.querySelectorAll("a[href],button:not([disabled]),input,select,textarea")], e = c[0], r = c[c.length - 1];
    f.shiftKey && document.activeElement === e ? (f.preventDefault(), r == null || r.focus()) : !f.shiftKey && document.activeElement === r && (f.preventDefault(), e == null || e.focus());
  };
  return /* @__PURE__ */ n("div", { className: N("sd-drawer-scrim", v && "is-contained"), onMouseDown: (f) => {
    f.target === f.currentTarget && s();
  }, children: /* @__PURE__ */ i("div", { ref: E, className: N("sd-drawer", `is-${p}`, g), role: "dialog", "aria-modal": "true", "aria-labelledby": `${m}-t`, onKeyDown: A, children: [
    /* @__PURE__ */ i("div", { className: "sd-drawer__head", children: [
      /* @__PURE__ */ n("h2", { className: "sd-drawer__t", id: `${m}-t`, children: b }),
      a ? /* @__PURE__ */ n("button", { type: "button", className: "sd-drawer__x", "aria-label": a, onClick: s, children: /* @__PURE__ */ n(S, { name: "close" }) }) : /* @__PURE__ */ i("button", { type: "button", className: "sd-btn sd-btn--secondary sd-btn--sm", onClick: s, children: [
        /* @__PURE__ */ n(S, { name: p === "right" ? "arrowRight" : "chevronLeft" }),
        /* @__PURE__ */ n("span", { className: "sd-btn__label", children: u })
      ] })
    ] }),
    /* @__PURE__ */ n("div", { className: "sd-drawer__body", children: _ }),
    a && /* @__PURE__ */ n("button", { type: "button", className: "sd-btn sd-btn--secondary sd-drawer__foot", onClick: s, children: /* @__PURE__ */ n("span", { className: "sd-btn__label", children: u }) })
  ] }) });
});
function Z({ className: D }) {
  const d = (s, b, p, u, _ = !1) => /* @__PURE__ */ i("g", { children: [
    /* @__PURE__ */ n("rect", { className: _ ? "sd-place__first" : "sd-place__alt", x: b, y: p, width: u, height: "22", rx: "3" }),
    /* @__PURE__ */ n("text", { x: b + u / 2, y: p + 15, children: s })
  ] }, s);
  return /* @__PURE__ */ i("div", { className: N("sd-place", D), children: [
    /* @__PURE__ */ i("svg", { width: "130", height: "118", viewBox: "0 0 130 118", role: "img", "aria-label": C.placementAria, children: [
      /* @__PURE__ */ n("rect", { className: "sd-place__screen", x: "1", y: "1", width: "128", height: "116", rx: "4" }),
      /* @__PURE__ */ n("rect", { className: "sd-place__safe", x: "9", y: "9", width: "112", height: "100" }),
      /* @__PURE__ */ n("rect", { className: "sd-place__trig", x: "55", y: "49", width: "20", height: "20", rx: "3" }),
      d(1, 45, 76, 40, !0),
      d(2, 45, 20, 40),
      d(3, 82, 48, 32),
      d(4, 16, 48, 32)
    ] }),
    /* @__PURE__ */ n("ol", { className: "sd-place__list", children: C.placement.map((s) => /* @__PURE__ */ n("li", { children: s }, s)) })
  ] });
}
const ee = M(function({ open: d, onClose: s, label: b, actions: p, closeLabel: u, contained: _, className: v }, a) {
  const t = $(null), g = O(t, a);
  return R(() => {
    var l, m;
    d && ((m = (l = t.current) == null ? void 0 : l.querySelector("button")) == null || m.focus());
  }, [d]), /* @__PURE__ */ i("div", { className: N("sd-msheet", _ && "is-contained", d && "is-open", v), hidden: !d, children: [
    /* @__PURE__ */ n("div", { className: "sd-msheet__scrim", "aria-hidden": "true", onClick: s }),
    /* @__PURE__ */ i("div", { ref: g, className: "sd-msheet__box", role: "dialog", "aria-modal": "true", "aria-label": b, onKeyDown: (l) => {
      l.key === "Escape" && (l.stopPropagation(), s());
    }, children: [
      /* @__PURE__ */ n("span", { className: "sd-msheet__handle", "aria-hidden": "true" }),
      p.map((l) => /* @__PURE__ */ n("button", { type: "button", className: "sd-msheet__item", onClick: () => {
        var m;
        (m = l.run) == null || m.call(l), s();
      }, children: l.label }, l.label)),
      /* @__PURE__ */ n("button", { type: "button", className: "sd-btn sd-btn--secondary sd-btn--block", onClick: s, children: /* @__PURE__ */ n("span", { className: "sd-btn__label", children: u }) })
    ] })
  ] });
}), ne = M(function({ label: d, items: s, defaultOpen: b, say: p, closedNote: u, className: _ }, v) {
  var f;
  const a = T(void 0, "mbar"), [t, g] = K(() => {
    const c = s.findIndex((e) => e.label === b);
    return c < 0 ? null : c;
  }), l = $([]), m = $([]), h = (c, e) => {
    const r = (o) => {
      var w;
      c.preventDefault(), (w = l.current[(o + s.length) % s.length]) == null || w.focus();
    };
    c.key === "ArrowRight" ? r(e + 1) : c.key === "ArrowLeft" ? r(e - 1) : c.key === "ArrowDown" && s[e].panel ? (c.preventDefault(), g(e), setTimeout(() => {
      var o, w;
      return (w = (o = m.current[e]) == null ? void 0 : o.querySelector("a,button")) == null ? void 0 : w.focus();
    })) : c.key === "Escape" && g(null);
  }, E = (c, e) => /* @__PURE__ */ n("div", { ref: (r) => {
    m.current[e] = r;
  }, id: `${a}-${e}`, role: c.wide ? "region" : void 0, "aria-label": c.wide ? c.label : void 0, className: N("sd-mbar__panel", c.wide && "is-wide"), onKeyDown: (r) => {
    var o;
    r.key === "Escape" && (g(null), (o = l.current[e]) == null || o.focus());
  }, children: c.panel }), y = t !== null && ((f = s[t]) == null ? void 0 : f.wide), A = s.some((c) => c.wide);
  return /* @__PURE__ */ i("nav", { ref: v, "aria-label": d, className: N("sd-mbar", _), children: [
    /* @__PURE__ */ i("ul", { className: N("sd-mbar__list", p && "has-say"), children: [
      s.map((c, e) => /* @__PURE__ */ i("li", { className: "sd-mbar__li", children: [
        c.panel ? /* @__PURE__ */ i("button", { ref: (r) => {
          l.current[e] = r;
        }, type: "button", className: N("sd-mbar__top", t === e && "is-open", c.current && "is-current"), "aria-expanded": t === e, "aria-controls": `${a}-${e}`, onClick: () => g(t === e ? null : e), onKeyDown: (r) => h(r, e), children: [
          c.label,
          /* @__PURE__ */ n(S, { name: t === e ? "chevronUp" : "chevronDown", size: 16 })
        ] }) : /* @__PURE__ */ n("a", { ref: (r) => {
          l.current[e] = r;
        }, href: c.href, className: N("sd-mbar__top", c.current && "is-current"), "aria-current": c.current ? "page" : void 0, onKeyDown: (r) => h(r, e), children: c.label }),
        c.panel && !c.wide && t === e && E(c, e)
      ] }, c.label)),
      p && /* @__PURE__ */ n("li", { className: "sd-mbar__say", children: p(t === null ? null : s[t].label) })
    ] }),
    A && /* @__PURE__ */ n("div", { className: "sd-mbar__below", children: y ? E(s[t], t) : u && /* @__PURE__ */ n("p", { className: "sd-mbar__closed", children: u }) })
  ] });
}), ae = M(function({ label: d, items: s, current: b, defaultOpen: p = [], onPick: u, className: _ }, v) {
  var c;
  const [a, t] = K(p), [g, l] = K(b ?? ((c = s[0]) == null ? void 0 : c.id) ?? ""), m = $({}), h = [], E = (e, r) => e.forEach((o) => {
    h.push({ it: o, parent: r }), o.children && a.includes(o.id) && E(o.children, o.id);
  });
  E(s, null);
  const y = (e) => {
    var r;
    l(e), (r = m.current[e]) == null || r.focus();
  }, A = (e, r, o) => {
    const w = h.findIndex((k) => k.it.id === r.id), x = e.key;
    ["ArrowDown", "ArrowUp", "ArrowRight", "ArrowLeft", "Home", "End"].includes(x) && (e.preventDefault(), x === "ArrowDown" && h[w + 1] ? y(h[w + 1].it.id) : x === "ArrowUp" && h[w - 1] ? y(h[w - 1].it.id) : x === "Home" ? y(h[0].it.id) : x === "End" ? y(h[h.length - 1].it.id) : x === "ArrowRight" && r.children ? a.includes(r.id) ? y(r.children[0].id) : t([...a, r.id]) : x === "ArrowLeft" && (r.children && a.includes(r.id) ? t(a.filter((k) => k !== r.id)) : o && y(o)));
  }, f = (e, r, o) => {
    const w = a.includes(e.id), x = { ref: (k) => {
      m.current[e.id] = k;
    }, role: "treeitem", tabIndex: g === e.id ? 0 : -1, "aria-level": o, "aria-expanded": e.children ? w : void 0, "aria-current": e.id === b ? "page" : void 0, onKeyDown: (k) => A(k, e, r), onFocus: () => l(e.id), className: N("sd-ntree__row", e.id === b && "is-current") };
    return /* @__PURE__ */ i("li", { role: "none", children: [
      e.children ? /* @__PURE__ */ i("span", { ...x, onClick: () => t(w ? a.filter((k) => k !== e.id) : [...a, e.id]), children: [
        /* @__PURE__ */ n(S, { name: w ? "chevronDown" : "chevronRight", size: 16 }),
        e.label,
        e.note && /* @__PURE__ */ n("span", { className: "sd-ntree__note", children: e.note })
      ] }) : /* @__PURE__ */ i("a", { ...x, href: e.href ?? "#", onClick: u ? () => u(e.id) : void 0, children: [
        e.label,
        e.note && /* @__PURE__ */ n("span", { className: "sd-ntree__note", children: e.note })
      ] }),
      e.children && w && /* @__PURE__ */ n("ul", { role: "group", className: "sd-ntree__kids", children: e.children.map((k) => f(k, e.id, o + 1)) })
    ] }, e.id);
  };
  return /* @__PURE__ */ n("ul", { ref: v, role: "tree", "aria-label": d, className: N("sd-ntree", _), children: s.map((e) => f(e, null, 1)) });
}), L = { done: "Done", current: "Now", next: "To come", error: "Needs a fix" };
function re({ label: D, steps: d, words: s, className: b }) {
  var v;
  const p = { ...L, ...s }, u = Math.max(0, d.findIndex((a) => a.state === "current" || a.state === "error")), _ = /* @__PURE__ */ n("ol", { className: "sd-steptrack__list", "aria-label": D, children: d.map((a, t) => /* @__PURE__ */ i("li", { className: N("sd-steptrack__step", `is-${a.state}`), "aria-current": t === u ? "step" : void 0, children: [
    /* @__PURE__ */ n("span", { className: "sd-steptrack__mark", "aria-hidden": "true", children: a.state === "done" ? /* @__PURE__ */ n(S, { name: "check", size: 16 }) : a.state === "error" ? /* @__PURE__ */ n(S, { name: "alert", size: 16 }) : t + 1 }),
    /* @__PURE__ */ n("span", { className: "sd-steptrack__name", children: a.name }),
    /* @__PURE__ */ n("span", { className: "sd-steptrack__state", children: a.says ?? `${p[a.state]}${a.state === "error" && a.error ? `: ${a.error}` : ""}` })
  ] }, a.name)) });
  return /* @__PURE__ */ i("div", { className: N("sd-steptrack", b), children: [
    /* @__PURE__ */ n("div", { className: "sd-steptrack__wide", children: _ }),
    /* @__PURE__ */ i("details", { className: "sd-steptrack__phone", children: [
      /* @__PURE__ */ i("summary", { children: [
        "Step ",
        u + 1,
        " of ",
        d.length,
        " · ",
        (v = d[u]) == null ? void 0 : v.name
      ] }),
      _
    ] }),
    /* @__PURE__ */ n("svg", { className: "sd-steptrack__bar", width: "100%", height: "6", "aria-hidden": "true", focusable: "false", children: d.map((a, t) => /* @__PURE__ */ n("rect", { className: N("sd-steptrack__seg", `is-${a.state}`), x: `${t / d.length * 100}%`, width: `${100 / d.length - 1}%`, y: "0", height: "6" }, a.name)) })
  ] });
}
function se({ areas: D, allLabel: d, allHref: s, note: b, className: p }) {
  return /* @__PURE__ */ i("div", { className: N("sd-mega", p), children: [
    D.map((u) => /* @__PURE__ */ i("div", { className: "sd-mega__col", children: [
      /* @__PURE__ */ i("h3", { className: "sd-mega__h", children: [
        /* @__PURE__ */ n("span", { className: "sd-disc sd-disc--sm", children: /* @__PURE__ */ n(S, { name: u.icon, size: 18 }) }),
        /* @__PURE__ */ n("a", { href: u.href, children: u.name })
      ] }),
      /* @__PURE__ */ n("span", { className: "sd-mega__count", children: u.count }),
      u.links.map((_) => /* @__PURE__ */ n("a", { className: "sd-mega__link", href: _.href, children: _.label }, _.label))
    ] }, u.name)),
    /* @__PURE__ */ i("div", { className: "sd-mega__foot", children: [
      b && /* @__PURE__ */ n("span", { className: "sd-mega__count", children: b }),
      /* @__PURE__ */ n("a", { className: "sd-mega__all", href: s, children: d })
    ] })
  ] });
}
const ce = M(function({ brand: d, label: s, groups: b, footer: p, defaultOpen: u = !1, children: _, className: v }, a) {
  const [t, g] = K(u);
  return /* @__PURE__ */ i("div", { ref: a, className: N("sd-phnav", v), children: [
    /* @__PURE__ */ i("div", { className: "sd-phnav__bar", children: [
      /* @__PURE__ */ n("span", { className: "sd-phnav__brand", children: d }),
      /* @__PURE__ */ i("button", { type: "button", className: N("sd-btn sd-btn--secondary", t && "is-on"), "aria-expanded": t, onClick: () => g(!t), children: [
        /* @__PURE__ */ n(S, { name: t ? "close" : "menu" }),
        /* @__PURE__ */ n("span", { className: "sd-btn__label", children: t ? P.closeMenu : P.menu })
      ] })
    ] }),
    t ? /* @__PURE__ */ n("nav", { "aria-label": s, className: "sd-phnav__list", children: b.map((l, m) => /* @__PURE__ */ i("div", { className: "sd-phnav__group", children: [
      l.label && /* @__PURE__ */ n("span", { className: "sd-phnav__gl", children: l.label }),
      l.links.map((h) => /* @__PURE__ */ i("a", { className: N("sd-ntree__row", h.current && "is-current"), href: h.href, "aria-current": h.current ? "page" : void 0, children: [
        h.label,
        h.note && /* @__PURE__ */ n("span", { className: "sd-ntree__note", children: h.note })
      ] }, h.label))
    ] }, m)) }) : /* @__PURE__ */ n("div", { className: "sd-phnav__page", children: _ }),
    p && /* @__PURE__ */ n("div", { className: "sd-phnav__foot", children: p })
  ] });
});
export {
  X as D,
  Q as H,
  se as M,
  ce as P,
  ae as S,
  ne as a,
  ee as b,
  Z as c,
  J as d,
  re as e
};
//# sourceMappingURL=Overlays-MfcMXh5n.js.map
