import { createContext as p, useContext as d, useState as f, useEffect as h, createElement as m } from "react";
import { B as s, S as w } from "./breakpoints-BFqSopp_.js";
const x = (t) => typeof window < "u" && typeof window.matchMedia == "function" ? window.matchMedia(t) : null;
function a(t) {
  const [n, o] = f(!1);
  return h(() => {
    var i;
    const e = x(t);
    if (!e) return;
    const r = () => o(e.matches);
    return r(), (i = e.addEventListener) == null || i.call(e, "change", r), () => {
      var u;
      return (u = e.removeEventListener) == null ? void 0 : u.call(e, "change", r);
    };
  }, [t]), n;
}
const c = p({});
function E({ layout: t, short: n, children: o }) {
  return m(c.Provider, { value: { layout: t, short: n } }, o);
}
function S() {
  const t = d(c).layout, n = a(`(max-width: ${s.tablet - 0.02}px)`), o = a(`(max-width: ${s.landscape - 0.02}px)`), e = a(`(max-width: ${s.desktop - 0.02}px)`);
  return t || (n ? "phone" : o ? "portrait" : e ? "landscape" : "desktop");
}
function v(t = 64) {
  const n = d(c).short, o = a(`(max-height: ${t / w - 0.02}px)`);
  return n ?? o;
}
export {
  E as F,
  a,
  v as b,
  S as u
};
//# sourceMappingURL=hooks-PCHJpgDi.js.map
