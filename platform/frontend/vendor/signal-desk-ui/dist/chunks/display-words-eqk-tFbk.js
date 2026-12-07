const r = {
  density: "Density",
  densities: { compact: "Compact", comfortable: "Comfortable", spacious: "Spacious" },
  densityNote: "Compact for desk review lists, spacious for reading. Every target stays 44 px. Phones get comfortable for compact.",
  contrast: "Contrast",
  contrasts: { normal: "Normal", more: "More contrast", auto: "Follow this device" },
  contrastNote: "More contrast keeps the warm paper, turns lines and grey text to ink and thickens lines and focus.",
  showZones: "Show touch zones",
  preview: (e, t) => `Preview · ${e} · ${t}`
}, i = {
  openOf: (e, t) => `Question ${e} of ${t} open`,
  openMany: (e, t) => `${e} of ${t} questions open`,
  allClosed: "All answers closed",
  states: { default: "Default", hover: "Hover", focus: "Keyboard focus", open: "Open" },
  statesLabel: "Question row · default, hover, keyboard focus, open"
}, l = {
  question: (e) => `Each step works ${e}% of the time. How often does the whole chain work?`,
  stepsLabel: (e) => `Steps in the chain: ${e}`,
  stepWords: (e) => `${e} ${e === 1 ? "step" : "steps"}`,
  aria: (e, t) => `${e} steps, chance all work ${t} percent`,
  chanceAll: (e) => `chance all ${e} work`,
  allWork: "All work",
  oneFails: (e) => `At least one fails: ${e}`,
  formula: (e, t) => `Formula: ${e} multiplied by itself ${t} times = `,
  every: (e) => `Every chain length, 1 to ${e} · bar height = chance all work`,
  chartLabel: (e, t, o) => `Chance falls from ${e}% at 1 step to ${t} at ${o} steps.`,
  half: (e) => e ? `Dashed line: 50%, crossed at ${e} steps` : "Dashed line: 50%",
  phoneQ: (e) => `${e}% per step. How often does it all work?`,
  withN: (e) => `with ${e} steps`,
  fewer: "One step fewer",
  more: "One step more",
  phoneNote: "On phones the slider gets − and + buttons, because a thumb is hard to place on one exact step.",
  exampleRate: (e) => `${e}% is an example rate, not a measured one. The same picture works for any rate a finding gives.`,
  phoneSlider: "Steps in the chain, phone",
  sectionLabel: (e) => `What-if: steps that each succeed ${e}% of the time`
}, d = {
  durations: [
    { ms: 120, name: "Quick", use: "Hover, press, small toggles" },
    { ms: 200, name: "Standard", use: "Open, close, switch tabs" },
    { ms: 320, name: "Emphasis", use: "Reveals and pictures" }
  ],
  curves: [
    { id: "standard", name: "Standard", use: "Most moves", v: [0.2, 0, 0, 1] },
    { id: "enter", name: "Enter", use: "Things arriving", v: [0, 0, 0.2, 1] },
    { id: "exit", name: "Exit", use: "Things leaving", v: [0.4, 0, 1, 1] },
    { id: "linear", name: "Linear", use: "Progress only", v: [0, 0, 1, 1] }
  ],
  ms: (e) => `${e} ms`,
  curveAria: (e, t) => `${e} curve, cubic-bezier ${t.join(", ")}`,
  pair: (e, t, o, s) => `${e} ${t} ms with ${o.toLowerCase()} easing${s ? ", shown 4 times slower." : "."}`,
  run: "Run",
  slow: "Slow motion × 4",
  still: "Preview reduced motion",
  play: "Play reveals",
  reset: "Reset",
  cols: { before: "Before", after: "After", live: (e) => `Live · ${e}`, still: "Reduced motion · still" },
  liveNote: (e, t) => e ? "motion off" : t ? "slow × 4" : "press Play",
  rows: {
    fade: { name: "Fade-up", spec: "320 ms · standard · rises 14 px" },
    line: { name: "Line draw-in", spec: "320 ms · enter · stages fade in after" },
    count: { name: "Number count-up", spec: "320 ms · standard · digits roll" }
  },
  notYet: "Not yet shown",
  atOnce: "Appears at once",
  startOnly: "Start point only",
  wholeLine: "Whole line, no draw",
  stagesAria: "Four stages joined by a line",
  atZero: "Counter at zero",
  pressPlay: "press Play",
  finalOnly: "Final number only",
  staggerAria: "Fade-up 0 to 320 ms, line 120 to 440, stages 440 to 560, number 200 to 520. All done by 560 ms.",
  staggerRows: ["Fade-up", "Line, stages", "Number"],
  staggerEnd: "560 ms",
  staggerFrame: "Stagger timeline, drawn to scale, scrolls sideways"
}, n = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"], a = (e) => n[e] ?? String(e), c = {
  stepOf: (e, t, o) => `Step ${e} of ${t} · ${o}`,
  next: (e) => `next: ${e.toLowerCase()}`,
  stepAria: (e, t) => `Step ${e} of ${t}: ${a(e - 1)} done, one current, ${a(t - e)} to come`,
  loading: "Loading",
  done: "Done",
  timeNotKnown: "time left not known yet",
  working: "Working, time left not known yet",
  pause: "Pause upload",
  resume: "Resume upload",
  paused: "Paused. Nothing is lost.",
  waiting: "Waiting: starts when the one above finishes",
  chartNote: "chart skeleton bars are all one height on purpose: never hint at data that has not loaded"
}, p = {
  barSays: (e) => e ? `${e} open` : "All closed",
  megaClosed: (e) => `Mega menu closed. Open "${e}" above.`,
  stepWords: { done: "Done", current: "Now", next: "Next" },
  back: "Back",
  nextStep: (e) => `Next: ${e.toLowerCase()}`,
  showError: "Show an error",
  stepSays: (e, t, o, s) => `Step ${e} of ${t}: ${o}.${s ? ` ${s}` : ""}`,
  stepsDone: (e, t) => `${e} of ${t} steps done`,
  stepShort: (e, t, o) => `Step ${e} of ${t} · ${o}`,
  menu: "Menu",
  closeMenu: "Close menu"
}, u = {
  sides: [
    { value: "below", label: "Below" },
    { value: "above", label: "Above" },
    { value: "right", label: "Right" },
    { value: "left", label: "Left" }
  ],
  popoverSide: "Popover side",
  drawerSide: "Drawer side",
  closeNote: "Close note",
  placementAria: "Order of sides tried: 1 below, 2 above, 3 right, 4 left, inside a 16 pixel safe edge",
  placement: [
    "Below, if it fits.",
    "Else above, then right, then left.",
    "Slide along the edge to stay 16 px inside the screen (dashed); the arrow keeps pointing at the trigger.",
    "Under 600 px wide: a bottom sheet instead."
  ],
  drawerOpen: "Open. Tab cycles 1 → 4 and back to 1; Esc closes.",
  drawerClosed: (e) => `Closed. Focus returns to "${e}".`,
  menuClosed: "Menu closed.",
  menuDone: (e) => `Done: ${e.toLowerCase()}. Focus is back on "…".`,
  onPhones: "On phones",
  phoneRule: "Popover → bottom sheet. Context menu → action sheet. Drawer → full width. Hover card → none; a tap opens the finding."
}, h = {
  containers: [
    { px: 1152, name: "Wide (72rem): dashboards, picture walls" },
    { px: 680, name: "Reading: about 66 characters at 17 px" },
    { px: 480, name: "Form: one column of fields" },
    { px: 358, name: "Phone: 390 − 16 − 16 gutters (outline: it is the screen, not a cap)", screen: !0 }
  ],
  grids: [
    { label: "Desktop · 12", n: 12, w: 670, gap: 14, dim: "1152 px · 24 px gutters", note: "12 columns of 74 px. Cards take 4 (three a row) or 6 (two a row). Drawn at 0.58 of real size.", alt: "Twelve columns" },
    { label: "Tablet · 6", n: 6, w: 428, gap: 9, dim: "736 px · 16 px gutters", note: "6 columns of about 109 px. Cards take 3 (two a row). Same 0.58 scale.", alt: "Six columns" },
    { label: "Phone · 4", n: 4, w: 208, gap: 9, dim: "358 px · 16 px gutters", note: "4 columns of 77.5 px. Cards take all 4. Same 0.58 scale.", alt: "Four columns" }
  ],
  gridSize: "Grid size",
  ratios: [
    { label: "16:9", note: "16:9 · video, slide thumbnails, share images." },
    { label: "4:3", note: "4:3 · photos from field checks (example use)." },
    { label: "1:1", note: "1:1 · unit-square pictures and avatars." },
    { label: "3:4", note: "3:4 · phone screenshots and posters." }
  ],
  aspectRatio: "Aspect ratio",
  ratioTail: "Height 60 px here; width follows the ratio.",
  stackGap: (e) => `↕ ${e}`,
  sidebarMain: "main · min 480, fills the rest",
  spacers: [8, 16, 24, 32, 40, 48],
  phoneGrid: "Four column grid with 16 pixel gutters",
  phoneContent: (e) => `content ${e}`
}, m = {
  listen: (e) => `Listen to this finding · ${e}`,
  pause: (e) => `Pause · ${e}`,
  resume: (e) => `Resume · ${e}`,
  again: (e) => `Listen again · ${e}`,
  left: (e) => `${e} left`,
  loading: "Getting the audio…",
  error: "Audio didn’t load · retry",
  none: "No recording yet",
  states: { hover: "Hover", focus: "Keyboard focus", loading: "Loading", error: "Error", none: "Not recorded" }
}, f = {
  states: { default: "Default", hover: "Hover", focus: "Keyboard focus", selected: "Selected" },
  looks: { default: "Paper, hairline below", hover: "Sand fill", focus: "Ring on the finding", selected: "Peach-soft, bold" }
};
export {
  i as A,
  r as D,
  h as L,
  d as M,
  l as O,
  c as P,
  f as T,
  m as a,
  u as b,
  p as c
};
//# sourceMappingURL=display-words-eqk-tFbk.js.map
