import { jsx as e, jsxs as a, Fragment as de } from "react/jsx-runtime";
import { useState as ie, useRef as Da, forwardRef as va } from "react";
import { c as V, u as Ce } from "./utils-DHSPp2Zo.js";
import { r as q, m as ea, f as ba, b as We, c as ue, d as ke, e as aa, t as De, w as wa, l as fe, g as Re, h as Fe, u as Oe, a as xa } from "./core-BxmGU17i.js";
import { u as $a, a as ya, b as Ha, c as Oa, S as Ia, d as Fa, e as Wa } from "./ConnectionGraph-CA11u_cI.js";
import { u as Le, T as ve, a as Se, P as Ie, C as Ea, H as Ka, d as Xe, m as Ke, A as Pe, b as xe, L as Je, S as $e, M as Ua, c as Ue, e as ja } from "./parts-DyFCF6pI.js";
import { w as za, l as we, c as ta, M as Ya, r as ra } from "./words-TLrjDgDv.js";
import { S as Me, b as Na } from "./Status-CWRjdk7G.js";
import { C as qa, S as Va } from "./Forms-CZrRuAZ7.js";
import { A as na, I as Ee } from "./IconButton-D1ZMSfvC.js";
import { I as Ne } from "./icons-CT_oB0DN.js";
import { B as da } from "./Button-CeTM4X5b.js";
import { S as Za } from "./charts3-DU0U8PEW.js";
import { L as he } from "./charts-words-GijOoTln.js";
const ce = 24, Ve = 40, ca = 10;
function ft(o) {
  const { title: c, subtitle: r, status: h, example: b, source: w, textEquivalent: y, showText: J, readout: T, className: L, bars: $, series: N, rows: E, max: v, ticks: d, allowShare: H, axisTitle: U } = o, m = !!(N && E);
  !m && !$ && q("BarChart", "give either bars, or series and rows.");
  const O = ea(o), A = m ? E : $, Q = A.length, { tid: W, rid: ae, plotRef: B, width: I, mode: s, pick: i } = Le(Q, T), [P, Y] = ie(!1);
  m ? (ba("BarChart", N), We("BarChart", O.unit, E)) : We("BarChart", O.unit, $);
  const R = m ? E.map((k) => N.reduce((X, re) => {
    const le = k.values[re.key] ?? 0;
    return ue("BarChart", le, `${k.label}, ${re.label}`), le < 0 && q("BarChart", `bars start at zero; ${k.label} has ${le} for ${re.label}. Draw falls on a waterfall instead.`), X + le;
  }, 0)) : $.map((k) => k.value === null ? 0 : (ue("BarChart", k.value, k.label), k.value < 0 && q("BarChart", `bars start at zero; "${k.label}" is ${k.value}.`), k.value)), j = m && H && P, x = Math.max(0, ...R), l = j ? [0, 25, 50, 75, 100] : d ?? ke(0, v, O.unit === "%" ? Math.max(x, 100) : Math.max(x, 5), I < 440 ? 3 : 5), f = j ? 100 : v ?? l[l.length - 1], M = o.numberFormat ?? "international", Z = !j && O.unit !== "%" && !o.format ? za(l, M) : null, C = Z && Z.word ? Z : null, F = (k) => C ? C.label(k) : O.num(k), z = C ? C.title(U ?? `${O.unit[0].toUpperCase()}${O.unit.slice(1)}`) : U;
  j || R.forEach((k, X) => aa("BarChart", k, 0, f, `"${A[X].label}"`));
  const ee = Math.round(I * 0.4), ne = Math.max(0, ...A.map((k) => De(k.label, 15) * 1.08)), se = A.map((k) => De(k.label, 15) * 1.08 <= ee ? [k.label] : wa(k.label, ee / 1.08, 15)), g = I < 440 || se.some((k) => k === null), D = !g && se.some((k) => k.length > 1), G = D ? Math.max(...se.map((k) => Math.max(...k.map((X) => De(X, 15) * 1.08)))) : ne, n = g ? 0 : Math.min(ee, Math.ceil(G) + 4), t = m ? 56 : 92, p = n + (g ? 0 : 12), u = Math.max(p + 80, I - t), S = fe([0, f], [p, u]), _ = g ? Ve + 20 : D ? Ve + 8 : Ve, K = 4, oe = K + Q * _ + 4, be = oe + (z ? 44 : 28), Ae = (k) => j ? `${k}%` : F(k), je = (k) => {
    const X = E[k], re = R[k];
    let le = 0;
    return N.map((pe, te) => {
      const _e = X.values[pe.key] ?? 0, Te = j ? re ? le / re * 100 : 0 : le, qe = j ? re ? _e / re * 100 : 0 : _e;
      return le += _e, { s: pe, si: te, v: _e, x: S(Te), w: S(Te + qe) - S(Te) };
    });
  }, ze = (k) => {
    if (m) {
      const re = E[k], le = R[k];
      return {
        value: j ? `${O.words(le)} in all` : O.words(le),
        label: `${re.label}: ${N.map((pe) => `${pe.label} ${j ? `${Fe(re.values[pe.key] ?? 0, le)}%` : O.num(re.values[pe.key] ?? 0)}`).join(", ")}`,
        status: h ?? (b ? "illustrative" : void 0)
      };
    }
    const X = $[k];
    return {
      value: X.value === null ? ta.notRecorded : O.words(X.value),
      label: X.label,
      status: X.example || b ? "illustrative" : X.status ?? h
    };
  }, me = $a({ id: W, title: c, periods: A.map((k) => k.label), words: (k) => ze(k).value }), { active: ge, following: sa, onKeyDown: Aa } = ya(me, i, Q), la = m && me.series !== null ? N.findIndex((k) => k.label === me.series) : -1, [Ye, Ra] = ie(null), La = ge === null ? 0 : K + ge * _ + (g ? 20 : 0) + (_ - (g ? 20 : 0)) / 2, Pa = ge === null ? 0 : S(m && j ? 100 : R[ge]), Ta = m ? `${c}. ${E.map((k, X) => `${k.label}: ${O.words(R[X])}`).join("; ")}.` : `${c}. ${$.map((k) => `${k.label}: ${k.value === null ? we.notRecorded : O.words(k.value)}`).join("; ")}.`, oa = m ? N.map((k, X) => k.status ? { label: k.label, status: k.status, kind: "fill" } : { label: k.label, slot: Re(X, k.other), kind: "fill" }) : [], ia = m && E.length ? je(0).filter((k) => k.v > 0) : [], Ba = y ?? (m ? /* @__PURE__ */ e(
    ve,
    {
      caption: j ? "Share of each area" : `Counts, in ${O.unit}`,
      columns: ["Row", ...N.map((k) => k.label), "Total"],
      rows: E.map((k, X) => [k.label, ...N.map((re) => j ? `${Fe(k.values[re.key] ?? 0, R[X])}%` : O.num(k.values[re.key] ?? 0)), O.num(R[X])])
    }
  ) : /* @__PURE__ */ a("ul", { children: [
    $.map((k, X) => /* @__PURE__ */ a("li", { children: [
      k.label,
      ": ",
      k.value === null ? we.notRecorded : O.words(k.value),
      k.example ? " (example)" : ""
    ] }, X)),
    /* @__PURE__ */ a("li", { children: [
      "Scale: 0 to ",
      O.words(f)
    ] })
  ] }));
  return /* @__PURE__ */ e(
    Se,
    {
      tid: W,
      title: c,
      subtitle: r,
      status: h,
      example: b,
      source: w,
      showText: J,
      text: Ba,
      className: V("sd-barchart", L),
      controls: m && H ? /* @__PURE__ */ e($e, { label: "Show as", value: P ? "share" : "count", onChange: (k) => {
        Y(k === "share"), i.clear();
      }, options: [{ value: "count", label: "Counts" }, { value: "share", label: "Share of each area" }] }) : void 0,
      after: /* @__PURE__ */ a(de, { children: [
        m && (me.linked ? /* @__PURE__ */ e(Je, { label: "Key, left to right", items: oa, picked: Ye, dimOthers: !1, onPick: (k) => {
          Ra(k), me.setSeries(k === null ? null : N[k].label);
        }, onPoint: (k) => me.setSeries(k !== null ? N[k].label : Ye !== null ? N[Ye].label : null) }) : /* @__PURE__ */ e(Je, { label: "Key, left to right", items: oa })),
        m && ia.length > 0 && /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "First row, left to right: ",
          ia.map((k) => `${k.s.label} ${j ? `${Fe(k.v, R[0])}%` : O.num(k.v)}`).join(" · "),
          "."
        ] }),
        /* @__PURE__ */ e(xe, { mode: "panel", id: ae, hidden: s === "tooltip" || me.spoken, live: !me.spoken, data: ge === null || sa ? null : ze(ge), pinned: i.pinned, onClose: i.clear, hint: "Pick a bar to read it here." })
      ] }),
      children: /* @__PURE__ */ e(Ie, { plotRef: B, label: c, onKeyDown: Aa, describedBy: ae, children: /* @__PURE__ */ a("svg", { width: I, height: be, role: "img", "aria-label": Ta, children: [
        /* @__PURE__ */ e(Ea, { id: W }),
        A.map((k, X) => {
          const re = K + X * _, le = re + (g ? 20 : 0) + (_ - (g ? 20 : 0) - ce) / 2, pe = ge === X;
          return /* @__PURE__ */ a("g", { className: V("sd-barrow", pe && "is-active", me.linked && ge !== null && !pe && "is-linkdim"), ...Ke(i, X), children: [
            /* @__PURE__ */ e("rect", { className: V("sd-rowhit", pe && "is-active"), x: 0, y: re, width: I, height: _, rx: "4" }),
            me.linked && pe && /* @__PURE__ */ e("rect", { className: "sd-cscrub sd-cscrub__halobar", x: p - 4, y: le - 4, width: Math.max(0, S(j ? 100 : R[X]) - p) + 6, height: ce + 8 }),
            g || se[X].length === 1 ? /* @__PURE__ */ e("text", { className: "sd-name", x: g ? 0 : n, y: g ? re + 15 : le + ce / 2 + 5, textAnchor: g ? "start" : "end", children: k.label }) : /* @__PURE__ */ e("text", { className: "sd-name", x: n, y: le + ce / 2 - 4, textAnchor: "end", children: se[X].map((te, _e) => /* @__PURE__ */ e("tspan", { x: n, dy: _e ? 18 : 0, children: te }, _e)) }),
            m ? /* @__PURE__ */ a(de, { children: [
              je(X).map((te) => te.w <= 0 ? null : te.s.other ? /* @__PURE__ */ e(Ka, { id: W, x: te.x, y: le, width: Math.max(0, te.w - 2), height: ce }, te.s.key) : /* @__PURE__ */ e(
                "rect",
                {
                  className: V(te.s.status ? `sd-st-${te.s.status}` : V("sd-sfill--cat", Xe(Re(te.si))), la >= 0 && la !== te.si && "sd-linkdim"),
                  x: te.x,
                  y: le,
                  width: Math.max(0, te.w - 2),
                  height: ce,
                  "data-value": te.v
                },
                te.s.key
              )),
              je(X).map((te) => {
                const _e = j ? `${Fe(te.v, R[X])}%` : O.num(te.v);
                if (te.v <= 0 || te.w - 2 < De(_e, 13) + 8) return null;
                const Te = te.s.status === "public" || !te.s.status && !te.s.other && [1, 2, 5].includes(te.si + 1), qe = !te.s.status && !te.s.other && Xe(Re(te.si)) === "sd-c4";
                return /* @__PURE__ */ e("text", { className: V(Te ? "sd-on-public" : "sd-on-mark", qe && "sd-on-c4"), x: te.x + (te.w - 2) / 2, y: le + ce / 2 + 4.5, textAnchor: "middle", children: _e }, `t${te.s.key}`);
              }),
              /* @__PURE__ */ e("text", { className: "sd-value", x: S(j ? 100 : R[X]) + 8, y: le + ce / 2 + 5, children: j ? `of ${O.num(R[X])}` : F(R[X]) })
            ] }) : $[X].value === null ? /* @__PURE__ */ a(de, { children: [
              /* @__PURE__ */ e("rect", { className: "sd-bar--none", x: p + 0.75, y: le + 0.75, width: u - p - 1.5, height: ce - 1.5, rx: "3" }),
              /* @__PURE__ */ e("text", { className: "sd-strong", x: p + 10, y: le + ce / 2 + 4.5, children: we.notRecorded })
            ] }) : /* @__PURE__ */ a(de, { children: [
              /* @__PURE__ */ e(
                "rect",
                {
                  className: V("sd-bar", "sd-anim", ($[X].example || b) && "sd-bar--example", $[X].status && `sd-st-${$[X].status}`),
                  x: p,
                  y: le,
                  width: Math.max(0, S($[X].value) - p),
                  height: ce,
                  "data-value": $[X].value
                }
              ),
              $[X].value > 0 && S($[X].value) - p < 1 && /* @__PURE__ */ e("line", { className: "sd-bar__stub", x1: p, x2: p + ca, y1: le + ce / 2, y2: le + ce / 2, "data-stub": "true" }),
              /* @__PURE__ */ e("text", { className: "sd-value", x: Math.max(S($[X].value), $[X].value > 0 && S($[X].value) - p < 1 ? p + ca : 0) + 8, y: le + ce / 2 + 5, children: F($[X].value) })
            ] })
          ] }, X);
        }),
        /* @__PURE__ */ e(Pe, { chart: "BarChart", orient: "bottom", kind: "bar", scale: S, ticks: l, format: Ae, at: oe, title: j ? "Share of the area's findings" : z }),
        s === "tooltip" && ge !== null && !me.spoken && !sa && /* @__PURE__ */ e(xe, { mode: "tooltip", data: ze(ge), at: { x: Pa, y: La - ce / 2 }, bounds: { width: I, height: be } })
      ] }) })
    }
  );
}
function vt(o) {
  const { title: c, subtitle: r, status: h, example: b, source: w, textEquivalent: y, showText: J, readout: T, className: L, rows: $, series: N, variant: E = "dot", min: v = 0, max: d, ticks: H, skipZero: U, locator: m = !0, locatorTop: O } = o, A = ea(o);
  ba("DotPlot", N), We("DotPlot", A.unit, $), E === "lollipop" && v !== 0 && q("DotPlot", `a lollipop's stem is read as an amount, so its scale starts at zero (got ${v}). Use plain dots for a zoomed scale.`);
  const Q = $.flatMap((t, p) => N.map((u, S) => ({ r: t, ri: p, s: u, si: S, v: t.values[u.key] ?? null }))), { tid: W, rid: ae, plotRef: B, width: I, mode: s, pick: i } = Le(Q.length, T);
  Q.forEach((t) => {
    t.v !== null && ue("DotPlot", t.v, `${t.r.label}, ${t.s.label}`);
  });
  const P = Q.map((t) => t.v).filter((t) => t !== null), Y = H ?? ke(v, d, A.unit === "%" ? 100 : Math.max(v + 1, ...P), I < 440 ? 3 : 5), R = d ?? Y[Y.length - 1];
  Q.forEach((t) => {
    t.v !== null && aa("DotPlot", t.v, v, R, `${t.r.label}, ${t.s.label}`);
  });
  const j = I < 440, x = j ? 0 : Math.min(200, Math.round(I * 0.3)), l = x + (j ? 8 : 18), f = I - 16, M = fe([v, R], [l, f]), Z = (t) => N.map((p) => `${p.label} ${t.values[p.key] === null || t.values[p.key] === void 0 ? we.notRecorded : A.num(t.values[p.key])}`).join(", "), C = j && $.some((t) => De(`${t.label}  ${Z(t)}`, 15) * 1.12 > I), F = C ? 18 : 0, z = j ? 56 + F : 40, ee = $.length * z + 6, ne = v > 0, se = O ?? (A.unit === "%" ? 100 : R), g = ee + (U ? 48 : 30) + (ne && m ? 40 : 0), D = (t) => N.length === 2 && t === 1 ? "ring" : ja(Re(t)), G = i.active === null ? null : Q[i.active] ?? null, n = (t) => ({
    value: t.v === null ? ta.notRecorded : A.words(t.v),
    label: `${t.r.label}, ${t.s.label}`,
    status: b ? "illustrative" : h
  });
  return /* @__PURE__ */ e(
    Se,
    {
      tid: W,
      title: c,
      subtitle: r,
      status: h,
      example: b,
      source: w,
      showText: J,
      className: V("sd-dotplot", `sd-dotplot--${E}`, L),
      controls: /* @__PURE__ */ e(Ue, { what: "dot", onPrev: i.prev, onNext: i.next, onClear: i.clear, canClear: i.active !== null }),
      text: y ?? /* @__PURE__ */ e(ve, { columns: ["Row", ...N.map((t) => t.label)], rows: $.map((t) => [t.label, ...N.map((p) => t.values[p.key] == null ? we.notRecorded : A.num(t.values[p.key]))]), caption: `Scale ${A.num(v)} to ${A.num(R)}` }),
      after: /* @__PURE__ */ a(de, { children: [
        N.length > 1 && /* @__PURE__ */ e(Je, { items: N.map((t, p) => ({ label: t.label, slot: Re(p), kind: "dot" })) }),
        /* @__PURE__ */ e(xe, { mode: "panel", id: ae, hidden: s === "tooltip", data: G ? n(G) : null, pinned: i.pinned, onClose: i.clear, hint: "Pick a dot, or press Previous and Next." })
      ] }),
      children: /* @__PURE__ */ e(Ie, { plotRef: B, label: c, onKeyDown: i.onKeyDown, describedBy: ae, children: /* @__PURE__ */ a("svg", { width: I, height: g, role: "img", "aria-label": `${c}. ${$.map((t) => `${t.label}: ${Z(t)}`).join("; ")}.${U ? ` ${U}.` : ""}`, children: [
        $.map((t, p) => {
          const u = p * z, S = u + (j ? 38 + F : z / 2);
          return /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ e("line", { className: "sd-row-rule", x1: l, x2: f, y1: S, y2: S }),
            j ? /* @__PURE__ */ a("text", { className: "sd-name", x: 0, y: u + 16, children: [
              t.label,
              C ? /* @__PURE__ */ e("tspan", { className: "sd-strong", x: 0, dy: 18, children: Z(t) }) : /* @__PURE__ */ e("tspan", { className: "sd-strong", dx: "8", children: Z(t) })
            ] }) : /* @__PURE__ */ e("text", { className: "sd-name", x, y: S + 5, textAnchor: "end", children: t.label })
          ] }, t.label);
        }),
        Q.map((t, p) => {
          const u = t.ri * z + (j ? 38 + F : z / 2), S = i.active === p;
          return t.v === null ? /* @__PURE__ */ e("circle", { className: "sd-dot--none", cx: l + 8 + t.si * 18, cy: u, r: "6" }, p) : /* @__PURE__ */ a("g", { className: V("sd-dotmark", Xe(Re(t.si)), S && "is-active"), ...Ke(i, p), children: [
            E === "lollipop" && /* @__PURE__ */ e("line", { className: "sd-stem", x1: M(0), x2: M(t.v), y1: u, y2: u }),
            /* @__PURE__ */ e("circle", { className: "sd-hit", cx: M(t.v), cy: u, r: "16" }),
            /* @__PURE__ */ e(Ua, { shape: D(t.si), x: M(t.v), y: u, r: S ? 7.5 : 6, className: V("sd-anim", S && "sd-dot--active") })
          ] }, p);
        }),
        /* @__PURE__ */ e(Pe, { chart: "DotPlot", orient: "bottom", kind: E === "lollipop" ? "bar" : "position", scale: M, ticks: Y, format: A.num, at: ee, skipZero: U }),
        ne && m && (() => {
          const t = ee + (U ? 56 : 38), p = Math.min(180, f - l), u = fe([0, se], [f - p, f]);
          return /* @__PURE__ */ a("g", { className: "sd-locator", "aria-hidden": "true", children: [
            /* @__PURE__ */ a("text", { className: "sd-axis__label", x: f - p - 8, y: t + 4, textAnchor: "end", children: [
              "Where this sits, 0 to ",
              A.num(se)
            ] }),
            /* @__PURE__ */ e("rect", { className: "sd-track", x: u(0), y: t - 4, width: p, height: 8, rx: "2" }),
            /* @__PURE__ */ e("rect", { className: "sd-locator__win", x: u(v), y: t - 7, width: Math.max(2, u(R) - u(v)), height: 14, rx: "2" })
          ] });
        })(),
        s === "tooltip" && G && G.v !== null && /* @__PURE__ */ e(xe, { mode: "tooltip", data: n(G), at: { x: M(G.v), y: G.ri * z + (j ? 30 + F : z / 2 - 8) }, bounds: { width: I, height: g } })
      ] }) })
    }
  );
}
function Ze(o, c, r) {
  if (o.value === null) return we.notRecorded;
  if (o.target === void 0) return "no target";
  const h = o.value - o.target;
  return (r === "higher" ? h >= 0 : h <= 0) ? h === 0 ? "met" : `met, ${c.unit === "%" ? `${ra(Math.abs(h))} points` : c.words(Math.abs(h))} past it` : `${c.unit === "%" ? `${ra(Math.abs(h))} points` : c.words(Math.abs(h))} short`;
}
function bt(o) {
  const { title: c, subtitle: r, status: h, example: b, source: w, textEquivalent: y, showText: J, readout: T, className: L, rows: $, bands: N, bandNames: E, max: v, ticks: d, better: H = "higher", allowOrder: U } = o, m = ea(o), [O, A] = ie("given"), { tid: Q, rid: W, plotRef: ae, width: B, mode: I, pick: s } = Le($.length, T);
  We("Bullet", m.unit, $), (N.length < 1 || N.length > 2) && q("Bullet", "give two band edges (three bands: thin, workable, strong), or one edge for two bands."), N.length === 1 && (new Set($.map((S) => S.target)).size !== 1 || $.some((S) => S.target === void 0 || S.targetStatus !== "agreed")) && q("Bullet", "two bands only when there is a single agreed target; otherwise use three (thin, workable, strong).");
  const i = E ?? (N.length === 2 ? ["Thin", "Workable", "Strong"] : ["Below target", "At or above target"]), P = $.flatMap((u) => [u.value, u.target]).filter((u) => u != null);
  P.forEach((u) => ue("Bullet", u, "A value"));
  const Y = d ?? ke(0, v, m.unit === "%" ? 100 : Math.max(1, ...P, ...N), B < 440 ? 3 : 5), R = v ?? Y[Y.length - 1];
  [...P, ...N].forEach((u) => aa("Bullet", u, 0, R, "A value, target or band edge")), N.length === 2 && N[0] >= N[1] && q("Bullet", "band edges must rise.");
  const j = (u) => u.value === null || u.target === void 0 ? -1 / 0 : (u.target - u.value) * (H === "higher" ? 1 : -1), x = $.map((u, S) => S);
  O === "gap" && x.sort((u, S) => j($[S]) - j($[u]));
  const l = x.map((u) => $[u]), f = B < 440, M = f ? 0 : Math.min(190, Math.round(B * 0.28)), Z = f ? 0 : 60, C = M + (f ? 0 : 14), F = B - Z - 8, z = fe([0, R], [C, F]), ee = f ? 76 : 48, ne = l.length * ee + 4, se = ne + 30, g = [0, ...N, R], D = (u) => i[g.findIndex((S, _) => _ > 0 && u < S) - 1] ?? i[i.length - 1], G = $.some((u) => u.target !== void 0 && u.targetStatus !== "agreed"), n = i.map((u, S) => `${u}: ${S === 0 ? `below ${m.num(g[1])}` : S === i.length - 1 ? `${m.num(g[S])} and up` : `${m.num(g[S])} to under ${m.num(g[S + 1])}`}`), t = (u) => ({
    value: u.value === null ? ta.notRecorded : m.words(u.value),
    label: `${u.label}: ${u.value === null ? "" : `${D(u.value).toLowerCase()} band, `}${u.target === void 0 ? "no target" : `target ${m.words(u.target)} (${u.targetStatus === "agreed" ? "agreed" : "our proposal"}), ${Ze(u, m, H)}`}`,
    status: b ? "illustrative" : h
  }), p = s.active === null ? null : l[s.active] ?? null;
  return /* @__PURE__ */ e(
    Se,
    {
      tid: Q,
      title: c,
      subtitle: /* @__PURE__ */ a(de, { children: [
        r,
        " ",
        H === "higher" ? "Higher is better." : `${Ya.lowerIsBetter}.`
      ] }),
      status: h,
      example: b,
      source: w,
      showText: J,
      className: V("sd-bullet", L),
      controls: /* @__PURE__ */ a(de, { children: [
        U && /* @__PURE__ */ e($e, { label: "Order", value: O, onChange: (u) => {
          A(u), s.clear();
        }, options: [{ value: "given", label: "As given" }, { value: "gap", label: "Furthest from target first" }] }),
        G && /* @__PURE__ */ e(Me, { kind: "proposal", children: "Our proposal targets" })
      ] }),
      text: y ?? /* @__PURE__ */ e(
        ve,
        {
          columns: ["Row", "Value", "Target", "Band", "Against target"],
          rows: l.map((u) => [u.label, u.value === null ? we.notRecorded : m.num(u.value), u.target === void 0 ? "none" : `${m.num(u.target)}${u.targetStatus === "agreed" ? "" : " (our proposal)"}`, u.value === null ? "–" : D(u.value), Ze(u, m, H)])
        }
      ),
      after: /* @__PURE__ */ a(de, { children: [
        /* @__PURE__ */ a("ul", { className: "sd-chart__list sd-bullet__bands", "aria-label": "Bands in words", children: [
          n.map((u, S) => /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: "22", height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: `sd-bband--${i.length === 2 ? S * 2 + 1 : S + 1}`, x: "0", y: "1", width: "22", height: "12", rx: "2" }) }),
            u
          ] }, S)),
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: "22", height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("line", { className: V("sd-target", G && "sd-target--proposal"), x1: "11", x2: "11", y1: "0", y2: "14" }) }),
            "Target",
            G ? ": dashed while it is our proposal, solid once agreed" : ""
          ] })
        ] }),
        /* @__PURE__ */ e(xe, { mode: "panel", id: W, hidden: I === "tooltip", data: p ? t(p) : null, pinned: s.pinned, onClose: s.clear, hint: "Pick a row to read it here." })
      ] }),
      children: /* @__PURE__ */ e(Ie, { plotRef: ae, label: c, onKeyDown: s.onKeyDown, describedBy: W, children: /* @__PURE__ */ a("svg", { width: B, height: se, role: "img", "aria-label": `${c}. ${l.map((u) => `${u.label}: ${u.value === null ? we.notRecorded : m.words(u.value)}, ${u.target === void 0 ? "no target" : `target ${m.words(u.target)}`}`).join("; ")}. ${n.join("; ")}.`, children: [
        l.map((u, S) => {
          const _ = S * ee, K = _ + (f ? 24 : 10), oe = s.active === S;
          return /* @__PURE__ */ a("g", { ...Ke(s, S), children: [
            /* @__PURE__ */ e("rect", { className: V("sd-rowhit", oe && "is-active"), x: 0, y: _, width: B, height: ee, rx: "4" }),
            f ? /* @__PURE__ */ a("text", { className: "sd-name", x: 0, y: _ + 16, children: [
              u.label,
              /* @__PURE__ */ e("tspan", { className: "sd-strong", dx: "8", children: u.value === null ? we.notRecorded : m.num(u.value) })
            ] }) : /* @__PURE__ */ e("text", { className: "sd-name", x: M, y: K + 19, textAnchor: "end", children: u.label }),
            g.slice(0, -1).map((be, Ae) => /* @__PURE__ */ e("rect", { className: `sd-bband--${i.length === 2 ? Ae * 2 + 1 : Ae + 1}`, x: z(be), y: K, width: z(g[Ae + 1]) - z(be), height: 28 }, Ae)),
            u.value === null ? /* @__PURE__ */ e("rect", { className: "sd-bar--none", x: C, y: K + 9, width: F - C, height: 10 }) : /* @__PURE__ */ e("rect", { className: "sd-bar sd-anim", x: C, y: K + 9, width: Math.max(0, z(u.value) - C), height: 10, "data-value": u.value }),
            u.target !== void 0 && /* @__PURE__ */ e("line", { className: V("sd-target", u.targetStatus !== "agreed" && "sd-target--proposal"), x1: z(u.target), x2: z(u.target), y1: K + 2, y2: K + 26, "data-target": u.target }),
            !f && /* @__PURE__ */ e("text", { className: "sd-value", x: B, y: K + 19, textAnchor: "end", children: u.value === null ? "–" : m.num(u.value) }),
            f && /* @__PURE__ */ a("text", { className: "sd-ink", x: 0, y: K + 44, children: [
              u.value === null ? "" : `${D(u.value)} · `,
              u.target === void 0 ? "no target" : `target ${m.num(u.target)} · ${Ze(u, m, H)}`
            ] })
          ] }, u.label);
        }),
        /* @__PURE__ */ e(Pe, { chart: "Bullet", orient: "bottom", kind: "bar", scale: z, ticks: Y, format: m.num, at: ne }),
        I === "tooltip" && p && s.active !== null && /* @__PURE__ */ e(xe, { mode: "tooltip", data: t(p), at: { x: z(p.value ?? 0), y: s.active * ee + (f ? 30 : 12) }, bounds: { width: B, height: se } })
      ] }) })
    }
  );
}
function ka(o, c) {
  const r = (w) => w.high === null ? 1 / 0 : w.high - w.low, h = (w) => w.high === null ? 1 / 0 : w.high, b = {
    low: (w, y) => w.low - y.low || h(w) - h(y) || w.id.localeCompare(y.id),
    high: (w, y) => h(y) - h(w) || y.low - w.low || w.id.localeCompare(y.id),
    width: (w, y) => r(y) - r(w) || w.low - y.low || w.id.localeCompare(y.id)
  }[c];
  return [...o].sort(b);
}
const Ga = (o) => `${o}${o % 10 === 1 && o % 100 !== 11 ? "st" : o % 10 === 2 && o % 100 !== 12 ? "nd" : o % 10 === 3 && o % 100 !== 13 ? "rd" : "th"}`;
function ha(o, c) {
  return c.high === null ? o.open ? o.open(c.low) : `${o.format(c.low)} or more` : o.range(c.low, c.high);
}
function ua({ card: o, sort: c, collapsed: r }) {
  var ae;
  const h = Ce(void 0, "candle"), [b, w] = Oe(480), y = ka(o.items, c), [J, T] = ie(((ae = o.items[0]) == null ? void 0 : ae.id) ?? null), L = J ? y.findIndex((B) => B.id === J) : -1, $ = (B) => {
    var I;
    return T(((I = y[Math.max(0, Math.min(y.length - 1, B))]) == null ? void 0 : I.id) ?? null);
  }, N = (B) => {
    const I = B.key;
    if (I === "ArrowDown" || I === "ArrowRight") $(L + 1);
    else if (I === "ArrowUp" || I === "ArrowLeft") $(L === -1 ? y.length - 1 : L - 1);
    else if (I === "Home") $(0);
    else if (I === "End") $(y.length - 1);
    else if (I === "Escape") T(null);
    else return;
    B.preventDefault();
  }, E = w < 420, v = E ? 84 : 120, d = v + 8, H = Math.max(d + 120, w - 16), U = fe([0, o.max], [d, H]), m = 44, O = 8, A = O + y.length * m + 44, Q = ke(0, o.max, o.max, E ? 3 : 4), W = L === -1 ? null : y[L];
  return /* @__PURE__ */ a("figure", { className: V("sd-candles__card", r && "is-wrong"), "aria-labelledby": h, children: [
    /* @__PURE__ */ e("figcaption", { className: "sd-candles__ctitle", id: h, children: r ? `Don't · ${o.title} collapsed to middles` : o.title }),
    /* @__PURE__ */ e("div", { ref: b, className: "sd-chart__plot", tabIndex: r ? void 0 : 0, role: r ? void 0 : "group", "aria-label": r ? void 0 : `${o.title}. Arrow keys move between rows.`, onKeyDown: r ? void 0 : N, children: /* @__PURE__ */ a("svg", { width: w, height: A, role: "img", "aria-label": r ? "The wrong picture: every span drawn as one dot at its middle." : `${o.title}: ${y.map((B) => `${B.label} ${ha(o, B)}`).join("; ")}.`, children: [
      /* @__PURE__ */ e(Pe, { chart: "RangeCandles", orient: "bottom", kind: "bar", scale: U, ticks: Q, format: (B) => String(B), at: O + y.length * m + 4, grid: y.length * m }),
      y.map((B, I) => {
        const s = O + I * m + m / 2, i = U(B.low), P = B.high === null ? H : U(B.high), Y = wa(B.label, v, 13, 2) ?? [B.label], R = !r && (W == null ? void 0 : W.id) === B.id;
        return /* @__PURE__ */ a("g", { className: V("sd-candles__row", R && "is-on", B.high === null && "is-open"), "data-id": B.id, onClick: r ? void 0 : () => T(B.id), children: [
          /* @__PURE__ */ e("rect", { className: "sd-candles__hit", x: 0, y: s - m / 2, width: w, height: m }),
          Y.map((j, x) => /* @__PURE__ */ e("text", { className: "sd-ink", x: 0, y: s + 4.5 + (x - (Y.length - 1) / 2) * 15, children: j }, x)),
          r ? /* @__PURE__ */ e("circle", { className: "sd-candles__dot", cx: U(B.high === null ? B.low : (B.low + B.high) / 2), cy: s, r: 5 }) : B.high === null ? /* @__PURE__ */ a(de, { children: [
            [0, 1, 2].map((j) => /* @__PURE__ */ e("rect", { className: `sd-candles__bar sd-candles__fade${j}`, x: i + (P - i) * j / 3, y: s - 6, width: (P - i) / 3, height: 12 }, j)),
            /* @__PURE__ */ e("line", { className: "sd-candles__cap", x1: i, x2: i, y1: s - 10, y2: s + 10 }),
            /* @__PURE__ */ e("path", { className: "sd-candles__arrow", d: `M${P - 8} ${s - 7}L${P} ${s}L${P - 8} ${s + 7}` }),
            /* @__PURE__ */ e("text", { className: "sd-strong", x: P - 12, y: s - 12, textAnchor: "end", children: "or more" })
          ] }) : /* @__PURE__ */ a(de, { children: [
            /* @__PURE__ */ e("rect", { className: "sd-candles__bar", x: i, y: s - 6, width: Math.max(1, P - i), height: 12 }),
            /* @__PURE__ */ e("line", { className: "sd-candles__cap", x1: i, x2: i, y1: s - 10, y2: s + 10 }),
            /* @__PURE__ */ e("line", { className: "sd-candles__cap", x1: P, x2: P, y1: s - 10, y2: s + 10 }),
            B.mid && /* @__PURE__ */ e("line", { className: "sd-candles__mid", x1: U(B.mid.value), x2: U(B.mid.value), y1: s - 12, y2: s + 12 })
          ] })
        ] }, B.id);
      })
    ] }) }),
    /* @__PURE__ */ a("p", { className: "sd-candles__unit", children: [
      "Unit: ",
      o.unit,
      " · scale 0 to ",
      o.format(o.max)
    ] }),
    !r && /* @__PURE__ */ e(xe, { mode: "panel", hint: "Pick a row to read it here.", data: W ? {
      value: ha(o, W),
      label: `${W.label}, ${Ga(L + 1)} by ${c === "width" ? "width, widest first" : c}. ${W.high === null ? "Open-ended: the source gives no top, so none is drawn." : `Width ${o.format(W.high - W.low)}.`} ${W.mid ? `The source states a mid-point: ${o.format(W.mid.value)}, “${W.mid.word}”.` : "No mid-point given, so none is drawn."}`
    } : null })
  ] });
}
function wt({ title: o, subtitle: c, cards: r, status: h, example: b, source: w, teach: y = !0, className: J }) {
  r.length || q("RangeCandles", "no card to draw.");
  for (const v of r) {
    ue("RangeCandles", v.max, `${v.title} scale top`), v.max <= 0 && q("RangeCandles", `the scale of "${v.title}" must run from zero to a top above zero.`);
    for (const d of v.items)
      if (ue("RangeCandles", d.low, `${d.label} low`), (d.low < 0 || d.low > v.max) && q("RangeCandles", `"${d.label}" starts at ${d.low}, off the 0 to ${v.max} scale.`), d.high === null ? d.orMore || q("RangeCandles", `"${d.label}" has no high end. Mark an open-ended span with orMore; never invent an end.`) : (ue("RangeCandles", d.high, `${d.label} high`), d.high < d.low && q("RangeCandles", `"${d.label}" runs from ${d.low} down to ${d.high}; low must not be above high.`), d.high > v.max && q("RangeCandles", `"${d.label}" ends at ${d.high}, above the top of the scale (${v.max}).`)), d.mid) {
        const H = d.high ?? v.max;
        (d.mid.value < d.low || d.mid.value > H) && q("RangeCandles", `the mid-point of "${d.label}" (${d.mid.value}) lies outside its own span.`), d.mid.word.trim() || q("RangeCandles", `the mid-point of "${d.label}" needs the source's own word for it ("most likely").`);
      }
  }
  const T = Ce(void 0, "candles"), [L, $] = ie("low"), [N, E] = ie(!1);
  return /* @__PURE__ */ a("section", { className: V("sd-candles", J), "aria-labelledby": T, children: [
    /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: T, children: o }),
      c && /* @__PURE__ */ e("p", { className: "sd-chart__sub", children: c }),
      (h || b) && /* @__PURE__ */ a("span", { className: "sd-chart__tags", children: [
        h && /* @__PURE__ */ e(Me, { kind: h }),
        b && h !== "illustrative" && /* @__PURE__ */ e(Me, { kind: "illustrative" })
      ] })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-chart__controls", children: /* @__PURE__ */ e($e, { label: "Sort by", value: L, onChange: (v) => $(v), options: [{ value: "low", label: "Low" }, { value: "high", label: "High" }, { value: "width", label: "Width, widest first" }] }) }),
    /* @__PURE__ */ e("div", { className: "sd-candles__cards", children: r.map((v) => /* @__PURE__ */ e(ua, { card: v, sort: L }, v.id)) }),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Each bar runs from low to high. A tick inside a bar is a mid-point the source states, in its own words; with none stated, none is drawn." }),
    y && /* @__PURE__ */ a("div", { className: "sd-candles__teach", children: [
      /* @__PURE__ */ e(qa, { label: "Show what collapsing does", checked: N, onChange: (v) => E(v.target.checked) }),
      N && /* @__PURE__ */ a(de, { children: [
        /* @__PURE__ */ e(ua, { card: r[0], sort: L, collapsed: !0 }),
        /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
          /* @__PURE__ */ e("strong", { children: "Never collapse a range to its middle." }),
          " The span is the finding; its middle is a number nobody reported. Quote both ends everywhere."
        ] })
      ] })
    ] }),
    /* @__PURE__ */ e(na, { children: r.map((v) => /* @__PURE__ */ e(
      ve,
      {
        caption: `${v.title}. Rows follow the sort above. “Not given” means the source states no mid-point.`,
        columns: ["Item", "Low", "High", "Width", "Mid-point"],
        rows: ka(v.items, L).map((d) => [d.label, v.format(d.low), d.high === null ? "or more" : v.format(d.high), d.high === null ? "not known" : v.format(d.high - d.low), d.mid ? `${v.format(d.mid.value)} (${d.mid.word})` : "Not given"])
      },
      v.id
    )) }),
    w && /* @__PURE__ */ a("p", { className: "sd-chart__source", children: [
      "Source: ",
      w
    ] })
  ] });
}
const Qe = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], Ge = 864e5;
function Xa(o) {
  const c = /^(\d{4})-(\d{2})-(\d{2})$/.exec(o);
  return c ? Date.UTC(+c[1], +c[2] - 1, +c[3]) : NaN;
}
const ma = (o, c = !1) => {
  const r = new Date(o);
  return `${r.getUTCDate()} ${Qe[r.getUTCMonth()]}${c ? ` ${r.getUTCFullYear()}` : ""}`;
};
function ga(o, c = [2, 4]) {
  return o === null ? "unknown" : o === 0 ? 0 : o <= c[0] ? 1 : o <= c[1] ? 2 : 3;
}
function xt({ title: o, subtitle: c, weeks: r, item: h, steps: b = [2, 4], unknownRuns: w = [], example: y = !0, opens: J, closes: T, initial: L = 0, className: $ }) {
  r.length || q("CalendarHeat", "no weeks to draw.");
  const N = r.map((g) => Xa(g.monday));
  N.forEach((g, D) => {
    Number.isNaN(g) && q("CalendarHeat", `week ${D + 1} needs an ISO Monday (YYYY-MM-DD).`), new Date(g).getUTCDay() !== 1 && q("CalendarHeat", `${r[D].monday} is not a Monday. Weeks start on Monday.`), D && g - N[D - 1] !== 7 * Ge && q("CalendarHeat", `weeks must follow one another with no gap; ${r[D].monday} does not follow ${r[D - 1].monday}. A week nobody checked is count: null, not left out.`);
    const G = r[D].count;
    G !== null && (ue("CalendarHeat", G, r[D].monday), (G < 0 || !Number.isInteger(G)) && q("CalendarHeat", `the week of ${r[D].monday} must be a whole count from zero.`));
  });
  const E = w.map((g) => {
    const D = r.findIndex((n) => n.monday === g.from), G = r.findIndex((n) => n.monday === g.to);
    (D === -1 || G === -1 || G < D) && q("CalendarHeat", `the unknown run ${g.from} to ${g.to} must name two weeks in order.`);
    for (let n = D; n <= G; n++) r[n].count !== null && q("CalendarHeat", `the unknown run ${g.from} to ${g.to} holds the week of ${r[n].monday}, which was checked.`);
    return g.reason.trim() || q("CalendarHeat", "a merged unknown run carries its reason."), { a: D, b: G, reason: g.reason };
  }), v = (g) => E.find((D) => g >= D.a && g <= D.b), d = Ce(void 0, "cal"), [H, U] = Oe(720), [m, O] = ie("cal"), [A, Q] = ie(Math.min(L, r.length - 1)), W = Da([]), ae = (g) => g === null ? "Unknown" : `${g} ${g === 1 ? h[1] : h[0]}`, B = (g) => `${ma(N[g])} – ${ma(N[g] + 6 * Ge, !0)}`, I = y ? " in the example" : "", s = (g) => new Date(N[g]).getUTCMonth(), i = (g) => {
    const D = v(g);
    if (!D) return g;
    let G = g;
    for (; G > D.a && s(G - 1) === s(g); ) G--;
    return G;
  }, P = (g, D = !0) => {
    const G = Math.max(0, Math.min(r.length - 1, g));
    Q(G), D && typeof requestAnimationFrame < "u" && requestAnimationFrame(() => {
      var n;
      return (n = W.current[i(G)]) == null ? void 0 : n.focus();
    });
  }, Y = (g) => {
    const D = g.key;
    if (D === "ArrowRight" || D === "ArrowDown") P(A + 1);
    else if (D === "ArrowLeft" || D === "ArrowUp") P(A - 1);
    else if (D === "Home") P(0);
    else if (D === "End") P(r.length - 1);
    else return;
    g.preventDefault();
  }, R = [];
  N.forEach((g, D) => {
    const G = new Date(g).getUTCMonth();
    (!R.length || R[R.length - 1].m !== G) && R.push({ m: G, idx: [] }), R[R.length - 1].idx.push(D);
  });
  const j = r[A], x = v(A), l = U < 520, f = (g) => {
    const D = r[g], G = ga(D.count, b), n = v(g);
    if (i(g) !== g) return null;
    const t = n ? R.find((u) => u.idx.includes(g)).idx.filter((u) => u >= g && u <= n.b).length : 1;
    return /* @__PURE__ */ a(
      "button",
      {
        ref: (p) => {
          W.current[g] = p;
        },
        type: "button",
        tabIndex: g === i(A) ? 0 : -1,
        className: V("sd-calchart__cell", `sd-calchart__cell--${G}`, D.part && "is-part", t > 1 && `sd-calchart__span${Math.min(t, 5)}`, g === i(A) && "is-on"),
        "aria-pressed": g === i(A),
        "aria-label": `Week of ${B(g)}${D.part ? `, part week, ${D.part}` : ""}: ${ae(D.count)}${y ? ", example" : ""}${n ? `. ${n.reason}` : ""}`,
        onClick: () => P(g, !1),
        children: [
          D.count === null && /* @__PURE__ */ e("svg", { className: "sd-calchart__hatchbg", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { width: "100%", height: "100%", fill: `url(#${d}-hatch)` }) }),
          /* @__PURE__ */ a("span", { className: "sd-calchart__date", children: [
            new Date(N[g]).getUTCDate(),
            t > 1 ? `–${new Date(N[g + t - 1] + 6 * Ge).getUTCDate()}` : ""
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-calchart__n", children: D.count === null ? n && t > 1 ? n.reason : "Unknown" : D.count })
        ]
      },
      g
    );
  }, M = Math.min(170, (Math.max(280, U) - 40) / 2), Z = M * 0.38, C = Math.max(5, ...r.map((g) => g.count ?? 0)), F = 5, z = (g) => (M - Z) * g / (Math.ceil(C / F) * F), ee = (g) => (15 + (g + 0.5) * (330 / r.length)) * Math.PI / 180, ne = M + 24, se = (g, D) => [ne + D * Math.sin(g), ne - D * Math.cos(g)];
  return /* @__PURE__ */ a("section", { className: V("sd-calchart", $), "aria-labelledby": d, ref: H, children: [
    /* @__PURE__ */ e("svg", { className: "sd-calchart__defs", "aria-hidden": "true", focusable: "false", width: "0", height: "0", children: /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("pattern", { id: `${d}-hatch`, patternUnits: "userSpaceOnUse", width: "7", height: "7", patternTransform: "rotate(45)", children: /* @__PURE__ */ e("line", { className: "sd-hatch", x1: "0", y1: "0", x2: "0", y2: "7" }) }) }) }),
    /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: d, children: o }),
      c && /* @__PURE__ */ e("p", { className: "sd-chart__sub", children: c }),
      y && /* @__PURE__ */ e("span", { children: /* @__PURE__ */ e(Me, { kind: "illustrative" }) })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-chart__controls", children: [
      /* @__PURE__ */ e($e, { label: "View", value: m, onChange: (g) => O(g), options: [{ value: "cal", label: "Calendar" }, { value: "radial", label: "Radial" }] }),
      /* @__PURE__ */ a("div", { className: "sd-calchart__step", children: [
        /* @__PURE__ */ e(Ee, { label: "Previous week", icon: /* @__PURE__ */ e(Ne, { name: "chevronLeft" }), onClick: () => P(A - 1, !1), disabled: A === 0 }),
        /* @__PURE__ */ e(Ee, { label: "Next week", icon: /* @__PURE__ */ e(Ne, { name: "chevronRight" }), onClick: () => P(A + 1, !1), disabled: A === r.length - 1 }),
        /* @__PURE__ */ a("p", { className: "sd-calchart__where", "aria-live": "polite", children: [
          "Week ",
          A + 1,
          " of ",
          r.length,
          " · ",
          B(A),
          " · ",
          ae(j.count)
        ] })
      ] })
    ] }),
    /* @__PURE__ */ a("div", { className: V("sd-calchart__body", l && "is-phone"), children: [
      m === "cal" ? /* @__PURE__ */ a("div", { className: "sd-calchart__grid", role: "group", "aria-label": `${o}: ${r.length} weeks, Monday start. Arrow keys move week to week.`, onKeyDown: Y, children: [
        /* @__PURE__ */ a("p", { className: "sd-calchart__kicker", children: [
          "By week · ",
          r.length,
          " weeks, Monday start · each cell shows the day the week starts"
        ] }),
        R.map((g) => /* @__PURE__ */ a("div", { className: "sd-calchart__month", children: [
          /* @__PURE__ */ e("span", { className: "sd-calchart__mname", children: Qe[g.m] }),
          /* @__PURE__ */ e("div", { className: "sd-calchart__cells", children: g.idx.map(f) })
        ] }, g.m)),
        r.some((g) => g.part) && /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "Dashed edge: a part week, shown as counted, never scaled up. ",
          r.map((g, D) => g.part ? `${B(D)}: ${g.part}.` : "").filter(Boolean).join(" ")
        ] })
      ] }) : /* @__PURE__ */ a("div", { className: "sd-calchart__radial", children: [
        /* @__PURE__ */ a("p", { className: "sd-calchart__kicker", children: [
          "Radial · ",
          R.length,
          " months round a clock face"
        ] }),
        /* @__PURE__ */ a("svg", { width: ne * 2, height: ne * 2, role: "img", "aria-label": `${o}, radial view: bar length is the count. For exact counts use the calendar or the text.`, children: [
          Array.from({ length: Math.ceil(C / F) }, (g, D) => /* @__PURE__ */ e("circle", { className: "sd-calchart__ring", cx: ne, cy: ne, r: Z + z((D + 1) * F) }, D)),
          r.map((g, D) => {
            const [G, n] = se(ee(D), Z), [t, p] = se(ee(D), Z + (g.count === null ? z(1) : Math.max(1.5, z(g.count))));
            return /* @__PURE__ */ e("line", { className: V("sd-calchart__spoke", `sd-calchart__spoke--${ga(g.count, b)}`, D === A && "is-on"), x1: G, y1: n, x2: t, y2: p }, D);
          }),
          R.map((g) => {
            const [D, G] = se(ee(g.idx[0]), Z - 16);
            return /* @__PURE__ */ e("text", { x: D, y: G + 4, textAnchor: "middle", children: Qe[g.m] }, g.m);
          }),
          J && /* @__PURE__ */ a("text", { x: ne + 8, y: 14, children: [
            "Opens ",
            J
          ] }),
          T && /* @__PURE__ */ a("text", { x: ne - 8, y: 14, textAnchor: "end", children: [
            "Closes ",
            T
          ] })
        ] }),
        /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "Bar length is the count",
          I,
          "; each dashed ring is ",
          F,
          " more. Unknown weeks are a short hatched stub, never zero. For exact counts, use the calendar or the text."
        ] })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-calchart__side", children: [
        /* @__PURE__ */ a("div", { className: "sd-calchart__key", children: [
          /* @__PURE__ */ e("p", { className: "sd-calchart__kicker", children: "Key · same in both views" }),
          /* @__PURE__ */ a("ul", { children: [
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("span", { className: "sd-calchart__sw sd-calchart__cell--0", "aria-hidden": "true" }),
              "0, checked and none found"
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("span", { className: "sd-calchart__sw sd-calchart__cell--1", "aria-hidden": "true" }),
              "1–",
              b[0]
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("span", { className: "sd-calchart__sw sd-calchart__cell--2", "aria-hidden": "true" }),
              b[0] + 1,
              "–",
              b[1]
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("span", { className: "sd-calchart__sw sd-calchart__cell--3", "aria-hidden": "true" }),
              b[1] + 1,
              " or more"
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("span", { className: "sd-calchart__sw sd-calchart__cell--unknown", "aria-hidden": "true", children: /* @__PURE__ */ e("svg", { className: "sd-calchart__hatchbg", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { width: "100%", height: "100%", fill: `url(#${d}-hatch)` }) }) }),
              "Unknown: not checked that week"
            ] })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Shade and the printed figure carry the count together, so it reads in print and without colour." })
        ] }),
        /* @__PURE__ */ a("div", { className: "sd-calchart__picked", "aria-live": "polite", children: [
          /* @__PURE__ */ e("p", { className: "sd-calchart__kicker", children: "Picked week" }),
          /* @__PURE__ */ e("p", { className: "sd-calchart__ptitle", children: B(A) }),
          /* @__PURE__ */ a("p", { className: "sd-calchart__ptext", children: [
            j.count === null ? `Unknown: nobody checked this week.${x ? ` ${x.reason}` : ""}` : `${ae(j.count)}${I}.`,
            j.part ? ` A part week, ${j.part}.` : ""
          ] })
        ] }),
        /* @__PURE__ */ a("div", { className: "sd-calchart__dns", children: [
          /* @__PURE__ */ e("p", { className: "sd-calchart__kicker", children: "Does not show" }),
          /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
            E.length ? "Anything outside the window." : "Why a week was unknown, or anything outside the window.",
            " The radial view is for rhythm across the months, not for reading exact counts."
          ] })
        ] })
      ] })
    ] }),
    /* @__PURE__ */ e(na, { children: /* @__PURE__ */ e(
      ve,
      {
        caption: `${h[0][0].toUpperCase()}${h[0].slice(1)} by week${y ? ", example counts" : ""}. Unknown means not checked; 0 means checked and none found.`,
        columns: ["Week", "Count", "Note"],
        rows: r.map((g, D) => {
          var G;
          return [B(D), g.count === null ? "Unknown" : String(g.count), [g.part ? `part week, ${g.part}` : "", ((G = v(D)) == null ? void 0 : G.reason) ?? ""].filter(Boolean).join("; ") || "—"];
        })
      }
    ) })
  ] });
}
function Ja(o) {
  var c;
  return [
    { label: "Every axis shares one unit and one scale", ok: !0 },
    { label: `The axis order means something${o.orderMeans ? ` (${o.orderMeans})` : ""}`, ok: !!((c = o.orderMeans) != null && c.trim()) },
    { label: "Between 3 and 8 axes", ok: o.criteria.length >= 3 && o.criteria.length <= 8 },
    { label: "No more than two items drawn on top of each other", ok: o.series.length <= 2 },
    { label: "Readers need the overall shape, not exact values", ok: !!o.shapeMatters }
  ];
}
function Qa(o, c) {
  const r = o.length, h = (w, y) => 0.5 * w * y * Math.sin(2 * Math.PI / r);
  let b = 0;
  for (let w = 0; w < r; w++) b += h(o[w], o[(w + 1) % r]);
  return b / (r * h(c, c));
}
function pa(o, c, r, h, b) {
  return o.map((w, y) => {
    const J = 2 * Math.PI * y / o.length;
    return `${y ? "L" : "M"}${(r + b * w * Math.sin(J) / c).toFixed(1)} ${(h - b * w * Math.cos(J) / c).toFixed(1)}`;
  }).join("") + "Z";
}
function $t({ title: o, subtitle: c, criteria: r, series: h, max: b = 10, orderMeans: w, shapeMatters: y, example: J = !0, className: T }) {
  (!h.length || h.length > 2) && q("ScoreRadar", `one or two series (got ${h.length}). More than two shapes on top of each other cannot be read.`), r.length < 2 && q("ScoreRadar", "at least two criteria.");
  for (const l of h)
    l.values.length !== r.length && q("ScoreRadar", `"${l.label}" has ${l.values.length} scores for ${r.length} criteria.`), l.values.forEach((f, M) => {
      ue("ScoreRadar", f, `${l.label}, ${r[M]}`), (f < 0 || f > b) && q("ScoreRadar", `"${l.label}, ${r[M]}" (${f}) is off the 0 to ${b} scale.`);
    });
  const L = Ce(void 0, "radar"), [$, N] = Oe(900), [E, v] = ie(0), [d, H] = ie(!1), U = Ja({ criteria: r, series: h, orderMeans: w, shapeMatters: y }), m = U.filter((l) => l.ok).length, O = m === U.length, A = N >= 600, Q = d && O && A, W = J ? " (example)" : "", ae = (l) => `${r[l]}: ${h.map((f) => `${f.label} ${f.values[l]}`).join(", ")}${W}`, B = Math.max(240, Math.min(520, (A && Q ? N / 2 : N) - 24)), I = Math.min(130, B * 0.34), s = fe([0, b], [I + 8, B - 30]), i = h.length * 17 + 12, P = /* @__PURE__ */ a("svg", { width: B, height: r.length * i + 30, role: "img", "aria-label": `${o}: small bars, one 0 to ${b} scale. ${r.map((l, f) => ae(f)).join("; ")}.`, children: [
    r.map((l, f) => {
      const M = f * i + 4;
      return /* @__PURE__ */ a("g", { className: V("sd-radar__row", f === E && "is-on"), onClick: () => v(f), children: [
        /* @__PURE__ */ e("rect", { className: "sd-radar__hit", x: 0, y: M - 2, width: B, height: i }),
        /* @__PURE__ */ e("text", { className: "sd-radar__name", x: 4, y: M + i / 2 + 2, children: l }),
        h.map((Z, C) => /* @__PURE__ */ a("g", { className: C ? "sd-radar__y" : "sd-radar__x", children: [
          /* @__PURE__ */ e("rect", { x: s(0), y: M + C * 17 + 2, width: Math.max(1, s(Z.values[f]) - s(0)), height: 10 }),
          /* @__PURE__ */ e("text", { className: "sd-radar__val", x: s(Z.values[f]) + 4, y: M + C * 17 + 11.5, children: Z.values[f] })
        ] }, Z.label))
      ] }, l);
    }),
    /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: s(0), x2: s(b), y1: r.length * i + 6, y2: r.length * i + 6 }),
    [0, b / 2, b].map((l) => /* @__PURE__ */ e("text", { className: "sd-radar__tick", x: s(l), y: r.length * i + 24, textAnchor: "middle", children: l }, l))
  ] }), Y = 120, R = Y + 70, j = /* @__PURE__ */ a("svg", { width: R * 2, height: R * 2, role: "img", "aria-label": `${o}: radar, outlines only, ${r.length} spokes in the order ${w}. The bars carry the same numbers.`, children: [
    Array.from({ length: Math.floor(b / 2) }, (l, f) => /* @__PURE__ */ e("polygon", { className: "sd-radar__ring", points: r.map((M, Z) => {
      const C = 2 * Math.PI * Z / r.length, F = Y * (f + 1) * 2 / b;
      return `${R + F * Math.sin(C)},${R - F * Math.cos(C)}`;
    }).join(" ") }, f)),
    r.map((l, f) => {
      const M = 2 * Math.PI * f / r.length, Z = R + (Y + 14) * Math.sin(M), C = R - (Y + 14) * Math.cos(M);
      return /* @__PURE__ */ a("g", { className: V("sd-radar__spoke", f === E && "is-on"), children: [
        /* @__PURE__ */ e("line", { x1: R, y1: R, x2: R + Y * Math.sin(M), y2: R - Y * Math.cos(M) }),
        /* @__PURE__ */ e("text", { x: Z, y: C + 4.5, textAnchor: Math.abs(Math.sin(M)) < 0.2 ? "middle" : Math.sin(M) > 0 ? "start" : "end", children: l })
      ] }, l);
    }),
    h.map((l, f) => /* @__PURE__ */ e("path", { className: f ? "sd-radar__shape sd-radar__shape--y" : "sd-radar__shape", d: pa(l.values, b, R, R, Y) }, l.label))
  ] }), x = (() => {
    const l = h[0].values, f = l.map((F, z) => z), M = [...f].sort((F, z) => l[z] - l[F] || F - z), Z = [], C = [...M];
    for (; C.length; )
      Z.push(C.shift()), C.length && Z.push(C.pop());
    return [{ name: "As listed", o: f }, { name: "Highs together", o: M }, { name: "Highs apart", o: Z }].map((F) => ({ ...F, area: Qa(F.o.map((z) => l[z]), b) }));
  })();
  return /* @__PURE__ */ a("section", { className: V("sd-radar", T), "aria-labelledby": L, ref: $, children: [
    /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: L, children: o }),
      c && /* @__PURE__ */ e("p", { className: "sd-chart__sub", children: c }),
      J && /* @__PURE__ */ e("span", { children: /* @__PURE__ */ e(Me, { kind: "illustrative" }) })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-calchart__step", children: [
      /* @__PURE__ */ e(Ee, { label: "Previous criterion", icon: /* @__PURE__ */ e(Ne, { name: "chevronLeft" }), onClick: () => v((E + r.length - 1) % r.length) }),
      /* @__PURE__ */ e(Ee, { label: "Next criterion", icon: /* @__PURE__ */ e(Ne, { name: "chevronRight" }), onClick: () => v((E + 1) % r.length) }),
      /* @__PURE__ */ a("p", { className: "sd-calchart__where", "aria-live": "polite", children: [
        ae(E),
        " · ",
        E + 1,
        " of ",
        r.length
      ] })
    ] }),
    /* @__PURE__ */ a("div", { className: V("sd-radar__views", Q && "has-radar"), children: [
      /* @__PURE__ */ a("div", { className: "sd-radar__card", children: [
        /* @__PURE__ */ e("p", { className: "sd-calchart__kicker", children: "Small bars · kit default" }),
        /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          h.map((l, f) => `${l.label} ${f ? "outlined" : "filled"}`).join(" · "),
          " · one 0–",
          b,
          " scale"
        ] }),
        P
      ] }),
      Q && /* @__PURE__ */ a("div", { className: "sd-radar__card", children: [
        /* @__PURE__ */ a("p", { className: "sd-calchart__kicker", children: [
          "Radar · extra view · ",
          w
        ] }),
        /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "Outlines only: ",
          h.map((l, f) => `${l.label} ${f ? "dashed" : "solid"}`).join(" · "),
          " · ring every 2 · outer ring ",
          b
        ] }),
        j
      ] })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-radar__check", children: [
      /* @__PURE__ */ e("p", { className: "sd-calchart__kicker", children: "Use a radar only when…" }),
      /* @__PURE__ */ e("ul", { children: U.map((l) => /* @__PURE__ */ a("li", { className: l.ok ? "is-ok" : "is-no", children: [
        /* @__PURE__ */ e("span", { className: "sd-radar__mark", "aria-hidden": "true", children: /* @__PURE__ */ e(Ne, { name: l.ok ? "check" : "close" }) }),
        l.label,
        /* @__PURE__ */ e("span", { className: "sd-vh", children: l.ok ? ": holds" : ": does not hold" })
      ] }, l.label)) }),
      /* @__PURE__ */ a("p", { className: "sd-radar__verdict", children: [
        m,
        " of ",
        U.length,
        " hold",
        O ? ". The radar may be shown beside the bars, never in their place." : ": use small bars, the kit default. The radar stays off."
      ] }),
      O && (A ? /* @__PURE__ */ e(Va, { label: "Show the radar beside the bars", checked: d, onChange: (l) => H(l.target.checked) }) : /* @__PURE__ */ e("p", { className: "sd-chart__note", children: "The radar is not offered under 600 px wide: labels collide and the shape is too small to read." }))
    ] }),
    /* @__PURE__ */ a("details", { className: "sd-astext sd-radar__teach", children: [
      /* @__PURE__ */ e("summary", { className: "sd-astext__summary", children: "See how the axis order changes the shape" }),
      /* @__PURE__ */ e("div", { className: "sd-radar__orders", children: x.map((l) => /* @__PURE__ */ a("figure", { className: "sd-radar__mini", children: [
        /* @__PURE__ */ a("svg", { width: 120, height: 120, "aria-hidden": "true", focusable: "false", children: [
          /* @__PURE__ */ e("polygon", { className: "sd-radar__ring", points: l.o.map((f, M) => {
            const Z = 2 * Math.PI * M / l.o.length;
            return `${60 + 50 * Math.sin(Z)},${60 - 50 * Math.cos(Z)}`;
          }).join(" ") }),
          /* @__PURE__ */ e("path", { className: "sd-radar__shape", d: pa(l.o.map((f) => h[0].values[f]), b, 60, 60, 50) })
        ] }),
        /* @__PURE__ */ a("figcaption", { children: [
          l.name,
          " · area ",
          Math.round(l.area * 100),
          "% of a full ",
          b
        ] })
      ] }, l.name)) }),
      /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
        "Only the order changed, yet the area moves from ",
        Math.round(Math.min(...x.map((l) => l.area)) * 100),
        "% to ",
        Math.round(Math.max(...x.map((l) => l.area)) * 100),
        "%. Scores ×2 make the shape ×4: area grows with the square, so a filled radar overstates every gap."
      ] })
    ] }),
    /* @__PURE__ */ e(na, { children: /* @__PURE__ */ e(
      ve,
      {
        caption: `Scores, 0 to ${b}${J ? ", example" : ""}.`,
        columns: ["Criterion", ...h.map((l) => l.label), ...h.length === 2 ? [`${h[1].label} minus ${h[0].label}`] : []],
        rows: r.map((l, f) => [l, ...h.map((M) => String(M.values[f])), ...h.length === 2 ? [`${h[1].values[f] - h[0].values[f] > 0 ? "+" : ""}${h[1].values[f] - h[0].values[f]}`] : []])
      }
    ) })
  ] });
}
function et(o, c) {
  const r = (J) => {
    const T = Math.sin(J * 12.9898 + 78.233) * 43758.5453;
    return T - Math.floor(T);
  }, h = Math.max(1e-6, r(2 * c + 1)), b = r(2 * c + 2), w = Math.sqrt(-2 * Math.log(h)) * Math.cos(2 * Math.PI * b), y = (o.nine[1] - o.nine[0]) / 2 / 1.645;
  return Math.round((o.mid + w * y) * 10) / 10;
}
function yt({ title: o, subtitle: c, status: r, example: h, source: b, textEquivalent: w, showText: y, className: J, periods: T, measured: L, forecast: $, unit: N, min: E = 0, max: v = 100, skipZero: d, todayLabel: H }) {
  L.length || q("FanChart", "at least one measured value, up to today."), L.length + $.length !== T.length && q("FanChart", `${T.length} periods but ${L.length} measured and ${$.length} forecast values.`), L.forEach((_, K) => {
    ue("FanChart", _, T[K]), (_ < E || _ > v) && q("FanChart", `${T[K]} (${_}) is off the ${E} to ${v} scale.`);
  }), $.forEach((_, K) => {
    const oe = T[L.length + K];
    _.nine[0] <= _.half[0] && _.half[0] <= _.mid && _.mid <= _.half[1] && _.half[1] <= _.nine[1] || q("FanChart", `${oe}: the 9 in 10 range must hold the half range, which must hold the most likely value.`), (_.nine[0] < E || _.nine[1] > v) && q("FanChart", `${oe}: the 9 in 10 range runs off the ${E} to ${v} scale.`);
    const be = $[K - 1];
    be && _.nine[1] - _.nine[0] < be.nine[1] - be.nine[0] - 1e-9 && q("FanChart", `${oe}: the range narrows. A forecast grows less certain the further it reaches; it never narrows.`);
  });
  const { tid: U, rid: m, plotRef: O, width: A, pick: Q } = Le(T.length, "panel", 720, "fan"), [W, ae] = ie([]), [B, I] = ie(0), s = (_) => N === "%" ? `${_}%` : `${_} ${N}`, i = L.length - 1, P = 48, Y = A - 44, R = 26, j = 230, x = fe([0, T.length - 1], [P, Y]), l = fe([E, v], [R + j, R]), f = ke(E, v, v, 4), M = (_) => $.map((K, oe) => `${x(i + 1 + oe)} ${l(_(K))}`), Z = { half: [L[i], L[i]], nine: [L[i], L[i]], mid: L[i] }, C = (_) => `M${x(i)} ${l(Z[_][1])}L${M((K) => K[_][1]).join("L")}L${[...$].reverse().map((K, oe) => `${x(T.length - 1 - oe)} ${l(K[_][0])}`).join("L")}L${x(i)} ${l(Z[_][0])}Z`, F = $[$.length - 1], z = T[T.length - 1], ee = () => {
    const _ = Math.max(E, Math.min(v, et(F, B)));
    I(B + 1), ae((K) => [...K.slice(-9), _]);
  }, ne = Math.max(240, A - 32), se = fe([E, v], [12, ne - 12]), g = W.filter((_) => _ >= F.nine[0] && _ <= F.nine[1]).length, D = Ha({ pick: Q, xs: T.map((_, K) => x(K)), left: P }), G = (_) => {
    if (_ <= i) return `${T[_]}: measured, ${s(L[_])}.`;
    const K = $[_ - i - 1];
    return `${T[_]}: most likely ${s(K.mid)}; half of outcomes ${s(K.half[0])} to ${s(K.half[1])}; 9 in 10 outcomes ${s(K.nine[0])} to ${s(K.nine[1])}.`;
  }, n = $a({ id: U, title: o, periods: T, words: (_) => G(_).slice(T[_].length + 2) }), { active: t, following: p, onKeyDown: u } = ya(n, Q, T.length), S = t !== null && t > i ? $[t - i - 1] : null;
  return /* @__PURE__ */ a(
    Se,
    {
      tid: U,
      title: o,
      subtitle: c,
      status: r,
      example: h,
      source: b,
      showText: y,
      temporal: !0,
      className: V("sd-fan", J),
      text: w ?? /* @__PURE__ */ e(
        ve,
        {
          caption: `Measured to ${T[i]}; after that, ranges.`,
          columns: ["Period", "Measured", "Most likely", "Half of outcomes", "9 in 10 outcomes"],
          rows: T.map((_, K) => K <= i ? [_, s(L[K]), "–", "–", "–"] : (() => {
            const oe = $[K - i - 1];
            return [_, "–", s(oe.mid), `${s(oe.half[0])} to ${s(oe.half[1])}`, `${s(oe.nine[0])} to ${s(oe.nine[1])}`];
          })())
        }
      ),
      after: /* @__PURE__ */ a(de, { children: [
        /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
          "After ",
          H ?? T[i],
          " the line stops: ",
          z,
          " is most likely about ",
          s(F.mid),
          ". Half of outcomes fall between ",
          s(F.half[0]),
          " and ",
          s(F.half[1]),
          "; 9 in 10 fall between ",
          s(F.nine[0]),
          " and ",
          s(F.nine[1]),
          ". The range widens each period after today."
        ] }),
        /* @__PURE__ */ a("div", { className: "sd-fan__draws", children: [
          /* @__PURE__ */ a("p", { className: "sd-fan__kicker", children: [
            "Hypothetical outcomes · ",
            z,
            " · 9 in 10 draws land in ",
            s(F.nine[0]),
            "–",
            s(F.nine[1])
          ] }),
          /* @__PURE__ */ a("div", { className: "sd-fan__btns", children: [
            /* @__PURE__ */ e(da, { variant: "primary", onClick: ee, children: "Draw again" }),
            /* @__PURE__ */ e(da, { variant: "quiet", onClick: () => ae([]), disabled: !W.length, children: "Clear draws" }),
            /* @__PURE__ */ e("p", { className: "sd-fan__count", "aria-live": "polite", children: W.length ? `Last draw: ${s(W[W.length - 1])}. ${g} of the last ${W.length} landed in the shaded range.` : "No draws yet." })
          ] }),
          /* @__PURE__ */ a("svg", { width: ne, height: 64, "aria-hidden": "true", focusable: "false", children: [
            /* @__PURE__ */ e("rect", { className: "sd-fan__nine", x: se(F.nine[0]), y: 14, width: se(F.nine[1]) - se(F.nine[0]), height: 22 }),
            /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 12, x2: ne - 12, y1: 36, y2: 36 }),
            W.map((_, K) => /* @__PURE__ */ e("circle", { className: V("sd-fan__draw", K === W.length - 1 && "is-last"), cx: se(_), cy: 25, r: K === W.length - 1 ? 6 : 4 }, K)),
            ke(E, v, v, 5).map((_) => /* @__PURE__ */ e("text", { className: "sd-axis__label", x: se(_), y: 56, textAnchor: _ === E ? "start" : _ === v ? "end" : "middle", children: s(_) }, _))
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "One draw is one outcome that could happen. The last 10 stay as faint marks, so the spread builds up as you press. No timer: nothing moves unless you ask." })
        ] })
      ] }),
      children: [
        /* @__PURE__ */ a(Ie, { plotRef: O, label: o, onKeyDown: u, describedBy: m, children: [
          /* @__PURE__ */ a("svg", { width: A, height: R + j + 40, role: "img", "aria-label": `${o}. Measured to ${T[i]}, then a fan that widens to ${s(F.nine[0])}–${s(F.nine[1])} for 9 in 10 outcomes by ${z}.`, children: [
            /* @__PURE__ */ e(Pe, { chart: "FanChart", orient: "left", kind: "line", scale: l, ticks: f, format: s, at: P, grid: Y - P, skipZero: E > 0 ? d ?? `Starts at ${s(E)}` : void 0 }),
            /* @__PURE__ */ e("path", { className: "sd-fan__band9", d: C("nine") }),
            /* @__PURE__ */ e("path", { className: "sd-fan__band5", d: C("half") }),
            /* @__PURE__ */ e("path", { className: "sd-fan__mid", d: `M${x(i)} ${l(L[i])}L${M((_) => _.mid).join("L")}` }),
            W.length > 0 && /* @__PURE__ */ e("path", { className: "sd-fan__yours", d: `M${x(i)} ${l(L[i])}L${x(T.length - 1)} ${l(W[W.length - 1])}` }),
            /* @__PURE__ */ e("path", { className: "sd-fan__line", d: L.map((_, K) => `${K ? "L" : "M"}${x(K)} ${l(_)}`).join("") }),
            L.map((_, K) => /* @__PURE__ */ e("circle", { className: "sd-fan__dot", cx: x(K), cy: l(_), r: 4 }, K)),
            /* @__PURE__ */ e("line", { className: "sd-fan__today", x1: x(i), x2: x(i), y1: R - 8, y2: R + j }),
            /* @__PURE__ */ a("text", { className: "sd-fan__todaytext", x: x(i), y: R - 12, textAnchor: "middle", children: [
              "Today",
              H ? ` · ${H}` : ""
            ] }),
            [F.nine[1], F.mid, F.nine[0]].map((_) => /* @__PURE__ */ e("text", { className: "sd-ink", x: Y + 6, y: l(_) + 4.5, children: s(_) }, _)),
            T.map((_, K) => (A > 560 || K % 2 === 0 || K === T.length - 1) && !(t !== null && Math.abs(x(K) - x(t)) < Oa(T[t]) / 2 + 20) && /* @__PURE__ */ e("text", { className: "sd-axis__label", x: x(K), y: R + j + 22, textAnchor: "middle", children: _ }, _)),
            t !== null && /* @__PURE__ */ e(Ia, { x: x(t), top: R, bottom: R + j }),
            t !== null && /* @__PURE__ */ e(Fa, { x: x(t), y: R + j + 22, text: T[t] }),
            S && /* @__PURE__ */ a("g", { className: "sd-cscrub", "aria-hidden": "true", children: [
              /* @__PURE__ */ e("path", { className: "sd-fan__ends", d: `M${x(t) - 5} ${l(S.nine[1])}h10M${x(t) - 5} ${l(S.nine[0])}h10` }),
              /* @__PURE__ */ e("text", { className: "sd-cscrub__flag sd-fan__endflag", x: x(t) + (x(t) + 60 > Y ? -10 : 10), y: l(S.nine[1]) - 5, textAnchor: x(t) + 60 > Y ? "end" : "start", children: s(S.nine[1]) }),
              /* @__PURE__ */ e("text", { className: "sd-cscrub__flag sd-fan__endflag", x: x(t) + (x(t) + 60 > Y ? -10 : 10), y: l(S.nine[0]) + 16, textAnchor: x(t) + 60 > Y ? "end" : "start", children: s(S.nine[0]) })
            ] }),
            t !== null && /* @__PURE__ */ e(Wa, { flags: !0, bounds: [P, S ? x(t) : Y], points: [{ x: x(t), y: l(S ? S.mid : L[t]), flag: s(S ? S.mid : L[t]) }] }),
            /* @__PURE__ */ e("rect", { className: "sd-hitzone", x: P, y: R, width: Math.max(0, Y - P), height: j, ...D.zone })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-vh", id: m, role: n.spoken ? void 0 : "status", "aria-live": n.spoken ? void 0 : "polite", children: t !== null && !p ? G(t) : "" })
        ] }),
        /* @__PURE__ */ a("ul", { className: "sd-fan__key", "aria-label": "Key", children: [
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("span", { className: "sd-fan__sw sd-fan__sw--line", "aria-hidden": "true" }),
            "Measured"
          ] }),
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("span", { className: "sd-fan__sw sd-fan__sw--half", "aria-hidden": "true" }),
            "Half of outcomes"
          ] }),
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("span", { className: "sd-fan__sw sd-fan__sw--nine", "aria-hidden": "true" }),
            "9 in 10 outcomes"
          ] }),
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("span", { className: "sd-fan__sw sd-fan__sw--yours", "aria-hidden": "true" }),
            "Your draw"
          ] })
        ] })
      ]
    }
  );
}
function Nt({ title: o, items: c, unit: r, min: h = 0, max: b = 100, className: w }) {
  for (const m of c)
    m.lo <= m.best && m.best <= m.hi || q("IntervalCompare", `"${m.label}": the best guess must sit inside its range.`), (m.lo < h || m.hi > b) && q("IntervalCompare", `"${m.label}" runs off the ${h} to ${b} scale.`);
  const { tid: y, plotRef: J, width: T } = Le(0, "panel", 520, "interval"), [L, $] = ie(!0), N = (m) => r === "%" ? `${m}%` : `${m} ${r}`, v = fe([h, b], [90 + 8, T - 16]), d = c.length > 1 && c.every((m) => c.every((O) => m.lo <= O.hi && O.lo <= m.hi)), H = [...c].sort((m, O) => O.best - m.best), U = L ? `The dot is the best guess; the bar is where the true value probably sits. ${d ? `These bars overlap, so these figures do not show ${H[0].label} is better.` : `${H[0].label}'s bar sits clear of the others.`}` : `Points only hide how sure each guess is. ${H[0].label} looks ahead by ${N(Math.round((H[0].best - H[1].best) * 10) / 10)}; switch the ranges back on before reading anything into it.`;
  return /* @__PURE__ */ e(
    Se,
    {
      tid: y,
      title: o,
      example: !0,
      className: V("sd-interval", w),
      controls: /* @__PURE__ */ e($e, { label: "Show", value: L ? "r" : "p", onChange: (m) => $(m === "r"), options: [{ value: "r", label: "With ranges" }, { value: "p", label: "Points only" }] }),
      text: /* @__PURE__ */ e(ve, { columns: ["", "Best guess", "Likely range"], rows: c.map((m) => [m.label, N(m.best), `${N(m.lo)} to ${N(m.hi)}`]) }),
      after: /* @__PURE__ */ a("p", { className: "sd-chart__note", "aria-live": "polite", children: [
        /* @__PURE__ */ e("strong", { children: "How to read it:" }),
        " ",
        U
      ] }),
      children: /* @__PURE__ */ e("div", { ref: J, className: "sd-chart__plot", children: /* @__PURE__ */ a("svg", { width: T, height: c.length * 40 + (h > 0 ? 70 : 40), role: "img", "aria-label": `${o}: ${c.map((m) => `${m.label} best guess ${N(m.best)}, likely ${N(m.lo)} to ${N(m.hi)}`).join("; ")}.`, children: [
        c.map((m, O) => {
          const A = 20 + O * 40;
          return /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ e("text", { className: "sd-ink", x: 0, y: A + 4.5, children: m.label }),
            L && /* @__PURE__ */ e("rect", { className: "sd-fan__nine", x: v(m.lo), y: A - 8, width: v(m.hi) - v(m.lo), height: 16 }),
            /* @__PURE__ */ e("circle", { className: "sd-fan__dot", cx: v(m.best), cy: A, r: 6 }),
            /* @__PURE__ */ e("text", { className: "sd-ink", x: v(m.best), y: A - 12, textAnchor: "middle", children: N(m.best) })
          ] }, m.label);
        }),
        /* @__PURE__ */ e(Pe, { chart: "IntervalCompare", orient: "bottom", kind: "position", scale: v, ticks: ke(h, b, b, 4), format: N, at: c.length * 40 + 8, skipZero: h > 0 ? `Starts at ${N(h)}` : void 0 })
      ] }) })
    }
  );
}
const Be = (o) => o.kind === "count" ? o.max : o.levels.length - 1;
function ye(o, c) {
  var r, h;
  return o.kind === "count" ? `${c} ${c === 1 ? ((r = o.unit) == null ? void 0 : r[0]) ?? "" : ((h = o.unit) == null ? void 0 : h[1]) ?? ""}`.trim() : o.levels[c];
}
function at(o, c, r) {
  return c.every((h) => {
    const b = r[h.key], w = o.values[h.key];
    return b ? "bands" in b ? b.bands.includes(w) : w >= b.lo && w <= b.hi : !0;
  });
}
function kt({ title: o, subtitle: c, status: r, example: h, source: b, textEquivalent: w, showText: y, className: J, axes: T, items: L, item: $ }) {
  T.length < 2 && q("ParallelCoords", "parallel lines need at least two axes."), L.length < 2 && q("ParallelCoords", "one line has nothing to be compared with; show it as a list.");
  for (const n of T)
    n.kind === "count" && !(typeof n.max == "number" && n.max > 0) && q("ParallelCoords", `the count axis "${n.name}" needs a max above zero.`), n.kind !== "count" && !(n.levels && n.levels.length >= 2) && q("ParallelCoords", `the axis "${n.name}" needs at least two named ${n.kind === "bands" ? "bands" : "steps"}.`);
  for (const n of L) for (const t of T) {
    const p = n.values[t.key];
    (typeof p != "number" || !Number.isFinite(p)) && q("ParallelCoords", `"${n.label}" has no value for "${t.name}". Show a gap as a gap: leave the item out and say so.`), (p < 0 || p > Be(t) || t.kind !== "count" && !Number.isInteger(p)) && q("ParallelCoords", `"${n.label}" has ${p} for "${t.name}", which is off its ${t.kind === "count" ? `0 to ${t.max} scale` : "list of names"}.`);
  }
  const [N, E] = ie(T.map((n) => n.key)), [v, d] = ie(T[0].key), [H, U] = ie({}), m = N.map((n) => T.find((t) => t.key === n)), O = L.filter((n) => at(n, m, H)), A = L.filter((n) => !O.includes(n)), { tid: Q, rid: W, plotRef: ae, width: B, pick: I } = Le(O.length, "panel", 720, "par"), s = I.active === null ? null : O[I.active] ?? null, i = B < 560, P = T.find((n) => n.key === v), Y = (n) => H[n.key], R = (n, t) => {
    U({ ...H, [n]: t }), I.clear();
  }, j = N.filter((n) => H[n]), x = (n) => {
    const t = Y(n);
    return t ? "bands" in t ? `${n.name.toLowerCase()} ${t.bands.map((p) => n.levels[p]).join(" or ")}` : `${n.name.toLowerCase()} ${ye(n, t.lo)} to ${ye(n, t.hi)}` : "";
  }, l = `${O.length} of ${L.length} kept`, f = (n) => m.map((t) => ye(t, n.values[t.key])).join(" · "), M = 20, Z = (B - M - 150) / Math.max(1, m.length - 1), C = (n) => M + n * Z, F = 56, z = 300, ee = z + 30, ne = (n, t) => {
    const p = n.levels.length, u = (z - F - (p - 1) * 8) / p;
    return { y0: F + (p - 1 - t) * (u + 8), h: u };
  }, se = (n, t) => {
    if (n.kind === "bands") {
      const p = ne(n, t);
      return p.y0 + p.h / 2;
    }
    return z - t / Be(n) * (z - F);
  }, g = (n, t) => m.map((p, u) => `${u ? "L" : "M"}${C(u).toFixed(1)} ${(se(p, n.values[p.key]) + (p.kind === "count" ? 0 : (t % 5 - 2) * 2.5)).toFixed(1)}`).join(""), D = (n) => {
    const t = n.max, p = t <= 6 ? 1 : t <= 12 ? 3 : Math.ceil(t / 4), u = [];
    for (let S = 0; S <= t; S += p) u.push(S);
    return u[u.length - 1] !== t && u.push(t), u;
  }, G = P.kind === "bands" ? /* @__PURE__ */ e("div", { className: "sd-par__bands", role: "group", "aria-label": `Keep ${P.name.toLowerCase()} bands`, children: P.levels.map((n, t) => {
    const p = Y(P), u = !!p && "bands" in p && p.bands.includes(t);
    return /* @__PURE__ */ a("button", { type: "button", className: "sd-par__band", "aria-pressed": u, onClick: () => {
      const S = p && "bands" in p ? p.bands : [], _ = u ? S.filter((K) => K !== t) : [...S, t].sort((K, oe) => K - oe);
      R(P.key, _.length ? { bands: _ } : void 0);
    }, children: [
      u && /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "✓ " }),
      n
    ] }, n);
  }) }) : (() => {
    const n = Y(P), t = n && !("bands" in n) ? n.lo : 0, p = n && !("bands" in n) ? n.hi : Be(P), u = Array.from({ length: Be(P) + 1 }, (_, K) => K), S = (_, K) => R(P.key, _ === 0 && K === Be(P) ? void 0 : { lo: Math.min(_, K), hi: Math.max(_, K) });
    return /* @__PURE__ */ a("div", { className: "sd-par__range", children: [
      /* @__PURE__ */ a("label", { className: "sd-par__field", children: [
        "From",
        /* @__PURE__ */ e("select", { value: t, onChange: (_) => S(Number(_.target.value), p), children: u.map((_) => /* @__PURE__ */ e("option", { value: _, children: ye(P, _) }, _)) })
      ] }),
      /* @__PURE__ */ a("label", { className: "sd-par__field", children: [
        "To",
        /* @__PURE__ */ e("select", { value: p, onChange: (_) => S(t, Number(_.target.value)), children: u.map((_) => /* @__PURE__ */ e("option", { value: _, children: ye(P, _) }, _)) })
      ] })
    ] });
  })();
  return /* @__PURE__ */ e(
    Se,
    {
      tid: Q,
      title: o,
      subtitle: c,
      status: r,
      example: h,
      source: b,
      showText: y,
      className: V("sd-par", J),
      controls: /* @__PURE__ */ a(de, { children: [
        /* @__PURE__ */ e($e, { label: "Brush", value: v, onChange: (n) => d(n), options: m.map((n) => ({ value: n.key, label: n.name })) }),
        G,
        /* @__PURE__ */ a("button", { type: "button", className: "sd-v3__btn", disabled: N.indexOf(v) === 0, onClick: () => {
          const n = N.indexOf(v), t = [...N];
          [t[n - 1], t[n]] = [t[n], t[n - 1]], E(t);
        }, children: [
          "Move ",
          P.name.toLowerCase(),
          " left"
        ] }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", disabled: !j.length, onClick: () => {
          U({}), I.clear();
        }, children: "Clear all brushes" }),
        /* @__PURE__ */ e(Ue, { what: $[0], onPrev: I.prev, onNext: I.next, onClear: I.clear, canClear: I.active !== null })
      ] }),
      text: w ?? /* @__PURE__ */ e(
        ve,
        {
          caption: `${L.length} ${$[1]} · ${l}`,
          columns: [$[0][0].toUpperCase() + $[0].slice(1), ...m.map((n) => n.name), "Kept"],
          rows: L.map((n) => [n.label, ...m.map((t) => ye(t, n.values[t.key])), O.includes(n) ? "kept" : "not kept"])
        }
      ),
      after: /* @__PURE__ */ a(de, { children: [
        /* @__PURE__ */ a("p", { className: "sd-chart__note", "aria-live": "polite", children: [
          /* @__PURE__ */ a("strong", { children: [
            l,
            "."
          ] }),
          " ",
          j.length ? `Kept: ${m.filter((n) => H[n.key]).map(x).join("; ")}.` : "No brush yet: every line is kept."
        ] }),
        O.length === 0 && /* @__PURE__ */ a("p", { className: "sd-chart__note sd-par__empty", role: "status", children: [
          "No ",
          $[0],
          " passes every brush. Widen a range or clear the brushes."
        ] }),
        /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          m.filter((n) => n.kind === "bands").map((n) => n.name).join(" and ") || "No axis",
          " ",
          m.filter((n) => n.kind === "bands").length === 1 ? "is" : "are",
          " drawn as separate bands: they have no order, so up and down mean nothing there. Lines only compare neighbouring axes; move an axis to compare others."
        ] }),
        /* @__PURE__ */ e(xe, { mode: "panel", id: W, hint: `Pick a ${$[0]} to read its whole line.`, data: s ? { value: s.label, label: f(s), status: h ? "illustrative" : r, statusText: h ? "Example data" : void 0 } : null, pinned: I.pinned, onClose: I.clear })
      ] }),
      children: i ? /* @__PURE__ */ e("ol", { className: "sd-par__strips", "aria-label": `${$[1]} that are kept, as strips`, children: O.map((n, t) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ a("button", { type: "button", className: "sd-par__strip", "aria-pressed": I.active === t, onClick: () => I.pin(t), children: [
        /* @__PURE__ */ e("span", { className: "sd-par__stitle", children: n.label }),
        /* @__PURE__ */ e("span", { className: "sd-par__schips", children: m.map((p) => /* @__PURE__ */ e("span", { className: V("sd-par__chip", p.kind === "bands" && "is-band"), children: ye(p, n.values[p.key]) }, p.key)) })
      ] }) }, n.id)) }) : /* @__PURE__ */ e(Ie, { plotRef: ae, label: o, onKeyDown: I.onKeyDown, describedBy: W, children: /* @__PURE__ */ a("svg", { width: B, height: ee, role: "img", "aria-label": `${o}: ${L.length} ${$[1]} across ${m.map((n) => n.name).join(", ")}. ${l}.${s ? ` Picked: ${s.label}.` : ""}`, children: [
        A.map((n) => /* @__PURE__ */ e("path", { className: "sd-par__ghost", d: g(n, L.indexOf(n)), "data-id": n.id }, n.id)),
        O.map((n, t) => /* @__PURE__ */ e("path", { className: V("sd-par__kept", I.active === t && "is-on"), d: g(n, L.indexOf(n)), "data-id": n.id, ...Ke(I, t) }, n.id)),
        s && /* @__PURE__ */ e("path", { className: "sd-par__kept is-on", d: g(s, L.indexOf(s)), "aria-hidden": "true" }),
        m.map((n, t) => /* @__PURE__ */ a("g", { className: V("sd-par__axis", n.key === v && "is-act"), children: [
          /* @__PURE__ */ e("text", { className: "sd-par__aname", x: C(t) - 6, y: 22, children: n.name }),
          /* @__PURE__ */ e("text", { className: "sd-par__akind", x: C(t) - 6, y: 40, children: n.kind === "bands" ? "bands, no order" : n.kind === "count" ? "count, from 0" : "low to high" }),
          n.kind === "bands" ? n.levels.map((p, u) => {
            const S = ne(n, u), _ = Y(n), K = !!_ && "bands" in _ && _.bands.includes(u);
            return /* @__PURE__ */ a("g", { children: [
              /* @__PURE__ */ e("rect", { className: V("sd-par__bandbox", K && "is-on"), x: C(t) - 5, y: S.y0, width: 10, height: S.h }),
              /* @__PURE__ */ e("text", { className: "sd-par__tick", x: C(t) + 10, y: S.y0 + S.h / 2 + 4, children: p })
            ] }, p);
          }) : /* @__PURE__ */ a(de, { children: [
            /* @__PURE__ */ e("line", { className: "sd-par__line", x1: C(t), x2: C(t), y1: F, y2: z }),
            (n.kind === "count" ? D(n) : n.levels.map((p, u) => u)).map((p) => /* @__PURE__ */ a("g", { children: [
              /* @__PURE__ */ e("line", { className: "sd-par__line", x1: C(t) - 4, x2: C(t) + 4, y1: se(n, p), y2: se(n, p) }),
              /* @__PURE__ */ e("text", { className: "sd-par__tick", x: C(t) + 9, y: se(n, p) + 4, children: n.kind === "count" ? p : n.levels[p] })
            ] }, p)),
            (() => {
              const p = Y(n);
              return !p || "bands" in p ? null : /* @__PURE__ */ e("rect", { className: "sd-par__brush", x: C(t) - 8, y: se(n, p.hi) - 7, width: 16, height: se(n, p.lo) - se(n, p.hi) + 14 });
            })()
          ] })
        ] }, n.key))
      ] }) })
    }
  );
}
function Ma(o, c, r) {
  const h = (d, H) => d.side ?? (H < Math.ceil(o.length / 2) ? 0 : 1), b = o.filter((d, H) => h(d, H) === 0), w = o.filter((d, H) => h(d, H) === 1), y = Math.max(b.length, w.length, 1), J = Math.max(y * 104, c.length * 78) + 40, T = r / 2, L = Math.max(200, T - 240), $ = Math.min(r - 200, T + 240), N = (d, H) => 40 + (J - 80) * (d + 0.5) / Math.max(1, H), E = {};
  b.forEach((d, H) => {
    E[d.id] = { x: L, y: N(H, b.length), side: 0 };
  }), w.forEach((d, H) => {
    E[d.id] = { x: $, y: N(H, w.length), side: 1 };
  }), c.forEach((d, H) => {
    E[d.id] = { x: T, y: 30 + (J - 70) * H / Math.max(1, c.length - 1) };
  });
  const v = [...b.map((d) => d.id), ...c.map((d) => d.id), ...w.map((d) => d.id)];
  return { pos: E, H: J, mid: T, order: v };
}
function Ca(o, c) {
  const r = o.x + (o.x < c.x ? 9 : -9), h = (r + c.x) / 2;
  return { d: `M${r.toFixed(1)} ${o.y.toFixed(1)}C${h.toFixed(1)} ${o.y.toFixed(1)} ${h.toFixed(1)} ${c.y.toFixed(1)} ${c.x.toFixed(1)} ${c.y.toFixed(1)}`, cx: (r + c.x) / 2, cy: (o.y + c.y) / 2 };
}
function Sa(o, c, r, h) {
  (!c.length || !r.length) && q(o, "a network needs at least one finding and one idea.");
  const b = /* @__PURE__ */ new Set();
  for (const w of [...c.map((y) => y.id), ...r.map((y) => y.id)])
    b.has(w) && q(o, `the id "${w}" is used twice.`), b.add(w);
  for (const w of h)
    c.some((y) => y.id === w.finding) || q(o, `a link names the finding "${w.finding}", which is not drawn.`), r.some((y) => y.id === w.idea) || q(o, `a link names the idea "${w.idea}", which is not drawn.`);
}
function Mt({ title: o, findings: c, ideas: r, links: h, example: b = !0, className: w }) {
  Sa("NetworkGraph", c, r, h);
  const y = Ce(void 0, "net"), [J, T] = Oe(720), L = T < 560, [$, N] = ie(null), E = $ ?? (L ? "list" : "graph"), v = Math.max(560, T), d = Ma(c, r, v), H = xa(d.order.length), U = H.active === null ? null : d.order[H.active], m = (s) => c.find((i) => i.id === s) ?? r.find((i) => i.id === s), O = (s) => r.some((i) => i.id === s), A = (s) => h.filter((i) => i.idea === s).length, Q = (s) => h.filter((i) => i.finding === s || i.idea === s).map((i) => i.finding === s ? i.idea : i.finding), W = (s) => !U || s === U || Q(U).includes(s), ae = (s) => 7.5 * Math.sqrt(Math.max(1, s)), B = (s) => s === "sourced" ? "sourced" : "our reading";
  let I;
  if (!U) I = `${c.length} findings, ${r.length} shared ideas, ${h.length} links (${h.filter((s) => s.status === "sourced").length} sourced, ${h.filter((s) => s.status === "reading").length} our reading). Pick an idea to see what rests on it.`;
  else if (O(U)) {
    const s = h.filter((i) => i.idea === U);
    I = `${s.length} ${s.length === 1 ? "finding rests" : "findings rest"} on “${m(U).name}”: ${s.map((i) => `${m(i.finding).short} (${B(i.status)})`).join("; ")}. If this idea is weak, ${s.length === 1 ? "this needs" : "these need"} another look.`;
  } else {
    const s = h.filter((i) => i.finding === U);
    I = `“${m(U).title}” rests on ${s.length} ${s.length === 1 ? "idea" : "ideas"}: ${s.map((i) => `${m(i.idea).name} (${B(i.status)})`).join("; ") || "none yet"}.`;
  }
  return /* @__PURE__ */ a("section", { className: V("sd-ig sd-v3", w), "aria-labelledby": y, ref: J, children: [
    /* @__PURE__ */ a("div", { className: "sd-v3__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-v3__title", id: y, children: o }),
      b && /* @__PURE__ */ e(Me, { kind: "illustrative", children: "Example links" })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-chart__controls", children: [
      /* @__PURE__ */ e($e, { label: "View", value: E, onChange: (s) => N(s), options: [{ value: "graph", label: "Graph" }, { value: "list", label: "List" }] }),
      E === "graph" && /* @__PURE__ */ e(Ue, { what: "node", onPrev: H.prev, onNext: H.next, onClear: H.clear, canClear: H.active !== null })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-v3__readout", id: `${y}-ro`, "aria-live": "polite", children: I }),
    E === "graph" ? /* @__PURE__ */ e("div", { className: "sd-v3__plot", tabIndex: 0, role: "group", "aria-label": `${o}. Arrow keys move between findings and ideas, Enter picks, Escape clears.`, "aria-describedby": `${y}-ro`, onKeyDown: H.onKeyDown, children: /* @__PURE__ */ a("svg", { width: v, height: d.H, role: "img", "aria-label": `${o}: ${c.length} findings and ${r.length} ideas joined by ${h.length} links.`, children: [
      h.map((s, i) => {
        const P = Ca(d.pos[s.finding], d.pos[s.idea]), Y = !!U && (s.finding === U || s.idea === U);
        return /* @__PURE__ */ e("path", { className: V("sd-ig__link", `is-${s.status}`, Y && "is-hot", U && !Y && "is-faded"), d: P.d, "data-link": `${s.finding}-${s.idea}` }, i);
      }),
      r.map((s) => {
        const i = d.pos[s.id], P = d.order.indexOf(s.id);
        return /* @__PURE__ */ a("g", { className: V("sd-ig__node", U === s.id && "is-on", !W(s.id) && "is-faded"), onClick: () => H.pin(P), "data-node": s.id, children: [
          /* @__PURE__ */ e("circle", { className: "sd-ig__hit", cx: i.x, cy: i.y, r: 22 }),
          /* @__PURE__ */ e("circle", { className: "sd-ig__disc", cx: i.x, cy: i.y, r: ae(A(s.id)) }),
          /* @__PURE__ */ a("text", { className: "sd-ig__label", x: i.x, y: i.y + ae(A(s.id)) + 16, textAnchor: "middle", children: [
            s.name,
            " · ",
            A(s.id)
          ] })
        ] }, s.id);
      }),
      c.map((s) => {
        const i = d.pos[s.id], P = d.order.indexOf(s.id), Y = i.side === 0;
        return /* @__PURE__ */ a("g", { className: V("sd-ig__node", U === s.id && "is-on", !W(s.id) && "is-faded"), onClick: () => H.pin(P), "data-node": s.id, children: [
          /* @__PURE__ */ e("rect", { className: "sd-ig__hit", x: i.x - 22, y: i.y - 22, width: 44, height: 44 }),
          /* @__PURE__ */ e("rect", { className: "sd-ig__square", x: i.x - 9, y: i.y - 9, width: 18, height: 18 }),
          /* @__PURE__ */ e("text", { className: "sd-ig__label", x: Y ? i.x - 16 : i.x + 16, y: i.y + 5, textAnchor: Y ? "end" : "start", children: s.short })
        ] }, s.id);
      })
    ] }) }) : /* @__PURE__ */ e("ul", { className: "sd-ig__list", "aria-label": `${o}, as a list by idea`, children: r.map((s) => {
      const i = h.filter((P) => P.idea === s.id);
      return /* @__PURE__ */ a("li", { className: "sd-v3__box", children: [
        /* @__PURE__ */ a("strong", { children: [
          s.name,
          " · ",
          i.length,
          " ",
          i.length === 1 ? "finding" : "findings"
        ] }),
        /* @__PURE__ */ e("ul", { children: i.map((P) => /* @__PURE__ */ a("li", { children: [
          m(P.finding).title,
          " ",
          /* @__PURE__ */ a("span", { className: "sd-ig__lstatus", children: [
            "(",
            B(P.status),
            ")"
          ] })
        ] }, P.finding)) }),
        !i.length && /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Nothing rests on it yet." })
      ] }, s.id);
    }) }),
    /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 18, height: 18, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-ig__square", x: 1, y: 1, width: 16, height: 16 }) }),
        "Finding, in its own wording"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 22, height: 22, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-ig__disc", cx: 11, cy: 11, r: 9 }) }),
        "Shared idea; area grows with findings held"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-ig__link is-sourced", d: "M1 5H33" }) }),
        "Rests on, sourced"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-ig__link is-reading", d: "M1 5H33" }) }),
        "Rests on, our reading"
      ] })
    ] })
  ] });
}
function He(o, c) {
  return o.from > c || o.until !== void 0 && c > o.until ? null : o.until === c ? "ghost" : o.from === c ? "new" : o.checked !== void 0 && o.checked <= c ? "sourced" : "reading";
}
function _a(o, c) {
  const r = o.filter((y) => y.from === c), h = o.filter((y) => y.until === c), b = o.filter((y) => y.checked === c && y.from !== c), w = o.filter((y) => {
    const J = He(y, c);
    return J === "sourced" || J === "reading";
  }).filter((y) => !b.includes(y));
  return { added: r, removed: h, checked: b, same: w };
}
function Ct({ title: o, findings: c, ideas: r, months: h, monthsLong: b, links: w, initialMonth: y, example: J = !0, className: T }) {
  Sa("NetworkOverTime", c, r, w), h.length < 2 && q("NetworkOverTime", "a network over time needs at least two months.");
  for (const l of w) {
    const f = `${l.finding} → ${l.idea}`, M = (Z) => Number.isInteger(Z) && Z >= 0 && Z < h.length;
    M(l.from) || q("NetworkOverTime", `${f}: the month it was added (${l.from}) is not one of the ${h.length} months.`), l.until !== void 0 && (!M(l.until) || l.until <= l.from) && q("NetworkOverTime", `${f}: it must be removed in a later month than it was added.`), l.checked !== void 0 && (!M(l.checked) || l.checked < l.from || l.until !== void 0 && l.checked >= l.until) && q("NetworkOverTime", `${f}: it can only be checked while it is drawn.`);
  }
  const L = b ?? h, $ = Ce(void 0, "nt"), [N, E] = Oe(720), v = E < 560, [d, H] = ie(y ?? h.length - 1), [U, m] = ie("one"), O = Math.max(560, Math.min(E, 760)), A = Ma(c, r, O), Q = xa(A.order.length), W = Q.active === null ? null : A.order[Q.active], ae = (l) => w.filter((f) => {
    const M = He(f, l);
    return M && M !== "ghost";
  }), B = (l, f) => ae(f).some((M) => M.finding === l || M.idea === l), I = (l) => !W || l === W || ae(d).some((f) => f.finding === W && f.idea === l || f.idea === W && f.finding === l), s = (l) => {
    var f;
    return ((f = c.find((M) => M.id === l)) == null ? void 0 : f.short) ?? r.find((M) => M.id === l).name;
  }, i = _a(w, d), P = (l) => `${s(l.finding)} → ${s(l.idea)}`, Y = `${ae(d).length} links in ${L[d]}: ${i.added.length} new, ${i.removed.length} removed, ${i.checked.length} checked this month`, R = 12, j = (l, f, M) => {
    const Z = (C) => ({ x: A.pos[C].x * f, y: A.pos[C].y * f });
    return /* @__PURE__ */ a(de, { children: [
      w.map((C, F) => {
        const z = He(C, l);
        if (!z) return null;
        const ee = Ca(Z(C.finding), Z(C.idea)), ne = M && !!W && (C.finding === W || C.idea === W), se = z === "ghost" ? "ghost" : C.checked !== void 0 && C.checked <= l ? "sourced" : "reading";
        return /* @__PURE__ */ a("g", { "data-link": `${C.finding}-${C.idea}`, "data-state": z, "data-checked": C.checked === l && z !== "ghost" ? "yes" : void 0, children: [
          /* @__PURE__ */ e("path", { className: V("sd-ig__link", `is-${se}`, z === "new" && "is-new", ne && "is-hot", M && W && !ne && "is-faded"), d: ee.d }),
          M && z === "new" && /* @__PURE__ */ e("path", { className: "sd-ig__mark", d: `M${ee.cx} ${ee.cy - 6}L${ee.cx + 6} ${ee.cy}L${ee.cx} ${ee.cy + 6}L${ee.cx - 6} ${ee.cy}Z` }),
          M && z === "ghost" && /* @__PURE__ */ e("path", { className: "sd-ig__ghostx", d: `M${ee.cx - 4} ${ee.cy - 4}l8 8M${ee.cx + 4} ${ee.cy - 4}l-8 8` }),
          M && C.checked === l && z !== "ghost" && /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ e("circle", { className: "sd-ig__check", cx: ee.cx + (z === "new" ? 14 : 0), cy: ee.cy, r: 7 }),
            /* @__PURE__ */ e("path", { className: "sd-ig__tickmark", d: `M${ee.cx + (z === "new" ? 14 : 0) - 3.5} ${ee.cy}l2.5 2.5 4.5-5` })
          ] })
        ] }, F);
      }),
      r.map((C) => {
        const F = Z(C.id), z = A.order.indexOf(C.id);
        return /* @__PURE__ */ a("g", { className: V("sd-ig__node", M && W === C.id && "is-on", M && !I(C.id) && "is-faded", !B(C.id, l) && "is-empty"), onClick: M ? () => Q.pin(z) : void 0, "data-node": C.id, children: [
          M && /* @__PURE__ */ e("circle", { className: "sd-ig__hit", cx: F.x, cy: F.y, r: 22 }),
          /* @__PURE__ */ e("circle", { className: "sd-ig__disc", cx: F.x, cy: F.y, r: M ? R : Math.max(3, R * f) }),
          M && /* @__PURE__ */ e("text", { className: "sd-ig__label", x: F.x, y: F.y + R + 16, textAnchor: "middle", children: C.name })
        ] }, C.id);
      }),
      c.map((C) => {
        const F = Z(C.id), z = A.order.indexOf(C.id), ee = A.pos[C.id].side === 0, ne = M ? 9 : Math.max(3, 9 * f);
        return /* @__PURE__ */ a("g", { className: V("sd-ig__node", M && W === C.id && "is-on", M && !I(C.id) && "is-faded", !B(C.id, l) && "is-empty"), onClick: M ? () => Q.pin(z) : void 0, "data-node": C.id, children: [
          M && /* @__PURE__ */ e("rect", { className: "sd-ig__hit", x: F.x - 22, y: F.y - 22, width: 44, height: 44 }),
          /* @__PURE__ */ e("rect", { className: "sd-ig__square", x: F.x - ne, y: F.y - ne, width: 2 * ne, height: 2 * ne }),
          M && /* @__PURE__ */ e("text", { className: "sd-ig__label", x: ee ? F.x - 16 : F.x + 16, y: F.y + 5, textAnchor: ee ? "end" : "start", children: C.short })
        ] }, C.id);
      })
    ] });
  }, x = /* @__PURE__ */ a("div", { className: "sd-v3__box", children: [
    /* @__PURE__ */ a("p", { className: "sd-v3__kicker", children: [
      "What changed in ",
      L[d]
    ] }),
    /* @__PURE__ */ a("ul", { className: "sd-ntime__changes", children: [
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("strong", { children: [
          "New (",
          i.added.length,
          ")"
        ] }),
        " ",
        i.added.map(P).join("; ") || "none"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("strong", { children: [
          "Removed, shown as a ghost this month only (",
          i.removed.length,
          ")"
        ] }),
        " ",
        i.removed.map(P).join("; ") || "none"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("strong", { children: [
          "Checked this month, now sourced (",
          i.checked.length,
          ")"
        ] }),
        " ",
        i.checked.map(P).join("; ") || "none"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("strong", { children: [
          "Did not change (",
          i.same.length,
          ")"
        ] }),
        " ",
        i.same.length ? `${i.same.filter((l) => He(l, d) === "sourced").length} sourced, ${i.same.filter((l) => He(l, d) === "reading").length} our reading` : "none"
      ] })
    ] })
  ] });
  return /* @__PURE__ */ a("section", { className: V("sd-ntime sd-v3", T), "aria-labelledby": $, ref: N, children: [
    /* @__PURE__ */ a("div", { className: "sd-v3__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-v3__title", id: $, children: o }),
      J && /* @__PURE__ */ e(Me, { kind: "illustrative", children: "Example links and months" })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-chart__controls", children: [
      !v && /* @__PURE__ */ e($e, { label: "Layout", value: U, onChange: (l) => m(l), options: [{ value: "one", label: "One month" }, { value: "small", label: "Small multiples" }] }),
      /* @__PURE__ */ a("div", { className: "sd-v3__row", role: "group", "aria-label": "Month", children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", disabled: d === 0, onClick: () => H(d - 1), children: "Previous month" }),
        /* @__PURE__ */ a("p", { className: "sd-v3__readout", "aria-live": "polite", children: [
          /* @__PURE__ */ e("strong", { children: L[d] }),
          " · ",
          d + 1,
          " of ",
          h.length
        ] }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", disabled: d === h.length - 1, onClick: () => H(d + 1), children: "Next month" })
      ] }),
      !v && U === "one" && /* @__PURE__ */ e(Ue, { what: "node", onPrev: Q.prev, onNext: Q.next, onClear: Q.clear, canClear: Q.active !== null })
    ] }),
    /* @__PURE__ */ a("p", { className: "sd-v3__readout", id: `${$}-ro`, "aria-live": "polite", children: [
      Y,
      ".",
      W ? ` Picked: ${s(W)}, with ${ae(d).filter((l) => l.finding === W || l.idea === W).length} links this month.` : ""
    ] }),
    v ? x : U === "one" ? /* @__PURE__ */ a("div", { className: "sd-v3__body", children: [
      /* @__PURE__ */ e("div", { className: "sd-v3__plot", tabIndex: 0, role: "group", "aria-label": `${o}, ${L[d]}. Arrow keys move between findings and ideas, Enter picks, Escape clears.`, "aria-describedby": `${$}-ro`, onKeyDown: Q.onKeyDown, children: /* @__PURE__ */ e("svg", { width: O, height: A.H, role: "img", "aria-label": `${o}, ${L[d]}: ${Y}.`, children: j(d, 1, !0) }) }),
      /* @__PURE__ */ a("div", { className: "sd-v3__side", children: [
        x,
        /* @__PURE__ */ a("div", { className: "sd-v3__box", children: [
          /* @__PURE__ */ e("p", { className: "sd-v3__kicker", children: "Stability rule" }),
          /* @__PURE__ */ e("p", { className: "sd-chart__note", children: "Places are fixed for the whole period. A node with no links this month stays in place, drawn as a dashed outline; disc size is fixed too." })
        ] })
      ] })
    ] }) : /* @__PURE__ */ a(de, { children: [
      /* @__PURE__ */ e("ol", { className: "sd-ntime__smalls", "aria-label": "Every month, nodes in the same places", children: h.map((l, f) => {
        const M = _a(w, f);
        return /* @__PURE__ */ e("li", { children: /* @__PURE__ */ a("button", { type: "button", className: "sd-ntime__small", "aria-pressed": f === d, onClick: () => {
          H(f), m("one");
        }, children: [
          /* @__PURE__ */ a("span", { children: [
            L[f],
            " · ",
            ae(f).length,
            " links",
            M.added.length ? `, ${M.added.length} new` : "",
            M.removed.length ? `, ${M.removed.length} removed` : ""
          ] }),
          /* @__PURE__ */ e("svg", { width: O * 0.25, height: A.H * 0.25, "aria-hidden": "true", focusable: "false", children: j(f, 0.25, !1) })
        ] }) }, l);
      }) }),
      /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Every month at once, nodes in the same places, new links in rust and ghosts faint. Small multiples suit spotting when something changed; pick a month to read what changed." })
    ] }),
    /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-ig__link is-sourced", d: "M1 5H33" }) }),
        "Sourced"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-ig__link is-reading", d: "M1 5H33" }) }),
        "Our reading"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("svg", { width: 34, height: 14, "aria-hidden": "true", focusable: "false", children: [
          /* @__PURE__ */ e("path", { className: "sd-ig__link is-reading is-new", d: "M1 7H33" }),
          /* @__PURE__ */ e("path", { className: "sd-ig__mark", d: "M17 1L23 7L17 13L11 7Z" })
        ] }),
        "New this month"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("svg", { width: 34, height: 16, "aria-hidden": "true", focusable: "false", children: [
          /* @__PURE__ */ e("path", { className: "sd-ig__link is-sourced", d: "M1 8H33" }),
          /* @__PURE__ */ e("circle", { className: "sd-ig__check", cx: 17, cy: 8, r: 7 }),
          /* @__PURE__ */ e("path", { className: "sd-ig__tickmark", d: "M13.5 8l2.5 2.5 4.5-5" })
        ] }),
        "Checked this month"
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("svg", { width: 34, height: 14, "aria-hidden": "true", focusable: "false", children: [
          /* @__PURE__ */ e("path", { className: "sd-ig__link is-ghost", d: "M1 7H33" }),
          /* @__PURE__ */ e("path", { className: "sd-ig__ghostx", d: "M13 3l8 8M21 3l-8 8" })
        ] }),
        "Removed (ghost, one step)"
      ] })
    ] })
  ] });
}
const St = va(function({ label: c, states: r, activeId: h, visitedIds: b, lastTrigger: w, transitionMs: y, onSelectState: J, className: T }, L) {
  const $ = Za.strip, N = r.findIndex((d) => d.id === h), E = N >= 0 ? r[N] : void 0, v = new Set(b ?? (N > 0 ? r.slice(0, N).map((d) => d.id) : []));
  return /* @__PURE__ */ a("div", { ref: L, className: V("sd-sms", T), role: "region", "aria-label": c, children: [
    /* @__PURE__ */ a("div", { className: "sd-sms__head", children: [
      /* @__PURE__ */ e("h3", { className: "sd-sms__title", children: c }),
      /* @__PURE__ */ a("div", { className: "sd-sms__telemetry", children: [
        E && /* @__PURE__ */ e(Na, { kind: "current", children: E.label }),
        w && /* @__PURE__ */ a("span", { children: [
          $.lastTrigger,
          ": ",
          /* @__PURE__ */ e("strong", { children: w })
        ] }),
        y !== void 0 && /* @__PURE__ */ a("span", { children: [
          $.transitionLatency,
          ": ",
          /* @__PURE__ */ a("strong", { children: [
            y,
            " ms"
          ] })
        ] })
      ] })
    ] }),
    /* @__PURE__ */ e("ol", { className: "sd-sms__list", children: r.map((d, H) => {
      const U = d.id === h, m = !U && v.has(d.id), O = V("sd-sms__step", U && "is-active", m && "is-visited"), A = /* @__PURE__ */ a(de, { children: [
        m ? /* @__PURE__ */ e(Ne, { name: "check", size: 14, strokeWidth: 2.4 }) : /* @__PURE__ */ e("span", { className: "sd-sms__dot", "aria-hidden": "true" }),
        /* @__PURE__ */ e("span", { children: d.label })
      ] });
      return /* @__PURE__ */ a("li", { className: "sd-sms__item", children: [
        J ? /* @__PURE__ */ e(
          "button",
          {
            type: "button",
            className: O,
            "aria-current": U ? "step" : void 0,
            onClick: () => J(d.id),
            children: A
          }
        ) : /* @__PURE__ */ e("span", { className: O, "aria-current": U ? "step" : void 0, children: A }),
        H < r.length - 1 && /* @__PURE__ */ e("span", { className: "sd-sms__arrow", "aria-hidden": "true", children: /* @__PURE__ */ e(Ne, { name: "arrowRight", size: 14, strokeWidth: 2 }) })
      ] }, d.id);
    }) }),
    E && /* @__PURE__ */ e("p", { className: "sd-vh", role: "status", "aria-live": "polite", children: $.announced(E.label, w, y) })
  ] });
}), fa = ["is-s1", "is-s2", "is-s3", "is-s4", "is-s5", "is-other"];
function tt(o) {
  return fa[Math.min(o, fa.length - 1)];
}
const At = va(function({ title: c, subtitle: r, stages: h, slaMs: b, maxMs: w, status: y = "public", source: J, showText: T, className: L }, $) {
  const N = Ce(void 0, "lwf"), [E, v] = ie(0);
  ue("LatencyWaterfallBar", b, "slaMs"), h.forEach((x) => ue("LatencyWaterfallBar", x.ms, x.label));
  const d = h.reduce((x, l) => x + Math.max(0, l.ms), 0), H = Math.max(w ?? Math.ceil(Math.max(d, b, 1) * 1.12), d, b, 1), U = d > b, m = 560, O = 12, A = m - O * 2, Q = 26, W = 30, ae = (x) => O + x / H * A;
  let B = 0;
  const I = h.map((x, l) => {
    const f = Math.max(0, x.ms), M = ae(B), Z = f / H * A;
    B += f;
    const C = d > 0 ? Math.round(f / d * 100) : 0;
    return { stage: x, index: l, x: M, w: Z, pct: C, slot: tt(l) };
  }), s = ae(b), i = h.length > 0 ? Math.min(E, h.length - 1) : -1, P = i >= 0 ? I[i] : void 0, Y = (x, l) => {
    x.key === "ArrowRight" ? (x.preventDefault(), v((l + 1) % h.length)) : x.key === "ArrowLeft" && (x.preventDefault(), v((l - 1 + h.length) % h.length));
  }, R = U ? he.overBudget(d, b) : he.withinBudget(d, b), j = /* @__PURE__ */ e(
    ve,
    {
      caption: `${c} — ${R}`,
      columns: [he.stageColumn, he.msColumn, he.shareColumn, he.noteColumn],
      rows: [
        ...I.map((x) => [x.stage.label, `${x.stage.ms} ms`, `${x.pct}%`, x.stage.note ?? "—"]),
        [he.totalLabel, `${d} ms`, "100%", he.slaLabel(b)]
      ]
    }
  );
  return /* @__PURE__ */ e("div", { ref: $, className: V("sd-lwf", L), children: /* @__PURE__ */ a(
    Se,
    {
      tid: N,
      title: c,
      subtitle: r,
      status: y,
      source: J,
      showText: T,
      text: j,
      children: [
        /* @__PURE__ */ a("div", { className: "sd-lwf__summary", children: [
          /* @__PURE__ */ e("p", { className: V("sd-lwf__verdict", U && "is-over"), children: R }),
          /* @__PURE__ */ e(Na, { kind: U ? "hold" : "current", children: he.slaLabel(b) })
        ] }),
        /* @__PURE__ */ a(
          "svg",
          {
            className: "sd-lwf__svg",
            viewBox: `0 0 ${m} 82`,
            role: "img",
            "aria-label": `${c}. ${R}`,
            children: [
              /* @__PURE__ */ e("rect", { className: "sd-lwf__track", x: O, y: Q, width: A, height: W, rx: "4" }),
              I.map((x) => /* @__PURE__ */ e(
                "rect",
                {
                  className: V("sd-lwf__seg", x.slot, i === x.index && "is-picked"),
                  x: x.x,
                  y: Q,
                  width: Math.max(x.w, x.stage.ms > 0 ? 2 : 0),
                  height: W,
                  onClick: () => v(x.index)
                },
                x.stage.id
              )),
              /* @__PURE__ */ e("line", { className: V("sd-lwf__sla", U && "is-over"), x1: s, x2: s, y1: 14, y2: Q + W + 8 }),
              /* @__PURE__ */ e(
                "text",
                {
                  className: V("sd-lwf__sla-text", U && "is-over"),
                  x: Math.min(s, m - 86),
                  y: 12,
                  textAnchor: s > m - 100 ? "end" : "middle",
                  children: he.slaLabel(b)
                }
              ),
              /* @__PURE__ */ e("text", { className: "sd-lwf__tick", x: O, y: Q + W + 22, textAnchor: "start", children: "0 ms" }),
              /* @__PURE__ */ a("text", { className: "sd-lwf__tick", x: O + A, y: Q + W + 22, textAnchor: "end", children: [
                H,
                " ms"
              ] })
            ]
          }
        ),
        I.length > 0 && /* @__PURE__ */ e("div", { className: "sd-lwf__chips", role: "group", "aria-label": c, children: I.map((x) => /* @__PURE__ */ a(
          "button",
          {
            type: "button",
            className: "sd-lwf__chip",
            "aria-pressed": i === x.index,
            onClick: () => v(x.index),
            onKeyDown: (l) => Y(l, x.index),
            children: [
              /* @__PURE__ */ e("span", { className: V("sd-lwf__swatch", x.slot), "aria-hidden": "true" }),
              /* @__PURE__ */ a("span", { children: [
                x.stage.label,
                ": ",
                x.stage.ms,
                " ms"
              ] })
            ]
          },
          x.stage.id
        )) }),
        /* @__PURE__ */ e("p", { className: "sd-lwf__readout", role: "status", "aria-live": "polite", children: P ? /* @__PURE__ */ a(de, { children: [
          /* @__PURE__ */ e("strong", { children: P.stage.label }),
          he.stageShare(P.stage.ms, P.pct),
          P.stage.note ? ` · ${P.stage.note}` : ""
        ] }) : he.selectStage })
      ]
    }
  ) });
});
export {
  ft as B,
  xt as C,
  vt as D,
  yt as F,
  Nt as I,
  At as L,
  Mt as N,
  kt as P,
  wt as R,
  $t as S,
  bt as a,
  Ct as b,
  St as c,
  ye as d,
  Ma as e,
  ga as f,
  et as g,
  Ja as h,
  He as l,
  _a as m,
  at as p,
  Qa as r,
  ka as s
};
//# sourceMappingURL=LatencyWaterfallBar-zMkt4vfN.js.map
