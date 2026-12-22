import { jsx as c, jsxs as g, Fragment as A } from "react/jsx-runtime";
import { forwardRef as I, useState as D, useRef as w, isValidElement as H, cloneElement as U, useEffect as W } from "react";
import { createPortal as V } from "react-dom";
import { I as M } from "./icons-CT_oB0DN.js";
import { a as z, u as k, b as G, e as X, c as y, i as J } from "./utils-DHSPp2Zo.js";
import "./words-TLrjDgDv.js";
import { A as S } from "./display-words-eqk-tFbk.js";
const P = 16, C = 8, K = 160;
function Q(t, s, n = ["below", "above", "right", "left"]) {
  for (const e of n) if (t[e] >= (e === "below" || e === "above" ? s.height : s.width)) return e;
  return n[0];
}
function Y(t, s, n, e = P) {
  return t < e || s + 2 * e > n ? e - t : t + s > n - e ? n - e - (t + s) : 0;
}
function Z(t) {
  const s = t > 0 ? Math.ceil(t / C) : Math.floor(t / C);
  return Math.max(-K, Math.min(K, s * C)) || 0;
}
function ee(t, s, n = []) {
  z(() => {
    const e = t.current;
    if (!s || !e || typeof window > "u") return;
    e.removeAttribute("data-sd-dx");
    const a = e.getBoundingClientRect();
    if (!a.width) return;
    const r = Z(Y(a.left, a.width, document.documentElement.clientWidth || window.innerWidth));
    r && e.setAttribute("data-sd-dx", String(r));
  }, [s, ...n]);
}
const te = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
function ne(t, s) {
  for (const n of [t, s])
    J(n) && console.warn(`signal-desk-ui: name dialog buttons by what happens ("Keep it" / "Remove"), not "${n}".`);
}
let x = 0;
const _ = [];
function se(t) {
  if (!t) return {};
  const s = {}, n = (e) => {
    const a = t.closest(`[${e}]`);
    if (a && a !== document.documentElement) {
      const r = a.getAttribute(e);
      r && (s[e] = r);
    }
  };
  return n("data-theme"), n("data-contrast"), n("data-density"), n("lang"), n("dir"), s;
}
function oe(t, s, n, e) {
  const a = w(null), r = w(null), m = w(null), u = w(null);
  return W(() => {
    var p;
    if (!t) return;
    const o = Symbol("sd-modal");
    u.current = o, _.push(o);
    const f = !n;
    return f && (x += 1, x === 1 && document.documentElement.classList.add("sd-lock")), e && (m.current = document.activeElement, (p = r.current) == null || p.focus()), () => {
      const b = _.lastIndexOf(o);
      if (b >= 0 && _.splice(b, 1), u.current === o && (u.current = null), f && (x = Math.max(0, x - 1), x === 0 && document.documentElement.classList.remove("sd-lock")), e) {
        const h = m.current;
        h && typeof h.focus == "function" && h.focus();
      }
    };
  }, [t, n, e]), { box: a, safe: r, onKeyDown: (o) => {
    if (o.key === "Escape") {
      if (_.length > 0 && _[_.length - 1] !== u.current) return;
      o.stopPropagation(), s();
      return;
    }
    if (o.key !== "Tab" || !a.current) return;
    const f = Array.from(a.current.querySelectorAll(te));
    if (!f.length) return;
    const p = f[0], b = f[f.length - 1];
    o.shiftKey && document.activeElement === p ? (o.preventDefault(), b.focus()) : !o.shiftKey && document.activeElement === b && (o.preventDefault(), p.focus());
  } };
}
function j({ variant: t, open: s, title: n, children: e, keepLabel: a, confirmLabel: r, onKeep: m, onConfirm: u, tone: d = "destructive", contained: o = !1, autoFocus: f = !0, className: p, boxRef: b }) {
  ne(a, r);
  const h = k(void 0, t), { box: $, safe: i, onKeyDown: l } = oe(s, m, o, f), v = G($, b), N = w(null), [R, F] = D({});
  if (W(() => {
    if (!s || o) return;
    const E = se(N.current);
    F((q) => ["data-theme", "data-contrast", "data-density", "lang", "dir"].every((B) => q[B] === E[B]) ? q : E);
  }, [s, o]), !s) return null;
  const T = /* @__PURE__ */ c("button", { ref: i, type: "button", className: y("sd-btn sd-btn--secondary", t === "sheet" && "sd-btn--block sd-btn--lg"), onClick: m, children: a }), L = /* @__PURE__ */ c("button", { type: "button", className: y("sd-btn", d === "destructive" ? "sd-btn--destructive" : "sd-btn--primary", t === "sheet" && "sd-btn--block sd-btn--lg"), onClick: u, children: r }), O = /* @__PURE__ */ c(
    "div",
    {
      ...o ? void 0 : R,
      className: y("sd-scrim", t === "sheet" && "sd-scrim--sheet", o && "sd-scrim--contained"),
      onMouseDown: (E) => {
        E.target === E.currentTarget && m();
      },
      children: /* @__PURE__ */ g(
        "div",
        {
          ref: v,
          className: y(t === "sheet" ? "sd-sheet" : "sd-dialog", p),
          role: "dialog",
          "aria-modal": "true",
          "aria-labelledby": `${h}-t`,
          "aria-describedby": e ? `${h}-d` : void 0,
          onKeyDown: l,
          children: [
            t === "sheet" && /* @__PURE__ */ c("span", { className: "sd-sheet__handle", "aria-hidden": "true" }),
            /* @__PURE__ */ c("h2", { className: "sd-dialog__title", id: `${h}-t`, children: n }),
            e && /* @__PURE__ */ c("div", { className: "sd-dialog__text", id: `${h}-d`, children: e }),
            /* @__PURE__ */ c("div", { className: "sd-dialog__actions", children: t === "sheet" ? /* @__PURE__ */ g(A, { children: [
              L,
              T
            ] }) : /* @__PURE__ */ g(A, { children: [
              T,
              L
            ] }) })
          ]
        }
      )
    }
  );
  return o || typeof document > "u" ? O : /* @__PURE__ */ g(A, { children: [
    /* @__PURE__ */ c("span", { ref: N, hidden: !0 }),
    V(O, document.body)
  ] });
}
const me = I(function(s, n) {
  return /* @__PURE__ */ c(j, { variant: "dialog", ...s, boxRef: n });
}), he = I(function(s, n) {
  return /* @__PURE__ */ c(j, { variant: "sheet", ...s, boxRef: n });
}), pe = I(function({ content: s, children: n, forceOpen: e, className: a }, r) {
  const m = k(void 0, "tip"), [u, d] = D(!1), o = e || u, f = w(null), [p, b] = D(!1);
  z(() => {
    const l = f.current;
    if (!o || !(l != null && l.parentElement) || typeof window > "u") return;
    const v = l.parentElement.getBoundingClientRect(), N = l.getBoundingClientRect().height;
    if (!N) return;
    const R = N + 10 + P;
    b(Q({ above: v.top, below: window.innerHeight - v.bottom, right: 0, left: 0 }, { height: R, width: 1 / 0 }, ["above", "below"]) === "below");
  }, [o]), ee(f, o, [p]);
  const h = H(n), $ = G(h ? X(n) : void 0, r), i = h ? U(n, r ? { "aria-describedby": m, ref: $ } : { "aria-describedby": m }) : n;
  return /* @__PURE__ */ g(
    "span",
    {
      className: y("sd-tipwrap", a),
      onMouseEnter: () => d(!0),
      onMouseLeave: () => d(!1),
      onFocus: () => d(!0),
      onBlur: () => d(!1),
      onKeyDown: (l) => {
        l.key === "Escape" && d(!1);
      },
      children: [
        i,
        /* @__PURE__ */ c("span", { ref: f, className: y("sd-tip", o && "is-open", p && "is-below"), role: "tooltip", id: m, children: s })
      ]
    }
  );
});
function be({ summary: t, openSummary: s, children: n, defaultOpen: e, className: a }) {
  const [r, m] = D(!!e);
  return /* @__PURE__ */ g("details", { className: y("sd-details", a), open: e, onToggle: (u) => m(u.currentTarget.open), children: [
    /* @__PURE__ */ g("summary", { className: "sd-details__summary", children: [
      /* @__PURE__ */ c("span", { className: "sd-disc sd-disc--sm", children: /* @__PURE__ */ c(M, { name: r ? "chevronDown" : "chevronRight", size: 16 }) }),
      r && s ? s : t
    ] }),
    /* @__PURE__ */ c("div", { className: "sd-details__body", children: n })
  ] });
}
function ge({ items: t, multiple: s = !0, defaultOpen: n = [], headingLevel: e = 3, label: a, showStatus: r, className: m }) {
  const u = k(void 0, "acc"), [d, o] = D(n), f = `h${e}`, p = (i) => {
    const l = d.includes(i);
    o(l ? d.filter((v) => v !== i) : s ? [...d, i] : [i]);
  }, b = t.length, h = d.length === 0 ? S.allClosed : d.length === 1 ? S.openOf(t.findIndex((i) => i.id === d[0]) + 1, b) : S.openMany(d.length, b);
  return /* @__PURE__ */ g(A, { children: [
    /* @__PURE__ */ c(a ? "section" : "div", { className: y("sd-acc", m), "aria-label": a, children: t.map((i) => {
      const l = d.includes(i.id);
      return /* @__PURE__ */ g("div", { className: "sd-acc__item", children: [
        /* @__PURE__ */ c(f, { className: "sd-acc__h", children: /* @__PURE__ */ g(
          "button",
          {
            type: "button",
            className: y("sd-acc__q", l && "is-on"),
            id: `${u}-${i.id}-q`,
            "aria-expanded": l,
            "aria-controls": `${u}-${i.id}-a`,
            onClick: () => p(i.id),
            children: [
              /* @__PURE__ */ c("span", { children: i.title }),
              /* @__PURE__ */ c("span", { className: "sd-acc__pm", "aria-hidden": "true", children: /* @__PURE__ */ c(M, { name: l ? "minus" : "plus", size: 16 }) })
            ]
          }
        ) }),
        /* @__PURE__ */ c("div", { className: "sd-acc__a", id: `${u}-${i.id}-a`, role: "region", "aria-labelledby": `${u}-${i.id}-q`, hidden: !l, children: i.content })
      ] }, i.id);
    }) }),
    r && /* @__PURE__ */ c("p", { className: "sd-acc__status", "aria-live": "polite", children: h })
  ] });
}
function ye({ question: t, label: s = S.statesLabel, className: n }) {
  return /* @__PURE__ */ c("div", { className: y("sd-acc-states", n), role: "group", "aria-label": s, children: ["default", "hover", "focus", "open"].map((e) => /* @__PURE__ */ g("div", { className: "sd-acc-states__one", children: [
    /* @__PURE__ */ g("button", { type: "button", className: y("sd-acc__q", "sd-acc-states__q", e === "open" && "is-on"), "data-force": e === "hover" || e === "focus" ? e : void 0, "aria-expanded": e === "open", tabIndex: -1, children: [
      t,
      /* @__PURE__ */ c("span", { className: "sd-acc__pm", "aria-hidden": "true", children: /* @__PURE__ */ c(M, { name: e === "open" ? "minus" : "plus", size: 16 }) })
    ] }),
    /* @__PURE__ */ c("span", { className: "sd-acc-states__w", children: S.states[e] })
  ] }, e)) });
}
export {
  ge as A,
  me as D,
  he as S,
  pe as T,
  be as a,
  ye as b,
  Q as p,
  ee as u
};
//# sourceMappingURL=Overlays2-KrhuzRLJ.js.map
