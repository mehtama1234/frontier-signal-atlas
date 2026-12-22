const t = {
  /** Under 600 px the map is view-only (RsTabletNodes, RsSplitView). */
  viewOnly: (e) => `Map is view only at ${e} px.`,
  viewOnlyWhy: "Editing on the map needs 600 px or more. Edits still work in the outline.",
  makeWider: "Make wider to edit",
  makeWiderHow: "widen the window or the split",
  /** Under 600 px the text twin replaces a chart; the chart opens in its own box at full size (RsZoom400). */
  showChart: "Show the chart",
  hideChart: "Hide the chart",
  textInPlace: "The figures as text · in place of the chart",
  chartBox: "Drawn at full size, never shrunk. Swipe or scroll sideways inside the box.",
  /** Under 600 px a table opens as cards; the grid comes back in its own box (RsZoom400). */
  showTable: "Show as table",
  showCards: "Show as cards",
  tableBox: "Swipe or scroll sideways inside the table.",
  /** A bottom bar too tall for the window (more than a fifth of it) folds into this button (RsZoom400). */
  menu: "Menu",
  closeMenu: "Close the menu",
  /** RsZoom200: a dialog's body scrolls on its own when the window is short; its title and buttons stay. */
  stickyLimit: "Sticky parts take at most a fifth of the window height."
}, o = {
  waiting: { word: "Waiting", means: "Not started" },
  running: { word: "Running", means: "Working now" },
  done: { word: "Done", means: "Finished" },
  needs: { word: "Needs you", means: "Stopped for a choice" },
  failed: { word: "Failed", means: "Stopped, with the reason" }
}, s = {
  types: { source: "Source", step: "Step", decision: "Decision", finding: "Finding", note: "Note", group: "Group" },
  states: { waiting: "Waiting", running: "Running", done: "Done", skipped: "Skipped", error: "Error", disabled: "Disabled", held: "Held" },
  /** A link whose end is missing keeps its line style and gets a red mark with this word (RULES 11). */
  broken: "broken",
  /** What a handle carries, with its shape in words. */
  carries: { evidence: "evidence (circle)", reading: "a reading (square)", choice: "a choice (diamond)" },
  through: "passes through",
  inside: (e) => `${e} ${e === 1 ? "part" : "parts"} inside`,
  notesNeverLink: "Notes sit on the canvas and link to nothing.",
  findingEnds: (e) => `${e} is a finding: a finding ends the flow.`,
  sourceStarts: (e) => `${e} is a source: nothing links into a source.`,
  takesNot: (e, i, n) => `${e} takes ${i}, not ${n}.`,
  switchedOff: (e) => `${e} is switched off. Switch it on before linking to it.`
};
export {
  s as F,
  t as L,
  o as S
};
//# sourceMappingURL=layout-words-CWQNl6Mu.js.map
