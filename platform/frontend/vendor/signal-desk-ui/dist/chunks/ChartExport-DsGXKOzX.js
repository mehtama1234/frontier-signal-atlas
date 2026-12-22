import { jsxs as y, jsx as r } from "react/jsx-runtime";
import { useState as x } from "react";
import { B as m } from "./Button-CeTM4X5b.js";
import { I as p } from "./icons-CT_oB0DN.js";
import { C as t } from "./charts-words-GijOoTln.js";
import { a as R, b, c as C } from "./export-DuA4r-s-.js";
function _({ title: d, csv: o, source: c, plot: f, drawn: u }) {
  const [h, i] = x(""), g = () => {
    const n = f();
    if (!n || typeof URL > "u" || !URL.createObjectURL) return;
    const a = R(d, "svg"), e = b(n, { title: d, status: o == null ? void 0 : o.status, source: typeof c == "string" ? c : void 0, doesNotShow: o == null ? void 0 : o.doesNotShow }), l = URL.createObjectURL(new Blob([e], { type: "image/svg+xml" })), s = document.createElement("a");
    s.href = l, s.download = a, s.click(), setTimeout(() => URL.revokeObjectURL(l), 0), i(t.saved(a));
  }, w = () => {
    if (!o) return;
    const n = () => i(t.copied(o.rows.length)), a = () => i(t.copyFailed), e = typeof navigator < "u" ? navigator.clipboard : void 0;
    if (!(e != null && e.writeText)) {
      a();
      return;
    }
    e.writeText(C(o)).then(n, a);
  };
  return /* @__PURE__ */ y("div", { className: "sd-chart__export", role: "group", "aria-label": t.group, children: [
    u && /* @__PURE__ */ r(m, { variant: "secondary", size: "sm", icon: /* @__PURE__ */ r(p, { name: "download" }), onClick: g, children: t.downloadSvg }),
    o && /* @__PURE__ */ r(m, { variant: "secondary", size: "sm", icon: /* @__PURE__ */ r(p, { name: "copy" }), onClick: w, children: t.copyCsv }),
    /* @__PURE__ */ r("span", { className: "sd-chart__said", role: "status", "aria-live": "polite", children: h })
  ] });
}
export {
  _ as default
};
//# sourceMappingURL=ChartExport-DsGXKOzX.js.map
