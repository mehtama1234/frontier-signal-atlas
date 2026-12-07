import { jsxs as s, jsx as e, Fragment as f } from "react/jsx-runtime";
import { useState as y } from "react";
import { S as _, G as w } from "./Status-CWRjdk7G.js";
import { M as u } from "./words-TLrjDgDv.js";
import { I as p } from "./icons-CT_oB0DN.js";
import { u as v, c as n } from "./utils-DHSPp2Zo.js";
/* empty css                  */
const r = {
  mapHead: "The map · pick a source",
  columns: ["The limit", "Where it shows up", "The theme or record", "Is there a real check?"],
  edge: (t, l) => `From ${t} to ${l}`,
  toCheck: (t) => `From ${t} to its check status`,
  happens: "What happens there",
  shortcut: "The shortcut that fails",
  check: "The real check",
  stops: "Where it stops",
  noStops: "Where this stops is not written up for this source.",
  missing: "Missing",
  keyHead: "How to read the boxes",
  key: {
    limit: "The limit",
    focus: "Where the score itself is built",
    full: "Real check: yes",
    half: "Real check: in part",
    gap: "Real check: not yet, a gap"
  },
  careHead: "Read with care",
  statesHead: "States",
  loading: "Loading",
  loadingNote: "Loading the sources. The limit shows first.",
  empty: "Empty",
  emptyText: "No source meets this limit yet.",
  emptyNote: "The limit stays, with one empty row drawn dashed.",
  error: "Error",
  errorText: "The sources could not be read. Showing the last saved copy.",
  tryAgain: "Try again"
};
function m({ label: t, down: l, className: o }) {
  return l ? /* @__PURE__ */ s("svg", { className: n("sd-lm__down", o), viewBox: "0 0 12 18", role: "img", "aria-label": t, focusable: "false", children: [
    /* @__PURE__ */ e("path", { d: "M6 0V11" }),
    /* @__PURE__ */ e("path", { className: "sd-lm__hd", d: "M1 10l5 8 5-8z" })
  ] }) : /* @__PURE__ */ s("svg", { className: n("sd-lm__ar", o), viewBox: "0 0 34 12", preserveAspectRatio: "xMaxYMid meet", role: "img", "aria-label": t, focusable: "false", children: [
    /* @__PURE__ */ e("path", { d: "M-400 6H27" }),
    /* @__PURE__ */ e("path", { className: "sd-lm__hd", d: "M26 1l8 5-8 5z" })
  ] });
}
function x({ text: t, limit: l, rows: o, care: k, initial: N = null, className: g }) {
  const [h, b] = y(N), c = v(void 0, "lm"), d = h == null ? void 0 : o[Math.min(h, o.length - 1)];
  return /* @__PURE__ */ s("div", { "data-sd-part": "LimitMap", className: n("sd-rs", "sd-lm", g), children: [
    /* @__PURE__ */ s("div", { className: "sd-lm__grid", children: [
      /* @__PURE__ */ s("div", { className: "sd-board__col sd-lm__col", children: [
        /* @__PURE__ */ e("p", { className: "sd-board__label", children: "Desktop · header · the map · the picked source" }),
        /* @__PURE__ */ s("header", { className: "sd-lm__open", children: [
          /* @__PURE__ */ e("p", { className: "sd-lm__title", children: t.kicker }),
          /* @__PURE__ */ e("p", { className: "sd-lm__line", children: t.line }),
          /* @__PURE__ */ s("div", { className: "sd-lm__about", children: [
            /* @__PURE__ */ e("h2", { className: "sd-lm__h2", children: l.title }),
            /* @__PURE__ */ e("span", { className: "sd-lm__qt", children: t.question }),
            /* @__PURE__ */ e(_, { kind: "reading" })
          ] })
        ] }),
        /* @__PURE__ */ s("section", { className: "sd-rs__card sd-lm__mapcard", "aria-labelledby": `${c}-m`, children: [
          /* @__PURE__ */ s("div", { className: "sd-rs__head", children: [
            /* @__PURE__ */ e("h3", { id: `${c}-m`, className: "sd-rs__h3", children: r.mapHead }),
            /* @__PURE__ */ e(_, { kind: "reading" })
          ] }),
          /* @__PURE__ */ s("div", { className: "sd-lm__map", children: [
            /* @__PURE__ */ s("div", { className: "sd-lm__limcell", children: [
              /* @__PURE__ */ e("p", { className: "sd-lm__ch", children: r.columns[0] }),
              /* @__PURE__ */ s("div", { className: "sd-lm__lim", children: [
                /* @__PURE__ */ e("b", { children: l.title }),
                /* @__PURE__ */ e("span", { children: l.text })
              ] })
            ] }),
            r.columns.slice(1).map((a, i) => /* @__PURE__ */ e("p", { className: n("sd-lm__ch", `sd-lm__c${i * 2 + 3}`), children: a }, a)),
            /* @__PURE__ */ e("ol", { className: "sd-lm__rows", children: o.map((a, i) => /* @__PURE__ */ s("li", { className: "sd-lm__row", children: [
              /* @__PURE__ */ e(m, { label: r.edge(l.title, a.source.title), className: "sd-lm__in" }),
              /* @__PURE__ */ s("button", { type: "button", className: "sd-lm__box sd-lm__src", "aria-pressed": i === h, onClick: () => b(i === h ? null : i), children: [
                /* @__PURE__ */ s("span", { children: [
                  /* @__PURE__ */ e("b", { children: a.source.title }),
                  ` · ${a.source.sub}`
                ] }),
                /* @__PURE__ */ e("span", { children: a.source.text }),
                i === h && /* @__PURE__ */ s("span", { className: "sd-lm__pk", children: [
                  /* @__PURE__ */ e(p, { name: "check", size: 16 }),
                  u.picked
                ] })
              ] }),
              /* @__PURE__ */ e(m, { label: r.edge(a.source.title, a.record.title) }),
              /* @__PURE__ */ s("div", { className: n("sd-lm__box", "sd-lm__rec", a.record.focus && "is-focus"), children: [
                /* @__PURE__ */ e("b", { children: a.record.title }),
                /* @__PURE__ */ e("span", { children: a.record.text })
              ] }),
              /* @__PURE__ */ e(m, { label: r.toCheck(a.record.title) }),
              /* @__PURE__ */ s("div", { className: n("sd-lm__box", "sd-lm__chk", `is-${a.check.kind}`), children: [
                /* @__PURE__ */ e("b", { children: a.check.title }),
                /* @__PURE__ */ e("span", { children: a.check.text })
              ] })
            ] }, a.source.title)) })
          ] })
        ] }),
        d && /* @__PURE__ */ s("section", { className: "sd-rs__card", "aria-labelledby": `${c}-d`, children: [
          /* @__PURE__ */ s("div", { className: "sd-rs__head", children: [
            /* @__PURE__ */ e("h3", { id: `${c}-d`, className: "sd-rs__h3", children: `${d.source.title} · ${d.source.sub}` }),
            /* @__PURE__ */ e(_, { kind: d.source.tag })
          ] }),
          /* @__PURE__ */ s("div", { className: "sd-lm__det", children: [
            /* @__PURE__ */ s("div", { className: "sd-lm__dbox", children: [
              /* @__PURE__ */ e("span", { className: "sd-lm__k", children: r.happens }),
              /* @__PURE__ */ e("p", { className: "sd-rs__p", children: d.happens })
            ] }),
            /* @__PURE__ */ s("div", { className: "sd-lm__dbox is-shortcut", children: [
              /* @__PURE__ */ e("span", { className: "sd-lm__k", children: r.shortcut }),
              /* @__PURE__ */ e("p", { className: "sd-rs__p", children: d.shortcut })
            ] }),
            /* @__PURE__ */ s("div", { className: "sd-lm__dbox", children: [
              /* @__PURE__ */ e("span", { className: "sd-lm__k", children: r.check }),
              /* @__PURE__ */ e("p", { className: "sd-rs__p", children: d.realCheck })
            ] }),
            /* @__PURE__ */ s("div", { className: "sd-lm__dbox", children: [
              /* @__PURE__ */ e("span", { className: "sd-lm__k", children: r.stops }),
              d.stops ? /* @__PURE__ */ e("p", { className: "sd-rs__p", children: d.stops }) : /* @__PURE__ */ s(f, { children: [
                /* @__PURE__ */ e(w, { kind: "notRecorded", children: r.missing }),
                /* @__PURE__ */ e("p", { className: "sd-rs__p sd-lm__s14", children: r.noStops })
              ] })
            ] })
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: d.from })
        ] })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-board__col sd-lm__col", children: [
        /* @__PURE__ */ e("p", { className: "sd-board__label", children: "Key · read with care · states · phone" }),
        /* @__PURE__ */ s("section", { className: "sd-rs__card", "aria-labelledby": `${c}-k`, children: [
          /* @__PURE__ */ e("h3", { id: `${c}-k`, className: "sd-rs__h3", children: r.keyHead }),
          /* @__PURE__ */ e("ul", { className: "sd-lm__key", children: ["limit", "focus", "full", "half", "gap"].map((a) => /* @__PURE__ */ s("li", { className: "sd-lm__ks", children: [
            /* @__PURE__ */ e("span", { className: n("sd-lm__sw", `is-${a}`), "aria-hidden": "true" }),
            r.key[a]
          ] }, a)) })
        ] }),
        /* @__PURE__ */ s("section", { className: "sd-rs__card sd-rs__sand", "aria-labelledby": `${c}-r`, children: [
          /* @__PURE__ */ e("h3", { id: `${c}-r`, className: "sd-rs__h3", children: r.careHead }),
          /* @__PURE__ */ e("ul", { className: "sd-lm__care", children: k.map((a) => /* @__PURE__ */ e("li", { children: a }, a)) })
        ] }),
        /* @__PURE__ */ s("section", { className: "sd-rs__card", "aria-labelledby": `${c}-s`, children: [
          /* @__PURE__ */ e("h3", { id: `${c}-s`, className: "sd-rs__h3", children: r.statesHead }),
          /* @__PURE__ */ s("div", { className: "sd-lm__states", children: [
            /* @__PURE__ */ s("div", { className: "sd-lm__stc", "aria-busy": "true", children: [
              /* @__PURE__ */ e("p", { className: "sd-board__label", children: r.loading }),
              /* @__PURE__ */ e("span", { className: "sd-lm__sk sd-lm__w90" }),
              /* @__PURE__ */ e("span", { className: "sd-lm__sk sd-lm__w70" }),
              /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: r.loadingNote })
            ] }),
            /* @__PURE__ */ s("div", { className: "sd-lm__stc sd-lm__dash", children: [
              /* @__PURE__ */ e("p", { className: "sd-board__label", children: r.empty }),
              /* @__PURE__ */ e("span", { className: "sd-rs__p sd-lm__s14", children: r.emptyText }),
              /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: r.emptyNote })
            ] }),
            /* @__PURE__ */ s("div", { className: "sd-lm__stc sd-lm__err", children: [
              /* @__PURE__ */ e("p", { className: "sd-board__label sd-lm__errl", children: r.error }),
              /* @__PURE__ */ e("span", { className: "sd-rs__p sd-lm__s14", children: r.errorText }),
              /* @__PURE__ */ s("button", { type: "button", className: "sd-lm__btn", children: [
                /* @__PURE__ */ e(p, { name: "retry", size: 16 }),
                r.tryAgain
              ] })
            ] })
          ] })
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-board__label", children: "Phone · 390 · one column, the limit first" }),
        /* @__PURE__ */ s("div", { className: "sd-board__phone sd-lm__phone", children: [
          /* @__PURE__ */ s("div", { className: "sd-lm__lim sd-lm__plim", children: [
            /* @__PURE__ */ e("b", { children: l.title }),
            /* @__PURE__ */ e("span", { children: l.text })
          ] }),
          o.map((a, i) => /* @__PURE__ */ s("div", { className: n("sd-lm__prow", i === h && "is-picked"), children: [
            /* @__PURE__ */ e("span", { className: "sd-rs__strong", children: `${a.source.title} · ${a.source.sub}` }),
            i === h && /* @__PURE__ */ s("span", { className: "sd-lm__pk", children: [
              /* @__PURE__ */ e(p, { name: "check", size: 16 }),
              u.picked
            ] }),
            /* @__PURE__ */ e("span", { className: "sd-rs__p sd-lm__s14", children: a.record.title }),
            /* @__PURE__ */ e(m, { label: r.toCheck(a.record.title), down: !0 }),
            /* @__PURE__ */ e("div", { className: n("sd-lm__box", "sd-lm__chk", "sd-lm__pchk", `is-${a.check.kind}`), children: /* @__PURE__ */ e("b", { children: a.check.title }) })
          ] }, a.source.title))
        ] })
      ] })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-rs__meta sd-lm__foot", children: t.source })
  ] });
}
const T = {
  kicker: "One limit, three kinds of evidence",
  question: "Pushing on a score that is not the goal: where does it show up, and is there a real check yet?",
  line: "Read left to right: the limit, where each source meets it, the theme or record that holds it, and whether a real check exists yet.",
  source: "Our reading: joining the three sources is ours. Sources: Stanford CS336 Lecture 16; NeurIPS 2026 reinforcement-learning papers; Walmart 2026 proxy statement."
}, R = { title: "Incentive or proxy gap", text: "Pushing on a score that is not the goal" }, $ = [
  {
    source: { title: "Course", sub: "CS336 Lecture 16", text: "A learned judge vs. a real check", tag: "public" },
    record: { title: "Verifiable rewards", text: "Unit tests and exact maths graders replace a learned judge" },
    check: { title: "Real check: yes", text: "for tasks with a checkable answer", kind: "full" },
    happens: "When a student is graded by a learned judge, fancy wording can earn a high score even when the work is wrong. Running the code or checking the maths answer closes that trick.",
    shortcut: "Grading how convincing an answer sounds, instead of whether it is right.",
    realCheck: "Unit tests and exact maths graders: the key has to turn the lock, not just look polished.",
    stops: "If the check is too narrow or leaks the test answers, a learner can still pass it without solving the task.",
    from: "From the course’s lecture on reinforcement learning with verifiable rewards."
  },
  {
    source: { title: "Conference", sub: "NeurIPS 2026", text: "Reinforcement learning and post-training · 591 slots", tag: "public" },
    record: { title: "Reward and preference learning", text: "113 of 591 slots · where the score is built", focus: !0 },
    check: { title: "Real check: in some papers", text: "results as the authors report them", kind: "half" },
    happens: "Reinforcement learning and post-training change behaviour through feedback, preference, reward or interaction.",
    shortcut: "Using one reward proxy, or reporting a clean-task gain as general improvement.",
    realCheck: "Some papers check against a verifier. Their results are as the authors report them; none here was rerun.",
    stops: null,
    from: "From the conference’s papers and abstracts, grouped into themes and subthemes."
  },
  {
    source: { title: "Company", sub: "Walmart", text: "Executive pay: 50% operating income, 50% sales", tag: "company" },
    record: { title: "Governance and control lens", text: "Partial · pay design disclosed, its effect not shown" },
    check: { title: "Real check: not yet · a gap", text: "needs matched baskets, pay, hours", kind: "gap" },
    happens: "For fiscal 2027 the annual cash plan for named executives, other than the outgoing chief executive, pays on operating income and sales, half each.",
    shortcut: "Reading financial measures as proof of what households, workers or sellers got.",
    realCheck: "Not yet. It needs a named place, population and period, a baseline, and direct measures such as matched-basket prices, pay, hours and injuries.",
    stops: "The proxy statement sets out the pay design; it does not show what that design caused.",
    from: "From the company’s 2026 proxy statement."
  }
], I = [
  "Joining the three sources is our reading; no source makes the cross-source claim.",
  "Conference counts are slots, not papers: one paper can sit in several subthemes.",
  "The company figures are its own pay design, as its proxy statement sets it out."
];
function A(t) {
  return /* @__PURE__ */ e("div", { className: "sd-board sd-xrl", children: /* @__PURE__ */ e(x, { text: T, limit: R, rows: $, care: I, ...t }) });
}
export {
  r as L,
  R as X,
  x as a,
  $ as b,
  A as c
};
//# sourceMappingURL=XrLimit-z0QtQ9jc.js.map
