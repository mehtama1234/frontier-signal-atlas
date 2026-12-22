import { jsx as e, jsxs as t, Fragment as q } from "react/jsx-runtime";
import { useState as w } from "react";
import { S as g } from "./ScrollFrame-CCLk9mps.js";
import { u as $, c as v } from "./utils-DHSPp2Zo.js";
import { a_ as d, aO as W } from "./ConnectionGraph-CA11u_cI.js";
import { N as x } from "./FigureMark-zebmVEjP.js";
import { E as A } from "./EvObject-Ck1DNA3E.js";
/* empty css                  */
/* empty css            */
function M(s) {
  const i = d.fields, r = [[i.byWhen, s.byWhen], [i.who, s.who]].filter(([, l]) => l == null).map(([l]) => ({ kind: "notStated", what: l }));
  return {
    claim: s.belief,
    tag: s.mark.kind,
    sourceWord: s.mark.how,
    source: s.source,
    sure: { vocab: "figure", word: s.mark.sure },
    missing: r,
    asOf: s.mark.asOf,
    sealed: s.lockedAt ?? void 0,
    fingerprint: s.fp ?? void 0
  };
}
const D = (s) => s.state === "held" || s.state === "stop", S = { draft: "draft", wait: "wait", held: "held", stop: "stop", overdue: "stop", cant: "draft" };
function k({ s }) {
  return /* @__PURE__ */ t("span", { className: v("sd-rq__v", `sd-rq__sv--${S[s]}`), children: [
    /* @__PURE__ */ e("span", { className: "sd-rq__vd", "aria-hidden": "true" }),
    d.verdict[s]
  ] });
}
function L(s) {
  return { draft: s.filter((i) => i.state === "draft").length, locked: s.filter((i) => i.state !== "draft").length, wait: s.filter((i) => i.state === "wait").length, scored: s.filter(D).length };
}
function E({ cards: s, from: i, days: r, months: l, today: _, todayWords: c, aria: y }) {
  const h = (o) => +(176 + Math.round((Date.parse(o) - Date.parse(i)) / 864e5) / r * 494).toFixed(1), p = 34 + s.length * 30 + 18;
  return /* @__PURE__ */ e(g, { label: d.timeFrame, className: "sd-frame--flat sd-rs__frame", children: /* @__PURE__ */ t("svg", { className: "sd-rs__svg", width: "674", height: p, viewBox: `0 0 674 ${p}`, role: "img", "aria-label": y, children: [
    l.map(([o, b]) => /* @__PURE__ */ t("g", { children: [
      /* @__PURE__ */ e("path", { d: `M${h(b)} 0V${p}`, fill: "none", stroke: "var(--line)", strokeWidth: "1" }),
      /* @__PURE__ */ e("text", { x: h(b) + 3, y: "12", className: "sd-rs__tw", fill: "var(--muted)", children: o })
    ] }, o)),
    s.map((o, b) => {
      const u = 34 + b * 30, a = o.lockDay ?? _, n = o.dueDay ?? _;
      return /* @__PURE__ */ t("g", { children: [
        /* @__PURE__ */ e("text", { x: "0", y: u + 4, className: "sd-rs__tn sd-rq__t13", fill: "var(--ink)", children: o.title }),
        /* @__PURE__ */ e("path", { d: `M${h(a)} ${u}H${h(n)}`, stroke: "var(--espresso)", strokeWidth: "6", strokeDasharray: o.lockDay ? void 0 : "2 6", strokeLinecap: "round" }),
        o.lockDay && /* @__PURE__ */ e("circle", { cx: h(o.lockDay), cy: u, r: "6", fill: "var(--espresso)" }),
        o.dueDay && /* @__PURE__ */ e("path", { d: `M${h(o.dueDay)} ${u - 9}v18`, fill: "none", stroke: "var(--ink)", strokeWidth: "2" }),
        o.resultDay && /* @__PURE__ */ e("rect", { x: h(o.resultDay) - 6, y: u - 6, width: "12", height: "12", fill: "var(--hold)", stroke: "var(--paper)", strokeWidth: "1.5" })
      ] }, o.title);
    }),
    /* @__PURE__ */ e("path", { d: `M${h(_)} 18V${p}`, fill: "none", stroke: "var(--rust)", strokeWidth: "2", strokeDasharray: "4 3" }),
    /* @__PURE__ */ e("text", { x: h(_), y: p - 2, textAnchor: "middle", className: "sd-rs__tn sd-rq__t13 sd-rq__rust", children: c })
  ] }) });
}
function T({ card: s, headingId: i }) {
  const r = s, l = (m) => `${m}${r.unit}`, _ = (m) => +(6 + m / r.max * 400).toFixed(1), c = d.fields, y = [[c.test, r.test], [c.count, r.count], [c.held, d.heldIf(l(r.held))], [c.stop, d.stopIf(l(r.stop))], [c.byWhen, r.byWhen], [c.who, r.who]], f = r.state === "draft" ? d.noScoreDraft : r.result == null ? d.waiting(r.byWhen ?? "") : r.resultWords ?? "";
  return /* @__PURE__ */ t(q, { children: [
    /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: r.kind }),
    /* @__PURE__ */ e("h3", { id: i, className: "sd-rs__h3", children: r.title }),
    /* @__PURE__ */ e(k, { s: r.state }),
    /* @__PURE__ */ e("dl", { className: "sd-rq__kv", children: y.map(([m, h]) => /* @__PURE__ */ t("div", { className: "sd-rq__kvrow", children: [
      /* @__PURE__ */ e("dt", { children: m }),
      /* @__PURE__ */ e("dd", { children: h ?? /* @__PURE__ */ e(x, { children: "Not stated" }) })
    ] }, m)) }),
    /* @__PURE__ */ e(g, { label: d.bandFrame, className: "sd-frame--flat sd-rs__frame", children: /* @__PURE__ */ t("svg", { className: "sd-rs__svg", width: "412", height: "64", viewBox: "0 0 412 64", role: "img", "aria-label": `On a scale of 0 to ${l(r.max)}: stop below ${l(r.stop)}, held at ${l(r.held)} or more${r.result != null ? `; the result, ${r.result}, is in the ${r.result < r.stop ? "stop" : "held"} band.` : "; no result yet."}`, children: [
      /* @__PURE__ */ e("rect", { x: "6", y: "18", width: +(_(r.stop) - 6).toFixed(1), height: "20", fill: "var(--hold-wash)", stroke: "var(--hold)", strokeWidth: "1.2", strokeDasharray: "3 2" }),
      /* @__PURE__ */ e("rect", { x: _(r.held), y: "18", width: +(406 - _(r.held)).toFixed(1), height: "20", fill: "var(--sand)", stroke: "var(--ink)", strokeWidth: "1.2" }),
      /* @__PURE__ */ e("text", { x: "8", y: "12", className: "sd-rs__tn sd-rq__t13", fill: "var(--hold)", children: d.stopBelow(l(r.stop)) }),
      /* @__PURE__ */ e("text", { x: "406", y: "12", textAnchor: "end", className: "sd-rs__tn sd-rq__t13", fill: "var(--ink)", children: d.heldAt(l(r.held)) }),
      /* @__PURE__ */ e("text", { x: "6", y: "54", textAnchor: "start", className: "sd-rs__tw", fill: "var(--muted)", children: "0" }),
      /* @__PURE__ */ e("text", { x: _(r.held), y: "54", textAnchor: "middle", className: "sd-rs__tw", fill: "var(--muted)", children: l(r.held) }),
      /* @__PURE__ */ e("text", { x: "406", y: "54", textAnchor: "end", className: "sd-rs__tw", fill: "var(--muted)", children: l(r.max) }),
      r.result != null && /* @__PURE__ */ e("path", { d: `M${_(r.result)} 12V44`, stroke: "var(--hold)", strokeWidth: "3" })
    ] }) }),
    /* @__PURE__ */ e(A, { ev: M(r), level: 4 }),
    !r.lockedAt && /* @__PURE__ */ t("div", { className: "sd-rq__draft", children: [
      /* @__PURE__ */ t("span", { className: "sd-rs__p sd-rs__small", children: [
        /* @__PURE__ */ e("b", { className: "sd-rs__strong", children: d.stillNeeded }),
        r.needed
      ] }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-rq__btn", "aria-disabled": "true", children: d.lock })
    ] }),
    /* @__PURE__ */ t("p", { className: "sd-rs__p sd-rs__small sd-rq__close", children: [
      /* @__PURE__ */ e("b", { className: "sd-rs__strong", children: d.result }),
      f
    ] })
  ] });
}
function O(s) {
  const [i, r] = w(0), [l, _] = w(2), c = $(void 0, "evs"), f = [null, "wait", "scored", "draft"][i], m = s.cards.map((a, n) => n).filter((a) => !f || (f === "scored" ? D(s.cards[a]) : s.cards[a].state === f)), h = (a) => a.state === "draft" ? d.draftLine(`${a.held}${a.unit}`, `${a.stop}${a.unit}`) : d.lockedLine(a.lockedAt ?? "", a.byWhen ?? "", a.who ?? ""), p = (a) => a.state === "draft" ? "Drafted · not locked" : `Locked ${a.lockedAt}${a.result != null ? ` · result ${a.result} of ${a.max}` : ` · by ${a.byWhen}`}`, o = L(s.cards), b = s.cards[l] ?? s.cards[0], u = (a) => {
    var n;
    return /* @__PURE__ */ t("span", { className: v("sd-rq__srow sd-rq__srow--demo", a), "aria-hidden": "true", children: [
      /* @__PURE__ */ e("span", { className: "sd-rs__strong", children: "2" }),
      /* @__PURE__ */ e("b", { className: "sd-rs__strong", children: (n = s.cards[1]) == null ? void 0 : n.title }),
      /* @__PURE__ */ e("span", {})
    ] });
  };
  return /* @__PURE__ */ t("div", { className: v("sd-rs", s.className), children: [
    /* @__PURE__ */ t("div", { className: "sd-rs__grid", children: [
      /* @__PURE__ */ t("div", { className: "sd-board__col sd-rs__gap", children: [
        /* @__PURE__ */ e("p", { className: "sd-board__label", children: "Desktop · the count · the ledger · the dates to scale" }),
        /* @__PURE__ */ t("header", { className: "sd-rs__band sd-rq__qband sd-rq__qband--s", children: [
          /* @__PURE__ */ e("span", { className: "sd-rs__k sd-rq__wide", children: s.kicker }),
          /* @__PURE__ */ t("div", { className: "sd-board__col sd-rs__gap", children: [
            /* @__PURE__ */ e("h2", { className: "sd-rs__h2 sd-rq__h2", children: s.headline }),
            /* @__PURE__ */ e("div", { className: "sd-rq__tally sd-rq__rule", children: [["draft", d.tally.draft], ["locked", d.tally.locked], ["wait", d.tally.wait], ["scored", d.tally.scored]].map(([a, n]) => /* @__PURE__ */ t("span", { className: "sd-board__col sd-rs__tight", children: [
              /* @__PURE__ */ e("span", { className: "sd-rq__big", children: o[a] }),
              /* @__PURE__ */ e("span", { className: "sd-rq__tl", children: n })
            ] }, a)) }),
            /* @__PURE__ */ e("p", { className: "sd-rs__p sd-rs__soft", children: s.rule })
          ] }),
          /* @__PURE__ */ t("svg", { width: "104", height: "130", viewBox: "0 0 120 150", "aria-hidden": "true", className: "sd-rs__spot", children: [
            /* @__PURE__ */ e("path", { d: "M24 30h72v90H24z", fill: "var(--band-accent)" }),
            /* @__PURE__ */ e("path", { d: "M24 30h72v90H24zM36 48h48M36 62h48M36 76h30M84 104a14 14 0 1 0 0 .1M78 104l4 4 8-8M60 10v20M48 20h24", fill: "none", stroke: "var(--on-band)", strokeWidth: "2", strokeLinecap: "round", strokeLinejoin: "round" })
          ] })
        ] }),
        /* @__PURE__ */ t("section", { className: "sd-rs__card sd-rq__flushb", "aria-labelledby": `${c}-l`, children: [
          /* @__PURE__ */ t("div", { className: "sd-rs__head sd-rq__wrap", children: [
            /* @__PURE__ */ e("h3", { id: `${c}-l`, className: "sd-rs__h3", children: d.ledger }),
            /* @__PURE__ */ e("div", { role: "group", "aria-label": d.show, className: "sd-rq__chips", children: d.filters.map((a, n) => /* @__PURE__ */ e("button", { type: "button", className: "sd-rq__chip", "aria-pressed": n === i, onClick: () => r(n), children: a }, a)) })
          ] }),
          /* @__PURE__ */ t("div", { role: "group", "aria-label": d.predictions, children: [
            m.map((a) => {
              const n = s.cards[a];
              return /* @__PURE__ */ t("button", { type: "button", className: "sd-rq__srow", "aria-pressed": a === l, onClick: () => _(a), children: [
                /* @__PURE__ */ e("span", { className: "sd-rs__strong sd-rq__rustt", children: a + 1 }),
                /* @__PURE__ */ t("span", { className: "sd-board__col sd-rs__tight", children: [
                  /* @__PURE__ */ e("b", { className: "sd-rs__strong", children: n.title }),
                  /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: h(n) })
                ] }),
                /* @__PURE__ */ e(k, { s: n.state })
              ] }, n.title);
            }),
            m.length === 0 && /* @__PURE__ */ e("p", { className: "sd-rs__p sd-rs__small sd-rq__none", children: d.noRows })
          ] })
        ] }),
        /* @__PURE__ */ t("section", { className: "sd-rs__card", "aria-labelledby": `${c}-d`, children: [
          /* @__PURE__ */ e("h3", { id: `${c}-d`, className: "sd-rs__h3", children: d.dates }),
          /* @__PURE__ */ e(E, { cards: s.cards, from: s.from, days: s.days, months: s.months, today: s.today, todayWords: s.todayWords, aria: s.timelineAria }),
          /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: d.datesKey })
        ] }),
        /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: s.source })
      ] }),
      /* @__PURE__ */ t("div", { className: "sd-board__col sd-rs__gap", children: [
        /* @__PURE__ */ e("p", { className: "sd-board__label", children: "One card · sealed · then scored" }),
        /* @__PURE__ */ e("section", { className: "sd-rs__card", "aria-labelledby": `${c}-c`, "aria-live": "polite", children: /* @__PURE__ */ e(T, { card: b, headingId: `${c}-c` }) }),
        /* @__PURE__ */ e("p", { className: "sd-board__label", children: "Phone · 390 · one card at a time" }),
        /* @__PURE__ */ t("div", { className: "sd-board__phone sd-rs__gap", children: [
          /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: s.kicker }),
          /* @__PURE__ */ e("span", { className: "sd-rs__h4", children: s.headline }),
          s.cards.map((a) => /* @__PURE__ */ t("div", { className: "sd-rq__prow", children: [
            /* @__PURE__ */ e("b", { className: "sd-rs__strong", children: a.title }),
            /* @__PURE__ */ e(k, { s: a.state }),
            /* @__PURE__ */ e("span", { className: "sd-rs__meta", children: p(a) })
          ] }, a.title))
        ] })
      ] })
    ] }),
    /* @__PURE__ */ t("section", { className: "sd-rq__states", "aria-label": "States", children: [
      /* @__PURE__ */ e("p", { className: "sd-board__label", children: "States" }),
      ["draft", "wait", "held", "stop", "overdue", "cant"].map((a) => /* @__PURE__ */ t("span", { className: "sd-rq__st", children: [
        /* @__PURE__ */ e(k, { s: a }),
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: d.stateNote[a] })
      ] }, a)),
      /* @__PURE__ */ t("span", { className: "sd-rq__st", children: [
        /* @__PURE__ */ e("span", { className: "sd-rq__btn", "aria-hidden": "true", "data-disabled": "true", children: d.lock }),
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: d.states.disabled })
      ] }),
      /* @__PURE__ */ t("span", { className: "sd-rq__st", children: [
        u("is-hover"),
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: d.states.hover })
      ] }),
      /* @__PURE__ */ t("span", { className: "sd-rq__st", children: [
        u("is-focus"),
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: d.states.focus })
      ] }),
      /* @__PURE__ */ t("span", { className: "sd-rq__st", children: [
        /* @__PURE__ */ e(x, { children: "Not stated" }),
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: d.states.gap })
      ] })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-rs__meta", children: W.sureRule })
  ] });
}
const F = {
  kicker: "Sealed predictions · case P23 · smart camera",
  headline: "Three predictions about the camera chip, locked before their answers exist.",
  rule: "The plan is written and locked before scoring, scored once, and shown either way.",
  today: "2026-11-30"
}, I = [
  {
    title: "What the chip must deliver",
    kind: "Test card · drafted",
    state: "draft",
    belief: "The analog chip delivers 1 W freed under the power cap (the whole product, at most). Our record for P23 judges that: can’t tell.",
    test: "Meter one device with the AI model on and off, three times each, and take the difference.",
    count: "watts added by the AI model (the whole product)",
    held: 1.14,
    stop: 0.5,
    max: 1.5,
    unit: " W",
    byWhen: null,
    who: null,
    lockedAt: null,
    fp: null,
    result: null,
    resultAt: null,
    needed: "by when, and who decides (a role, not a person’s name).",
    k: "proposal",
    how: "our proposal",
    sure: "Medium",
    asOf: "2026-11-12"
  },
  {
    title: "Who pays",
    kind: "Test card · locked",
    state: "wait",
    belief: "Pays for the AI: the camera maker (feature set per price class).",
    test: "Offer it, at the price you plan, to 10 named buyers. Count those who agree in writing.",
    count: "buyers of 10 agreeing in writing",
    held: 2,
    stop: 2,
    max: 10,
    unit: "",
    byWhen: "7 Jan 2027",
    who: "Product lead",
    lockedAt: "12 Nov 2026, 09:00",
    lockDay: "2026-11-12",
    dueDay: "2027-01-07",
    fp: "090b-064e-4211-99",
    result: null,
    resultAt: null,
    k: "proposal",
    how: "locked",
    sure: "High",
    asOf: "2026-11-12"
  },
  {
    title: "What the buyer pays",
    kind: "Test card · locked · example result",
    state: "stop",
    belief: "The buyer pays for a cap on revenue: one more AI feature inside the 12.95 W power class. Its value runs from nothing to a paid licence.",
    test: "Offer it, at the price you plan, to 10 named buyers. Count those who agree in writing.",
    count: "buyers of 10 agreeing in writing",
    held: 2,
    stop: 2,
    max: 10,
    unit: "",
    byWhen: "7 Jan 2027",
    who: "Product lead",
    lockedAt: "12 Nov 2026, 09:00",
    lockDay: "2026-11-12",
    dueDay: "2027-01-07",
    fp: "1017-a1e3-1443-93",
    result: 1,
    resultAt: "24 Dec 2026, 09:00",
    resultDay: "2026-12-24",
    k: "illustrative",
    how: "example state",
    sure: "Low",
    asOf: "2026-12-24"
  }
], N = F, C = {
  kicker: N.kicker,
  headline: N.headline,
  rule: N.rule,
  cards: I.map((s) => ({
    ...s,
    state: s.state,
    lockDay: "lockDay" in s ? s.lockDay : void 0,
    dueDay: "dueDay" in s ? s.dueDay : void 0,
    resultDay: "resultDay" in s ? s.resultDay : void 0,
    needed: "needed" in s ? s.needed : void 0,
    resultWords: s.result != null ? `Logged ${s.resultAt}: ${s.result} of ${s.max} ${s.count.replace(/^buyers of 10 /, "buyers ")}. The result met the stop rule locked before it was seen. The line is now Tested: failed.` : void 0,
    mark: { kind: s.k, how: s.how, sure: s.sure, asOf: s.asOf },
    source: "the P23 case record and its test cards (LcTestCard, LcMemo)"
  })),
  today: N.today,
  todayWords: "Today · 30 Nov 2026",
  from: "2026-11-01",
  days: 92,
  months: [["Nov 2026", "2026-11-01"], ["Dec 2026", "2026-12-01"], ["Jan 2027", "2027-01-01"]],
  timelineAria: "Dates from November 2026 to January 2027, to scale. Who pays and What the buyer pays: locked 12 Nov 2026, due 7 Jan 2027; What the buyer pays has an example result logged 24 Dec 2026. What the chip must deliver is a draft with no dates. Today: 30 Nov 2026.",
  source: "Source: the P23 case record and its test cards (LcTestCard, LcMemo). The scored card is the page’s own example state: every line borrowed and labelled."
};
function G(s) {
  return /* @__PURE__ */ e("div", { className: "sd-board", children: /* @__PURE__ */ e(O, { ...C, ...s }) });
}
export {
  C as E,
  E as S,
  G as a,
  T as b,
  O as c,
  M as d,
  L as s
};
//# sourceMappingURL=EvSealed-v_B8xgtE.js.map
