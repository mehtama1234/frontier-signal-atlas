import { jsx as e, jsxs as s, Fragment as k } from "react/jsx-runtime";
import { S as g } from "./ScrollFrame-CCLk9mps.js";
import { useId as z, useState as R } from "react";
const $ = {
  VERIFIED: { mark: "Confirmed", means: "Checked against the source record." },
  OBSERVED: { mark: "Not checked", means: "Seen, not yet checked." },
  CONFLICTING: { mark: "Don't agree", means: "Two sources differ." },
  ABSTAINED: { mark: "Not recorded", means: "Nothing to go on; the assistant said so." },
  UNSUPPORTED: { mark: "No evidence", means: "Said, but nothing on file backs it." },
  REDACTED: { mark: "Not shown to you", means: "No access; whether it exists isn't shown." }
}, P = ["VERIFIED", "OBSERVED", "CONFLICTING", "ABSTAINED", "UNSUPPORTED", "REDACTED"], Z = {
  normal: { label: "Working view", meaning: "The current record; it does not mean it is ready to pay or post." },
  "domain-exception": { label: "Business exception", meaning: "What went wrong in business terms, and the safe next step." },
  missing: { label: "Missing evidence", meaning: "Required evidence unavailable; no consequential request." },
  stale: { label: "Newer version", meaning: "Commands blocked pending a fresh authoritative read." },
  restricted: { label: "Access removed", meaning: "Protected records and unsaved local drafts cleared; no commands." },
  loading: { label: "Loading", meaning: "No conclusions or commands while reading." },
  empty: { label: "No matching work", meaning: "No invented records; adjust selection or go back." },
  error: { label: "Source unavailable", meaning: "The last record seen is not shown as current; retry only the read." }
}, _ = {
  example: "Example",
  claimKeyTitle: "Claim words · what each check can say",
  claimKeyNote: "Words, not colours, carry the meaning. A claim is never drawn as a confirmed fact.",
  drawnToScale: (a) => `Drawn to scale · 1 px = ${a}`,
  /* the decision brief */
  approvingExactly: "You're approving exactly this",
  ifApprove: "If you approve",
  ifDecline: "If you decline",
  decline: "Decline",
  reasonRequired: "reason required",
  declineWhy: "Why decline? The case worker reads this.",
  declineWhyError: "Write a few words on why. The reason is kept with the decision.",
  declineWithReason: "Decline with this reason",
  checkRecorded: "Check it was recorded",
  startAgain: "Start the example again",
  serverControlled: "Financial authority, current versions and duplicate safety remain server-controlled.",
  evidenceChanged: "Evidence changed. The decision brief no longer matches the current evidence version.",
  evidenceChangedNext: "Refresh and review the changed facts; do not submit the old brief.",
  whatChanged: "What changed",
  makerIsChecker: "You prepared this brief, so you can't approve it.",
  makerIsCheckerLine: "The maker is never the checker. A different financial approver decides; you can still read everything here and answer their questions.",
  /* receipts: sent is not done */
  receiptTitle: "Receipt · sent is not the same as done",
  receiptSteps: { sent: "Sent", acknowledged: "Acknowledged", readBack: "Read back" },
  pendingAck: "Pending until an authoritative service acknowledges the request.",
  sameRequest: (a) => `Request ${a} keeps its identity, so sending again can never pay twice.`,
  /* the exceptions inbox */
  listAnswers: { read: "Read", notServed: "Not served yet", failed: "Couldn't read" },
  readCount: (a) => `Read · ${a} in exception`,
  retryRead: "Retry the read",
  needsYou: "Needs you",
  needsYouNote: "Your role holds the command for these",
  checkThrough: "Check if it went through",
  checkThroughNote: "Looks up the original request first. You can send again only if the ERP shows it never happened.",
  notConfirmed: "Not confirmed",
  waitingOnOthers: "Waiting on others",
  nothingToDo: "· nothing for you to do",
  waitingOn: "Waiting on",
  confirmedToday: "Confirmed today",
  orderedBy: "Ordered by due date, then age. There's no urgency score yet.",
  noMadeUpWork: "We don't make up work to fill the space.",
  open: "Open ›",
  openRecord: (a) => `Open ${a}`,
  step: "Step",
  due: "Due"
}, H = {
  check: /* @__PURE__ */ e("path", { d: "M5 12.5l4.5 4.5L19 7.5" }),
  notChecked: /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9", strokeDasharray: "3 3" }),
  warning: /* @__PURE__ */ s(k, { children: [
    /* @__PURE__ */ e("path", { d: "M12 3 2 20h20L12 3z" }),
    /* @__PURE__ */ e("path", { d: "M12 10v4M12 17v.5" })
  ] }),
  minus: /* @__PURE__ */ e("path", { d: "M5 12h14" }),
  close: /* @__PURE__ */ e("path", { d: "M6 6l12 12M18 6 6 18" }),
  locked: /* @__PURE__ */ s(k, { children: [
    /* @__PURE__ */ e("rect", { x: "5", y: "11", width: "14", height: "10", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M8 11V7a4 4 0 0 1 8 0v4M12 15v2" })
  ] })
};
function w({ name: a, size: i = 15, strokeWidth: d = 2.2 }) {
  return /* @__PURE__ */ e("svg", { className: "sd-icon", width: i, height: i, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: d, strokeLinecap: "round", strokeLinejoin: "round", "aria-hidden": "true", focusable: "false", children: H[a] });
}
function r(...a) {
  return a.filter(Boolean).join(" ");
}
function q() {
  return `sd-fin-${z().replace(/:/g, "")}`;
}
const V = {
  reconciliation: "M4 8h13l-3-3M20 16H7l3 3",
  tax: "M6 3h9l3 3v15H6zM9 16l6-6M9.5 10.5h.01M14.5 15.5h.01",
  cash: "M5 7c0-1.7 3.1-3 7-3s7 1.3 7 3-3.1 3-7 3-7-1.3-7-3zM5 7v5c0 1.7 3.1 3 7 3s7-1.3 7-3V7M5 12v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5",
  advance: "M3 7h18v10H3zM12 9.5a2.5 2.5 0 1 0 0 5a2.5 2.5 0 1 0 0-5",
  expense: "M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6",
  refund: "M9 14 4 9l5-5M4 9h11a5 5 0 0 1 0 10h-3",
  goal: "M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8M12 11.5v1",
  invoice: "M6 3h12v18H6zM9 8h6M9 12h6M9 16h3",
  order: "M4 5h2l2 11h10l2-8H7M10 20h.01M17 20h.01",
  receipt: "M3 9l9-5 9 5v10H3zM3 9l9 5 9-5M12 14v5",
  bank: "M3 10h18L12 4zM5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18",
  rule: "M5 4h14v16H5zM8 9h8M8 13h8M8 17h5",
  agent: "M7 8h10v10H7zM12 4v4M9.5 12.5h.01M14.5 12.5h.01M10 15.5h4M4 12h3M17 12h3"
};
function y({ kind: a, size: i = 22 }) {
  return /* @__PURE__ */ e("svg", { className: "sd-icon", width: i, height: i, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.8, strokeLinecap: "round", strokeLinejoin: "round", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: V[a] }) });
}
const j = {
  VERIFIED: "check",
  OBSERVED: "notChecked",
  CONFLICTING: "warning",
  ABSTAINED: "minus",
  UNSUPPORTED: "close",
  REDACTED: "locked"
}, G = {
  VERIFIED: "ok",
  OBSERVED: "open",
  CONFLICTING: "gap",
  ABSTAINED: "open",
  UNSUPPORTED: "gap",
  REDACTED: "muted"
};
function S({ claim: a, children: i, className: d }) {
  return /* @__PURE__ */ s("span", { className: r("sd-fclaim", `sd-fclaim--${G[a]}`, d), children: [
    /* @__PURE__ */ e(w, { name: j[a] }),
    i ?? $[a].mark
  ] });
}
function ee({ title: a = _.claimKeyTitle, note: i = _.claimKeyNote, codes: d = !0, className: n }) {
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", "sd-fclaimkey", n), "aria-label": a, children: [
    /* @__PURE__ */ e("p", { className: "sd-fin__lab sd-fin__lab--ink", children: a }),
    /* @__PURE__ */ e("dl", { className: "sd-fclaimkey__list", children: P.map((l) => /* @__PURE__ */ s("div", { className: "sd-fclaimkey__row", children: [
      /* @__PURE__ */ e("dt", { children: /* @__PURE__ */ e(S, { claim: l }) }),
      /* @__PURE__ */ s("dd", { children: [
        $[l].means,
        d && /* @__PURE__ */ s(k, { children: [
          " ",
          /* @__PURE__ */ e("code", { children: l })
        ] })
      ] })
    ] }, l)) }),
    /* @__PURE__ */ e("p", { className: "sd-fin__note", children: i })
  ] });
}
function se({ title: a, tag: i, aside: d, checks: n, bare: l = !1, className: c }) {
  return /* @__PURE__ */ s("section", { className: r("sd-checks", c), "aria-label": a, children: [
    !l && /* @__PURE__ */ s("div", { className: "sd-fin__head", children: [
      /* @__PURE__ */ e("h3", { className: "sd-fin__h", children: a }),
      i,
      d && /* @__PURE__ */ e("span", { className: "sd-fin__note sd-fin__push", children: d })
    ] }),
    /* @__PURE__ */ e("ul", { className: "sd-checks__list", children: n.map((t) => /* @__PURE__ */ s("li", { className: r("sd-checks__row", (t.claim === "CONFLICTING" || t.claim === "ABSTAINED") && "is-warn"), children: [
      /* @__PURE__ */ e(S, { claim: t.claim }),
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("b", { children: t.what }),
        " · ",
        t.detail
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-checks__src", children: t.src })
    ] }, `${t.claim}-${t.what}`)) })
  ] });
}
function ae({ steps: a, label: i, className: d }) {
  return /* @__PURE__ */ e("ol", { className: r("sd-strip", d), "aria-label": i, children: a.map((n) => /* @__PURE__ */ s("li", { className: r("sd-strip__s", n.now && "is-now"), "aria-current": n.now ? "step" : void 0, children: [
    /* @__PURE__ */ e("span", { className: "sd-strip__l", children: n.label }),
    /* @__PURE__ */ s("span", { children: [
      n.role && /* @__PURE__ */ e("b", { children: n.role }),
      n.role ? " " : "",
      n.line
    ] })
  ] }, n.label)) });
}
function ne({ parts: a, per: i, ticks: d = [], label: n, className: l }) {
  const c = Math.round(a.reduce((m, o) => m + o.value, 0) / i), t = d.length ? 52 : 34;
  let h = 0;
  return /* @__PURE__ */ e(g, { label: `${n}, scrolls sideways`, className: "sd-frame--flat", children: /* @__PURE__ */ s("svg", { className: r("sd-fsplit", l), width: c + 40, height: t, viewBox: `0 0 ${c + 40} ${t}`, role: "img", "aria-label": n, children: [
    /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ s("pattern", { id: "sd-fsplit-hatch", width: "10", height: "10", patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)", children: [
      /* @__PURE__ */ e("rect", { width: "10", height: "10", className: "sd-fsplit__h1" }),
      /* @__PURE__ */ e("rect", { width: "5", height: "10", className: "sd-fsplit__h2" })
    ] }) }),
    /* @__PURE__ */ e("rect", { x: "1", y: "1", width: c + 2, height: "32", rx: "3", className: "sd-fsplit__frame" }),
    a.map((m, o) => {
      const p = Math.round(m.value / i), u = h + 2;
      return h += p, /* @__PURE__ */ s("g", { children: [
        /* @__PURE__ */ e("rect", { x: u, y: "2", width: p, height: "30", className: `sd-fsplit__${m.kind}` }),
        o > 0 && /* @__PURE__ */ e("line", { x1: u, x2: u, y1: "2", y2: "32", className: `sd-fsplit__cut sd-fsplit__cut--${m.kind}` }),
        m.label && /* @__PURE__ */ e("text", { x: u + 8, y: "21", className: "sd-fsplit__txt", children: m.label })
      ] }, o);
    }),
    d.map(([m, o], p) => /* @__PURE__ */ e("text", { x: Math.round(m / i) + 2, y: "48", textAnchor: p === 0 ? "start" : "middle", className: "sd-fsplit__tick", "aria-hidden": "true", children: o }, o))
  ] }) });
}
function ie({ ask: a, limit: i, per: d, label: n, className: l }) {
  const c = Math.round(i / d);
  return /* @__PURE__ */ s("svg", { className: r("sd-limit", l), width: c + 20, height: 22, viewBox: `0 0 ${c + 20} 22`, role: "img", "aria-label": n, children: [
    a !== void 0 && /* @__PURE__ */ e("rect", { x: "0.75", y: "5.75", width: Math.round(a / d) - 1.5, height: "10.5", rx: "2", className: "sd-limit__ask" }),
    /* @__PURE__ */ e("line", { x1: c, x2: c, y1: "0", y2: "22", className: "sd-limit__cap" })
  ] });
}
function de({ head: a = _.evidenceChanged, wasLabel: i, nowLabel: d, rows: n, children: l, className: c }) {
  return /* @__PURE__ */ s("div", { className: r("sd-changed", c), role: "alert", children: [
    /* @__PURE__ */ s("p", { className: "sd-changed__head", children: [
      /* @__PURE__ */ e(w, { name: "warning", size: 20, strokeWidth: 2 }),
      a
    ] }),
    /* @__PURE__ */ s("table", { className: "sd-ft", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: _.whatChanged }),
        /* @__PURE__ */ e("th", { scope: "col", children: i }),
        /* @__PURE__ */ e("th", { scope: "col", children: d })
      ] }) }),
      /* @__PURE__ */ e("tbody", { children: n.map((t) => /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "row", children: t.label }),
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ e("s", { children: t.was }) }),
        /* @__PURE__ */ s("td", { children: [
          /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "→ " }),
          t.now
        ] })
      ] }, t.label)) })
    ] }),
    l && /* @__PURE__ */ e("p", { className: "sd-changed__line", children: l })
  ] });
}
function le({ steps: a, title: i = _.receiptTitle, note: d, children: n, className: l }) {
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", "sd-freceipt", l), "aria-label": i, children: [
    /* @__PURE__ */ e("p", { className: "sd-fin__lab sd-fin__lab--ink", children: i }),
    /* @__PURE__ */ e("ol", { className: "sd-freceipt__list", children: a.map((c) => /* @__PURE__ */ s("li", { className: `sd-freceipt__step is-${c.state}`, children: [
      /* @__PURE__ */ e("span", { className: "sd-freceipt__dot", "aria-hidden": "true" }),
      /* @__PURE__ */ s("span", { className: "sd-freceipt__words", children: [
        /* @__PURE__ */ e("b", { children: c.step }),
        /* @__PURE__ */ e("span", { children: c.line })
      ] })
    ] }, c.step)) }),
    n,
    d && /* @__PURE__ */ e("p", { className: "sd-fin__note", children: d })
  ] });
}
function ce({ label: a, value: i, options: d, onChange: n, className: l }) {
  return /* @__PURE__ */ s("div", { className: r("sd-pressed", l), role: "group", "aria-label": a, children: [
    /* @__PURE__ */ e("span", { className: "sd-pressed__label", "aria-hidden": "true", children: a }),
    d.map((c) => /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary sd-fin-b", "aria-pressed": c.value === i, onClick: () => n(c.value), children: c.label }, c.value))
  ] });
}
function re({
  title: a = _.approvingExactly,
  asOf: i,
  facts: d,
  approveLabel: n,
  approveOff: l,
  onApprove: c,
  askLabel: t,
  askSmall: h,
  askFirst: m = !1,
  onAsk: o,
  declineOff: p = !1,
  onDecline: u,
  declinePlaceholder: D,
  done: N,
  ifApprove: A,
  ifDecline: I,
  boundary: B = _.serverControlled,
  className: L
}) {
  const f = q(), [x, M] = R(!1), [C, W] = R(""), [O, F] = R(!1), E = C.trim().split(/\s+/).filter(Boolean).length >= 3, v = O && !E;
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", "sd-fapprove", L), "aria-labelledby": `${f}-h`, children: [
    /* @__PURE__ */ s("div", { className: "sd-fapprove__top", children: [
      /* @__PURE__ */ e("h3", { className: "sd-fapprove__h", id: `${f}-h`, children: a }),
      /* @__PURE__ */ e("span", { className: "sd-fin__note", children: i })
    ] }),
    /* @__PURE__ */ e("dl", { className: "sd-fapprove__facts", children: d.map((b) => /* @__PURE__ */ s("div", { children: [
      /* @__PURE__ */ e("dt", { children: b.label }),
      /* @__PURE__ */ e("dd", { children: b.value })
    ] }, b.label)) }),
    !N && /* @__PURE__ */ s("div", { className: "sd-fapprove__acts", children: [
      /* @__PURE__ */ e("button", { type: "button", className: r("sd-btn", "sd-fin-b", "sd-fin-b--w", l === void 0 ? "sd-btn--primary" : "sd-btn--secondary"), "aria-disabled": l !== void 0 ? "true" : "false", "aria-describedby": l ? `${f}-off` : void 0, onClick: () => {
        l === void 0 && (c == null || c());
      }, children: n }),
      l && /* @__PURE__ */ e("p", { className: "sd-fin__note sd-fin__note--ink", id: `${f}-off`, children: l }),
      /* @__PURE__ */ s("button", { type: "button", className: r("sd-btn", "sd-fin-b", "sd-fin-b--w", m ? "sd-btn--primary" : "sd-btn--secondary"), onClick: () => {
        M(!1), o == null || o();
      }, children: [
        t,
        " ",
        /* @__PURE__ */ s("small", { children: [
          "· ",
          h
        ] })
      ] }),
      /* @__PURE__ */ s("button", { type: "button", className: "sd-btn sd-btn--secondary sd-fin-b sd-fin-b--w", "aria-disabled": p ? "true" : "false", "aria-expanded": x, onClick: () => {
        p || M(!0);
      }, children: [
        _.decline,
        " ",
        /* @__PURE__ */ s("small", { children: [
          "· ",
          _.reasonRequired
        ] })
      ] }),
      x && /* @__PURE__ */ s("div", { className: "sd-fapprove__why", children: [
        /* @__PURE__ */ e("label", { className: "sd-fin__note sd-fin__note--ink", htmlFor: `${f}-why`, children: _.declineWhy }),
        /* @__PURE__ */ e("textarea", { id: `${f}-why`, className: r("sd-fin-field", v && "is-error"), rows: 2, value: C, placeholder: D, "aria-invalid": v || void 0, "aria-describedby": v ? `${f}-e` : void 0, onChange: (b) => W(b.target.value) }),
        v && /* @__PURE__ */ e("p", { className: "sd-fin__err", id: `${f}-e`, children: _.declineWhyError }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--primary sd-fin-b sd-fin-b--w", onClick: () => {
          if (!E) {
            F(!0);
            return;
          }
          M(!1), u == null || u(C.trim());
        }, children: _.declineWithReason })
      ] })
    ] }),
    N && /* @__PURE__ */ s("div", { className: "sd-fapprove__done", role: "status", children: [
      /* @__PURE__ */ e("b", { children: N.head }),
      /* @__PURE__ */ e("span", { children: N.line }),
      N.actions && /* @__PURE__ */ e("div", { className: "sd-fin__acts", children: N.actions })
    ] }),
    !x && /* @__PURE__ */ s("div", { className: "sd-fapprove__cq", children: [
      /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e("p", { className: "sd-fin__lab sd-fin__lab--ink", children: _.ifApprove }),
        /* @__PURE__ */ e("p", { children: A })
      ] }),
      /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e("p", { className: "sd-fin__lab sd-fin__lab--ink", children: _.ifDecline }),
        /* @__PURE__ */ e("p", { children: I })
      ] })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-fin__note", children: B })
  ] });
}
const T = { read: "", notServed: "is-dash", failed: "is-bad" };
function te({ label: a, line: i, sources: d, onRetry: n, note: l, className: c }) {
  return /* @__PURE__ */ s("section", { className: r("sd-srcs", c), "aria-label": a, children: [
    /* @__PURE__ */ s("div", { className: "sd-fin__head", children: [
      /* @__PURE__ */ e("h3", { className: "sd-fin__h", children: a }),
      /* @__PURE__ */ e("span", { className: "sd-fin__note sd-fin__push", children: i })
    ] }),
    /* @__PURE__ */ e("ul", { className: "sd-srcs__tiles", children: d.map((t) => /* @__PURE__ */ s("li", { className: r("sd-ftile", T[t.answer]), children: [
      /* @__PURE__ */ e(y, { kind: t.glyph }),
      /* @__PURE__ */ e("b", { children: t.kind }),
      /* @__PURE__ */ e("span", { children: t.statuses }),
      /* @__PURE__ */ e("span", { className: "sd-ftile__w", children: t.answer === "read" ? _.readCount(t.count ?? 0) : _.listAnswers[t.answer] }),
      t.answer === "failed" && n && /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary sd-fin-b sd-srcs__retry", onClick: () => n(t.kind), children: _.retryRead })
    ] }, t.kind)) }),
    l && /* @__PURE__ */ e("p", { className: "sd-fin__note", children: l })
  ] });
}
function he({ title: a, lines: i, className: d }) {
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", d), "aria-label": a, children: [
    /* @__PURE__ */ e("p", { className: "sd-fin__lab sd-fin__lab--ink", children: a }),
    /* @__PURE__ */ e("dl", { className: "sd-srcs__key", children: ["read", "notServed", "failed"].map((n) => /* @__PURE__ */ s("div", { children: [
      /* @__PURE__ */ e("dt", { className: r("sd-ftile", "sd-ftile--key", T[n]), children: /* @__PURE__ */ e("b", { children: _.listAnswers[n] }) }),
      /* @__PURE__ */ e("dd", { children: i[n] })
    ] }, n)) })
  ] });
}
function oe({ days: a, title: i, scaleNote: d, keyNeed: n, keyWait: l, className: c }) {
  const t = `${a.map((h) => `${h.label}: ${h.need + h.wait} ${h.need + h.wait === 1 ? "record" : "records"}`).join("; ")}.`;
  return /* @__PURE__ */ s("section", { className: r("sd-due", c), "aria-label": i, children: [
    /* @__PURE__ */ s("div", { className: "sd-due__pic", children: [
      /* @__PURE__ */ s("div", { className: "sd-fin__head", children: [
        /* @__PURE__ */ e("h3", { className: "sd-fin__h", children: i }),
        /* @__PURE__ */ e("span", { className: "sd-fin__note sd-fin__push", children: d })
      ] }),
      /* @__PURE__ */ e(g, { label: `${i}, scrolls sideways`, className: "sd-frame--flat", children: /* @__PURE__ */ e("svg", { className: "sd-fsplit", width: a.length * 100, height: "74", viewBox: `0 0 ${a.length * 100} 74`, role: "img", "aria-label": t, children: a.map((h, m) => /* @__PURE__ */ s("g", { children: [
        Array.from({ length: h.need + h.wait }, (o, p) => /* @__PURE__ */ e("rect", { x: m * 100 + 35, y: 38 - p * 19, width: "30", height: "16", rx: "2", className: p < h.need ? "sd-agents__a" : "sd-agents__s" }, p)),
        /* @__PURE__ */ e("text", { x: m * 100 + 50, y: "70", textAnchor: "middle", className: r("sd-fsplit__tick", h.today && "sd-fin__today"), children: h.label })
      ] }, h.label)) }) })
    ] }),
    /* @__PURE__ */ s("p", { className: "sd-agents__key sd-fin__note", children: [
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("span", { className: "sd-agents__k" }),
        n
      ] }),
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("span", { className: "sd-agents__k sd-agents__k--s" }),
        l
      ] })
    ] })
  ] });
}
function me({ title: a, count: i, note: d, noteEnd: n = !1, children: l, className: c }) {
  return /* @__PURE__ */ s("section", { className: r("sd-igrp", c), "aria-label": `${a} ${i}`, children: [
    /* @__PURE__ */ s("h3", { className: "sd-igrp__h", children: [
      /* @__PURE__ */ e("b", { children: a }),
      /* @__PURE__ */ e("span", { className: "sd-igrp__n", children: i }),
      d && /* @__PURE__ */ e("span", { className: r("sd-fin__note", n && "sd-fin__push"), children: d })
    ] }),
    l
  ] });
}
function _e({ record: a, onOpen: i }) {
  const d = a;
  return /* @__PURE__ */ s("div", { className: "sd-irow", children: [
    /* @__PURE__ */ e("span", { className: "sd-irow__glyph", children: /* @__PURE__ */ e(y, { kind: d.glyph, size: 16 }) }),
    /* @__PURE__ */ s("span", { className: "sd-irow__what", children: [
      /* @__PURE__ */ s("span", { className: "sd-irow__top", children: [
        /* @__PURE__ */ e("b", { children: d.title }),
        /* @__PURE__ */ s("span", { className: "sd-fin-chip", children: [
          d.kind,
          " · ",
          d.status
        ] }),
        d.mark && /* @__PURE__ */ e("span", { className: "sd-fin-chip sd-fin-chip--rust", children: d.mark })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-irow__line", children: d.line })
    ] }),
    /* @__PURE__ */ s("span", { className: "sd-irow__meta", children: [
      /* @__PURE__ */ e("span", { className: "sd-fin__note", children: _.step }),
      d.step
    ] }),
    /* @__PURE__ */ s("span", { className: "sd-irow__meta", children: [
      /* @__PURE__ */ e("span", { className: "sd-fin__note", children: _.due }),
      d.due
    ] }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary sd-fin-b", "aria-label": _.openRecord(d.id), onClick: () => i == null ? void 0 : i(d), children: _.open })
  ] });
}
function pe({ record: a }) {
  return /* @__PURE__ */ s("div", { className: "sd-wrow", children: [
    /* @__PURE__ */ s("span", { children: [
      /* @__PURE__ */ e("b", { children: a.title }),
      " · ",
      a.kind,
      " · ",
      a.status,
      a.mark && /* @__PURE__ */ s(k, { children: [
        " ",
        /* @__PURE__ */ e("span", { className: "sd-fin-chip sd-fin-chip--rust", children: a.mark })
      ] })
    ] }),
    /* @__PURE__ */ s("span", { className: "sd-wrow__on", children: [
      /* @__PURE__ */ s("span", { className: "sd-fin__note", children: [
        _.waitingOn,
        " "
      ] }),
      a.holder
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-wrow__due", children: a.due })
  ] });
}
function ue({ what: a, where: i }) {
  return /* @__PURE__ */ s("div", { className: "sd-okrow", children: [
    /* @__PURE__ */ e("span", { children: a }),
    /* @__PURE__ */ s("b", { children: [
      "✓ ",
      i
    ] })
  ] });
}
function fe({ head: a, children: i, className: d }) {
  return /* @__PURE__ */ s("div", { className: r("sd-nothing", d), children: [
    /* @__PURE__ */ s("svg", { className: "sd-nothing__pic", width: "72", height: "56", viewBox: "0 0 72 56", fill: "none", "aria-hidden": "true", focusable: "false", children: [
      /* @__PURE__ */ e("path", { d: "M6 30h18l4 8h16l4-8h18v20H6z", className: "sd-nothing__tray" }),
      /* @__PURE__ */ e("path", { d: "M6 30 16 10h40l10 20", className: "sd-nothing__line" }),
      /* @__PURE__ */ e("path", { d: "M27 21l6 6 12-12", className: "sd-nothing__tick" })
    ] }),
    /* @__PURE__ */ s("span", { className: "sd-nothing__words", children: [
      /* @__PURE__ */ e("b", { children: a }),
      /* @__PURE__ */ e("span", { children: i })
    ] })
  ] });
}
function Ne({ steps: a, label: i, className: d }) {
  return /* @__PURE__ */ e("ol", { className: r("sd-strip", d), "aria-label": i, children: a.map((n) => /* @__PURE__ */ s("li", { className: r("sd-strip__s", n.state === "now" && "is-now"), "aria-current": n.state === "now" ? "step" : void 0, children: [
    /* @__PURE__ */ e("span", { className: "sd-strip__l", children: n.when }),
    /* @__PURE__ */ e("b", { children: n.what })
  ] }, n.what)) });
}
function be({ label: a, meaning: i, head: d, line: n, tone: l = "calm", action: c, className: t }) {
  return /* @__PURE__ */ s("div", { className: r("sd-sbanner", `sd-sbanner--${l}`, t), role: l === "calm" ? "status" : "alert", children: [
    /* @__PURE__ */ s("div", { className: "sd-sbanner__top", children: [
      /* @__PURE__ */ s("span", { className: "sd-sbanner__words", children: [
        /* @__PURE__ */ s("span", { className: "sd-sbanner__label", children: [
          a,
          " · ",
          i
        ] }),
        /* @__PURE__ */ e("b", { children: d })
      ] }),
      c && /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--primary sd-fin-b", onClick: c.onClick, children: c.label })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-sbanner__line", children: n })
  ] });
}
const K = /^(None|Off|Cleared|Not yet)/;
function ge({ rows: a, title: i, note: d, className: n }) {
  return /* @__PURE__ */ s("section", { className: r("sd-allows", n), "aria-label": i, children: [
    /* @__PURE__ */ s("div", { className: "sd-fin__head", children: [
      /* @__PURE__ */ e("h3", { className: "sd-fin__h", children: i }),
      d && /* @__PURE__ */ e("span", { className: "sd-fin__note sd-fin__push", children: d })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-allows__scroll", children: /* @__PURE__ */ s("table", { className: "sd-ft", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: "State" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Record" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Finding" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Commands" }),
        /* @__PURE__ */ e("th", { scope: "col", className: "sd-allows__means", children: "Means" })
      ] }) }),
      /* @__PURE__ */ e("tbody", { children: a.map((l) => /* @__PURE__ */ s("tr", { className: r(l.current && "is-hl"), "aria-current": l.current ? "true" : void 0, children: [
        /* @__PURE__ */ e("th", { scope: "row", children: l.label }),
        [l.record, l.finding, l.commands].map((c, t) => /* @__PURE__ */ e("td", { className: r(K.test(c) && "is-mute"), children: c }, t)),
        /* @__PURE__ */ e("td", { className: "sd-allows__means is-mute", children: l.means })
      ] }, l.label)) })
    ] }) })
  ] });
}
function we({ versions: a, title: i, note: d, className: n }) {
  return /* @__PURE__ */ s("section", { className: r("sd-vers", n), "aria-label": i, children: [
    /* @__PURE__ */ s("div", { className: "sd-fin__head", children: [
      /* @__PURE__ */ e("h3", { className: "sd-fin__h", children: i }),
      d && /* @__PURE__ */ e("span", { className: "sd-fin__note sd-fin__push", children: d })
    ] }),
    /* @__PURE__ */ e(g, { label: `${i}, scrolls sideways`, className: "sd-frame--flat", children: /* @__PURE__ */ s("svg", { className: "sd-fsplit", width: a.length * 150, height: "74", viewBox: `0 0 ${a.length * 150} 74`, role: "img", "aria-label": a.map((l) => `${l.n}: ${l.what}${l.state === "current" ? " (the version you read)" : l.state === "new" ? " (newer, not read)" : ""}`).join("; "), children: [
      /* @__PURE__ */ e("line", { x1: "75", x2: a.length * 150 - 75, y1: "9", y2: "9", className: "sd-fin__track" }),
      a.map((l, c) => {
        const [t, h] = l.what.split(" · ");
        return /* @__PURE__ */ s("g", { children: [
          /* @__PURE__ */ e("circle", { cx: c * 150 + 75, cy: "9", r: "7", className: l.state === "current" ? "sd-fin__cur" : l.state === "new" ? "sd-fcause__part" : "sd-agents__a" }),
          /* @__PURE__ */ e("text", { x: c * 150 + 75, y: "34", textAnchor: "middle", className: "sd-fcause__txt", children: l.n }),
          /* @__PURE__ */ e("text", { x: c * 150 + 75, y: "52", textAnchor: "middle", className: "sd-fsplit__tick", children: t }),
          h && /* @__PURE__ */ e("text", { x: c * 150 + 75, y: "68", textAnchor: "middle", className: "sd-fsplit__tick", children: h })
        ] }, l.n);
      })
    ] }) })
  ] });
}
function ve({ title: a, tag: i, finding: d, nextCheck: n, actions: l = [], boundary: c, className: t }) {
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", "sd-asst", t), "aria-label": a, children: [
    /* @__PURE__ */ s("div", { className: "sd-asst__top", children: [
      /* @__PURE__ */ e("span", { className: "sd-asst__disc", children: /* @__PURE__ */ e(y, { kind: "agent", size: 16 }) }),
      /* @__PURE__ */ e("b", { children: a }),
      i && /* @__PURE__ */ e("span", { className: "sd-fin__push", children: i })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-asst__finding", children: d }),
    n && /* @__PURE__ */ s("p", { className: "sd-fin__words", children: [
      /* @__PURE__ */ e("b", { className: "sd-asst__nc", children: "Next check:" }),
      " ",
      n
    ] }),
    l.length > 0 && /* @__PURE__ */ e("div", { className: "sd-fin__acts", children: l.map((h) => /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary sd-fin-b", onClick: h.onClick, children: h.label }, h.label)) }),
    /* @__PURE__ */ e("p", { className: "sd-fin__note", children: c })
  ] });
}
function ke({ title: a, commands: i, empty: d, note: n, className: l }) {
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", "sd-cmds", l), "aria-label": a, children: [
    /* @__PURE__ */ e("b", { className: "sd-cmds__h", children: a }),
    i.map((c) => /* @__PURE__ */ s("div", { className: "sd-cmds__c", children: [
      /* @__PURE__ */ e("button", { type: "button", className: r("sd-btn", "sd-fin-b", "sd-fin-b--w", c.primary && !c.off ? "sd-btn--primary" : "sd-btn--secondary"), "aria-disabled": c.off ? "true" : "false", onClick: () => {
        var t;
        c.off || (t = c.onRun) == null || t.call(c);
      }, children: c.label }),
      c.off && /* @__PURE__ */ e("span", { className: "sd-cmds__why", children: c.off })
    ] }, c.label)),
    i.length === 0 && d && /* @__PURE__ */ e("p", { className: "sd-fin__words", children: d }),
    n && /* @__PURE__ */ e("p", { className: "sd-fin__note", children: n })
  ] });
}
function ye({ kind: a, head: i, children: d, className: n }) {
  return /* @__PURE__ */ s("div", { className: r("sd-fgap", `sd-fgap--${a}`, n), children: [
    a === "hidden" ? /* @__PURE__ */ e("svg", { className: "sd-icon", width: "18", height: "18", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3" }) }) : /* @__PURE__ */ s("svg", { className: "sd-nothing__pic", width: "72", height: "56", viewBox: "0 0 72 56", fill: "none", "aria-hidden": "true", focusable: "false", children: [
      /* @__PURE__ */ e("path", { d: "M6 30h18l4 8h16l4-8h18v20H6z", className: "sd-nothing__tray" }),
      /* @__PURE__ */ e("path", { d: "M6 30 16 10h40l10 20", className: "sd-nothing__line" }),
      /* @__PURE__ */ e("path", { d: "M30 20l12 12M42 20 30 32", className: "sd-nothing__tick" })
    ] }),
    /* @__PURE__ */ s("span", { className: "sd-fgap__words", children: [
      i && /* @__PURE__ */ e("b", { children: i }),
      /* @__PURE__ */ e("span", { children: d })
    ] })
  ] });
}
function xe({ label: a, className: i }) {
  return /* @__PURE__ */ s("div", { className: r("sd-skel", i), "aria-busy": "true", children: [
    /* @__PURE__ */ e("span", { className: "sd-vh", role: "status", children: a }),
    [[62, 88], [48, 94], [70, 80], [55, 90]].map(([d, n], l) => /* @__PURE__ */ e("div", { className: "sd-skel__card", "aria-hidden": "true", children: /* @__PURE__ */ s("svg", { className: "sd-skel__lines", width: "100%", height: "35", focusable: "false", children: [
      /* @__PURE__ */ e("rect", { className: "sd-skel__bit", x: "0", y: "0", width: `${d}%`, height: "13", rx: "4" }),
      /* @__PURE__ */ e("rect", { className: "sd-skel__bit", x: "0", y: "19", width: `${n}%`, height: "16", rx: "4" })
    ] }) }, l))
  ] });
}
function Me({ stages: a, label: i, className: d }) {
  return /* @__PURE__ */ e("ol", { className: r("sd-cflow", d), "aria-label": i, children: a.map((n, l) => /* @__PURE__ */ s("li", { className: r("sd-ftile", n.tone === "bad" && "is-bad", n.tone === "good" && "is-good"), children: [
    /* @__PURE__ */ e("span", { className: "sd-fsec__k", children: l + 1 }),
    /* @__PURE__ */ e("b", { children: n.name }),
    /* @__PURE__ */ e("span", { children: n.what }),
    /* @__PURE__ */ e("span", { className: "sd-ftile__w", children: n.word })
  ] }, n.name)) });
}
function Ce({ docs: a, rows: i, caption: d, className: n }) {
  return /* @__PURE__ */ e("div", { className: r("sd-match", n), role: "region", "aria-label": d, tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-ft sd-match__t", children: [
    /* @__PURE__ */ e("caption", { className: "sd-vh", children: d }),
    /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
      /* @__PURE__ */ e("td", {}),
      a.map((l) => /* @__PURE__ */ s("th", { scope: "col", children: [
        l.kind,
        /* @__PURE__ */ e("span", { children: l.ref })
      ] }, l.ref)),
      /* @__PURE__ */ e("th", { scope: "col", children: "Result" })
    ] }) }),
    /* @__PURE__ */ e("tbody", { children: i.map((l) => /* @__PURE__ */ s("tr", { className: r(l.differs && "is-hl"), children: [
      /* @__PURE__ */ e("th", { scope: "row", children: l.row }),
      l.values.map((c, t) => /* @__PURE__ */ e("td", { className: r(l.figures && "is-fig"), children: c }, t)),
      /* @__PURE__ */ e("td", { className: "sd-match__res", children: l.result })
    ] }, l.row)) })
  ] }) });
}
function Re({ figures: a, className: i }) {
  return /* @__PURE__ */ e("dl", { className: r("sd-figrow", i), children: a.map((d) => /* @__PURE__ */ s("div", { children: [
    /* @__PURE__ */ e("dt", { children: d.label }),
    /* @__PURE__ */ e("dd", { className: r(d.hold && "is-hold"), children: d.value })
  ] }, d.label)) });
}
function Ee({ causes: a, per: i, confirmed: d = !1, label: n, className: l }) {
  const c = Math.round(a.reduce((h, m) => h + m.value, 0) / i);
  let t = 0;
  return /* @__PURE__ */ e(g, { label: `${n}, scrolls sideways`, className: "sd-frame--flat", children: /* @__PURE__ */ e("svg", { className: r("sd-cause", d && "is-confirmed", l), width: c + 4, height: 34, viewBox: `0 0 ${c + 4} 34`, role: "img", "aria-label": n, children: a.map((h, m) => {
    const o = Math.round(h.value / i), p = t + 2;
    return t += o, /* @__PURE__ */ s("g", { children: [
      /* @__PURE__ */ e("rect", { x: p, y: "2", width: o, height: "30", className: r("sd-cause__part", m === 0 && "is-first") }),
      /* @__PURE__ */ e("text", { x: p + 6, y: "21", className: "sd-cause__txt", children: h.label })
    ] }, h.label);
  }) }) });
}
const U = { BLOCKED: "Blocked", READY: "Ready", NOT_IN_SCOPE: "Not in scope" };
function $e({ areas: a, label: i, className: d }) {
  return /* @__PURE__ */ e("ul", { className: r("sd-areas", d), "aria-label": i, children: a.map((n) => /* @__PURE__ */ s("li", { className: r("sd-ftile", n.control === "BLOCKED" ? "is-bad" : n.control === "READY" ? "is-good" : "is-dash"), children: [
    /* @__PURE__ */ e("b", { children: n.area }),
    /* @__PURE__ */ e("span", { children: n.line }),
    /* @__PURE__ */ e("span", { className: "sd-ftile__w", children: U[n.control] })
  ] }, n.area)) });
}
function Se({ steps: a, label: i, className: d }) {
  return /* @__PURE__ */ e("ol", { className: r("sd-ladder", d), "aria-label": i, children: a.map((n) => /* @__PURE__ */ s("li", { className: r(n.state && `is-${n.state}`), "aria-current": n.state === "now" ? "step" : void 0, children: [
    /* @__PURE__ */ e("b", { children: n.step }),
    /* @__PURE__ */ e("span", { children: n.what })
  ] }, n.step)) });
}
function Te({ title: a, period: i, closeStatus: d, checked: n, facts: l, counts: c, digest: t, note: h, className: m }) {
  return /* @__PURE__ */ s("section", { className: r("sd-packet", m), "aria-label": "Close evidence packet", children: [
    /* @__PURE__ */ s("div", { className: "sd-packet__top", children: [
      /* @__PURE__ */ e("span", { className: "sd-packet__title", children: a }),
      /* @__PURE__ */ e("b", { className: "sd-packet__period", children: i }),
      /* @__PURE__ */ e("span", { className: r("sd-packet__status", `is-${d.toLowerCase()}`), children: d })
    ] }),
    /* @__PURE__ */ s("dl", { className: "sd-packet__facts", children: [
      /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e("dt", { children: "Packet checked" }),
        /* @__PURE__ */ e("dd", { children: n })
      ] }),
      l.map((o) => /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e("dt", { children: o.label }),
        /* @__PURE__ */ e("dd", { children: o.value })
      ] }, o.label))
    ] }),
    /* @__PURE__ */ e("ul", { className: "sd-packet__counts", "aria-label": "What the packet holds", children: c.map((o) => /* @__PURE__ */ s("li", { children: [
      /* @__PURE__ */ e("b", { children: o.n }),
      o.what
    ] }, o.what)) }),
    /* @__PURE__ */ s("div", { className: "sd-packet__foot", children: [
      /* @__PURE__ */ s("code", { children: [
        "Evidence digest ",
        t
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-fin__note", children: h })
    ] })
  ] });
}
function Y({ rows: a, label: i, compact: d = !1, className: n }) {
  return /* @__PURE__ */ e("dl", { className: r("sd-fnsheet", d && "sd-fnsheet--compact", n), "aria-label": i, children: a.map((l) => /* @__PURE__ */ s("div", { children: [
    /* @__PURE__ */ e("dt", { children: l.k }),
    /* @__PURE__ */ e("dd", { children: l.v })
  ] }, l.k)) });
}
function De({ items: a, note: i, className: d }) {
  return /* @__PURE__ */ s("div", { className: r("sd-never", d), children: [
    /* @__PURE__ */ e("ul", { className: "sd-never__list", children: a.map((n) => /* @__PURE__ */ s("li", { children: [
      /* @__PURE__ */ s("span", { className: "sd-never__what", children: [
        /* @__PURE__ */ e(w, { name: "close", size: 14, strokeWidth: 2.4 }),
        /* @__PURE__ */ e("b", { children: n.what })
      ] }),
      /* @__PURE__ */ s("span", { className: "sd-never__instead", children: [
        "Instead: ",
        n.instead
      ] })
    ] }, n.what)) }),
    i && /* @__PURE__ */ e("p", { className: "sd-fin__note", children: i })
  ] });
}
function Ae({ topic: a, a: i, b: d, className: n }) {
  return /* @__PURE__ */ s("div", { className: r("sd-disagree", n), children: [
    /* @__PURE__ */ e("b", { children: a }),
    /* @__PURE__ */ s("span", { children: [
      /* @__PURE__ */ e("span", { className: "sd-fin__note", children: i.label }),
      i.text
    ] }),
    /* @__PURE__ */ s("span", { children: [
      /* @__PURE__ */ e("span", { className: "sd-fin__note", children: d.label }),
      d.text
    ] })
  ] });
}
function Ie({ runs: a, caption: i, className: d }) {
  return /* @__PURE__ */ e(g, { label: `${i}, scrolls sideways`, className: "sd-frame--flat", children: /* @__PURE__ */ s("table", { className: r("sd-ft", d), children: [
    /* @__PURE__ */ e("caption", { className: "sd-vh", children: i }),
    /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
      /* @__PURE__ */ e("th", { scope: "col", children: "Example" }),
      /* @__PURE__ */ e("th", { scope: "col", children: "Input" }),
      /* @__PURE__ */ e("th", { scope: "col", children: "Expected" }),
      /* @__PURE__ */ e("th", { scope: "col", children: "Observed" })
    ] }) }),
    /* @__PURE__ */ e("tbody", { children: a.map((n) => /* @__PURE__ */ s("tr", { className: r(!n.ok && "is-bad"), children: [
      /* @__PURE__ */ e("th", { scope: "row", children: n.name }),
      /* @__PURE__ */ e("td", { className: "is-mute", children: n.input }),
      /* @__PURE__ */ e("td", { children: n.expected }),
      /* @__PURE__ */ e("td", { children: /* @__PURE__ */ s("span", { className: r("sd-fruns__res", !n.ok && "is-no"), children: [
        /* @__PURE__ */ e(w, { name: n.ok ? "check" : "close", size: 14, strokeWidth: 2.4 }),
        n.observed
      ] }) })
    ] }, n.name)) })
  ] }) });
}
function Be({ rows: a, beforeLabel: i, afterLabel: d, caption: n, className: l }) {
  return /* @__PURE__ */ s("table", { className: r("sd-ft", l), children: [
    /* @__PURE__ */ e("caption", { className: "sd-vh", children: n }),
    /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
      /* @__PURE__ */ e("th", { scope: "col", children: "Situation" }),
      /* @__PURE__ */ e("th", { scope: "col", children: i }),
      /* @__PURE__ */ e("th", { scope: "col", children: d })
    ] }) }),
    /* @__PURE__ */ e("tbody", { children: a.map((c) => /* @__PURE__ */ s("tr", { children: [
      /* @__PURE__ */ e("th", { scope: "row", children: c.situation }),
      /* @__PURE__ */ e("td", { children: c.before }),
      /* @__PURE__ */ e("td", { className: r(c.changed && "is-hl"), children: c.after })
    ] }, c.situation)) })
  ] });
}
function Le({ gates: a, label: i, className: d }) {
  return /* @__PURE__ */ e("ul", { className: r("sd-gates", d), "aria-label": i, children: a.map((n) => /* @__PURE__ */ s("li", { className: `is-${n.result}`, children: [
    /* @__PURE__ */ e(w, { name: n.result === "pass" ? "check" : n.result === "open" ? "notChecked" : "close", size: 16, strokeWidth: 2.4 }),
    /* @__PURE__ */ e("b", { children: n.check }),
    /* @__PURE__ */ e("span", { children: n.state })
  ] }, n.check)) });
}
function We({ title: a, status: i, rows: d, actions: n, note: l, className: c }) {
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", "sd-goal", c), "aria-label": a, children: [
    /* @__PURE__ */ s("div", { className: "sd-asst__top", children: [
      /* @__PURE__ */ e("span", { className: "sd-asst__disc", children: /* @__PURE__ */ e(y, { kind: "goal", size: 16 }) }),
      /* @__PURE__ */ e("b", { children: a }),
      /* @__PURE__ */ e("span", { className: "sd-fin-chip sd-fin__push", children: i })
    ] }),
    /* @__PURE__ */ e(Y, { compact: !0, label: a, rows: d }),
    /* @__PURE__ */ e("div", { className: "sd-fin__acts", children: n }),
    /* @__PURE__ */ e("p", { className: "sd-fin__note", children: l })
  ] });
}
function Oe({ agents: a, per: i, title: d, scaleNote: n, keys: l, note: c, className: t }) {
  return /* @__PURE__ */ s("section", { className: r("sd-fin-card", "sd-agents", t), "aria-label": d, children: [
    /* @__PURE__ */ s("div", { className: "sd-fin__head", children: [
      /* @__PURE__ */ e("b", { className: "sd-cmds__h", children: d }),
      /* @__PURE__ */ e("span", { className: "sd-fin__note sd-fin__push", children: n })
    ] }),
    /* @__PURE__ */ e("ul", { className: "sd-agents__list", children: a.map((h) => {
      const m = Math.round(h.accepted / i), o = Math.max(1, Math.round(h.turnedDown / i)), p = Math.max(2, Math.round(h.askedFirst / i));
      return /* @__PURE__ */ s("li", { children: [
        /* @__PURE__ */ s("span", { className: "sd-agents__who", children: [
          /* @__PURE__ */ s("span", { className: "sd-agents__top", children: [
            /* @__PURE__ */ e("b", { children: h.name }),
            /* @__PURE__ */ e("span", { className: r("sd-fin-chip", h.status === "Paused" && "sd-fin-chip--rust"), children: h.status })
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-agents__job", children: h.job })
        ] }),
        /* @__PURE__ */ s("span", { className: "sd-agents__pic", children: [
          /* @__PURE__ */ s("svg", { width: m + o + p, height: 12, viewBox: `0 0 ${m + o + p} 12`, role: "img", "aria-label": `${h.name}: ${h.cases} cases, ${h.accepted} accepted, ${h.turnedDown} turned down, ${h.askedFirst} stopped to ask.`, children: [
            /* @__PURE__ */ e("rect", { x: "0", y: "0", width: m, height: "12", className: "sd-agents__a" }),
            /* @__PURE__ */ e("rect", { x: m, y: "0", width: o, height: "12", className: "sd-agents__d" }),
            /* @__PURE__ */ e("rect", { x: m + o + 0.65, y: "0.65", width: p - 1.3, height: "10.7", className: "sd-agents__s" })
          ] }),
          /* @__PURE__ */ s("span", { className: "sd-fin__note", children: [
            h.accepted,
            " of ",
            h.cases,
            " accepted"
          ] })
        ] })
      ] }, h.name);
    }) }),
    /* @__PURE__ */ s("p", { className: "sd-agents__key sd-fin__note", children: [
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("span", { className: "sd-agents__k sd-agents__k--a" }),
        l[0]
      ] }),
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("span", { className: "sd-agents__k sd-agents__k--d" }),
        l[1]
      ] }),
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("span", { className: "sd-agents__k sd-agents__k--s" }),
        l[2]
      ] })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-fin__note", children: c })
  ] });
}
function Fe({ head: a, by: i, story: d, value: n, options: l, onChange: c, line: t, limits: h, className: m }) {
  return /* @__PURE__ */ s("section", { className: r("sd-steer", m), "aria-label": a, children: [
    /* @__PURE__ */ s("p", { className: "sd-steer__top", children: [
      /* @__PURE__ */ e("b", { children: a }),
      /* @__PURE__ */ e("span", { children: i })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-steer__story", children: d }),
    /* @__PURE__ */ e("div", { className: "sd-steer__acts", role: "group", "aria-label": "What to do with the invoice checker", children: l.map((o) => /* @__PURE__ */ e("button", { type: "button", className: "sd-steer__b", "aria-pressed": o.value === n, onClick: () => c(o.value), children: o.label }, o.value)) }),
    /* @__PURE__ */ e("p", { className: "sd-steer__line", children: t }),
    /* @__PURE__ */ s("p", { className: "sd-steer__limits", children: [
      /* @__PURE__ */ e("b", { children: "What no agent can do:" }),
      " ",
      h
    ] })
  ] });
}
export {
  U as A,
  Se as B,
  P as C,
  oe as D,
  Te as E,
  _ as F,
  Ae as G,
  te as H,
  me as I,
  ne as J,
  y as K,
  ie as L,
  Ce as M,
  De as N,
  ge as O,
  ce as P,
  be as Q,
  Z as R,
  re as S,
  Ne as T,
  we as V,
  pe as W,
  We as a,
  Oe as b,
  Fe as c,
  $e as d,
  ve as e,
  $ as f,
  Ee as g,
  de as h,
  se as i,
  ee as j,
  S as k,
  Me as l,
  ke as m,
  ue as n,
  Ie as o,
  Re as p,
  _e as q,
  he as r,
  fe as s,
  le as t,
  ye as u,
  xe as v,
  Be as w,
  Le as x,
  ae as y,
  Y as z
};
//# sourceMappingURL=Studio-BANxf3_m.js.map
