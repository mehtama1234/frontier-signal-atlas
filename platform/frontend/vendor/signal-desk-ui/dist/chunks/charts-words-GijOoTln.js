const t = {
  /** The group's name for screen readers. */
  group: "Take the figures with you",
  downloadSvg: "Download SVG",
  copyCsv: "Copy CSV",
  /** The CSV's first column when the chart names none. */
  pointColumn: "Point",
  /** The CSV's status column: every figure carries its tag. */
  statusColumn: "Status",
  /** The CSV's last column, locked on (RULES.md, Sharing, export and print). */
  doesNotShowColumn: "What it does not show",
  copied: (o) => `Copied ${o} ${o === 1 ? "row" : "rows"} as CSV, with the "What it does not show" column.`,
  copyFailed: "This browser would not copy. The figures as text hold the same rows.",
  saved: (o) => `Saved ${o}.`,
  /** The line printed under an exported SVG, so the file keeps its tag and source. */
  svgFoot: (o, e) => e ? `${o} · Source: ${e}` : o
}, s = {
  totalLabel: "Total latency",
  slaLabel: (o) => `SLA ${o} ms`,
  withinBudget: (o, e) => `${o} ms total · ${e - o} ms under ${e} ms ceiling`,
  overBudget: (o, e) => `${o} ms total · ${o - e} ms over ${e} ms ceiling`,
  stageShare: (o, e) => `${o} ms (${e}% of total)`,
  stageColumn: "Stage",
  msColumn: "Latency (ms)",
  shareColumn: "Share",
  noteColumn: "Note",
  selectStage: "Pick a stage to read its millisecond share."
};
export {
  t as C,
  s as L
};
//# sourceMappingURL=charts-words-GijOoTln.js.map
