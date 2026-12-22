import { jsxs as i, jsx as e, Fragment as W } from "react/jsx-runtime";
import { forwardRef as j, useState as A, useRef as H, useEffect as re, useMemo as ze } from "react";
import { I as D } from "./icons-CT_oB0DN.js";
import { M as Ge, j as We, h as Ue, e as we, c as $e, k as je, S as Ve, n as He, f as Ye, l as te, m as Qe, b as Xe, o as Ze, p as Je, L as es, q as ss, F as as } from "./words-TLrjDgDv.js";
import { S as ne, G as ge, F as ls } from "./Status-CWRjdk7G.js";
import { B as ce, F as ae } from "./Button-CeTM4X5b.js";
import { S as Se } from "./ScrollFrame-CCLk9mps.js";
import { u as z, c as m, b as Ce, p as ie } from "./utils-DHSPp2Zo.js";
import { C as Ie, E as ns, T as Oe, a as is, b as ts } from "./Forms-CZrRuAZ7.js";
import "./Overlays-MfcMXh5n.js";
import { C as Y, a as V } from "./inputs-words-B55UeCEH.js";
import { L as J, a as Q, P as be, M as F, T as ds } from "./display-words-eqk-tFbk.js";
import { T as rs } from "./Overlays2-KrhuzRLJ.js";
import { G as qe } from "./agent-words-CPGkVVji.js";
import { a as Me, P as se, b as De, A as Te, c as cs } from "./IconButton-D1ZMSfvC.js";
/* empty css                  */
import { L as ye } from "./layout-words-CWQNl6Mu.js";
const U = {
  markLabel: "Suggestion from the assistant about this paragraph",
  suggestionLabel: "Suggestion from the assistant · check before using",
  dismiss: "Dismiss",
  dismissed: "Dismissed. The mark won’t come back for this paragraph.",
  undo: "Undo",
  askAbout: "Ask about this",
  chipStates: { default: "Default", hover: "Hover", focus: "Focus", asked: "Asked", none: "No sources" },
  markStates: { waiting: "Waiting", open: "Open", dismissed: "Dismissed" },
  inCopied: "In copied text:",
  copiedLabel: "[Generated, check before using]",
  neverPill: "Never a tag pill: tags are for evidence, and this is not evidence."
};
function xe({ at: n, text: s }) {
  const a = Math.round(s.length * 7.4 + 16);
  return /* @__PURE__ */ e("svg", { className: "sd-slider__bub", width: "100%", height: "26", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ i("svg", { x: `${n * 100}%`, y: "0", width: "1", height: "26", overflow: "visible", children: [
    /* @__PURE__ */ e("rect", { className: "sd-slider__bubbox", x: -a / 2, y: "0", width: a, height: "26", rx: "4" }),
    /* @__PURE__ */ e("text", { className: "sd-slider__bubtext", x: "0", y: "13", textAnchor: "middle", dominantBaseline: "central", children: s })
  ] }) });
}
const Ps = j(function({ label: s, value: a, min: l, max: t, step: d = 1, onChange: r, format: o = String, hint: c, disabled: h, valueInLabel: b, drawn: u, className: y }, k) {
  const g = z(void 0, "sl"), $ = (_) => Math.min(t, Math.max(l, _)), v = (a - l) / (t - l || 1);
  return u ? /* @__PURE__ */ i("div", { className: m("sd-slider", "sd-slider--drawn", h && "is-disabled", y), children: [
    /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: g, children: s }),
    c && /* @__PURE__ */ e("p", { className: "sd-field__hint", id: `${g}-h`, children: c }),
    /* @__PURE__ */ i("div", { className: "sd-slider__box", children: [
      /* @__PURE__ */ e(xe, { at: v, text: o(a) }),
      /* @__PURE__ */ e("svg", { className: "sd-slider__fill", width: "100%", height: "6", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-slider__bar", x: "0", y: "0", width: `${v * 100}%`, height: "6", rx: "3" }) }),
      /* @__PURE__ */ e(
        "input",
        {
          ref: k,
          id: g,
          className: "sd-slider__input",
          type: "range",
          min: l,
          max: t,
          step: d,
          value: a,
          disabled: h,
          "aria-valuetext": o(a),
          "aria-describedby": c ? `${g}-h` : void 0,
          onChange: (_) => r(Number(_.target.value))
        }
      )
    ] }),
    /* @__PURE__ */ i("div", { className: "sd-slider__ends", "aria-hidden": "true", children: [
      /* @__PURE__ */ e("span", { children: l }),
      /* @__PURE__ */ e("span", { children: t })
    ] })
  ] }) : /* @__PURE__ */ i("div", { className: m("sd-slider", h && "is-disabled", y), children: [
    /* @__PURE__ */ i("div", { className: "sd-slider__head", children: [
      /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: g, children: b ? `${s}: ${o(a)}` : s }),
      !b && /* @__PURE__ */ e("output", { className: "sd-slider__value", htmlFor: g, "aria-live": "polite", children: o(a) })
    ] }),
    c && /* @__PURE__ */ e("p", { className: "sd-field__hint", id: `${g}-h`, children: c }),
    /* @__PURE__ */ i("div", { className: "sd-slider__row", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-slider__step", "aria-label": `Less: ${s}`, disabled: h || a <= l, onClick: () => r($(a - d)), children: /* @__PURE__ */ e(D, { name: "minus", size: 18 }) }),
      /* @__PURE__ */ e(
        "input",
        {
          ref: k,
          id: g,
          className: "sd-slider__input",
          type: "range",
          min: l,
          max: t,
          step: d,
          value: a,
          disabled: h,
          "aria-valuetext": o(a),
          "aria-describedby": c ? `${g}-h` : void 0,
          onChange: (_) => r(Number(_.target.value))
        }
      ),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-slider__step", "aria-label": `More: ${s}`, disabled: h || a >= t, onClick: () => r($(a + d)), children: /* @__PURE__ */ e(D, { name: "plus", size: 18 }) })
    ] }),
    /* @__PURE__ */ i("div", { className: "sd-slider__ends", "aria-hidden": "true", children: [
      /* @__PURE__ */ e("span", { children: o(l) }),
      /* @__PURE__ */ e("span", { children: o(t) })
    ] })
  ] });
}), zs = j(function({ label: s, value: [a, l], min: t, max: d, step: r = 1, onChange: o, format: c = String, thumbLabels: h = ["From", "To"], say: b, note: u, drawn: y, className: k }, g) {
  const $ = z(void 0, "rs"), v = d - t || 1, _ = a === l ? `${c(a)} only` : `${c(a)} to ${c(l)}`;
  return /* @__PURE__ */ i("fieldset", { ref: g, className: m("sd-krange", y && "sd-krange--drawn", k), children: [
    /* @__PURE__ */ e("legend", { className: "sd-field__label", children: s }),
    /* @__PURE__ */ e("p", { className: y ? "sd-vh" : "sd-slider__value", "aria-live": "polite", children: _ }),
    /* @__PURE__ */ i("div", { className: "sd-krange__track", children: [
      y && /* @__PURE__ */ i(W, { children: [
        /* @__PURE__ */ e(xe, { at: (a - t) / v, text: c(a) }),
        /* @__PURE__ */ e(xe, { at: (l - t) / v, text: c(l) })
      ] }),
      /* @__PURE__ */ e("svg", { className: "sd-krange__fill", width: "100%", height: "6", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-krange__bar", x: `${(a - t) / v * 100}%`, y: "0", width: `${(l - a) / v * 100}%`, height: "6" }) }),
      /* @__PURE__ */ e("label", { className: "sd-vh", htmlFor: `${$}-a`, children: h[0] }),
      /* @__PURE__ */ e("input", { id: `${$}-a`, className: "sd-krange__input", type: "range", min: t, max: d, step: r, value: a, "aria-valuetext": `From ${c(a)}`, onChange: (p) => o([Math.min(Number(p.target.value), l), l]) }),
      /* @__PURE__ */ e("label", { className: "sd-vh", htmlFor: `${$}-b`, children: h[1] }),
      /* @__PURE__ */ e("input", { id: `${$}-b`, className: "sd-krange__input", type: "range", min: t, max: d, step: r, value: l, "aria-valuetext": `To ${c(l)}`, onChange: (p) => o([a, Math.max(Number(p.target.value), a)]) })
    ] }),
    /* @__PURE__ */ i("div", { className: "sd-slider__ends", "aria-hidden": "true", children: [
      /* @__PURE__ */ e("span", { children: c(t) }),
      /* @__PURE__ */ e("span", { children: c(d) })
    ] }),
    b && /* @__PURE__ */ e("p", { className: "sd-field__hint", "aria-live": "polite", children: b(a, l) }),
    u && /* @__PURE__ */ e("p", { className: "sd-field__hint", children: u })
  ] });
}), Gs = j(function({ label: s, value: a, min: l, max: t, onChange: d, unit: r, hint: o, drawn: c, className: h }, b) {
  const u = z(void 0, "st"), y = ($) => `${$} ${$ === 1 ? r[0] : r[1]}`, k = a <= l, g = a >= t;
  return /* @__PURE__ */ i("div", { ref: b, className: m("sd-stepper", c && "sd-stepper--drawn", h), role: "group", "aria-labelledby": `${u}-l`, children: [
    /* @__PURE__ */ e("p", { className: "sd-field__label", id: `${u}-l`, children: s }),
    /* @__PURE__ */ i("div", { className: "sd-stepper__row", children: [
      /* @__PURE__ */ e("button", { type: "button", className: m("sd-stepper__btn", k && "is-limit"), "aria-label": `One ${r[0]} fewer`, "aria-disabled": k || void 0, onClick: () => !k && d(a - 1), children: /* @__PURE__ */ e(D, { name: "minus", size: 18 }) }),
      /* @__PURE__ */ e("output", { className: "sd-stepper__value", "aria-live": "polite", children: c ? a : y(a) }),
      /* @__PURE__ */ e("button", { type: "button", className: m("sd-stepper__btn", g && "is-limit"), "aria-label": `One ${r[0]} more`, "aria-disabled": g || void 0, onClick: () => !g && d(a + 1), children: /* @__PURE__ */ e(D, { name: "plus", size: 18 }) }),
      c && /* @__PURE__ */ e("span", { className: "sd-stepper__unit", "aria-hidden": "true", children: a === 1 ? r[0] : r[1] })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-field__hint", children: o && !g && !k ? o : g ? `Most allowed: ${y(t)}.` : k ? `Fewest allowed: ${y(l)}.` : `${l} to ${t} ${r[1]}.` })
  ] });
});
function Ws({ limitLabel: n = "One week fewer", className: s, drawn: a, part: l }) {
  return /* @__PURE__ */ i("div", { className: m("sd-slstates", a && "sd-slstates--drawn", s), children: [
    l !== "limit" && /* @__PURE__ */ i(W, { children: [
      a && /* @__PURE__ */ e("p", { className: "sd-field__label sd-slstates__title", children: "States" }),
      /* @__PURE__ */ e("div", { className: "sd-slstates__row", "aria-hidden": "true", children: ["hover", "focus", "disabled"].map((t) => /* @__PURE__ */ i("div", { className: "sd-slstates__one", children: [
        /* @__PURE__ */ e("span", { className: "sd-field__hint", children: t === "hover" ? "Hover" : t === "focus" ? "Focus" : "Disabled" }),
        /* @__PURE__ */ i("span", { className: `sd-slstates__track is-${t}`, children: [
          /* @__PURE__ */ e("span", { className: "sd-slstates__fill" }),
          /* @__PURE__ */ e("span", { className: "sd-slstates__thumb" })
        ] })
      ] }, t)) })
    ] }),
    l !== "tracks" && /* @__PURE__ */ i(W, { children: [
      /* @__PURE__ */ e("p", { className: "sd-field__label", children: "At the limit" }),
      a ? /* @__PURE__ */ i("div", { className: "sd-slstates__limit", children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-stepper__btn", "aria-label": n, tabIndex: -1, children: /* @__PURE__ */ e(D, { name: "minus", size: 18 }) }),
        /* @__PURE__ */ e("span", { className: "sd-stepper__value", "aria-hidden": "true", children: "8" }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-stepper__btn is-limit", "aria-label": "One week more", "aria-disabled": "true", tabIndex: -1, children: /* @__PURE__ */ e(D, { name: "plus", size: 18 }) }),
        /* @__PURE__ */ e("span", { className: "sd-field__hint", children: "Most allowed" })
      ] }) : /* @__PURE__ */ i("div", { className: "sd-slstates__limit", children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-stepper__btn is-limit", "aria-label": n, "aria-disabled": "true", tabIndex: -1, children: /* @__PURE__ */ e(D, { name: "minus", size: 18 }) }),
        /* @__PURE__ */ e("span", { className: "sd-field__hint", children: "Most allowed" })
      ] })
    ] })
  ] });
}
function fe(n, s) {
  const a = s ? n.toLowerCase().indexOf(s.trim().toLowerCase()) : -1;
  if (a < 0 || !s.trim()) return [n, "", ""];
  const l = s.trim().length;
  return [n.slice(0, a), n.slice(a, a + l), n.slice(a + l)];
}
function Ae({ label: n, q: s }) {
  const [a, l, t] = fe(n, s);
  return /* @__PURE__ */ i(W, { children: [
    a,
    l && /* @__PURE__ */ e("u", { className: "sd-combo__hit", children: l }),
    t
  ] });
}
const Us = j(function({ label: s, options: a, value: l = null, onChange: t, recent: d, emptyAction: r, state: o = "ready", onRetry: c, error: h, disabled: b, hint: u, initialQuery: y, defaultOpen: k = !1, noun: g, clearLabel: $, className: v }, _) {
  const p = z(void 0, "cb"), L = a.find((E) => E.value === l), [N, B] = A(y ?? (L == null ? void 0 : L.label) ?? ""), [M, f] = A(k), [w, C] = A(null), [S, I] = A(0), O = N.trim().toLowerCase(), P = O && N !== (L == null ? void 0 : L.label) ? a.filter((E) => `${E.label} ${E.hint ?? ""}`.toLowerCase().includes(O)) : a, T = M && o === "ready", q = (E) => {
    t(E.value), B(E.label), f(!1), C(E.label);
  }, Z = (E) => {
    E.key === "ArrowDown" ? (E.preventDefault(), M ? I((X) => Math.min(X + 1, P.length - 1)) : f(!0)) : E.key === "ArrowUp" ? (E.preventDefault(), I((X) => Math.max(X - 1, 0))) : E.key === "Enter" && T && P[S] ? (E.preventDefault(), q(P[S])) : E.key === "Escape" && (M ? f(!1) : (B(""), t(null)));
  }, ee = o === "searching" ? "Searching…" : o === "failed" || M && O && !P.length ? "" : g ? !M && w ? Y.chosen(w) : P.length ? Y.shown(P.length, a.length, g[1]) : "" : M ? `${P.length} ${P.length === 1 ? "match" : "matches"}` : "";
  return /* @__PURE__ */ i("div", { className: m("sd-combo", h && "is-error", v), children: [
    /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: p, children: s }),
    u && /* @__PURE__ */ e("p", { className: "sd-field__hint", id: `${p}-h`, children: u }),
    h && /* @__PURE__ */ e("p", { className: "sd-field__error", id: `${p}-e`, children: h }),
    /* @__PURE__ */ i("div", { className: "sd-combo__box", children: [
      /* @__PURE__ */ e(
        "input",
        {
          ref: _,
          id: p,
          className: "sd-input sd-combo__input",
          role: "combobox",
          "aria-expanded": T,
          "aria-controls": `${p}-l`,
          "aria-autocomplete": "list",
          autoComplete: "off",
          "aria-activedescendant": T && P[S] ? `${p}-o${S}` : void 0,
          "aria-invalid": h ? !0 : void 0,
          "aria-describedby": [u && `${p}-h`, h && `${p}-e`, `${p}-s`].filter(Boolean).join(" "),
          disabled: b,
          value: N,
          onChange: (E) => {
            B(E.target.value), f(!0), I(0);
          },
          onKeyDown: Z,
          onFocus: () => f(!0),
          onBlur: () => f(!1)
        }
      ),
      N && !b && /* @__PURE__ */ e("button", { type: "button", className: "sd-combo__clear", "aria-label": $ ?? `Clear ${s}`, onMouseDown: (E) => E.preventDefault(), onClick: () => {
        B(""), t(null);
      }, children: /* @__PURE__ */ e(D, { name: "close", size: 16 }) })
    ] }),
    /* @__PURE__ */ i("ul", { id: `${p}-l`, role: "listbox", "aria-label": s, className: "sd-combo__list", hidden: !T || !P.length && !(d && !N), children: [
      !N && d && /* @__PURE__ */ e("li", { role: "presentation", className: "sd-combo__group", children: d.label }),
      (!N && d ? d.items.map((E) => ({ value: E, label: E })) : P).map((E, X) => /* @__PURE__ */ i(
        "li",
        {
          id: `${p}-o${X}`,
          role: "option",
          "aria-selected": X === S,
          className: m("sd-combo__opt", X === S && "is-active", E.value === l && "is-chosen"),
          onMouseDown: (oe) => oe.preventDefault(),
          onClick: () => {
            !N && d ? (B(E.label), I(0)) : q(E);
          },
          children: [
            /* @__PURE__ */ e("span", { className: "sd-combo__t", children: /* @__PURE__ */ e(Ae, { label: E.label, q: N }) }),
            E.hint && /* @__PURE__ */ e("span", { className: "sd-combo__h", children: E.hint }),
            E.value === l && /* @__PURE__ */ e(D, { name: "check", size: 16 })
          ]
        },
        E.value
      ))
    ] }),
    /* @__PURE__ */ e("p", { id: `${p}-s`, className: "sd-combo__status", role: "status", children: ee }),
    M && O && o === "ready" && !P.length && /* @__PURE__ */ i("p", { className: "sd-combo__none", children: [
      g ? Y.noneFor(g[0], N.trim()) : /* @__PURE__ */ i(W, { children: [
        "No match for “",
        N.trim(),
        "”. Try one word"
      ] }),
      r ? ", or " : ".",
      r && /* @__PURE__ */ e("button", { type: "button", className: "sd-linkbtn", onMouseDown: (E) => E.preventDefault(), onClick: r.onClick, children: r.label.toLowerCase() }),
      r && "."
    ] }),
    o === "failed" && /* @__PURE__ */ i("p", { className: "sd-combo__fail", role: "alert", children: [
      "Couldn’t load the list. Your words are kept. ",
      c && /* @__PURE__ */ e("button", { type: "button", className: "sd-linkbtn", onClick: c, children: "Try again" })
    ] })
  ] });
}), js = j(function({ label: s, options: a, value: l, onChange: t, selectAll: d = !0, variant: r = "popup", labelNote: o, className: c }, h) {
  const b = z(void 0, "ms");
  if (r === "list") {
    const f = [...new Set(a.map((C) => C.group ?? ""))], w = (C) => {
      var S;
      return ((S = a.find((I) => I.value === C)) == null ? void 0 : S.label) ?? C;
    };
    return /* @__PURE__ */ i("div", { ref: h, className: m("sd-multi", "sd-multi--list", c), children: [
      /* @__PURE__ */ i("span", { className: "sd-field__label", id: `${b}-l`, children: [
        s,
        o && /* @__PURE__ */ i(W, { children: [
          " ",
          /* @__PURE__ */ e("span", { className: "sd-multi__note", children: o })
        ] })
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-multi__chips", role: "group", "aria-labelledby": `${b}-l`, children: l.length ? l.map((C) => /* @__PURE__ */ i("span", { className: "sd-chip", children: [
        w(C),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-multi__x", "aria-label": Y.remove(w(C)), onClick: () => t(l.filter((S) => S !== C)), children: /* @__PURE__ */ e(D, { name: "close", size: 16 }) })
      ] }, C)) : /* @__PURE__ */ e("span", { className: "sd-multi__none", children: Y.noneChosen }) }),
      /* @__PURE__ */ e("div", { className: "sd-multi__groups", children: f.map((C) => {
        const S = a.filter((O) => (O.group ?? "") === C), I = S.every((O) => l.includes(O.value));
        return /* @__PURE__ */ i("div", { role: "group", "aria-label": C || s, className: "sd-multi__lg", children: [
          /* @__PURE__ */ i("p", { className: "sd-multi__gh", children: [
            /* @__PURE__ */ e("span", { children: C }),
            d && /* @__PURE__ */ e("button", { type: "button", className: "sd-multi__all", onClick: () => t(I ? l.filter((O) => !S.some((P) => P.value === O)) : [.../* @__PURE__ */ new Set([...l, ...S.map((O) => O.value)])]), children: I ? Y.clearArea : Y.selectAllN(S.length) })
          ] }),
          /* @__PURE__ */ e("div", { className: "sd-multi__cks", children: S.map((O) => /* @__PURE__ */ i("label", { className: "sd-multi__ck", children: [
            /* @__PURE__ */ e("input", { type: "checkbox", className: "sd-check__box", checked: l.includes(O.value), onChange: () => t(l.includes(O.value) ? l.filter((P) => P !== O.value) : [...l, O.value]) }),
            O.label
          ] }, O.value)) })
        ] }, C);
      }) })
    ] });
  }
  const [u, y] = A(""), [k, g] = A(!1), [$, v] = A(0), _ = u.trim().toLowerCase(), p = a.filter((f) => !_ || f.label.toLowerCase().includes(_)), L = [...new Set(p.map((f) => f.group ?? ""))], N = (f) => t(l.includes(f) ? l.filter((w) => w !== f) : [...l, f]), B = (f) => {
    f.key === "ArrowDown" ? (f.preventDefault(), k ? v((w) => Math.min(w + 1, p.length - 1)) : g(!0)) : f.key === "ArrowUp" ? (f.preventDefault(), v((w) => Math.max(w - 1, 0))) : f.key === "Enter" && k && p[$] ? (f.preventDefault(), N(p[$].value)) : f.key === "Escape" ? g(!1) : f.key === "Backspace" && !u && l.length && t(l.slice(0, -1));
  }, M = (f) => {
    var w;
    return ((w = a.find((C) => C.value === f)) == null ? void 0 : w.label) ?? f;
  };
  return /* @__PURE__ */ i("div", { ref: h, className: m("sd-combo sd-multi", c), children: [
    /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: b, children: s }),
    /* @__PURE__ */ e("ul", { className: "sd-multi__chips", "aria-label": `Chosen: ${s}`, children: l.length ? l.map((f) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ i("button", { type: "button", className: "sd-chip sd-chip--remove", "aria-label": `Remove ${M(f)}`, onClick: () => t(l.filter((w) => w !== f)), children: [
      M(f),
      /* @__PURE__ */ e(D, { name: "close", size: 16 })
    ] }) }, f)) : /* @__PURE__ */ e("li", { className: "sd-multi__none", children: "None chosen yet" }) }),
    /* @__PURE__ */ e(
      "input",
      {
        id: b,
        className: "sd-input sd-combo__input",
        role: "combobox",
        "aria-expanded": k,
        "aria-controls": `${b}-l`,
        autoComplete: "off",
        "aria-activedescendant": k && p[$] ? `${b}-o${$}` : void 0,
        value: u,
        onChange: (f) => {
          y(f.target.value), g(!0), v(0);
        },
        onKeyDown: B,
        onFocus: () => g(!0),
        onBlur: () => g(!1)
      }
    ),
    /* @__PURE__ */ e("div", { className: "sd-combo__list", id: `${b}-l`, role: "listbox", "aria-multiselectable": "true", "aria-label": s, hidden: !k || !p.length, children: L.map((f) => {
      const w = p.filter((S) => (S.group ?? "") === f), C = w.every((S) => l.includes(S.value));
      return /* @__PURE__ */ i("ul", { role: "group", "aria-label": f || s, className: "sd-multi__grp", children: [
        f && /* @__PURE__ */ i("li", { role: "presentation", className: "sd-combo__group", children: [
          f,
          d && /* @__PURE__ */ e("button", { type: "button", tabIndex: -1, className: "sd-linkbtn", onMouseDown: (S) => S.preventDefault(), onClick: () => t(C ? l.filter((S) => !w.some((I) => I.value === S)) : [.../* @__PURE__ */ new Set([...l, ...w.map((S) => S.value)])]), children: C ? `Clear all in ${f}` : `Select all in ${f}` })
        ] }),
        w.map((S) => {
          const I = p.indexOf(S), O = l.includes(S.value);
          return /* @__PURE__ */ i("li", { id: `${b}-o${I}`, role: "option", "aria-selected": O, className: m("sd-combo__opt", I === $ && "is-active", O && "is-chosen"), onMouseDown: (P) => P.preventDefault(), onClick: () => N(S.value), children: [
            /* @__PURE__ */ e("span", { className: "sd-multi__box", "aria-hidden": "true", children: O && /* @__PURE__ */ e(D, { name: "check", size: 14 }) }),
            /* @__PURE__ */ e("span", { className: "sd-combo__t", children: /* @__PURE__ */ e(Ae, { label: S.label, q: u }) })
          ] }, S.value);
        })
      ] }, f);
    }) }),
    /* @__PURE__ */ e("p", { className: "sd-combo__status", role: "status", children: `${l.length} chosen` })
  ] });
});
function Vs({ results: n, searching: s, none: a, onRetry: l, initial: t = "results", className: d }) {
  const [r, o] = A(t), c = ["results", "searching", "none", "failed"];
  return /* @__PURE__ */ i("div", { className: m("sd-sstates", d), children: [
    /* @__PURE__ */ e("div", { role: "radiogroup", "aria-label": Y.showState, className: "sd-sstates__tabs", children: c.map((h) => /* @__PURE__ */ e("button", { type: "button", role: "radio", "aria-checked": r === h, className: m("sd-sstates__tab", r === h && "is-on"), onClick: () => o(h), children: Y.asyncTabs[h] }, h)) }),
    /* @__PURE__ */ i("div", { className: "sd-sstates__panel", "aria-live": "polite", "aria-busy": r === "searching", children: [
      r === "results" && /* @__PURE__ */ i(W, { children: [
        /* @__PURE__ */ e("span", { className: "sd-sstates__note", children: n.line }),
        n.items.map((h, b) => /* @__PURE__ */ e("span", { className: "sd-sstates__item", children: h }, b))
      ] }),
      r === "searching" && /* @__PURE__ */ i(W, { children: [
        /* @__PURE__ */ e("span", { className: "sd-sstates__note", children: s }),
        /* @__PURE__ */ e("span", { className: "sd-sstates__sk" }),
        /* @__PURE__ */ e("span", { className: "sd-sstates__sk" }),
        /* @__PURE__ */ e("span", { className: "sd-sstates__sk" })
      ] }),
      r === "none" && /* @__PURE__ */ e("div", { className: "sd-sstates__none", children: a }),
      r === "failed" && /* @__PURE__ */ i("div", { className: "sd-sstates__fail", children: [
        /* @__PURE__ */ i("span", { children: [
          /* @__PURE__ */ e("strong", { children: Y.failed }),
          " ",
          Y.wordsKept
        ] }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-sstates__tab", onClick: () => {
          o("searching"), l == null || l();
        }, children: Y.tryAgain })
      ] })
    ] })
  ] });
}
function Hs({ title: n, groups: s, value: a, onChange: l, searchLabel: t = "Search filters", placeholder: d, action: r = Y.showFiltered, headingLevel: o = 3, className: c }) {
  const h = z(void 0, "fs"), b = `h${o}`;
  return /* @__PURE__ */ i("div", { className: m("sd-fsheet", c), children: [
    /* @__PURE__ */ i("div", { className: "sd-fsheet__head", children: [
      /* @__PURE__ */ e(b, { className: "sd-fsheet__t", id: `${h}-h`, children: n }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-fsheet__q", onClick: () => l([]), children: Y.clearAll })
    ] }),
    /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: `${h}-q`, children: t }),
    /* @__PURE__ */ e("input", { id: `${h}-q`, className: "sd-input", type: "search", placeholder: d, autoComplete: "off" }),
    /* @__PURE__ */ e("div", { role: "listbox", "aria-multiselectable": "true", "aria-labelledby": `${h}-h`, className: "sd-fsheet__list", children: s.map((u, y) => /* @__PURE__ */ i("div", { role: "group", "aria-labelledby": `${h}-g${y}`, children: [
      /* @__PURE__ */ e("p", { className: "sd-fsheet__gh", id: `${h}-g${y}`, children: u.label }),
      u.options.map((k) => {
        const g = a.includes(k.value);
        return /* @__PURE__ */ i("button", { type: "button", role: "option", "aria-selected": g, className: m("sd-fsheet__opt", g && "is-on"), onClick: () => l(g ? a.filter(($) => $ !== k.value) : [...a, k.value]), children: [
          /* @__PURE__ */ e("span", { className: "sd-multi__box", "aria-hidden": "true", children: g && /* @__PURE__ */ e(D, { name: "check", size: 14 }) }),
          k.tag ? /* @__PURE__ */ e(ne, { kind: k.tag }) : k.label
        ] }, k.value);
      })
    ] }, u.label)) }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-fsheet__go", children: r(a.length) })
  ] });
}
function Ys({ label: n, placeholder: s, focusValue: a, disabledValue: l, errorLabel: t, errorValue: d, error: r, className: o }) {
  const c = (h, b, u) => /* @__PURE__ */ i("div", { className: "sd-fstates__one", children: [
    /* @__PURE__ */ e("span", { className: "sd-fstates__lab", children: Y.fieldStates[h] }),
    b,
    u
  ] }, h);
  return /* @__PURE__ */ i("div", { className: m("sd-fstates", o), role: "group", "aria-label": Y.fieldStatesLabel, children: [
    c("default", /* @__PURE__ */ e("input", { className: "sd-input", type: "text", "aria-label": `${n}, default`, placeholder: s })),
    c("hover", /* @__PURE__ */ e("input", { className: "sd-input", "data-force": "hover", type: "text", "aria-label": `${n}, hover`, placeholder: s })),
    c("focus", /* @__PURE__ */ e("input", { className: "sd-input", "data-force": "focus", type: "text", "aria-label": `${n}, focus`, defaultValue: a })),
    c("disabled", /* @__PURE__ */ e("input", { className: "sd-input", type: "text", "aria-label": `${n}, disabled`, defaultValue: l, disabled: !0 })),
    c("error", /* @__PURE__ */ e("input", { className: "sd-input", type: "text", "aria-label": `${t}, error`, "aria-invalid": "true", defaultValue: d }), /* @__PURE__ */ e("span", { className: "sd-fstates__err", children: r }))
  ] });
}
const Qs = j(function({ commands: s, buttonLabel: a = "Commands", closeLabel: l, contained: t, defaultOpen: d = !1, closeOnRun: r = !0, showClosedNote: o, className: c }, h) {
  const b = z(void 0, "pal"), [u, y] = A(d), k = H(d), [g, $] = A(""), [v, _] = A(0), [p, L] = A(""), N = H(null), B = Ce(N, h), M = H(null), f = g.trim().toLowerCase(), w = s.filter((T) => !f || `${T.group} ${T.label}`.toLowerCase().includes(f)), C = w[Math.min(v, w.length - 1)];
  re(() => {
    var T;
    u && !k.current && ((T = M.current) == null || T.focus()), k.current = !1;
  }, [u]);
  const S = () => {
    var T;
    y(!1), $(""), _(0), (T = N.current) == null || T.focus();
  }, I = (T) => {
    const q = T.run();
    L(typeof q == "string" ? q : `Done: ${T.label}.`), r && S();
  }, O = (T) => {
    if (T.key === "ArrowDown")
      T.preventDefault(), _((q) => Math.min(q + 1, w.length - 1));
    else if (T.key === "ArrowUp")
      T.preventDefault(), _((q) => Math.max(q - 1, 0));
    else if (T.key === "Enter" && C && T.target === M.current)
      T.preventDefault(), I(C);
    else if (T.key === "Escape")
      T.preventDefault(), S();
    else if (T.key === "Tab") {
      const q = [...T.currentTarget.querySelectorAll("input,button")], Z = q[0], ee = q[q.length - 1];
      T.shiftKey && document.activeElement === Z ? (T.preventDefault(), ee == null || ee.focus()) : !T.shiftKey && document.activeElement === ee && (T.preventDefault(), Z == null || Z.focus());
    }
  }, P = [...new Set(w.map((T) => T.group))];
  return /* @__PURE__ */ i("div", { className: m("sd-pal", t && "is-contained", c), children: [
    /* @__PURE__ */ i("button", { ref: B, type: "button", className: "sd-btn sd-btn--secondary", "aria-haspopup": "dialog", "aria-expanded": u, onClick: () => u ? S() : (L(""), y(!0)), children: [
      /* @__PURE__ */ e(D, { name: "search" }),
      /* @__PURE__ */ e("span", { className: "sd-btn__label", children: u && l ? l : a })
    ] }),
    r && /* @__PURE__ */ e("p", { className: "sd-pal__msg", role: "status", children: p }),
    !u && o && /* @__PURE__ */ i("div", { className: "sd-pal__closed", children: [
      /* @__PURE__ */ e("p", { className: "sd-pal__pvt", children: V.closed }),
      /* @__PURE__ */ e("p", { className: "sd-field__hint", children: V.closedNote }),
      !r && /* @__PURE__ */ e("p", { className: "sd-field__hint", children: p })
    ] }),
    u && /* @__PURE__ */ i("div", { className: "sd-pal__panel", role: "dialog", "aria-modal": t ? void 0 : !0, "aria-label": V.palette, onKeyDown: O, children: [
      /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: `${b}-q`, children: V.typeLabel }),
      /* @__PURE__ */ e(
        "input",
        {
          ref: M,
          id: `${b}-q`,
          className: "sd-input",
          role: "combobox",
          "aria-expanded": "true",
          "aria-controls": `${b}-l`,
          "aria-activedescendant": C ? `${b}-${C.id}` : void 0,
          autoComplete: "off",
          value: g,
          onChange: (T) => {
            $(T.target.value), _(0);
          }
        }
      ),
      /* @__PURE__ */ i("div", { className: "sd-pal__body", children: [
        /* @__PURE__ */ i("div", { id: `${b}-l`, role: "listbox", "aria-label": "Commands", className: "sd-pal__list", children: [
          P.map((T) => /* @__PURE__ */ i("ul", { role: "group", "aria-label": T, children: [
            /* @__PURE__ */ e("li", { role: "presentation", className: "sd-combo__group", children: T }),
            w.filter((q) => q.group === T).map((q) => /* @__PURE__ */ e("li", { id: `${b}-${q.id}`, role: "option", "aria-selected": q === C, className: m("sd-combo__opt", q === C && "is-active"), onMouseDown: (Z) => Z.preventDefault(), onMouseEnter: () => _(w.indexOf(q)), onClick: () => {
              _(w.indexOf(q)), r || I(q);
            }, children: /* @__PURE__ */ e(Ae, { label: q.label, q: g }) }, q.id))
          ] }, T)),
          !w.length && /* @__PURE__ */ e("p", { className: "sd-combo__none", children: V.noneCommand(g.trim()) })
        ] }),
        C && /* @__PURE__ */ i("section", { className: "sd-pal__pv", "aria-label": "What will happen", children: [
          /* @__PURE__ */ e("p", { className: "sd-pal__pvh", children: V.whatHappens }),
          /* @__PURE__ */ e("p", { className: "sd-pal__pvt", children: C.preview.title }),
          /* @__PURE__ */ e("div", { className: "sd-pal__pvb", children: C.preview.body }),
          C.preview.tag,
          C.copies && /* @__PURE__ */ e("div", { className: "sd-pal__copy", children: C.copies }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--primary", onClick: () => I(C), children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: C.verb }) }),
          !r && /* @__PURE__ */ e("p", { className: "sd-field__hint", role: "status", children: p })
        ] })
      ] }),
      /* @__PURE__ */ i("p", { className: "sd-pal__keys", children: [
        /* @__PURE__ */ e("kbd", { children: "↑" }),
        /* @__PURE__ */ e("kbd", { children: "↓" }),
        " ",
        /* @__PURE__ */ e("span", { children: V.move }),
        " ",
        /* @__PURE__ */ e("kbd", { children: "Enter" }),
        " ",
        /* @__PURE__ */ e("span", { children: V.run }),
        " ",
        /* @__PURE__ */ e("kbd", { children: "Esc" }),
        " ",
        /* @__PURE__ */ e("span", { children: V.close })
      ] }),
      !t && /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--quiet", onClick: S, children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: "Close commands" }) })
    ] })
  ] });
}), Xs = j(function({ label: s, items: a, initialQuery: l = "", recent: t = [], areas: d = [], max: r = 4, className: o }, c) {
  const h = z(void 0, "ac"), [b, u] = A(l), [y, k] = A(0), [g, $] = A(""), v = b.trim(), _ = v ? a.filter((f) => `${f.label} ${f.line}`.toLowerCase().includes(v.toLowerCase())).slice(0, r) : [], p = Math.min(y, Math.max(0, _.length - 1)), L = (f) => {
    $(V.opens(f.label)), u(f.label);
  }, N = (f, w) => {
    const [C, S, I] = w ? fe(f, v) : [f, "", ""];
    return /* @__PURE__ */ i(W, { children: [
      C,
      S && /* @__PURE__ */ e("mark", { className: "sd-ac__m", children: S }),
      I
    ] });
  }, B = (f) => {
    f.key === "ArrowDown" ? (f.preventDefault(), k(Math.min(_.length - 1, p + 1))) : f.key === "ArrowUp" ? (f.preventDefault(), k(Math.max(0, p - 1))) : f.key === "Enter" && _[p] ? (f.preventDefault(), L(_[p])) : f.key === "Escape" && (f.preventDefault(), u(""));
  }, M = (f) => /* @__PURE__ */ e("button", { type: "button", className: "sd-ac__chip", onClick: () => {
    u(f), k(0);
  }, children: f }, f);
  return /* @__PURE__ */ i("div", { className: m("sd-ac", o), children: [
    /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: h, children: s }),
    /* @__PURE__ */ e(
      "input",
      {
        ref: c,
        id: h,
        className: "sd-input",
        type: "text",
        role: "combobox",
        "aria-autocomplete": "list",
        "aria-expanded": _.length > 0,
        "aria-controls": `${h}-l`,
        "aria-activedescendant": _.length ? `${h}-${p}` : void 0,
        autoComplete: "off",
        value: b,
        onChange: (f) => {
          u(f.target.value), k(0), $("");
        },
        onKeyDown: B
      }
    ),
    /* @__PURE__ */ e("ul", { id: `${h}-l`, className: "sd-ac__list", role: "listbox", "aria-label": V.suggestions, hidden: !_.length, children: _.map((f, w) => {
      const C = fe(f.label, v)[1] !== "";
      return /* @__PURE__ */ i("li", { id: `${h}-${w}`, role: "option", "aria-selected": w === p, className: m("sd-ac__op", w === p && "is-on"), onMouseDown: (S) => S.preventDefault(), onClick: () => L(f), children: [
        /* @__PURE__ */ e("span", { className: "sd-ac__kind", children: f.kind }),
        /* @__PURE__ */ i("span", { className: "sd-ac__txt", children: [
          /* @__PURE__ */ e("span", { className: "sd-ac__t", children: N(f.label, C) }),
          /* @__PURE__ */ e("span", { className: "sd-ac__line", children: N(f.line, !C) })
        ] })
      ] }, `${f.kind}-${f.label}`);
    }) }),
    _.length > 0 && /* @__PURE__ */ e("p", { className: "sd-field__hint", "aria-live": "polite", children: V.matches(_.length) }),
    !v && t.length > 0 && /* @__PURE__ */ i("div", { className: "sd-ac__chips", children: [
      /* @__PURE__ */ e("span", { className: "sd-field__hint", children: V.recent }),
      /* @__PURE__ */ e("div", { className: "sd-ac__row", children: t.map(M) })
    ] }),
    v && !_.length && /* @__PURE__ */ i("div", { className: "sd-ac__none", role: "status", children: [
      /* @__PURE__ */ e("p", { className: "sd-ac__nt", children: V.noneMentions(v) }),
      /* @__PURE__ */ e("p", { className: "sd-field__hint", children: V.tryArea }),
      /* @__PURE__ */ e("div", { className: "sd-ac__row", children: d.map(M) })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-field__hint", children: g })
  ] });
});
function Zs({ query: n, group: s, option: a, className: l }) {
  const [t, d, r] = fe(a, n);
  return /* @__PURE__ */ i("div", { className: m("sd-psheet", l), children: [
    /* @__PURE__ */ i("div", { className: "sd-psheet__bar", children: [
      /* @__PURE__ */ e("span", { className: "sd-psheet__q", children: n }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-ac__chip", children: V.cancel })
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-combo__group", children: s }),
    /* @__PURE__ */ i("span", { className: "sd-psheet__op", children: [
      t,
      d && /* @__PURE__ */ e("mark", { className: "sd-ac__m", children: d }),
      r
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-field__hint", children: V.sheetNote })
  ] });
}
const Js = j(function({ label: s, joined: a = !0, children: l, className: t }, d) {
  return /* @__PURE__ */ e("div", { ref: d, role: "group", "aria-label": s, className: m("sd-bgroup", a ? "is-joined" : "is-spaced", t), children: l });
}), os = j(function(s, a) {
  const { label: l, options: t, className: d, spaced: r } = s, o = H([]), c = (u) => s.multiple ? s.value.includes(u) : s.value === u, h = t.filter((u) => !u.disabled), b = (u, y) => {
    var v;
    if (s.multiple || !["ArrowRight", "ArrowLeft", "Home", "End"].includes(u.key)) return;
    u.preventDefault();
    const k = h.indexOf(t[y]), g = u.key === "Home" ? 0 : u.key === "End" ? h.length - 1 : (k + (u.key === "ArrowRight" ? 1 : -1) + h.length) % h.length, $ = h[g];
    s.onChange($.value), (v = o.current[t.indexOf($)]) == null || v.focus();
  };
  return /* @__PURE__ */ e("div", { ref: a, role: s.multiple ? "group" : "radiogroup", "aria-label": l, className: m("sd-bgroup sd-toggles", r ? "is-spaced sd-toggles--spaced" : "is-joined", d), children: t.map((u, y) => /* @__PURE__ */ i(
    "button",
    {
      ref: (k) => {
        o.current[y] = k;
      },
      type: "button",
      disabled: u.disabled,
      className: m("sd-tgl", c(u.value) && "is-on"),
      role: s.multiple ? void 0 : "radio",
      "aria-checked": s.multiple ? void 0 : c(u.value),
      "aria-pressed": s.multiple ? c(u.value) : void 0,
      tabIndex: s.multiple ? void 0 : c(u.value) ? 0 : -1,
      onKeyDown: (k) => b(k, y),
      onClick: () => s.multiple ? s.onChange(c(u.value) ? s.value.filter((k) => k !== u.value) : [...s.value, u.value]) : s.onChange(u.value),
      children: [
        c(u.value) ? /* @__PURE__ */ e(D, { name: "check", size: 16 }) : u.icon && /* @__PURE__ */ e(D, { name: u.icon, size: 18 }),
        /* @__PURE__ */ e("span", { children: u.label })
      ]
    },
    u.value
  )) });
});
function Ke(n, s) {
  const a = H([]);
  return { items: a, onKey: (t) => {
    const d = a.current.findIndex((o) => o === document.activeElement), r = (o) => {
      var c;
      t.preventDefault(), (c = a.current[(o + n) % n]) == null || c.focus();
    };
    t.key === "ArrowDown" ? r(d + 1) : t.key === "ArrowUp" ? r(d - 1) : t.key === "Home" ? r(0) : t.key === "End" ? r(n - 1) : t.key === "Escape" ? (t.preventDefault(), s()) : t.key === "Tab" && s();
  } };
}
function Pe({ id: n, label: s, actions: a, items: l, onKey: t, onRun: d, className: r, listRef: o, force: c }) {
  return /* @__PURE__ */ e("ul", { ref: o, id: n, role: "menu", "aria-label": s, className: m("sd-menu__list", r), onKeyDown: t, children: a.map((h, b) => /* @__PURE__ */ e("li", { role: "none", children: /* @__PURE__ */ i("button", { ref: (u) => {
    l.current[b] = u;
  }, type: "button", role: "menuitem", tabIndex: -1, className: m("sd-menu__item", h.destructive && "is-danger"), "data-force": c && c[0] === b ? c[1] : void 0, onClick: () => {
    h.run(), d();
  }, children: [
    h.icon && /* @__PURE__ */ e(D, { name: h.icon, size: 18 }),
    /* @__PURE__ */ e("span", { className: "sd-menu__l", children: h.label }),
    h.keys && /* @__PURE__ */ e("span", { className: "sd-menu__k", children: h.keys })
  ] }) }, h.id)) });
}
const Le = j(function({ label: s, actions: a, icon: l = "more", iconOnly: t, iconAfter: d, defaultOpen: r = !1, className: o }, c) {
  const h = z(void 0, "mb"), [b, u] = A(r), y = H(!1), k = H(null), g = Ce(k, c), $ = () => {
    var p;
    u(!1), (p = k.current) == null || p.focus();
  }, { items: v, onKey: _ } = Ke(a.length, $);
  return re(() => {
    var p;
    b && y.current && ((p = v.current[0]) == null || p.focus());
  }, [b, v]), /* @__PURE__ */ i("div", { className: m("sd-menu", o), onBlur: (p) => {
    b && !p.currentTarget.contains(p.relatedTarget) && u(!1);
  }, children: [
    /* @__PURE__ */ i(
      "button",
      {
        ref: g,
        type: "button",
        className: m("sd-btn sd-btn--secondary", t && "sd-menu__icon"),
        "aria-haspopup": "menu",
        "aria-expanded": b,
        "aria-controls": `${h}-m`,
        "aria-label": t ? s : void 0,
        onClick: () => {
          y.current = !0, u(!b);
        },
        onKeyDown: (p) => {
          p.key === "ArrowDown" && !b && (p.preventDefault(), y.current = !0, u(!0));
        },
        children: [
          !d && /* @__PURE__ */ e(D, { name: l }),
          !t && /* @__PURE__ */ e("span", { className: "sd-btn__label", children: s }),
          d && /* @__PURE__ */ e(D, { name: l })
        ]
      }
    ),
    b && /* @__PURE__ */ e(Pe, { id: `${h}-m`, label: s, actions: a, items: v, onKey: _, onRun: $ })
  ] });
}), ea = j(function({ label: s, actions: a, children: l, defaultOpen: t, forceItem: d, className: r }, o) {
  const c = z(void 0, "cm"), h = H(null), b = H(null), u = H(null), y = Ce(u, o), k = H(null), g = H(!1), $ = H(0), [v, _] = A(typeof t == "object" ? t : null), p = () => {
    var w;
    _(null), (w = k.current ?? u.current) == null || w.focus();
  }, { items: L, onKey: N } = Ke(a.length, p), B = a.length > 0, M = (w, C) => {
    const S = h.current;
    if (!S) return;
    const I = S.getBoundingClientRect(), O = document.activeElement;
    v || (k.current = O && S.contains(O) ? O : null), g.current = !0, _({ x: Math.max(0, Math.round(w - I.left)), y: Math.max(0, Math.round(C - I.top)) });
  }, f = () => {
    const w = h.current;
    if (!w) return;
    const C = document.activeElement, S = (C && w.contains(C) ? C : w).getBoundingClientRect();
    M(S.left, S.bottom + 4);
  };
  return re(() => {
    var O;
    const w = b.current;
    if (!v || !g.current || !w || (g.current = !1, (O = L.current[0]) == null || O.focus(), typeof getComputedStyle > "u" || getComputedStyle(w).position === "fixed")) return;
    const C = w.getBoundingClientRect(), S = C.right > window.innerWidth - 8 && C.left >= C.width, I = C.bottom > window.innerHeight - 8 && C.top >= C.height;
    (S || I) && _({ ...v, left: S, up: I });
  }, [v, L]), /* @__PURE__ */ i(
    "div",
    {
      ref: h,
      className: m("sd-ctxm", v && B && "is-open", r),
      onContextMenu: (w) => {
        B && (w.preventDefault(), !(w.target.closest('[role="menu"]') || Date.now() - $.current < 600) && (w.clientX || w.clientY ? M(w.clientX, w.clientY) : f()));
      },
      onKeyDown: (w) => {
        !B || !(w.key === "F10" && w.shiftKey || w.key === "ContextMenu") || w.target.closest('[role="menu"]') || (w.preventDefault(), $.current = Date.now(), f());
      },
      children: [
        /* @__PURE__ */ e("div", { className: "sd-ctxm__body", children: l }),
        B && /* @__PURE__ */ e(Le, { ref: y, className: "sd-ctxm__more", label: s, actions: a, iconOnly: !0, defaultOpen: t === "more" }),
        v && B && /* @__PURE__ */ i("div", { className: m("sd-ctxm__at", v.left && "is-left", v.up && "is-up"), onBlur: (w) => {
          w.currentTarget.contains(w.relatedTarget) || _(null);
        }, children: [
          /* @__PURE__ */ e("svg", { className: "sd-ctxm__gap", width: v.x, height: v.y, "aria-hidden": "true" }),
          /* @__PURE__ */ e(Pe, { id: `${c}-m`, label: s, actions: a, items: L, onKey: N, onRun: p, className: "sd-ctxm__list", listRef: b, force: d })
        ] })
      ]
    }
  );
}), sa = j(function({ label: s, choices: a, menuLabel: l, done: t, idle: d, className: r }, o) {
  const c = z(void 0, "spc"), [h, b] = A(0), [u, y] = A(!1), [k, g] = A(d);
  return /* @__PURE__ */ i("div", { className: m("sd-splitc", r), children: [
    /* @__PURE__ */ i("div", { ref: o, role: "group", "aria-label": s, className: "sd-bgroup is-joined sd-splitbtn", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--primary", onClick: () => {
        g(t(a[h])), y(!1);
      }, children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: a[h] }) }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--primary sd-menu__icon", "aria-label": l, "aria-haspopup": "menu", "aria-expanded": u, "aria-controls": `${c}-m`, onClick: () => y(!u), children: /* @__PURE__ */ e(D, { name: u ? "chevronUp" : "chevronDown" }) })
    ] }),
    u && /* @__PURE__ */ e("ul", { id: `${c}-m`, role: "menu", "aria-label": `${s} options`, className: "sd-menu__list sd-splitc__menu", children: a.map(($, v) => /* @__PURE__ */ e("li", { role: "none", children: /* @__PURE__ */ i("button", { type: "button", role: "menuitemradio", "aria-checked": h === v, className: m("sd-menu__item", h === v && "is-cur"), onClick: () => {
      b(v), y(!1), g(d);
    }, children: [
      /* @__PURE__ */ e("span", { className: "sd-splitc__tick", "aria-hidden": "true", children: h === v ? "✓" : "" }),
      /* @__PURE__ */ e("span", { className: "sd-menu__l", children: $ })
    ] }) }, $)) }),
    /* @__PURE__ */ e("p", { className: "sd-field__hint", "aria-live": "polite", children: k })
  ] });
}), aa = j(function({ label: s, main: a, busyLabel: l, others: t, idleLine: d, busyLine: r, className: o }, c) {
  const [h, b] = A(!1);
  return /* @__PURE__ */ i("div", { className: m("sd-working", o), children: [
    /* @__PURE__ */ i("div", { ref: c, role: "group", "aria-label": s, className: "sd-bgroup is-joined", children: [
      /* @__PURE__ */ i("button", { type: "button", className: m("sd-tgl", h && "is-on"), "aria-busy": h, onClick: () => b(!h), children: [
        h && /* @__PURE__ */ e("span", { className: "sd-working__spin", "aria-hidden": "true" }),
        h ? l : a
      ] }),
      t.map((u) => /* @__PURE__ */ e("button", { type: "button", className: m("sd-tgl", h && "is-wait"), "aria-disabled": h, children: u }, u))
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-field__hint", "aria-live": "polite", children: h ? r : d })
  ] });
});
function la({ text: n, className: s }) {
  const a = [["default", "default"], ["hover", "hover"], ["active", "pressed"], ["focus", "keyboard focus"], ["on", "selected"], ["off", "disabled · dashed"]];
  return /* @__PURE__ */ e("div", { className: m("sd-segstates", s), children: a.map(([l, t]) => /* @__PURE__ */ i("div", { className: "sd-segstates__one", children: [
    /* @__PURE__ */ i("button", { type: "button", tabIndex: -1, className: m("sd-tgl", l === "on" && "is-on", l === "off" && "is-wait"), "data-force": l === "hover" || l === "focus" || l === "active" ? l : void 0, "aria-pressed": l === "on" ? !0 : void 0, "aria-disabled": l === "off" ? !0 : void 0, children: [
      l === "on" && /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "✓" }),
      n
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-field__hint", children: t })
  ] }, l)) });
}
function na({ total: n, keep: s, className: a }) {
  return /* @__PURE__ */ i("div", { className: m("sd-ofrule", a), role: "img", "aria-label": `${["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"][n] ?? n} action slots: ${s} visible, ${n - s} in More`, children: [
    Array.from({ length: n }, (l, t) => /* @__PURE__ */ e("span", { className: m("sd-ofrule__s", t < s && "is-on") }, t)),
    /* @__PURE__ */ i("span", { className: "sd-field__hint", children: [
      s,
      " shown · ",
      n - s,
      " in More"
    ] })
  ] });
}
const ia = j(function({ main: s, menuLabel: a, options: l, className: t }, d) {
  return /* @__PURE__ */ i("div", { ref: d, role: "group", "aria-label": s.label, className: m("sd-bgroup is-joined sd-splitbtn", t), children: [
    /* @__PURE__ */ i("button", { type: "button", className: "sd-btn sd-btn--primary", onClick: s.run, children: [
      /* @__PURE__ */ e(D, { name: "copy" }),
      /* @__PURE__ */ e("span", { className: "sd-btn__label", children: s.label })
    ] }),
    /* @__PURE__ */ e(Le, { label: a, actions: l, icon: "chevronDown", iconOnly: !0 })
  ] });
}), ta = j(function({ label: s, actions: a, keep: l = 3, alwaysFold: t, className: d }, r) {
  const o = a.slice(l);
  return /* @__PURE__ */ i("div", { ref: r, role: "group", "aria-label": s, className: m("sd-overflow", t && "is-folded", d), children: [
    (t ? a.slice(0, l) : a).map((c, h) => /* @__PURE__ */ i("button", { type: "button", className: m("sd-btn sd-btn--secondary", h >= l && "sd-overflow__wide"), onClick: c.run, children: [
      c.icon && /* @__PURE__ */ e(D, { name: c.icon }),
      /* @__PURE__ */ e("span", { className: "sd-btn__label", children: c.label })
    ] }, c.id)),
    o.length > 0 && /* @__PURE__ */ e(Le, { className: "sd-overflow__more", label: "More", actions: o }),
    o.length > 0 && /* @__PURE__ */ i("p", { className: "sd-overflow__note sd-overflow__more", children: [
      l,
      " shown · ",
      o.length,
      " in More"
    ] })
  ] });
});
function da({ measure: n = "reading", children: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-prose", `sd-prose--${n}`, a), children: s });
}
function ra({ children: n, source: s, href: a, tag: l, className: t }) {
  return /* @__PURE__ */ i("figure", { className: m("sd-kquote", t), children: [
    /* @__PURE__ */ e("span", { className: "sd-kquote__mark", "aria-hidden": "true", children: "“" }),
    /* @__PURE__ */ e("blockquote", { className: "sd-kquote__q", children: n }),
    /* @__PURE__ */ i("figcaption", { className: "sd-kquote__src", children: [
      "— ",
      a ? /* @__PURE__ */ e("a", { href: a, children: s }) : s,
      l && /* @__PURE__ */ e(ne, { kind: l })
    ] })
  ] });
}
function ca({ label: n, children: s, showLabel: a = !0, className: l }) {
  return /* @__PURE__ */ i("figure", { className: m("sd-codeb", l), children: [
    a && /* @__PURE__ */ e("figcaption", { className: "sd-codeb__l", children: n }),
    /* @__PURE__ */ e("pre", { className: "sd-codeb__pre", tabIndex: 0, "aria-label": n, children: /* @__PURE__ */ e("code", { children: s }) })
  ] });
}
function oa({ steps: n, className: s }) {
  return /* @__PURE__ */ e("div", { className: m("sd-tscale", s), children: n.map((a) => /* @__PURE__ */ i("div", { className: "sd-tscale__row", children: [
    /* @__PURE__ */ e("span", { className: "sd-tscale__tag", children: a.tag }),
    /* @__PURE__ */ e("span", { className: `sd-tscale__s sd-tscale__s--${a.tag.toLowerCase()}`, children: a.sample }),
    /* @__PURE__ */ e("span", { className: "sd-tscale__spec", children: a.spec })
  ] }, a.tag)) });
}
function ha({ widths: n, initial: s = 1, children: a, label: l = "Line length", className: t }) {
  const [d, r] = A(s), o = n[d];
  return /* @__PURE__ */ i("div", { className: m("sd-measure", t), children: [
    /* @__PURE__ */ e("div", { role: "radiogroup", "aria-label": l, className: "sd-measure__tabs", children: n.map((c, h) => /* @__PURE__ */ e("button", { type: "button", role: "radio", "aria-checked": d === h, className: m("sd-measure__tab", d === h && "is-on"), onClick: () => r(h), children: c.label }, c.label)) }),
    /* @__PURE__ */ e("div", { className: `sd-measure__ruler sd-measure--${o.size}`, "aria-hidden": "true" }),
    /* @__PURE__ */ e("span", { className: "sd-measure__note", children: o.note }),
    /* @__PURE__ */ e("div", { className: `sd-measure__read sd-measure--${o.size}`, children: a })
  ] });
}
function ma({ children: n, title: s }) {
  return /* @__PURE__ */ e("abbr", { className: "sd-sc", title: s, children: n });
}
function hs({ children: n }) {
  return /* @__PURE__ */ e("kbd", { className: "sd-key", children: n });
}
function ua({ items: n, className: s }) {
  return /* @__PURE__ */ e("dl", { className: m("sd-keylist", s), children: n.map((a) => /* @__PURE__ */ i("div", { className: "sd-keylist__row", children: [
    /* @__PURE__ */ e("dt", { children: a.keys.map((l) => /* @__PURE__ */ e(hs, { children: l }, l)) }),
    /* @__PURE__ */ e("dd", { children: a.does })
  ] }, a.does)) });
}
function _a({ n, id: s }) {
  return /* @__PURE__ */ e("sup", { className: "sd-fnref", children: /* @__PURE__ */ e("a", { href: `#${s}-n${n}`, id: `${s}-r${n}`, "aria-label": `Note ${n}`, children: n }) });
}
function pa({ id: n, notes: s, label: a = "Notes", className: l }) {
  return /* @__PURE__ */ i("div", { className: m("sd-fnotes", l), children: [
    /* @__PURE__ */ e("p", { className: "sd-vh", children: a }),
    /* @__PURE__ */ e("ol", { children: s.map((t, d) => /* @__PURE__ */ i("li", { id: `${n}-n${d + 1}`, children: [
      t,
      " ",
      /* @__PURE__ */ e("a", { href: `#${n}-r${d + 1}`, className: "sd-fnotes__back", "aria-label": `Back to note ${d + 1} in the text`, children: "↩" })
    ] }, d)) })
  ] });
}
function Na({ children: n, text: s, label: a = "Note", margin: l, className: t }) {
  return /* @__PURE__ */ i("div", { className: m("sd-aside", !s && "sd-aside--alone", l && "sd-aside--margin", t), children: [
    s && /* @__PURE__ */ e("div", { className: "sd-aside__text", children: s }),
    /* @__PURE__ */ i("div", { className: "sd-aside__note sd-on-sand", role: "note", "aria-label": a, children: [
      !l && /* @__PURE__ */ e("p", { className: "sd-aside__h", children: a }),
      n
    ] })
  ] });
}
function ba({ title: n = "Words used on these pages", terms: s, headingLevel: a = 2, className: l }) {
  const t = `h${a}`, d = z(void 0, "gl");
  return /* @__PURE__ */ i("section", { className: m("sd-gloss", l), "aria-labelledby": d, children: [
    /* @__PURE__ */ e(t, { className: "sd-gloss__h", id: d, children: n }),
    /* @__PURE__ */ e("dl", { className: "sd-gloss__list", children: s.map((r) => /* @__PURE__ */ i("div", { id: r.id, className: "sd-gloss__row", children: [
      /* @__PURE__ */ e("dt", { children: r.tag ? /* @__PURE__ */ e(ne, { kind: r.tag }) : r.term }),
      /* @__PURE__ */ e("dd", { children: r.def })
    ] }, r.id)) })
  ] });
}
function fa({ width: n = "reading", children: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-container", `sd-container--${n}`, a), children: s });
}
function ga({ cols: n = 3, children: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-lgrid", `sd-lgrid--${n}`, a), children: s });
}
function va({ gap: n = 16, children: s, as: a = "div", className: l }) {
  return /* @__PURE__ */ e(a, { className: m("sd-vstack", `sd-stack--${n}`, l), children: s });
}
function ya({ label: n, children: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-cluster", a), role: n ? "group" : void 0, "aria-label": n, children: s });
}
function ka({ side: n, sideLabel: s = "Contents", children: a, className: l }) {
  return /* @__PURE__ */ i("div", { className: m("sd-sidebar", l), children: [
    /* @__PURE__ */ i("details", { className: "sd-sidebar__side", open: !0, children: [
      /* @__PURE__ */ e("summary", { className: "sd-sidebar__sum", children: s }),
      n
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-sidebar__main", children: a })
  ] });
}
function wa({ ratio: n = "16:9", children: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-aspect", `sd-aspect--${n.replace(":", "-")}`, a), children: s });
}
function $a({ weight: n = "card", tone: s, label: a, className: l }) {
  return a ? /* @__PURE__ */ e("div", { className: m("sd-divider sd-divider--label", l), role: "separator", "aria-label": a, children: /* @__PURE__ */ e("span", { "aria-hidden": "true", children: a }) }) : /* @__PURE__ */ e("hr", { className: m("sd-divider", s === "editorial" ? "sd-divider--editorial" : `sd-divider--${n}`, l) });
}
function xa({ className: n }) {
  return /* @__PURE__ */ e("div", { className: m("sd-lydoc sd-lydoc--widths", n), children: J.containers.map((s, a) => /* @__PURE__ */ i("div", { className: m("sd-lydoc__wrow", a === 0 && "is-first"), children: [
    /* @__PURE__ */ e("svg", { className: "sd-lydoc__bar", width: s.px / 2, height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: m("sd-lydoc__fill", "screen" in s && "is-outline"), x: "0.75", y: "0.75", width: s.px / 2 - 1.5, height: "12.5", rx: "2" }) }),
    /* @__PURE__ */ e("span", { className: "sd-lydoc__dim", children: s.px }),
    /* @__PURE__ */ e("span", { className: "sd-lydoc__note", children: s.name })
  ] }, s.px)) });
}
function Sa({ className: n }) {
  const [s, a] = A(0), l = J.grids[s], t = (l.w - l.gap * (l.n - 1)) / l.n;
  return /* @__PURE__ */ i("div", { className: m("sd-lydoc", n), children: [
    /* @__PURE__ */ i("div", { className: "sd-lydoc__head", children: [
      /* @__PURE__ */ e(os, { label: J.gridSize, value: String(s), onChange: (d) => a(Number(d)), options: J.grids.map((d, r) => ({ value: String(r), label: d.label })) }),
      /* @__PURE__ */ e("span", { className: "sd-lydoc__dim", children: l.dim })
    ] }),
    /* @__PURE__ */ e("svg", { className: "sd-lydoc__grid", width: l.w, height: "36", viewBox: `0 0 ${l.w} 36`, role: "img", "aria-label": l.alt, children: Array.from({ length: l.n }, (d, r) => /* @__PURE__ */ e("rect", { className: "sd-lydoc__col", x: r * (t + l.gap), y: "0", width: t, height: "36", rx: "2" }, r)) }),
    /* @__PURE__ */ e("span", { className: "sd-lydoc__note", children: l.note })
  ] });
}
function Ca({ className: n }) {
  const [s, a] = A(0);
  return /* @__PURE__ */ i("div", { className: m("sd-lydoc", n), children: [
    /* @__PURE__ */ e("div", { className: "sd-lydoc__ratios", role: "radiogroup", "aria-label": J.aspectRatio, children: J.ratios.map((l, t) => /* @__PURE__ */ e(
      "button",
      {
        type: "button",
        role: "radio",
        "aria-checked": s === t,
        tabIndex: s === t ? 0 : -1,
        className: m("sd-lydoc__ratio", `is-r${t}`, s === t && "is-on"),
        onClick: () => a(t),
        onKeyDown: (d) => {
          var o, c;
          const r = d.key === "ArrowRight" || d.key === "ArrowDown" ? 1 : d.key === "ArrowLeft" || d.key === "ArrowUp" ? -1 : 0;
          if (r) {
            d.preventDefault();
            const h = (s + r + 4) % 4;
            a(h), (c = (o = d.currentTarget.parentElement) == null ? void 0 : o.children[h]) == null || c.focus();
          }
        },
        children: l.label
      },
      l.label
    )) }),
    /* @__PURE__ */ e("span", { className: "sd-lydoc__note", "aria-live": "polite", children: `${J.ratios[s].note} ${J.ratioTail}` })
  ] });
}
function Ma({ kind: n, note: s, className: a }) {
  return /* @__PURE__ */ i("div", { className: m("sd-lydoc", `sd-lydoc--${n}`, a), children: [
    n === "stack" ? /* @__PURE__ */ i("div", { className: "sd-lydoc__stack", children: [
      /* @__PURE__ */ e("span", { className: "sd-lydoc__box is-s" }),
      /* @__PURE__ */ e("span", { className: "sd-lydoc__gap", children: J.stackGap(16) }),
      /* @__PURE__ */ e("span", { className: "sd-lydoc__box is-m" }),
      /* @__PURE__ */ e("span", { className: "sd-lydoc__gap", children: J.stackGap(16) }),
      /* @__PURE__ */ e("span", { className: "sd-lydoc__box is-s" })
    ] }) : /* @__PURE__ */ i("div", { className: "sd-lydoc__side", children: [
      /* @__PURE__ */ e("span", { className: "sd-lydoc__box is-side", children: /* @__PURE__ */ e("span", { className: "sd-lydoc__dim", children: "280" }) }),
      /* @__PURE__ */ e("span", { className: "sd-lydoc__gap is-h", children: "32" }),
      /* @__PURE__ */ e("span", { className: "sd-lydoc__box is-main", children: /* @__PURE__ */ e("span", { className: "sd-lydoc__dim", children: J.sidebarMain }) })
    ] }),
    s && /* @__PURE__ */ e("span", { className: "sd-lydoc__note", children: s })
  ] });
}
function Da({ className: n }) {
  return /* @__PURE__ */ e("div", { className: m("sd-lydoc__spacers", n), children: J.spacers.map((s) => /* @__PURE__ */ i("span", { className: "sd-lydoc__sp", children: [
    /* @__PURE__ */ e("svg", { width: s, height: s, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-lydoc__spsq", width: s, height: s }) }),
    /* @__PURE__ */ e("span", { className: "sd-lydoc__dim", children: s })
  ] }, s)) });
}
const ms = { notRecorded: "Not recorded", notStated: "Not stated in the source", notChecked: "Not checked by us" };
function Ta({ items: n, layout: s = "stacked", label: a, title: l, canHideMissing: t, className: d }) {
  const [r, o] = A(!1), c = r ? n.filter((y) => !y.missing) : n, h = n.length - c.length, b = new Set(n.filter((y) => y.missing).map((y) => y.missing)).size, u = /* @__PURE__ */ e("dl", { className: m("sd-dlist", `sd-dlist--${s}`, !(l || t) && d), "aria-label": a, children: c.map((y) => /* @__PURE__ */ i("div", { className: "sd-dlist__row", children: [
    /* @__PURE__ */ e("dt", { children: y.label }),
    /* @__PURE__ */ i("dd", { className: m(y.missing && `is-${y.missing}`), children: [
      y.missing ? /* @__PURE__ */ e(ge, { kind: y.missing, className: "sd-dlist__miss", children: ms[y.missing] }) : y.value,
      y.tag && /* @__PURE__ */ e(ne, { kind: y.tag })
    ] })
  ] }, y.label)) });
  return l || t ? /* @__PURE__ */ i("div", { className: m("sd-dlist-wrap", d), children: [
    (l || t) && /* @__PURE__ */ i("div", { className: "sd-dlist__top", children: [
      l && /* @__PURE__ */ e("p", { className: "sd-dlist__title", children: l }),
      t && /* @__PURE__ */ e("button", { type: "button", className: "sd-dlist__toggle", "aria-pressed": r, onClick: () => o(!r), children: r ? "Show missing rows" : "Hide missing rows" })
    ] }),
    u,
    t && /* @__PURE__ */ e("p", { className: "sd-dlist__note", role: "status", children: h ? `${h} ${h === 1 ? "row" : "rows"} hidden: they hold no value. A note says so, so nothing vanishes silently.` : `All ${n.length} rows shown, including ${b} ${b === 1 ? "kind" : "kinds"} of missing value.` })
  ] }) : u;
}
function Aa({ kinds: n = ["notRecorded", "notStated", "notChecked"], className: s }) {
  return /* @__PURE__ */ e("ul", { className: m("sd-gapkey", s), "aria-label": "Three kinds of missing", children: n.map((a) => /* @__PURE__ */ i("li", { children: [
    /* @__PURE__ */ e(ge, { kind: a, children: $e[a] }),
    " ",
    /* @__PURE__ */ i("span", { className: "sd-gapkey__m", children: [
      "· ",
      je[a]
    ] })
  ] }, a)) });
}
function La({ items: n, label: s, className: a }) {
  return /* @__PURE__ */ e("ol", { className: m("sd-dates", a), "aria-label": s, children: n.map((l, t) => /* @__PURE__ */ i("li", { className: "sd-dates__row", children: [
    /* @__PURE__ */ e("span", { className: "sd-dates__when", children: l.when ?? (l.missing ? /* @__PURE__ */ e(ge, { kind: l.missing }) : null) }),
    /* @__PURE__ */ e("span", { className: "sd-dates__what", children: l.what })
  ] }, t)) });
}
function Ba({ label: n, rows: s, audience: a, onAudience: l, className: t }) {
  const d = (r) => r.value === null ? "" : r.words ? He(r.value, a) : a === "indian" ? Ye(r.value) : we(r.value);
  return /* @__PURE__ */ i("div", { className: m("sd-vlist", t), children: [
    l && /* @__PURE__ */ e("div", { className: "sd-vlist__sw", role: "radiogroup", "aria-label": "Number format", children: ["international", "indian"].map((r) => /* @__PURE__ */ i("button", { type: "button", role: "radio", "aria-checked": a === r, className: m("sd-tgl", a === r && "is-on"), onClick: () => l(r), children: [
      a === r && /* @__PURE__ */ e(D, { name: "check", size: 16 }),
      r === "indian" ? "Indian (lakh, crore)" : "International"
    ] }, r)) }),
    /* @__PURE__ */ i("table", { className: "sd-vlist__t", children: [
      /* @__PURE__ */ e("caption", { className: "sd-vh", children: n }),
      /* @__PURE__ */ e("tbody", { children: s.map((r) => /* @__PURE__ */ i("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "row", children: r.label }),
        /* @__PURE__ */ e("td", { className: "sd-vlist__n", children: r.value === null ? /* @__PURE__ */ e(ge, { kind: r.missing ?? "notRecorded", className: "sd-dlist__miss" }) : /* @__PURE__ */ i(W, { children: [
          d(r),
          r.plus && "+",
          r.unit && ` ${r.unit}`
        ] }) }),
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ e(ne, { kind: r.tag }) })
      ] }, r.label)) })
    ] })
  ] });
}
function Ea({ value: n, max: s, label: a, size: l = 44, valueText: t, bare: d, className: r }) {
  const o = l / 2 - (l > 30 ? 5 : 3), c = s > 0 ? Math.min(1, Math.max(0, n / s)) : 0, h = /* @__PURE__ */ i("svg", { className: d ? m("sd-ring", `sd-ring--${l}`, r) : void 0, width: l, height: l, "aria-hidden": "true", focusable: "false", children: [
    /* @__PURE__ */ e("circle", { className: "sd-ring__track", cx: l / 2, cy: l / 2, r: o }),
    c >= 1 ? /* @__PURE__ */ e("circle", { className: "sd-ring__fill", cx: l / 2, cy: l / 2, r: o }) : c > 0 && /* @__PURE__ */ e("path", { className: "sd-ring__fill", d: `M ${l / 2} ${l / 2 - o} A ${o} ${o} 0 ${c > 0.5 ? 1 : 0} 1 ${l / 2 + o * Math.sin(2 * Math.PI * c)} ${l / 2 - o * Math.cos(2 * Math.PI * c)}` })
  ] });
  return d ? h : /* @__PURE__ */ i("div", { className: m("sd-ring", `sd-ring--${l}`, r), role: "progressbar", "aria-label": a, "aria-valuemin": 0, "aria-valuemax": s, "aria-valuenow": n, "aria-valuetext": t ?? `${n} of ${s}`, children: [
    h,
    /* @__PURE__ */ e("span", { className: "sd-ring__n", children: l === 20 ? `${n} of ${s}` : `${n}/${s}` }),
    l !== 20 && /* @__PURE__ */ e("span", { className: "sd-ring__l", children: a })
  ] });
}
function us(n) {
  if (n < 10) return "a few seconds left";
  if (n < 60) return `about ${Math.round(n / 10) * 10} seconds left`;
  if (n < 3600) {
    const a = Math.round(n / 60);
    return `about ${a} ${a === 1 ? "minute" : "minutes"} left`;
  }
  const s = Math.round(n / 1800) / 2;
  return `about ${s} ${s === 1 ? "hour" : "hours"} left`;
}
function Oa({ name: n, tag: s, note: a, words: l, action: t, state: d, sent: r, total: o, secsLeft: c, onPause: h, onResume: b, onRetry: u, onRemove: y, className: k }) {
  const g = z(void 0, "up"), $ = l ?? (d === "done" ? `Done · ${o} MB` : d === "waiting" ? "Waiting: starts when the one above finishes" : d === "stopped" ? `Stopped at ${r} MB of ${o} MB: the connection dropped. Your choice of source type is kept.` : d === "paused" ? `Paused at ${r} MB of ${o} MB` : `${r} MB of ${o} MB${c !== void 0 ? ` · ${us(c)}` : ""}`), v = t ? { l: t.label, f: t.run } : d === "sending" ? { l: "Pause", f: h } : d === "paused" ? { l: "Carry on", f: b } : d === "stopped" ? { l: "Try again", f: u } : { l: "Remove", f: y };
  return /* @__PURE__ */ i("li", { className: m("sd-upl", `is-${d}`, k), children: [
    /* @__PURE__ */ e("span", { className: m("sd-disc sd-disc--sm", d === "stopped" && "sd-upl__disc--err"), children: /* @__PURE__ */ e(D, { name: d === "done" ? "check" : d === "stopped" ? "alert" : d === "waiting" ? "pause" : "upload", size: 16 }) }),
    /* @__PURE__ */ i("div", { className: "sd-upl__main", children: [
      /* @__PURE__ */ i("p", { className: "sd-upl__name", id: `${g}-n`, children: [
        n,
        a && /* @__PURE__ */ i("span", { className: "sd-upl__note", children: [
          " ",
          a
        ] }),
        s && /* @__PURE__ */ i(W, { children: [
          " ",
          /* @__PURE__ */ e(ne, { kind: s })
        ] })
      ] }),
      d !== "waiting" && /* @__PURE__ */ i("svg", { className: "sd-upl__bar", width: "100%", height: "8", role: "progressbar", "aria-labelledby": `${g}-n`, "aria-valuemin": 0, "aria-valuemax": o, "aria-valuenow": r, "aria-valuetext": $, children: [
        /* @__PURE__ */ e("rect", { className: "sd-upl__track", x: "0", y: "0", width: "100%", height: "8" }),
        /* @__PURE__ */ e("rect", { className: "sd-upl__fill", x: "0", y: "0", width: `${o ? Math.min(r, o) / o * 100 : 0}%`, height: "8" })
      ] }),
      /* @__PURE__ */ e("p", { className: m("sd-upl__words", d === "stopped" && "is-err"), role: d === "stopped" ? "alert" : void 0, children: $ })
    ] }),
    v.f && /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary sd-btn--sm", "aria-label": `${v.l}: ${n}`, onClick: v.f, children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: v.l }) })
  ] });
}
function Fa({ current: n, steps: s, head: a = !0, label: l, className: t }) {
  const d = s.length;
  return /* @__PURE__ */ i("div", { className: m("sd-stepseg", t), children: [
    a && /* @__PURE__ */ i("div", { className: "sd-stepseg__head", children: [
      /* @__PURE__ */ e("span", { className: "sd-stepseg__now", children: be.stepOf(n, d, s[n - 1] ?? "") }),
      n < d && /* @__PURE__ */ e("span", { className: "sd-upl__words", children: be.next(s[n] ?? "") })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-stepseg__bar", role: "img", "aria-label": l ?? be.stepAria(n, d), children: s.map((r, o) => /* @__PURE__ */ e("span", { className: m("sd-stepseg__seg", o + 1 < n ? "is-done" : o + 1 === n ? "is-current" : "is-next"), "aria-current": o + 1 === n ? "step" : void 0 }, r)) })
  ] });
}
function Ra({ label: n, className: s }) {
  return /* @__PURE__ */ e("div", { className: m("sd-loadbar", s), role: "progressbar", "aria-label": n, "aria-valuetext": be.loading, children: /* @__PURE__ */ e("span", { className: "sd-loadbar__ind" }) });
}
const le = "sd-skel__bit";
function Ia({ label: n, kinds: s = ["card", "table", "chart", "text"], className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-skelset", s.length === 1 && "is-one", a), "aria-busy": "true", "aria-label": n, role: "group", children: s.map((l) => l === "card" ? /* @__PURE__ */ i("svg", { className: "sd-skelset__card", width: "100%", height: "86", "aria-hidden": "true", focusable: "false", children: [
    /* @__PURE__ */ e("rect", { className: le, x: "8", y: "12", width: "40%", height: "10", rx: "3" }),
    /* @__PURE__ */ e("rect", { className: le, x: "8", y: "28", width: "88%", height: "16", rx: "3" }),
    /* @__PURE__ */ e("rect", { className: le, x: "8", y: "50", width: "68%", height: "16", rx: "3" }),
    /* @__PURE__ */ e("rect", { className: le, x: "8", y: "70", width: "34%", height: "12", rx: "6" })
  ] }, l) : l === "table" ? /* @__PURE__ */ i("svg", { width: "100%", height: "76", "aria-hidden": "true", focusable: "false", children: [
    /* @__PURE__ */ e("rect", { className: le, x: "0", y: "6", width: "100%", height: "12", rx: "3" }),
    [24, 40, 56, 72].map((t) => /* @__PURE__ */ e("rect", { className: m(le, "is-soft"), x: "0", y: t - 2, width: "100%", height: "10", rx: "3" }, t))
  ] }, l) : l === "chart" ? /* @__PURE__ */ i("svg", { className: "sd-skelset__chart", width: "100%", height: "72", "aria-hidden": "true", focusable: "false", children: [
    [0, 1, 2, 3, 4].map((t) => /* @__PURE__ */ e("rect", { className: le, x: `${2 + t * 19.6}%`, y: "28", width: "16%", height: "43", rx: "3" }, t)),
    /* @__PURE__ */ e("path", { className: "sd-skelset__base", d: "M0 71.5H2000" })
  ] }, l) : /* @__PURE__ */ e("svg", { width: "100%", height: "64", "aria-hidden": "true", focusable: "false", children: [[100, 4], [96, 20], [100, 36], [58, 52]].map(([t, d]) => /* @__PURE__ */ e("rect", { className: le, x: "0", y: d, width: `${t}%`, height: "10", rx: "3" }, d)) }, l)) });
}
const _s = {
  firstSource: { icon: "source", line: () => "No sources yet. A finding needs at least one before it can be read.", action: "Add the first source" },
  search: { icon: "searchEmpty", line: (n) => `Nothing matches “${n ?? ""}”. Search covers headlines and areas.`, action: "Clear the search" },
  tagFilter: { icon: "filter", line: (n) => `No findings carry the tag “${n ?? ""}” in these areas.`, action: "Show every tag" },
  whatChanged: { icon: "check", line: () => "Nothing changed since your last visit.", action: "See the full history" },
  access: { icon: "locked", line: (n) => `This page needs access you don’t have yet${n ? `: ${n}` : ""}.`, action: "Ask for access" },
  saved: { icon: "saved", line: () => "Nothing saved yet. Saved findings appear here.", action: "Browse findings" },
  offline: { icon: "warning", line: () => "You are offline, and nothing was saved for offline reading.", action: "Try again", error: !0 },
  allDone: { icon: "check", line: () => "All done: every finding in your queue has a decision." }
};
function qa({ kind: n, context: s, onAction: a, headingLevel: l = 3, className: t }) {
  const d = _s[n], r = `h${l}`;
  return /* @__PURE__ */ i("div", { className: m("sd-emptyk", d.error && "is-error", t), role: d.error ? "alert" : void 0, children: [
    /* @__PURE__ */ e("span", { className: m("sd-disc sd-disc--xl", d.error && "sd-disc--hold"), children: /* @__PURE__ */ e(D, { name: d.icon, size: 30 }) }),
    /* @__PURE__ */ e(r, { className: "sd-emptyk__line", children: d.line(s) }),
    d.action && a && /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary", onClick: a, children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: d.action }) })
  ] });
}
function Ka({ count: n, label: s, className: a }) {
  const [l, t] = A(!1), d = H(n);
  return re(() => {
    n > d.current && t(!0), d.current = n;
  }, [n]), /* @__PURE__ */ e("span", { className: m("sd-count", l && "is-pop", a), onAnimationEnd: () => t(!1), role: "img", "aria-label": `${s}: ${we(n)}`, children: /* @__PURE__ */ e("span", { "aria-hidden": "true", children: n > We ? Ue(n) : we(n) }) }, n);
}
function Pa({ label: n, phase: s, successLabel: a, errorLabel: l, onClick: t, className: d }) {
  const r = s === "working" ? `${n}…` : s === "success" ? a : s === "error" ? l : n;
  return /* @__PURE__ */ i("button", { type: "button", className: m("sd-chip sd-achip", `is-${s}`, s === "success" && "is-on", d), "aria-busy": s === "working" || void 0, onClick: t, children: [
    s === "success" ? /* @__PURE__ */ e(D, { name: "check", size: 16 }) : s === "error" ? /* @__PURE__ */ e(D, { name: "alert", size: 16 }) : s === "working" ? /* @__PURE__ */ e(D, { name: "spinner", size: 16 }) : /* @__PURE__ */ e(D, { name: "plus", size: 16 }),
    /* @__PURE__ */ e("span", { role: "status", children: r })
  ] });
}
const ps = 'a[href],button:not([disabled]),input:not([disabled]):not([type="hidden"]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
function Ns(n) {
  const s = [...n.querySelectorAll(ps)].filter((l) => !l.closest("[hidden],.sd-fo__tool")), a = (l) => {
    var t, d;
    return (l.getAttribute("aria-label") || ((d = (t = l.labels) == null ? void 0 : t[0]) == null ? void 0 : d.textContent) || l.textContent || l.tagName).trim().replace(/\s+/g, " ").slice(0, 60);
  };
  return { names: s.map(a), problems: s.filter((l) => Number(l.getAttribute("tabindex")) > 0).map((l) => `“${a(l)}” has a positive tabindex, which moves it out of reading order.`) };
}
function za({ children: n, note: s, className: a }) {
  const [l, t] = A(!1), d = H(null), [r, o] = A({ names: [], problems: [] });
  return re(() => {
    l && d.current && o(Ns(d.current));
  }, [l, n]), /* @__PURE__ */ i("div", { className: m("sd-fo", l && "is-on", a), children: [
    /* @__PURE__ */ e("div", { className: "sd-fo__tool", children: /* @__PURE__ */ i("label", { className: "sd-fo__sw", children: [
      /* @__PURE__ */ e("input", { type: "checkbox", className: "sd-check__box", checked: l, onChange: (c) => t(c.target.checked) }),
      " Show focus order ",
      /* @__PURE__ */ e("span", { className: "sd-fo__dev", children: "design tool" })
    ] }) }),
    /* @__PURE__ */ e("div", { ref: d, className: "sd-fo__box", children: n }),
    s && /* @__PURE__ */ e("p", { className: "sd-fo__note", children: s(l) }),
    l && /* @__PURE__ */ i("div", { className: "sd-fo__tool sd-fo__list", children: [
      /* @__PURE__ */ i("p", { className: "sd-fo__h", children: [
        "Tab order, ",
        r.names.length,
        " stops"
      ] }),
      /* @__PURE__ */ e("ol", { children: r.names.map((c, h) => /* @__PURE__ */ e("li", { children: c }, h)) }),
      r.problems.map((c) => /* @__PURE__ */ e("p", { className: "sd-fo__bad", role: "alert", children: c }, c))
    ] })
  ] });
}
function bs({ shown: n, children: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-rv sd-fadeup", n && "is-shown", a), children: s });
}
function Ga({ shown: n, points: s, width: a = 320, height: l = 120, title: t, className: d }) {
  const r = s.map(([o, c], h) => `${h ? "L" : "M"}${o} ${c}`).join(" ");
  return /* @__PURE__ */ i("svg", { className: m("sd-rv sd-drawline", n && "is-shown", d), width: a, height: l, viewBox: `0 0 ${a} ${l}`, role: "img", "aria-label": t, children: [
    /* @__PURE__ */ e("path", { className: "sd-drawline__p", d: r, pathLength: 1 }),
    s.map(([o, c], h) => /* @__PURE__ */ e("circle", { className: "sd-drawline__dot", cx: o, cy: c, r: "4" }, h))
  ] });
}
function fs({ value: n, shown: s, demo: a = !1, label: l, idleLabel: t, className: d }) {
  const r = String(n).split(""), o = a && s;
  return /* @__PURE__ */ i("span", { className: m("sd-countup", o && "is-roll", !s && "is-hidden", d), children: [
    /* @__PURE__ */ e("span", { className: "sd-vh", children: s ? `${n} ${l}` : "" }),
    /* @__PURE__ */ e("span", { className: "sd-countup__num", "aria-hidden": "true", children: a ? r.map((c, h) => /* @__PURE__ */ e("span", { className: "sd-countup__col", children: /* @__PURE__ */ e("span", { className: m("sd-countup__strip", `is-d${o ? c : 0}`), children: "0123456789".split("").map((b) => /* @__PURE__ */ e("span", { children: b }, b)) }) }, h)) : s ? n : "" }),
    /* @__PURE__ */ e("span", { className: "sd-countup__l", "aria-hidden": "true", children: s ? l : t ?? l })
  ] });
}
function Wa({ shown: n, children: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-stagger", n && "is-shown", a), children: s });
}
function Ua({ value: n, onChange: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-mdur", a), children: F.durations.map((l) => /* @__PURE__ */ i("button", { type: "button", className: m("sd-mdur__b", l.ms === n && "is-on"), "aria-pressed": l.ms === n, onClick: () => s(l.ms), children: [
    /* @__PURE__ */ i("span", { className: "sd-mdur__col", children: [
      /* @__PURE__ */ e("span", { className: "sd-mdur__n", children: l.name }),
      /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.ms(l.ms) })
    ] }),
    /* @__PURE__ */ i("span", { className: "sd-mdur__col", children: [
      /* @__PURE__ */ e("svg", { className: "sd-mdur__bar", width: Math.round(l.ms * 0.6), height: "10", "aria-hidden": "true", children: /* @__PURE__ */ e("rect", { width: "100%", height: "10", rx: "2" }) }),
      /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: l.use })
    ] })
  ] }, l.ms)) });
}
const _e = (n, s) => `${(10 + n * 80).toFixed(1)} ${(68 - s * 64).toFixed(1)}`;
function ja({ value: n, onChange: s, className: a }) {
  return /* @__PURE__ */ e("div", { className: m("sd-mcurve", a), children: F.curves.map((l) => /* @__PURE__ */ i("button", { type: "button", className: m("sd-mcurve__b", l.id === n && "is-on"), "aria-pressed": l.id === n, onClick: () => s(l.id), children: [
    /* @__PURE__ */ i("svg", { width: "100%", height: "76", viewBox: "0 0 100 76", role: "img", "aria-label": F.curveAria(l.name, l.v), children: [
      /* @__PURE__ */ e("rect", { className: "sd-mcurve__box", x: "10", y: "4", width: "80", height: "64" }),
      /* @__PURE__ */ e("path", { className: "sd-mcurve__p", d: `M${_e(0, 0)} C${_e(l.v[0], l.v[1])} ${_e(l.v[2], l.v[3])} ${_e(1, 1)}` })
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-mdur__n", children: l.name }),
    /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: l.use })
  ] }, l.id)) });
}
function Va({ duration: n, curve: s, slow: a, onSlowChange: l, className: t }) {
  const [d, r] = A(!1), o = F.durations.find((h) => h.ms === n) ?? F.durations[1], c = F.curves.find((h) => h.id === s) ?? F.curves[0];
  return /* @__PURE__ */ i("div", { className: m("sd-mtry", t), children: [
    /* @__PURE__ */ e("div", { className: "sd-mtry__trk", children: /* @__PURE__ */ e("span", { className: m("sd-mtry__dot", `is-d${o.ms}`, `is-${c.id}`, a && "is-slow", d && "is-at") }) }),
    /* @__PURE__ */ e("p", { className: "sd-mdur__sm", "aria-live": "polite", children: F.pair(o.name, o.ms, c.name, a) }),
    /* @__PURE__ */ i("div", { className: "sd-mtry__row", children: [
      /* @__PURE__ */ e(ce, { onClick: () => r(!d), children: F.run }),
      /* @__PURE__ */ e(Ie, { label: F.slow, checked: a, onChange: (h) => l(h.target.checked) })
    ] })
  ] });
}
function pe({ phase: n, label: s }) {
  const a = /* @__PURE__ */ i(W, { children: [
    /* @__PURE__ */ e("circle", { className: "sd-rvl__now", cx: "90", cy: "28", r: "6" }),
    /* @__PURE__ */ e("circle", { className: "sd-rvl__next", cx: "170", cy: "28", r: "6" }),
    /* @__PURE__ */ e("circle", { className: "sd-rvl__next", cx: "244", cy: "28", r: "6" })
  ] });
  return /* @__PURE__ */ e("svg", { className: "sd-rvl", width: "100%", height: "56", viewBox: "0 0 250 56", ...s ? { role: "img", "aria-label": s } : { "aria-hidden": !0 }, children: n === "start" ? /* @__PURE__ */ e("circle", { className: "sd-rvl__startdash", cx: "10", cy: "28", r: "6" }) : /* @__PURE__ */ i(W, { children: [
    /* @__PURE__ */ e("path", { className: m("sd-rvl__p", n === "live" && "sd-rvl__draw"), d: "M10 28H250", pathLength: 1 }),
    /* @__PURE__ */ e("circle", { className: "sd-rvl__start", cx: "10", cy: "28", r: "6" }),
    n === "live" ? /* @__PURE__ */ e("g", { className: "sd-rvl__g", children: a }) : a
  ] }) });
}
function Ha({ topic: n, headline: s, figure: a, figureLabel: l, still: t, onStillChange: d, slow: r = !1, roll: o = !1, label: c, className: h }) {
  const [b, u] = A(!1), [y, k] = A(!1), g = t ?? y, $ = b || g, v = (p) => {
    k(p), d == null || d(p);
  }, _ = (p) => /* @__PURE__ */ i(W, { children: [
    /* @__PURE__ */ e("span", { className: "sd-reveals__topic", children: n }),
    /* @__PURE__ */ e("span", { className: "sd-reveals__head", children: s }),
    p
  ] });
  return /* @__PURE__ */ i("div", { className: m("sd-reveals", g && "is-still", r && "is-slow", h), children: [
    /* @__PURE__ */ i("div", { className: "sd-reveals__bar", children: [
      c,
      /* @__PURE__ */ i("div", { className: "sd-mtry__row", children: [
        /* @__PURE__ */ e(Ie, { label: F.still, checked: g, onChange: (p) => v(p.target.checked) }),
        /* @__PURE__ */ e(ce, { "aria-pressed": b, onClick: () => u(!b), icon: /* @__PURE__ */ e(D, { name: b ? "retry" : "play", size: 18 }), children: b ? F.reset : F.play })
      ] })
    ] }),
    /* @__PURE__ */ i("div", { className: "sd-reveals__grid", children: [
      /* @__PURE__ */ e("span", {}),
      /* @__PURE__ */ e("span", { className: "sd-board__label", children: F.cols.before }),
      /* @__PURE__ */ e("span", { className: "sd-board__label", children: F.cols.after }),
      /* @__PURE__ */ e("span", { className: "sd-board__label", children: F.cols.live(F.liveNote(g, r)) }),
      /* @__PURE__ */ e("span", { className: "sd-board__label", children: F.cols.still }),
      /* @__PURE__ */ i("span", { className: "sd-mdur__col", children: [
        /* @__PURE__ */ e("span", { className: "sd-mdur__n", children: F.rows.fade.name }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.rows.fade.spec })
      ] }),
      /* @__PURE__ */ i("div", { className: "sd-reveals__card", children: [
        /* @__PURE__ */ e("span", { className: "sd-reveals__ghost" }),
        /* @__PURE__ */ e("span", { className: "sd-reveals__ghost is-short" }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.notYet })
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-reveals__card", children: _() }),
      /* @__PURE__ */ e("div", { className: "sd-reveals__card", children: /* @__PURE__ */ e(bs, { shown: $, className: "sd-reveals__fu", children: _() }) }),
      /* @__PURE__ */ e("div", { className: "sd-reveals__card", children: _(/* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.atOnce })) }),
      /* @__PURE__ */ i("span", { className: "sd-mdur__col", children: [
        /* @__PURE__ */ e("span", { className: "sd-mdur__n", children: F.rows.line.name }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.rows.line.spec })
      ] }),
      /* @__PURE__ */ i("div", { className: "sd-reveals__card", children: [
        /* @__PURE__ */ e(pe, { phase: "start" }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm sd-reveals__foot", children: F.startOnly })
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-reveals__card", children: /* @__PURE__ */ e(pe, { phase: "whole", label: F.stagesAria }) }),
      /* @__PURE__ */ e("div", { className: m("sd-reveals__card", $ && "is-on"), children: /* @__PURE__ */ e(pe, { phase: "live" }) }),
      /* @__PURE__ */ i("div", { className: "sd-reveals__card", children: [
        /* @__PURE__ */ e(pe, { phase: "whole" }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm sd-reveals__foot", children: F.wholeLine })
      ] }),
      /* @__PURE__ */ i("span", { className: "sd-mdur__col", children: [
        /* @__PURE__ */ e("span", { className: "sd-mdur__n", children: F.rows.count.name }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.rows.count.spec })
      ] }),
      /* @__PURE__ */ i("div", { className: "sd-reveals__card is-row", children: [
        /* @__PURE__ */ e("span", { className: "sd-reveals__num is-zero", children: "00" }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.atZero })
      ] }),
      /* @__PURE__ */ i("div", { className: "sd-reveals__card is-row", children: [
        /* @__PURE__ */ e("span", { className: "sd-reveals__num", children: a }),
        /* @__PURE__ */ e("span", { className: "sd-reveals__ink", children: l })
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-reveals__card is-row", children: /* @__PURE__ */ e(fs, { value: a, shown: $, demo: o && !g, label: l, idleLabel: F.pressPlay }) }),
      /* @__PURE__ */ i("div", { className: "sd-reveals__card is-row", children: [
        /* @__PURE__ */ e("span", { className: "sd-reveals__num", children: a }),
        /* @__PURE__ */ e("span", { className: "sd-mdur__sm", children: F.finalOnly })
      ] })
    ] })
  ] });
}
function Ya({ className: n }) {
  const [s, a, l] = F.staggerRows;
  return (
    // Drawn to scale (1 px = 1 ms), so it is never squeezed: a narrow column scrolls it sideways in its own box.
    /* @__PURE__ */ e(Se, { label: F.staggerFrame, className: m("sd-frame--flat sd-stl__frame", n), children: /* @__PURE__ */ i("svg", { className: "sd-stl", width: "700", height: "82", viewBox: "0 0 700 82", role: "img", "aria-label": F.staggerAria, children: [
      /* @__PURE__ */ e("text", { x: "0", y: "14", children: s }),
      /* @__PURE__ */ e("rect", { className: "sd-stl__a", x: "70", y: "4", width: "320", height: "12", rx: "2" }),
      /* @__PURE__ */ e("text", { x: "0", y: "32", children: a }),
      /* @__PURE__ */ e("rect", { className: "sd-stl__b", x: "190", y: "22", width: "320", height: "12", rx: "2" }),
      /* @__PURE__ */ e("rect", { className: "sd-stl__c", x: "512", y: "22", width: "118", height: "12", rx: "2" }),
      /* @__PURE__ */ e("text", { x: "0", y: "50", children: l }),
      /* @__PURE__ */ e("rect", { className: "sd-stl__d", x: "270", y: "40", width: "320", height: "12", rx: "2" }),
      /* @__PURE__ */ e("path", { className: "sd-stl__axis", d: "M70 62H660M70 58v8M190 58v8M270 58v8M630 58v8" }),
      /* @__PURE__ */ i("g", { className: "sd-stl__t", children: [
        /* @__PURE__ */ e("text", { x: "70", y: "80", children: "0" }),
        /* @__PURE__ */ e("text", { x: "190", y: "80", children: "120" }),
        /* @__PURE__ */ e("text", { x: "270", y: "80", children: "200" }),
        /* @__PURE__ */ e("text", { x: "630", y: "80", children: F.staggerEnd })
      ] })
    ] }) })
  );
}
function Qa() {
  const n = H(null), [s, a] = A(!1);
  return re(() => {
    if (!n.current || typeof IntersectionObserver > "u") {
      a(!0);
      return;
    }
    const l = new IntersectionObserver((t) => {
      t.some((d) => d.isIntersecting) && (a(!0), l.disconnect());
    });
    return l.observe(n.current), () => l.disconnect();
  }, []), [n, s];
}
function Xa({ state: n, duration: s, left: a, onListen: l, onRetry: t, drawn: d, className: r }) {
  const o = (b) => d ? /* @__PURE__ */ e("span", { className: "sd-listen__disc", "aria-hidden": "true", children: /* @__PURE__ */ e(D, { name: b, size: 16, filled: b === "play" || b === "pause" }) }) : /* @__PURE__ */ e(D, { name: b, size: 16 });
  if (n === "none") return /* @__PURE__ */ i("span", { className: m("sd-listen is-none", d && "sd-listen--drawn", r), children: [
    o("mic"),
    Q.none
  ] });
  const c = n === "loading" ? Q.loading : n === "error" ? Q.error : n === "playing" ? Q.pause(a ? Q.left(a) : s) : n === "paused" ? Q.resume(a ? Q.left(a) : s) : n === "ended" ? Q.again(s) : Q.listen(s), h = n !== "loading" && n !== "error";
  return /* @__PURE__ */ i("button", { type: "button", className: m("sd-listen", `is-${n}`, d && "sd-listen--drawn", r), "aria-busy": n === "loading" || void 0, onClick: n === "error" ? t : l, "aria-pressed": h ? n === "playing" : void 0, children: [
    o(n === "loading" ? "spinner" : n === "error" ? "retry" : n === "playing" ? "pause" : "play"),
    c,
    (n === "playing" || d && h) && /* @__PURE__ */ i("span", { className: "sd-listen__wave", "aria-hidden": "true", children: [
      /* @__PURE__ */ e("i", {}),
      /* @__PURE__ */ e("i", {}),
      /* @__PURE__ */ e("i", {}),
      /* @__PURE__ */ e("i", {})
    ] })
  ] });
}
function Za({ duration: n, drawn: s, className: a }) {
  const l = Q.states, t = (r, o) => /* @__PURE__ */ i("div", { className: "sd-listenst__row", children: [
    /* @__PURE__ */ e("span", { className: "sd-listenst__name", children: r }),
    o
  ] }), d = (r, o, c, h = {}) => /* @__PURE__ */ i("span", { className: m("sd-listen", r, s && "sd-listen--drawn"), ...h, children: [
    s ? /* @__PURE__ */ e("span", { className: "sd-listen__disc", "aria-hidden": "true", children: /* @__PURE__ */ e(D, { name: o, size: 16, filled: o === "play" }) }) : /* @__PURE__ */ e(D, { name: o, size: 16 }),
    c
  ] });
  return /* @__PURE__ */ i("div", { className: m("sd-listenst", s && "sd-listenst--drawn", a), children: [
    t(l.hover, d("is-ready", "play", Q.listen(n), { "data-force": "hover" })),
    t(l.focus, d("is-ready", "play", Q.listen(n), { "data-force": "focus" })),
    t(l.loading, d("is-loading", "spinner", Q.loading, { "aria-busy": !0 })),
    t(l.error, d("is-error", "error", Q.error, { role: "alert" })),
    t(l.none, d("is-none", "mic", Q.none, { "aria-disabled": !0 }))
  ] });
}
function Ja({ title: n, line: s, time: a, duration: l, playing: t, onToggle: d, onBack: r, onClose: o, progress: c, drawn: h, className: b }) {
  const u = /* @__PURE__ */ i("section", { className: m("sd-dock", c !== void 0 && "has-progress", h && "sd-dock--drawn", b), "aria-label": `Audio: ${n}`, children: [
    c !== void 0 && /* @__PURE__ */ i("svg", { className: "sd-dock__bar", width: "100%", height: "4", "aria-hidden": "true", focusable: "false", children: [
      /* @__PURE__ */ e("rect", { className: "sd-dock__track", width: "100%", height: "4" }),
      /* @__PURE__ */ e("rect", { className: "sd-dock__fill", width: `${Math.max(0, Math.min(1, c)) * 100}%`, height: "4" })
    ] }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-dock__btn", "aria-label": t ? "Pause" : "Play", onClick: d, children: /* @__PURE__ */ e(D, { name: t ? "pause" : "play" }) }),
    /* @__PURE__ */ i("div", { className: "sd-dock__main", children: [
      /* @__PURE__ */ e("p", { className: "sd-dock__t", children: n }),
      !h && /* @__PURE__ */ e("p", { className: "sd-dock__line", "aria-live": "polite", children: s }),
      /* @__PURE__ */ i("p", { className: "sd-dock__time", children: [
        a,
        " / ",
        l
      ] })
    ] }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-dock__btn", "aria-label": "Back 10 seconds", onClick: r, children: h ? /* @__PURE__ */ i(W, { children: [
      /* @__PURE__ */ e(D, { name: "undo", size: 18 }),
      "10"
    ] }) : /* @__PURE__ */ e(D, { name: "undo" }) }),
    o && /* @__PURE__ */ e("button", { type: "button", className: "sd-dock__btn", "aria-label": "Stop and close the player", onClick: o, children: /* @__PURE__ */ e(D, { name: "close" }) })
  ] });
  return h ? /* @__PURE__ */ i("div", { className: "sd-dockwrap", children: [
    /* @__PURE__ */ e("p", { className: "sd-dockwrap__line", "aria-live": "polite", children: s }),
    u
  ] }) : u;
}
const gs = ["public", "company", "reading", "proposal", "illustrative"];
function el({ shown: n, all: s, className: a }) {
  return /* @__PURE__ */ e("ul", { className: m("sd-tagcounts", a), "aria-label": "Findings shown, by status tag", children: gs.map((l) => /* @__PURE__ */ i("li", { children: [
    /* @__PURE__ */ e(ne, { kind: l }),
    /* @__PURE__ */ e("span", { className: "sd-tagcounts__n", children: n[l] ?? 0 }),
    /* @__PURE__ */ i("span", { className: "sd-tagcounts__all", children: [
      "of ",
      s[l] ?? 0,
      " in all areas"
    ] })
  ] }, l)) });
}
function sl({ items: n, label: s = "Recently changed", className: a }) {
  return /* @__PURE__ */ e("section", { className: m("sd-recent", a), "aria-label": s, children: n.length ? /* @__PURE__ */ e("ol", { className: "sd-recent__list", children: n.map((l) => /* @__PURE__ */ i("li", { children: [
    /* @__PURE__ */ e("time", { className: "sd-recent__d", children: l.date }),
    /* @__PURE__ */ e("span", { className: "sd-recent__f", children: l.finding }),
    /* @__PURE__ */ e("span", { className: "sd-recent__m", children: l.moved })
  ] }, l.date + l.finding)) }) : /* @__PURE__ */ e("p", { className: "sd-recent__none", children: "Nothing changed in the areas shown." }) });
}
function al({ measured: n, notMeasured: s, title: a, className: l }) {
  const t = s.length, d = 34, r = 60, o = r + t * d * 2;
  return /* @__PURE__ */ i("figure", { className: m("sd-lit", l), children: [
    /* @__PURE__ */ i("svg", { width: o, height: o, viewBox: `0 0 ${o} ${o}`, role: "img", "aria-label": `${a}. Measured: ${n}. Not measured: ${s.join(", ")}.`, children: [
      s.map((c, h) => {
        const b = h * d;
        return /* @__PURE__ */ i("g", { children: [
          /* @__PURE__ */ e("rect", { className: "sd-lit__ring", x: b + 2, y: b + 2, width: o - 2 * b - 4, height: o - 2 * b - 4 }),
          /* @__PURE__ */ e("text", { className: "sd-lit__t", x: b + 10, y: b + 24, children: c })
        ] }, c);
      }),
      /* @__PURE__ */ e("rect", { className: "sd-lit__core", x: t * d, y: t * d, width: r, height: r })
    ] }),
    /* @__PURE__ */ i("figcaption", { className: "sd-lit__cap", children: [
      /* @__PURE__ */ e("span", { className: "sd-lit__key is-core", "aria-hidden": "true" }),
      " ",
      n,
      ": measured · ",
      /* @__PURE__ */ e("span", { className: "sd-lit__key", "aria-hidden": "true" }),
      " dashed: not measured"
    ] }),
    /* @__PURE__ */ e("ul", { className: "sd-lit__limits", "aria-label": "What this does not establish", children: s.map((c) => /* @__PURE__ */ i("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-lit__key", "aria-hidden": "true" }),
      c,
      ": not measured"
    ] }, c)) })
  ] });
}
function ll({ findings: n, onSend: s, example: a, exampleLabel: l = ae.fillExample, onAnnounce: t, className: d }) {
  const r = z(void 0, "ss"), [o, c] = A({ email: "", finding: "", link: "", note: "" }), [h, b] = A(!1), [u, y] = A(!1), k = {
    email: /^\S+@\S+\.\S+$/.test(o.email) ? "" : "Enter an email address, like name@example.com, so we can reply.",
    finding: o.finding ? "" : "Choose which finding the source is for.",
    link: /^https:\/\/\S+\.\S+/.test(o.link) ? "" : "Enter the full address of the source, starting with https://"
  }, g = Object.entries(k).filter(([, N]) => N).map(([N, B]) => ({ fieldId: `${r}-${N}`, message: B })), [$, v] = A([]), _ = ae.transcript, p = (N) => {
    if (!t) return;
    const B = N !== "note" && h ? k[N] : "", M = N === "email" ? "We only use this to reply about the source." : N === "link" ? "The full address, starting with https://" : N === "finding" && o.finding ? `${o.finding}.` : "";
    t({ who: _.focus, line: _.field(_.labels[N], N === "note" ? _.optional : _.required, _.roles[N], B, M) });
  }, L = (N) => {
    if (N.preventDefault(), b(!0), v(g), g.length) {
      t == null || t({ who: _.alert, line: _.summary(g.map((B) => B.message)) });
      return;
    }
    y(!0), s == null || s(o), t == null || t({ who: _.status, line: _.sent(o.email) });
  };
  return u ? /* @__PURE__ */ i("div", { className: m("sd-suggest is-sent", d), role: "status", children: [
    /* @__PURE__ */ e("p", { className: "sd-suggest__h", children: "Suggestion sent" }),
    /* @__PURE__ */ i("p", { children: [
      "Thank you. The research owner will check the source for “",
      o.finding,
      "” and reply to ",
      o.email,
      ". Nothing on the finding changes until the source has been read."
    ] }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary", onClick: () => {
      y(!1), b(!1), c({ email: "", finding: "", link: "", note: "" }), t == null || t({ who: _.before, line: _.start });
    }, children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: "Suggest another source" }) })
  ] }) : /* @__PURE__ */ i("form", { className: m("sd-suggest", d), noValidate: !0, onSubmit: L, "aria-label": "Suggest a source", children: [
    $.length > 0 && /* @__PURE__ */ e(ns, { title: `There ${$.length === 1 ? "is 1 problem" : `are ${$.length} problems`} with the form`, errors: $ }),
    /* @__PURE__ */ e(Oe, { id: `${r}-email`, label: "Email address (required)", type: "email", hint: "We only use this to reply about the source.", value: o.email, error: h ? k.email : void 0, onFocus: () => p("email"), onChange: (N) => c({ ...o, email: N.target.value }) }),
    /* @__PURE__ */ e(is, { id: `${r}-finding`, label: "Which finding is it for? (required)", value: o.finding, error: h ? k.finding : void 0, onFocus: () => p("finding"), options: [{ value: "", label: "Choose a finding" }, ...n.map((N) => ({ value: N, label: N }))], onChange: (N) => c({ ...o, finding: N.target.value }) }),
    /* @__PURE__ */ e(Oe, { id: `${r}-link`, label: "Link to the source (required)", hint: "The full address, starting with https://", value: o.link, error: h ? k.link : void 0, onFocus: () => p("link"), onChange: (N) => c({ ...o, link: N.target.value }) }),
    /* @__PURE__ */ e(ts, { id: `${r}-note`, label: "Note for the research owner (optional)", value: o.note, onFocus: () => p("note"), onChange: (N) => c({ ...o, note: N.target.value }) }),
    /* @__PURE__ */ i("div", { className: "sd-suggest__acts", children: [
      /* @__PURE__ */ e("button", { type: "submit", className: "sd-btn sd-btn--primary", children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: "Send the suggestion" }) }),
      a && /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary", onClick: () => c(a), children: /* @__PURE__ */ e("span", { className: "sd-btn__label", children: l }) })
    ] })
  ] });
}
const vs = { measured: "Measured", shownOnce: "Shown once", outside: Ge.outsideRange, notMeasured: "Not measured" };
function nl({ state: n, words: s, className: a }) {
  return /* @__PURE__ */ i("span", { className: m("sd-claim", a), children: [
    /* @__PURE__ */ e("span", { className: `sd-claim__mk is-${n}`, "aria-hidden": "true" }),
    s ?? vs[n]
  ] });
}
const ys = ["public", "company", "reading", "proposal", "illustrative"];
function il({ counts: n, label: s = "Findings by status tag", className: a }) {
  const l = ys.filter((t) => (n[t] ?? 0) > 0);
  return /* @__PURE__ */ e("ul", { className: m("sd-tagsq", a), "aria-label": s, children: l.map((t) => /* @__PURE__ */ i("li", { className: "sd-tagsq__g", children: [
    /* @__PURE__ */ e("span", { className: "sd-tagsq__sqs", "aria-hidden": "true", children: Array.from({ length: n[t] }, (d, r) => /* @__PURE__ */ e("span", { className: `sd-tagsq__sq is-${t}`, children: t === "company" && /* @__PURE__ */ e("span", { className: "sd-tagsq__c", children: "C" }) }, r)) }),
    /* @__PURE__ */ i("span", { className: "sd-tagsq__l", children: [
      /* @__PURE__ */ e("b", { children: n[t] }),
      " ",
      Ve[t].toLowerCase()
    ] })
  ] }, t)) });
}
function tl({ children: n, after: s, suggestion: a, acceptLabel: l, acceptedText: t, markLabel: d = U.markLabel, className: r }) {
  const [o, c] = A("waiting"), [h, b] = A(!1), u = z(void 0, "sug");
  return /* @__PURE__ */ i("div", { className: m("sd-msug", r), children: [
    /* @__PURE__ */ e("div", { className: "sd-msug__para", children: o === "accepted" && s ? s : n }),
    o === "waiting" && /* @__PURE__ */ e("button", { type: "button", className: "sd-msug__mark", "aria-expanded": h, "aria-controls": `${u}-c`, "aria-label": d, onClick: () => b(!h), children: /* @__PURE__ */ e(D, { name: "edit", size: 16 }) }),
    o === "waiting" && h && /* @__PURE__ */ i("div", { className: "sd-msug__card", id: `${u}-c`, children: [
      /* @__PURE__ */ e("p", { className: "sd-msug__lab", children: U.suggestionLabel }),
      /* @__PURE__ */ e("p", { className: "sd-msug__text", children: a }),
      /* @__PURE__ */ i("div", { className: "sd-msug__acts", children: [
        /* @__PURE__ */ e(ce, { size: "sm", onClick: () => {
          c("accepted"), b(!1);
        }, children: l }),
        /* @__PURE__ */ e(ce, { size: "sm", variant: "secondary", onClick: () => {
          c("dismissed"), b(!1);
        }, children: U.dismiss })
      ] })
    ] }),
    o !== "waiting" && /* @__PURE__ */ i("p", { className: "sd-msug__done", role: "status", children: [
      o === "accepted" ? t : U.dismissed,
      " ",
      /* @__PURE__ */ e(ce, { size: "sm", variant: "quiet", onClick: () => {
        c("waiting"), b(!0);
      }, children: U.undo })
    ] })
  ] });
}
function dl({ term: n, children: s }) {
  return /* @__PURE__ */ e(rs, { content: /* @__PURE__ */ i(W, { children: [
    /* @__PURE__ */ i("strong", { children: [
      n,
      ":"
    ] }),
    " ",
    s
  ] }), children: /* @__PURE__ */ e("button", { type: "button", className: "sd-term", children: n }) });
}
function rl({ questions: n, className: s }) {
  const [a, l] = A(-1);
  return /* @__PURE__ */ i("div", { className: m("sd-askab", s), children: [
    /* @__PURE__ */ i("p", { className: "sd-askab__k", children: [
      /* @__PURE__ */ e(D, { name: "help", size: 16 }),
      " ",
      U.askAbout
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-askab__chips", role: "group", "aria-label": U.askAbout, children: n.map((t, d) => /* @__PURE__ */ e("button", { type: "button", className: "sd-askab__chip", "aria-pressed": a === d, onClick: () => l(a === d ? -1 : d), children: t.q }, t.q)) }),
    /* @__PURE__ */ e("div", { "aria-live": "polite", children: a >= 0 && /* @__PURE__ */ i("div", { className: "sd-askab__ans", children: [
      /* @__PURE__ */ e("p", { className: "sd-askab__lab", children: qe }),
      /* @__PURE__ */ e("p", { className: "sd-askab__text", children: n[a].a })
    ] }) })
  ] });
}
function cl({ className: n }) {
  const s = [["default", U.chipStates.default], ["hover", U.chipStates.hover], ["focus", U.chipStates.focus], ["on", U.chipStates.asked], ["none", U.chipStates.none]];
  return /* @__PURE__ */ e("div", { className: m("sd-askab__states", n), "aria-hidden": "true", children: s.map(([a, l]) => /* @__PURE__ */ e("span", { className: m("sd-askab__chip", a === "on" && "is-on", a === "none" && "is-none"), "data-force": a === "hover" || a === "focus" ? a : void 0, children: l }, a)) });
}
function ol({ className: n }) {
  return /* @__PURE__ */ i("div", { className: m("sd-msug__states", n), children: [
    /* @__PURE__ */ i("span", { className: "sd-msug__st", children: [
      /* @__PURE__ */ e("span", { className: "sd-msug__mark is-pic", "aria-hidden": "true", children: /* @__PURE__ */ e(D, { name: "edit", size: 16 }) }),
      U.markStates.waiting
    ] }),
    /* @__PURE__ */ i("span", { className: "sd-msug__st", children: [
      /* @__PURE__ */ e("span", { className: "sd-msug__mark is-pic is-open", "aria-hidden": "true", children: /* @__PURE__ */ e(D, { name: "edit", size: 16 }) }),
      U.markStates.open
    ] }),
    /* @__PURE__ */ i("span", { className: "sd-msug__st", children: [
      /* @__PURE__ */ e("span", { className: "sd-msug__ring", "aria-hidden": "true" }),
      U.markStates.dismissed
    ] })
  ] });
}
function hl({ before: n, term: s, after: a, children: l, className: t }) {
  return /* @__PURE__ */ i("div", { className: m("sd-termopen", t), children: [
    /* @__PURE__ */ i("p", { className: "sd-termopen__p", children: [
      n,
      /* @__PURE__ */ e("span", { className: "sd-term is-pic", children: s }),
      a
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-termopen__def", children: l })
  ] });
}
function ml({ className: n }) {
  return /* @__PURE__ */ i("div", { className: m("sd-genkey", n), children: [
    /* @__PURE__ */ i("span", { className: "sd-genkey__lab", children: [
      /* @__PURE__ */ e("i", { "aria-hidden": "true" }),
      qe
    ] }),
    /* @__PURE__ */ i("span", { className: "sd-genkey__cap", children: [
      U.inCopied,
      " ",
      /* @__PURE__ */ e("code", { className: "sd-genkey__code", children: U.copiedLabel })
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-genkey__cap", children: U.neverPill })
  ] });
}
const ks = 1 / 200;
function ul({
  title: n,
  bars: s,
  unit: a = "%",
  max: l,
  ticks: t,
  size: d = "lg",
  format: r,
  showTitle: o,
  caption: c,
  textEquivalent: h,
  showText: b = !0,
  className: u
}) {
  var L;
  const y = z(void 0, "bars");
  Me("ScaledBars", a, s);
  const k = s.map((N) => N.value).filter((N) => N !== null), g = l ?? (a === "%" ? 100 : Math.max(5, ...k));
  if (!(g > 0)) throw new se("ScaledBars", "the scale needs a top above zero.");
  for (const N of k) {
    if (N < 0) throw new se("ScaledBars", `the axis starts at zero; ${N} is below it.`);
    if (N > g) throw new se("ScaledBars", `${N} is above the top of the scale (${g}).`);
  }
  const $ = t ?? (a === "%" && g === 100 ? [0, 25, 50, 75, 100] : [0, g]);
  if ($[0] !== 0) throw new se("ScaledBars", "the first tick must be zero.");
  if ($.some((N) => N < 0 || N > g)) throw new se("ScaledBars", "ticks must lie on the scale.");
  const v = r ?? ((N) => a === "%" ? `${N}%` : `${N} ${a}`), _ = d === "lg" ? 22 : d === "md" ? 18 : 8, p = a === "%" ? "0 to 100%" : `0 to ${v(g)}`;
  return /* @__PURE__ */ i("figure", { className: m("sd-pic", "sd-bars", `sd-bars--${d}`, u), "aria-labelledby": y, children: [
    /* @__PURE__ */ e(De, { id: y, visible: o, children: n }),
    s.map((N, B) => /* @__PURE__ */ i("div", { className: "sd-bars__row", children: [
      d !== "sm" && /* @__PURE__ */ i("div", { className: "sd-bars__label", children: [
        /* @__PURE__ */ e("span", { children: N.label }),
        /* @__PURE__ */ e("span", { className: "sd-bars__value", children: N.value === null ? N.missingLabel ?? te.notRecorded : v(N.value) })
      ] }),
      /* @__PURE__ */ i("svg", { className: "sd-bars__track", width: "100%", height: _, role: "img", focusable: "false", children: [
        /* @__PURE__ */ e("title", { children: N.value === null ? `${N.label}: ${N.missingLabel ?? te.notRecorded}` : `Bar on a ${p} axis: ${N.label}, ${v(N.value)}` }),
        N.value === null ? /* @__PURE__ */ e("rect", { className: "sd-bars__none", x: ".75", y: ".75", width: "99.5%", height: _ - 1.5, rx: "2" }) : /* @__PURE__ */ i(W, { children: [
          /* @__PURE__ */ e("rect", { className: "sd-bars__bg", x: "0", y: "0", width: "100%", height: _, rx: d === "sm" ? 2 : 3 }),
          /* @__PURE__ */ e(
            "rect",
            {
              className: m("sd-bars__fill", N.tone === "before" && "sd-bars__fill--before"),
              x: "0",
              y: "0",
              width: ie(N.value / g),
              height: _,
              rx: d === "sm" ? 2 : 3,
              "data-value": N.value
            }
          ),
          N.value > 0 && N.value / g < ks && /* @__PURE__ */ e("line", { className: "sd-bars__stub", x1: "0", x2: "10", y1: _ / 2, y2: _ / 2, "data-stub": "true" })
        ] })
      ] })
    ] }, B)),
    d === "sm" ? /* @__PURE__ */ e("p", { className: "sd-bars__caption", children: c ?? `${(L = s[0]) == null ? void 0 : L.label}, ${p} scale` }) : /* @__PURE__ */ i("svg", { className: "sd-bars__axis", width: "100%", height: "24", "aria-hidden": "true", focusable: "false", children: [
      /* @__PURE__ */ e("line", { className: "sd-bars__axisline", x1: "0", x2: "100%", y1: "1", y2: "1" }),
      $.map((N, B) => {
        const M = ie(N / g);
        return /* @__PURE__ */ i("g", { children: [
          /* @__PURE__ */ e("line", { className: "sd-bars__tick", x1: M, x2: M, y1: "1", y2: "7" }),
          /* @__PURE__ */ e("text", { className: "sd-bars__ticklabel", x: M, y: "21", textAnchor: N === 0 ? "start" : N === g ? "end" : "middle", children: B === $.length - 1 ? a === "%" ? `${N}%` : `${N} ${a}` : N })
        ] }, N);
      })
    ] }),
    /* @__PURE__ */ e(Te, { show: d !== "sm" && b, children: h ?? /* @__PURE__ */ i("ul", { children: [
      s.map((N, B) => /* @__PURE__ */ i("li", { children: [
        N.label,
        ": ",
        N.value === null ? N.missingLabel ?? te.notRecorded : v(N.value)
      ] }, B)),
      /* @__PURE__ */ i("li", { children: [
        "Scale: ",
        p
      ] })
    ] }) })
  ] });
}
function _l({ label: n, bars: s, max: a = 100, footer: l, className: t }) {
  const d = s.length * 54 + 4;
  return /* @__PURE__ */ i("div", { className: m("sd-ibars", t), children: [
    /* @__PURE__ */ e("svg", { width: "100%", height: d, role: "img", "aria-label": n, className: "sd-ibars__svg", children: s.map((r, o) => {
      const c = o * 54;
      return /* @__PURE__ */ i("g", { children: [
        /* @__PURE__ */ e("text", { className: "sd-ibars__l", x: "0", y: c + 16, children: r.label }),
        r.value === null ? /* @__PURE__ */ e("rect", { className: "sd-ibars__none", x: ".75", y: c + 24, width: "99%", height: "22" }) : /* @__PURE__ */ e("rect", { className: "sd-ibars__fill", x: "0", y: c + 24, width: `${+(Math.max(0, Math.min(a, r.value)) / a * 97).toFixed(2)}%`, height: "22" }),
        /* @__PURE__ */ e("text", { className: m("sd-ibars__in", r.value === null && "is-none"), x: "10", y: c + 40, children: r.inside })
      ] }, o);
    }) }),
    l && /* @__PURE__ */ e("div", { className: "sd-ibars__foot", children: l })
  ] });
}
const ke = { checked: "Checked", notChecked: $e.notChecked, notStated: $e.notStated };
function pl({ title: n, columns: s, rows: a, example: l, note: t, className: d }) {
  for (const c of a) {
    if (c.marks.length !== s.length) throw new se("CheckGrid", `"${c.label}" has ${c.marks.length} marks for ${s.length} columns. Mark every cell; a gap is "notStated" or "notChecked", never left out.`);
    for (const h of c.marks) if (!(h in ke)) throw new se("CheckGrid", `"${c.label}" has an unknown mark "${String(h)}".`);
  }
  const r = z(void 0, "checkgrid"), o = (c) => /* @__PURE__ */ e("span", { className: m("sd-checkgrid__mark", `sd-checkgrid__mark--${c}`), role: "img", "aria-label": ke[c], children: c === "notStated" ? "–" : "" });
  return /* @__PURE__ */ i("figure", { className: m("sd-checkgrid", d), "aria-labelledby": r, children: [
    /* @__PURE__ */ i("figcaption", { className: "sd-checkgrid__head", children: [
      /* @__PURE__ */ e("span", { className: "sd-checkgrid__title", id: r, children: n }),
      /* @__PURE__ */ i("span", { className: "sd-checkgrid__key", "aria-hidden": "true", children: [
        ["checked", "notChecked", "notStated"].map((c) => /* @__PURE__ */ i("span", { className: "sd-checkgrid__keyitem", children: [
          o(c),
          ke[c]
        ] }, c)),
        l && /* @__PURE__ */ e(ne, { kind: "illustrative", children: "Example labels" })
      ] })
    ] }),
    /* @__PURE__ */ e(Se, { label: `${n}, scrolls sideways`, className: "sd-frame--flat sd-checkgrid__wrap", children: /* @__PURE__ */ i("table", { className: "sd-checkgrid__table", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ i("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: l ? "Source (example)" : "Source" }),
        s.map((c) => /* @__PURE__ */ e("th", { scope: "col", children: c }, c))
      ] }) }),
      /* @__PURE__ */ e("tbody", { children: a.map((c) => /* @__PURE__ */ i("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "row", children: c.label }),
        c.marks.map((h, b) => /* @__PURE__ */ e("td", { children: o(h) }, b))
      ] }, c.label)) })
    ] }) }),
    t && /* @__PURE__ */ e("p", { className: "sd-checkgrid__note", children: t })
  ] });
}
const Nl = j(function({ onSand: s, onDark: a, className: l, ...t }, d) {
  return /* @__PURE__ */ e("a", { ref: d, className: m("sd-link", s && "sd-link--sand", a && "sd-link--dark", l), ...t });
}), ws = j(function({ href: s, children: a, onSand: l, fileMax: t, className: d, ...r }, o) {
  const c = a ?? s, h = Qe(c, t);
  return h === c.replace(/^[a-z]+:\/\//i, "").replace(/\/$/, "") ? /* @__PURE__ */ e("a", { ref: o, href: s, className: m("sd-link", "sd-cutlink", l && "sd-link--sand", d), ...r, children: c }) : /* @__PURE__ */ i("a", { ref: o, href: s, title: c, className: m("sd-link", "sd-cutlink", "is-cut", l && "sd-link--sand", d), ...r, children: [
    /* @__PURE__ */ e("span", { className: "sd-cutlink__short", "aria-hidden": "true", children: h }),
    /* @__PURE__ */ e("span", { className: "sd-cutlink__full", children: c })
  ] });
}), bl = j(function({
  caption: s,
  showCaption: a,
  columns: l,
  rows: t,
  rowKey: d,
  selectable: r,
  selected: o,
  onSelect: c,
  selectedLabel: h,
  notRecorded: b = te.notRecorded,
  maxHeight: u = "none",
  rowNoun: y = ["row", "rows"],
  defaultSelected: k = null,
  sort: g,
  onSortChange: $,
  cards: v,
  selectedLine: _ = !0,
  className: p
}, L) {
  const [N, B] = A({ key: "", dir: "none" }), M = g ?? N, f = (x) => {
    B(x), $ == null || $(x);
  }, [w, C] = A(k), [S, I] = A(!1), O = o === void 0 ? w : o, P = ze(() => {
    const x = l.find((K) => K.key === M.key);
    if (!(x != null && x.sortValue) || M.dir === "none") return t;
    const R = x.sortValue;
    return t.map((K, G) => ({ r: K, i: G })).sort((K, G) => {
      const me = R(K.r), ue = R(G.r);
      return me === null && ue === null ? K.i - G.i : me === null ? 1 : ue === null ? -1 : M.dir === "asc" ? me - ue : ue - me;
    }).map((K) => K.r);
  }, [t, l, M]), T = (x) => {
    const R = M.key !== x || M.dir === "none" ? "desc" : M.dir === "desc" ? "asc" : "none";
    f({ key: x, dir: R });
  }, q = (x) => {
    const R = O === x ? null : x;
    o === void 0 && C(R), c == null || c(R);
  }, Z = (x, R) => {
    if (x.sortValue && x.sortValue(R) === null && !x.render) return /* @__PURE__ */ i("span", { className: "sd-table__nr", children: [
      /* @__PURE__ */ e("span", { className: "sd-table__nrmark", "aria-hidden": "true" }),
      b
    ] });
    if (x.render) return x.render(R);
    if (x.scale && x.sortValue) return Ze(x.sortValue(R) / (x.scale === "crore" ? Je : es), "indian", x.decimals ?? 2);
    const K = R[x.key];
    return x.link && typeof K == "string" && K ? /* @__PURE__ */ e(ws, { href: K }) : K == null || K === "" ? ss : String(K);
  }, ee = l.filter((x) => x.sortValue), E = ee[0], X = E && M.key === E.key ? M.dir : "none", oe = X === "none" ? "desc" : X === "desc" ? "asc" : "none", Be = l.find((x) => x.primary), ve = O ? t.find((x) => d(x) === O) : void 0, he = (x) => x.scale ? `${x.header}, ${x.currency ? `${x.currency} ` : ""}${x.scale}` : x.header, Ee = ve ? h ? h(ve) : Be ? String(ve[Be.key] ?? "") : O : null;
  return /* @__PURE__ */ i("div", { className: m("sd-tablewrap", u === "md" && "sd-tablewrap--md", S && "is-grid", v && "is-cards", p), tabIndex: u === "md" || S ? 0 : void 0, role: u === "md" || S ? "region" : void 0, "aria-label": u === "md" || S ? s : void 0, children: [
    r && _ && /* @__PURE__ */ e("p", { className: "sd-table__selected", role: "status", children: Ee ? `Selected: ${Ee}` : "Nothing selected" }),
    /* @__PURE__ */ i("div", { className: "sd-table__phonebar", children: [
      /* @__PURE__ */ e("span", { className: "sd-table__count", children: `${t.length} ${t.length === 1 ? y[0] : y[1]}` }),
      !v && /* @__PURE__ */ e("button", { type: "button", className: "sd-table__psort", onClick: () => I(!S), children: S ? ye.showCards : ye.showTable }),
      !S && ee.length === 1 && E && /* @__PURE__ */ e(
        "button",
        {
          type: "button",
          className: "sd-table__psort",
          "aria-label": `${E.header}, ${X === "none" ? "not sorted" : X === "desc" ? "highest first" : "lowest first"}. Sort ${oe === "none" ? "back to the original order" : oe === "desc" ? "highest first" : "lowest first"}`,
          onClick: () => T(E.key),
          children: X === "none" ? "Sort: original" : X === "desc" ? "Sort: highest" : "Sort: lowest"
        }
      ),
      !S && ee.length > 1 && ee.map((x) => {
        const R = M.key === x.key ? M.dir : "none", K = R === "none" ? "desc" : R === "desc" ? "asc" : "none";
        return /* @__PURE__ */ e(
          "button",
          {
            type: "button",
            className: "sd-table__psort",
            "aria-pressed": R !== "none",
            "aria-label": `${x.header}, ${R === "none" ? "not sorted" : R === "desc" ? "highest first" : "lowest first"}. Sort ${K === "none" ? "back to the original order" : K === "desc" ? "highest first" : "lowest first"}`,
            onClick: () => T(x.key),
            children: R === "none" ? `Sort: ${x.header}` : R === "desc" ? `${x.header}: highest` : `${x.header}: lowest`
          },
          x.key
        );
      })
    ] }),
    S && /* @__PURE__ */ e("p", { className: "sd-table__boxhint", children: ye.tableBox }),
    /* @__PURE__ */ i("table", { ref: L, className: "sd-table", children: [
      /* @__PURE__ */ e("caption", { className: m(!a && "sd-vh", "sd-table__caption"), children: s }),
      /* @__PURE__ */ e("colgroup", { children: l.map((x) => /* @__PURE__ */ e("col", { width: x.width }, x.key)) }),
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ e("tr", { children: l.map((x) => {
        const R = M.key === x.key ? M.dir : "none", K = R === "asc" ? "ascending" : R === "desc" ? "descending" : void 0;
        return /* @__PURE__ */ i("th", { scope: "col", "aria-sort": x.sortValue ? K ?? "none" : void 0, className: m((x.align === "end" || x.scale) && "is-end"), children: [
          x.sortValue ? /* @__PURE__ */ i("button", { type: "button", className: "sd-table__sort", onClick: () => T(x.key), children: [
            he(x),
            /* @__PURE__ */ e(D, { name: R === "asc" ? "chevronUp" : R === "desc" ? "chevronDown" : "minus", size: 16 }),
            /* @__PURE__ */ e("span", { className: "sd-vh", children: R === "none" ? ", not sorted" : R === "desc" ? ", sorted high to low" : ", sorted low to high" })
          ] }) : he(x),
          x.sortValue && !x.render && /* @__PURE__ */ i("span", { className: "sd-vh", children: [
            " ",
            Xe
          ] })
        ] }, x.key);
      }) }) }),
      /* @__PURE__ */ e("tbody", { children: P.map((x) => {
        const R = d(x), K = O === R;
        return /* @__PURE__ */ e("tr", { className: m("sd-table__row", K && "is-selected"), children: l.map((G) => /* @__PURE__ */ e("td", { "data-label": he(G), className: m((G.align === "end" || G.scale) && "is-end", G.scale ? "is-number" : G.tone && `is-${G.tone}`, G.primary && "is-primary", G.link && "is-link"), children: G.primary && r ? /* @__PURE__ */ i("button", { type: "button", className: "sd-table__pick", "aria-pressed": K, onClick: () => q(R), children: [
          K && /* @__PURE__ */ e(D, { name: "check", size: 16, className: "sd-table__tick" }),
          Z(G, x)
        ] }) : v && G.sortValue ? /* @__PURE__ */ i("span", { className: "sd-table__clabel", children: [
          `${he(G)}: `,
          Z(G, x)
        ] }) : Z(G, x) }, G.key)) }, R);
      }) })
    ] })
  ] });
});
function fl({ className: n }) {
  const s = ds, a = (l, t, d, r) => /* @__PURE__ */ i("div", { className: "sd-rowstates__one", children: [
    /* @__PURE__ */ e("span", { className: "sd-rowstates__name", children: l }),
    /* @__PURE__ */ e("div", { className: m("sd-rowstates__row", d), "data-force": r, children: r === "focus" ? /* @__PURE__ */ e("span", { className: "sd-rowstates__ring", children: t }) : t })
  ] });
  return /* @__PURE__ */ i("div", { className: m("sd-rowstates", n), children: [
    a(s.states.default, s.looks.default, ""),
    a(s.states.hover, s.looks.hover, "is-hover", "hover"),
    a(s.states.focus, s.looks.focus, "", "focus"),
    a(s.states.selected, s.looks.selected, "is-selected")
  ] });
}
const Fe = 14, de = 120;
function gl({ name: n, ratio: s, need: a = 4.5, decoration: l, className: t }) {
  const d = Math.max(2, Math.min(de, s / Fe * de)), r = (o) => o / Fe * de;
  return /* @__PURE__ */ i("span", { className: m("sd-ruler", l && "sd-ruler--deco", s < a && !l && "sd-ruler--fails", t), children: [
    /* @__PURE__ */ e("span", { className: "sd-ruler__name", children: n }),
    /* @__PURE__ */ i("svg", { className: "sd-ruler__bar", role: "img", "aria-label": ae.ratioSaid(s, a, l), width: de, height: "16", viewBox: `0 0 ${de} 16`, children: [
      /* @__PURE__ */ e("rect", { className: "sd-ruler__track", x: ".5", y: "4.5", width: de - 1, height: "7", rx: "3.5" }),
      /* @__PURE__ */ e("rect", { className: "sd-ruler__fill", x: "0", y: "4", width: d, height: "8", rx: "4" }),
      /* @__PURE__ */ e("rect", { className: "sd-ruler__mark", x: r(3) - 1, y: "0", width: "2", height: "16" }),
      /* @__PURE__ */ e("rect", { className: "sd-ruler__mark", x: r(4.5) - 1, y: "0", width: "2", height: "16" })
    ] }),
    /* @__PURE__ */ i("span", { className: "sd-ruler__val", children: [
      ae.ratio(s),
      l ? ` · ${ae.decorationOnly}` : ""
    ] })
  ] });
}
function vl({ pairs: n, caption: s, className: a }) {
  const t = (d) => d / 21 * 200;
  return /* @__PURE__ */ i("div", { className: m("sd-ctable", a), role: "list", "aria-label": s, children: [
    n.map((d) => /* @__PURE__ */ i("div", { className: "sd-ctable__row", role: "listitem", children: [
      /* @__PURE__ */ e("span", { className: "sd-ctable__name", children: d.name }),
      /* @__PURE__ */ e("span", { className: m("sd-ctable__sw", `sd-ctable__sw--${d.sample}`, d.nonText && "sd-ctable__sw--mark"), "aria-hidden": "true", children: d.nonText ? null : ae.sample }),
      /* @__PURE__ */ e("span", { className: "sd-ctable__r", children: d.ratio.toFixed(1) }),
      /* @__PURE__ */ i("svg", { className: "sd-ctable__bar", role: "img", "aria-label": ae.pairSaid(d.name, d.ratio), height: "16", viewBox: "0 0 200 16", preserveAspectRatio: "none", children: [
        /* @__PURE__ */ e("rect", { className: "sd-ctable__track", x: "0", y: "2", width: 200, height: "12", rx: "2" }),
        /* @__PURE__ */ e("rect", { className: "sd-ctable__fill", x: "0", y: "2", width: Math.max(2, Math.min(200, t(d.ratio))), height: "12", rx: "2" }),
        [3, 4.5, 7].map((r) => /* @__PURE__ */ e("rect", { className: "sd-ctable__tick", x: t(r) - 1, y: "0", width: "2", height: "16" }, r))
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-ctable__lvl", children: ae.level(d.ratio, d.nonText) })
    ] }, d.name)),
    /* @__PURE__ */ e("p", { className: "sd-ctable__key", children: ae.contrastTicks })
  ] });
}
function yl({
  kicker: n,
  title: s,
  dek: a,
  readFirstHref: l,
  readFirstLabel: t = "Read this first",
  tone: d = "light",
  value: r,
  condition: o,
  tag: c,
  scale: h,
  scaleNote: b,
  doesNotEstablish: u,
  figure: y,
  headingLevel: k = 1,
  layout: g,
  compact: $,
  label: v,
  className: _
}) {
  const p = z(void 0, "band"), L = `h${k}`, N = r != null, B = l && /* @__PURE__ */ i("a", { className: "sd-band__first", href: l, children: [
    /* @__PURE__ */ e("span", { className: "sd-disc sd-disc--sm", children: /* @__PURE__ */ e(D, { name: "warning", size: 16 }) }),
    t
  ] }), M = /* @__PURE__ */ i("div", { className: "sd-band__head", children: [
    /* @__PURE__ */ e("p", { className: "sd-band__kicker", children: n }),
    /* @__PURE__ */ e(L, { className: "sd-band__title", id: p, children: s }),
    N && a && /* @__PURE__ */ e("p", { className: "sd-band__dek", children: a })
  ] });
  if (N) {
    const f = u && u.length > 0;
    return /* @__PURE__ */ i("section", { className: m("sd-band", `sd-band--${d}`, "sd-band--lead", g === "phone" && "sd-band--phone", $ && "sd-band--compact", _), "aria-labelledby": v ? void 0 : p, "aria-label": v, children: [
      /* @__PURE__ */ i("div", { className: "sd-band__lead", children: [
        /* @__PURE__ */ e("span", { className: "sd-band__value", children: r }),
        o && /* @__PURE__ */ e("span", { className: "sd-band__condition", children: o }),
        c
      ] }),
      M,
      (h || b) && /* @__PURE__ */ i("div", { className: "sd-band__scale", children: [
        h && /* @__PURE__ */ e(ls, { size: "band", ...h }),
        b && /* @__PURE__ */ e("p", { className: "sd-band__note", children: b })
      ] }),
      (f || B) && /* @__PURE__ */ i("div", { className: "sd-band__limits", children: [
        f && /* @__PURE__ */ i(W, { children: [
          /* @__PURE__ */ e("p", { className: "sd-band__limitlabel", children: as.itDoesNotEstablish }),
          /* @__PURE__ */ e("ul", { children: u.map((w, C) => /* @__PURE__ */ e("li", { children: w }, C)) })
        ] }),
        B
      ] })
    ] });
  }
  return /* @__PURE__ */ i("section", { className: m("sd-band", `sd-band--${d}`, y ? "sd-band--figure" : "sd-band--text", g === "phone" && "sd-band--phone", $ && "sd-band--compact", _), "aria-labelledby": v ? void 0 : p, "aria-label": v, children: [
    M,
    y && /* @__PURE__ */ e("div", { className: "sd-band__figure", children: y }),
    (a || l) && /* @__PURE__ */ i("div", { className: "sd-band__rest", children: [
      a && /* @__PURE__ */ e("p", { className: "sd-band__dek", children: a }),
      B
    ] })
  ] });
}
function kl({ value: n, picture: s, caption: a }) {
  return /* @__PURE__ */ i("div", { className: "sd-bandfig", children: [
    /* @__PURE__ */ i("div", { className: "sd-bandfig__row", children: [
      /* @__PURE__ */ e("span", { className: "sd-bandfig__value", children: n }),
      s
    ] }),
    a && /* @__PURE__ */ e("p", { className: "sd-bandfig__caption", children: a })
  ] });
}
function wl({ items: n, cardCount: s = 4, toggleNoun: a = (r) => `the other ${r}`, phone: l, onOpenChange: t, className: d }) {
  const [r, o] = A(!1), c = z(void 0, "contents"), h = n.slice(0, s), b = n.slice(s);
  return /* @__PURE__ */ i("div", { className: m("sd-contents", l && "is-phone", d), children: [
    /* @__PURE__ */ e("ol", { className: "sd-contents__cards", children: h.map((u, y) => /* @__PURE__ */ i("li", { className: "sd-contents__card", children: [
      /* @__PURE__ */ e("span", { className: "sd-contents__num", "aria-hidden": "true", children: y + 1 }),
      /* @__PURE__ */ i("div", { className: "sd-contents__text", children: [
        u.area && /* @__PURE__ */ e("span", { className: "sd-contents__area", children: u.area }),
        /* @__PURE__ */ i("a", { className: "sd-contents__title", href: u.href, children: [
          /* @__PURE__ */ i("span", { className: "sd-vh", children: [
            y + 1,
            ". "
          ] }),
          u.title
        ] }),
        u.line && /* @__PURE__ */ e("span", { className: "sd-contents__line", children: u.line }),
        u.tag
      ] })
    ] }, y)) }),
    b.length > 0 && /* @__PURE__ */ i(W, { children: [
      /* @__PURE__ */ i("button", { type: "button", className: "sd-btn sd-btn--secondary sd-contents__toggle", "aria-expanded": r, "aria-controls": c, onClick: () => {
        o(!r), t == null || t(!r);
      }, children: [
        /* @__PURE__ */ e(D, { name: r ? "chevronUp" : "chevronDown" }),
        r ? `Hide ${a(b.length)}` : `Show ${a(b.length)}`
      ] }),
      /* @__PURE__ */ e("ol", { className: "sd-contents__rest", id: c, start: s + 1, hidden: !r, children: b.map((u, y) => /* @__PURE__ */ i("li", { className: "sd-contents__row", children: [
        /* @__PURE__ */ e("span", { className: "sd-contents__rn", "aria-hidden": "true", children: s + y + 1 }),
        /* @__PURE__ */ i("a", { className: "sd-contents__rt", href: u.href, children: [
          /* @__PURE__ */ i("span", { className: "sd-vh", children: [
            s + y + 1,
            ". "
          ] }),
          u.title
        ] })
      ] }, y)) })
    ] })
  ] });
}
const Ne = 18, Re = 7;
function $l({ title: n, unit: s, periods: a, showCounts: l = !0, showTitle: t, example: d = !1, textEquivalent: r, showText: o = !0, className: c }) {
  const h = z(void 0, "dots");
  Me("DotTimeline", s[1], a.map((p) => ({ unit: p.unit === s[0] ? s[1] : p.unit }))), a.forEach((p) => p.count !== null && cs("DotTimeline", p.count, `The count for ${p.label}`));
  const u = Math.max(1, ...a.map((p) => p.count ?? 0)) * Ne + 4, y = u + 22 + (l ? 18 : 0), k = a.length, $ = a.filter((p) => p.count !== null).reduce((p, L) => p + (L.count ?? 0), 0), v = `${n}.${d ? " Example split, not a count:" : ""} ${a.map((p) => `${p.longLabel ?? p.label} ${p.count ?? te.notRecorded}`).join(", ")}.`, _ = a.some((p) => p.count === null);
  return /* @__PURE__ */ i("figure", { className: m("sd-pic", "sd-dots", d && "sd-dots--example", c), "aria-labelledby": h, children: [
    /* @__PURE__ */ e(De, { id: h, visible: t, children: n }),
    /* @__PURE__ */ i("svg", { className: "sd-dots__svg", width: "100%", height: y, role: "img", "aria-label": v, children: [
      a.map((p, L) => {
        const N = ie((L + 0.5) / k);
        return /* @__PURE__ */ i("g", { className: "sd-dots__col", children: [
          p.count === null ? /* @__PURE__ */ e("circle", { className: "sd-dots__dot sd-dots__dot--none", cx: N, cy: u - Ne / 2, r: Re - 0.75 }) : Array.from({ length: p.count }, (B, M) => /* @__PURE__ */ e("circle", { className: "sd-dots__dot", cx: N, cy: u - Ne / 2 - M * Ne, r: Re }, M)),
          /* @__PURE__ */ e("text", { className: "sd-dots__label", x: N, y: u + 18, textAnchor: "middle", children: p.label }),
          l && /* @__PURE__ */ e("text", { className: "sd-dots__count", x: N, y: u + 36, textAnchor: "middle", children: p.count === null ? "–" : p.count })
        ] }, L);
      }),
      /* @__PURE__ */ e("line", { className: "sd-dots__base", x1: "0", x2: "100%", y1: u + 0.75, y2: u + 0.75 })
    ] }),
    d && /* @__PURE__ */ i("p", { className: "sd-dots__key", children: [
      /* @__PURE__ */ e("svg", { width: "14", height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-dots__dot", cx: "7", cy: "7", r: "6.25" }) }),
      "Example split: drawn for the design only, until real counts exist"
    ] }),
    _ && /* @__PURE__ */ i("p", { className: "sd-dots__key", children: [
      /* @__PURE__ */ e("svg", { width: "14", height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-dots__dot sd-dots__dot--none", cx: "7", cy: "7", r: "6.25" }) }),
      "Dashed dot: ",
      te.notRecorded
    ] }),
    /* @__PURE__ */ e(Te, { show: o, children: r ?? /* @__PURE__ */ i("ul", { children: [
      a.map((p, L) => /* @__PURE__ */ i("li", { children: [
        p.longLabel ?? p.label,
        ": ",
        p.count === null ? te.notRecorded : `${p.count} ${p.count === 1 ? s[0] : s[1]}`
      ] }, L)),
      /* @__PURE__ */ i("li", { children: [
        "Total recorded: ",
        $,
        " ",
        $ === 1 ? s[0] : s[1]
      ] })
    ] }) })
  ] });
}
function xl({
  title: n,
  unit: s,
  span: a,
  ticks: l,
  checkpoints: t,
  stages: d,
  aboveLabel: r = "Role brief asks",
  belowLabel: o = "Our proposal plans",
  tags: c,
  showTitle: h,
  textEquivalent: b,
  showText: u = !0,
  className: y
}) {
  const k = z(void 0, "clocks");
  if (Me("TwoClocks", s, [...t, ...d]), !(a > 0)) throw new se("TwoClocks", "the axis needs a span above zero.");
  for (const _ of t) if (_.at < 0 || _.at > a) throw new se("TwoClocks", `checkpoint ${_.label} is off the axis.`);
  for (const _ of d) if (_.from < 0 || _.to > a || _.to <= _.from) throw new se("TwoClocks", `stage ${_.label} must run forwards inside 0 to ${a}.`);
  const g = l ?? [0, a / 4, a / 2, 3 * a / 4, a], $ = `Shared axis from 0 to ${a} ${s}. Above, ${r.toLowerCase()}: ${t.map((_) => `${_.label}${_.note ? ` (${_.note})` : ""}`).join(", ")}. Below, ${o.toLowerCase()}: ${d.map((_) => `${_.label}, ${_.from} to ${_.to} ${s}`).join("; ")}.`, v = 100;
  return /* @__PURE__ */ i("figure", { className: m("sd-pic", "sd-clocks", y), "aria-labelledby": k, children: [
    /* @__PURE__ */ i("div", { className: "sd-clocks__head", children: [
      /* @__PURE__ */ e(De, { id: k, visible: h, children: n }),
      c && /* @__PURE__ */ e("span", { className: "sd-clocks__tags", children: c })
    ] }),
    /* @__PURE__ */ e(Se, { label: `${n}, scrolls sideways`, children: /* @__PURE__ */ i("svg", { className: "sd-clocks__svg", width: "100%", height: "206", role: "img", "aria-label": $, children: [
      /* @__PURE__ */ e("text", { className: "sd-clocks__side", x: "0", y: "14", children: r }),
      /* @__PURE__ */ e("text", { className: "sd-clocks__side", x: "0", y: "202", children: o }),
      /* @__PURE__ */ i("svg", { x: "4%", width: "92%", height: "206", overflow: "visible", children: [
        /* @__PURE__ */ e("line", { className: "sd-clocks__axis", x1: "0", x2: "100%", y1: v, y2: v }),
        g.map((_) => {
          const p = ie(_ / a);
          return /* @__PURE__ */ i("g", { children: [
            /* @__PURE__ */ e("line", { className: "sd-clocks__tick", x1: p, x2: p, y1: v - 6, y2: v + 7 }),
            /* @__PURE__ */ e("text", { className: "sd-clocks__ticklabel", x: p, y: v + 24, textAnchor: _ === 0 ? "start" : _ === a ? "end" : "middle", children: _ === a ? `${_} ${s}` : _ })
          ] }, _);
        }),
        t.map((_, p) => {
          const L = _.at / a, N = ie(L), B = L < 0.08 ? "start" : L > 0.92 ? "end" : "middle";
          return /* @__PURE__ */ i("g", { children: [
            /* @__PURE__ */ e("text", { className: "sd-clocks__cp", x: N, y: v - 34, textAnchor: B, children: _.label }),
            _.note && /* @__PURE__ */ e("text", { className: "sd-clocks__note", x: N, y: v - 17, textAnchor: B, children: _.note }),
            /* @__PURE__ */ e("circle", { className: "sd-clocks__ring", cx: N, cy: v, r: "9" }),
            /* @__PURE__ */ e("circle", { className: "sd-clocks__dot", cx: N, cy: v, r: "7" })
          ] }, `c${p}`);
        }),
        d.map((_, p) => {
          const L = ie(_.from / a), N = ie((_.to - _.from) / a), B = `${k}-clip-${p}`;
          return /* @__PURE__ */ i("g", { children: [
            /* @__PURE__ */ e("clipPath", { id: B, children: /* @__PURE__ */ e("rect", { x: L, y: v + 34, width: N, height: "24" }) }),
            /* @__PURE__ */ e("rect", { className: m("sd-clocks__stage", _.committed && "sd-clocks__stage--on"), x: L, y: v + 35, width: N, height: "22", rx: "3", "data-from": _.from, "data-to": _.to }),
            /* @__PURE__ */ e("text", { className: "sd-clocks__stagelabel", x: L, dx: "8", y: v + 50, clipPath: `url(#${B})`, children: _.label })
          ] }, `s${p}`);
        })
      ] })
    ] }) }),
    /* @__PURE__ */ e(Te, { show: u, children: b ?? /* @__PURE__ */ i(W, { children: [
      /* @__PURE__ */ i("p", { children: [
        r,
        ":"
      ] }),
      /* @__PURE__ */ e("ul", { children: t.map((_, p) => /* @__PURE__ */ i("li", { children: [
        _.label,
        _.note ? `, ${_.note}` : "",
        " (at ",
        _.at,
        " ",
        s,
        ")"
      ] }, p)) }),
      /* @__PURE__ */ i("p", { children: [
        o,
        ":"
      ] }),
      /* @__PURE__ */ e("ul", { children: d.map((_, p) => /* @__PURE__ */ i("li", { children: [
        _.label,
        ": ",
        _.from,
        " to ",
        _.to,
        " ",
        s,
        _.committed ? ", committed in detail" : ""
      ] }, p)) })
    ] }) })
  ] });
}
export {
  ol as $,
  Pa as A,
  kl as B,
  pl as C,
  La as D,
  _s as E,
  qa as F,
  bs as G,
  Ys as H,
  Hs as I,
  za as J,
  _a as K,
  pa as L,
  Aa as M,
  ml as N,
  ba as O,
  Sa as P,
  U as Q,
  _l as R,
  hs as S,
  bl as T,
  ua as U,
  Ma as V,
  ga as W,
  Nl as X,
  Xa as Y,
  Za as Z,
  Ra as _,
  Na as a,
  tl as a0,
  ha as a1,
  al as a2,
  Le as a3,
  ja as a4,
  Ua as a5,
  Va as a6,
  js as a7,
  yl as a8,
  ta as a9,
  el as aA,
  il as aB,
  dl as aC,
  hl as aD,
  os as aE,
  xl as aF,
  oa as aG,
  Oa as aH,
  Ba as aI,
  aa as aJ,
  Ns as aK,
  fe as aL,
  us as aM,
  Qa as aN,
  na as aa,
  Zs as ab,
  Ea as ac,
  da as ad,
  ra as ae,
  zs as af,
  sl as ag,
  Ha as ah,
  ul as ai,
  Vs as aj,
  la as ak,
  ka as al,
  Ia as am,
  Ps as an,
  Ws as ao,
  ma as ap,
  Da as aq,
  ia as ar,
  sa as as,
  va as at,
  Wa as au,
  Ya as av,
  Fa as aw,
  Gs as ax,
  ll as ay,
  fl as az,
  rl as b,
  cl as c,
  wa as d,
  Ca as e,
  Xs as f,
  Js as g,
  nl as h,
  ya as i,
  ca as j,
  Us as k,
  Qs as l,
  fa as m,
  xa as n,
  wl as o,
  ea as p,
  gl as q,
  vl as r,
  Ka as s,
  fs as t,
  ws as u,
  Ta as v,
  $a as w,
  Ja as x,
  $l as y,
  Ga as z
};
//# sourceMappingURL=TwoClocks-ukV6jR6X.js.map
