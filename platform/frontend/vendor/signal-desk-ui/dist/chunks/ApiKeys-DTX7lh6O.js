import { jsxs as s, jsx as e, Fragment as ne } from "react/jsx-runtime";
import { useRef as Me, useEffect as He, useState as R, useMemo as Ge } from "react";
import { B as $ } from "./Button-CeTM4X5b.js";
import { I as be } from "./IconButton-D1ZMSfvC.js";
import { S as Ye, a as ke } from "./Forms-CZrRuAZ7.js";
import { D as ce } from "./Overlays2-KrhuzRLJ.js";
import { S as ge } from "./Status-CWRjdk7G.js";
import { D as Ie } from "./Overlays-MfcMXh5n.js";
import { S as Ke, T as Ve } from "./parts-DyFCF6pI.js";
import { I as Y } from "./icons-CT_oB0DN.js";
import { s as ze, d as pe, A as We } from "./words-TLrjDgDv.js";
import { c as C, u as te, k as Oe } from "./utils-DHSPp2Zo.js";
import { createPortal as Xe } from "react-dom";
const Pe = 30, Se = [
  { value: "1h", label: "1 hour", hours: 1 },
  { value: "24h", label: "24 hours", hours: 24 },
  { value: "7d", label: "7 days", hours: 168 }
], m = {
  /** The fixed dots in a masked key: never as many as the hidden characters. */
  keyDots: "••••",
  redacted: "[REDACTED]",
  maskedKey: (n) => `Key ending in ${n.split("").join(" ")}`,
  storedTick: "I've put it somewhere safe, such as the team's password store",
  shownOnce: "Copy it now, it won't be shown again",
  hideKey: "Done, hide the key",
  notStoredYet: "Tick the box first: once this closes, the full key cannot be shown again.",
  copyKey: "Copy key",
  copied: "Copied",
  agreed: (n) => `Agreed ${n}`,
  ownerOnly: "Owner only",
  viewingAs: (n) => `Viewing as ${n}`,
  logged: "Logged.",
  pickReason: "Pick a reason",
  reasonFirst: "Pick a reason first. It goes to the audit log.",
  /** Bulk changes that remove access: the reason is picked from this list. */
  removeAccessReasons: ["Left the team", "Moved to another project", "Access no longer needed", "Other, noted in the log"],
  raiseReasons: ["Quarterly review week", "One-off source check", "Other, noted in the log"],
  overrideReasons: ["Source added outside the tool", "Agreed in review meeting", "Other, noted in the log"],
  /* Tool permissions */
  allowOnce: "Allow once",
  alwaysForTask: "Always for this task",
  neverInTask: "Never in this task",
  sendToOwner: "Send to the Owner to approve",
  touches: "Touches",
  reaches: "Reaches",
  sheetNote: 'On phones the reach rings become the "Reaches" line. Closing the sheet leaves the request waiting; nothing runs.',
  asksOwnerApproves: "Always asks · Owner approves",
  viewAs: (n) => `View as ${n}`,
  switchTo: (n, l) => `Viewing as ${n}. Switch to ${l}`,
  alwaysAsks: "This tool always asks; it can’t be set to always.",
  alwaysOwnerOnly: "Only the Owner can grant always for a write.",
  alwaysEnds: (n) => `Ends when “${n}” ends, or after ${Pe} days at most.`,
  revoke: "Revoke",
  undoRevoke: "Undo revoke",
  cantChange: "Can't be changed",
  /* Usage */
  usedWords: (n, l) => n >= l ? "All used" : n === 0 ? "None used yet" : `${ze(n, l).replace(/^./, (r) => r.toUpperCase())} used`,
  noticeAt: "Notice at 4 in 5",
  limitReached: (n) => `The limit is reached. New runs wait until ${n}. Runs already going finish their current step, then pause. Nothing is lost, and reading published pages still works.`,
  raiseOwnerOnly: "Only the Owner can raise the limit, with a reason. It is logged.",
  /* Runs */
  runStates: { running: "Running", waiting: "Waiting", held: "Held", paused: "Paused", done: "Done", stopped: "Stopped" },
  needsYou: "Needs you",
  waitingOnOthers: "Waiting on others",
  nothingWaiting: "Nothing is waiting on you.",
  keepRunning: "Keep it running",
  stopRun: "Stop the run",
  pauseAfterStep: "Pause after this step",
  closeTrace: "Close the trace",
  /* Prompts */
  checksPassed: (n, l) => `Passes ${n} of ${l} checks`,
  notForPublishing: "Usable for drafts. It can’t be used for publishing until it passes every check.",
  archiveIt: { keep: "Keep it", confirm: "Archive it" },
  /* Sources and model */
  draftsNever: "Drafts never appear: the assistant reads published pages only",
  onlyThese: "Only these sources",
  tryIt: "Try it",
  tryItCost: "The example answer runs again only when you press Try it; each run uses work units.",
  goBackToSaved: "Go back to saved",
  saveSettings: "Save settings",
  modelExample: "Model names are generic examples, not products.",
  /* Guardrails */
  releasedByOwner: "Released by the Owner",
  keepHold: "Keep the hold",
  overrideAndLog: "Override and log it",
  /* People */
  soleOwner: (n) => `${n} is the only Owner`,
  soleOwnerBody: (n) => `You can't ${n} yet. With no Owner, nobody could change roles or approve a publish. Hand the Owner role to another active person first.`,
  /* Connectors */
  connectorStates: { on: "Connected", attention: "Needs attention", off: "Off" },
  secondRole: "This connector writes, so a second role must approve turning it on.",
  phoneHead: "Connectors",
  phoneSub: { attention: "Access ran out · fix", off: "Off · connect" },
  phoneNote: "The whole row opens the details as a full screen; the map becomes a list under each source.",
  checkDueReaders: (n) => `Readers see "Check due" after ${n} days of "Needs attention".`,
  /* Webhooks and keys */
  signedNote: "Every delivery is signed so the other side can check it came from us.",
  graceLegend: "Keep the old one working for",
  /* Retention */
  nothingRemovedUntilSave: "Nothing is removed until you save.",
  /* Voice / actor consent ledger */
  consent: {
    caption: "Consent grant audit ledger",
    columns: { actor: "Role", scope: "Scope", status: "Status", granted: "Granted", expires: "Expires", signature: "Signature", action: "Action" },
    states: { active: "Active", revoked: "Revoked", expired: "Expired" },
    revokeAction: "Revoke grant",
    revokeFor: (n, l) => `Revoke grant for ${n} (${l})`,
    dialogTitle: "Revoke this consent grant?",
    dialogBody: (n, l) => `Revoking blocks further ${l} access for ${n} immediately. The revocation stays in the audit log.`,
    keepGrant: "Keep grant",
    revokeNow: "Revoke now",
    revokedNotice: (n, l) => `Grant revoked for ${n} (${l}). Logged.`,
    grantButton: "Record grant",
    empty: "No consent grants on record.",
    noExpiry: "No end date"
  }
};
function ys(n, l) {
  return `${n}${m.keyDots}${l.slice(-4)}`;
}
function Ns(n) {
  return n.replace(/\b(sk|whsec|pk|tok)_[A-Za-z0-9_]{6,}/g, m.redacted).replace(/\b(token|key|password|secret|signature)(\s*[=:]\s*)(?!\[REDACTED\])[^\s,;]+/gi, `$1$2${m.redacted}`);
}
function fe({ prefix: n, last4: l, className: r }) {
  return /* @__PURE__ */ s("code", { className: C("sd-mkey", r), children: [
    /* @__PURE__ */ e("span", { "aria-hidden": "true", children: `${n}${m.keyDots}${l.slice(-4)}` }),
    /* @__PURE__ */ e("span", { className: "sd-vh", children: m.maskedKey(l.slice(-4)) })
  ] });
}
function Fe({ agreed: n, className: l }) {
  return n ? /* @__PURE__ */ e("span", { className: C("sd-agreed", l), children: m.agreed(n) }) : /* @__PURE__ */ e(ge, { kind: "proposal", className: l });
}
function Re({ label: n, reasons: l, value: r, onChange: k, error: f, errorLabel: T = m.reasonFirst, id: M }) {
  const v = te(M, "reason");
  return /* @__PURE__ */ s("div", { className: C("sd-reason", f && "is-error"), children: [
    /* @__PURE__ */ e("label", { htmlFor: v, className: "sd-reason__label", children: f ? T : n }),
    /* @__PURE__ */ s("select", { id: v, className: "sd-reason__select", value: r, onChange: (p) => k(p.target.value), "aria-invalid": f || void 0, children: [
      /* @__PURE__ */ e("option", { value: "", children: m.pickReason }),
      l.map((p) => /* @__PURE__ */ e("option", { value: p, children: p }, p))
    ] })
  ] });
}
const De = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
function Te({ open: n, title: l, children: r, onClose: k, onSubmit: f, contained: T, className: M }) {
  const v = Me(null), p = te(void 0, "modal");
  if (He(() => {
    var t, b;
    if (!n) return;
    const D = document.activeElement, A = ((t = v.current) == null ? void 0 : t.querySelector("[data-autofocus]")) ?? ((b = v.current) == null ? void 0 : b.querySelector(De));
    return A == null || A.focus(), () => {
      D && typeof D.focus == "function" && document.contains(D) && D.focus();
    };
  }, [n]), !n) return null;
  const x = (D) => {
    if (D.key === "Escape") {
      D.stopPropagation(), k == null || k();
      return;
    }
    if (D.key !== "Tab" || !v.current) return;
    const A = Array.from(v.current.querySelectorAll(De));
    if (!A.length) return;
    const t = A[0], b = A[A.length - 1];
    D.shiftKey && document.activeElement === t ? (D.preventDefault(), b.focus()) : !D.shiftKey && document.activeElement === b && (D.preventDefault(), t.focus());
  }, y = /* @__PURE__ */ s(ne, { children: [
    /* @__PURE__ */ e("h2", { className: "sd-dialog__title", id: `${p}-t`, children: l }),
    r
  ] }), I = { ref: v, className: C("sd-dialog sd-amodal", M), role: "dialog", "aria-modal": !0, "aria-labelledby": `${p}-t`, onKeyDown: x }, B = /* @__PURE__ */ e("div", { className: C("sd-scrim", T && "sd-scrim--contained"), onMouseDown: (D) => {
    D.target === D.currentTarget && (k == null || k());
  }, children: f ? /* @__PURE__ */ e("form", { ...I, noValidate: !0, onSubmit: (D) => {
    D.preventDefault(), f();
  }, children: y }) : /* @__PURE__ */ e("div", { ...I, children: y }) });
  return T || typeof document > "u" ? B : Xe(B, document.body);
}
function qe({ open: n, title: l = m.shownOnce, body: r, prefix: k, last4: f, onCopy: T, copied: M, stored: v, onStoredChange: p, onDone: x, contained: y }) {
  const I = te(void 0, "stored");
  return /* @__PURE__ */ s(Te, { open: n, title: l, contained: y, children: [
    /* @__PURE__ */ e("div", { className: "sd-dialog__text", children: r }),
    /* @__PURE__ */ s("div", { className: "sd-once__key", children: [
      /* @__PURE__ */ e(fe, { prefix: k, last4: f }),
      /* @__PURE__ */ e($, { variant: "secondary", size: "sm", icon: /* @__PURE__ */ e(Y, { name: "copy" }), onClick: T, "data-autofocus": "", children: M ? m.copied : m.copyKey })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "This kit never shows a real key. In the product, the full key sits in this box, once." }),
    /* @__PURE__ */ s("div", { className: "sd-check", children: [
      /* @__PURE__ */ e("input", { id: I, type: "checkbox", className: "sd-check__box", checked: v, onChange: (B) => p(B.target.checked) }),
      /* @__PURE__ */ e("label", { htmlFor: I, className: "sd-check__label", children: m.storedTick })
    ] }),
    !v && /* @__PURE__ */ e("p", { className: "sd-admin__note", id: `${I}-why`, children: m.notStoredYet }),
    /* @__PURE__ */ e("div", { className: "sd-dialog__actions", children: /* @__PURE__ */ e($, { variant: "primary", disabled: !v, "aria-describedby": v ? void 0 : `${I}-why`, onClick: x, children: m.hideKey }) })
  ] });
}
function we({ lines: n }) {
  return /* @__PURE__ */ e("ul", { className: "sd-admin__lines", children: n.map((l, r) => /* @__PURE__ */ e("li", { children: l }, r)) });
}
function Ue({ value: n, onChange: l, name: r }) {
  const k = te(void 0, "grace");
  return /* @__PURE__ */ s("fieldset", { className: "sd-grace", children: [
    /* @__PURE__ */ e("legend", { className: "sd-admin__lab", children: m.graceLegend }),
    Se.map((f) => /* @__PURE__ */ s("div", { className: "sd-check", children: [
      /* @__PURE__ */ e("input", { type: "radio", className: "sd-check__box sd-radio", id: `${k}-${f.value}`, name: r, checked: n === f.value, onChange: () => l(f.value) }),
      /* @__PURE__ */ e("label", { className: "sd-check__label", htmlFor: `${k}-${f.value}`, children: f.label })
    ] }, f.value))
  ] });
}
const me = "Owner", oe = (n, l, r) => `${n} ${n === 1 ? l : r}`, ye = ["This task", "Workspace", "Readers", "Outside the workspace"];
function bs({ tool: n, task: l, role: r, answer: k, onAnswer: f, onAskAgain: T, className: M }) {
  const [v, p] = R(!1), x = r === me, y = !!n.ownerApproves && !x, I = !n.alwaysAsks && (!n.write || x), B = !n.alwaysAsks && n.write && !x, D = n.alwaysAsks ? y ? "Publishing is Owner only by default." : m.alwaysAsks : B ? m.alwaysOwnerOnly : m.alwaysEnds(l), A = ye.slice(0, n.reach + 1).join(", "), t = n.reach === 3 ? "nothing beyond this" : ye.slice(n.reach + 1).join(", "), b = n.label.toLowerCase(), j = {
    once: ["Allowed once.", `The assistant will ${n.verb} now. Next time it needs this tool, it asks again.`, `${r} allowed ${b} once`],
    always: ["Allowed for this task.", `The assistant won’t ask about ${b} again until “${l}” ends, or for ${Pe} days at most. Revoke it in the standing list.`, `${r} allowed ${b} for this task`],
    never: ["Won’t use this tool in this task.", "The assistant carries on without it and says in its answer what it couldn’t do.", `${r} chose never for ${b}`],
    owner: ["Sent to the Owner.", "The Owner gets one phone alert, then a daily reminder until they decide. Nothing is published meanwhile.", `${r} sent a ${b} request to the Owner`]
  }, G = (P) => P < n.reach ? "is-in" : P === n.reach ? "is-edge" : "is-out", W = (P) => P < 0 ? null : /* @__PURE__ */ s("div", { className: C("sd-reach__ring", G(P)), children: [
    /* @__PURE__ */ e("span", { children: ye[P] }),
    W(P - 1)
  ] });
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-tool", M), "aria-label": `Tool request: ${n.label}`, children: [
    /* @__PURE__ */ s("p", { className: "sd-admin__lab", children: [
      "Request · ",
      k ? { once: "allowed once", always: "always for this task", never: "never in this task", owner: "waiting for the Owner" }[k] : "asking"
    ] }),
    k ? /* @__PURE__ */ s("div", { className: "sd-tool__res", role: "status", children: [
      /* @__PURE__ */ s("p", { className: "sd-tool__ask", children: [
        /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(Y, { name: "check" }) }),
        j[k][0]
      ] }),
      /* @__PURE__ */ e("p", { children: j[k][1] }),
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        "Logged in the audit log as “",
        j[k][2],
        "” (example entry)."
      ] }),
      T && /* @__PURE__ */ e("div", { children: /* @__PURE__ */ e($, { variant: "secondary", onClick: T, children: "Show the request again" }) })
    ] }) : /* @__PURE__ */ s(ne, { children: [
      /* @__PURE__ */ s("p", { className: "sd-tool__ask", children: [
        /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(Y, { name: "settings" }) }),
        n.ask
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-tool__body", children: [
        /* @__PURE__ */ s("dl", { className: "sd-tool__facts", children: [
          /* @__PURE__ */ e("dt", { children: "What happens" }),
          /* @__PURE__ */ e("dd", { children: n.what }),
          /* @__PURE__ */ e("dt", { children: "Data touched" }),
          /* @__PURE__ */ e("dd", { children: n.data }),
          /* @__PURE__ */ e("dt", { children: "Task" }),
          /* @__PURE__ */ e("dd", { children: l }),
          /* @__PURE__ */ e("dt", { children: "Rule" }),
          /* @__PURE__ */ e("dd", { className: "sd-admin__note", children: D })
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-reach", children: [
          /* @__PURE__ */ s("div", { className: "sd-reach__head", children: [
            /* @__PURE__ */ e("span", { className: "sd-admin__lab", children: "Reach" }),
            /* @__PURE__ */ e($, { variant: "quiet", size: "sm", "aria-pressed": v, onClick: () => p(!v), children: v ? "Picture" : We.text })
          ] }),
          !v && /* @__PURE__ */ e("div", { className: "sd-reach__pic", role: "img", "aria-label": `Reach rings: reaches ${A}; does not reach ${t}`, children: W(3) }),
          /* @__PURE__ */ s("p", { className: C("sd-reach__words", !v && "is-phone"), children: [
            /* @__PURE__ */ e("b", { children: "Reaches:" }),
            " ",
            A,
            /* @__PURE__ */ e("br", {}),
            /* @__PURE__ */ e("b", { children: "Does not reach:" }),
            " ",
            t
          ] })
        ] })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-tool__acts", children: [
        y ? /* @__PURE__ */ e($, { onClick: () => f("owner"), children: m.sendToOwner }) : /* @__PURE__ */ e($, { onClick: () => f("once"), children: m.allowOnce }),
        I && /* @__PURE__ */ e($, { variant: "secondary", onClick: () => f("always"), children: m.alwaysForTask }),
        B && /* @__PURE__ */ s("span", { className: "sd-admin__locked", "aria-disabled": "true", children: [
          /* @__PURE__ */ e(Y, { name: "locked", size: 16 }),
          m.alwaysForTask,
          " · ",
          m.ownerOnly
        ] }),
        /* @__PURE__ */ e($, { variant: "secondary", onClick: () => f("never"), children: m.neverInTask })
      ] })
    ] })
  ] });
}
function ks({ tool: n, role: l, onAnswer: r, behind: k, note: f = m.sheetNote, className: T }) {
  const M = l === me, v = !!n.ownerApproves && !M, p = !n.alwaysAsks && (!n.write || M), x = !n.alwaysAsks && n.write && !M;
  return /* @__PURE__ */ s("div", { className: C("sd-tsheet", T), children: [
    k,
    /* @__PURE__ */ s("div", { className: "sd-tsheet__sheet", role: "group", "aria-label": `Tool request: ${n.label}`, children: [
      /* @__PURE__ */ e("span", { className: "sd-tsheet__grip", "aria-hidden": "true" }),
      /* @__PURE__ */ e("p", { className: "sd-tsheet__ask", children: n.ask }),
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        /* @__PURE__ */ s("b", { children: [
          m.touches,
          ":"
        ] }),
        " ",
        n.data
      ] }),
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        /* @__PURE__ */ s("b", { children: [
          m.reaches,
          ":"
        ] }),
        " ",
        ye.slice(0, n.reach + 1).join(", ")
      ] }),
      v ? /* @__PURE__ */ e($, { block: !0, onClick: () => r("owner"), children: m.sendToOwner }) : /* @__PURE__ */ e($, { block: !0, onClick: () => r("once"), children: m.allowOnce }),
      p && /* @__PURE__ */ e($, { block: !0, variant: "secondary", onClick: () => r("always"), children: m.alwaysForTask }),
      x && /* @__PURE__ */ s("span", { className: "sd-admin__locked sd-tsheet__locked", "aria-disabled": "true", children: [
        /* @__PURE__ */ e(Y, { name: "locked", size: 16 }),
        m.alwaysForTask,
        " · ",
        m.ownerOnly
      ] }),
      /* @__PURE__ */ e($, { block: !0, variant: "secondary", onClick: () => r("never"), children: m.neverInTask }),
      f && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: f })
    ] })
  ] });
}
function ws({ grants: n, revoked: l, onRevoke: r, onUndo: k, className: f }) {
  const T = n.filter((p) => !p.locked && !l.includes(p.id)).length, M = n.filter((p) => p.locked).length, v = (p) => p.answer === "always" ? `${m.alwaysForTask}${p.endsBy ? ` · ends with the task, by ${p.endsBy} at most` : ""}` : p.answer === "never" ? m.neverInTask : p.ownerApproves ? m.asksOwnerApproves : "Always asks";
  return /* @__PURE__ */ s("div", { className: C("sd-grants", f), children: [
    /* @__PURE__ */ s("p", { className: "sd-admin__head", children: [
      /* @__PURE__ */ e("span", { className: "sd-admin__lab", children: "Standing permissions · by tool and role" }),
      /* @__PURE__ */ s("span", { className: "sd-admin__note", children: [
        T,
        " can be revoked · ",
        M,
        " always ask"
      ] })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-admin__scroll", role: "group", "aria-label": "Standing permissions", tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-atable", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: "Tool" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Role" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Standing answer" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Change" })
      ] }) }),
      /* @__PURE__ */ e("tbody", { children: n.map((p) => {
        const x = l.includes(p.id);
        return /* @__PURE__ */ s("tr", { children: [
          /* @__PURE__ */ e("td", { className: "sd-atable__strong", children: p.tool }),
          /* @__PURE__ */ e("td", { children: p.role }),
          /* @__PURE__ */ s("td", { children: [
            /* @__PURE__ */ e("span", { className: C("sd-gdot", x ? "is-revoked" : `is-${p.answer}`), "aria-hidden": "true" }),
            x ? "Revoked · asks next time" : v(p)
          ] }),
          /* @__PURE__ */ e("td", { children: p.locked ? /* @__PURE__ */ e("span", { className: "sd-admin__note", children: m.cantChange }) : x ? /* @__PURE__ */ e($, { variant: "quiet", size: "sm", "aria-label": `Undo revoke for ${p.tool}, ${p.role}`, onClick: () => k(p.id), children: m.undoRevoke }) : /* @__PURE__ */ e($, { variant: "secondary", size: "sm", "aria-label": `Revoke ${v(p)} for ${p.tool}, ${p.role}`, onClick: () => r(p.id), children: m.revoke }) })
        ] }, p.id);
      }) })
    ] }) })
  ] });
}
function $s({ used: n, limit: l, unit: r = ["work unit", "work units"], period: k, day: f, days: T, resets: M, tasks: v, perSquare: p = 5, raiseBy: x = 100, role: y, onRaise: I, onUndoRaise: B, raised: D, agreed: A, example: t = !0, text: b, policyMark: j = !0, rulerLabels: G = "numbers", noticeAction: W, raiseReasons: P = m.raiseReasons, periodName: q, nextPeriodName: F, words: K, shortUnit: z, drawn: S, className: V }) {
  const U = te(void 0, "usp"), [h, g] = R(null), [c, o] = R(""), [d, w] = R(!1), [O, H] = R(!1), X = b ?? O, se = y === me, a = D ? l + x : l, _ = Math.round(l * 0.8), L = Math.ceil(l * 1.25 / 100) * 100, N = f > 0 ? Math.round(n / f * T) : n, ae = n >= a ? f : Math.ceil(a / (n / f)), ee = (J) => `${Math.min(J, L) / L * 100}%`, de = K ?? m.usedWords(n, a), he = (J) => oe(J, r[0], r[1]), le = n >= a ? `The limit was reached on day ${f}.` : N > a ? `At this pace the limit is reached around day ${ae} of ${T} (about ${N} by day ${T}).` : `At this pace about ${N} by day ${T}, under the limit.`, i = n >= a ? "limit" : n >= _ ? "notice" : "quiet", u = Math.max(0, a - n), E = t ? " (example)" : "", Z = () => {
    if (!c) {
      w(!0);
      return;
    }
    I == null || I(c), g(null), w(!1);
  };
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-usage", S && "sd-usage--drawn", V), "aria-label": "Usage and limits", children: [
    /* @__PURE__ */ s("div", { className: "sd-usage__card", children: [
      /* @__PURE__ */ s("div", { className: "sd-admin__head", children: [
        /* @__PURE__ */ s("span", { className: "sd-admin__lab", children: [
          "This period · ",
          k,
          " · day ",
          f,
          " of ",
          T,
          t && /* @__PURE__ */ s(ne, { children: [
            " ",
            /* @__PURE__ */ e(ge, { kind: "illustrative", children: "example" })
          ] })
        ] }),
        b === void 0 && /* @__PURE__ */ e(Ke, { label: "Show", value: X ? "text" : "pic", options: [{ value: "pic", label: "Picture" }, { value: "text", label: We.text }], onChange: (J) => H(J === "text") })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-usage__wsub", children: [
        /* @__PURE__ */ e("p", { className: "sd-usage__words", children: de }),
        /* @__PURE__ */ s("p", { className: "sd-usage__sub", children: [
          n,
          " of ",
          he(a),
          D ? ` (raised from ${l})` : "",
          j && /* @__PURE__ */ s(ne, { children: [
            " · limit ",
            /* @__PURE__ */ e(Fe, { agreed: A })
          ] })
        ] })
      ] }),
      X ? /* @__PURE__ */ s("p", { className: "sd-usage__twin", children: [
        n,
        " of ",
        a,
        " ",
        r[1],
        " used, day ",
        f,
        " of ",
        T,
        ". Notice at ",
        _,
        ". ",
        le
      ] }) : /* @__PURE__ */ s("div", { className: "sd-usage__ruler", role: "img", "aria-label": G === "words" ? `${de}: ${n} of ${a} ${r[1]}${t ? ", example" : ""}. ${le}` : `${de}: ${n} of ${a} ${r[1]}${E}. Notice at ${_}. ${le}`, children: [
        /* @__PURE__ */ s("svg", { className: "sd-usage__svg", width: "100%", height: "76", "aria-hidden": "true", children: [
          S && /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("pattern", { id: `${U}-hatch`, width: "8", height: "8", patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)", children: /* @__PURE__ */ e("line", { className: "sd-usage__hatch", x1: "0", y1: "0", x2: "0", y2: "8" }) }) }),
          /* @__PURE__ */ e("rect", { className: "sd-usage__track", x: "0", y: S ? 18 : 8, width: "100%", height: S ? 26 : 18 }),
          S && /* @__PURE__ */ e("rect", { className: "sd-usage__over", x: ee(a), y: "18", width: `${(L - a) / L * 100}%`, height: "26", fill: `url(#${U}-hatch)` }),
          /* @__PURE__ */ e("rect", { className: "sd-usage__used", x: "0", y: S ? 18 : 8, width: ee(n), height: S ? 26 : 18 }),
          N > n && n < a && /* @__PURE__ */ e("rect", { className: "sd-usage__pace", x: ee(n), y: S ? 25 : 10, width: `${(Math.min(N, L) - n) / L * 100}%`, height: S ? 12 : 14 }),
          /* @__PURE__ */ e("line", { className: "sd-usage__notice", x1: ee(_), x2: ee(_), y1: S ? 10 : 2, y2: S ? 52 : 50 }),
          /* @__PURE__ */ e("line", { className: "sd-usage__limit", x1: ee(a), x2: ee(a), y1: S ? 6 : 0, y2: S ? 56 : 70 }),
          /* @__PURE__ */ e("text", { className: "sd-usage__tx", x: "0", y: S ? 66 : 44, children: "0" }),
          G === "numbers" ? /* @__PURE__ */ s(ne, { children: [
            /* @__PURE__ */ s("text", { className: "sd-usage__tx", x: ee(_), y: "44", textAnchor: "end", dx: "-4", children: [
              "notice ",
              _
            ] }),
            /* @__PURE__ */ s("text", { className: "sd-usage__tx sd-usage__tx--strong", x: ee(a), y: "66", textAnchor: "end", dx: "-4", children: [
              "limit ",
              a
            ] }),
            /* @__PURE__ */ e("text", { className: "sd-usage__tx", x: "100%", y: "44", textAnchor: "end", children: L })
          ] }) : S ? /* @__PURE__ */ s(ne, { children: [
            /* @__PURE__ */ e("text", { className: "sd-usage__tx sd-usage__tx--rust", x: ee(_), y: "10", textAnchor: "end", dx: "-4", children: "Notice at 4 in 5" }),
            /* @__PURE__ */ e("text", { className: "sd-usage__tx sd-usage__tx--strong", x: ee(a), y: "10", dx: "8", children: `Limit ${a}` }),
            /* @__PURE__ */ e("text", { className: "sd-usage__tx", x: ee(a), y: "66", dx: "8", children: "over: runs wait" }),
            n < a && /* @__PURE__ */ e("text", { className: "sd-usage__tx sd-usage__tx--rust", x: ee(n), y: "66", dx: "8", children: N > a ? `pace: limit around day ${ae}` : `pace: about ${N} by day ${T}` })
          ] }) : /* @__PURE__ */ s(ne, { children: [
            /* @__PURE__ */ e("text", { className: "sd-usage__tx sd-usage__tx--rust", x: ee(_), y: "62", textAnchor: "end", dx: "-4", children: "Notice at 4 in 5" }),
            /* @__PURE__ */ e("text", { className: "sd-usage__tx sd-usage__tx--strong", x: ee(a), y: "44", dx: "6", children: `Limit ${a}` }),
            /* @__PURE__ */ e("text", { className: "sd-usage__tx", x: ee(a), y: "62", dx: "6", children: "over: runs wait" }),
            n < a && /* @__PURE__ */ e("text", { className: "sd-usage__tx sd-usage__tx--rust", x: "24", y: "44", children: N > a ? `pace: limit around day ${ae}` : `pace: about ${N} by day ${T}` })
          ] })
        ] }),
        S ? /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
          "Drawn to scale: 0 to ",
          L,
          " units, ",
          (640 / L).toFixed(2),
          " px per unit. Solid is used; dashed is the pace to day ",
          T,
          ", if nothing changes."
        ] }) : /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
          "Drawn to scale from 0 to ",
          L,
          " ",
          r[1],
          ". Solid is used; dashed is the pace to day ",
          T,
          ", if nothing changes. The dotted mark is the notice at 4 in 5."
        ] })
      ] })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-usage__msg", "aria-live": "polite", children: h === "raise" ? /* @__PURE__ */ s("div", { className: "sd-usage__raise", children: [
      /* @__PURE__ */ e(Re, { label: `Why raise it? ${m.raiseOwnerOnly}`, reasons: P, value: c, onChange: (J) => {
        o(J), w(!1);
      }, error: d && !c }),
      /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
        /* @__PURE__ */ s($, { onClick: Z, children: [
          "Raise by ",
          x,
          " ",
          r[1]
        ] }),
        /* @__PURE__ */ s($, { variant: "secondary", onClick: () => g(null), children: [
          "Keep ",
          l
        ] })
      ] })
    ] }) : D ? /* @__PURE__ */ s("div", { className: "sd-usage__note", children: [
      /* @__PURE__ */ e("p", { children: `Raised to ${a} for ${q ?? "this period"} only. Reason: ${D.reason}. ${m.logged} ${F ?? "The next period"} goes back to ${l}.` }),
      se && B && /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: B, children: "Undo the raise" })
    ] }) : i === "quiet" ? /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
      /* @__PURE__ */ e("b", { children: "No notice yet." }),
      " ",
      `The first notice shows at ${_} ${z ?? r[1]} (4 in 5). Nothing on screen counts down.`
    ] }) : /* @__PURE__ */ s("div", { className: C("sd-usage__note", i === "notice" && "is-notice"), children: [
      /* @__PURE__ */ e("p", { children: i === "notice" ? /* @__PURE__ */ s(ne, { children: [
        /* @__PURE__ */ s("b", { children: [
          de,
          "."
        ] }),
        " At this pace the limit is reached around day ",
        ae,
        ". Then new runs wait until ",
        M,
        "."
      ] }) : m.limitReached(M) }),
      se ? /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: () => {
        g("raise"), o(""), w(!1);
      }, children: i === "limit" ? "Raise it for this period" : W ?? "Raise the limit" }) : /* @__PURE__ */ e("p", { className: "sd-admin__note", children: m.raiseOwnerOnly })
    ] }) }),
    /* @__PURE__ */ s("div", { className: "sd-usage__bytask", children: [
      /* @__PURE__ */ s("div", { className: "sd-usage__bthead", children: [
        /* @__PURE__ */ s("p", { className: "sd-admin__lab", children: [
          "By task · rows of 10",
          S ? "" : ` · 1 square = ${p} ${r[1]}`
        ] }),
        S && /* @__PURE__ */ s("span", { className: "sd-usage__key", children: [
          /* @__PURE__ */ e("i", { className: "sd-usq", "aria-hidden": "true" }),
          "1 square = ",
          p,
          " units · ",
          /* @__PURE__ */ e("i", { className: "sd-usq is-left", "aria-hidden": "true" }),
          " left this period"
        ] })
      ] }),
      X ? /* @__PURE__ */ e(Ve, { columns: ["Task", r[1].replace(/^./, (J) => J.toUpperCase()), "Share of used"], rows: [...v.map((J) => [J.name, String(J.units), n ? ze(J.units, n) : "—"]), ["Left this period", String(u), ""]] }) : /* @__PURE__ */ s("ul", { className: "sd-usage__tasks", children: [
        v.map((J, $e) => /* @__PURE__ */ s("li", { children: [
          /* @__PURE__ */ e("span", { className: "sd-usage__tname", children: J.name }),
          /* @__PURE__ */ e("span", { className: "sd-usage__tunits", children: S ? `${J.units} units` : J.units }),
          /* @__PURE__ */ e("span", { className: "sd-usage__sq", role: "img", "aria-label": `${J.name}: ${J.units} ${r[1]}, ${Math.round(J.units / p)} squares${E}`, children: Array.from({ length: Math.round(J.units / p) }, (ts, je) => /* @__PURE__ */ e("i", { className: `sd-usq is-${$e % 4 + 1}` }, je)) })
        ] }, J.name)),
        /* @__PURE__ */ s("li", { children: [
          /* @__PURE__ */ e("span", { className: "sd-usage__tname", children: "Left this period" }),
          /* @__PURE__ */ e("span", { className: "sd-usage__tunits", children: S ? `${u} units` : u }),
          /* @__PURE__ */ e("span", { className: "sd-usage__sq", role: "img", "aria-label": `Left this period: ${u} ${r[1]}, ${Math.round(u / p)} outlined squares`, children: Array.from({ length: Math.round(u / p) }, (J, $e) => /* @__PURE__ */ e("i", { className: "sd-usq is-left" }, $e)) })
        ] })
      ] })
    ] })
  ] });
}
function xs({ used: n, limit: l, periodLabel: r, day: k, days: f, tasks: T, message: M, tone: v = "quiet", atLimit: p, sendNote: x, unit: y = "work units", words: I, className: B }) {
  const D = I ?? m.usedWords(n, l), A = (t) => `${Math.min(100, t / l * 100)}%`;
  return /* @__PURE__ */ s("div", { className: C("sd-usph", B), children: [
    /* @__PURE__ */ s("div", { className: "sd-usph__card", children: [
      /* @__PURE__ */ e("span", { className: "sd-admin__lab", children: r }),
      /* @__PURE__ */ e("p", { className: "sd-usph__words", children: D }),
      /* @__PURE__ */ e("p", { className: "sd-admin__note", children: `${n} of ${l} ${y} · day ${k} of ${f}` }),
      /* @__PURE__ */ s("svg", { className: "sd-usph__bar", width: "100%", height: "26", role: "img", "aria-label": `${D}: ${n} of ${l} ${y}, example.`, children: [
        /* @__PURE__ */ e("rect", { className: "sd-usph__track", x: "1", y: "4", width: "calc(100% - 2px)", height: "18" }),
        /* @__PURE__ */ e("rect", { className: "sd-usage__used", x: "1", y: "4", width: A(n), height: "18" }),
        /* @__PURE__ */ e("line", { className: "sd-usage__notice", x1: "80%", x2: "80%", y1: "0", y2: "26" }),
        /* @__PURE__ */ e("line", { className: "sd-usage__limit", x1: "calc(100% - 2px)", x2: "calc(100% - 2px)", y1: "0", y2: "26" })
      ] }),
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        "Mark: notice at 4 in 5. Bar end: limit ",
        l,
        "."
      ] })
    ] }),
    /* @__PURE__ */ e("p", { className: C("sd-usph__msg", `is-${v}`), role: "status", children: M }),
    /* @__PURE__ */ e("ul", { className: "sd-usph__list", children: T.map((t) => /* @__PURE__ */ s("li", { children: [
      /* @__PURE__ */ e("span", { children: t.name }),
      /* @__PURE__ */ e("b", { children: t.units })
    ] }, t.name)) }),
    p && /* @__PURE__ */ s("div", { className: "sd-usph__at", children: [
      /* @__PURE__ */ e("span", { className: "sd-admin__lab", children: "At the limit" }),
      /* @__PURE__ */ e("p", { className: "sd-admin__note", children: p })
    ] }),
    x && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: x })
  ] });
}
const Je = {
  running: "M8 2.5a5.5 5.5 0 1 0 0.01 0z",
  waiting: "M8 1.8L14.2 8 8 14.2 1.8 8z",
  held: "M8 2L14.5 13.5H1.5z",
  paused: "M4 2.5h2.6v11H4zM9.4 2.5H12v11H9.4z",
  done: "M2.5 2.5h11v11h-11zM5 8.2l2.2 2.2L11.2 6",
  stopped: "M3 3h10v10H3z",
  todo: "M8 2.5a5.5 5.5 0 1 0 0.01 0z"
};
function Ne({ state: n }) {
  return /* @__PURE__ */ e("svg", { className: `sd-rshape is-${n}`, width: "16", height: "16", viewBox: "0 0 16 16", "aria-hidden": "true", children: /* @__PURE__ */ e("path", { d: Je[n] }) });
}
const xe = [
  ["all", "All", () => !0],
  ["you", m.needsYou, (n, l) => l],
  ["live", "Running", (n) => n.state === "running"],
  ["wait", "Waiting or paused", (n) => n.state === "waiting" || n.state === "held" || n.state === "paused"],
  ["ended", "Done or stopped", (n) => n.state === "done" || n.state === "stopped"]
];
function Cs({ runs: n, viewerRole: l, onPause: r, onStop: k, onResume: f, onDecide: T, othersQueue: M = !0, filterStyle: v = "buttons", queueStyle: p = "list", shapesNote: x, cards: y = !0, open: I, onOpenChange: B, className: D }) {
  const [A, t] = R("all"), [b, j] = R(null), G = I === void 0 ? b : I, W = (a) => {
    I === void 0 && j(a), B == null || B(a);
  }, P = te(void 0, "runs"), [q, F] = R(null), [K, z] = R(""), S = (a) => a.state === "waiting" || a.state === "held", V = (a) => S(a) && a.waitingOn === l, U = l === me && M ? n.filter((a) => S(a) && a.waitingOn && a.waitingOn !== l) : [], h = n.filter(V), g = (a) => V(a) ? 0 : S(a) ? 1 : a.state === "running" ? 2 : a.state === "paused" ? 3 : 4, c = xe.find((a) => a[0] === A)[2], o = n.map((a, _) => ({ r: a, i: _ })).filter(({ r: a }) => c(a, V(a))).sort((a, _) => g(a.r) - g(_.r) || a.i - _.i).map(({ r: a }) => a), d = (a) => a.steps[Math.min(a.at, a.steps.length) - 1], w = (a) => `${a.name} · ${a.run}`, O = n.find((a) => a.id === G), H = q ? n.find((a) => a.id === q.id) : void 0, X = (a) => {
    const _ = Oe(a);
    if (_ !== "next" && _ !== "previous" || (a.preventDefault(), !o.length)) return;
    const L = o.findIndex((ae) => ae.id === G), N = L < 0 ? 0 : (L + (_ === "next" ? 1 : o.length - 1)) % o.length;
    W(o[N].id);
  }, se = (a, _, L) => p === "cards" && L && a.length > 0 ? /* @__PURE__ */ s("div", { className: "sd-runs__qcards", children: [
    /* @__PURE__ */ s("p", { className: "sd-admin__lab", children: [
      _,
      " · ",
      oe(a.length, "run", "runs")
    ] }),
    /* @__PURE__ */ e("ul", { children: a.map((N) => /* @__PURE__ */ s("li", { children: [
      /* @__PURE__ */ s("p", { children: [
        /* @__PURE__ */ e("span", { children: w(N) }),
        N.need ? ` · ${N.need}` : ""
      ] }),
      /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e($, { size: "sm", onClick: () => W(N.id), children: N.act ?? (N.state === "held" ? "See the hold" : "Review and decide") }),
        /* @__PURE__ */ e("span", { className: "sd-admin__note", children: N.since ?? `${N.state === "held" ? "held" : "waiting"} ${pe(N.minutes).replace(/^about /, "")}` })
      ] })
    ] }, N.id)) })
  ] }) : /* @__PURE__ */ s("div", { className: C("sd-runs__queue", L && "is-mine"), children: [
    /* @__PURE__ */ s("p", { className: "sd-admin__lab", children: [
      _,
      " · ",
      oe(a.length, "run", "runs")
    ] }),
    a.length === 0 ? /* @__PURE__ */ e("p", { className: "sd-admin__note", children: m.nothingWaiting }) : /* @__PURE__ */ e("ul", { children: a.map((N) => /* @__PURE__ */ s("li", { children: [
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("b", { children: w(N) }),
        N.need ? ` · ${N.need}` : "",
        !L && N.waitingOn ? ` · waits on ${N.waitingOn}` : ""
      ] }),
      /* @__PURE__ */ e($, { variant: L ? "primary" : "secondary", size: "sm", onClick: () => W(N.id), children: L ? N.act ?? (N.state === "held" ? "See the hold" : "Review and decide") : "Open the trace" }),
      /* @__PURE__ */ e("span", { className: "sd-admin__note", children: N.since ?? `${N.state === "held" ? "held" : "waiting"} ${pe(N.minutes).replace(/^about /, "")}` })
    ] }, N.id)) })
  ] });
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-runs", D), "aria-label": "Agent runs", onKeyDown: X, children: [
    /* @__PURE__ */ s("div", { className: "sd-runs__queues", children: [
      se(h, `${m.needsYou} · viewing as ${l}`, !0),
      l === me && M && se(U, m.waitingOnOthers, !1)
    ] }),
    v === "radios" ? /* @__PURE__ */ s("fieldset", { className: "sd-runs__radios", children: [
      /* @__PURE__ */ e("legend", { className: "sd-admin__lab", children: "Show · arrow keys move" }),
      /* @__PURE__ */ e("div", { className: "sd-runs__rrow", children: xe.map(([a, _, L]) => /* @__PURE__ */ s("span", { className: "sd-runs__radio", children: [
        /* @__PURE__ */ e("input", { type: "radio", name: `${P}-f`, id: `${P}-${a}`, checked: A === a, onChange: () => t(a) }),
        /* @__PURE__ */ s("label", { htmlFor: `${P}-${a}`, children: [
          `${_} `,
          /* @__PURE__ */ e("span", { className: "sd-afilter__n", children: n.filter((N) => L(N, V(N))).length })
        ] })
      ] }, a)) })
    ] }) : /* @__PURE__ */ e("div", { className: "sd-runs__filters", role: "group", "aria-label": "Show runs", children: xe.map(([a, _, L]) => /* @__PURE__ */ s("button", { type: "button", className: "sd-afilter", "aria-pressed": A === a, onClick: () => t(a), children: [
      A === a && /* @__PURE__ */ e(Y, { name: "check", size: 16 }),
      _,
      " ",
      /* @__PURE__ */ e("span", { className: "sd-afilter__n", children: n.filter((N) => L(N, V(N))).length })
    ] }, a)) }),
    /* @__PURE__ */ e("div", { className: "sd-admin__scroll", role: "group", "aria-label": "Runs table", tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-atable sd-runs__table", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: "Status" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Run · step" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Waiting on" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Time" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Cost" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Actions" })
      ] }) }),
      /* @__PURE__ */ e("tbody", { children: o.map((a) => {
        const _ = a.state === "running" || S(a);
        return /* @__PURE__ */ s("tr", { className: C(G === a.id && "is-picked"), children: [
          /* @__PURE__ */ s("td", { className: "sd-runs__st", children: [
            /* @__PURE__ */ e(Ne, { state: a.state }),
            m.runStates[a.state]
          ] }),
          /* @__PURE__ */ e("td", { children: /* @__PURE__ */ s("button", { type: "button", className: "sd-runs__name", onClick: () => W(a.id), "aria-label": `Open the trace for ${w(a)}, ${m.runStates[a.state]}`, children: [
            /* @__PURE__ */ e("b", { children: a.name }),
            " ",
            a.run,
            " · step ",
            a.at,
            " of ",
            a.steps.length,
            ", ",
            d(a).toLowerCase()
          ] }) }),
          /* @__PURE__ */ e("td", { className: C(V(a) && "sd-runs__you"), children: a.waitLabel ?? a.waitingOn ?? "—" }),
          /* @__PURE__ */ e("td", { children: pe(a.minutes) }),
          /* @__PURE__ */ e("td", { children: a.cost }),
          /* @__PURE__ */ s("td", { className: "sd-runs__acts", children: [
            _ && /* @__PURE__ */ s(ne, { children: [
              /* @__PURE__ */ e(be, { label: `Pause ${w(a)}`, icon: /* @__PURE__ */ e(Y, { name: "pause" }), onClick: () => F({ id: a.id, kind: "pause" }) }),
              /* @__PURE__ */ e(be, { label: `Stop ${w(a)}`, icon: /* @__PURE__ */ e(Y, { name: "close" }), onClick: () => F({ id: a.id, kind: "stop" }) })
            ] }),
            a.state === "paused" && /* @__PURE__ */ e($, { variant: "secondary", size: "sm", "aria-label": `Resume ${w(a)}`, onClick: () => {
              f(a.id), z(`${w(a)} resumed at step ${a.at}.`);
            }, children: "Resume" })
          ] })
        ] }, a.id);
      }) })
    ] }) }),
    y && /* @__PURE__ */ e("ul", { className: "sd-runs__cards", children: o.map((a) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ s("button", { type: "button", className: "sd-runs__card", onClick: () => W(a.id), "aria-label": `Open the trace for ${w(a)}, ${m.runStates[a.state]}`, children: [
      /* @__PURE__ */ e("b", { children: w(a) }),
      /* @__PURE__ */ s("span", { className: "sd-runs__st", children: [
        /* @__PURE__ */ e(Ne, { state: a.state }),
        m.runStates[a.state]
      ] }),
      /* @__PURE__ */ s("span", { className: "sd-admin__note", children: [
        "Step ",
        a.at,
        " of ",
        a.steps.length,
        " · ",
        pe(a.minutes),
        " · ",
        oe(a.cost, "unit", "units")
      ] })
    ] }) }, a.id)) }),
    o.length === 0 && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "No runs match this filter. Choose All to see every run." }),
    /* @__PURE__ */ e("p", { className: "sd-admin__note", children: x ?? "Shapes: circle running · diamond waiting · triangle held · bars paused · ticked square done · square stopped. Cost is in example units. Alt + N and Alt + P move between runs." }),
    /* @__PURE__ */ e("p", { className: "sd-admin__msg", role: "status", children: K }),
    /* @__PURE__ */ e(Ie, { open: !!O, onClose: () => W(null), title: O ? w(O) : "", closeLabel: m.closeTrace, children: O && /* @__PURE__ */ s(ne, { children: [
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        { running: "Running now", waiting: `Waiting on ${O.waitingOn}`, held: "Held: one held answer holds the whole run", paused: O.waitingOn ?? "Paused", done: "Finished", stopped: O.waitingOn ?? "Stopped" }[O.state],
        " · ",
        pe(O.minutes),
        " so far · ",
        O.cost,
        " units (example)."
      ] }),
      /* @__PURE__ */ e("ol", { className: "sd-runs__trace", children: O.steps.map((a, _) => {
        const L = _ + 1, N = O.state === "done" || L < O.at ? "done" : L === O.at ? O.state : "todo", ae = N === "done" ? "done" : N === "todo" ? "not started" : O.holdNote ?? (N === "waiting" ? `Waiting on ${O.waitingOn}. One phone alert sent, then a daily reminder.` : m.runStates[N].toLowerCase());
        return /* @__PURE__ */ s("li", { className: `is-${N}`, children: [
          /* @__PURE__ */ e(Ne, { state: N }),
          /* @__PURE__ */ s("span", { children: [
            /* @__PURE__ */ e("b", { children: a }),
            " · ",
            ae
          ] })
        ] }, a);
      }) }),
      (O.state === "running" || S(O)) && /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
        /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: () => {
          const a = O.id;
          W(null), F({ id: a, kind: "pause" });
        }, children: "Pause…" }),
        /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: () => {
          const a = O.id;
          W(null), F({ id: a, kind: "stop" });
        }, children: "Stop…" })
      ] }),
      V(O) && /* @__PURE__ */ e($, { onClick: () => {
        T(O.id, O.state === "held" ? "sendBack" : "approve"), z(O.state === "held" ? `${w(O)} sent back to Validate. Your reason is logged.` : `Approved. ${w(O)} moves on. Logged.`), W(null);
      }, children: O.state === "held" ? "Send back to Validate with a reason" : "Approve and go on" }),
      /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Escape closes; focus returns to the run name." })
    ] }) }),
    H && q && /* @__PURE__ */ e(
      ce,
      {
        open: !0,
        title: q.kind === "stop" ? `Stop “${w(H)}”?` : `Pause “${w(H)}” after this step?`,
        keepLabel: m.keepRunning,
        confirmLabel: q.kind === "stop" ? m.stopRun : m.pauseAfterStep,
        tone: q.kind === "stop" ? "destructive" : "primary",
        onKeep: () => F(null),
        onConfirm: () => {
          q.kind === "stop" ? (k(H.id), z(`${w(H)} stopped after “${d(H)}”. Drafts kept.`)) : (r(H.id), z(`${w(H)} will pause after “${d(H)}”.`)), F(null);
        },
        children: /* @__PURE__ */ e(we, { lines: q.kind === "stop" ? [`It ends after step ${H.at} of ${H.steps.length}, “${d(H)}”.`, "Work so far stays as drafts. Nothing is published or sent.", "Stopping is final for this run; a new run starts from step 1."] : [`Step ${H.at}, “${d(H)}”, finishes first.`, `Nothing is lost. Resume picks up at step ${Math.min(H.at + 1, H.steps.length)}.`, "Cost stops counting while it is paused."] })
      }
    )
  ] });
}
function Os({ runs: n, viewerRole: l, max: r = 4, onOpen: k, note: f, className: T }) {
  const M = (y) => y.state === "waiting" || y.state === "held", v = n.filter((y) => M(y) && y.waitingOn === l), p = n.filter((y) => !v.includes(y)).slice(0, r), x = (y) => `${y.name} · ${y.run}`;
  return /* @__PURE__ */ s("div", { className: C("sd-runph", T), children: [
    v.length > 0 && /* @__PURE__ */ s("div", { className: "sd-runph__need", children: [
      /* @__PURE__ */ e("span", { className: "sd-admin__lab", children: `${m.needsYou} · ${oe(v.length, "run", "runs")}` }),
      v.map((y) => /* @__PURE__ */ s($, { variant: "secondary", className: "sd-runph__nb", onClick: () => k(y.id), children: [
        /* @__PURE__ */ e("span", { children: y.short ?? x(y) }),
        /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "›" })
      ] }, y.id))
    ] }),
    p.map((y) => /* @__PURE__ */ s("button", { type: "button", className: "sd-runph__card", onClick: () => k(y.id), "aria-label": `Open the trace for ${x(y)}, ${m.runStates[y.state]}`, children: [
      /* @__PURE__ */ e("b", { children: x(y) }),
      /* @__PURE__ */ s("span", { className: "sd-runs__st", children: [
        /* @__PURE__ */ e(Ne, { state: y.state }),
        m.runStates[y.state]
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-admin__note", children: `${y.at} of ${y.steps.length} · ${y.steps[Math.min(y.at, y.steps.length) - 1]} · ${pe(y.minutes)}` }),
      /* @__PURE__ */ e("span", { className: "sd-admin__note sd-runph__cost", children: oe(y.cost, "unit", "units") })
    ] }, y.id)),
    f && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: f })
  ] });
}
const Ze = () => [{ label: "Sources only", ok: !0 }, { label: "Numbers tagged", ok: !0 }, { label: "Limits stated", ok: !0 }];
function Qe(n, l) {
  return n.split(/(\[[a-z0-9_]+\])/i).filter(Boolean).map((r) => {
    const k = /^\[([a-z0-9_]+)\]$/i.exec(r);
    if (!k) return { text: r, kind: "text" };
    const f = (l[k[1]] ?? "").trim();
    return f ? { text: f, kind: "filled" } : { text: r, kind: "empty" };
  });
}
function Ss({ prompts: n, archived: l, onUse: r, onDuplicate: k, onArchive: f, onRestore: T, className: M, drawn: v }) {
  const [p, x] = R(""), [y, I] = R([]), [B, D] = R(null), [A, t] = R({}), [b, j] = R(!1), [G, W] = R(!1), [P, q] = R(""), F = Me(null), K = te(void 0, "pl"), z = Ge(() => [...new Set(n.flatMap((a) => a.tags))], [n]), S = p.trim().toLowerCase(), V = (a) => !S || `${a.name} ${a.template}`.toLowerCase().includes(S), U = (a) => !y.length || y.some((_) => a.tags.includes(_)), h = n.filter((a) => V(a) && U(a)), g = n.find((a) => a.id === B) ?? h[0] ?? n[0], c = (a) => Object.fromEntries(a.vars.map((_) => [_.key, A[`${a.id}.${_.key}`] ?? _.value])), o = (a, _) => (a.checks ?? Ze)(_ ? c(a) : Object.fromEntries(a.vars.map((L) => [L.key, L.value]))), d = (a) => {
    const _ = a.filter((L) => L.ok).length;
    return { k: _, n: a.length, all: _ === a.length };
  }, w = (a) => {
    var _;
    Oe(a) === "find" && (a.preventDefault(), (_ = F.current) == null || _.focus());
  }, O = (a) => {
    const _ = d(o(a, !1));
    return /* @__PURE__ */ e("li", { children: /* @__PURE__ */ s("button", { type: "button", className: "sd-pcard", "aria-current": a.id === (g == null ? void 0 : g.id) ? "true" : void 0, onClick: () => {
      D(a.id), W(!1), q("");
    }, children: [
      /* @__PURE__ */ e("span", { className: "sd-pcard__name", children: a.name }),
      /* @__PURE__ */ s("span", { className: "sd-pcard__meta", children: [
        a.owner,
        " · ",
        a.draft ? "Draft · " : "",
        a.version,
        " · ",
        v === "phone" && a.lastUsed !== "not yet" ? "used " : "",
        a.lastUsed
      ] }),
      /* @__PURE__ */ s("span", { className: C("sd-ckbadge", !_.all && "is-part"), children: [
        /* @__PURE__ */ e(Y, { name: _.all ? "check" : "minus", size: 16 }),
        _.k,
        " of ",
        _.n
      ] })
    ] }) }, a.id);
  }, H = g ? o(g, !0) : [], X = d(H), se = g ? g.vars.filter((a) => !(A[`${g.id}.${a.key}`] ?? a.value).trim()).length : 0;
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-plib", v && "sd-plib--drawn", v === "phone" && "is-listonly", M), "aria-label": "Prompt library", onKeyDown: w, children: [
    /* @__PURE__ */ s("div", { className: "sd-plib__list", children: [
      /* @__PURE__ */ s("div", { className: "sd-field", children: [
        /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: `${K}-q`, children: "Search · Alt + F" }),
        /* @__PURE__ */ e("input", { ref: F, id: `${K}-q`, className: "sd-input", value: p, placeholder: "Name or words in the prompt", onChange: (a) => x(a.target.value) })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-plib__tags", role: "group", "aria-label": "Tags · pick several", children: [
        v && /* @__PURE__ */ e("span", { className: "sd-admin__lab sd-plib__tagslab", "aria-hidden": "true", children: "Tags · pick several" }),
        z.map((a) => /* @__PURE__ */ s("button", { type: "button", className: "sd-afilter", "aria-pressed": y.includes(a), onClick: () => I(y.includes(a) ? y.filter((_) => _ !== a) : [...y, a]), children: [
          y.includes(a) && /* @__PURE__ */ e(Y, { name: "check", size: 16 }),
          a,
          " ",
          /* @__PURE__ */ e("span", { className: "sd-afilter__n", children: n.filter((_) => V(_) && _.tags.includes(a)).length })
        ] }, a))
      ] }),
      v !== "phone" && /* @__PURE__ */ s("p", { className: "sd-admin__note", "aria-live": "polite", children: [
        "Showing ",
        h.length,
        " of ",
        n.length,
        " prompts",
        y.length ? " · tags combine as “any of”" : "",
        S ? ` · matching “${p.trim()}”` : ""
      ] }),
      h.length ? /* @__PURE__ */ e("ul", { className: "sd-plib__cards", children: h.map(O) }) : /* @__PURE__ */ s("div", { className: "sd-admin__empty", children: [
        /* @__PURE__ */ e("p", { children: "No prompts match. Clear the search or a tag." }),
        /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: () => {
          x(""), I([]);
        }, children: "Clear search and tags" })
      ] }),
      v !== "phone" && /* @__PURE__ */ s($, { variant: "quiet", size: "sm", "aria-expanded": b, onClick: () => j(!b), children: [
        b ? "Hide archived" : "Show archived",
        " (",
        l.length,
        ")"
      ] }),
      b && /* @__PURE__ */ e("ul", { className: "sd-plib__arc", children: l.map((a) => /* @__PURE__ */ s("li", { children: [
        /* @__PURE__ */ s("span", { children: [
          a.name,
          " · ",
          a.version
        ] }),
        /* @__PURE__ */ e($, { variant: "secondary", size: "sm", "aria-label": `Restore ${a.name} as a draft`, onClick: () => {
          T(a.id), q(`“${a.name}” restored as a draft. It needs checking again before use.`);
        }, children: "Restore" })
      ] }, a.id)) })
    ] }),
    g && v !== "phone" && /* @__PURE__ */ s("div", { className: "sd-plib__detail", children: [
      /* @__PURE__ */ e("h3", { className: "sd-plib__title", children: g.name }),
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        "Owner role: ",
        g.owner,
        " · ",
        g.draft ? "Draft · " : "",
        g.version,
        " · last used ",
        g.lastUsed
      ] }),
      /* @__PURE__ */ s("p", { className: C("sd-ckbadge", !X.all && "is-part"), children: [
        /* @__PURE__ */ e(Y, { name: X.all ? "check" : "minus", size: 16 }),
        m.checksPassed(X.k, X.n)
      ] }),
      /* @__PURE__ */ e("ul", { className: "sd-plib__checks", children: H.map((a) => /* @__PURE__ */ s("li", { className: C(!a.ok && "is-fail"), children: [
        /* @__PURE__ */ e(Y, { name: a.ok ? "check" : "minus", size: 16 }),
        a.label,
        a.ok ? "" : " · not passed"
      ] }, a.label)) }),
      /* @__PURE__ */ e("div", { className: "sd-plib__vars", children: g.vars.map((a) => {
        const _ = `${K}-${g.id}-${a.key}`;
        return /* @__PURE__ */ s("div", { className: "sd-field", children: [
          /* @__PURE__ */ s("label", { className: "sd-field__label", htmlFor: _, children: [
            a.label,
            " ",
            /* @__PURE__ */ s("span", { className: "sd-plib__key", children: [
              "[",
              a.key,
              "]"
            ] })
          ] }),
          /* @__PURE__ */ e("input", { id: _, className: "sd-input", value: A[`${g.id}.${a.key}`] ?? a.value, placeholder: a.placeholder, onChange: (L) => t({ ...A, [`${g.id}.${a.key}`]: L.target.value }) })
        ] }, a.key);
      }) }),
      v === "desktop" && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Variables are in square brackets. Each field fills one." }),
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Preview · what the assistant receives" }),
      /* @__PURE__ */ e("p", { className: "sd-plib__preview", children: Qe(g.template, c(g)).map((a, _) => /* @__PURE__ */ e("span", { className: `is-${a.kind}`, children: a.text }, _)) }),
      /* @__PURE__ */ e("p", { className: "sd-admin__msg", role: "status", children: P }),
      !X.all && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: m.notForPublishing }),
      /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
        se === 0 ? /* @__PURE__ */ e($, { onClick: () => {
          r(g.id, c(g), X.all), q(`Sent to the assistant with your values${X.all ? "" : ", for a draft only"}. Logged against ${g.version}.`);
        }, children: X.all ? "Use this prompt" : "Use it for a draft" }) : /* @__PURE__ */ s("span", { className: "sd-admin__note", children: [
          "Fill ",
          oe(se, "more field", "more fields"),
          " to use it"
        ] }),
        /* @__PURE__ */ e($, { variant: "secondary", onClick: () => {
          k(g.id), q("Duplicated as v1, owned by your role. The original is unchanged.");
        }, children: "Duplicate" }),
        /* @__PURE__ */ e($, { variant: "secondary", onClick: () => W(!0), children: "Archive" })
      ] }),
      /* @__PURE__ */ e(
        ce,
        {
          open: G,
          title: `Archive “${g.name}”?`,
          keepLabel: m.archiveIt.keep,
          confirmLabel: m.archiveIt.confirm,
          tone: "primary",
          onKeep: () => W(!1),
          onConfirm: () => {
            f(g.id), W(!1), D(null), q(`“${g.name}” archived. Find it under Show archived.`);
          },
          children: /* @__PURE__ */ e("p", { children: "It leaves the list and search. Runs that used it keep their record. Restoring brings it back as a draft." })
        }
      )
    ] })
  ] });
}
function Rs({ sources: n, models: l, saved: r, onSave: k, question: f, answer: T, liveAnswer: M, waitLine: v, drawn: p, className: x }) {
  const [y, I] = R(r.on), [B, D] = R(r.only), [A, t] = R(r.model), [b, j] = R("Saved settings in use."), [G, W] = R(r), P = te(void 0, "sp"), q = n.filter((h) => h.tag !== "draft"), F = [];
  for (const h of q) {
    const g = y.includes(h.id), c = r.on.includes(h.id);
    g !== c && F.push({ kind: g ? "Added" : "Removed", text: `${g ? "Adds" : "Drops"} ${h.name}${!g && h.dropNote ? `: ${h.dropNote}` : h.tag !== "draft" && g ? `, tagged ${h.tag === "public" ? "Public evidence" : h.tag === "company" ? "Company report" : h.tag === "reading" ? "Our reading" : h.tag === "proposal" ? "Our proposal" : "Illustrative"}.` : "."}` });
  }
  B !== r.only && F.push({ kind: "Different", text: B ? "Only ticked sources; if none fit, it says so." : "May also use other published pages, marked." });
  const K = l.find((h) => h.id === A) ?? l[0];
  A !== r.model && F.push({ kind: "Different", text: `${K.title}: ${K.body}` });
  const z = F.length > 0, S = { on: y, only: B, model: A }, V = JSON.stringify(G) !== JSON.stringify(S), U = T(M ? S : G);
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-spick", p && "sd-spick--drawn", x), "aria-label": "Sources and model", children: [
    /* @__PURE__ */ s("div", { className: "sd-spick__main", children: [
      /* @__PURE__ */ s("p", { className: "sd-admin__head", children: [
        /* @__PURE__ */ s("span", { className: "sd-admin__lab", children: [
          "Sources the answer may use · ",
          y.filter((h) => q.some((g) => g.id === h)).length,
          " of ",
          q.length,
          " ticked"
        ] }),
        /* @__PURE__ */ e("span", { className: "sd-admin__note", children: m.draftsNever })
      ] }),
      /* @__PURE__ */ e("ul", { className: "sd-spick__chips", children: n.map((h) => {
        const g = h.tag === "draft", c = !g && y.includes(h.id);
        return /* @__PURE__ */ e("li", { children: /* @__PURE__ */ s(
          "button",
          {
            type: "button",
            className: C("sd-schip", g && "is-draft"),
            "aria-pressed": c,
            "aria-disabled": g || void 0,
            "aria-label": g ? `${h.name}, draft: the assistant cannot read drafts` : `${h.name}${h.note ? `, ${h.note}` : ""}`,
            onClick: () => {
              if (g) {
                j("Drafts can’t be used. Publish it first.");
                return;
              }
              I(c ? y.filter((o) => o !== h.id) : [...y, h.id]);
            },
            children: [
              /* @__PURE__ */ e("span", { className: "sd-schip__box", "aria-hidden": "true", children: c && /* @__PURE__ */ e(Y, { name: "check", size: 16 }) }),
              /* @__PURE__ */ e("span", { className: "sd-schip__name", children: h.name }),
              g ? p ? /* @__PURE__ */ e(ge, { kind: "illustrative", children: "Draft" }) : /* @__PURE__ */ e(ge, { kind: "illustrative", children: "Draft · not usable" }) : /* @__PURE__ */ e(ge, { kind: h.tag }),
              g && p && /* @__PURE__ */ e("span", { className: "sd-schip__note", children: "not usable" }),
              h.note && /* @__PURE__ */ e("span", { className: "sd-schip__note", children: h.note })
            ]
          }
        ) }, h.id);
      }) }),
      /* @__PURE__ */ e(Ye, { label: m.onlyThese, checked: B, onChange: (h) => D(h.target.checked), hint: B ? "On: answers use the ticked sources and nothing else." : "Off: answers may also use other published pages, marked as such." }),
      /* @__PURE__ */ s("fieldset", { className: "sd-spick__models", children: [
        /* @__PURE__ */ s("legend", { className: "sd-admin__lab", children: [
          "How the model works · ",
          p ? "arrow keys move" : m.modelExample
        ] }),
        l.map((h) => /* @__PURE__ */ s("div", { className: C("sd-mcard", h.id === A && "is-on"), children: [
          /* @__PURE__ */ e("input", { type: "radio", id: `${P}-${h.id}`, name: `${P}-m`, checked: h.id === A, onChange: () => t(h.id), className: "sd-check__box sd-radio" }),
          /* @__PURE__ */ s("label", { htmlFor: `${P}-${h.id}`, children: [
            /* @__PURE__ */ e("b", { children: h.title }),
            " ",
            /* @__PURE__ */ e(ge, { kind: "illustrative", children: h.label }),
            /* @__PURE__ */ e("span", { children: h.body })
          ] })
        ] }, h.id))
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-spick__side", children: [
      /* @__PURE__ */ s("div", { className: p ? "sd-spick__changes" : "sd-spick__plain", children: [
        /* @__PURE__ */ s("p", { className: "sd-admin__lab", children: [
          "What changes · ",
          z ? oe(F.length, "change", "changes") : "none"
        ] }),
        /* @__PURE__ */ e("ul", { className: "sd-spick__diff", "aria-live": "polite", children: z ? F.map((h, g) => /* @__PURE__ */ s("li", { className: `is-${h.kind.toLowerCase()}`, children: [
          /* @__PURE__ */ e(Y, { name: h.kind === "Added" ? "plus" : h.kind === "Removed" ? "minus" : "edit", size: 16 }),
          /* @__PURE__ */ s("span", { children: [
            /* @__PURE__ */ s("b", { children: [
              h.kind,
              ":"
            ] }),
            " ",
            h.text
          ] })
        ] }, g)) : /* @__PURE__ */ e("li", { children: "Nothing changes. These are the saved settings." }) }),
        z ? /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
          /* @__PURE__ */ e($, { onClick: () => {
            k(S), j("Saved. New answers use these settings; earlier answers keep theirs.");
          }, children: m.saveSettings }),
          /* @__PURE__ */ e($, { variant: "secondary", onClick: () => {
            I(r.on), D(r.only), t(r.model), j("Back to the saved settings.");
          }, children: m.goBackToSaved })
        ] }) : null,
        /* @__PURE__ */ e("p", { className: "sd-admin__msg", role: "status", children: b })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-spick__answer", children: [
        /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Same question, new settings · example" }),
        /* @__PURE__ */ s("p", { className: "sd-spick__q", children: [
          "“",
          f,
          "”"
        ] }),
        /* @__PURE__ */ e("ul", { children: U.map((h, g) => /* @__PURE__ */ s("li", { className: C(h.ghost && "is-ghost"), children: [
          h.text,
          " ",
          /* @__PURE__ */ e("span", { className: "sd-spick__cite", children: h.cite })
        ] }, g)) }),
        M ? v && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: v(K) }) : /* @__PURE__ */ s(ne, { children: [
          /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
            /* @__PURE__ */ e($, { variant: "secondary", size: "sm", disabled: !V, onClick: () => W(S), children: m.tryIt }),
            /* @__PURE__ */ e("span", { className: "sd-admin__note", children: V ? "This answer is from the earlier settings." : "Answer matches the settings on screen." })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-admin__note", children: m.tryItCost })
        ] })
      ] })
    ] })
  ] });
}
function Ts({ kind: n, title: l, why: r, icon: k = "held", actions: f, override: T, overrideText: M, viewerRole: v, placement: p, onOverride: x, released: y, contained: I, showKind: B = !0, firstPrimary: D, bannerLine: A, overrideIcon: t = "person", escapeNote: b = !0, onOverrideStart: j, compact: G, className: W }) {
  const [P, q] = R(!1), [F, K] = R(""), [z, S] = R(!1), V = T === "owner" && v === me && (!!x || !!j), U = T === "owner" && v !== me ? `${M} You are viewing as ${v}, so you can ask but not override.` : M;
  if (y) return /* @__PURE__ */ s("p", { className: C("sd-guard__released", W), children: [
    /* @__PURE__ */ e(Y, { name: "check", size: 16 }),
    m.releasedByOwner
  ] });
  const h = V ? { label: "Override as Owner", onClick: j ?? (() => {
    q(!0), K(""), S(!1);
  }) } : f[1], g = P && /* @__PURE__ */ e(es, { reason: F, error: z && !F, onReason: (w) => {
    K(w), S(!1);
  }, onOverride: () => {
    if (!F) {
      S(!0);
      return;
    }
    x == null || x(F), q(!1);
  }, onKeep: () => q(!1) }), c = /* @__PURE__ */ s("p", { className: "sd-guard__ov", children: [
    /* @__PURE__ */ e(Y, { name: t, size: 16 }),
    U
  ] }), o = /* @__PURE__ */ s("div", { className: "sd-admin__acts sd-guard__steps", children: [
    /* @__PURE__ */ e($, { variant: D ? "primary" : "secondary", onClick: f[0].onClick, children: f[0].label }),
    /* @__PURE__ */ e($, { variant: "secondary", onClick: h.onClick, children: h.label })
  ] }), d = C("sd-guard", G && "is-compact", !B && "sd-guard--disc", W);
  return p === "dialog" && G ? /* @__PURE__ */ s("div", { className: C(d, "sd-guard--sheet"), role: "status", children: [
    /* @__PURE__ */ e("span", { className: "sd-guard__handle", "aria-hidden": "true" }),
    /* @__PURE__ */ e("p", { className: "sd-guard__title", children: l }),
    /* @__PURE__ */ e("p", { children: r }),
    o,
    c
  ] }) : p === "dialog" ? /* @__PURE__ */ s(ce, { open: !0, title: l, keepLabel: h.label, confirmLabel: f[0].label, tone: "primary", onKeep: () => {
    h.onClick();
  }, onConfirm: f[0].onClick, contained: I, className: W, children: [
    /* @__PURE__ */ e("p", { children: r }),
    /* @__PURE__ */ s("p", { className: "sd-guard__ov", children: [
      /* @__PURE__ */ e(Y, { name: t, size: 16 }),
      U
    ] }),
    g,
    b && /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
      "Escape does the same as “",
      h.label,
      "”."
    ] })
  ] }) : p === "banner" && (A || G) ? /* @__PURE__ */ s("div", { className: C(d, "sd-guard--banner sd-guard--line"), role: "status", children: [
    /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(Y, { name: k }) }),
    /* @__PURE__ */ s("p", { className: "sd-guard__line", children: [
      /* @__PURE__ */ e("b", { children: l }),
      " ",
      /* @__PURE__ */ e("span", { className: "sd-guard__lwhy", children: r })
    ] }),
    /* @__PURE__ */ e($, { variant: G ? "quiet" : "secondary", size: "sm", onClick: f[0].onClick, children: f[0].label })
  ] }) : p === "banner" ? /* @__PURE__ */ s("div", { className: C("sd-guard sd-guard--banner", W), role: "status", children: [
    /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(Y, { name: k }) }),
    /* @__PURE__ */ s("details", { className: "sd-guard__more", children: [
      /* @__PURE__ */ s("summary", { children: [
        /* @__PURE__ */ e("b", { children: l }),
        " ",
        /* @__PURE__ */ e("span", { className: "sd-guard__why-link", children: "Why?" })
      ] }),
      /* @__PURE__ */ e("p", { children: r }),
      /* @__PURE__ */ s("p", { className: "sd-guard__ov", children: [
        /* @__PURE__ */ e(Y, { name: "person", size: 16 }),
        U
      ] })
    ] }),
    /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: f[0].onClick, children: f[0].label })
  ] }) : !B || G ? /* @__PURE__ */ s("div", { className: d, role: "status", children: [
    /* @__PURE__ */ s("div", { className: "sd-guard__head", children: [
      /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(Y, { name: k }) }),
      /* @__PURE__ */ s("div", { className: "sd-guard__body", children: [
        /* @__PURE__ */ e("p", { className: "sd-guard__title", children: l }),
        /* @__PURE__ */ e("p", { children: r })
      ] })
    ] }),
    !P && o,
    g,
    c
  ] }) : /* @__PURE__ */ s("div", { className: C("sd-guard", W), role: "status", children: [
    /* @__PURE__ */ s("p", { className: "sd-guard__kind", children: [
      /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(Y, { name: k }) }),
      n
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-guard__title", children: l }),
    /* @__PURE__ */ e("p", { children: r }),
    !P && /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
      /* @__PURE__ */ e($, { variant: D ? "primary" : "secondary", onClick: f[0].onClick, children: f[0].label }),
      /* @__PURE__ */ e($, { variant: "secondary", onClick: h.onClick, children: h.label })
    ] }),
    g,
    /* @__PURE__ */ s("p", { className: "sd-guard__ov", children: [
      /* @__PURE__ */ e(Y, { name: t, size: 16 }),
      U
    ] })
  ] });
}
function es({ reason: n, onReason: l, error: r, onOverride: k, onKeep: f, reasons: T = m.overrideReasons, errorLabel: M, className: v }) {
  return /* @__PURE__ */ s("div", { className: C("sd-guard__override", v), children: [
    /* @__PURE__ */ e(Re, { label: "Why override? The reason is logged with your role.", reasons: T, value: n, onChange: l, error: r, errorLabel: M }),
    /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
      /* @__PURE__ */ e($, { onClick: k, children: m.overrideAndLog }),
      /* @__PURE__ */ e($, { variant: "secondary", onClick: f, children: m.keepHold })
    ] })
  ] });
}
function As({ label: n, items: l, value: r, onChange: k, className: f }) {
  const T = te(void 0, "grk");
  return /* @__PURE__ */ s("div", { className: C("sd-grkinds", f), children: [
    /* @__PURE__ */ e("span", { className: "sd-admin__lab", id: T, children: n }),
    /* @__PURE__ */ e("div", { className: "sd-grkinds__grid", role: "group", "aria-labelledby": T, children: l.map((M, v) => /* @__PURE__ */ s("button", { type: "button", className: C("sd-grkinds__btn", v === r && "is-on"), "aria-pressed": v === r, onClick: () => k(v), children: [
      /* @__PURE__ */ s("span", { className: "sd-grkinds__top", children: [
        /* @__PURE__ */ e("span", { className: "sd-grkinds__kind", children: M.kind }),
        /* @__PURE__ */ e("span", { className: "sd-grkinds__place", children: M.place })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-grkinds__title", children: M.title })
    ] }, M.kind)) })
  ] });
}
const Ae = "Owner", ie = (n, l, r) => `${n} ${n === 1 ? l : r}`, Q = { owner: "Owner", eng: "Engineering reviewer", rev: "Reviewer", data: "Data reviewer", res: "Researcher", ed: "Editor", reader: "Reader" }, Le = {
  owner: "Everything, including roles, invites and approving a publish. Every change they make is logged.",
  eng: "Reads drafts, comments and changes status tags on method and units. Approves a publish only if the Owner grants it.",
  rev: "Reads drafts, comments, and approves or asks for changes, with a reason. Cannot approve a publish.",
  data: "Reads drafts, comments and changes status tags on sources and counts. Cannot approve a publish.",
  res: "Keeps reading notes, writes finding drafts and picks their pictures. Cannot approve.",
  ed: "Reads drafts and edits wording for plain English. Cannot change figures or approve a publish.",
  reader: "Reads published findings only. Never sees drafts."
}, Be = ["Read published", "Read drafts", "Comment", "Change status", "Approve publish", "Manage people"], Ce = { owner: [1, 1, 1, 1, 1, 1], eng: [1, 1, 1, 1, 2, 0], rev: [1, 1, 1, 1, 0, 0], data: [1, 1, 1, 1, 0, 0], res: [1, 1, 1, 0, 0, 0], ed: [1, 1, 1, 0, 0, 0], reader: [1, 0, 0, 0, 0, 0] };
function Ee(n, l) {
  const r = [], k = [];
  return Be.forEach((f, T) => {
    const M = Ce[n][T] === 1, v = Ce[l][T] === 1;
    v && !M && r.push(f.toLowerCase()), M && !v && k.push(f.toLowerCase());
  }), { gains: r, loses: k };
}
function Ds({ people: n, onChange: l, viewerRole: r, log: k, showLog: f = !0, roleNote: T = !0, iconActions: M = !1, className: v, drawn: p = !1 }) {
  var le;
  const [x, y] = R([]), [I, B] = R(""), [D, A] = R(((le = n[0]) == null ? void 0 : le.id) ?? ""), [t, b] = R(null), [j, G] = R(""), [W, P] = R(!1), [q, F] = R(""), [K, z] = R({ email: "", role: "", tried: !1 }), [S, V] = R(""), U = te(void 0, "ur"), h = r === Ae, g = n.filter((i) => i.role === "owner" && i.status === "active"), c = (i) => i.role === "owner" && i.status === "active" && g.length === 1, o = (i) => n.find((u) => u.id === i), d = (i, u) => n.map((E) => E.id === i ? { ...E, ...u } : E), w = (i, u, E) => {
    l(i, u), V(E), b(null);
  }, O = o(D) ?? n[0], H = (t == null ? void 0 : t.kind) === "invite" && K.role ? K.role : (O == null ? void 0 : O.role) ?? "owner", X = n.filter((i) => i.role !== "owner" && i.status === "active"), se = (i, u) => {
    const E = Ee(i, u), Z = [];
    return E.gains.length && Z.push(`Gains: ${E.gains.join(", ")}.`), E.loses.length && Z.push(`Loses: ${E.loses.join(", ")}.`), Z.length ? Z : ["No change in what they can do."];
  }, a = (i, u) => i.some((E) => {
    const Z = o(E);
    return Z ? Ee(Z.role, u).loses.length > 0 : !1;
  }), _ = (i) => {
    if (i.key !== "ArrowDown" && i.key !== "ArrowUp") return;
    const u = i.target;
    if (u.tagName === "SELECT") return;
    const E = u.closest("tr"), Z = i.key === "ArrowDown" ? E == null ? void 0 : E.nextElementSibling : E == null ? void 0 : E.previousElementSibling, J = Z == null ? void 0 : Z.querySelector("input,button");
    J && (i.preventDefault(), J.focus());
  }, L = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(K.email.trim());
  let N = null;
  if ((t == null ? void 0 : t.kind) === "role") {
    const i = o(t.id);
    N = {
      title: `Change ${i.address} to ${Q[t.to]}?`,
      body: `Today they are ${Q[i.role]}. This takes effect at once.`,
      lines: se(i.role, t.to),
      keep: `Keep ${Q[i.role]}`,
      go: `Change to ${Q[t.to]}`,
      tone: "primary",
      log: "Logged as “Owner changed a role”, with the old and new role.",
      run: () => w(d(i.id, { role: t.to, since: `${Q[t.to]} since today` }), `Owner changed ${i.address} from ${Q[i.role]} to ${Q[t.to]}`, `${i.address} is now ${Q[t.to]}.`)
    };
  } else if ((t == null ? void 0 : t.kind) === "bulk") {
    const i = t.ids.map(o).filter(Boolean), u = a(t.ids, t.to);
    N = {
      title: `Change ${ie(i.length, "person", "people")} to ${Q[t.to]}?`,
      body: `${i.map((E) => E.address).join(", ")}.`,
      lines: [...new Set(i.map((E) => E.role))].map((E) => `${i.filter((Z) => Z.role === E).length} from ${Q[E]}: ${se(E, t.to).join(" ")}`),
      keep: "Keep their roles",
      go: `Change ${i.length} to ${Q[t.to]}`,
      tone: u ? "destructive" : "primary",
      log: `Logged as one entry per person${u ? ", with the reason" : ""}, so each change can be read alone.`,
      run: () => {
        if (u && !j) {
          P(!0);
          return;
        }
        const E = new Set(t.ids);
        w(n.map((Z) => E.has(Z.id) ? { ...Z, role: t.to, since: `${Q[t.to]} since today` } : Z), `Owner changed ${i.length} people to ${Q[t.to]} (bulk)${u ? `. Reason: ${j}` : ""}`, `${ie(i.length, "person is", "people are")} now ${Q[t.to]}. Selection cleared.`), y([]), B("");
      }
    };
  } else if ((t == null ? void 0 : t.kind) === "remove") {
    const i = o(t.id);
    N = {
      title: `Remove ${i.address}?`,
      body: `They lose access at once and the address leaves this list. Their comments stay, shown as “former ${Q[i.role]}”. To come back they need a new invite.`,
      keep: `Keep ${i.address}`,
      go: `Remove ${i.address}`,
      tone: "destructive",
      log: "Logged as “Owner removed a person”, with their last role.",
      run: () => {
        y(x.filter((u) => u !== i.id)), w(n.filter((u) => u.id !== i.id), `Owner removed ${i.address}`, `${i.address} was removed. Their comments stay.`);
      }
    };
  } else if ((t == null ? void 0 : t.kind) === "sole") {
    const i = o(t.id);
    N = { title: m.soleOwner(i.address), body: m.soleOwnerBody(t.act), keep: "Keep as Owner", go: "Hand the Owner role on", tone: "primary", log: "Nothing has changed.", run: () => {
      var u;
      F(((u = X[0]) == null ? void 0 : u.id) ?? ""), b({ kind: "hand" });
    } };
  } else if ((t == null ? void 0 : t.kind) === "hand") {
    const i = o(q);
    N = {
      title: "Hand the Owner role on",
      body: "They become an Owner alongside you. Once there are two, you can change your own role or leave.",
      lines: i ? se(i.role, "owner") : [],
      keep: "Keep one Owner",
      go: i ? `Make ${i.address} an Owner` : "Pick someone first",
      tone: "primary",
      log: "Logged as “Owner changed a role”.",
      run: () => {
        i && w(d(i.id, { role: "owner", since: "Owner since today" }), `Owner changed ${i.address} from ${Q[i.role]} to Owner`, "There are 2 Owners now.");
      }
    };
  }
  const ae = (i, u, E) => {
    c(i) ? b({ kind: "sole", id: i.id, act: u }) : E();
  }, ee = () => {
    if (!L || !K.role) {
      z({ ...K, tried: !0 });
      return;
    }
    const i = K.role, u = `inv-${n.length + 1}-${K.email.trim()}`;
    w([...n, { id: u, address: K.email.trim(), role: i, status: "invited", since: "Invite sent today", lastActive: "Not yet" }], `Owner invited ${K.email.trim()} as ${Q[i]}`, `Invited ${K.email.trim()} as ${Q[i]}.`), A(u);
  }, de = () => {
    if (!x.length || !I) return;
    const i = x.map(o).find((u) => u && c(u));
    if (i && I !== "owner") {
      b({ kind: "sole", id: i.id, act: "change their role in a bulk change" });
      return;
    }
    G(""), P(!1), b({ kind: "bulk", ids: x, to: I });
  }, he = Object.keys(Q).map((i) => ({ value: i, label: Q[i] }));
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-users", p && "sd-users--drawn", v), "aria-label": "Users and roles", children: [
    h ? /* @__PURE__ */ s("div", { className: "sd-users__bar", children: [
      /* @__PURE__ */ e($, { icon: /* @__PURE__ */ e(Y, { name: "plus" }), onClick: () => {
        z({ email: "", role: "", tried: !1 }), b({ kind: "invite" });
      }, children: "Invite someone" }),
      /* @__PURE__ */ e("span", { className: "sd-admin__note", "aria-live": "polite", children: x.length ? `${x.length} selected` : "None selected" }),
      /* @__PURE__ */ e(ke, { label: "Change role to", value: I, disabled: !x.length, onChange: (i) => B(i.target.value), options: [{ value: "", label: "Pick a role" }, ...he] }),
      /* @__PURE__ */ e($, { variant: "secondary", disabled: !x.length || !I, onClick: de, children: x.length && I ? `Change ${x.length} to ${Q[I]}` : "Change role" })
    ] }) : /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
      "Viewing as ",
      r,
      ": you can see who is on the team and their role. Invites, role changes, suspending and removing are Owner only."
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-admin__scroll", role: "group", "aria-label": "People", tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-atable sd-users__table", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: p ? /* @__PURE__ */ e("span", { className: "sd-vh", children: "Select" }) : "Select" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Person" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Role" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Status · last active" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Actions" })
      ] }) }),
      /* @__PURE__ */ e("tbody", { onKeyDown: _, children: n.map((i) => /* @__PURE__ */ s("tr", { className: C(x.includes(i.id) && "is-selected", D === i.id && "is-picked"), onFocus: () => A(i.id), children: [
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ e("input", { type: "checkbox", className: "sd-check__box", checked: x.includes(i.id), disabled: !h, "aria-label": `Select ${i.address}`, onChange: () => y(x.includes(i.id) ? x.filter((u) => u !== i.id) : [...x, i.id]) }) }),
        /* @__PURE__ */ s("td", { children: [
          /* @__PURE__ */ e("b", { children: i.address }),
          /* @__PURE__ */ e("span", { className: "sd-users__sub", children: i.since })
        ] }),
        /* @__PURE__ */ e("td", { children: h ? /* @__PURE__ */ e("select", { className: "sd-reason__select", "aria-label": `Role for ${i.address}`, value: i.role, onChange: (u) => {
          const E = u.target.value;
          E !== i.role && ae(i, "change their role", () => b({ kind: "role", id: i.id, to: E }));
        }, children: he.map((u) => /* @__PURE__ */ e("option", { value: u.value, children: u.label }, u.value)) }) : /* @__PURE__ */ s("span", { children: [
          Q[i.role],
          " ",
          /* @__PURE__ */ s("span", { className: "sd-admin__note", children: [
            "· change: ",
            m.ownerOnly
          ] })
        ] }) }),
        /* @__PURE__ */ s("td", { children: [
          /* @__PURE__ */ e("span", { className: `sd-pst is-${i.status}`, children: i.status === "active" ? "Active" : i.status === "invited" ? "Invited" : "Suspended" }),
          " ",
          /* @__PURE__ */ e("span", { className: "sd-users__last", children: i.lastActive })
        ] }),
        /* @__PURE__ */ e("td", { className: "sd-users__acts", children: h ? /* @__PURE__ */ e(ne, { children: (() => {
          const u = () => {
            if (i.status === "invited") {
              l(n, `Owner sent the invite to ${i.address} again`), V(`Invite sent again to ${i.address}.`);
              return;
            }
            if (i.status === "suspended") {
              w(d(i.id, { status: "active", since: "Restored today" }), `Owner restored ${i.address}`, `${i.address} is active again, with the same role.`);
              return;
            }
            ae(i, "suspend them", () => w(d(i.id, { status: "suspended", since: "Suspended today" }), `Owner suspended ${i.address}`, `${i.address} is suspended: signed out now, nothing deleted.`));
          }, E = `${i.status === "active" ? "Suspend" : i.status === "suspended" ? "Restore" : "Send the invite to"} ${i.address}${i.status === "invited" ? " again" : ""}`, Z = () => ae(i, "remove them", () => b({ kind: "remove", id: i.id }));
          return M ? /* @__PURE__ */ s(ne, { children: [
            /* @__PURE__ */ e(be, { variant: "plain", label: E, icon: /* @__PURE__ */ e(Y, { name: i.status === "active" ? "pause" : i.status === "suspended" ? "play" : "share" }), onClick: u }),
            /* @__PURE__ */ e(be, { variant: "plain", label: `Remove ${i.address}`, icon: /* @__PURE__ */ e(Y, { name: "trash" }), onClick: Z })
          ] }) : /* @__PURE__ */ s(ne, { children: [
            /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: u, "aria-label": E, children: i.status === "active" ? "Suspend" : i.status === "suspended" ? "Restore" : "Send again" }),
            /* @__PURE__ */ e($, { variant: "secondary", size: "sm", "aria-label": `Remove ${i.address}`, onClick: Z, children: "Remove" })
          ] });
        })() }) : /* @__PURE__ */ e("span", { className: "sd-admin__note", children: m.ownerOnly }) })
      ] }, i.id)) })
    ] }) }),
    n.length === 0 && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "No people yet. Invite someone to start." }),
    /* @__PURE__ */ e("p", { className: "sd-admin__msg", role: "status", children: S }),
    /* @__PURE__ */ s("div", { className: C("sd-users__lower", !f && "is-solo"), children: [
      /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Who can do what · the row follows the person you are on" }),
        /* @__PURE__ */ e("div", { className: "sd-admin__scroll", role: "group", "aria-label": "Who can do what", tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-atable sd-rolegrid", children: [
          /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
            /* @__PURE__ */ e("th", { scope: "col", children: "Role" }),
            Be.map((i) => /* @__PURE__ */ e("th", { scope: "col", children: i }, i))
          ] }) }),
          /* @__PURE__ */ e("tbody", { children: Object.keys(Q).map((i) => /* @__PURE__ */ s("tr", { className: C(H === i && "is-picked"), children: [
            /* @__PURE__ */ e("th", { scope: "row", children: Q[i] }),
            Ce[i].map((u, E) => /* @__PURE__ */ s("td", { children: [
              /* @__PURE__ */ e("span", { className: `sd-mdot is-${u === 1 ? "yes" : u === 2 ? "grant" : "no"}`, "aria-hidden": "true" }),
              u === 1 ? "Yes" : u === 2 ? "If granted" : "No"
            ] }, E))
          ] }, i)) })
        ] }) }),
        T && /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
          /* @__PURE__ */ s("b", { children: [
            Q[H],
            ":"
          ] }),
          " ",
          Le[H]
        ] })
      ] }),
      f && /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Logged · newest first" }),
        /* @__PURE__ */ e("ul", { className: "sd-admin__log", children: k.slice(0, 4).map((i, u) => /* @__PURE__ */ e("li", { children: i }, u)) })
      ] })
    ] }),
    N && /* @__PURE__ */ s(ce, { open: !0, title: N.title, keepLabel: N.keep, confirmLabel: N.go, tone: N.tone, onKeep: () => {
      b(null), V("Nothing changed.");
    }, onConfirm: N.run, children: [
      /* @__PURE__ */ e("p", { children: N.body }),
      N.lines && N.lines.length > 0 && /* @__PURE__ */ e(we, { lines: N.lines }),
      (t == null ? void 0 : t.kind) === "hand" && /* @__PURE__ */ e(ke, { label: "New Owner (they must be active)", value: q, onChange: (i) => F(i.target.value), options: X.map((i) => ({ value: i.id, label: i.address })) }),
      (t == null ? void 0 : t.kind) === "bulk" && a(t.ids, t.to) && /* @__PURE__ */ e(Re, { id: `${U}-why`, label: "This removes access. Why? The reason is logged.", reasons: m.removeAccessReasons, value: j, onChange: (i) => {
        G(i), P(!1);
      }, error: W && !j }),
      /* @__PURE__ */ e("p", { className: "sd-admin__note", children: N.log })
    ] }),
    /* @__PURE__ */ s(Te, { open: (t == null ? void 0 : t.kind) === "invite", title: "Invite someone", onClose: () => b(null), onSubmit: ee, children: [
      /* @__PURE__ */ s("div", { className: "sd-field", children: [
        /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: `${U}-em`, children: "Work address" }),
        /* @__PURE__ */ e("input", { id: `${U}-em`, className: "sd-input", "data-autofocus": "", value: K.email, placeholder: "reviewer-3@example.org", "aria-invalid": K.tried && !L ? !0 : void 0, "aria-describedby": K.tried && !L ? `${U}-em-m` : void 0, onChange: (i) => z({ ...K, email: i.target.value }) }),
        K.tried && !L && /* @__PURE__ */ e("p", { className: "sd-field__error", id: `${U}-em-m`, children: K.email.trim() ? "This address is missing a part. Check the part after @." : "Enter a work address, for example reviewer-3@example.org." })
      ] }),
      /* @__PURE__ */ s("fieldset", { className: "sd-users__roles", children: [
        /* @__PURE__ */ e("legend", { className: "sd-admin__lab", children: "Role · what they will be able to do" }),
        ["reader", "res", "ed", "rev", "data", "eng", "owner"].map((i) => /* @__PURE__ */ s("div", { className: "sd-check", children: [
          /* @__PURE__ */ e("input", { type: "radio", className: "sd-check__box sd-radio", id: `${U}-r-${i}`, name: `${U}-role`, checked: K.role === i, onChange: () => z({ ...K, role: i }) }),
          /* @__PURE__ */ s("label", { className: "sd-check__label", htmlFor: `${U}-r-${i}`, children: [
            /* @__PURE__ */ e("b", { children: Q[i] }),
            " · ",
            Le[i]
          ] })
        ] }, i)),
        K.tried && !K.role && /* @__PURE__ */ e("p", { className: "sd-field__error", children: "Pick a role. It decides what they see on their first day." })
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-dialog__actions", children: [
        /* @__PURE__ */ e($, { variant: "secondary", type: "button", onClick: () => b(null), children: "Keep the list as it is" }),
        /* @__PURE__ */ e($, { type: "submit", children: K.role ? `Send invite as ${Q[K.role]}` : "Send invite" })
      ] })
    ] })
  ] });
}
const ss = { ...m.connectorStates, awaiting: "Waiting for a second role" };
function Ls({ connectors: n, findings: l, viewerRole: r, onTest: k, onStatus: f, readerDays: T = 7, className: M, drawn: v = !1 }) {
  var o;
  const [p, x] = R(((o = n[0]) == null ? void 0 : o.id) ?? ""), [y, I] = R(null), [B, D] = R(null), [A, t] = R(""), [b, j] = R(""), [G, W] = R(""), [P, q] = R(""), F = (d) => n.find((w) => w.id === d), K = (d) => l.filter((w) => w.by.includes(d)), z = F(y), S = F(B), V = async () => {
    if (!z || b === "run") return;
    j("run");
    const d = await k(z.id, A);
    j(d.ok ? "ok" : "no"), W(d.text);
  }, U = () => {
    !z || b !== "ok" || (z.writes ? (f(z.id, "awaiting", r), q(`${z.name} waits for a second role to approve. ${m.secondRole}`)) : (f(z.id, "on", r), q(`${z.name} is connected. Findings that lean on it lose their “Check due” note once it reads.`)), I(null), j(""));
  }, h = Math.max(n.length, l.length), g = v ? 38 : 76, c = v ? 90 : 64;
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-conn", v && "sd-conn--drawn", M), "aria-label": "Connectors", children: [
    /* @__PURE__ */ e("ul", { className: "sd-conn__cards", children: n.map((d) => {
      const w = K(d.id).length, O = d.status === "awaiting" && d.requestedBy !== r;
      return /* @__PURE__ */ s("li", { className: C("sd-ccard", p === d.id && "is-picked", `is-${d.status}`), onFocus: () => x(d.id), onMouseEnter: () => x(d.id), children: [
        /* @__PURE__ */ s("div", { className: "sd-ccard__head", children: [
          /* @__PURE__ */ e("span", { className: "sd-disc", children: /* @__PURE__ */ e(Y, { name: d.icon }) }),
          /* @__PURE__ */ s("h3", { className: "sd-ccard__name", children: [
            d.name,
            /* @__PURE__ */ e("span", { children: d.kind })
          ] }),
          /* @__PURE__ */ e("span", { className: `sd-cst is-${d.status}`, children: ss[d.status] })
        ] }),
        /* @__PURE__ */ s("dl", { className: "sd-ccard__dl", children: [
          /* @__PURE__ */ e("dt", { children: "Reads" }),
          /* @__PURE__ */ e("dd", { children: d.reads }),
          /* @__PURE__ */ e("dt", { children: "Writes" }),
          /* @__PURE__ */ e("dd", { children: d.writes ?? "Nothing" })
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-admin__note", children: v ? `Last sync ${d.lastSync} · owner: ${d.owner}` : `Last sync ${d.lastSync} · looked after by ${d.owner}` }),
        d.status === "attention" && d.problem && /* @__PURE__ */ s("p", { className: "sd-ccard__prob", children: [
          d.problem,
          (d.attentionDays ?? 0) >= T ? " Readers now see “Check due”." : ""
        ] }),
        d.status === "awaiting" && /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
          "Asked by ",
          d.requestedBy,
          ". ",
          O ? "You can approve it." : "Another role must approve it."
        ] }),
        /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
          d.status === "awaiting" ? O && /* @__PURE__ */ e($, { size: "sm", onClick: () => {
            f(d.id, "on", r), q(`${r} approved ${d.name}. It is connected. Logged.`);
          }, children: "Approve turning it on" }) : /* @__PURE__ */ e($, { size: "sm", variant: d.status === "on" ? "secondary" : "primary", onClick: () => {
            x(d.id), I(d.id), t(d.wheres[0] ?? ""), j("");
          }, children: d.status === "on" ? "Test" : d.status === "attention" ? "Fix connection" : "Connect" }),
          d.status !== "off" && /* @__PURE__ */ e($, { size: "sm", variant: v ? "quiet" : "secondary", "aria-label": `Turn off ${d.name}`, onClick: () => D(d.id), children: "Turn off" }),
          v && /* @__PURE__ */ e("p", { className: "sd-admin__note sd-ccard__feeds", children: w ? `Feeds ${ie(w, "finding", "findings")}` : "Feeds no findings" })
        ] }),
        !v && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: w ? `Feeds ${ie(w, "finding", "findings")}` : "Feeds no findings" })
      ] }, d.id);
    }) }),
    /* @__PURE__ */ s("div", { className: "sd-conn__map", children: [
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "What leans on what · solid: connected · dashed: off or needs attention" }),
      /* @__PURE__ */ s("div", { className: "sd-conn__grid", role: "img", "aria-label": `Which findings lean on which source. ${l.map((d) => `${d.title}: ${d.by.map((w) => {
        var O;
        return (O = F(w)) == null ? void 0 : O.name;
      }).join(" and ")}${d.by.some((w) => {
        var O;
        return ((O = F(w)) == null ? void 0 : O.status) !== "on";
      }) ? ", check due" : ""}`).join(". ")}.`, children: [
        /* @__PURE__ */ e("ul", { className: "sd-conn__col", children: n.map((d) => /* @__PURE__ */ e("li", { className: C(p === d.id && "is-picked"), children: d.name }, d.id)) }),
        /* @__PURE__ */ e("svg", { className: "sd-conn__links", width: c, height: h * g, viewBox: `0 0 ${c} ${h * g}`, "aria-hidden": "true", children: l.flatMap((d, w) => d.by.map((O) => {
          var a;
          const X = n.findIndex((_) => _.id === O) * g + g / 2, se = w * g + g / 2;
          return /* @__PURE__ */ e("path", { d: `M0 ${X} C${c / 2} ${X} ${c / 2} ${se} ${c} ${se}`, className: C("sd-conn__link", p === O && "is-picked", ((a = F(O)) == null ? void 0 : a.status) !== "on" && "is-dash") }, `${O}-${w}`);
        })) }),
        /* @__PURE__ */ e("ul", { className: "sd-conn__col", children: l.map((d) => /* @__PURE__ */ s("li", { className: C(d.by.includes(p) && "is-picked"), children: [
          /* @__PURE__ */ e("span", { className: "sd-conn__t", children: d.title }),
          d.by.some((w) => {
            var O;
            return ((O = F(w)) == null ? void 0 : O.status) !== "on";
          }) && /* @__PURE__ */ e("span", { className: "sd-conn__due", children: "Check due" })
        ] }, d.title)) })
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-admin__note", children: m.checkDueReaders(T) }),
      /* @__PURE__ */ e("p", { className: "sd-admin__msg", role: "status", children: P })
    ] }),
    /* @__PURE__ */ e(Ie, { open: !!z, onClose: () => {
      I(null), j("");
    }, title: z ? `${z.status === "on" ? "Test" : z.status === "attention" ? "Fix" : "Connect"} ${z.name}` : "", closeLabel: "Close the panel", children: z && /* @__PURE__ */ s(ne, { children: [
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "1 · What it asks for, in plain words" }),
      /* @__PURE__ */ s("ul", { className: "sd-conn__can", children: [
        z.can.map((d) => /* @__PURE__ */ s("li", { children: [
          /* @__PURE__ */ e(Y, { name: "check", size: 16 }),
          d
        ] }, d)),
        z.cannot.map((d) => /* @__PURE__ */ s("li", { className: "is-not", children: [
          /* @__PURE__ */ e(Y, { name: "close", size: 16 }),
          "Can’t: ",
          d
        ] }, d))
      ] }),
      z.writes && /* @__PURE__ */ e("p", { className: "sd-admin__note", children: m.secondRole }),
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "2 · Where" }),
      /* @__PURE__ */ e(ke, { label: z.whereLabel, value: A, onChange: (d) => {
        t(d.target.value), j("");
      }, options: z.wheres.map((d) => ({ value: d, label: d })) }),
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "3 · Test before it goes on" }),
      /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
        /* @__PURE__ */ e($, { variant: "secondary", busy: b === "run", onClick: V, children: b === "run" ? "Testing…" : b ? "Test again" : "Test connection" }),
        /* @__PURE__ */ e("span", { className: "sd-admin__note", children: "One read, nothing saved" })
      ] }),
      /* @__PURE__ */ e("p", { className: C("sd-conn__res", b && `is-${b}`), role: "status", children: b === "run" ? `Testing: one read from ${A}…` : b ? `${b === "ok" ? "Passed." : "Did not pass."} ${G}` : "" }),
      /* @__PURE__ */ s("div", { className: "sd-dialog__actions", children: [
        /* @__PURE__ */ e($, { variant: "secondary", onClick: () => {
          I(null), j("");
        }, children: "Leave it as it is" }),
        /* @__PURE__ */ e($, { disabled: b !== "ok", onClick: U, children: z.writes ? "Ask a second role to approve" : z.status === "on" ? "Keep it on" : `Turn on ${z.name}` })
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-admin__note", children: b === "ok" ? "Logged as “turned on a connector”, with the role." : "Turns on after a passing test." })
    ] }) }),
    S && /* @__PURE__ */ s(
      ce,
      {
        open: !0,
        title: `Turn off ${S.name}?`,
        keepLabel: "Keep it connected",
        confirmLabel: `Turn off ${S.name}`,
        tone: "destructive",
        onKeep: () => D(null),
        onConfirm: () => {
          const d = K(S.id).length;
          f(S.id, "off", r), D(null), q(`${S.name} is off. ${d ? `${ie(d, "finding now shows", "findings now show")} “Check due”; none are hidden.` : "No findings changed."}`);
        },
        children: [
          /* @__PURE__ */ e("p", { children: K(S.id).length ? `${ie(K(S.id).length, "finding leans", "findings lean")} on it. They stay published with their figures, and each gets a “Check due” note until a source reads again:` : `No findings lean on it.${S.writes ? ` It stops: ${S.writes.toLowerCase()}.` : ""}` }),
          K(S.id).length > 0 && /* @__PURE__ */ e(we, { lines: K(S.id).map((d) => d.title) }),
          /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Logged as “turned off a connector”. Turning it back on needs a new test." })
        ]
      }
    )
  ] });
}
const re = [0, 1, 5, 30, 120, 360];
function Es({ endpoints: n, log: l, viewerRole: r, onRetry: k, onRotate: f, onEndGrace: T, onTest: M, defaultPick: v, timelineWidth: p = 400, keyLine: x = !0, phoneTries: y = !0, drawn: I = !1, sideAfter: B, className: D }) {
  var le;
  const [A, t] = R(v ?? ((le = n[0]) == null ? void 0 : le.id) ?? ""), [b, j] = R(!1), [G, W] = R(!1), [P, q] = R("24h"), [F, K] = R(null), [z, S] = R(!1), [V, U] = R(!1), [h, g] = R(null), c = r === Ae, o = n.find((i) => i.id === A) ?? n[0];
  if (!o) return /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "No endpoints yet." });
  const d = (i) => i.tries[i.tries.length - 1] === "ok" ? { w: "Delivered", c: "ok", when: `Delivered ${i.at[i.tries.length - 1]}, try ${i.tries.length}` } : i.tries.length >= re.length ? { w: "Gave up", c: "fail", when: `${re.length} tries failed · kept 7 days` } : { w: "Retrying", c: "retry", when: `Try ${i.tries.length + 1} of ${re.length} at ${i.at[i.tries.length]}` }, w = (i) => {
    var Z;
    if (i.key !== "ArrowDown" && i.key !== "ArrowUp") return;
    i.preventDefault();
    const u = n.findIndex((J) => J.id === o.id), E = i.key === "ArrowDown" ? Math.min(n.length - 1, u + 1) : Math.max(0, u - 1);
    t(n[E].id), (Z = i.currentTarget.querySelectorAll("button")[E]) == null || Z.focus();
  }, O = b ? 30 : 420, H = p, X = 16, se = H >= 560, a = (i) => X + Math.min(i, O) / O * H, _ = b ? [0, 5, 10, 15, 20, 25, 30] : [0, 1, 2, 3, 4, 5, 6, 7].map((i) => i * 60), L = o.tries.length, N = o.tries[L - 1] === "ok", ae = !N && L >= re.length, ee = N ? `Delivered on try ${L}. Later tries are not needed.` : ae ? `Gave up after ${re.length} tries over 6 hours. The delivery is kept for 7 days.` : `Next: try ${L + 1} at ${o.at[L]}, ${re[L] - re[L - 1]} min after the last.`, de = (i) => i < L ? o.tries[i] === "ok" ? "delivered" : "failed" : N ? "not needed" : `due ${o.at[i]}`, he = d(o);
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-hooks", I && "sd-hooks--drawn", D), "aria-label": "Webhooks", children: [
    /* @__PURE__ */ s("div", { className: "sd-hooks__list", children: [
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Endpoints · example addresses" }),
      /* @__PURE__ */ e("ul", { onKeyDown: w, children: n.map((i) => {
        const u = d(i);
        return /* @__PURE__ */ e("li", { children: /* @__PURE__ */ s("button", { type: "button", className: "sd-ep", "aria-pressed": i.id === o.id, onClick: () => {
          t(i.id), g(null);
        }, children: [
          /* @__PURE__ */ e("span", { className: "sd-ep__url", children: i.url }),
          /* @__PURE__ */ e("span", { className: `sd-hst is-${u.c}`, children: u.w }),
          I ? /* @__PURE__ */ s(ne, { children: [
            /* @__PURE__ */ e("span", { className: "sd-ep__evs", children: i.events.map((E) => /* @__PURE__ */ e("span", { className: "sd-ep__ev", children: E }, E)) }),
            /* @__PURE__ */ e("span", { className: "sd-ep__when", children: u.when })
          ] }) : /* @__PURE__ */ s("span", { className: "sd-ep__meta", children: [
            i.events.join(" · "),
            " · ",
            u.when
          ] })
        ] }) }, i.id);
      }) }),
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        m.signedNote,
        " Up and Down move between endpoints."
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-hooks__main", children: [
      /* @__PURE__ */ s("div", { className: "sd-admin__head", children: [
        /* @__PURE__ */ s("span", { className: "sd-admin__lab", children: [
          "Retries for this endpoint · ",
          b ? "first 30 minutes" : "drawn to true time",
          " · ",
          /* @__PURE__ */ e("span", { className: `sd-hst is-${he.c}`, children: he.w })
        ] }),
        /* @__PURE__ */ e(Ke, { label: "Time scale", value: b ? "zoom" : "full", options: [{ value: "full", label: "Full 7 hours" }, { value: "zoom", label: "First 30 minutes" }], onChange: (i) => j(i === "zoom") })
      ] }),
      /* @__PURE__ */ e("div", { className: "sd-admin__scroll sd-hooks__tl", role: "group", "aria-label": "Retry timeline", tabIndex: 0, children: /* @__PURE__ */ s("svg", { width: H + X * 2, height: "104", viewBox: `0 0 ${H + X * 2} 104`, role: "img", "aria-label": `Retry schedule: tries at 0, 1, 5 and 30 minutes, then 2 and 6 hours. ${o.tries.map((i, u) => `try ${u + 1} ${i === "ok" ? "delivered" : "failed"}`).join(", ")}.`, children: [
        /* @__PURE__ */ e("line", { className: "sd-hooks__axis", x1: X, x2: X + H, y1: "68", y2: "68" }),
        _.map((i) => /* @__PURE__ */ s("g", { children: [
          /* @__PURE__ */ e("line", { className: "sd-hooks__tick", x1: a(i), x2: a(i), y1: "64", y2: "72" }),
          /* @__PURE__ */ e("text", { className: "sd-hooks__tx", x: a(i), y: "92", textAnchor: i === 0 ? "start" : i === O ? "end" : "middle", children: i === 0 ? "first try" : b ? `${i} min` : `${i / 60} h` })
        ] }, i)),
        re.map((i, u) => {
          if (b && i > 30) return null;
          const E = b ? 68 : u < 3 ? [68, 54, 40][u] : 68, Z = `Try ${u + 1}${u < L ? o.tries[u] === "ok" ? " ok" : " failed" : N ? " not needed" : ` at ${o.at[u]}`}`, J = se && (b || u >= 4);
          return /* @__PURE__ */ s("g", { children: [
            /* @__PURE__ */ e("circle", { cx: a(i), cy: E, r: "7", className: C("sd-hooks__mk", u < L ? o.tries[u] === "ok" ? "is-ok" : "is-fail" : N ? "is-skip" : "is-due"), children: /* @__PURE__ */ s("title", { children: [
              "Try ",
              u + 1,
              ": ",
              de(u)
            ] }) }),
            J && /* @__PURE__ */ e("text", { className: "sd-hooks__tl-l", x: a(i), y: b ? E - 14 - u % 2 * 14 : E - 12, textAnchor: b ? u === 0 ? "start" : u === 3 ? "end" : "middle" : u === 5 ? "end" : "middle", children: Z })
          ] }, u);
        }),
        se && !b && /* @__PURE__ */ s("g", { children: [
          /* @__PURE__ */ e("path", { className: "sd-hooks__clump", d: `M${X - 4} 30v-6h52v6` }),
          /* @__PURE__ */ e("text", { className: "sd-hooks__tl-l", x: X + 56, y: "28", children: "Tries 1–4 all fall in the first 30 minutes. At true time they nearly touch." })
        ] })
      ] }) }),
      /* @__PURE__ */ e("ol", { className: C("sd-hooks__tries", !y && "is-off"), children: re.map((i, u) => /* @__PURE__ */ s("li", { children: [
        "Try ",
        u + 1,
        " · ",
        o.at[u],
        " · ",
        de(u)
      ] }, u)) }),
      /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
        ee,
        x && " Key: filled dot delivered · outlined wash failed · dashed ring scheduled · faint ring not needed."
      ] }),
      !N && /* @__PURE__ */ e($, { size: "sm", variant: "secondary", onClick: () => k(o.id), children: ae ? "Resend now" : `Run try ${L + 1} now` }),
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Delivery log · newest first · plain words" }),
      /* @__PURE__ */ e("div", { className: "sd-admin__scroll", role: "group", "aria-label": "Delivery log", tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-atable", children: [
        /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
          /* @__PURE__ */ e("th", { scope: "col", children: "When" }),
          /* @__PURE__ */ e("th", { scope: "col", children: "Event · try" }),
          /* @__PURE__ */ e("th", { scope: "col", children: "What happened" })
        ] }) }),
        /* @__PURE__ */ e("tbody", { children: (l[o.id] ?? []).map((i, u) => /* @__PURE__ */ s("tr", { children: [
          /* @__PURE__ */ e("td", { children: i.time }),
          /* @__PURE__ */ e("td", { children: i.event }),
          /* @__PURE__ */ e("td", { className: C(!i.ok && "sd-hooks__no"), children: i.result })
        ] }, u)) })
      ] }) })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-hooks__side", children: [
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Signing secret · this endpoint" }),
      /* @__PURE__ */ s("div", { className: "sd-hooks__sec", children: [
        /* @__PURE__ */ s("div", { className: "sd-admin__acts", children: [
          /* @__PURE__ */ e(fe, { prefix: "whsec_example_", last4: o.secretLast4 }),
          c ? /* @__PURE__ */ e($, { size: "sm", variant: "secondary", onClick: () => {
            q("24h"), W(!0);
          }, children: "Rotate" }) : /* @__PURE__ */ s("span", { className: "sd-admin__note", children: [
            "Rotate: ",
            m.ownerOnly
          ] })
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Shown as the last 4 characters only, always the same width. The full secret is never shown again after it is made." }),
        o.grace && /* @__PURE__ */ s("div", { className: "sd-hooks__grace", children: [
          /* @__PURE__ */ s("p", { children: [
            /* @__PURE__ */ e(fe, { prefix: "whsec_example_", last4: o.grace.oldLast4 }),
            " Old · still accepted"
          ] }),
          /* @__PURE__ */ s("svg", { width: "100%", height: "12", "aria-hidden": "true", children: [
            /* @__PURE__ */ e("rect", { className: "sd-hooks__gtrack", width: "100%", height: "12" }),
            /* @__PURE__ */ e("rect", { className: "sd-hooks__gbar", width: `${o.grace.hours / 168 * 100}%`, height: "12" })
          ] }),
          /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
            "Old secret accepted until ",
            o.grace.until,
            ". Bar: grace on a 7-day scale."
          ] }),
          c && /* @__PURE__ */ e($, { size: "sm", variant: "secondary", onClick: () => T(o.id), children: "End it now" })
        ] })
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Test delivery" }),
      /* @__PURE__ */ s("div", { className: "sd-hooks__tst", children: [
        /* @__PURE__ */ e($, { size: "sm", variant: "secondary", busy: (h == null ? void 0 : h.id) === o.id && h.state === "run", onClick: async () => {
          g({ id: o.id, state: "run", text: "" });
          const i = await M(o.id);
          g({ id: o.id, state: i.ok ? "ok" : "no", text: i.text });
        }, children: (h == null ? void 0 : h.id) === o.id && h.state === "run" ? "Sending…" : "Send a test delivery" }),
        /* @__PURE__ */ e("p", { className: "sd-admin__msg", role: "status", children: (h == null ? void 0 : h.id) === o.id ? h.state === "run" ? "Sending one test event…" : h.text : "Sends a “test” event, marked as a test, to this endpoint." })
      ] }),
      B
    ] }),
    /* @__PURE__ */ s(
      ce,
      {
        open: G,
        title: `Rotate the signing secret for ${o.url.replace(/^https:\/\//, "")}?`,
        keepLabel: "Keep the current secret",
        confirmLabel: `Rotate, keep the old one ${Se.find((i) => i.value === P).label}`,
        tone: "primary",
        onKeep: () => W(!1),
        onConfirm: () => {
          const i = f(o.id, P);
          W(!1), S(!1), U(!1), K(i);
        },
        children: [
          /* @__PURE__ */ e("p", { children: "A new secret signs every delivery from now on. During the grace period we send both signatures, so the other side has time to switch. After it, the old secret stops working." }),
          /* @__PURE__ */ e(Ue, { value: P, onChange: q, name: `grace-${o.id}` }),
          /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "The new secret is shown once, to the Owner, right after this. Logged as “Owner rotated a signing secret”." })
        ]
      }
    ),
    /* @__PURE__ */ e(
      qe,
      {
        open: !!F,
        body: /* @__PURE__ */ s("p", { children: [
          "The new signing secret for ",
          o.url.replace(/^https:\/\//, ""),
          ". Both secrets are accepted during the grace period."
        ] }),
        prefix: "whsec_example_",
        last4: F ?? "",
        onCopy: () => U(!0),
        copied: V,
        stored: z,
        onStoredChange: S,
        onDone: () => K(null)
      }
    )
  ] });
}
function ue(n) {
  if (n === 0.5) return "6 months";
  const l = Math.floor(n), r = l === 1 ? "1 year" : `${l} years`;
  return n % 1 ? `${r} 6 months` : r;
}
function Ms({ kinds: n, runs: l, holds: r, viewerRole: k, onSave: f, onHold: T, className: M }) {
  var U, h, g;
  const [v, p] = R(null), [x, y] = R(((U = l[0]) == null ? void 0 : U.value) ?? ""), [I, B] = R(!1), D = te(void 0, "ret"), A = k === Ae, t = v ?? Object.fromEntries(n.map((c) => [c.id, c.years])), b = ((h = l.find((c) => c.value === x)) == null ? void 0 : h.ahead) ?? 0, j = ((g = l.find((c) => c.value === x)) == null ? void 0 : g.label) ?? "", G = 330, W = (c) => Math.min(c, 5) / 5 * G, P = n.filter((c) => t[c.id] !== c.years).map((c) => `${c.name}: ${ue(c.years)} → ${ue(t[c.id])}`);
  let q = 0, F = 0;
  const K = n.map((c) => {
    const o = r.includes(c.id), d = c.items.filter((w) => w + b > t[c.id]).length;
    return o ? F += d : q += d, { k: c, h: o, past: d };
  }), z = () => {
    P.length && A && B(!0);
  }, S = (c) => {
    Oe(c) === "save" && (c.preventDefault(), z());
  }, V = (c, o) => {
    const d = Math.max(c.min, Math.min(5, t[c.id] + o * 0.5));
    d !== t[c.id] && p({ ...t, [c.id]: d });
  };
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-ret", M), "aria-label": "Data retention", onKeyDown: S, children: [
    /* @__PURE__ */ e("div", { className: "sd-admin__scroll", role: "group", "aria-label": "Keeping periods", tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-atable sd-ret__table", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: "Kind · counted from" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Kept · 0 to 5 years · one dot per example item" }),
        /* @__PURE__ */ s("th", { scope: "col", children: [
          "Change · ",
          m.ownerOnly
        ] }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Status" })
      ] }) }),
      /* @__PURE__ */ e("tbody", { children: K.map(({ k: c, h: o, past: d }) => {
        const w = t[c.id];
        return /* @__PURE__ */ s("tr", { className: C(w !== c.years && "is-dirty"), children: [
          /* @__PURE__ */ s("th", { scope: "row", children: [
            /* @__PURE__ */ e("b", { children: c.name }),
            /* @__PURE__ */ e("span", { className: "sd-users__sub", children: c.basis })
          ] }),
          /* @__PURE__ */ s("td", { children: [
            /* @__PURE__ */ s("svg", { width: G + 4, height: "30", viewBox: `0 0 ${G + 4} 30`, role: "img", "aria-label": `${c.name}: kept ${ue(w)}, ${c.agreed && w === c.years ? m.agreed(c.agreed) : "Our proposal"}. ${c.items.length} example items; ${o ? `${d} past their time but held` : `${d} would be removed on ${j}`}.`, children: [
              /* @__PURE__ */ e("rect", { className: "sd-ret__track", x: "0", y: "8", width: G, height: "14" }),
              /* @__PURE__ */ e("rect", { className: C("sd-ret__bar", o && "is-held"), x: "0", y: "8", width: W(w), height: "14" }),
              /* @__PURE__ */ e("line", { className: C("sd-ret__end", c.agreed && w === c.years ? "is-agreed" : "is-proposal"), x1: W(w), x2: W(w), y1: "4", y2: "26" }),
              c.items.map((O, H) => /* @__PURE__ */ e("circle", { cx: Math.min(W(O + b), G), cy: "15", r: "3.5", className: C("sd-ret__dot", O + b > w && (o ? "is-held" : "is-gone")) }, H))
            ] }),
            /* @__PURE__ */ e("span", { className: "sd-ret__len", children: ue(w) })
          ] }),
          /* @__PURE__ */ e("td", { className: "sd-ret__step", children: A ? /* @__PURE__ */ s(ne, { children: [
            /* @__PURE__ */ e($, { size: "sm", variant: "secondary", "aria-label": `Keep ${c.name.toLowerCase()} 6 months less`, disabled: w <= c.min, onClick: () => V(c, -1), children: "−" }),
            /* @__PURE__ */ e($, { size: "sm", variant: "secondary", "aria-label": `Keep ${c.name.toLowerCase()} 6 months more`, disabled: w >= 5, onClick: () => V(c, 1), children: "+" })
          ] }) : /* @__PURE__ */ e("span", { className: "sd-admin__note", children: m.ownerOnly }) }),
          /* @__PURE__ */ s("td", { children: [
            w !== c.years ? /* @__PURE__ */ s("span", { className: "sd-admin__note", children: [
              "was ",
              ue(c.years)
            ] }) : /* @__PURE__ */ e(Fe, { agreed: c.agreed }),
            /* @__PURE__ */ e("span", { className: "sd-users__sub", children: o ? "held" : d ? `${d} would go` : "none due" })
          ] })
        ] }, c.id);
      }) })
    ] }) }),
    /* @__PURE__ */ s("p", { className: "sd-admin__note", children: [
      "Dots: filled kept · outlined would be removed on ",
      j,
      " · grey past its time but held. Solid bar end: agreed; dashed: Our proposal."
    ] }),
    P.length > 0 && A && /* @__PURE__ */ s("div", { className: "sd-ret__save", role: "status", children: [
      /* @__PURE__ */ s("span", { children: [
        ie(P.length, "change", "changes"),
        " not saved. ",
        m.nothingRemovedUntilSave
      ] }),
      /* @__PURE__ */ e($, { variant: "secondary", size: "sm", onClick: () => p(null), children: "Undo changes" }),
      /* @__PURE__ */ s($, { size: "sm", onClick: z, children: [
        "Save ",
        ie(P.length, "change", "changes")
      ] })
    ] }),
    /* @__PURE__ */ s("div", { className: "sd-ret__lower", children: [
      /* @__PURE__ */ s("div", { children: [
        /* @__PURE__ */ e(ke, { label: "Removal run", value: x, onChange: (c) => y(c.target.value), options: l.map((c) => ({ value: c.value, label: c.label })) }),
        /* @__PURE__ */ s("p", { className: "sd-ret__preview", "aria-live": "polite", children: [
          /* @__PURE__ */ s("b", { children: [
            ie(q, "item", "items"),
            " would be removed on ",
            j,
            "."
          ] }),
          " ",
          F ? `${F} more are past their time but held. ` : "",
          "Counts are example items, drawn as the dots above."
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "What happens at expiry, plainly" }),
        /* @__PURE__ */ e("ul", { className: "sd-admin__log", children: n.map((c) => /* @__PURE__ */ s("li", { children: [
          /* @__PURE__ */ s("b", { children: [
            c.name,
            ":"
          ] }),
          " after ",
          ue(t[c.id]),
          ", ",
          c.expiry
        ] }, c.id)) })
      ] }),
      /* @__PURE__ */ s("fieldset", { className: "sd-ret__holds", children: [
        /* @__PURE__ */ s("legend", { className: "sd-admin__lab", children: [
          "Legal hold · ",
          m.ownerOnly
        ] }),
        n.map((c) => /* @__PURE__ */ s("div", { className: "sd-check", children: [
          /* @__PURE__ */ e("input", { type: "checkbox", className: "sd-check__box", id: `${D}-hold-${c.id}`, checked: r.includes(c.id), disabled: !A, onChange: (o) => T(o.target.checked ? [...r, c.id] : r.filter((d) => d !== c.id)) }),
          /* @__PURE__ */ s("label", { className: "sd-check__label", htmlFor: `${D}-hold-${c.id}`, children: [
            c.name,
            r.includes(c.id) ? " · Held" : ""
          ] })
        ] }, c.id)),
        /* @__PURE__ */ e("p", { className: "sd-admin__note", children: n.some((c) => r.includes(c.id)) ? `On hold: ${n.filter((c) => r.includes(c.id)).map((c) => c.name.toLowerCase()).join(", ")}. Nothing of these kinds is removed, whatever its age. Placing or lifting a hold is logged.` : "No hold. Placing one is Owner only and logged." })
      ] })
    ] }),
    /* @__PURE__ */ s(
      ce,
      {
        open: I,
        title: `Save ${ie(P.length, "change", "changes")} to keeping periods?`,
        keepLabel: "Keep editing",
        confirmLabel: `Save ${ie(P.length, "change", "changes")}`,
        tone: "primary",
        onKeep: () => B(!1),
        onConfirm: () => {
          f(t, P), p(null), B(!1);
        },
        children: [
          /* @__PURE__ */ e(we, { lines: P }),
          /* @__PURE__ */ s("p", { children: [
            "With these, ",
            ie(q, "item", "items"),
            " (example) would be removed on ",
            j,
            "."
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Changed periods stay Our proposal until agreed. Logged as “Owner changed a keeping period”, with old and new values." })
        ]
      }
    )
  ] });
}
const as = "Owner", ns = (n, l, r) => `${n} ${n === 1 ? l : r}`, _e = [
  { name: "Read published", desc: "Sees what readers see." },
  { name: "Read drafts too", desc: "Also sees drafts, which readers never do." },
  { name: "Comment", desc: "Adds comments, signed “API key: <name>”." },
  { name: "Change status tags", desc: "Moves a finding’s tag. Logged each time." },
  { name: "Full access", desc: "Everything, people and keys too. Off for keys." }
], ve = { 30: "30 days", 90: "90 days", 365: "1 year" };
function Is({ keys: n, viewerRole: l, onCreate: r, onRotate: k, onRevoke: f, onCopy: T, audit: M, defaultPick: v, className: p }) {
  var se;
  const [x, y] = R(v ?? ((se = n[0]) == null ? void 0 : se.id) ?? ""), [I, B] = R(!1), [D, A] = R(null), [t, b] = R({ name: "", scope: 0, expiry: "90", tried: !1 }), [j, G] = R("24h"), [W, P] = R(null), [q, F] = R(!1), [K, z] = R(!1), [S, V] = R(""), U = te(void 0, "ak"), h = l === as, g = n.filter((a) => !a.revoked && a.idleDays >= 90), c = I ? g : n, o = n.find((a) => a.id === x) ?? n[0], d = (a) => /* @__PURE__ */ e("span", { className: "sd-ksteps", "aria-hidden": "true", children: [0, 1, 2, 3, 4].map((_) => /* @__PURE__ */ e("i", { className: C(_ <= a && "is-on") }, _)) }), w = (a) => a.revoked ? "Revoked" : a.idleDays >= 90 ? a.neverUsed ? `Never used · ${a.idleDays} days` : `Unused ${a.idleDays} days` : a.endsIn ? `Ends in ${a.endsIn}` : "", O = (a) => {
    var ae;
    if (a.key !== "ArrowDown" && a.key !== "ArrowUp") return;
    const _ = c.map((ee) => ee.id), L = _.indexOf(x), N = a.key === "ArrowDown" ? Math.min(_.length - 1, L + 1) : Math.max(0, L - 1);
    a.preventDefault(), y(_[N]), (ae = a.currentTarget.querySelectorAll("button[data-key]")[N]) == null || ae.focus();
  }, H = (a, _) => {
    F(!1), z(!1), P({ last4: a, body: _ });
  }, X = () => {
    if (!t.name.trim()) {
      b({ ...t, tried: !0 });
      return;
    }
    const a = r({ name: t.name.trim(), scope: t.scope, expiry: t.expiry });
    A(null), H(a, `“${t.name.trim()}” · ${_e[t.scope].name} · ends after ${ve[t.expiry]}. Once you close this box, only the last 4 characters can be shown.`);
  };
  return /* @__PURE__ */ s("div", { role: "group", className: C("sd-apikeys", p), "aria-label": "API keys", children: [
    /* @__PURE__ */ s("div", { className: "sd-apikeys__bar", children: [
      h ? /* @__PURE__ */ e($, { icon: /* @__PURE__ */ e(Y, { name: "plus" }), onClick: () => {
        b({ name: "", scope: 0, expiry: "90", tried: !1 }), A("create");
      }, children: "Create a key" }) : /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Making, rotating and revoking keys is Owner only." }),
      g.length > 0 && /* @__PURE__ */ s("div", { className: "sd-apikeys__flag", children: [
        /* @__PURE__ */ e(Y, { name: "clock", size: 18 }),
        /* @__PURE__ */ s("span", { children: [
          ns(g.length, "key has", "keys have"),
          " not been used for over 90 days. Flagged keys are never removed on their own."
        ] }),
        /* @__PURE__ */ e($, { size: "sm", variant: "secondary", "aria-pressed": I, onClick: () => {
          B(!I), !I && g[0] && y(g[0].id);
        }, children: I ? "Show all keys" : `Show only these (${g.length})` })
      ] })
    ] }),
    o && h && /* @__PURE__ */ s("div", { className: "sd-apikeys__picked", children: [
      /* @__PURE__ */ s("span", { children: [
        /* @__PURE__ */ e("b", { children: o.name }),
        " ",
        o.revoked ? "· revoked · nothing to do" : /* @__PURE__ */ s(ne, { children: [
          /* @__PURE__ */ e(fe, { prefix: "sk_example_", last4: o.last4 }),
          " · ",
          _e[o.scope].name
        ] })
      ] }),
      /* @__PURE__ */ e($, { size: "sm", variant: "secondary", disabled: !!o.revoked, onClick: () => {
        G("24h"), A("rotate");
      }, children: "Rotate" }),
      /* @__PURE__ */ e($, { size: "sm", variant: o.revoked ? "secondary" : "destructive", disabled: !!o.revoked, onClick: () => A("revoke"), children: "Revoke" })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-admin__scroll", role: "group", "aria-label": "Keys", tabIndex: 0, children: /* @__PURE__ */ s("table", { className: "sd-atable sd-apikeys__table", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ s("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: "Name · key" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Scope" }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Made" }),
        /* @__PURE__ */ s("th", { scope: "col", children: [
          "Last used · ",
          /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "┆" }),
          " 90 days"
        ] }),
        /* @__PURE__ */ e("th", { scope: "col", children: "Expires" })
      ] }) }),
      /* @__PURE__ */ e("tbody", { onKeyDown: O, children: c.map((a) => /* @__PURE__ */ s("tr", { className: C(x === a.id && "is-picked", a.revoked && "is-gone"), children: [
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ s("button", { type: "button", "data-key": "", className: "sd-apikeys__name", "aria-pressed": x === a.id, onClick: () => y(a.id), children: [
          /* @__PURE__ */ e("b", { children: a.name }),
          /* @__PURE__ */ e(fe, { prefix: "sk_example_", last4: a.last4 })
        ] }) }),
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ s("span", { className: "sd-kscope", children: [
          d(a.scope),
          /* @__PURE__ */ e("span", { children: _e[a.scope].name })
        ] }) }),
        /* @__PURE__ */ e("td", { children: a.made }),
        /* @__PURE__ */ s("td", { children: [
          /* @__PURE__ */ e("span", { className: "sd-apikeys__used", children: a.neverUsed ? "Never" : a.lastUsed }),
          /* @__PURE__ */ s("svg", { className: "sd-apikeys__idle", width: "120", height: "14", viewBox: "0 0 120 14", role: "img", "aria-label": a.neverUsed ? `Never used; made ${a.idleDays} days ago${a.idleDays > 120 ? ", beyond the 120-day scale" : ""}` : `${a.idleDays} days since last use${a.idleDays > 120 ? ", beyond the 120-day scale" : ""}${a.idleDays >= 90 ? ", past the 90-day line" : ""}`, children: [
            /* @__PURE__ */ e("rect", { className: "sd-apikeys__itrack", width: "120", height: "14" }),
            /* @__PURE__ */ e("rect", { className: C("sd-apikeys__ibar", a.idleDays >= 90 && "is-over"), width: Math.min(a.idleDays, 120), height: "14" }),
            /* @__PURE__ */ e("line", { className: "sd-apikeys__i90", x1: "90", x2: "90", y1: "0", y2: "14" })
          ] }),
          a.idleDays > 120 && /* @__PURE__ */ e("span", { className: "sd-admin__note", children: " beyond scale" })
        ] }),
        /* @__PURE__ */ s("td", { children: [
          a.revoked ? `Ended ${a.revoked}` : a.expires,
          w(a) && /* @__PURE__ */ e("span", { className: C("sd-ktag", a.revoked ? "is-gone" : a.idleDays >= 90 ? "is-flag" : "is-soon"), children: w(a) })
        ] })
      ] }, a.id)) })
    ] }) }),
    /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Last used is drawn on a 0–120 day scale, one pixel a day, with the 90-day line." }),
    /* @__PURE__ */ e("p", { className: "sd-admin__msg", role: "status", children: S }),
    /* @__PURE__ */ e("p", { className: "sd-admin__lab", children: "Audit trail · keys only · newest first" }),
    /* @__PURE__ */ e("ul", { className: "sd-admin__log", children: M.slice(0, 6).map((a, _) => /* @__PURE__ */ s("li", { children: [
      /* @__PURE__ */ e("b", { children: a.time }),
      " ",
      a.what
    ] }, _)) }),
    /* @__PURE__ */ s(Te, { open: D === "create", title: "Create a key", onClose: () => A(null), onSubmit: X, children: [
      /* @__PURE__ */ s("div", { className: "sd-field", children: [
        /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: `${U}-n`, children: "Name · say what uses it" }),
        /* @__PURE__ */ e("input", { id: `${U}-n`, className: "sd-input", "data-autofocus": "", value: t.name, placeholder: "Monthly board pack export", "aria-invalid": t.tried && !t.name.trim() ? !0 : void 0, "aria-describedby": t.tried && !t.name.trim() ? `${U}-n-m` : void 0, onChange: (a) => b({ ...t, name: a.target.value }) }),
        t.tried && !t.name.trim() && /* @__PURE__ */ e("p", { className: "sd-field__error", id: `${U}-n-m`, children: "Give the key a name, so the audit trail can say what used it." })
      ] }),
      /* @__PURE__ */ s("fieldset", { className: "sd-apikeys__scopes", children: [
        /* @__PURE__ */ e("legend", { className: "sd-admin__lab", children: "Scope · least access first" }),
        _e.map((a, _) => /* @__PURE__ */ s("div", { className: "sd-check", children: [
          /* @__PURE__ */ e("input", { type: "radio", className: "sd-check__box sd-radio", id: `${U}-s${_}`, name: `${U}-scope`, checked: t.scope === _, disabled: _ === 4, onChange: () => b({ ...t, scope: _ }) }),
          /* @__PURE__ */ s("label", { className: "sd-check__label", htmlFor: `${U}-s${_}`, children: [
            d(_),
            /* @__PURE__ */ e("b", { children: a.name }),
            " · ",
            a.desc
          ] })
        ] }, a.name))
      ] }),
      /* @__PURE__ */ s("fieldset", { className: "sd-apikeys__exp", children: [
        /* @__PURE__ */ e("legend", { className: "sd-admin__lab", children: "Ends after · no key lasts for ever" }),
        Object.keys(ve).map((a) => /* @__PURE__ */ s("div", { className: "sd-check", children: [
          /* @__PURE__ */ e("input", { type: "radio", className: "sd-check__box sd-radio", id: `${U}-e${a}`, name: `${U}-exp`, checked: t.expiry === a, onChange: () => b({ ...t, expiry: a }) }),
          /* @__PURE__ */ e("label", { className: "sd-check__label", htmlFor: `${U}-e${a}`, children: ve[a] })
        ] }, a))
      ] }),
      /* @__PURE__ */ s("div", { className: "sd-dialog__actions", children: [
        /* @__PURE__ */ e($, { type: "button", variant: "secondary", onClick: () => A(null), children: "Don’t make a key" }),
        /* @__PURE__ */ s($, { type: "submit", children: [
          "Make the key · ",
          _e[t.scope].name,
          " · ",
          ve[t.expiry]
        ] })
      ] })
    ] }),
    o && /* @__PURE__ */ s(
      ce,
      {
        open: D === "rotate",
        title: `Rotate “${o.name}”?`,
        keepLabel: "Keep the current key",
        confirmLabel: `Rotate “${o.name}”`,
        tone: "primary",
        onKeep: () => A(null),
        onConfirm: () => {
          const a = k(o.id, j);
          A(null), H(a, `This replaces “${o.name}”. The old key ending ${o.last4} keeps working for ${Se.find((_) => _.value === j).label}, then stops.`);
        },
        children: [
          /* @__PURE__ */ s("p", { children: [
            "A new key replaces it. The old key (ending ",
            o.last4,
            ") keeps working for the grace period so whatever uses it can switch, then stops. The scope and end date stay the same."
          ] }),
          /* @__PURE__ */ e(Ue, { value: j, onChange: G, name: `kgrace-${o.id}` }),
          /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Logged as “Owner rotated a key”, with both endings." })
        ]
      }
    ),
    o && /* @__PURE__ */ s(
      ce,
      {
        open: D === "revoke",
        title: `Revoke “${o.name}”?`,
        keepLabel: "Keep the key",
        confirmLabel: `Revoke “${o.name}”`,
        tone: "destructive",
        onKeep: () => A(null),
        onConfirm: () => {
          f(o.id), A(null), V(`“${o.name}” is revoked. Requests with it are now refused.`);
        },
        children: [
          /* @__PURE__ */ s("p", { children: [
            "Anything using it stops at once, and this can’t be undone. Last used: ",
            o.neverUsed ? "never" : o.lastUsed.toLowerCase(),
            ". It stays in the list as “Revoked” for 30 days, so the audit trail still makes sense."
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-admin__note", children: "Logged as “Owner revoked a key”." })
        ]
      }
    ),
    /* @__PURE__ */ e(
      qe,
      {
        open: !!W,
        body: /* @__PURE__ */ e("p", { children: W == null ? void 0 : W.body }),
        prefix: "sk_example_",
        last4: (W == null ? void 0 : W.last4) ?? "",
        onCopy: () => {
          T == null || T(), z(!0);
        },
        copied: K,
        stored: q,
        onStoredChange: F,
        onDone: () => P(null)
      }
    )
  ] });
}
const is = (n) => n.revoked ? "Revoked" : n.idleDays >= 90 ? `Unused ${n.idleDays} d` : n.endsIn ? `Ends in ${n.endsIn}` : "In use";
function Ks({ keys: n, max: l = n.length, className: r }) {
  return /* @__PURE__ */ s("section", { className: C("sd-kcards", r), "aria-label": `API keys (${n.length})`, children: [
    /* @__PURE__ */ e("p", { className: "sd-kcards__h", children: `API keys (${n.length})` }),
    n.slice(0, l).map((k) => /* @__PURE__ */ s("div", { className: "sd-kcards__c", children: [
      /* @__PURE__ */ e("b", { children: k.name }),
      /* @__PURE__ */ e("span", { className: C("sd-ktag", k.revoked ? "is-gone" : k.idleDays >= 90 ? "is-flag" : k.endsIn ? "is-soon" : "is-use"), children: is(k) }),
      /* @__PURE__ */ s("span", { className: "sd-kcards__m", children: [
        /* @__PURE__ */ e(fe, { prefix: "sk_example_", last4: k.last4 }),
        " · ",
        _e[k.scope].name
      ] })
    ] }, k.id))
  ] });
}
export {
  m as A,
  Ls as C,
  As as G,
  ve as K,
  fe as M,
  Fe as P,
  ye as R,
  Rs as S,
  Q as T,
  $s as U,
  Es as W,
  Pe as a,
  Ks as b,
  Is as c,
  Ts as d,
  es as e,
  _e as f,
  Ss as g,
  re as h,
  Le as i,
  Se as j,
  Re as k,
  Ms as l,
  qe as m,
  Cs as n,
  Os as o,
  Ne as p,
  ws as q,
  bs as r,
  ks as s,
  xs as t,
  Ds as u,
  Qe as v,
  ys as w,
  Ns as x,
  Ee as y,
  ue as z
};
//# sourceMappingURL=ApiKeys-DTX7lh6O.js.map
