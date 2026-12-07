import { jsxs as e, jsx as r } from "react/jsx-runtime";
import { S as t, c as d } from "./Status-CWRjdk7G.js";
import { c as n } from "./utils-DHSPp2Zo.js";
import { aO as m } from "./ConnectionGraph-CA11u_cI.js";
/* empty css            */
function p({ mark: s, onDark: a, className: i }) {
  return /* @__PURE__ */ e("span", { className: n("sd-rq__fm", a && "sd-rq__fm--dark", i), children: [
    /* @__PURE__ */ r(t, { kind: s.kind, onDark: a }),
    /* @__PURE__ */ r(d, { kind: s.how, sure: s.sure, asOf: s.asOf, className: "sd-rq__fmt" })
  ] });
}
function l({ children: s = m.notMeasured }) {
  return /* @__PURE__ */ e("span", { className: "sd-rq__gap", children: [
    /* @__PURE__ */ r("span", { className: "sd-rq__gm", "aria-hidden": "true" }),
    s
  ] });
}
export {
  p as F,
  l as N
};
//# sourceMappingURL=FigureMark-zebmVEjP.js.map
