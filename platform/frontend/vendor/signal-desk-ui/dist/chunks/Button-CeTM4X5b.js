import { jsx as a, jsxs as r, Fragment as _ } from "react/jsx-runtime";
import { forwardRef as k } from "react";
import { I as S } from "./icons-CT_oB0DN.js";
import { c as h } from "./utils-DHSPp2Zo.js";
const p = {
  /** Column heads of a button-states grid, in order. */
  buttonStates: { default: "Default", hover: "Hover", active: "Pressed", focus: "Keyboard focus", disabled: "Disabled", busy: "Working" },
  buttonStatesLabel: "Button states",
  /** How many times a demonstration button was pressed. */
  pressed: (e) => `Pressed ${e} ${e === 1 ? "time" : "times"}`,
  /** A contrast ratio as written beside its ruler: "12.6:1". */
  ratio: (e) => `${e.toFixed(1)}:1`,
  decorationOnly: "decoration only",
  /** A ruler's spoken words: "12.6 to 1, passes", "6.0 to 1, passes 3", "1.5 to 1, decoration only". */
  ratioSaid: (e, t, n) => `${e.toFixed(1)} to 1, ${n ? "decoration only" : e >= t ? t === 3 ? "passes 3" : "passes" : t === 3 ? "fails 3" : "fails 4.5"}`,
  /** The level a pair reaches: text against 4.5 and 7, borders and icons against 3. */
  level: (e, t) => t ? e >= 3 ? "Passes 3:1" : "Decor only" : e >= 7 ? "AAA" : e >= 4.5 ? "AA" : "Fails",
  /** A pair's bar, said: "Body text: 14.0 to 1". */
  pairSaid: (e, t) => `${e}: ${t.toFixed(1)} to 1`,
  sample: "Aa",
  contrastTicks: "Ticks on each bar: 3 (borders and icons), 4.5 (text, AA), 7 (text, AAA). Bars drawn to scale out of 21.",
  selected: "Selected",
  /** A spot picker's button: "Show the empty tray at every size". */
  showSpot: (e) => `Show the ${e.toLowerCase()} at every size`,
  spotPick: "Pick a drawing",
  /** The drawing rules beside a picked spot drawing, with its stroke count. */
  spotRules: (e, t) => [
    "Stroke 2 px at every size, round ends.",
    "One fill: peach or sand (#5a4a3e on dark). Never red.",
    `Stroke budget: ${e} of ${t} used here.`,
    'aria-hidden="true": the words carry it.',
    "Draws in once when picked; still if motion is reduced."
  ],
  spotIdle: "Press any action to see what it would do.",
  fillExample: "Fill with an example",
  /** What a screen reader says, for a form's transcript (A11yForms): who speaks, and the line. */
  transcript: {
    before: "Before sending",
    focus: "Focus on a field",
    alert: "Alert, focus moves to summary",
    status: "Status message",
    start: "Suggest a source, heading level 2. Press Tab to reach the first field.",
    required: "required",
    optional: "optional",
    labels: { email: "Email address", finding: "Which finding is it for?", link: "Link to the source", note: "Note for the research owner" },
    roles: { email: "edit text", finding: "pop-up button", link: "edit text", note: "edit text, multi-line" },
    field: (e, t, n, d, i) => `${e}, ${t}, ${n}${d ? `, invalid entry. Error: ${d.replace(/\.$/, "")}.` : "."}${i ? ` ${i}` : ""}`,
    summary: (e) => `${e.length === 1 ? "There is a problem" : `There are ${e.length} problems`}, heading level 2. List, ${e.length} ${e.length === 1 ? "item" : "items"}. ${e.map((t) => `Link, ${t.replace(/\.$/, "")}`).join(". ")}.`,
    sent: (e) => `Suggestion sent. The research owner will reply to ${e}.`
  },
  /** Rules a form's errors follow (A11yForms). */
  formRules: [
    "Summary first, focused, one link per problem, same words as the field.",
    "Error text sits between label and box, so it is read before typing.",
    'Errors say how to fix it, never just "invalid".',
    "Red only for real errors; help text stays muted.",
    "Success says what happens next, and stays until the reader moves on."
  ],
  saysNow: "What a screen reader says now",
  transcriptNote: "Click into a field, send the form, or follow a summary link: the transcript shows what is announced, including the hidden help text. It is a design aid on this board, not part of the page."
}, l = k(function(t, n) {
  const { variant: d = "primary", size: i = "md", icon: u, iconEnd: s, busy: o = !1, block: f = !1, className: v, children: y, ...c } = t, b = h("sd-btn", `sd-btn--${d}`, i !== "md" && `sd-btn--${i}`, f && "sd-btn--block", v), m = /* @__PURE__ */ r(_, { children: [
    o ? /* @__PURE__ */ a(S, { name: "spinner" }) : u,
    /* @__PURE__ */ a("span", { className: "sd-btn__label", children: y }),
    s
  ] });
  if ("href" in c && typeof c.href == "string") {
    const { disabled: w, href: g, ...N } = c;
    return w ? /* @__PURE__ */ a("span", { className: h(b, "is-disabled"), "aria-disabled": "true", ref: n, children: m }) : /* @__PURE__ */ a("a", { className: b, href: g, ref: n, ...N, children: m });
  }
  const { type: x = "button", ...$ } = c;
  return /* @__PURE__ */ a("button", { className: b, type: x, "aria-busy": o || void 0, ref: n, ...$, children: m });
});
function B({ label: e, children: t, className: n }) {
  return /* @__PURE__ */ a("div", { className: h("sd-btnrow", n), role: e ? "group" : void 0, "aria-label": e, children: t });
}
function P({ rows: e, label: t = p.buttonStatesLabel, fill: n, className: d }) {
  const i = p.buttonStates, u = [void 0, "hover", "active", "focus"];
  return /* @__PURE__ */ r("div", { className: h("sd-bstates", n && "sd-bstates--fill", d), role: "group", "aria-label": t, children: [
    /* @__PURE__ */ r("div", { className: "sd-bstates__head", "aria-hidden": "true", children: [
      /* @__PURE__ */ a("span", {}),
      Object.values(i).map((s) => /* @__PURE__ */ a("span", { children: s }, s))
    ] }),
    e.map((s) => /* @__PURE__ */ r("div", { className: "sd-bstates__row", children: [
      /* @__PURE__ */ a("span", { className: "sd-bstates__name", children: s.label }),
      u.map((o) => /* @__PURE__ */ r("span", { className: "sd-bstates__one", children: [
        /* @__PURE__ */ a("span", { className: "sd-bstates__st", "aria-hidden": "true", children: i[o || "default"] }),
        s.href ? /* @__PURE__ */ a(l, { variant: s.variant, href: s.href, iconEnd: s.iconEnd, "data-force": o, tabIndex: o ? -1 : void 0, children: s.text }) : /* @__PURE__ */ a(l, { variant: s.variant, iconEnd: s.iconEnd, "data-force": o, tabIndex: o ? -1 : void 0, onClick: o ? void 0 : s.onPress, children: s.text })
      ] }, o || "default")),
      /* @__PURE__ */ r("span", { className: "sd-bstates__one", children: [
        /* @__PURE__ */ a("span", { className: "sd-bstates__st", "aria-hidden": "true", children: i.disabled }),
        s.href ? /* @__PURE__ */ a(l, { variant: s.variant, href: s.href, disabled: !0, children: s.disabledText ?? s.text }) : /* @__PURE__ */ a(l, { variant: s.variant, disabled: !0, children: s.disabledText ?? s.text })
      ] }),
      /* @__PURE__ */ r("span", { className: "sd-bstates__one", children: [
        /* @__PURE__ */ a("span", { className: "sd-bstates__st", "aria-hidden": "true", children: i.busy }),
        s.busy && !s.href ? /* @__PURE__ */ a(l, { variant: s.variant, busy: !0, children: s.busy }) : /* @__PURE__ */ a("span", { className: "sd-bstates__why", children: s.busyNote })
      ] })
    ] }, s.label))
  ] });
}
export {
  l as B,
  p as F,
  B as a,
  P as b
};
//# sourceMappingURL=Button-CeTM4X5b.js.map
