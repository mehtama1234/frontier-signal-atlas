import { jsx as e, jsxs as o } from "react/jsx-runtime";
import { forwardRef as p, useRef as y, useEffect as w } from "react";
import { F } from "./field-CdmTJzDv.js";
import { I as v } from "./icons-CT_oB0DN.js";
import { u as b, c as _, b as I } from "./utils-DHSPp2Zo.js";
function N({ label: h, htmlFor: t, hint: d, hintId: i, error: s, errorId: a, confirm: l, children: n, className: m }) {
  return /* @__PURE__ */ o("div", { className: _("sd-field", m), children: [
    /* @__PURE__ */ e("label", { className: "sd-field__label", htmlFor: t, children: h }),
    /* @__PURE__ */ e(F, { children: n }),
    s ? /* @__PURE__ */ o("p", { className: "sd-field__error", id: a, children: [
      /* @__PURE__ */ e(v, { name: "alert", size: 16 }),
      s
    ] }) : l ? /* @__PURE__ */ o("p", { className: "sd-field__confirm", id: i, children: [
      /* @__PURE__ */ e(v, { name: "check", size: 16 }),
      l
    ] }) : d ? /* @__PURE__ */ e("p", { className: "sd-field__hint", id: i, children: d }) : null
  ] });
}
function k(h, t, d, i, s) {
  if (d) return i;
  if (h || s) return t;
}
const A = p(function({ label: t, hint: d, error: i, confirm: s, id: a, className: l, searchIcon: n, type: m = "text", ...c }, r) {
  const u = b(a, "field"), f = `${u}-hint`, x = `${u}-error`, $ = /* @__PURE__ */ e(
    "input",
    {
      ref: r,
      id: u,
      type: m,
      className: _("sd-input", i ? "is-invalid" : void 0, n && "sd-input--search", l),
      "aria-invalid": i ? !0 : void 0,
      "aria-describedby": k(d, f, i, x, s),
      ...c
    }
  );
  return /* @__PURE__ */ e(N, { label: t, htmlFor: u, hint: d, hintId: f, error: i, errorId: x, confirm: s, children: n ? /* @__PURE__ */ o("span", { className: "sd-input-wrap", children: [
    /* @__PURE__ */ e(v, { name: "search" }),
    $
  ] }) : $ });
}), B = p(function({ label: t, hint: d, error: i, id: s, className: a, rows: l = 3, ...n }, m) {
  const c = b(s, "area"), r = `${c}-hint`, u = `${c}-error`;
  return /* @__PURE__ */ e(N, { label: t, htmlFor: c, hint: d, hintId: r, error: i, errorId: u, children: /* @__PURE__ */ e(
    "textarea",
    {
      ref: m,
      id: c,
      rows: l,
      className: _("sd-input", "sd-textarea", i ? "is-invalid" : void 0, a),
      "aria-invalid": i ? !0 : void 0,
      "aria-describedby": k(d, r, i, u),
      ...n
    }
  ) });
}), g = p(function({ label: t, options: d, hint: i, error: s, id: a, className: l, ...n }, m) {
  const c = b(a, "select"), r = `${c}-hint`, u = `${c}-error`;
  return /* @__PURE__ */ e(N, { label: t, htmlFor: c, hint: i, hintId: r, error: s, errorId: u, children: /* @__PURE__ */ o("span", { className: "sd-select-wrap", children: [
    /* @__PURE__ */ e(
      "select",
      {
        ref: m,
        id: c,
        className: _("sd-input", "sd-select", s ? "is-invalid" : void 0, l),
        "aria-invalid": s ? !0 : void 0,
        "aria-describedby": k(i, r, s, u),
        ...n,
        children: d.map((f) => /* @__PURE__ */ e("option", { value: f.value, disabled: f.disabled, children: f.label }, f.value))
      }
    ),
    /* @__PURE__ */ e(v, { name: "chevronDown" })
  ] }) });
}), D = p(function({ label: t, hint: d, error: i, mixed: s, id: a, className: l, ...n }, m) {
  const c = b(a, "check"), r = y(null);
  w(() => {
    r.current && (r.current.indeterminate = !!s);
  }, [s]);
  const u = I(r, m), f = [d ? `${c}-hint` : "", i ? `${c}-error` : ""].filter(Boolean).join(" ") || void 0;
  return /* @__PURE__ */ o("div", { className: _("sd-check", l), children: [
    /* @__PURE__ */ e("input", { ref: u, id: c, type: "checkbox", className: "sd-check__box", "aria-describedby": f, "aria-invalid": i ? !0 : void 0, ...n }),
    /* @__PURE__ */ e("label", { htmlFor: c, className: "sd-check__label", children: t }),
    d && /* @__PURE__ */ e("p", { className: "sd-field__hint sd-check__hint", id: `${c}-hint`, children: d }),
    i && /* @__PURE__ */ o("p", { className: "sd-field__error sd-check__hint", id: `${c}-error`, children: [
      /* @__PURE__ */ e(v, { name: "alert", size: 16 }),
      i
    ] })
  ] });
}), G = p(function({ label: t, hint: d, id: i, className: s, ...a }, l) {
  const n = b(i, "switch");
  return /* @__PURE__ */ o("div", { className: _("sd-check", "sd-switch", s), children: [
    /* @__PURE__ */ e("input", { ref: l, id: n, type: "checkbox", role: "switch", className: "sd-switch__track", "aria-describedby": d ? `${n}-hint` : void 0, ...a }),
    /* @__PURE__ */ e("label", { htmlFor: n, className: "sd-check__label", children: t }),
    d && /* @__PURE__ */ e("p", { className: "sd-field__hint sd-check__hint", id: `${n}-hint`, children: d })
  ] });
}), R = p(function({ label: t, id: d, className: i, ...s }, a) {
  const l = b(d, "radio");
  return /* @__PURE__ */ o("div", { className: _("sd-check", i), children: [
    /* @__PURE__ */ e("input", { ref: a, id: l, type: "radio", className: "sd-check__box sd-radio", ...s }),
    /* @__PURE__ */ e("label", { htmlFor: l, className: "sd-check__label", children: t })
  ] });
});
function L({ legend: h, name: t, options: d, value: i, defaultValue: s, onChange: a, hint: l, error: n, className: m }) {
  const c = b(void 0, "radios");
  return /* @__PURE__ */ o("fieldset", { className: _("sd-fieldset", n && "sd-fieldset--invalid", m), "aria-describedby": n ? `${c}-error` : l ? `${c}-hint` : void 0, children: [
    /* @__PURE__ */ e("legend", { className: "sd-field__label", children: h }),
    l && !n && /* @__PURE__ */ e("p", { className: "sd-field__hint", id: `${c}-hint`, children: l }),
    n && /* @__PURE__ */ o("p", { className: "sd-field__error", id: `${c}-error`, children: [
      /* @__PURE__ */ e(v, { name: "alert", size: 16 }),
      n
    ] }),
    d.map((r) => /* @__PURE__ */ e(
      R,
      {
        name: t,
        value: r.value,
        label: r.label,
        disabled: r.disabled,
        ...i !== void 0 ? { checked: i === r.value, onChange: () => a == null ? void 0 : a(r.value) } : { defaultChecked: s === r.value, onChange: () => a == null ? void 0 : a(r.value) }
      },
      r.value
    ))
  ] });
}
function M({ title: h = "Check these before sending", errors: t, autoFocus: d = !0, className: i }) {
  const s = y(null), a = b(void 0, "errsum");
  return w(() => {
    var l;
    d && t.length && ((l = s.current) == null || l.focus());
  }, [d, t.length]), t.length ? /* @__PURE__ */ o("div", { ref: s, className: _("sd-errsum", i), role: "alert", "aria-labelledby": a, tabIndex: -1, children: [
    /* @__PURE__ */ e("span", { className: "sd-disc sd-disc--hold", children: /* @__PURE__ */ e(v, { name: "error", size: 20 }) }),
    /* @__PURE__ */ o("div", { className: "sd-errsum__body", children: [
      /* @__PURE__ */ e("h2", { className: "sd-errsum__title", id: a, children: h }),
      /* @__PURE__ */ e("ul", { className: "sd-errsum__list", children: t.map((l) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ e("a", { href: `#${l.fieldId}`, children: l.message }) }, l.fieldId)) })
    ] })
  ] }) : null;
}
export {
  D as C,
  M as E,
  N as F,
  L as R,
  G as S,
  A as T,
  g as a,
  B as b,
  R as c
};
//# sourceMappingURL=Forms-CZrRuAZ7.js.map
