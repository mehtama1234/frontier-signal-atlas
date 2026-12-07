const h = "−";
function c(e, t = "international", o = 2) {
  const n = Math.abs(e), s = n > 0 && n < 0.5 * 10 ** -o, r = new Intl.NumberFormat(t === "indian" ? "en-IN" : "en-GB", s ? { maximumSignificantDigits: 1 } : { maximumFractionDigits: o }).format(e);
  return /^-0(\.0*)?$/.test(r) ? r.slice(1) : r.replace(/^-/, h);
}
function D(e, t = "international", o = 2) {
  const n = Math.abs(e);
  if (n > 0 && n < 0.5 * 10 ** -o) return c(e, t, o);
  const s = new Intl.NumberFormat(t === "indian" ? "en-IN" : "en-GB", { minimumFractionDigits: o, maximumFractionDigits: o }).format(e);
  return /^-0(\.0*)?$/.test(s) ? s.slice(1) : s.replace(/^-/, h);
}
function E(e, t = "international") {
  const o = Math.abs(e);
  return o < 1e5 ? { word: "", div: 1 } : t === "indian" ? o >= 1e7 ? { word: "crore", div: 1e7 } : { word: "lakh", div: 1e5 } : o >= 1e9 ? { word: "billion", div: 1e9 } : o >= 1e6 ? { word: "million", div: 1e6 } : { word: "thousand", div: 1e3 };
}
function U(e, t = "international", o) {
  const n = E(Math.max(0, ...e.map(Math.abs)), t), s = R(e, n.div), r = n.word ? o ? `${o} ${n.word}` : t === "indian" ? `in ${n.word}` : `in ${n.word}s` : o ?? "";
  return {
    ...n,
    decimals: s,
    label: (a) => c(a / n.div, t, Math.max(s, Math.abs(a) > 0 && Math.abs(a / n.div) < 1 ? 1 : 0)),
    title: (a) => r ? a ? `${a}, ${r}` : r[0].toUpperCase() + r.slice(1) : a
  };
}
function R(e, t = 1) {
  for (let o = 0; o < 2; o++) if (e.every((n) => Math.abs(Math.round(n / t * 10 ** o) - n / t * 10 ** o) < 1e-6)) return o;
  return 2;
}
const w = [
  ...[2, 3, 4, 5, 6, 7, 8, 9, 10].map((e) => [1, e]),
  [2, 3],
  [3, 4],
  [2, 5],
  [3, 5],
  [4, 5],
  ...[1, 2, 3, 4, 5, 6, 7, 8, 9].map((e) => [e, 10]),
  ...Array.from({ length: 90 }, (e, t) => [1, t + 11])
];
function K(e, t, o) {
  if (!(t > 0) || !(e >= 0) || e > t) throw new RangeError("shareInWords: need 0 ≤ part ≤ whole and whole > 0");
  const n = o ? ` of ${o}` : "", s = e / t;
  if (s === 0) return `none${n}`;
  if (s === 1) return `all${n}`;
  if (s < 0.01) return `fewer than 1 in 100${n}`;
  if (s > 0.99) return `nearly all${n}`;
  let r = w[0], a = 1 / 0;
  for (const f of w) {
    const g = Math.abs(s - f[0] / f[1]);
    g < a - 1e-12 && (r = f, a = g);
  }
  return `${a < 1e-9 ? "" : "about "}${r[0]} in ${r[1]}${n}`;
}
const $ = {
  next: "Alt + N",
  previous: "Alt + P",
  save: "Alt + S",
  edit: "Alt + E",
  find: "Alt + F"
}, W = {
  play: "Play",
  pause: "Pause",
  playClip: "Play the clip",
  replay: "Replay",
  watchNext: "Watch next",
  nextFinding: "Next finding",
  captions: "Captions",
  /** The caption button's place when a clip has none. */
  noCaptions: "No captions yet",
  noTranscript: "No transcript yet",
  transcript: "Transcript",
  tapALine: "Tap a line to jump there",
  chapters: "Chapters",
  seek: "Seek",
  /** The slot under every clip. */
  doesNotShow: "What this clip does not show",
  loading: "Loading…",
  loadingNote: "Poster and chapters show first.",
  didNotLoad: "The clip didn't load.",
  retry: "Try again",
  readTranscript: "Read the transcript",
  /** No media file: the player runs its own clock and says so. */
  exampleClip: "Example clip · no media file, the clock runs on its own",
  stillPoster: "Still poster: motion is reduced",
  speed: (e) => `Speed ${e}×. Change speed`,
  /** "0:42 of 1:30, chapter 2: Where it stops". */
  position: (e, t, o) => `${e} of ${t}${o ? `, ${o}` : ""}`,
  keys: `Keys while the player has focus: Space plays or pauses, arrows move 5 seconds, ${$.next} and ${$.previous} move between chapters.`,
  enlarge: (e) => `Enlarge: ${e}`,
  figureOf: (e, t) => `Figure ${e} of ${t}`,
  nextFigure: (e) => `Next: ${e}`,
  lastFigure: "Last figure",
  firstFigure: "First figure",
  previousFigure: (e) => `Previous: ${e}`,
  notShown: "Not shown:",
  closeLightbox: "Close the enlarged figure"
}, B = {
  previous: "Previous figure",
  next: "Next figure",
  fullScreen: "Open full screen",
  showing: "The one showing"
}, C = {
  public: "Public evidence",
  company: "Company report",
  reading: "Our reading",
  proposal: "Our proposal",
  illustrative: "Illustrative"
}, Y = {
  public: "A published source says it",
  company: "The company's own figure",
  reading: "Our interpretation",
  proposal: "What we suggest, to agree",
  illustrative: "An example, not a fact"
}, H = {
  public: "solid",
  company: "solid",
  reading: "dashed",
  proposal: "dashed",
  illustrative: "dotted"
}, G = {
  /** A chance worked out from an example (60% from 0.95 to the power 10) is "Our reading" plus this line. */
  workedOut: "worked out from the 95% example",
  /** A pasted finding whose tag changed: the current tag, then this in small text. */
  was: (e) => `was ${e}`
}, z = {
  observed: "Observed",
  reported: "Reported",
  reading: C.reading,
  open: "Open"
}, V = {
  observed: "We read it ourselves in the source file or data",
  reported: "A source states it; we did not measure it",
  reading: "Our interpretation, count or sum",
  open: "Not settled; the evidence is missing or not found"
}, q = {
  observed: "solid",
  reported: "solid",
  reading: "dashed",
  open: "ring"
}, Q = {
  notStated: "Not stated",
  notChecked: "Not checked",
  notRecorded: "Not recorded"
}, Z = {
  notStated: "not stated",
  notChecked: "not checked",
  notRecorded: "not recorded"
}, j = {
  notRecorded: "we have no value yet",
  notStated: "the source is silent on it",
  notChecked: "a value exists; we have not verified it"
}, X = {
  notStated: "We read the source and it does not give this.",
  notChecked: "Nobody has looked at this yet, or the last look is out of date.",
  notRecorded: "No count was kept. The gap is information, so the row stays visible."
}, J = "—", ee = "— means empty; 'Not recorded' means the source has no value.", te = ["No access", "No tool", "Out of time", "Other"], oe = 14;
function ne(e) {
  return `${e} not recorded`;
}
const i = {
  remove: { keep: "Keep it", confirm: "Remove" },
  discard: { keep: "Keep editing", confirm: "Discard changes" },
  leave: { keep: "Stay on this page", confirm: "Leave without saving" },
  publish: { keep: "Keep as draft", confirm: "Publish" },
  restore: { keep: "Keep the current version", confirm: "Restore as draft" },
  deleteAccount: { keep: "Keep my account", confirm: "Delete my account" },
  closeValve: { keep: "Keep it open", confirm: "Close the valve" },
  shelveAlarm: { keep: "Keep it active", confirm: "Shelve the alarm" },
  sendQueued: { keep: "Review the changes", confirm: "Send my edits" },
  moveToNewRules: { keep: "Stay on older rules", confirm: "Move to the new rules" },
  dismissAnomaly: { keep: "Keep it flagged", confirm: "Ask a second reader" },
  stop: { keep: "Keep it open", confirm: "Stop this card" },
  forgetAll: { keep: "Keep them", confirm: "Forget everything" }
}, m = {
  undo: "Undo",
  save: "Save",
  dismiss: "Dismiss this message",
  closeMessage: "Close message",
  copySourceLink: "Copy headline, tag and link",
  refresh: "Refresh",
  suggestSource: "Suggest a source",
  checkAgain: "Check again",
  askForChanges: "Ask for changes",
  talkItThrough: "Talk it through",
  showExampleSplit: "Show example split",
  seeShades: "See how the shades work",
  showAllNotes: "Show all notes",
  zoomToSignal: "Zoom to this signal",
  zoomToPapers: "Zoom to papers",
  fitEach: "Fit each",
  reCentre: "Re-centre",
  addStepBetween: "Add a step between",
  useTemplate: "Use this template",
  promote: "Promote",
  demote: "Demote",
  text: "Text",
  keepAudio: "Keep audio for review",
  proposeTheirs: "Propose theirs",
  keepTheirs: "Keep theirs",
  keepMine: "Keep mine",
  showFindings: (e) => `Show ${e} ${e === 1 ? "finding" : "findings"}`,
  showClosed: (e) => `Show closed (${e})`,
  showHeldParts: "Show them",
  /** While a retry waits, the button runs it at once. */
  tryNow: "Try now"
}, se = {
  remove: (e) => ({
    title: `Remove ${e}?`,
    body: "It comes off this list. You can add it again later.",
    ...i.remove
  }),
  discard: () => ({
    title: "Discard your changes?",
    body: "Notes save only when you press Save. Unsaved changes will be lost.",
    ...i.discard
  }),
  leave: () => ({
    title: "Leave without saving?",
    body: "Your changes have not been saved. They will be lost if you leave.",
    ...i.leave
  }),
  publish: (e) => ({
    title: `Publish "${e}"?`,
    body: "Readers will see this version. The draft history stays in the review copy.",
    ...i.publish
  }),
  restore: (e) => ({
    title: `Restore ${e}?`,
    body: "It comes back as a Draft, whatever its old status. The current version is kept as a side branch.",
    ...i.restore
  }),
  deleteAccount: (e = 14) => ({
    title: "Delete your account?",
    body: `Your account closes now. For ${e} days you can undo this from the sign-in page; after that it is gone.`,
    ...i.deleteAccount
  }),
  closeValve: (e, t) => ({
    title: `Close ${e}?`,
    body: `This cuts flow: ${t}`,
    ...i.closeValve
  }),
  shelveAlarm: (e, t) => ({
    title: `Shelve ${e} for ${N(t * 60).replace(/^about /, "")}?`,
    body: t > 8 ? "Shelving for more than 8 hours needs a Supervisor. It stays shelved until then, or until it is unshelved." : "It stays quiet until the time runs out or someone unshelves it.",
    ...i.shelveAlarm
  }),
  sendQueued: (e, t) => ({
    title: "Send edits made offline?",
    body: `You made ${e} ${e === 1 ? "change" : "changes"} offline over a day ago. Since then, ${t} ${t === 1 ? "change was" : "changes were"} made by others.`,
    ...i.sendQueued
  }),
  moveToNewRules: () => ({
    title: "Move this card to the new rules?",
    body: "It was started under older rules. The move is logged.",
    ...i.moveToNewRules
  }),
  stop: () => ({
    title: "Stop this card?",
    body: "Stop is final for this card. New evidence opens a new card at Watch, linked to this one.",
    ...i.stop
  }),
  /** The memory panel's "Forget everything". The confirm button says how many. */
  forgetAll: (e) => ({
    title: `Forget all ${e} ${e === 1 ? "thing" : "things"} it remembers?`,
    body: "The assistant stops using them in answers from now on. Your saved searches, files and past feedback stay where they are.",
    keep: i.forgetAll.keep,
    confirm: `Forget all ${e}`
  })
};
function re({ what: e, fix: t }) {
  return `${e} ${t}`;
}
const b = {
  ours: "This is on our side",
  access: "This page needs access you don't have yet"
}, ae = {
  required: (e) => ({ what: `${p(e)} is missing.`, fix: `Enter ${e} to send.` }),
  tooLong: (e, t) => ({ what: `${p(e)} is too long.`, fix: `Keep it to ${t} characters or fewer.` }),
  dateOutside: (e, t) => ({
    what: `This date is outside the window (${e} to ${t}).`,
    fix: "Pick a date inside it. The window has not changed."
  }),
  sourceTypeFirst: () => ({ what: "The source type is not picked yet.", fix: "Pick it before the upload starts." }),
  offline: () => ({ what: "The page could not reach the server.", fix: "Check your connection, then try again. Your work is kept." }),
  serverFault: () => ({ what: `${b.ours}: the page did not load.`, fix: "Try again in a few minutes." }),
  noAccess: (e) => ({ what: `${b.access}.`, fix: `Ask the ${e} to give you access.` }),
  notFound: () => ({ what: "This page is not here. It may have moved.", fix: "Search for the finding, or go back to the list." }),
  deadEnd: () => ({ what: "This form has a step with no way out.", fix: "Add a next step or an end before publishing." }),
  loop: () => ({ what: "This link closes a loop.", fix: "Break the loop before the flow can run." }),
  brokenLink: () => ({ what: "This link is broken: one end is missing.", fix: "Reconnect it or remove it." }),
  invalidDrop: () => ({ what: "These two steps cannot connect directly.", fix: `Use "${m.addStepBetween}".` }),
  rulesConflict: () => ({ what: "Two rules disagree, so neither runs.", fix: "Pick one. The safer action is suggested." }),
  needsReason: () => ({ what: "A skipped check needs a reason.", fix: "Pick one from the list." }),
  /** A picture (or another slow part) did not arrive in time. Neutral about whose side; the text above still holds. */
  timedOut: (e = "The chart", t = x) => ({
    what: `${p(e)} did not arrive after ${t} seconds.`,
    fix: "The figures in the text are unchanged. The connection or the server may be busy: try again."
  }),
  /** A try failed; the next one waits. Says the wait in words and the try count; stops after the last try. */
  retryWait: (e, t = I, o = v[Math.min(e, v.length) - 1] ?? 60) => e >= t ? { what: `Try ${e} of ${t} failed.`, fix: "No more tries by themselves. Try again when you are ready." } : { what: `Try ${e} of ${t} failed.`, fix: `Trying again in ${L(o)}, or try now.` },
  /** Part of a list arrived: say how much, and offer the rest. */
  partial: (e, t, o) => ({
    what: `${M(e, t, o)} loaded.`,
    fix: `${O(t - e)}, or try again later.`
  })
}, x = 15, v = [10, 30, 60], I = 3;
function L(e) {
  if (!Number.isFinite(e) || e < 0) throw new RangeError("waitInWords: seconds must be a number of zero or more");
  const t = Math.round(e);
  return t < 1 ? "a moment" : t < 60 ? `about ${t} ${t === 1 ? "second" : "seconds"}` : N(t / 60);
}
function M(e, t, o) {
  if (e > t || e < 0) throw new RangeError("loadedOf: loaded must be from 0 to the total");
  return `${d(e)} of ${d(t)} ${t === 1 ? o[0] : o[1]}`;
}
function O(e) {
  return e === 1 ? "Load the other one" : `Load the other ${d(e)}`;
}
const y = 999;
function ie(e) {
  if (!Number.isFinite(e) || e < 0) throw new RangeError("capCount: the count must be zero or more");
  return e === 0 ? "" : e > y ? `${y}+` : d(e);
}
function de(e, t, o = ["item", "items"]) {
  return t === 0 ? `${e}, nothing waiting` : `${e}, ${d(t)} ${t === 1 ? o[0] : o[1]}`;
}
function le(e, t = 24) {
  const n = e.replace(/^[a-z]+:\/\//i, "").replace(/\/$/, "").split("/");
  let s = n[n.length - 1];
  if (s.length > t) {
    const r = s.lastIndexOf("."), a = r > 0 && s.length - r <= 6 ? s.slice(r) : "";
    s = `${s.slice(0, t - 2 - a.length)}…${a}`;
  }
  return n.length > 2 ? `${n[0]}/…/${s}` : n.length === 2 ? `${n[0]}/${s}` : s;
}
const F = 120;
function ce(e, t = F) {
  const o = [...e.trim()].length;
  return o >= t ? `${d(o)} characters. Aim for ${t} or fewer.` : "";
}
const ue = {
  fullTitle: "Full title",
  closeFullTitle: "Close full title",
  fullValue: (e) => `Full value: ${e}`,
  fullLink: (e) => `Source link: ${e}`,
  noSourceYet: "No source yet",
  source: "Source",
  testDate: "Test date",
  owner: "Owner"
}, he = {
  noFigure: "No measured figure",
  doesNotEstablish: "Does not establish",
  itDoesNotEstablish: "It does not establish",
  counts: "Counts",
  from: "From",
  doesNotShow: "Does not show",
  findingN: (e) => `finding ${e}`,
  findings: (e) => e === 1 ? "1 finding" : `${e} findings`,
  all: (e) => `All ${e}`,
  area: "Area",
  none: "none",
  notRanked: "Kinds of evidence sit side by side; they are not ranked.",
  bar: (e, t) => `Bar from ${t}, filled to ${e}`,
  views: { list: "List", matrix: "Evidence matrix" },
  view: "View"
}, fe = {
  noMatches: () => ({ title: "No findings match these filters", body: "Remove a filter or pick another area.", action: "Clear the filters" }),
  noResults: (e) => ({ title: `Nothing found for "${e}"`, body: "Try a shorter search or another word for the same thing." }),
  noSource: () => ({ title: "No source answers this yet", body: "If you know one, tell us and we will look.", action: m.suggestSource }),
  quietWeek: () => ({ title: "Nothing moved this week", body: "No finding changed and no source was added." }),
  noDrafts: () => ({ title: "No drafts", body: "Start a finding and it appears here until it is published." }),
  noComments: () => ({ title: "No comments yet", body: "Comments and objections on this finding appear here." }),
  noSaved: () => ({ title: "Nothing saved yet", body: "Saved findings appear here." })
}, pe = {
  /** The band on a superseded finding and its share image. */
  band: (e) => `Updated · ${e}`,
  /** The same band where a board writes it without the dot (the replay's published page). */
  bandPlain: (e) => `Updated ${e}`,
  /** A real count replaced an example, in place. */
  wasExample: "Updated · was example",
  /** Real counts arrive all at once, with this note. */
  countsUpdated: (e) => `Counts updated ${e}`,
  /** The pinned note for readers who saw the earlier meaning. */
  whatChanged: "What changed",
  /** A dismissed "What changed" note folds to this small link. */
  link: "Updated",
  /** Earlier approvals on a new version. */
  approvedVersion: (e) => `approved v${e}`,
  /** Cards in progress under rules that have since changed. */
  olderRules: "older rules",
  /** Kept steps in a rerun. */
  fromRun: (e) => `from run ${e}`,
  /** Skipped stops and tutorial steps, back at the end. */
  skippedEarlier: "skipped earlier",
  /** After a sort. Clears on the next action. */
  movedUp: (e) => `Moved up ${e}`,
  movedDown: (e) => `Moved down ${e}`,
  /** A picked panel that moved with a sort. */
  nowPlace: (e) => `now ${_(e)}`
}, me = {
  example: "example",
  exampleSplit: "Example split",
  draftTranslation: "Draft translation",
  locked: "Locked",
  mixed: "Mixed",
  broken: "broken",
  notMeasured: "not measured",
  hiddenByFilter: "hidden by filter",
  checkDue: "Check due",
  noCurrentReading: "No current reading",
  lastKnown: (e) => `Last known · ${e}`,
  startDateNotAgreed: "Start date not agreed",
  lowerIsBetter: "Lower is better",
  zoomed: "Zoomed, not to full scale",
  startsAt: (e) => `Starts at ${e}`,
  atMost: (e) => `at most ${e}`,
  beyondScale: (e) => `beyond scale · ${e}`,
  ruledOut: "Ruled out",
  /** The picked part says so in every theme; its fill and edge are extra (FpDarkWorkspace, FpPitchWorkspace). */
  picked: "Picked",
  /** "Outside the stated range" is never a shape alone: the hollow diamond carries these words (FpDarkFinding). */
  outsideRange: "Outside range",
  noLongerNeeded: (e) => `No longer needed · approved by ${e}`,
  heldOutOfView: (e) => `${e} held ${e === 1 ? "part" : "parts"} out of view · ${m.showHeldParts}`,
  selectionCleared: "Selection cleared: the filter changed",
  ofAll: (e) => `of ${e} in all areas`,
  /** Fan chart bands. */
  halfOfOutcomes: "half of outcomes",
  nineInTen: "9 in 10 outcomes",
  drawsLandHere: "9 in 10 draws land here",
  /** Overlap of all three outcomes. Never "stronger". */
  broader: "broader"
}, ge = {
  /** The way out of the "Connect to…" list and the refused-drop proposal: nothing changes. */
  keepLinks: "Keep the links as they are",
  notLinked: (e) => `Not linked. ${e}`,
  /** A refused drop offers its fix as a proposal (RULES 11). */
  proposal: "Proposal",
  stepBetween: (e, t, o) => `Adds ${e} between ${t} and ${o}, with both links.`,
  addedBetween: (e, t, o) => `Added ${e} between ${t} and ${o}.`,
  undone: "Undone: the links are as they were.",
  notAllowed: (e) => `Not allowed: ${e}`
};
function N(e) {
  if (!Number.isFinite(e) || e < 0) throw new RangeError("durationInWords: minutes must be a number of zero or more");
  const t = Math.round(e);
  if (t < 1) return "less than a minute";
  if (t < 60) return `about ${t} ${t === 1 ? "minute" : "minutes"}`;
  const o = Math.floor(t / 60), n = t % 60, s = `${o} ${o === 1 ? "hour" : "hours"}`;
  return n === 0 ? `about ${s}` : `about ${s} ${n} ${n === 1 ? "minute" : "minutes"}`;
}
const S = 1e5, k = 1e7, T = 1e12;
function u(e, t = 2) {
  return c(e, "indian", t);
}
function d(e, t = 2) {
  return c(e, "international", t);
}
function l(e, t) {
  return String(Number(e.toFixed(t)));
}
function A(e, t, o = 1) {
  const n = Math.abs(e), s = e < 0 ? h : "";
  return t === "indian" ? n >= T ? `${s}${u(Number(l(n / T, o)))} lakh crore` : n >= k ? `${s}${u(Number(l(n / k, o)))} crore` : n >= S ? `${s}${l(n / S, o)} lakh` : u(e) : n >= 1e12 ? `${s}${d(Number(l(n / 1e12, o)))} trillion` : n >= 1e9 ? `${s}${l(n / 1e9, o)} billion` : n >= 1e6 ? `${s}${l(n / 1e6, o)} million` : n >= 1e3 ? `${s}${l(n / 1e3, o)} thousand` : d(e);
}
function we(e, t, o = 1) {
  const n = A(Math.abs(e), t, o);
  return `${e < 0 ? h : ""}₹${n}`;
}
function $e(e, t, o = "") {
  const n = Math.abs(e), s = e < 0 ? h : "", r = `${s}${o}${c(n, t, 0)}`;
  return n < 1e6 ? { short: `${s}${o}${c(n, t)}`, full: null } : { short: `${s}${o}${A(n, t)}`, full: r };
}
function be(e, t) {
  if (e > t) throw new RangeError("rupeeCroreRange: low must not be above high");
  return `₹${u(e)}–${u(t)} crore`;
}
function p(e) {
  return e && e[0].toUpperCase() + e.slice(1);
}
function _(e) {
  const t = e % 100;
  return t >= 11 && t <= 13 ? `${e}th` : `${e}${{ 1: "st", 2: "nd", 3: "rd" }[e % 10] ?? "th"}`;
}
function P(e) {
  return /\b(?:and|to)\b|,|\bchapters\b/.test(e) ? "lectures" : "lecture";
}
function ve(e) {
  return `${P(e)} ${e}`;
}
export {
  G as $,
  m as A,
  B,
  se as C,
  ce as D,
  fe as E,
  he as F,
  H as G,
  R as H,
  E as I,
  X as J,
  z as K,
  S as L,
  me as M,
  oe as N,
  q as O,
  x as P,
  V as Q,
  I as R,
  C as S,
  b as T,
  pe as U,
  ge as V,
  T as W,
  F as X,
  te as Y,
  v as Z,
  $ as _,
  i as a,
  de as a0,
  re as a1,
  ne as a2,
  be as a3,
  we as a4,
  L as a5,
  ve as a6,
  ee as b,
  Q as c,
  N as d,
  d as e,
  u as f,
  ue as g,
  ie as h,
  $e as i,
  y as j,
  j as k,
  Z as l,
  le as m,
  A as n,
  D as o,
  k as p,
  J as q,
  c as r,
  K as s,
  h as t,
  ae as u,
  Y as v,
  U as w,
  M as x,
  O as y,
  W as z
};
//# sourceMappingURL=words-TLrjDgDv.js.map
