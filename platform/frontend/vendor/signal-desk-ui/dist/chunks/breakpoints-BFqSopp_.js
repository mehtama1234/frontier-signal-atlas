const s = { tablet: 600, landscape: 900, desktop: 1280 };
function i(t) {
  return t < s.tablet ? "phone" : t < s.landscape ? "portrait" : t < s.desktop ? "landscape" : "desktop";
}
const l = 1 / 5, u = 12;
function p(t, e) {
  const a = t.reduce((r, c) => r + Math.max(0, c), 0), n = Math.floor(e * l), o = a > 0 && a <= n;
  return { total: a, limit: n, fits: o, scrollPadding: o ? a + u : 0 };
}
export {
  s as B,
  l as S,
  u as a,
  i as l,
  p as s
};
//# sourceMappingURL=breakpoints-BFqSopp_.js.map
