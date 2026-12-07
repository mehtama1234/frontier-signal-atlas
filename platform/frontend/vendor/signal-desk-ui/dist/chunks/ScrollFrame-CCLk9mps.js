import { jsxs as g, jsx as a } from "react/jsx-runtime";
import { useRef as _, useState as p, useCallback as b, useEffect as v } from "react";
import { c as w } from "./utils-DHSPp2Zo.js";
function W({ label: c, children: f, hint: i = "Scroll sideways to see all of it →", bleed: n, endHint: o, startAtEnd: d, force: m, className: u }) {
  const r = _(null), [l, h] = p({ overflow: !1, left: !1, right: !1 }), t = b(() => {
    const e = r.current;
    if (!e) return;
    const s = e.scrollWidth > e.clientWidth + 1;
    h({ overflow: s, left: s && e.scrollLeft > 1, right: s && e.scrollLeft + e.clientWidth < e.scrollWidth - 1 });
  }, []);
  return v(() => {
    d && r.current && (r.current.scrollLeft = r.current.scrollWidth), t();
    const e = r.current;
    if (!e || typeof ResizeObserver > "u") return;
    const s = new ResizeObserver(t);
    return s.observe(e), () => s.disconnect();
  }, [t]), /* @__PURE__ */ g("figure", { className: w("sd-frame", n && "sd-frame--bleed", l.left && "has-left", l.right && "has-right", u), children: [
    /* @__PURE__ */ a("div", { ref: r, className: "sd-frame__scroll", tabIndex: 0, role: "region", "aria-label": c, onScroll: t, "data-force": m, children: f }),
    /* @__PURE__ */ a("span", { className: "sd-frame__edge sd-frame__edge--l", "aria-hidden": "true" }),
    /* @__PURE__ */ a("span", { className: "sd-frame__edge sd-frame__edge--r", "aria-hidden": "true" }),
    l.overflow && /* @__PURE__ */ a("p", { className: "sd-frame__hint", children: o && !l.right ? o : i })
  ] });
}
export {
  W as S
};
//# sourceMappingURL=ScrollFrame-CCLk9mps.js.map
