import { jsx as e, jsxs as t, Fragment as g } from "react/jsx-runtime";
import { I as k } from "./icons-CT_oB0DN.js";
import { c as i, u as W } from "./utils-DHSPp2Zo.js";
import { S as A, g as F, c as T, h as P, e as R, F as p, i as C } from "./words-TLrjDgDv.js";
import { P as v } from "./IconButton-D1ZMSfvC.js";
const M = {
  /** What joins the parts on one line. */
  sep: " · ",
  /** "High sure", "Medium sure", "Low sure". */
  sure: (s) => `${s} sure`,
  /** The whole label as one string, parts left out when not given: "worked out · Medium sure · 2026-11-12". */
  line: (s, a, d) => [s, a && `${a} sure`, d].filter(Boolean).join(" · ")
};
function z({ kind: s, children: a, onDark: d, className: n }) {
  return /* @__PURE__ */ e("span", { className: i("sd-tag", `sd-tag--${s}`, d && "sd-tag--dark", n), children: a ?? A[s] });
}
function E({ kind: s, children: a, filled: d, className: n }) {
  return /* @__PURE__ */ t("span", { className: i("sd-gap", `sd-gap--${s}`, d && "sd-gap--filled", n), children: [
    /* @__PURE__ */ e("span", { className: "sd-gap__mark", "aria-hidden": "true" }),
    a ?? (s === "noSource" ? F.noSourceYet : T[s])
  ] });
}
function H({ kind: s = "count", tone: a = "solid", label: d, children: n, className: r }) {
  return s === "count" ? typeof n == "number" ? n === 0 ? null : /* @__PURE__ */ t("span", { className: i("sd-badge", "sd-badge--count", a !== "solid" && `sd-badge--${a}`, r), children: [
    /* @__PURE__ */ e("span", { "aria-hidden": "true", children: P(n) }),
    /* @__PURE__ */ e("span", { className: "sd-vh", children: d ?? R(n) })
  ] }) : /* @__PURE__ */ t("span", { className: i("sd-badge", "sd-badge--count", a !== "solid" && `sd-badge--${a}`, r), children: [
    /* @__PURE__ */ e("span", { "aria-hidden": d ? !0 : void 0, children: n }),
    d && /* @__PURE__ */ e("span", { className: "sd-vh", children: d })
  ] }) : s === "new" || s === "changed" ? /* @__PURE__ */ e("span", { className: i("sd-badge", "sd-badge--new", s === "changed" && "sd-badge--changed", r), children: n }) : /* @__PURE__ */ t("span", { className: i("sd-badge", "sd-badge--status", `sd-badge--${s}`, r), children: [
    s === "hold" ? /* @__PURE__ */ e(k, { name: "pause", size: 14, strokeWidth: 2.4 }) : /* @__PURE__ */ e("span", { className: "sd-badge__dot", "aria-hidden": "true" }),
    n
  ] });
}
const U = (s, a) => `${Math.round(s / a * 1e4) / 100}%`;
function J({ value: s, max: a = 100, unit: d = "%", size: n = "card", label: r, className: l }) {
  if (!(a > 0)) throw new v("FigureBar", "the scale needs a top above zero.");
  if (s < 0 || s > a) throw new v("FigureBar", `${s} is off the 0 to ${a} scale.`);
  const h = (c) => n === "mark" || !d ? String(c) : d === "%" ? `${c}%` : `${c} ${d}`, f = n === "band" ? [0, a / 2, a] : [0, a], o = `0 to ${d === "%" ? `${a}%` : d ? `${a} ${d}` : a}`, N = d === "%" ? `${s}%` : d ? `${s} ${d}` : String(s);
  return /* @__PURE__ */ t("div", { className: i("sd-fbar", `sd-fbar--${n}`, l), role: "img", "aria-label": r ?? p.bar(N, o), children: [
    /* @__PURE__ */ e("span", { className: "sd-fbar__track", children: /* @__PURE__ */ e("svg", { className: "sd-fbar__svg", width: "100%", height: "100%", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-fbar__fill", x: "0", y: "0", width: U(s, a), height: "100%", "data-value": s }) }) }),
    /* @__PURE__ */ e("span", { className: "sd-fbar__axis", "aria-hidden": "true", children: f.map((c) => /* @__PURE__ */ e("span", { children: h(c) }, c)) })
  ] });
}
const j = { notStated: "Not stated in the source", notChecked: "Not checked by us", notRecorded: "Not recorded" };
function Q({
  value: s,
  children: a,
  tag: d,
  picture: n,
  note: r,
  from: l,
  doesNotShow: h,
  layout: f = "note",
  size: o = "md",
  fullValue: N,
  audience: c = "international",
  prefix: B = "",
  missing: $ = "notStated",
  missingLabel: I,
  className: S
}) {
  const _ = s == null, m = typeof s == "number" ? C(s, c, B) : null, u = N ?? (m == null ? void 0 : m.full) ?? null, w = /* @__PURE__ */ t(g, { children: [
    _ ? /* @__PURE__ */ e("span", { className: "sd-keyfig__slot", children: /* @__PURE__ */ e(E, { kind: $, children: I ?? j[$] }) }) : /* @__PURE__ */ e("span", { className: "sd-keyfig__value", children: m ? m.short : s }),
    u !== null && !_ && /* @__PURE__ */ e("span", { className: "sd-keyfig__full", children: typeof u == "string" ? F.fullValue(u) : u })
  ] });
  if (f === "note" && o !== "sm") {
    const b = (L, y, G) => y === void 0 ? null : /* @__PURE__ */ t("div", { className: i("sd-keyfig__row", G && "is-limit"), children: [
      /* @__PURE__ */ e("dt", { children: L }),
      /* @__PURE__ */ e("dd", { children: y === null ? /* @__PURE__ */ e(E, { kind: "notStated" }) : y })
    ] });
    return /* @__PURE__ */ t("div", { className: i("sd-keyfig", `sd-keyfig--${o}`, "sd-keyfig--note", _ && "is-missing", S), children: [
      /* @__PURE__ */ t("div", { className: "sd-keyfig__lead", children: [
        /* @__PURE__ */ t("div", { className: "sd-keyfig__head", children: [
          w,
          d
        ] }),
        n && /* @__PURE__ */ e("div", { className: "sd-keyfig__mark", children: n })
      ] }),
      /* @__PURE__ */ t("dl", { className: "sd-keyfig__ledger", children: [
        b(p.counts, a),
        b(p.from, l),
        b(p.doesNotShow, h, !0)
      ] }),
      r && /* @__PURE__ */ e("p", { className: "sd-keyfig__note", children: r })
    ] });
  }
  return /* @__PURE__ */ t("div", { className: i("sd-keyfig", `sd-keyfig--${o}`, _ && "is-missing", S), children: [
    /* @__PURE__ */ t("div", { className: "sd-keyfig__head", children: [
      w,
      /* @__PURE__ */ e("span", { className: "sd-keyfig__text", children: a })
    ] }),
    n && /* @__PURE__ */ e("div", { className: "sd-keyfig__pic", children: n }),
    (d || r) && /* @__PURE__ */ t("div", { className: "sd-keyfig__foot", children: [
      d,
      r && /* @__PURE__ */ e("span", { className: "sd-keyfig__note", children: r })
    ] })
  ] });
}
function X({ items: s, label: a, layout: d, className: n }) {
  return /* @__PURE__ */ e("dl", { className: i("sd-stats", d === "phone" && "sd-stats--phone", n), "aria-label": a, children: s.map((r, l) => /* @__PURE__ */ t("div", { className: "sd-stats__cell", children: [
    /* @__PURE__ */ e("dt", { className: "sd-stats__label", children: r.label }),
    /* @__PURE__ */ e("dd", { className: "sd-stats__value", children: r.value }),
    r.tag && /* @__PURE__ */ e("dd", { className: "sd-stats__tag", children: r.tag })
  ] }, l)) });
}
const K = { first: "Read this first", read: "What was read", limit: "What it does not establish" };
function Z({ variant: s = "first", title: a, children: d, id: n, className: r }) {
  const l = W(void 0, "note");
  return /* @__PURE__ */ t("section", { id: n, className: i("sd-note", `sd-note--${s}`, s === "limit" && "sd-on-sand", r), "aria-labelledby": l, children: [
    s === "first" && /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(k, { name: "warning", size: 20 }) }),
    s === "limit" && /* @__PURE__ */ e(k, { name: "notEstablished", size: 20, strokeWidth: 2.2, className: "sd-note__icon" }),
    /* @__PURE__ */ t("div", { className: "sd-note__body", children: [
      /* @__PURE__ */ e("h2", { className: "sd-note__title", id: l, children: a ?? K[s] }),
      /* @__PURE__ */ e("div", { className: "sd-note__text", children: d })
    ] })
  ] });
}
function x({ kind: s, sure: a, asOf: d, onDark: n, className: r }) {
  return !s && !a && !d ? null : /* @__PURE__ */ e("span", { className: i("sd-figlabel", n && "sd-figlabel--dark", r), children: M.line(s, a, d) });
}
function ss({ repo: s, commit: a, date: d, dirty: n, children: r, short: l, onDark: h, rule: f = !1, className: o }) {
  return /* @__PURE__ */ t("p", { className: i("sd-prov", h && "sd-prov--dark", f && "sd-prov--rule", o), children: [
    l ? /* @__PURE__ */ t(g, { children: [
      "From ",
      s,
      " at ",
      /* @__PURE__ */ e("span", { className: "sd-mono", children: a }),
      ", ",
      d
    ] }) : /* @__PURE__ */ t(g, { children: [
      "Generated from ",
      s,
      " at commit ",
      /* @__PURE__ */ e("span", { className: "sd-mono", children: a }),
      " on ",
      d
    ] }),
    n && /* @__PURE__ */ e(g, { children: " (with uncommitted changes)" }),
    r && /* @__PURE__ */ t(g, { children: [
      " · ",
      r
    ] })
  ] });
}
export {
  Z as B,
  J as F,
  E as G,
  Q as K,
  ss as P,
  z as S,
  M as a,
  H as b,
  x as c,
  X as d
};
//# sourceMappingURL=Status-CWRjdk7G.js.map
