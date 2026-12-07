import { jsxs as s, Fragment as Z, jsx as e } from "react/jsx-runtime";
import { useState as P } from "react";
import { S as V } from "./Status-CWRjdk7G.js";
import { u as X, c as b } from "./utils-DHSPp2Zo.js";
import { r as G, u as ee } from "./core-BxmGU17i.js";
import { S as J } from "./parts-DyFCF6pI.js";
import "./creative-B1PyD4h8.js";
import { I as se } from "./IconButton-D1ZMSfvC.js";
import { I as Q } from "./icons-CT_oB0DN.js";
import { B as ae } from "./Button-CeTM4X5b.js";
const ue = {
  /** The four drawn forms. */
  forms: { inline: "Inline", compact: "Compact", card: "Card", phone: "Phone" },
  /** One label for what the claim does not establish (replaces "Does not establish" on new boards). */
  doesNotShow: "Does not show",
  /** One label for the evidence that would move it. */
  wouldChange: "What would change it",
  source: "Source",
  missing: "Missing",
  fingerprint: "Fingerprint",
  /** The date the claim holds for. */
  asOf: (u) => `As of ${u}`,
  /** Past the surface's threshold: after the As of date. */
  stale: "may be out of date",
  withdrawn: (u) => `Withdrawn ${u}`,
  locked: (u) => `Locked ${u}`,
  cannotChange: "cannot be changed",
  dontAgree: "Don't agree",
  neither: "Neither is drawn as the answer.",
  /** The Missing slot when no gap is known. */
  noneMissing: "None found",
  /** Folded gap counts on the compact form: "2 not checked". */
  gapFold: (u, n) => `${u} ${n}`,
  /** The vocabulary each "how sure" slot is in, named as its label. */
  sureVocab: { figure: "How sure", sizing: "How measured", ladder: "Rung reached", finance: "Claim status", exists: "What runs" },
  /** The compact form's fold button and the inline form's open button. */
  more: "Does not show and what would change it",
  open: (u, n) => `${u} · ${n}: open its evidence`,
  close: "Close the evidence",
  loading: "Loading the evidence"
}, Y = { lead: "Lead", support: "Support", background: "Background" };
function Ne({ headline: u, status: n, facts: h, lenses: y, value: F, onChange: R, layout: M = "stack", aside: I, className: D }) {
  for (const a of y) {
    for (const d of h) a.weights[d.id] || G("FindingLenses", `the ${a.name} lens does not weigh ${d.id}; every lens uses every fact.`);
    for (const d of [...Object.keys(a.weights), ...Object.keys(a.notes ?? {})]) h.some((v) => v.id === d) || G("FindingLenses", `the ${a.name} lens names ${d}, which is not one of the facts: a lens never adds a fact.`);
  }
  const w = X(void 0, "lens"), [O, T] = P(y[0].id), A = F ?? O, W = (a) => {
    T(a), R == null || R(a);
  }, [L, g] = ee(700), x = g < 520, m = y.find((a) => a.id === A) ?? y[0], _ = { lead: 0, support: 1, background: 2 }, r = h.map((a, d) => {
    var v;
    return { ...a, k: d, w: m.weights[a.id], note: (v = m.notes) == null ? void 0 : v[a.id] };
  }).sort((a, d) => _[a.w] - _[d.w] || a.k - d.k), f = r.filter((a) => a.w === "lead"), H = r.filter((a) => a.w !== "lead"), p = (a) => /* @__PURE__ */ s("li", { className: b("sd-lens__fact", `is-${a.w}`), children: [
    /* @__PURE__ */ e("span", { className: "sd-lens__id", children: a.id }),
    /* @__PURE__ */ e("span", { className: "sd-lens__text", children: a.text }),
    /* @__PURE__ */ e("span", { className: "sd-lens__w", children: Y[a.w] }),
    a.note && /* @__PURE__ */ e("span", { className: "sd-lens__note", children: a.note })
  ] }, a.id);
  return M === "side" && g >= 640 ? /* @__PURE__ */ s("section", { ref: L, className: b("sd-lens sd-lens--side", D), "aria-labelledby": `${w}-h`, children: [
    /* @__PURE__ */ s("div", { className: "sd-lens__cols", children: [
      /* @__PURE__ */ s("div", { className: "sd-lens__side", children: [
        /* @__PURE__ */ e("p", { className: "sd-lens__k", id: `${w}-pick`, children: "Read it as" }),
        /* @__PURE__ */ e("div", { className: "sd-lens__picks", role: "group", "aria-labelledby": `${w}-pick`, children: y.map((a) => /* @__PURE__ */ s("button", { type: "button", className: "sd-lens__pick", "aria-pressed": a.id === m.id, onClick: () => W(a.id), children: [
          /* @__PURE__ */ e("span", { className: "sd-lens__disc", "aria-hidden": "true", children: a.icon && /* @__PURE__ */ e("svg", { width: "20", height: "20", viewBox: "0 0 24 24", children: /* @__PURE__ */ e("path", { d: a.icon }) }) }),
          /* @__PURE__ */ s("span", { className: "sd-lens__pt", children: [
            /* @__PURE__ */ e("span", { className: "sd-lens__pn", children: a.name }),
            /* @__PURE__ */ e("span", { className: "sd-lens__ps", children: a.sub })
          ] })
        ] }, a.id)) }),
        /* @__PURE__ */ s("div", { className: "sd-lens__finding", children: [
          /* @__PURE__ */ e("p", { className: "sd-lens__k", children: "The finding" }),
          /* @__PURE__ */ e("h3", { className: "sd-lens__fh", id: `${w}-h`, children: u }),
          /* @__PURE__ */ e("span", { children: /* @__PURE__ */ e(V, { kind: n }) })
        ] })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-lens__panel is-side", "aria-live": "polite", "aria-label": `${m.name} lens`, role: "region", children: [
        /* @__PURE__ */ s("p", { className: "sd-lens__lh", children: [
          /* @__PURE__ */ s("span", { className: "sd-lens__k is-rust", children: [
            m.name,
            " lens"
          ] }),
          /* @__PURE__ */ e(V, { kind: "reading" })
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-lens__q", children: m.q }),
        /* @__PURE__ */ e("p", { className: "sd-lens__frame", children: m.frame }),
        /* @__PURE__ */ e("ol", { className: "sd-lens__facts", children: r.map(p) })
      ] }),
      I && /* @__PURE__ */ e("div", { className: "sd-lens__aside", children: I })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-lens__ledger is-chips", children: [
      /* @__PURE__ */ s("p", { className: "sd-lens__k", children: [
        "Fact ledger · ",
        m.name
      ] }),
      /* @__PURE__ */ e("ul", { children: h.map((a) => /* @__PURE__ */ s("li", { children: [
        /* @__PURE__ */ e("span", { className: b("sd-lens__mk", `is-${m.weights[a.id]}`), "aria-hidden": "true" }),
        a.id,
        " · ",
        Y[m.weights[a.id]]
      ] }, a.id)) }),
      /* @__PURE__ */ e("p", { className: "sd-lens__count", children: /* @__PURE__ */ s("strong", { children: [
        "Used ",
        h.length,
        " of ",
        h.length,
        " · new facts 0"
      ] }) })
    ] })
  ] }) : /* @__PURE__ */ s("section", { ref: L, className: b("sd-lens", D), "aria-labelledby": `${w}-h`, children: [
    /* @__PURE__ */ e("p", { className: "sd-lens__k", children: "The finding" }),
    /* @__PURE__ */ s("h3", { className: "sd-lens__h", id: `${w}-h`, children: [
      u,
      " ",
      /* @__PURE__ */ e(V, { kind: n })
    ] }),
    /* @__PURE__ */ e(J, { label: "Read it as", value: A, onChange: W, options: y.map((a) => ({ value: a.id, label: x ? a.name : `${a.name} · ${a.sub}` })) }),
    /* @__PURE__ */ s("div", { className: "sd-lens__panel", "aria-live": "polite", "aria-label": `${m.name} lens`, role: "region", children: [
      /* @__PURE__ */ s("p", { className: "sd-lens__lh", children: [
        m.name,
        " lens ",
        /* @__PURE__ */ e(V, { kind: "reading" })
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-lens__q", children: m.q }),
      /* @__PURE__ */ e("p", { className: "sd-lens__frame", children: m.frame }),
      x ? /* @__PURE__ */ s(Z, { children: [
        /* @__PURE__ */ e("ol", { className: "sd-lens__facts", children: f.map(p) }),
        /* @__PURE__ */ s("details", { className: "sd-lens__more", children: [
          /* @__PURE__ */ s("summary", { children: [
            "All ",
            h.length,
            " facts"
          ] }),
          /* @__PURE__ */ e("ol", { className: "sd-lens__facts", children: H.map(p) })
        ] })
      ] }) : /* @__PURE__ */ e("ol", { className: "sd-lens__facts", children: r.map(p) })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-lens__ledger", children: [
      /* @__PURE__ */ s("p", { className: "sd-lens__k", children: [
        "Fact ledger · ",
        m.name
      ] }),
      /* @__PURE__ */ e("ul", { children: h.map((a) => /* @__PURE__ */ s("li", { children: [
        a.id,
        " · ",
        Y[m.weights[a.id]]
      ] }, a.id)) }),
      /* @__PURE__ */ e("p", { className: "sd-lens__count", children: /* @__PURE__ */ s("strong", { children: [
        "Used ",
        h.length,
        " of ",
        h.length,
        " · new facts 0"
      ] }) })
    ] }),
    I
  ] });
}
const U = { checked: "Checked", "not-checked": "Not checked", "not-stated": "Not stated" };
function ge({ title: u, checks: n, papers: h, says: y, phrases: F, initial: R, example: M, className: I }) {
  for (const t of h) t.marks.length !== n.length && G("EvidenceMatrix", `${t.name} has ${t.marks.length} marks for ${n.length} checks.`);
  const D = X(void 0, "mx"), [w, O] = P("list"), [T, A] = P(R ?? [0, 0]), [W, L] = ee(760), g = L < 560, x = (t) => t.marks.filter((c) => c === "checked").length, m = h.map((t, c) => c);
  w === "most" && m.sort((t, c) => x(h[c]) - x(h[t]) || t - c);
  const _ = n.map((t, c) => h.filter((E) => E.marks[c] === "checked").length), r = (t) => n[t].replace(/\u00AD/g, ""), f = (t) => (F == null ? void 0 : F[t]) ?? r(t).toLowerCase(), H = y ?? ((t, c) => t.marks[c] === "checked" ? `Reports a measured result for ${f(c)}, with its test conditions.` : t.marks[c] === "not-checked" ? `Does not test ${f(c)}. It names it as outside the study.` : `Does not say whether ${f(c)} was tested.`), [p, a] = T, d = h[p], v = (t) => {
    const c = m.indexOf(p), $ = { ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1] }[t.key];
    if (!$) return;
    t.preventDefault();
    const q = Math.max(0, Math.min(m.length - 1, c + $[0])), S = Math.max(0, Math.min(n.length - 1, a + $[1]));
    A([m[q], S]), requestAnimationFrame == null || requestAnimationFrame(() => {
      var j;
      return (j = document.getElementById(`${D}-c-${m[q]}-${S}`)) == null ? void 0 : j.focus();
    });
  }, k = (t) => t === "not-stated" ? /* @__PURE__ */ e("svg", { className: b("sd-mx__mk", `is-${t}`), width: "18", height: "18", viewBox: "0 0 18 18", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { x: "1", y: "8", width: "16", height: "2", rx: "1" }) }) : /* @__PURE__ */ e("svg", { className: b("sd-mx__mk", `is-${t}`), width: "18", height: "18", viewBox: "0 0 18 18", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { x: "0.75", y: "0.75", width: "16.5", height: "16.5", rx: "3" }) }), B = /* @__PURE__ */ s(Z, { children: [
    /* @__PURE__ */ e("p", { className: "sd-mx__k", children: "What the paper says" }),
    /* @__PURE__ */ s("div", { className: "sd-mx__panel", "aria-live": "polite", children: [
      /* @__PURE__ */ e("div", { className: "sd-mx__phead", children: /* @__PURE__ */ s("span", { className: "sd-mx__pk", children: [
        d.name,
        " · ",
        r(a)
      ] }) }),
      /* @__PURE__ */ s("p", { className: "sd-mx__ph", children: [
        k(d.marks[a]),
        /* @__PURE__ */ e("span", { className: "sd-vh", children: " · " }),
        /* @__PURE__ */ e("strong", { children: U[d.marks[a]] })
      ] }),
      M && /* @__PURE__ */ e("span", { className: "sd-mx__ex sd-mx__pex", children: "Example" }),
      /* @__PURE__ */ e("p", { className: "sd-mx__says", children: H(d, a) }),
      /* @__PURE__ */ s("p", { className: "sd-mx__row", children: [
        d.name,
        " (",
        d.kind,
        ") checked ",
        x(d),
        " of ",
        n.length,
        "."
      ] }),
      d.href && /* @__PURE__ */ e("p", { children: /* @__PURE__ */ s("a", { className: "sd-mx__open", href: d.href, children: [
        "Open ",
        d.name,
        " at that section"
      ] }) })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-mx__not", children: [
      /* @__PURE__ */ e("p", { className: "sd-mx__k", children: "What the grid does not show" }),
      /* @__PURE__ */ e("p", { children: "How well each check was done. A filled square means the paper reports a result, not that the result is good." })
    ] })
  ] });
  return /* @__PURE__ */ s("section", { ref: W, className: b("sd-mx", I), "aria-labelledby": `${D}-h`, children: [
    /* @__PURE__ */ e("h3", { className: "sd-vh", id: `${D}-h`, children: u }),
    /* @__PURE__ */ s("div", { className: "sd-mx__bar", children: [
      /* @__PURE__ */ e(J, { label: "Order", value: w, onChange: (t) => O(t), options: [{ value: "list", label: "As listed" }, { value: "most", label: "Checked most" }] }),
      /* @__PURE__ */ s("ul", { className: "sd-mx__key", children: [
        Object.keys(U).map((t) => /* @__PURE__ */ s("li", { children: [
          k(t),
          " ",
          U[t]
        ] }, t)),
        M && /* @__PURE__ */ e("li", { className: "sd-mx__ex", children: "Example labels" })
      ] })
    ] }),
    g ? /* @__PURE__ */ s(Z, { children: [
      /* @__PURE__ */ e(J, { label: "Check", value: String(a), onChange: (t) => A([p, Number(t)]), options: n.map((t, c) => ({ value: String(c), label: t })) }),
      /* @__PURE__ */ e("ul", { className: "sd-mx__lines", children: m.map((t) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ s("button", { type: "button", className: b("sd-mx__line", t === p && "is-on"), "aria-pressed": t === p, onClick: () => A([t, a]), children: [
        k(h[t].marks[a]),
        " ",
        /* @__PURE__ */ s("span", { children: [
          /* @__PURE__ */ e("strong", { children: h[t].name }),
          " · ",
          h[t].kind
        ] }),
        " ",
        /* @__PURE__ */ e("span", { children: U[h[t].marks[a]] })
      ] }) }, t)) }),
      B
    ] }) : /* @__PURE__ */ s("div", { className: "sd-mx__body", children: [
      /* @__PURE__ */ e("div", { className: "sd-mx__wrap", children: /* @__PURE__ */ s("table", { className: "sd-mx__table", "aria-label": `${h.length} papers by ${n.length} checks${M ? ", example labels" : ""}. Arrow keys move between cells.`, children: [
        /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
          /* @__PURE__ */ s("th", { scope: "col", children: [
            "Paper",
            M ? " (example)" : ""
          ] }),
          n.map((t) => /* @__PURE__ */ e("th", { scope: "col", children: t }, t)),
          /* @__PURE__ */ e("th", { scope: "col", children: "Checks" })
        ] }) }),
        /* @__PURE__ */ e("tbody", { onKeyDown: v, children: m.map((t) => {
          const c = h[t];
          return /* @__PURE__ */ s("tr", { children: [
            /* @__PURE__ */ s("th", { scope: "row", children: [
              /* @__PURE__ */ e("span", { className: "sd-mx__name", children: c.name }),
              /* @__PURE__ */ e("span", { className: "sd-mx__kind", children: c.kind })
            ] }),
            c.marks.map((E, $) => /* @__PURE__ */ e("td", { children: /* @__PURE__ */ e("button", { id: `${D}-c-${t}-${$}`, type: "button", className: b("sd-mx__cell", t === p && $ === a && "is-on"), tabIndex: t === p && $ === a ? 0 : -1, "aria-pressed": t === p && $ === a, "aria-label": `${c.name}, ${f($)}: ${U[E].toLowerCase()}`, onClick: () => A([t, $]), children: k(E) }) }, $)),
            /* @__PURE__ */ s("td", { className: "sd-mx__tot", children: [
              /* @__PURE__ */ e("span", { className: "sd-mx__rb", "aria-hidden": "true", children: /* @__PURE__ */ e("svg", { width: x(c) * 12, height: "10", children: /* @__PURE__ */ e("rect", { width: x(c) * 12, height: "10", rx: "2" }) }) }),
              x(c)
            ] })
          ] }, c.name);
        }) }),
        /* @__PURE__ */ e("tfoot", { children: /* @__PURE__ */ s("tr", { children: [
          /* @__PURE__ */ e("th", { scope: "row", children: "Papers that checked it" }),
          _.map((t, c) => /* @__PURE__ */ e("td", { children: /* @__PURE__ */ s("span", { className: "sd-mx__ct", "aria-hidden": "true", children: [
            /* @__PURE__ */ e("span", { children: t }),
            /* @__PURE__ */ e("svg", { width: "22", height: t * 6, children: /* @__PURE__ */ e("rect", { width: "22", height: t * 6, rx: "2" }) })
          ] }) }, c)),
          /* @__PURE__ */ e("td", {})
        ] }) })
      ] }) }),
      /* @__PURE__ */ e("div", { className: "sd-mx__side", children: B })
    ] })
  ] });
}
function be({ what: u, months: n, notes: h = [], exampleSplit: y, initial: F, value: R, onChange: M, noun: I, windowTag: D = "Window and total: our capture", later: w, squaresLabel: O, chartLabel: T, stopAtEnds: A = !0, squareGrid: W, className: L }) {
  const g = W ?? { perRow: 17, size: 12, pitch: 16 };
  n.length < 2 && G("TimeScrub", "a time slider needs at least two months.");
  const x = X(void 0, "scrub"), [m, _] = P(F ?? n.length - 1), r = R ?? m, f = (l) => {
    const i = Math.max(0, Math.min(n.length - 1, l));
    _(i), M == null || M(i);
  }, [H, p] = ee(700), a = p < 520, d = n.reduce((l, i) => l + i.n, 0), v = n.reduce((l, i) => l + i.days, 0), k = n.slice(0, r + 1).reduce((l, i) => l + i.n, 0), B = n.slice(0, r).reduce((l, i) => l + i.n, 0), t = (l) => l < r ? "past" : l === r ? "now" : "next", c = {};
  h.forEach((l, i) => {
    c[l.m] = i + 1;
  });
  const E = Math.max(300, Math.min(680, p - 8)), $ = (E - 12) / v, q = 16, S = Math.max(...n.map((l) => l.n)) * q + 50, j = y ? " (example split)" : "", o = T ? T(n, r) : `${n.length} months as columns, each as wide as its days and as tall as its posts${j}. Up to the end of ${n[r].name}: ${k} of ${d}.`;
  let N = 6;
  return /* @__PURE__ */ s("section", { ref: H, className: b("sd-tscrub", L), "aria-labelledby": `${x}-h`, children: [
    /* @__PURE__ */ s("p", { className: "sd-tscrub__big", id: `${x}-h`, "aria-live": "polite", children: [
      /* @__PURE__ */ e("strong", { children: k }),
      " ",
      u,
      " captured by ",
      n[r].end,
      ", of ",
      d,
      " in the window"
    ] }),
    y && /* @__PURE__ */ s("p", { className: "sd-tscrub__tags", children: [
      /* @__PURE__ */ e("span", { className: "sd-tscrub__ex", children: "Example split" }),
      " ",
      /* @__PURE__ */ e("span", { className: "sd-tscrub__win", children: D })
    ] }),
    a ? /* @__PURE__ */ e("ul", { className: "sd-tscrub__rows", "aria-label": o, children: n.map((l, i) => /* @__PURE__ */ s("li", { className: b(`is-${t(i)}`), children: [
      /* @__PURE__ */ e("span", { className: "sd-tscrub__rl", children: l.short }),
      /* @__PURE__ */ e("svg", { width: l.n * 24 + 2, height: "18", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-tscrub__bar", x: "1", y: "1", width: l.n * 24, height: "16" }) }),
      /* @__PURE__ */ s("span", { children: [
        l.n,
        c[i] && i <= r ? ` · note ${c[i]}` : ""
      ] })
    ] }, l.short)) }) : /* @__PURE__ */ e("svg", { width: E, height: S + 40, role: "img", "aria-label": o, children: n.map((l, i) => {
      const C = l.days * $, z = N;
      N += C;
      const K = l.n * q;
      return /* @__PURE__ */ s("g", { className: b("sd-tscrub__col", `is-${t(i)}`), children: [
        /* @__PURE__ */ e("rect", { className: "sd-tscrub__bar", x: z + 1, y: S - K, width: Math.max(2, C - 2), height: K }),
        /* @__PURE__ */ e("text", { className: "sd-tscrub__t", x: z + C / 2, y: S - K - 6, textAnchor: "middle", children: l.n }),
        c[i] && i <= r && /* @__PURE__ */ s("g", { className: "sd-tscrub__pinmark", children: [
          /* @__PURE__ */ e("circle", { cx: z + C / 2, cy: S - K - 30, r: "10" }),
          /* @__PURE__ */ e("text", { x: z + C / 2, y: S - K - 25.5, textAnchor: "middle", children: c[i] })
        ] }),
        /* @__PURE__ */ e("text", { className: "sd-tscrub__t", x: z + C / 2, y: S + 18, textAnchor: "middle", children: l.short }),
        /* @__PURE__ */ s("text", { className: "sd-tscrub__t is-muted", x: z + C / 2, y: S + 34, textAnchor: "middle", children: [
          l.days,
          " d"
        ] })
      ] }, l.short);
    }) }),
    /* @__PURE__ */ s("div", { className: "sd-tscrub__ctl", children: [
      /* @__PURE__ */ e(se, { label: "Previous month", icon: /* @__PURE__ */ e(Q, { name: "chevronLeft" }), disabled: A && r === 0, onClick: () => f(r - 1) }),
      /* @__PURE__ */ s("label", { className: "sd-tscrub__lab", htmlFor: `${x}-r`, children: [
        "Show ",
        I ?? u,
        " up to the end of ",
        /* @__PURE__ */ e("span", { className: "sd-tscrub__now", children: n[r].name })
      ] }),
      /* @__PURE__ */ e("input", { id: `${x}-r`, className: "sd-lever__range", type: "range", min: 0, max: n.length - 1, value: r, "aria-valuetext": `${n[r].name}: ${k} of ${d}`, onChange: (l) => f(Number(l.target.value)) }),
      /* @__PURE__ */ e(se, { label: "Next month", icon: /* @__PURE__ */ e(Q, { name: "chevronRight" }), disabled: A && r === n.length - 1, onClick: () => f(r + 1) })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-tscrub__sq", children: [
      /* @__PURE__ */ e("p", { className: "sd-tscrub__k", children: "One square, one post" }),
      /* @__PURE__ */ e("svg", { width: Math.min(d, g.perRow) * g.pitch, height: Math.ceil(d / g.perRow) * g.pitch, role: "img", "aria-label": O ? O(k, d) : `${B} captured before ${n[r].name}, ${n[r].n} this month, ${d - k} still to come.`, children: Array.from({ length: d }, (l, i) => /* @__PURE__ */ e("rect", { className: b("sd-tscrub__u", i < B ? "is-past" : i < k ? "is-now" : "is-next"), x: i % g.perRow * g.pitch + 1, y: Math.floor(i / g.perRow) * g.pitch + 1, width: g.size, height: g.size }, i)) }),
      /* @__PURE__ */ e("p", { className: "sd-tscrub__note", children: "Solid: captured. Rust: this month. Outline: still to come." })
    ] }),
    h.length > 0 && /* @__PURE__ */ s("div", { children: [
      /* @__PURE__ */ e("p", { className: "sd-tscrub__k", children: "Notes · they appear at their month" }),
      /* @__PURE__ */ e("ol", { className: "sd-tscrub__notes", children: h.map((l, i) => /* @__PURE__ */ s("li", { className: b(l.m > r && "is-later"), children: [
        /* @__PURE__ */ e("span", { className: "sd-tscrub__pin", children: i + 1 }),
        " ",
        /* @__PURE__ */ e("strong", { children: n[l.m].short }),
        " ",
        l.m <= r ? l.text : w ? w(n[l.m]) : "Appears when the slider reaches this month."
      ] }, i)) })
    ] })
  ] });
}
const te = ["0.75", "1", "1.25", "1.5"], ne = te;
function we({ title: u, sentences: n, wpm: h = 150, initial: y = 0, value: F, onChange: R, speed: M, onSpeedChange: I, captions: D, onCaptionsChange: w, className: O }) {
  n.length || G("TalkThrough", "no sentence to read.");
  const T = X(void 0, "talk"), [A, W] = P(y), [L, g] = P("1"), [x, m] = P(!0), _ = F ?? A, r = (o) => {
    W(o), R == null || R(o);
  }, f = M ?? L, H = (o) => {
    g(o), I == null || I(o);
  }, p = D ?? x, a = (o) => {
    m(o), w == null || w(o);
  }, d = n.length, v = n.map((o) => o.text.split(/\s+/).length), k = v.reduce((o, N) => o + N, 0), B = h * Number(f), t = v.slice(_).reduce((o, N) => o + N, 0), c = Math.round(t / B * 60), E = Math.min(40, Math.max(10, Math.round(v[_] / B * 600))), $ = E <= 15 ? "s" : E <= 25 ? "m" : E <= 33 ? "l" : "xl", q = _ === d - 1, S = n[_], j = (o) => o.status ? /* @__PURE__ */ e(V, { kind: o.status }) : /* @__PURE__ */ e("span", { className: "sd-talk__none", children: "No figure" });
  return /* @__PURE__ */ s("section", { className: b("sd-talk", O), "aria-labelledby": `${T}-h`, children: [
    /* @__PURE__ */ s("div", { className: "sd-talk__panel", children: [
      /* @__PURE__ */ s("p", { className: "sd-talk__head", children: [
        /* @__PURE__ */ e("span", { id: `${T}-h`, children: u }),
        " ",
        /* @__PURE__ */ s("span", { className: "sd-talk__pos", children: [
          "Now reading ",
          _ + 1,
          " of ",
          d
        ] })
      ] }),
      /* @__PURE__ */ e("ol", { className: "sd-talk__text", children: n.map((o, N) => /* @__PURE__ */ e("li", { className: b("sd-talk__s", N < _ && "is-past", N === _ && "is-now", N > _ && "is-next"), "aria-current": N === _ ? "step" : void 0, children: N === _ ? /* @__PURE__ */ e("span", { className: "sd-talk__ink", "data-sweep": $, children: o.text }, `${_}-${f}`) : o.text }, N)) })
    ] }),
    /* @__PURE__ */ e("svg", { className: "sd-talk__seg", width: "100%", height: "12", role: "img", "aria-label": `Sentence ${_ + 1} of ${d}`, children: v.map((o, N) => {
      const l = v.slice(0, N).reduce((i, C) => i + C, 0) / k * 100;
      return /* @__PURE__ */ e("rect", { className: b("sd-talk__bit", N < _ && "is-past", N === _ && "is-now"), x: `${l.toFixed(2)}%`, y: "1", width: `${Math.max(0.5, o / k * 100 - 0.6).toFixed(2)}%`, height: "10", rx: "2" }, N);
    }) }),
    /* @__PURE__ */ s("p", { className: "sd-talk__left", children: [
      "Segment width = words in the sentence · About ",
      c,
      " s left at ",
      f,
      "× (",
      t,
      " words)"
    ] }),
    p && /* @__PURE__ */ s("div", { className: "sd-talk__cap", "aria-live": "polite", children: [
      /* @__PURE__ */ s("p", { className: "sd-talk__caph", children: [
        "Caption · ",
        _ + 1,
        " of ",
        d,
        " ",
        j(S)
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-talk__capt", children: S.text })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-talk__ctl", children: [
      /* @__PURE__ */ e(ae, { variant: "secondary", icon: /* @__PURE__ */ e(Q, { name: "chevronLeft" }), disabled: _ === 0, onClick: () => r(_ - 1), children: "Back" }),
      /* @__PURE__ */ e(ae, { iconEnd: /* @__PURE__ */ e(Q, { name: "chevronRight" }), onClick: () => r(q ? 0 : _ + 1), children: q ? "Start again" : "Next" }),
      /* @__PURE__ */ e(J, { label: "Speed", value: f, onChange: (o) => H(o), options: ne.map((o) => ({ value: o, label: `${o}×` })) }),
      /* @__PURE__ */ s("button", { type: "button", className: "sd-seg__btn sd-toggle sd-talk__captoggle", "aria-pressed": p, onClick: () => a(!p), children: [
        "Captions ",
        p ? "on" : "off"
      ] })
    ] })
  ] });
}
export {
  U as C,
  ue as E,
  Ne as F,
  we as T,
  ge as a,
  be as b
};
//# sourceMappingURL=TalkThrough-CeqeNYsH.js.map
