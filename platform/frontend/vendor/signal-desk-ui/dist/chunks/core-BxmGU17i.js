import { useState as h, useRef as E, useCallback as F, useEffect as v, useLayoutEffect as L } from "react";
import { P as I } from "./IconButton-D1ZMSfvC.js";
import { r as y } from "./words-TLrjDgDv.js";
function z({ unit: e, unitSingular: t, numberFormat: i = "international", format: n }) {
  const r = (a) => n ? n(a) : e === "%" ? `${y(a, i)}%` : y(a, i);
  return { num: r, words: (a) => e === "%" ? r(a) : `${r(a)} ${a === 1 && t ? t : e}`, unit: e };
}
function R(e, t = 5) {
  if (!(e > 0)) return 1;
  const i = e / Math.max(1, t), n = 10 ** Math.floor(Math.log10(i)), r = i / n;
  return (r <= 1 ? 1 : r <= 2 ? 2 : r <= 2.5 ? 2.5 : r <= 5 ? 5 : 10) * n;
}
const d = (e) => Math.round(e * 1e9) / 1e9;
function m(e, t, i = 5) {
  const n = R(t - e, i), r = [], s = Math.ceil(d(e / n)) * n;
  d(s) !== d(e) && r.push(e);
  for (let a = s; a < t + n - 1e-9; a += n) r.push(d(a));
  return r;
}
function x(e, t) {
  const [i, n] = e, [r, s] = t, a = n === i ? 0 : (s - r) / (n - i), o = (u) => r + (u - i) * a;
  return o.domain = e, o.range = t, o;
}
function f(e, t) {
  throw new I(e, t);
}
function N(e, t, i) {
  (typeof t != "number" || !Number.isFinite(t)) && f(e, `${i} must be a number (got ${String(t)}).`);
}
function U(e, t, i) {
  for (const n of i)
    n.unit !== void 0 && n.unit !== t && f(
      e,
      `one scale per chart. This scale is in "${t}" but ${n.label ? `"${n.label}"` : "an item"} is in "${n.unit}". Draw a second chart, on its own card, for the second unit.`
    );
}
function W(e, t, i, n, r) {
  t < i - 1e-9 && f(e, `${r} (${t}) is below the start of the scale (${i}).`), t > n + 1e-9 && f(e, `${r} (${t}) is above the top of the scale (${n}).`);
}
const G = {
  public: "solid",
  company: "solid",
  reading: "dashed",
  proposal: "dashed",
  illustrative: "dotted"
}, S = [
  { slot: 1, name: "Espresso", dash: "solid", shape: "circle" },
  { slot: 2, name: "Rust", dash: "dashed", shape: "square" },
  { slot: 3, name: "Taupe", dash: "dotted", shape: "triangle" },
  { slot: 4, name: "Peach", dash: "dashdot", shape: "diamond" },
  { slot: 5, name: "Muted", dash: "sparse", shape: "ring" }
], p = 5;
function _(e, t = !1) {
  return t ? "other" : S[e].slot;
}
function j(e, t = p - 1, i = !0) {
  if (e.length <= p) return e;
  const n = i ? [...e].sort((s, a) => a.value - s.value) : e, r = n.slice(t);
  return [...n.slice(0, t), { label: `Other (${r.length})`, value: r.reduce((s, a) => s + a.value, 0), other: !0, members: r.map((s) => s.label) }];
}
function q(e, t) {
  const i = t.filter((r) => !r.other).length;
  i > p && f(e, `at most ${p} series can be told apart (got ${i}). Fold the rest into "Other" with foldOther().`);
  const n = t.findIndex((r) => r.other);
  n !== -1 && n !== t.length - 1 && f(e, '"Other" must be the last series.');
}
function M(e, t = 13) {
  return e.length * t * 0.5 + 2;
}
function B(e, t, i = 13, n = 2) {
  const r = e.split(/\s+/).filter(Boolean), s = [];
  let a = "";
  for (const o of r) {
    const u = a ? `${a} ${o}` : o;
    if (M(u, i) <= t) {
      a = u;
      continue;
    }
    if (!a || (s.push(a), a = o, M(a, i) > t)) return null;
  }
  return a && s.push(a), s.length <= n ? s : null;
}
function H(e, t = 14, i = -1 / 0, n = 1 / 0) {
  const r = e.map((o, u) => ({ y: o, i: u })).sort((o, u) => o.y - u.y), s = r.map((o) => o.y);
  for (let o = 1; o < s.length; o++) s[o] - s[o - 1] < t && (s[o] = s[o - 1] + t);
  if (s.length && s[s.length - 1] > n) {
    s[s.length - 1] = n;
    for (let o = s.length - 2; o >= 0; o--) s[o + 1] - s[o] < t && (s[o] = s[o + 1] - t);
  }
  if (s.length && s[0] < i) {
    s[0] = i;
    for (let o = 1; o < s.length; o++) s[o] - s[o - 1] < t && (s[o] = s[o - 1] + t);
  }
  const a = new Array(e.length);
  return r.forEach((o, u) => {
    a[o.i] = s[u];
  }), a;
}
const T = typeof window > "u" ? v : L;
function K(e = 640) {
  const t = E(null), [i, n] = h(e);
  return T(() => {
    const r = t.current;
    if (!r) return;
    let s = 0;
    const a = () => {
      r.setAttribute("data-resizing", "");
      const u = r.clientWidth;
      if (u > 0 && n(Math.round(u)), typeof requestAnimationFrame > "u") {
        r.removeAttribute("data-resizing");
        return;
      }
      cancelAnimationFrame(s), s = requestAnimationFrame(() => {
        s = requestAnimationFrame(() => r.removeAttribute("data-resizing"));
      });
    };
    if (a(), typeof ResizeObserver > "u") return;
    const o = new ResizeObserver(a);
    return o.observe(r), () => {
      o.disconnect(), typeof cancelAnimationFrame < "u" && cancelAnimationFrame(s);
    };
  }, []), [t, i];
}
function X(e) {
  const [t, i] = h(!1);
  return v(() => {
    var s;
    if (e && e !== "auto" || typeof window > "u" || !window.matchMedia) return;
    const n = window.matchMedia("(pointer: coarse)");
    i(n.matches);
    const r = () => i(n.matches);
    return (s = n.addEventListener) == null || s.call(n, "change", r), () => {
      var a;
      return (a = n.removeEventListener) == null ? void 0 : a.call(n, "change", r);
    };
  }, [e]), e === "panel" || e === "tooltip" ? e : t ? "panel" : "tooltip";
}
function J(e, t = null, i) {
  const [n, r] = h(t), [s, a] = h(!1), o = E(i);
  o.current = i;
  const u = F((c) => {
    var l;
    r(c), (l = o.current) == null || l.call(o, c);
  }, []), w = (c) => Math.max(0, Math.min(e - 1, c)), k = (c) => {
    s || u(c);
  }, b = (c) => {
    if (s && n === c) {
      a(!1);
      return;
    }
    u(c), a(!0);
  }, g = () => {
    a(!1), u(null);
  }, $ = () => {
    e && u(n === null ? e - 1 : w(n - 1));
  }, A = () => {
    e && u(n === null ? 0 : w(n + 1));
  }, O = (c) => {
    if (!e) return;
    const l = c.key;
    if (l === "ArrowRight" || l === "ArrowDown") A();
    else if (l === "ArrowLeft" || l === "ArrowUp") $();
    else if (l === "Home") u(0);
    else if (l === "End") u(e - 1);
    else if (l === "Enter" || l === " ")
      n !== null ? b(n) : u(0);
    else if (l === "Escape") {
      if (n === null && !s) return;
      g();
    } else return;
    c.preventDefault(), c.stopPropagation();
  };
  return { active: n !== null && n >= e ? null : n, pinned: s, point: k, pin: b, clear: g, go: u, prev: $, next: A, onKeyDown: O };
}
function Q(e, t) {
  return t > 0 ? Math.round(e / t * 100) : 0;
}
function V(e, t) {
  if (!(e > 0) || !(t > 0)) return "none";
  const i = Math.round(t / e);
  return i <= 1 ? "all" : `about 1 in ${i}`;
}
function Y(e, t, i, n = 5) {
  if (t === void 0) return m(e, i, n);
  let r = m(e, t, n).filter((s) => s <= t + 1e-9);
  return r.length < 3 && (r = m(e, t, n + 2).filter((s) => s <= t + 1e-9)), r;
}
export {
  S as C,
  p as M,
  G as S,
  J as a,
  U as b,
  N as c,
  Y as d,
  W as e,
  q as f,
  _ as g,
  Q as h,
  R as i,
  X as j,
  j as k,
  x as l,
  z as m,
  m as n,
  V as o,
  f as r,
  H as s,
  M as t,
  K as u,
  B as w
};
//# sourceMappingURL=core-BxmGU17i.js.map
