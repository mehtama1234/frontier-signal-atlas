import { useId as r, useCallback as s, useLayoutEffect as u, useEffect as c, version as f } from "react";
const d = typeof window < "u" ? u : c;
function l(...e) {
  return e.filter(Boolean).join(" ");
}
function p(e, t = "sd") {
  const n = r().replace(/:/g, "");
  return e ?? `${t}-${n}`;
}
function i(e, t) {
  for (const n of t)
    typeof n == "function" ? n(e) : n && (n.current = e);
}
function K(...e) {
  return s((t) => i(t, e), e);
}
function m(e) {
  return Number(f.split(".")[0]) >= 19 ? e.props.ref : e.ref;
}
const a = /* @__PURE__ */ new Set(["ok", "okay", "cancel", "yes", "no", "confirm", "submit", "close"]);
function E(e) {
  return a.has(e.trim().toLowerCase());
}
function b(e) {
  return `${Math.round(e * 1e5) / 1e3}%`;
}
const o = { KeyN: "next", KeyP: "previous", KeyS: "save", KeyE: "edit", KeyF: "find" };
function k(e) {
  if (!e.altKey || e.ctrlKey || e.metaKey) return null;
  const t = e.code ? o[e.code] : void 0;
  return t || (o[`Key${e.key.toUpperCase()}`] ?? null);
}
export {
  d as a,
  K as b,
  l as c,
  m as e,
  E as i,
  k,
  b as p,
  i as s,
  p as u
};
//# sourceMappingURL=utils-DHSPp2Zo.js.map
