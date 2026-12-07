import { jsx as n, jsxs as d, Fragment as Z } from "react/jsx-runtime";
import { forwardRef as yt, useMemo as Pe, useState as j, Component as St, useRef as tt, useEffect as Ee, lazy as Mt, Fragment as Me, Suspense as Tt } from "react";
import { d as Lt, w as Ct } from "./diff-Bc7tTNFy.js";
import { c as S, u as fe } from "./utils-DHSPp2Zo.js";
import { t as se, u as At, R as $e, M as It, r as He, o as Dt, n as je, S as Le, v as Rt, c as xt } from "./words-TLrjDgDv.js";
import { I as J } from "./icons-CT_oB0DN.js";
import { B as V } from "./Button-CeTM4X5b.js";
import { S as Ie, G as st } from "./Status-CWRjdk7G.js";
import { I as nt } from "./IconButton-D1ZMSfvC.js";
import { F as Et } from "./Forms-CZrRuAZ7.js";
import { u as Pt } from "./hooks-PCHJpgDi.js";
import { N as oe } from "./inputs-words-B55UeCEH.js";
import { u as Ft } from "./core-BxmGU17i.js";
import { B as Ue } from "./breakpoints-BFqSopp_.js";
import { b as zt } from "./micro-words-BLLzgMyc.js";
import { L as Ce } from "./layout-words-CWQNl6Mu.js";
const A = {
  /** The hint under an empty or idle field: the range in words. */
  range: (t, e, s) => `${t} to ${e} ${s}.`,
  inWords: "In words:",
  readsAs: (t, e) => `Reads as ${t} ${e} when you leave the field.`,
  stepDown: (t, e) => `Down ${t} ${e}`,
  stepUp: (t, e) => `Up ${t} ${e}`,
  sign: "Switch the sign",
  use: (t) => `Use ${t}`,
  missing: (t, e) => ({ what: "A value is missing.", fix: `Enter a number from ${t} to ${e}.` }),
  notANumber: (t) => ({ what: `"${t}" is not a number.`, fix: 'Use digits, with one decimal point if needed. Only "lakh" and "million" are read as words.' }),
  otherUnit: (t, e) => ({ what: `This looks like ${t}, but this field is in ${e}.`, fix: `Check the figure, then type it in ${e}. Nothing was converted.` }),
  tooHigh: (t, e, s, a = "") => ({ what: `${t} is more than ${e}${a ? ` (${a})` : ""}.`, fix: `Enter ${e} ${s} or fewer.` }),
  tooLow: (t, e, s, a = "") => ({ what: `${t} is less than ${e}${a ? ` (${a})` : ""}.`, fix: `Enter ${e} ${s} or more.` }),
  notWhole: (t, e) => ({ what: `${t} is not a whole number, and this field takes whole ${e}.`, fix: "Round it, or use the rounded value." }),
  tooManyDecimals: (t, e) => ({ what: `${t} has more decimals than this field keeps (${e}).`, fix: "Round it, or use the rounded value." }),
  pasted: (t, e, s) => `Pasted "${t}" → ${e}. Removed or read: ${s.length ? s.join(", ") : "nothing to clean"}.`,
  pastedOther: (t, e, s) => `Pasted "${t}". Not changed: it carries ${e}, and this field is in ${s}.`,
  pastedNaN: (t) => `Pasted "${t}". Words other than lakh and million are not read, so nothing was changed.`,
  /** What the tidy removed or read, for the paste note. */
  cleaned: { currency: "₹", crore: '"Cr"', percent: "%", years: '"years"', lakh: '"lakh" read as 1,00,000', million: '"million" read as 1,000,000', spaces: "spaces", commas: "commas", minus: "the hyphen, read as a minus" },
  /** A change always carries a word beside the number: down, up or no change (RULES 3). */
  change: (t, e, s) => t < 0 ? `Down ${e} ${s}` : t > 0 ? `Up ${e} ${s}` : "No change",
  disabledHow: "Locked",
  readOnly: "Read only"
}, $ = {
  cheatTitle: "Kit Markdown: what you can type",
  cheatIntro: "Notes are plain Markdown. Type a status tag in square brackets, with one of these five names:",
  cheatTag: (t) => `[tag: ${t}]`,
  cheatMore: [
    ["# Title, ## Section, ### Smaller", "Headings. Four or more # become a smaller heading."],
    ["- item, then two spaces and - for a second level", "Lists, two levels at most."],
    ["| Part | Measured |, then |---|---|", "A table. Its first row is the header."],
    ["**bold**, *italic*, [words](link)", "Bold, italic and links."],
    ["[^1] in the text, and [^1]: Source on its own line", "A source chip under the paragraph."],
    ["![What it shows](picture.svg)", "A figure. The words in brackets become its caption and its text twin; a picture without them is held."]
  ],
  cheatNot: "HTML, colours and fonts are not used: they are dropped, and editors get a note.",
  states: { ready: "Ready", loading: "Loading", partial: "Part loaded", failed: "Could not read" },
  loading: "Loading the note. Words arrive first; the table and the figure follow.",
  partial: "Part loaded: text, tags and sources are in; the figure keeps its place.",
  failedWhat: "This part didn't load.",
  failedFix: "The rest of the page still works. Try again in a few minutes.",
  sourceIn: "Source in this paragraph",
  sourceN: (t) => `Source ${t}`,
  figureText: "Text",
  figureAsText: "The figure as text",
  heldImage: "Picture held: it has no alt text yet.",
  notes: (t) => `${t} ${t === 1 ? "thing" : "things"} to fix in this note`,
  noteHtml: (t, e) => `Line ${t}: raw HTML dropped.${e ? ` Its words ("${e}") are not shown.` : ""} For a callout, use a quote.`,
  noteImage: (t) => `Line ${t}: image held. It has no alt text, so readers see nothing here yet.`,
  /** After the held-image note: how to fix it. */
  noteImageFix: "Add alt text: the words between ![ and ].",
  noteTag: (t, e) => `Line ${t}: "${e}" is not one of the five tags, so it shows "Not checked". Pick one of the five.`,
  noteFootnote: (t, e) => `Line ${t}: footnote [^${e}] has no source line. Add "[^${e}]: Source" on its own line.`,
  noteLink: (t) => `Line ${t}: a link that is not a web, mail or page address was dropped; its words stay.`,
  noteTable: (t, e, s, a) => `Line ${t} has ${e} ${e === 1 ? "cell" : "cells"}; the header on line ${s} has ${a}. Add the missing cell.`,
  noteDeep: (t) => `Line ${t}: lists stop at two levels; this item sits at the second.`,
  blocksPublish: "A picture without alt text holds back publishing and export until it has some.",
  editorNotes: "Notes for editors",
  emptyCell: "—",
  /** Beside a "Not checked" mark, for editors (MdRender). */
  tagAsked: (t, e) => `· line ${t} asked for "${e}", which is not one of the five tags. Pick one.`,
  /** The source view (MdRender): one button per block. */
  sourceLabel: "Markdown source blocks",
  sourceLine: (t, e, s) => `Source ${t === e ? `line ${t}` : `lines ${t} to ${e}`}: ${s}`,
  made: (t, e, s) => `${t === e ? `Line ${t}` : `Lines ${t}–${e}`} made ${s}.`,
  /** What the renderer refuses or flattens (MdRender). */
  refusesLabel: "What it refuses or flattens",
  refuses: [
    ["Raw HTML", "Dropped, words and all; editors get a note with the line."],
    ["Image, no alt", "Held back from readers until it has alt text."],
    ["Unknown tag", 'Shows "Not checked", never a sixth tag.'],
    ["Flattened", "h4–h6 become h3; lists stop at two levels; colours and fonts are ignored."]
  ]
}, I = {
  down: "This part didn't load.",
  stillDown: "Still not loading.",
  outOfTries: "Still not loading; the rest of the page is fine.",
  retrying: "Trying again now.",
  stillWorks: "The other panels, search and your saved views still work. The figures elsewhere on this page are unchanged.",
  tryOf: (t, e) => `try ${t} of ${e}`,
  retry: "Retry",
  retryingLabel: "Retrying…",
  tryAgain: "Try again",
  copyDetails: "Copy details for support",
  copied: "Copied: code, panel, time and link. Nothing was sent.",
  copyFailed: "Copying is blocked here. Select the details below and copy them by hand.",
  openDetails: "Open details (editors)",
  loadedOn: (t) => `Loaded on try ${t}. This note folds away on your next action.`,
  announce: (t) => `${t} didn't load.`,
  /** The support details: code, panel, time and link only. Never a stack trace or the error's own text. */
  details: (t, e, s, a) => `Code ${t} · Panel: ${e} · ${s} · ${a}`,
  pageTitle: "This page didn't load",
  pageKept: "Nothing you saved is lost. The findings list is a lighter page and usually still opens.",
  reload: "Reload the page",
  openList: "Open the findings list",
  pageCopied: "Copied: the error code, the time and the page link."
}, P = {
  resize: (t) => `Resize the reader and the ${t}`,
  place: (t, e) => `Reader ${t}%, ${e} ${100 - t}%`,
  onMark: (t) => `, on the ${t} mark`,
  smallest: "That side is at its smallest.",
  readerSmallest: "The reader is at its smallest. It cannot fold.",
  folded: (t) => `${t} folded to a rail.`,
  show: (t) => `Show the ${t}`,
  back: (t) => `Back to ${t}.`,
  reset: (t) => `Reset to ${t}`,
  wasReset: (t) => `Reset to this view's default, ${t}.`,
  remembered: "Remembered for this view on this device.",
  stacked: "Under 900 px the sides stack: the reader on top.",
  reader: "Reader",
  keys: "← → move 5% and stop on any third or half they cross · Home takes the reader to its smallest · End folds the other side · Enter folds it or brings the last split back · double-click or Reset returns to the default."
}, Ms = {
  bold: "Bold (Ctrl+B)",
  italic: "Italic (Ctrl+I)",
  link: "Link (Ctrl+K)",
  linkTo: (t) => `Link "${t}" to`,
  addLink: "Add link",
  saveLink: "Save link",
  leaveUnlinked: "Leave unlinked",
  removeLink: "Remove link",
  linkGoesTo: "Link goes to",
  linkHow: "Enter opens it · Ctrl+K edits it",
  badLink: { what: "This is not a web, mail or page address.", fix: "Start it with https://, mailto: or #." },
  pickWords: "Select words first, or put the caret inside a word.",
  made: (t, e) => `Made ${t}: "${e}".`,
  removed: (t, e) => `Removed ${t}: "${e}".`,
  linked: (t) => `Linked "${t}".`,
  unlinked: (t) => `Removed the link from "${t}".`,
  paragraphOf: (t, e) => `Paragraph ${t} of ${e}`,
  picked: "picked",
  pickedN: (t) => `${t} paragraphs picked. Alt + arrows move them; Join makes one.`,
  nothingPicked: "Nothing picked",
  pickCleared: "Pick cleared.",
  moved: (t, e, s, a, r) => t > 1 ? `${t} paragraphs moved ${e}: now paragraphs ${s}–${a} of ${r}. Focus moved with them.` : `Moved ${e}: now paragraph ${s} of ${r}. Focus moved with it.`,
  alreadyFirst: "Already first.",
  alreadyLast: "Already last.",
  split: (t, e) => `Split into paragraphs ${t} and ${e}. Each keeps its own tag and sources.`,
  splitWhere: "Put the caret inside the paragraph to split it.",
  joined: (t, e) => `Joined ${t} paragraphs into paragraph ${e}.`,
  moveUp: "Move up",
  moveDown: "Move down",
  splitHere: "Split at the caret",
  joinNext: "Join with the next",
  joinPicked: "Join into one",
  more: (t) => `More for paragraph ${t}`,
  copy: "Copy",
  tag: "Tag",
  selectionBar: "Selection",
  /** Joining paragraphs that carry different tags asks which leads; the lower-sureness tag is picked first. */
  whichTag: "Which status tag leads the joined paragraph?",
  whichTagBody: "These paragraphs carry different status tags. The joined paragraph keeps one. The less sure tag is picked first, so nothing reads surer than it is.",
  keepApart: "Keep them apart",
  joinWith: (t) => `Join, led by ${t}`,
  shortcuts: "Shortcuts · inside the editor only · Cmd on a Mac",
  keyList: [
    ["Ctrl B", "Bold the selection or the word"],
    ["Ctrl I", "Italic, the same way"],
    ["Ctrl K", "Add a link, or edit the one here"],
    ["Shift ↑ ↓", "At an edge, pick across paragraphs"],
    ["Alt ↑ ↓", "Move the picked ones; focus moves too"],
    ["Enter · ⌫", "Split · at the start, join with the one above"],
    ["Esc", "Clear the pick, then finish"]
  ],
  showsAs: "Shows as",
  editHint: "Enter splits · Backspace at the start joins · Shift + ↑ ↓ at an edge picks across · Alt + ↑ ↓ moves."
}, We = ["public", "company", "reading", "proposal", "illustrative"];
function Ts(t) {
  return t.slice().sort((e, s) => We.indexOf(s) - We.indexOf(e))[0];
}
const Ke = {
  label: "A broken panel, state by state",
  steps: [
    { label: "1 · First failure", head: "This part didn't load.", note: "Try 1 of 3 · by hand only", button: "Retry", down: !0 },
    { label: "2 · Retrying", head: "Trying again now.", note: "", button: "Retrying…", down: !0, busy: !0 },
    { label: "3 · Failed again", head: "Still not loading.", note: "Try 2 of 3 · the details now help support", button: "Retry", down: !0 },
    { label: "After 3 tries", head: "No more tries by themselves.", note: "Try again when you are ready.", button: "Try again", down: !0 },
    { label: "4 · Recovered", head: "Back to normal.", note: '"Loaded on try 2" folds on the next action. Focus goes to the panel title.', button: "", down: !1 }
  ]
}, K = {
  kinds: { added: "Added", removed: "Removed", changed: "Changed", same: "Same" },
  label: (t, e) => `Changes from ${t} to ${e}`,
  summary: (t, e, s) => {
    const a = t + e + s;
    if (!a) return "No changes: the two versions are the same.";
    const r = [s ? `${s} changed` : "", t ? `${t} added` : "", e ? `${e} removed` : ""].filter(Boolean);
    return `${a} ${a === 1 ? "line differs" : "lines differ"}: ${r.join(", ")}.`;
  },
  wordsOut: "Taken out:",
  wordsIn: "Put in:",
  earlier: "Earlier:",
  current: "Current:",
  line: (t) => `Line ${t}`,
  up: (t) => `up ${t}`,
  down: (t) => `down ${t}`,
  badJson: (t) => `The ${t} version is not valid JSON, so it is compared as plain lines.`,
  views: { split: "Side by side", unified: "One column" }
}, Je = (t) => new Set(t.toLowerCase().match(/[a-z\u00c0-\uffff]+/g) ?? []);
function Ot(t, e) {
  const s = Je(t), a = Je(e);
  if (!s.size && !a.size) return !0;
  const r = [...s].filter((h) => a.has(h)).length;
  return r / (s.size + a.size - r) >= 0.5;
}
function Bt(t, e) {
  const s = [];
  let a = 0, r = 0, h = [], i = [];
  const o = () => {
    let l = 0;
    for (const _ of h) {
      const u = i.findIndex((y, x) => x >= l && Ot(t[_], e[y]));
      if (u < 0) {
        s.push({ kind: "removed", before: t[_], beforeLine: _ + 1 });
        continue;
      }
      for (const y of i.slice(l, u)) s.push({ kind: "added", after: e[y], afterLine: y + 1 });
      s.push({ kind: "changed", before: t[_], after: e[i[u]], beforeLine: _ + 1, afterLine: i[u] + 1 }), l = u + 1;
    }
    for (const _ of i.slice(l)) s.push({ kind: "added", after: e[_], afterLine: _ + 1 });
    h = [], i = [];
  };
  for (const [l] of Lt(t, e))
    l === "same" ? (o(), s.push({ kind: "same", before: t[a], after: e[r], beforeLine: a + 1, afterLine: r + 1 }), a++, r++) : l === "out" ? h.push(a++) : i.push(r++);
  return o(), s;
}
function qe(t) {
  try {
    return JSON.stringify(JSON.parse(t), null, 2).split(`
`);
  } catch {
    return null;
  }
}
const Ht = /[−-]?\d[\d,]*(?:\.\d+)?/g, Ge = (t) => {
  const e = t.match(Ht);
  return e ? e[e.length - 1] : null;
};
function jt(t, e) {
  const s = Ge(t), a = Ge(e);
  if (!s || !a) return null;
  const r = (l) => Number(l.replace(/,/g, "").replace(se, "-")), h = Math.max(...[s, a].map((l) => (l.split(".")[1] ?? "").length)), i = r(a) - r(s);
  if (!Number.isFinite(i) || i === 0) return null;
  const o = Math.abs(i).toFixed(h);
  return i > 0 ? K.up(o) : K.down(o);
}
const Ls = yt(function({ before: e, after: s, kind: a = "prose", beforeLabel: r, afterLabel: h, layout: i = "auto", className: o }, l) {
  const { rows: _, notes: u } = Pe(() => {
    const c = (N) => N.split(/\r?\n/).map((k) => a === "json" ? k : k.trim()).filter((k, M, F) => a === "json" || k !== "" || M > 0 && F[M - 1] !== ""), g = [];
    let v = c(e), w = c(s);
    if (a === "json") {
      const N = qe(e), k = qe(s);
      N ? v = N : g.push(K.badJson("earlier")), k ? w = k : g.push(K.badJson("current"));
    }
    return { rows: Bt(v, w), notes: g };
  }, [e, s, a]), y = (c) => _.filter((g) => g.kind === c).length, x = (c, g) => c.kind !== "changed" ? c[g] : Ct(c.before, c.after).filter((w) => w.kind === "same" || w.kind === (g === "before" ? "out" : "in")).map((w, N) => {
    const k = N ? " " : "";
    return w.kind === "same" ? /* @__PURE__ */ d("span", { children: [
      k,
      w.text
    ] }, N) : w.kind === "out" ? /* @__PURE__ */ d("span", { children: [
      k,
      /* @__PURE__ */ d("del", { className: "sd-diffv__out", children: [
        /* @__PURE__ */ d("span", { className: "sd-vh", children: [
          K.wordsOut,
          " "
        ] }),
        w.text
      ] })
    ] }, N) : /* @__PURE__ */ d("span", { children: [
      k,
      /* @__PURE__ */ d("ins", { className: "sd-diffv__in", children: [
        /* @__PURE__ */ d("span", { className: "sd-vh", children: [
          K.wordsIn,
          " "
        ] }),
        w.text
      ] })
    ] }, N);
  }), m = (c, g) => {
    const v = g === "before" ? c.beforeLine : c.afterLine;
    if (v == null) return /* @__PURE__ */ n("div", { className: S("sd-diffv__cell is-empty", `is-${g}`), "aria-hidden": "true" });
    const w = g === "after" && a === "figure" && c.kind === "changed" ? jt(c.before, c.after) : null;
    return /* @__PURE__ */ d("div", { className: S("sd-diffv__cell", `is-${g}`), "aria-hidden": c.kind === "same" && g === "before" ? !0 : void 0, children: [
      /* @__PURE__ */ d("span", { className: "sd-diffv__n", children: [
        /* @__PURE__ */ n("span", { className: "sd-vh", children: K.line(v) }),
        /* @__PURE__ */ n("span", { "aria-hidden": "true", children: v })
      ] }),
      /* @__PURE__ */ n("span", { className: "sd-diffv__side", children: g === "before" ? K.earlier : K.current }),
      /* @__PURE__ */ d("span", { className: "sd-diffv__text", children: [
        x(c, g),
        w && /* @__PURE__ */ d("span", { className: "sd-diffv__move", children: [
          " (",
          w,
          ")"
        ] })
      ] })
    ] });
  };
  return /* @__PURE__ */ n("div", { ref: l, className: S("sd-diffv", `is-${a}`, `is-${i}`, o), children: /* @__PURE__ */ d("div", { className: "sd-diffv__body", children: [
    /* @__PURE__ */ n("p", { className: "sd-diffv__sum", children: K.summary(y("added"), y("removed"), y("changed")) }),
    u.map((c) => /* @__PURE__ */ n("p", { className: "sd-diffv__note", children: c }, c)),
    /* @__PURE__ */ d("div", { className: "sd-diffv__head", "aria-hidden": "true", children: [
      /* @__PURE__ */ n("span", {}),
      /* @__PURE__ */ n("span", { children: r }),
      /* @__PURE__ */ n("span", { children: h })
    ] }),
    /* @__PURE__ */ n("ol", { className: "sd-diffv__rows", "aria-label": K.label(r, h), children: _.map((c, g) => /* @__PURE__ */ d("li", { className: S("sd-diffv__row", `is-${c.kind}`), children: [
      /* @__PURE__ */ n("span", { className: S("sd-diffv__tag", c.kind === "same" && "sd-vh"), children: K.kinds[c.kind] }),
      m(c, "before"),
      m(c, "after")
    ] }, g)) })
  ] }) });
});
function at(t, e = "") {
  let s = 0;
  for (const a of `${t}|${e}`) s = s * 31 + a.charCodeAt(0) >>> 0;
  return `SD-PANEL-${(s % 65535).toString(16).toUpperCase().padStart(4, "0")}`;
}
let Ut = 0;
const it = (t) => t.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }), rt = () => typeof location < "u" ? location.href : "";
async function ot(t) {
  try {
    if (typeof navigator < "u" && navigator.clipboard)
      return await navigator.clipboard.writeText(t), !0;
  } catch {
  }
  return !1;
}
class Cs extends St {
  constructor() {
    super(...arguments), this.state = this.props.previewDown ? { error: new Error("the panel data arrived in an older shape (example)"), stack: "", tries: this.props.previewDown, at: /* @__PURE__ */ new Date(), retrying: !!this.props.previewRetrying, loadedOn: null, copied: "" } : { error: null, stack: "", tries: 0, at: null, retrying: !1, loadedOn: this.props.previewLoadedOn ?? null, copied: "" }, this.title = null, this.recovering = !1, this.titleId = `sd-pb-${++Ut}`, this.retry = async () => {
      var e, s;
      if (!this.state.retrying) {
        this.setState({ retrying: !0, copied: "" });
        try {
          await ((s = (e = this.props).onRetry) == null ? void 0 : s.call(e));
        } catch {
        }
        this.recovering = !0, this.setState((a) => ({ error: null, retrying: !1, loadedOn: a.tries + 1 }));
      }
    }, this.copy = async () => {
      const e = await ot(this.details());
      this.setState({ copied: e ? "ok" : "blocked" });
    }, this.fold = () => {
      this.state.loadedOn !== null && !this.state.error && this.setState({ loadedOn: null });
    };
  }
  static getDerivedStateFromError(e) {
    return { error: e, retrying: !1, loadedOn: null };
  }
  componentDidCatch(e, s) {
    var a, r;
    this.recovering = !1, this.setState((h) => ({ tries: h.tries + 1, at: /* @__PURE__ */ new Date(), stack: s.componentStack ?? "" })), (r = (a = this.props).onError) == null || r.call(a, e, s);
  }
  componentDidUpdate() {
    var e;
    this.recovering && !this.state.error && (this.recovering = !1, (e = this.title) == null || e.focus());
  }
  details() {
    var r;
    const { title: e, code: s, link: a } = this.props;
    return I.details(s ?? at(e, (r = this.state.error) == null ? void 0 : r.message), e, this.state.at ? it(this.state.at) : "", a ?? rt());
  }
  render() {
    const { title: e, headingLevel: s = 3, children: a, mode: r = "reader", stillWorks: h = I.stillWorks, className: i } = this.props, { error: o, tries: l, retrying: _, loadedOn: u, copied: y, stack: x } = this.state, m = `h${s}`, c = l >= $e, g = _ ? I.retrying : c ? I.outOfTries : l >= 2 ? I.stillDown : I.down, v = _ ? Math.min($e, l + 1) : Math.min($e, l);
    return /* @__PURE__ */ d("section", { className: S("sd-pb", o && "is-down", i), "aria-labelledby": this.props.regionLabel ? void 0 : this.titleId, "aria-label": this.props.regionLabel, onPointerDownCapture: this.fold, onKeyDownCapture: this.fold, children: [
      /* @__PURE__ */ d("div", { className: "sd-pb__top", children: [
        /* @__PURE__ */ n(m, { className: "sd-pb__title", id: this.titleId, tabIndex: -1, ref: (w) => {
          this.title = w;
        }, children: e }),
        o && /* @__PURE__ */ n("span", { className: "sd-pb__try", children: I.tryOf(v, $e) })
      ] }),
      /* @__PURE__ */ n("p", { className: "sd-vh", "aria-live": "polite", children: o && l === 1 ? I.announce(e) : "" }),
      o ? /* @__PURE__ */ d("div", { className: "sd-pb__down", "aria-busy": _ || void 0, children: [
        /* @__PURE__ */ n("p", { className: "sd-pb__head", children: g }),
        /* @__PURE__ */ n("p", { className: "sd-pb__works", children: h }),
        /* @__PURE__ */ d("div", { className: "sd-pb__acts", children: [
          /* @__PURE__ */ n(V, { variant: "secondary", icon: /* @__PURE__ */ n(J, { name: "retry", size: 18 }), onClick: this.retry, "aria-disabled": _ || void 0, children: _ ? I.retryingLabel : c ? I.tryAgain : I.retry }),
          /* @__PURE__ */ n(V, { variant: "quiet", icon: /* @__PURE__ */ n(J, { name: "copy", size: 18 }), onClick: this.copy, children: I.copyDetails })
        ] }),
        /* @__PURE__ */ n("p", { className: "sd-pb__copied", role: "status", children: y === "ok" ? I.copied : y === "blocked" ? I.copyFailed : "" }),
        y === "blocked" && /* @__PURE__ */ n("p", { className: "sd-pb__plain", children: this.details() }),
        r === "editor" && /* @__PURE__ */ d("details", { className: "sd-pb__details", children: [
          /* @__PURE__ */ n("summary", { children: I.openDetails }),
          /* @__PURE__ */ n("pre", { className: "sd-pb__pre", children: `${this.details()}
${o.name}: ${o.message}${x}` })
        ] })
      ] }) : /* @__PURE__ */ d(Z, { children: [
        u !== null && /* @__PURE__ */ n("p", { className: "sd-pb__loaded", role: "status", children: I.loadedOn(u) }),
        a
      ] })
    ] });
  }
}
function As({ listHref: t, onReload: e, code: s, link: a, className: r }) {
  const [h, i] = j(""), [o] = j(() => /* @__PURE__ */ new Date()), l = a ?? rt(), _ = I.details(s ?? at("page", l), "whole page", it(o), l), u = At.serverFault();
  return /* @__PURE__ */ d("div", { className: S("sd-pagefb", r), role: "alert", children: [
    /* @__PURE__ */ n("h1", { className: "sd-pagefb__title", children: I.pageTitle }),
    /* @__PURE__ */ d("p", { className: "sd-pagefb__side", children: [
      u.what,
      " ",
      u.fix
    ] }),
    /* @__PURE__ */ n("p", { className: "sd-pagefb__kept", children: I.pageKept }),
    /* @__PURE__ */ d("div", { className: "sd-pb__acts", children: [
      /* @__PURE__ */ n(V, { icon: /* @__PURE__ */ n(J, { name: "retry", size: 18 }), onClick: () => e ? e() : typeof location < "u" && location.reload(), children: I.reload }),
      /* @__PURE__ */ n(V, { variant: "secondary", href: t, children: I.openList }),
      /* @__PURE__ */ n(V, { variant: "quiet", icon: /* @__PURE__ */ n(J, { name: "copy", size: 18 }), onClick: async () => i(await ot(_) ? "ok" : "blocked"), children: I.copyDetails })
    ] }),
    /* @__PURE__ */ n("p", { className: "sd-pb__copied", role: "status", children: h === "ok" ? I.pageCopied : h === "blocked" ? I.copyFailed : "" }),
    h === "blocked" && /* @__PURE__ */ n("p", { className: "sd-pb__plain", children: _ })
  ] });
}
function Is({ className: t }) {
  return /* @__PURE__ */ n("ol", { className: S("sd-pbst", t), "aria-label": Ke.label, children: Ke.steps.map((e) => /* @__PURE__ */ d("li", { className: S("sd-pbst__one", e.down && "is-down"), children: [
    /* @__PURE__ */ n("span", { className: "sd-pbst__lab", children: e.label }),
    /* @__PURE__ */ n("span", { className: "sd-pbst__head", children: e.head }),
    "busy" in e && e.busy && /* @__PURE__ */ d(Z, { children: [
      /* @__PURE__ */ n("span", { className: "sd-pbst__sk is-a", "aria-hidden": "true" }),
      /* @__PURE__ */ n("span", { className: "sd-pbst__sk is-b", "aria-hidden": "true" })
    ] }),
    e.note && /* @__PURE__ */ n("span", { className: "sd-pbst__note", children: e.note }),
    e.button && /* @__PURE__ */ n("span", { className: S("sd-pbst__btn", "busy" in e && e.busy && "is-busy"), "aria-hidden": "true", children: e.button })
  ] }, e.label)) });
}
const lt = [
  { key: "currency", re: /₹|\brs\.?(?=\s|\d|$)|\binr\b/gi, name: '"₹"' },
  { key: "crore", re: /\b(cr|crore)\b\.?/gi, name: '"crore"' },
  { key: "percent", re: /%/g, name: '"%"' },
  { key: "years", re: /\b(years?|yrs?)\b/gi, name: '"years"' }
];
function Wt(t) {
  return lt.filter((e) => (e.re.lastIndex = 0, e.re.test(t))).map((e) => e.key);
}
function Re(t, e) {
  let s = String(t ?? "").trim();
  const a = [];
  if (!s) return { kind: "empty", notes: a };
  const r = Wt(e);
  for (const l of lt)
    if (l.re.lastIndex = 0, !!l.re.test(s)) {
      if (!r.includes(l.key)) return { kind: "other", found: l.name, notes: a };
      s = s.replace(l.re, ""), a.push(A.cleaned[l.key]);
    }
  let h = 1;
  /\blakh\b/i.test(s) && (s = s.replace(/\blakh\b/gi, ""), h = 1e5, a.push(A.cleaned.lakh)), /\bmillion\b/i.test(s) && (s = s.replace(/\bmillion\b/gi, ""), h = 1e6, a.push(A.cleaned.million)), /[\s  ]/.test(s) && (s = s.replace(/[\s  ]/g, ""), a.push(A.cleaned.spaces)), /,/.test(s) && (s = s.replace(/,/g, ""), a.push(A.cleaned.commas)), /^[-‐‒–]/.test(s) && (s = s.replace(/^[-‐‒–]/, se), a.push(A.cleaned.minus));
  const i = s.charAt(0) === se;
  if (i && (s = s.slice(1)), !/^(\d+\.?\d*|\.\d+)$/.test(s)) return { kind: "nan", notes: a };
  const o = parseFloat(s) * h * (i ? -1 : 1);
  return { kind: "ok", value: Number(o.toPrecision(15)), notes: a };
}
const ye = (t) => {
  const e = String(t).match(/\.(\d+)$/);
  return e ? e[1].length : 0;
}, Ve = (t, e) => {
  const s = 10 ** e;
  return Math.round(t * s) / s;
}, xe = (t) => String(Math.floor(Math.abs(t))).length;
function Ds({
  label: t,
  unit: e,
  spokenUnit: s,
  value: a,
  defaultValue: r = null,
  onChange: h,
  min: i,
  max: o,
  step: l = 1,
  bigStep: _,
  decimals: u = 0,
  fixedDecimals: y,
  audience: x = "international",
  scale: m = 1,
  currency: c,
  inWords: g,
  hint: v,
  hintSteps: w,
  stepNoun: N,
  paste: k,
  onNote: M,
  tag: F,
  example: U,
  changeUnit: Y,
  disabledReason: ne,
  readOnly: q,
  required: be,
  id: le,
  className: G
}) {
  const O = fe(le, "num"), [X, ee] = j(r), T = a === void 0 ? X : a, [B, W] = j(null), [R, ae] = j(null), [we, ie] = j(""), [ke, ve] = j(!1), de = tt(null), De = Pt() === "phone", _e = _ ?? l * 10, L = (p) => y ? Dt(p, x, u) : He(p, x, Math.max(u, ye(p))), f = (p) => {
    if (g) return g(p);
    const b = je(Math.abs(p * m), x);
    return `${p < 0 ? se : ""}${c ? `${c}${b}` : `${b} ${e}`}`;
  }, D = (p) => {
    const b = `${L(p)} ${s ?? e}`;
    if (xe(p) < 7) return b;
    const C = je(Math.abs(p * m), x);
    return `${b}, ${p < 0 ? "minus " : ""}${C}${c === "₹" ? " rupees" : c ? "" : ` ${s ?? e}`}`;
  }, H = (p) => xe(p) >= 7 ? f(p) : "", z = (p, b) => {
    a === void 0 && ee(p), ae(b), h == null || h(p, b ? { what: b.what, fix: b.fix } : null);
  }, E = (p) => {
    const b = Re(p, e);
    if (b.kind === "empty")
      W(null), z(null, be ? A.missing(L(i), L(o)) : null);
    else if (b.kind === "other")
      W(p), ae(A.otherUnit(b.found, e));
    else if (b.kind === "nan")
      W(p), ae(A.notANumber(p));
    else {
      const C = b.value;
      if (W(null), ye(C) > u) {
        const $t = Ve(C, u);
        z(C, { ...u === 0 ? A.notWhole(L(C), e) : A.tooManyDecimals(L(C), u), to: Math.max(i, Math.min(o, $t)) });
      } else C > o ? z(C, { ...A.tooHigh(L(C), L(o), e, H(o)), to: o }) : C < i ? z(C, { ...A.tooLow(L(C), L(i), e, H(i)), to: i }) : z(C, null);
    }
    return b;
  }, te = (p) => {
    let b = T ?? (p > 0 ? i : o);
    if (B !== null) {
      const C = Re(B, e);
      C.kind === "ok" && (b = C.value);
    }
    W(null), ie(""), z(Ve(Math.max(i, Math.min(o, b + p)), Math.max(u, ye(l))), null);
  };
  Ee(() => {
    T !== null && (T > o || T < i || ye(T) > u) && E(String(T));
  }, []);
  const ce = B !== null ? B : T === null ? "" : ke ? String(T).replace("-", se) : L(T), Ne = B !== null && !R ? Re(B, e) : null, Fe = Ne && Ne.kind === "ok" && L(Ne.value) !== B ? L(Ne.value) : "", mt = T !== null && T <= i, ft = T !== null && T >= o, he = !!ne, _t = i < 0, gt = (p) => {
    if (q) return;
    const b = p.key;
    b === "ArrowUp" || b === "ArrowDown" || b === "PageUp" || b === "PageDown" ? (p.preventDefault(), te(b === "ArrowUp" ? l : b === "ArrowDown" ? -l : b === "PageUp" ? _e : -_e)) : b === "Home" || b === "End" ? (p.preventDefault(), W(null), ie(""), z(b === "Home" ? i : o, null)) : b === "Enter" && B !== null && (p.preventDefault(), E(B));
  }, ze = (p) => {
    const b = E(p), C = b.kind === "other" ? A.pastedOther(p, b.found, e) : b.kind === "nan" ? A.pastedNaN(p) : b.kind === "ok" ? A.pasted(p, L(b.value), b.notes) : "";
    M ? M(C) : ie(C);
  }, bt = (p) => {
    if (q) return;
    const b = p.clipboardData.getData("text");
    p.preventDefault(), ze(b);
  }, wt = k == null ? void 0 : k.key;
  Ee(() => {
    k && ze(k.text);
  }, [wt]);
  const kt = () => {
    var b;
    const p = B ?? (T === null ? "" : String(T).replace("-", se));
    W(p.startsWith(se) ? p.slice(1) : `${se}${p}`), (b = de.current) == null || b.focus();
  }, vt = v ?? (w ? oe.rangeSteps(L(i), L(o), e, L(l), L(_e)) : A.range(L(i), L(o), e)), Oe = T !== null && !R && B === null && xe(T) >= 7, Nt = [R ? `${O}-e` : "", he ? `${O}-d` : `${O}-h`, Oe ? `${O}-w` : ""].filter(Boolean).join(" "), Be = (p) => {
    const b = p < 0 ? mt : ft;
    return /* @__PURE__ */ n(
      nt,
      {
        tabIndex: -1,
        className: S("sd-num__step", b && "is-limit"),
        disabled: he || b,
        label: p < 0 ? A.stepDown(L(l), N ?? e) : A.stepUp(L(l), N ?? e),
        icon: /* @__PURE__ */ n(J, { name: p < 0 ? "minus" : "plus", size: 18 }),
        onMouseDown: (C) => C.preventDefault(),
        onClick: () => {
          var C;
          te(p * l), (C = de.current) == null || C.focus();
        }
      }
    );
  };
  return /* @__PURE__ */ d(Et, { label: t, htmlFor: O, className: S("sd-num", R && "is-bad", he && "is-disabled", q && "is-readonly", G), children: [
    (F || U) && /* @__PURE__ */ d("div", { className: "sd-num__head", children: [
      F && /* @__PURE__ */ n(Ie, { kind: F }),
      U && /* @__PURE__ */ n("span", { className: "sd-num__example", children: It.example })
    ] }),
    /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
      !q && Be(-1),
      /* @__PURE__ */ n(
        "input",
        {
          ref: de,
          id: O,
          type: "text",
          role: "spinbutton",
          inputMode: "decimal",
          autoComplete: "off",
          className: S("sd-input", "sd-num__input", R && "is-invalid"),
          value: ce,
          disabled: he,
          readOnly: q,
          "aria-readonly": q || void 0,
          "aria-valuemin": i,
          "aria-valuemax": o,
          "aria-valuenow": T ?? void 0,
          "aria-valuetext": T === null ? void 0 : D(T),
          "aria-invalid": R ? !0 : void 0,
          "aria-describedby": Nt || void 0,
          onFocus: () => ve(!0),
          onBlur: () => {
            ve(!1), B !== null && E(B);
          },
          onChange: (p) => {
            W(p.target.value), ae(null), ie("");
          },
          onKeyDown: gt,
          onPaste: bt
        }
      ),
      /* @__PURE__ */ n("span", { className: "sd-num__unit", children: e }),
      !q && Be(1)
    ] }),
    De && _t && ke && !q && !he && /* @__PURE__ */ n("button", { type: "button", className: "sd-num__sign", "aria-label": A.sign, onMouseDown: (p) => p.preventDefault(), onClick: kt, children: "±" }),
    he ? /* @__PURE__ */ d("p", { className: "sd-num__hint", id: `${O}-d`, children: [
      /* @__PURE__ */ n(J, { name: "locked", size: 16 }),
      ne
    ] }) : /* @__PURE__ */ n("p", { className: "sd-num__hint", id: `${O}-h`, children: vt }),
    Fe && /* @__PURE__ */ n("p", { className: "sd-num__reads", children: A.readsAs(Fe, e) }),
    Oe && /* @__PURE__ */ d("p", { className: "sd-num__words", id: `${O}-w`, children: [
      A.inWords,
      " ",
      f(T)
    ] }),
    Y && T !== null && !R && /* @__PURE__ */ n("p", { className: "sd-num__change", children: A.change(T, He(Math.abs(T), x, Math.max(u, 1)), Y) }),
    /* @__PURE__ */ d("div", { "aria-live": "polite", className: "sd-num__live", children: [
      R && /* @__PURE__ */ d("p", { className: "sd-field__error sd-num__err", id: `${O}-e`, children: [
        /* @__PURE__ */ n(J, { name: "alert", size: 16 }),
        /* @__PURE__ */ d("span", { children: [
          R.what,
          " ",
          R.fix
        ] })
      ] }),
      we && /* @__PURE__ */ n("p", { className: "sd-num__note", children: we })
    ] }),
    (R == null ? void 0 : R.to) !== void 0 && /* @__PURE__ */ n(V, { variant: "secondary", size: "sm", className: "sd-num__fix", onClick: () => {
      var p;
      W(null), z(R.to, null), (p = de.current) == null || p.focus();
    }, children: A.use(L(R.to)) })
  ] });
}
function Rs({ sample: t, limit: e, error: s, disabled: a, readOnly: r, className: h }) {
  const i = oe.states, o = (_, u, y) => /* @__PURE__ */ n("span", { className: S("sd-input sd-num__input sd-numst__fake", y), "data-force": u, "aria-hidden": "true", children: _ }), l = (_, u) => /* @__PURE__ */ d("div", { className: "sd-numst__one", children: [
    /* @__PURE__ */ n("span", { className: "sd-numst__name", children: _ }),
    u
  ] });
  return /* @__PURE__ */ d("div", { className: S("sd-numst", h), children: [
    l(i.default, /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
      o(t.shown),
      /* @__PURE__ */ n("span", { className: "sd-num__unit", children: t.unit })
    ] })),
    l(i.hover, /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
      o(t.shown, "hover"),
      /* @__PURE__ */ n("span", { className: "sd-num__unit", children: t.unit })
    ] })),
    l(i.focus, /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
      o(`${t.raw}|`, "focus"),
      /* @__PURE__ */ n("span", { className: "sd-num__unit", children: t.unit })
    ] })),
    l(i.limit, /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
      o(e.shown, void 0, "is-short"),
      /* @__PURE__ */ n("span", { className: "sd-num__unit", children: e.unit }),
      /* @__PURE__ */ n(nt, { className: "sd-num__step is-limit", disabled: !0, label: oe.atLimit(e.stepLabel), icon: /* @__PURE__ */ n(J, { name: "plus", size: 18 }) })
    ] })),
    l(i.error, /* @__PURE__ */ d(Z, { children: [
      /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
        o(s.shown, void 0, "is-invalid"),
        /* @__PURE__ */ n("span", { className: "sd-num__unit", children: s.unit })
      ] }),
      /* @__PURE__ */ n("p", { className: "sd-field__error sd-num__err", children: /* @__PURE__ */ d("span", { children: [
        /* @__PURE__ */ n("b", { children: s.what }),
        " ",
        s.fix
      ] }) })
    ] })),
    l(i.disabled, /* @__PURE__ */ d(Z, { children: [
      /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
        /* @__PURE__ */ n("input", { className: "sd-input sd-num__input sd-numst__fake", type: "text", disabled: !0, value: a.shown, "aria-label": oe.disabledName(a.label), readOnly: !0 }),
        /* @__PURE__ */ n("span", { className: "sd-num__unit", children: a.unit })
      ] }),
      /* @__PURE__ */ n("p", { className: "sd-num__hint", children: a.why })
    ] })),
    l(i.readOnly, /* @__PURE__ */ d("span", { className: "sd-numst__ro", children: [
      /* @__PURE__ */ n("input", { className: "sd-numst__roin", type: "text", readOnly: !0, value: r.shown, "aria-label": oe.readOnlyName(r.label) }),
      /* @__PURE__ */ n("span", { className: "sd-num__unit", children: r.unit }),
      r.tag && /* @__PURE__ */ n(Ie, { kind: r.tag })
    ] })),
    l(i.empty, /* @__PURE__ */ d(Z, { children: [
      /* @__PURE__ */ d("div", { className: "sd-num__row", children: [
        o(""),
        /* @__PURE__ */ n("span", { className: "sd-num__unit", children: t.unit })
      ] }),
      /* @__PURE__ */ n("p", { className: "sd-num__hint", children: t.emptyHint })
    ] }))
  ] });
}
function xs({ className: t }) {
  return /* @__PURE__ */ d("div", { className: S("sd-numpad", t), "aria-hidden": "true", children: [
    ["1", "2", "3", "4", "5", "6", "7", "8", "9"].map((e) => /* @__PURE__ */ n("span", { children: e }, e)),
    /* @__PURE__ */ n("span", { className: "is-fn", children: oe.keypadSign }),
    /* @__PURE__ */ n("span", { children: "0" }),
    /* @__PURE__ */ n("span", { className: "is-fn", children: oe.keypadDot })
  ] });
}
const pe = [1 / 3, 1 / 2, 2 / 3], Kt = 0.025, Jt = 0.05, Se = { reader: 320, other: 240, stacked: 160 }, qt = 44, ue = (t) => Math.abs(t - 1 / 3) < 5e-3 ? "1/3" : Math.abs(t - 0.5) < 5e-3 ? "1/2" : Math.abs(t - 2 / 3) < 5e-3 ? "2/3" : `${Math.round(t * 100)}%`, dt = (t) => `sd-split:${t}`;
function Gt(t) {
  try {
    const e = typeof localStorage < "u" ? localStorage.getItem(dt(t)) : null;
    if (!e) return null;
    const s = JSON.parse(e);
    return typeof s.f != "number" || !(s.f > 0 && s.f < 1) ? null : { f: s.f, fold: !!s.fold, last: typeof s.last == "number" ? s.last : s.f };
  } catch {
    return null;
  }
}
function Vt(t, e) {
  try {
    typeof localStorage < "u" && localStorage.setItem(dt(t), JSON.stringify(e));
  } catch {
  }
}
function Yt(t, e) {
  const s = e ? Se.stacked : Se.reader, a = e ? Se.stacked : Se.other, r = qt / 2, h = Math.min(0.5, (s + r) / t), i = Math.max(0.5, 1 - (a + r) / t), o = Math.min(0.98, 1 - (a / 2 + r) / t);
  return { lo: h, hi: i, foldAt: o };
}
function Xt(t, e) {
  let s = t + e * Jt;
  for (const a of pe)
    e > 0 && a > t + 4e-3 && a < s - 4e-3 && (s = Math.min(s, a)), e < 0 && a < t - 4e-3 && a > s + 4e-3 && (s = Math.max(s, a));
  return s;
}
function Ye(t) {
  for (const e of pe) if (Math.abs(t - e) <= Kt) return e;
  return t;
}
function Es({ view: t, reader: e, other: s, otherName: a, defaultSplit: r = 0.5, readerName: h = P.reader, readerLink: i, layout: o = "auto", readerFolds: l = !1, className: _ }) {
  var L;
  const u = fe(void 0, "split"), [y, x] = Ft(1100), m = o === "tabs" || x < Ue.tablet, c = !m && x < Ue.landscape, g = a.toLowerCase(), [v, w] = j({ f: r, fold: !1, last: r }), [N, k] = j(""), [M, F] = j(null), [U, Y] = j("reader"), [ne, q] = j(!1), be = tt(null);
  Ee(() => {
    const f = Gt(t);
    w(f ?? { f: r, fold: !1, last: r }), k("");
  }, [t, r]);
  const le = c ? ((L = y.current) == null ? void 0 : L.clientHeight) || 640 : x, G = Yt(le, c), O = (f) => Math.max(G.lo, Math.min(G.hi, f)), X = (f) => P.place(Math.round(f * 100), g), ee = (f, D) => {
    w(f), Vt(t, f), k(D);
  }, T = () => ee({ ...v, fold: !0, last: v.fold ? v.last : v.f }, P.folded(a)), B = () => {
    const f = O(v.last || r);
    ee({ f, fold: !1, last: f }, P.back(X(f)));
  }, W = () => {
    const f = O(r);
    ee({ f, fold: !1, last: f }, P.wasReset(ue(r)));
  }, R = O(M ?? v.f), ae = pe.find((f) => Math.abs(f - R) < 5e-3), we = (f) => {
    const D = c ? "ArrowUp" : "ArrowLeft", H = c ? "ArrowDown" : "ArrowRight";
    if (f.key === D || f.key === H) {
      f.preventDefault();
      const z = Xt(v.f, f.key === H ? 1 : -1), E = O(z), te = pe.find((ce) => Math.abs(ce - E) < 5e-3);
      ee({ f: E, fold: !1, last: E }, `${X(E)}${te ? P.onMark(ue(te)) : ""}.${E !== z ? ` ${E <= G.lo ? P.readerSmallest : P.smallest}` : ""}`);
    } else f.key === "Home" && l ? (f.preventDefault(), q(!0), k(P.folded(h))) : f.key === "Home" ? (f.preventDefault(), ee({ f: G.lo, fold: !1, last: G.lo }, `${X(G.lo)}. ${P.readerSmallest}`)) : f.key === "End" ? (f.preventDefault(), T()) : f.key === "Enter" && (f.preventDefault(), v.fold ? B() : T());
  }, ie = (f) => {
    const D = y.current.getBoundingClientRect(), H = c ? D.height : D.width, z = !c && typeof getComputedStyle < "u" && getComputedStyle(y.current).direction === "rtl", E = (c ? f.clientY - D.top : f.clientX - D.left) / (H || le);
    return { at: z ? 1 - E : E, sz: H || le };
  }, ke = (f) => {
    if (f.button === 0) {
      try {
        f.currentTarget.setPointerCapture(f.pointerId);
      } catch {
      }
      be.current = { start: v.f, size: le }, F(v.f), k("");
    }
  }, ve = (f) => {
    M === null || !y.current || F(Ye(ie(f).at));
  }, de = (f) => {
    if (M === null || !y.current) return;
    const D = ie(f).at;
    if (F(null), be.current = null, D >= G.foldAt) {
      T();
      return;
    }
    const H = O(Ye(D)), z = pe.find((E) => Math.abs(E - H) < 5e-3);
    ee({ f: H, fold: !1, last: H }, `${X(H)}${z ? P.onMark(ue(z)) : ""}.`);
  }, De = N || `${X(R)}${ae ? P.onMark(ue(ae)) : ""}.`, _e = Math.max(10, Math.min(90, Math.round(R * 100)));
  if (m) {
    const f = [["reader", h], ["other", a]];
    return /* @__PURE__ */ d("div", { ref: y, className: S("sd-split", "is-tabs", _), children: [
      /* @__PURE__ */ n("div", { className: "sd-split__tabs", role: "tablist", "aria-label": P.resize(g), children: f.map(([D, H], z) => /* @__PURE__ */ n(
        "button",
        {
          type: "button",
          role: "tab",
          id: `${u}-t${D}`,
          "aria-controls": `${u}-p${D}`,
          "aria-selected": U === D,
          tabIndex: U === D ? 0 : -1,
          className: "sd-split__tab",
          onClick: () => Y(D),
          onKeyDown: (E) => {
            var te;
            if (E.key === "ArrowRight" || E.key === "ArrowLeft") {
              E.preventDefault();
              const ce = f[(z + 1) % 2][0];
              Y(ce), (te = document.getElementById(`${u}-t${ce}`)) == null || te.focus();
            }
          },
          children: H
        },
        D
      )) }),
      /* @__PURE__ */ d("div", { className: "sd-split__panel", role: "tabpanel", id: `${u}-preader`, "aria-labelledby": `${u}-treader`, hidden: U !== "reader", children: [
        e,
        i && /* @__PURE__ */ n("button", { type: "button", className: "sd-btn sd-btn--secondary sd-split__open", onClick: () => {
          var D;
          Y("other"), (D = document.getElementById(`${u}-tother`)) == null || D.focus();
        }, children: i })
      ] }),
      /* @__PURE__ */ n("div", { className: "sd-split__panel", role: "tabpanel", id: `${u}-pother`, "aria-labelledby": `${u}-tother`, hidden: U !== "other", children: s })
    ] });
  }
  return /* @__PURE__ */ d("div", { className: S("sd-split-wrap", _), children: [
    /* @__PURE__ */ d("div", { ref: y, className: S("sd-split", c ? "is-stacked" : "is-side", ne ? "is-rfolded" : v.fold && M === null ? "is-folded" : `sd-split--p${_e}`, M !== null && "is-dragging"), children: [
      ne && /* @__PURE__ */ d("button", { type: "button", className: "sd-split__rail is-reader", onClick: () => {
        q(!1), k(P.back(X(v.f)));
      }, "aria-controls": `${u}-a`, "aria-expanded": "false", children: [
        /* @__PURE__ */ n(J, { name: c ? "chevronDown" : "chevronRight", size: 18 }),
        /* @__PURE__ */ n("span", { className: "sd-split__railname", children: P.show(h.toLowerCase()) })
      ] }),
      /* @__PURE__ */ n("section", { className: "sd-split__side sd-split__reader", id: `${u}-a`, "aria-label": h, hidden: ne, children: e }),
      ne ? null : v.fold && M === null ? /* @__PURE__ */ d("button", { type: "button", className: "sd-split__rail", onClick: B, "aria-controls": `${u}-b`, "aria-expanded": "false", children: [
        /* @__PURE__ */ n(J, { name: c ? "chevronUp" : "chevronLeft", size: 18 }),
        /* @__PURE__ */ n("span", { className: "sd-split__railname", children: P.show(g) })
      ] }) : /* @__PURE__ */ d(
        "div",
        {
          className: "sd-split__divider",
          role: "separator",
          tabIndex: 0,
          "aria-orientation": c ? "horizontal" : "vertical",
          "aria-label": P.resize(g),
          "aria-controls": `${u}-a`,
          "aria-valuemin": Math.round(G.lo * 100),
          "aria-valuemax": Math.round(G.hi * 100),
          "aria-valuenow": Math.round(R * 100),
          "aria-valuetext": X(R),
          onKeyDown: we,
          onPointerDown: ke,
          onPointerMove: ve,
          onPointerUp: de,
          onPointerCancel: () => F(null),
          onDoubleClick: W,
          children: [
            /* @__PURE__ */ n("span", { className: "sd-split__line", "aria-hidden": "true" }),
            /* @__PURE__ */ n("span", { className: "sd-split__grip", "aria-hidden": "true" })
          ]
        }
      ),
      /* @__PURE__ */ n("section", { className: "sd-split__side sd-split__other", id: `${u}-b`, "aria-label": a, hidden: v.fold && M === null, children: s }),
      M !== null && pe.map((f) => /* @__PURE__ */ n("span", { className: S("sd-split__mark", `is-m${Math.round(f * 100)}`), "aria-hidden": "true", children: ue(f) }, f))
    ] }),
    /* @__PURE__ */ d("div", { className: "sd-split__foot", children: [
      /* @__PURE__ */ n("p", { className: "sd-split__status", role: "status", children: De }),
      /* @__PURE__ */ d("p", { className: "sd-split__memo", children: [
        c ? `${P.stacked} ` : "",
        P.remembered
      ] }),
      /* @__PURE__ */ n(V, { variant: "quiet", size: "sm", onClick: W, children: P.reset(ue(r)) })
    ] })
  ] });
}
const Qt = [["Rest", ""], ["Hover · hit area shows", "is-hover"], ["Keyboard focus", "is-focus"], ["Dragging · settles on 2/3", "is-drag"], ["At the smallest · dashed", "is-min"], ["Folded · rail", "is-fold"]];
function Ps({ className: t }) {
  return /* @__PURE__ */ n("div", { className: S("sd-splitst", t), children: Qt.map(([e, s]) => /* @__PURE__ */ d("div", { className: "sd-splitst__one", children: [
    /* @__PURE__ */ n("span", { className: "sd-splitst__lab", children: e }),
    /* @__PURE__ */ d("div", { className: S("sd-splitst__box", s), "data-force": s === "is-hover" ? "hover" : s === "is-focus" ? "focus" : void 0, "aria-hidden": "true", children: [
      /* @__PURE__ */ d("span", { className: "sd-splitst__a", children: [
        /* @__PURE__ */ n("i", {}),
        /* @__PURE__ */ n("i", {})
      ] }),
      s !== "is-fold" && /* @__PURE__ */ n("span", { className: "sd-splitst__d", children: /* @__PURE__ */ n("b", {}) }),
      s === "is-fold" ? /* @__PURE__ */ n("span", { className: "sd-splitst__rail" }) : /* @__PURE__ */ n("span", { className: "sd-splitst__z", children: /* @__PURE__ */ n("i", {}) })
    ] })
  ] }, e)) });
}
const Zt = Object.fromEntries(Object.entries(Le).map(([t, e]) => [e.toLowerCase(), t]));
function es(t) {
  const e = t.trim();
  return /^(https?:|mailto:)/i.test(e) ? e : /^[a-z][a-z0-9+.-]*:/i.test(e) || /^\/\//.test(e) ? null : e || null;
}
function ts(t) {
  const e = t.trim();
  return /^https?:/i.test(e) ? e : /^[a-z][a-z0-9+.-]*:/i.test(e) || /^\/\//.test(e) ? null : e || null;
}
const Xe = /<([a-z][a-z0-9-]*)\b[^>]*>[\s\S]*?<\/\1\s*>/gi, ge = /<\/?[a-z][a-z0-9-]*\b[^>]*\/?>|<!--[\s\S]*?-->/gi, ct = (t) => t.replace(ge, " ").replace(/\s+/g, " ").trim();
function re(t, e, s = []) {
  let a = t;
  if (ge.test(a)) {
    ge.lastIndex = 0;
    const r = ct((a.match(Xe) ?? []).join(" "));
    s.push({ kind: "html", line: e, text: $.noteHtml(e, r) }), a = a.replace(Xe, "").replace(ge, "");
  }
  return ge.lastIndex = 0, Te(a, e, s);
}
function Te(t, e, s) {
  const a = [];
  let r = "";
  const h = () => {
    r && (a.push({ t: "text", v: r }), r = "");
  };
  let i = 0;
  for (; i < t.length; ) {
    const o = t.slice(i);
    let l;
    if (o[0] === "\\" && o.length > 1 && /[\\`*_[\]()#!|-]/.test(o[1])) {
      r += o[1], i += 2;
      continue;
    }
    if (l = o.match(/^`([^`]+)`/)) {
      h(), a.push({ t: "code", v: l[1] }), i += l[0].length;
      continue;
    }
    if (l = o.match(/^\[\^([^\]\s]+)\]/)) {
      h(), a.push({ t: "cite", id: l[1] }), i += l[0].length;
      continue;
    }
    if (l = o.match(/^\[tag:\s*([^\]]+?)\s*\]/i)) {
      h();
      const _ = Zt[l[1].toLowerCase()];
      _ ? a.push({ t: "tag", kind: _ }) : (a.push({ t: "unknownTag", asked: l[1] }), s.push({ kind: "tag", line: e, text: $.noteTag(e, l[1]) })), i += l[0].length;
      continue;
    }
    if (l = o.match(/^\[([^\]]+)\]\(([^)\s]*)(?:\s+"[^"]*")?\)/)) {
      h();
      const _ = es(l[2]), u = Te(l[1], e, s);
      _ ? a.push({ t: "link", href: _, c: u }) : (s.push({ kind: "link", line: e, text: $.noteLink(e) }), a.push(...u)), i += l[0].length;
      continue;
    }
    if (l = o.match(/^(\*\*|__)(?=\S)([\s\S]+?\S)\1/)) {
      h(), a.push({ t: "strong", c: Te(l[2], e, s) }), i += l[0].length;
      continue;
    }
    if ((l = o.match(/^(\*|_)(?=\S)([\s\S]+?\S)\1(?![*_\w])/)) && !(l[1] === "_" && /\w$/.test(t.slice(0, i)))) {
      h(), a.push({ t: "em", c: Te(l[2], e, s) }), i += l[0].length;
      continue;
    }
    r += o[0], i += 1;
  }
  return h(), a;
}
const Qe = (t) => t.trim().replace(/^\|/, "").replace(/\|$/, "").split(new RegExp("(?<!\\\\)\\|")).map((e) => e.trim().replace(/\\\|/g, "|")), ss = (t) => /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(t), ht = (t) => t.map((e) => "v" in e ? e.v : "c" in e ? ht(e.c) : "").join("");
function ut(t) {
  const e = t.replace(/\r\n?/g, `
`).split(`
`), s = [], a = [], r = {};
  let h = "", i = 0;
  const o = () => i + 1, l = (m) => m === void 0 || !m.trim(), _ = (m) => /^\s{0,3}(#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||!\[|<|\[\^[^\]]+\]:)/.test(m);
  for (; i < e.length; ) {
    const m = e[i];
    if (l(m)) {
      i++;
      continue;
    }
    let c;
    if (c = m.match(/^\s{0,3}\[\^([^\]\s]+)\]:\s*(.*)$/)) {
      r[c[1]] = c[2].trim(), i++;
      continue;
    }
    if (/^\s{0,3}<(?:[a-z!/])/i.test(m)) {
      const w = o();
      let N = "";
      for (; i < e.length && !l(e[i]) && (o() === w || !_(e[i]) || /^\s{0,3}</.test(e[i])); )
        N += `${e[i]} `, i++;
      s.push({ kind: "html", line: w, text: $.noteHtml(w, ct(N)) });
      continue;
    }
    if (c = m.match(/^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$/)) {
      const w = Math.min(3, c[1].length), N = re(c[2], o(), s);
      a.push({ t: "heading", level: w, c: N, line: o() }), h = ht(N), i++;
      continue;
    }
    if (c = m.match(/^\s{0,3}!\[([^\]]*)\]\(([^)\s]*)(?:\s+"[^"]*")?\)\s*$/)) {
      const w = ts(c[2]), N = c[1].trim();
      w ? N ? a.push({ t: "figure", alt: N, src: w, line: o() }) : (a.push({ t: "held", src: w, line: o() }), s.push({ kind: "image", line: o(), text: $.noteImage(o()) })) : s.push({ kind: "link", line: o(), text: $.noteLink(o()) }), i++;
      continue;
    }
    if (/^\s{0,3}>/.test(m)) {
      const w = o();
      let N = "";
      for (; i < e.length && /^\s{0,3}>/.test(e[i]); )
        N += `${e[i].replace(/^\s{0,3}>\s?/, "")} `, i++;
      a.push({ t: "quote", c: re(N.trim(), w, s), line: w });
      continue;
    }
    if (/^\s{0,3}\|/.test(m) && i + 1 < e.length && ss(e[i + 1])) {
      const w = o(), N = Qe(m);
      i += 2;
      const k = [];
      for (; i < e.length && /^\s{0,3}\|/.test(e[i]); ) {
        const M = Qe(e[i]);
        M.length !== N.length && s.push({ kind: "table", line: o(), text: $.noteTable(o(), M.length, w, N.length) });
        const F = N.map((U, Y) => M[Y] ?? "");
        k.push(F.map((U) => re(U, o(), s))), i++;
      }
      a.push({ t: "table", head: N.map((M) => re(M, w, s)), rows: k, line: w, caption: h });
      continue;
    }
    if (c = m.match(/^(\s*)([-*+]|\d+[.)])\s+/)) {
      const w = o(), N = /\d/.test(c[2]), k = [];
      for (; i < e.length; ) {
        const M = e[i].match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/);
        if (!M) {
          if (!l(e[i]) && !_(e[i]) && k.length) {
            ns(k).c.push({ t: "text", v: " " }, ...re(e[i].trim(), o(), s)), i++;
            continue;
          }
          break;
        }
        const F = Math.floor(M[1].replace(/\t/g, "  ").length / 2), U = { c: re(M[3], o(), s), items: [] };
        F === 0 || !k.length ? k.push(U) : (F > 1 && s.push({ kind: "deep", line: o(), text: $.noteDeep(o()) }), k[k.length - 1].items.push(U)), i++;
      }
      a.push({ t: "list", ordered: N, items: k, line: w });
      continue;
    }
    const g = o();
    let v = m.trim();
    for (i++; i < e.length && !l(e[i]) && !_(e[i]); )
      v += ` ${e[i].trim()}`, i++;
    a.push({ t: "para", c: re(v, g, s), line: g });
  }
  const u = {}, y = (m, c) => m.forEach((g) => {
    g.t === "cite" ? (g.id in u || (u[g.id] = Object.keys(u).length + 1), !(g.id in r) && !s.some((v) => v.kind === "footnote" && v.text.includes(`[^${g.id}]`)) && s.push({ kind: "footnote", line: c, text: $.noteFootnote(c, g.id) })) : "c" in g && y(g.c, c);
  }), x = (m, c) => m.forEach((g) => {
    y(g.c, c), x(g.items, c);
  });
  for (const m of a)
    m.t === "heading" || m.t === "para" || m.t === "quote" ? y(m.c, m.line) : m.t === "list" ? x(m.items, m.line) : m.t === "table" && (m.head.forEach((c) => y(c, m.line)), m.rows.forEach((c) => c.forEach((g) => y(g, m.line))));
  return s.sort((m, c) => m.line - c.line), { blocks: a, sources: r, order: u, notes: s, blocksPublish: a.some((m) => m.t === "held") };
}
function ns(t) {
  const e = t[t.length - 1];
  return e.items.length ? e.items[e.items.length - 1] : e;
}
function me(t) {
  return t.map((e) => e.t === "text" || e.t === "code" ? e.v : e.t === "tag" ? Le[e.kind] : e.t === "unknownTag" ? e.asked : e.t === "cite" ? "" : me(e.c)).join("");
}
const as = Mt(() => import("../signal-desk-ui.js").then((t) => ({ default: t.Table })));
function Fs({ source: t, mode: e = "reader", state: s = "ready", errorDetail: a, onRetry: r, topLevel: h = 2, figures: i = {}, label: o, highlightLine: l, compact: _, holdLine: u = !0, drawn: y, className: x }) {
  const m = S(x, y && "sd-md--drawn", y && _ && "sd-md--drawn-phone"), c = Pe(() => ut(t), [t]), g = fe(void 0, "md"), v = e === "editor", w = c.blocks.find((k) => k.t === "heading"), N = o ?? (w && w.t === "heading" ? me(w.c) : void 0);
  return s === "error" ? /* @__PURE__ */ n("section", { className: S("sd-md", "is-error", m), "aria-label": N, children: /* @__PURE__ */ d("div", { className: "sd-md__down", children: [
    /* @__PURE__ */ n("p", { className: "sd-md__downhead", children: $.failedWhat }),
    /* @__PURE__ */ n("p", { children: $.failedFix }),
    v && a && /* @__PURE__ */ n("p", { className: "sd-md__detail", children: a }),
    r && /* @__PURE__ */ n(V, { variant: "secondary", icon: /* @__PURE__ */ n(J, { name: "retry", size: 18 }), onClick: r, children: zt.tryAgain })
  ] }) }) : s === "loading" ? /* @__PURE__ */ d("section", { className: S("sd-md", "is-loading", m), "aria-label": N, "aria-busy": "true", children: [
    w && et(w, c, { uid: g, editor: v, topLevel: h, figures: i, partial: !0, compact: !!_ }),
    /* @__PURE__ */ n("p", { className: "sd-md__state", role: "status", children: $.loading }),
    /* @__PURE__ */ n(Ae, { label: $.loading })
  ] }) : /* @__PURE__ */ d("section", { className: S("sd-md", s === "partial" && "is-partial", m), "aria-label": N, "aria-busy": s === "partial" || void 0, children: [
    s === "partial" && /* @__PURE__ */ n("p", { className: "sd-md__state", role: "status", children: $.partial }),
    c.blocks.map((k, M) => {
      const F = et(k, c, { uid: g, editor: v, topLevel: h, figures: i, partial: s === "partial", compact: !!_ });
      return k.line === l ? /* @__PURE__ */ n("div", { className: "sd-md__pick", children: F }, M) : /* @__PURE__ */ n(Me, { children: F }, M);
    }),
    v && c.notes.length > 0 && /* @__PURE__ */ d("div", { className: "sd-md__notes", role: "group", "aria-label": $.editorNotes, children: [
      /* @__PURE__ */ n("p", { className: "sd-md__noteshead", children: $.notes(c.notes.length) }),
      !_ && /* @__PURE__ */ n("ul", { children: c.notes.map((k, M) => /* @__PURE__ */ d("li", { children: [
        /* @__PURE__ */ n("span", { children: k.text }),
        k.kind === "image" && /* @__PURE__ */ d(Z, { children: [
          " ",
          /* @__PURE__ */ n("span", { children: $.noteImageFix })
        ] })
      ] }, M)) }),
      !_ && u && c.blocksPublish && /* @__PURE__ */ n("p", { className: "sd-md__hold", children: $.blocksPublish })
    ] })
  ] });
}
function Q({ c: t, doc: e, note: s }) {
  return /* @__PURE__ */ n(Z, { children: t.map((a, r) => {
    switch (a.t) {
      case "text":
        return /* @__PURE__ */ n(Me, { children: a.v }, r);
      case "code":
        return /* @__PURE__ */ n("code", { className: "sd-md__code", children: a.v }, r);
      case "strong":
        return /* @__PURE__ */ n("strong", { children: /* @__PURE__ */ n(Q, { c: a.c, doc: e }) }, r);
      case "em":
        return /* @__PURE__ */ n("em", { children: /* @__PURE__ */ n(Q, { c: a.c, doc: e }) }, r);
      case "link":
        return /* @__PURE__ */ n("a", { className: "sd-md__a", href: a.href, children: /* @__PURE__ */ n(Q, { c: a.c, doc: e }) }, r);
      case "tag":
        return /* @__PURE__ */ d(Me, { children: [
          " ",
          /* @__PURE__ */ n(Ie, { kind: a.kind }),
          " "
        ] }, r);
      case "unknownTag":
        return /* @__PURE__ */ d(Me, { children: [
          " ",
          /* @__PURE__ */ n(st, { kind: "notChecked" }),
          s !== void 0 && /* @__PURE__ */ d("span", { className: "sd-md__ann", children: [
            " ",
            $.tagAsked(s, a.asked)
          ] }),
          " "
        ] }, r);
      case "cite":
        return /* @__PURE__ */ d("sup", { className: "sd-md__mark", "aria-hidden": "true", children: [
          "[",
          e.order[a.id] ?? "?",
          "]"
        ] }, r);
    }
  }) });
}
function Ae({ label: t }) {
  return /* @__PURE__ */ d("div", { className: "sd-md__skel", role: "img", "aria-label": t ?? $.states.loading, children: [
    /* @__PURE__ */ n("span", {}),
    /* @__PURE__ */ n("span", {})
  ] });
}
function is(t) {
  const e = [], s = (a) => a.forEach((r) => {
    r.t === "cite" ? e.includes(r.id) || e.push(r.id) : "c" in r && s(r.c);
  });
  return s(t), e;
}
function rs({ n: t, text: e }) {
  const [s, a] = j(!1), r = fe(void 0, "mdsrc"), h = e ? e.split(/\s*[·(]\s*/)[0] : "";
  return /* @__PURE__ */ d("span", { className: "sd-md__srcwrap", children: [
    /* @__PURE__ */ d("button", { type: "button", className: "sd-md__chip", "aria-expanded": s, "aria-controls": r, onClick: () => a(!s), children: [
      /* @__PURE__ */ n("span", { className: "sd-md__chipn", children: t }),
      h ? /* @__PURE__ */ n("span", { className: "sd-md__chipt", children: h }) : /* @__PURE__ */ n(st, { kind: "noSource" })
    ] }),
    /* @__PURE__ */ n("span", { id: r, className: "sd-md__cite", hidden: !s, children: e ?? xt.notStated })
  ] });
}
function Ze({ c: t, doc: e }) {
  const s = is(t);
  return s.length ? /* @__PURE__ */ d("p", { className: "sd-md__sources", children: [
    /* @__PURE__ */ n("span", { className: "sd-md__srclabel", children: $.sourceIn }),
    s.map((a) => /* @__PURE__ */ n(rs, { n: e.order[a] ?? 0, text: e.sources[a] }, a))
  ] }) : null;
}
function pt({ items: t, ordered: e, doc: s, level: a = 1 }) {
  return /* @__PURE__ */ n(e ? "ol" : "ul", { className: S("sd-md__list", a > 1 && "is-inner"), children: t.map((h, i) => /* @__PURE__ */ d("li", { children: [
    /* @__PURE__ */ n(Q, { c: h.c, doc: s }),
    h.items.length > 0 && /* @__PURE__ */ n(pt, { items: h.items, ordered: e, doc: s, level: 2 })
  ] }, i)) });
}
function os({ alt: t, src: e, ctx: s }) {
  const [a, r] = j(s.compact), h = fe(void 0, "mdfig"), i = s.figures[e];
  return s.compact && !s.partial ? /* @__PURE__ */ d("figure", { className: "sd-md__fig sd-md__fig--twin", "aria-labelledby": `${h}-c`, children: [
    /* @__PURE__ */ n("p", { className: "sd-md__twinhead", id: `${h}-c`, children: $.figureAsText }),
    a ? /* @__PURE__ */ n("p", { className: "sd-md__twin", children: t }) : i ? /* @__PURE__ */ n("div", { className: "sd-md__drawn", children: i }) : /* @__PURE__ */ n("img", { className: "sd-md__img", src: e, alt: t }),
    /* @__PURE__ */ n(V, { variant: "secondary", size: "sm", "aria-pressed": !a, onClick: () => r(!a), children: a ? Ce.showChart : Ce.hideChart })
  ] }) : /* @__PURE__ */ d("figure", { className: "sd-md__fig", "aria-labelledby": `${h}-c`, children: [
    /* @__PURE__ */ n("div", { className: "sd-md__figbar", children: /* @__PURE__ */ n(V, { variant: "quiet", size: "sm", "aria-pressed": a, onClick: () => r(!a), children: $.figureText }) }),
    s.partial ? /* @__PURE__ */ n(Ae, { label: t }) : a ? /* @__PURE__ */ d("p", { className: "sd-md__twin", children: [
      /* @__PURE__ */ d("span", { className: "sd-vh", children: [
        $.figureAsText,
        ": "
      ] }),
      t
    ] }) : i ? /* @__PURE__ */ n("div", { className: "sd-md__drawn", children: i }) : /* @__PURE__ */ n("img", { className: "sd-md__img", src: e, alt: t }),
    /* @__PURE__ */ n("figcaption", { id: `${h}-c`, className: "sd-md__cap", children: t })
  ] });
}
function ls({ head: t, rows: e, caption: s, doc: a, table: r }) {
  const [h, i] = j(!1);
  return /* @__PURE__ */ d("div", { className: "sd-md__cards", children: [
    s && /* @__PURE__ */ n("p", { className: "sd-md__cardcap", children: s }),
    h ? r : e.map((o, l) => /* @__PURE__ */ n("dl", { className: "sd-md__rc", children: t.map((_, u) => /* @__PURE__ */ d("div", { children: [
      /* @__PURE__ */ n("dt", { children: me(_) }),
      /* @__PURE__ */ n("dd", { children: o[u].length ? /* @__PURE__ */ n(Q, { c: o[u], doc: a }) : $.emptyCell })
    ] }, u)) }, l)),
    /* @__PURE__ */ n(V, { variant: "secondary", size: "sm", "aria-pressed": h, onClick: () => i(!h), children: h ? Ce.showCards : Ce.showTable })
  ] });
}
function et(t, e, s) {
  switch (t.t) {
    case "heading": {
      const r = `h${Math.min(6, t.level + s.topLevel - 1)}`;
      return /* @__PURE__ */ n(r, { className: S("sd-md__h", `is-l${t.level}`), children: /* @__PURE__ */ n(Q, { c: t.c, doc: e }) });
    }
    case "para":
      return /* @__PURE__ */ d(Z, { children: [
        /* @__PURE__ */ n("p", { className: "sd-md__p", children: /* @__PURE__ */ n(Q, { c: t.c, doc: e, note: s.editor ? t.line : void 0 }) }),
        /* @__PURE__ */ n(Ze, { c: t.c, doc: e })
      ] });
    case "quote":
      return /* @__PURE__ */ d(Z, { children: [
        /* @__PURE__ */ n("blockquote", { className: "sd-md__quote", children: /* @__PURE__ */ n("p", { children: /* @__PURE__ */ n(Q, { c: t.c, doc: e }) }) }),
        /* @__PURE__ */ n(Ze, { c: t.c, doc: e })
      ] });
    case "list":
      return /* @__PURE__ */ n(pt, { items: t.items, ordered: t.ordered, doc: e });
    case "table": {
      if (s.partial) return /* @__PURE__ */ n(Ae, { label: t.caption || void 0 });
      const a = t.head.map((i, o) => ({ key: `c${o}`, header: me(i), render: (l) => l[`c${o}`].length ? /* @__PURE__ */ n(Q, { c: l[`c${o}`], doc: e }) : $.emptyCell })), r = t.rows.map((i, o) => Object.fromEntries([["_k", [{ t: "text", v: String(o) }]], ...i.map((l, _) => [`c${_}`, l])])), h = /* @__PURE__ */ n(Tt, { fallback: /* @__PURE__ */ n(Ae, { label: t.caption || void 0 }), children: /* @__PURE__ */ n(as, { caption: t.caption || me(t.head[0] ?? []), showCaption: !!t.caption, columns: a, rows: r, rowKey: (i) => me(i._k) }) });
      return s.compact ? /* @__PURE__ */ n(ls, { head: t.head, rows: t.rows, caption: t.caption, doc: e, table: h }) : h;
    }
    case "figure":
      return /* @__PURE__ */ n(os, { alt: t.alt, src: t.src, ctx: s });
    case "held":
      return s.editor ? /* @__PURE__ */ d("p", { className: "sd-md__held", children: [
        /* @__PURE__ */ n(J, { name: "held", size: 18 }),
        $.heldImage
      ] }) : null;
  }
}
function zs({ className: t }) {
  const e = fe(void 0, "mdcheat");
  return /* @__PURE__ */ d("section", { className: S("sd-mdcheat", t), "aria-labelledby": e, children: [
    /* @__PURE__ */ n("h3", { className: "sd-mdcheat__h", id: e, children: $.cheatTitle }),
    /* @__PURE__ */ n("p", { className: "sd-mdcheat__p", children: $.cheatIntro }),
    /* @__PURE__ */ n("ul", { className: "sd-mdcheat__tags", children: Object.keys(Le).map((s) => /* @__PURE__ */ d("li", { children: [
      /* @__PURE__ */ n("code", { className: "sd-md__code", children: $.cheatTag(Le[s]) }),
      /* @__PURE__ */ n(Ie, { kind: s }),
      /* @__PURE__ */ n("span", { className: "sd-mdcheat__m", children: Rt[s] })
    ] }, s)) }),
    /* @__PURE__ */ n("dl", { className: "sd-mdcheat__more", children: $.cheatMore.map(([s, a]) => /* @__PURE__ */ d("div", { children: [
      /* @__PURE__ */ n("dt", { children: /* @__PURE__ */ n("code", { className: "sd-md__code", children: s }) }),
      /* @__PURE__ */ n("dd", { children: a })
    ] }, s)) }),
    /* @__PURE__ */ n("p", { className: "sd-mdcheat__p", children: $.cheatNot })
  ] });
}
function ds(t) {
  const e = t.replace(/\r\n?/g, `
`).split(`
`), s = [], a = (r) => /^\s*([-*+]|\d+[.)])\s/.test(r) ? "list" : /^\s{0,3}\|/.test(r) ? "table" : "one";
  return e.forEach((r, h) => {
    if (!r.trim()) return;
    const i = s[s.length - 1], o = a(r);
    i && i.to === h && o !== "one" && a(i.lines[0]) === o ? (i.lines.push(r), i.to = h + 1) : s.push({ from: h + 1, to: h + 1, lines: [r] });
  }), s;
}
function Os({ source: t, picked: e, onPick: s, className: a }) {
  const r = Pe(() => ut(t), [t]), h = new Set(r.notes.filter((i) => i.kind === "html" || i.kind === "image").map((i) => i.line));
  return /* @__PURE__ */ n("div", { className: S("sd-mdsrc", a), role: "group", "aria-label": $.sourceLabel, children: ds(t).map((i) => /* @__PURE__ */ n(
    "button",
    {
      type: "button",
      className: S("sd-mdsrc__b", h.has(i.from) && "is-drop"),
      "aria-pressed": e === i.from,
      onClick: () => s == null ? void 0 : s(i.from, i.to),
      "aria-label": $.sourceLine(i.from, i.to, i.lines.join(" ")),
      children: i.lines.map((o, l) => /* @__PURE__ */ d("span", { className: "sd-mdsrc__l", children: [
        /* @__PURE__ */ n("b", { children: i.from + l }),
        /* @__PURE__ */ n("span", { children: o })
      ] }, l))
    },
    i.from
  )) });
}
function Bs({ className: t }) {
  return /* @__PURE__ */ n("dl", { className: S("sd-mdref", t), "aria-label": $.refusesLabel, children: $.refuses.map(([e, s]) => /* @__PURE__ */ d("div", { children: [
    /* @__PURE__ */ n("dt", { children: e }),
    /* @__PURE__ */ n("dd", { children: s })
  ] }, e)) });
}
export {
  Ye as A,
  ds as B,
  Yt as C,
  K as D,
  Xt as E,
  at as F,
  Re as G,
  Wt as H,
  $ as M,
  A as N,
  I as P,
  Ms as R,
  P as S,
  Ls as a,
  zs as b,
  Fs as c,
  Bs as d,
  Os as e,
  Ds as f,
  Rs as g,
  xs as h,
  As as i,
  Cs as j,
  Is as k,
  Ts as l,
  pe as m,
  Se as n,
  Kt as o,
  Jt as p,
  We as q,
  Es as r,
  es as s,
  Ps as t,
  Bt as u,
  jt as v,
  me as w,
  re as x,
  ut as y,
  ts as z
};
//# sourceMappingURL=Markdown-Mb-lMtag.js.map
