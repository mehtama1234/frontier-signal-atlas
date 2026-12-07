import { jsxs as i, jsx as a, Fragment as C } from "react/jsx-runtime";
import { useState as x } from "react";
import { B as u } from "./Button-CeTM4X5b.js";
import { r as y, u as M } from "./core-BxmGU17i.js";
import { c as h, u as $ } from "./utils-DHSPp2Zo.js";
import "./ScrollFrame-CCLk9mps.js";
import "./IconButton-D1ZMSfvC.js";
import "./words-TLrjDgDv.js";
import "./parts-DyFCF6pI.js";
/* empty css                */
import { c as S } from "./chance-XrEsnp9N.js";
import "./DataPoster-B4pkfuoZ.js";
function E({ title: r, frames: e, legend: l, scale: p, className: n }) {
  e.length < 2 && y("Storyboard", "a storyboard needs at least two frames.");
  const c = $(void 0, "story"), [d, m] = M(900), N = m < 560, [s, b] = x(0), [_, f] = x(0), g = (o) => {
    const t = Math.max(0, Math.min(e.length - 1, o));
    b(t), f((B) => Math.max(B, t));
  }, w = (o) => o === s ? "current" : o <= _ ? "seen" : "later", v = (o, t) => /* @__PURE__ */ i("li", { className: h("sd-story__frame", `is-${w(t)}`), "aria-current": t === s ? "step" : void 0, children: [
    /* @__PURE__ */ a("div", { className: "sd-story__pic", children: o.picture }),
    /* @__PURE__ */ i("p", { className: "sd-story__cap", children: [
      /* @__PURE__ */ a("span", { className: "sd-story__n", "aria-hidden": "true", children: t + 1 }),
      o.caption
    ] })
  ] }, t);
  return /* @__PURE__ */ i("section", { className: h("sd-story", n), "aria-labelledby": c, ref: d, children: [
    /* @__PURE__ */ a("h2", { className: "sd-annot__title", id: c, children: r }),
    /* @__PURE__ */ i("div", { className: "sd-story__controls", children: [
      /* @__PURE__ */ a(u, { variant: "secondary", onClick: () => g(s - 1), disabled: s === 0, children: "Back" }),
      /* @__PURE__ */ a(u, { variant: "primary", onClick: () => g(s + 1), disabled: s === e.length - 1, children: "Next" }),
      /* @__PURE__ */ a(u, { variant: "quiet", onClick: () => {
        b(0), f(0);
      }, disabled: s === 0 && _ === 0, children: "Start again" }),
      /* @__PURE__ */ i("p", { className: "sd-story__count", "aria-live": "polite", children: [
        "Frame ",
        s + 1,
        " of ",
        e.length,
        ": ",
        e[s].caption
      ] })
    ] }),
    l && /* @__PURE__ */ a("div", { className: "sd-story__legend", children: l }),
    /* @__PURE__ */ i("p", { className: "sd-story__scale", children: [
      "One scale for every frame: ",
      p,
      "."
    ] }),
    N ? /* @__PURE__ */ i(C, { children: [
      /* @__PURE__ */ a("ol", { className: "sd-story__frames is-one", start: s + 1, children: v(e[s], s) }),
      /* @__PURE__ */ a("p", { className: "sd-story__dots", "aria-hidden": "true", children: e.map((o, t) => /* @__PURE__ */ a("span", { className: h("sd-story__dot", t === s && "is-on", t <= _ && "is-seen") }, t)) })
    ] }) : /* @__PURE__ */ a("ol", { className: "sd-story__frames", children: e.map(v) })
  ] });
}
function G({ steps: r, rate: e, showFail: l, example: p }) {
  e > 0 && e <= 1 || y("StepBars", `the rate per step must be above 0 and at most 1 (got ${e}).`), (!Number.isInteger(r) || r < 1) && y("StepBars", "steps must be a whole number from 1.");
  const n = 10, c = 4, d = (r + (l ? 1 : 0)) * (n + c) + 8, m = S(e, r);
  return /* @__PURE__ */ i("svg", { className: "sd-stepbars", viewBox: `0 0 1000 ${d}`, preserveAspectRatio: "none", width: "100%", height: d, "aria-hidden": "true", focusable: "false", children: [
    /* @__PURE__ */ a("line", { className: "sd-stepbars__full", x1: 999, x2: 999, y1: 0, y2: d }),
    Array.from({ length: r }, (N, s) => /* @__PURE__ */ a("rect", { className: h("sd-stepbars__bar", p && "is-example", s === r - 1 && "is-last"), x: 0, y: 4 + s * (n + c), width: 1e3 * S(e, s + 1), height: n }, s)),
    l && /* @__PURE__ */ a("rect", { className: "sd-stepbars__fail", x: 1e3 * m, y: 4 + r * (n + c), width: 1e3 * (1 - m), height: n })
  ] });
}
export {
  G as S,
  E as a
};
//# sourceMappingURL=Storyboard-D1vL7Chp.js.map
