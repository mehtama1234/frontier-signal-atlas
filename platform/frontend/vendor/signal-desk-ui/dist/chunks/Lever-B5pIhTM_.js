import { jsxs as a, jsx as e } from "react/jsx-runtime";
import { I as _ } from "./IconButton-D1ZMSfvC.js";
import { I as p } from "./icons-CT_oB0DN.js";
import { u as b, c as I } from "./utils-DHSPp2Zo.js";
function x({ label: i, value: r, min: l, max: n, step: s = 1, onChange: o, format: m = String, lessLabel: u, moreLabel: v, ends: c, className: N }) {
  const h = b(void 0, "lever"), d = (t) => Math.max(l, Math.min(n, Math.round(t / s) * s));
  return /* @__PURE__ */ a("div", { className: I("sd-lever", N), children: [
    /* @__PURE__ */ a("label", { className: "sd-lever__label", htmlFor: h, children: [
      i,
      " ",
      /* @__PURE__ */ e("strong", { className: "sd-lever__value", children: m(r) })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-lever__row", children: [
      /* @__PURE__ */ e(_, { label: u ?? `Lower ${i.toLowerCase()}`, icon: /* @__PURE__ */ e(p, { name: "minus" }), disabled: r <= l, onClick: () => o(d(r - s)) }),
      /* @__PURE__ */ e("input", { id: h, className: "sd-lever__range", type: "range", min: l, max: n, step: s, value: r, "aria-valuetext": m(r), onChange: (t) => o(d(Number(t.target.value))) }),
      /* @__PURE__ */ e(_, { label: v ?? `Raise ${i.toLowerCase()}`, icon: /* @__PURE__ */ e(p, { name: "plus" }), disabled: r >= n, onClick: () => o(d(r + s)) })
    ] }),
    c && /* @__PURE__ */ a("p", { className: "sd-lever__ends", "aria-hidden": "true", children: [
      /* @__PURE__ */ e("span", { children: c[0] }),
      /* @__PURE__ */ e("span", { children: c[1] })
    ] })
  ] });
}
export {
  x as L
};
//# sourceMappingURL=Lever-B5pIhTM_.js.map
