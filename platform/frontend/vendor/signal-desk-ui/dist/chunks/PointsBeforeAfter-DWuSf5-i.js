import { jsx as a, jsxs as e } from "react/jsx-runtime";
import { useState as $ } from "react";
import { S, G as F } from "./Status-CWRjdk7G.js";
import { an as q, aE as H } from "./TwoClocks-ukV6jR6X.js";
import { I as W } from "./icons-CT_oB0DN.js";
import { u as J, c as _ } from "./utils-DHSPp2Zo.js";
import { B as l } from "./before-after-board-words-BKEHNGC6.js";
/* empty css                  */
/* empty css                      */
import { S as Q } from "./ScrollFrame-CCLk9mps.js";
function C(s) {
  const n = s.length;
  if (n < 3) return null;
  let f = 0, p = 0;
  for (const t of s)
    f += t[0], p += t[1];
  f /= n, p /= n;
  let u = 0, r = 0, o = 0;
  for (const t of s) {
    const c = t[0] - f, N = t[1] - p;
    u += c * N, r += c * c, o += N * N;
  }
  return u / Math.sqrt(r * o);
}
const E = (s, n) => `${s < 0 ? "−" : ""}${Math.abs(s).toFixed(n)}`, h = 300;
function U({ c: s }) {
  return /* @__PURE__ */ e("dl", { className: "sd-bfa__note", children: [
    /* @__PURE__ */ a("dt", { children: l.counts }),
    /* @__PURE__ */ a("dd", { children: s.counts }),
    /* @__PURE__ */ a("dt", { children: l.from }),
    /* @__PURE__ */ a("dd", { children: s.from }),
    /* @__PURE__ */ a("dt", { children: l.doesNotShow }),
    /* @__PURE__ */ a("dd", { children: s.doesNotShow })
  ] });
}
function G({ c: s, small: n }) {
  return /* @__PURE__ */ e("div", { className: _("sd-bfa__shift", n && "is-small"), role: "img", "aria-label": s.shiftAria, children: [
    /* @__PURE__ */ e("div", { className: "sd-bfa__side", children: [
      /* @__PURE__ */ a("b", { children: s.before.value }),
      /* @__PURE__ */ a("span", { children: s.before.label })
    ] }),
    /* @__PURE__ */ a("span", { className: "sd-bfa__arrow", "aria-hidden": "true", children: "→" }),
    /* @__PURE__ */ e("div", { className: "sd-bfa__side", children: [
      /* @__PURE__ */ a("b", { className: "is-key", children: s.after.value }),
      /* @__PURE__ */ a("span", { children: s.after.label })
    ] })
  ] });
}
function O({ c: s }) {
  return /* @__PURE__ */ e("div", { className: "sd-bfa__guide", children: [
    /* @__PURE__ */ e("div", { className: "sd-bfa__rub is-strong", children: [
      /* @__PURE__ */ a("span", { className: "sd-rs__strong", children: l.verdict.strong }),
      /* @__PURE__ */ a("p", { className: "sd-rs__p sd-bfa__small", children: s.strong })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-bfa__rub", children: [
      /* @__PURE__ */ a("span", { className: "sd-rs__strong", children: l.verdict.partial }),
      /* @__PURE__ */ a("p", { className: "sd-rs__p sd-bfa__small", children: s.partial })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-bfa__rub is-mis", children: [
      /* @__PURE__ */ a("span", { className: "sd-rs__strong sd-bfa__danger", children: l.verdict.misconception }),
      /* @__PURE__ */ a("p", { className: "sd-rs__p sd-bfa__small", children: s.misconception })
    ] })
  ] });
}
function na({ content: s, points: n, domain: f = [-3.5, 3.5], guideOpen: p = !1, className: u }) {
  const r = J(void 0, "ba"), [o, t] = $(s.cutoff.start), [c, N] = $(p), [K, R] = $("after"), [b, v] = f, g = v - b, x = (d) => [d[0] / h * g + b, (h - d[1]) / h * g + b], P = n.map(x), y = n.filter((d) => {
    const i = x(d);
    return i[0] + i[1] > o;
  }), m = y.map(x), I = C(P), k = C(m), M = (d) => d === null ? l.tooFew : E(d, 2), T = (d) => (d - b) / g * h, B = (d) => h - (d - b) / g * h, z = { x1: T(b).toFixed(1), y1: B(o - b).toFixed(1), x2: T(v).toFixed(1), y2: B(o - v).toFixed(1) }, L = (d) => d.map((i) => `M${(i[0] - 2.2).toFixed(1)} ${i[1]}a2.2 2.2 0 1 0 4.4 0a2.2 2.2 0 1 0 -4.4 0`).join(""), j = (d) => E(d, 1), A = (d) => t(Math.round(d * 10) / 10), w = (d, i) => /* @__PURE__ */ e("figure", { className: _("sd-bfa__panel", d && "is-key"), children: [
    /* @__PURE__ */ a("p", { className: _("sd-board__label", d && "sd-bfa__keylab"), children: d ? s.afterLabel : s.beforeLabel }),
    i ? /* @__PURE__ */ e("svg", { className: "sd-bfa__psvg", viewBox: "-30 -10 340 340", role: "img", "aria-label": d ? s.afterAria.replace("{n}", String(m.length)) : s.beforeAria, children: [
      /* @__PURE__ */ a("path", { className: "sd-bfa__axis", d: "M0 150h300M150 0v300" }),
      /* @__PURE__ */ a("path", { className: _("sd-bfa__dots", d && "is-key"), d: L(d ? y : n) }),
      /* @__PURE__ */ a("line", { className: "sd-bfa__cut", ...z }),
      /* @__PURE__ */ a("text", { x: "300", y: "168", textAnchor: "end", children: s.xLabel }),
      /* @__PURE__ */ a("text", { x: "156", y: "12", children: s.yLabel })
    ] }) : /* @__PURE__ */ a(Q, { label: `${d ? s.afterAria.replace("{n}", String(m.length)) : s.beforeAria}${i ? ", phone" : ""}, scrolls sideways`, className: "sd-frame--flat", children: /* @__PURE__ */ e("svg", { width: "340", height: "340", viewBox: "-30 -10 340 340", role: "img", "aria-label": d ? s.afterAria.replace("{n}", String(m.length)) : s.beforeAria, children: [
      /* @__PURE__ */ a("path", { className: "sd-bfa__axis", d: "M0 150h300M150 0v300" }),
      /* @__PURE__ */ a("path", { className: _("sd-bfa__dots", d && "is-key"), d: L(d ? y : n) }),
      /* @__PURE__ */ a("line", { className: "sd-bfa__cut", ...z }),
      /* @__PURE__ */ a("text", { x: "300", y: "168", textAnchor: "end", children: s.xLabel }),
      /* @__PURE__ */ a("text", { x: "156", y: "12", children: s.yLabel })
    ] }) }),
    /* @__PURE__ */ e("div", { className: _("sd-bfa__big", i && "is-small"), children: [
      d && k === null ? /* @__PURE__ */ a(F, { kind: "notRecorded", children: l.notWorkedOut }) : /* @__PURE__ */ a("b", { className: _(d && "is-key"), children: M(d ? k : I) }),
      /* @__PURE__ */ a("span", { className: "sd-rs__meta", children: d ? l.rKept(m.length) : l.rFor(n.length) })
    ] })
  ] }), D = /* @__PURE__ */ a("button", { type: "button", className: "sd-bfa__btn", "aria-pressed": c, onClick: () => N(!c), children: c ? l.hideGuide : l.showGuide });
  return /* @__PURE__ */ a("div", { "data-sd-part": "PointsBeforeAfter", className: _("sd-rs sd-bfa", u), children: /* @__PURE__ */ e("div", { className: "sd-bfa__cols", children: [
    /* @__PURE__ */ e("div", { className: "sd-board__col sd-bfa__main", children: [
      /* @__PURE__ */ a("p", { className: "sd-board__label", children: "Desktop · band · everyday words · before and after · situation · transfer" }),
      /* @__PURE__ */ e("header", { className: "sd-bfa__band", children: [
        /* @__PURE__ */ a("span", { className: "sd-bfa__kick", children: s.kicker }),
        /* @__PURE__ */ e("h2", { className: "sd-bfa__h2", children: [
          s.title,
          " ",
          /* @__PURE__ */ a("em", { children: s.titleEm })
        ] }),
        /* @__PURE__ */ a("p", { className: "sd-bfa__dek", children: s.dek }),
        /* @__PURE__ */ e("span", { className: "sd-bfa__tags", children: [
          /* @__PURE__ */ a(S, { kind: "illustrative", onDark: !0, children: s.tag }),
          /* @__PURE__ */ a("span", { className: "sd-bfa__chip", children: l.limit(s.limit) })
        ] })
      ] }),
      /* @__PURE__ */ e("section", { className: "sd-board__col sd-rs__gap", "aria-labelledby": `${r}-w`, children: [
        /* @__PURE__ */ a("p", { className: "sd-board__label", id: `${r}-w`, children: "1 · Everyday words first" }),
        /* @__PURE__ */ a("p", { className: "sd-bfa__lead", children: s.everyday }),
        /* @__PURE__ */ a("p", { className: "sd-rs__meta", children: s.picture })
      ] }),
      /* @__PURE__ */ e("section", { className: "sd-rs__card sd-bfa__key", "aria-labelledby": `${r}-f`, children: [
        /* @__PURE__ */ e("div", { className: "sd-rs__head", children: [
          /* @__PURE__ */ e("span", { className: "sd-board__col sd-rs__tight", children: [
            /* @__PURE__ */ a("span", { className: "sd-board__label", children: "2 · Before and after" }),
            /* @__PURE__ */ a("h3", { id: `${r}-f`, className: "sd-bfa__h3", children: s.figHead })
          ] }),
          /* @__PURE__ */ a(S, { kind: "illustrative" })
        ] }),
        /* @__PURE__ */ a(G, { c: s }),
        /* @__PURE__ */ e("div", { className: "sd-bfa__knob", children: [
          /* @__PURE__ */ a(q, { label: l.slider, value: o, min: s.cutoff.min, max: s.cutoff.max, step: s.cutoff.step, onChange: A, format: j }),
          /* @__PURE__ */ a("button", { type: "button", className: "sd-bfa__btn", onClick: () => t(s.cutoff.start), children: l.backTo(s.cutoff.start.toFixed(1)) })
        ] }),
        /* @__PURE__ */ e("div", { className: "sd-bfa__pair", children: [
          w(!1),
          w(!0)
        ] }),
        /* @__PURE__ */ a("p", { className: "sd-bfa__vh", "aria-live": "polite", children: `${l.rKept(m.length)}: ${M(k)}` }),
        /* @__PURE__ */ a(U, { c: s })
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-bfa__row", children: [
        /* @__PURE__ */ e("section", { className: "sd-rs__card sd-bfa__pad", "aria-labelledby": `${r}-a`, children: [
          /* @__PURE__ */ a("p", { className: "sd-board__label", id: `${r}-a`, children: s.analogyKicker }),
          /* @__PURE__ */ a("p", { className: "sd-bfa__quote", children: s.analogy }),
          /* @__PURE__ */ e("p", { className: "sd-rs__meta", children: [
            /* @__PURE__ */ a("b", { children: `${l.doesNotKeep}: ` }),
            s.doesNotKeep
          ] })
        ] }),
        /* @__PURE__ */ e("section", { className: "sd-rs__card sd-bfa__pad", "aria-labelledby": `${r}-x`, children: [
          /* @__PURE__ */ a("p", { className: "sd-board__label", id: `${r}-x`, children: s.wrongKicker }),
          /* @__PURE__ */ a("p", { className: "sd-rs__p", children: s.wrong }),
          /* @__PURE__ */ e("p", { className: "sd-rs__meta", children: [
            /* @__PURE__ */ a("b", { children: `${l.changesAnswer}: ` }),
            s.changes
          ] })
        ] })
      ] }),
      /* @__PURE__ */ e("section", { className: "sd-rs__card sd-bfa__pad", "aria-labelledby": `${r}-p`, children: [
        /* @__PURE__ */ a("p", { className: "sd-board__label", id: `${r}-p`, children: s.puzzleKicker }),
        /* @__PURE__ */ a("p", { className: "sd-rs__p", children: s.puzzle }),
        D,
        c && /* @__PURE__ */ a(O, { c: s })
      ] }),
      /* @__PURE__ */ a("p", { className: "sd-bfa__src", children: s.source })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-board__col sd-bfa__side", children: [
      /* @__PURE__ */ a("p", { className: "sd-board__label", children: "States · loading · empty · missing · error" }),
      /* @__PURE__ */ e("section", { className: "sd-rs__card", "aria-labelledby": `${r}-s`, children: [
        /* @__PURE__ */ a("h3", { id: `${r}-s`, className: "sd-rs__h3", children: l.statesHead }),
        /* @__PURE__ */ e("div", { className: "sd-bfa__states", children: [
          /* @__PURE__ */ e("div", { className: "sd-bfa__stc", "aria-busy": "true", children: [
            /* @__PURE__ */ a("p", { className: "sd-board__label", children: l.loading }),
            /* @__PURE__ */ a("span", { className: "sd-bfa__sk sd-bfa__w90" }),
            /* @__PURE__ */ a("span", { className: "sd-bfa__sk sd-bfa__w70" }),
            /* @__PURE__ */ a("span", { className: "sd-rs__meta", children: l.loadingText })
          ] }),
          /* @__PURE__ */ e("div", { className: "sd-bfa__stc", children: [
            /* @__PURE__ */ a("p", { className: "sd-board__label", children: l.empty }),
            /* @__PURE__ */ a("span", { className: "sd-rs__p sd-bfa__small", children: l.tooFewKept }),
            /* @__PURE__ */ a(F, { kind: "notRecorded", children: l.notWorkedOut })
          ] }),
          /* @__PURE__ */ e("div", { className: "sd-bfa__stc", children: [
            /* @__PURE__ */ a("p", { className: "sd-board__label", children: l.missing }),
            /* @__PURE__ */ a(F, { kind: "notRecorded" }),
            /* @__PURE__ */ a("span", { className: "sd-rs__p sd-bfa__small", children: l.missingText })
          ] }),
          /* @__PURE__ */ e("div", { className: "sd-bfa__stc sd-bfa__err", children: [
            /* @__PURE__ */ a("p", { className: "sd-board__label sd-bfa__danger", children: l.error }),
            /* @__PURE__ */ a("span", { className: "sd-rs__p sd-bfa__small", children: l.errorText }),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-bfa__btn", children: [
              /* @__PURE__ */ a(W, { name: "retry", size: 16 }),
              l.tryAgain
            ] })
          ] })
        ] })
      ] }),
      /* @__PURE__ */ a("p", { className: "sd-board__label", children: "Phone · 390 · one panel at a time, the guide below" }),
      /* @__PURE__ */ e("div", { className: "sd-board__phone sd-bfa__phone", children: [
        /* @__PURE__ */ a("span", { className: "sd-bfa__pkick", children: s.kicker }),
        /* @__PURE__ */ a("span", { className: "sd-rs__h4", children: s.phoneTitle }),
        /* @__PURE__ */ a(S, { kind: "illustrative", children: s.tag }),
        /* @__PURE__ */ a(G, { c: s, small: !0 }),
        /* @__PURE__ */ a(H, { label: l.phoneSwitch, value: K, onChange: R, options: [{ value: "before", label: l.before }, { value: "after", label: l.after }] }),
        w(K === "after", !0),
        /* @__PURE__ */ a("p", { className: "sd-rs__p sd-bfa__small", children: s.puzzle }),
        /* @__PURE__ */ a(O, { c: s })
      ] })
    ] })
  ] }) });
}
export {
  na as P,
  C as p,
  E as s
};
//# sourceMappingURL=PointsBeforeAfter-DWuSf5-i.js.map
