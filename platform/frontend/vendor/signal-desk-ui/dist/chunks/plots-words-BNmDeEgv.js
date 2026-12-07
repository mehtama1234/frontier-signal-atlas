const p = {
  viewGroup: "Show the grid or the text equivalent",
  grid: "Grid",
  textView: "Text equivalent",
  shared: "Shared axes",
  sort: "Sort by last value",
  sharedHead: "Axes shared.",
  sharedText: (e, t) => `Every panel runs 0 to ${e}, so a taller line means more ${t}.`,
  ownHead: "Axes not shared.",
  ownText: (e, t) => `${e} of ${t} panels now use their own scale, so heights do not compare. Each panel prints its axis, and the rust chip shows that axis against the shared one.`,
  inOrder: "in list order",
  sortedOrder: "sorted by last value, highest first",
  textLab: (e, t, a, o) => `Text equivalent · ${e} series, ${t} to ${a} · ${o}`,
  textRow: (e, t, a, o, s, i) => `${e}: ${t}. ${a} ${o}, highest ${s}.${i ? " (picked)" : ""}`,
  lastValue: "Last value",
  axisStamp: (e) => `axis 0–${e}`,
  sharedAxis: (e) => `shared axis 0–${e}`,
  ownAxes: "own axes",
  bigNote: (e, t, a, o) => `${e} to ${t}: ${a} · ${o ? "shared axis" : "own axis"}`,
  phoneNote: "The picked series grows to a taller row; the rest stay one line each."
}, u = {
  tryIt: "Try it",
  printView: "Print view",
  screenNote: "Screen view: colour fills.",
  printNote: "Print view: black and white, line styles only.",
  pointTo: "Point to callout",
  pointAria: (e, t) => `Point to callout ${e}: ${t}`,
  clear: "Clear",
  pointNote: "Pointing lights the matching ring and line on the poster; it never moves the layout.",
  statesLab: "Print-view toggle · states",
  states: ["Default", "Hover", "Keyboard focus", "Selected (on)", "Disabled"],
  mapLab: "What print view changes",
  mapHead: ["Part", "Screen", "Print (one ink)"],
  mapRows: [
    ["Measured centre", "Espresso fill", "Solid black"],
    ["Rings", "Tinted, dashed", "White; dash grows outward"],
    ["Pointed callout", "Rust line, peach row", "Heavy line, boxed row"],
    ["Does not show", "Sand block", "Dashed box"],
    ["Trim", "None", "Crop marks at the corners"]
  ]
}, w = {
  viewGroup: "Show the picture or the text equivalent",
  picture: "Picture",
  textView: "Text equivalent",
  showTrend: (e) => `Show trend line${e ? " (example fit)" : ""}`,
  nameOutliers: "Name the outliers",
  outlierName: (e, t, a) => `${e} ${t} · ${a ? "above" : "below"} the trend`,
  brushStarts: "Brush starts at",
  narrower: "Narrower",
  wider: "Wider",
  clear: "Clear",
  noBrush: "No brush. Move the slider to start one.",
  brushRead: (e, t, a) => `Brush: ${e} to ${t} ${a}`,
  presetsLabel: "Brush bands",
  noneSelected: "None selected",
  selected: (e, t) => `${e} of ${t} selected`,
  rAll: (e, t) => `all ${e}: r = ${t}`,
  rBrush: (e) => `within the brush: r = ${e}`,
  rBrushFew: "within the brush: r needs 3 or more points",
  textTrend: (e, t) => `A straight-line fit gives r = ${e}.${t ? " This is a fit to example values, not a cause." : " A fit is not a cause."}`,
  textSel: (e, t, a, o) => `The brush from ${t} to ${a} ${o} selects ${e}.`,
  textNoSel: "No brush set. Use the brush slider in the picture view."
}, m = {
  stage: "Stage",
  notRecorded: "Not recorded",
  stageAria: (e, t, a) => `${e}: ${t}${a ? `, at most ${a}` : ""}`,
  bandAria: (e, t, a, o) => `${e} to ${t}: ${a} to ${o}`,
  keyStates: [
    ["Counted", "Solid band, height to scale."],
    ["Hover or focus", "Turns rust; count shows on it."],
    ["Not recorded", "Dashed, drawn at its ceiling."],
    ["Zero", "Tapers to a hairline at 0."]
  ]
}, x = {
  view: "View",
  picture: "Picture",
  keyLabel: "Pick a layer to move it to the floor",
  onFloor: "on the floor",
  exampleShort: "ex.",
  noteStack: (e, t) => `Only the bottom layer reads true against the axis. ${e} sits on the floor now (rust ruler); every layer above starts where the one below ends, so read its thickness, not its height. The top edge is the ${t} total. Pick an area to move it to the floor.`,
  noteShare: (e, t, a, o) => `Shares only: each ${o} is stretched to 100%, so the growth from ${e} to ${t} ${a} a ${o} is gone. Only the bottom layer reads against the axis, and a layer can look like it shrinks when the others grow.`,
  noteLines: (e) => `Every line now reads true against the axis, but nothing shows the ${e} total. Use this view when the areas matter more than the whole.`,
  range: (e, t, a) => `${e} → ${t} a ${a}`,
  panelAria: (e, t, a, o, s, i, r) => `${e}: ${t ? "example, " : ""}from ${a} ${o} in ${s} to ${i} in ${r}.`,
  phoneNote: (e, t, a) => `On a phone the stack splits into one panel per area, all on one scale (0 to ${e} ${t}), so every line reads true.${a ? " Example split." : ""}`,
  chipStatesLab: "Key chip states",
  chipStates: ["Default", "Hover", "Focus", "Selected", "No data"]
}, b = {
  viewGroup: "Show the picture or the text equivalent",
  picture: "Picture",
  textView: "Text equivalent",
  binWidth: "Bin width",
  points: (e, t) => `${e} ${t ? "point" : "points"}`,
  pickLeft: "Pick the bin to the left",
  pickRight: "Pick the bin to the right",
  pickHint: "Pick a bar, or focus the chart and use the arrow keys.",
  /** The board's height label when heights are drawn per 0.1 point (VzHistogram). */
  perTenth: "Runs per 0.1 point",
  /** The drawn layout's lines (VzHistogram): the dashed-outline note, the phone note, the peak rule, "Peaks at this width:" and the shape note. */
  ghostNote: "dashed outline · previous width",
  phoneNote: "On a phone: ticks every whole point, five width buttons in place of the slider, readout below the chart. Bars stay tappable.",
  peakRule: (e) => `Peak count uses a simple rule (a bin of 2 or more ${e} taller than its left neighbour and not lower than its right). It is a reading aid, not a test.`,
  peaksAt: "Peaks at this width:",
  binCanDo: "What bin choice can do",
  binNote: "Bin choice can hide a shape or invent one. Wide bins merge two bunches into one hump; narrow bins turn single runs into spikes that are noise. Shifting the edges alone can move a peak. Check at least two widths, and the rug, before you name a shape.",
  textAll: (e, t, a, o) => `${e} ${t}, from ${a} to ${o}.`,
  textShape: (e, t, a, o) => `Histogram at a bin width of ${e}${t ? ", edges shifted by half a bin" : ""}: ${a} bins, ${o} ${o === 1 ? "peak" : "peaks"} by the simple rule.`,
  textBins: (e) => `Counts per bin: ${e}.`,
  textNoPick: "No bin picked. Use the arrow buttons in the picture view.",
  textPick: (e, t) => `Picked: ${e}, ${t}.`
}, k = {
  /** Where the divider sits, in words: oldShare is the share of the width still showing the old wording. */
  position: (e, t, a) => e <= 0 ? `Showing only the ${a}.` : e >= 100 ? `Showing only the ${t}.` : `Left ${e}%: ${t}. Right ${100 - e}%: ${a}.`,
  stepLeft: (e, t) => `Move ${e} divider left, showing more of ${t}`,
  stepRight: (e, t) => `Move ${e} divider right, showing more of ${t}`,
  quote: (e) => `“${e}”`,
  handleLab: "Divider handle · states",
  handleStates: ["Default", "Hover", "Focus", "Dragging", "At the end"],
  handleNote: "The divider is a real range input: Tab to it, then arrow keys move it in steps of 5%; Home and End jump to before and after.",
  phoneNote: "Dragging across a short line on a small screen is fiddly, so phones switch whole lines. The ledger and reason stay below, unchanged."
}, f = {
  evenGuide: "Even-split guide",
  splitHidden: "Split hidden",
  notYetIn: "Part counts not yet in",
  hidden: "hidden",
  showSplitFor: (e, t) => `${e}, ${t}: show example split`,
  cellAria: (e, t, a, o, s) => `${e}, ${t}: ${a} ${o}${s ? ", example" : ""}`,
  states: [
    ["Default", "platforms only"],
    ["Example split", "muted, dashed"],
    ["Picked cell", "peach, rust edge, twin row lit"],
    ["Empty", "outline only, says so"]
  ],
  statesLab: "States · each drawn to scale",
  statesAria: "Four states: groups only with hatched interiors, example split in dashed cells, one picked cell in peach, and an empty group drawn as a dashed outline.",
  emptyYet: (e) => `0 ${e} yet`
}, g = {
  /** The VzPartWhole board's verdict for two near-equal parts (donutWithCatch). */
  catchHead: "Donut fine, with a catch.",
  catchWhy: (e, t, a, o, s) => `Two parts that add to the whole. But ${e} and ${t} differ by only ${a} ${o}, under ${s}% of the ring: no reader can see which is larger from the angles. Write the gap in words.`,
  parts: "Parts",
  fewer: "One part fewer",
  more: "One part more",
  partsText: (e) => `${e} parts`,
  view: "View",
  picture: "Picture",
  textTwin: "Text twin",
  textTwinLab: "Text twin · same facts as the three pictures",
  checkHead: "Check",
  check: (e, t, a, o) => `The ${e} parts add to ${t} of ${a} ${o}, which is 100%.`,
  sentence: (e, t, a, o, s) => `${e}: ${t} ${a}, ${o} of the whole${s ? " (example split)." : "."}`,
  waffleAria: (e, t, a, o) => `${e} cells, one per ${t}, filled in ${a} runs: ${o}.`,
  ruleLab: "The rule in one table",
  waffleBoard: (e, t, a) => `${e} cells in ${t} rows of ${a}, filled part by part in the same order as the bars. No empty cells: the whole is ${e}, not 100.`,
  barsNoteReal: "The five-post gap is visible here: Reddit's bar is a little longer.",
  barsNoteExample: "One scale, 0 to 300 posts; sorted largest first where the parts allow.",
  waffleNoteReal: "LinkedIn is drawn solid and Reddit in outline, the second group's style.",
  waffleNoteMany: "Past six parts the runs blur; the waffle shows the whole, not the comparison.",
  waffleNoteExample: "Example split, drawn in muted fills.",
  anatomyLab: "Anatomy · check · the rule in one table",
  anatomyNote: "Parts slider · verdict line · donut with share labels · bars on one scale (0 to 300 posts) · waffle of real cells · check line.",
  phoneLab: "Phone · 390 wide · bars first",
  ruleHead: ["Parts", "Donut", "Bars", "Waffle"],
  ruleRows: [
    ["2 to 3", "Fine, with labels", "Fine", "Fine"],
    ["4", "Only if sizes differ a lot", "Best", "Fine"],
    ["5 or more", "Do not use", "Best", "Hard past 6"]
  ],
  phoneDonut: "Phones lead with bars; the donut follows below at two or three parts.",
  phoneBars: "Phones show bars only at this many parts; the donut is left out."
}, v = {
  viewGroup: "Show the chart or the text equivalent",
  chart: "Chart",
  textView: "Text equivalent",
  drawGroup: "Draw ranks or the values behind them",
  ranks: "Ranks",
  values: "Values",
  gapHead: "Ranks hide the size of the gaps.",
  /** 1st, 2nd, 3rd, 4th, 11th, 21st. */
  ordinal: (e) => {
    const t = e % 100, a = t >= 11 && t <= 13 ? "th" : { 1: "st", 2: "nd", 3: "rd" }[e % 10] ?? "th";
    return `${e}${a}`;
  },
  gapPairs: (e, t, a, o, s, i, r) => `In ${e}, ${t} and ${a} are ${o} apart, but ${s} and ${i} are ${r} apart. A rank chart draws both as one step.`,
  monthLabel: (e) => `Month: ${e}`,
  numberLine: (e, t, a) => `${e} as a number line: real distances between the ranks (${t}, 0 to ${a})`,
  pickGroup: "Pick an area to highlight its path",
  picked: (e, t, a, o) => `Picked: ${e}${t ? " (example)" : ""}. Rank by month: ${a}. Values: ${o}.`,
  textRow: (e, t, a, o, s) => `${e}: ranks ${t} from ${a} to ${o}; values ${s}.`,
  pickStrip: (e, t, a, o) => `${e}, ${t} to ${a}: ${o}`,
  monthKey: "rank · area · value bar to scale · change since last month"
}, y = {
  keyGroup: (e) => `${e}, counted`,
  keyPart: (e, t) => `${e} ${t}, example`,
  keyPicked: (e, t) => `Picked; its ${e} on the other ${t} is outlined in rust`,
  nothingPicked: "Nothing picked",
  /** "Hover, focus or tap a block. 267 came from LinkedIn and 272 from Reddit." */
  hint: (e) => `Hover, focus or tap a block. ${e.map(([t, a], o) => `${t}${o ? "" : " came"} from ${a}`).join(e.length === 2 ? " and " : ", ")}.`,
  groupKicker: (e) => `${e} · real count`,
  groupText: (e, t, a) => `${e}% of all ${t} captured. Its ${a} split is an example.`,
  partKicker: (e, t) => `${e} · ${t} · example`,
  partText: (e, t, a, o, s, i) => `Example: ${e}% of the ${t} ${a}. The same ${o} on ${s} is outlined in rust (${i}, example).`,
  real: "(real)",
  allRow: (e) => `All ${e}`,
  realTag: "Real count",
  exampleTag: "Example"
}, P = {
  viewGroup: "Show the pictures or the text equivalent",
  pictures: "Pictures",
  textView: "Text equivalent",
  lower: (e) => `Pick the next lower ${e}`,
  higher: (e) => `Pick the next higher ${e}`,
  pickHint: "Pick a dot to read its value.",
  /** "Run 31 · Lab A · Jun · 94.1% (example), below the median". */
  readLine: (e, t, a, o) => `${[...e, t].join(" · ")}${a ? " (example)" : ""}, ${o} the median`,
  /** "Run 31, Lab A, Jun: 94.1%, example": each dot's name. */
  dotName: (e, t, a) => `${e.join(", ")}: ${t}${a ? ", example" : ""}`,
  textAll: (e, t, a, o, s) => `${e} ${t}. Values run from ${a} to ${o}; the median is ${s}.`,
  textGroups: (e, t, a) => `By ${e}, ${t ? "example " : ""}medians: ${a}.`,
  textPeriods: (e, t, a) => `By ${e}, ${t}medians: ${a}.`,
  textPicked: (e, t) => `Picked: ${e.join(", ")}, ${t}.`,
  textNone: (e) => `No ${e} picked. Use the arrow buttons or a dot in the pictures view.`
}, T = {
  /** The VzRidgeline board's note when every ridge is fitted to its own peak. */
  fitEachNote: "Each ridge is scaled to its own peak, so compare where the ridges sit, not how tall they are. A smooth ridge drawn from 22 values looks as sure as one from 41; read the count at the right. More overlap packs rows tighter but lets a ridge hide the one behind it.",
  viewGroup: "Show the picture or the text equivalent",
  picture: "Picture",
  textView: "Text equivalent",
  overlap: "Ridge overlap",
  overlapNames: ["None", "Some", "More"],
  count: (e) => `n = ${e}`,
  pickGroup: (e) => `Pick an ${e} to drop its ruler`,
  pickHint: (e) => `Pick an ${e} name to drop its own ruler under its ridge.`,
  pickedLine: (e, t) => `${e.replace(/\.$/, "")}${t ? " (example)" : ""}. Its ruler sits under its ridge.`,
  /** "Robotics: 22 example papers, median 45 days, middle half 35 days to 60 days, range 20 days to 98 days." */
  line: (e, t, a, o, s, i, r, n) => `${e}: ${t} ${a}, median ${o}, middle half ${s} to ${i}, range ${r} to ${n}.`,
  textPicked: (e) => `Picked: ${e}.`,
  textNone: (e) => `No ${e} picked. Use the ${e} names in the picture view.`
}, S = {
  viewGroup: "Show the picture or the text twin",
  picture: "Picture",
  textView: "Text",
  /** The board's view names. */
  views: ["Dots only", "Dots + contours", "Hexbin"],
  /** The smoothing width in words, from a quarter to three times the standard rule. */
  widths: ["×¼ of the rule", "×½ of the rule", "×1, the standard smoothing rule (default)", "×2 of the rule", "×3 of the rule"],
  okShort: "Default, set by the standard smoothing rule. An author may change it only with a stated reason.",
  hexLabel: "Hex",
  keyLab: "Key · direct labels on the plot",
  phoneLab: "Phone · 390 · hexbin first",
  exampleLab: "example",
  phoneSay: "Phone hexbin of the same example runs.",
  readoutKick: "Readout · picked hex · example",
  loadStart: (e, t) => `${e.split(",")[0]} ${t}`,
  effNote: (e, t, a) => `${e.toLowerCase()} ${t} to ${a}, up`,
  phoneNote: "On a phone the hexbin opens first and the readout panel replaces tooltips. Contours stay one tap away; their lines are too fine to pick by touch.",
  axesNote: (e, t, a) => `across: ${e.toLowerCase()} · up: ${t.toLowerCase()}, ${a}`
}, N = {
  viewGroup: "Show the chart or the table twin",
  chart: "Chart",
  tableView: "Table twin",
  picked: "Picked",
  /** "Testing AI, example: 22 then 64 (up 42), rank 6th to 2nd. Overtook … Overtaken by no one." */
  pickedSay: (e, t, a, o, s, i, r, n, h) => `${e}${t ? ", example" : ""}: ${a} then ${o} (${s}), rank ${i} to ${r}. ${n.length ? `Overtook ${n.join(", ")}.` : "Overtook no one."} ${h.length ? `Overtaken by ${h.join(", ")}.` : "Overtaken by no one."}`,
  listLabel: "Pick a line"
}, L = {
  viewGroup: "Show the picture or the text equivalent",
  picture: "Picture",
  textView: "Text equivalent",
  showDots: "Show raw dots",
  showHidden: "Show what the box hides",
  pickGroup: (e) => `Pick a ${e}`,
  pickHint: (e) => `Pick a ${e} to read its numbers in words.`,
  /** "Lab B, 40 runs: lowest 94.62%, Q1 94.92%, median 95.66%, … No runs between 95.2% and 96.21%." */
  sumLine: (e, t, a, o, s, i, r, n, h, c, $, l) => `${e}, ${t} ${a}: lowest ${o}, Q1 ${s}, median ${i}, Q3 ${r}, highest ${n}. Whiskers ${h} to ${c}${$.length ? `; outliers ${$.join(" and ")}` : ""}${l ? `. No ${a} between ${l[0]} and ${l[1]}.` : "."}`,
  textPicked: (e) => `Picked: ${e}.`,
  textNone: (e) => `No ${e} picked. Use the ${e} buttons in the picture view.`,
  noneHere: (e) => `no ${e} here`,
  rowName: (e, t, a) => `${e}, median ${t}${a ? ", example" : ""}`,
  parts: { median: "median", q1: "Q1", q3: "Q3", whisker: "whisker", outlier: "outlier" }
}, A = {
  viewGroup: "Show the chart or the table twin",
  chart: "Chart",
  tableView: "Table twin",
  sortLabel: "Sort rows",
  picked: "Picked",
  pts: (e) => `${e} pts`,
  /** "Rose 26 points: better". */
  moved: (e, t, a) => `${e ? "Rose" : "Fell"} ${t}: ${a ? "better" : "worse"}`,
  /** "Testing AI, example: 18% before, 44% after. Rose 26 points: better." */
  say: (e, t, a, o, s) => `${e}${t ? ", example" : ""}: ${a} before, ${o} after. ${s}.`,
  sayMissing: (e, t) => `${e ? "Example: s" : "S"}tart value ${t}, after value not stated, so only the hollow dot is drawn.`,
  sortGapNote: (e) => `Largest gain first; falls last. ${e}`,
  sortStartNote: (e, t) => `${t ? "Lowest" : "Highest"} start first. ${e}`,
  up: (e) => `up ${e}`,
  down: (e) => `down ${e}`
}, R = {
  convWords: "Conversion in words",
  zoomTo: (e) => `Zoom to ${e}`,
  viewGroup: "Show the picture or the text twin",
  picture: "Picture",
  textView: "Text twin",
  gapNotMeasured: "Gap not measured",
  countNotRecorded: "count not recorded",
  notMeasured: "Not measured",
  unitBreak: (e, t) => `Unit changes here · ${e} above, ${t} below`,
  scaleOne: (e, t) => `One scale: 1 ${e.join(" or ")} = ${t} px.`,
  scaleZoomed: (e, t, a) => `Zoomed: 1 ${e} = ${t} px; ${a} bars stay at full scale.`
}, E = {
  viewGroup: "Show the picture or the text twin",
  picture: "Picture",
  textView: "Text twin",
  build: "Build",
  check: "Check",
  pickedStep: "Picked step",
  equalsTotal: "= total",
  stepUp: (e, t, a, o) => `Takes the running total from ${e} up to ${t} (step ${a} of ${o}).`,
  stepDown: (e, t) => `Takes the running total from ${e} down to ${t}. A removal is drawn hatched and dashed, pointing down; it is not marked as bad.`,
  totalPick: "Pick a step to see how it adds to this.",
  stepsTag: "Illustrative · example",
  partsTag: "Parts · example",
  addsUp: "Adds up · shown under every waterfall",
  errorLine: (e, t, a, o) => `Error · parts add to ${e}, ${t} ${a ? "short of" : "over"} the ${o}. Not drawn until fixed.`
}, d = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight"], H = {
  tableFrame: "The shared counts as a table, scrolls sideways",
  showAll: "Show all",
  pickGroups: "Pick areas",
  count: (e) => d[e] ?? String(e),
  allKicker: (e, t) => `All ${d[e] ?? e} areas${t ? " · example" : ""}`,
  oneKicker: (e, t) => `${e}${t ? " · example" : ""}`,
  manyKicker: (e, t) => `${e} areas picked${t ? " · example" : ""}`,
  allText: (e, t, a, o, s) => `The ${d[e] ?? e} areas share ${t} between them. The widest ribbon joins ${a} with ${o}: ${s}.`,
  oneText: (e, t, a, o, s, i, r) => `${e} shares ${t} with ${a} other areas. Most with ${o} (${s}), fewest with ${i} (${r}).`,
  twoText: (e, t, a) => `${e} and ${t} share ${a}. Checking those once covers both areas.`,
  manyText: (e, t, a) => `Between ${e} there are ${t}. ${a}.`,
  ribbonName: (e, t, a, o) => `${e} and ${t} share ${a}${o ? " (example)" : ""}. Press to pick this pair.`,
  keyLine: "Muted and outlined: example. Peach with a rust edge: picked.",
  areaHead: "Area"
};
export {
  v as B,
  H as C,
  S as D,
  R as F,
  b as H,
  p as M,
  g as P,
  T as R,
  N as S,
  y as T,
  E as W,
  L as a,
  P as b,
  A as c,
  f as d,
  m as e,
  w as f,
  x as g,
  k as h,
  u as i
};
//# sourceMappingURL=plots-words-BNmDeEgv.js.map
