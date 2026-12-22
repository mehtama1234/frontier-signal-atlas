import { jsxs as s, jsx as e, Fragment as K } from "react/jsx-runtime";
import { useState as Z } from "react";
import { I as F } from "./icons-CT_oB0DN.js";
import { D as ge } from "./creative-B1PyD4h8.js";
import { S as q } from "./Status-CWRjdk7G.js";
import { c as N, u as ne } from "./utils-DHSPp2Zo.js";
import { r as Y, u as _e, c as xe, l as ye } from "./core-BxmGU17i.js";
import { I as X } from "./IconButton-D1ZMSfvC.js";
import { S as $e } from "./ScrollFrame-CCLk9mps.js";
import { B as re } from "./Button-CeTM4X5b.js";
import { S as pe } from "./parts-DyFCF6pI.js";
import { S as ke, A as we } from "./words-TLrjDgDv.js";
/* empty css                */
import { c as me } from "./chance-XrEsnp9N.js";
import { L as oe } from "./Lever-B5pIhTM_.js";
import { h as J, i as I } from "./plots-words-BNmDeEgv.js";
import { S as ue } from "./Forms-CZrRuAZ7.js";
function Qe(t, a) {
  t.length || Y("useReviewDeck", "a deck needs at least one card.");
  const [c, i] = Z(0), [p, o] = Z(!1), [n, m] = Z(!1), [f, h] = Z([]), _ = t.length, x = f.length >= _, $ = (z) => {
    if (x || z === "kept" && !(n || p)) return;
    const v = [...f, z];
    h(v), i(c + 1), o(!1), m(!1), v.length >= _ && (a == null || a(t.filter((k, b) => v[b] === "kept").map((k) => k.id)));
  };
  return {
    i: c,
    flipped: p,
    seen: n,
    decided: f,
    finished: x,
    cur: t[Math.min(c, _ - 1)],
    kept: t.filter((z, v) => f[v] === "kept"),
    skipN: f.filter((z) => z === "skipped").length,
    canKeep: !x && (n || p),
    flip: () => {
      o(!p), m(!0);
    },
    keep: () => $("kept"),
    skip: () => $("skipped"),
    undo: () => {
      f.length && (h(f.slice(0, -1)), i(Math.max(0, c - 1)), o(!1), m(!0));
    },
    restart: () => {
      h([]), i(0), o(!1), m(!1);
    }
  };
}
const ze = (t, a) => t === "kept" ? "check" : t === "skipped" ? "minus" : a ? "plus" : null;
function Xe({ cards: t, deck: a, words: c = ge, className: i }) {
  const p = ne(void 0, "decktable"), o = t.length, n = a.finished ? 0 : Math.min(3, o - a.i - 1), m = a.finished ? c.finished : a.canKeep ? c.open : c.locked, f = (h, _, x) => /* @__PURE__ */ s("div", { className: "sd-dtab__side", children: [
    /* @__PURE__ */ s("div", { className: "sd-dtab__pile", role: "img", "aria-label": `${h} cards in the ${x} pile`, children: [
      /* @__PURE__ */ e("span", { className: "sd-dtab__empty" }),
      Array.from({ length: h }, ($, z) => /* @__PURE__ */ e("span", { className: N("sd-dtab__pc", `is-${_}`), "data-at": Math.min(z, 5) }, z))
    ] }),
    /* @__PURE__ */ s("span", { className: "sd-dtab__lab", children: [
      x === "kept" ? "Kept" : "Skipped",
      " · ",
      h
    ] })
  ] });
  return /* @__PURE__ */ s("div", { className: N("sd-dtab", i), children: [
    /* @__PURE__ */ s("div", { className: "sd-dtab__prog", children: [
      /* @__PURE__ */ s("div", { className: "sd-dtab__progrow", children: [
        /* @__PURE__ */ e("span", { className: "sd-dtab__lab", children: "Progress · one block per card" }),
        /* @__PURE__ */ e("span", { className: "sd-dtab__progtext", "aria-live": "polite", children: a.finished ? `All ${o} reviewed` : `Card ${a.i + 1} of ${o}` })
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-dtab__segs", role: "img", "aria-label": `Progress: ${a.kept.length} kept, ${a.skipN} skipped, ${o - a.decided.length} to go.`, children: t.map((h, _) => {
        const x = ze(a.decided[_], _ === a.i && !a.finished);
        return /* @__PURE__ */ e("span", { className: N("sd-dtab__seg", a.decided[_] && `is-${a.decided[_]}`, _ === a.i && !a.finished && "is-cur"), "aria-hidden": "true", children: x && /* @__PURE__ */ e(F, { name: x, size: 14 }) }, h.id);
      }) })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-dtab__table", children: [
      f(a.skipN, "skipped", "skipped"),
      /* @__PURE__ */ s("div", { className: "sd-dtab__stage", children: [
        Array.from({ length: n }, (h, _) => /* @__PURE__ */ e("span", { className: "sd-dtab__behind", "data-at": n - _, "aria-hidden": "true" }, _)),
        a.finished ? /* @__PURE__ */ s("section", { className: "sd-dtab__done", "aria-live": "polite", children: [
          /* @__PURE__ */ e("span", { className: "sd-dtab__lab is-on-dark", children: "Your shortlist" }),
          /* @__PURE__ */ s("span", { className: "sd-dtab__donebig", children: [
            "You kept ",
            a.kept.length,
            " of ",
            o
          ] }),
          a.kept.length > 0 && /* @__PURE__ */ e("ol", { children: a.kept.map((h) => /* @__PURE__ */ e("li", { children: h.line }, h.id)) }),
          a.kept.length === 0 && /* @__PURE__ */ e("p", { children: c.noneKept }),
          /* @__PURE__ */ e("span", { className: "sd-dtab__donenote", children: c.skippedNote(a.skipN) })
        ] }) : /* @__PURE__ */ s("div", { className: N("sd-dtab__card", a.flipped && "is-flipped"), children: [
          /* @__PURE__ */ s("section", { className: "sd-dtab__face", "aria-hidden": a.flipped, "aria-label": "Front of the card", children: [
            /* @__PURE__ */ s("div", { className: "sd-dtab__kick", children: [
              /* @__PURE__ */ e("span", { className: "sd-dtab__lab", children: a.cur.kicker }),
              /* @__PURE__ */ e(q, { kind: a.cur.status })
            ] }),
            /* @__PURE__ */ e("h2", { className: "sd-dtab__line", children: a.cur.line }),
            /* @__PURE__ */ e("span", { className: "sd-dtab__area", children: a.cur.area }),
            /* @__PURE__ */ s("div", { className: "sd-dtab__fig", children: [
              /* @__PURE__ */ e("span", { className: "sd-dtab__num", children: a.cur.value }),
              /* @__PURE__ */ e("span", { children: a.cur.label })
            ] }),
            /* @__PURE__ */ s("span", { className: "sd-dtab__fliphint", children: [
              /* @__PURE__ */ e(F, { name: "retry", size: 16 }),
              c.flipHint
            ] })
          ] }),
          /* @__PURE__ */ s("section", { className: "sd-dtab__face is-back", "aria-hidden": !a.flipped, "aria-label": "Back of the card", children: [
            /* @__PURE__ */ s("div", { className: "sd-dtab__kick is-start", children: [
              /* @__PURE__ */ e("span", { className: "sd-dtab__disc", children: /* @__PURE__ */ e(F, { name: "warning", size: 18 }) }),
              /* @__PURE__ */ e("span", { className: "sd-dtab__lab is-alert", children: c.notLabel })
            ] }),
            /* @__PURE__ */ e("p", { className: "sd-dtab__not", children: a.cur.not }),
            /* @__PURE__ */ s("div", { className: "sd-dtab__read", children: [
              /* @__PURE__ */ e("span", { className: "sd-dtab__lab", children: c.readLabel }),
              /* @__PURE__ */ e("span", { children: a.cur.read })
            ] })
          ] })
        ] })
      ] }),
      f(a.kept.length, "kept", "kept")
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-dtab__actions", children: [
      !a.finished && /* @__PURE__ */ s(K, { children: [
        /* @__PURE__ */ s("button", { type: "button", className: "sd-dtab__btn", onClick: a.skip, children: [
          /* @__PURE__ */ e(F, { name: "arrowRight", className: "sd-dtab__flipx", size: 18 }),
          "Skip"
        ] }),
        /* @__PURE__ */ s("button", { type: "button", className: "sd-dtab__btn", "aria-pressed": a.flipped, onClick: a.flip, children: [
          /* @__PURE__ */ e(F, { name: "retry", size: 18 }),
          a.flipped ? c.flipToFront : c.flipToBack
        ] }),
        /* @__PURE__ */ s("button", { type: "button", className: "sd-dtab__btn is-primary", disabled: !a.canKeep, "aria-describedby": `${p}-hint`, onClick: a.keep, children: [
          "Keep",
          /* @__PURE__ */ e(F, { name: "check", size: 18 })
        ] })
      ] }),
      a.finished && /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn is-primary", onClick: a.restart, children: "Start again" }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn is-quiet", disabled: !a.decided.length, onClick: a.undo, children: "Undo last" })
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-dtab__hint", id: `${p}-hint`, children: m })
  ] });
}
function es({ cards: t, deck: a, states: c, className: i }) {
  const p = t.length, o = Math.min(a.i + 1, p);
  return /* @__PURE__ */ s("div", { className: N("sd-dphone", i), children: [
    /* @__PURE__ */ e("div", { className: "sd-dphone__segs", "aria-hidden": "true", children: t.map((n, m) => /* @__PURE__ */ e("span", { className: N("sd-dtab__seg", a.decided[m] && `is-${a.decided[m]}`, m === a.i && !a.finished && "is-cur") }, n.id)) }),
    !a.finished && !a.flipped && /* @__PURE__ */ s("section", { className: "sd-dphone__face", children: [
      /* @__PURE__ */ s("div", { className: "sd-dtab__kick", children: [
        /* @__PURE__ */ s("span", { className: "sd-dtab__lab", children: [
          "Card ",
          o,
          " of ",
          p
        ] }),
        /* @__PURE__ */ e(q, { kind: a.cur.status })
      ] }),
      /* @__PURE__ */ e("h2", { className: "sd-dphone__line", children: a.cur.line }),
      /* @__PURE__ */ s("div", { className: "sd-dtab__fig", children: [
        /* @__PURE__ */ e("span", { className: "sd-dphone__num", children: a.cur.value }),
        /* @__PURE__ */ e("span", { children: a.cur.label })
      ] })
    ] }),
    !a.finished && a.flipped && /* @__PURE__ */ s("section", { className: "sd-dphone__face is-back", children: [
      /* @__PURE__ */ s("span", { className: "sd-dtab__lab is-alert", children: [
        "Card ",
        o,
        " · what it does not establish"
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-dphone__not", children: a.cur.not })
    ] }),
    a.finished && /* @__PURE__ */ s("section", { className: "sd-dphone__done", children: [
      /* @__PURE__ */ s("span", { className: "sd-dphone__donebig", children: [
        "You kept ",
        a.kept.length,
        " of ",
        p
      ] }),
      /* @__PURE__ */ s("span", { children: [
        "Skipped: ",
        a.skipN
      ] })
    ] }),
    !a.finished && /* @__PURE__ */ s("div", { className: "sd-dphone__row", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn", onClick: a.skip, children: "Skip" }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn", "aria-pressed": a.flipped, onClick: a.flip, children: "Flip" }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn is-primary", disabled: !a.canKeep, onClick: a.keep, children: "Keep" })
    ] }),
    a.finished && /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn is-primary", onClick: a.restart, children: "Start again" }),
    c && /* @__PURE__ */ s("div", { className: "sd-dphone__states", children: [
      /* @__PURE__ */ e("span", { className: "sd-dtab__lab", children: c.label }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn", tabIndex: -1, children: "Skip" }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn", "data-force": "focus", tabIndex: -1, children: c.focus }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtab__btn is-primary", disabled: !0, children: c.locked })
    ] })
  ] });
}
const Ce = (t) => t >= 10 ? String(Math.round(t)) : t.toFixed(1), ae = (t) => `${t} ${t === 1 ? "step" : "steps"}`;
function be({ p: t, n: a }) {
  const c = me(t / 100, a) * 100, i = `${Ce(c)}%`;
  return {
    pct: c,
    chance: i,
    sentence: a === 1 ? `With 1 step at ${t}%, it succeeds ${i} of the time.` : `With ${a} steps at ${t}%, all succeed ${i} of the time.`,
    inverse: a === 1 ? "To finish 90% of the time, a single step needs 90.0%." : `To keep the whole chain at 90%, each of the ${a} steps would need ${(Math.pow(0.9, 1 / a) * 100).toFixed(1)}%.`
  };
}
function Ne({ pct: t, label: a }) {
  return /* @__PURE__ */ s("svg", { className: "sd-xsheet__bar", width: "100%", height: "18", role: a ? "img" : void 0, "aria-label": a, "aria-hidden": a ? void 0 : !0, children: [
    /* @__PURE__ */ e("rect", { className: "sd-xsheet__bartrack", x: "0.75", y: "0.75", width: "99%", height: "16.5", rx: "3" }),
    /* @__PURE__ */ e("rect", { className: "sd-xsheet__barfill", x: "0.75", y: "0.75", width: `${Math.min(99, t).toFixed(2)}%`, height: "16.5", rx: "3" })
  ] });
}
function ss({ value: t, onChange: a, source: c, status: i = "reading", pRange: p = [80, 99], nRange: o = [1, 20], presets: n = [], stepStates: m = !1, className: f }) {
  const { p: h, n: _ } = t, { pct: x, chance: $, sentence: z, inverse: v } = be(t), k = Math.round(x);
  return /* @__PURE__ */ s("div", { className: N("sd-xsheet", f), children: [
    /* @__PURE__ */ s("div", { className: "sd-xsheet__card sd-xsheet__top", children: [
      /* @__PURE__ */ e("p", { className: "sd-xsheet__sentence", "aria-live": "polite", children: z }),
      /* @__PURE__ */ s("div", { className: "sd-xsheet__src", children: [
        /* @__PURE__ */ e(q, { kind: i }),
        /* @__PURE__ */ e("span", { children: c })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-xsheet__levers", children: [
      /* @__PURE__ */ e(oe, { label: "Success per step", value: h, min: p[0], max: p[1], onChange: (b) => a({ p: b, n: _ }), format: (b) => `${b}%`, lessLabel: "Lower success per step by 1 point", moreLabel: "Raise success per step by 1 point", ends: [`${p[0]}%`, `${p[1]}%`] }),
      /* @__PURE__ */ e(oe, { label: "Number of steps", value: _, min: o[0], max: o[1], onChange: (b) => a({ p: h, n: b }), format: ae, lessLabel: "One step fewer", moreLabel: "One step more", ends: [`${o[0]} step`, `${o[1]} steps`] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-xsheet__card sd-xsheet__chain", children: [
      /* @__PURE__ */ s("div", { className: "sd-xsheet__row", children: [
        /* @__PURE__ */ e("span", { className: "sd-xsheet__lab", children: "The chain · each dot fills to the chance of getting this far" }),
        /* @__PURE__ */ e("span", { className: "sd-xsheet__muted", children: `${ae(_)}, each at ${h}%` })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-xsheet__dots", role: "img", "aria-label": `${_} dots in a row. The first is ${h}% full; each later dot is a little emptier; the last shows the chance that every step succeeded.`, children: [
        Array.from({ length: _ }, (b, M) => /* @__PURE__ */ s("svg", { className: "sd-xsheet__dot", width: "22", height: "22", viewBox: "0 0 22 22", "aria-hidden": "true", children: [
          /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("clipPath", { id: `xs-${M}-${_}-${h}`, children: /* @__PURE__ */ e("rect", { x: "0", y: 22 * (1 - me(h / 100, M + 1)), width: "22", height: "22" }) }) }),
          /* @__PURE__ */ e("circle", { className: "sd-xsheet__ring", cx: "11", cy: "11", r: "10" }),
          /* @__PURE__ */ e("circle", { className: "sd-xsheet__fill", cx: "11", cy: "11", r: "10", clipPath: `url(#xs-${M}-${_}-${h})` })
        ] }, M)),
        /* @__PURE__ */ s("span", { className: "sd-xsheet__done", children: [
          /* @__PURE__ */ e(F, { name: "arrowRight" }),
          "done"
        ] })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-xsheet__pair", children: [
      /* @__PURE__ */ s("div", { className: "sd-xsheet__card sd-xsheet__answer", children: [
        /* @__PURE__ */ e("span", { className: "sd-xsheet__lab", children: "Chance that every step succeeds" }),
        /* @__PURE__ */ e("span", { className: "sd-xsheet__big", children: $ }),
        /* @__PURE__ */ e(Ne, { pct: x, label: `Bar from 0 to 100%, filled to ${$}.` }),
        /* @__PURE__ */ s("div", { className: "sd-xsheet__ends", children: [
          /* @__PURE__ */ e("span", { children: "0" }),
          /* @__PURE__ */ e("span", { children: "Bar runs from 0 to 100%" }),
          /* @__PURE__ */ e("span", { children: "100%" })
        ] }),
        /* @__PURE__ */ s("p", { className: "sd-xsheet__inverse", children: [
          v,
          " ",
          /* @__PURE__ */ e("span", { className: "sd-xsheet__muted", children: "(calculated)" })
        ] })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-xsheet__card sd-xsheet__runs", children: [
        /* @__PURE__ */ e("span", { className: "sd-xsheet__lab", children: "100 imagined runs" }),
        /* @__PURE__ */ e("div", { className: "sd-xsheet__grid", role: "img", "aria-label": `${k} of 100 squares filled: runs where every step succeeded.`, children: Array.from({ length: 100 }, (b, M) => /* @__PURE__ */ e("span", { className: N("sd-xsheet__sq", M < k && "is-on") }, M)) }),
        /* @__PURE__ */ e("span", { className: "sd-xsheet__muted", children: "Filled: all steps worked. Empty: one or more failed." })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-xsheet__try", children: [
      n.length > 0 && /* @__PURE__ */ s("div", { className: "sd-xsheet__presets", role: "group", "aria-label": "Try", children: [
        /* @__PURE__ */ e("span", { className: "sd-xsheet__lab", "aria-hidden": "true", children: "Try" }),
        n.map((b) => /* @__PURE__ */ e("button", { type: "button", className: "sd-xsheet__pb", "aria-pressed": b.p === h && b.n === _, onClick: () => a({ p: b.p, n: b.n }), children: b.label }, b.label))
      ] }),
      m && /* @__PURE__ */ s("div", { className: "sd-xsheet__states", children: [
        /* @__PURE__ */ e("span", { className: "sd-xsheet__lab", children: "Step button" }),
        /* @__PURE__ */ e(X, { label: "Example: default", icon: /* @__PURE__ */ e(F, { name: "plus" }), tabIndex: -1 }),
        /* @__PURE__ */ e(X, { label: "Example: keyboard focus", icon: /* @__PURE__ */ e(F, { name: "plus" }), tabIndex: -1, "data-force": "focus" }),
        /* @__PURE__ */ e(X, { label: "Example: at the limit", icon: /* @__PURE__ */ e(F, { name: "plus" }), disabled: !0 }),
        /* @__PURE__ */ e("span", { className: "sd-xsheet__muted", children: "default · focus · at limit" })
      ] })
    ] })
  ] });
}
function as({ value: t, onChange: a, headline: c, area: i, basis: p, status: o = "reading", pRange: n = [80, 99], nRange: m = [1, 20], note: f, className: h }) {
  const _ = ne(void 0, "xph"), { p: x, n: $ } = t, { pct: z, chance: v } = be(t);
  return /* @__PURE__ */ s("div", { className: N("sd-xphone", h), children: [
    /* @__PURE__ */ s("span", { className: "sd-xphone__tags", children: [
      /* @__PURE__ */ e(q, { kind: o }),
      /* @__PURE__ */ e("span", { className: "sd-xsheet__lab", children: i })
    ] }),
    /* @__PURE__ */ e("h2", { className: "sd-xphone__head", children: c }),
    /* @__PURE__ */ e("span", { className: "sd-xsheet__muted sd-xphone__basis", children: p }),
    /* @__PURE__ */ s("div", { className: "sd-xphone__answer", children: [
      /* @__PURE__ */ e("span", { className: "sd-xphone__big", children: v }),
      /* @__PURE__ */ e("span", { children: `chance all ${ae($)} succeed, at ${x}% each` })
    ] }),
    /* @__PURE__ */ e(Ne, { pct: z }),
    /* @__PURE__ */ s("div", { className: "sd-xphone__lever", children: [
      /* @__PURE__ */ s("label", { className: "sd-lever__label", htmlFor: `${_}-p`, children: [
        "Success per step ",
        /* @__PURE__ */ e("strong", { className: "sd-lever__value", children: `${x}%` })
      ] }),
      /* @__PURE__ */ e("input", { id: `${_}-p`, className: "sd-lever__range", type: "range", min: n[0], max: n[1], step: 1, value: x, "aria-valuetext": `${x}% per step`, onChange: (k) => a({ p: Number(k.target.value), n: $ }) })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-xphone__lever", children: [
      /* @__PURE__ */ s("label", { className: "sd-lever__label", htmlFor: `${_}-n`, children: [
        "Number of steps ",
        /* @__PURE__ */ e("strong", { className: "sd-lever__value", children: ae($) })
      ] }),
      /* @__PURE__ */ e("input", { id: `${_}-n`, className: "sd-lever__range", type: "range", min: m[0], max: m[1], step: 1, value: $, "aria-valuetext": ae($), onChange: (k) => a({ p: x, n: Number(k.target.value) }) })
    ] }),
    f && /* @__PURE__ */ e("p", { className: "sd-xphone__note", children: f })
  ] });
}
const Me = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];
function ns({ facts: t, lenses: a, value: c, onChange: i, note: p, className: o }) {
  const n = a.find((_) => _.id === c) ?? a[0], m = { lead: 0, support: 1, background: 2 }, f = t.map((_, x) => {
    var $;
    return { ..._, k: x, w: n.weights[_.id], note: ($ = n.notes) == null ? void 0 : $[_.id] };
  }).filter((_) => _.w === "lead").sort((_, x) => m[_.w] - m[x.w] || _.k - x.k), h = t.length - f.length;
  return /* @__PURE__ */ s("div", { className: N("sd-lensph", o), children: [
    /* @__PURE__ */ e("div", { className: "sd-lensph__tabs", role: "group", "aria-label": "Lens", children: a.map((_) => /* @__PURE__ */ e("button", { type: "button", className: "sd-lensph__tab", "aria-pressed": _.id === n.id, onClick: () => i(_.id), children: _.name }, _.id)) }),
    /* @__PURE__ */ s("div", { className: "sd-lensph__card", children: [
      /* @__PURE__ */ e("span", { className: "sd-lensph__q", children: n.q }),
      f.map((_) => /* @__PURE__ */ s("div", { className: "sd-lensph__fact", children: [
        /* @__PURE__ */ e("span", { children: _.text }),
        _.note && /* @__PURE__ */ e("span", { className: "sd-lensph__note", children: _.note })
      ] }, _.id)),
      /* @__PURE__ */ e("span", { className: "sd-lensph__rest", children: `${h} more facts fold under "All ${Me[t.length] ?? t.length} facts"` })
    ] }),
    p && /* @__PURE__ */ e("span", { className: "sd-lensph__foot", children: p })
  ] });
}
const Se = {
  chip: /* @__PURE__ */ e("svg", { width: "16", height: "16", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", children: /* @__PURE__ */ e("path", { d: "M7 7h10v10H7zM9 3v4M15 3v4M9 17v4M15 17v4" }) }),
  heat: /* @__PURE__ */ e("svg", { width: "16", height: "16", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", children: /* @__PURE__ */ e("path", { d: "M12 3c2 3 4 5 4 8a4 4 0 0 1-8 0c0-3 2-5 4-8z" }) }),
  clock: /* @__PURE__ */ s("svg", { width: "16", height: "16", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M12 7v5l3 2" })
  ] })
};
function ve(t, a, c, i) {
  const p = t.slice(1, a + 1).map((n) => n.pinned), o = ["no", "one", "two", "three", "four", "five", "six"][p.length] ?? String(p.length);
  return p.length === 0 ? `A square marked ${c} ${i}, highlighted. No outer rings are shown yet.` : `The ${c} ${i} square inside ${o} ring${p.length === 1 ? "" : "s"}: ${p.join("; ")}.`;
}
function fe({ steps: t, k: a, value: c, valueLabel: i, labels: p }) {
  let o = /* @__PURE__ */ s("div", { className: N("sd-bnd__core", a === 0 && "is-cur"), children: [
    /* @__PURE__ */ e("span", { className: "sd-bnd__cn", children: c }),
    i && /* @__PURE__ */ e("span", { className: "sd-bnd__cl", children: i })
  ] });
  for (let n = 1; n < t.length; n++) {
    const m = t[n];
    o = /* @__PURE__ */ s("div", { className: N("sd-bnd__ring", a === n ? "is-on is-cur" : a > n ? "is-on" : "is-off"), children: [
      p && m.ring && /* @__PURE__ */ s("span", { className: "sd-bnd__rl", "aria-hidden": "true", children: [
        m.icon && Se[m.icon],
        m.ring
      ] }),
      o
    ] });
  }
  return /* @__PURE__ */ e(K, { children: o });
}
function ts({ steps: t, value: a, onChange: c, markerStates: i = !1, className: p }) {
  const o = a === t.length - 1;
  return /* @__PURE__ */ s("div", { className: N("sd-bnd__steps", p), children: [
    /* @__PURE__ */ e("ol", { className: "sd-bnd__list", children: t.map((n, m) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ s("button", { type: "button", className: N("sd-bnd__st", m === a && "is-on", m < a && "is-done"), "aria-current": m === a ? "step" : void 0, onClick: () => c(m), children: [
      /* @__PURE__ */ e("span", { className: "sd-bnd__num", "aria-hidden": "true", children: m + 1 }),
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("span", { className: "sd-bnd__stt", children: n.title }),
        m === a && /* @__PURE__ */ e("span", { className: "sd-bnd__stb", children: n.body })
      ] })
    ] }) }, n.title)) }),
    /* @__PURE__ */ s("div", { className: "sd-bnd__nav", children: [
      /* @__PURE__ */ s("button", { type: "button", className: "sd-bnd__nb", disabled: a === 0, onClick: () => c(a - 1), children: [
        /* @__PURE__ */ e(F, { name: "chevronLeft" }),
        "Back"
      ] }),
      /* @__PURE__ */ s("button", { type: "button", className: "sd-bnd__nb is-primary", onClick: () => c(o ? 0 : a + 1), children: [
        o ? "Start again" : "Next",
        /* @__PURE__ */ e(F, { name: o ? "undo" : "chevronRight" })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-bnd__count", "aria-live": "polite", children: `Step ${a + 1} of ${t.length}` })
    ] }),
    i && /* @__PURE__ */ s("div", { className: "sd-bnd__states", children: [
      /* @__PURE__ */ e("span", { className: "sd-bnd__lab", children: "Step marker states" }),
      /* @__PURE__ */ e("div", { className: "sd-bnd__staterow", "aria-hidden": "true", children: ["Ahead", "Current", "Read", "Focus"].map((n) => /* @__PURE__ */ s("div", { className: "sd-bnd__sts", children: [
        /* @__PURE__ */ e("span", { className: N("sd-bnd__num", n === "Current" && "is-cur", n === "Read" && "is-done"), "data-force": n === "Focus" ? "focus" : void 0, children: "2" }),
        /* @__PURE__ */ e("span", { children: n })
      ] }, n)) })
    ] })
  ] });
}
function ls({ steps: t, value: a, figure: c, figureLabel: i, className: p }) {
  const o = t[a];
  return /* @__PURE__ */ s("div", { className: N("sd-bnd__picwrap", p), children: [
    /* @__PURE__ */ s("div", { className: "sd-bnd__card", children: [
      /* @__PURE__ */ e("div", { className: "sd-bnd__pic", role: "img", "aria-label": ve(t, a, c, i), children: /* @__PURE__ */ e(fe, { steps: t, k: a, value: c, valueLabel: i, labels: !0 }) }),
      /* @__PURE__ */ s("div", { className: "sd-bnd__meterwrap", children: [
        /* @__PURE__ */ e("div", { className: "sd-bnd__meter", "aria-hidden": "true", children: t.map((n, m) => /* @__PURE__ */ e("span", { className: N("sd-bnd__seg", m === 0 ? "is-m" : m <= a && "is-d") }, m)) }),
        /* @__PURE__ */ e("span", { className: "sd-bnd__muted", children: `Boundaries drawn: ${a + 1} of ${t.length}. The figure covers the inner one only.` })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-bnd__tagrow", children: [
      /* @__PURE__ */ e(q, { kind: o.status }),
      /* @__PURE__ */ e("span", { className: "sd-bnd__muted", children: "Tag follows the step." })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-bnd__key", children: "One block per segment: solid is measured, dashed is drawn but not measured, dotted is not yet shown." })
  ] });
}
function ds({ steps: t, value: a, onChange: c, figure: i, figureLabel: p, area: o, note: n, className: m }) {
  const f = t[a], h = a === t.length - 1;
  return /* @__PURE__ */ s("div", { className: N("sd-bnd__phone", m), children: [
    /* @__PURE__ */ s("div", { className: "sd-bnd__phonetop", children: [
      /* @__PURE__ */ e("div", { className: "sd-bnd__pic is-mini", role: "img", "aria-label": ve(t, a, i, p), children: /* @__PURE__ */ e(fe, { steps: t, k: a, value: i, labels: !1 }) }),
      /* @__PURE__ */ s("div", { className: "sd-bnd__pinned", children: [
        /* @__PURE__ */ e("span", { className: "sd-bnd__lab", children: "Pinned" }),
        /* @__PURE__ */ e("span", { className: "sd-bnd__ringname", children: f.pinned }),
        /* @__PURE__ */ e("div", { className: "sd-bnd__dots", "aria-hidden": "true", children: t.map((_, x) => /* @__PURE__ */ e("span", { className: N("sd-bnd__dot", x <= a && "is-on") }, x)) })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-bnd__phonebody", children: [
      /* @__PURE__ */ e("span", { className: "sd-bnd__lab", children: `${o} · step ${a + 1} of ${t.length}` }),
      /* @__PURE__ */ e("h2", { className: "sd-bnd__h", children: f.title }),
      /* @__PURE__ */ e("p", { className: "sd-bnd__body", children: f.body }),
      n && /* @__PURE__ */ e("p", { className: "sd-bnd__note", children: n }),
      /* @__PURE__ */ s("div", { className: "sd-bnd__nav", children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-bnd__nb", disabled: a === 0, onClick: () => c(a - 1), children: "Back" }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-bnd__nb is-primary", onClick: () => c(h ? 0 : a + 1), children: h ? "Start again" : "Next" })
      ] })
    ] })
  ] });
}
const V = 690, U = 500, Ae = [[24, 50], [172, 50], [24, 0], [172, 0]], Be = (t) => t === "reading" ? "is-reading" : t === "illustrative" ? "is-illustrative" : "";
function is({ areas: t, findings: a, readHref: c = (n) => n.href, initial: i = 1, phoneNote: p, className: o }) {
  for (const d of a) t.some((y) => y.id === d.area) || Y("FindingsZoomMap", `finding ${d.n} names an area that is not there (${d.area}).`);
  const [n, m] = Z(1), [f, h] = Z([V / 2, U / 2]), [_, x] = Z(i), $ = new Map(t.map((d) => [d.id, d])), z = /* @__PURE__ */ new Map(), v = /* @__PURE__ */ new Map();
  for (const d of a) {
    const y = $.get(d.area), C = z.get(d.area) ?? 0;
    z.set(d.area, C + 1);
    const [g] = Ae[C % 4], j = C < 2 ? y.h < 120 ? 38 : 50 : 50 + Math.round((y.h - 50) / 2);
    v.set(d.n, [y.x + g, y.y + j]);
  }
  const k = (d, y, C) => Math.max(y, Math.min(C, d)), b = k(V / 2 - f[0] * n, V - V * n, 0), M = k(U / 2 - f[1] * n, U - U * n, 0), E = (d) => d * n + b, W = (d) => d * n + M, H = a.length, B = Math.max(0, a.findIndex((d) => d.n === _)), T = a[B], D = (d) => {
    const y = v.get(d);
    x(d), m(Math.max(n, 2)), h([y[0] + 70, y[1] + 20]);
  };
  let O = null;
  if (n > 1) {
    const d = -b / n + V / n / 2, y = -M / n + U / n / 2;
    for (const C of t) d >= C.x && d <= C.x + C.w && y >= C.y && y <= C.y + C.h && (O = C);
  }
  const P = 0.2, S = (d) => {
    const y = a.filter((C) => C.area === d).length;
    return y === 1 ? "1 finding" : `${y} findings`;
  }, R = c(T);
  return /* @__PURE__ */ s("div", { className: N("sd-zmap", o), children: [
    /* @__PURE__ */ s("div", { className: "sd-zmap__main", children: [
      /* @__PURE__ */ s("div", { className: "sd-zmap__vp", children: [
        /* @__PURE__ */ s("svg", { className: "sd-zmap__svg", viewBox: `0 0 ${V} ${U}`, "data-z": n, children: [
          t.map((d) => /* @__PURE__ */ s("g", { children: [
            /* @__PURE__ */ e("rect", { className: N("sd-zmap__reg", (O == null ? void 0 : O.id) === d.id && "is-on"), x: E(d.x), y: W(d.y), width: d.w * n, height: d.h * n, rx: 6 }),
            /* @__PURE__ */ e("foreignObject", { x: E(d.x) + 10, y: W(d.y) + 8, width: Math.max(160, d.w * n - 20), height: 34, children: /* @__PURE__ */ s("button", { type: "button", className: "sd-zmap__rb", "aria-label": `Zoom to ${d.label}, ${S(d.id)}`, onClick: () => {
              m(2), h([d.x + d.w / 2, d.y + d.h / 2]);
            }, children: [
              /* @__PURE__ */ e("span", { className: "sd-zmap__disc", "aria-hidden": "true", children: /* @__PURE__ */ e(F, { name: d.icon, size: 14 }) }),
              /* @__PURE__ */ s("span", { children: [
                d.label,
                " ",
                /* @__PURE__ */ s("small", { children: [
                  "· ",
                  S(d.id)
                ] })
              ] })
            ] }) })
          ] }, d.id)),
          a.map((d) => {
            const [y, C] = v.get(d.n);
            return /* @__PURE__ */ e("foreignObject", { x: E(y), y: W(C), width: n > 1 ? 140 * n : 44, height: n > 1 ? 60 * n : 44, children: /* @__PURE__ */ s("button", { type: "button", className: N("sd-zmap__fb", d.n === _ && "is-sel"), "aria-pressed": d.n === _, "aria-label": `Finding ${d.n}: ${d.line}. ${ke[d.status]}.`, onClick: () => D(d.n), children: [
              /* @__PURE__ */ e("span", { className: N("sd-zmap__dot", Be(d.status)), "aria-hidden": "true", children: d.n }),
              n > 1 && /* @__PURE__ */ e("span", { className: "sd-zmap__fl", "aria-hidden": "true", children: d.line })
            ] }) }, d.n);
          })
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-zmap__tools", children: [
          /* @__PURE__ */ e(X, { label: "Zoom in", icon: /* @__PURE__ */ e(F, { name: "plus" }), disabled: n >= 3, onClick: () => {
            const d = v.get(_);
            m(Math.min(3, n + 1)), h([d[0] + 70, d[1] + 20]);
          } }),
          /* @__PURE__ */ e(X, { label: "Zoom out", icon: /* @__PURE__ */ e(F, { name: "minus" }), disabled: n <= 1, onClick: () => m(Math.max(1, n - 1)) }),
          /* @__PURE__ */ e(X, { label: "Show the whole map", icon: /* @__PURE__ */ e(F, { name: "expand" }), onClick: () => {
            m(1), h([V / 2, U / 2]);
          } })
        ] })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-zmap__key", children: [
        /* @__PURE__ */ e("span", { className: "sd-zmap__lab", children: "Dot outline = kind of evidence" }),
        /* @__PURE__ */ s("span", { className: "sd-zmap__ki", children: [
          /* @__PURE__ */ e("span", { className: "sd-zmap__dot is-key", "aria-hidden": "true" }),
          "Public evidence or company report"
        ] }),
        /* @__PURE__ */ s("span", { className: "sd-zmap__ki", children: [
          /* @__PURE__ */ e("span", { className: "sd-zmap__dot is-key is-reading", "aria-hidden": "true" }),
          "Our reading"
        ] }),
        /* @__PURE__ */ s("span", { className: "sd-zmap__ki", children: [
          /* @__PURE__ */ e("span", { className: "sd-zmap__dot is-key is-illustrative", "aria-hidden": "true" }),
          "Illustrative"
        ] })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-zmap__side", children: [
      /* @__PURE__ */ e("span", { className: "sd-zmap__lab", children: "Side card · the same card is the phone sheet, 390 wide" }),
      /* @__PURE__ */ s("div", { className: "sd-zmap__card", children: [
        /* @__PURE__ */ s("div", { className: "sd-zmap__kick", children: [
          /* @__PURE__ */ s("span", { className: "sd-zmap__lab", children: [
            "Finding ",
            T.n,
            " of ",
            H,
            " · ",
            T.kicker
          ] }),
          /* @__PURE__ */ e(q, { kind: T.status })
        ] }),
        /* @__PURE__ */ e("h2", { className: "sd-zmap__line", "aria-live": "polite", children: T.line }),
        /* @__PURE__ */ s("span", { className: "sd-zmap__area", children: [
          /* @__PURE__ */ e("span", { className: "sd-zmap__disc", "aria-hidden": "true", children: /* @__PURE__ */ e(F, { name: $.get(T.area).icon, size: 14 }) }),
          $.get(T.area).label
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-zmap__fig", children: [
          T.value && /* @__PURE__ */ e("span", { className: "sd-zmap__num", children: T.value }),
          /* @__PURE__ */ e("span", { children: T.label })
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-zmap__nav", children: [
          /* @__PURE__ */ s("button", { type: "button", className: "sd-zmap__nb", onClick: () => D(a[(B - 1 + H) % H].n), children: [
            /* @__PURE__ */ e(F, { name: "chevronLeft" }),
            "Previous"
          ] }),
          /* @__PURE__ */ s("button", { type: "button", className: "sd-zmap__nb", onClick: () => D(a[(B + 1) % H].n), children: [
            "Next",
            /* @__PURE__ */ e(F, { name: "chevronRight" })
          ] }),
          R && /* @__PURE__ */ e("a", { className: "sd-zmap__nb is-link", href: R, children: "Read it" })
        ] })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-zmap__where", children: [
        /* @__PURE__ */ s("svg", { className: "sd-zmap__mm", viewBox: `0 0 ${V * P} ${U * P}`, role: "img", "aria-label": `Small map of the ${t.length === 5 ? "five" : t.length} areas; the outlined box shows the part in view.`, children: [
          t.map((d) => /* @__PURE__ */ e("rect", { className: "sd-zmap__mr", x: d.x * P, y: d.y * P, width: d.w * P, height: d.h * P }, d.id)),
          /* @__PURE__ */ e("rect", { className: "sd-zmap__mv", x: -b / n * P, y: -M / n * P, width: V / n * P, height: U / n * P })
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-zmap__wtext", children: [
          /* @__PURE__ */ e("span", { className: "sd-zmap__lab", children: "Where you are" }),
          /* @__PURE__ */ e("span", { className: "sd-zmap__wz", "aria-live": "polite", children: n === 1 ? "Whole map · zoom 1×" : `${O ? O.label : "Between areas"} · zoom ${n}×` }),
          /* @__PURE__ */ e("span", { className: "sd-zmap__wd", children: n === 1 ? "Areas and numbers only. Zoom in to read the headlines." : "Headlines showing. Zoom out to see all five areas." })
        ] })
      ] }),
      p && /* @__PURE__ */ e("p", { className: "sd-zmap__note", children: p })
    ] })
  ] });
}
function rs({ noun: t, months: a, notes: c = [], value: i, onChange: p, scale: o, noNote: n = "No note for this month.", states: m, exampleSplit: f = !0, className: h }) {
  const _ = a.reduce((b, M) => b + M.n, 0), x = a.slice(0, i + 1).reduce((b, M) => b + M.n, 0), $ = (b) => b < i ? "past" : b === i ? "now" : "next", z = c.find((b) => b.m === i), v = a[i], k = (b) => p(Math.max(0, Math.min(a.length - 1, b)));
  return /* @__PURE__ */ s("div", { className: N("sd-tscrubph", h), children: [
    /* @__PURE__ */ s("p", { className: "sd-tscrubph__big", children: [
      /* @__PURE__ */ e("strong", { children: x }),
      /* @__PURE__ */ e("span", { children: `of ${_} ${t} by ${v.end}` })
    ] }),
    /* @__PURE__ */ e("ul", { className: "sd-tscrubph__rows", "aria-label": `${t[0].toUpperCase()}${t.slice(1)} per month${f ? ", example split" : ""}: ${a.map((b) => `${b.name} ${b.n}`).join(", ")}. Showing up to ${v.name}.`, children: a.map((b, M) => /* @__PURE__ */ s("li", { className: `is-${$(M)}`, children: [
      /* @__PURE__ */ e("span", { children: b.short }),
      /* @__PURE__ */ e("svg", { width: b.n * 24 + 2, height: "18", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-tscrub__bar", x: "1", y: "1", width: b.n * 24, height: "16" }) }),
      /* @__PURE__ */ e("span", { className: "sd-tscrubph__n", children: b.n })
    ] }, b.short)) }),
    o && /* @__PURE__ */ e("p", { className: "sd-tscrubph__scale", children: o }),
    /* @__PURE__ */ s("div", { className: "sd-tscrubph__step", children: [
      /* @__PURE__ */ s("button", { type: "button", className: "sd-tscrubph__btn", onClick: () => k(i - 1), children: [
        /* @__PURE__ */ e(F, { name: "chevronLeft" }),
        "Earlier"
      ] }),
      /* @__PURE__ */ s("button", { type: "button", className: "sd-tscrubph__btn", onClick: () => k(i + 1), children: [
        "Later",
        /* @__PURE__ */ e(F, { name: "chevronRight" })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-tscrubph__month", "aria-live": "polite", children: [
      /* @__PURE__ */ s("span", { className: "sd-tscrubph__lab", children: [
        "This month · ",
        v.name
      ] }),
      /* @__PURE__ */ s("span", { children: [
        v.n,
        " ",
        t,
        " this month",
        f ? " (example)" : "",
        ". ",
        z ? z.text : n
      ] })
    ] }),
    m && /* @__PURE__ */ s("div", { className: "sd-tscrubph__states", children: [
      /* @__PURE__ */ e("span", { className: "sd-tscrubph__lab is-muted", children: m.label ?? "States" }),
      /* @__PURE__ */ s("div", { className: "sd-tscrubph__staterow", children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-tscrubph__btn", "data-force": "focus", tabIndex: -1, children: m.focus }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-tscrubph__btn", disabled: !0, children: m.end }),
        /* @__PURE__ */ e("span", { className: "sd-tscrubph__empty", children: m.empty })
      ] })
    ] })
  ] });
}
function cs({ name: t, sentences: a, value: c, onChange: i, speed: p, captions: o, className: n }) {
  const m = a.length, f = a[c], h = a.map(($) => $.text.split(/\s+/).length), _ = h.reduce(($, z) => $ + z, 0), x = c === m - 1;
  return /* @__PURE__ */ s("div", { className: N("sd-talkph", n), children: [
    /* @__PURE__ */ s("div", { className: "sd-talkph__head", children: [
      /* @__PURE__ */ e("span", { className: "sd-talkph__lab", children: `${t} · ${c + 1} of ${m}` }),
      f.status ? /* @__PURE__ */ e(q, { kind: f.status }) : /* @__PURE__ */ e("span", { className: "sd-talk__none", children: "No figure" })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-talkph__now", children: f.text }),
    c > 0 && /* @__PURE__ */ e("p", { className: "sd-talkph__before", children: `Before: ${a[c - 1].text}` }),
    /* @__PURE__ */ s("div", { className: "sd-talkph__foot", children: [
      /* @__PURE__ */ e("svg", { className: "sd-talk__seg", width: "100%", height: "12", "aria-hidden": "true", children: h.map(($, z) => {
        const v = h.slice(0, z).reduce((k, b) => k + b, 0) / _ * 100;
        return /* @__PURE__ */ e("rect", { className: N("sd-talk__bit", z < c && "is-past", z === c && "is-now"), x: `${v.toFixed(2)}%`, y: "1", width: `${Math.max(0.5, $ / _ * 100 - 0.8).toFixed(2)}%`, height: "10", rx: "2" }, z);
      }) }),
      /* @__PURE__ */ s("div", { className: "sd-talkph__btns", children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-talkph__btn", disabled: c === 0, onClick: () => i(c - 1), children: "Back" }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-talkph__btn is-primary", onClick: () => i(x ? 0 : c + 1), children: x ? "Start again" : "Next" })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-talkph__state", children: [
        /* @__PURE__ */ e("span", { children: `Speed ${p}×` }),
        /* @__PURE__ */ e("span", { children: `Captions ${o ? "on" : "off"}` })
      ] })
    ] })
  ] });
}
const le = 5, he = (t) => t.replace(/^the /, "");
function os({ title: t, before: a, after: c, beforeTag: i, afterTag: p, beforeTagText: o, afterTagText: n, what: m = ["the old line", "the new line"], left: f = [], arrived: h = [], reason: _, reasonTag: x = "reading", pairName: $, live: z = !0, initial: v = 0, phoneNotes: k, forcePhone: b, drawn: M, className: E }) {
  const W = ne(void 0, "reveal"), [H, B] = _e(720), T = b || B < 520, [D, O] = Z(v), P = Math.max(0, Math.min(100, Math.round(D / le) * le)), S = P === 0 ? "Before" : P === 100 ? "After" : `${P}% after`, R = T ? P >= 50 ? "after" : "before" : null, d = (g) => {
    const j = g === "before" ? i : p;
    return j && /* @__PURE__ */ e(q, { kind: j, children: g === "before" ? o : n });
  }, y = (g) => M && !T ? /* @__PURE__ */ e("div", { className: N("sd-reveal__layer", `sd-reveal__layer--${g}`), "aria-hidden": g === "after" && P === 0 ? !0 : void 0, children: g === "before" ? a : c }) : /* @__PURE__ */ s("div", { className: N("sd-reveal__layer", `sd-reveal__layer--${g}`), "aria-hidden": T ? R !== g : g === "after" && P === 0 ? !0 : void 0, children: [
    /* @__PURE__ */ s("span", { className: "sd-reveal__side", children: [
      g === "before" ? "Before" : "After",
      d(g)
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-reveal__body", children: g === "before" ? a : c }),
    T && k && /* @__PURE__ */ e("span", { className: "sd-reveal__pnote", children: g === "before" ? k[0] : k[1] })
  ] }), C = (g) => O(Math.max(0, Math.min(100, P + g)));
  return /* @__PURE__ */ s("section", { className: N("sd-reveal", M && "sd-reveal--drawn", E), "aria-labelledby": W, ref: H, children: [
    /* @__PURE__ */ e("p", { className: "sd-reveal__title", id: W, children: t }),
    T ? /* @__PURE__ */ s(K, { children: [
      /* @__PURE__ */ e(pe, { label: "Show", value: R, onChange: (g) => O(g === "after" ? 100 : 0), options: [{ value: "before", label: "Before" }, { value: "after", label: "After" }] }),
      /* @__PURE__ */ e("div", { className: "sd-reveal__stage is-switch", children: y(R === "after" ? "after" : "before") }),
      k && /* @__PURE__ */ e("p", { className: "sd-reveal__note", children: J.phoneNote })
    ] }) : /* @__PURE__ */ s(K, { children: [
      /* @__PURE__ */ s("div", { className: N("sd-reveal__stage", `sd-reveal--p${P}`), children: [
        y("before"),
        y("after"),
        /* @__PURE__ */ e("span", { className: "sd-reveal__divider", "aria-hidden": "true" }),
        M && /* @__PURE__ */ s(K, { children: [
          /* @__PURE__ */ e(
            "input",
            {
              className: "sd-reveal__range sd-reveal__range--over",
              type: "range",
              min: 0,
              max: 100,
              step: le,
              value: 100 - P,
              onChange: (g) => O(100 - Number(g.target.value)),
              "aria-label": `Divider for ${t}: left shows ${m[0]}, right shows ${m[1]}`,
              "aria-valuetext": S
            }
          ),
          /* @__PURE__ */ e("svg", { className: "sd-reveal__knob", width: "44", height: "44", viewBox: "0 0 44 44", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M17 16l-6 6 6 6M27 16l6 6-6 6" }) })
        ] })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-reveal__controls", children: [
        !M && /* @__PURE__ */ e(
          "input",
          {
            className: "sd-reveal__range",
            type: "range",
            min: 0,
            max: 100,
            step: le,
            value: P,
            onChange: (g) => O(Number(g.target.value)),
            "aria-label": `Divider for ${t}: left shows ${m[0]}, right shows ${m[1]}`,
            "aria-valuetext": S
          }
        ),
        /* @__PURE__ */ s("div", { className: "sd-reveal__btns", role: "group", "aria-label": "Jump the divider", children: [
          $ && /* @__PURE__ */ e("button", { type: "button", className: "sd-reveal__btn sd-reveal__btn--icon", "aria-label": J.stepLeft($, m[1]), onClick: () => C(10), children: /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M15 6l-6 6 6 6" }) }) }),
          [["Before", 0], ["Halfway", 50], ["After", 100]].map(([g, j]) => /* @__PURE__ */ e("button", { type: "button", className: "sd-reveal__btn", "aria-pressed": P === j, onClick: () => O(j), children: g }, g)),
          $ && /* @__PURE__ */ e("button", { type: "button", className: "sd-reveal__btn sd-reveal__btn--icon", "aria-label": J.stepRight($, m[0]), onClick: () => C(-10), children: /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M9 6l6 6-6 6" }) }) })
        ] }),
        z && /* @__PURE__ */ e("span", { className: "sd-reveal__live", "aria-live": "polite", children: J.position(100 - P, he(m[0]), he(m[1])) })
      ] })
    ] }),
    (f.length > 0 || h.length > 0 || _) && /* @__PURE__ */ s("div", { className: "sd-reveal__ledger", children: [
      (f.length > 0 || h.length > 0) && /* @__PURE__ */ s("p", { className: "sd-reveal__chips", children: [
        f.length > 0 && /* @__PURE__ */ s(K, { children: [
          /* @__PURE__ */ e("span", { className: "sd-reveal__kicker", children: "Left" }),
          f.map((g) => /* @__PURE__ */ e("span", { className: "sd-reveal__chip sd-reveal__gone", children: J.quote(g) }, g))
        ] }),
        h.length > 0 && /* @__PURE__ */ s(K, { children: [
          /* @__PURE__ */ e("span", { className: "sd-reveal__kicker", children: "Arrived" }),
          h.map((g) => /* @__PURE__ */ e("span", { className: "sd-reveal__chip sd-reveal__new", children: J.quote(g) }, g))
        ] })
      ] }),
      _ && /* @__PURE__ */ s("p", { className: "sd-reveal__reason", children: [
        /* @__PURE__ */ e(q, { kind: x }),
        " ",
        _
      ] })
    ] })
  ] });
}
const Te = "M17 16l-6 6 6 6M27 16l6 6-6 6";
function hs({ className: t }) {
  return /* @__PURE__ */ s("div", { className: N("sd-reveal__hstates", t), children: [
    /* @__PURE__ */ e("div", { className: "sd-reveal__hgrid", children: J.handleStates.map((a, c) => /* @__PURE__ */ s("div", { className: "sd-reveal__hstate", children: [
      /* @__PURE__ */ e("span", { className: N("sd-reveal__handle", ["", "is-hover", "is-focus", "is-drag", "is-end"][c]), "aria-hidden": "true", children: /* @__PURE__ */ e("svg", { width: "44", height: "44", viewBox: "0 0 44 44", focusable: "false", children: /* @__PURE__ */ e("path", { d: c === 4 ? "M17 16l-6 6 6 6" : Te }) }) }),
      /* @__PURE__ */ e("span", { className: "sd-reveal__hlab", children: a })
    ] }, a)) }),
    /* @__PURE__ */ e("p", { className: "sd-reveal__note", children: J.handleNote })
  ] });
}
const Pe = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"];
function _s({ title: t, status: a, statusNote: c, rows: i, unit: p, max: o = p === "%" ? 100 : void 0, notes: n, showAll: m = !1, phoneByCss: f, drawn: h, className: _ }) {
  (o === void 0 || !(o > 0)) && Y("AnnotatedBars", "give the top of the scale (max); it starts at zero."), i.forEach((l) => {
    if (l.value === null) {
      l.missing || Y("AnnotatedBars", `"${l.label}" has no value. Say why in words (missing: "not counted"); an empty row is never drawn as zero.`);
      return;
    }
    xe("AnnotatedBars", l.value, l.label), (l.value < 0 || l.value > o) && Y("AnnotatedBars", `"${l.label}" (${l.value}) is off the 0 to ${o} scale.`);
  }), n.forEach((l, w) => {
    const A = l.target;
    ("rows" in A ? A.rows[0] >= 0 && A.rows[1] < i.length && A.rows[0] <= A.rows[1] : A.row >= 0 && A.row < i.length) || Y("AnnotatedBars", `note ${w + 1} points at a row that is not drawn.`);
  });
  const x = ne(void 0, "annot"), [$, z] = _e(720), v = z < 560, [k, b] = Z(null), [M, E] = Z(m), [W, H] = Z(/* @__PURE__ */ new Set()), B = (l) => {
    b(l), l !== null && H((w) => new Set(w).add(l));
  }, T = (l) => M || k === l, D = (l) => p === "%" ? `${l}%` : `${l} ${p}`, O = Math.max(v ? 300 : 520, z - (h ? v ? 24 : 38 : 0)), S = (v ? 0 : h ? 172 : Math.min(200, O * 0.3)) + 8, R = O - (v ? 8 : h ? 54 : 50), d = ye([0, o], [S, R]), y = v ? h ? 3 : 8 : 56, C = v ? h ? 22 : 30 : h ? 46 : 34, g = v ? h ? 16 : 20 : h ? 30 : 24, j = v && h ? 104 : y + i.length * C + 30, te = [0, o / 4, o / 2, 3 * o / 4, o], r = (l) => y + l * C + (v && h && l > 0 ? 14 : 0), u = n.map((l, w) => {
    const A = l.target;
    if ("rows" in A) {
      const de = r(A.rows[0]) + 2, ie = r(A.rows[1]) + g - 2;
      return { i: w, mx: R + 30, my: (de + ie) / 2, leader: `M${R + 4} ${de}h8V${ie}h-8M${R + 12} ${(de + ie) / 2}h6`, rows: [A.rows[0], A.rows[1]] };
    }
    const ee = i[A.row], se = A.at ?? ee.value ?? o, ce = d(se);
    return { i: w, mx: ce, my: y - 30 - w % 2 * 0, leader: `M${ce} ${y - 16}V${r(A.row) + 2}`, rows: [A.row, A.row] };
  }), L = u.filter((l) => !l.rows || l.rows[0] === l.rows[1]).sort((l, w) => l.mx - w.mx);
  L.forEach((l, w) => {
    w && l.mx - L[w - 1].mx < 48 && (l.mx = L[w - 1].mx + 48);
  });
  const Q = (l) => n.some((w, A) => T(A) && u[A].rows[0] <= l && l <= u[A].rows[1]), G = (l, w) => /* @__PURE__ */ s("li", { className: N("sd-annot__note", T(w) && "is-open"), children: [
    /* @__PURE__ */ e("span", { className: "sd-annot__num", "aria-hidden": "true", children: w + 1 }),
    T(w) ? /* @__PURE__ */ s("span", { className: "sd-annot__text", children: [
      /* @__PURE__ */ e(q, { kind: l.status }),
      " ",
      l.text
    ] }) : /* @__PURE__ */ s("span", { className: "sd-annot__closed", children: [
      "Note ",
      w + 1,
      ": open marker ",
      w + 1,
      " on the chart"
    ] })
  ] }, w);
  return /* @__PURE__ */ s("section", { className: N("sd-annot", M && "is-all", h && "sd-annot--drawn", _), "aria-labelledby": x, ref: $, children: [
    /* @__PURE__ */ s("div", { className: "sd-annot__head", children: [
      /* @__PURE__ */ s("div", { className: "sd-annot__titles", children: [
        /* @__PURE__ */ e("h2", { className: "sd-annot__title", id: x, children: t }),
        a && /* @__PURE__ */ s("p", { className: "sd-annot__tag", children: [
          /* @__PURE__ */ e(q, { kind: a }),
          " ",
          c
        ] })
      ] }),
      /* @__PURE__ */ e(ue, { label: we.showAllNotes, checked: M, onChange: (l) => E(l.target.checked) })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-annot__plot", children: /* @__PURE__ */ s("svg", { width: O, height: j, role: "group", "aria-label": `${t}. ${i.map((l) => `${l.label}: ${l.value === null ? l.missing : D(l.value)}`).join("; ")}. ${n.length} notes follow the chart.`, children: [
      h && /* @__PURE__ */ e("line", { className: "sd-annot__axis", x1: S, x2: S, y1: y - 4, y2: y + i.length * C + 4 }),
      h && /* @__PURE__ */ e("line", { className: "sd-annot__axis", x1: S, x2: R, y1: y + i.length * C + 4, y2: y + i.length * C + 4 }),
      v && h && /* @__PURE__ */ e("line", { className: "sd-annot__full", x1: R, x2: R, y1: y - 4, y2: y + i.length * C + 14 }),
      !(v && h) && te.map((l) => /* @__PURE__ */ s("g", { children: [
        /* @__PURE__ */ e("line", { className: "sd-annot__grid", x1: d(l), x2: d(l), y1: y - 4, y2: y + i.length * C }),
        /* @__PURE__ */ e("text", { className: "sd-annot__tick", x: d(l), y: y + i.length * C + 18, textAnchor: l === 0 ? "start" : l === o ? "end" : "middle", children: l === o ? D(l) : l })
      ] }, l)),
      i.map((l, w) => {
        const A = r(w);
        return /* @__PURE__ */ s("g", { className: N("sd-annot__row", Q(w) && "is-lit"), children: [
          !v && /* @__PURE__ */ e("text", { className: "sd-annot__label", x: 0, y: A + g / 2 + 4.5, children: l.label }),
          l.value === null ? /* @__PURE__ */ s(K, { children: [
            /* @__PURE__ */ e("rect", { className: "sd-annot__empty", x: S, y: A, width: R - S, height: g }),
            /* @__PURE__ */ e("text", { className: "sd-annot__missing", x: (S + R) / 2, y: A + g / 2 + 4.5, textAnchor: "middle", children: v ? h ? "" : `${l.label}: ${l.missing}` : l.missing })
          ] }) : /* @__PURE__ */ s(K, { children: [
            /* @__PURE__ */ e("rect", { className: "sd-annot__bar", x: S, y: A, width: Math.max(1, d(l.value) - S), height: v && h ? 27 : g }),
            v && h ? null : (() => {
              const ee = v ? `${l.label} ${D(l.value)}` : D(l.value), se = d(l.value) - S > ee.length * 8 + 12;
              return /* @__PURE__ */ e("text", { className: N("sd-annot__value", !se && "is-out"), x: se ? d(l.value) - 6 : d(l.value) + 6, y: A + g / 2 + 5, textAnchor: se ? "end" : "start", children: ee });
            })()
          ] })
        ] }, l.label);
      }),
      !v && u.map((l) => /* @__PURE__ */ s("g", { className: N("sd-annot__mark", T(l.i) && "is-open", W.has(l.i) && "is-read"), children: [
        /* @__PURE__ */ e("path", { className: "sd-annot__leader", d: l.leader }),
        /* @__PURE__ */ e("foreignObject", { x: l.mx - 22, y: l.my - 22, width: 44, height: 44, children: /* @__PURE__ */ e("button", { type: "button", className: "sd-annot__marker", "aria-expanded": T(l.i), "aria-label": `Note ${l.i + 1}`, onClick: () => B(k === l.i ? null : l.i), children: /* @__PURE__ */ e("span", { children: l.i + 1 }) }) })
      ] }, l.i))
    ] }) }),
    v || f ? /* @__PURE__ */ s("div", { className: N("sd-annot__sheet", f && "sd-annot__sheet--css"), children: [
      /* @__PURE__ */ s("div", { className: "sd-annot__markers", role: "group", "aria-label": "Notes", children: [
        h && /* @__PURE__ */ e("span", { className: "sd-annot__mlab", "aria-hidden": "true", children: "Notes" }),
        n.map((l, w) => /* @__PURE__ */ e("button", { type: "button", className: N("sd-annot__marker", W.has(w) && "is-read"), "aria-expanded": T(w), "aria-label": `Note ${w + 1}`, onClick: () => B(k === w ? null : w), children: /* @__PURE__ */ e("span", { children: w + 1 }) }, w))
      ] }),
      M ? /* @__PURE__ */ e("ol", { className: "sd-annot__notes", children: n.map(G) }) : k === null ? /* @__PURE__ */ s("div", { className: "sd-annot__start", children: [
        /* @__PURE__ */ s("p", { children: [
          Pe[n.length] ?? n.length,
          " notes explain this chart. Tap a number, or start at the first."
        ] }),
        /* @__PURE__ */ e(re, { variant: "secondary", onClick: () => B(0), children: "Start with note 1" })
      ] }) : /* @__PURE__ */ s("div", { className: "sd-annot__one", "aria-live": "polite", children: [
        /* @__PURE__ */ s("p", { className: "sd-annot__text", children: [
          /* @__PURE__ */ s("strong", { children: [
            "Note ",
            k + 1,
            " of ",
            n.length,
            "."
          ] }),
          " ",
          /* @__PURE__ */ e(q, { kind: n[k].status }),
          " ",
          n[k].text
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-annot__nav", children: [
          /* @__PURE__ */ e(re, { variant: "quiet", onClick: () => B(k - 1), disabled: k === 0, children: "Previous note" }),
          /* @__PURE__ */ e(re, { variant: "secondary", onClick: () => B(k + 1), disabled: k === n.length - 1, children: "Next note" })
        ] })
      ] })
    ] }) : null,
    (!v || f) && /* @__PURE__ */ e("ol", { className: N("sd-annot__notes", f && "sd-annot__desk"), "aria-live": "polite", children: n.map(G) }),
    /* @__PURE__ */ e("ol", { className: "sd-annot__print", children: n.map((l, w) => /* @__PURE__ */ e("li", { children: l.text }, w)) })
  ] });
}
function Le(t) {
  return t.split(/(\[[A-Z]+\])/).map((a, c) => /^\[[A-Z]+\]$/.test(a) ? /* @__PURE__ */ e("span", { className: "sd-poster__slot", children: a }, c) : a);
}
function ps({ kicker: t, status: a, headline: c, centre: i, rings: p, callouts: o, doesNotShow: n, source: m, controls: f = "switch", pointNames: h, showStates: _, showPrintMap: x, className: $ }) {
  (p.length < 1 || p.length > 3) && Y("DataPoster", `one to three rings (got ${p.length}); a further boundary goes into the words.`), o.length !== 3 && Y("DataPoster", "a poster carries exactly three numbered callouts.");
  for (const r of o) for (const u of r.marks) (u < 0 || u > p.length) && Y("DataPoster", `a callout points at ring ${u}, which is not drawn.`);
  const z = ne(void 0, "poster"), [v, k] = Z(!1), [b, M] = Z(null), E = (r) => b !== null && o[b].marks.includes(r), W = 46, H = 34, B = W + H * p.length + 6, T = (r) => W + H * (r + 1), D = /* @__PURE__ */ e("span", { className: "sd-poster__sw", "aria-hidden": "true" }), O = /* @__PURE__ */ s("div", { className: "sd-poster__try", children: [
    /* @__PURE__ */ e("p", { className: "sd-reveal__title", children: "Try it" }),
    /* @__PURE__ */ e(ue, { label: "Print view", checked: v, onChange: (r) => k(r.target.checked), hint: "One ink: colour gives way to line style." }),
    /* @__PURE__ */ e(
      pe,
      {
        label: "Point to callout",
        value: b === null ? "none" : String(b),
        onChange: (r) => M(r === "none" ? null : Number(r)),
        options: [...o.map((r, u) => ({ value: String(u), label: String(u + 1) })), { value: "none", label: "Clear" }]
      }
    )
  ] }), P = f === "board", S = { x: 102, y: 94, r0: 24, step: 22 }, R = (r) => S.r0 + S.step * (r + 1), d = [...p].reverse().map((r, u) => ({ name: r.name, status: r.status, m: p.length - u, y: 18 + u * 38.5 }));
  d.push({ name: i.name, status: i.word, m: 0, y: 18 + p.length * 38.5 + 11 });
  const y = (r) => (r === 0 ? 45 : r === p.length && r > 2 ? -53 : -30 * (r - 1)) * (Math.PI / 180), C = (r) => {
    const u = r === 0 ? S.r0 : R(r - 1);
    return { x: S.x + u * Math.cos(y(r)), y: S.y + u * Math.sin(y(r)) };
  }, g = (r) => C(o[r].marks[0]), j = /* @__PURE__ */ s("svg", { width: "386", height: "188", viewBox: "0 0 386 188", role: "img", "aria-label": `Centre, solid: ${i.name}, ${i.value} ${i.word}. ${p.map((r, u) => `Ring ${u + 1}, dashed: ${r.name}, ${r.status}.`).join(" ")} Rings show order, not size.`, children: [
    [...p].reverse().map((r, u) => {
      const L = p.length - 1 - u;
      return /* @__PURE__ */ e("circle", { className: N("sd-poster__ring", `sd-poster__ring--${L}`, E(L + 1) && "is-lit"), cx: S.x, cy: S.y, r: R(L) }, r.name);
    }),
    /* @__PURE__ */ e("circle", { className: N("sd-poster__centre", E(0) && "is-lit"), cx: S.x, cy: S.y, r: S.r0 }),
    /* @__PURE__ */ e("text", { className: "sd-poster__value", x: S.x, y: S.y + 5, textAnchor: "middle", children: i.value }),
    d.map((r) => {
      const u = C(r.m);
      return /* @__PURE__ */ s("g", { className: N("sd-poster__lead", E(r.m) && "is-lit"), children: [
        /* @__PURE__ */ e("path", { d: r.m === 0 ? `M${u.x} ${u.y} L${u.x + 77} ${r.y + 4} H236` : `M${u.x} ${u.y} L236 ${r.y}` }),
        /* @__PURE__ */ e("text", { className: "sd-poster__ln", x: "238", y: r.y + 4, children: r.name }),
        /* @__PURE__ */ e("text", { className: "sd-poster__ls", x: "238", y: r.y + 18, children: r.status })
      ] }, r.name);
    }),
    o.map((r, u) => {
      const L = g(u);
      return /* @__PURE__ */ s("g", { className: N("sd-poster__pin", b === u && "is-lit"), children: [
        /* @__PURE__ */ e("circle", { cx: L.x, cy: L.y, r: 9 }),
        /* @__PURE__ */ e("text", { x: L.x, y: L.y + 4, textAnchor: "middle", children: u + 1 })
      ] }, u);
    }),
    /* @__PURE__ */ e("text", { className: "sd-poster__ls", x: "384", y: "182", textAnchor: "end", children: "Rings show order, not size." })
  ] }), te = /* @__PURE__ */ s("article", { className: N("sd-poster__sheet", v && "is-print"), "aria-labelledby": z, children: [
    /* @__PURE__ */ s("p", { className: "sd-poster__kicker", children: [
      t,
      " ",
      /* @__PURE__ */ e(q, { kind: a })
    ] }),
    /* @__PURE__ */ e("h2", { className: "sd-poster__headline", id: z, children: c }),
    P ? /* @__PURE__ */ e("div", { className: "sd-poster__pic", children: /* @__PURE__ */ e($e, { className: "sd-frame--flat", label: `${i.name}: the rings picture, scrolls sideways`, children: j }) }) : /* @__PURE__ */ s(K, { children: [
      /* @__PURE__ */ s("div", { className: "sd-poster__pic", children: [
        /* @__PURE__ */ s("svg", { width: B * 2, height: B * 2, role: "img", "aria-label": `Centre, solid: ${i.name}, ${i.value} ${i.word}. ${p.map((r, u) => `Ring ${u + 1}, dashed: ${r.name}, ${r.status}.`).join(" ")} Rings show order, not size.`, children: [
          [...p].reverse().map((r, u) => {
            const L = p.length - 1 - u;
            return /* @__PURE__ */ e("circle", { className: N("sd-poster__ring", `sd-poster__ring--${L}`, E(L + 1) && "is-lit"), cx: B, cy: B, r: T(L) }, r.name);
          }),
          /* @__PURE__ */ e("circle", { className: N("sd-poster__centre", E(0) && "is-lit"), cx: B, cy: B, r: W }),
          /* @__PURE__ */ e("text", { className: "sd-poster__value", x: B, y: B + 4, textAnchor: "middle", children: i.value }),
          /* @__PURE__ */ e("text", { className: "sd-poster__word", x: B, y: B + 22, textAnchor: "middle", children: i.word }),
          o.map((r, u) => {
            const L = Math.max(...r.marks), Q = (L === 0 ? -90 : -10 + u * 35) * (Math.PI / 180), G = L === 0 ? W - 14 : T(L - 1) - H / 2;
            return /* @__PURE__ */ s("g", { className: N("sd-poster__pin", b === u && "is-lit"), children: [
              /* @__PURE__ */ e("circle", { cx: B + G * Math.cos(Q), cy: B + G * Math.sin(Q), r: 11 }),
              /* @__PURE__ */ e("text", { x: B + G * Math.cos(Q), y: B + G * Math.sin(Q) + 4.5, textAnchor: "middle", children: u + 1 })
            ] }, u);
          })
        ] }),
        /* @__PURE__ */ s("ul", { className: "sd-poster__labels", children: [
          [...p].reverse().map((r, u) => {
            const L = p.length - 1 - u;
            return /* @__PURE__ */ s("li", { className: N(E(L + 1) && "is-lit"), children: [
              /* @__PURE__ */ e("strong", { children: r.name }),
              " ",
              /* @__PURE__ */ e("span", { children: r.status })
            ] }, r.name);
          }),
          /* @__PURE__ */ s("li", { className: N(E(0) && "is-lit"), children: [
            /* @__PURE__ */ e("strong", { children: i.name }),
            " ",
            /* @__PURE__ */ e("span", { children: i.word })
          ] })
        ] })
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-poster__note", children: "Rings show order, not size." })
    ] }),
    /* @__PURE__ */ e("ol", { className: "sd-poster__callouts", children: o.map((r, u) => /* @__PURE__ */ s("li", { className: N(b === u && "is-lit"), children: [
      /* @__PURE__ */ e("span", { className: "sd-poster__num", "aria-hidden": "true", children: u + 1 }),
      r.text
    ] }, u)) }),
    /* @__PURE__ */ s("div", { className: "sd-poster__dns", children: [
      /* @__PURE__ */ e("p", { className: "sd-poster__dnshead", children: "What it does not show" }),
      /* @__PURE__ */ e("p", { children: n })
    ] }),
    /* @__PURE__ */ s("p", { className: "sd-poster__source", children: [
      "Source: ",
      Le(m)
    ] })
  ] });
  return f === "switch" ? /* @__PURE__ */ s("div", { className: N("sd-poster", $), children: [
    O,
    te
  ] }) : /* @__PURE__ */ s("div", { className: N("sd-poster", "sd-poster--board", $), children: [
    /* @__PURE__ */ s("div", { className: N("sd-poster__frame", v && "is-print"), children: [
      v && /* @__PURE__ */ s(K, { children: [
        /* @__PURE__ */ e("span", { className: "sd-poster__crop sd-poster__crop--tl", "aria-hidden": "true" }),
        /* @__PURE__ */ e("span", { className: "sd-poster__crop sd-poster__crop--tr", "aria-hidden": "true" })
      ] }),
      te,
      v && /* @__PURE__ */ s(K, { children: [
        /* @__PURE__ */ e("span", { className: "sd-poster__crop sd-poster__crop--bl", "aria-hidden": "true" }),
        /* @__PURE__ */ e("span", { className: "sd-poster__crop sd-poster__crop--br", "aria-hidden": "true" })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-poster__side", children: [
      /* @__PURE__ */ s("div", { className: "sd-poster__trybox", children: [
        /* @__PURE__ */ e("p", { className: "sd-poster__lab", children: I.tryIt }),
        /* @__PURE__ */ s("div", { className: "sd-poster__row", children: [
          /* @__PURE__ */ s("button", { type: "button", className: "sd-poster__btn", "aria-pressed": v, onClick: () => k(!v), children: [
            D,
            I.printView
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-poster__live", "aria-live": "polite", children: v ? I.printNote : I.screenNote })
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-poster__row", children: [
          /* @__PURE__ */ e("span", { className: "sd-poster__pointlab", children: I.pointTo }),
          o.map((r, u) => /* @__PURE__ */ e("button", { type: "button", className: "sd-poster__btn sd-poster__btn--num", "aria-pressed": b === u, "aria-label": h ? I.pointAria(u + 1, h[u]) : `${I.pointTo} ${u + 1}`, onClick: () => M(b === u ? null : u), children: u + 1 }, u)),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-poster__btn", disabled: b === null, onClick: () => M(null), children: I.clear })
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-poster__hint", children: I.pointNote })
      ] }),
      _ && /* @__PURE__ */ s("div", { className: "sd-poster__block", children: [
        /* @__PURE__ */ e("p", { className: "sd-poster__lab", children: I.statesLab }),
        /* @__PURE__ */ e("div", { className: "sd-poster__states", children: I.states.map((r, u) => /* @__PURE__ */ s("div", { className: "sd-poster__state", children: [
          /* @__PURE__ */ s("span", { className: N("sd-poster__btn", ["", "is-hover", "is-focus", "is-on", "is-off"][u]), "aria-hidden": "true", children: [
            D,
            I.printView
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-poster__lab", children: r })
        ] }, r)) })
      ] }),
      x && /* @__PURE__ */ s("table", { className: "sd-poster__map", children: [
        /* @__PURE__ */ e("caption", { className: "sd-poster__lab", children: I.mapLab }),
        /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ e("tr", { children: I.mapHead.map((r) => /* @__PURE__ */ e("th", { scope: "col", children: r }, r)) }) }),
        /* @__PURE__ */ e("tbody", { children: I.mapRows.map((r, u) => /* @__PURE__ */ s("tr", { children: [
          /* @__PURE__ */ e("th", { scope: "row", children: r[0] }),
          /* @__PURE__ */ s("td", { children: [
            u < 4 && /* @__PURE__ */ e("span", { className: N("sd-poster__sm", `sd-poster__sm--s${u}`), "aria-hidden": "true" }),
            r[1]
          ] }),
          /* @__PURE__ */ s("td", { children: [
            u < 4 && /* @__PURE__ */ e("span", { className: N("sd-poster__sm", `sd-poster__sm--p${u}`), "aria-hidden": "true" }),
            r[2]
          ] })
        ] }, r[0])) })
      ] })
    ] })
  ] });
}
export {
  _s as A,
  ds as B,
  ps as D,
  as as E,
  is as F,
  ns as L,
  hs as R,
  cs as T,
  ls as a,
  ts as b,
  es as c,
  Xe as d,
  ss as e,
  os as f,
  rs as g,
  be as h,
  Qe as u
};
//# sourceMappingURL=DataPoster-B4pkfuoZ.js.map
