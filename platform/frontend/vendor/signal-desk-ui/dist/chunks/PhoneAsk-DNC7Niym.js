import { jsx as e, jsxs as s, Fragment as Z } from "react/jsx-runtime";
import { useState as W, useRef as ne, useEffect as Ne, useId as ge } from "react";
import { S as J } from "./Status-CWRjdk7G.js";
import { B as T } from "./Button-CeTM4X5b.js";
import { I as ee } from "./IconButton-D1ZMSfvC.js";
import { b as le, S as ce, R as ve, C as we } from "./Forms-CZrRuAZ7.js";
import { a as ye, D as $e } from "./Overlays2-KrhuzRLJ.js";
import { I } from "./icons-CT_oB0DN.js";
import { u as Q, c as f, p as re } from "./utils-DHSPp2Zo.js";
import { w as Ce } from "./diff-Bc7tTNFy.js";
import { A as he, c as be, S as oe, C as Se } from "./words-TLrjDgDv.js";
import { A as G, G as xe, P as z, C as P } from "./agent-words-CPGkVVji.js";
import { S as Ae } from "./layout-words-CWQNl6Mu.js";
const D = {
  useful: "Was this useful?",
  up: "Useful",
  down: "Not useful",
  whatWasGood: "What was good?",
  whatWentWrong: "What went wrong?",
  upReasons: ["Sources were right", "Clear", "Saved me time"],
  downReasons: ["Wrong number", "No source", "Missed the point", "Too long", "Out of date"],
  pickAReason: "Pick what went wrong, so it can be fixed.",
  send: "Send feedback",
  sent: (a) => `Thanks. Sent with this answer and its sources${a.length ? `: ${a.join(", ").toLowerCase()}` : ""}.`,
  howSure: "How sure",
  remembers: "What the assistant remembers",
  things: (a) => `${a} ${a === 1 ? "thing" : "things"}`,
  forget: (a) => `Forget: ${a}`,
  forgetEverything: "Forget everything…",
  forgetThese: (a) => `Forget these ${a}`,
  /** RULES 19: offered, never removed silently. */
  unused: (a) => `Not used for ${a} days or more · offered for removal`,
  unusedNote: "Nothing is removed until you say so.",
  lastUsed: (a) => `Last used ${a}`,
  forgotten: (a) => `Forgotten: ${a}`,
  draftTranslation: "Draft translation",
  whatItRemembers: "What it remembers",
  thumbStates: { default: "Default", hover: "Hover", focus: "Focus", chosen: "Chosen" },
  stripOrder: "Left to right",
  nothingRemembered: "Nothing remembered",
  nothingRememberedBody: 'Each answer starts fresh. Tell the assistant something to keep, such as "keep answers short", and it will show up here.'
}, Te = 90;
function Oe(a, n) {
  const l = (p) => {
    var c;
    return p.noSource || p.source === void 0 ? "none" : ((c = n.find((g) => g.n === p.source)) == null ? void 0 : c.status) ?? "none";
  }, r = { public: 0, company: 0, reading: 0, proposal: 0, illustrative: 0, none: 0 };
  return a.forEach((p) => {
    r[l(p)] += 1;
  }), r;
}
function Re({ role: a, sentences: n, children: l, sources: r = [], pickedSource: p = null, onPickSource: c, showReceipt: g = a === "assistant", actions: o, author: C, pending: k = 0, className: m }) {
  const i = n ? Oe(n, r) : null, y = r.filter((h) => n == null ? void 0 : n.some((x) => x.source === h.n));
  return /* @__PURE__ */ s("article", { className: f("sd-msg", `sd-msg--${a}`, m), "aria-label": C ?? (a === "reader" ? "You asked" : "The assistant answered"), children: [
    a === "assistant" && /* @__PURE__ */ e("p", { className: "sd-msg__gen", children: xe }),
    g && i && /* @__PURE__ */ s("div", { className: "sd-receipt", role: "img", "aria-label": `How sure: ${[["public", "Public evidence"], ["company", "Company report"], ["reading", "Our reading"], ["none", "No source"]].filter(([h]) => i[h]).map(([h, x]) => `${x} ${i[h]}`).join(", ")}${k ? `, ${k} not written yet` : ""}.`, children: [
      /* @__PURE__ */ e("span", { className: "sd-receipt__label", "aria-hidden": "true", children: "How sure" }),
      /* @__PURE__ */ s("span", { className: "sd-receipt__cells", "aria-hidden": "true", children: [
        n.map((h, x) => {
          const v = r.find((t) => t.n === h.source);
          return /* @__PURE__ */ e("span", { className: f("sd-receipt__cell", h.noSource || !v ? "is-none" : `is-${v.status}`) }, x);
        }),
        Array.from({ length: k }, (h, x) => /* @__PURE__ */ e("span", { className: "sd-receipt__cell is-pending" }, `p${x}`))
      ] }),
      /* @__PURE__ */ s("span", { className: "sd-receipt__words", "aria-hidden": "true", children: [
        i.public + i.company > 0 && /* @__PURE__ */ s("span", { children: [
          "Sourced ",
          i.public + i.company
        ] }),
        i.reading + i.proposal > 0 && /* @__PURE__ */ s("span", { children: [
          "Our reading ",
          i.reading + i.proposal
        ] }),
        i.none > 0 && /* @__PURE__ */ s("span", { children: [
          "No source ",
          i.none
        ] })
      ] })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-msg__body", children: n ? /* @__PURE__ */ e("p", { className: "sd-msg__text", children: n.map((h, x) => h.noSource || h.source === void 0 ? /* @__PURE__ */ s("span", { className: "sd-msg__nosource", children: [
      /* @__PURE__ */ e("span", { className: "sd-vh", children: "No source: " }),
      h.text,
      /* @__PURE__ */ e("span", { className: "sd-msg__nosrc-word", "aria-hidden": "true", children: " · no source" })
    ] }, x) : /* @__PURE__ */ s("span", { className: f("sd-msg__sent", p === h.source && "is-picked"), children: [
      h.text,
      /* @__PURE__ */ e(Ee, { n: h.source, source: r.find((v) => v.n === h.source), picked: p === h.source, onPick: c }),
      " "
    ] }, x)) }) : l }),
    y.length > 0 && /* @__PURE__ */ e("ol", { className: "sd-msg__sources", "aria-label": "Sources", children: y.map((h) => /* @__PURE__ */ s("li", { className: f(p === h.n && "is-picked"), children: [
      /* @__PURE__ */ e("span", { className: "sd-chipnum", "aria-hidden": "true", children: h.n }),
      h.href ? /* @__PURE__ */ e("a", { href: h.href, children: h.title }) : /* @__PURE__ */ e("span", { children: h.title }),
      /* @__PURE__ */ e(J, { kind: h.status })
    ] }, h.n)) }),
    o && /* @__PURE__ */ e("div", { className: "sd-msg__actions", children: o })
  ] });
}
function Ee({ n: a, source: n, picked: l, onPick: r }) {
  const p = `Source ${a}${n ? `: ${n.title}, ${oe[n.status]}` : ""}`;
  return r ? /* @__PURE__ */ e("button", { type: "button", className: f("sd-chip-src", "sd-chip-src--btn", n && `is-${n.status}`), "aria-pressed": l, "aria-label": p, onClick: () => r(l ? null : a), children: a }) : /* @__PURE__ */ s("sup", { className: "sd-chip-src", children: [
    /* @__PURE__ */ e("span", { className: "sd-vh", children: p }),
    /* @__PURE__ */ e("span", { "aria-hidden": "true", children: a })
  ] });
}
function ns({ title: a, messages: n, status: l = "idle", workingText: r = "Reading the sources…", errorText: p = "I couldn't open a source, so I stopped instead of answering from memory.", onStop: c, onRetry: g, suggestions: o = [], onSuggest: C, composer: k, pickedSource: m, onPickSource: i, hideTitle: y, className: h }) {
  const [x, v] = W(null), t = m !== void 0 ? m : x, w = (M) => {
    v(M), i == null || i(M);
  }, K = Q(void 0, "chat");
  return /* @__PURE__ */ s("section", { className: f("sd-achat", h), "aria-labelledby": K, children: [
    /* @__PURE__ */ e("h3", { className: y ? "sd-vh" : "sd-chat__title", id: K, children: a }),
    /* @__PURE__ */ s("div", { className: "sd-chat__log", role: "log", "aria-live": "polite", "aria-relevant": "additions", children: [
      n.length === 0 && l === "idle" && /* @__PURE__ */ s("div", { className: "sd-chat__empty", children: [
        /* @__PURE__ */ e("p", { children: "Ask about the page. Answers only use sources on it." }),
        o.length > 0 && /* @__PURE__ */ e("ul", { className: "sd-chat__sugg", "aria-label": "Suggested questions", children: o.map((M) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ e("button", { type: "button", className: "sd-pchip", onClick: () => C == null ? void 0 : C(M), children: M }) }, M)) })
      ] }),
      n.map(({ id: M, ...L }) => /* @__PURE__ */ e(Re, { ...L, pickedSource: t, onPickSource: w }, M)),
      l === "working" && /* @__PURE__ */ s("div", { className: "sd-chat__working", role: "status", children: [
        /* @__PURE__ */ e(I, { name: "spinner" }),
        /* @__PURE__ */ e("span", { children: r }),
        c && /* @__PURE__ */ e(T, { variant: "secondary", size: "sm", onClick: c, children: "Stop" })
      ] }),
      l === "error" && /* @__PURE__ */ s("div", { className: "sd-chat__error", role: "alert", children: [
        /* @__PURE__ */ e(I, { name: "alert" }),
        /* @__PURE__ */ e("span", { children: p }),
        g && /* @__PURE__ */ e(T, { variant: "secondary", size: "sm", icon: /* @__PURE__ */ e(I, { name: "retry" }), onClick: g, children: "Try again" })
      ] })
    ] }),
    k
  ] });
}
function ls({ title: a, question: n, sentences: l, sources: r, followUps: p = [], picked: c, onPick: g, initialStep: o = 0, className: C }) {
  const [k, m] = W(o), [i, y] = W(null), [h, x] = W(-1), [v, t] = W(!1), w = c !== void 0 ? c : i, K = (N) => {
    y(N), g == null || g(N);
  }, M = l.length, L = Math.max(0, k - 1), u = L >= M, j = (N) => {
    var F;
    return N.noSource || N.source === void 0 ? "none" : ((F = r.find(($) => $.n === N.source)) == null ? void 0 : F.status) === "reading" ? "reading" : "published";
  }, B = l.slice(0, L), S = B.filter((N) => j(N) === "published").length, q = { published: 0, reading: 0, none: 0 };
  l.forEach((N) => {
    q[j(N)] += 1;
  });
  const b = Q(void 0, "apanel"), O = [...new Set(l.map((N) => N.source).filter((N) => N !== void 0))], d = () => {
    var F;
    const N = l.map(($) => `${$.text}${$.source ? ` [${$.source}]` : " [no source]"}`).join(" ") + `
` + r.map(($) => `[${$.n}] ${$.title} (${oe[$.status]})`).join(`
`);
    try {
      (F = navigator.clipboard) == null || F.writeText(N).catch(() => {
      });
    } catch {
    }
    t(!0);
  }, R = p[h];
  return /* @__PURE__ */ s("div", { className: f("sd-apanel", C), role: "group", "aria-labelledby": b, children: [
    /* @__PURE__ */ s("div", { className: "sd-apanel__head", children: [
      /* @__PURE__ */ e("span", { className: "sd-apanel__icon", "aria-hidden": "true", children: /* @__PURE__ */ e(I, { name: "transcript", size: 18 }) }),
      /* @__PURE__ */ e("h3", { className: "sd-apanel__title", id: b, children: a }),
      /* @__PURE__ */ s("span", { className: "sd-apanel__rc", children: [
        /* @__PURE__ */ e("span", { className: "sd-apanel__lab", children: G.receipt }),
        /* @__PURE__ */ e("span", { className: "sd-apanel__led", role: "img", "aria-label": G.ledger(L, M, S), children: l.map((N, F) => /* @__PURE__ */ e("span", { className: `is-${F < L ? j(N) : "pending"}` }, F)) })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-apanel__body", "aria-live": "polite", children: [
      /* @__PURE__ */ e("p", { className: "sd-apanel__q", children: n }),
      k === 1 && /* @__PURE__ */ s("p", { className: "sd-apanel__wait", children: [
        /* @__PURE__ */ s("span", { className: "sd-pex__dots", "aria-hidden": "true", children: [
          /* @__PURE__ */ e("span", {}),
          /* @__PURE__ */ e("span", {}),
          /* @__PURE__ */ e("span", {})
        ] }),
        G.reading(r.length)
      ] }),
      B.map((N, F) => j(N) === "none" ? /* @__PURE__ */ s("p", { className: "sd-apanel__nos", children: [
        /* @__PURE__ */ e(I, { name: "error", size: 18 }),
        /* @__PURE__ */ e("span", { children: N.text })
      ] }, F) : /* @__PURE__ */ s("p", { className: "sd-apanel__sen", children: [
        N.text,
        " ",
        /* @__PURE__ */ e("button", { type: "button", className: "sd-apanel__cite", "aria-pressed": w === N.source, "aria-label": G.showSource(N.source), onClick: () => K(w === N.source ? null : N.source), children: /* @__PURE__ */ e("span", { children: N.source }) })
      ] }, F)),
      k >= 1 && !u && /* @__PURE__ */ e("span", { className: "sd-apanel__cur", "aria-hidden": "true" }),
      u && /* @__PURE__ */ s(Z, { children: [
        /* @__PURE__ */ s("div", { className: "sd-apanel__sure", children: [
          /* @__PURE__ */ e("span", { className: "sd-apanel__lab", children: G.howSure }),
          /* @__PURE__ */ e(J, { kind: "public" }),
          /* @__PURE__ */ e("span", { children: q.published }),
          /* @__PURE__ */ e(J, { kind: "reading" }),
          /* @__PURE__ */ e("span", { children: q.reading }),
          /* @__PURE__ */ e("span", { className: "sd-apanel__none", children: G.noSource }),
          /* @__PURE__ */ e("span", { children: q.none })
        ] }),
        p.length > 0 && /* @__PURE__ */ e("div", { className: "sd-apanel__fus", children: p.map((N, F) => /* @__PURE__ */ e("button", { type: "button", className: "sd-apanel__fu", "aria-pressed": h === F, onClick: () => {
          x(F), K(N.source ?? null);
        }, children: N.q }, N.q)) }),
        R && /* @__PURE__ */ e("p", { className: R.noSource ? "sd-apanel__nos" : "sd-apanel__sen", children: R.a })
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-apanel__srcs", children: [
      /* @__PURE__ */ e("span", { className: "sd-apanel__lab", children: G.sources }),
      r.filter((N) => O.includes(N.n)).map((N) => /* @__PURE__ */ s("div", { className: f("sd-apanel__src", w === N.n && "is-on"), children: [
        /* @__PURE__ */ e("span", { className: "sd-apanel__num", children: N.n }),
        /* @__PURE__ */ s("span", { className: "sd-apanel__st", children: [
          /* @__PURE__ */ e("span", { className: "sd-apanel__stt", children: N.title }),
          N.where && /* @__PURE__ */ e("span", { className: "sd-apanel__where", children: N.where })
        ] }),
        /* @__PURE__ */ e(J, { kind: N.status })
      ] }, N.n))
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-apanel__foot", children: [
      !u && /* @__PURE__ */ e(T, { onClick: () => {
        m(k + 1), t(!1);
      }, children: k === 0 ? G.start : G.next }),
      u && /* @__PURE__ */ s(Z, { children: [
        /* @__PURE__ */ e(T, { variant: "secondary", icon: /* @__PURE__ */ e(I, { name: "copy" }), onClick: d, children: G.copy }),
        /* @__PURE__ */ e(T, { variant: "secondary", onClick: () => {
          m(0), K(null), x(-1), t(!1);
        }, children: G.again })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-apanel__msg", role: "status", children: v ? G.copied(M, O) : "" })
    ] })
  ] });
}
function rs({ className: a }) {
  return /* @__PURE__ */ e("ul", { className: f("sd-askkey", a), "aria-label": G.keyLabel, children: ["published", "reading", "none", "pending"].map((n) => /* @__PURE__ */ s("li", { children: [
    /* @__PURE__ */ e("span", { className: `sd-askkey__sw is-${n}`, "aria-hidden": "true" }),
    G.key[n]
  ] }, n)) });
}
function is({ area: a, title: n, tag: l, notes: r, picked: p, caption: c, className: g }) {
  return /* @__PURE__ */ s("div", { className: f("sd-spage", g), children: [
    /* @__PURE__ */ e("span", { className: "sd-apanel__lab", children: a }),
    /* @__PURE__ */ e("h2", { className: "sd-spage__h", children: n }),
    l && /* @__PURE__ */ e(J, { kind: l }),
    r.map((o) => /* @__PURE__ */ s("div", { className: f("sd-spage__note", p === o.n && "is-on"), children: [
      /* @__PURE__ */ e("span", { className: f("sd-apanel__lab", o.first && "is-first"), children: o.label }),
      /* @__PURE__ */ e("p", { children: o.text })
    ] }, o.n)),
    c && /* @__PURE__ */ e("p", { className: "sd-spage__cap", children: c })
  ] });
}
function ts(a) {
  const { summary: n, risk: l = "full", now: r = "", proposed: p = "", field: c = "Text", why: g, whyStatus: o, whyNote: C, willChange: k = [], wontChange: m = [], role: i, approvers: y = ["Owner"], grants: h = [], undoFor: x = "30 days (example period)", onApprove: v, onDecline: t, onUndo: w, yesLabel: K = "Yes, do it", laterLabel: M = "Not now", className: L } = a, [u, j] = W("ask"), [B, S] = W(p), [q, b] = W(""), [O, d] = W(p), R = ne(null), N = Q(void 0, "approve"), F = y.includes(i) || h.some((_) => _.role === i), $ = y.join(" or "), V = ne(!1), Y = (_) => {
    V.current = !0, j(_);
  };
  Ne(() => {
    var _;
    V.current && ((_ = R.current) == null || _.focus());
  }, [u]);
  const X = Ce(r, p), se = X.filter((_) => _.kind === "out").reduce((_, A) => _ + A.text.split(" ").length, 0), ae = X.filter((_) => _.kind === "in").reduce((_, A) => _ + A.text.split(" ").length, 0), E = `Only the ${$} can approve this. You can propose it, and the ${$} decides.`;
  return l === "quick" ? /* @__PURE__ */ s("section", { className: f("sd-approve", "sd-approve--quick", L), "aria-labelledby": N, children: [
    /* @__PURE__ */ e("p", { className: "sd-approve__summary", id: N, ref: R, tabIndex: -1, children: u === "done" ? "Done." : u === "declined" ? "OK. It will ask again next time you open this page." : n }),
    u === "ask" && /* @__PURE__ */ s("div", { className: "sd-approve__btns", children: [
      /* @__PURE__ */ e(T, { onClick: () => {
        F && (v == null || v(), Y("done"));
      }, disabled: !F, children: K }),
      /* @__PURE__ */ e(T, { variant: "secondary", onClick: () => Y("declined"), children: M })
    ] }),
    !F && u === "ask" && /* @__PURE__ */ e("p", { className: "sd-approve__note", children: E }),
    u === "done" && /* @__PURE__ */ e(T, { variant: "quiet", onClick: () => {
      w == null || w(), Y("ask");
    }, children: he.undo }),
    u === "declined" && /* @__PURE__ */ e(T, { variant: "quiet", onClick: () => Y("ask"), children: "Ask now" })
  ] }) : /* @__PURE__ */ s("section", { className: f("sd-approve", L), "aria-labelledby": N, children: [
    /* @__PURE__ */ e("p", { className: "sd-approve__summary", id: N, children: n }),
    /* @__PURE__ */ e("p", { className: "sd-approve__state", ref: R, tabIndex: -1, "aria-live": "polite", children: u === "ask" ? "Waiting for a decision" : u === "edit" ? "Editing the wording" : u === "done" ? "Approved and changed" : u === "proposed" ? `Proposed to the ${$}` : "Declined: nothing changed" }),
    (u === "ask" || u === "proposed") && /* @__PURE__ */ s(Z, { children: [
      /* @__PURE__ */ s("dl", { className: "sd-approve__diff", children: [
        /* @__PURE__ */ e("dt", { children: "Now" }),
        /* @__PURE__ */ e("dd", { children: X.filter((_) => _.kind !== "in").map((_, A) => _.kind === "out" ? /* @__PURE__ */ s("del", { children: [
          /* @__PURE__ */ e("span", { className: "sd-vh", children: "removed: " }),
          _.text
        ] }, A) : /* @__PURE__ */ e("span", { children: _.text }, A)).reduce((_, A, U) => U ? [..._, " ", A] : [A], []) }),
        /* @__PURE__ */ e("dt", { children: "Proposed" }),
        /* @__PURE__ */ e("dd", { children: X.filter((_) => _.kind !== "out").map((_, A) => _.kind === "in" ? /* @__PURE__ */ s("ins", { children: [
          /* @__PURE__ */ e("span", { className: "sd-vh", children: "added: " }),
          _.text
        ] }, A) : /* @__PURE__ */ e("span", { children: _.text }, A)).reduce((_, A, U) => U ? [..._, " ", A] : [A], []) })
      ] }),
      /* @__PURE__ */ s("p", { className: "sd-approve__count", children: [
        se,
        " ",
        se === 1 ? "word" : "words",
        " out (struck through), ",
        ae,
        " ",
        ae === 1 ? "word" : "words",
        " in (underlined). Nothing else in the line moves."
      ] }),
      g && /* @__PURE__ */ s("div", { className: "sd-approve__why", children: [
        /* @__PURE__ */ e("p", { className: "sd-label", children: "Why" }),
        /* @__PURE__ */ e("p", { children: g }),
        o && /* @__PURE__ */ s("p", { className: "sd-approve__whytag", children: [
          /* @__PURE__ */ e(J, { kind: o }),
          C && /* @__PURE__ */ e("span", { children: C })
        ] })
      ] }),
      (k.length > 0 || m.length > 0) && /* @__PURE__ */ s("div", { className: "sd-approve__map", children: [
        /* @__PURE__ */ s("div", { children: [
          /* @__PURE__ */ s("p", { className: "sd-label", children: [
            "Will change · ",
            k.length,
            " ",
            k.length === 1 ? "place" : "places"
          ] }),
          /* @__PURE__ */ e("ul", { children: k.map((_) => /* @__PURE__ */ s("li", { className: "is-will", children: [
            /* @__PURE__ */ e(I, { name: "arrowRight", size: 16 }),
            _
          ] }, _)) })
        ] }),
        /* @__PURE__ */ s("div", { children: [
          /* @__PURE__ */ e("p", { className: "sd-label", children: "Won't change" }),
          /* @__PURE__ */ e("ul", { children: m.map((_) => /* @__PURE__ */ s("li", { className: "is-wont", children: [
            /* @__PURE__ */ e(I, { name: "check", size: 16 }),
            _
          ] }, _)) })
        ] })
      ] }),
      h.map((_) => /* @__PURE__ */ s("p", { className: "sd-approve__grant", children: [
        "The ",
        _.by,
        " let the ",
        _.role,
        " approve changes like this (",
        _.at,
        "). The grant is in the audit log."
      ] }, _.role)),
      u === "ask" && /* @__PURE__ */ s(Z, { children: [
        /* @__PURE__ */ s("div", { className: "sd-approve__btns", children: [
          F ? /* @__PURE__ */ e(T, { onClick: () => {
            v == null || v(p), d(p), Y("done");
          }, children: "Approve" }) : /* @__PURE__ */ s(T, { onClick: () => Y("proposed"), children: [
            "Propose to the ",
            $
          ] }),
          /* @__PURE__ */ e(T, { variant: "secondary", onClick: () => Y("edit"), children: "Edit first" }),
          /* @__PURE__ */ e(T, { variant: "secondary", onClick: () => Y("declined"), children: "Decline" })
        ] }),
        !F && /* @__PURE__ */ e("p", { className: "sd-approve__note", children: E }),
        F && /* @__PURE__ */ s("p", { className: "sd-approve__note", children: [
          "You can undo for ",
          x,
          "."
        ] })
      ] }),
      u === "proposed" && /* @__PURE__ */ e(T, { variant: "quiet", onClick: () => Y("ask"), children: "Back to the proposal" })
    ] }),
    u === "edit" && /* @__PURE__ */ s("form", { className: "sd-approve__edit", onSubmit: (_) => {
      if (_.preventDefault(), !F) {
        Y("proposed");
        return;
      }
      v == null || v(B), d(B), Y("done");
    }, children: [
      /* @__PURE__ */ e("p", { className: "sd-approve__note", children: "Edit the wording, then save. The assistant won't change it again." }),
      /* @__PURE__ */ e(le, { label: c, hint: "Keep it to what the source measured.", value: B, onChange: (_) => S(_.target.value), rows: 2 }),
      /* @__PURE__ */ s("div", { className: "sd-approve__btns", children: [
        /* @__PURE__ */ e(T, { type: "submit", children: F ? "Save my wording" : `Propose my wording to the ${$}` }),
        /* @__PURE__ */ e(T, { variant: "secondary", onClick: () => Y("ask"), children: "Back to the proposal" })
      ] })
    ] }),
    u === "done" && /* @__PURE__ */ s("div", { className: "sd-approve__done", children: [
      /* @__PURE__ */ s("p", { children: [
        /* @__PURE__ */ e(I, { name: "check" }),
        " “",
        O,
        "”"
      ] }),
      /* @__PURE__ */ s("p", { className: "sd-approve__note", children: [
        "Changed in ",
        k.length || 1,
        " ",
        k.length === 1 ? "place" : "places",
        ". Everything listed under “Won't change” is as it was."
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-approve__btns", children: /* @__PURE__ */ e(T, { variant: "secondary", onClick: () => {
        w == null || w(), Y("ask");
      }, children: he.undo }) })
    ] }),
    u === "declined" && /* @__PURE__ */ s("div", { className: "sd-approve__declined", children: [
      /* @__PURE__ */ s("p", { className: "sd-approve__note", children: [
        "Kept as it is: “",
        r,
        "”"
      ] }),
      /* @__PURE__ */ e(le, { label: "Tell the assistant why (optional)", value: q, onChange: (_) => b(_.target.value), rows: 2 }),
      /* @__PURE__ */ s("div", { className: "sd-approve__btns", children: [
        /* @__PURE__ */ e(T, { variant: "secondary", onClick: () => {
          t == null || t(q);
        }, children: "Send the reason" }),
        /* @__PURE__ */ e(T, { variant: "quiet", onClick: () => Y("ask"), children: "Show the proposal again" })
      ] })
    ] })
  ] });
}
const Me = { waiting: "minus", running: "spinner", done: "check", needs: "pause", failed: "error" };
function ds({ title: a, scope: n, steps: l, calls: r = [], items: p, verdictWords: c = { match: "match their sources", check: "need a check", missing: "not recorded in the source" }, needs: g, onRetry: o, className: C }) {
  const k = p.filter((t) => t.verdict !== null), m = (t) => p.filter((w) => w.verdict === t).length, i = l.every((t) => t.state === "done"), y = l.find((t) => t.state === "failed"), h = Q(void 0, "task"), x = 100 / Math.max(1, p.length), v = `${k.length} of ${p.length} checked${k.length ? `: ${["match", "check", "missing"].filter((t) => m(t)).map((t) => `${m(t)} ${c[t]}`).join(", ")}` : ""}.`;
  return /* @__PURE__ */ s("section", { className: f("sd-task", C), "aria-labelledby": h, children: [
    /* @__PURE__ */ e("h3", { className: "sd-task__title", id: h, children: a }),
    n && /* @__PURE__ */ e("p", { className: "sd-task__scope", children: n }),
    /* @__PURE__ */ e("ol", { className: "sd-task__plan", "aria-label": "Plan", children: l.map((t, w) => /* @__PURE__ */ s("li", { className: f("sd-task__step", `is-${t.state}`), children: [
      /* @__PURE__ */ e("span", { className: "sd-task__icon", children: /* @__PURE__ */ e(I, { name: Me[t.state], size: 16 }) }),
      /* @__PURE__ */ s("span", { className: "sd-task__label", children: [
        t.label,
        t.reason && /* @__PURE__ */ e("span", { className: "sd-task__reason", children: t.reason })
      ] }),
      /* @__PURE__ */ e("span", { className: f("sd-task__pill", `is-${t.state}`), children: Ae[t.state].word })
    ] }, w)) }),
    g && /* @__PURE__ */ s("div", { className: "sd-task__needs", role: "alert", children: [
      /* @__PURE__ */ s("p", { children: [
        /* @__PURE__ */ e(I, { name: "pause" }),
        " ",
        g.text
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-approve__btns", children: g.actions })
    ] }),
    y && o && /* @__PURE__ */ s(T, { variant: "secondary", icon: /* @__PURE__ */ e(I, { name: "retry" }), onClick: o, children: [
      "Retry “",
      y.label,
      "”"
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-task__progress", children: [
      /* @__PURE__ */ e("p", { className: "sd-label", children: "Progress · one cell per item" }),
      /* @__PURE__ */ e("svg", { className: "sd-task__bar", width: "100%", height: "28", role: "img", "aria-label": v, children: p.map((t, w) => /* @__PURE__ */ e("rect", { className: f("sd-task__cell", t.verdict ? `is-${t.verdict}` : "is-open"), x: re(w * x / 100), y: "2", width: re((x - 0.6) / 100), height: "24", rx: "2" }, w)) }),
      /* @__PURE__ */ e("p", { className: "sd-task__words", "aria-live": "polite", children: v }),
      /* @__PURE__ */ s("ul", { className: "sd-ckey__list", "aria-label": "Key", children: [
        /* @__PURE__ */ s("li", { className: "sd-ckey__item", children: [
          /* @__PURE__ */ e("svg", { width: "16", height: "16", "aria-hidden": "true", children: /* @__PURE__ */ e("rect", { className: "sd-task__cell is-match", x: "1", y: "1", width: "14", height: "14", rx: "2" }) }),
          "Matches"
        ] }),
        /* @__PURE__ */ s("li", { className: "sd-ckey__item", children: [
          /* @__PURE__ */ e("svg", { width: "16", height: "16", "aria-hidden": "true", children: /* @__PURE__ */ e("rect", { className: "sd-task__cell is-check", x: "1", y: "1", width: "14", height: "14", rx: "2" }) }),
          "Needs a check"
        ] }),
        /* @__PURE__ */ s("li", { className: "sd-ckey__item", children: [
          /* @__PURE__ */ e("svg", { width: "16", height: "16", "aria-hidden": "true", children: /* @__PURE__ */ e("rect", { className: "sd-task__cell is-missing", x: "1", y: "1", width: "14", height: "14", rx: "2" }) }),
          be.notRecorded
        ] }),
        /* @__PURE__ */ s("li", { className: "sd-ckey__item", children: [
          /* @__PURE__ */ e("svg", { width: "16", height: "16", "aria-hidden": "true", children: /* @__PURE__ */ e("rect", { className: "sd-task__cell is-open", x: "1", y: "1", width: "14", height: "14", rx: "2" }) }),
          "Not checked yet"
        ] })
      ] })
    ] }),
    r.length > 0 && (i ? /* @__PURE__ */ e(ye, { summary: `${r.length} tool ${r.length === 1 ? "call" : "calls"}`, children: /* @__PURE__ */ e(pe, { calls: r }) }) : /* @__PURE__ */ s("div", { children: [
      /* @__PURE__ */ s("p", { className: "sd-label", children: [
        "Tool calls · ",
        r.length
      ] }),
      /* @__PURE__ */ e(pe, { calls: r })
    ] }))
  ] });
}
function pe({ calls: a }) {
  return /* @__PURE__ */ e("ol", { className: "sd-task__calls", children: a.map((n, l) => /* @__PURE__ */ s("li", { children: [
    /* @__PURE__ */ e("code", { className: "sd-mono", children: n.tool }),
    " ",
    /* @__PURE__ */ e("span", { children: n.detail }),
    n.result && /* @__PURE__ */ s("span", { className: "sd-task__result", children: [
      " → ",
      n.result
    ] })
  ] }, l)) });
}
function De({ label: a = "Ask about the findings", value: n, onChange: l, onSend: r, onStop: p, working: c, limit: g = 600, attached: o = [], onRemoveSource: C, attachActions: k, compact: m, placeholder: i, only: y, onOnlyChange: h, className: x }) {
  const [v, t] = W(!0), w = y ?? v, K = ($) => {
    t($), h == null || h($);
  }, [M, L] = W(!1), u = n.length, j = u > g, B = !j && u >= g * 0.9, S = !n.trim(), q = o.length, b = [
    j && z.overBy(u - g),
    w && q === 0 && z.switchNoSources,
    M && S && z.typeFirst
  ].filter(($) => !!$), O = j || S || w && q === 0, d = `sd-prompt-${ge().replace(/:/g, "")}`, R = () => {
    if (!c) {
      if (O) {
        L(!0);
        return;
      }
      L(!1), r(n, { onlyAttached: w && q > 0, sources: o });
    }
  }, N = ($) => {
    $.key === "Enter" && ($.ctrlKey || $.metaKey) && ($.preventDefault(), R());
  }, F = /* @__PURE__ */ s("svg", { className: "sd-prompt__bar", width: "120", height: "8", "aria-hidden": "true", focusable: "false", children: [
    /* @__PURE__ */ e("rect", { className: "sd-prompt__track", x: "0", y: "0", width: "100%", height: "8", rx: "4" }),
    /* @__PURE__ */ e("rect", { className: f("sd-prompt__fill", B && "is-near", j && "is-over"), x: "0", y: "0", width: re(Math.min(1, u / g)), height: "8", rx: "4" })
  ] });
  return /* @__PURE__ */ s("form", { className: f("sd-prompt", "sd-prompt--composer", m && "is-compact", c && "is-working", j && "is-over", x), onSubmit: ($) => {
    $.preventDefault(), R();
  }, children: [
    /* @__PURE__ */ s("div", { className: "sd-prompt__srcs", children: [
      m ? /* @__PURE__ */ e("span", { className: "sd-prompt__kchip is-finding", children: /* @__PURE__ */ e("span", { className: "sd-prompt__tx", children: z.attachedSummary(q) }) }) : o.map(($) => {
        const V = z.kind[$.kind ?? "finding"];
        return /* @__PURE__ */ s("span", { className: f("sd-prompt__kchip", $.kind !== "file" && "is-finding"), children: [
          /* @__PURE__ */ e("span", { className: "sd-prompt__k", children: V }),
          /* @__PURE__ */ e("span", { className: "sd-prompt__tx", children: $.label }),
          C && /* @__PURE__ */ e(ee, { label: z.removeSource(V, $.label), icon: /* @__PURE__ */ e(I, { name: "close", size: 14 }), variant: "plain", shape: "round", onClick: () => C($.id), disabled: c })
        ] }, $.id);
      }),
      k,
      m && /* @__PURE__ */ e("span", { className: f("sd-prompt__count", B && "is-warn"), children: z.lengthShort(u, g) })
    ] }),
    /* @__PURE__ */ e(le, { label: a, value: n, onChange: ($) => l($.target.value), onKeyDown: N, disabled: c, rows: m ? 2 : 3, placeholder: i, "aria-describedby": m ? void 0 : d, className: "sd-prompt__ta" }),
    /* @__PURE__ */ s("div", { className: "sd-prompt__row", children: [
      /* @__PURE__ */ e(ce, { label: m ? z.onlyTheseShort : z.onlyThese, checked: w, disabled: c, onChange: ($) => K($.target.checked) }),
      !m && /* @__PURE__ */ s("span", { className: "sd-prompt__len", id: d, children: [
        F,
        /* @__PURE__ */ e("span", { className: f("sd-prompt__count", B && "is-warn"), children: z.lengthOf(u, g) })
      ] }),
      c ? /* @__PURE__ */ e(T, { variant: "secondary", className: "sd-prompt__stop", icon: m ? void 0 : /* @__PURE__ */ e(I, { name: "pause" }), onClick: p, children: z.stop }) : /* @__PURE__ */ e(T, { type: "submit", icon: m ? void 0 : /* @__PURE__ */ e(I, { name: "arrowRight" }), "aria-disabled": O || void 0, className: f(O && "is-off"), children: z.send })
    ] }),
    !m && w && /* @__PURE__ */ e("div", { className: "sd-prompt__scope", children: q ? z.scope(q) : z.noneYet }),
    !m && b.map(($) => /* @__PURE__ */ s("p", { className: "sd-prompt__err", children: [
      /* @__PURE__ */ e(I, { name: "error", size: 16 }),
      $
    ] }, $))
  ] });
}
function cs({ items: a, onPick: n, label: l = "Suggested questions (they fill the box)", scroll: r, className: p }) {
  return /* @__PURE__ */ e("ul", { className: f("sd-prompt__sugg", "sd-prompt__sugs", r && "is-scroll", p), "aria-label": l, children: a.map((c) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ e("button", { type: "button", className: "sd-prompt__sug", onClick: () => n(c), children: c }) }, c)) });
}
function os({ question: a, phase: n, editing: l, sources: r, answer: p, onlyAttached: c = !0, onEdit: g, onFinish: o, compact: C, className: k }) {
  const m = n === "done" || n === "idle" && !!l, i = n === "idle" && !!l, y = n === "working" ? z.sentWorking : n === "stopped" ? z.sentStopped : n === "done" ? z.answeredFrom(r) : z.beingEdited;
  return /* @__PURE__ */ s("div", { className: f("sd-pex", C && "is-compact", k), children: [
    a && /* @__PURE__ */ e("div", { className: "sd-pex__bub", children: a }),
    a && !C && /* @__PURE__ */ s("div", { className: "sd-pex__meta", children: [
      /* @__PURE__ */ e("span", { children: y }),
      n !== "working" && n !== "idle" && g && /* @__PURE__ */ e(T, { variant: "quiet", size: "sm", onClick: g, children: z.editThis })
    ] }),
    n === "working" && /* @__PURE__ */ s("div", { className: "sd-pex__ans", "aria-live": "polite", children: [
      !C && /* @__PURE__ */ e("span", { className: "sd-pex__lab", children: z.working }),
      /* @__PURE__ */ s("span", { className: "sd-pex__busy", children: [
        /* @__PURE__ */ s("span", { className: "sd-pex__dots", "aria-hidden": "true", children: [
          /* @__PURE__ */ e("span", {}),
          /* @__PURE__ */ e("span", {}),
          /* @__PURE__ */ e("span", {})
        ] }),
        C ? z.workingShort : z.reading(r)
      ] }),
      !C && o && /* @__PURE__ */ e(T, { variant: "quiet", size: "sm", onClick: o, children: z.letFinish })
    ] }),
    n === "stopped" && !C && /* @__PURE__ */ s("div", { className: "sd-pex__ans is-stopped", children: [
      /* @__PURE__ */ e("span", { className: "sd-pex__lab", children: z.stopped }),
      z.stoppedLine
    ] }),
    m && p && /* @__PURE__ */ s("div", { className: f("sd-pex__ans", i && "is-old"), children: [
      /* @__PURE__ */ e("span", { className: "sd-pex__tag", children: z.exampleAnswer }),
      /* @__PURE__ */ s("span", { children: [
        p,
        !C && /* @__PURE__ */ s(Z, { children: [
          " ",
          /* @__PURE__ */ e("span", { className: "sd-pex__note", children: i ? z.willReplace : c ? z.usedOnly : z.mayUseLibrary })
        ] })
      ] })
    ] })
  ] });
}
function hs({ label: a = "Ask about the findings", focusText: n = "What does 97%…", limit: l = 600, className: r }) {
  const p = [["empty", a], ["focus", n], ["near", `${l - 40} of ${l}`], ["over", `${l + 12} of ${l}`], ["working", z.sendIsStop]];
  return /* @__PURE__ */ e("div", { className: f("sd-pstates", r), children: p.map(([c, g]) => /* @__PURE__ */ s("div", { className: "sd-pstates__one", children: [
    /* @__PURE__ */ e("span", { className: "sd-pstates__lab", children: z.states[c] }),
    /* @__PURE__ */ e("div", { className: `sd-pstates__mini is-${c}`, "data-force": c === "focus" ? "focus" : void 0, children: g })
  ] }, c)) });
}
function ps(a) {
  return a.layout === "composer" ? /* @__PURE__ */ e(De, { ...a }) : /* @__PURE__ */ e(Le, { ...a });
}
function Le({ label: a = "Ask about the findings", value: n, onChange: l, onSend: r, onStop: p, working: c, limit: g = 600, attached: o = [], onRemoveSource: C, attachActions: k, lastQuestion: m, suggestions: i = [], className: y }) {
  const [h, x] = W(o.length > 0), v = ne(o.length > 0);
  Ne(() => {
    o.length > 0 && !v.current && x(!0), o.length === 0 && x(!1), v.current = o.length > 0;
  }, [o.length]);
  const t = ne(null), w = n.length, K = w >= g * 0.9 && w <= g, M = w > g, L = n.trim() === "", u = `sd-prompt-${ge().replace(/:/g, "")}`, j = () => {
    !L && !M && !c && r(n, { onlyAttached: h && o.length > 0, sources: o });
  }, B = (S) => {
    S.key === "Enter" && (S.ctrlKey || S.metaKey) && (S.preventDefault(), j());
  };
  return /* @__PURE__ */ s("form", { className: f("sd-prompt", c && "is-working", M && "is-over", y), onSubmit: (S) => {
    S.preventDefault(), j();
  }, children: [
    m && !c && /* @__PURE__ */ s("p", { className: "sd-prompt__last", children: [
      /* @__PURE__ */ s("span", { children: [
        "Last question: “",
        m,
        "”"
      ] }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-prompt__edit", onClick: () => {
        var S;
        l(m), (S = t.current) == null || S.focus();
      }, children: "Edit the last question" })
    ] }),
    o.length > 0 && /* @__PURE__ */ e("ul", { className: "sd-prompt__chips", "aria-label": "Attached sources", children: o.map((S) => /* @__PURE__ */ s("li", { className: "sd-prompt__chip", children: [
      /* @__PURE__ */ e(I, { name: S.kind === "file" ? "bookmark" : "saved", size: 14 }),
      /* @__PURE__ */ e("span", { children: S.label }),
      C && /* @__PURE__ */ e(ee, { label: `Remove ${S.label}`, icon: /* @__PURE__ */ e(I, { name: "close", size: 14 }), variant: "plain", onClick: () => C(S.id), disabled: c })
    ] }, S.id)) }),
    /* @__PURE__ */ e(
      le,
      {
        ref: t,
        label: a,
        value: n,
        onChange: (S) => l(S.target.value),
        onKeyDown: B,
        readOnly: c,
        rows: 3,
        "aria-describedby": u,
        error: M ? `${w - g} characters over the limit of ${g}. Shorten the question to send it.` : void 0
      }
    ),
    /* @__PURE__ */ s("div", { className: "sd-prompt__meter", id: u, children: [
      /* @__PURE__ */ s("svg", { width: "100%", height: "6", "aria-hidden": "true", focusable: "false", children: [
        /* @__PURE__ */ e("rect", { className: "sd-prompt__track", x: "0", y: "0", width: "100%", height: "6", rx: "3" }),
        /* @__PURE__ */ e("rect", { className: f("sd-prompt__fill", K && "is-near", M && "is-over"), x: "0", y: "0", width: re(Math.min(1, w / g)), height: "6", rx: "3" })
      ] }),
      /* @__PURE__ */ s("span", { className: f("sd-prompt__count", (K || M) && "is-warn"), children: [
        w,
        " of ",
        g,
        K ? " · near the limit" : ""
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-prompt__row", children: [
      k,
      /* @__PURE__ */ e(ce, { label: "Only use these sources", checked: h && o.length > 0, disabled: o.length === 0 || c, onChange: (S) => x(S.target.checked), hint: o.length === 0 ? "Attach a source to use this." : void 0 }),
      c ? /* @__PURE__ */ e(T, { variant: "secondary", icon: /* @__PURE__ */ e(I, { name: "pause" }), onClick: p, children: "Stop" }) : /* @__PURE__ */ e(T, { type: "submit", icon: /* @__PURE__ */ e(I, { name: "arrowUp" }), disabled: L || M, children: "Send" })
    ] }),
    i.length > 0 && !c && /* @__PURE__ */ e("ul", { className: "sd-prompt__sugg", "aria-label": "Suggested questions (they fill the box)", children: i.map((S) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ e("button", { type: "button", className: "sd-pchip", onClick: () => {
      var q;
      l(S), (q = t.current) == null || q.focus();
    }, children: S }) }, S)) })
  ] });
}
const fe = { same: "Same claim", different: "Different claims", one: "On one side only" }, ke = { same: "=", different: "≠", one: "1" };
function ms(a) {
  return a.layout === "board" ? /* @__PURE__ */ e(We, { ...a }) : /* @__PURE__ */ e(ze, { ...a });
}
function We({ question: a, claims: n, labelA: l = "Answer A", labelB: r = "Answer B", reasons: p = [...P.reasons], onPick: c, example: g, phoneLabel: o, className: C }) {
  const [k, m] = W(!1), [i, y] = W(""), [h, x] = W([]), [v, t] = W(!1), [w, K] = W(""), M = n.map((d) => ({ ...d, mark: d.mark ?? (!d.a || !d.b ? "one" : d.a.text === d.b.text ? "same" : "different") })), L = (d) => M.map((R) => R[d]).filter((R) => !!R && !R.source).map((R) => R.text), u = [];
  v && !i && u.push(P.pickFirst), v && (i === "a" || i === "b") && h.length === 0 && u.push(P.reasonFirst);
  const j = () => {
    if (!i || i !== "same" && h.length === 0) {
      t(!0);
      return;
    }
    t(!1), c == null || c({ choice: i, reasons: h, flagged: i === "same" ? [] : L(i) }), K(P.recorded(i === "same" ? P.aboutSame : i === "a" ? l : r, h));
  }, B = (d) => d.mark === "one" ? d.a ? P.onlyIn(l) : P.onlyIn(r) : fe[d.mark], S = (d, R, N) => /* @__PURE__ */ s("div", { className: f("sd-cmpb__cell", !d && "is-miss", d && R.mark !== "same" && "is-diff", k && R.mark === "same" && "is-dim"), children: [
    N && /* @__PURE__ */ e("span", { className: "sd-cmpb__pl", children: N }),
    /* @__PURE__ */ e("span", { children: d ? d.text : P.notMentioned }),
    d && /* @__PURE__ */ e("span", { className: "sd-cmpb__src", children: d.source ? /* @__PURE__ */ e("span", { className: f("sd-cmpb__t", d.sourceKind === "reading" && "is-reading"), children: d.source }) : /* @__PURE__ */ e("span", { className: "sd-cmpb__t is-none", children: P.noSource }) })
  ] }), q = (d, R) => /* @__PURE__ */ e("span", { className: f("sd-cmpb__mk", `is-${d.mark}`, R && "is-sm"), role: "img", "aria-label": B(d), children: ke[d.mark] }), b = (d, R) => /* @__PURE__ */ e("button", { type: "button", className: "sd-cmpb__btn", "aria-pressed": i === d, onClick: () => y(d), children: R }, d), O = (d) => d.replace(/^Answer /, "");
  return /* @__PURE__ */ s("div", { className: f("sd-cmpb", o && "has-phone", C), children: [
    /* @__PURE__ */ s("section", { className: "sd-cmpb__main", "aria-label": P.region(a), children: [
      /* @__PURE__ */ s("div", { className: "sd-cmpb__qrow", children: [
        /* @__PURE__ */ s("p", { className: "sd-cmpb__q", children: [
          '"',
          a,
          '"'
        ] }),
        /* @__PURE__ */ e(ce, { label: P.diffOnly, checked: k, onChange: (d) => m(d.target.checked) })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-cmpb__grid sd-cmpb__head", children: [
        /* @__PURE__ */ s("div", { className: "sd-cmpb__colh", children: [
          l,
          g && /* @__PURE__ */ e("span", { className: "sd-cmpb__ex", children: P.example })
        ] }),
        /* @__PURE__ */ e("span", {}),
        /* @__PURE__ */ s("div", { className: "sd-cmpb__colh", children: [
          r,
          g && /* @__PURE__ */ e("span", { className: "sd-cmpb__ex", children: P.example })
        ] })
      ] }),
      /* @__PURE__ */ e("ol", { className: "sd-cmpb__rows", "aria-label": P.rowsLabel, children: M.map((d, R) => /* @__PURE__ */ s("li", { className: "sd-cmpb__grid", children: [
        S(d.a, d),
        /* @__PURE__ */ e("span", { className: "sd-cmpb__gut", children: q(d) }),
        S(d.b, d)
      ] }, R)) }),
      /* @__PURE__ */ s("div", { className: "sd-cmpb__pick", children: [
        /* @__PURE__ */ s("div", { className: "sd-cmpb__line", role: "group", "aria-label": P.whichBetter, children: [
          /* @__PURE__ */ e("span", { className: "sd-cmpb__lab", children: P.whichShort }),
          b("a", P.better(O(l))),
          b("b", P.better(O(r))),
          b("same", P.aboutSame)
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-cmpb__line", role: "group", "aria-label": P.whyGroup, children: [
          /* @__PURE__ */ e("span", { className: "sd-cmpb__lab", children: P.why }),
          p.map((d) => /* @__PURE__ */ e("button", { type: "button", className: "sd-cmpb__rc", "aria-pressed": h.includes(d), onClick: () => x(h.includes(d) ? h.filter((R) => R !== d) : [...h, d]), children: d }, d))
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-cmpb__line", children: [
          /* @__PURE__ */ e(T, { onClick: j, children: P.record }),
          u.map((d) => /* @__PURE__ */ s("p", { className: "sd-prompt__err", role: "alert", children: [
            /* @__PURE__ */ e(I, { name: "error", size: 16 }),
            d
          ] }, d))
        ] }),
        w && /* @__PURE__ */ s("div", { className: "sd-cmpb__toast", role: "status", children: [
          /* @__PURE__ */ e("span", { children: w }),
          /* @__PURE__ */ e(ee, { variant: "onDark", label: P.closeMessage, icon: /* @__PURE__ */ e(I, { name: "close", size: 18 }), onClick: () => K("") })
        ] })
      ] })
    ] }),
    o && /* @__PURE__ */ s("div", { className: "sd-cmpb__phone", children: [
      /* @__PURE__ */ e("span", { className: "sd-cmpb__lab", children: o }),
      M.map((d, R) => /* @__PURE__ */ s("div", { className: "sd-cmpb__pc", children: [
        /* @__PURE__ */ s("div", { className: "sd-cmpb__pm", children: [
          q(d, !0),
          /* @__PURE__ */ e("span", { children: B(d) })
        ] }),
        S(d.a, d, O(l)),
        S(d.b, d, O(r))
      ] }, R)),
      /* @__PURE__ */ s("div", { className: "sd-cmpb__two", children: [
        b("a", P.better(O(l))),
        b("b", P.better(O(r)))
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-cmpb__note", children: P.reasonsSheet })
    ] })
  ] });
}
function ze({ question: a, claims: n, labelA: l = "Answer A", labelB: r = "Answer B", reasons: p = ["Every claim has a source", "States its limits", "Plainer words", "Numbers match the source"], onPick: c, example: g, className: o }) {
  const [C, k] = W(!1), [m, i] = W(""), [y, h] = W([]), [x, v] = W(!1), [t, w] = W(""), K = n.map((b) => ({ ...b, mark: b.mark ?? (!b.a || !b.b ? "one" : b.a.text === b.b.text ? "same" : "different") })), M = C ? K.filter((b) => b.mark !== "same") : K, u = m === "a" || m === "b" ? ((b) => K.map((O) => O[b]).filter((O) => !!O && !O.source).map((O) => O.text))(m) : [], j = m === "a" || m === "b", B = x && (m ? j && y.length === 0 ? "Pick at least one reason, so the pick can teach something." : void 0 : "Pick an answer, or “About the same”."), S = () => {
    v(!0), !(!m || j && y.length === 0) && (c == null || c({ choice: m, reasons: y, flagged: u }), w(`Recorded: ${m === "same" ? "about the same" : m === "a" ? l : r}${y.length ? `, because: ${y.join(", ").toLowerCase()}` : ""}.${u.length ? ` ${u.length} claim${u.length === 1 ? "" : "s"} without a source stay${u.length === 1 ? "s" : ""} flagged.` : ""}`));
  }, q = (b, O) => b ? /* @__PURE__ */ s("div", { className: f("sd-agcmp__cell", !b.source && "is-unsourced"), children: [
    /* @__PURE__ */ e("span", { className: "sd-agcmp__who", children: O }),
    /* @__PURE__ */ e("p", { children: b.text }),
    b.source ? /* @__PURE__ */ s("span", { className: "sd-agcmp__src", children: [
      "Source: ",
      b.source
    ] }) : /* @__PURE__ */ e("span", { className: "sd-agcmp__nosrc", children: "No source" })
  ] }) : /* @__PURE__ */ s("div", { className: "sd-agcmp__cell is-absent", children: [
    /* @__PURE__ */ e("span", { className: "sd-agcmp__who", children: O }),
    /* @__PURE__ */ e("p", { children: "Not in this answer." })
  ] });
  return /* @__PURE__ */ s("section", { className: f("sd-agcmp", o), "aria-label": `Compare two answers: ${a}`, children: [
    /* @__PURE__ */ s("p", { className: "sd-agcmp__q", children: [
      "“",
      a,
      "”"
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-agcmp__bar", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": C, onClick: () => k(!C), children: "Differences only" }),
      g && /* @__PURE__ */ e(J, { kind: "illustrative", children: "Example answers" })
    ] }),
    /* @__PURE__ */ e("ol", { className: "sd-agcmp__rows", "aria-label": "Claims, side by side", children: M.map((b, O) => /* @__PURE__ */ s("li", { className: f("sd-agcmp__row", `is-${b.mark}`), children: [
      q(b.a, l),
      /* @__PURE__ */ e("span", { className: "sd-agcmp__mark", role: "img", "aria-label": fe[b.mark], children: /* @__PURE__ */ e("span", { "aria-hidden": "true", children: ke[b.mark] }) }),
      q(b.b, r)
    ] }, O)) }),
    /* @__PURE__ */ s("div", { className: "sd-agcmp__pick", children: [
      /* @__PURE__ */ e(ve, { legend: "Which is better?", name: `pick-${a.length}`, value: m, onChange: (b) => i(b), options: [{ value: "a", label: l }, { value: "b", label: r }, { value: "same", label: "About the same" }] }),
      /* @__PURE__ */ s("fieldset", { className: "sd-fieldset", children: [
        /* @__PURE__ */ s("legend", { className: "sd-field__label", children: [
          "Why? ",
          j ? "Pick at least one reason" : "Optional"
        ] }),
        p.map((b) => /* @__PURE__ */ e(we, { label: b, checked: y.includes(b), onChange: (O) => h(O.target.checked ? [...y, b] : y.filter((d) => d !== b)) }, b))
      ] }),
      u.length > 0 && /* @__PURE__ */ s("p", { className: "sd-agcmp__flag", children: [
        /* @__PURE__ */ e(I, { name: "warning", size: 16 }),
        " ",
        u.length,
        " claim",
        u.length === 1 ? "" : "s",
        " in this answer ",
        u.length === 1 ? "has" : "have",
        " no source. You can still pick it; the claim stays flagged."
      ] }),
      B && /* @__PURE__ */ s("p", { className: "sd-field__error", role: "alert", children: [
        /* @__PURE__ */ e(I, { name: "alert", size: 16 }),
        B
      ] }),
      /* @__PURE__ */ e(T, { onClick: S, children: "Record my pick" }),
      /* @__PURE__ */ e("p", { className: "sd-agcmp__done", role: "status", children: t })
    ] })
  ] });
}
const ie = ["public", "company", "reading", "proposal", "illustrative", "notStated", "notChecked"], te = (a) => a === "notStated" || a === "notChecked" ? be[a] : oe[a];
function de(a) {
  return ie.map((n) => ({ kind: n, label: te(n), count: a.filter((l) => l.kind === n).length })).filter((n) => n.count > 0);
}
const Ie = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"], me = (a) => Ie[a] ?? String(a);
function Fe(a) {
  const n = de(a), l = me(a.length);
  return `${l.charAt(0).toUpperCase()}${l.slice(1)} ${a.length === 1 ? "claim" : "claims"}: ${n.map((r) => `${me(r.count)} ${r.label.toLowerCase()}`).join(", ")}`;
}
function Ke({ claims: a, showClaims: n = !0, spelled: l, bars: r, className: p }) {
  const c = [...a].sort((i, y) => ie.indexOf(i.kind) - ie.indexOf(y.kind)), o = de(a).map((i) => `${i.label} ${i.count}`).join(", "), C = l ? Fe(a) : `${D.howSure}: ${a.length} ${a.length === 1 ? "claim" : "claims"}. ${o}.`, k = /* @__PURE__ */ e("ol", { className: "sd-sure__strip", "aria-label": C, children: c.map((i, y) => /* @__PURE__ */ e("li", { className: f("sd-sure__seg", `is-${i.kind}`), children: !r && te(i.kind) }, y)) }), m = l && /* @__PURE__ */ s("p", { className: "sd-sure__order", children: [
    D.stripOrder,
    ": ",
    de(a).map((i) => i.label.toLowerCase()).join(" · ")
  ] });
  return /* @__PURE__ */ s("div", { className: f("sd-sure", r && "sd-sure--bars", p), children: [
    !r && /* @__PURE__ */ e("p", { className: "sd-label sd-sure__label", children: D.howSure }),
    !r && k,
    !r && m,
    n && /* @__PURE__ */ e("ul", { className: "sd-sure__claims", "aria-label": "Claims and how sure each is", children: a.map((i, y) => /* @__PURE__ */ s("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-sure__text", children: i.text }),
      i.kind === "notStated" || i.kind === "notChecked" ? /* @__PURE__ */ e("span", { className: f("sd-sure__gap", `is-${i.kind}`), children: te(i.kind) }) : /* @__PURE__ */ e(J, { kind: i.kind })
    ] }, y)) }),
    r && k,
    r && m
  ] });
}
function _s({ claims: a, spelled: n, bars: l, onSend: r, upReasons: p = D.upReasons, downReasons: c = D.downReasons, className: g }) {
  const [o, C] = W(""), [k, m] = W([]), [i, y] = W(!1), [h, x] = W(""), v = Q(void 0, "fb"), t = o === "up" ? p : o === "down" ? c : [], w = o === "down" && k.length === 0, K = (L) => {
    C(o === L ? "" : L), m([]), y(!1), x("");
  }, M = () => {
    if (o) {
      if (w) {
        y(!0);
        return;
      }
      r == null || r({ vote: o, reasons: k }), x(D.sent(k)), y(!1);
    }
  };
  return /* @__PURE__ */ s("div", { className: f("sd-fb", g), children: [
    a && a.length > 0 && /* @__PURE__ */ e(Ke, { claims: a, spelled: n, bars: l }),
    /* @__PURE__ */ s("div", { className: "sd-fb__row", role: "group", "aria-labelledby": `${v}-q`, children: [
      /* @__PURE__ */ e("p", { className: "sd-fb__q", id: `${v}-q`, children: D.useful }),
      /* @__PURE__ */ e(ee, { label: D.up, icon: /* @__PURE__ */ e(I, { name: "thumbUp" }), pressed: o === "up", onClick: () => K("up") }),
      /* @__PURE__ */ e(ee, { label: D.down, icon: /* @__PURE__ */ e(I, { name: "thumbDown" }), pressed: o === "down", onClick: () => K("down") })
    ] }),
    o && /* @__PURE__ */ s("fieldset", { className: "sd-fb__reasons", "aria-describedby": i && w ? `${v}-err` : void 0, children: [
      /* @__PURE__ */ e("legend", { className: "sd-field__label", children: o === "up" ? D.whatWasGood : D.whatWentWrong }),
      /* @__PURE__ */ e("ul", { className: "sd-fb__chips", children: t.map((L) => {
        const u = k.includes(L);
        return /* @__PURE__ */ e("li", { children: /* @__PURE__ */ s("button", { type: "button", className: f("sd-pchip", "sd-fb__chip", u && "is-on"), "aria-pressed": u, onClick: () => m(u ? k.filter((j) => j !== L) : [...k, L]), children: [
          u && /* @__PURE__ */ e(I, { name: "check", size: 16 }),
          L
        ] }) }, L);
      }) }),
      i && w && /* @__PURE__ */ s("p", { className: "sd-field__error", id: `${v}-err`, role: "alert", children: [
        /* @__PURE__ */ e(I, { name: "alert", size: 16 }),
        D.pickAReason
      ] }),
      /* @__PURE__ */ e("div", { children: /* @__PURE__ */ e(T, { size: "sm", onClick: M, children: D.send }) })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-fb__sent", role: "status", children: h })
  ] });
}
const _e = (a) => {
  const [n, l, r] = a.split("-").map(Number);
  return Date.UTC(n, (l ?? 1) - 1, r ?? 1) / 864e5;
}, qe = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], Pe = (a) => {
  const [n, l, r] = a.split("-").map(Number);
  return `${r} ${qe[(l ?? 1) - 1]} ${n}`;
};
function je(a, n) {
  return a.lastUsed ? Math.floor(_e(n) - _e(a.lastUsed)) : 0;
}
function us({ items: a, today: n, onForget: l, unusedDays: r = Te, emptyAction: p, className: c }) {
  const [g, o] = W(!1), [C, k] = W(""), m = Q(void 0, "mem"), i = a.filter((t) => je(t, n) >= r), y = a.filter((t) => !i.includes(t)), h = (t) => {
    l(t.map((w) => w.id)), k(D.forgotten(t.length === 1 ? t[0].say ?? t[0].text : D.things(t.length)));
  }, x = (t) => /* @__PURE__ */ s("li", { className: "sd-mem__item", children: [
    /* @__PURE__ */ s("div", { className: "sd-mem__words", children: [
      /* @__PURE__ */ e("p", { className: "sd-mem__text", lang: t.lang, children: t.text }),
      /* @__PURE__ */ s("p", { className: "sd-mem__from", children: [
        t.from,
        t.lastUsed && ` · ${D.lastUsed(Pe(t.lastUsed))}`
      ] }),
      t.draft && /* @__PURE__ */ e("span", { className: "sd-mem__draft", children: D.draftTranslation })
    ] }),
    /* @__PURE__ */ e(ee, { label: D.forget(t.say ?? t.text), icon: /* @__PURE__ */ e(I, { name: "trash" }), onClick: () => h([t]) })
  ] }, t.id), v = Se.forgetAll(a.length);
  return /* @__PURE__ */ s("section", { className: f("sd-mem", c), "aria-labelledby": `${m}-t`, children: [
    /* @__PURE__ */ s("div", { className: "sd-mem__head", children: [
      /* @__PURE__ */ e("h3", { className: "sd-mem__title", id: `${m}-t`, children: D.remembers }),
      /* @__PURE__ */ e("span", { className: "sd-mem__count", children: D.things(a.length) })
    ] }),
    a.length === 0 ? /* @__PURE__ */ s("div", { className: "sd-mem__empty", children: [
      /* @__PURE__ */ e("p", { className: "sd-mem__emptyt", children: D.nothingRemembered }),
      /* @__PURE__ */ e("p", { className: "sd-mem__emptyb", children: D.nothingRememberedBody }),
      p && /* @__PURE__ */ e(T, { variant: "secondary", size: "sm", onClick: p.onClick, children: p.label })
    ] }) : /* @__PURE__ */ s(Z, { children: [
      y.length > 0 && /* @__PURE__ */ e("ul", { className: "sd-mem__list", "aria-label": D.remembers, children: y.map(x) }),
      i.length > 0 && /* @__PURE__ */ s("div", { className: "sd-mem__old", role: "group", "aria-labelledby": `${m}-old`, children: [
        /* @__PURE__ */ s("p", { className: "sd-mem__oldt", id: `${m}-old`, children: [
          /* @__PURE__ */ e(I, { name: "clock", size: 16 }),
          D.unused(r)
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-mem__oldn", children: D.unusedNote }),
        /* @__PURE__ */ e("ul", { className: "sd-mem__list", children: i.map(x) }),
        i.length > 1 && /* @__PURE__ */ e(T, { variant: "secondary", size: "sm", onClick: () => h(i), children: D.forgetThese(i.length) })
      ] }),
      /* @__PURE__ */ e("div", { children: /* @__PURE__ */ e(T, { variant: "quiet", size: "sm", onClick: () => o(!0), children: D.forgetEverything }) })
    ] }),
    /* @__PURE__ */ e($e, { open: g && a.length > 0, title: v.title, keepLabel: v.keep, confirmLabel: v.confirm, onKeep: () => o(!1), onConfirm: () => {
      o(!1), h(a);
    }, children: v.body }),
    /* @__PURE__ */ e("p", { className: "sd-vh", role: "status", "aria-live": "polite", children: C })
  ] });
}
function Ns({ className: a }) {
  const n = [["default", D.thumbStates.default], ["hover", D.thumbStates.hover], ["focus", D.thumbStates.focus], ["on", D.thumbStates.chosen]];
  return /* @__PURE__ */ e("div", { className: f("sd-thstates", a), "aria-hidden": "true", children: n.map(([l, r]) => /* @__PURE__ */ s("div", { className: "sd-thstates__one", children: [
    /* @__PURE__ */ e("span", { className: "sd-thstates__lab", children: r }),
    /* @__PURE__ */ e("span", { className: f("sd-ibtn", "sd-ibtn--outline", l === "on" && "is-on"), "data-force": l === "hover" || l === "focus" ? l : void 0, children: /* @__PURE__ */ e(I, { name: "thumbUp" }) })
  ] }, l)) });
}
function gs({ href: a, count: n, className: l }) {
  return /* @__PURE__ */ s("a", { className: f("sd-memlink", l), href: a, children: [
    D.whatItRemembers,
    /* @__PURE__ */ s("span", { className: "sd-memlink__n", children: [
      D.things(n),
      " ›"
    ] })
  ] });
}
function ue({ sentences: a }) {
  const n = (r) => r.source !== void 0 && !r.reading, l = a.filter(n).length;
  return /* @__PURE__ */ e("span", { className: "sd-pask__meter", role: "img", "aria-label": `${a.length} ${a.length === 1 ? "sentence" : "sentences"}: ${l} with a published source, ${a.length - l} from our reading`, children: a.map((r, p) => /* @__PURE__ */ e("span", { className: f("sd-pask__bar", n(r) ? "is-pub" : "is-ours") }, p)) });
}
function bs({ title: a, sources: n, answers: l, followUps: r, closest: p, opening: c, state: g, onAskOwner: o, onStop: C, onRetry: k, statusBar: m, onBack: i, backLabel: y = "Back to the finding", newChat: h, placeholder: x, noSource: v, unknownText: t, meterKey: w = !0, followUpsLabel: K = "Follow-up questions", className: M }) {
  const L = Q(void 0, "pask"), u = () => c && l[c.q] ? [{ who: "me", text: c.q }, { who: "bot", sentences: l[c.q] }] : [], [j, B] = W(u), [S, q] = W(c ? [c.q] : []), b = !!m, [O, d] = W(""), [R, N] = W(""), F = (E) => n.find((_) => _.n === E), $ = (E) => {
    const _ = (H) => H.toLowerCase() === E.trim().toLowerCase(), A = Object.keys(l).find(_), U = v ? Object.keys(v).find(_) : void 0;
    B((H) => [...H, { who: "me", text: E }, A ? { who: "bot", sentences: l[A] } : { who: "none", q: E, text: U ? v[U] : t }]), (A || U) && q((H) => [...H, A ?? U]);
  }, V = () => {
    B(u()), q(c ? [c.q] : []), d(""), N("");
  }, Y = (E) => {
    E.preventDefault(), R.trim() && ($(R.trim()), N(""));
  }, X = r.filter((E) => !S.includes(E)), se = (E) => [...new Set(E.map((_) => _.source).filter((_) => _ !== void 0))], ae = p.source !== void 0 ? F(p.source) : void 0;
  return /* @__PURE__ */ s("section", { className: f("sd-pask", b && "is-phone", M), "aria-labelledby": L, children: [
    m && /* @__PURE__ */ s("div", { className: "sd-pask__sb", "aria-hidden": "true", children: [
      /* @__PURE__ */ e("span", { children: m.time }),
      /* @__PURE__ */ e("span", { children: m.label })
    ] }),
    /* @__PURE__ */ s("header", { className: "sd-pask__head", children: [
      i && /* @__PURE__ */ e("button", { type: "button", className: "sd-pask__ib", "aria-label": y, onClick: i, children: /* @__PURE__ */ e("svg", { width: "22", height: "22", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", children: /* @__PURE__ */ e("path", { d: "M15 6l-6 6 6 6" }) }) }),
      b && /* @__PURE__ */ e("span", { className: "sd-pask__av", "aria-hidden": "true", children: /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", children: /* @__PURE__ */ e("path", { d: "M4 5h16v11H9l-5 4z" }) }) }),
      /* @__PURE__ */ s("span", { className: "sd-pask__ht", children: [
        /* @__PURE__ */ e("h3", { className: "sd-pask__title", id: L, children: a }),
        /* @__PURE__ */ s("span", { className: "sd-pask__lead", children: [
          "Answers use the ",
          n.length,
          " sources on this page"
        ] })
      ] }),
      h && /* @__PURE__ */ e("button", { type: "button", className: "sd-pask__ib", "aria-label": "Start a new chat", onClick: V, children: /* @__PURE__ */ e("svg", { width: "22", height: "22", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", children: /* @__PURE__ */ e("path", { d: "M12 5v14M5 12h14" }) }) })
    ] }),
    /* @__PURE__ */ s("ol", { className: "sd-pask__log", "aria-live": "polite", children: [
      j.map((E, _) => /* @__PURE__ */ s("li", { className: f("sd-pask__msg", `is-${E.who}`), children: [
        E.who === "me" && /* @__PURE__ */ e("p", { className: "sd-pask__q", children: E.text }),
        E.who === "bot" && /* @__PURE__ */ s(Z, { children: [
          b ? E.sentences.map((A, U) => /* @__PURE__ */ e("p", { className: "sd-pask__a", children: A.text }, U)) : /* @__PURE__ */ e("p", { className: "sd-pask__a", children: E.sentences.map((A, U) => /* @__PURE__ */ s("span", { children: [
            A.text,
            A.source !== void 0 ? /* @__PURE__ */ s("sup", { className: "sd-pask__ref", children: [
              " ",
              A.source
            ] }) : "",
            " "
          ] }, U)) }),
          !b && /* @__PURE__ */ e(ue, { sentences: E.sentences }),
          /* @__PURE__ */ e("div", { className: "sd-pask__chips", children: se(E.sentences).map((A) => {
            const U = F(A), H = `${_}-${A}`;
            return /* @__PURE__ */ s("button", { type: "button", className: "sd-pask__chip", "aria-expanded": O === H, "aria-label": b ? `Source ${A}, ${U.short}, ${O === H ? "shown" : "show it"}` : void 0, onClick: () => d(O === H ? "" : H), children: [
              /* @__PURE__ */ e("span", { className: "sd-pask__cn", children: A }),
              U.short
            ] }, A);
          }) }),
          se(E.sentences).map((A) => {
            const U = F(A);
            return O === `${_}-${A}` && /* @__PURE__ */ s("div", { className: "sd-pask__src", children: [
              /* @__PURE__ */ s("p", { className: "sd-pask__st", children: [
                U.title,
                " ",
                /* @__PURE__ */ e(J, { kind: U.status })
              ] }),
              /* @__PURE__ */ e("p", { className: "sd-pask__sw", children: U.where }),
              U.href && /* @__PURE__ */ e("a", { className: "sd-link", href: U.href, children: "Open the source" })
            ] }, A);
          }),
          b && /* @__PURE__ */ e(ue, { sentences: E.sentences })
        ] }),
        E.who === "none" && /* @__PURE__ */ s("div", { className: "sd-pask__none", children: [
          /* @__PURE__ */ s("p", { className: "sd-pask__nh", children: [
            b && /* @__PURE__ */ s("svg", { width: "16", height: "16", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", children: [
              /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
              /* @__PURE__ */ e("path", { d: "M9 9l6 6M15 9l-6 6" })
            ] }),
            "No source"
          ] }),
          /* @__PURE__ */ e("p", { children: E.text ?? "None of the sources on this page answers that, so I won’t guess." }),
          /* @__PURE__ */ s("p", { children: [
            "Closest thing I can source: ",
            p.text,
            ae ? ` (source ${ae.n})` : "",
            "."
          ] }),
          o && /* @__PURE__ */ e(T, { size: "sm", variant: "secondary", onClick: () => o(E.q), children: "Ask the research owner" })
        ] })
      ] }, _)),
      g === "working" && /* @__PURE__ */ s("li", { className: "sd-pask__msg is-bot", children: [
        /* @__PURE__ */ s("p", { className: "sd-pask__a", children: [
          "Reading ",
          n.length,
          " sources on this page…"
        ] }),
        /* @__PURE__ */ e(T, { size: "sm", variant: "secondary", onClick: C, children: "Stop" })
      ] }),
      g === "failed" && /* @__PURE__ */ e("li", { className: "sd-pask__msg is-none", children: /* @__PURE__ */ s("div", { className: "sd-pask__none", children: [
        /* @__PURE__ */ e("p", { children: "I couldn’t open source 1, so I stopped instead of answering from memory." }),
        /* @__PURE__ */ e(T, { size: "sm", variant: "secondary", onClick: k, children: "Try again" })
      ] }) })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-pask__fups", role: "group", "aria-label": K, children: X.length ? X.map((E) => /* @__PURE__ */ e("button", { type: "button", className: "sd-pask__fup", onClick: () => $(E), children: E }, E)) : /* @__PURE__ */ e("p", { className: "sd-pask__nomore", children: "No more suggestions. Type your own below." }) }),
    /* @__PURE__ */ s("form", { className: "sd-pask__form", onSubmit: Y, children: [
      /* @__PURE__ */ e("label", { className: "sd-pask__label", htmlFor: `${L}-in`, children: "Your question" }),
      /* @__PURE__ */ s("div", { className: "sd-pask__inrow", children: [
        /* @__PURE__ */ e("input", { id: `${L}-in`, className: "sd-input sd-pask__in", value: R, placeholder: x, onChange: (E) => N(E.target.value) }),
        /* @__PURE__ */ e(T, { type: "submit", children: "Ask" })
      ] })
    ] }),
    w && /* @__PURE__ */ s("p", { className: "sd-pask__key", children: [
      /* @__PURE__ */ e("span", { className: "sd-pask__bar is-pub", "aria-hidden": "true" }),
      " Sentence with a published source ",
      /* @__PURE__ */ e("span", { className: "sd-pask__bar is-ours", "aria-hidden": "true" }),
      " Sentence from our reading"
    ] })
  ] });
}
export {
  ms as A,
  ns as C,
  D as F,
  Te as M,
  bs as P,
  rs as R,
  is as S,
  ds as T,
  _s as a,
  ls as b,
  ts as c,
  gs as d,
  us as e,
  Re as f,
  ps as g,
  os as h,
  hs as i,
  cs as j,
  Ke as k,
  Ns as l,
  je as m,
  te as n,
  Fe as o,
  Oe as r,
  de as s
};
//# sourceMappingURL=PhoneAsk-DNC7Niym.js.map
