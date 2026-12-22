import { jsxs as m, jsx as l } from "react/jsx-runtime";
import { forwardRef as ot, useState as N, useRef as P } from "react";
import { I as q } from "./icons-CT_oB0DN.js";
import { T as r } from "./inputs-words-B55UeCEH.js";
import { u as rt, c as v, s as it } from "./utils-DHSPp2Zo.js";
function ct(g) {
  return g.split(/[,;\n\r\t]+/).map((a) => a.trim()).filter(Boolean);
}
const M = (g) => {
  var a;
  return (((a = g.closest("[dir]")) == null ? void 0 : a.getAttribute("dir")) ?? "ltr") === "rtl";
}, dt = ot(function({ label: a, value: s, onChange: C, hint: O, nouns: U = ["item", "items"], max: k, maxLength: $ = 80, validate: w, disabled: y, disabledReason: K, defaultText: G = "", defaultSay: J = "", defaultError: Q, force: D, className: V, id: W }, X) {
  const u = rt(W, "tok"), [f, b] = N(G), [h, d] = N(Q ?? null), [R, j] = N(J), [x, A] = N(D === "chip" ? 0 : -1), _ = P(null), T = P([]), [Y, E] = U, Z = x >= 0 && x < s.length ? x : s.length - 1, p = (t) => {
    var e, n;
    if (t >= s.length || t < 0) {
      (e = _.current) == null || e.focus();
      return;
    }
    A(t), (n = T.current[t]) == null || n.focus();
  }, B = (t) => {
    const e = new Set(s.map((o) => o.toLocaleLowerCase())), n = [], i = [];
    for (let o = 0; o < t.length; o++) {
      const c = t[o];
      if (e.has(c.toLocaleLowerCase())) {
        i.push(c);
        continue;
      }
      const H = c.length > $ ? r.tooLong($) : w == null ? void 0 : w(c);
      if (H)
        return I(n, i), d(r.notAdded(c, H)), t.slice(o).join(", ");
      if (k != null && s.length + n.length >= k)
        return I(n, i), d(r.full(k, E)), t.slice(o).join(", ");
      n.push(c), e.add(c.toLocaleLowerCase());
    }
    return I(n, i), d(null), "";
  }, I = (t, e) => {
    t.length && C([...s, ...t]);
    const n = [t.length ? r.added(t) : "", e.length === 1 && !t.length ? r.already(e[0]) : e.length ? r.skipped(e) : ""];
    j(n.filter(Boolean).join(" "));
  }, L = (t, e) => {
    const n = s[t];
    if (C(s.filter((i, o) => o !== t)), j(r.removed(n)), d(null), e === "chip") {
      const i = t < s.length - 1 ? t : t - 1;
      A(i), requestAnimationFrame(() => {
        var o, c;
        return i >= 0 ? (o = T.current[i]) == null ? void 0 : o.focus() : (c = _.current) == null ? void 0 : c.focus();
      });
    }
  }, tt = (t) => {
    const e = t.currentTarget;
    if (t.key === "Enter" || t.key === ",") {
      (t.key === "," || f.trim()) && t.preventDefault(), f.trim() && b(B([f.trim()]));
      return;
    }
    if (t.key === "Backspace" && f === "" && s.length) {
      t.preventDefault(), L(s.length - 1, "field");
      return;
    }
    const n = M(e) ? "ArrowRight" : "ArrowLeft";
    t.key === n && e.selectionStart === 0 && e.selectionEnd === 0 && s.length && (t.preventDefault(), p(s.length - 1));
  }, et = (t, e) => {
    const n = M(t.currentTarget), i = n ? "ArrowRight" : "ArrowLeft", o = n ? "ArrowLeft" : "ArrowRight";
    t.key === i ? (t.preventDefault(), p(Math.max(0, e - 1))) : t.key === o ? (t.preventDefault(), p(e + 1)) : t.key === "Home" ? (t.preventDefault(), p(0)) : t.key === "End" ? (t.preventDefault(), p(s.length - 1)) : (t.key === "Delete" || t.key === "Backspace") && (t.preventDefault(), L(e, "chip"));
  }, nt = (t) => {
    const e = t.clipboardData.getData("text");
    /[,;\n\r\t]/.test(e) && (t.preventDefault(), b(B(ct(`${f}${e}`))));
  }, F = `${u}-hint`, S = `${u}-count`, z = `${u}-err`, st = s.length ? r.count(s.length, Y, E, k) : r.none;
  return /* @__PURE__ */ m("div", { className: v("sd-field sd-tokin", y && "is-disabled", h && "is-invalid", V), children: [
    /* @__PURE__ */ l("label", { className: "sd-field__label", htmlFor: u, children: a }),
    /* @__PURE__ */ l("p", { className: "sd-field__hint", id: F, children: y && K ? r.disabled(K) : O ?? r.keys }),
    /* @__PURE__ */ m("div", { className: "sd-tokin__box", "data-force": D === "focus" ? "focus" : void 0, onClick: (t) => {
      var e;
      t.target === t.currentTarget && ((e = _.current) == null || e.focus());
    }, children: [
      s.length > 0 && /* @__PURE__ */ l("ul", { className: "sd-tokin__list", "aria-label": r.listLabel(a), children: s.map((t, e) => /* @__PURE__ */ m("li", { className: v("sd-tokin__chip", D === "chip" && e === 0 && "is-focus"), children: [
        /* @__PURE__ */ l("span", { className: "sd-tokin__text", title: t, children: t }),
        !y && /* @__PURE__ */ l(
          "button",
          {
            type: "button",
            className: "sd-tokin__x",
            "aria-label": r.remove(t),
            title: r.remove(t),
            tabIndex: e === Z ? 0 : -1,
            ref: (n) => {
              T.current[e] = n;
            },
            onFocus: () => A(e),
            onKeyDown: (n) => et(n, e),
            onClick: () => L(e, "chip"),
            children: /* @__PURE__ */ l(q, { name: "close", size: 16 })
          }
        )
      ] }, `${t}-${e}`)) }),
      /* @__PURE__ */ l(
        "input",
        {
          ref: (t) => it(t, [_, X]),
          id: u,
          className: "sd-tokin__input",
          type: "text",
          value: f,
          disabled: y,
          enterKeyHint: "enter",
          "aria-describedby": v(F, S, h && z),
          "aria-invalid": h ? !0 : void 0,
          onChange: (t) => {
            b(t.target.value), h && d(null);
          },
          onKeyDown: tt,
          onPaste: nt
        }
      )
    ] }),
    /* @__PURE__ */ l("p", { className: "sd-tokin__count", id: S, children: st }),
    /* @__PURE__ */ m("div", { className: "sd-tokin__live", "aria-live": "polite", children: [
      h && /* @__PURE__ */ m("p", { className: "sd-field__error", id: z, children: [
        /* @__PURE__ */ l(q, { name: "alert", size: 16 }),
        h
      ] }),
      R && /* @__PURE__ */ l("p", { className: "sd-tokin__say", children: R })
    ] })
  ] });
});
export {
  dt as T,
  ct as s
};
//# sourceMappingURL=TokenInput-BUM9ik0M.js.map
