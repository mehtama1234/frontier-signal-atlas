import { jsxs as t, jsx as e } from "react/jsx-runtime";
import { forwardRef as b, useState as u } from "react";
import { B as g } from "./Button-CeTM4X5b.js";
import { D as y } from "./Overlays2-KrhuzRLJ.js";
import { S as C, G as A } from "./Status-CWRjdk7G.js";
import "./words-TLrjDgDv.js";
import { I as B } from "./icons-CT_oB0DN.js";
import { c as o } from "./utils-DHSPp2Zo.js";
import { A as d, M as L } from "./ApiKeys-DTX7lh6O.js";
function S({ state: n }) {
  const i = n === "active" ? "check" : n === "revoked" ? "pause" : "clock";
  return /* @__PURE__ */ t("span", { className: o("sd-clg__state", `is-${n}`), children: [
    /* @__PURE__ */ e(B, { name: i, size: 14, strokeWidth: 2.4 }),
    d.consent.states[n]
  ] });
}
const $ = b(function({ title: i = d.consent.caption, grants: h, status: _ = "public", onRevoke: a, onGrant: m, containedDialog: f = !1, className: N }, k) {
  const s = d.consent, [l, r] = u(null), [p, v] = u(""), x = () => {
    if (!l) return;
    const c = l;
    r(null), a == null || a(c), v(s.revokedNotice(c.actorRole, c.scope));
  };
  return /* @__PURE__ */ t("div", { ref: k, className: o("sd-clg", N), children: [
    /* @__PURE__ */ t("div", { className: "sd-clg__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-clg__title", children: i }),
      /* @__PURE__ */ t("div", { className: "sd-clg__actions", children: [
        /* @__PURE__ */ e(C, { kind: _ }),
        m && /* @__PURE__ */ e(g, { variant: "primary", size: "sm", onClick: m, children: s.grantButton })
      ] })
    ] }),
    p && /* @__PURE__ */ e("p", { className: "sd-clg__notice", role: "status", "aria-live": "polite", children: p }),
    h.length === 0 ? /* @__PURE__ */ e("p", { className: "sd-clg__empty", children: s.empty }) : /* @__PURE__ */ e("div", { className: "sd-clg__wrap", children: /* @__PURE__ */ t("table", { className: "sd-clg__table", children: [
      /* @__PURE__ */ e("caption", { className: "sd-vh", children: i }),
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ t("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "col", children: s.columns.actor }),
        /* @__PURE__ */ e("th", { scope: "col", children: s.columns.scope }),
        /* @__PURE__ */ e("th", { scope: "col", children: s.columns.status }),
        /* @__PURE__ */ e("th", { scope: "col", children: s.columns.granted }),
        /* @__PURE__ */ e("th", { scope: "col", children: s.columns.expires }),
        /* @__PURE__ */ e("th", { scope: "col", children: s.columns.signature }),
        a && /* @__PURE__ */ e("th", { scope: "col", children: s.columns.action })
      ] }) }),
      /* @__PURE__ */ e("tbody", { children: h.map((c) => /* @__PURE__ */ t("tr", { className: o(`is-${c.status}`), children: [
        /* @__PURE__ */ e("th", { scope: "row", children: c.actorRole }),
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ e("span", { className: "sd-clg__scope", children: c.scope }) }),
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ e(S, { state: c.status }) }),
        /* @__PURE__ */ e("td", { className: "sd-clg__meta", children: c.grantedAt }),
        /* @__PURE__ */ e("td", { className: "sd-clg__meta", children: c.expiresAt ? c.expiresAt : /* @__PURE__ */ e(A, { kind: "notStated", children: s.noExpiry }) }),
        /* @__PURE__ */ e("td", { children: /* @__PURE__ */ e(L, { prefix: c.signaturePrefix ?? "sig_", last4: c.signatureLast4 }) }),
        a && /* @__PURE__ */ e("td", { children: c.status === "active" ? /* @__PURE__ */ e(
          g,
          {
            variant: "secondary",
            size: "sm",
            "aria-label": s.revokeFor(c.actorRole, c.scope),
            onClick: () => r(c),
            children: s.revokeAction
          }
        ) : /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "—" }) })
      ] }, c.id)) })
    ] }) }),
    /* @__PURE__ */ e(
      y,
      {
        open: l !== null,
        title: s.dialogTitle,
        keepLabel: s.keepGrant,
        confirmLabel: s.revokeNow,
        tone: "destructive",
        contained: f,
        onKeep: () => r(null),
        onConfirm: x,
        children: l && /* @__PURE__ */ e("p", { children: s.dialogBody(l.actorRole, l.scope) })
      }
    )
  ] });
});
export {
  $ as C
};
//# sourceMappingURL=ConsentLedgerTable-s8drlnPj.js.map
