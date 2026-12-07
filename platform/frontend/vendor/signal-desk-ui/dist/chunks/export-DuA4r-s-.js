import { C as d } from "./charts-words-GijOoTln.js";
import { c as u, S as x } from "./words-TLrjDgDv.js";
function $(t) {
  let e = t === null ? u.notRecorded : String(t);
  return typeof t == "string" && /^[=+@\t\r]/.test(e) && (e = `'${e}`), /[",\n\r]/.test(e) ? `"${e.replace(/"/g, '""')}"` : e;
}
function V({ columns: t, rows: e, status: r, doesNotShow: a }) {
  const p = r ? x[r] : u.notStated, o = (a == null ? void 0 : a.trim()) || u.notStated;
  return [[...t, d.statusColumn, d.doesNotShowColumn], ...e.map((i) => [...i, p, o])].map((i) => i.map($).join(",")).join(`\r
`) + `\r
`;
}
function B(t, e) {
  return `${t.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60) || "chart"}.${e}`;
}
const L = ["fill", "fill-opacity", "stroke", "stroke-width", "stroke-dasharray", "stroke-linecap", "stroke-linejoin", "stroke-opacity", "opacity", "font-family", "font-size", "font-weight", "font-style", "letter-spacing", "text-anchor", "dominant-baseline", "paint-order", "visibility", "display"], z = ".sd-hitzone, .sd-cursor, .sd-cscrub, .sd-dot--active, .sd-tip", l = "http://www.w3.org/2000/svg";
function j(t, e) {
  var E;
  const r = t.cloneNode(!0), a = t.querySelectorAll("*"), p = r.querySelectorAll("*"), o = t.ownerDocument.defaultView;
  a.forEach((n, s) => {
    const S = p[s];
    if (n.matches(z)) {
      S.setAttribute("data-live", "");
      return;
    }
    const w = o == null ? void 0 : o.getComputedStyle(n);
    if (w) for (const k of L) {
      const N = w.getPropertyValue(k);
      N && S.setAttribute(k, N);
    }
    S.removeAttribute("class");
  }), r.querySelectorAll("[data-live]").forEach((n) => n.remove());
  const b = Number(t.getAttribute("width")) || t.clientWidth || 640, i = Number(t.getAttribute("height")) || t.clientHeight || 300, m = t.ownerDocument;
  let h = "white";
  for (let n = t; n && o; n = n.parentElement) {
    const s = o.getComputedStyle(n).getPropertyValue("background-color");
    if (s && s !== "transparent" && s !== "rgba(0, 0, 0, 0)") {
      h = s;
      break;
    }
  }
  const A = (o == null ? void 0 : o.getComputedStyle(t).getPropertyValue("color")) || "";
  r.removeAttribute("class"), r.setAttribute("xmlns", l), r.setAttribute("width", String(b)), r.setAttribute("height", String(i + 28)), r.setAttribute("viewBox", `0 0 ${b} ${i + 28}`);
  const g = m.createElementNS(l, "title");
  g.textContent = e.title;
  const y = m.createElementNS(l, "desc");
  y.textContent = `${d.doesNotShowColumn}: ${((E = e.doesNotShow) == null ? void 0 : E.trim()) || u.notStated}`;
  const f = m.createElementNS(l, "rect");
  f.setAttribute("width", "100%"), f.setAttribute("height", "100%"), f.setAttribute("fill", h);
  const c = m.createElementNS(l, "text");
  c.setAttribute("x", "4"), c.setAttribute("y", String(i + 20)), c.setAttribute("font-size", "13"), A && c.setAttribute("fill", A);
  const C = o == null ? void 0 : o.getComputedStyle(t).getPropertyValue("font-family");
  return C && c.setAttribute("font-family", C), c.textContent = d.svgFoot(e.status ? x[e.status] : u.notStated, e.source), r.prepend(g, y, f), r.append(c), new XMLSerializer().serializeToString(r);
}
export {
  B as a,
  j as b,
  V as c
};
//# sourceMappingURL=export-DuA4r-s-.js.map
