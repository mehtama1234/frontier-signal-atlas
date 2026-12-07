import { jsx as e, jsxs as a, Fragment as r } from "react/jsx-runtime";
import { c as M } from "./utils-DHSPp2Zo.js";
const x = ["Actions", "Arrows", "Status and evidence", "Data", "People and roles", "Media", "Devices and field", "Misc"], c = (t, i, h) => ({ group: t, keywords: i, body: h }), l = {
  /* Actions */
  copy: c("Actions", "duplicate clipboard", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "9", y: "9", width: "11", height: "11", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M15 9V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h3" })
  ] })),
  link: c("Actions", "url chain source link", /* @__PURE__ */ e("path", { d: "M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1" })),
  share: c("Actions", "send pass on", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "18", cy: "5", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "6", cy: "12", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "18", cy: "19", r: "2.5" }),
    /* @__PURE__ */ e("path", { d: "M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4" })
  ] })),
  download: c("Actions", "save export", /* @__PURE__ */ e("path", { d: "M12 4v11M7 10l5 5 5-5M5 20h14" })),
  upload: c("Actions", "add file import", /* @__PURE__ */ e("path", { d: "M12 15V4M7 9l5-5 5 5M5 20h14" })),
  edit: c("Actions", "pencil change write", /* @__PURE__ */ e("path", { d: "M4 20h4L19 9l-4-4L4 16v4zM13.5 6.5l4 4" })),
  remove: c("Actions", "minus take out", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M8 12h8" })
  ] })),
  trash: c("Actions", "delete remove bin", /* @__PURE__ */ e("path", { d: "M5 7h14M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3" })),
  undo: c("Actions", "back revert", /* @__PURE__ */ e("path", { d: "M9 14 4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3" })),
  redo: c("Actions", "again forward", /* @__PURE__ */ e("path", { d: "m15 14 5-5-5-5M20 9H10a6 6 0 0 0 0 12h3" })),
  search: c("Actions", "find look", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "11", cy: "11", r: "6.5" }),
    /* @__PURE__ */ e("path", { d: "M16 16l4.5 4.5" })
  ] })),
  searchEmpty: c("Actions", "no results nothing found", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "11", cy: "11", r: "6.5" }),
    /* @__PURE__ */ e("path", { d: "M16 16l4.5 4.5M8.5 11h5" })
  ] })),
  filter: c("Actions", "narrow funnel", /* @__PURE__ */ e("path", { d: "M4 5h16l-6 7.5V19l-4 2v-8.5L4 5z" })),
  sort: c("Actions", "order up down", /* @__PURE__ */ e("path", { d: "M8 4v16M4 8l4-4 4 4M16 20V4M12 16l4 4 4-4" })),
  more: c("Actions", "menu dots options overflow", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "5", cy: "12", r: "1.5", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "1.5", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "19", cy: "12", r: "1.5", fill: "currentColor" })
  ] })),
  menu: c("Actions", "hamburger navigation", /* @__PURE__ */ e("path", { d: "M4 7h16M4 12h16M4 17h16" })),
  close: c("Actions", "dismiss x cross", /* @__PURE__ */ e("path", { d: "M6 6l12 12M18 6 6 18" })),
  thumbUp: c("Actions", "useful good feedback like", /* @__PURE__ */ e("path", { d: "M7 10v10H4V10h3zM7 10l4-7a2 2 0 0 1 3 2l-1 4h5.5a2 2 0 0 1 2 2.4l-1.4 7A2 2 0 0 1 17.1 20H7" })),
  thumbDown: c("Actions", "not useful bad feedback", /* @__PURE__ */ e("path", { d: "M7 14V4H4v10h3zM7 14l4 7a2 2 0 0 0 3-2l-1-4h5.5a2 2 0 0 0 2-2.4l-1.4-7A2 2 0 0 0 17.1 4H7" })),
  plus: c("Actions", "add new", /* @__PURE__ */ e("path", { d: "M12 5v14M5 12h14" })),
  minus: c("Actions", "less fewer", /* @__PURE__ */ e("path", { d: "M5 12h14" })),
  expand: c("Actions", "full screen bigger open", /* @__PURE__ */ e("path", { d: "M14 4h6v6M10 20H4v-6M20 4l-6.5 6.5M4 20l6.5-6.5" })),
  collapse: c("Actions", "exit full screen smaller close", /* @__PURE__ */ e("path", { d: "M4 14h6v6M20 10h-6V4M10 14l-6 6M14 10l6-6" })),
  retry: c("Actions", "refresh reload again", /* @__PURE__ */ e("path", { d: "M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5" })),
  bookmark: c("Actions", "save keep", /* @__PURE__ */ e("path", { d: "M6 3h12v18l-6-4-6 4z" })),
  saved: c("Actions", "bookmark kept", /* @__PURE__ */ e("path", { d: "M7 4h10v16l-5-4-5 4V4z" })),
  checkBox: c("Actions", "tick done select", /* @__PURE__ */ e("path", { d: "M4 4h16v16H4zM8 12l3 3 5-6" })),
  pin: c("Actions", "tack stick keep top", /* @__PURE__ */ e("path", { d: "M12 17v5M9 4h6l1 6 3 2v2H5v-2l3-2z" })),
  unpin: c("Actions", "detach unstick", /* @__PURE__ */ e("path", { d: "M12 17v5M9 4h6l1 6 3 2v2H5v-2l3-2zM3 3l18 18" })),
  archive: c("Actions", "box store file away", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "4", rx: "1" }),
    /* @__PURE__ */ e("path", { d: "M5 8v11a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8M10 12h4" })
  ] })),
  externalLink: c("Actions", "open new tab outside url", /* @__PURE__ */ e("path", { d: "M14 4h6v6M10 14 20 4M18 13v5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h5" })),
  send: c("Actions", "submit message paper plane", /* @__PURE__ */ e("path", { d: "M21 3 10 14M21 3l-7 18-4-7-7-4z" })),
  reply: c("Actions", "respond answer back", /* @__PURE__ */ e("path", { d: "M9 14 4 9l5-5M4 9h10a6 6 0 0 1 6 6v4" })),
  forward: c("Actions", "pass on relay next", /* @__PURE__ */ e("path", { d: "m15 14 5-5-5-5M20 9H10a6 6 0 0 0-6 6v4" })),
  zoomIn: c("Actions", "magnify bigger closer", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "11", cy: "11", r: "6.5" }),
    /* @__PURE__ */ e("path", { d: "M16 16l4.5 4.5M11 8v6M8 11h6" })
  ] })),
  zoomOut: c("Actions", "smaller farther", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "11", cy: "11", r: "6.5" }),
    /* @__PURE__ */ e("path", { d: "M16 16l4.5 4.5M8 11h6" })
  ] })),
  maximize: c("Actions", "full window frame", /* @__PURE__ */ e("path", { d: "M8 4H4v4M16 4h4v4M8 20H4v-4M16 20h4v-4" })),
  minimize: c("Actions", "shrink window frame", /* @__PURE__ */ e("path", { d: "M4 8h4V4M20 8h-4V4M4 16h4v4M20 16h-4v4" })),
  eye: c("Actions", "show reveal visible", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" }),
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "2.5" })
  ] })),
  eyeOff: c("Actions", "hide conceal redact private", /* @__PURE__ */ e("path", { d: "M3 3l18 18M10.6 10.6a2.5 2.5 0 0 0 3.4 3.4M9.9 5.2A10.4 10.4 0 0 1 12 5c6.5 0 10 7 10 7a17.5 17.5 0 0 1-3.3 4.3M6.2 6.2A17.2 17.2 0 0 0 2 12s3.5 7 10 7c1.6 0 3-.4 4.3-1" })),
  grip: c("Actions", "drag reorder handle sort", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "9", cy: "6", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "15", cy: "6", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "9", cy: "12", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "15", cy: "12", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "9", cy: "18", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "15", cy: "18", r: "1.2", fill: "currentColor" })
  ] })),
  sliders: c("Actions", "tune adjust controls", /* @__PURE__ */ e(r, { children: /* @__PURE__ */ e("path", { d: "M4 20v-7M4 9V4M12 20v-9M12 7V4M20 20v-5M20 11V4M2 13h4M10 7h4M18 15h4" }) })),
  funnelOff: c("Actions", "clear filter reset narrow", /* @__PURE__ */ e("path", { d: "M3 3l18 18M5 5h15l-5.5 6.8M10 14.5V21l4-2v-3.5" })),
  duplicate: c("Actions", "clone copy stack", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "8", y: "8", width: "12", height: "12", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2M14 11v6M11 14h6" })
  ] })),
  refresh: c("Actions", "sync reload cycle", /* @__PURE__ */ e("path", { d: "M20 7v5h-5M4 17v-5h5M5.6 9A7.5 7.5 0 0 1 19 8l1 4M18.4 15A7.5 7.5 0 0 1 5 16l-1-4" })),
  /* Arrows */
  back: c("Arrows", "previous left arrow", /* @__PURE__ */ e("path", { d: "M19 12H5M11 6l-6 6 6 6" })),
  arrowRight: c("Arrows", "next forward go", /* @__PURE__ */ e("path", { d: "M5 12h14M13 6l6 6-6 6" })),
  arrowUp: c("Arrows", "top rise", /* @__PURE__ */ e("path", { d: "M12 19V5M6 11l6-6 6 6" })),
  arrowDown: c("Arrows", "bottom fall lower", /* @__PURE__ */ e("path", { d: "M12 5v14M6 13l6 6 6-6" })),
  chevronLeft: c("Arrows", "previous back", /* @__PURE__ */ e("path", { d: "M15 6l-6 6 6 6" })),
  chevronRight: c("Arrows", "next forward", /* @__PURE__ */ e("path", { d: "M9 6l6 6-6 6" })),
  chevronDown: c("Arrows", "open expand", /* @__PURE__ */ e("path", { d: "M6 9l6 6 6-6" })),
  chevronUp: c("Arrows", "close collapse", /* @__PURE__ */ e("path", { d: "M6 15l6-6 6 6" })),
  chevronsLeft: c("Arrows", "first start jump back", /* @__PURE__ */ e("path", { d: "m11 6-6 6 6 6M18 6l-6 6 6 6" })),
  chevronsRight: c("Arrows", "last end jump forward", /* @__PURE__ */ e("path", { d: "m6 6 6 6-6 6M13 6l6 6-6 6" })),
  cornerDownRight: c("Arrows", "nested child indent reply", /* @__PURE__ */ e("path", { d: "M5 5v7a3 3 0 0 0 3 3h11M15 11l4 4-4 4" })),
  moveVertical: c("Arrows", "reorder swap up down", /* @__PURE__ */ e("path", { d: "M12 4v16M8 8l4-4 4 4M8 16l4 4 4-4" })),
  trendUp: c("Arrows", "increase growth rise", /* @__PURE__ */ e("path", { d: "m4 17 6-6 4 4 6-7M15 8h5v5" })),
  trendDown: c("Arrows", "decrease drop decline", /* @__PURE__ */ e("path", { d: "m4 7 6 6 4-4 6 7M15 16h5v-5" })),
  /* Status and evidence */
  source: c("Status and evidence", "book reference public evidence", /* @__PURE__ */ e("path", { d: "M3 5h6a3 3 0 0 1 3 3v12a2 2 0 0 0-2-2H3zM21 5h-6a3 3 0 0 0-3 3v12a2 2 0 0 1 2-2h7z" })),
  document: c("Status and evidence", "paper file page report", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M6 3h9l4 4v14H6z" }),
    /* @__PURE__ */ e("path", { d: "M14 3v5h5M9 12h6M9 16h6" })
  ] })),
  reading: c("Status and evidence", "our reading eye view", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" }),
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "3" })
  ] })),
  proposal: c("Status and evidence", "our proposal idea bulb", /* @__PURE__ */ e("path", { d: "M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z" })),
  example: c("Status and evidence", "illustrative sample not real", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "4", y: "4", width: "16", height: "16", rx: "2", strokeDasharray: "2 3" }),
    /* @__PURE__ */ e("path", { d: "M9 12h6" })
  ] })),
  info: c("Status and evidence", "about note", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M12 11v5M12 7.5v.5" })
  ] })),
  warning: c("Status and evidence", "caution limit", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M12 3 2 20h20L12 3z" }),
    /* @__PURE__ */ e("path", { d: "M12 10v4M12 17v.5" })
  ] })),
  alert: c("Status and evidence", "attention field error", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M12 7v6M12 16.5v.5" })
  ] })),
  error: c("Status and evidence", "failed wrong", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M9 9l6 6M15 9l-6 6" })
  ] })),
  held: c("Status and evidence", "hold stop paused finding", /* @__PURE__ */ e("path", { d: "M8 3h8l5 5v8l-5 5H8l-5-5V8zM8 12h8" })),
  check: c("Status and evidence", "tick done checked yes", /* @__PURE__ */ e("path", { d: "M5 12.5l4.5 4.5L19 7.5" })),
  notChecked: c("Status and evidence", "unchecked not yet open dashed", /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9", strokeDasharray: "3 3" })),
  tag: c("Status and evidence", "label tag status", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M20 12l-8 8-9-9V3h8z" }),
    /* @__PURE__ */ e("circle", { cx: "7.5", cy: "7.5", r: "1.5" })
  ] })),
  notEstablished: c("Status and evidence", "does not establish no", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M6 6l12 12" })
  ] })),
  locked: c("Status and evidence", "lock private closed padlock", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "5", y: "11", width: "14", height: "10", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M8 11V7a4 4 0 0 1 8 0v4M12 15v2" })
  ] })),
  unlocked: c("Status and evidence", "open public padlock access", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "5", y: "11", width: "14", height: "10", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M8 11V7a4 4 0 0 1 7.6-1.7M12 15v2" })
  ] })),
  shield: c("Status and evidence", "guardrail safety policy", /* @__PURE__ */ e("path", { d: "M12 3 4 6v6c0 5 3.4 8 8 9 4.6-1 8-4 8-9V6z" })),
  shieldCheck: c("Status and evidence", "verified safe checked policy", /* @__PURE__ */ e("path", { d: "M12 3 4 6v6c0 5 3.4 8 8 9 4.6-1 8-4 8-9V6zM9 12l2 2 4-4" })),
  shieldAlert: c("Status and evidence", "policy warning breach", /* @__PURE__ */ e("path", { d: "M12 3 4 6v6c0 5 3.4 8 8 9 4.6-1 8-4 8-9V6zM12 8v4M12 15.5v.5" })),
  flag: c("Status and evidence", "mark review attention", /* @__PURE__ */ e("path", { d: "M5 21V4h11l-2 4.5L16 13H5" })),
  scale: c("Status and evidence", "balance weigh compare rubric", /* @__PURE__ */ e("path", { d: "M12 4v16M7 20h10M4 8h16M6 8l-2.5 5.5a3 3 0 0 0 5 0zM18 8l-2.5 5.5a3 3 0 0 0 5 0z" })),
  quote: c("Status and evidence", "excerpt verbatim passage", /* @__PURE__ */ e("path", { d: "M9 8H5v5h4v2a3 3 0 0 1-3 3M19 8h-4v5h4v2a3 3 0 0 1-3 3" })),
  citation: c("Status and evidence", "footnote reference bracket", /* @__PURE__ */ e("path", { d: "M7 5H4v14h3M17 5h3v14h-3M10 9h4M12 9v6" })),
  history: c("Status and evidence", "versions changelog past audit", /* @__PURE__ */ e("path", { d: "M4 12a8 8 0 1 0 2.3-5.7L4 8.5M4 4v4.5h4.5M12 8v4.5l3 1.5" })),
  diff: c("Status and evidence", "compare changes added removed", /* @__PURE__ */ e("path", { d: "M12 4v8M8 8h8M8 18h8" })),
  verified: c("Status and evidence", "confirmed badge seal", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M8.5 12.5 11 15l4.5-5.5" })
  ] })),
  ban: c("Status and evidence", "blocked refused disallowed", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M5.6 5.6 18.4 18.4" })
  ] })),
  /* Data */
  chart: c("Data", "bars graph", /* @__PURE__ */ e("path", { d: "M4 4v16h16M8 16v-4M12 16V8M16 16v-6" })),
  lineChart: c("Data", "series trend plot", /* @__PURE__ */ e("path", { d: "M4 4v16h16M7 15l4-5 3 3 5-6" })),
  pieChart: c("Data", "share split proportion", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M20 12a8 8 0 1 1-8-8v8z" }),
    /* @__PURE__ */ e("path", { d: "M15 4.6A8 8 0 0 1 19.4 9H15z" })
  ] })),
  scatter: c("Data", "dots correlation plot", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M4 4v16h16" }),
    /* @__PURE__ */ e("circle", { cx: "9", cy: "14", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "13", cy: "11", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "16", cy: "7", r: "1.2", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "17", cy: "14", r: "1.2", fill: "currentColor" })
  ] })),
  treemap: c("Data", "boxes area hierarchy", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "1.5" }),
    /* @__PURE__ */ e("path", { d: "M12 4v16M12 12h9M3 13h9" })
  ] })),
  table: c("Data", "grid rows columns", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M3 10h18M3 15h18M10 4v16" })
  ] })),
  map: c("Data", "place location", /* @__PURE__ */ e("path", { d: "M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2zM9 4v14M15 6v14" })),
  flow: c("Data", "sankey merge stream", /* @__PURE__ */ e("path", { d: "M3 6h4c5 0 5 6 10 6h4M3 18h4c5 0 5-6 10-6" })),
  node: c("Data", "point hub network", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "4" }),
    /* @__PURE__ */ e("path", { d: "M12 3v5M12 16v5M3 12h5M16 12h5" })
  ] })),
  edge: c("Data", "connection link network", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "5.5", cy: "18.5", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "18.5", cy: "5.5", r: "2.5" }),
    /* @__PURE__ */ e("path", { d: "M7.5 16.5l9-9" })
  ] })),
  layers: c("Data", "stack levels", /* @__PURE__ */ e("path", { d: "M12 3 2 8l10 5 10-5zM2 12l10 5 10-5M2 16l10 5 10-5" })),
  view3d: c("Data", "3d cube space depth", /* @__PURE__ */ e("path", { d: "M12 2.5 20.5 7v10L12 21.5 3.5 17V7zM3.5 7 12 11.5 20.5 7M12 11.5v10" })),
  pulse: c("Data", "signal activity wave", /* @__PURE__ */ e("path", { d: "M3 12h4l3-7 4 14 3-7h4" })),
  database: c("Data", "store warehouse sql table", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("ellipse", { cx: "12", cy: "5.5", rx: "7.5", ry: "2.5" }),
    /* @__PURE__ */ e("path", { d: "M4.5 5.5v13c0 1.4 3.4 2.5 7.5 2.5s7.5-1.1 7.5-2.5v-13M4.5 12c0 1.4 3.4 2.5 7.5 2.5s7.5-1.1 7.5-2.5" })
  ] })),
  server: c("Data", "host rack cluster compute", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "6", rx: "1.5" }),
    /* @__PURE__ */ e("rect", { x: "3", y: "14", width: "18", height: "6", rx: "1.5" }),
    /* @__PURE__ */ e("circle", { cx: "7", cy: "7", r: "1", fill: "currentColor" }),
    /* @__PURE__ */ e("circle", { cx: "7", cy: "17", r: "1", fill: "currentColor" })
  ] })),
  cpu: c("Data", "chip processor compute model", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "7", y: "7", width: "10", height: "10", rx: "1.5" }),
    /* @__PURE__ */ e("path", { d: "M10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4" })
  ] })),
  terminal: c("Data", "command shell cli console", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "m7 9 3 3-3 3M13 15h4" })
  ] })),
  code: c("Data", "source markup brackets", /* @__PURE__ */ e("path", { d: "m8 7-5 5 5 5M16 7l5 5-5 5M14 5l-4 14" })),
  branch: c("Data", "git version fork workflow", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "6", cy: "6", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "18", cy: "8", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "6", cy: "18", r: "2.5" }),
    /* @__PURE__ */ e("path", { d: "M6 8.5v7M18 10.5c0 4-3 5.5-9.5 5.5" })
  ] })),
  gitMerge: c("Data", "combine join pull request", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "6", cy: "6", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "18", cy: "18", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "6", cy: "18", r: "2.5" }),
    /* @__PURE__ */ e("path", { d: "M6 8.5v7M8.5 6.5c4 0 7 3 8 9" })
  ] })),
  webhook: c("Data", "event hook callback api", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "6", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "6", cy: "17", r: "2.5" }),
    /* @__PURE__ */ e("circle", { cx: "18", cy: "17", r: "2.5" }),
    /* @__PURE__ */ e("path", { d: "M10.7 8.2 7.3 14.8M13.3 8.2l3.4 6.6M8.5 17h7" })
  ] })),
  plug: c("Data", "connector integration source", /* @__PURE__ */ e("path", { d: "M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4" })),
  key: c("Data", "api token credential secret", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "8", cy: "12", r: "4" }),
    /* @__PURE__ */ e("path", { d: "M12 12h9M18 12v3M21 12v2" })
  ] })),
  spark: c("Data", "agent assistant model ai", /* @__PURE__ */ e("path", { d: "M12 3l2.2 6.8L21 12l-6.8 2.2L12 21l-2.2-6.8L3 12l6.8-2.2z" })),
  /* People and roles */
  person: c("People and roles", "user account profile", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "8", r: "4" }),
    /* @__PURE__ */ e("path", { d: "M4 21c1-4.5 4-7 8-7s7 2.5 8 7" })
  ] })),
  team: c("People and roles", "group people", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "9", cy: "8", r: "3.5" }),
    /* @__PURE__ */ e("path", { d: "M2 20c.8-3.8 3.4-6 7-6s6.2 2.2 7 6M16 4.5a3.5 3.5 0 0 1 0 7M18 14c2 .7 3.4 2.7 4 6" })
  ] })),
  reviewer: c("People and roles", "checker approve person", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "10", cy: "8", r: "4" }),
    /* @__PURE__ */ e("path", { d: "M3 21c1-4 3.5-6 7-6M15 18l2 2 4-4.5" })
  ] })),
  owner: c("People and roles", "lead decides star person", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "10", cy: "8", r: "4" }),
    /* @__PURE__ */ e("path", { d: "M3 21c1-4 3.5-6 7-6M17.5 13.5l1.2 2.4 2.6.4-1.9 1.8.5 2.6-2.4-1.3-2.4 1.3.5-2.6-1.9-1.8 2.6-.4z" })
  ] })),
  building: c("People and roles", "company organization office", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "5", y: "3", width: "14", height: "18", rx: "1" }),
    /* @__PURE__ */ e("path", { d: "M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2M10 21v-3h4v3" })
  ] })),
  briefcase: c("People and roles", "work role career portfolio", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "7", width: "18", height: "13", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18" })
  ] })),
  mail: c("People and roles", "email digest invite message", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "5", width: "18", height: "14", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "m4 7 8 6 8-6" })
  ] })),
  message: c("People and roles", "comment thread discussion note", /* @__PURE__ */ e("path", { d: "M4 5h16v11H9l-5 4z" })),
  atSign: c("People and roles", "mention handle address", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "3.5" }),
    /* @__PURE__ */ e("path", { d: "M15.5 12v1a2.5 2.5 0 0 0 5 0v-1a8.5 8.5 0 1 0-3.2 6.7" })
  ] })),
  roleBadge: c("People and roles", "permission access card id", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "5", width: "18", height: "14", rx: "2" }),
    /* @__PURE__ */ e("circle", { cx: "9", cy: "11", r: "2" }),
    /* @__PURE__ */ e("path", { d: "M6.5 16c.5-1.5 1.5-2 2.5-2s2 .5 2.5 2M14 10h4M14 14h3" })
  ] })),
  /* Media */
  play: c("Media", "start video audio", /* @__PURE__ */ e("path", { d: "M7 4.5v15L19.5 12z" })),
  pause: c("Media", "stop wait", /* @__PURE__ */ e("path", { d: "M8 5v14M16 5v14" })),
  captions: c("Media", "subtitles cc", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "2", y: "5", width: "20", height: "14", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M6 11h8M16 11h2M6 15h4M13 15h5" })
  ] })),
  transcript: c("Media", "words text speech", /* @__PURE__ */ e("path", { d: "M4 4h16v12H9l-5 4V4zM8 8h8M8 12h5" })),
  volume: c("Media", "sound audio speaker", /* @__PURE__ */ e("path", { d: "M4 9h4l5-4v14l-5-4H4zM17 9a4 4 0 0 1 0 6M19.5 6.5a7.5 7.5 0 0 1 0 11" })),
  volumeOff: c("Media", "mute silent audio", /* @__PURE__ */ e("path", { d: "M4 9h4l5-4v14l-5-4H4zM16 9l5 6M21 9l-5 6" })),
  image: c("Media", "photo figure graphic picture", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "2" }),
    /* @__PURE__ */ e("circle", { cx: "8.5", cy: "9.5", r: "1.5" }),
    /* @__PURE__ */ e("path", { d: "m21 16-5-5-6 6-3-3-4 4" })
  ] })),
  video: c("Media", "recording clip film", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "6", width: "13", height: "12", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "m16 10 5-3v10l-5-3z" })
  ] })),
  filePdf: c("Media", "export document print sheet", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M6 3h9l4 4v14H6zM14 3v5h5" }),
    /* @__PURE__ */ e("path", { d: "M9 14h2a1.5 1.5 0 0 0 0-3H9v6M14 11h2.5M14 14h2" })
  ] })),
  fileCsv: c("Media", "spreadsheet export data table", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M6 3h9l4 4v14H6zM14 3v5h5" }),
    /* @__PURE__ */ e("path", { d: "M9 12h6M9 16h6M12 10v8" })
  ] })),
  /* Devices and field */
  camera: c("Devices and field", "photo picture", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M3 8h4l2-3h6l2 3h4v12H3z" }),
    /* @__PURE__ */ e("circle", { cx: "12", cy: "13.5", r: "3.5" })
  ] })),
  scan: c("Devices and field", "barcode qr read", /* @__PURE__ */ e("path", { d: "M3 8V5a2 2 0 0 1 2-2h3M16 3h3a2 2 0 0 1 2 2v3M21 16v3a2 2 0 0 1-2 2h-3M8 21H5a2 2 0 0 1-2-2v-3M7 12h10" })),
  mic: c("Devices and field", "microphone voice record", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "9", y: "3", width: "6", height: "11", rx: "3" }),
    /* @__PURE__ */ e("path", { d: "M5 11a7 7 0 0 0 14 0M12 18v3M8 21h8" })
  ] })),
  sensor: c("Devices and field", "signal reading wireless", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "2" }),
    /* @__PURE__ */ e("path", { d: "M8.5 8.5a5 5 0 0 0 0 7M15.5 8.5a5 5 0 0 1 0 7M5.6 5.6a9 9 0 0 0 0 12.8M18.4 5.6a9 9 0 0 1 0 12.8" })
  ] })),
  pump: c("Devices and field", "motor equipment", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "10", cy: "12", r: "6" }),
    /* @__PURE__ */ e("path", { d: "M10 6h10v4h-4.5M2 12h2M6 21h8M10 18v3M10 12h.01" })
  ] })),
  valve: c("Devices and field", "tap flow control", /* @__PURE__ */ e("path", { d: "M3 8v8l18-8v8zM12 12V5M9 4h6" })),
  tank: c("Devices and field", "storage vessel level", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("ellipse", { cx: "12", cy: "5.5", rx: "7", ry: "2.5" }),
    /* @__PURE__ */ e("path", { d: "M5 5.5v13c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5v-13M5 12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5" })
  ] })),
  bolt: c("Devices and field", "power energy electric", /* @__PURE__ */ e("path", { d: "M13 2 4 14h7l-1 8 9-12h-7z" })),
  robot: c("Devices and field", "arm robotics", /* @__PURE__ */ e("path", { d: "M4 21h9M8.5 21v-4l5-6M13.5 11l4-4M17.5 7l2.5 2.5M6 17h5" })),
  wifi: c("Devices and field", "network online connection", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M3 9a13 13 0 0 1 18 0M6.5 12.5a8 8 0 0 1 11 0M10 16a3 3 0 0 1 4 0" }),
    /* @__PURE__ */ e("circle", { cx: "12", cy: "19", r: "1", fill: "currentColor" })
  ] })),
  wifiOff: c("Devices and field", "offline disconnected network", /* @__PURE__ */ e("path", { d: "M3 3l18 18M3 9a13 13 0 0 1 6.5-2.6M15.5 6.8A13 13 0 0 1 21 9M6.5 12.5a8 8 0 0 1 4-1.9M10 16a3 3 0 0 1 4 0" })),
  battery: c("Devices and field", "charge power level", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "7", width: "16", height: "10", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M21 10v4M7 10v4M11 10v4" })
  ] })),
  thermometer: c("Devices and field", "temperature heat reading", /* @__PURE__ */ e("path", { d: "M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z" })),
  gauge: c("Devices and field", "meter dial speed rate", /* @__PURE__ */ e("path", { d: "M4 17a8 8 0 1 1 16 0M12 14l4-4M12 14a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z" })),
  compass: c("Devices and field", "direction navigate explore", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "m15.5 8.5-2 5-5 2 2-5z" })
  ] })),
  globe: c("Devices and field", "world timezone region international", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M3 12h18M12 3a13 13 0 0 1 0 18M12 3a13 13 0 0 0 0 18" })
  ] })),
  languages: c("Devices and field", "script translate locale i18n", /* @__PURE__ */ e("path", { d: "M4 6h9M8.5 4v2M5 13c2.5-1.5 5-4 6-7M6 8c1.5 2 3.5 4 5.5 5M14 20l3.5-9 3.5 9M15.2 17h4.6" })),
  /* Misc */
  calendar: c("Misc", "date day", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "5", width: "18", height: "16", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M3 10h18M8 3v4M16 3v4" })
  ] })),
  clock: c("Misc", "time hours", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M12 7v5l3 2" })
  ] })),
  bell: c("Misc", "notify alert digest", /* @__PURE__ */ e("path", { d: "M6 16v-5a6 6 0 0 1 12 0v5l2 2H4zM10 21h4" })),
  help: c("Misc", "question support", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5v.4M12 17v.5" })
  ] })),
  settings: c("Misc", "preferences sliders options", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1" }),
    /* @__PURE__ */ e("circle", { cx: "15", cy: "6", r: "2" }),
    /* @__PURE__ */ e("circle", { cx: "9", cy: "12", r: "2" }),
    /* @__PURE__ */ e("circle", { cx: "17", cy: "18", r: "2" })
  ] })),
  theme: c("Misc", "dark light mode contrast", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "9" }),
    /* @__PURE__ */ e("path", { d: "M12 3a9 9 0 0 1 0 18z", fill: "currentColor" })
  ] })),
  print: c("Misc", "printer paper", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M7 9V3h10v6" }),
    /* @__PURE__ */ e("rect", { x: "3", y: "9", width: "18", height: "8", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M7 14h10v7H7z" })
  ] })),
  phone: c("Misc", "mobile handset", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "7", y: "2", width: "10", height: "20", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M11 18h2" })
  ] })),
  desktop: c("Misc", "monitor computer screen", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "2", y: "4", width: "20", height: "13", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M8 21h8M12 17v4" })
  ] })),
  spinner: c("Misc", "loading busy working", /* @__PURE__ */ e("path", { d: "M12 3a9 9 0 1 0 9 9" })),
  folder: c("Misc", "directory collection group", /* @__PURE__ */ e("path", { d: "M3 6h6l2 2h10v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" })),
  folderOpen: c("Misc", "directory open workspace", /* @__PURE__ */ e("path", { d: "M3 6h6l2 2h9v3H6l-3 8zM6 11h15l-2.5 8H3" })),
  fileCode: c("Misc", "source script file", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M6 3h9l4 4v14H6zM14 3v5h5" }),
    /* @__PURE__ */ e("path", { d: "m10 13-2 2 2 2M14 13l2 2-2 2" })
  ] })),
  fileJson: c("Misc", "data config schema file", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("path", { d: "M6 3h9l4 4v14H6zM14 3v5h5" }),
    /* @__PURE__ */ e("path", { d: "M10 11c-1 0-1 1-1 2s-1 1-1 1 1 0 1 1 0 2 1 2M14 11c1 0 1 1 1 2s1 1 1 1-1 0-1 1 0 2-1 2" })
  ] })),
  columns: c("Misc", "split layout two panes", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M12 4v16" })
  ] })),
  panelLeft: c("Misc", "sidebar navigation drawer", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M9 4v16" })
  ] })),
  panelRight: c("Misc", "inspector details drawer", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M15 4v16" })
  ] })),
  sun: c("Misc", "day bright light surface", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "4" }),
    /* @__PURE__ */ e("path", { d: "M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M18.4 5.6 17 7M7 17l-1.4 1.4" })
  ] })),
  moon: c("Misc", "night low light surface", /* @__PURE__ */ e("path", { d: "M20 14.5A8 8 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z" })),
  keyboard: c("Misc", "shortcuts keys typing", /* @__PURE__ */ a(r, { children: [
    /* @__PURE__ */ e("rect", { x: "2", y: "6", width: "20", height: "12", rx: "2" }),
    /* @__PURE__ */ e("path", { d: "M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10" })
  ] }))
}, y = Object.keys(l);
function f(t) {
  const { group: i, keywords: h } = l[t];
  return { group: i, keywords: h };
}
const p = /* @__PURE__ */ new Set(["back", "arrowRight", "chevronLeft", "chevronRight", "chevronsLeft", "chevronsRight", "reply", "forward", "cornerDownRight", "externalLink"]);
function g({ name: t, size: i = 18, className: h, strokeWidth: n = 2, filled: o = !1, label: d }) {
  const s = d ? { role: "img", "aria-label": d } : { "aria-hidden": !0 };
  return /* @__PURE__ */ e(
    "svg",
    {
      className: M("sd-icon", t === "spinner" && "sd-spin", p.has(t) && "sd-icon--dir", h),
      width: i,
      height: i,
      viewBox: "0 0 24 24",
      fill: o ? "currentColor" : "none",
      stroke: "currentColor",
      strokeWidth: n,
      strokeLinecap: "round",
      strokeLinejoin: "round",
      focusable: "false",
      ...s,
      children: l[t].body
    }
  );
}
export {
  g as I,
  x as a,
  y as b,
  f as i
};
//# sourceMappingURL=icons-CT_oB0DN.js.map
