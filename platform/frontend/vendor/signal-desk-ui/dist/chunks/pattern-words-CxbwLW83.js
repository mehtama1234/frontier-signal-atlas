const s = {
  /** The save bar of a settings page (PtnSettings): every change waits for Save. */
  settings: {
    noChanges: "No changes yet",
    unsaved: "Unsaved changes",
    discarded: "Changes discarded",
    saved: "Saved. Settings apply on your next visit too.",
    /** "1 field needs fixing: Email for alerts"; without names, the short phone line. */
    fixing: (e, a) => `${e} ${e === 1 ? "field needs" : "fields need"} fixing${a && a.length ? `: ${a.join(", ")}` : ""}`,
    cancel: "Cancel",
    save: "Save settings",
    saveShort: "Save",
    looksRight: "Looks right."
  },
  /** Search and filter results (PtnSearch): the count always says how many of how many. */
  search: {
    count: (e, a, n) => n ? `Showing ${e} of ${a} findings` : `All ${a} findings`,
    countShort: (e, a) => `${e} of ${a} findings`,
    noMatch: (e, a) => `No findings match "${e || "anything"}" in ${a || "any area"}.`,
    tryShorter: "Try a shorter word, or search all areas.",
    nothingHidden: "Nothing is hidden by status.",
    clear: "Clear search and filters",
    allAreas: "All areas"
  },
  /** A data page section (BrDataPage): one big figure, its note and its state. */
  figure: {
    sameBoth: "Same in both formats",
    /** The other number format, in small type under the big figure (the BrDataPage board draws it). */
    otherFormat: (e, a) => `${e === "indian" ? "Indian" : "International"}: ${a}`,
    checkDue: "Source due for a check",
    howCounted: (e) => `${e} How we counted.`,
    noteLink: (e) => `How we counted, note ${e}`,
    placeholder: "[FIGURE]",
    placeholderWhy: "Shown as a placeholder, never a guess"
  },
  /** Phone navigation (LyPhoneNav): the bottom bar's item states, as a doc page shows them. */
  phoneNav: {
    states: {
      label: "Bar item states",
      default: "Default",
      selected: "Selected: peach disc, bolder label",
      pressed: "Pressed",
      focus: "Keyboard focus",
      unavailable: "Unavailable: says why in place of the name",
      news: "New items: a count, never a bare dot"
    }
  },
  /** Step progress (LyTour): how each step reads. */
  steps: {
    keyLabel: "How each step reads",
    done: "Done: peach disc with a tick, and what was decided under it",
    current: "Current: filled espresso, marked as the current step for screen readers",
    later: "Not yet: outline only, still readable"
  }
}, t = {
  rulesLabel: "Legend rules",
  filled: "Filled dark: the counted group, or the larger one",
  outline: "Outline: the second group",
  /** Where a board draws the second group peach (PicSquares). */
  peach: "Peach with an edge: the second group",
  missing: "Dashed outline: what is missing or not done"
};
export {
  s as P,
  t as S
};
//# sourceMappingURL=pattern-words-CxbwLW83.js.map
