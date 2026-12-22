import { jsxs as d, jsx as e, Fragment as L } from "react/jsx-runtime";
import { createContext as O, useState as z, useRef as y, useCallback as b, useEffect as B, useMemo as W, useContext as D } from "react";
import { I as g } from "./icons-CT_oB0DN.js";
import { c as N, u as U, p as j } from "./utils-DHSPp2Zo.js";
import { A as w, u as $, P as F, R as I, x as H, y as K, d as X } from "./words-TLrjDgDv.js";
const Y = { info: "info", success: "check", warning: "warning", error: "error" };
function ee({ kind: n = "info", title: t, children: r, action: l, onDismiss: c, icon: o, drawn: h, className: i }) {
  return /* @__PURE__ */ d("div", { className: N("sd-banner", `sd-banner--${n}`, h && "sd-banner--drawn", i), role: n === "error" ? "alert" : "status", children: [
    /* @__PURE__ */ e("span", { className: N("sd-disc", n === "error" && "sd-disc--hold"), children: /* @__PURE__ */ e(g, { name: o ?? Y[n], size: 20 }) }),
    /* @__PURE__ */ d("div", { className: "sd-banner__body", children: [
      /* @__PURE__ */ e("p", { className: "sd-banner__title", children: t }),
      r && /* @__PURE__ */ e("div", { className: "sd-banner__text", children: r })
    ] }),
    l && /* @__PURE__ */ e("div", { className: "sd-banner__action", children: l }),
    c && /* @__PURE__ */ e("button", { type: "button", className: "sd-ibtn sd-ibtn--plain", "aria-label": w.dismiss, onClick: c, children: /* @__PURE__ */ e(g, { name: "close", size: 20 }) })
  ] });
}
const A = O(null);
function q({ text: n, onUndo: t, undoLabel: r = w.undo, onClose: l, className: c }) {
  return /* @__PURE__ */ d("div", { className: N("sd-toast", c), children: [
    /* @__PURE__ */ e(g, { name: "check", size: 20, className: "sd-toast__icon" }),
    /* @__PURE__ */ e("span", { className: "sd-toast__text", children: n }),
    t && /* @__PURE__ */ e("button", { type: "button", className: "sd-toast__undo", onClick: () => {
      t(), l();
    }, children: r }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-ibtn sd-ibtn--onDark", "aria-label": w.closeMessage, onClick: l, children: /* @__PURE__ */ e(g, { name: "close" }) })
  ] });
}
function se({ children: n, max: t = 3, contained: r = !1, initial: l = [], duration: c }) {
  const [o, h] = z(() => l.slice(-t).map((s, a) => ({ ...s, id: a + 1 }))), i = y(l.length + 1), u = y(/* @__PURE__ */ new Map()), m = y(!1), p = b((s) => {
    const a = u.current.get(s);
    a != null && a.handle && clearTimeout(a.handle), u.current.delete(s);
  }, []), f = b((s) => {
    p(s), h((a) => a.filter((_) => _.id !== s));
  }, [p]), T = b(() => {
    for (const s of [...u.current.keys()]) p(s);
    h([]);
  }, [p]), x = b((s, a) => {
    p(s);
    const _ = { handle: null, started: Date.now(), remaining: a };
    m.current || (_.handle = setTimeout(() => f(s), a)), u.current.set(s, _);
  }, [p, f]), k = b(() => {
    if (m.current) return;
    m.current = !0;
    const s = Date.now();
    for (const a of u.current.values())
      a.handle && (clearTimeout(a.handle), a.handle = null, a.remaining = Math.max(0, a.remaining - (s - a.started)));
  }, []), E = b(() => {
    if (!m.current) return;
    m.current = !1;
    const s = Date.now();
    for (const [a, _] of u.current.entries())
      _.handle || (_.started = s, _.handle = setTimeout(() => f(a), _.remaining));
  }, [f]), C = b(
    (s) => {
      const a = i.current++;
      return h((_) => {
        const v = [..._, { ...s, id: a }];
        if (v.length > t) {
          for (const P of v.slice(0, v.length - t)) p(P.id);
          return v.slice(-t);
        }
        return v;
      }), c && x(a, c), a;
    },
    [t, c, p, x]
  );
  B(() => () => {
    for (const s of u.current.values()) s.handle && clearTimeout(s.handle);
    u.current.clear();
  }, []);
  const R = W(() => ({ show: C, close: f, closeAll: T }), [C, f, T]), S = /* @__PURE__ */ e(
    "div",
    {
      className: N("sd-toasts", r && "sd-toasts--contained"),
      role: "status",
      "aria-live": "polite",
      onMouseEnter: k,
      onMouseLeave: E,
      onFocus: k,
      onBlur: (s) => {
        s.currentTarget.contains(s.relatedTarget) || E();
      },
      children: o.map((s) => /* @__PURE__ */ e(q, { text: s.text, onUndo: s.onUndo, undoLabel: s.undoLabel, onClose: () => f(s.id) }, s.id))
    }
  );
  return /* @__PURE__ */ e(A.Provider, { value: R, children: r ? /* @__PURE__ */ d("div", { className: "sd-toasthost", children: [
    n,
    S
  ] }) : /* @__PURE__ */ d(L, { children: [
    n,
    S
  ] }) });
}
function te() {
  const n = D(A);
  if (!n) throw new Error("useToast needs a <ToastProvider> above it.");
  return n;
}
function ae({ icon: n = "searchEmpty", title: t, children: r, actions: l, align: c = "start", headingLevel: o = 2, className: h }) {
  const i = `h${o}`;
  return /* @__PURE__ */ d("div", { className: N("sd-empty", c === "center" && "sd-empty--center", h), children: [
    /* @__PURE__ */ d("div", { className: "sd-empty__head", children: [
      /* @__PURE__ */ e("span", { className: "sd-disc sd-disc--lg", children: /* @__PURE__ */ e(g, { name: n, size: 22 }) }),
      /* @__PURE__ */ e(i, { className: "sd-empty__title", children: t })
    ] }),
    r && /* @__PURE__ */ e("p", { className: "sd-empty__text", children: r }),
    l && /* @__PURE__ */ e("div", { className: "sd-empty__actions", children: l })
  ] });
}
const M = [["38", "92", "w96"], ["30", "80", "w112"], ["42", "86", "w88"]];
function ne({ rows: n = 3, label: t = "Loading", className: r }) {
  return /* @__PURE__ */ d("div", { className: N("sd-skel", r), "aria-busy": "true", children: [
    /* @__PURE__ */ e("span", { className: "sd-vh", role: "status", children: t }),
    Array.from({ length: n }, (l, c) => {
      const [o, h, i] = M[c % M.length];
      return /* @__PURE__ */ d("div", { className: "sd-skel__card", "aria-hidden": "true", children: [
        /* @__PURE__ */ d("svg", { className: "sd-skel__lines", width: "100%", height: "35", focusable: "false", children: [
          /* @__PURE__ */ e("rect", { className: "sd-skel__bit", x: "0", y: "0", width: `${o}%`, height: "13", rx: "4" }),
          /* @__PURE__ */ e("rect", { className: "sd-skel__bit", x: "0", y: "19", width: `${h}%`, height: "16", rx: "4" })
        ] }),
        /* @__PURE__ */ e("span", { className: N("sd-skel__tag", `sd-skel__tag--${i}`) })
      ] }, c);
    })
  ] });
}
function re({ label: n, value: t, max: r, timeLeft: l, valueText: c, ariaValueText: o, note: h, className: i }) {
  const u = U(void 0, "prog"), m = t === null, p = !m && r > 0 ? Math.min(Math.max(t / r, 0), 1) : 0, f = l === void 0 ? "" : `${X(l)} left`;
  return /* @__PURE__ */ d("div", { className: N("sd-progress", m && "is-indeterminate", i), children: [
    /* @__PURE__ */ d("div", { className: "sd-progress__head", children: [
      /* @__PURE__ */ e("span", { id: u, children: n }),
      /* @__PURE__ */ e("span", { children: c ?? (m ? "Working…" : `${t} of ${r}`) })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-progress__bar", role: "progressbar", "aria-labelledby": u, "aria-valuemin": 0, "aria-valuemax": r, "aria-valuenow": m ? void 0 : t, "aria-valuetext": o ?? (m ? "Working, how far is not known yet" : f ? `${t} of ${r}, ${f}` : void 0), children: /* @__PURE__ */ e("svg", { width: "100%", height: "9", focusable: "false", "aria-hidden": "true", children: /* @__PURE__ */ e("rect", { className: "sd-progress__fill", x: "0", y: "0", width: m ? "30%" : j(p), height: "9" }) }) }),
    f && /* @__PURE__ */ e("p", { className: "sd-progress__left", children: f[0].toUpperCase() + f.slice(1) }),
    h && /* @__PURE__ */ e("p", { className: "sd-progress__note", children: h })
  ] });
}
function ce({ title: n, children: t, onRetry: r, retryLabel: l, timeout: c, retry: o, className: h }) {
  const i = c ? $.timedOut(c.thing, c.seconds ?? F) : null, u = o ? $.retryWait(o.attempt, o.of ?? I, o.waitSeconds) : null, m = !!o && o.attempt < (o.of ?? I), p = l ?? (m ? w.tryNow : "Try again");
  return /* @__PURE__ */ d("div", { className: N("sd-errstate", h), role: "alert", children: [
    /* @__PURE__ */ e("span", { className: "sd-disc sd-disc--lg sd-disc--hold", children: /* @__PURE__ */ e(g, { name: "error", size: 22 }) }),
    /* @__PURE__ */ d("div", { className: "sd-errstate__body", children: [
      /* @__PURE__ */ e("p", { className: "sd-errstate__title", children: n ?? (i == null ? void 0 : i.what) }),
      (t ?? (i == null ? void 0 : i.fix)) && /* @__PURE__ */ e("p", { className: "sd-errstate__text", children: t ?? (i == null ? void 0 : i.fix) }),
      u && /* @__PURE__ */ d("p", { className: "sd-errstate__retry", children: [
        u.what,
        " ",
        u.fix
      ] })
    ] }),
    r && /* @__PURE__ */ d("button", { type: "button", className: "sd-btn sd-btn--primary", onClick: r, children: [
      /* @__PURE__ */ e(g, { name: "retry" }),
      p
    ] })
  ] });
}
function le({ loaded: n, total: t, noun: r, onLoadRest: l, className: c }) {
  const o = t - n;
  return /* @__PURE__ */ d("div", { className: N("sd-partial", c), role: "status", children: [
    /* @__PURE__ */ d("p", { className: "sd-partial__text", children: [
      H(n, t, r),
      " loaded"
    ] }),
    o > 0 && l && /* @__PURE__ */ e("button", { type: "button", className: "sd-btn sd-btn--secondary sd-btn--sm", onClick: l, children: K(o) })
  ] });
}
export {
  ee as B,
  ae as E,
  le as P,
  ne as S,
  q as T,
  ce as a,
  re as b,
  se as c,
  te as u
};
//# sourceMappingURL=Feedback-CKRW93bt.js.map
