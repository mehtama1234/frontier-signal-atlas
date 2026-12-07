import { jsxs as i, jsx as n } from "react/jsx-runtime";
import { c as a } from "./utils-DHSPp2Zo.js";
import { forwardRef as h } from "react";
class o extends Error {
  constructor(t, s) {
    super(`${t}: ${s}`), this.name = "PictureDataError";
  }
}
function N(e, t, s) {
  for (const r of s)
    if (r.unit !== void 0 && r.unit !== t)
      throw new o(
        e,
        `one scale per picture. This scale is in "${t}" but an item is in "${r.unit}". Draw a second picture for the second unit.`
      );
}
function $(e, t, s) {
  if (!Number.isInteger(t) || t < 0) throw new o(e, `${s} must be a whole number from zero (got ${t}).`);
}
function w({ children: e, show: t = !0 }) {
  return t ? t === "hidden" ? /* @__PURE__ */ i("div", { className: "sd-vh", children: [
    /* @__PURE__ */ n("p", { children: "The figures as text" }),
    e
  ] }) : /* @__PURE__ */ i("details", { className: "sd-astext", children: [
    /* @__PURE__ */ n("summary", { className: "sd-astext__summary", children: "The figures as text" }),
    /* @__PURE__ */ n("div", { className: "sd-astext__body", children: e })
  ] }) : null;
}
function _({ id: e, children: t, visible: s }) {
  return /* @__PURE__ */ n("figcaption", { id: e, className: a("sd-pic__title", !s && "sd-vh"), children: t });
}
const g = h(function({ label: t, icon: s, variant: r = "outline", shape: u = "square", pressed: c, className: d, type: l = "button", ...m }, f) {
  return /* @__PURE__ */ n(
    "button",
    {
      ref: f,
      type: l,
      "aria-label": t,
      "aria-pressed": c,
      className: a("sd-ibtn", `sd-ibtn--${r}`, u === "round" && "sd-ibtn--round", d),
      ...m,
      children: s
    }
  );
});
export {
  w as A,
  g as I,
  o as P,
  N as a,
  _ as b,
  $ as c
};
//# sourceMappingURL=IconButton-D1ZMSfvC.js.map
