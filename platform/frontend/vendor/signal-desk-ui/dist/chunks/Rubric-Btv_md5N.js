import { jsx as l, jsxs as r } from "react/jsx-runtime";
import { useState as z } from "react";
import { S as L } from "./Status-CWRjdk7G.js";
import { B as M } from "./Button-CeTM4X5b.js";
import { I as H } from "./icons-CT_oB0DN.js";
import "./words-TLrjDgDv.js";
import { c as o, u as U } from "./utils-DHSPp2Zo.js";
const y = {
  ready: { label: "Ready to share", rule: "every criterion at 2", short: "all at 2" },
  fix: { label: "Share with a fix noted", rule: "the lowest score is 1", short: "lowest is 1" },
  rewrite: { label: "Rewrite before sharing", rule: "a 0 on a criterion that is not a gate", short: "a 0, not a gate" },
  hold: { label: "Hold: do not share", rule: "a gate at 0", short: "a gate at 0" }
}, i = {
  notFinished: "Not finished",
  notScored: "Not scored yet",
  gate: "gate",
  clear: "Clear scores",
  scoreMore: (a, d) => `Score ${a} more: ${d}.`,
  heldBy: (a, d) => `Held by ${a} at ${d}.`,
  gateHolds: "A gate at 0 holds the answer whatever else scores.",
  noteTheFix: "Note the fix beside the answer.",
  allAtTwo: "Every criterion is at 2.",
  /** RULES 19: one held answer holds the whole run. */
  runHeld: (a) => `Run held: ${a} ${/ and /.test(a) ? "are" : "is"} on Hold. One held answer holds the whole run.`,
  runClear: "No answer is on Hold, so the run is not held.",
  runUnfinished: (a) => `${a} ${a === 1 ? "answer is" : "answers are"} not fully scored yet.`,
  whyNotAverage: (a, d) => `Why not average? An average would read ${a} of 2 and look ${a >= 1 ? "fair" : "weak"}; the verdict says "${d}".`,
  signedOff: "Signed off · locked",
  verdict: "Verdict",
  ladderWorstLast: "Verdict ladder, worst at the bottom",
  exampleAnswers: "Example answers",
  answerToScore: "Answer to score",
  ofTwo: (a) => `${a} of 2`,
  notScoredShort: "not scored",
  chosen: (a, d) => `${a}: ${d}`,
  levelName: (a, d, n) => `${a}, ${d}: ${n}`,
  noScores: "No scores yet.",
  tapNumber: "Tap a number; its written level shows under the row.",
  levelStates: { default: "Default", hover: "Hover", focus: "Keyboard focus", zero: "Selected · 0", locked: "Locked · signed off" }
}, V = [
  { id: "sources", name: "Sourced claims", gate: !0, levels: ["A key claim has no source.", "Key claims sourced; small ones not.", "Every claim names its source."] },
  { id: "numbers", name: "Correct numbers", gate: !0, levels: ["A number is wrong or stretched past its source.", "Right, but a unit or date is missing.", "Every number matches its source, with units."] },
  { id: "limits", name: "Stated limits", gate: !0, levels: ["Says nothing about what the source does not show.", "Mentions limits vaguely.", "Names what the source does not establish."] },
  { id: "plain", name: "Plain English", levels: ["A reader would need to look terms up.", "Mostly plain; a few terms unexplained.", "A newcomer could read it once and repeat it."] }
], T = (a) => a.map((d) => d.name[0].toLowerCase() + d.name.slice(1)).join(" and ");
function I(a, d) {
  const n = a.filter((u) => d[u.id] === void 0);
  if (n.length) return { key: "unfinished", label: i.notFinished, line: i.scoreMore(n.length, T(n)), heldBy: n };
  const t = a.filter((u) => u.gate && d[u.id] === 0);
  if (t.length) return { key: "hold", label: y.hold.label, line: `${i.heldBy(T(t), 0)} ${i.gateHolds}`, heldBy: t };
  const m = a.filter((u) => d[u.id] === 0);
  if (m.length) return { key: "rewrite", label: y.rewrite.label, line: i.heldBy(T(m), 0), heldBy: m };
  const w = a.filter((u) => d[u.id] === 1);
  return w.length ? { key: "fix", label: y.fix.label, line: `${i.heldBy(T(w), 1)} ${i.noteTheFix}`, heldBy: w } : { key: "ready", label: y.ready.label, line: i.allAtTwo, heldBy: [] };
}
function j(a) {
  const d = a.filter((t) => t.verdict.key === "hold");
  if (d.length) return { held: !0, line: i.runHeld(d.map((t) => t.label).join(" and ")) };
  const n = a.filter((t) => t.verdict.key === "unfinished");
  return n.length ? { held: !1, line: i.runUnfinished(n.length) } : { held: !1, line: i.runClear };
}
const F = ["ready", "fix", "rewrite", "hold"];
function Q(a) {
  return a.layout === "board" ? /* @__PURE__ */ l(D, { ...a }) : /* @__PURE__ */ l(O, { ...a });
}
function D({ answers: a, criteria: d = V, initialScores: n = {}, onScoresChange: t, example: m, initialAnswer: w, phoneLabel: u, mainFooter: k, className: C }) {
  var s;
  const [S, E] = z(n), [A, h] = z(w ?? ((s = a[0]) == null ? void 0 : s.id) ?? ""), b = a.find((e) => e.id === A) ?? a[0], N = S[b.id] ?? {}, B = (e) => {
    E(e), t == null || t(e);
  }, R = (e, c) => B({ ...S, [b.id]: { ...N, [e]: N[e] === c ? void 0 : c } }), f = I(d, N), _ = d.filter((e) => N[e.id] !== void 0), $ = _.length ? Math.round(_.reduce((e, c) => e + (N[c.id] ?? 0), 0) / _.length * 10) / 10 : null, g = (e) => `${e.name}${e.gate ? ` · ${i.gate}` : ""}`, x = (e) => /* @__PURE__ */ r("div", { className: o("sd-rubb__vc", e && "is-sm"), "aria-live": "polite", children: [
    /* @__PURE__ */ l("span", { className: "sd-rubb__lab", children: i.verdict }),
    /* @__PURE__ */ l("p", { className: "sd-rubb__vl", children: f.label }),
    /* @__PURE__ */ l("p", { className: "sd-rubb__vline", children: f.line })
  ] });
  return /* @__PURE__ */ r("div", { className: o("sd-rubb", u && "has-phone", C), children: [
    /* @__PURE__ */ r("div", { className: "sd-rubb__main", children: [
      /* @__PURE__ */ r("div", { className: "sd-rubb__tabs", role: "group", "aria-label": i.answerToScore, children: [
        a.map((e) => /* @__PURE__ */ l("button", { type: "button", className: "sd-rubb__tab", "aria-pressed": e.id === b.id, onClick: () => h(e.id), children: e.label }, e.id)),
        m && /* @__PURE__ */ l("span", { className: "sd-rubb__ex", children: i.exampleAnswers })
      ] }),
      /* @__PURE__ */ l("div", { className: "sd-rubb__ans", children: b.sentences.map((e, c) => /* @__PURE__ */ r("span", { className: o(e.flag && "is-flag"), children: [
        e.flag && /* @__PURE__ */ r("span", { className: "sd-vh", children: [
          "Flagged, ",
          e.flag,
          ": "
        ] }),
        `${e.text} `
      ] }, c)) }),
      /* @__PURE__ */ r("div", { className: "sd-rubb__body", children: [
        /* @__PURE__ */ l("div", { className: "sd-rubb__crits", children: d.map((e) => {
          const c = N[e.id];
          return /* @__PURE__ */ r("div", { className: "sd-rubb__crit", role: "group", "aria-label": g(e), children: [
            /* @__PURE__ */ r("div", { className: "sd-rubb__cn", children: [
              g(e),
              /* @__PURE__ */ l("small", { children: c === void 0 ? i.notScoredShort : i.ofTwo(c) })
            ] }),
            /* @__PURE__ */ l("div", { className: "sd-rubb__lv", children: e.levels.map((v, p) => /* @__PURE__ */ r("button", { type: "button", className: o("sd-rubb__lvb", p === 0 && "is-zero"), "aria-pressed": c === p, disabled: b.locked, onClick: () => R(e.id, p), children: [
              /* @__PURE__ */ l("b", { children: p }),
              /* @__PURE__ */ l("span", { children: v })
            ] }, p)) })
          ] }, e.id);
        }) }),
        /* @__PURE__ */ r("div", { className: "sd-rubb__side", children: [
          x(),
          /* @__PURE__ */ l("div", { className: "sd-rubb__lad", role: "list", "aria-label": i.ladderWorstLast, children: F.map((e) => /* @__PURE__ */ r("div", { role: "listitem", className: o("sd-rubb__rung", f.key === e && "is-on", f.key === e && (e === "hold" || e === "rewrite") && "is-bad"), "aria-current": f.key === e ? "true" : void 0, children: [
            y[e].label,
            /* @__PURE__ */ l("small", { children: y[e].short })
          ] }, e)) }),
          /* @__PURE__ */ l("div", { className: "sd-rubb__avg", children: $ === null ? i.noScores : i.whyNotAverage($, f.label) }),
          b.locked ? /* @__PURE__ */ r("p", { className: "sd-rubric__locked", children: [
            /* @__PURE__ */ l(H, { name: "locked", size: 16 }),
            i.signedOff
          ] }) : /* @__PURE__ */ l(M, { variant: "secondary", onClick: () => B({ ...S, [b.id]: {} }), children: i.clear })
        ] })
      ] }),
      k
    ] }),
    u && /* @__PURE__ */ r("div", { className: "sd-rubb__phone", children: [
      /* @__PURE__ */ l("span", { className: "sd-rubb__lab", children: u }),
      x(!0),
      d.map((e) => {
        const c = N[e.id];
        return /* @__PURE__ */ r("div", { className: "sd-rubb__prow", children: [
          /* @__PURE__ */ r("div", { className: "sd-rubb__pr", role: "group", "aria-label": g(e), children: [
            /* @__PURE__ */ l("span", { className: "sd-rubb__nm", children: g(e) }),
            e.levels.map((v, p) => /* @__PURE__ */ l("button", { type: "button", className: "sd-rubb__nb", "aria-pressed": c === p, "aria-label": i.levelName(g(e), p, v), disabled: b.locked, onClick: () => R(e.id, p), children: p }, p))
          ] }),
          /* @__PURE__ */ l("span", { className: "sd-rubb__an", children: c === void 0 ? i.notScored : i.chosen(c, e.levels[c]) })
        ] }, e.id);
      }),
      /* @__PURE__ */ l("span", { className: "sd-rubb__an", children: i.tapNumber })
    ] })
  ] });
}
function X({ className: a }) {
  const d = [["default", 1, "Mostly plain"], ["hover", 1, "Mostly plain"], ["focus", 1, "Mostly plain"], ["zero", 0, "Needs a lookup"], ["locked", 2, "Read once"]];
  return /* @__PURE__ */ l("div", { className: o("sd-rubb__states", a), "aria-hidden": "true", children: d.map(([n, t, m]) => /* @__PURE__ */ r("div", { className: "sd-rubb__one", children: [
    /* @__PURE__ */ l("span", { className: "sd-rubb__an", children: i.levelStates[n] }),
    /* @__PURE__ */ r("div", { className: o("sd-rubb__lvb", "is-pic", n === "zero" && "is-zero is-on", n === "locked" && "is-locked"), "data-force": n === "hover" || n === "focus" ? n : void 0, children: [
      /* @__PURE__ */ l("b", { children: t }),
      /* @__PURE__ */ l("span", { children: m })
    ] })
  ] }, n)) });
}
function O({ title: a, answers: d, criteria: n = V, initialScores: t = {}, onScoresChange: m, example: w, className: u }) {
  var x;
  const [k, C] = z(t), [S, E] = z(((x = d[0]) == null ? void 0 : x.id) ?? ""), A = U(void 0, "rubric"), h = d.find((s) => s.id === S) ?? d[0], b = k[h.id] ?? {}, N = (s) => {
    C(s), m == null || m(s);
  }, B = (s, e) => N({ ...k, [h.id]: { ...b, [s]: e } }), R = d.map((s) => ({ label: s.label, verdict: I(n, k[s.id] ?? {}) })), f = j(R), _ = I(n, b), $ = n.filter((s) => b[s.id] !== void 0), g = $.length ? Math.round($.reduce((s, e) => s + (b[e.id] ?? 0), 0) / $.length * 10) / 10 : null;
  return /* @__PURE__ */ r("section", { className: o("sd-rubric", u), "aria-labelledby": `${A}-t`, children: [
    /* @__PURE__ */ r("div", { className: "sd-rubric__head", children: [
      /* @__PURE__ */ l("h3", { className: "sd-rubric__title", id: `${A}-t`, children: a }),
      w && /* @__PURE__ */ l(L, { kind: "illustrative", children: "Example answers" })
    ] }),
    d.length > 1 && /* @__PURE__ */ r("p", { className: o("sd-rubric__run", f.held && "is-held"), role: "status", children: [
      f.held && /* @__PURE__ */ l(H, { name: "held", size: 18 }),
      f.line
    ] }),
    d.length > 1 && /* @__PURE__ */ l("div", { className: "sd-rubric__tabs", role: "group", "aria-label": "Answer to score", children: d.map((s, e) => /* @__PURE__ */ r("button", { type: "button", className: "sd-seg__btn sd-rubric__tab", "aria-pressed": s.id === h.id, onClick: () => E(s.id), children: [
      s.label,
      /* @__PURE__ */ r("span", { className: o("sd-rubric__tabv", `is-${R[e].verdict.key}`), children: [
        " · ",
        R[e].verdict.label
      ] })
    ] }, s.id)) }),
    /* @__PURE__ */ r("div", { className: "sd-rubric__body", children: [
      /* @__PURE__ */ r("div", { className: "sd-rubric__main", children: [
        /* @__PURE__ */ r("div", { className: "sd-rubric__answer", "aria-label": `${h.label}, under review`, role: "group", children: [
          /* @__PURE__ */ r("p", { className: "sd-label", children: [
            h.label,
            " · under review"
          ] }),
          /* @__PURE__ */ l("p", { className: "sd-rubric__text", children: h.sentences.map((s, e) => /* @__PURE__ */ r("span", { className: o("sd-rubric__sent", s.flag && "is-flag"), children: [
            s.flag && /* @__PURE__ */ l("span", { className: "sd-vh", children: "Flagged: " }),
            s.text,
            s.flag && /* @__PURE__ */ r("span", { className: "sd-rubric__flag", children: [
              " · ",
              s.flag
            ] }),
            " "
          ] }, e)) })
        ] }),
        n.map((s) => {
          const e = b[s.id];
          return /* @__PURE__ */ r("fieldset", { className: "sd-rubric__crit", disabled: h.locked, children: [
            /* @__PURE__ */ r("legend", { className: "sd-rubric__legend", children: [
              /* @__PURE__ */ r("span", { children: [
                s.name,
                s.gate && /* @__PURE__ */ r("span", { className: "sd-rubric__gate", children: [
                  " · ",
                  i.gate
                ] })
              ] }),
              /* @__PURE__ */ l("span", { className: o("sd-rubric__state", e === 0 && "is-zero"), children: e === void 0 ? i.notScored : `${e} of 2` })
            ] }),
            /* @__PURE__ */ l("div", { className: "sd-rubric__levels", children: s.levels.map((c, v) => /* @__PURE__ */ r("label", { className: o("sd-rubric__level", e === v && "is-on", v === 0 && "is-zero"), children: [
              /* @__PURE__ */ l("input", { type: "radio", className: "sd-rubric__radio", name: `${A}-${h.id}-${s.id}`, checked: e === v, onChange: () => B(s.id, v) }),
              /* @__PURE__ */ l("span", { className: "sd-rubric__n", "aria-hidden": "true", children: v }),
              /* @__PURE__ */ r("span", { className: "sd-rubric__d", children: [
                /* @__PURE__ */ r("span", { className: "sd-vh", children: [
                  v,
                  ": "
                ] }),
                c
              ] })
            ] }, v)) })
          ] }, s.id);
        })
      ] }),
      /* @__PURE__ */ r("div", { className: "sd-rubric__side", role: "group", "aria-label": "Verdict", children: [
        /* @__PURE__ */ r("div", { className: o("sd-rubric__verdict", `is-${_.key}`), role: "status", children: [
          /* @__PURE__ */ l("p", { className: "sd-label", children: "Verdict" }),
          /* @__PURE__ */ l("p", { className: "sd-rubric__vlabel", children: _.label }),
          /* @__PURE__ */ l("p", { className: "sd-rubric__vline", children: _.line })
        ] }),
        /* @__PURE__ */ l("ol", { className: "sd-rubric__ladder", "aria-label": "Verdict ladder, best first", children: F.map((s) => /* @__PURE__ */ r("li", { className: o("sd-rubric__rung", _.key === s && "is-on", (s === "hold" || s === "rewrite") && "is-bad"), "aria-current": _.key === s ? "true" : void 0, children: [
          /* @__PURE__ */ l("span", { className: "sd-rubric__rlabel", children: y[s].label }),
          /* @__PURE__ */ l("span", { className: "sd-rubric__rrule", children: y[s].rule })
        ] }, s)) }),
        g !== null && _.key !== "unfinished" && /* @__PURE__ */ l("p", { className: "sd-rubric__avg", children: i.whyNotAverage(g, _.label) }),
        h.locked ? /* @__PURE__ */ r("p", { className: "sd-rubric__locked", children: [
          /* @__PURE__ */ l(H, { name: "locked", size: 16 }),
          i.signedOff
        ] }) : /* @__PURE__ */ l(M, { variant: "quiet", size: "sm", onClick: () => N({ ...k, [h.id]: {} }), disabled: !$.length, children: i.clear })
      ] })
    ] })
  ] });
}
export {
  i as R,
  V as a,
  y as b,
  Q as c,
  X as d,
  j as e,
  I as r
};
//# sourceMappingURL=Rubric-Btv_md5N.js.map
