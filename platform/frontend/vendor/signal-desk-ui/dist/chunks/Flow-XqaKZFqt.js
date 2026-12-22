import { jsxs as b, jsx as h, Fragment as Ne } from "react/jsx-runtime";
import { useRef as ot, useEffect as ct, useState as j, useMemo as ge } from "react";
import { S as ve } from "./Status-CWRjdk7G.js";
import { I as pt } from "./IconButton-D1ZMSfvC.js";
import { I as T } from "./icons-CT_oB0DN.js";
import { u as Qe, c as E } from "./utils-DHSPp2Zo.js";
import { u as Je } from "./core-BxmGU17i.js";
import { A as Me, V as X, S as Qt, M as qe } from "./words-TLrjDgDv.js";
import { F as W, L as vt } from "./layout-words-CWQNl6Mu.js";
import { B as _e } from "./breakpoints-BFqSopp_.js";
const tn = [{ id: "yes", label: "Yes", carries: "choice" }, { id: "no", label: "No", carries: "choice" }];
function G(t) {
  var i;
  return t.type === "note" ? { ins: [], outs: [] } : {
    ins: t.type === "source" ? [] : t.inputs,
    outs: t.type === "finding" ? [] : t.type === "decision" ? (i = t.outputs) != null && i.length ? t.outputs : tn : t.outputs
  };
}
function en(t, i) {
  const { ins: a, outs: s } = G(t), o = (n, c) => (n == null ? void 0 : n.length) === 0 ? [] : c ? n ?? [void 0] : [n == null ? void 0 : n[0]];
  return { ins: o(a, i === "port"), outs: o(s, i === "port" || t.type === "decision") };
}
const Dt = {
  card: { w: 210, h: 104 },
  pill: { w: 184, h: 48 },
  icon: { w: 168, h: 96 },
  port: { w: 210, h: 0 }
}, nn = 132;
function I(t, i) {
  var s, o;
  if (i === "card" && t.type) return { w: Dt.card.w, h: nn };
  if (i !== "port") return Dt[i];
  const a = (((s = t.inputs) == null ? void 0 : s.length) ?? 0) + (((o = t.outputs) == null ? void 0 : o.length) ?? 0);
  return { w: Dt.port.w, h: 40 + 26 * Math.max(1, a) + 6 + (t.state ? 30 : 0) };
}
function wt(t, i, a, s) {
  const { w: o, h: n } = I(t, i);
  if (i !== "port" && a === "out" && t.type === "decision") {
    const c = G(t).outs ?? [], d = Math.max(0, c.findIndex((f) => f.id === s));
    return [t.x + o, t.y + n * (d + 1) / (c.length + 1)];
  }
  if (i === "port") {
    const c = t.inputs ?? [], d = t.outputs ?? [], f = a === "in" ? Math.max(0, c.findIndex((y) => y.id === s)) : c.length + Math.max(0, d.findIndex((y) => y.id === s));
    return [t.x + (a === "in" ? 0 : o), t.y + 40 + (t.state ? 20 : 0) + 26 * f + 13];
  }
  return [t.x + (a === "in" ? 0 : o), t.y + n / 2];
}
function Se(t, i, a) {
  const [s, o] = i, [n, c] = a, d = (_) => Math.round(_ * 10) / 10;
  if (t === "straight") return `M${d(s)} ${d(o)}L${d(n)} ${d(c)}`;
  const f = n > s ? (s + n) / 2 : s + 30;
  if (t === "step") {
    if (n > s) return `M${d(s)} ${d(o)}H${d(f)}V${d(c)}H${d(n)}`;
    const _ = (o + c) / 2;
    return `M${d(s)} ${d(o)}H${d(s + 24)}V${d(_)}H${d(n - 24)}V${d(c)}H${d(n)}`;
  }
  if (t === "smooth") {
    if (n <= s || Math.abs(c - o) < 2) return Se("bezier", i, a);
    const _ = Math.min(10, Math.abs(c - o) / 2, (n - s) / 4), m = c > o ? _ : -_;
    return `M${d(s)} ${d(o)}H${d(f - _)}Q${d(f)} ${d(o)} ${d(f)} ${d(o + m)}V${d(c - m)}Q${d(f)} ${d(c)} ${d(f + _)} ${d(c)}H${d(n)}`;
  }
  const y = Math.max(40, Math.abs(n - s) / 2);
  return `M${d(s)} ${d(o)}C${d(s + y)} ${d(o)} ${d(n - y)} ${d(c)} ${d(n)} ${d(c)}`;
}
function Ce(t, i, a) {
  const s = /* @__PURE__ */ new Set(), o = [i];
  for (; o.length; ) {
    const n = o.pop();
    if (n === a) return !0;
    s.has(n) || (s.add(n), t.filter((c) => c.from === n && !c.back).forEach((c) => o.push(c.to)));
  }
  return !1;
}
function sn(t, i) {
  return Ce(t.filter((a) => a !== i), i.to, i.from);
}
function Mt(t, i, a, s, o = {}) {
  const n = a.find((m) => m.id === t.node), c = a.find((m) => m.id === i.node);
  if (!n || !c) return "That part is not on this canvas.";
  if (n.id === c.id) return "A part cannot link to itself.";
  if (n.type === "note" || c.type === "note") return W.notesNeverLink;
  if (n.type === "finding") return W.findingEnds(n.title);
  if (c.type === "source") return W.sourceStarts(c.title);
  if (c.state === "disabled") return W.switchedOff(c.title);
  if (s.some((m) => m.from === n.id && m.to === c.id && (m.fromPort ?? "") === (t.port ?? "") && (m.toPort ?? "") === (i.port ?? ""))) return `${n.title} already links to ${c.title}.`;
  const d = G(n).outs, f = G(c).ins, y = (d == null ? void 0 : d.find((m) => m.id === t.port)) ?? (t.port || d == null ? void 0 : d[0]), _ = (f == null ? void 0 : f.find((m) => m.id === i.port)) ?? (i.port || f == null ? void 0 : f[0]);
  if (n.outputs && n.outputs.length === 0) return `${n.title} has no output.`;
  if (c.inputs && c.inputs.length === 0) return `${c.title} takes no input.`;
  if (y != null && y.kind && (_ != null && _.kind) && y.kind !== _.kind) return `${c.title} takes ${_.kind}, not ${y.kind}.`;
  if (y != null && y.carries && (_ != null && _.carries) && y.carries !== _.carries) return W.takesNot(c.title, W.carries[_.carries], W.carries[y.carries]);
  if (_ && !_.multi && s.some((m) => {
    var l, g;
    return m.to === c.id && (m.toPort ?? ((g = (l = c.inputs) == null ? void 0 : l[0]) == null ? void 0 : g.id)) === _.id;
  })) return `${c.title} already has a link into ${_.label ?? _.id}.`;
  if (!o.allowCycles && Ce(s, c.id, n.id)) return `That would make a loop: ${c.title} already leads to ${n.title}.`;
  for (const m of o.rules ?? []) {
    const l = m(t, i, { nodes: a, edges: s });
    if (l) return l;
  }
  return null;
}
function Ln(t, i, a) {
  return (s, o, { nodes: n, edges: c }) => {
    const d = n.find((_) => _.id === o.node);
    if (!d || d.kind !== t) return null;
    const f = n.find((_) => _.id === s.node);
    if ((f == null ? void 0 : f.kind) === i) return null;
    const y = (_, m = /* @__PURE__ */ new Set()) => {
      if (m.has(_)) return !1;
      m.add(_);
      const l = n.find((g) => g.id === _);
      return (l == null ? void 0 : l.kind) === i ? !0 : c.filter((g) => g.to === _ && !g.back).some((g) => y(g.from, m));
    };
    return y(s.node) ? null : a ?? `${t} needs a ${i} before it.`;
  };
}
function In(t, i, a = Me.addStepBetween) {
  return (s, o, n, c) => !i || i(s, o, n, c) ? { label: a, step: t } : null;
}
function on(t, i, a, s, o, n = {}) {
  var M, L, k, N;
  const c = s.find((S) => S.id === t.node), d = s.find((S) => S.id === i.node);
  if (!c || !d) return null;
  const f = `${(a.step.kind ?? "step").toLowerCase().replace(/\W+/g, "-")}-between-${c.id}-${d.id}`;
  let y = f;
  for (let S = 2; s.some((D) => D.id === y); S += 1) y = `${f}-${S}`;
  const _ = { ...a.step, id: y, x: Math.round((c.x + d.x) / 2), y: Math.round((c.y + d.y) / 2) + 40 }, m = [...s, _], l = (L = (M = _.inputs) == null ? void 0 : M[0]) == null ? void 0 : L.id, g = (N = (k = _.outputs) == null ? void 0 : k[0]) == null ? void 0 : N.id;
  if (Mt(t, { node: y, port: l }, m, o, n)) return null;
  const p = { id: `${y}-in`, from: t.node, fromPort: t.port, to: y, toPort: l, status: "reading" };
  if (Mt({ node: y, port: g }, i, m, [...o, p], n)) return null;
  const v = { id: `${y}-out`, from: y, fromPort: g, to: i.node, toPort: i.port, status: "reading" };
  return { nodes: m, edges: [...o, p, v], node: _, links: [p, v] };
}
function Pe(t, i, a, s, o, n, c = {}) {
  for (const d of s) {
    const f = d(t, i, a, { nodes: o, edges: n });
    if (!f) continue;
    const y = on(t, i, f, o, n, c);
    if (y) return { fix: f, applied: y };
  }
  return null;
}
function Oe(t, i, a) {
  const s = (o) => {
    var n;
    return ((n = i.find((c) => c.id === o)) == null ? void 0 : n.title) ?? o;
  };
  return {
    takes: a.filter((o) => o.to === t.id).map((o) => `${s(o.from)}${o.status ? ` (${o.status === "public" ? "sourced" : o.status === "illustrative" ? "example" : "our reading"})` : ""}`),
    feeds: a.filter((o) => o.from === t.id).map((o) => `${s(o.to)}${o.back ? " (goes back)" : ""}`)
  };
}
function Jt(t) {
  if (t.short) return t.short;
  if (t.title.length <= 16) return t.title;
  const i = t.title.slice(0, 16);
  return `${i.slice(0, i.lastIndexOf(" ") > 6 ? i.lastIndexOf(" ") : 15)}…`;
}
function an(t, i, a) {
  const s = [];
  for (const o of t)
    (a === "down" || a === "both") && o.from === i && s.push(o.to), (a === "up" || a === "both") && o.to === i && s.push(o.from);
  return s;
}
function qt(t, i, a = 1 / 0, s = "both") {
  const o = /* @__PURE__ */ new Map([[i, 0]]);
  let n = [i];
  for (let c = 1; c <= a && n.length; c += 1) {
    const d = [];
    for (const f of n)
      for (const y of an(t, f, s))
        o.has(y) || (o.set(y, c), d.push(y));
    n = d;
  }
  return o;
}
function An(t, i, a) {
  var o;
  const s = [];
  for (const [n, c] of qt(t, i, 1 / 0, a))
    c !== 0 && (s[o = c - 1] ?? (s[o] = [])).push(n);
  return s;
}
function Tn(t, i, a) {
  const s = /* @__PURE__ */ new Map([[i, null]]), o = [i];
  for (; o.length; ) {
    const d = o.shift();
    if (d === a) break;
    for (const f of t) {
      const y = f.from === d ? f.to : f.to === d ? f.from : null;
      y === null || s.has(y) || (s.set(y, { from: d, edge: f }), o.push(y));
    }
  }
  if (!s.has(a)) return null;
  const n = [], c = [];
  for (let d = a; d !== void 0; ) {
    n.unshift(d);
    const f = s.get(d);
    if (!f) break;
    c.unshift(f.edge), d = f.from;
  }
  return { ids: n, links: c };
}
function rn(t) {
  const i = [], a = [];
  for (const s of t.filter((o) => !o.back))
    qt(a, s.to, 1 / 0, "down").has(s.from) ? i.push(s) : a.push(s);
  return i;
}
function Le(t, i) {
  const a = new Set(rn(i)), s = i.filter((n) => !n.back && !a.has(n)), o = new Map(t.map((n) => [n.id, 0]));
  for (let n = 0; n < t.length; n += 1) {
    let c = !1;
    for (const d of s) {
      const f = (o.get(d.from) ?? 0) + 1;
      o.has(d.to) && f > o.get(d.to) && (o.set(d.to, f), c = !0);
    }
    if (!c) break;
  }
  return o;
}
function Dn(t, i, a = {}) {
  const { dir: s = "lr", style: o = "card", gap: n = 90, across: c = 36 } = a, d = Le(t.filter((l) => l.type !== "note"), i), f = /* @__PURE__ */ new Map();
  for (const l of t) if (l.type !== "note") {
    const g = d.get(l.id) ?? 0;
    f.set(g, [...f.get(g) ?? [], l]);
  }
  const y = Math.max(...t.map((l) => I(l, o).w), 1), _ = Math.max(...t.map((l) => I(l, o).h), 1), m = /* @__PURE__ */ new Map();
  for (const [l, g] of f)
    g.sort((p, v) => s === "lr" ? p.y - v.y : p.x - v.x), g.forEach((p, v) => m.set(p.id, s === "lr" ? [l * (y + n), v * (_ + c)] : [v * (y + c), l * (_ + n)]));
  return t.map((l) => m.has(l.id) ? { ...l, x: m.get(l.id)[0], y: m.get(l.id)[1] } : l);
}
function $e(t, i) {
  return Math.round(t / i) * i;
}
function zn(t, i = 16, a) {
  return t.map((s) => !a || a.includes(s.id) ? { ...s, x: $e(s.x, i), y: $e(s.y, i) } : s);
}
function En(t, i, a, s = "card") {
  const o = t.filter((f) => i.includes(f.id));
  if (o.length < 2) return t;
  const n = Math.min(...o.map((f) => f.x)), c = Math.min(...o.map((f) => f.y)), d = o.reduce((f, y) => f + y.x + I(y, s).w / 2, 0) / o.length;
  return t.map((f) => i.includes(f.id) ? a === "left" ? { ...f, x: n } : a === "top" ? { ...f, y: c } : { ...f, x: Math.round(d - I(f, s).w / 2) } : f);
}
function Bn(t, i, a) {
  const s = a === "across" ? "x" : "y", o = t.filter((f) => i.includes(f.id)).sort((f, y) => f[s] - y[s]);
  if (o.length < 3) return t;
  const n = o[0][s], c = (o[o.length - 1][s] - n) / (o.length - 1), d = new Map(o.map((f, y) => [f.id, Math.round(n + c * y)]));
  return t.map((f) => d.has(f.id) ? { ...f, [s]: d.get(f.id) } : f);
}
function te(t, i = "card", a = 20, s = 44) {
  return [...new Set(t.map((n) => n.groupId).filter(Boolean))].map((n) => {
    const c = t.filter((m) => m.groupId === n), d = Math.min(...c.map((m) => m.x)) - a, f = Math.min(...c.map((m) => m.y)) - a - s, y = Math.max(...c.map((m) => m.x + I(m, i).w)) + a, _ = Math.max(...c.map((m) => m.y + I(m, i).h)) + a;
    return { id: n, x: d, y: f, w: y - d, h: _ - f };
  });
}
function Fn(t, i = "card", a = 32) {
  let s = t;
  const o = te(s, i).sort((c, d) => c.x - d.x);
  let n = -1 / 0;
  for (const c of o) {
    const d = n === -1 / 0 ? 0 : Math.max(0, n + a - c.x);
    d && (s = s.map((f) => f.groupId === c.id ? { ...f, x: f.x + d } : f)), n = Math.max(n, c.x + d + c.w);
  }
  return s;
}
function Rn(t, i, a, s = {}, o = "card") {
  if (!a.length) return { nodes: t, edges: i };
  const n = te(t, o), c = (m) => {
    var g;
    const l = (g = t.find((p) => p.id === m)) == null ? void 0 : g.groupId;
    return l && a.includes(l) ? `group:${l}` : m;
  }, d = a.flatMap((m) => {
    const l = n.find((p) => p.id === m), g = t.filter((p) => p.groupId === m);
    return l ? [{ id: `group:${m}`, type: "group", x: l.x + 20, y: l.y + 44, title: s[m] ?? m, inside: g.map((p) => p.short ?? p.title), collapsed: !0 }] : [];
  }), f = t.filter((m) => !(m.groupId && a.includes(m.groupId))), y = /* @__PURE__ */ new Set(), _ = [];
  for (const m of i) {
    const l = c(m.from), g = c(m.to);
    if (l === g) continue;
    const p = `${l}>${g}`;
    y.has(p) || (y.add(p), _.push({ ...m, id: l === m.from && g === m.to ? m.id : `${m.id}~`, from: l, to: g, fromPort: l === m.from ? m.fromPort : void 0, toPort: g === m.to ? m.toPort : void 0 }));
  }
  return { nodes: [...f, ...d], edges: _ };
}
function ln(t) {
  return new Map(t.map((i) => [i.to, i.from]));
}
function cn(t, i, a, s = "lr") {
  return i.filter((o) => o.from === a).map((o) => t.find((n) => n.id === o.to)).filter(Boolean).sort((o, n) => s === "lr" ? o.y - n.y : o.x - n.x);
}
function Wn(t, i, a = {}) {
  const { dir: s = "lr", folded: o = [], style: n = "pill", gap: c = 80, across: d = 16 } = a, f = ln(i), y = t.filter((N) => !f.has(N.id)).sort((N, S) => s === "lr" ? N.y - S.y : N.x - S.x), _ = Math.max(...t.map((N) => I(N, n).w), 1), m = Math.max(...t.map((N) => I(N, n).h), 1), l = s === "lr" ? m + d : _ + d, g = /* @__PURE__ */ new Map(), p = /* @__PURE__ */ new Map(), v = /* @__PURE__ */ new Set();
  let M = 0;
  const L = (N, S) => {
    v.add(N.id), p.set(N.id, S);
    const D = o.includes(N.id) ? [] : cn(t, i, N.id, s);
    if (!D.length)
      return g.set(N.id, M), M += l, g.get(N.id);
    const yt = D.map((H) => L(H, S + 1)), St = (yt[0] + yt[yt.length - 1]) / 2;
    return g.set(N.id, St), St;
  };
  return y.forEach((N) => L(N, 0)), { nodes: t.map((N) => {
    if (!v.has(N.id)) return N;
    const S = p.get(N.id), D = Math.round(g.get(N.id));
    return s === "lr" ? { ...N, x: S * (_ + c), y: D } : { ...N, x: D, y: S * (m + c) };
  }), shown: v, depth: p };
}
function Un(t, i) {
  const a = /* @__PURE__ */ new Set(), s = [i];
  for (; s.length; ) {
    const o = s.pop();
    for (const n of t) n.from === o && !a.has(n.to) && (a.add(n.to), s.push(n.to));
  }
  return a;
}
function Kn(t, i, a, s = {}) {
  const { turn: o = 0, inner: n = 150, outer: c = 270, style: d = "pill" } = s, f = qt(i, a, 1 / 0, "both"), y = new Map(t.map((m) => [m.id, f.get(m.id) === 0 ? 0 : f.get(m.id) === 1 ? 1 : 2])), _ = /* @__PURE__ */ new Map();
  for (const m of [1, 2]) {
    const l = t.filter((g) => y.get(g.id) === m);
    l.forEach((g, p) => {
      const v = (o + 360 * p / Math.max(1, l.length) + (m === 2 ? 180 / Math.max(1, l.length) : 0)) * Math.PI / 180 - Math.PI / 2, M = m === 1 ? n : c;
      _.set(g.id, [Math.cos(v) * M, Math.sin(v) * M]);
    });
  }
  return _.set(a, [0, 0]), {
    nodes: t.map((m) => {
      const l = _.get(m.id), g = I(m, d);
      return { ...m, x: Math.round(l[0] - g.w / 2), y: Math.round(l[1] - g.h / 2) };
    }),
    ring: y
  };
}
function Hn(t, i, a, s = {}) {
  const { style: o = "pill", laneH: n = 110, gap: c = 56, head: d = 150 } = s, f = Le(t, i), y = [...t].sort((l, g) => f.get(l.id) - f.get(g.id) || l.x - g.x), _ = Math.max(...t.map((l) => I(l, o).w), 1), m = new Map(y.map((l, g) => [l.id, g]));
  return {
    nodes: t.map((l) => {
      const g = Math.max(0, a.indexOf(l.lane ?? ""));
      return { ...l, x: d + m.get(l.id) * (_ + c), y: g * n + (n - I(l, o).h) / 2 };
    }),
    bands: a.map((l, g) => ({ lane: l, y: g * n, h: n }))
  };
}
function Vn(t, i) {
  const a = (s) => {
    var o;
    return (o = t.find((n) => n.id === s)) == null ? void 0 : o.lane;
  };
  return i.filter((s) => a(s.from) && a(s.to) && a(s.from) !== a(s.to));
}
function zt(t) {
  return Math.round(Date.UTC(+t.slice(0, 4), +t.slice(5, 7) - 1, +t.slice(8, 10)) / 864e5);
}
function Ie(t) {
  return new Date(t * 864e5).toISOString().slice(0, 10);
}
function dn(t, i) {
  if (i === "month") return `${t.slice(0, 7)}-01`;
  const a = zt(t), s = (new Date(a * 864e5).getUTCDay() + 6) % 7;
  return Ie(a - s);
}
function Yn(t, i, a) {
  if (i === "week") return dn(Ie(zt(t) + 7 * a), "week");
  const s = +t.slice(0, 4), o = +t.slice(5, 7) - 1 + a, n = s + Math.floor(o / 12), c = (o % 12 + 12) % 12;
  return `${n}-${String(c + 1).padStart(2, "0")}-01`;
}
function jn(t, i) {
  const a = (s) => {
    var o;
    return (o = t.find((n) => n.id === s)) == null ? void 0 : o.date;
  };
  return i.filter((s) => {
    const o = a(s.from), n = a(s.to);
    return !!o && !!n && zt(o) > zt(n);
  });
}
function Xn(t, i) {
  const a = [];
  for (const s of i) {
    const o = t.find((c) => c.id === s.id);
    if (!o) {
      a.push({ id: s.id, kind: "added", title: s.title, notes: [] });
      continue;
    }
    const n = [];
    o.title !== s.title && n.push(`was “${o.title}”`), (o.role ?? "") !== (s.role ?? "") && n.push(`was ${o.role ?? "no role"}`), (o.status ?? "") !== (s.status ?? "") && n.push("status changed"), (o.x !== s.x || o.y !== s.y) && n.push("moved"), n.length && a.push({ id: s.id, kind: "changed", title: s.title, notes: n });
  }
  for (const s of t) i.some((o) => o.id === s.id) || a.push({ id: s.id, kind: "removed", title: s.title, notes: [] });
  return a;
}
function Zn(t, i) {
  const a = (n) => `${n.from}>${n.to}`, s = new Set(t.map(a)), o = new Set(i.map(a));
  return { added: i.filter((n) => !s.has(a(n))), removed: t.filter((n) => !o.has(a(n))) };
}
function Gn(t, i) {
  const a = t.toLowerCase().split(/\s+/).filter(Boolean);
  if (!a.length) return [];
  const s = i.toLowerCase(), o = /* @__PURE__ */ new Set();
  for (const n of a) {
    let c = 0, d = !1;
    for (let f = 0; f < s.length && !d; f += 1) {
      if (s[f] !== n[0]) continue;
      const y = [];
      c = f;
      for (const _ of n) {
        const m = s.indexOf(_, c);
        if (m < 0) break;
        y.push(m), c = m + 1;
      }
      y.length === n.length && (y.forEach((_) => o.add(_)), d = !0);
    }
    if (!d) return null;
  }
  return [...o].sort((n, c) => n - c);
}
function Qn(t) {
  let i = t >>> 0;
  return () => (i = i * 1664525 + 1013904223 >>> 0, i / 4294967296);
}
const un = { public: "Sourced", company: "Company report", reading: "Our reading", proposal: "Our proposal", illustrative: "Example" }, fn = { straight: "Straight", step: "Step", smooth: "Smooth step", bezier: "Bezier" }, hn = { open: "arrow at the end", none: "no arrow", both: "arrows at both ends" };
function Jn(t, i, a = "bezier") {
  const s = (o) => {
    var n;
    return ((n = i.find((c) => c.id === o)) == null ? void 0 : n.title) ?? o;
  };
  return [
    `${s(t.from)} ${t.back ? "goes back to" : "feeds"} ${s(t.to)}${t.label && t.label !== "feeds" ? ` (${t.label})` : ""}`.replace(/([^.?!])$/, "$1."),
    t.status ? `${un[t.status]}.` : "No status yet.",
    `${fn[t.shape ?? a]} path, ${hn[t.arrow ?? "open"]}.`,
    t.flowing ? "Data flowing." : "",
    t.broken ? "Broken: one end is missing." : ""
  ].filter(Boolean).join(" ");
}
function mn(t) {
  return t >= 0.8 ? "full" : t >= 0.6 ? "short" : "number";
}
const pn = (t) => t ? `sd-fnode--${t}` : "sd-fnode--none", wn = { source: "source", step: "arrowRight", decision: "flow", finding: "bookmark", note: "document", group: "layers" };
function Et(t) {
  return t.kind ?? (t.type ? W.types[t.type] : void 0);
}
const yn = 28;
function gn({ node: t, index: i, variant: a = "card", detail: s = "full", selected: o, label: n, onSelect: c, onKeyDown: d, onPointerDown: f, onPointerUp: y, used: _, className: m }) {
  var k;
  const l = t.status && t.type !== "note" ? Qt[t.status] : void 0, g = s === "full" && !!l && a === "card", p = Et(t), v = t.icon ?? (t.type ? wn[t.type] : void 0), M = t.state ? W.states[t.state] : void 0, L = t.type === "decision" ? G(t).outs ?? [] : [];
  return /* @__PURE__ */ h(
    "button",
    {
      type: "button",
      className: E("sd-fnode", `sd-fnode--${a}`, pn(t.type === "note" ? void 0 : t.status), t.type && `sd-fnode--t-${t.type}`, t.state && `is-${t.state}`, `is-${s}`, o && "is-selected", t.example && "is-example", t.collapsed && "is-collapsed", m),
      "aria-pressed": o,
      "aria-label": n ?? `${p ? `${p}: ` : ""}${t.title}${l ? `, ${l}` : ""}${M ? `, ${M.toLowerCase()}` : ""}`,
      "data-state": t.state,
      "data-node": t.id,
      onClick: c,
      onKeyDown: d,
      onPointerDown: f,
      onPointerUp: y,
      children: s === "number" ? /* @__PURE__ */ h("span", { className: "sd-fnode__num", children: i }) : s === "short" ? /* @__PURE__ */ h("span", { className: "sd-fnode__short", children: Jt(t) }) : /* @__PURE__ */ b(Ne, { children: [
        a === "icon" && /* @__PURE__ */ h("span", { className: "sd-disc sd-disc--md sd-fnode__icon", children: /* @__PURE__ */ h(T, { name: t.icon ?? "pulse", size: 16 }) }),
        (a === "card" || a === "port") && p && s === "full" && /* @__PURE__ */ b("span", { className: "sd-fnode__kick", children: [
          v && (t.type ? /* @__PURE__ */ h("span", { className: "sd-disc sd-disc--sm sd-fnode__disc", children: /* @__PURE__ */ h(T, { name: v, size: 14 }) }) : /* @__PURE__ */ h(T, { name: v, size: 14 })),
          p,
          t.role ? ` · ${t.role}` : "",
          a === "port" && l ? ` · ${t.example ? "Example" : l}` : ""
        ] }),
        /* @__PURE__ */ h("span", { className: "sd-fnode__title", children: t.title }),
        t.title.length > yn && /* @__PURE__ */ h("span", { className: "sd-fnode__tip", "aria-hidden": "true", children: t.title }),
        a === "card" && s === "full" && t.body && /* @__PURE__ */ h("span", { className: "sd-fnode__body", children: t.body }),
        a === "card" && s === "full" && t.type === "group" && /* @__PURE__ */ b("span", { className: "sd-fnode__inside", children: [
          /* @__PURE__ */ b("span", { className: "sd-fnode__body", children: [
            W.inside(((k = t.inside) == null ? void 0 : k.length) ?? 0),
            t.example ? " · example" : ""
          ] }),
          t.inside && t.inside.length > 0 && /* @__PURE__ */ h("span", { className: "sd-fnode__chips", children: t.inside.map((N) => /* @__PURE__ */ h("span", { className: "sd-fnode__chip", children: N }, N)) })
        ] }),
        a === "card" && s === "full" && L.length > 0 && /* @__PURE__ */ h("span", { className: "sd-fnode__outs", "aria-hidden": "true", children: L.map((N) => /* @__PURE__ */ h("span", { children: N.label ?? N.id }, N.id)) }),
        o && /* @__PURE__ */ h("span", { className: "sd-fnode__picked", children: qe.picked }),
        M && s === "full" && /* @__PURE__ */ b("span", { className: "sd-fnode__state", children: [
          M,
          t.stateNote ? ` · ${t.stateNote}` : ""
        ] }),
        a === "port" && s === "full" && /* @__PURE__ */ b("span", { className: "sd-fnode__ports", children: [
          (t.inputs ?? []).map((N) => /* @__PURE__ */ b("span", { className: E("sd-fnode__port", _ && !_.ins.has(N.id) && "is-open"), children: [
            "in · ",
            N.label ?? N.id,
            _ && !_.ins.has(N.id) ? " · open" : ""
          ] }, `i${N.id}`)),
          (t.outputs ?? []).map((N) => /* @__PURE__ */ b("span", { className: E("sd-fnode__port sd-fnode__port--out", _ && !_.outs.has(N.id) && "is-open"), children: [
            N.label ?? N.id,
            " · out"
          ] }, `o${N.id}`))
        ] }),
        g && /* @__PURE__ */ h(ve, { kind: t.status, className: "sd-fnode__tag", children: t.example ? "Example" : void 0 }),
        a === "pill" && l && s === "full" && /* @__PURE__ */ h("span", { className: "sd-fnode__tagword", children: t.example ? "Example" : l })
      ] })
    }
  );
}
function _n(t, i, a, s) {
  const [o, n] = i, [c, d] = a;
  if (t === "bezier") {
    const l = Math.max(40, Math.abs(c - o) / 2), g = [o + l, n], p = [c - l, d];
    return s.map((v) => {
      const M = 1 - v;
      return [M * M * M * o + 3 * M * M * v * g[0] + 3 * M * v * v * p[0] + v * v * v * c, M * M * M * n + 3 * M * M * v * g[1] + 3 * M * v * v * p[1] + v * v * v * d];
    });
  }
  if (t === "straight" || c <= o) return s.map((l) => [o + (c - o) * l, n + (d - n) * l]);
  const f = (o + c) / 2, y = [[o, n], [f, n], [f, d], [c, d]], _ = y.slice(1).map((l, g) => Math.hypot(l[0] - y[g][0], l[1] - y[g][1])), m = _.reduce((l, g) => l + g, 0) || 1;
  return s.map((l) => {
    let g = l * m;
    for (let p = 0; p < _.length; p += 1) {
      if (g <= _[p] || p === _.length - 1) {
        const v = _[p] ? Math.min(1, g / _[p]) : 0;
        return [y[p][0] + (y[p + 1][0] - y[p][0]) * v, y[p][1] + (y[p + 1][1] - y[p][1]) * v];
      }
      g -= _[p];
    }
    return [c, d];
  });
}
function Gt({ from: t, to: i, shape: a = "bezier", status: s, label: o, hot: n, back: c, invalid: d, draft: f, arrow: y = "open", broken: _, flowing: m, id: l, className: g }) {
  const p = Se(a, t, i), v = (t[0] + i[0]) / 2, M = (t[1] + i[1]) / 2, L = _ ? o ? `${o} · ${W.broken}` : W.broken : o;
  return /* @__PURE__ */ b("g", { className: E("sd-fedge", s && `sd-fedge--${s}`, n && "is-hot", c && "is-back", d && "is-invalid", f && "is-draft", _ && "is-broken", m && "is-flowing", g), "data-edge": l, "data-arrow": y, children: [
    /* @__PURE__ */ h("path", { className: "sd-fedge__line", d: p }),
    y !== "none" && /* @__PURE__ */ h("path", { className: "sd-fedge__arrow", d: `M${i[0] - 8} ${i[1] - 4.5}L${i[0] - 1} ${i[1]}L${i[0] - 8} ${i[1] + 4.5}` }),
    y === "both" && /* @__PURE__ */ h("path", { className: "sd-fedge__arrow sd-fedge__arrow--start", d: `M${t[0] + 8} ${t[1] - 4.5}L${t[0] + 1} ${t[1]}L${t[0] + 8} ${t[1] + 4.5}` }),
    m && _n(a, t, i, [0.25, 0.5, 0.75]).map(([k, N], S) => /* @__PURE__ */ h("circle", { className: `sd-fedge__bead sd-fedge__bead--${S + 1}`, cx: k, cy: N, r: "4" }, S)),
    _ && /* @__PURE__ */ h("path", { className: "sd-fedge__break", d: `M${v - 6} ${M - 22}L${v + 6} ${M - 10}M${v + 6} ${M - 22}L${v - 6} ${M - 10}` }),
    L && /* @__PURE__ */ b("g", { className: "sd-fedge__label", children: [
      /* @__PURE__ */ h("rect", { x: v - L.length * 3.4 - 8, y: M - 12, width: L.length * 6.8 + 16, height: 22, rx: "4" }),
      /* @__PURE__ */ h("text", { x: v, y: M + 4, textAnchor: "middle", children: L })
    ] })
  ] });
}
function ke({ x: t, y: i, side: a, carries: s = "evidence", used: o, node: n, port: c, onPointerDown: d, active: f }) {
  return /* @__PURE__ */ b("g", { className: E("sd-fhandle", `sd-fhandle--${a}`, `sd-fhandle--${s}`, o && "is-used", f && "is-active"), "data-handle": a, "data-node": n, "data-port": c ?? "", "data-carries": s, onPointerDown: d, "aria-hidden": "true", children: [
    /* @__PURE__ */ h("circle", { className: "sd-fhandle__hit", cx: t, cy: i, r: "22" }),
    s === "reading" ? /* @__PURE__ */ h("rect", { className: "sd-fhandle__dot", x: t - 5.5, y: i - 5.5, width: "11", height: "11" }) : s === "choice" ? /* @__PURE__ */ h("path", { className: "sd-fhandle__dot", d: `M${t} ${i - 7}L${t + 7} ${i}L${t} ${i + 7}L${t - 7} ${i}Z` }) : /* @__PURE__ */ h("circle", { className: E("sd-fhandle__dot", s === "through" && "sd-fhandle__dot--through"), cx: t, cy: i, r: "6" })
  ] });
}
function xe({ nodes: t, edges: i, selected: a, onShow: s, onRemoveEdge: o, onMove: n, onConnectFrom: c, showLabel: d = "Show on canvas", label: f = "The flow as a list" }) {
  const y = ot(null), _ = ot(null);
  if (ct(() => {
    var g, p;
    const l = a ? (g = y.current) == null ? void 0 : g.querySelector(`[data-item="${CSS.escape(a)}"]`) : null;
    (p = l == null ? void 0 : l.scrollIntoView) == null || p.call(l, { block: "nearest" });
  }, [a]), ct(() => {
    var g, p;
    const l = _.current;
    l && (_.current = null, (p = (g = y.current) == null ? void 0 : g.querySelector(`[data-item="${CSS.escape(l.id)}"] [data-move="${l.by}"]:not(:disabled)`)) == null || p.focus());
  }), !t.length) return /* @__PURE__ */ h("p", { className: "sd-flist__empty", children: "Nothing in the list yet." });
  const m = (l) => {
    var g;
    return ((g = t.find((p) => p.id === l)) == null ? void 0 : g.title) ?? l;
  };
  return /* @__PURE__ */ h("ol", { ref: y, className: "sd-flist", "aria-label": f, children: t.map((l, g) => {
    var v;
    const p = Oe(l, t, i);
    return /* @__PURE__ */ b("li", { "data-item": l.id, className: E("sd-flist__item", a === l.id && "is-selected"), children: [
      /* @__PURE__ */ b("div", { className: "sd-flist__main", children: [
        /* @__PURE__ */ b("span", { className: "sd-flist__n", children: [
          g + 1,
          "."
        ] }),
        /* @__PURE__ */ b("div", { className: "sd-flist__text", children: [
          /* @__PURE__ */ b("p", { className: "sd-flist__title", children: [
            Et(l) && /* @__PURE__ */ b("span", { className: "sd-flist__kick", children: [
              Et(l),
              l.role ? ` · ${l.role}` : "",
              l.state ? ` · ${W.states[l.state]}` : ""
            ] }),
            l.title
          ] }),
          l.body && /* @__PURE__ */ h("p", { className: "sd-flist__body", children: l.body }),
          /* @__PURE__ */ b("p", { className: "sd-flist__links", children: [
            "Takes: ",
            p.takes.length ? p.takes.join(", ") : "nothing",
            ". Feeds: ",
            p.feeds.length ? p.feeds.join(", ") : "nothing",
            "."
          ] }),
          o && i.some((M) => M.from === l.id) && /* @__PURE__ */ h("ul", { className: "sd-flist__chips", "aria-label": `Links from ${l.title}`, children: i.filter((M) => M.from === l.id).map((M) => /* @__PURE__ */ b("li", { className: E("sd-flist__chip", M.status && `is-${M.status}`), children: [
            /* @__PURE__ */ b("span", { children: [
              "→ ",
              m(M.to)
            ] }),
            /* @__PURE__ */ h("button", { type: "button", className: "sd-flist__remove", onClick: () => o(M.id), "aria-label": `Remove the link to ${m(M.to)}`, children: /* @__PURE__ */ h(T, { name: "close", size: 16 }) })
          ] }, M.id)) })
        ] }),
        l.status && l.type !== "note" && /* @__PURE__ */ h(ve, { kind: l.status, children: l.example ? "Example" : void 0 })
      ] }),
      (s || n || c) && /* @__PURE__ */ b("div", { className: "sd-flist__acts", children: [
        c && l.type !== "note" && l.type !== "finding" && (((v = l.outputs) == null ? void 0 : v.length) ?? 1) > 0 && /* @__PURE__ */ h("button", { type: "button", className: "sd-flist__show", onClick: () => c(l.id), "aria-label": `Connect ${l.title} to…`, children: "Connect to…" }),
        n && /* @__PURE__ */ h("button", { type: "button", className: "sd-flist__show", "data-move": "-1", disabled: g === 0, onClick: () => {
          _.current = { id: l.id, by: -1 }, n(l.id, -1);
        }, "aria-label": `Move ${l.title} up`, children: "Move up" }),
        n && /* @__PURE__ */ h("button", { type: "button", className: "sd-flist__show", "data-move": "1", disabled: g === t.length - 1, onClick: () => {
          _.current = { id: l.id, by: 1 }, n(l.id, 1);
        }, "aria-label": `Move ${l.title} down`, children: "Move down" }),
        s && /* @__PURE__ */ h("button", { type: "button", className: "sd-flist__show", onClick: () => s(l.id), "aria-label": `${d.replace(/^Show/, `Show ${l.title}`).replace(/ on (canvas|map)$/, " on the $1")}`, children: d })
      ] })
    ] }, l.id);
  }) });
}
function $n({ from: t, nodes: i, edges: a, rules: s, allowCycles: o, onConnect: n, onClose: c, fixes: d = [], onFix: f }) {
  var g;
  const y = ot(null);
  ct(() => {
    var p;
    (p = y.current) == null || p.focus();
  }, []);
  const _ = (g = G(t).outs) != null && g.length ? G(t).outs : [void 0], m = i.filter((p) => p.id !== t.id).flatMap((p) => {
    var M;
    const v = (M = G(p).ins) != null && M.length ? G(p).ins : [void 0];
    return _.flatMap((L) => v.map((k) => {
      var D;
      const N = { node: t.id, port: L == null ? void 0 : L.id }, S = { node: p.id, port: k == null ? void 0 : k.id };
      return { n: p, f: N, t: S, label: `${p.title}${k && (((D = p.inputs) == null ? void 0 : D.length) ?? 0) > 1 ? ` · ${k.label ?? k.id}` : ""}${L && _.length > 1 ? ` (from ${L.label ?? L.id})` : ""}`, why: Mt(N, S, i, a, { rules: s, allowCycles: o }) };
    }));
  }), l = m.findIndex((p) => !p.why);
  return /* @__PURE__ */ b("div", { className: "sd-fpick", role: "dialog", "aria-label": `Connect ${t.title} to…`, onKeyDown: (p) => {
    p.key === "Escape" && (p.stopPropagation(), c());
  }, children: [
    /* @__PURE__ */ b("p", { className: "sd-fpick__head", children: [
      "Connect ",
      /* @__PURE__ */ h("b", { children: t.title }),
      " to…"
    ] }),
    /* @__PURE__ */ h("ul", { className: "sd-fpick__list", children: m.map((p, v) => /* @__PURE__ */ b("li", { children: [
      /* @__PURE__ */ b("button", { ref: v === l ? y : void 0, type: "button", className: "sd-fpick__opt", disabled: !!p.why, onClick: () => n(p.t, p.f), children: [
        /* @__PURE__ */ h("span", { children: p.label }),
        p.why && /* @__PURE__ */ h("span", { className: "sd-fpick__why", children: X.notAllowed(p.why) })
      ] }),
      (() => {
        const L = p.why && f ? Pe(p.f, p.t, p.why, d, i, a, { rules: s, allowCycles: o }) : null;
        return L && /* @__PURE__ */ b("button", { type: "button", className: "sd-fpick__fix", onClick: () => f(L.applied, L.fix, p.f, p.t), children: [
          /* @__PURE__ */ h(T, { name: "plus", size: 16 }),
          L.fix.label,
          /* @__PURE__ */ b("span", { className: "sd-vh", children: [
            ": ",
            X.stepBetween(L.applied.node.title, t.title, p.n.title)
          ] })
        ] });
      })()
    ] }, `${p.n.id}-${p.t.port ?? ""}-${p.f.port ?? ""}`)) }),
    /* @__PURE__ */ h("button", { type: "button", className: "sd-fpick__close", onClick: c, children: X.keepLinks })
  ] });
}
const q = [0.5, 0.6, 0.8, 1, 1.25, 1.5, 2], lt = 80;
function be(t, i) {
  const [a, s] = j(t);
  return ct(() => {
    i || s(t);
  }, [t, i]), i ? [t, i] : [a, s];
}
function qn(t) {
  var ue, fe;
  const { label: i, rules: a, fixes: s = [], allowCycles: o = !0, nodeStyle: n = "card", edgeShape: c = "bezier", height: d = 480, minimap: f = !0, example: y, empty: _, toolbar: m, className: l, faded: g, snap: p, mapCorner: v = "bottom-right", mapByStatus: M = !0, loading: L } = t, [k, N] = be(t.nodes, t.onNodesChange), [S, D] = be(t.edges, t.onEdgesChange), [yt, St] = j(null), H = t.selected !== void 0 ? t.selected : yt, tt = (e) => {
    var r;
    St(e), (r = t.onSelect) == null || r.call(t, e);
  }, [Ae, gt] = Je(900), U = gt < _e.tablet, _t = !t.readOnly && !U && !L, [$t, Te] = j(!0), [dt, kt] = j(t.initialView ?? "canvas"), [P, ut] = j({ k: 1, tx: 24, ty: 24 }), [De, K] = j(""), [Ct, ft] = j(!1), [Z, Pt] = j(null), [xt, Ot] = j(null), [Bt, ee] = j(!1), [Lt, Ft] = j(null), ne = ot(null);
  ct(() => {
    var e;
    Z && ((e = ne.current) == null || e.focus());
  }, [Z]);
  const [V, Rt] = j(null), It = Qe(void 0, "flow"), bt = ot(null), ht = ot(null), et = ot(/* @__PURE__ */ new Map()), it = ot(null), At = ot(null), nt = d, Q = gt, B = (e, r) => [e * P.k + P.tx, r * P.k + P.ty], F = ge(() => {
    if (!k.length) return { x0: 0, y0: 0, x1: 1, y1: 1 };
    const e = k.flatMap((u) => [u.x, u.x + I(u, n).w]), r = k.flatMap((u) => [u.y, u.y + I(u, n).h]);
    return { x0: Math.min(...e), y0: Math.min(...r), x1: Math.max(...e), y1: Math.max(...r) };
  }, [k, n]), ze = ge(() => te(k, n), [k, n]), Wt = () => {
    var O;
    const r = ((O = bt.current) == null ? void 0 : O.clientWidth) || gt, u = F.x1 - F.x0, $ = F.y1 - F.y0, w = Math.min((r - 40 * 2) / Math.max(1, u), (nt - 40 * 2) / Math.max(1, $)), x = [...q].reverse().find((C) => C <= w) ?? q[0];
    ut({ k: x, tx: (r - u * x) / 2 - F.x0 * x, ty: (nt - $ * x) / 2 - F.y0 * x }), K(`Fit: every part in view at ${Math.round(x * 100)}%.`);
  }, se = (e, r = Q / 2, u = nt / 2) => {
    ut(($) => ({ k: e, tx: r - (r - $.tx) * e / $.k, ty: u - (u - $.ty) * e / $.k })), K(`Zoom ${Math.round(e * 100)}%.`);
  }, oe = () => {
    const e = q.find((r) => r > P.k + 0.01);
    e && se(e);
  }, ie = () => {
    const e = [...q].reverse().find((r) => r < P.k - 0.01);
    e && se(e);
  }, at = (e, r) => ut((u) => ({ ...u, tx: u.tx + e, ty: u.ty + r })), mt = (e) => {
    var w;
    const r = k.find((x) => x.id === e);
    if (!r) return;
    const u = I(r, n), $ = ((w = bt.current) == null ? void 0 : w.clientWidth) || Q;
    ut((x) => ({ ...x, tx: $ / 2 - (r.x + u.w / 2) * x.k, ty: nt / 2 - (r.y + u.h / 2) * x.k })), tt(e), kt("canvas");
  };
  ct(() => {
    U && !t.initialView && kt("list");
  }, [U, t.initialView]), ct(() => {
    t.focusOn && mt(t.focusOn);
  }, [t.focusOn]), ct(() => {
    t.fitKey !== void 0 && Q > 0 && Wt();
  }, [t.fitKey, Q]);
  const ae = (e, r) => {
    var O;
    const u = Mt(e, r, k, S, { rules: a, allowCycles: o }), $ = k.find((C) => C.id === e.node), w = k.find((C) => C.id === r.node);
    if (u) {
      const C = Pe(e, r, u, s, k, S, { rules: a, allowCycles: o });
      return K(X.notLinked(u)), Pt(C ? { why: u, ...C, a: $.title, b: (w == null ? void 0 : w.title) ?? "" } : null), !1;
    }
    Pt(null), Ot(null);
    const x = { id: `${e.node}-${r.node}-${S.length + 1}`, from: e.node, fromPort: e.port, to: r.node, toPort: r.port, status: "reading" };
    return D([...S, x]), (O = t.onConnect) == null || O.call(t, x), K(`Linked ${$.title} to ${w == null ? void 0 : w.title}.`), !0;
  }, re = (e, r, u) => {
    Ot({ text: X.addedBetween(e.node.title, r, u), nodes: k, edges: S }), N(e.nodes), D(e.edges), e.links.forEach(($) => {
      var w;
      return (w = t.onConnect) == null ? void 0 : w.call(t, $);
    }), Pt(null), ft(!1), tt(e.node.id), K(X.addedBetween(e.node.title, r, u));
  }, Ee = () => {
    xt && (N(xt.nodes), D(xt.edges), Ot(null), tt(null), K(X.undone));
  }, Be = (e) => {
    var $;
    const r = S.find((w) => w.id === e), u = S.filter((w) => w.id !== e);
    if (D(u), r) {
      const w = k.find((C) => C.id === r.to), x = u.filter((C) => C.to === r.to).length, O = `Removed the link from ${($ = k.find((C) => C.id === r.from)) == null ? void 0 : $.title} to ${w == null ? void 0 : w.title}. ${w == null ? void 0 : w.title} now takes ${x ? `${x} ${x === 1 ? "link" : "links"}` : "nothing"}.`;
      Ot({ text: O, nodes: k, edges: S }), K(O);
    }
  }, Fe = (e) => {
    var u;
    const r = e.target === e.currentTarget;
    if (e.altKey && (e.key === "=" || e.key === "+")) oe();
    else if (e.altKey && (e.key === "-" || e.key === "–" || e.key === "_")) ie();
    else if (e.altKey && e.key === "0") Wt();
    else if (r && e.key === "ArrowLeft") at(lt, 0);
    else if (r && e.key === "ArrowRight") at(-lt, 0);
    else if (r && e.key === "ArrowUp") at(0, lt);
    else if (r && e.key === "ArrowDown") at(0, -lt);
    else if (e.key === "Escape" && (H || Ct))
      ft(!1), tt(null), (u = bt.current) == null || u.focus();
    else return;
    e.preventDefault(), e.stopPropagation();
  }, Re = (e) => {
    var r, u;
    return (u = (r = bt.current) == null ? void 0 : r.querySelector(`[data-node="${CSS.escape(e)}"]`)) == null ? void 0 : u.focus();
  }, We = (e) => (r) => {
    var x;
    if ((x = t.onNodeKey) != null && x.call(t, e, r)) {
      r.preventDefault(), r.stopPropagation();
      return;
    }
    if (!r.altKey && !r.ctrlKey && !r.metaKey && r.key.startsWith("Arrow")) {
      const O = I(e, n), C = [e.x + O.w / 2, e.y + O.h / 2], [z, Y] = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[r.key];
      let A = null, J = 1 / 0;
      for (const R of k) {
        if (R.id === e.id) continue;
        const he = I(R, n), me = R.x + he.w / 2 - C[0], pe = R.y + he.h / 2 - C[1], we = me * z + pe * Y;
        if (we <= 1) continue;
        const ye = we + 2 * Math.abs(me * Y - pe * z);
        ye < J && (J = ye, A = R);
      }
      r.preventDefault(), r.stopPropagation(), A ? (Re(A.id), K(`${A.title}.`)) : K(`No part further ${{ ArrowLeft: "left", ArrowRight: "right", ArrowUp: "up", ArrowDown: "down" }[r.key]}.`);
      return;
    }
    if (!r.altKey || !_t) return;
    const u = p ?? 16, w = { ArrowLeft: [-u, 0], ArrowRight: [u, 0], ArrowUp: [0, -u], ArrowDown: [0, u] }[r.key];
    w && (r.preventDefault(), r.stopPropagation(), N(k.map((O) => O.id === e.id ? { ...O, x: O.x + w[0], y: O.y + w[1] } : O)), K(`Moved ${e.title}.`));
  }, Ut = (e, r) => {
    const u = r.getBoundingClientRect();
    return [e.clientX - u.left, e.clientY - u.top];
  }, Ue = (e) => {
    var r, u;
    if (e.pointerType === "touch") {
      if (et.current.set(e.pointerId, [e.clientX, e.clientY]), et.current.size === 2) {
        const [$, w] = [...et.current.values()];
        it.current = { d: Math.hypot($[0] - w[0], $[1] - w[1]), k: P.k, mid: [($[0] + w[0]) / 2, ($[1] + w[1]) / 2], v: P };
      }
      return;
    }
    (u = (r = e.currentTarget).setPointerCapture) == null || u.call(r, e.pointerId), ht.current = { kind: "pan", x: e.clientX, y: e.clientY, moved: !1, start: P };
  }, Ke = (e) => {
    var w, x, O;
    if (V) {
      const C = e.currentTarget.closest("svg"), [z, Y] = Ut(e, C), A = (O = (x = (w = document.elementFromPoint) == null ? void 0 : w.call(document, e.clientX, e.clientY)) == null ? void 0 : x.closest) == null ? void 0 : O.call(x, '[data-handle="in"]'), J = A ? Mt(V.from, { node: A.getAttribute("data-node"), port: A.getAttribute("data-port") || void 0 }, k, S, { rules: a, allowCycles: o }) : null;
      Rt({ ...V, at: [z, Y], why: J });
      return;
    }
    if (e.pointerType === "touch" && et.current.has(e.pointerId)) {
      if (et.current.set(e.pointerId, [e.clientX, e.clientY]), it.current && et.current.size === 2) {
        const [C, z] = [...et.current.values()], Y = Math.hypot(C[0] - z[0], C[1] - z[1]), A = Math.max(q[0], Math.min(q[q.length - 1], it.current.k * Y / Math.max(1, it.current.d))), J = [(C[0] + z[0]) / 2, (C[1] + z[1]) / 2], R = it.current.v;
        ut({ k: A, tx: J[0] - (it.current.mid[0] - R.tx) * A / R.k, ty: J[1] - (it.current.mid[1] - R.ty) * A / R.k });
      }
      return;
    }
    const r = ht.current;
    if (!r) return;
    const u = e.clientX - r.x, $ = e.clientY - r.y;
    if (Math.abs(u) + Math.abs($) > 3 && (r.moved = !0), r.kind === "pan") {
      const C = r.start;
      ut({ ...C, tx: C.tx + u, ty: C.ty + $ });
    } else {
      const C = r.start, z = C.x + u / P.k, Y = C.y + $ / P.k;
      N(k.map((A) => A.id === r.id ? { ...A, x: p ? Math.round(z / p) * p : z, y: p ? Math.round(Y / p) * p : Y } : A));
    }
  }, le = (e) => {
    var u, $, w;
    if (V) {
      const x = (w = ($ = (u = document.elementFromPoint) == null ? void 0 : u.call(document, e.clientX, e.clientY)) == null ? void 0 : $.closest) == null ? void 0 : w.call($, '[data-handle="in"]');
      x && ae(V.from, { node: x.getAttribute("data-node"), port: x.getAttribute("data-port") || void 0 }), Rt(null);
      return;
    }
    et.current.delete(e.pointerId), et.current.size < 2 && (it.current = null);
    const r = ht.current;
    ht.current = null, r && r.kind === "pan" && !r.moved && tt(null);
  }, He = (e) => (r) => {
    if (r.pointerType !== "mouse" && r.pointerType !== "pen") {
      _t && t.partsDrawer && (At.current = setTimeout(() => {
        tt(e.id), Ft(e.id), K(`${e.title} actions opened.`);
      }, 500));
      return;
    }
    r.button !== 0 || !_t || (ht.current = { kind: "node", id: e.id, x: r.clientX, y: r.clientY, moved: !1, start: e });
  }, Ve = () => {
    At.current && (clearTimeout(At.current), At.current = null);
  }, Ye = (e, r) => (u) => {
    u.stopPropagation();
    const $ = u.currentTarget.closest("svg");
    Rt({ from: { node: e.id, port: r }, at: Ut(u, $), why: null });
  }, Tt = mn(P.k), ce = (e) => ({
    ins: new Set(S.filter((r) => r.to === e).map((r) => {
      var u, $, w;
      return r.toPort ?? ((w = ($ = (u = k.find((x) => x.id === e)) == null ? void 0 : u.inputs) == null ? void 0 : $[0]) == null ? void 0 : w.id) ?? "";
    })),
    outs: new Set(S.filter((r) => r.from === e).map((r) => {
      var u, $, w;
      return r.fromPort ?? ((w = ($ = (u = k.find((x) => x.id === e)) == null ? void 0 : u.outputs) == null ? void 0 : $[0]) == null ? void 0 : w.id) ?? "";
    }))
  }), st = k.find((e) => e.id === H) ?? null, Kt = S.filter((e) => !e.back && sn(S, e)), de = Kt.length ? `A loop: ${Kt.map((e) => {
    var r, u;
    return `${(r = k.find(($) => $.id === e.from)) == null ? void 0 : r.title} → ${(u = k.find(($) => $.id === e.to)) == null ? void 0 : u.title}`;
  }).join("; ")} leads back on itself. Break it, or mark it as a path that goes back, before running.` : "", Ht = k.filter((e) => {
    const r = I(e, n), [u, $] = B(e.x, e.y);
    return u + r.w * P.k > 0 && u < Q && $ + r.h * P.k > 0 && $ < nt;
  }), Vt = k.filter((e) => !Ht.includes(e)), je = (e, r) => {
    const u = Oe(e, k, S), $ = Et(e);
    return `${r + 1}. ${$ ? `${$}: ` : ""}${e.title}${e.status && e.type !== "note" ? `, ${e.example ? "example" : Qt[e.status]}` : ""}${e.state ? `, ${W.states[e.state].toLowerCase()}` : ""}${e.role ? `, done by ${e.role}` : ""}. Takes ${u.takes.length || "nothing"}${u.takes.length ? `: ${u.takes.join(", ")}` : ""}. Feeds ${u.feeds.length || "nothing"}${u.feeds.length ? `: ${u.feeds.join(", ")}` : ""}.`;
  }, Xe = `${i}. ${k.length} parts. Drag or use the arrow keys to pan. Alt and equals zooms in, Alt and minus zooms out, Alt and 0 fits. Tab moves to each part; Alt and an arrow moves a part.`, Ze = /* @__PURE__ */ b(
    "div",
    {
      ref: bt,
      className: "sd-flow__surface",
      tabIndex: 0,
      role: "group",
      "aria-roledescription": "canvas",
      "aria-label": Xe,
      "aria-describedby": `${It}-status`,
      onKeyDown: Fe,
      children: [
        /* @__PURE__ */ b("svg", { className: "sd-flow__svg", width: Q, height: nt, onPointerMove: Ke, onPointerUp: le, onPointerCancel: le, children: [
          /* @__PURE__ */ h("defs", { children: /* @__PURE__ */ h("pattern", { id: `${It}-grid`, patternUnits: "userSpaceOnUse", width: 24 * P.k, height: 24 * P.k, x: P.tx, y: P.ty, children: /* @__PURE__ */ h("circle", { className: "sd-flow__dot", cx: 1.5, cy: 1.5, r: 1.2 }) }) }),
          /* @__PURE__ */ h("rect", { className: "sd-flow__bg", x: "0", y: "0", width: Q, height: nt, fill: `url(#${It}-grid)`, onPointerDown: Ue }),
          t.underlay && /* @__PURE__ */ h("g", { className: "sd-flow__underlay", "aria-hidden": "true", children: t.underlay(B, P.k) }),
          ze.map((e) => {
            var x;
            const [r, u] = B(e.x, e.y), $ = ((x = t.groups) == null ? void 0 : x[e.id]) ?? e.id, w = k.filter((O) => O.groupId === e.id).length;
            return /* @__PURE__ */ b("g", { className: "sd-flow__frame", "data-group": e.id, children: [
              /* @__PURE__ */ h("rect", { className: "sd-flow__framebox", x: r, y: u, width: e.w * P.k, height: e.h * P.k, rx: "8" }),
              /* @__PURE__ */ h("foreignObject", { x: r + 8, y: u + 4, width: Math.max(160, e.w * P.k - 16), height: 44, className: "sd-flow__fo", children: /* @__PURE__ */ b("div", { className: "sd-flow__framehead", children: [
                /* @__PURE__ */ b("span", { className: "sd-flow__framename", children: [
                  $,
                  " · ",
                  w,
                  " ",
                  w === 1 ? "step" : "steps"
                ] }),
                t.onToggleGroup && /* @__PURE__ */ b("button", { type: "button", className: "sd-flow__fold", "aria-expanded": "true", onClick: () => t.onToggleGroup(e.id), children: [
                  "Fold",
                  /* @__PURE__ */ b("span", { className: "sd-vh", children: [
                    " ",
                    $
                  ] })
                ] })
              ] }) })
            ] }, `f${e.id}`);
          }),
          (t.ghosts ?? []).map((e) => {
            const r = k.find((x) => x.id === e.id);
            if (!r || r.x === e.x && r.y === e.y) return null;
            const u = I(r, n), [$, w] = B(e.x, e.y);
            return /* @__PURE__ */ h("rect", { className: "sd-flow__ghost", x: $, y: w, width: u.w * P.k, height: u.h * P.k, rx: "6", "aria-hidden": "true" }, `g${e.id}`);
          }),
          S.map((e) => {
            var C, z, Y, A, J;
            const r = k.find((R) => R.id === e.from), u = k.find((R) => R.id === e.to);
            if (!r || !u) return null;
            const $ = wt(r, n, "out", e.fromPort ?? ((z = (C = G(r).outs) == null ? void 0 : C[0]) == null ? void 0 : z.id)), w = wt(u, n, "in", e.toPort ?? ((A = (Y = u.inputs) == null ? void 0 : Y[0]) == null ? void 0 : A.id)), x = Kt.includes(e), O = !!g && (g.has(e.from) || g.has(e.to));
            return /* @__PURE__ */ h(Gt, { id: e.id, from: B(...$), to: B(...w), shape: e.shape ?? c, status: e.status, label: x ? "loop" : Tt === "full" && !O ? e.label : void 0, back: e.back, invalid: x, arrow: e.arrow, broken: e.broken, flowing: e.flowing, className: E(O && "is-faded", (J = t.edgeClass) == null ? void 0 : J.call(t, e)), hot: !!H && (e.from === H || e.to === H) }, e.id);
          }),
          k.map((e, r) => {
            var x;
            const u = I(e, n), [$, w] = B(e.x, e.y);
            return /* @__PURE__ */ h("foreignObject", { x: $, y: w, width: u.w * P.k, height: u.h * P.k, className: "sd-flow__fo", children: /* @__PURE__ */ h(gn, { node: e, index: r + 1, variant: n, detail: L ? "short" : Tt, selected: H === e.id, label: je(e, r), used: ce(e.id), className: E((g == null ? void 0 : g.has(e.id)) && "is-faded", L && "is-pending", (x = t.nodeClass) == null ? void 0 : x.call(t, e)), onSelect: () => {
              var O;
              if (!((O = ht.current) != null && O.moved)) {
                if (U) {
                  tt(e.id), kt("list"), K(`${e.title}, open in the outline.`);
                  return;
                }
                tt(H === e.id ? null : e.id);
              }
            }, onKeyDown: We(e), onPointerDown: He(e), onPointerUp: Ve }) }, e.id);
          }),
          k.map((e) => {
            const r = ce(e.id), u = en(e, n), $ = (w) => e.type === "group" ? "through" : w == null ? void 0 : w.carries;
            return /* @__PURE__ */ b("g", { children: [
              u.ins.map((w) => {
                const x = w == null ? void 0 : w.id, [O, C] = B(...wt(e, n, "in", x));
                return /* @__PURE__ */ h(ke, { x: O, y: C, side: "in", carries: $(w), node: e.id, port: x, used: r.ins.has(x ?? "") || !x && r.ins.size > 0, active: !!V }, `i${x}`);
              }),
              u.outs.map((w) => {
                const x = w == null ? void 0 : w.id, [O, C] = B(...wt(e, n, "out", x));
                return /* @__PURE__ */ h(ke, { x: O, y: C, side: "out", carries: $(w), node: e.id, port: x, used: r.outs.has(x ?? "") || !x && r.outs.size > 0, onPointerDown: t.connectable === !1 || !_t ? void 0 : Ye(e, x) }, `o${x}`);
              })
            ] }, `h${e.id}`);
          }),
          t.landing && (() => {
            var x, O;
            const e = t.landing, r = Dt[n === "port" ? "card" : n], [u, $] = B(e.x, e.y), w = e.from ? k.find((C) => C.id === e.from) : void 0;
            return /* @__PURE__ */ b("g", { className: "sd-flow__landing", "aria-hidden": "true", children: [
              w && /* @__PURE__ */ h(Gt, { from: B(...wt(w, n, "out", (O = (x = G(w).outs) == null ? void 0 : x[0]) == null ? void 0 : O.id)), to: [u, $ + r.h * P.k / 2], shape: c, draft: !0 }),
              /* @__PURE__ */ h("rect", { className: "sd-flow__landbox", x: u, y: $, width: r.w * P.k, height: r.h * P.k, rx: "8" }),
              /* @__PURE__ */ b("text", { className: "sd-flow__landtext", x: u + 12, y: $ + 26, children: [
                e.label,
                " lands here"
              ] })
            ] });
          })(),
          t.overlay && /* @__PURE__ */ h("g", { className: "sd-flow__overlay", children: t.overlay(B, P.k) }),
          V && (() => {
            const e = k.find((r) => r.id === V.from.node);
            return /* @__PURE__ */ h(Gt, { from: B(...wt(e, n, "out", V.from.port)), to: V.at, shape: c, draft: !0, invalid: !!V.why, label: V.why ?? void 0 });
          })()
        ] }),
        Vt.length > 0 && /* @__PURE__ */ h("ul", { className: "sd-flow__offlist", "aria-label": "Parts off screen", children: Vt.map((e) => {
          const r = I(e, n), [u, $] = B(e.x + r.w / 2, e.y + r.h / 2), w = u < 0 ? "left" : u > Q ? "right" : $ < 0 ? "top" : "bottom";
          return /* @__PURE__ */ h("li", { children: /* @__PURE__ */ b("button", { type: "button", className: E("sd-flow__off", `is-${w}`), onClick: () => mt(e.id), children: [
            /* @__PURE__ */ h(T, { name: w === "left" ? "chevronLeft" : w === "right" ? "chevronRight" : w === "top" ? "chevronUp" : "chevronDown", size: 16 }),
            Jt(e)
          ] }) }, e.id);
        }) })
      ]
    }
  ), Yt = 168, jt = 108, rt = Math.min(Yt / Math.max(1, F.x1 - F.x0 + 80), jt / Math.max(1, F.y1 - F.y0 + 80)), Xt = (e) => (e - F.x0 + 40) * rt, Zt = (e) => (e - F.y0 + 40) * rt, Nt = Vt.filter((e) => e.state === "held" || e.state === "error"), Ge = f && !U && k.length > 0 && /* @__PURE__ */ b("div", { className: E("sd-flow__map", `is-${v}`), children: [
    /* @__PURE__ */ b("div", { className: "sd-flow__maphead", children: [
      /* @__PURE__ */ b("p", { className: "sd-flow__maplabel", children: [
        "Map · ",
        Ht.length,
        " of ",
        k.length,
        " in view"
      ] }),
      /* @__PURE__ */ h("button", { type: "button", className: "sd-flow__mapfold", "aria-expanded": $t, onClick: () => Te(!$t), children: $t ? "Hide the map" : "Show the map" })
    ] }),
    $t && /* @__PURE__ */ b("svg", { width: Yt, height: jt, "aria-hidden": "true", onClick: (e) => {
      const [r, u] = Ut(e, e.currentTarget), $ = r / rt + F.x0 - 40, w = u / rt + F.y0 - 40;
      ut((x) => ({ ...x, tx: Q / 2 - $ * x.k, ty: nt / 2 - w * x.k }));
    }, children: [
      /* @__PURE__ */ h("rect", { className: "sd-flow__mapbg", x: "0", y: "0", width: Yt, height: jt }),
      k.map((e) => {
        const r = I(e, n), u = e.state === "held" || e.state === "error";
        if (M && u) {
          const $ = Xt(e.x + r.w / 2), w = Zt(e.y + r.h / 2);
          return /* @__PURE__ */ h("path", { className: "sd-flow__mapheld", d: `M${$} ${w - 7}L${$ + 7} ${w}L${$} ${w + 7}L${$ - 7} ${w}Z` }, e.id);
        }
        return /* @__PURE__ */ h("rect", { className: E("sd-flow__mapnode", M && e.status && `is-${e.status}`, e.id === H && "is-selected"), x: Xt(e.x), y: Zt(e.y), width: r.w * rt, height: r.h * rt }, e.id);
      }),
      /* @__PURE__ */ h("rect", { className: "sd-flow__mapview", x: Xt(-P.tx / P.k), y: Zt(-P.ty / P.k), width: Q / P.k * rt, height: nt / P.k * rt })
    ] }),
    $t && M && /* @__PURE__ */ h("p", { className: "sd-flow__maplabel", children: "Box = what you see. Solid sourced, dashed our reading, dotted example, diamond held." })
  ] });
  return /* @__PURE__ */ b("div", { ref: Ae, className: E("sd-flow", U && "is-phone", l), children: [
    /* @__PURE__ */ b("div", { className: "sd-flow__bar", children: [
      /* @__PURE__ */ h("div", { className: "sd-seg", role: "group", "aria-label": "View", children: /* @__PURE__ */ b("div", { className: "sd-seg__row", children: [
        /* @__PURE__ */ h("button", { type: "button", className: "sd-seg__btn", "aria-pressed": dt === "canvas", onClick: () => kt("canvas"), children: U ? "Map" : "Canvas" }),
        /* @__PURE__ */ h("button", { type: "button", className: "sd-seg__btn", "aria-pressed": dt === "list", onClick: () => kt("list"), children: U ? "Outline" : "Show as list" })
      ] }) }),
      st && dt === "canvas" && t.connectable !== !1 && _t && /* @__PURE__ */ b("button", { type: "button", className: "sd-flow__connect", "aria-expanded": Ct, onClick: () => ft(!Ct), children: [
        /* @__PURE__ */ h(T, { name: "arrowRight" }),
        " Connect ",
        Jt(st),
        " to…"
      ] }),
      m
    ] }),
    t.notice,
    t.partsDrawer && !U && gt >= _e.landscape && /* @__PURE__ */ b("div", { className: "sd-flow__parts", children: [
      /* @__PURE__ */ b("button", { type: "button", className: "sd-flow__partsbtn", "aria-expanded": Bt, onClick: () => ee(!Bt), children: [
        "Parts · ",
        k.length
      ] }),
      Bt && /* @__PURE__ */ b("div", { className: "sd-flow__drawer", role: "dialog", "aria-label": "Parts", children: [
        /* @__PURE__ */ b("div", { className: "sd-flow__drawerhead", children: [
          /* @__PURE__ */ h("b", { children: "Parts" }),
          /* @__PURE__ */ h("button", { type: "button", className: "sd-flow__drawerclose", onClick: () => ee(!1), children: "Close" })
        ] }),
        /* @__PURE__ */ h(xe, { nodes: k, edges: S, selected: H, onShow: mt, label: "Parts in this flow", showLabel: "Show on canvas" })
      ] })
    ] }),
    Lt && /* @__PURE__ */ b("div", { className: "sd-flow__nodemenu", role: "menu", "aria-label": `${((ue = k.find((e) => e.id === Lt)) == null ? void 0 : ue.title) ?? "Part"} actions`, children: [
      /* @__PURE__ */ h("b", { children: (fe = k.find((e) => e.id === Lt)) == null ? void 0 : fe.title }),
      /* @__PURE__ */ h("button", { type: "button", role: "menuitem", onClick: () => {
        mt(Lt), Ft(null);
      }, children: "Show on canvas" }),
      /* @__PURE__ */ h("button", { type: "button", role: "menuitem", onClick: () => Ft(null), children: "Close menu" })
    ] }),
    U && !t.readOnly && dt === "canvas" && k.length > 0 && /* @__PURE__ */ b("p", { className: "sd-flow__narrow", role: "status", children: [
      /* @__PURE__ */ b("span", { children: [
        /* @__PURE__ */ h("b", { children: vt.viewOnly(gt) }),
        " ",
        vt.viewOnlyWhy
      ] }),
      t.onMakeWider ? /* @__PURE__ */ h("button", { type: "button", className: "sd-flow__undobtn", onClick: t.onMakeWider, children: vt.makeWider }) : /* @__PURE__ */ b("span", { className: "sd-flow__narrowto", children: [
        vt.makeWider,
        " · ",
        vt.makeWiderHow
      ] })
    ] }),
    Ct && st && /* @__PURE__ */ h($n, { from: st, nodes: k, edges: S, rules: a, allowCycles: o, fixes: s, onFix: (e, r, u, $) => {
      var w, x;
      return re(e, ((w = k.find((O) => O.id === u.node)) == null ? void 0 : w.title) ?? "", ((x = k.find((O) => O.id === $.node)) == null ? void 0 : x.title) ?? "");
    }, onClose: () => ft(!1), onConnect: (e, r) => {
      ae(r, e) && ft(!1);
    } }),
    dt === "list" ? /* @__PURE__ */ h(
      xe,
      {
        nodes: k,
        edges: S,
        selected: H,
        onShow: mt,
        onRemoveEdge: t.readOnly ? void 0 : Be,
        label: `${i}, as a list`,
        showLabel: U ? "Show on map" : "Show on canvas",
        onConnectFrom: t.connectable === !1 || t.readOnly ? void 0 : (e) => {
          tt(e), ft(!0);
        },
        onMove: t.reorderable && !t.readOnly ? (e, r) => {
          const u = k.findIndex((x) => x.id === e), $ = u + r;
          if (u < 0 || $ < 0 || $ >= k.length) return;
          const w = [...k];
          [w[u], w[$]] = [w[$], w[u]], N(w), K(`${k[u].title} moved ${r < 0 ? "up" : "down"}, now ${$ + 1} of ${k.length}. Its links stay as they are.`);
        } : void 0
      }
    ) : k.length === 0 ? /* @__PURE__ */ h("div", { className: "sd-flow__empty", children: _ ?? /* @__PURE__ */ h("p", { className: "sd-flow__emptytext", children: "Nothing on this canvas yet. Start with a source; each part you add appears here and in the list." }) }) : /* @__PURE__ */ b("div", { className: E("sd-flow__stage", v.startsWith("top") && "is-map-top", v.endsWith("left") && "is-map-left"), "aria-busy": L || void 0, children: [
      Ze,
      /* @__PURE__ */ b("div", { className: "sd-flow__side", children: [
        /* @__PURE__ */ b("div", { className: "sd-flow__controls", role: "group", "aria-label": "Canvas controls", children: [
          /* @__PURE__ */ h(pt, { label: "Zoom in", icon: /* @__PURE__ */ h(T, { name: "plus" }), onClick: oe, disabled: P.k >= q[q.length - 1] }),
          /* @__PURE__ */ h(pt, { label: "Zoom out", icon: /* @__PURE__ */ h(T, { name: "minus" }), onClick: ie, disabled: P.k <= q[0] }),
          /* @__PURE__ */ h("button", { type: "button", className: "sd-flow__fit", onClick: Wt, children: "Fit" }),
          !U && /* @__PURE__ */ b(Ne, { children: [
            /* @__PURE__ */ h(pt, { label: "Pan left", icon: /* @__PURE__ */ h(T, { name: "chevronLeft" }), onClick: () => at(lt, 0) }),
            /* @__PURE__ */ h(pt, { label: "Pan up", icon: /* @__PURE__ */ h(T, { name: "chevronUp" }), onClick: () => at(0, lt) }),
            /* @__PURE__ */ h(pt, { label: "Pan down", icon: /* @__PURE__ */ h(T, { name: "chevronDown" }), onClick: () => at(0, -lt) }),
            /* @__PURE__ */ h(pt, { label: "Pan right", icon: /* @__PURE__ */ h(T, { name: "chevronRight" }), onClick: () => at(-lt, 0) })
          ] })
        ] }),
        Ge
      ] })
    ] }),
    Z && /* @__PURE__ */ b("div", { className: "sd-flow__proposal", role: "group", "aria-label": X.proposal, children: [
      /* @__PURE__ */ b("p", { className: "sd-flow__ptext", children: [
        /* @__PURE__ */ h(T, { name: "warning", size: 16 }),
        /* @__PURE__ */ b("span", { children: [
          /* @__PURE__ */ h("b", { children: X.notLinked(Z.why) }),
          " ",
          X.proposal,
          ": ",
          X.stepBetween(Z.applied.node.title, Z.a, Z.b)
        ] })
      ] }),
      /* @__PURE__ */ b("div", { className: "sd-flow__pbtns", children: [
        /* @__PURE__ */ b("button", { ref: ne, type: "button", className: "sd-flow__pfix", onClick: () => re(Z.applied, Z.a, Z.b), children: [
          /* @__PURE__ */ h(T, { name: "plus", size: 16 }),
          Z.fix.label
        ] }),
        /* @__PURE__ */ h("button", { type: "button", className: "sd-fpick__close", onClick: () => Pt(null), children: X.keepLinks })
      ] })
    ] }),
    xt && /* @__PURE__ */ b("p", { className: "sd-flow__undo", children: [
      /* @__PURE__ */ h(T, { name: "check", size: 16 }),
      /* @__PURE__ */ h("span", { children: xt.text }),
      /* @__PURE__ */ h("button", { type: "button", className: "sd-flow__undobtn", onClick: Ee, children: Me.undo })
    ] }),
    Nt.length > 0 && dt === "canvas" && /* @__PURE__ */ b("p", { className: "sd-flow__held", children: [
      /* @__PURE__ */ h(T, { name: "warning", size: 16 }),
      /* @__PURE__ */ b("span", { children: [
        Nt.length,
        " held ",
        Nt.length === 1 ? "part" : "parts",
        " out of view"
      ] }),
      /* @__PURE__ */ b("button", { type: "button", className: "sd-flow__undobtn", onClick: () => mt(Nt[0].id), children: [
        "Show ",
        Nt.length === 1 ? "it" : "them"
      ] })
    ] }),
    de && /* @__PURE__ */ b("p", { className: "sd-flow__warn", role: "alert", children: [
      /* @__PURE__ */ h(T, { name: "warning", size: 16 }),
      " ",
      de
    ] }),
    /* @__PURE__ */ b("p", { className: "sd-flow__status", id: `${It}-status`, children: [
      "Zoom ",
      Math.round(P.k * 100),
      "%",
      Tt === "short" ? " · short names, no tags" : Tt === "number" ? " · numbers only; the list holds the names" : "",
      " · In view: ",
      Ht.length,
      " of ",
      k.length,
      " parts",
      st ? ` · Selected: ${st.title}${st.status ? ` (${st.example ? "example" : Qt[st.status].toLowerCase()})` : ""}` : "",
      y ? " · example" : "",
      g && g.size ? ` · ${g.size} faded, still drawn` : "",
      L ? " · loading: the layout of your last visit, names kept" : "",
      U && dt === "canvas" ? " · map to see the shape; tap a part to edit it in the outline" : "",
      t.statusNote ? ` · ${t.statusNote}` : ""
    ] }),
    /* @__PURE__ */ h("p", { className: "sd-vh", role: "status", "aria-live": "polite", children: De })
  ] });
}
export {
  Oe as A,
  rn as B,
  $n as C,
  sn as D,
  Ln as E,
  qn as F,
  I as G,
  ln as H,
  _n as I,
  wt as J,
  G as K,
  Pe as L,
  Fn as M,
  Dt as N,
  Kn as O,
  Le as P,
  qt as Q,
  Qn as R,
  Jt as S,
  nn as T,
  Tn as U,
  dn as V,
  zn as W,
  $e as X,
  Yn as Y,
  Wn as Z,
  Mt as _,
  Gt as a,
  ke as b,
  xe as c,
  gn as d,
  In as e,
  En as f,
  on as g,
  jn as h,
  cn as i,
  Rn as j,
  zt as k,
  Un as l,
  mn as m,
  Xn as n,
  Zn as o,
  Bn as p,
  Se as q,
  Gn as r,
  te as s,
  Vn as t,
  en as u,
  Ie as v,
  Hn as w,
  Dn as x,
  An as y,
  Jn as z
};
//# sourceMappingURL=Flow-XqaKZFqt.js.map
