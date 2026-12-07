import { jsxs as n, jsx as s, Fragment as f } from "react/jsx-runtime";
import { useState as C, useRef as O, useEffect as W } from "react";
import { G as w, S as z } from "./Status-CWRjdk7G.js";
import { I as q } from "./icons-CT_oB0DN.js";
import { c as _ } from "./utils-DHSPp2Zo.js";
import { c as h, l as H, S as U } from "./words-TLrjDgDv.js";
import { E as d } from "./TalkThrough-CeqeNYsH.js";
const g = (e) => /* @__PURE__ */ s(w, { kind: e }), L = (e) => e in h, b = ({ ev: e }) => L(e.tag) ? g(e.tag) : /* @__PURE__ */ s(z, { kind: e.tag, children: e.tagWord }), x = (e) => L(e.tag) ? h[e.tag] : e.tagWord ?? U[e.tag];
function V({ ev: e, el: a }) {
  return /* @__PURE__ */ n(a, { className: "sd-ev__top", children: [
    /* @__PURE__ */ s("span", { "data-slot": "tag", children: /* @__PURE__ */ s(b, { ev: e }) }),
    e.sourceWord && /* @__PURE__ */ s("span", { className: "sd-ev__word", "data-slot": "sourceWord", children: e.sourceWord }),
    e.was && /* @__PURE__ */ n("span", { className: "sd-ev__was", "data-slot": "was", children: [
      "was ",
      e.was
    ] }),
    /* @__PURE__ */ n("span", { className: "sd-ev__asof", "data-slot": "asOf", children: [
      e.asOf ? d.asOf(e.asOf) : g("notRecorded"),
      e.stale && ` · ${d.stale}`
    ] })
  ] });
}
function A({ ev: e, el: a }) {
  return /* @__PURE__ */ n(f, { children: [
    e.disagree && /* @__PURE__ */ n(a, { className: "sd-ev__two", "data-slot": "figure", children: [
      e.disagree.map((l, r) => /* @__PURE__ */ n(a, { className: "sd-ev__side", children: [
        /* @__PURE__ */ s(a, { className: "sd-ev__fig", children: l.value }),
        /* @__PURE__ */ s(a, { className: "sd-ev__sm", children: l.source })
      ] }, r)),
      /* @__PURE__ */ n(a, { className: "sd-ev__dis", children: [
        /* @__PURE__ */ s("b", { children: d.dontAgree }),
        " · ",
        d.neither
      ] })
    ] }),
    e.withdrawn && /* @__PURE__ */ s(a, { className: "sd-ev__flag", children: d.withdrawn(e.withdrawn) }),
    e.sealed && /* @__PURE__ */ n(a, { className: "sd-ev__flag sd-ev__flag--seal", children: [
      /* @__PURE__ */ s(q, { name: "locked", size: 16 }),
      d.locked(e.sealed),
      " · ",
      d.cannotChange
    ] }),
    e.notChecked && /* @__PURE__ */ s(w, { kind: "notChecked", className: "sd-ev__nc", children: `${h.notChecked} · ${e.notChecked}` })
  ] });
}
function T({ ev: e, el: a }) {
  const l = e.missing ?? [];
  return l.length ? /* @__PURE__ */ s(a, { className: "sd-ev__gaps", children: l.map((r, t) => /* @__PURE__ */ s(w, { kind: r.kind, children: `${h[r.kind]} · ${r.what}` }, t)) }) : /* @__PURE__ */ s(f, { children: d.noneMissing });
}
const B = (e) => e.sure ? d.sureVocab[e.sure.vocab] : d.sureVocab.figure;
function R({ ev: e, el: a, rowAs: l }) {
  var r;
  return /* @__PURE__ */ n(f, { children: [
    (r = e.rows) == null ? void 0 : r.map((t, i) => l === "grid" ? /* @__PURE__ */ n(a, { className: "sd-ev__row", "data-slot": "rows", children: [
      /* @__PURE__ */ s(a, { className: "sd-ev__k", children: t.label }),
      /* @__PURE__ */ s(a, { className: "sd-ev__v", children: t.value })
    ] }, i) : /* @__PURE__ */ n("p", { className: "sd-ev__sure", "data-slot": "rows", children: [
      /* @__PURE__ */ s("b", { children: t.label }),
      " ",
      t.value
    ] }, i)),
    e.quote && /* @__PURE__ */ n(a, { className: "sd-ev__quote", "data-slot": "quote", children: [
      a === "div" ? /* @__PURE__ */ s("blockquote", { className: "sd-ev__qt", children: e.quote.text }) : /* @__PURE__ */ s(a, { className: "sd-ev__qt", children: e.quote.text }),
      e.quote.where && /* @__PURE__ */ s(a, { className: "sd-ev__sm", children: e.quote.where })
    ] })
  ] });
}
function S({ ev: e }) {
  return e.source ? e.sourceHref ? /* @__PURE__ */ s("a", { href: e.sourceHref, children: e.source }) : /* @__PURE__ */ s(f, { children: e.source }) : g("notRecorded");
}
function I({ ev: e, el: a, level: l }) {
  const r = a === "span" ? "span" : `h${l}`, t = (i, c, o, p) => /* @__PURE__ */ n(a, { className: _("sd-ev__row", p), "data-slot": i, children: [
    /* @__PURE__ */ s(a, { className: "sd-ev__k", children: c }),
    /* @__PURE__ */ s(a, { className: "sd-ev__v", children: o })
  ] });
  return /* @__PURE__ */ n(f, { children: [
    e.updated && /* @__PURE__ */ n(a, { className: "sd-ev__band", children: [
      "Updated · ",
      e.updated
    ] }),
    /* @__PURE__ */ s(V, { ev: e, el: a }),
    /* @__PURE__ */ s(r, { className: "sd-ev__claim", "data-slot": "claim", children: e.claim }),
    e.figure && !e.disagree && /* @__PURE__ */ s(a, { className: "sd-ev__fig", "data-slot": "figure", children: e.figure }),
    /* @__PURE__ */ s(A, { ev: e, el: a }),
    /* @__PURE__ */ s(R, { ev: e, el: a, rowAs: "grid" }),
    t("source", d.source, /* @__PURE__ */ s(S, { ev: e })),
    t("sure", B(e), e.sure ? e.sure.word : g("notStated")),
    t("doesNotShow", d.doesNotShow, e.doesNotShow ?? g("notStated"), "sd-ev__dns"),
    t("missing", d.missing, /* @__PURE__ */ s(T, { ev: e, el: a })),
    t("wouldChange", d.wouldChange, e.wouldChange ?? g("notStated")),
    e.fingerprint && /* @__PURE__ */ n(a, { className: "sd-ev__fp", "data-slot": "fingerprint", children: [
      d.fingerprint,
      " ",
      /* @__PURE__ */ s("span", { className: "sd-mono", children: e.fingerprint })
    ] })
  ] });
}
const k = (e) => _(
  `sd-ev--${e.tag}`,
  e.withdrawn && "is-withdrawn",
  e.notChecked && "is-nc",
  e.stale && "is-stale",
  e.sealed && "is-sealed"
);
function j({ ev: e, defaultOpen: a, detail: l, className: r }) {
  const [t, i] = C(!!a), c = /* @__PURE__ */ new Map();
  return (e.missing ?? []).forEach((o) => c.set(o.kind, (c.get(o.kind) ?? 0) + 1)), /* @__PURE__ */ n("div", { className: _("sd-ev sd-ev--compact", k(e), r), children: [
    /* @__PURE__ */ n("div", { className: "sd-ev__line", children: [
      /* @__PURE__ */ s(b, { ev: e }),
      /* @__PURE__ */ s("span", { className: "sd-ev__claim", "data-slot": "claim", children: e.claim }),
      /* @__PURE__ */ n("span", { className: "sd-ev__meta", children: [
        l && e.figure && !e.disagree && /* @__PURE__ */ s("span", { className: "sd-ev__cfig", "data-slot": "figure", children: e.figure }),
        l && e.sourceWord && /* @__PURE__ */ s("span", { className: "sd-ev__word", "data-slot": "sourceWord", children: e.sourceWord }),
        l && /* @__PURE__ */ s("span", { "data-slot": "source", children: /* @__PURE__ */ s(S, { ev: e }) }),
        e.updated && /* @__PURE__ */ n("span", { className: "sd-ev__band", children: [
          "Updated · ",
          e.updated
        ] }),
        e.sure && /* @__PURE__ */ s("span", { title: `${d.sureVocab[e.sure.vocab]}: ${e.sure.word}`, children: e.sure.word }),
        /* @__PURE__ */ n("span", { children: [
          e.asOf ? d.asOf(e.asOf) : h.notRecorded,
          e.stale && ` · ${d.stale}`
        ] }),
        e.was && /* @__PURE__ */ n("span", { children: [
          "was ",
          e.was
        ] }),
        e.withdrawn && /* @__PURE__ */ s("span", { className: "sd-ev__flag", children: d.withdrawn(e.withdrawn) }),
        e.sealed && /* @__PURE__ */ s("span", { className: "sd-ev__flag sd-ev__flag--seal", children: d.locked(e.sealed) }),
        e.disagree && /* @__PURE__ */ n("span", { className: "sd-ev__flag", children: [
          d.dontAgree,
          ": ",
          e.disagree[0].value,
          " · ",
          e.disagree[1].value
        ] }),
        e.notChecked && /* @__PURE__ */ s(w, { kind: "notChecked", children: `${h.notChecked} · ${e.notChecked}` }),
        [...c].map(([o, p]) => /* @__PURE__ */ s(w, { kind: o, children: d.gapFold(p, H[o]) }, o))
      ] }),
      /* @__PURE__ */ s("button", { type: "button", className: "sd-ev__more", "aria-expanded": t, "aria-label": d.more, title: d.more, onClick: () => i(!t), children: /* @__PURE__ */ s(q, { name: "info", size: 18 }) })
    ] }),
    t && /* @__PURE__ */ n("div", { className: "sd-ev__fold", children: [
      /* @__PURE__ */ n("p", { className: "sd-ev__dns", children: [
        /* @__PURE__ */ s("b", { children: d.doesNotShow }),
        " ",
        e.doesNotShow ?? h.notStated
      ] }),
      /* @__PURE__ */ n("p", { children: [
        /* @__PURE__ */ s("b", { children: d.wouldChange }),
        " ",
        e.wouldChange ?? h.notStated
      ] })
    ] })
  ] });
}
function F({ ev: e, defaultOpen: a, className: l }) {
  const [r, t] = C(!!a), [i, c] = C(!1), o = O(null), p = O(null), $ = e.figure ?? e.claim;
  return W(() => {
    if (!r) {
      c(!1);
      return;
    }
    const u = () => {
      const m = p.current;
      if (!m || getComputedStyle(m).position !== "absolute") {
        c(!1);
        return;
      }
      const N = m.parentElement.getBoundingClientRect(), y = m.getBoundingClientRect().width, G = document.documentElement.clientWidth, M = getComputedStyle(m).direction === "rtl";
      c(M ? N.right - y < 16 : N.left + y > G - 16);
    };
    return u(), window.addEventListener("resize", u), () => window.removeEventListener("resize", u);
  }, [r]), W(() => {
    if (!r) return;
    const u = (m) => {
      var N;
      m.key === "Escape" && (t(!1), (N = o.current) == null || N.focus());
    };
    return document.addEventListener("keydown", u), () => document.removeEventListener("keydown", u);
  }, [r]), /* @__PURE__ */ n("span", { className: _("sd-ev sd-ev--inline", k(e), l), children: [
    /* @__PURE__ */ s("button", { ref: o, type: "button", className: "sd-ev__in", "aria-expanded": r, "aria-label": d.open($, x(e)), onClick: () => t(!r), children: $ }),
    /* @__PURE__ */ s("span", { className: "sd-ev__tw", "aria-hidden": "true", children: x(e) }),
    r && /* @__PURE__ */ n("span", { ref: p, className: _("sd-ev__pop", i && "is-end"), role: "group", "aria-label": e.claim, children: [
      /* @__PURE__ */ s(I, { ev: e, el: "span", level: 3 }),
      /* @__PURE__ */ s("button", { type: "button", className: "sd-ev__x", onClick: () => {
        var u;
        t(!1), (u = o.current) == null || u.focus();
      }, children: d.close })
    ] })
  ] });
}
function D({ ev: e, level: a = 3, className: l }) {
  var i;
  const r = ((i = e.missing) == null ? void 0 : i.length) ?? 0, t = `h${a}`;
  return /* @__PURE__ */ n("article", { className: _("sd-ev sd-ev--phone", k(e), l), children: [
    e.updated && /* @__PURE__ */ n("p", { className: "sd-ev__band", children: [
      "Updated · ",
      e.updated
    ] }),
    /* @__PURE__ */ n("p", { className: "sd-ev__top", children: [
      /* @__PURE__ */ s(b, { ev: e }),
      /* @__PURE__ */ n("span", { className: "sd-ev__asof", children: [
        e.asOf ? d.asOf(e.asOf) : h.notRecorded,
        e.stale && ` · ${d.stale}`
      ] })
    ] }),
    /* @__PURE__ */ s(t, { className: "sd-ev__claim", children: e.claim }),
    e.figure && !e.disagree && /* @__PURE__ */ s("p", { className: "sd-ev__fig", children: e.figure }),
    /* @__PURE__ */ s(A, { ev: e, el: "div" }),
    /* @__PURE__ */ s(R, { ev: e, el: "div", rowAs: "line" }),
    /* @__PURE__ */ n("p", { className: "sd-ev__sure", children: [
      /* @__PURE__ */ s("b", { children: B(e) }),
      " ",
      e.sure ? e.sure.word : h.notStated
    ] }),
    /* @__PURE__ */ n("details", { className: "sd-ev__dl sd-ev__dns", open: !0, children: [
      /* @__PURE__ */ s("summary", { children: d.doesNotShow }),
      /* @__PURE__ */ s("p", { children: e.doesNotShow ?? h.notStated })
    ] }),
    /* @__PURE__ */ n("details", { className: "sd-ev__dl", children: [
      /* @__PURE__ */ n("summary", { children: [
        d.missing,
        " · ",
        r || d.noneMissing
      ] }),
      /* @__PURE__ */ s(T, { ev: e, el: "div" })
    ] }),
    /* @__PURE__ */ n("details", { className: "sd-ev__dl", children: [
      /* @__PURE__ */ s("summary", { children: d.wouldChange }),
      /* @__PURE__ */ s("p", { children: e.wouldChange ?? h.notStated })
    ] }),
    /* @__PURE__ */ n("details", { className: "sd-ev__dl", children: [
      /* @__PURE__ */ s("summary", { children: d.source }),
      /* @__PURE__ */ n("p", { children: [
        e.sourceWord && /* @__PURE__ */ n(f, { children: [
          e.sourceWord,
          " · "
        ] }),
        /* @__PURE__ */ s(S, { ev: e })
      ] }),
      e.fingerprint && /* @__PURE__ */ n("p", { className: "sd-ev__fp", children: [
        d.fingerprint,
        " ",
        /* @__PURE__ */ s("span", { className: "sd-mono", children: e.fingerprint })
      ] })
    ] })
  ] });
}
function Z({ ev: e, form: a = "card", loading: l, level: r = 3, defaultOpen: t, detail: i, className: c }) {
  return l ? /* @__PURE__ */ n("div", { className: _("sd-ev sd-ev--loading", `sd-ev--${a}`, c), "aria-busy": "true", children: [
    /* @__PURE__ */ s("span", { className: "sd-ev__sk" }),
    /* @__PURE__ */ s("span", { className: "sd-ev__sk" }),
    /* @__PURE__ */ s("span", { className: "sd-ev__sk sd-ev__sk--short" }),
    /* @__PURE__ */ s("span", { className: "sd-vh", children: d.loading })
  ] }) : a === "inline" ? /* @__PURE__ */ s(F, { ev: e, defaultOpen: t, className: c }) : a === "compact" ? /* @__PURE__ */ s(j, { ev: e, defaultOpen: t, detail: i, className: c }) : a === "phone" ? /* @__PURE__ */ s(D, { ev: e, level: r, className: c }) : /* @__PURE__ */ s("article", { className: _("sd-ev sd-ev--card", k(e), c), children: /* @__PURE__ */ s(I, { ev: e, el: "div", level: r }) });
}
function v(e) {
  var a;
  return (((a = e.missing) == null ? void 0 : a.length) ?? 0) + [e.source, e.sure, e.doesNotShow, e.wouldChange, e.asOf].filter((l) => l == null).length;
}
export {
  Z as E,
  v as e
};
//# sourceMappingURL=EvObject-Ck1DNA3E.js.map
