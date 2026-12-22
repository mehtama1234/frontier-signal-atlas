import { jsx as e, jsxs as a, Fragment as Me } from "react/jsx-runtime";
import { useState as Pe, createContext as Ft, useRef as ys, useContext as vt, useSyncExternalStore as $t, useEffect as es, useId as Wt, createElement as It, useMemo as Xa } from "react";
import { a as yt, S as Fe } from "./Status-CWRjdk7G.js";
import { u as ia, c as F } from "./utils-DHSPp2Zo.js";
import { m as Fa, u as ma, b as Ya, r as Ae, c as Xe, n as ba, d as Ua, l as Ie, e as Ra, t as De, s as as, f as Is, g as Za, a as Dt, w as ss, h as zt, o as xs, i as jt } from "./core-BxmGU17i.js";
import { T as aa, a as Qe, P as sa, A as ka, u as ua, s as Os, d as Ea, M as cs, e as Ns, D as Kt, b as la, m as na, S as ze, c as Ha, C as Ds, H as Vt, L as kt } from "./parts-DyFCF6pI.js";
import { l as Ze, M as $a, A as Wa, F as ts, r as ea, s as Mt, S as ms } from "./words-TLrjDgDv.js";
import "./HeatGrid-kfmA2AzE.js";
import { M as ca, S as Ga, B as _a, a as ha, b as xa, C as Na, D as da, c as Sa, F as Ta, H as pa, T as Ma, d as fa, P as Ye, R as wa, e as Qa, f as Je, g as va, W as Oa } from "./plots-words-BNmDeEgv.js";
import { C as Ut } from "./charts-words-GijOoTln.js";
import { B as Ue } from "./Button-CeTM4X5b.js";
import { T as ns, S as _s, F as Da, M as ya, a as gs, P as Yt } from "./charts3-DU0U8PEW.js";
import { T as Ct, a as Xs, b as St, S as Bs, C as Qs } from "./Forms-CZrRuAZ7.js";
import { A as At, P as Js, I as Ja } from "./IconButton-D1ZMSfvC.js";
import { I as ga } from "./icons-CT_oB0DN.js";
import { S as Tt } from "./ScrollFrame-CCLk9mps.js";
import { u as Lt } from "./hooks-PCHJpgDi.js";
const ds = (s, t, l) => `${s} ${s === 1 ? t : l}`, il = {
  plural: ds,
  stepOut: "Step out",
  whereYouAre: "Where you are",
  backTo: (s) => `Back to ${s}`,
  researchSet: "Research set",
  allThemes: "All themes",
  /** How deep a source was read, shallowest first. Paper sets and lecture sets use different words for the same four steps. */
  depthPapers: ["Metadata", "Abstract", "Full paper", "Artifact"],
  depthLectures: ["Listed", "Selected sections", "Whole lecture", "Artifact"],
  depthHead: "How deep the evidence goes",
  depthNone: "none",
  gaugeKey: (s) => `Gauge: ${s.join(" · ").toLowerCase()}`,
  gaugeRule: "Filled: at least one source read this deep. Dashed: none.",
  scale: (s, t) => `Scale · 1 ${s} = ${t} px`,
  picked: "Picked; press to step out.",
  pressToPick: "Press to pick.",
  /** The six fundamental limits a why-ladder bottoms out in, in plain words. */
  limits: {
    information: "Information",
    waiting_or_movement: "Waiting or movement",
    feedback_or_delay: "Feedback or delay",
    sample_support: "Sample support",
    boundary_constraint: "Boundary constraint",
    incentive_or_proxy_gap: "Incentive or proxy gap"
  },
  ladderRungs: ["What changed", "Why it helps", "Why that matters"],
  limitHead: "Its fundamental limit · one of six",
  simplePicture: "A simple picture",
  disproof: "How you would disprove it",
  inPlainWords: "In plain words",
  answerChanges: "The answer changes if",
  draftReview: "Draft · awaiting meaning review",
  lensNames: ["Academia", "Industrial lab", "Industry"],
  lensGap: "Gap",
  noLens: "No frontier trend has been matched to this theme yet.",
  notToScale: "Rings are not to scale; their order is.",
  zoomBand: "Zoomed, not to full scale"
}, ol = {
  view: "View",
  pictures: "Pictures",
  text: "Text",
  questions: (s) => ds(s, "question", "questions"),
  sources: (s) => ds(s, "source", "sources"),
  /** The kicker above the headline: "Deep dive · 6 questions · 7 sources". */
  kicker: (s, t, l) => `${s} · ${ds(t, "question", "questions")} · ${ds(l, "source", "sources")}`,
  findingsBehind: (s) => `${s} findings behind this brief`,
  findingsSplit: (s, t, l, i) => `${s} measured · ${t} partly measured · ${l} ${l === 1 ? "guess" : "guesses"} · ${i} not stated`,
  findingsLabel: (s, t, l, i, d) => `${s} findings in rows of 10: ${t} measured, ${l} partly measured, ${i} ${i === 1 ? "guess" : "guesses"}, ${d} not stated`,
  sourceAria: (s, t) => `Source ${s}: ${t}`,
  picked: (s, t) => `Source ${s} picked · used in sections ${t.join(", ")}`,
  usedIn: (s, t) => `Source ${s} · used in sections ${t.join(", ")}`,
  nonePicked: "No source picked",
  pickHint: "Pick a number in the brief to see its source.",
  sourcesHead: "Sources, numbered as cited",
  doesNotShow: "What it does not show",
  doesNotShowCount: (s) => `What it does not show · ${s}`,
  barsKey: (s, t) => `Bars from zero, one scale · ${s} · longest is ${t}`,
  pairLead: (s, t, l) => `${s} vs ${t}, ${l} apart`,
  pairKey: (s, t) => `Bars from zero · ${s} · source ${t}`,
  sourceN: (s) => `source ${s}`,
  exportH: "Export",
  paper: "Paper",
  paperSize: "Paper size",
  toSlides: "Export to slides",
  toPdf: "Export to PDF",
  notExported: "Not exported yet.",
  making: "Making the PDF",
  failed: "Could not make the PDF. Try again; the brief is unchanged."
}, ta = {
  showTypes: "Show types",
  view: "View",
  graph: "Graph",
  list: "List",
  key: "Key",
  /** The six kinds of node: one word, then the plural for the filter chips. */
  types: {
    concept: ["Concept", "Concepts"],
    paper: ["Paper", "Papers"],
    project: ["Project", "Projects"],
    trend: ["Trend", "Trends"],
    company: ["Company", "Companies"],
    opportunity: ["Opportunity", "Opportunities"]
  },
  /** How far a link's evidence went, strongest first; "Not checked" is a gap, not a weak link. */
  evidence: ["In use", "Laboratory", "Modelled", "Mixed", "Proposed", "Not checked"],
  evidenceLine: "How far the evidence went: In use · Laboratory · Modelled · Mixed · Proposed · Not checked.",
  keyPublic: "the source says it",
  keyReading: "we drew the link",
  keyProposal: "a test to run",
  shown: (s, t, l, i) => `${s} of ${t} nodes · ${l} of ${i} links shown`,
  graphLabel: (s, t) => `How things connect: ${s} nodes and ${t} links. Each node is a button.`,
  nodeLabel: (s, t, l) => `${s}, ${t}, ${l} links`,
  kicker: (s, t) => `${s} · ${t} links`,
  nonePicked: "Nothing picked",
  pickHint: "Pick a node to see its links in words.",
  listLabel: "Every node and its links, by type",
  empty: "Nothing matches these filters.",
  showAll: "Show all types"
}, dl = {
  lab: "Lab",
  /** The four links of the chain, in order. */
  steps: ["Problem", "Failed shortcut", "Mechanism", "Where it stops"],
  chain: "The chain, in four steps",
  simulated: "Simulated, not a real model",
  result: "The measured result",
  before: "Before · shortcut",
  after: "After · mechanism",
  measured: "What was measured",
  notMeasured: "What was not measured",
  anchors: "Anchor papers",
  kicker: (s, t, l) => `Lab ${s} · ${t} · ${l}`,
  run: (s, t, l) => `seed ${s} · CPU · ${t} ms · script ${l}`,
  line: (s, t, l) => `At ${s}: ${t} with the mechanism, ${l} with the shortcut.`,
  status: (s, t, l) => `Lab ${s} · ${t} · point ${l} picked`,
  noGap: (s) => `No gap: both held ${s}.`,
  gap: (s, t) => `Mechanism minus shortcut: ${s}${t ? ", slower than the shortcut here." : "."}`,
  barsLabel: (s, t, l, i) => `Two bars from a real zero, ${s}, at ${t}: shortcut ${l}, mechanism ${i}`,
  curveLabel: (s, t, l) => `Both runs across the six points, ${s}: shortcut ${t}; mechanism ${l}`,
  oneOf: (s) => `One of ${s} labs`,
  stagesNote: (s, t) => `${s} in each of ${t} stages, in rows of 10 · every lab runs on a CPU, from scratch`,
  stagesLabel: (s, t, l, i) => `${s} labs as squares, ${t} in each of ${l} stages; this lab is in ${i}`
}, rl = {
  view: "View",
  map: "Map",
  list: "List",
  show: "Show",
  showPhone: "Show, phone",
  all: (s) => `All ${s}`,
  bets: (s) => `Bets ${s}`,
  keyGuess: "Dotted box: a guess",
  keyBet: "Filled count: holds a bet",
  keyZone: (s, t) => `Bet zone: ease ${s} or more, risk ${t} or less`,
  zone: "Bet zone",
  mapTitle: "Feasibility against risk",
  shown: (s, t, l) => `${s} of ${t} shown · ${l} boxes`,
  xAxis: "Feasibility, 1 (hard) to 5 (easy) →",
  yAxis: "Risk, 1 (low) to 5 (high) →",
  mapAria: (s, t) => `Feasibility against risk: ${s} opportunities in ${t} range boxes. Feasibility runs 1 (hard) to 5 (easy); risk 1 (low) to 5 (high).`,
  range: (s) => s[0] === s[1] ? String(s[0]) : `${s[0]}–${s[1]}`,
  nOps: (s) => `${s} ${s === 1 ? "opportunity" : "opportunities"}`,
  bubbleAria: (s, t, l, i) => `${s} ${s === 1 ? "opportunity" : "opportunities"}, feasibility ${t}, risk ${l}${i ? `, ${i} ${i === 1 ? "bet" : "bets"}` : ""}`,
  inBox: "In this box:",
  boxWord: (s, t, l) => `feasibility ${s}, risk ${t} · ${l} ${l === 1 ? "opportunity" : "opportunities"}`,
  inBoxGroup: "Opportunities in this box",
  textTwin: 'Text twin · same ranges · "Not measured" is not 0',
  tableLabel: "Opportunities as a table",
  opportunity: "Opportunity",
  feasibility: "Feasibility",
  risk: "Risk",
  value: "Value",
  proposal: "Proposal",
  sure: { measured: "Measured", "partly measured": "Partly measured", "early signs": "Early signs", "a guess": "A guess", "not measured": "Not measured" },
  sureNote: { measured: "solid, filled", "partly measured": "solid, half filled", "early signs": "dashed", "a guess": "dotted", "not measured": "empty track, in words" },
  notMeasured: "Not measured",
  withSure: (s, t) => `${s} · ${t}`,
  steps: { watch: "Watch", validate: "Validate", test: "Test", invest: "Invest", stop: "Stop" },
  noProposal: "No proposal yet",
  proposalSteps: "Proposal steps",
  say: (s, t, l, i, d, y) => `${s}: feasibility ${t}, risk ${l}, both ${i}. ${d} ${y}`,
  valueNotMeasured: "Value not measured.",
  valueRange: (s, t, l) => `Value ${s} ${t}, ${l}.`,
  sayProposal: (s, t, l) => `Proposal: ${s.toLowerCase()}, bet ${t} of ${l}.`,
  sayNone: "No proposal yet.",
  betRank: (s, t) => `Bet ${s} of ${t}`,
  notBet: (s) => `Not one of the ${s} bets`,
  trackAria: (s, t, l) => `${s} ${t} on a scale of 1 to 5, ${l}`,
  valueAria: "Value: not measured",
  noRange: (s) => `${s} · no range given`,
  wtH: "What would have to be true",
  problemH: "The problem",
  source: (s) => `Source: ${s}`,
  noSource: "No source cited for this problem yet.",
  decideH: "What would decide it",
  stopIf: "Stop if this is not true:",
  ends: { feasibility: ["hard", "easy"], risk: ["low", "high"] },
  sureH: "How sure · drawn the same in every range",
  shapesExample: "· shapes are example",
  phoneLine: (s) => `Feasibility across, risk up · ${s}`,
  phoneFrame: "Feasibility against risk, drawn to scale, scrolls sideways",
  memberLine: (s, t, l) => `${s} · ${t} · ${l}`,
  valueLower: "value not measured",
  oursNote: (s) => `Feasibility and risk are our guesses; not checked with ${s}.`,
  noValueH: (s, t) => `Value: not measured for ${s} of ${t}`
}, cl = {
  view: "View",
  ledger: "Ledger",
  table: "Table",
  showClaims: "Show claims",
  showPhone: "Show claims, phone",
  verdicts: { met: "Met", missed: "Missed", moved: "Moved", unknown: "Not yet known" },
  all: (s) => `All ${s}`,
  filter: (s, t) => `${s} ${t}`,
  keyRange: "Guided range",
  keyDelivered: "Delivered",
  keyOpen: "Open end: no end given",
  colNum: "#",
  colClaim: "Claim · guided · delivered",
  colPic: "Guide and result, each on its own scale",
  colVerdict: "Verdict",
  sub: (s, t) => `Guided ${s} · delivered ${t}`,
  rowAria: (s, t, l, i, d) => `${s}. ${t}. Guided ${l}; delivered ${i}. ${d}.`,
  textTwin: "Text twin · same claims · words stay words",
  claim: "Claim",
  guided: "Guided",
  delivered: "Delivered",
  verdict: "Verdict",
  noEnds: "growth, no ends given",
  noRange: "New range not recorded · result not yet known",
  compsH: "Comparable sales, % change",
  gapWord: (s) => `Not recorded: our extract starts at ${s}`,
  notYet: ["Not yet", "reported"],
  claimN: (s, t) => `Claim ${s} of ${t}`,
  judgedH: "How we judged it",
  notShowH: "What it does not show",
  notYetKnown: "Not yet known",
  /** The picked claim's Source slot: where the guide and the result come from. */
  sources: (s, t) => `Guided: ${s} · Delivered: ${t}`,
  /** The gap on a claim whose result is not in yet. */
  notYetGap: (s) => `Delivered, ${s}`,
  /** The delivered figure's own tag, kept beside the guide's tag on the card. */
  deliveredTag: (s) => `Delivered: ${s}`,
  uncheckedH: "Said, with no figure to check",
  limitsH: "What this ledger does not show",
  tally: (s) => `${s.met} met · ${s.missed} missed · ${s.moved} moved · ${s.unknown} not yet known`,
  phoneHead: (s, t) => `${s} · ${t} claims`
}, hl = {
  view: "View",
  field: "Field",
  list: "List",
  keyBar: "Sentences naming the force · rust: alongside AI",
  scale: (s, t) => `Scale: ${s} sentences = ${t} px`,
  fieldAria: (s, t) => `Seven forces, each named in ${s}’s 10-K: ${t.join(", ")}.`,
  fieldFrame: "Forces bars, scrolls sideways",
  fieldPart: (s, t, l) => `${s} ${t} (${l} with AI)`,
  raySub: (s, t) => `${s} · ${t} with AI`,
  rayAria: (s, t, l) => `${s}: named in ${t} sentences of its 10-K, ${l} alongside AI`,
  textTwin: "Text twin · same counts · same order",
  force: "Force",
  sentences: "Sentences in its 10-K",
  alongsideAi: "Alongside AI",
  sureEconomy: "How sure, economy-wide",
  forceN: (s, t) => `Force ${s} of ${t}`,
  howItWorks: (s) => `How it works for ${s}'s AI`,
  ownWords: "In its own words",
  named: (s, t) => `Named in its 10-K: ${s} sentences, ${t} alongside AI`,
  squaresAria: (s, t) => `${s} squares in rows of 10; ${t} in rust, alongside AI`,
  squaresNote: "One square per sentence, rows of 10 · rust: the sentence also names AI · counted by us",
  economy: "Across the US economy",
  sure: (s) => `How sure: ${s}`,
  helps: "Helps",
  hurts: "Hurts",
  signals: "Early signals",
  econSource: (s, t, l) => `Market signals, ${s} force: ${t} findings, read ${l}`,
  watch: (s) => `Signal to watch at ${s}`,
  saysH: (s) => `Says: ${s} AI statements since 2025`,
  saysKey: (s, t, l) => `Solid: 10-K, ${s} · outlined: 10-Q, ${t} · dashed: 8-K, ${l}`,
  saysAria: (s, t, l, i) => `${s} squares: ${t} from 10-K filings, ${l} from 10-Q filings, ${i} from 8-K filings`,
  resultsH: "Results: 0 against a comparison group",
  missingToday: "Missing today:",
  moat: "The moat",
  edge: "Edge:",
  strengthens: "Strengthens:",
  wearsAway: "Wears away:",
  phoneHead: (s, t) => `${s} · ${t} forces`,
  forceGroup: "Force",
  barsNote: (s) => `Bars: sentences in its 10-K naming each force; rust: alongside AI. ${s} is the longest.`,
  barValue: (s, t) => `${s} · ${t} AI`,
  helpsLine: "Helps:",
  hurtsLine: "Hurts:"
}, ml = {
  railLabel: (s) => `Trends, ${s}. Pick one to open its card.`,
  trendOf: (s, t) => `Trend ${s} of ${t}`,
  status: "Status",
  qualified: "Qualified trend",
  confidence: "Confidence",
  confAria: (s, t) => `Confidence ${s.toLowerCase()}, ${t} of 3`,
  confNote: "low · medium · high, from the evidence class",
  horizon: "Horizon",
  ownersHead: (s) => `Decision owners · ${s} roles`,
  openTest: "Open test · what could change it",
  trendFoot: (s, t) => `From ${s} ${s === 1 ? "source packet" : "source packets"} · portfolio updated ${t}`,
  ledger: "Signal ledger",
  ledgerHead: (s) => `${s} signals, each pinned to a source`,
  showSignals: "Show signals",
  all: "All",
  marksAria: (s, t) => `${s} signals: ${t.map((l) => `${l.n} ${l.label.toLowerCase()}`).join(", ")}`,
  ledgerKey: ["○ baseline", "▲ strengthens", "▼ weakens", "✕ triggers a disproof"],
  noDisproof: "No signal has triggered a disproof yet.",
  noDisproofNote: "Each trend keeps its disproof test written down. A signal that meets one is logged here first.",
  showAllSignals: "Show all signals",
  baseNote: (s) => `${s} baseline entries pin each trend’s starting mechanism; they are not listed. Triggers a disproof: none logged yet.`,
  futuresHead: (s) => `${s} scenarios from saved evidence: not market forecasts`,
  noProbability: "probability · not estimated, on purpose",
  dateBasis: "Sep 2026 · today’s date basis",
  or: "or",
  leading: "Leading indicators",
  ruleOut: "Would rule it out",
  watchHead: (s, t) => `What fires a review · ${s} late, ${t} waiting`,
  late: "Late",
  waiting: "Waiting",
  ageAria: (s, t) => `${s} days since the last capture; usual interval ${t} days`,
  ageShort: (s, t) => `${s} days · usual ${t}`,
  ageScale: (s) => `Bars on one scale, 0 to ${s} days · the tick is the usual interval`,
  ageLine: (s, t, l) => `${s} · ${t} days since the last capture; usual interval ${l} days`,
  checked: (s) => `checked ${s}`,
  questionsHead: (s) => `Open questions behind ${s}`,
  questionsMore: (s, t, l) => `${s > 0 ? `and ${s} more for this pair · ` : ""}${t} open in all, ${l}`,
  nextLook: "Next to look at",
  prevTrend: "Previous trend",
  nextTrend: "Next trend",
  rulesHead: (s, t) => `${s} dated rules, ${t} jurisdictions`,
  officialNotices: "official notices and filings",
  rulesAria: (s, t, l, i) => `${s} rules from ${t} to ${l}, on lanes for ${i.join(", ")}`,
  today: "today",
  timelineKey: (s) => ["◆ in force or decided", "◇ dashed · scheduled", `rust line · today, ${s}`],
  rulesOldest: "Rules, oldest first",
  notShownYet: (s) => `${s} · the record does not show it yet`,
  rule: "Rule",
  links: { rule: "Rule", act: "Activity changed", payer: "Who pays first", effect: "Business effect", kpi: "What to measure" },
  wholeChain: "The whole chain",
  wrongIf: "Would show we are wrong",
  abroadHead: (s) => `${s} articles on our reading list, by region`,
  countsOurs: "the counts are ours; the articles are public",
  articles: (s, t) => `${s}: ${t} ${t === 1 ? "article" : "articles"}`,
  abroadNote: (s, t, l) => `Bars from zero to ${s} articles · ${t} of ${l} flag regulatory risk`,
  mapHead: (s, t) => `${s} states with a rule in our records, ${t} not recorded`,
  mapAria: (s) => `States, ${s}. Pick one to read its rules.`,
  stateNone: "Nothing in our records for this state.",
  pickedRule: "Picked rule",
  statesWithRule: "States with a rule",
  notRecordedN: (s) => `${s} not recorded`,
  earlierRule: "Earlier rule",
  laterRule: "Later rule",
  policyStates: {
    loadingNote: "Loading the rules. The map waits for them.",
    emptyLine: "No rule in this window.",
    emptyNote: "The lanes stay drawn, with the dates.",
    errorLine: "The state records didn’t load.",
    errorNote: 'Every tile shows "Not checked", never blank.',
    notRecorded: "Not recorded",
    noneLine: (s) => `${s} states have no record here.`,
    noneNote: 'Hatched, never drawn as "no rule".'
  },
  gridHead: (s, t) => `${s} cells · ${t} still proposed`,
  gridAria: (s, t, l, i) => `${s} industry families by ${t} functions. ${l}. The business sits in ${i}, proposed.`,
  offer: "The offer",
  boundary: "Boundary",
  ownRecord: "the registration and goal, as the business’s own record",
  pathHead: "Referral to reconciled outcome",
  receiptRule: "a proposed next action is not an authorization until its owner returns a matching receipt",
  agentLane: "Agent lane · proposes the next action, records waits, never decides",
  disruptions: "Disruptions",
  breaksAt: (s) => `Breaks at step ${s}`,
  agentMay: "The agent may",
  ownerDecides: "Only the owner decides",
  failsClosed: "fails closed when ownership or authority is unclear",
  ownHead: (s, t) => `${s} owners, kept separate · ${t} operations`,
  ownerCols: ["Owner", "Owns", "Does not own", "Operations"],
  perReferrals: (s) => `Per ${s} referrals (example)`,
  noRealCase: "no real case or payment",
  unitAria: (s, t, l) => `${s} squares: ${t} referrals on the normal path, ${l} through an exception path (example)`,
  unitKey: (s, t) => `solid · ${s} on the normal path · outlined · ${t} through an exception (example)`,
  perCase: "Per completed case (example)",
  money: (s) => `$${s}`,
  moneyScale: (s) => `Bars from $0 to $${s} · all example figures`,
  wouldMeasure: "What it would measure",
  syntheticOnly: "synthetic runs only: no live outcome yet",
  prevBreak: "Previous disruption",
  nextBreak: "Next disruption",
  workflowStates: {
    loadingNote: "Loading the registration. Owners come first.",
    emptyLine: "No disruption recorded on this run.",
    emptyNote: "The exception paths stay listed.",
    errorLine: "An owner’s receipt didn’t arrive.",
    errorNote: "The step waits; nothing is inferred from silence.",
    held: "Held",
    heldLine: "Not ready for production.",
    heldNote: "Until live owners, review and hosting are shown."
  },
  updateKinds: "Four kinds of update a watch must handle",
  updateKindsNote: "each update says what changed, which reading it touches and whether the next step changes",
  refusalRule: "If a word claims more than the owner’s receipt shows, the agent does not write it.",
  states: {
    loading: "Loading",
    loadingNote: "Loading the ledger. Cards arrive first.",
    empty: "Empty",
    emptyNote: "An empty lane is shown, never hidden.",
    error: "Error",
    errorLine: "The signal ledger didn’t load.",
    errorNote: "The cards still show. The ledger is not counted as empty.",
    stale: "Stale",
    staleLine: (s, t) => `Trend cards are ${s} days old; the usual interval is ${t}.`,
    staleNote: "Findings from them may be out of date."
  }
}, ul = {
  h: "Pain and payoff",
  lands: (s) => `Where the money lands: ${s}`,
  who: "Who has the pain:",
  today: "Today",
  withBet: "With the bet",
  earlier: (s) => `${s} a year earlier`,
  line: (s, t) => `${s} · ${t}`,
  afterLine: (s) => `${s} · Our proposal · not measured`,
  forScale: (s, t, l) => `For scale: ${s}, ${t}. ${l}`,
  barAria: (s, t, l, i) => `${s}: ${t}; ${l}: ${i}, on one scale`,
  movesOn: "Moves on when"
}, pl = {
  /** "worked out · Medium sure · 2026-11-12" beside the kit tag. */
  line: (s, t, l) => yt.line(s, t, l),
  sureRule: "How sure follows the kind: a published figure High, worked out from published figures Medium, our assumption or a simulation Low.",
  notMeasured: "Not measured"
}, _l = {
  stackFrame: "The planned watts against the cap, drawn to scale, scrolls sideways",
  scaleFrame: "Cost against break-even, log scale, scrolls sideways",
  hub: "All challenges",
  pages: "Pages of this challenge",
  tabs: ["The challenge", "Workbench", "Business model", "Test plan"],
  stakes: (s) => `The ${s}, drawn to scale`,
  pickPart: "Pick a part of the watts",
  planned: (s) => `Planned: ${s}`,
  cap: (s) => `The cap: ${s} · ${yt.line("Public evidence", "High", "2026")}`,
  left: (s) => `Left under the cap ${s}`,
  doesNotShow: "Does not show · ",
  source: (s) => `Source: ${s}`,
  places: "Three places an analog chip could sit",
  place: "Place",
  where: "Where · ",
  ourReading: "Our reading · ",
  must: "What must be true",
  converter: "The converter, against the break-even",
  breakEven: (s) => `Break-even ${s}`,
  axis: "Energy per conversion, pJ, log scale · shaded: analog wins",
  knowH: "What we know, what we don’t",
  know: "What we know",
  dont: "What we don’t",
  settle: "What would settle it",
  openPlan: "Open the test plan",
  nextTest: "Next test · ",
  phoneLine: (s, t, l, i) => `Planned ${s} of ${t}; ${l} left, about ${i} needed.`,
  states: { part: "Part", hover: "Hover", focus: "Keyboard focus", picked: "Picked", gap: "A gap, never a zero", verdicts: "Verdicts" },
  verdicts: { tell: "Can’t tell", watch: "Watch", not: "Not there yet", clears: "Clears" }
}, gl = {
  bandFrame: "Watts the model adds, three bands to scale, scrolls sideways",
  costFrame: "Equipment cost to scale, scrolls sideways",
  stopRule: "Stop rule · ",
  protocol: "The protocol · eight steps, the same every time",
  runs: (s, t) => `${s} runs in all · ${t} minutes of logging`,
  takes: "What it takes",
  notPriced: "Not priced",
  equipment: "Equipment, at the prices read",
  item: "Item",
  price: "Price",
  mark: "Mark",
  results: "What each result means",
  tryReading: "Try a reading",
  thisReading: "This reading · ",
  fallsIn: (s, t, l) => `${s} falls in ${t}. ${l}`,
  scaleNote: "Watts the model adds, to scale. The AI budget is 1.5 W.",
  fool: "What could fool us · six ways the meter can mislead, and the guard for each",
  guard: "Guard · ",
  after: "After a go · simulate the whole model",
  needs: "It needs",
  gives: "It would give",
  notRun: "Not run yet: nothing in this step is a result",
  sheet: "The record sheet · one row a run",
  download: "Download the record sheet (CSV)",
  notRecorded: "Not recorded",
  states: { hover: "Hover", focus: "Keyboard focus", notLogged: "A run not yet logged" }
}, fl = {
  ladderFrame: "The ladder drawn, scrolls sideways",
  ladder: "The ladder · least sure at the foot, most sure at the top",
  under: "What sits under the rungs today",
  noneYet: "None yet",
  stageOf: (s, t) => `Stage ${s} of ${t}`,
  labRef: "Lab reference · ",
  climb: "To climb one rung · ",
  tags: "The tag each rung can carry",
  noTag: "No kit tag yet",
  grid: "Where each stage stands · pick a stage",
  stages: "Stages",
  stage: "Stage",
  key: "Key",
  rung: (s) => `rung ${s}`,
  rungOf: (s, t) => `Rung ${s} of ${t}`,
  next: (s) => `Next: ${s.toLowerCase()}`,
  nextWord: ", next",
  claimNext: (s) => `${s} next`,
  labNot: (s) => `Lab reference, not ${s}`,
  empty: "Empty rung",
  noLab: "none for this stage",
  besideLadder: ", beside the ladder",
  rungState: { reached: "Reached by some stages", next: (s) => `Next for stages ${s}`, lab: "Lab reference only", not: "Not reached" },
  states: { reached: "Reached", next: "Next", lab: "Lab reference", notReached: "Not reached", empty: "Empty rung, never hidden", hover: "Hover", focus: "Keyboard focus", picked: "Picked" }
}, bl = {
  timeFrame: "Sealed predictions on one timeline, scrolls sideways",
  bandFrame: "Stop and held bands to scale, scrolls sideways",
  verdict: { draft: "Drafted", wait: "Locked · waiting", held: "Held", stop: "Stop rule met", overdue: "Overdue · not scored", cant: "Could not be run" },
  stateNote: { draft: "Not locked", wait: "Locked, no result", held: "Scored, held", stop: "Scored, stop", overdue: "Date passed, no result", cant: "The test could not be run" },
  tally: { draft: "Drafted", locked: "Locked", wait: "Waiting", scored: "Scored" },
  ledger: "The ledger",
  show: "Show",
  filters: ["All", "Waiting", "Scored", "Drafts"],
  predictions: "Predictions",
  noRows: "No prediction in this view. The others stay in the ledger.",
  dates: "The dates, to scale · lock to deadline",
  datesKey: "Dot: locked · bar: the time it runs · tick: by when · red square: result logged · dashed: a draft, not locked.",
  today: (s) => `Today · ${s}`,
  fields: { belief: "We believe", test: "The test", count: "What we count", held: "It held if", stop: "We stop if", byWhen: "By when", who: "Who decides" },
  heldIf: (s) => `the result is at least ${s}`,
  stopIf: (s) => `it is below ${s}. This is the stop rule.`,
  stopBelow: (s) => `Stop below ${s}`,
  heldAt: (s) => `Held at ${s} or more`,
  locked: (s) => `Locked ${s}`,
  fingerprint: (s) => `Fingerprint ${s}`,
  cannotChange: "The words and numbers cannot be changed.",
  stillNeeded: "Still needed before you can lock · ",
  lock: "Lock this card",
  result: "The result · ",
  noScoreDraft: "None: a draft is not scored.",
  waiting: (s) => `Waiting until ${s}. Logged once when it comes; it cannot be changed afterwards.`,
  draftLine: (s, t) => `Not locked · held at ${s} or more; stop below ${t}`,
  lockedLine: (s, t, l) => `Locked ${s} · by ${t} · ${l} decides`,
  states: { disabled: "Disabled until every field is set", hover: "Hover", focus: "Keyboard focus", gap: "A field not set, never a guess" }
}, xl = {
  group: "Zoom level",
  zoomIn: "Zoom in",
  zoomOut: "Zoom out",
  keys: "Keys: + zooms in, − zooms out.",
  chain: "The chain of names",
  levelOf: (s, t) => `Level ${s} of ${t}`,
  traceUp: "Trace it back up",
  traceNote: "Each line is the same model seen from one level up; the names in the chain above say which file each number comes from.",
  states: { current: "Current level", hover: "Hover", focus: "Keyboard focus", disabled: "Disabled at the last level", stale: "Stale · an input changed", staleNote: "Stale, not unknown, not wrong", empty: "A level with nothing in it yet", notBuilt: "Not built yet" }
}, Nl = {
  askFrame: "Who to ask, one square an input, scrolls sideways",
  queue: "Find out first · ranked",
  howToGet: "How to get it",
  all: "All",
  tiers: {
    block: { head: "The answer waits for it", short: "waits for it", note: "Missing: the answer cannot be worked out without it", why: "It is Missing, and the answer cannot be worked out without it." },
    flip: { head: "The answer turns on it", short: "turns on it", note: "a different figure can flip the answer", why: "The answer turns on it: a different figure changes whether analog clears its bar." },
    rank: { head: "Can’t be ranked yet", short: "not ranked yet", note: "until the Missing figures above are filled", why: "Its effect can’t be ranked until the Missing figures above are filled." }
  },
  ownHead: "Your own figures",
  ownNote: "typed in; out of the queue",
  ownTier: "Your own figure: out of the queue",
  ownShort: "your own",
  ownPick: "Your own figure",
  ownWhy: "Your own figure: it no longer waits in the queue.",
  ownState: "Your own",
  noneBlock: "Nothing blocks the answer now: it can be worked out.",
  noneHere: "None here in this view.",
  barKey: "Bar length is the rank in words, not an amount: solid full, the answer waits; rust, it can flip; dotted, it cannot be ranked yet; grey, your own figure.",
  rankOf: (s, t) => `Rank ${s} of ${t}`,
  ask: "Ask",
  who: "Who can answer",
  cost: "Cost and time",
  notStated: "Not stated",
  yourNumber: "Your own number",
  placeholder: "Type a number",
  bad: "Type a number, like 5000",
  saved: "Saved as your own figure",
  emptyMissing: "Empty until you type",
  emptyBorrowed: "Leave empty to keep the borrowed figure",
  waitingFor: (s, t) => s ? `Waiting for ${s} of ${t}` : "Waiting for none",
  waitLine: (s) => `Waiting for: ${s.join(", ")}. Type your own number to move one out of the queue.`,
  allIn: "All four missing figures are your own now. A planning sum, not a measurement.",
  whoAll: (s) => `Who to ask, all ${s === 9 ? "nine" : s}`,
  whoKey: "One square an input · filled: it blocks the answer · rust: it can flip it · dotted: not ranked yet.",
  states: { missing: "No figure at all", borrowed: "Taken from another case", own: "Typed in, moves out of the queue", empty: "Empty", focus: "Keyboard focus", error: "Error · Type a number, like 5000", hover: "Hover", noCost: "No cost is invented" }
}, wl = {
  show: "Show",
  views: ["Today", "Target", "Both"],
  key: "Key",
  keyWait: "Records or work waiting",
  keyPush: "Push: handed on, not pulled",
  keyChange: "Change to test",
  keyRework: "Rework loop",
  notMeasured: "Not measured",
  notNamed: "Not named yet",
  ct: (s) => `C/T · ${s}`,
  owner: (s) => `Owner · ${s}`,
  stepT: (s) => `step · ${s}`,
  waitT: (s) => `wait · ${s}`,
  lead: "Lead time",
  steps: (s) => `${s}: steps`,
  ladder: (s) => `${s}: step and wait times, none measured yet`,
  stepOf: (s, t, l) => `${s} · step ${t} of ${l}`,
  fields: { what: "What happens", time: "Time in the step", wait: "Wait after it", owner: "Owner", waits: "What waits" },
  notStatedMap: "Not stated in the map",
  paid: "Nothing waits: the work is paid",
  paidShort: "paid",
  changes: "The changes to test",
  rule: "Rule · ",
  phoneLine: "step and wait · Not measured",
  states: { step: "Step", hover: "Hover", focus: "Keyboard focus", picked: "Picked", added: "New in the target", time: "A time not measured, never a zero", owner: "An owner still to name" }
}, vl = {
  datesFrame: "Look-again dates to scale, scrolls sideways",
  openNote: "Open the note",
  remindWeek: "Remind me in a week",
  remindMoved: (s) => `Reminder moved to ${s}. The look-again date in the note stays.`,
  dates: "The dates, to scale",
  datesNote: "Four weeks of tries, then four more for the one repeated. Dates are examples.",
  happened: "What happened in each try",
  written: (s, t) => `${s} of ${t} written`,
  writtenTries: (s, t) => `${s} of ${t} picked tries`,
  example: "Example",
  howEnded: (s) => `How it ended · ${s}`,
  whatHappened: "What happened",
  ends: ["It finished", "It stopped early", "Did not start"],
  notWritten: "Not written yet",
  draft: "The assistant drafts the update · each item proposed",
  why: "Why · ",
  decide: (s) => `Decide: ${s}`,
  choices: ["Accept", "Edit", "Leave open"],
  noteKind: "Decision note · v3 draft",
  whereH: "Where it is",
  stage: "Note stage",
  fields: { where: "Where it is", results: "Results written", changes: "Changes from v2", kept: "Kept" },
  whereNow: "Trying · on hold until the tries are done",
  keptNow: "v1 and v2, read-only",
  noChanges: "Nothing accepted yet: v3 would be v2 plus the results written.",
  rule: "The rule · ",
  ruleText: "You agree to a choice yourself; the tools never do. The note moves to Chosen only when you say so.",
  save: (s) => `Save as ${s}`,
  saved: (s) => `Saved as ${s}. v1 and v2 are kept.`,
  versions: "Versions · every save is new, the old kept",
  nextLook: (s) => `next look ${s}`,
  states: { notPicked: "Not picked", picked: "Picked", focus: "Keyboard focus", hover: "Hover", draft: "Not saved yet", kept: "Kept, read-only", empty: "Empty", emptyLine: "Nothing written yet for this try." }
}, rs = {
  example: "example",
  nothingPicked: "Nothing picked",
  noneYet: (s) => `No ${s} yet`,
  regions: (s) => `${s} regions`,
  /** The list twin's counts on the board. */
  countExample: (s) => s === 0 ? "none yet" : `${s} example`,
  states: { default: "default", hover: "hover", pressed: "pressed", focus: "focus", selected: "selected", empty: "empty" }
}, Gt = [[0.1, "tenth"], [0.2, "fifth"], [0.25, "quarter"], [1 / 3, "third"], [0.5, "half"], [2 / 3, "two thirds"], [0.75, "3 quarters"]];
function Zt(s, t, l) {
  const i = s / t;
  if (i >= 0.995) return "all";
  const d = l ? ` of ${l}` : "";
  if (i < 0.075) return `under a tenth${d}`;
  const y = [[0.1, "a tenth"], [0.2, "a fifth"], [0.25, "a quarter"], [1 / 3, "a third"], [0.5, "half"], [2 / 3, "two thirds"], [0.75, "three quarters"], [0.9, "nearly all"]];
  let N = y[0];
  for (const C of y) Math.abs(Math.log(i / C[0])) < Math.abs(Math.log(i / N[0])) && (N = C);
  return `about ${N[1]}${d}`;
}
const Ge = {
  tableFrame: "The parts as a table, scrolls sideways",
  twinLab: "Table twin · phone width (390), the icicle turns upright",
  example: "Example",
  exampleWord: "example",
  nothingPicked: "Nothing picked · example counts",
  pickHint: (s) => `Pick a block to stretch it across. Sizes follow "${s}".`,
  area: "Area",
  topic: "Topic",
  exampleCounts: "example counts",
  sourcesCounted: "sources counted, our reading",
  countedReading: "counted, our reading",
  picked: "Picked; press to step out.",
  pressToPick: "Press to pick.",
  levelAbove: "level above",
  scale: (s, t) => `Scale · 1 ${s} = ${t.toFixed(1)} px`,
  rulerHead: "Word ruler · how lengths become words",
  rulerNote: 'Each share takes the nearest mark, with "about". Under 1 in 100 says so; the whole says "all".',
  rulerNoteFraction: 'Each share takes the nearest mark, with "about". Under a tenth says so; the whole says "all".',
  byArea: "By area",
  inside: (s) => `Inside ${s}`,
  part: "Part",
  share: "Share",
  counted: (s) => `${s} counted`,
  twinNote: "Share is of the picked block, in words from the ruler.",
  twinNoteOther: "Sources: example counts, except posts on testing AI, counted (our reading)."
}, ja = {
  sortedBy: (s, t, l) => `Sorted by ${s.toLowerCase()}, ${t ? l ? "A to Z" : "Z to A" : l ? "low to high" : "high to low"}`,
  empty: (s) => `No ${s} counted yet: line not drawn, not a zero`,
  monthByMonth: (s) => `${s}, month by month`,
  states: { hover: "Hover", focus: "Focus", opened: "Opened", sortedBy: "Sorted by", empty: "Empty · area with no signals yet" }
}, oa = {
  example: "Example",
  allKicker: "All areas · example counts",
  areaKicker: "Area · example counts",
  topicKicker: (s) => `${s} › topic · example count`,
  rootLine: (s) => `Pick an area to zoom in. Each dot is one ${s}.`,
  areaLine: (s, t) => `${s} across ${t} topics. Pick a topic to zoom in.`,
  topicLine: (s) => `${s}. Pick a dot to read one; filled dots have their own wording.`,
  zoomArea: (s, t, l) => `Zoom into ${s}: ${t} in ${l} topics, example counts.`,
  zoomTopic: (s, t) => `Zoom into ${s}: ${t}, example count.`,
  byArea: (s) => `${s.charAt(0).toUpperCase()}${s.slice(1)} by area`,
  byTopic: (s) => `${s.charAt(0).toUpperCase()}${s.slice(1)} by topic`,
  inTopic: (s, t) => `${s.charAt(0).toUpperCase()}${s.slice(1)} in ${t}`,
  barNote: (s, t) => `One ${s} = ${t} px of bar, at every level.`,
  sizeKeyHead: "Why the bars · size key",
  twinLab: "Bars twin · phone width (390), bars replace circles",
  sizeKeyText: "The right circle holds five times the area of the left one, yet looks barely twice as wide. Eyes read width, not area. Read exact sizes from the bars."
}, Xt = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"], Ka = (s, t = !1) => {
  const l = s >= 0 && s <= 20 ? Xt[s] : String(s);
  return t ? l.charAt(0).toUpperCase() + l.slice(1) : l;
}, za = {
  nothingPicked: "Nothing picked · example arcs",
  head: (s, t) => `${Ka(s, !0)} findings, ${Ka(t)} arcs`,
  pickHint: (s) => `Pick a finding to keep only its arcs.${s ? ` ${Ka(s, !0)} ${s === 1 ? "pair shares" : "pairs share"} two ideas.` : ""}`,
  findingKicker: (s) => `Finding · shares ideas with ${s}`,
  linkedTo: (s) => `Linked to: ${s.join("; ")}.`,
  twinLab: "List twin · phone width (390), the line already fits",
  twinHead: "Each idea and the findings it joins",
  example: "Example"
}, Pa = {
  example: "Example",
  nothingPicked: "Nothing picked · example links",
  pickHead: "Pick a cell or a name",
  gap: "gap",
  idle: (s, t, l, i) => `${Ka(s, !0)} findings, ${Ka(t)} ideas, ${Ka(l)} links out of ${s * t} cells. ${Ka(i, !0)} links are sourced; ${Ka(l - i)} are our reading.`,
  cellKicker: (s) => `Cell · ${s}`,
  rowKicker: (s, t) => `Row · ${s} ${t} ideas`,
  colKicker: (s) => `Column · holds up ${s} findings`,
  twinTitle: "Each finding rests on",
  tipHead: "Matrix or network?",
  tipText: "Pick the matrix when links are many, labels must stay readable, or you are hunting for gaps. Pick the node-link view when there are few links and you want to follow a path from one idea to another.",
  twinLab: "List twin · phone width (390), rows become a list"
};
function Rs({ values: s, max: t, min: l = 0, width: i = 120, height: d = 28, markLast: y = !0, example: N, label: C, ticks: h, area: m, xLabels: r, chip: g, on: _, className: Q }) {
  t > l || Ae("Sparkline", "the shared scale needs a top above its bottom."), s.forEach((j) => {
    j !== null && Xe("Sparkline", j, "A value");
  });
  const Z = h ? 30 : 2, ve = i - (g !== void 0 ? 12 : 4), ae = d - (r ? 19 : 3), Ne = Ie([0, Math.max(1, s.length - 1)], [Z, ve]), Y = Ie([l, t], [ae, 4]);
  let le = "", ce = "", W = !1, z = 0;
  const I = [], oe = (j) => {
    W && (ce += `L${Ne(j).toFixed(1)} ${ae}L${Ne(z).toFixed(1)} ${ae}Z`);
  };
  s.forEach((j, re) => {
    if (j === null) {
      oe(re - 1), W = !1;
      return;
    }
    j > t && I.push(re);
    const J = Y(Math.min(t, Math.max(l, j))), u = `${W ? "L" : "M"}${Ne(re).toFixed(1)} ${J.toFixed(1)}`;
    W || (z = re), le += u, ce += u, W = !0;
  }), oe(s.length - 1);
  let x = -1;
  for (let j = s.length - 1; j >= 0; j--) if (s[j] !== null) {
    x = j;
    break;
  }
  const B = Math.floor((s.length - 1) / 2), D = g === void 0 ? 0 : Math.max(1, Math.min(1, g) * (ae - 4));
  return /* @__PURE__ */ a("svg", { className: F("sd-spark", Q), width: i, height: d, role: C ? "img" : void 0, "aria-label": C, "aria-hidden": C ? void 0 : !0, focusable: "false", children: [
    h && h.map((j) => /* @__PURE__ */ a("g", { children: [
      /* @__PURE__ */ e("line", { className: "sd-axis__grid", x1: Z, x2: ve, y1: Y(j), y2: Y(j) }),
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: Z - 6, y: Y(j) + 4.5, textAnchor: "end", children: j })
    ] }, j)),
    /* @__PURE__ */ e("line", { className: "sd-spark__base", x1: Z, x2: ve, y1: ae, y2: ae }),
    m && /* @__PURE__ */ e("path", { className: "sd-spark__area", d: ce }),
    /* @__PURE__ */ e("path", { className: F("sd-spark__line", N && "sd-spark__line--example", _ && "sd-spark__line--on"), d: le }),
    I.map((j) => /* @__PURE__ */ e("path", { className: "sd-spark__beyond", d: `M${Ne(j) - 5} 6L${Ne(j)} 0L${Ne(j) + 5} 6Z` }, j)),
    y && x >= 0 && /* @__PURE__ */ e("circle", { className: "sd-dot--now", cx: Ne(x), cy: Y(Math.min(t, Math.max(l, s[x]))), r: "3.5" }),
    g !== void 0 && /* @__PURE__ */ a("g", { children: [
      /* @__PURE__ */ e("rect", { className: "sd-spark__chip", x: i - 6, y: ae - D, width: "5", height: D }),
      /* @__PURE__ */ e("rect", { className: "sd-spark__chipbox", x: i - 6, y: 4, width: "5", height: ae - 4 })
    ] }),
    r && /* @__PURE__ */ a("g", { children: [
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: Ne(0), y: d - 3, children: r[0] }),
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: Ne(B), y: d - 3, textAnchor: "middle", children: r[1] }),
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: Ne(s.length - 1), y: d - 3, textAnchor: "end", children: r[2] })
    ] })
  ] });
}
const Qt = (s) => `${s}${s % 100 >= 11 && s % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][s % 10] ?? "th"}`, Ba = (s) => {
  for (let t = s.length - 1; t >= 0; t--) if (s[t] !== null) return s[t];
  return null;
}, et = (s) => Math.max(0, ...s.filter((t) => t !== null));
function $l({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, x: h, panels: m, allowOwnAxes: r = !0, allowSort: g = !0, max: _, textToggle: Q, band: Z = "note", area: ve, initialPicked: ae = null, lastWord: Ne = ca.lastValue, tags: Y, phoneTitle: le, phoneBeside: ce, panelEnds: W, sharedNote: z, drawn: I, card: oe, ...x }) {
  const B = Fa(x), D = ia(void 0, "multiples"), [j, re] = ma(900), [J, u] = Pe(!0), [G, fe] = Pe(!1), [de, K] = Pe(!1), [b, v] = Pe(ae), [P, A] = Pe("");
  Ya("SmallMultiples", B.unit, m), m.forEach((k) => {
    k.values.length !== h.length && Ae("SmallMultiples", `"${k.label}" has ${k.values.length} values for ${h.length} x positions.`), k.values.forEach((H) => {
      H !== null && (Xe("SmallMultiples", H, k.label), H < 0 && Ae("SmallMultiples", `counts start at zero ("${k.label}" has ${H}).`));
    });
  });
  const c = Math.max(1, ...m.flatMap((k) => k.values.filter((H) => H !== null))), R = _ ?? ba(0, c, 3).slice(-1)[0];
  c > R && Ae("SmallMultiples", `a value (${c}) is above the shared top (${R}).`);
  const $ = (k) => ba(0, Math.max(1, et(k.values)), 2).slice(-1)[0], U = [...m];
  G && U.sort((k, H) => (Ba(H.values) ?? -1) - (Ba(k.values) ?? -1));
  const o = re >= (ce ? 620 : 900) ? 5 : re >= 660 ? 4 : re >= 440 ? 3 : 1, se = 12, O = o === 1 ? re : Math.floor((re - se * (o - 1)) / o), M = (k, H) => {
    if (!k) return;
    const ue = [...m];
    H && ue.sort((ye, n) => (Ba(n.values) ?? -1) - (Ba(ye.values) ?? -1));
    const S = ue.findIndex((ye) => ye.key === k) + 1, q = m.find((ye) => ye.key === k);
    A(`${q.label} is picked, now ${Qt(S)} of ${m.length}.`);
  }, ee = (k, H) => {
    const ue = H ? null : k;
    v(ue), M(ue, G);
  }, ge = (k) => k === null ? "–" : B.num(k), X = h[0] ?? "", _e = h[h.length - 1] ?? "", E = h[Math.floor((h.length - 1) / 2)] ?? "", f = G ? ca.sortedOrder : ca.inOrder, ne = m.filter((k) => $(k) !== R).length, w = y ?? /* @__PURE__ */ e(aa, { caption: `${U.length} series, ${X} to ${_e}${G ? ", sorted by last value" : ""}`, columns: ["Series", ...h], rows: U.map((k) => [k.label, ...k.values.map(ge)]) }), be = y ?? /* @__PURE__ */ e("ul", { className: "sd-multiples__text", children: U.map((k) => /* @__PURE__ */ e("li", { children: ca.textRow(k.label, k.values.map(ge).join(", "), Ne, ge(Ba(k.values)), B.num(et(k.values)), k.key === b) }, k.key)) }), he = le ? /* @__PURE__ */ a("div", { className: "sd-multiples__phone", children: [
    /* @__PURE__ */ a("div", { className: "sd-multiples__phead", children: [
      /* @__PURE__ */ e("span", { className: "sd-multiples__ptitle", children: le }),
      /* @__PURE__ */ e("span", { className: "sd-multiples__stamp", children: J ? ca.sharedAxis(B.num(R)) : ca.ownAxes })
    ] }),
    U.map((k) => {
      const H = b === k.key, ue = Ba(k.values);
      return /* @__PURE__ */ a("button", { type: "button", className: "sd-multiples__prow", "aria-pressed": H, "aria-label": `${k.label}: last value ${ue === null ? Ze.notRecorded : B.words(ue)}. ${H ? "Press to shrink." : "Press to enlarge."}`, onClick: () => ee(k.key, H), children: [
        /* @__PURE__ */ e("span", { className: "sd-multiples__pname", children: k.label }),
        /* @__PURE__ */ e(Rs, { values: k.values, max: J ? R : $(k), width: 156, height: H ? 60 : 24, area: !0, on: H, markLast: !1 }),
        /* @__PURE__ */ e("span", { className: "sd-multiples__plast", children: ge(ue) })
      ] }, k.key);
    }),
    /* @__PURE__ */ e("p", { className: "sd-multiples__pnote", children: ca.phoneNote })
  ] }) : null;
  return /* @__PURE__ */ a(
    Qe,
    {
      tid: D,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      tags: le && ce ? void 0 : Y,
      source: d,
      showText: Q ? !1 : N,
      card: oe,
      className: F("sd-smallmult", I && "sd-smallmult--drawn", le && "sd-smallmult--phone", le && ce && "sd-smallmult--beside", C),
      hideHead: !!(le && ce),
      controls: /* @__PURE__ */ a(Me, { children: [
        Q && /* @__PURE__ */ a("div", { className: "sd-multiples__views", role: "group", "aria-label": ca.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !de, onClick: () => K(!1), children: ca.grid }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": de, onClick: () => K(!0), children: ca.textView })
        ] }),
        r && /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": J, onClick: () => u(!J), children: ca.shared }),
        g && /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": G, onClick: () => {
          fe(!G), M(b, !G);
        }, children: ca.sort }),
        le && ce && Y && /* @__PURE__ */ e("span", { className: "sd-chart__tags sd-board__wk-sp", children: Y })
      ] }),
      text: w,
      after: /* @__PURE__ */ e("p", { className: "sd-vh", role: "status", "aria-live": "polite", children: P }),
      children: [
        Z === "always" ? /* @__PURE__ */ a("div", { className: F("sd-multiples__band", !J && "is-own"), "aria-live": "polite", children: [
          /* @__PURE__ */ e("svg", { width: "20", height: "20", viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: J ? "M4 4v16h16M4 12h16" : "M12 3 2 20h20L12 3zM12 10v4M12 17v.5" }) }),
          /* @__PURE__ */ a("p", { children: [
            /* @__PURE__ */ e("b", { children: J ? ca.sharedHead : ca.ownHead }),
            " ",
            J ? ca.sharedText(B.num(R), B.unit) : ca.ownText(ne, m.length)
          ] })
        ] }) : J ? /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: z ?? `Shared axes: every panel runs 0 to ${B.words(R)}, so heights compare across panels.` }) : /* @__PURE__ */ a("p", { className: "sd-chart__warn", role: "note", children: [
          /* @__PURE__ */ e("b", { children: "Own axes." }),
          " Each panel is scaled to its own top, printed on its scale chip. Heights do not compare across panels."
        ] }),
        Q && de ? /* @__PURE__ */ a("div", { className: "sd-multiples__textbox", children: [
          /* @__PURE__ */ e("p", { className: "sd-multiples__textlab", children: ca.textLab(U.length, X, _e, f) }),
          be
        ] }) : /* @__PURE__ */ a(sa, { plotRef: j, label: s, children: [
          I ? /* @__PURE__ */ e("ul", { className: "sd-multiples sd-multiples--drawn", children: U.map((k) => {
            const H = Ba(k.values), ue = J ? R : $(k), S = k.values.map((n, V) => 24 + 140 * V / Math.max(1, k.values.length - 1)), q = (n) => 80 - n * 70 / ue, ye = k.values.flatMap((n, V) => n === null ? [] : [`${S[V].toFixed(1)},${q(n).toFixed(1)}`]);
            return /* @__PURE__ */ a("li", { className: "sd-multiples__panel", children: [
              /* @__PURE__ */ e("span", { className: "sd-multiples__pt", children: k.label }),
              /* @__PURE__ */ a("svg", { className: "sd-multiples__fig", width: 170, height: 100, viewBox: "0 0 170 100", role: "img", "aria-label": `${k.label}: ${k.values.map((n, V) => `${h[V]} ${n === null ? Ze.notRecorded : B.num(n)}`).join(", ")}.`, children: [
                /* @__PURE__ */ e("line", { className: "sd-multiples__gl", x1: 24, x2: 164, y1: 10, y2: 10 }),
                /* @__PURE__ */ e("line", { className: "sd-multiples__gl", x1: 24, x2: 164, y1: 45, y2: 45 }),
                /* @__PURE__ */ e("line", { className: "sd-multiples__base", x1: 24, x2: 164, y1: 80, y2: 80 }),
                /* @__PURE__ */ a("g", { className: "sd-multiples__tk", textAnchor: "end", children: [
                  /* @__PURE__ */ e("text", { x: 18, y: 84, children: "0" }),
                  /* @__PURE__ */ e("text", { x: 18, y: 49, children: B.num(ue / 2) }),
                  /* @__PURE__ */ e("text", { x: 18, y: 14, children: B.num(ue) })
                ] }),
                /* @__PURE__ */ e("polyline", { className: "sd-multiples__ln", points: ye.join(" ") }),
                H !== null && /* @__PURE__ */ e("circle", { className: "sd-multiples__now", cx: 164, cy: q(H), r: 3.5 }),
                /* @__PURE__ */ a("g", { className: "sd-multiples__tk", children: [
                  /* @__PURE__ */ e("text", { x: 24, y: 97, children: X }),
                  /* @__PURE__ */ e("text", { x: 164, y: 97, textAnchor: "end", children: `${_e}: ${ge(H)}` })
                ] })
              ] })
            ] }, k.key);
          }) }) : /* @__PURE__ */ e("ul", { className: F("sd-multiples", `sd-multiples--c${o}`, ve && "sd-multiples--area"), children: U.map((k) => {
            const H = b === k.key, ue = $(k), S = J ? R : ue, q = H && o > 1 ? O * 2 + se - 24 : O - 24, ye = H ? o > 1 ? 150 : 90 : 40, n = Ba(k.values);
            return /* @__PURE__ */ e("li", { className: F("sd-multiples__panel", H && "is-picked"), children: /* @__PURE__ */ a(
              "button",
              {
                type: "button",
                className: "sd-multiples__btn",
                "aria-pressed": H,
                "aria-label": `${k.label}: last value ${n === null ? Ze.notRecorded : B.words(n)}. ${k.values.map((V, we) => `${h[we]} ${V === null ? Ze.notRecorded : B.num(V)}`).join(", ")}. ${H ? "Press to shrink." : "Press to enlarge."}`,
                onClick: () => ee(k.key, H),
                children: [
                  /* @__PURE__ */ a("span", { className: "sd-multiples__name", children: [
                    /* @__PURE__ */ e("span", { children: k.label }),
                    /* @__PURE__ */ e("span", { className: "sd-multiples__last", children: n === null ? "–" : B.num(n) })
                  ] }),
                  /* @__PURE__ */ e(
                    Rs,
                    {
                      values: k.values,
                      max: S,
                      width: Math.max(60, q),
                      height: ye + (ve && H ? 16 : 0),
                      ticks: H ? Ua(0, S, S, 2) : void 0,
                      area: ve,
                      on: ve && H,
                      markLast: !ve || H,
                      xLabels: ve && H ? [X, E, _e] : void 0,
                      chip: ve && !H && !J ? Math.min(1, ue / R) : void 0
                    }
                  ),
                  ve ? H ? /* @__PURE__ */ e("span", { className: "sd-multiples__stamp", children: ca.bigNote(X, _e, k.values.map(ge).join(", "), J) }) : !J && /* @__PURE__ */ e("span", { className: "sd-multiples__stamp", children: ca.axisStamp(B.num(ue)) }) : !J && /* @__PURE__ */ a("span", { className: "sd-multiples__chip", children: [
                    "0 to ",
                    B.num(S)
                  ] }),
                  W && /* @__PURE__ */ a("span", { className: "sd-multiples__ends", children: [
                    /* @__PURE__ */ e("span", { children: X }),
                    /* @__PURE__ */ a("span", { children: [
                      _e,
                      ": ",
                      ge(n)
                    ] })
                  ] }),
                  k.status && /* @__PURE__ */ e(Fe, { kind: k.status })
                ]
              }
            ) }, k.key);
          }) }),
          he && !ce && he
        ] }),
        he && ce && !(Q && de) && /* @__PURE__ */ a("div", { className: "sd-board__cell sd-multiples__phonewrap", children: [
          /* @__PURE__ */ e("span", { className: "sd-board__label", children: ce }),
          he
        ] })
      ]
    }
  );
}
function yl({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, x: h, xLong: m, rows: r, max: g, rowHead: _ = "Row", totalLabel: Q = "Total", shapeHead: Z, scaleNote: ve, sparkLabel: ae, initialSort: Ne, initialOpen: Y, openHeading: le, chevron: ce = "text", sortLine: W, tags: z, drawn: I, ...oe }) {
  const x = Fa(oe), B = ia(void 0, "sparktable"), [D, j] = Pe(Ne ?? null), [re, J] = Pe({}), [u, G] = Pe(Y ?? null);
  Ya("SparkTable", x.unit, []), r.forEach((o) => {
    var se;
    o.values && o.values.length !== h.length && Ae("SparkTable", `"${o.label}" has ${o.values.length} values for ${h.length} columns.`), (se = o.values) == null || se.forEach((O) => {
      O !== null && (Xe("SparkTable", O, o.label), O < 0 && Ae("SparkTable", `counts start at zero ("${o.label}" has ${O}).`));
    });
  });
  const fe = (o) => o.values ? o.values.reduce((se, O) => se + (O ?? 0), 0) : null, de = (o) => o.values ? Ba(o.values) : null, K = (o) => {
    if (!o.values) return null;
    const se = o.values.find((M) => M !== null), O = Ba(o.values);
    return se == null || O === null ? null : O - se;
  }, b = (o, se) => se === "label" ? o.label : se === "last" ? de(o) : se === "total" ? fe(o) : K(o), v = (o) => {
    const se = [...r];
    return o && se.sort((O, M) => {
      const ee = b(O, o.col), ge = b(M, o.col);
      if (ee === null) return 1;
      if (ge === null) return -1;
      const X = typeof ee == "string" ? ee.localeCompare(ge) : ee - ge;
      return o.dir === "ascending" ? X : -X;
    }), se;
  }, P = v(D), A = () => {
    Object.keys(re).length && J({});
  }, c = (o) => {
    const se = { col: o, dir: (D == null ? void 0 : D.col) === o && D.dir === "descending" || o === "label" ? "ascending" : "descending" }, O = P.map((ge) => ge.key), M = v(se).map((ge) => ge.key), ee = {};
    M.forEach((ge, X) => {
      const _e = O.indexOf(ge) - X;
      _e && (ee[ge] = _e);
    }), j(se), J(ee);
  }, R = [
    { col: "label", label: _ },
    { col: null, label: Z ?? `${h[0]} to ${h[h.length - 1]}` },
    { col: "last", label: (m == null ? void 0 : m[h.length - 1]) ?? h[h.length - 1] },
    { col: "total", label: Q },
    { col: "change", label: "Change" },
    { col: null, label: "Status" }
  ], $ = (o) => o.example || i, U = (o) => !!($(o) || o.splitExample);
  return /* @__PURE__ */ a(
    Qe,
    {
      tid: B,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      tags: z,
      source: d,
      showText: N,
      className: F("sd-sparktable", I && "sd-sparktable--drawn", C),
      text: y ?? /* @__PURE__ */ e(aa, { columns: [_, ...h], rows: r.map((o) => [o.label, ...o.values ? o.values.map((se) => se === null ? "–" : x.num(se)) : h.map(() => "not counted")]) }),
      children: [
        W && D && /* @__PURE__ */ e("p", { className: "sd-sparktable__sortline", children: ja.sortedBy(R.find((o) => o.col === D.col).label, D.col === "label", D.dir === "ascending") }),
        /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: ve ?? /* @__PURE__ */ a(Me, { children: [
          "One scale for every row: 0 to ",
          x.words(g),
          ", in every sparkline, bar and opened chart. Rows are never stretched to fill their box."
        ] }) }),
        /* @__PURE__ */ e("div", { className: "sd-sparktable__wrap", children: /* @__PURE__ */ a("table", { className: "sd-sparktable__table", "aria-labelledby": B, children: [
          /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ e("tr", { children: R.map((o) => /* @__PURE__ */ e("th", { scope: "col", "aria-sort": o.col && (D == null ? void 0 : D.col) === o.col ? D.dir : void 0, children: o.col ? /* @__PURE__ */ a("button", { type: "button", className: "sd-sparktable__sort", onClick: () => c(o.col), children: [
            o.label,
            /* @__PURE__ */ e("span", { "aria-hidden": "true", children: (D == null ? void 0 : D.col) === o.col ? D.dir === "ascending" ? " ↑" : " ↓" : "" })
          ] }) : o.label }, o.label)) }) }),
          /* @__PURE__ */ e("tbody", { children: P.map((o) => {
            var _e;
            const se = u === o.key, O = re[o.key], M = ((_e = o.values) == null ? void 0 : _e.filter((E) => E !== null && E > g)) ?? [], ee = fe(o), ge = K(o), X = de(o);
            return [
              /* @__PURE__ */ a("tr", { className: F("sd-sparktable__row", se && "is-open"), children: [
                /* @__PURE__ */ a("th", { scope: "row", "data-label": _, children: [
                  /* @__PURE__ */ a("button", { type: "button", className: "sd-sparktable__open", "aria-expanded": se, "aria-controls": `${B}-${o.key}`, onClick: () => {
                    A(), G(se ? null : o.key);
                  }, children: [
                    o.label,
                    ce === "icon" ? /* @__PURE__ */ e("svg", { className: F("sd-sparktable__chev", se && "is-open"), width: 18, height: 18, viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M6 9l6 6 6-6" }) }) : /* @__PURE__ */ e("span", { "aria-hidden": "true", children: se ? " ▴" : " ▾" })
                  ] }),
                  O ? /* @__PURE__ */ e("span", { className: "sd-sparktable__moved", children: O > 0 ? `Moved up ${O}` : `Moved down ${-O}` }) : (!D || !Object.keys(re).length) && o.sub ? /* @__PURE__ */ e("span", { className: "sd-sparktable__sub", children: o.sub }) : null
                ] }),
                /* @__PURE__ */ e("td", { "data-label": "Shape", children: o.values ? /* @__PURE__ */ a(Me, { children: [
                  /* @__PURE__ */ e(Rs, { values: o.values, max: g, example: U(o) && !I, ...I ? { width: 150, height: 32 } : {}, label: ae ? ae(o) : `${o.label}: ${o.values.map((E, f) => `${h[f]} ${E === null ? Ze.notRecorded : x.num(E)}`).join(", ")}${$(o) ? ", example split" : ""}` }),
                  M.length > 0 && /* @__PURE__ */ a("span", { className: "sd-sparktable__beyond", children: [
                    "Beyond scale: ",
                    M.map((E) => x.num(E)).join(", ")
                  ] })
                ] }) : /* @__PURE__ */ e("span", { className: "sd-sparktable__empty", children: ja.empty(x.unit) }) }),
                /* @__PURE__ */ e("td", { "data-label": (m == null ? void 0 : m[h.length - 1]) ?? h[h.length - 1], children: I && X !== null ? /* @__PURE__ */ a("span", { className: "sd-sparktable__last", children: [
                  /* @__PURE__ */ a("svg", { width: 70, height: 14, "aria-hidden": "true", focusable: "false", children: [
                    /* @__PURE__ */ e("rect", { className: "sd-sparktable__track", x: 0.75, y: 0.75, width: 68.5, height: 12.5 }),
                    /* @__PURE__ */ e("rect", { className: "sd-sparktable__fill", x: 0.75, y: 0.75, width: Math.max(2, Math.min(X, g) / g * 68.5), height: 12.5 })
                  ] }),
                  /* @__PURE__ */ e("b", { children: x.num(X) })
                ] }) : X === null ? "–" : x.num(X) }),
                /* @__PURE__ */ e("td", { "data-label": "Total", children: ee === null ? "–" : x.num(ee) }),
                /* @__PURE__ */ e("td", { "data-label": "Change", children: ge === null ? "–" : `${ge > 0 ? "+" : ge < 0 ? "−" : ""}${x.num(Math.abs(ge))}` }),
                /* @__PURE__ */ e("td", { "data-label": "Status", children: $(o) ? /* @__PURE__ */ e(Fe, { kind: "illustrative" }) : o.status ? /* @__PURE__ */ e(Fe, { kind: o.status }) : null })
              ] }, o.key),
              se ? /* @__PURE__ */ e("tr", { className: "sd-sparktable__detail", id: `${B}-${o.key}`, children: /* @__PURE__ */ e("td", { colSpan: 6, children: I ? /* @__PURE__ */ a("div", { className: "sd-sparktable__dgrid", children: [
                /* @__PURE__ */ e("div", { className: "sd-sparktable__dchart", children: /* @__PURE__ */ e(at, { drawn: !0, label: `${o.label}, ${h[0]} to ${h[h.length - 1]}`, x: h, values: o.values, max: g, example: U(o), num: x.num }) }),
                /* @__PURE__ */ a("div", { className: "sd-sparktable__dtext", children: [
                  le && /* @__PURE__ */ e("p", { className: "sd-sparktable__openh", children: le(o) }),
                  o.note && /* @__PURE__ */ e("p", { className: "sd-chart__note", children: o.note }),
                  /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
                    "Same 0 to ",
                    x.num(g),
                    " scale as the sparkline.",
                    U(o) ? " Outlined bars mean the split is an example." : ""
                  ] })
                ] })
              ] }) : /* @__PURE__ */ a(Me, { children: [
                le && /* @__PURE__ */ e("p", { className: "sd-sparktable__openh", children: le(o) }),
                /* @__PURE__ */ e(at, { label: `${o.label}, ${h[0]} to ${h[h.length - 1]}`, x: h, values: o.values, max: g, example: U(o), num: x.num }),
                o.note && /* @__PURE__ */ e("p", { className: "sd-chart__note", children: o.note }),
                /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
                  "Same 0 to ",
                  x.num(g),
                  " scale as the sparkline.",
                  U(o) ? " Outlined bars mean the split is an example." : ""
                ] })
              ] }) }) }, `${o.key}-open`) : null
            ];
          }) })
        ] }) })
      ]
    }
  );
}
function at({ label: s, x: t, values: l, max: i, example: d, num: y, drawn: N }) {
  const [C, h] = ma(560), m = N ? Math.min(h, 465) : Math.min(h, 640), r = N ? 164 : 120, g = (m - 34) / t.length, _ = Ie([0, i], [r - 22, 8]);
  return /* @__PURE__ */ e("div", { ref: C, className: "sd-monthbars", children: /* @__PURE__ */ a("svg", { width: m, height: r, role: "img", "aria-label": `${s}: ${l ? l.map((Q, Z) => `${t[Z]} ${Q === null ? Ze.notRecorded : y(Q)}`).join(", ") : "nothing counted yet"}.`, children: [
    /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 30, x2: m, y1: r - 22, y2: r - 22 }),
    /* @__PURE__ */ e("text", { className: "sd-axis__label", x: 24, y: _(i) + 4.5, textAnchor: "end", children: y(i) }),
    /* @__PURE__ */ e("text", { className: "sd-axis__label", x: 24, y: r - 18, textAnchor: "end", children: "0" }),
    N && /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ e("line", { className: "sd-axis__grid", x1: 30, x2: m, y1: _(i), y2: _(i) }),
      /* @__PURE__ */ e("line", { className: "sd-axis__grid", x1: 30, x2: m, y1: _(i / 2), y2: _(i / 2) }),
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: 24, y: _(i / 2) + 4.5, textAnchor: "end", children: y(i / 2) })
    ] }),
    t.map((Q, Z) => {
      const ve = (l == null ? void 0 : l[Z]) ?? null, ae = 34 + Z * g + g * 0.2;
      return /* @__PURE__ */ a("g", { children: [
        ve === null ? /* @__PURE__ */ e("rect", { className: "sd-bar--none", x: ae, y: r - 34, width: g * 0.6, height: 12 }) : /* @__PURE__ */ e("rect", { className: F("sd-bar", d && "sd-bar--example", N && "sd-bar--drawn"), x: ae, y: _(Math.min(ve, i)), width: g * 0.6, height: Math.max(1, r - 22 - _(Math.min(ve, i))) }),
        N && ve !== null && /* @__PURE__ */ e("text", { className: "sd-axis__label sd-bar__val", x: ae + g * 0.3, y: _(Math.min(ve, i)) - 5, textAnchor: "middle", children: y(ve) }),
        /* @__PURE__ */ e("text", { className: "sd-axis__label", x: ae + g * 0.3, y: r - 4, textAnchor: "middle", children: Q })
      ] }, Q);
    })
  ] }) });
}
function kl({ row: s = "Row", sorted: t = "Total", unit: l = "signals", className: i }) {
  return /* @__PURE__ */ a("div", { className: F("sd-sparkstates", i), children: [
    /* @__PURE__ */ a("div", { className: "sd-sparkstates__grid", children: [
      /* @__PURE__ */ a("span", { className: "sd-sparkstates__cell", children: [
        ja.states.hover,
        /* @__PURE__ */ e("span", { className: "sd-sparkstates__mini is-hover", children: s })
      ] }),
      /* @__PURE__ */ a("span", { className: "sd-sparkstates__cell", children: [
        ja.states.focus,
        /* @__PURE__ */ e("span", { className: "sd-sparkstates__mini is-focus", children: s })
      ] }),
      /* @__PURE__ */ a("span", { className: "sd-sparkstates__cell", children: [
        ja.states.opened,
        /* @__PURE__ */ a("span", { className: "sd-sparkstates__mini is-open", children: [
          s,
          " ▴"
        ] })
      ] }),
      /* @__PURE__ */ a("span", { className: "sd-sparkstates__cell", children: [
        ja.states.sortedBy,
        /* @__PURE__ */ a("span", { className: "sd-sparkstates__mini is-sorted", children: [
          t,
          " ↓"
        ] })
      ] })
    ] }),
    /* @__PURE__ */ a("span", { className: "sd-sparkstates__cell", children: [
      ja.states.empty,
      /* @__PURE__ */ e("span", { className: "sd-sparkstates__mini is-empty", children: ja.empty(l) })
    ] })
  ] });
}
function st(s, t) {
  if (s <= 0) return "The bottom of the range is zero, so it says little about the size.";
  const l = t / s;
  return l < 1.25 ? `Narrow: the two ends differ by about ${Math.round((l - 1) * 100)}%. The source is fairly sure.` : l >= 2 ? `Wide: the top is ${l >= 4 ? "more than four times" : l >= 3 ? "about three times" : "about twice"} the bottom. Treat any single figure inside it with care.` : `The top is about ${Math.round((l - 1) * 100)}% above the bottom.`;
}
const Ss = (s, t) => `${s.words(t.low)} to ${s.words(t.high)}${t.mid !== void 0 ? `, middle ${s.words(t.mid)}` : ""}`;
function Ml(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, className: h, ranges: m, max: r, ticks: g, scaleNote: _ = !0, rowLabels: Q = !0, drawn: Z, card: ve } = s, ae = Fa(s), Ne = ia(void 0, "range"), [Y, le] = ma(640), ce = Z ? 500 : le;
  Ya("RangeChart", ae.unit, m);
  for (const x of m)
    Xe("RangeChart", x.low, `${x.label}, low end`), Xe("RangeChart", x.high, `${x.label}, high end`), x.low < 0 && Ae("RangeChart", `the axis starts at zero; "${x.label}" starts at ${x.low}.`), x.low > x.high && Ae("RangeChart", `"${x.label}" has its low end (${x.low}) above its high end (${x.high}).`), x.mid !== void 0 && (x.mid < x.low || x.mid > x.high) && Ae("RangeChart", `the middle of "${x.label}" lies outside its range.`);
  const W = g ?? Ua(0, r, Math.max(1, ...m.map((x) => x.high)), ce < 440 ? 3 : 5), z = r ?? W[W.length - 1];
  m.forEach((x) => Ra("RangeChart", x.high, 0, z, `The high end of "${x.label}"`));
  const I = Z ? Ie([0, z], [20, 460]) : Ie([0, z], [2, ce - 24]), oe = 44;
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: Ne,
      title: t,
      subtitle: l,
      status: i,
      example: d,
      source: y,
      showText: C,
      className: F("sd-rangechart", Z && "sd-rangechart--drawn", h),
      card: ve,
      text: N ?? /* @__PURE__ */ e("ul", { children: m.map((x, B) => /* @__PURE__ */ a("li", { children: [
        x.label,
        ": ",
        Ss(ae, x),
        ". ",
        x.note ?? st(x.low, x.high)
      ] }, B)) }),
      children: /* @__PURE__ */ e(sa, { plotRef: Y, label: t, children: /* @__PURE__ */ a("div", { className: "sd-ranges", children: [
        m.map((x, B) => /* @__PURE__ */ a("div", { className: "sd-ranges__row", children: [
          (Q || x.status) && /* @__PURE__ */ a("p", { className: "sd-ranges__label", children: [
            Q && /* @__PURE__ */ e("span", { children: x.label }),
            x.status && /* @__PURE__ */ e(Fe, { kind: x.status })
          ] }),
          Z ? /* @__PURE__ */ a("svg", { className: "sd-fluid", width: 500, height: 104, viewBox: "0 0 500 104", role: "img", "aria-label": `${x.label}: ${Ss(ae, x)}, on a scale from 0 to ${ae.words(z)}.`, children: [
            /* @__PURE__ */ e("g", { className: "sd-range__grid", children: W.filter((D) => D > 0).map((D) => /* @__PURE__ */ e("line", { x1: I(D), x2: I(D), y1: 26, y2: 70 }, D)) }),
            /* @__PURE__ */ e("rect", { className: F("sd-range__solid", Z.tone === "rust" && "is-rust"), x: I(x.low), y: 34, width: Math.max(2, I(x.high) - I(x.low)), height: 26, rx: 4, "data-low": x.low, "data-high": x.high }),
            /* @__PURE__ */ e("text", { className: "sd-strong", x: (I(x.low) + I(x.high)) / 2, y: 22, textAnchor: "middle", children: Z.rangeLabel ?? `${ae.num(x.low)}–${ae.num(x.high)}` }),
            /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 20, x2: 460, y1: 72, y2: 72 }),
            /* @__PURE__ */ e("g", { textAnchor: "middle", children: W.map((D, j) => {
              var re;
              return /* @__PURE__ */ e("text", { className: "sd-axis__label", x: I(D), y: 92, children: ((re = Z.tickLabels) == null ? void 0 : re[j]) ?? ae.num(D) }, D);
            }) })
          ] }) : /* @__PURE__ */ a("svg", { width: ce, height: oe, role: "img", "aria-label": `${x.label}: ${Ss(ae, x)}, on a scale from 0 to ${ae.words(z)}.`, children: [
            /* @__PURE__ */ e("rect", { className: "sd-track", x: I(0), y: 22, width: I(z) - I(0), height: 14, rx: "3" }),
            /* @__PURE__ */ e("rect", { className: "sd-range sd-anim", x: I(x.low), y: 20, width: Math.max(2, I(x.high) - I(x.low)), height: 18, rx: "3", "data-low": x.low, "data-high": x.high }),
            /* @__PURE__ */ e("line", { className: "sd-range__end", x1: I(x.low), x2: I(x.low), y1: 16, y2: 42 }),
            /* @__PURE__ */ e("line", { className: "sd-range__end", x1: I(x.high), x2: I(x.high), y1: 16, y2: 42 }),
            x.mid !== void 0 && /* @__PURE__ */ e("line", { className: "sd-range__mid", x1: I(x.mid), x2: I(x.mid), y1: 18, y2: 40 }),
            /* @__PURE__ */ e("text", { className: "sd-strong", x: I(x.low), y: 12, textAnchor: I(x.high) - I(x.low) < 90 ? "end" : "start", children: ae.num(x.low) }),
            /* @__PURE__ */ e("text", { className: "sd-strong", x: I(x.high), y: 12, textAnchor: I(x.high) - I(x.low) < 90 ? "start" : "end", children: ae.num(x.high) })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-chart__note", children: x.note ?? st(x.low, x.high) })
        ] }, B)),
        !Z && /* @__PURE__ */ e("svg", { width: ce, height: 30, "aria-hidden": "true", children: /* @__PURE__ */ e(ka, { chart: "RangeChart", orient: "bottom", kind: "bar", scale: I, ticks: W, format: ae.num, at: 2 }) }),
        _ && /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "Scale: 0 to ",
          ae.words(z),
          ". Do not convert a range into another unit to share an axis; draw a second chart on its own card."
        ] })
      ] }) })
    }
  );
}
const zs = Ft(null), Pt = { period: null, series: null, from: null, spoken: !1, members: 0 }, qt = () => () => {
}, ws = () => Pt;
function Jt(s, t) {
  let l = { ...Pt, ...s };
  const i = /* @__PURE__ */ new Set();
  return {
    get: () => l,
    subscribe: (d) => (i.add(d), () => {
      i.delete(d);
    }),
    set: (d) => {
      var C;
      const y = { ...l, ...d };
      if (Object.keys(y).every((h) => y[h] === l[h])) return;
      const N = y.period !== l.period || y.series !== l.series;
      l = y, i.forEach((h) => h()), N && ((C = t.current) == null || C.call(t, { period: l.period, series: l.series }));
    },
    members: /* @__PURE__ */ new Map()
  };
}
function Cl({ children: s, initialPeriod: t, initialSeries: l, onChange: i }) {
  const d = ys(i);
  d.current = i;
  const [y] = Pe(() => Jt({ period: t ?? null, series: l ?? null }, d));
  return /* @__PURE__ */ e(zs.Provider, { value: y, children: s });
}
const en = { linked: !1, period: null, series: null, leads: !1, spoken: !1, setPeriod: () => {
}, setSeries: () => {
} };
function js({ id: s = "", title: t = "", periods: l, periodsLong: i, words: d } = {}) {
  const y = vt(zs), N = $t(y ? y.subscribe : qt, y ? y.get : ws, y ? y.get : ws), C = (r) => {
    const g = i ? i.indexOf(r) : -1;
    return g >= 0 ? g : l ? l.indexOf(r) : -1;
  }, h = ys({ title: t, find: C, words: () => null });
  if (h.current = { title: t, find: C, words: d ?? (() => null) }, es(() => {
    if (!(!y || !s))
      return y.members.set(s, () => h.current), y.set({ members: y.members.size }), () => {
        y.members.delete(s), y.set({ members: y.members.size });
      };
  }, [y, s]), !y) return en;
  const m = N.period === null ? -1 : C(N.period);
  return {
    linked: !0,
    period: m >= 0 ? m : null,
    series: N.series,
    leads: N.from === s,
    spoken: N.spoken,
    setPeriod: (r) => {
      if (r === null) {
        y.get().from === s && y.set({ period: null, from: null });
        return;
      }
      const g = (i == null ? void 0 : i[r]) ?? (l == null ? void 0 : l[r]);
      g !== void 0 && y.set({ period: g, from: s });
    },
    setSeries: (r) => y.set({ series: r })
  };
}
function an() {
  const s = vt(zs), t = $t(s ? s.subscribe : qt, s ? s.get : ws, s ? s.get : ws);
  es(() => {
    if (s)
      return s.set({ spoken: !0 }), () => s.set({ spoken: !1 });
  }, [s]);
  const l = [];
  return s && t.period !== null && s.members.forEach((i, d) => {
    const y = i(), N = y.find(t.period), C = N >= 0 ? y.words(N) : null;
    C && l.push({ id: d, title: y.title, words: C });
  }), { linked: !!s, period: t.period, series: t.series, rows: l };
}
function Ks(s, t, l) {
  const i = t.active, { linked: d, leads: y, period: N } = s;
  es(() => {
    d && s.setPeriod(i);
  }, [d, i]), es(() => {
    d && N === null && i !== null && s.setPeriod(i);
  }, [d, N]);
  const C = d && !y && N !== null;
  return { active: C ? N : i, following: C, onKeyDown: (m) => {
    if (C && i === null && /^Arrow/.test(m.key)) {
      t.go(Math.max(0, Math.min(l - 1, N + (m.key === "ArrowRight" || m.key === "ArrowDown" ? 1 : -1)))), m.preventDefault(), m.stopPropagation();
      return;
    }
    t.onKeyDown(m);
  } };
}
function Sl({ hint: s = "Point at a chart, or use the arrow keys. Every chart in the group follows.", status: t, example: l, className: i }) {
  const { period: d, rows: y } = an(), N = l ? "illustrative" : t;
  return /* @__PURE__ */ e("div", { className: F("sd-csync", i), role: "status", "aria-live": "polite", children: d !== null && y.length > 0 ? /* @__PURE__ */ a(Me, { children: [
    /* @__PURE__ */ a("div", { className: "sd-csync__head", children: [
      /* @__PURE__ */ e("p", { className: "sd-csync__period", children: d }),
      N && /* @__PURE__ */ e(Fe, { kind: N })
    ] }),
    /* @__PURE__ */ e("dl", { className: "sd-csync__rows", children: y.map((C) => [/* @__PURE__ */ e("dt", { children: C.title }, `t${C.id}`), /* @__PURE__ */ e("dd", { children: C.words }, `w${C.id}`)]) })
  ] }) : /* @__PURE__ */ e("p", { className: "sd-csync__hint", children: s }) });
}
const sn = 6;
function tn(s, t) {
  let l = 0, i = 1 / 0;
  return s.forEach((d, y) => {
    const N = Math.abs(d - t);
    N < i && (i = N, l = y);
  }), l;
}
function ks({ pick: s, xs: t, left: l, ys: i, top: d = 0 }) {
  const [y, N] = Pe(!1), C = ys(null), h = (g) => tn(t, g), m = (g) => {
    const _ = g.currentTarget.getBoundingClientRect(), Q = g.clientX - _.left + l;
    if (!i) return h(Q);
    const Z = g.clientY - _.top + d;
    let ve = 0, ae = 1 / 0;
    return t.forEach((Ne, Y) => {
      const le = (Ne - Q) ** 2 + (i[Y] - Z) ** 2;
      le < ae && (ae = le, ve = Y);
    }), ve;
  };
  return { zone: {
    onPointerDown: (g) => {
      var _, Q;
      g.pointerType !== "mouse" && (N(!0), C.current = { id: g.pointerId, startX: g.clientX, moved: !1 }, (Q = (_ = g.currentTarget).setPointerCapture) == null || Q.call(_, g.pointerId));
    },
    onPointerMove: (g) => {
      if (g.pointerType === "mouse") {
        y && N(!1), s.point(m(g));
        return;
      }
      const _ = C.current;
      !_ || _.id !== g.pointerId || !_.moved && Math.abs(g.clientX - _.startX) < sn || (_.moved = !0, s.go(m(g)));
    },
    onPointerUp: (g) => {
      const _ = C.current;
      C.current = null;
      const Q = m(g);
      if (_ != null && _.moved) {
        s.pinned ? s.go(Q) : s.pin(Q);
        return;
      }
      s.pin(Q);
    },
    onPointerLeave: (g) => {
      g.pointerType === "mouse" && s.point(null);
    },
    onPointerCancel: () => {
      C.current = null;
    }
  }, touch: y, nearest: h };
}
function Ms({ x: s, top: t, bottom: l }) {
  return /* @__PURE__ */ e("line", { className: "sd-cscrub sd-cscrub__guide", x1: s, x2: s, y1: t, y2: l, "aria-hidden": "true" });
}
function nn({ y: s, left: t, right: l }) {
  return /* @__PURE__ */ e("line", { className: "sd-cscrub sd-cscrub__guide", x1: t, x2: l, y1: s, y2: s, "aria-hidden": "true" });
}
function Cs({ points: s, flags: t, bounds: l }) {
  if (!s.length) return null;
  const i = t ? s.filter((m) => m.flag) : [], d = Math.max(0, ...i.map((m) => De(m.flag, 15))), y = !!l && i.some((m) => m.x + 15 + d > l[1]), N = [...i].sort((m, r) => m.y - r.y), C = N.map((m, r) => m.y + (r === 0 ? -7 : r === N.length - 1 ? 19 : 5)), h = as(C, 16);
  return /* @__PURE__ */ a("g", { className: "sd-cscrub sd-cscrub__halo", "aria-hidden": "true", children: [
    s.map((m, r) => /* @__PURE__ */ e("circle", { className: "sd-cscrub__ring", cx: m.x, cy: m.y, r: "9" }, `r${r}`)),
    s.map((m, r) => /* @__PURE__ */ e("circle", { className: "sd-cscrub__lift", cx: m.x, cy: m.y, r: "8.5" }, `l${r}`)),
    s.map((m, r) => /* @__PURE__ */ e("circle", { className: F("sd-cscrub__dot", m.slot !== void 0 && (m.slot === "other" ? "sd-cother" : `sd-c${m.slot}`)), cx: m.x, cy: m.y, r: "4.5" }, `d${r}`)),
    N.map((m, r) => /* @__PURE__ */ e("text", { className: "sd-cscrub__flag", x: m.x + (y ? -15 : 15), y: h[r], textAnchor: y ? "end" : "start", children: m.flag }, `f${r}`))
  ] });
}
function Vs(s) {
  return Math.ceil(De(s, 13)) + 10;
}
function us({ x: s, y: t, text: l, anchor: i = "middle" }) {
  const d = Vs(l);
  return /* @__PURE__ */ a("g", { className: "sd-cscrub sd-cscrub__chip", "aria-hidden": "true", children: [
    /* @__PURE__ */ e("rect", { x: i === "end" ? s - d + 5 : s - d / 2, y: t - 14, width: d, height: 20, rx: "3" }),
    /* @__PURE__ */ e("text", { x: s, y: t, textAnchor: i, children: l })
  ] });
}
function Us(s, t, l) {
  return De(s, 15) * 0.9 + De(t, 13) * 0.9 + (l ? 124 : 0) + 24;
}
function Et({ x: s, width: t, room: l, from: i = 0, value: d, label: y, status: N, statusText: C }) {
  const h = Math.min(t - i, Us(d, y, N));
  return /* @__PURE__ */ e("foreignObject", { className: "sd-cscrub sd-cscrub__read", x: Math.max(i, Math.min(t - h, s - h / 2)), y: l - 28, width: h, height: 22, "aria-hidden": "true", children: /* @__PURE__ */ a("div", { className: "sd-cscrub__line", children: [
    /* @__PURE__ */ e("b", { children: d }),
    /* @__PURE__ */ e("span", { children: y }),
    N && /* @__PURE__ */ e(Fe, { kind: N, children: C })
  ] }) });
}
function fs(s) {
  let t = "", l = !1;
  for (const i of s) {
    if (!i) {
      l = !1;
      continue;
    }
    t += `${l ? "L" : "M"}${i[0].toFixed(1)} ${i[1].toFixed(1)}`, l = !0;
  }
  return t;
}
function Al(s) {
  var je;
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, x: r, xLong: g, series: _, area: Q, min: Z = 0, max: ve, ticks: ae, skipZero: Ne, notes: Y = [], xLabelEvery: le, highlight: ce, dots: W, todayLabel: z, measuredLabel: I, bandNumbersOnly: oe, bare: x, exportable: B, doesNotShow: D, xTitle: j = Ut.pointColumn, initialPoint: re, drawn: J, card: u } = s, G = Fa(s), fe = r.length, { tid: de, rid: K, plotRef: b, width: v, mode: P, pick: A } = ua(fe, h, 640, "chart", re ?? null), c = J ? 560 : v;
  Is("LineChart", _), Ya("LineChart", G.unit, _), Y.length > 2 && Ae("LineChart", `two notes per chart at most (got ${Y.length}). Move the rest into the text.`), Q && _.length !== 1 && Ae("LineChart", "shade the area under one series only; a stack of areas is a StackedArea."), Q && Z !== 0 && Ae("LineChart", "an area is an amount, so its scale starts at zero.");
  for (const ie of _)
    ie.values.length !== fe && Ae("LineChart", `"${ie.label}" has ${ie.values.length} values for ${fe} x positions.`), ie.values.forEach((T, pe) => {
      T !== null && Xe("LineChart", T, `${ie.label} at ${r[pe]}`);
    });
  const R = _.flatMap((ie) => [...ie.values, ...(ie.band ?? []).flatMap((T) => T || [])]).filter((ie) => ie !== null), $ = Math.max(Z + 1, ...R), U = ae ?? Ua(Z, ve, $, c < 440 ? 3 : 5), o = ve ?? U[U.length - 1];
  R.forEach((ie) => Ra("LineChart", ie, Z, o, "A value"));
  const se = !J && c < 440, O = _.map((ie, T) => Za(T)), M = _.map((ie) => {
    for (let T = fe - 1; T >= 0; T--) if (ie.values[T] !== null) return T;
    return -1;
  }), ee = _.map((ie, T) => M[T] >= 0 ? G.num(ie.values[M[T]]) : Ze.notRecorded), ge = se ? 12 : Math.min(190, Math.max(..._.map((ie, T) => De(ie.label, 15) + De(ee[T], 15) + 18))), X = Math.max(36, De(G.num(o), 13) + 14), _e = J ? 50 : X, E = J ? 480 : c - ge, f = J ? 30 : 26, ne = J ? 190 : se ? 200 : 240, w = f + ne, be = J ? 250 : w + (Ne ? 48 : 30), he = Ie([0, Math.max(1, fe - 1)], [J ? _e : _e + 8, E]), k = Ie([Z, o], [w, f]), H = le ?? Math.max(1, Math.ceil(fe * 40 / Math.max(1, E - _e))), ue = (ie) => ({
    value: _.map((T) => `${T.label} ${T.values[ie] === null ? Ze.notRecorded : G.words(T.values[ie])}`).join(" · "),
    label: (g == null ? void 0 : g[ie]) ?? r[ie],
    status: d ? "illustrative" : i,
    extra: Y.filter((T) => T.at === ie).map((T) => T.text).join(" ") || void 0
  }), S = ks({ pick: A, xs: r.map((ie, T) => he(T)), left: _e }), q = js({ id: de, title: t, periods: r, periodsLong: g, words: (ie) => ue(ie).value }), { active: ye, following: n, onKeyDown: V } = Ks(q, A, fe), we = q.spoken || n, ke = ye === null ? null : ue(ye), Te = ke !== null && Us(ke.value, ke.label, ke.status) <= c, p = P === "panel" || S.touch || ke !== null && !Te, me = ye === null ? 0 : Vs(r[ye]), te = _.map((ie, T) => M[T] >= 0 ? k(ie.values[M[T]]) : w), Se = as(te.map((ie) => ie + 5), 16, f, w), qe = `${t}. ${_.map((ie, T) => `${ie.label}: from ${ie.values[0] === null ? Ze.notRecorded : G.words(ie.values[0])} at ${(g == null ? void 0 : g[0]) ?? r[0]} to ${ee[T]} at ${(g == null ? void 0 : g[M[T]]) ?? r[M[T]] ?? ""}`).join("; ")}.${Ne ? ` ${Ne}.` : ""}`, L = _.map((ie) => {
    var T;
    return !!((T = ie.band) != null && T.some((pe) => pe !== null));
  }), Oe = [""], Re = [j];
  _.forEach((ie, T) => {
    Oe.push(ie.label), Re.push(ie.label), L[T] && (Oe.push(`${ie.label} (${ie.bandLabel ?? "range"})`), Re.push(`${ie.label} low`, `${ie.label} high`));
  });
  const Ee = N ?? /* @__PURE__ */ e(
    aa,
    {
      columns: Oe,
      rows: r.map((ie, T) => {
        const pe = [(g == null ? void 0 : g[T]) ?? ie];
        return _.forEach((Be, Le) => {
          var xe;
          if (pe.push(Be.values[T] === null ? Ze.notRecorded : G.num(Be.values[T])), L[Le]) {
            const Ce = ((xe = Be.band) == null ? void 0 : xe[T]) ?? null;
            pe.push(Ce ? `${G.num(Ce[0])} to ${G.num(Ce[1])}` : Ze.notRecorded);
          }
        }), pe;
      }),
      caption: `${G.unit === "%" ? "Values in %" : `Values in ${G.unit}`}${d ? ", example data" : ""}`
    }
  );
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: de,
      title: t,
      subtitle: l,
      status: i,
      example: d,
      source: y,
      showText: C,
      temporal: !0,
      text: Ee,
      className: F("sd-linechart", J && "sd-linechart--drawn", m),
      card: u,
      exportable: B,
      csv: B ? {
        columns: Re,
        rows: r.map((ie, T) => {
          const pe = [(g == null ? void 0 : g[T]) ?? ie];
          return _.forEach((Be, Le) => {
            var xe;
            if (pe.push(Be.values[T] ?? null), L[Le]) {
              const Ce = ((xe = Be.band) == null ? void 0 : xe[T]) ?? null;
              pe.push(Ce ? Ce[0] : null, Ce ? Ce[1] : null);
            }
          }), pe;
        }),
        status: d ? "illustrative" : i,
        doesNotShow: D
      } : void 0,
      after: /* @__PURE__ */ a(Me, { children: [
        se && /* @__PURE__ */ e("ul", { className: "sd-chart__list", "aria-label": "Series, in the order of their line ends", children: _.map((ie, T) => ({ s: ie, i: T })).sort((ie, T) => te[ie.i] - te[T.i]).map(({ s: ie, i: T }) => /* @__PURE__ */ a("li", { children: [
          /* @__PURE__ */ a("svg", { width: "28", height: "14", "aria-hidden": "true", focusable: "false", className: Ea(O[T]), children: [
            /* @__PURE__ */ e("line", { className: F("sd-sline", ie.status ? `sd-ln-${ie.status}` : `sd-d-${Os(O[T])}`), x1: "1", x2: "27", y1: "7", y2: "7" }),
            /* @__PURE__ */ e(cs, { shape: Ns(O[T]), x: 14, y: 7, r: 4 })
          ] }),
          /* @__PURE__ */ a("span", { children: [
            /* @__PURE__ */ e("b", { children: ie.label }),
            " ends at ",
            ee[T]
          ] })
        ] }, ie.key)) }),
        Y.length > 0 && /* @__PURE__ */ e("ol", { className: "sd-chart__list sd-notes", children: Y.map((ie, T) => /* @__PURE__ */ a("li", { children: [
          /* @__PURE__ */ e("span", { className: "sd-notes__num", "aria-hidden": "true", children: T + 1 }),
          /* @__PURE__ */ e("span", { children: ie.text })
        ] }, T)) }),
        /* @__PURE__ */ e(la, { mode: "panel", id: K, hidden: !p || x || q.spoken, live: !q.spoken, data: n ? null : ke, pinned: A.pinned, onClose: A.clear, hint: "Point at the chart, or use the arrow keys, to read each point." })
      ] }),
      children: /* @__PURE__ */ e(sa, { plotRef: b, label: t, onKeyDown: V, describedBy: K, children: /* @__PURE__ */ a("svg", { className: J ? "sd-fluid" : void 0, width: c, height: be, viewBox: J ? `0 0 ${c} ${be}` : void 0, role: "img", "aria-label": qe, children: [
        /* @__PURE__ */ e(ka, { chart: "LineChart", orient: "left", kind: "line", scale: k, ticks: U, format: G.num, short: G.unit !== "%" && !s.format ? s.numberFormat ?? "international" : void 0, at: _e, grid: E - _e, skipZero: Ne }),
        /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: _e, x2: E, y1: w, y2: w, "aria-hidden": "true" }),
        r.map((ie, T) => (J != null && J.xLabelAt ? J.xLabelAt.includes(T) : (T === fe - 1 || T % H === 0 && he(fe - 1) - he(T) >= (De(ie, 13) + De(r[fe - 1], 13)) / 2 + 4) && !(ye !== null && Math.abs(he(T) - he(ye)) < (me + De(ie, 13)) / 2 + 2)) ? /* @__PURE__ */ e("text", { className: "sd-axis__label", x: he(T), y: w + 20, textAnchor: "middle", children: ie }, T) : null),
        _.map((ie, T) => ie.band && /* @__PURE__ */ e(
          "path",
          {
            className: "sd-lband",
            d: ln(ie.band, he, k),
            "data-series": T
          },
          `b${ie.key}`
        )),
        z && _[0].projectedFrom !== void 0 && /* @__PURE__ */ a("g", { className: "sd-today", "aria-hidden": "true", children: [
          /* @__PURE__ */ e("line", { x1: he(_[0].projectedFrom), x2: he(_[0].projectedFrom), y1: J ? f - 6 : f, y2: w }),
          /* @__PURE__ */ e("text", { className: "sd-axis__label", x: he(_[0].projectedFrom) + 6, y: f + (J ? 10 : 14), children: z })
        ] }),
        I && _[0].values[0] !== null && _[0].values[0] !== void 0 && /* @__PURE__ */ e("text", { className: J ? "sd-strong" : "sd-ink", x: he(0) + 6, y: Math.min(w - 6, k(_[0].values[0]) + (J ? 21 : 22)), "aria-hidden": "true", children: I }),
        Q && /* @__PURE__ */ e("path", { className: "sd-area", d: `${fs(_[0].values.map((ie, T) => ie === null ? null : [he(T), k(ie)]))}L${he(M[0])} ${w}L${he(0)} ${w}Z` }),
        _.map((ie, T) => {
          const pe = ie.values.map(($e, He) => $e === null ? null : [he(He), k($e)]), Be = ie.projectedFrom, Le = Be === void 0 ? pe : pe.map(($e, He) => He <= Be ? $e : null), xe = Be === void 0 ? [] : pe.map(($e, He) => He >= Be ? $e : null), Ce = ce !== void 0 && ce !== ie.key || q.series !== null && q.series !== ie.label, Ve = F("sd-line", "sd-linkable", Ea(O[T]), ie.status ? `sd-ln-${ie.status}` : `sd-d-${Os(O[T])}`, ce === ie.key && "sd-line--picked", Ce && "sd-line--dim");
          return /* @__PURE__ */ a("g", { className: F("sd-series", Ea(O[T])), "data-series": ie.key, children: [
            O[T] === 4 && /* @__PURE__ */ e("path", { className: F("sd-casing", Ce && "sd-line--dim"), d: fs(Le) }),
            /* @__PURE__ */ e("path", { className: Ve, d: fs(Le) }),
            xe.length > 0 && /* @__PURE__ */ e("path", { className: F("sd-line", "sd-linkable", Ea(O[T]), "sd-d-dashed", Ce && "sd-line--dim"), d: fs(xe) }),
            (W ? pe : pe.map(($e, He) => He === (J && Be !== void 0 ? Be : M[T]) ? $e : null)).map(($e, He) => $e ? /* @__PURE__ */ e(cs, { shape: Ns(O[T]), x: $e[0], y: $e[1], r: 4.5, className: F("sd-linkable", Ce && "sd-line--dim") }, He) : null),
            J && M[T] >= 0 && !ie.band && /* @__PURE__ */ e("text", { className: "sd-ink sd-dlabel__num", x: he(M[T]) + 8, y: te[T] + 4, children: ee[T] }),
            !se && !J && M[T] >= 0 && /* @__PURE__ */ e("g", { onPointerEnter: q.linked ? ($e) => {
              $e.pointerType === "mouse" && q.setSeries(ie.label);
            } : void 0, onPointerLeave: q.linked ? () => q.setSeries(null) : void 0, children: /* @__PURE__ */ e(Kt, { x: he(M[T]) + 10, y: Se[T], markY: te[T] + 5, text: ie.label, value: ee[T], className: F("sd-linkable", Ce && "sd-line--dim") }) }),
            ie.band && M[T] >= 0 && ie.band[M[T]] && !se && /* @__PURE__ */ a(Me, { children: [
              /* @__PURE__ */ a("text", { className: J ? "sd-strong" : "sd-ink", x: he(M[T]) + (J ? 8 : 10), y: k(ie.band[M[T]][1]) + (J ? 4 : -4), children: [
                oe ? "" : "high ",
                G.num(ie.band[M[T]][1])
              ] }),
              J && /* @__PURE__ */ e("text", { className: "sd-strong", x: he(M[T]) + 8, y: te[T] + 4, children: ee[T] }),
              /* @__PURE__ */ a("text", { className: J ? "sd-strong" : "sd-ink", x: he(M[T]) + (J ? 8 : 10), y: k(ie.band[M[T]][0]) + (J ? 4 : 14), children: [
                oe ? "" : "low ",
                G.num(ie.band[M[T]][0])
              ] })
            ] })
          ] }, ie.key);
        }),
        Y.map((ie, T) => {
          const Be = (_.find((Ve) => Ve.key === ie.series) ?? _[0]).values[ie.at];
          Be == null && Ae("LineChart", `note ${T + 1} points at a value that is not recorded.`);
          const Le = he(ie.at), xe = k(Be), Ce = xe - 22 < f ? xe + 26 : xe - 22;
          return /* @__PURE__ */ a("g", { className: "sd-note", "aria-hidden": "true", children: [
            /* @__PURE__ */ e("path", { className: "sd-note-line", d: `M${Le} ${xe + (Ce > xe ? 6 : -6)}L${Le} ${Ce + (Ce > xe ? -8 : 8)}` }),
            /* @__PURE__ */ e("circle", { className: "sd-notes__disc", cx: Le, cy: Ce, r: "9" }),
            /* @__PURE__ */ e("text", { className: "sd-notes__n", x: Le, y: Ce + 4.5, textAnchor: "middle", children: T + 1 })
          ] }, T);
        }),
        (je = J == null ? void 0 : J.captions) == null ? void 0 : je.map((ie) => /* @__PURE__ */ e("text", { className: "sd-caption", x: ie.x, y: ie.y, "aria-hidden": "true", children: ie.text }, ie.text)),
        ye !== null && /* @__PURE__ */ e(Ms, { x: he(ye), top: f, bottom: w }),
        ye !== null && /* @__PURE__ */ e(us, { x: he(ye), y: w + 20, text: r[ye] }),
        ye !== null && /* @__PURE__ */ e(
          Cs,
          {
            flags: we,
            bounds: [_e, E],
            points: _.flatMap((ie, T) => ie.values[ye] === null ? [] : [{ x: he(ye), y: k(ie.values[ye]), slot: O[T], flag: G.num(ie.values[ye]) }])
          }
        ),
        /* @__PURE__ */ e("rect", { className: "sd-hitzone", x: _e, y: f, width: Math.max(0, E - _e), height: ne, ...S.zone }),
        !p && !we && ke !== null && ye !== null && /* @__PURE__ */ e(Et, { x: he(ye), width: c, room: f, ...ke })
      ] }) })
    }
  );
}
function ln(s, t, l) {
  const i = [];
  let d = [];
  for (let y = 0; y < s.length; y++) {
    const N = s[y];
    N ? d.push({ i: y, b: N }) : d.length && (i.push(d), d = []);
  }
  return d.length && i.push(d), i.map((y) => {
    if (y.length === 1) {
      const N = y[0], C = t(N.i), h = l(N.b[1]), m = l(N.b[0]);
      return `M${C - 3} ${h}L${C + 3} ${h}L${C + 3} ${m}L${C - 3} ${m}Z`;
    }
    return `M${y.map((N) => `${t(N.i)} ${l(N.b[1])}`).join("L")}L${[...y].reverse().map((N) => `${t(N.i)} ${l(N.b[0])}`).join("L")}Z`;
  }).join("");
}
function tt(s) {
  return s.map((t) => 1 + s.filter((l) => l > t).length);
}
function Tl(s) {
  var Te;
  const { drawn: t, card: l, title: i, subtitle: d, status: y, example: N, source: C, textEquivalent: h, showText: m, readout: r, className: g, rows: _, startLabel: Q, endLabel: Z, better: ve = "higher", min: ae = 0, max: Ne, allowRanks: Y, initialPick: le, sayBetter: ce = !0, scaleNote: W, labelJoin: z = "  ", ordinalRanks: I, textToggle: oe, tableHead: x, tableCaption: B, pickedName: D, pickedLine: j, pickList: re, phoneLabels: J, bare: u, phoneCopy: G } = s, fe = Fa(s), [de, K] = Pe(!1), [b, v] = Pe(!1), P = (p) => I ? _a.ordinal(p) : String(p), { tid: A, rid: c, plotRef: R, width: $, mode: U, pick: o } = ua(_.length, r), se = t ? 520 : $;
  Ya("SlopeChart", fe.unit, _), _.forEach((p) => {
    Xe("SlopeChart", p.start, `${p.label} at ${Q}`), Xe("SlopeChart", p.end, `${p.label} at ${Z}`);
  });
  const O = Ne ?? ba(ae, Math.max(ae + 1, ..._.flatMap((p) => [p.start, p.end])), 4).slice(-1)[0];
  _.forEach((p) => {
    Ra("SlopeChart", p.start, ae, O, `"${p.label}" at ${Q}`), Ra("SlopeChart", p.end, ae, O, `"${p.label}" at ${Z}`);
  });
  const M = tt(_.map((p) => ve === "higher" ? p.start : -p.start)), ee = tt(_.map((p) => ve === "higher" ? p.end : -p.end)), ge = o.active ?? le ?? null, X = !t && se < 560, _e = X ? 44 : Math.min(200, Math.max(..._.map((p) => De(p.label, 15) + 44))), E = t ? 200 : _e, f = t ? 360 : se - _e, ne = t ? 34 : 30, w = t ? 200 : G ? 178 : Math.max(X ? 240 : 300, _.length * 40), be = de ? Ie([1, Math.max(2, _.length)], [ne + 8, ne + w]) : Ie([ae, O], [ne + w, ne]), he = _.map((p, me) => be(de ? M[me] : p.start)), k = _.map((p, me) => be(de ? ee[me] : p.end)), H = as(he.map((p) => p + 5), 17, ne, ne + w + 10), ue = as(k.map((p) => p + 5), 17, ne, ne + w + 10), S = t ? 252 : ne + w + (W && !G ? 40 : 24), q = (p, me, te) => de ? I ? P(te ? ee[me] : M[me]) : `#${te ? ee[me] : M[me]}` : fe.num(te ? p.end : p.start), ye = de && (new Set(M).size < _.length || new Set(ee).size < _.length), n = (p) => {
    const me = _[p], te = me.end - me.start, Se = (L, Oe) => ve === "higher" ? L > Oe : L < Oe, qe = _.filter((L, Oe) => Oe !== p && Se(L.start, me.start) && Se(me.end, L.end)).map((L) => L.label);
    return {
      value: `${fe.words(me.start)} → ${fe.words(me.end)}`,
      label: `${me.label}: ${te === 0 ? "no change" : `${te > 0 ? "up" : "down"} ${fe.unit === "%" ? `${Math.abs(te)} points` : fe.words(Math.abs(te))}`}, rank ${M[p]} → ${ee[p]}`,
      status: N ? "illustrative" : y,
      extra: qe.length ? `Overtook ${qe.join(", ")}.` : void 0
    };
  }, V = (p) => {
    const me = _.length;
    o.pin((((ge ?? 0) + p) % me + me) % me);
  }, we = (p) => {
    const me = _[p], te = (qe, L) => ve === "higher" ? qe > L : qe < L, Se = me.end - me.start;
    return Ga.pickedSay(
      me.label,
      !!N,
      fe.num(me.start),
      fe.num(me.end),
      Se >= 0 ? `up ${fe.num(Se)}` : `down ${fe.num(-Se)}`,
      P(M[p]),
      P(ee[p]),
      _.filter((qe, L) => L !== p && te(qe.start, me.start) && te(me.end, qe.end)).map((qe) => qe.label),
      _.filter((qe, L) => L !== p && te(me.start, qe.start) && te(qe.end, me.end)).map((qe) => qe.label)
    );
  }, ke = h ?? /* @__PURE__ */ e(
    aa,
    {
      caption: B ?? `Ordered by the value at ${Z}. Rank 1 is the ${ve === "higher" ? "highest" : "lowest"} at that moment.`,
      columns: [(x == null ? void 0 : x[0]) ?? "Row", (x == null ? void 0 : x[1]) ?? Q, (x == null ? void 0 : x[2]) ?? Z, "Change", "Rank, start → end"],
      rows: _.map((p, me) => ({ r: p, i: me })).sort((p, me) => me.r.end - p.r.end).map(({ r: p, i: me }) => [p.label, fe.num(p.start), fe.num(p.end), `${p.end - p.start >= 0 ? "+" : "−"}${fe.num(Math.abs(p.end - p.start))}`, `${P(M[me])} → ${P(ee[me])}`])
    }
  );
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: A,
      title: i,
      subtitle: ce ? /* @__PURE__ */ a(Me, { children: [
        d,
        " ",
        ve === "higher" ? "Higher is better." : `${$a.lowerIsBetter}.`
      ] }) : d,
      status: y,
      example: N,
      source: C,
      showText: oe || G ? !1 : m,
      hideHead: G,
      className: F("sd-slope", G && "sd-slope--list", t && "sd-slope--drawn", g),
      card: l,
      controls: G ? void 0 : /* @__PURE__ */ a(Me, { children: [
        oe && /* @__PURE__ */ a("div", { className: "sd-slope__views", role: "group", "aria-label": Ga.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !b, onClick: () => v(!1), children: Ga.chart }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": b, onClick: () => v(!0), children: Ga.tableView })
        ] }),
        Y && /* @__PURE__ */ e(ze, { label: "Plot", value: de ? "ranks" : "values", onChange: (p) => K(p === "ranks"), options: [{ value: "values", label: "Values" }, { value: "ranks", label: "Ranks" }] }),
        u ? null : D ? /* @__PURE__ */ a("div", { className: "sd-slope__picker", children: [
          /* @__PURE__ */ e("span", { className: "sd-seg__label", "aria-hidden": "true", children: Ga.picked }),
          /* @__PURE__ */ e(Ha, { what: "line", onPrev: () => V(-1), onNext: () => V(1) }),
          /* @__PURE__ */ e("span", { className: "sd-slope__pname", "aria-live": "polite", children: ge === null ? "" : _[ge].label })
        ] }) : /* @__PURE__ */ e(Ha, { what: "line", onPrev: o.prev, onNext: o.next, onClear: o.clear, canClear: o.active !== null })
      ] }),
      text: ke,
      after: b ? void 0 : /* @__PURE__ */ a(Me, { children: [
        re && /* @__PURE__ */ e("ul", { className: "sd-slope__plist", "aria-label": Ga.listLabel, children: _.map((p, me) => ({ r: p, i: me })).sort((p, me) => me.r.end - p.r.end).map(({ r: p, i: me }) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ a("button", { type: "button", className: "sd-slope__pb", "aria-pressed": ge === me, onClick: () => o.pin(me), children: [
          /* @__PURE__ */ e("span", { children: p.label }),
          /* @__PURE__ */ e("span", { className: "sd-slope__pv", children: de ? `${P(M[me])} → ${P(ee[me])}` : `${fe.num(p.start)} → ${fe.num(p.end)}` })
        ] }) }, p.label)) }),
        X && !re && /* @__PURE__ */ e("ul", { className: "sd-chart__list", "aria-label": "Lines, in the order of their ends", children: _.map((p, me) => ({ r: p, i: me })).sort((p, me) => k[p.i] - k[me.i]).map(({ r: p, i: me }) => /* @__PURE__ */ a("li", { className: F(ge === me && "is-picked"), children: [
          /* @__PURE__ */ e("b", { children: p.label }),
          " ",
          fe.num(p.start),
          " → ",
          fe.num(p.end)
        ] }, p.label)) }),
        j && !G && ge !== null && /* @__PURE__ */ a("p", { className: "sd-slope__said", id: c, "aria-live": "polite", children: [
          /* @__PURE__ */ e("span", { className: "sd-seg__label", children: Ga.picked }),
          " ",
          we(ge)
        ] }),
        !j && /* @__PURE__ */ e(la, { mode: "panel", id: c, hidden: U === "tooltip" || u, data: ge === null ? null : n(ge), pinned: o.pinned, onClose: o.clear, hint: "Pick a line to bring it forward." })
      ] }),
      children: oe && b ? /* @__PURE__ */ e("div", { className: "sd-slope__twin", children: ke }) : /* @__PURE__ */ e(sa, { plotRef: R, label: i, onKeyDown: o.onKeyDown, describedBy: c, children: /* @__PURE__ */ a("svg", { className: t ? "sd-fluid" : void 0, width: se, height: S, viewBox: t ? `0 0 ${se} ${S}` : void 0, role: "img", "aria-label": `${i}. ${_.map((p) => `${p.label}: ${fe.words(p.start)} at ${Q}, ${fe.words(p.end)} at ${Z}`).join("; ")}.`, children: [
        /* @__PURE__ */ e("text", { className: t ? "sd-hd" : "sd-strong", x: E, y: t ? 22 : 14, textAnchor: "middle", children: X && J ? J[0] : Q }),
        /* @__PURE__ */ e("text", { className: t ? "sd-hd" : "sd-strong", x: f, y: t ? 22 : 14, textAnchor: "middle", children: X && J ? J[1] : Z }),
        de && /* @__PURE__ */ a("text", { className: "sd-axis__skip", x: se / 2, y: 14, textAnchor: "middle", children: [
          "Ranks",
          ye ? ", ties share a place" : ""
        ] }),
        /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: E, x2: E, y1: ne, y2: ne + w }),
        W && !G && /* @__PURE__ */ e("text", { className: "sd-axis__label", x: t ? E : 0, y: t ? 250 : ne + w + 34, textAnchor: t ? "middle" : void 0, children: W }),
        (Te = t == null ? void 0 : t.captions) == null ? void 0 : Te.map((p) => /* @__PURE__ */ e("text", { className: "sd-caption", x: p.x, y: p.y, "aria-hidden": "true", children: p.text }, p.text)),
        /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: f, x2: f, y1: ne, y2: ne + w }),
        _.map((p, me) => ({ r: p, i: me })).sort((p, me) => (p.i === ge ? 1 : 0) - (me.i === ge ? 1 : 0)).map(({ r: p, i: me }) => {
          const te = ge === me;
          return /* @__PURE__ */ a("g", { className: F("sd-slopeline", te && "is-picked", ge !== null && !te && "is-behind"), ...na(o, me), children: [
            /* @__PURE__ */ e("line", { className: "sd-hitline", x1: E, x2: f, y1: he[me], y2: k[me] }),
            /* @__PURE__ */ e("line", { className: F("sd-line", "sd-anim", te && "sd-line--picked"), x1: E, x2: f, y1: he[me], y2: k[me] }),
            /* @__PURE__ */ e("circle", { className: F("sd-dot", te && "sd-dot--now"), cx: E, cy: he[me], r: "5" }),
            /* @__PURE__ */ e("circle", { className: F("sd-dot", te && "sd-dot--now"), cx: f, cy: k[me], r: "5" }),
            /* @__PURE__ */ e("text", { className: F(te ? "sd-strong" : "sd-ink"), x: E - 10, y: H[me], textAnchor: "end", children: X ? q(p, me, !1) : `${p.label}${z}${q(p, me, !1)}` }),
            /* @__PURE__ */ e("text", { className: F(te ? "sd-strong" : "sd-ink"), x: f + 10, y: ue[me], children: X ? q(p, me, !0) : `${q(p, me, !0)}${z}${p.label}` })
          ] }, p.label);
        }),
        U === "tooltip" && ge !== null && o.active !== null && /* @__PURE__ */ e(la, { mode: "tooltip", data: n(ge), at: { x: (E + f) / 2, y: (he[ge] + k[ge]) / 2 }, bounds: { width: se, height: S } })
      ] }) })
    }
  );
}
function on(s, t) {
  let l = 0;
  return t.forEach((i, d) => {
    const y = t[(d + 1) % t.length], N = s.find((C) => C.from === i && C.to === y);
    N || Ae("CausalLoop", `the loop has no link from "${i}" to "${y}".`), N.sign < 0 && l++;
  }), l % 2 ? "B" : "R";
}
function dn(s, t) {
  const l = /* @__PURE__ */ new Map([[t, 1]]), i = s.filter((N) => N.from === t), d = /* @__PURE__ */ new Set(), y = [];
  for (; i.length && y.length < 50; ) {
    const N = i.shift();
    if (d.has(N)) continue;
    d.add(N);
    const C = l.get(N.from), h = C === "both" ? "both" : C * N.sign, m = l.get(N.to), r = m !== void 0 && m !== h, g = r ? "both" : h;
    l.set(N.to, g), y.push({ link: N, from: C, dir: g, clash: r }), (m === void 0 || r) && i.push(...s.filter((_) => _.from === N.to && !d.has(_)));
  }
  return y;
}
function Ll({ title: s, variables: t, links: l, loops: i, readingNote: d, className: y, drawn: N, anatomy: C }) {
  const h = new Set(t.map((v) => v.id));
  for (const v of t) /\d/.test(v.name) && Ae("CausalLoop", `"${v.name}" has a number in it. Causal loops stay free of numbers; put real counts on a linked chart.`);
  for (const v of l) (!h.has(v.from) || !h.has(v.to)) && Ae("CausalLoop", `a link names "${h.has(v.from) ? v.to : v.from}", which is not drawn.`);
  const m = i.map((v) => on(l, v.path)), r = ia(void 0, "cld"), [g, _] = ma(900), Q = _ < 640, [Z, ve] = Pe("none"), [ae, Ne] = Pe(t[0].id), [Y, le] = Pe(0), ce = dn(l, ae), W = (v) => t.find((P) => P.id === v).name, z = (v) => v === "both" ? "pushed both ways" : v > 0 ? "more" : "less", I = (v) => v.charAt(0).toLowerCase() + v.slice(1), oe = i.findIndex((v) => v.id === Z), x = (v) => oe !== -1 && i[oe].path.some((P, A) => P === v.from && i[oe].path[(A + 1) % i[oe].path.length] === v.to), B = /* @__PURE__ */ new Map([[ae, 1]]);
  ce.slice(0, Y).forEach((v) => B.set(v.link.to, v.dir));
  const D = !!N && !Q, j = D ? 700 : Math.min(720, Math.max(520, Q ? 520 : _ * 0.62)), re = D ? 456 : j * 0.78, J = (v) => D ? 87 + v * 4.67 : 40 + v / 100 * (j - 80), u = (v) => D ? 40.6 + v * 4.05 : 30 + v / 100 * (re - 60), G = (v) => ({ x: J(v.x), y: u(v.y) }), fe = (v, P, A) => {
    const c = De(v.name, 15) / 2 + 12;
    return 1 / Math.sqrt((P / c) ** 2 + (A / 18) ** 2);
  }, de = l.map((v, P) => {
    const A = t.find((we) => we.id === v.from), c = t.find((we) => we.id === v.to), R = G(A), $ = G(c), U = (R.x + $.x) / 2, o = (R.y + $.y) / 2, se = $.x - R.x, O = $.y - R.y, M = Math.hypot(se, O) || 1, ee = (v.bend ?? 1) * Math.min(60, M * 0.25), ge = U + -O / M * ee, X = o + se / M * ee, _e = { x: ge - R.x, y: X - R.y }, E = Math.hypot(_e.x, _e.y) || 1, f = { x: ge - $.x, y: X - $.y }, ne = Math.hypot(f.x, f.y) || 1, w = fe(A, _e.x / E, _e.y / E), be = fe(c, f.x / ne, f.y / ne) + 4, he = { x: R.x + _e.x / E * w, y: R.y + _e.y / E * w }, k = { x: $.x + f.x / ne * be, y: $.y + f.y / ne * be }, H = (we) => ({ x: (1 - we) ** 2 * he.x + 2 * (1 - we) * we * ge + we * we * k.x, y: (1 - we) ** 2 * he.y + 2 * (1 - we) * we * X + we * we * k.y }), ue = H(0.8), S = H(0.5), q = { x: k.x - he.x, y: k.y - he.y }, ye = Math.hypot(q.x, q.y) || 1, n = -q.y / ye, V = q.x / ye;
    return { k: P, l: v, d: `M${he.x} ${he.y}Q${ge} ${X} ${k.x} ${k.y}`, disc: ue, midp: S, nx: n, ny: V, tx: q.x / ye, ty: q.y / ye };
  }), K = Y > 0 ? ce[Y - 1].link : null, b = /* @__PURE__ */ e("ul", { className: "sd-cld__twin", children: i.map((v, P) => /* @__PURE__ */ a("li", { children: [
    /* @__PURE__ */ a("strong", { children: [
      m[P],
      i.filter((A, c) => m[c] === m[P] && c <= P).length,
      " ",
      v.name,
      " (",
      m[P] === "R" ? "grows" : "holds back",
      ")."
    ] }),
    " ",
    v.words
  ] }, v.id)) });
  return /* @__PURE__ */ a("section", { className: F("sd-cld", N && "is-drawn", y), "aria-labelledby": r, ref: g, children: [
    !N && /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: F("sd-venn__title", N && "sd-vh"), id: r, children: s }),
      N && C && /* @__PURE__ */ e("p", { className: "sd-cld__anat", children: C }),
      /* @__PURE__ */ e(Fe, { kind: "reading" })
    ] }),
    /* @__PURE__ */ a("div", { className: F("sd-cld__body", Q && "is-phone"), children: [
      /* @__PURE__ */ a("div", { className: "sd-cld__picture", children: [
        N && /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
          /* @__PURE__ */ e("h2", { className: F("sd-venn__title", N && "sd-vh"), id: r, children: s }),
          N && C && /* @__PURE__ */ e("p", { className: "sd-cld__anat", children: C }),
          /* @__PURE__ */ e(Fe, { kind: "reading" })
        ] }),
        /* @__PURE__ */ e("div", { className: "sd-cld__plan", tabIndex: Q ? 0 : void 0, role: Q ? "region" : void 0, "aria-label": Q ? `${s}: the diagram, scroll sideways.` : void 0, children: /* @__PURE__ */ a("svg", { width: j, height: re, role: "img", "aria-label": `Causal loop diagram. ${i.map((v, P) => `${m[P]}, ${v.name}: ${v.path.map(W).join(", ")}, back to ${W(v.path[0])}.`).join(" ")} The loops are written out under the diagram.`, children: [
          /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("marker", { id: `${r}-head`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "8", markerHeight: "8", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-cld__headm", d: "M0 0L10 5L0 10z" }) }) }),
          de.map((v) => /* @__PURE__ */ a("g", { className: F("sd-cld__link", x(v.l) && "is-lit", oe !== -1 && !x(v.l) && "is-dim", K === v.l && "is-now"), children: [
            /* @__PURE__ */ e("path", { d: v.d, markerEnd: `url(#${r}-head)` }),
            v.l.delay && /* @__PURE__ */ a("g", { className: "sd-cld__delay", children: [
              [-3, 3].map((P) => /* @__PURE__ */ e("line", { x1: v.midp.x + v.tx * P - v.nx * 9, y1: v.midp.y + v.ty * P - v.ny * 9, x2: v.midp.x + v.tx * P + v.nx * 9, y2: v.midp.y + v.ty * P + v.ny * 9 }, P)),
              /* @__PURE__ */ e("text", { x: v.midp.x + v.nx * 14, y: v.midp.y + v.ny * 14 + 4, textAnchor: Math.abs(v.nx) < 0.3 ? "middle" : v.nx < 0 ? "end" : "start", children: "delay" })
            ] }),
            /* @__PURE__ */ e("circle", { className: "sd-cld__disc", cx: v.disc.x, cy: v.disc.y, r: 9 }),
            /* @__PURE__ */ e("text", { className: "sd-cld__sign", x: v.disc.x, y: v.disc.y + 4.5, textAnchor: "middle", children: v.l.sign > 0 ? "+" : "−" })
          ] }, v.k)),
          i.map((v, P) => {
            const A = J(v.x), c = u(v.y), R = i.filter(($, U) => m[U] === m[P] && U <= P).length;
            return /* @__PURE__ */ a("g", { className: F("sd-cld__marker", oe === P && "is-lit"), children: [
              /* @__PURE__ */ e("path", { d: `M${A + 14} ${c - 12}A18 18 0 1 0 ${A + 18} ${c + 4}` }),
              /* @__PURE__ */ a("text", { className: "sd-cld__mk", x: A, y: c + 6, textAnchor: "middle", children: [
                m[P],
                R
              ] }),
              /* @__PURE__ */ e("text", { x: A, y: c + 30, textAnchor: "middle", children: v.name })
            ] }, v.id);
          }),
          t.map((v) => {
            const P = G(v), A = B.get(v.id), c = A !== void 0 && (Y > 0 || D && v.id === ae && Y === 0 && Z === "none");
            return /* @__PURE__ */ a("g", { className: F("sd-cld__var", c && "is-reached"), children: [
              /* @__PURE__ */ e("rect", { className: "sd-cld__varbg", x: P.x - De(v.name, 15) / 2 - 6, y: P.y - 13, width: De(v.name, 15) + 12, height: 22 }),
              /* @__PURE__ */ e("text", { className: "sd-cld__name", x: P.x, y: P.y + 4, textAnchor: "middle", children: v.name }),
              c && /* @__PURE__ */ a("text", { className: "sd-cld__dir", x: P.x, y: P.y + 24, textAnchor: "middle", children: [
                A === "both" ? "pushed both ways" : A > 0 ? "↑ more" : "↓ less",
                v.id === ae ? " (pushed)" : ""
              ] })
            ] }, v.id);
          })
        ] }) }),
        /* @__PURE__ */ e(ze, { label: "Trace a loop", value: Z, onChange: ve, options: [...i.map((v, P) => ({ value: v.id, label: `${m[P]}${i.filter((A, c) => m[c] === m[P] && c <= P).length} ${v.name}` })), { value: "none", label: "Neither" }] }),
        /* @__PURE__ */ a("p", { className: "sd-cld__note", children: [
          /* @__PURE__ */ e(Fe, { kind: "reading" }),
          " ",
          d ?? "This shows our reading, not measured effects. Nobody has measured how strong any link is, or how long a delay lasts, so read the signs as directions only, never sizes."
        ] })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-cld__side", children: [
        N && /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: "Follow a nudge · phone width (390)" }),
        /* @__PURE__ */ a("div", { className: "sd-cld__card", children: [
          /* @__PURE__ */ a("div", { className: "sd-cld__nudge", children: [
            /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: "Follow a nudge" }),
            /* @__PURE__ */ e("p", { className: "sd-chart__note", children: "Push one variable up, then step along the arrows." }),
            /* @__PURE__ */ e("div", { className: "sd-cld__starts", role: "group", "aria-label": "Push up", children: t.map((v) => /* @__PURE__ */ e("button", { type: "button", className: "sd-cld__start", "aria-pressed": ae === v.id, onClick: () => {
              Ne(v.id), le(0);
            }, children: v.name }, v.id)) }),
            /* @__PURE__ */ a("div", { className: "sd-seq__controls", children: [
              /* @__PURE__ */ e(Ue, { variant: "primary", onClick: () => le(Y + 1), disabled: Y >= ce.length, children: "Step along the next arrow" }),
              /* @__PURE__ */ e(Ue, { variant: "quiet", onClick: () => le(0), disabled: Y === 0, children: "Start again" })
            ] }),
            /* @__PURE__ */ a("ol", { className: "sd-cld__steps", start: 0, "aria-live": "polite", children: [
              /* @__PURE__ */ a("li", { children: [
                "Push up: more ",
                I(W(ae)),
                "."
              ] }),
              ce.slice(0, Y).map((v, P) => /* @__PURE__ */ a("li", { children: [
                z(v.from),
                " ",
                I(W(v.link.from)),
                " → ",
                v.clash ? `${I(W(v.link.to))} is now pushed both ways` : `${z(v.dir)} ${I(W(v.link.to))}`,
                v.link.delay ? ", after a delay" : "",
                "."
              ] }, P)),
              Y >= ce.length && Y > 0 && /* @__PURE__ */ e("li", { children: "Nothing more moves on these arrows." })
            ] })
          ] }),
          /* @__PURE__ */ a("div", { className: "sd-cld__twinbox", children: [
            /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: "Text twin · the loops in words" }),
            b
          ] })
        ] })
      ] })
    ] })
  ] });
}
const Fs = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], rn = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], hs = 864e5;
function qa(s, t) {
  const l = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  return l ? Math.round((Date.UTC(+l[1], +l[2] - 1, +l[3]) - Date.UTC(t, 0, 1)) / hs) : NaN;
}
function Ca(s, t, l = !1) {
  const i = new Date(Date.UTC(t, 0, 1) + s * hs);
  return `${i.getUTCDate()} ${Fs[i.getUTCMonth()]}${l ? ` ${i.getUTCFullYear()}` : ""}`;
}
function nt(s, t = 0) {
  const l = [];
  return s.map((i) => {
    let d = l.findIndex((y) => i.from > y + t);
    return d === -1 ? (d = l.length, l.push(i.to)) : l[d] = i.to, d;
  });
}
function Pl({ title: s, year: t, items: l, today: i, initial: d, className: y, drawn: N }) {
  const C = qa(`${t + 1}-01-01`, t), h = l.map((f) => {
    const ne = qa(f.start, t), w = f.kind === "span" ? qa(f.end ?? "", t) : ne;
    (Number.isNaN(ne) || Number.isNaN(w)) && Ae("EventTimeline", `"${f.label}" needs ISO dates (YYYY-MM-DD)${f.kind === "span" ? ", a start and an end" : ""}.`), (ne < 0 || w >= C) && Ae("EventTimeline", `"${f.label}" falls outside ${t}. One timeline covers one calendar year.`), w < ne && Ae("EventTimeline", `"${f.label}" ends before it starts.`);
    const be = f.startEarliest ? qa(f.startEarliest, t) : ne, he = f.endLatest ? qa(f.endLatest, t) : w;
    (be > ne || he < w || be < 0 || he >= C) && Ae("EventTimeline", `the unsettled edge of "${f.label}" must lie outside its settled dates and inside ${t}.`);
    const k = f.kind === "point" || w - ne + 1 <= 7 && !f.startEarliest && !f.endLatest, H = f.aboutDays ?? 0;
    return { it: f, s: ne, e: w, se: be, el: he, point: k, lo: ne - H, hi: ne + H };
  }).sort((f, ne) => f.s - ne.s || f.e - ne.e), m = i ? qa(i, t) : NaN, r = ia(void 0, "tl"), [g, _] = ma(900), Q = _ < 600, [Z, ve] = Pe("year"), [ae, Ne] = Pe("timeline"), Y = Math.max(0, h.findIndex((f) => f.it.id === d)), le = Dt(h.length, d ? Y : null), ce = le.active === null ? null : h[le.active], W = !Number.isNaN(m) && m >= 0 && m < C ? m : (ce == null ? void 0 : ce.s) ?? 0, z = new Date(Date.UTC(t, 0, 1) + W * hs).getUTCMonth(), I = Z === "year" ? [0, C] : Z === "quarter" ? [qa(`${t}-${String(Math.floor(z / 3) * 3 + 1).padStart(2, "0")}-01`, t), Math.floor(z / 3) === 3 ? C : qa(`${t}-${String(Math.floor(z / 3) * 3 + 4).padStart(2, "0")}-01`, t)] : [qa(`${t}-${String(z + 1).padStart(2, "0")}-01`, t), z === 11 ? C : qa(`${t}-${String(z + 2).padStart(2, "0")}-01`, t)], oe = (f) => f.point ? f.hi >= I[0] && f.lo < I[1] : f.el >= I[0] && f.se < I[1], x = h.filter((f) => !oe(f) && (f.point ? f.hi : f.el) < I[0]).length, B = h.filter((f) => !oe(f) && (f.point ? f.lo : f.se) >= I[1]).length, D = N && !Q ? 740 : Math.max(600, _), j = N ? 20 : 12, re = Ie(I, [j, D - j]), J = (f) => Math.max(j, Math.min(D - j, re(f))), u = h.map((f, ne) => ({ p: f, i: ne })).filter(({ p: f }) => f.point && oe(f)), G = h.map((f, ne) => ({ p: f, i: ne })).filter(({ p: f }) => !f.point && oe(f)), fe = nt(u.map(({ p: f }) => {
    const ne = J(f.s), w = De(f.it.label) + 24, be = ne + w < D;
    return { from: be ? ne - 10 : ne - w, to: be ? ne + w : ne + 10 };
  }), N ? 8 : 6), de = nt(G.map(({ p: f }) => {
    const ne = J(f.se), w = J(f.el + 1), be = De(f.it.label) + 16, he = w - ne > be;
    return N && !he && w + be > D - 16 ? { from: ne - be, to: w } : { from: ne, to: he ? w : Math.min(D, w + be) };
  }), N ? 8 : 6), K = N ? 48 : 46, b = N ? 74 : K + 34, v = N ? 46 : 30, P = Math.max(1, ...fe.map((f) => f + 1)), A = b + P * v + 4, c = N ? A + 26 : b + P * v + 30, R = N ? 48 : 38, $ = N ? 28 : 26, U = N ? 8 : 0, o = Math.max(1, ...de.map((f) => f + 1)), se = N ? 436 : c + o * R + 12, O = Z === "month" ? Array.from({ length: Math.ceil((I[1] - I[0]) / 7) }, (f, ne) => I[0] + ne * 7) : Fs.map((f, ne) => qa(`${t}-${String(ne + 1).padStart(2, "0")}-01`, t)).filter((f) => f >= I[0] && f < I[1]), M = (f) => {
    if (f.point) return `${f.it.aboutDays ? "about " : ""}${Ca(f.s, t, !0)}${f.it.aboutDays ? `, give or take ${f.it.aboutDays} days` : ""}`;
    const ne = f.se < f.s ? `${Ca(f.se, t)}–${Ca(f.s, t)}` : Ca(f.s, t), w = f.el > f.e ? `${Ca(f.e, t)}–${Ca(f.el, t)}` : Ca(f.e, t);
    return `${ne} to ${w} ${t}`;
  }, ee = (f) => f.se < f.s || f.el > f.e || f.it.aboutDays ? "no" : "yes", ge = (f) => f.it.status ? /* @__PURE__ */ e(Fe, { kind: f.it.status }) : /* @__PURE__ */ e(Fe, { kind: "illustrative" }), X = !Number.isNaN(m) && m >= I[0] && m < I[1], _e = /* @__PURE__ */ e(
    aa,
    {
      caption: `All ${h.length} items in date order, whatever the zoom.`,
      columns: ["Item", "When", "Kind", "Dates settled", "Status"],
      rows: h.map((f) => [f.it.label, M(f), f.point ? "Point" : "Span", ee(f), f.it.status ? ge(f) : "Example"])
    }
  ), E = (() => {
    const f = [];
    let ne = -1, w = Number.isNaN(m);
    return h.forEach((be, he) => {
      !w && m < be.s && (f.push(/* @__PURE__ */ a("li", { className: "sd-tl__ptoday", children: [
        "Today, ",
        Ca(m, t, !0)
      ] }, "today")), w = !0);
      const k = new Date(Date.UTC(t, 0, 1) + be.s * hs).getUTCMonth();
      k !== ne && (ne = k, f.push(/* @__PURE__ */ e("li", { className: "sd-tl__pmonth", children: rn[k] }, `m${k}`))), f.push(
        /* @__PURE__ */ e("li", { children: /* @__PURE__ */ a("button", { type: "button", className: F("sd-tl__prow", le.active === he && "is-on"), "aria-pressed": le.active === he, onClick: () => le.pin(he), children: [
          /* @__PURE__ */ e("span", { className: F("sd-tl__picon", be.point ? "is-point" : "is-span", be.it.status ? "is-real" : "is-example", ee(be) === "no" && "is-unsettled"), "aria-hidden": "true" }),
          /* @__PURE__ */ e("span", { className: "sd-tl__pname", children: be.it.label }),
          /* @__PURE__ */ a("span", { className: "sd-tl__pwhen", children: [
            M(be),
            ee(be) === "no" ? " · not settled" : ""
          ] })
        ] }) }, be.it.id)
      );
    }), w || f.push(/* @__PURE__ */ a("li", { className: "sd-tl__ptoday", children: [
      "Today, ",
      Ca(m, t, !0)
    ] }, "today")), /* @__PURE__ */ e("ol", { className: "sd-tl__phone", children: f });
  })();
  return /* @__PURE__ */ a("section", { className: F("sd-tl", N && "is-drawn", y), "aria-labelledby": r, ref: g, children: [
    /* @__PURE__ */ e("h2", { className: F("sd-venn__title", N && !Q && "sd-vh"), id: r, children: s }),
    /* @__PURE__ */ a("div", { className: "sd-seq__controls", children: [
      !Q && /* @__PURE__ */ e(ze, { label: "Zoom", value: Z, onChange: (f) => ve(f), options: [{ value: "year", label: "Year" }, { value: "quarter", label: "Quarter" }, { value: "month", label: "Month" }] }),
      !Q && /* @__PURE__ */ e(ze, { label: "Show", value: ae, onChange: (f) => Ne(f), options: [{ value: "timeline", label: "Timeline" }, { value: "list", label: "List" }] }),
      !Q && ae === "timeline" && /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ a(Ue, { variant: "quiet", onClick: () => ve("year"), disabled: !x, "aria-label": `${x} items before this zoom. Show the whole year`, children: [
          "← ",
          x,
          " earlier"
        ] }),
        /* @__PURE__ */ a(Ue, { variant: "quiet", onClick: () => ve("year"), disabled: !B, "aria-label": `${B} items after this zoom. Show the whole year`, children: [
          B,
          " later →"
        ] })
      ] })
    ] }),
    Q ? E : ae === "list" ? _e : /* @__PURE__ */ e("div", { className: "sd-tl__plan sd-chart__plot", tabIndex: 0, role: "group", "aria-label": `${s}, ${Z} zoom, ${Ca(I[0], t)} to ${Ca(I[1] - 1, t, !0)}. ${u.length} points and ${G.length} spans shown. Arrow keys move between items in date order; the List view reads them all.`, onKeyDown: le.onKeyDown, children: /* @__PURE__ */ a("svg", { width: D, height: se, "aria-hidden": "true", focusable: "false", children: [
      /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("pattern", { id: `${r}-hatch`, patternUnits: "userSpaceOnUse", width: "6", height: "6", patternTransform: "rotate(45)", children: /* @__PURE__ */ e("line", { className: "sd-tl__hatch", x1: "0", y1: "0", x2: "0", y2: "6" }) }) }),
      O.map((f) => /* @__PURE__ */ a("g", { children: [
        /* @__PURE__ */ e("line", { className: "sd-tl__grid", x1: re(f), x2: re(f), y1: K, y2: se }),
        /* @__PURE__ */ e("text", { className: "sd-tl__tick", x: re(f) + 4, y: K - 8, children: Z === "month" ? Ca(f, t) : Fs[new Date(Date.UTC(t, 0, 1) + f * hs).getUTCMonth()] })
      ] }, f)),
      /* @__PURE__ */ e("line", { className: "sd-tl__axis", x1: j, x2: D - j, y1: K, y2: K }),
      /* @__PURE__ */ e("text", { className: "sd-tl__row", x: j, y: N ? 66 : b - 10, children: "Points" }),
      N && /* @__PURE__ */ e("line", { className: "sd-tl__grid", x1: j, x2: D - j, y1: A, y2: A }),
      /* @__PURE__ */ e("text", { className: "sd-tl__row", x: j, y: c - (N ? 8 : 10), children: "Spans · one lane per overlap" }),
      u.map(({ p: f, i: ne }, w) => {
        const be = J(f.s), he = N ? b + fe[w] * v + 22 : b + fe[w] * v + 12, k = be + De(f.it.label) + 24 < D, H = le.active === ne;
        return /* @__PURE__ */ a("g", { className: F("sd-tl__item", "is-point", H && "is-on", f.it.aboutDays && "is-unsettled", f.it.status ? "is-real" : "is-example"), "data-item": f.it.id, onClick: () => le.pin(ne), children: [
          f.it.aboutDays ? /* @__PURE__ */ e("line", { className: "sd-tl__whisker", x1: J(f.lo), x2: J(f.hi), y1: he, y2: he }) : null,
          /* @__PURE__ */ e("circle", { className: "sd-tl__dot", cx: be, cy: he, r: 6 }),
          /* @__PURE__ */ e("text", { className: "sd-tl__label", x: k ? Math.max(be + 12, J(f.hi) + 6) : Math.min(be - 12, J(f.lo) - 6), y: he + 4.5, textAnchor: k ? "start" : "end", children: f.it.label })
        ] }, f.it.id);
      }),
      G.map(({ p: f, i: ne }, w) => {
        const be = J(f.s), he = J(f.e + 1), k = c + de[w] * R + U, H = De(f.it.label) + 16, ue = he - be > H, S = N && !ue && he + H > D - 16, q = le.active === ne;
        return /* @__PURE__ */ a("g", { className: F("sd-tl__item", "is-span", q && "is-on", f.it.status ? "is-real" : "is-example"), "data-item": f.it.id, onClick: () => le.pin(ne), children: [
          f.se < f.s && /* @__PURE__ */ e("rect", { className: "sd-tl__edge", x: J(f.se), y: k, width: Math.max(0, be - J(f.se)), height: $, fill: `url(#${r}-hatch)` }),
          f.el > f.e && /* @__PURE__ */ e("rect", { className: "sd-tl__edge", x: he, y: k, width: Math.max(0, J(f.el + 1) - he), height: $, fill: `url(#${r}-hatch)` }),
          /* @__PURE__ */ e("rect", { className: "sd-tl__bar", x: be, y: k, width: Math.max(2, he - be), height: $, rx: 3 }),
          /* @__PURE__ */ e("text", { className: F("sd-tl__label", ue && "is-inside"), x: ue ? be + 8 : S ? J(f.se) - 6 : Math.max(he, J(f.el + 1)) + 6, y: k + (N ? 18.5 : 17.5), textAnchor: S ? "end" : void 0, children: f.it.label })
        ] }, f.it.id);
      }),
      X && /* @__PURE__ */ a("g", { className: "sd-tl__today", children: [
        /* @__PURE__ */ e("line", { x1: re(m), x2: re(m), y1: K - 4, y2: se }),
        /* @__PURE__ */ a("text", { x: re(m) - 4, y: 12, textAnchor: "end", children: [
          "Today, ",
          Ca(m, t, !0)
        ] })
      ] })
    ] }) }),
    /* @__PURE__ */ e("div", { className: "sd-fish__detail", "aria-live": "polite", children: ce ? /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ a("p", { className: "sd-fish__dhead", children: [
        /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: ce.point ? "Point" : "Span" }),
        " ",
        /* @__PURE__ */ e("strong", { children: ce.it.label }),
        " ",
        ge(ce),
        " ",
        /* @__PURE__ */ a("span", { className: "sd-fish__bone-of", children: [
          M(ce),
          " · dates settled: ",
          ee(ce),
          ce.it.locked ? " · locked" : ""
        ] })
      ] }),
      ce.it.body && /* @__PURE__ */ e("p", { className: "sd-tl__body", children: ce.it.body })
    ] }) : /* @__PURE__ */ a("p", { className: "sd-tl__body", children: [
      "Pick an item to read it here. ",
      h.length,
      " items in all."
    ] }) })
  ] });
}
function ql({ item: s = "Span", later: t = 2, className: l }) {
  const i = [[ns.states.hover, "is-hover", s], [ns.states.focus, "is-focus", s], [ns.states.picked, "is-picked", s], [ns.states.offEdge, "is-off", ns.later(t)]];
  return /* @__PURE__ */ e("div", { className: F("sd-tl__states", l), children: i.map(([d, y, N]) => /* @__PURE__ */ a("span", { className: "sd-tl__state", children: [
    d,
    /* @__PURE__ */ e("span", { className: F("sd-tl__mini", y), children: N })
  ] }, d)) });
}
function lt(s, t, l, i, d, y, N) {
  const C = (m) => {
    var r;
    return ((r = s.find((g) => g.id === m)) == null ? void 0 : r.name) ?? m;
  }, h = t.find((m) => m.from === i && m.to === d);
  return h ? l.indexOf(y) < l.indexOf(h.role) ? `This move needs ${h.role}${h.role === l[l.length - 1] ? "" : " or above"}. You are acting as ${y}.` : Ht(s, h) && !N.trim() ? `This move skips ${cn(s, h).map(C).join(" and ")}. Write a reason first.` : null : `There is no drawn move from ${C(i)} to ${C(d)}. Anything not drawn is refused.`;
}
const Ys = (s) => s.filter((t) => !t.end);
function Ht(s, t) {
  const l = Ys(s).map((y) => y.id), i = l.indexOf(t.from), d = l.indexOf(t.to);
  return i !== -1 && d !== -1 && d - i > 1;
}
function cn(s, t) {
  const l = Ys(s).map((i) => i.id);
  return l.slice(l.indexOf(t.from) + 1, l.indexOf(t.to));
}
function El({ title: s, states: t, moves: l, roles: i, start: d, tag: y, tryIt: N = !0, subject: C, roleShort: h, stackedLabels: m, twinVisible: r, hereLabel: g, reasonPlaceholder: _, idleMessage: Q, resetLabel: Z, drawn: ve, anatomy: ae, className: Ne }) {
  const Y = new Set(t.map((E) => E.id));
  for (const E of l)
    (!Y.has(E.from) || !Y.has(E.to)) && Ae("StateMachine", `the move ${E.from} → ${E.to} names a state that is not drawn.`), i.includes(E.role) || Ae("StateMachine", `the move ${E.from} → ${E.to} names the role "${E.role}", which is not in roles.`);
  Y.has(d) || Ae("StateMachine", `the start state "${d}" is not drawn.`);
  const le = ia(void 0, "sm"), [ce, W] = ma(720), [z, I] = Pe(d), [oe, x] = Pe(""), [B, D] = Pe(i[0]), [j, re] = Pe(""), [J, u] = Pe(null), [G, fe] = Pe([]), de = (E) => t.find((f) => f.id === E).name, K = (E) => E === i[i.length - 1] ? `${E} only` : `${E} or above`, b = Ys(t), v = t.filter((E) => E.end), P = W < 560, A = Math.max(560, W), c = Math.min(130, (A - 40) / b.length - 60), R = (A - 20 - c * b.length) / Math.max(1, b.length - 1), $ = 120, U = 52, o = $ + U + 110, se = (E) => 10 + E * (c + R), O = (E) => {
    const f = b.findIndex((w) => w.id === E);
    if (f !== -1) return { x: se(f), y: $, w: c, h: U };
    const ne = v.findIndex((w) => w.id === E);
    return { x: 10, y: o + ne * (U + 20), w: A - 20, h: 44 };
  }, M = o + v.length * 64 + 10, ee = (E) => b.findIndex((f) => f.id === E);
  let ge = 0;
  const X = l.map((E, f) => {
    const ne = O(E.from), w = O(E.to), be = ee(E.from), he = ee(E.to), k = `${E.trigger} · ${E.role}${E.role === i[i.length - 1] ? "" : "+"}`, H = (h == null ? void 0 : h[E.role]) ?? E.role, ue = E.role === i[i.length - 1] ? `${H} only` : H;
    if (be !== -1 && he !== -1 && he === be + 1)
      return { k: f, m: E, d: `M${ne.x + ne.w} ${ne.y + 16}H${w.x - 2}`, lx: (ne.x + ne.w + w.x) / 2, ly: ne.y + 4, label: k, roleLine: ue, kind: "fwd" };
    if (be !== -1 && he !== -1 && he === be - 1)
      return { k: f, m: E, d: `M${ne.x} ${ne.y + 36}H${w.x + w.w + 2}`, lx: (w.x + w.w + ne.x) / 2, ly: ne.y + U + 20, label: k, roleLine: ue, kind: "back" };
    if (be !== -1 && he !== -1 && he > be + 1) {
      ge += 1;
      const S = 30 + ge * 28, q = ne.x + ne.w * 0.7, ye = w.x + w.w * 0.3;
      return { k: f, m: E, d: `M${q} ${ne.y}C${q} ${ne.y - S} ${ye} ${ne.y - S} ${ye} ${w.y - 2}`, lx: (q + ye) / 2, ly: ne.y - S * 0.75 - 4, label: k, roleLine: ue, kind: "skip" };
    }
    if (be !== -1 && he === -1) {
      const S = ne.x + ne.w / 2, q = be === b.length - 1;
      return { k: f, m: E, d: `M${S} ${ne.y + ne.h}V${w.y - 2}`, lx: q ? S - 6 : S + 6, ly: (ne.y + ne.h + w.y) / 2 + 4, label: k, roleLine: ue, kind: q ? "end-last" : "end" };
    }
    return { k: f, m: E, d: `M${ne.x + ne.w / 2} ${ne.y + ne.h}L${w.x + w.w / 2} ${w.y}`, lx: (ne.x + w.x) / 2, ly: (ne.y + w.y) / 2, label: k, roleLine: ue, kind: "other" };
  }), _e = /* @__PURE__ */ e("ol", { className: "sd-sm__twin", children: l.map((E, f) => /* @__PURE__ */ a("li", { children: [
    /* @__PURE__ */ a("strong", { children: [
      de(E.from),
      " → ",
      de(E.to)
    ] }),
    ": ",
    E.when ?? E.trigger,
    ". ",
    K(E.role),
    ".",
    Ht(t, E) ? " Needs a written reason." : ""
  ] }, f)) });
  if (ve && r && b.length === 4 && v.length === 1 && !P) {
    const E = [47, 222, 399, 574], f = [110, 110, 110, 110], ne = 178, w = 52, be = (S) => {
      const q = ee(S);
      return q !== -1 ? { x: E[q], w: f[q], y: ne, h: w } : { x: 47, w: 635, y: 333, h: 48 };
    }, he = (S) => {
      const q = (h == null ? void 0 : h[S.role]) ?? S.role;
      return S.role === i[i.length - 1] ? `${q} only` : q;
    }, k = (S) => S.from === z, H = {
      "W>T": { d: "M130 178C130 79 428 79 428 176", pill: [181, 48], lx: 236, ly: 84 },
      "V>I": { d: "M303 178C303 17 604 17 604 176", pill: [520, 9], lx: 453, ly: 34 }
    }, ue = (S, q) => {
      const ye = be(S.from), n = be(S.to), V = ee(S.from), we = ee(S.to), ke = F("sd-sm__move", k(S) && "is-out");
      if (V !== -1 && we === V + 1) {
        const te = (ye.x + ye.w + n.x) / 2;
        return /* @__PURE__ */ a("g", { className: ke, "data-move": `${S.from}>${S.to}`, children: [
          /* @__PURE__ */ e("path", { className: "sd-sm__edge", d: `M${ye.x + ye.w} 184H${n.x - 2}`, markerEnd: `url(#${le}-${k(S) ? "hot" : "head"})` }),
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__role", x: te, y: 168, textAnchor: "middle", children: he(S) }),
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__trig", x: te, y: 188, textAnchor: "middle", children: S.trigger })
        ] }, q);
      }
      if (V !== -1 && we !== -1 && we === V - 1) {
        const te = (n.x + n.w + ye.x) / 2;
        return /* @__PURE__ */ a("g", { className: F(ke, "is-back"), "data-move": `${S.from}>${S.to}`, children: [
          /* @__PURE__ */ e("path", { className: "sd-sm__edge", d: `M${ye.x} 214H${n.x + n.w + 2}`, markerEnd: `url(#${le}-${k(S) ? "hot" : "head"})` }),
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__trig", x: te, y: 250, textAnchor: "middle", children: S.trigger }),
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__role", x: te, y: 264, textAnchor: "middle", children: he(S) })
        ] }, q);
      }
      if (V !== -1 && we > V + 1) {
        const te = H[`${S.from}>${S.to}`] ?? H["W>T"];
        return /* @__PURE__ */ a("g", { className: F(ke, "is-skip"), "data-move": `${S.from}>${S.to}`, children: [
          /* @__PURE__ */ e("path", { className: "sd-sm__edge", d: te.d, markerEnd: `url(#${le}-${k(S) ? "hot" : "head"})` }),
          /* @__PURE__ */ a("g", { className: "sd-smd__pill", children: [
            /* @__PURE__ */ e("rect", { x: te.pill[0], y: te.pill[1], width: 112, height: 22, rx: 11 }),
            /* @__PURE__ */ e("text", { className: "sd-sm__skip", x: te.pill[0] + 58, y: te.pill[1] + 15, textAnchor: "middle", children: "needs a reason" })
          ] }),
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__role", x: te.lx, y: te.ly, textAnchor: "middle", children: he(S) }),
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__trig", x: te.lx, y: te.ly + 14, textAnchor: "middle", children: S.trigger })
        ] }, q);
      }
      const p = V === b.length - 1, me = ye.x + ye.w / 2;
      return /* @__PURE__ */ a("g", { className: F(ke, p ? "is-end-last" : "is-end"), "data-move": `${S.from}>${S.to}`, children: [
        /* @__PURE__ */ e("path", { className: "sd-sm__edge", d: `M${me} ${ne + w}V331`, markerEnd: `url(#${le}-${k(S) ? "hot" : "head"})` }),
        /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__trig", x: p ? me - 6 : me + 6, y: 286, textAnchor: p ? "end" : "start", children: S.trigger }),
        /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__role", x: p ? me - 6 : me + 6, y: 300, textAnchor: p ? "end" : "start", children: he(S) })
      ] }, q);
    };
    return /* @__PURE__ */ a("section", { className: F("sd-sm", "sd-smd", Ne), "aria-labelledby": le, children: [
      /* @__PURE__ */ e("h2", { className: "sd-vh", id: le, children: s }),
      /* @__PURE__ */ a("div", { className: "sd-smd__cols", children: [
        /* @__PURE__ */ a("div", { className: "sd-smd__main", children: [
          /* @__PURE__ */ a("div", { className: "sd-smd__head", children: [
            /* @__PURE__ */ e("p", { className: "sd-smd__anat", children: ae }),
            y
          ] }),
          /* @__PURE__ */ e("div", { className: "sd-smd__card", children: /* @__PURE__ */ a("svg", { width: "700", height: "390", viewBox: "0 0 700 390", role: "img", "aria-label": `${s}. ${t.length} states, ${l.length} allowed moves; now in ${de(z)}. Every move is listed in the text twin.`, children: [
            /* @__PURE__ */ a("defs", { children: [
              /* @__PURE__ */ e("marker", { id: `${le}-head`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerUnits: "userSpaceOnUse", markerWidth: "9", markerHeight: "9", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-smd__headm", d: "M0 0L10 5L0 10z" }) }),
              /* @__PURE__ */ e("marker", { id: `${le}-hot`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerUnits: "userSpaceOnUse", markerWidth: "9", markerHeight: "9", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-smd__headhot", d: "M0 0L10 5L0 10z" }) })
            ] }),
            /* @__PURE__ */ e("circle", { className: "sd-sm__start", cx: 17, cy: 204, r: 6 }),
            /* @__PURE__ */ e("path", { className: "sd-sm__edge", d: "M23 204H45", markerEnd: `url(#${le}-head)` }),
            l.map(ue),
            t.map((S) => {
              const q = be(S.id), ye = S.id === z;
              return /* @__PURE__ */ a("g", { className: F("sd-sm__state", ye && "is-on", S.end && "is-end"), "data-state": S.id, children: [
                /* @__PURE__ */ e("rect", { x: q.x, y: q.y, width: q.w, height: q.h, rx: "6" }),
                S.end && /* @__PURE__ */ e("rect", { className: "sd-sm__inner", x: q.x + 4, y: q.y + 4, width: q.w - 8, height: q.h - 8, rx: "4" }),
                /* @__PURE__ */ e("text", { className: "sd-sm__name", x: q.x + q.w / 2, y: ye ? q.y + 25 : q.y + q.h / 2 + 5, textAnchor: "middle", children: S.label ?? S.name }),
                ye && g && /* @__PURE__ */ e("text", { className: "sd-sm__here", x: q.x + q.w / 2, y: q.y + 43, textAnchor: "middle", children: g })
              ] }, S.id);
            })
          ] }) }),
          /* @__PURE__ */ a("div", { className: "sd-sm__twinv", children: [
            /* @__PURE__ */ e("p", { className: "sd-sm__twinlab", children: _s.twinHead }),
            /* @__PURE__ */ e("ul", { className: "sd-sm__twinlist sd-smd__twin", children: l.map((S, q) => /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("b", { children: _s.pair(de(S.from), de(S.to)) }),
              /* @__PURE__ */ e("span", { children: S.short ?? `${S.when ?? S.trigger}. ${K(S.role)}.` })
            ] }, q)) })
          ] })
        ] }),
        /* @__PURE__ */ a("div", { className: "sd-smd__side", children: [
          /* @__PURE__ */ e("p", { className: "sd-smd__anat", children: "Try a move · phone width (390)" }),
          /* @__PURE__ */ a("form", { className: "sd-smd__try", noValidate: !0, onSubmit: (S) => {
            if (S.preventDefault(), !oe) {
              u({ ok: !1, text: "Pick where to move it." });
              return;
            }
            const q = lt(t, l, i, z, oe, B, j);
            if (q) {
              u({ ok: !1, text: q });
              return;
            }
            fe((ye) => [...ye, `${de(z)} → ${de(oe)} · ${B}${j.trim() ? ` · reason: ${j.trim()}` : ""}`]), u({ ok: !0, text: `Moved to ${de(oe)}.` }), I(oe), x(""), re("");
          }, children: [
            /* @__PURE__ */ e("p", { className: "sd-smd__sub", children: C }),
            /* @__PURE__ */ a("p", { className: "sd-smd__now", children: [
              "Now in: ",
              /* @__PURE__ */ e("strong", { children: de(z) })
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-smd__grp", role: "group", "aria-label": "Move to", children: [
              /* @__PURE__ */ e("span", { className: "sd-smd__lab", children: "Move to" }),
              /* @__PURE__ */ e("div", { className: "sd-smd__chips sd-smd__chips--5", children: t.map((S) => /* @__PURE__ */ e("button", { type: "button", className: F("sd-smd__chip", S.id === z && "is-cur", oe === S.id && "is-on"), "aria-pressed": oe === S.id, disabled: S.id === z, onClick: () => {
                x(S.id), u(null);
              }, children: S.name }, S.id)) })
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-smd__grp", role: "group", "aria-label": "Acting as", children: [
              /* @__PURE__ */ e("span", { className: "sd-smd__lab", children: "Acting as" }),
              /* @__PURE__ */ e("div", { className: "sd-smd__chips sd-smd__chips--3", children: i.map((S) => /* @__PURE__ */ e("button", { type: "button", className: F("sd-smd__chip", B === S && "is-on"), "aria-pressed": B === S, onClick: () => {
                D(S), u(null);
              }, children: S }, S)) })
            ] }),
            /* @__PURE__ */ e(Ct, { label: /* @__PURE__ */ a(Me, { children: [
              "Reason ",
              /* @__PURE__ */ e("span", { className: "sd-smd__muted", children: "(needed to skip a stage)" })
            ] }), placeholder: _, value: j, onChange: (S) => re(S.target.value) }),
            /* @__PURE__ */ e(Ue, { type: "submit", block: !0, children: "Try this move" }),
            /* @__PURE__ */ e("p", { className: F("sd-smd__msg", J && (J.ok ? "is-ok" : "is-no")), role: "status", children: (J == null ? void 0 : J.text) ?? Q ?? "" }),
            /* @__PURE__ */ a("div", { className: "sd-smd__log", children: [
              /* @__PURE__ */ e("p", { className: "sd-smd__lab", children: "Moves on this card" }),
              G.length ? /* @__PURE__ */ e("ol", { className: "sd-sm__log", children: G.map((S, q) => /* @__PURE__ */ e("li", { children: S }, q)) }) : /* @__PURE__ */ a("p", { className: "sd-sm__none", children: [
                "None yet. A new finding starts in ",
                de(d),
                "."
              ] })
            ] }),
            /* @__PURE__ */ e(Ue, { type: "button", variant: "secondary", block: !0, onClick: () => {
              I(d), fe([]), u(null), x("");
            }, disabled: z === d && !G.length, children: Z ?? `Put it back in ${de(d)}` })
          ] })
        ] })
      ] })
    ] });
  }
  return /* @__PURE__ */ a("section", { className: F("sd-sm", Ne), "aria-labelledby": le, children: [
    /* @__PURE__ */ a("div", { className: "sd-zones__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-zones__title", id: le, children: s }),
      y
    ] }),
    /* @__PURE__ */ e("div", { ref: ce, className: "sd-sm__plan", children: P ? /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ e("p", { className: "sd-zones__note", children: "On phones the diagram is this list of every allowed move. Anything not listed is refused." }),
      _e
    ] }) : /* @__PURE__ */ a("svg", { width: A, height: M, role: "img", "aria-label": `${s}. ${t.length} states, ${l.length} allowed moves; now in ${de(z)}. Every move is listed in “The figures as text”.`, children: [
      /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("marker", { id: `${le}-head`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "8", markerHeight: "8", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-sm__head", d: "M0 0L10 5L0 10z" }) }) }),
      /* @__PURE__ */ e("circle", { className: "sd-sm__start", cx: O(d).x - 0, cy: $ - 22, r: 6 }),
      /* @__PURE__ */ e("path", { className: "sd-sm__edge", d: `M${O(d).x + 6} ${$ - 22}H${O(d).x + 20}V${$ - 2}`, markerEnd: `url(#${le}-head)` }),
      X.map((E) => /* @__PURE__ */ a("g", { className: F("sd-sm__move", `is-${E.kind}`), "data-move": `${E.m.from}>${E.m.to}`, children: [
        /* @__PURE__ */ e("path", { className: "sd-sm__edge", d: E.d, markerEnd: `url(#${le}-head)` }),
        m ? /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__trig", x: E.lx, y: E.kind === "back" ? E.ly : E.ly - 14, textAnchor: E.kind === "end" ? "start" : E.kind === "end-last" ? "end" : "middle", children: E.m.trigger }),
          /* @__PURE__ */ e("text", { className: "sd-sm__label sd-sm__role", x: E.lx, y: E.kind === "back" ? E.ly + 14 : E.ly, textAnchor: E.kind === "end" ? "start" : E.kind === "end-last" ? "end" : "middle", children: E.roleLine })
        ] }) : /* @__PURE__ */ e("text", { className: "sd-sm__label", x: E.lx, y: E.ly, textAnchor: E.kind === "end" ? "start" : E.kind === "end-last" ? "end" : "middle", children: E.label }),
        E.kind === "skip" && /* @__PURE__ */ e("text", { className: "sd-sm__skip", x: E.lx, y: E.ly - (m ? 30 : 16), textAnchor: "middle", children: m ? "needs a reason" : "skip · needs a reason" })
      ] }, E.k)),
      t.map((E) => {
        const f = O(E.id), ne = E.id === z;
        return /* @__PURE__ */ a("g", { className: F("sd-sm__state", ne && "is-on", E.end && "is-end"), "data-state": E.id, children: [
          /* @__PURE__ */ e("rect", { x: f.x, y: f.y, width: f.w, height: f.h, rx: "6" }),
          E.end && /* @__PURE__ */ e("rect", { className: "sd-sm__inner", x: f.x + 4, y: f.y + 4, width: f.w - 8, height: f.h - 8, rx: "4" }),
          g ? /* @__PURE__ */ a(Me, { children: [
            /* @__PURE__ */ e("text", { className: "sd-sm__name", x: f.x + f.w / 2, y: ne ? f.y + f.h / 2 - 2 : f.y + f.h / 2 + 5, textAnchor: "middle", children: E.label ?? E.name }),
            ne && /* @__PURE__ */ e("text", { className: "sd-sm__here", x: f.x + f.w / 2, y: f.y + f.h / 2 + 15, textAnchor: "middle", children: g })
          ] }) : /* @__PURE__ */ a("text", { className: "sd-sm__name", x: f.x + f.w / 2, y: f.y + f.h / 2 + 5, textAnchor: "middle", children: [
            E.label ?? E.name,
            ne ? " · now" : ""
          ] })
        ] }, E.id);
      })
    ] }) }),
    !P && (r ? /* @__PURE__ */ a("div", { className: "sd-sm__twinv", children: [
      /* @__PURE__ */ e("p", { className: "sd-sm__twinlab", children: _s.twinHead }),
      /* @__PURE__ */ e("ul", { className: "sd-sm__twinlist", children: l.map((E, f) => /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("b", { children: _s.pair(de(E.from), de(E.to)) }),
        /* @__PURE__ */ e("span", { children: E.short ?? `${E.when ?? E.trigger}. ${K(E.role)}.` })
      ] }, f)) })
    ] }) : /* @__PURE__ */ e(At, { children: _e })),
    N && /* @__PURE__ */ a("form", { className: "sd-sm__try", noValidate: !0, onSubmit: (E) => {
      if (E.preventDefault(), !oe) {
        u({ ok: !1, text: "Pick where to move it." });
        return;
      }
      const f = lt(t, l, i, z, oe, B, j);
      if (f) {
        u({ ok: !1, text: f });
        return;
      }
      fe((ne) => [...ne, `${de(z)} → ${de(oe)} · ${B}${j.trim() ? ` · reason: ${j.trim()}` : ""}`]), u({ ok: !0, text: `Moved to ${de(oe)}.` }), I(oe), x(""), re("");
    }, children: [
      /* @__PURE__ */ e("p", { className: "sd-sm__subject", children: C }),
      /* @__PURE__ */ e("p", { children: /* @__PURE__ */ a("strong", { children: [
        "Now in: ",
        de(z)
      ] }) }),
      /* @__PURE__ */ a("div", { className: "sd-sm__fields", children: [
        /* @__PURE__ */ e(Xs, { label: "Move to", options: [{ value: "", label: "Pick a state" }, ...t.filter((E) => E.id !== z).map((E) => ({ value: E.id, label: E.name }))], value: oe, onChange: (E) => {
          x(E.target.value), u(null);
        } }),
        /* @__PURE__ */ e(Xs, { label: "Acting as", options: i.map((E) => ({ value: E, label: E })), value: B, onChange: (E) => {
          D(E.target.value), u(null);
        } })
      ] }),
      /* @__PURE__ */ e(St, { label: "Reason (needed to skip a stage)", rows: 2, placeholder: _, value: j, onChange: (E) => re(E.target.value) }),
      /* @__PURE__ */ a("div", { className: "sd-alarms__actions", children: [
        /* @__PURE__ */ e(Ue, { type: "submit", children: "Try this move" }),
        /* @__PURE__ */ e(Ue, { type: "button", variant: "quiet", onClick: () => {
          I(d), fe([]), u(null);
        }, disabled: z === d && !G.length, children: Z ?? `Put it back in ${de(d)}` })
      ] }),
      /* @__PURE__ */ e("p", { className: F("sd-sm__msg", J && (J.ok ? "is-ok" : "is-no")), role: "status", children: (J == null ? void 0 : J.text) ?? Q ?? "" }),
      /* @__PURE__ */ a("div", { children: [
        /* @__PURE__ */ e("p", { className: "sd-zones__note", children: "Moves on this card" }),
        G.length ? /* @__PURE__ */ e("ol", { className: "sd-sm__log", children: G.map((E, f) => /* @__PURE__ */ e("li", { children: E }, f)) }) : /* @__PURE__ */ a("p", { className: "sd-sm__none", children: [
          "None yet. It starts in ",
          de(d),
          "."
        ] })
      ] })
    ] })
  ] });
}
const As = { reading: "Our reading", public: "Public evidence", "ruled-out": "Ruled out" };
function Hl({ title: s, effect: t, bones: l, initial: i, note: d, initialOpen: y, spineLabel: N, viewLabel: C = "Show", drawn: h, anatomy: m, aside: r, className: g }) {
  (l.length < 2 || l.length > 6) && Ae("Fishbone", `two to six bones (got ${l.length}). More families than that belong in a list.`);
  const _ = l.flatMap((K) => K.causes.map((b) => ({ c: b, b: K }))), Q = _.map((K) => K.c.id);
  new Set(Q).size !== Q.length && Ae("Fishbone", "every cause needs its own id.");
  for (const { c: K, b } of _) (!K.why.trim() || !K.check.trim()) && Ae("Fishbone", `"${K.name}" on "${b.name}" needs both why it might matter and what would check it.`);
  i && !Q.includes(i) && Ae("Fishbone", `the initial cause "${i}" is not drawn.`);
  const Z = ia(void 0, "fish"), [ve, ae] = ma(900), Ne = ae < 640, [Y, le] = Pe(() => Object.fromEntries(l.map((K) => [K.id, y ? y.includes(K.id) : !0]))), [ce, W] = Pe("picture"), [z, I] = Pe(i ?? Q[0]), oe = _.find((K) => K.c.id === z), x = l.filter((K) => Y[K.id]).length, B = Math.ceil(l.length / 2), D = l.slice(0, B), j = l.slice(B), re = (K) => le((b) => ({ ...b, [K]: !b[K] })), J = (K) => K.state ?? "reading", u = (K, b) => /* @__PURE__ */ e("li", { className: F("sd-fish__ck", `sd-fish__ck--${b}`), children: /* @__PURE__ */ e("button", { type: "button", className: F("sd-fish__cause", `is-${J(K)}`), "aria-pressed": z === K.id, onClick: () => I(K.id), "aria-label": `${K.name}, ${As[J(K)]}`, children: K.name }) }, K.id), G = (K, b) => {
    const v = /* @__PURE__ */ a("button", { type: "button", className: "sd-fish__bone", "aria-expanded": !!Y[K.id], onClick: () => re(K.id), children: [
      /* @__PURE__ */ e("span", { className: "sd-fish__bname", children: K.name }),
      /* @__PURE__ */ a("span", { className: "sd-fish__bcount", children: [
        K.causes.length,
        " causes · ",
        Y[K.id] ? "open" : "folded"
      ] })
    ] }), P = Y[K.id] && /* @__PURE__ */ e("ul", { className: "sd-fish__causes", children: (b ? K.causes : [...K.causes].reverse()).map((A, c) => u(A, b ? c : K.causes.length - 1 - c)) });
    return /* @__PURE__ */ a("div", { className: F("sd-fish__block", b ? "is-up" : "is-down"), children: [
      /* @__PURE__ */ e("svg", { className: "sd-fish__line", viewBox: "0 0 100 100", preserveAspectRatio: "none", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("line", { x1: 4, y1: b ? 0 : 100, x2: 96, y2: b ? 100 : 0 }) }),
      b ? /* @__PURE__ */ a(Me, { children: [
        v,
        P
      ] }) : /* @__PURE__ */ a(Me, { children: [
        P,
        v
      ] })
    ] }, K.id);
  }, fe = /* @__PURE__ */ e("ol", { className: "sd-fish__twin", children: l.map((K) => /* @__PURE__ */ a("li", { children: [
    /* @__PURE__ */ e("strong", { children: K.name }),
    /* @__PURE__ */ e("ul", { children: K.causes.map((b) => /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: F(J(b) === "ruled-out" && "sd-fish__struck"), children: b.name }),
      " (",
      As[J(b)],
      "). Why it might matter: ",
      b.why,
      " What would check it: ",
      b.check
    ] }, b.id)) })
  ] }, K.id)) }), de = /* @__PURE__ */ a("div", { className: "sd-fish__phone", children: [
    /* @__PURE__ */ e("p", { className: "sd-fish__phead", children: t }),
    l.map((K) => /* @__PURE__ */ a("div", { className: "sd-fish__pbone", children: [
      /* @__PURE__ */ a("button", { type: "button", className: "sd-fish__ptoggle", "aria-expanded": !!Y[K.id], onClick: () => re(K.id), children: [
        /* @__PURE__ */ e("span", { className: "sd-fish__bname", children: K.name }),
        /* @__PURE__ */ e("span", { className: "sd-fish__bcount", children: K.causes.length })
      ] }),
      Y[K.id] && /* @__PURE__ */ e("ul", { className: "sd-fish__plist", children: K.causes.map((b) => u(b, 0)) })
    ] }, K.id)),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Dashed: Our reading. Solid: Public evidence. Struck through: Ruled out. Several bones may stay open." })
  ] });
  if (h && !Ne && ce === "picture" && l.length === 4) {
    const K = [[110, 49, 249, 219], [340, 49, 479, 219], [110, 391, 249, 219], [340, 391, 479, 219]], b = [[74, 118, 162], [74, 118, 162], [278, 322, 366], [278, 322, 366]], v = (A, c) => {
      const [R, $, U, o] = K[A];
      return R + (c - $) / (o - $) * (U - R);
    }, P = (A) => A < 2 ? [...l[A].causes].reverse() : l[A].causes;
    return /* @__PURE__ */ a("section", { className: F("sd-fish", "sd-fishd", g), "aria-labelledby": Z, ref: ve, children: [
      /* @__PURE__ */ e("h2", { className: "sd-vh", id: Z, children: s }),
      /* @__PURE__ */ a("div", { className: "sd-fishd__cols", children: [
        /* @__PURE__ */ a("div", { className: "sd-fishd__main", children: [
          /* @__PURE__ */ a("div", { className: "sd-fishd__ctl", children: [
            /* @__PURE__ */ e(ze, { label: C, value: ce, onChange: (A) => W(A), options: [{ value: "picture", label: "Picture" }, { value: "text", label: "Text twin" }] }),
            /* @__PURE__ */ e(Ue, { variant: "secondary", icon: /* @__PURE__ */ e(ga, { name: "chevronDown", size: 16 }), onClick: () => le(Object.fromEntries(l.map((A) => [A.id, !0]))), disabled: x === l.length, children: "Open all bones" }),
            /* @__PURE__ */ e(Ue, { variant: "secondary", icon: /* @__PURE__ */ e(ga, { name: "chevronRight", size: 16 }), onClick: () => le(Object.fromEntries(l.map((A) => [A.id, !1]))), disabled: x === 0, children: "Fold all" }),
            /* @__PURE__ */ a("p", { className: "sd-seq__counter", role: "status", children: [
              x,
              " of ",
              l.length,
              " bones open · ",
              _.length,
              " causes in all"
            ] })
          ] }),
          /* @__PURE__ */ a("div", { className: "sd-fishd__plate", role: "group", "aria-label": `Effect: ${t}. Possible causes, by family.`, children: [
            /* @__PURE__ */ a("svg", { className: "sd-fishd__svg", width: "740", height: "441", viewBox: "0 0 740 441", "aria-hidden": "true", focusable: "false", children: [
              /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("marker", { id: `${Z}-sp`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerUnits: "userSpaceOnUse", markerWidth: "12", markerHeight: "12", orient: "auto", children: /* @__PURE__ */ e("path", { className: "sd-fishd__sph", d: "M0 0L10 5L0 10" }) }) }),
              /* @__PURE__ */ e("path", { className: "sd-fishd__spine", d: "M16 219H554", markerEnd: `url(#${Z}-sp)` }),
              N && /* @__PURE__ */ e("text", { className: "sd-fishd__spt", x: 20, y: 210, children: N }),
              l.map((A, c) => /* @__PURE__ */ e("path", { className: "sd-fishd__bone", d: `M${K[c][0]} ${K[c][1]}L${K[c][2]} ${K[c][3]}` }, A.id)),
              l.map((A, c) => Y[A.id] && P(c).map((R, $) => {
                const U = b[c][$], o = v(c, U);
                return /* @__PURE__ */ a("g", { children: [
                  /* @__PURE__ */ e("circle", { className: "sd-fishd__dot", cx: o, cy: U, r: 3.5 }),
                  /* @__PURE__ */ e("path", { className: "sd-fishd__tick", d: `M${o} ${U}h14` })
                ] }, R.id);
              }))
            ] }),
            l.map((A, c) => /* @__PURE__ */ a("button", { type: "button", className: F("sd-fishd__bl", `is-b${c}`, !Y[A.id] && "is-folded"), "aria-expanded": !!Y[A.id], onClick: () => re(A.id), children: [
              /* @__PURE__ */ e(ga, { name: Y[A.id] ? "chevronDown" : "chevronRight", size: 16 }),
              /* @__PURE__ */ a("span", { children: [
                /* @__PURE__ */ e("span", { className: "sd-fish__bname", children: A.name }),
                /* @__PURE__ */ a("span", { className: "sd-fish__bcount", children: [
                  A.causes.length,
                  " causes · ",
                  Y[A.id] ? "open" : "folded"
                ] })
              ] })
            ] }, A.id)),
            l.map((A, c) => Y[A.id] && P(c).map((R, $) => /* @__PURE__ */ e("button", { type: "button", className: F("sd-fish__cause", "sd-fishd__c", `is-${J(R)}`, `is-b${c}`, `is-k${$}`), "aria-pressed": z === R.id, onClick: () => I(R.id), "aria-label": `${R.name}, ${As[J(R)]}`, children: R.name }, R.id))),
            /* @__PURE__ */ a("div", { className: "sd-fishd__head", children: [
              /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "Head · the effect" }),
              /* @__PURE__ */ e("span", { className: "sd-fish__effect", children: t })
            ] })
          ] }),
          /* @__PURE__ */ a("div", { className: "sd-fish__detail", "aria-live": "polite", children: [
            /* @__PURE__ */ a("p", { className: "sd-fish__dhead", children: [
              /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "Cause" }),
              " ",
              /* @__PURE__ */ e("strong", { className: F(J(oe.c) === "ruled-out" && "sd-fish__struck"), children: oe.c.name }),
              " ",
              J(oe.c) === "ruled-out" ? /* @__PURE__ */ e("span", { className: "sd-fish__ruled", children: "Ruled out" }) : /* @__PURE__ */ e(Fe, { kind: J(oe.c) === "public" ? "public" : "reading" }),
              " ",
              /* @__PURE__ */ a("span", { className: "sd-fish__bone-of", children: [
                "bone: ",
                oe.b.name
              ] })
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-fish__dcols", children: [
              /* @__PURE__ */ a("p", { children: [
                /* @__PURE__ */ e("span", { className: "sd-fishd__dk", children: "Why it might matter" }),
                oe.c.why
              ] }),
              /* @__PURE__ */ a("p", { children: [
                /* @__PURE__ */ e("span", { className: "sd-fishd__dk", children: "What would check it" }),
                oe.c.check
              ] })
            ] })
          ] }),
          m && /* @__PURE__ */ e("p", { className: "sd-fishd__anat", children: m })
        ] }),
        /* @__PURE__ */ a("div", { className: "sd-fishd__side", children: [
          d && /* @__PURE__ */ a("p", { className: "sd-fishd__note", children: [
            /* @__PURE__ */ e("span", { className: "sd-fishd__disc", "aria-hidden": "true", children: /* @__PURE__ */ e(ga, { name: "search", size: 18 }) }),
            /* @__PURE__ */ e("span", { children: d })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-fishd__lab", children: "Phone width 390 · bones become a list" }),
          /* @__PURE__ */ a("div", { className: "sd-fishd__frame", "aria-hidden": "true", ref: (A) => A == null ? void 0 : A.setAttribute("inert", ""), children: [
            /* @__PURE__ */ e("p", { className: "sd-fishd__ptitle", children: "Why 97% may not carry over" }),
            /* @__PURE__ */ e("p", { className: "sd-fish__phead", children: t }),
            l.map((A) => /* @__PURE__ */ a("div", { className: "sd-fishd__pb", children: [
              /* @__PURE__ */ a("div", { className: "sd-fishd__prow", children: [
                /* @__PURE__ */ e("span", { className: "sd-fish__bname", children: A.name }),
                /* @__PURE__ */ e("span", { className: "sd-fish__bcount", children: A.causes.length }),
                /* @__PURE__ */ e(ga, { name: Y[A.id] ? "chevronDown" : "chevronRight", size: 16 })
              ] }),
              Y[A.id] && /* @__PURE__ */ e("ul", { className: "sd-fishd__pl", children: A.causes.map((c) => /* @__PURE__ */ e("li", { children: c.name }, c.id)) })
            ] }, A.id))
          ] }),
          r
        ] })
      ] })
    ] });
  }
  return /* @__PURE__ */ a("section", { className: F("sd-fish", g), "aria-labelledby": Z, ref: ve, children: [
    /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: Z, children: s }),
    /* @__PURE__ */ a("div", { className: "sd-seq__controls", children: [
      !Ne && /* @__PURE__ */ e(ze, { label: C, value: ce, onChange: (K) => W(K), options: [{ value: "picture", label: "Picture" }, { value: "text", label: "Text twin" }] }),
      /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: () => le(Object.fromEntries(l.map((K) => [K.id, !0]))), disabled: x === l.length, children: "Open all bones" }),
      /* @__PURE__ */ e(Ue, { variant: "quiet", onClick: () => le(Object.fromEntries(l.map((K) => [K.id, !1]))), disabled: x === 0, children: "Fold all" }),
      /* @__PURE__ */ a("p", { className: "sd-seq__counter", role: "status", children: [
        x,
        " of ",
        l.length,
        " bones open · ",
        _.length,
        " causes in all"
      ] })
    ] }),
    Ne ? de : ce === "text" ? /* @__PURE__ */ a("div", { className: "sd-fish__twinwrap", children: [
      /* @__PURE__ */ e("p", { className: "sd-fish__phead", children: t }),
      fe,
      /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Same order as the picture: top bones first, left to right. Folding bones does not hide anything here." })
    ] }) : /* @__PURE__ */ a("div", { className: F("sd-fish__pic", `sd-fish__pic--${B}`), role: "group", "aria-label": `Effect: ${t}. Possible causes, by family.`, children: [
      /* @__PURE__ */ e("div", { className: "sd-fish__row", children: D.map((K) => G(K, !0)) }),
      /* @__PURE__ */ e("span", { className: "sd-fish__spineline", "aria-hidden": "true", children: N && /* @__PURE__ */ e("span", { className: "sd-fish__spinelab", children: N }) }),
      /* @__PURE__ */ e("div", { className: "sd-fish__row sd-fish__row--down", children: j.map((K) => G(K, !1)) }),
      /* @__PURE__ */ a("div", { className: "sd-fish__head", children: [
        /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "Head · the effect" }),
        /* @__PURE__ */ e("span", { className: "sd-fish__effect", children: t })
      ] })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-fish__detail", "aria-live": "polite", children: [
      /* @__PURE__ */ a("p", { className: "sd-fish__dhead", children: [
        /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "Cause" }),
        " ",
        /* @__PURE__ */ e("strong", { className: F(J(oe.c) === "ruled-out" && "sd-fish__struck"), children: oe.c.name }),
        " ",
        J(oe.c) === "ruled-out" ? /* @__PURE__ */ e("span", { className: "sd-fish__ruled", children: "Ruled out" }) : /* @__PURE__ */ e(Fe, { kind: J(oe.c) === "public" ? "public" : "reading" }),
        " ",
        /* @__PURE__ */ a("span", { className: "sd-fish__bone-of", children: [
          "Bone: ",
          oe.b.name
        ] })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-fish__dcols", children: [
        /* @__PURE__ */ a("p", { children: [
          /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "Why it might matter" }),
          oe.c.why
        ] }),
        /* @__PURE__ */ a("p", { children: [
          /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "What would check it" }),
          oe.c.check
        ] })
      ] })
    ] }),
    d && /* @__PURE__ */ e("p", { className: "sd-fish__note", children: d })
  ] });
}
function Ol({ count: s = 3, className: t }) {
  const l = [[Da.states.open, "", Da.causes(s)], [Da.states.hover, "is-hover", Da.causes(s)], [Da.states.focus, "is-focus", Da.causes(s)], [Da.states.folded, "is-folded", Da.folded(s)]];
  return /* @__PURE__ */ e("div", { className: F("sd-fish__states", t), children: l.map(([i, d, y]) => /* @__PURE__ */ a("span", { className: "sd-fish__state", children: [
    i,
    /* @__PURE__ */ e("span", { className: F("sd-fish__mini", d), children: y })
  ] }, i)) });
}
function Bl({ title: s, idea: t, example: l = !0, findings: i, initialOpen: d, initialPick: y, foldLabel: N, showKey: C, drawn: h, anatomy: m, aside: r, className: g }) {
  const _ = i.flatMap((de) => [de.id, ...de.sources.map((K) => K.id)]);
  new Set(_).size !== _.length && Ae("MindMap", "every finding and source needs its own id; a source that feeds two findings gets an id per branch."), i.length || Ae("MindMap", "an idea with no findings has nothing to stand on: draw at least one finding.");
  const Q = ia(void 0, "mind"), [Z, ve] = ma(900), ae = ve < 640, [Ne, Y] = Pe("map"), [le, ce] = Pe(() => Object.fromEntries(i.map((de) => [de.id, d ? d.includes(de.id) : !0]))), [W, z] = Pe(() => {
    if (!y) return null;
    if (y === "idea") return { kind: "idea" };
    for (let de = 0; de < i.length; de++) {
      if (i[de].id === y) return { kind: "finding", f: de };
      const K = i[de].sources.findIndex((b) => b.id === y);
      if (K >= 0) return { kind: "source", f: de, s: K };
    }
    return null;
  }), I = ae || Ne === "outline", oe = (de, K) => W !== null && W.kind !== "idea" && W.f === de && (K === void 0 || W.kind === "source" && W.s === K), x = (de) => `sd-mind__w${Math.min(6, Math.max(0, de))}`, B = i.filter((de) => le[de.id]).length, D = W === null ? null : W.kind === "idea" ? [t] : W.kind === "finding" ? [i[W.f].text, t] : [i[W.f].sources[W.s].label, i[W.f].text, t], j = W === null ? "" : W.kind === "source" ? `${i[W.f].sources[W.s].example ? "Example source, drawn dotted. " : ""}It is one of ${i[W.f].sources.length} behind this finding.` : W.kind === "finding" ? `${i[W.f].sources.length || "No"} ${i[W.f].sources.length === 1 ? "source" : "sources"} behind it.` : `${i.length} findings branch from it.`, re = (de, K, b) => /* @__PURE__ */ e("button", { type: "button", className: F("sd-mind__node sd-mind__src", de.example && "is-example", oe(K, b) && "is-picked"), "aria-pressed": oe(K, b), onClick: () => z({ kind: "source", f: K, s: b }), children: de.label }), J = (de, K) => /* @__PURE__ */ a("button", { type: "button", className: F("sd-mind__node sd-mind__finding", (W == null ? void 0 : W.kind) === "finding" && W.f === K && "is-picked", (W == null ? void 0 : W.kind) === "source" && W.f === K && "is-trail"), "aria-pressed": (W == null ? void 0 : W.kind) === "finding" && W.f === K, onClick: () => z({ kind: "finding", f: K }), children: [
    /* @__PURE__ */ e("span", { children: de.text }),
    /* @__PURE__ */ e(Fe, { kind: de.status })
  ] }), u = (de) => /* @__PURE__ */ e("button", { type: "button", className: "sd-mind__fold", "aria-expanded": !!le[de.id], "aria-label": N ? N(de.text, !!le[de.id]) : `${le[de.id] ? "Fold" : "Unfold"} the sources of ${de.text}`, onClick: () => ce((K) => ({ ...K, [de.id]: !K[de.id] })), children: /* @__PURE__ */ e("span", { "aria-hidden": "true", children: le[de.id] ? "−" : "+" }) }), G = /* @__PURE__ */ a("button", { type: "button", className: F("sd-mind__node sd-mind__idea", (W == null ? void 0 : W.kind) === "idea" && "is-picked", W && W.kind !== "idea" && "is-trail"), "aria-pressed": (W == null ? void 0 : W.kind) === "idea", onClick: () => z({ kind: "idea" }), children: [
    /* @__PURE__ */ a("span", { className: "sd-mind__kicker", children: [
      "Idea",
      l ? " · example" : ""
    ] }),
    t
  ] }), fe = /* @__PURE__ */ e("span", { className: "sd-mind__none", children: "No source yet" });
  if (h && !ae && Ne === "map") {
    const v = { x: 12, y: 189, w: 170, h: 92 }, P = [32, 167, 302, 379], A = [72, 72, 59, 69], c = { s1: 19, s2: 70, s3: 130, s4: 180, s5: 230, s8: 393 }, R = (O) => (P[O] ?? 32 + O * 110) + (A[O] ?? 72) / 2, $ = v.x + v.w, U = v.y + v.h / 2, o = (O) => 1.6 + Math.min(4, O) * 0.9, se = (O, M, ee, ge) => `M${O} ${M}C${(O + ee) / 2 + 10} ${M} ${(O + ee) / 2 - 10} ${ge} ${ee} ${ge}`;
    return /* @__PURE__ */ a("section", { className: F("sd-mind", "sd-mindd", g), "aria-labelledby": Q, ref: Z, children: [
      /* @__PURE__ */ e("h2", { className: "sd-vh", id: Q, children: s }),
      /* @__PURE__ */ a("div", { className: "sd-mindd__cols", children: [
        /* @__PURE__ */ a("div", { className: "sd-mindd__main", children: [
          /* @__PURE__ */ a("div", { className: "sd-mindd__ctl", children: [
            /* @__PURE__ */ e(ze, { label: "Show", value: Ne, onChange: (O) => Y(O), options: [{ value: "map", label: "Map" }, { value: "outline", label: "Outline" }] }),
            /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: () => ce(Object.fromEntries(i.map((O) => [O.id, !0]))), disabled: B === i.length, children: "Unfold all" }),
            /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: () => ce(Object.fromEntries(i.map((O) => [O.id, !1]))), disabled: B === 0, children: "Fold all" }),
            l && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Example map" })
          ] }),
          /* @__PURE__ */ a("div", { className: "sd-mindd__plate", children: [
            /* @__PURE__ */ e("svg", { className: "sd-mindd__svg", width: "740", height: "471", viewBox: "0 0 740 471", "aria-hidden": "true", focusable: "false", children: i.map((O, M) => {
              const ee = oe(M), ge = R(M);
              return /* @__PURE__ */ a("g", { children: [
                /* @__PURE__ */ e("path", { className: F("sd-mindd__curve", ee && "is-trail"), d: se($, U, 226, ge), strokeWidth: ee ? 3.5 : o(O.sources.length) }),
                le[O.id] && O.sources.map((X, _e) => {
                  const E = (c[X.id] ?? 20 + _e * 50) + 22, f = oe(M, _e);
                  return /* @__PURE__ */ e("path", { className: F("sd-mindd__twig", X.example && "is-example", f && "is-trail"), d: se(496, ge, 548, E) }, X.id);
                })
              ] }, O.id);
            }) }),
            /* @__PURE__ */ e("div", { className: "sd-mindd__idea", "data-x": v.x, children: G }),
            i.map((O, M) => /* @__PURE__ */ a("div", { className: "sd-mindd__row", children: [
              /* @__PURE__ */ e("div", { className: "sd-mindd__f", "data-i": M, children: J(O, M) }),
              /* @__PURE__ */ e("div", { className: "sd-mindd__fold", "data-i": M, children: u(O) }),
              le[O.id] ? O.sources.map((ee, ge) => /* @__PURE__ */ e("div", { className: "sd-mindd__leaf", "data-y": c[ee.id] ?? 20 + ge * 50, children: re(ee, M, ge) }, ee.id)) : /* @__PURE__ */ a("p", { className: "sd-mindd__folded", "data-i": M, children: [
                O.sources.length,
                " folded"
              ] })
            ] }, O.id))
          ] }),
          /* @__PURE__ */ e("div", { className: "sd-mind__trail", "aria-live": "polite", children: D ? /* @__PURE__ */ a(Me, { children: [
            /* @__PURE__ */ a("p", { className: "sd-mind__tline", children: [
              /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "Trail" }),
              " ",
              D.slice(0, 2).map((O, M) => /* @__PURE__ */ a("span", { className: F(M === 0 && "sd-mind__thead"), children: [
                M ? " → " : "",
                O
              ] }, M)),
              " → "
            ] }),
            /* @__PURE__ */ a("p", { className: "sd-mind__tline", children: [
              "Idea: ",
              t.replace(/^./, (O) => O.toLowerCase()).replace(", not only the part", "")
            ] }),
            /* @__PURE__ */ e("p", { className: "sd-mind__tline", children: j })
          ] }) : /* @__PURE__ */ e("p", { className: "sd-chart__note", children: "Pick any node to light its trail back to the idea." }) }),
          m && /* @__PURE__ */ e("p", { className: "sd-mindd__anat", children: m })
        ] }),
        /* @__PURE__ */ a("div", { className: "sd-mindd__side", children: [
          C && /* @__PURE__ */ a("ul", { className: "sd-mind__key", "aria-label": ya.key, children: [
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl", d: "M1 5h32" }) }),
              ya.oneSource
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl is-3", d: "M1 5h32" }) }),
              ya.threeSources
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl is-ex", d: "M1 5h32" }) }),
              ya.toExample
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl is-trail", d: "M1 5h32" }) }),
              ya.trail
            ] })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-mindd__lab", children: "Phone width 390 · the map becomes the outline" }),
          /* @__PURE__ */ e("div", { className: "sd-mindd__frame", "aria-hidden": "true", ref: (O) => O == null ? void 0 : O.setAttribute("inert", ""), children: /* @__PURE__ */ a("div", { className: "sd-mind__outline", children: [
            /* @__PURE__ */ a("div", { className: "sd-mindd__oidea", children: [
              /* @__PURE__ */ a("span", { className: "sd-mind__kicker", children: [
                "Idea",
                l ? " · example" : ""
              ] }),
              t
            ] }),
            /* @__PURE__ */ e("ul", { children: i.map((O) => /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ a("div", { className: "sd-mindd__orow", children: [
                /* @__PURE__ */ e("span", { className: "sd-mindd__otext", children: O.text }),
                /* @__PURE__ */ e("span", { className: "sd-mind__count", children: O.sources.length }),
                /* @__PURE__ */ e(ga, { name: le[O.id] ? "chevronDown" : "chevronRight", size: 16 })
              ] }),
              le[O.id] && /* @__PURE__ */ e("ul", { children: O.sources.map((M) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ e("span", { className: "sd-mindd__oleaf", children: M.label }) }, M.id)) })
            ] }, O.id)) })
          ] }) }),
          r
        ] })
      ] })
    ] });
  }
  return /* @__PURE__ */ a("section", { className: F("sd-mind", g), "aria-labelledby": Q, ref: Z, children: [
    /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: Q, children: s }),
    /* @__PURE__ */ a("div", { className: "sd-seq__controls", children: [
      !ae && /* @__PURE__ */ e(ze, { label: "Show", value: Ne, onChange: (de) => Y(de), options: [{ value: "map", label: "Map" }, { value: "outline", label: "Outline" }] }),
      /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: () => ce(Object.fromEntries(i.map((de) => [de.id, !0]))), disabled: B === i.length, children: "Unfold all" }),
      /* @__PURE__ */ e(Ue, { variant: "quiet", onClick: () => ce(Object.fromEntries(i.map((de) => [de.id, !1]))), disabled: B === 0, children: "Fold all" }),
      l && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Example map" })
    ] }),
    I ? /* @__PURE__ */ a("div", { className: "sd-mind__outline", children: [
      G,
      /* @__PURE__ */ e("ul", { children: i.map((de, K) => /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ a("div", { className: "sd-mind__orow", children: [
          J(de, K),
          /* @__PURE__ */ e("span", { className: "sd-mind__count", children: de.sources.length }),
          u(de)
        ] }),
        le[de.id] && /* @__PURE__ */ e("ul", { children: de.sources.length ? de.sources.map((b, v) => /* @__PURE__ */ e("li", { children: re(b, K, v) }, b.id)) : /* @__PURE__ */ e("li", { children: fe }) })
      ] }, de.id)) })
    ] }) : /* @__PURE__ */ a("div", { className: "sd-mind__map", children: [
      /* @__PURE__ */ e("div", { className: "sd-mind__root", children: G }),
      /* @__PURE__ */ e("ul", { className: "sd-mind__findings", children: i.map((de, K) => /* @__PURE__ */ a("li", { className: F("sd-mind__frow", oe(K) && "is-trail"), children: [
        /* @__PURE__ */ e("span", { className: F("sd-mind__branch", x(de.sources.length), !de.sources.length && "is-bare"), "aria-hidden": "true" }),
        /* @__PURE__ */ a("div", { className: "sd-mind__fcell", children: [
          J(de, K),
          u(de)
        ] }),
        le[de.id] ? /* @__PURE__ */ e("ul", { className: "sd-mind__sources", children: de.sources.length ? de.sources.map((b, v) => /* @__PURE__ */ a("li", { className: F("sd-mind__srow", b.example && "is-example", oe(K, v) && "is-trail"), children: [
          /* @__PURE__ */ e("span", { className: "sd-mind__twig", "aria-hidden": "true" }),
          re(b, K, v)
        ] }, b.id)) : /* @__PURE__ */ a("li", { className: "sd-mind__srow is-empty", children: [
          /* @__PURE__ */ e("span", { className: "sd-mind__twig", "aria-hidden": "true" }),
          fe
        ] }) }) : /* @__PURE__ */ a("p", { className: "sd-mind__folded", children: [
          de.sources.length,
          " folded"
        ] })
      ] }, de.id)) })
    ] }),
    C && /* @__PURE__ */ a("ul", { className: "sd-mind__key", "aria-label": ya.key, children: [
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl", d: "M1 5h32" }) }),
        ya.oneSource
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl is-3", d: "M1 5h32" }) }),
        ya.threeSources
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl is-ex", d: "M1 5h32" }) }),
        ya.toExample
      ] }),
      /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-mind__kl is-trail", d: "M1 5h32" }) }),
        ya.trail
      ] })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-mind__trail", "aria-live": "polite", children: D ? /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ a("p", { className: "sd-mind__tline", children: [
        /* @__PURE__ */ e("span", { className: "sd-fish__kicker", children: "Trail" }),
        " ",
        D.map((de, K) => /* @__PURE__ */ a("span", { className: F(K === 0 && "sd-mind__thead"), children: [
          K ? " → " : "",
          de
        ] }, K))
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-chart__note", children: j })
    ] }) : /* @__PURE__ */ e("p", { className: "sd-chart__note", children: "Pick any node to light its trail back to the idea. A branch is as thick as the number of sources behind it, each counted equally; the tag says what kind they are." }) })
  ] });
}
function Rl({ node: s = "Node", className: t }) {
  const l = [[ya.states.hover, "is-hover"], [ya.states.focus, "is-focus"], [ya.states.picked, "is-picked"], [ya.states.onTrail, "is-trail"]];
  return /* @__PURE__ */ e("div", { className: F("sd-mind__states", t), children: l.map(([i, d]) => /* @__PURE__ */ a("span", { className: "sd-mind__state", children: [
    i,
    /* @__PURE__ */ e("span", { className: F("sd-mind__mini", d), children: s })
  ] }, i)) });
}
function hn(s, t) {
  const l = [], i = [];
  for (const y of t) {
    const N = s[y];
    if (N.from !== N.to) {
      if (!N.reply) {
        i.push({ actor: N.to, from: y });
        continue;
      }
      for (let C = i.length - 1; C >= 0; C--)
        if (i[C].actor === N.from) {
          l.push({ actor: N.from, from: i[C].from, to: y }), i.splice(C, 1);
          break;
        }
    }
  }
  const d = t[t.length - 1] ?? 0;
  for (const y of i) l.push({ actor: y.actor, from: y.from, to: d });
  return l.sort((y, N) => y.from - N.from);
}
function Fl({ title: s, actors: t, messages: l, loopLabel: i = "repeats", branches: d = [], example: y = !0, activations: N = !0, noSourceBranch: C, onSuggest: h, loopCount: m = 1, passLabel: r = gs.pass, initialStep: g = -1, twinVisible: _, drawn: Q, className: Z }) {
  var ne, w, be, he;
  C && !d.some((k) => k.id === C) && Ae("SequenceDiagram", `noSourceBranch "${C}" is not one of the listed branches.`);
  const ve = t.map((k) => k.id);
  for (const k of l) (!ve.includes(k.from) || !ve.includes(k.to)) && Ae("SequenceDiagram", `the message "${k.label}" names a part that is not drawn.`);
  for (const k of l) k.branch && !d.some((H) => H.id === k.branch) && Ae("SequenceDiagram", `the message "${k.label}" names the branch "${k.branch}", which is not listed.`);
  const ae = ia(void 0, "seq"), [Ne, Y] = ma(720), [le, ce] = Pe(((ne = d[0]) == null ? void 0 : ne.id) ?? ""), [W, z] = Pe(g), I = g >= 0 ? 0 : -1, oe = l.map((k, H) => ({ m: k, i: H, pass: 0 })).filter(({ m: k }) => !k.branch || k.branch === le), x = [];
  for (let k = 0; k < oe.length; k++) {
    if (!oe[k].m.loop || m === 1) {
      x.push(oe[k]);
      continue;
    }
    let H = k;
    for (; H < oe.length && oe[H].m.loop; ) H++;
    for (let ue = 1; ue <= m; ue++) for (let S = k; S < H; S++) x.push({ ...oe[S], pass: ue });
    k = H - 1;
  }
  const B = N ? hn(l, x.map((k) => k.i)) : [], D = (k, H) => B.some((ue) => ue.actor === k && ue.from <= H && H <= ue.to), [j, re] = Pe(!1), [J, u] = Pe(""), [G, fe] = Pe(""), [de, K] = Pe("no"), b = !!C && le === C, v = (k) => t.find((H) => H.id === k).name, P = Y < 560, A = Math.max(520, Y), c = (A - 20) / t.length, R = (k) => 10 + ve.indexOf(k) * c + c / 2, $ = 44, U = 64, o = U + l.length * $ + 30, se = (k) => x.findIndex((H) => H.i === k), O = (k) => {
    const H = x.map((ue, S) => ue.i === k ? S : -1).filter((ue) => ue !== -1);
    return H.length ? W === -1 ? "idle" : H.includes(W) ? "now" : H.some((ue) => ue < W) ? "done" : "later" : "other";
  }, M = (k) => l.map((H, ue) => k(H) ? ue : -1).filter((H) => H !== -1), ee = M((k) => !!k.loop), ge = M((k) => !!k.branch), X = (k, H, ue) => {
    if (!k.length) return null;
    const S = U + Math.min(...k) * $ - 8, q = U + (Math.max(...k) + 1) * $ - 10;
    return /* @__PURE__ */ a("g", { className: "sd-seq__frame", children: [
      /* @__PURE__ */ e("rect", { x: 8, y: S, width: A - 16, height: q - S, rx: "4" }),
      /* @__PURE__ */ e("path", { className: "sd-seq__ftag", d: `M8 ${S}h${H.length * 9 + 16}v14l-8 8H8z` }),
      /* @__PURE__ */ e("text", { className: "sd-seq__ftext", x: 14, y: S + 16, children: H }),
      /* @__PURE__ */ e("text", { className: "sd-seq__guard", x: H.length * 9 + 34, y: S + 16, children: ue })
    ] });
  }, _e = /* @__PURE__ */ e("ol", { className: "sd-seq__twin", children: x.map(({ m: k, i: H }, ue) => /* @__PURE__ */ a("li", { className: F(W === ue && "is-now"), children: [
    /* @__PURE__ */ a("strong", { children: [
      v(k.from),
      k.from === k.to ? "" : ` → ${v(k.to)}`
    ] }),
    ": ",
    k.label,
    k.reply ? " (reply)" : "",
    k.loop ? ` (${i})` : ""
  ] }, H)) }), E = d.find((k) => k.id === le), f = /* @__PURE__ */ a("div", { className: "sd-seq__twinv", children: [
    /* @__PURE__ */ e("p", { className: "sd-seq__twinnote", children: gs.phoneNote }),
    /* @__PURE__ */ a("div", { className: "sd-seq__twinhead", children: [
      /* @__PURE__ */ e("span", { className: "sd-seq__twint", children: (E == null ? void 0 : E.title) ?? s }),
      /* @__PURE__ */ e("span", { className: "sd-seq__twinstep", "aria-live": "polite", children: gs.stepOf(Math.max(1, W + 1), x.length) })
    ] }),
    /* @__PURE__ */ e("ol", { className: "sd-seq__twinlist", children: x.map(({ m: k, pass: H }, ue) => /* @__PURE__ */ a("li", { className: F(ue === W ? "is-now" : ue < W ? "is-done" : "is-later"), "aria-current": ue === W ? "step" : void 0, children: [
      /* @__PURE__ */ a("span", { className: "sd-seq__twinn", children: [
        ue + 1,
        "."
      ] }),
      /* @__PURE__ */ a("span", { className: "sd-seq__twinb", children: [
        /* @__PURE__ */ e("span", { className: "sd-seq__twinw", children: gs.who(v(k.from), k.from === k.to ? null : v(k.to), !!k.reply) }),
        /* @__PURE__ */ a("span", { children: [
          k.twin ?? k.label,
          H && m > 1 ? ` ${r(H, m)}` : ""
        ] })
      ] })
    ] }, ue)) })
  ] });
  if (Q && _ && !P) {
    const k = (Le) => {
      for (let xe = l.length - 1; xe >= 0; xe--) if (l[xe].branch === Le) return xe;
      return -1;
    }, H = d.map((Le) => k(Le.id)).filter((Le) => Le >= 0), ue = x.filter((Le, xe) => !H.includes(Le.i) && x.findIndex((Ce) => Ce.i === Le.i) === xe), S = t.length === 4 ? [79, 261, 449, 613] : t.map((Le, xe) => 79 + xe * 534 / Math.max(1, t.length - 1)), q = (Le) => S[ve.indexOf(Le)], ye = /* @__PURE__ */ new Map();
    let n = 88, V = 0, we = 0, ke = 0, Te = 0;
    const p = [];
    for (const Le of ue) {
      if (Le.m.loop) {
        p.length ? n += 38 : (V = Te ? Te + 17 : n, n = V + 38), ye.set(Le.i, n), p.push(Le.i), we = n + 17, Te = n;
        continue;
      }
      p.length && !ke ? n = we + 22 : Te && (n = Te + 36.5), Le.m.from === Le.m.to && (ke = n), ye.set(Le.i, n), Te = Le.m.from === Le.m.to ? n + 27 : n;
    }
    const me = (Te || n) + 10, te = H.map((Le, xe) => xe === 0 ? me + 50 : me + 50 + 23 + 46);
    H.forEach((Le, xe) => ye.set(Le, te[xe]));
    const Se = (te[te.length - 1] ?? me) + 21, qe = Math.max(478, Se + 8), L = l[((w = x[0]) == null ? void 0 : w.i) ?? 0], Oe = W >= 0 ? (be = x[W]) == null ? void 0 : be.m : void 0, Re = (Le) => ye.get(Le) ?? 0, Ee = L.to, je = Re(((he = x[0]) == null ? void 0 : he.i) ?? 0) - 7, ie = (te[te.length - 1] ?? 0) + 9, T = (Le) => Le.guard, pe = (Le) => {
      const xe = l[Le], Ce = Re(Le), Ve = O(Le), $e = xe.from === xe.to, He = q(xe.to) >= q(xe.from) ? 1 : -1, We = q(xe.from) + (xe.from === Ee ? 5 * He : 0), Ke = q(xe.to) - (xe.to === Ee ? 5 * He : 0), ra = $e ? `M${q(xe.from) + 5} ${Ce}h42v27h-35` : `M${We} ${Ce}H${Ke + (Ke > We ? -2 : 2)}`;
      return /* @__PURE__ */ a("g", { className: F("sd-seq__msg", `is-${Ve}`, xe.reply && "is-reply"), "data-msg": Le, children: [
        /* @__PURE__ */ e("path", { className: "sd-seq__line", d: ra, markerEnd: `url(#${ae}-${xe.reply ? "open" : "fill"})` }),
        /* @__PURE__ */ e("text", { className: "sd-seq__label", x: $e ? q(xe.from) + 54 : (We + Ke) / 2, y: $e ? Ce + 14 : Ce - 9, textAnchor: $e ? "start" : "middle", children: xe.label })
      ] }, Le);
    }, Be = i;
    return /* @__PURE__ */ e("section", { className: F("sd-seq", "sd-seqd", Z), "aria-labelledby": ae, children: /* @__PURE__ */ a("div", { className: "sd-seqd__cols", children: [
      /* @__PURE__ */ a("div", { className: "sd-seqd__main", children: [
        /* @__PURE__ */ a("div", { className: "sd-seqd__head", children: [
          /* @__PURE__ */ e("h2", { className: "sd-seqd__title", id: ae, children: s }),
          y && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Example exchange" })
        ] }),
        /* @__PURE__ */ e("div", { className: "sd-seqd__card", children: /* @__PURE__ */ a("svg", { width: "700", height: qe, viewBox: `0 0 700 ${qe}`, role: "img", "aria-label": `${s}. ${t.length} parts, ${x.length} messages in this branch. The steps are listed beside the diagram.`, children: [
          /* @__PURE__ */ a("defs", { children: [
            /* @__PURE__ */ e("marker", { id: `${ae}-fill`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "8", markerHeight: "8", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-seq__headfill", d: "M0 0L10 5L0 10z" }) }),
            /* @__PURE__ */ e("marker", { id: `${ae}-open`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "8", markerHeight: "8", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-seq__headopen", d: "M0 0L10 5L0 10" }) })
          ] }),
          t.map((Le, xe) => /* @__PURE__ */ a("g", { className: F("sd-seq__actor", Oe && Oe.from === Le.id && "is-from", (Oe ?? L).to === Le.id && "is-to"), children: [
            /* @__PURE__ */ e("line", { className: "sd-seq__life", x1: q(Le.id), x2: q(Le.id), y1: 53, y2: qe - 6 }),
            /* @__PURE__ */ e("rect", { x: q(Le.id) - 65, y: 11, width: 130, height: 42, rx: xe % 2 === 0 ? 21 : 8 }),
            /* @__PURE__ */ e("text", { className: "sd-seq__aname", x: q(Le.id), y: 37, textAnchor: "middle", children: Le.name })
          ] }, Le.id)),
          p.length > 0 && /* @__PURE__ */ a("g", { className: "sd-seq__frame", children: [
            /* @__PURE__ */ e("rect", { x: 227, y: V, width: 453, height: we - V, rx: "4" }),
            /* @__PURE__ */ e("path", { className: "sd-seq__ftag", d: `M227 ${V}h52v14l-8 8h-44z` }),
            /* @__PURE__ */ e("text", { className: "sd-seq__ftext", x: 233, y: V + 16, children: "loop" }),
            /* @__PURE__ */ e("text", { className: "sd-seq__guard", x: 289, y: V + 16, children: Be })
          ] }),
          H.length > 0 && /* @__PURE__ */ a("g", { className: "sd-seq__frame", children: [
            /* @__PURE__ */ e("rect", { x: 18, y: me, width: 300, height: Se - me, rx: "4" }),
            /* @__PURE__ */ e("path", { className: "sd-seq__ftag", d: `M18 ${me}h40v14l-8 8h-32z` }),
            /* @__PURE__ */ e("text", { className: "sd-seq__ftext", x: 25, y: me + 16, children: "alt" }),
            d.map((Le, xe) => /* @__PURE__ */ e("text", { className: "sd-seq__guard", x: xe === 0 ? 68 : 27, y: xe === 0 ? me + 16 : me + 50 + 23 + 12, children: T(Le) }, Le.id)),
            /* @__PURE__ */ e("line", { className: "sd-seqd__div", x1: 18, x2: 318, y1: me + 73, y2: me + 73 })
          ] }),
          /* @__PURE__ */ e("rect", { className: "sd-seq__act", x: q(Ee) - 5, y: je, width: 10, height: ie - je }),
          ue.map((Le) => pe(Le.i)),
          H.map((Le) => pe(Le))
        ] }) }),
        /* @__PURE__ */ a("div", { className: "sd-seqd__ctl", children: [
          /* @__PURE__ */ e(Ue, { variant: "primary", icon: /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "↓" }), onClick: () => z((Le) => Math.min(x.length - 1, Le + 1)), disabled: W >= x.length - 1, children: "Step: next message" }),
          /* @__PURE__ */ e(Ue, { variant: "secondary", className: "sd-btn--dashed", onClick: () => z((Le) => Math.max(I, Le - 1)), disabled: W <= I, children: "Back one" }),
          /* @__PURE__ */ e(Ue, { variant: "secondary", className: "sd-btn--dashed", onClick: () => z(I), disabled: W <= I, children: "Start again" })
        ] }),
        d.length > 1 && /* @__PURE__ */ e(ze, { label: "Follow", value: le, onChange: (Le) => {
          ce(Le), z(I);
        }, options: d.map((Le) => ({ value: Le.id, label: Le.guard.replace(/^\[|\]$/g, "").replace(/^./, (xe) => xe.toUpperCase()) })) })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-seqd__side", children: [
        /* @__PURE__ */ e("p", { className: "sd-seqd__kicker", children: "Text twin · phone width (390)" }),
        f
      ] })
    ] }) });
  }
  return /* @__PURE__ */ a("section", { className: F("sd-seq", _ && "has-twin", Z), "aria-labelledby": ae, children: [
    /* @__PURE__ */ a("div", { className: "sd-zones__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-zones__title", id: ae, children: s }),
      y && /* @__PURE__ */ e("p", { className: "sd-zones__note", children: "Example exchange." })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-seq__controls", children: [
      d.length > 1 && /* @__PURE__ */ e(ze, { label: "Follow", value: le, onChange: (k) => {
        ce(k), z(I);
      }, options: d.map((k) => ({ value: k.id, label: k.guard.replace(/^\[|\]$/g, "") })) }),
      /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: () => z((k) => Math.min(x.length - 1, k + 1)), disabled: W >= x.length - 1, children: "Step: next message" }),
      /* @__PURE__ */ e(Ue, { variant: "quiet", onClick: () => z((k) => Math.max(I, k - 1)), disabled: W <= I, children: "Back one" }),
      /* @__PURE__ */ e(Ue, { variant: "quiet", onClick: () => z(I), disabled: W <= I, children: "Start again" })
    ] }),
    !_ && /* @__PURE__ */ e("p", { className: "sd-seq__counter", role: "status", children: W < 0 ? `${x.length} steps. Press Step to walk them in order.` : `Step ${W + 1} of ${x.length}: ${v(x[W].m.from)}${x[W].m.from === x[W].m.to ? "" : ` → ${v(x[W].m.to)}`}, ${x[W].m.label}.` }),
    /* @__PURE__ */ a("div", { className: F(_ && "sd-seq__pair"), children: [
      /* @__PURE__ */ e("div", { ref: Ne, className: "sd-seq__plan", children: P ? _ ? f : _e : /* @__PURE__ */ a("svg", { width: A, height: o, role: "img", "aria-label": `${s}. ${t.length} parts, ${x.length} messages in this branch. The steps are listed under the diagram.`, children: [
        /* @__PURE__ */ a("defs", { children: [
          /* @__PURE__ */ e("marker", { id: `${ae}-fill`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "8", markerHeight: "8", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-seq__headfill", d: "M0 0L10 5L0 10z" }) }),
          /* @__PURE__ */ e("marker", { id: `${ae}-open`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "8", markerHeight: "8", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-seq__headopen", d: "M0 0L10 5L0 10" }) })
        ] }),
        X(ee, "loop", i),
        ge.length > 0 && X(ge, "alt", d.map((k) => k.guard).join("  ·  ")),
        t.map((k) => /* @__PURE__ */ a("g", { className: "sd-seq__actor", children: [
          /* @__PURE__ */ e("line", { className: "sd-seq__life", x1: R(k.id), x2: R(k.id), y1: 42, y2: o - 6 }),
          /* @__PURE__ */ e("rect", { x: R(k.id) - Math.min(c - 16, 120) / 2, y: 6, width: Math.min(c - 16, 120), height: 34, rx: "6" }),
          /* @__PURE__ */ e("text", { className: "sd-seq__aname", x: R(k.id), y: 28, textAnchor: "middle", children: k.name })
        ] }, k.id)),
        B.map((k) => /* @__PURE__ */ e("rect", { className: "sd-seq__act", "data-actor": k.actor, x: R(k.actor) - 5, y: U + k.from * $ + 10, width: 10, height: (k.to - k.from) * $ + 10 }, `${k.actor}-${k.from}`)),
        l.map((k, H) => {
          const ue = U + H * $ + 14, S = O(H), q = k.from === k.to, ye = R(k.to) >= R(k.from) ? 1 : -1, n = R(k.from) + (D(k.from, H) && !q ? 5 * ye : 0), V = R(k.to) - (D(k.to, H) && !q ? 5 * ye : 0), we = q ? `M${n + (D(k.from, H) ? 5 : 0)} ${ue - 6}h34v14h-${D(k.from, H) ? 27 : 32}` : `M${n} ${ue}H${V + (V > n ? -2 : 2)}`;
          return /* @__PURE__ */ a("g", { className: F("sd-seq__msg", `is-${S}`, k.reply && "is-reply"), "data-msg": H, children: [
            /* @__PURE__ */ e("path", { className: "sd-seq__line", d: we, markerEnd: `url(#${ae}-${k.reply ? "open" : "fill"})` }),
            /* @__PURE__ */ a("text", { className: "sd-seq__label", x: q ? n + 42 : (n + V) / 2, y: ue - 8, textAnchor: q ? "start" : "middle", children: [
              se(H) !== -1 ? `${se(H) + 1}. ` : "",
              k.label
            ] })
          ] }, H);
        })
      ] }) }),
      _ && !P && f
    ] }),
    b && /* @__PURE__ */ a("div", { className: "sd-seq__end", children: [
      /* @__PURE__ */ e("p", { className: "sd-seq__endline", children: "I could not find a source for that. You can point us to one." }),
      !j && de !== "yes" && /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: () => re(!0), children: Wa.suggestSource }),
      j && de !== "yes" && /* @__PURE__ */ a("form", { className: "sd-seq__form", "aria-label": Wa.suggestSource, onSubmit: (k) => {
        if (k.preventDefault(), !J.trim()) {
          K("error");
          return;
        }
        K("yes"), re(!1), h == null || h({ link: J.trim(), note: G.trim() });
      }, children: [
        /* @__PURE__ */ e(Ct, { label: "Link or title of the source", value: J, onChange: (k) => {
          u(k.target.value), de === "error" && K("no");
        }, error: de === "error" ? "The link is empty. Paste a link, or type the title of the report." : void 0 }),
        /* @__PURE__ */ e(St, { label: "What it shows (optional)", value: G, onChange: (k) => fe(k.target.value), rows: 2 }),
        /* @__PURE__ */ a("div", { className: "sd-seq__formrow", children: [
          /* @__PURE__ */ e(Ue, { type: "submit", variant: "primary", children: "Send the suggestion" }),
          /* @__PURE__ */ e(Ue, { variant: "quiet", onClick: () => {
            re(!1), K("no");
          }, children: "Keep it for later" })
        ] })
      ] }),
      de === "yes" && /* @__PURE__ */ e("p", { className: "sd-seq__sent", role: "status", children: "Sent. It joins the list of sources to check." })
    ] }),
    !P && !_ && /* @__PURE__ */ a("details", { className: "sd-astext", children: [
      /* @__PURE__ */ e("summary", { className: "sd-astext__summary", children: "The steps as text" }),
      /* @__PURE__ */ e("div", { className: "sd-astext__body", children: _e })
    ] })
  ] });
}
const mn = 300, un = 240;
function Wl({ rows: s, rowAria: t, small: l, className: i }) {
  const d = l ? 130 : mn, y = l ? 90 : un, N = `sd-cxb-h${Wt().replace(/:/g, "")}`;
  let C;
  return /* @__PURE__ */ e("ul", { className: F("sd-cxb", l && "is-small", i), children: s.map((h) => {
    const m = !l && h.group !== C ? h.group : void 0;
    C = h.group;
    const r = Math.min(h.share, 100) / 100 * d, g = Math.min(Math.max(h.share - 100, 0) / 100 * d, y);
    return /* @__PURE__ */ a("li", { className: "sd-cxb__item", children: [
      m && /* @__PURE__ */ e("span", { className: "sd-cxb__group", children: m }),
      /* @__PURE__ */ a("div", { className: "sd-cxb__row", role: "img", "aria-label": t(h), children: [
        /* @__PURE__ */ a("span", { className: "sd-cxb__label", "aria-hidden": "true", children: [
          /* @__PURE__ */ e("b", { children: h.label }),
          h.note && ` ${h.note}`
        ] }),
        /* @__PURE__ */ a("svg", { className: "sd-cxb__svg", width: d + y, height: "20", viewBox: `0 0 ${d + y} 20`, "aria-hidden": "true", children: [
          g > 0 && /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ a("pattern", { id: N, width: "6", height: "6", patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)", children: [
            /* @__PURE__ */ e("rect", { className: "sd-cxb__hbg", width: "6", height: "6" }),
            /* @__PURE__ */ e("line", { className: "sd-cxb__hl", x1: "0", y1: "0", x2: "0", y2: "6" })
          ] }) }),
          /* @__PURE__ */ e("rect", { className: "sd-cxb__whole", x: "0", y: "2", width: d, height: "16" }),
          /* @__PURE__ */ e("rect", { className: F("sd-cxb__taken", h.focus && "is-focus"), x: "0", y: "2", width: r.toFixed(1), height: "16" }),
          g > 0 && /* @__PURE__ */ e("rect", { className: "sd-cxb__over", x: d, y: "2", width: g.toFixed(1), height: "16", fill: `url(#${N})` })
        ] }),
        /* @__PURE__ */ a("span", { className: "sd-cxb__share", "aria-hidden": "true", children: [
          h.share.toFixed(1),
          "%"
        ] }),
        !l && h.text && /* @__PURE__ */ e("span", { className: "sd-cxb__text", "aria-hidden": "true", children: h.text })
      ] })
    ] }, h.id);
  }) });
}
const Ts = 520, vs = (s) => String(s).replace("-", "−"), pn = (s) => s.replace("<=", "≤").replace(">=", "≥"), Ot = (s) => `${pn(s.op)} ${vs(s.threshold)}${s.unit ?? ""} trips`, Bt = (s) => s.latest === null ? "Not measured" : `${s.prior != null ? `${vs(s.prior)}${s.unit ?? ""} → ` : ""}${vs(s.latest)}${s.unit ?? ""}`, _n = (s) => `${s.label}: ${Bt(s)}; ${Ot(s)}; ${s.status}`;
function Il({ rows: s, tripsLabel: t = Ot, rowAria: l = _n, className: i }) {
  return /* @__PURE__ */ e("div", { className: F("sd-fg", i), children: s.map((d) => {
    const y = (C) => Math.min(Math.max(C, 0), d.scale) / d.scale * Ts, N = /trip/i.test(d.status) && !/cannot/i.test(d.status);
    return /* @__PURE__ */ a("div", { className: "sd-fg__row", role: "img", "aria-label": l(d), children: [
      /* @__PURE__ */ a("div", { className: "sd-fg__name", "aria-hidden": "true", children: [
        /* @__PURE__ */ e("b", { children: d.label }),
        d.source && /* @__PURE__ */ e("span", { children: d.source }),
        /* @__PURE__ */ e("span", { className: "sd-fg__trips", children: t(d) })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-fg__track", "aria-hidden": "true", children: [
        /* @__PURE__ */ a("svg", { viewBox: `0 0 ${Ts} 36`, className: "sd-fg__svg", children: [
          /* @__PURE__ */ e("rect", { className: "sd-fg__axis", x: "0", y: "17", width: Ts, height: "2" }),
          d.latest === null && /* @__PURE__ */ e("rect", { className: "sd-fg__gap", x: y(d.scale * 0.04), y: "8", width: y(d.scale * 0.5), height: "20" }),
          d.latest !== null && d.prior != null && /* @__PURE__ */ e("line", { className: "sd-fg__move", x1: y(d.prior), x2: y(d.latest), y1: "18", y2: "18" }),
          /* @__PURE__ */ e("line", { className: "sd-fg__line", x1: y(d.threshold), x2: y(d.threshold), y1: "2", y2: "34" }),
          d.latest !== null && d.prior != null && /* @__PURE__ */ e("circle", { className: "sd-fg__prior", cx: y(d.prior), cy: "18", r: "6" }),
          d.latest !== null && /* @__PURE__ */ e("circle", { className: "sd-fg__dot", cx: y(d.latest), cy: "18", r: "7" })
        ] }),
        /* @__PURE__ */ a("div", { className: "sd-fg__ticks", children: [
          /* @__PURE__ */ e("span", { children: "0" }),
          /* @__PURE__ */ e("span", { children: `${vs(d.scale)}${d.unit ?? ""}` })
        ] })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-fg__val", "aria-hidden": "true", children: [
        /* @__PURE__ */ e("span", { children: Bt(d) }),
        /* @__PURE__ */ e("b", { className: N ? "is-trip" : d.latest === null ? "is-gap" : void 0, children: d.status })
      ] })
    ] }, d.id);
  }) });
}
const gn = ["public", "company", "reading", "illustrative"];
function Dl({ areas: s, findings: t, kinds: l = gn, label: i, headingLevel: d = 3, className: y }) {
  const N = ia(void 0, "evm");
  for (const C of t) {
    if (!s.some((h) => h.id === C.area)) throw new Js("EvidenceKindMatrix", `a finding sits in an unknown area "${C.area}".`);
    if (!l.includes(C.kind)) throw new Js("EvidenceKindMatrix", `a finding's kind "${C.kind}" has no column.`);
  }
  return /* @__PURE__ */ a("div", { className: F("sd-evm", y), role: "group", "aria-labelledby": `${N}-l`, children: [
    /* @__PURE__ */ a("p", { className: "sd-evm__note", id: `${N}-l`, children: [
      /* @__PURE__ */ a("span", { className: "sd-vh", children: [
        i,
        ". "
      ] }),
      ts.notRanked
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-evm__grid", children: [
      /* @__PURE__ */ a("div", { className: "sd-evm__line sd-evm__line--head", "aria-hidden": "true", children: [
        /* @__PURE__ */ e("span", { className: "sd-evm__hd", children: ts.area }),
        l.map((C) => /* @__PURE__ */ a("span", { className: "sd-evm__hd", children: [
          /* @__PURE__ */ e(Fe, { kind: C }),
          /* @__PURE__ */ e("span", { className: "sd-evm__count", children: ts.findings(t.filter((h) => h.kind === C).length) })
        ] }, C))
      ] }),
      s.map((C) => {
        const h = t.filter((r) => r.area === C.id), m = `${N}-${C.id}`;
        return /* @__PURE__ */ a("section", { className: "sd-evm__line", "aria-labelledby": m, children: [
          /* @__PURE__ */ a("div", { className: "sd-evm__area", children: [
            It(`h${d}`, { className: "sd-evm__name", id: m }, C.name),
            /* @__PURE__ */ e("span", { className: "sd-evm__count", children: ts.findings(h.length) })
          ] }),
          l.map((r) => {
            const g = h.filter((_) => _.kind === r);
            return /* @__PURE__ */ a("div", { className: F("sd-evm__cell", !g.length && "is-empty"), children: [
              /* @__PURE__ */ e("span", { className: "sd-evm__kind", children: /* @__PURE__ */ e(Fe, { kind: r }) }),
              g.length ? /* @__PURE__ */ e("ul", { className: "sd-evm__items", children: g.map((_, Q) => /* @__PURE__ */ a("li", { className: "sd-evm__item", children: [
                /* @__PURE__ */ a("a", { className: "sd-evm__link", href: _.href, children: [
                  _.n !== void 0 && /* @__PURE__ */ a(Me, { children: [
                    _.n,
                    " · "
                  ] }),
                  _.title
                ] }),
                _.figure !== void 0 && /* @__PURE__ */ e("span", { className: "sd-evm__fig", children: _.figure }),
                _.note && /* @__PURE__ */ e("span", { className: "sd-evm__small", children: _.note })
              ] }, Q)) }) : /* @__PURE__ */ e("span", { className: "sd-evm__small", children: ts.none })
            ] }, r);
          })
        ] }, C.id);
      })
    ] })
  ] });
}
function $s(s, t, l = 2, i = 2) {
  return `${t >= i ? "t" : "b"}${s >= l ? "r" : "l"}`;
}
function fn(s, t, l) {
  return s.filter((i) => $s(i.x[t.axis], i.y, t.sx, t.sy) !== $s(i.x[l.axis], i.y, l.sx, l.sy)).length;
}
const it = [1, 2, 3];
function zl({ title: s, subtitle: t, xAxes: l, yAxis: i, items: d, example: y = !0, exampleLabel: N, exampleNote: C, axisLabels: h, idleText: m, movableSplit: r = !0, drawn: g, className: _ }) {
  l.length || Ae("TwoByTwo", "no axis across the bottom.");
  for (const c of [...l, i]) c.steps.length !== 4 && Ae("TwoByTwo", `"${c.name}" has ${c.steps.length} steps. Use four named steps, so the split has a side to fall on.`);
  for (const c of d) {
    (!Number.isInteger(c.y) || c.y < 0 || c.y > 3) && Ae("TwoByTwo", `"${c.short}" sits at step ${c.y} on ${i.name}; steps run 0 to 3.`);
    for (const R of l) {
      const $ = c.x[R.id];
      $ === void 0 && Ae("TwoByTwo", `"${c.short}" has no step on ${R.name}. Place every item on every bottom axis, or the swap would hide it.`), (!Number.isInteger($) || $ < 0 || $ > 3) && Ae("TwoByTwo", `"${c.short}" sits at step ${$} on ${R.name}; steps run 0 to 3.`);
    }
  }
  const Q = ia(void 0, "quad"), [Z, ve] = ma(720), ae = ve < 600, [Ne, Y] = Pe(l[0].id), [le, ce] = Pe(2), [W, z] = Pe(2), [I, oe] = Pe(null), x = l.find((c) => c.id === Ne) ?? l[0], B = { axis: l[0].id, sx: 2, sy: 2 }, D = { axis: x.id, sx: le, sy: W }, j = (c) => $s(c.x[x.id], c.y, le, W), re = (c) => $s(c.x[B.axis], c.y, 2, 2), J = fn(d, B, D), u = x.id === B.axis && le === 2 && W === 2, G = y ? " · example" : "", fe = (c) => `between steps ${c} and ${c + 1}`, de = I !== null ? (() => {
    const c = d[I];
    return /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ a("p", { className: "sd-quad__kicker", children: [
        c.short,
        G
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-quad__rtitle", children: x.quadrants[j(c)] }),
      /* @__PURE__ */ a("p", { className: "sd-quad__rtext", children: [
        c.title,
        ". ",
        x.name,
        ": ",
        x.steps[c.x[x.id]].toLowerCase(),
        "; ",
        i.name.toLowerCase(),
        ": ",
        i.steps[c.y].toLowerCase(),
        ".",
        j(c) !== re(c) ? ` Moved from “${l[0].quadrants[re(c)]}”.` : ""
      ] })
    ] });
  })() : u ? /* @__PURE__ */ a(Me, { children: [
    /* @__PURE__ */ e("p", { className: "sd-quad__kicker", children: "Nothing picked" }),
    /* @__PURE__ */ e("p", { className: "sd-quad__rtitle", children: "Pick an item" }),
    /* @__PURE__ */ e("p", { className: "sd-quad__rtext", children: m ?? "Each item is a button. Then move a split or swap the bottom axis to see how many move." })
  ] }) : /* @__PURE__ */ a(Me, { children: [
    /* @__PURE__ */ a("p", { className: "sd-quad__kicker", children: [
      "Changed from the opening view",
      G
    ] }),
    /* @__PURE__ */ a("p", { className: "sd-quad__rtitle", children: [
      J,
      " of ",
      d.length,
      " items changed quadrant"
    ] }),
    /* @__PURE__ */ a("p", { className: "sd-quad__rtext", children: [
      "Dashed outlines show where they sat with ",
      l[0].name.toLowerCase(),
      " across and both splits ",
      fe(2),
      "."
    ] })
  ] }), K = ["tr", "tl", "br", "bl"], b = /* @__PURE__ */ a("div", { className: "sd-quad__list", children: [
    /* @__PURE__ */ a("p", { className: "sd-quad__ltitle", children: [
      "By quadrant · ",
      x.name.toLowerCase(),
      " across"
    ] }),
    K.map((c) => {
      const R = d.filter(($) => j($) === c);
      return /* @__PURE__ */ a("div", { className: "sd-quad__lgroup", children: [
        /* @__PURE__ */ e("p", { className: "sd-quad__lq", children: x.quadrants[c] }),
        /* @__PURE__ */ e("p", { className: "sd-quad__litems", children: R.length ? R.map(($) => $.short).join(" · ") : "None yet" })
      ] }, c);
    })
  ] }), v = g && !ae ? g : void 0, P = [3, 2, 1, 0], A = /* @__PURE__ */ e("div", { className: F("sd-quad__frame", ae && "is-scroll"), tabIndex: ae ? 0 : void 0, role: ae ? "region" : void 0, "aria-label": ae ? `${s}: the grid. Scroll sideways to see all of it.` : void 0, children: /* @__PURE__ */ a("div", { className: F("sd-quad__grid", `sd-quad__grid--x${le}`), children: [
    /* @__PURE__ */ a("span", { className: "sd-quad__yname", children: [
      i.name,
      " ↑"
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-quad__qname sd-quad__qname--tl", children: x.quadrants.tl }),
    /* @__PURE__ */ e("span", { className: "sd-quad__qname sd-quad__qname--tr", children: x.quadrants.tr }),
    P.map((c) => /* @__PURE__ */ a("div", { className: "sd-quad__row", children: [
      /* @__PURE__ */ e("span", { className: "sd-quad__ystep", children: i.steps[c] }),
      [0, 1, 2, 3].map((R) => {
        const $ = d.map((o, se) => ({ it: o, i: se })).filter(({ it: o }) => o.x[x.id] === R && o.y === c), U = u ? [] : d.map((o, se) => ({ it: o, i: se })).filter(({ it: o }) => o.x[B.axis] === R && o.y === c && re(o) !== j(o));
        return /* @__PURE__ */ a("div", { className: F("sd-quad__cell", R === le - 1 && "is-xsplit", c === W && "is-ysplit"), children: [
          $.map(({ it: o, i: se }) => /* @__PURE__ */ e(
            "button",
            {
              type: "button",
              className: F("sd-quad__chip", !u && j(o) !== re(o) && "is-moved"),
              "aria-pressed": I === se,
              "data-item": se,
              onClick: () => oe(I === se ? null : se),
              "aria-label": `${o.short}${G}. ${x.name}: ${x.steps[R]}. ${i.name}: ${i.steps[c]}. Quadrant: ${x.quadrants[j(o)]}${!u && j(o) !== re(o) ? ". Moved from the opening view" : ""}.`,
              children: o.short
            },
            se
          )),
          U.map(({ it: o, i: se }) => /* @__PURE__ */ e("span", { className: "sd-quad__ghost", "aria-hidden": "true", children: o.short }, `g${se}`))
        ] }, R);
      })
    ] }, c)),
    /* @__PURE__ */ e("span", { className: "sd-quad__qname sd-quad__qname--bl", children: x.quadrants.bl }),
    /* @__PURE__ */ e("span", { className: "sd-quad__qname sd-quad__qname--br", children: x.quadrants.br }),
    /* @__PURE__ */ e("div", { className: "sd-quad__xsteps", children: x.steps.map((c) => /* @__PURE__ */ e("span", { children: c }, c)) }),
    /* @__PURE__ */ a("p", { className: "sd-quad__xends", children: [
      /* @__PURE__ */ e("span", { children: x.low }),
      /* @__PURE__ */ e("span", { children: x.high })
    ] })
  ] }) });
  return /* @__PURE__ */ a("section", { className: F("sd-quad", v && "is-drawn", _), "aria-labelledby": Q, ref: Z, children: [
    /* @__PURE__ */ a("div", { className: F("sd-venn__head", v && "sd-vh"), children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: Q, children: s }),
      t && /* @__PURE__ */ e("p", { className: "sd-chart__sub", children: t }),
      y && !v && /* @__PURE__ */ a("span", { className: "sd-quad__extag", children: [
        /* @__PURE__ */ e(Fe, { kind: "illustrative", children: N }),
        C && /* @__PURE__ */ e("span", { className: "sd-quad__exnote", children: C })
      ] })
    ] }),
    v ? /* @__PURE__ */ a("div", { className: "sd-quad__body", children: [
      /* @__PURE__ */ a("div", { className: "sd-quad__main", children: [
        /* @__PURE__ */ a("div", { className: "sd-quad__bar", children: [
          l.length > 1 && /* @__PURE__ */ e(ze, { label: "Across the bottom", value: Ne, onChange: (c) => {
            Y(c);
          }, options: l.map((c) => ({ value: c.id, label: (h == null ? void 0 : h[c.id]) ?? c.name })) }),
          /* @__PURE__ */ e("span", { className: "sd-quad__an", children: v.anatomy })
        ] }),
        A
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-quad__side", children: [
        /* @__PURE__ */ e("div", { className: "sd-quad__readout", "aria-live": "polite", children: de }),
        y && /* @__PURE__ */ a("span", { className: "sd-quad__extag", children: [
          /* @__PURE__ */ e(Fe, { kind: "illustrative", children: N }),
          C && /* @__PURE__ */ e("span", { className: "sd-quad__exnote", children: C })
        ] }),
        /* @__PURE__ */ e("span", { className: "sd-quad__an sd-quad__listlab", children: v.listLabel }),
        b,
        /* @__PURE__ */ a("div", { className: "sd-quad__hides", children: [
          /* @__PURE__ */ e("p", { className: "sd-quad__ltitle", children: "What a 2×2 hides" }),
          /* @__PURE__ */ a("ul", { children: [
            /* @__PURE__ */ e("li", { children: "Distance: an item one step from the split looks the same as one far inside." }),
            /* @__PURE__ */ e("li", { children: "A third factor. Swap one axis and most items move." }),
            /* @__PURE__ */ e("li", { children: "The split itself, which is our choice, not a finding." })
          ] })
        ] })
      ] })
    ] }) : /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ a("div", { className: "sd-chart__controls", children: [
        l.length > 1 && /* @__PURE__ */ e(ze, { label: "Across the bottom", value: Ne, onChange: (c) => {
          Y(c);
        }, options: l.map((c) => ({ value: c.id, label: (h == null ? void 0 : h[c.id]) ?? c.name })) }),
        r && /* @__PURE__ */ e(ze, { label: "Bottom split", value: String(le), onChange: (c) => ce(Number(c)), options: it.map((c) => ({ value: String(c), label: `${c} | ${c + 1}` })) }),
        r && /* @__PURE__ */ e(ze, { label: "Side split", value: String(W), onChange: (c) => z(Number(c)), options: it.map((c) => ({ value: String(c), label: `${c} | ${c + 1}` })) })
      ] }),
      r && /* @__PURE__ */ a("p", { className: "sd-chart__note", "aria-live": "polite", children: [
        "The split sits ",
        fe(le),
        " across and ",
        fe(W),
        " up the side; we chose it. ",
        u ? "This is the opening view." : `${J} of ${d.length} items changed quadrant against the opening view.`
      ] }),
      /* @__PURE__ */ a("div", { className: F("sd-quad__body", ae && "is-phone"), children: [
        ae && b,
        A,
        /* @__PURE__ */ a("div", { className: "sd-quad__side", children: [
          /* @__PURE__ */ e("div", { className: "sd-quad__readout", "aria-live": "polite", children: de }),
          !ae && b,
          /* @__PURE__ */ a("div", { className: "sd-quad__hides", children: [
            /* @__PURE__ */ e("p", { className: "sd-quad__ltitle", children: "What a 2×2 hides" }),
            /* @__PURE__ */ a("ul", { children: [
              /* @__PURE__ */ e("li", { children: "Distance: an item one step from the split looks the same as one far inside." }),
              /* @__PURE__ */ e("li", { children: "A third factor. Swap one axis and most items move." }),
              /* @__PURE__ */ e("li", { children: "The split itself, which is our choice, not a finding." })
            ] })
          ] })
        ] })
      ] })
    ] })
  ] });
}
function bn(s, t, l) {
  const i = [];
  for (const d of t) {
    const y = l.filter((N) => N.col === d);
    for (let N = 0; N < y.length; N++) for (let C = N + 1; C < y.length; C++)
      i.push({ a: y[N].row, b: y[C].row, idea: d, sourced: y[N].status === "sourced" && y[C].status === "sourced" });
  }
  return i.filter((d) => s.includes(d.a) && s.includes(d.b));
}
function xn(s, t) {
  return t.reduce((l, i) => l + Math.abs(s.indexOf(i.a) - s.indexOf(i.b)), 0);
}
function jl({ title: s, items: t, ideas: l, links: i, example: d = !0, kickerReadout: y, titles: N, keyLabels: C = ["Our reading, dashed", "Both links sourced, solid", "Two shared ideas: two thin arcs"], thickPairs: h = !1, boardLayout: m, className: r }) {
  for (const $ of i) (!t.includes($.row) || !l.includes($.col)) && Ae("ArcDiagram", `the link ${$.row} → ${$.col} names an item or idea that is not drawn.`);
  const g = ia(void 0, "arc"), [_, Q] = Pe("idea"), [Z, ve] = Pe(null), ae = bn(t, l, i), Ne = ($) => [$.a, $.b].sort().join("|"), Y = h ? [...new Set(ae.map(Ne))].map(($) => {
    const U = ae.filter((o) => Ne(o) === $);
    return { ...U[0], idea: U.map((o) => o.idea).join(", "), sourced: U.every((o) => o.sourced), ideasShared: U.length };
  }) : ae.map(($) => ({ ...$, ideasShared: 1 })), le = ($) => new Set(Y.filter((U) => U.a === $ || U.b === $).map((U) => U.a === $ ? U.b : U.a)).size, ce = {
    idea: t,
    az: [...t].sort(($, U) => $.localeCompare(U)),
    links: [...t].sort(($, U) => le(U) - le($) || t.indexOf($) - t.indexOf(U))
  }, W = ce[_], z = m ? 58 : 46, I = m ? 45 : 23, oe = m ? 267 : 12, x = ($) => I + W.indexOf($) * z, B = Z ? Y.filter(($) => $.a === Z || $.b === Z) : Y, D = ($) => [$.a, $.b].sort().join("|"), j = /* @__PURE__ */ new Map(), re = B.map(($) => {
    const U = D($), o = j.get(U) ?? 0;
    j.set(U, o + 1);
    const se = x($.a), O = x($.b), ee = Math.abs(O - se) / 2 + o * 10;
    return { ...$, d: `M${oe} ${Math.min(se, O)}C${oe + ee * 1.33} ${Math.min(se, O)} ${oe + ee * 1.33} ${Math.max(se, O)} ${oe} ${Math.max(se, O)}`, n: o };
  }), J = Math.max(1, ...Y.map(($) => Math.abs(W.indexOf($.a) - W.indexOf($.b)))), u = oe + J * z / 2 * 1.05 + 40, G = t.length * z, fe = ($) => xn(ce[$], Y), de = Math.max(1, ...["idea", "az", "links"].map(fe)), K = h ? Y.filter(($) => $.ideasShared > 1).length : new Set(Y.map(D).filter(($, U, o) => o.indexOf($) !== U)).size, b = Z ? `${Z} shares ideas with ${le(Z)} ${le(Z) === 1 ? "finding" : "findings"}: ${B.map(($) => `${$.a === Z ? $.b : $.a} (${$.idea})`).join("; ")}.` : `${t.length} findings, ${Y.length} arcs. ${K ? `${K} ${K === 1 ? "pair shares" : "pairs share"} two ideas, drawn as ${h ? "one thicker arc" : "two thin arcs"}.` : ""} Pick a finding to keep only its arcs.`, v = y ? /* @__PURE__ */ a("div", { className: "sd-icicle__ro sd-arc__ro", "aria-live": "polite", children: [
    /* @__PURE__ */ e("span", { className: "sd-icicle__rok", children: Z ? za.findingKicker(le(Z)) : za.nothingPicked }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__roh", children: Z ? (N == null ? void 0 : N[Z]) ?? Z : za.head(t.length, Y.length) }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__rol", children: Z ? za.linkedTo(W.filter(($) => $ !== Z && B.some((U) => U.a === $ || U.b === $))) : za.pickHint(K) })
  ] }) : /* @__PURE__ */ e("p", { className: "sd-matrix__readout", "aria-live": "polite", children: b }), P = /* @__PURE__ */ a("div", { className: "sd-arc__meter", children: [
    /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: "Arc reach by sort" }),
    /* @__PURE__ */ e("ul", { children: ["idea", "az", "links"].map(($) => /* @__PURE__ */ a("li", { className: F(_ === $ && "is-on"), children: [
      /* @__PURE__ */ e("span", { children: $ === "idea" ? "By idea" : $ === "az" ? "A to Z" : "By links" }),
      /* @__PURE__ */ e("svg", { width: 110, height: 12, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-arc__bar", x: 0, y: 2, width: Math.max(1, 110 * fe($) / de), height: 8 }) }),
      /* @__PURE__ */ e("strong", { children: fe($) })
    ] }, $)) }),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Rows spanned by all arcs together. Shorter reach means fewer long, crossing arcs." })
  ] }), A = /* @__PURE__ */ a("div", { className: "sd-arc__twin", children: [
    /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: "Each idea and the findings it joins" }),
    /* @__PURE__ */ e("ul", { children: l.map(($) => /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("strong", { children: $ }),
      " joins ",
      i.filter((U) => U.col === $).map((U) => U.row).join("; ") || "no findings yet"
    ] }, $)) })
  ] }), c = /* @__PURE__ */ a("ul", { className: "sd-matrix__key", "aria-label": "Key", children: [
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("svg", { width: 34, height: 16, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-arc__arc is-reading", d: "M3 14A14 14 0 0 1 31 14" }) }),
      C[0]
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("svg", { width: 34, height: 16, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-arc__arc is-sourced", d: "M3 14A14 14 0 0 1 31 14" }) }),
      C[1]
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("svg", { width: 34, height: 16, "aria-hidden": "true", focusable: "false", children: h ? /* @__PURE__ */ e("path", { className: "sd-arc__arc is-reading is-thick", d: "M3 14A14 14 0 0 1 31 14" }) : /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e("path", { className: "sd-arc__arc is-reading", d: "M3 14A14 14 0 0 1 31 14" }),
        /* @__PURE__ */ e("path", { className: "sd-arc__arc is-reading", d: "M1 14A16 12 0 0 1 33 14" })
      ] }) }),
      C[2]
    ] })
  ] }), R = /* @__PURE__ */ a("div", { className: "sd-arc__plot", children: [
    /* @__PURE__ */ e("ol", { className: "sd-arc__items", children: W.map(($) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ a("button", { type: "button", className: "sd-arc__item", "aria-pressed": Z === $, onClick: () => ve(Z === $ ? null : $), children: [
      /* @__PURE__ */ e("span", { className: "sd-arc__name", children: $ }),
      /* @__PURE__ */ a("span", { className: "sd-arc__count", children: [
        "shares ideas with ",
        le($)
      ] })
    ] }) }, $)) }),
    /* @__PURE__ */ a("svg", { className: "sd-arc__svg", width: m ? "100%" : u, height: m ? "100%" : G, "aria-hidden": "true", focusable: "false", children: [
      m && /* @__PURE__ */ e("line", { className: "sd-arc__axis", x1: oe, x2: oe, y1: I, y2: x(W[W.length - 1]) }),
      re.map(($, U) => /* @__PURE__ */ e("path", { className: F("sd-arc__arc", $.sourced ? "is-sourced" : "is-reading", $.ideasShared > 1 && "is-thick", Z && "is-sel"), d: $.d, "data-pair": D($), "data-idea": $.idea }, U)),
      W.map(($) => /* @__PURE__ */ e("circle", { className: F("sd-arc__dot", Z === $ && "is-on"), cx: oe, cy: x($), r: m ? 10 : 7 }, $))
    ] })
  ] });
  return m ? /* @__PURE__ */ a("section", { className: F("sd-arc sd-arc--board", r), "aria-labelledby": g, children: [
    /* @__PURE__ */ e("h2", { className: "sd-vh", id: g, children: s }),
    /* @__PURE__ */ a("div", { className: "sd-arc__bgrid", children: [
      /* @__PURE__ */ a("div", { className: "sd-arc__bmain", children: [
        /* @__PURE__ */ a("div", { className: "sd-arc__tool", children: [
          /* @__PURE__ */ a("div", { className: "sd-arc__sorts", children: [
            /* @__PURE__ */ e(ze, { label: "Sort", value: _, onChange: ($) => Q($), options: [{ value: "idea", label: "By idea" }, { value: "az", label: "A to Z" }, { value: "links", label: "By links" }] }),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-arc__all", onClick: () => ve(null), disabled: !Z, children: "Show all arcs" })
          ] }),
          d && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Example" })
        ] }),
        R,
        c
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-arc__bside", children: [
        /* @__PURE__ */ a("div", { className: "sd-arc__btop", children: [
          v,
          P
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: za.twinLab }),
        /* @__PURE__ */ a("div", { className: "sd-arc__twincard", children: [
          /* @__PURE__ */ a("div", { className: "sd-pack__twinhead", children: [
            /* @__PURE__ */ e("span", { className: "sd-pack__twint", children: za.twinHead }),
            d && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: za.example })
          ] }),
          /* @__PURE__ */ e("ul", { children: l.map(($) => /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("strong", { children: $ }),
            /* @__PURE__ */ a("span", { children: [
              /* @__PURE__ */ e("svg", { width: 22, height: 12, viewBox: "0 0 22 12", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-arc__arc is-sourced", d: "M2 11A9 9 0 0 1 20 11" }) }),
              "joins ",
              i.filter((U) => U.col === $).map((U) => U.row).join("; ") || "no findings yet"
            ] })
          ] }, $)) })
        ] })
      ] })
    ] })
  ] }) : /* @__PURE__ */ a("section", { className: F("sd-arc", r), "aria-labelledby": g, children: [
    /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: g, children: s }),
      d && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Example links" })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-chart__controls", children: [
      /* @__PURE__ */ e(ze, { label: "Sort", value: _, onChange: ($) => Q($), options: [{ value: "idea", label: "By idea" }, { value: "az", label: "A to Z" }, { value: "links", label: "By links" }] }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-arc__all", onClick: () => ve(null), disabled: !Z, children: "Show all arcs" })
    ] }),
    v,
    /* @__PURE__ */ a("div", { className: "sd-arc__body", children: [
      R,
      /* @__PURE__ */ a("div", { className: "sd-arc__side", children: [
        P,
        A
      ] })
    ] }),
    c
  ] });
}
const ls = (s, t) => {
  const l = (s.length - 1) * t, i = Math.floor(l), d = Math.ceil(l);
  return s[i] + (s[d] - s[i]) * (l - i);
};
function Va(s) {
  const t = [...s].sort((C, h) => C - h), l = ls(t, 0.25), i = ls(t, 0.75), d = i - l, y = t.filter((C) => C >= l - 1.5 * d && C <= i + 1.5 * d);
  let N = null;
  for (let C = 1; C < y.length; C++) (!N || y[C] - y[C - 1] > N[1] - N[0]) && (N = [y[C - 1], y[C]]);
  return { n: t.length, q1: l, median: ls(t, 0.5), q3: i, lo: y[0] ?? t[0], hi: y[y.length - 1] ?? t[t.length - 1], outliers: t.filter((C) => !y.includes(C)), gap: N && d > 0 && (N[1] - N[0] > d || N[1] - N[0] > d / 4 && ls(t, 0.5) > N[0] && ls(t, 0.5) < N[1]) ? N : null };
}
function Kl(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, groups: r, unit: g, axisLabel: _, min: Q, max: Z, skipZero: ve, item: ae, digits: Ne = 1, tags: Y, textToggle: le, hideToggle: ce, pickNames: W, partNames: z, drawn: I } = s;
  r.length || Ae("BoxPlot", "no groups to draw.");
  for (const q of r)
    q.values.length < 5 && Ae("BoxPlot", `"${q.label}" has ${q.values.length} values; a box needs at least 5. Show the values as dots instead.`), q.values.forEach((ye, n) => {
      Xe("BoxPlot", ye, `${q.label} value ${n + 1}`), Ra("BoxPlot", ye, Q, Z, `${q.label} value ${n + 1}`);
    });
  const [oe, x] = Pe(s.view ?? "box"), [B, D] = Pe(!0), [j, re] = Pe(!1), [J, u] = Pe(!1), { tid: G, rid: fe, plotRef: de, width: K, mode: b, pick: v } = ua(r.length, h, 640, "box"), P = r.map((q) => Va(q.values)), A = (q) => ea(q, "international", Ne), c = K < 520, R = c ? 0 : Math.min(160, Math.max(...r.map((q) => q.label.length)) * 7.5 + 16), $ = R + 8, U = Ie([Q, Z], [$, K - 14]), o = c ? 96 : 76, se = 10, O = se + r.length * o, M = O + 60, ee = ba(Q, Z, c ? 3 : 5).filter((q) => q <= Z), ge = (q) => se + q * o + (c ? 52 : o / 2), X = (q) => Math.max(1e-4, 1.06 * Math.sqrt(Math.max(1e-9, ((q.q3 - q.q1) / 1.34) ** 2)) * q.n ** -0.2), _e = (q, ye, n) => {
    const V = X(ye), we = Array.from({ length: 60 }, (Se, qe) => Q + (Z - Q) * qe / 59), ke = we.map((Se) => q.reduce((qe, L) => qe + Math.exp(-0.5 * ((Se - L) / V) ** 2), 0)), Te = Math.max(...ke) || 1, p = o * 0.32, me = we.map((Se, qe) => `${qe ? "L" : "M"}${U(Se)} ${n - ke[qe] / Te * p}`).join(""), te = [...we].reverse().map((Se, qe) => `L${U(Se)} ${n + ke[59 - qe] / Te * p}`).join("");
    return `${me}${te}Z`;
  }, E = (q) => `${A(q)}${g === "%" ? "%" : ` ${g}`}`, f = (q) => !!q.gap && (!ce || J || q.gap[1] - q.gap[0] > q.q3 - q.q1), ne = (q) => {
    const ye = r[q], n = P[q];
    return ha.sumLine(ye.label, n.n, ae[1], E(Math.min(...ye.values)), E(n.q1), E(n.median), E(n.q3), E(Math.max(...ye.values)), E(n.lo), E(n.hi), n.outliers.map(E), n.gap ? [E(n.gap[0]), E(n.gap[1])] : null);
  }, w = /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
    "Quartiles use straight-line interpolation between sorted values. Whiskers reach the furthest ",
    ae[0],
    " within 1.5 box-lengths of the box; anything beyond is ",
    le ? "drawn as " : "",
    "an outlier ring.",
    oe === "violin" && !le ? ` Violin smoothing width: ${P.map((q, ye) => `${r[ye].label} ${A(X(q))}`).join(", ")} (a wider one can fill a real gap).` : ""
  ] }), be = (q) => (q * 37 % 11 - 5) * 2.2, he = v.active === null ? null : v.active, k = (q) => {
    const ye = P[q];
    return {
      value: `Median ${A(ye.median)}${g === "%" ? "%" : ` ${g}`}`,
      label: `${r[q].label} · ${ye.n} ${ae[1]} · middle half ${A(ye.q1)} to ${A(ye.q3)}`,
      status: d ? "illustrative" : i,
      statusText: d ? "Example data" : void 0,
      extra: `${ye.outliers.length ? `${ye.outliers.length} beyond the whiskers. ` : ""}${ye.gap ? `No ${ae[1]} between ${A(ye.gap[0])} and ${A(ye.gap[1])}.` : ""}`
    };
  }, H = P.some((q) => q.gap) ? /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
    /* @__PURE__ */ e("strong", { children: "What a box does not show." }),
    " ",
    P.map((q, ye) => q.gap ? `${r[ye].label} has no ${ae[1]} between ${A(q.gap[0])} and ${A(q.gap[1])}${q.median > q.gap[0] && q.median < q.gap[1] ? ", and its median falls in that gap" : ", a gap wider than its box"}; ${f(q) ? "the hatch marks it" : `${ha.showHidden} marks it`}.` : "").filter(Boolean).join(" "),
    " Keep the dots on, or switch view, before you describe a group."
  ] }) : null, ue = (q) => 4 + (q - Q) / (Z - Q) * 348, S = I ? /* @__PURE__ */ a("div", { className: "sd-boxplot__phone", children: [
    /* @__PURE__ */ a("span", { className: "sd-chart__dlabel", children: [
      { box: "Box", violin: "Violin", strip: "Strip" }[oe],
      " · efficiency ",
      g,
      " (example)"
    ] }),
    r.map((q, ye) => {
      const n = P[ye];
      return /* @__PURE__ */ a("div", { className: "sd-boxplot__prow", children: [
        /* @__PURE__ */ e("span", { className: "sd-boxplot__pname", children: `${q.label} · ${n.n} ${ae[1]}` }),
        /* @__PURE__ */ a("svg", { width: "356", height: "56", viewBox: "0 0 356 56", focusable: "false", children: [
          /* @__PURE__ */ e("path", { className: "sd-boxplot__whisker", d: `M${ue(n.lo)} 28H${ue(n.q1)}M${ue(n.q3)} 28H${ue(n.hi)}M${ue(n.lo)} 20V36M${ue(n.hi)} 20V36` }),
          /* @__PURE__ */ e("rect", { className: "sd-boxplot__box", x: ue(n.q1), y: 16, width: Math.max(1, ue(n.q3) - ue(n.q1)), height: 24 }),
          /* @__PURE__ */ e("line", { className: "sd-boxplot__median", x1: ue(n.median), x2: ue(n.median), y1: 16, y2: 40 }),
          n.outliers.map((V, we) => /* @__PURE__ */ e("circle", { className: "sd-scatter__ring", cx: ue(V), cy: 28, r: 5 }, we)),
          (B || oe === "strip") && q.values.map((V, we) => /* @__PURE__ */ e("circle", { className: "sd-dot sd-boxplot__dot", cx: ue(V), cy: 28 + be(we) * 0.9, r: 2 }, we))
        ] }),
        /* @__PURE__ */ a("span", { className: "sd-boxplot__pline", children: [
          "Median ",
          A(n.median),
          g,
          " · middle half ",
          A(n.q1),
          " to ",
          A(n.q3)
        ] })
      ] }, q.label);
    }),
    /* @__PURE__ */ a("div", { className: "sd-boxplot__pax", children: [
      /* @__PURE__ */ a("span", { children: [
        A(Q),
        g
      ] }),
      /* @__PURE__ */ a("span", { children: [
        A((Q + Z) / 2),
        g
      ] }),
      /* @__PURE__ */ a("span", { children: [
        A(Z),
        g
      ] })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-boxplot__pnote", children: "On a phone: names sit above each row, and the numbers are written under it, so nothing hangs off the left edge." })
  ] }) : null;
  return /* @__PURE__ */ e(
    Qe,
    {
      drawn: I ? { label: `${{ box: "Box", violin: "Violin", strip: "Strip" }[oe]} · ${t}`, note: z && oe !== "strip" ? `Parts named on ${r[0].label}` : void 0, below: H && !j ? /* @__PURE__ */ a("div", { className: "sd-boxplot__gapnote", children: [
        /* @__PURE__ */ e("span", { className: "sd-boxplot__disc", "aria-hidden": "true", children: /* @__PURE__ */ a("svg", { width: "18", height: "18", viewBox: "0 0 24 24", fill: "none", focusable: "false", children: [
          /* @__PURE__ */ e("rect", { x: "6", y: "7", width: "12", height: "10", rx: "1" }),
          /* @__PURE__ */ e("path", { d: "M2 12h4M18 12h4M12 7v10" })
        ] }) }),
        /* @__PURE__ */ e("div", { children: H })
      ] }) : void 0, aside: j ? void 0 : S, asideLabel: "Phone · 390 wide" } : void 0,
      tid: G,
      title: t,
      subtitle: l,
      status: i,
      example: d,
      source: y,
      tags: Y,
      showText: le ? !1 : C,
      className: F("sd-boxplot", m),
      controls: /* @__PURE__ */ a(Me, { children: [
        le && /* @__PURE__ */ a("div", { className: "sd-boxplot__views", role: "group", "aria-label": ha.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !j, onClick: () => re(!1), children: ha.picture }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": j, onClick: () => re(!0), children: ha.textView })
        ] }),
        /* @__PURE__ */ e(ze, { label: "View", value: oe, onChange: (q) => x(q), options: [{ value: "box", label: "Box" }, { value: "violin", label: "Violin" }, { value: "strip", label: "Strip" }] }),
        oe !== "strip" && /* @__PURE__ */ e("button", { type: "button", className: F("sd-seg__btn", "sd-toggle", I && "sd-boxplot__ckb"), "aria-pressed": B, onClick: () => D(!B), children: ha.showDots }),
        ce && /* @__PURE__ */ e("button", { type: "button", className: F("sd-seg__btn", "sd-toggle", I && "sd-boxplot__ckb"), "aria-pressed": J, onClick: () => u(!J), children: ha.showHidden }),
        !W && /* @__PURE__ */ e(Ha, { what: "group", onPrev: v.prev, onNext: v.next, onClear: v.clear, canClear: v.active !== null })
      ] }),
      text: N ?? /* @__PURE__ */ e(aa, { columns: ["Group", ae[1], "Lowest", "Q1", "Median", "Q3", "Highest", "Beyond whiskers"], rows: r.map((q, ye) => {
        const n = P[ye];
        return [q.label, String(n.n), A(Math.min(...q.values)), A(n.q1), A(n.median), A(n.q3), A(Math.max(...q.values)), n.outliers.length ? n.outliers.map(A).join(", ") : "none"];
      }) }),
      after: j ? void 0 : /* @__PURE__ */ a(Me, { children: [
        W && /* @__PURE__ */ a("div", { className: "sd-boxplot__pick", children: [
          /* @__PURE__ */ e("div", { className: "sd-boxplot__names", role: "group", "aria-label": ha.pickGroup(W), children: r.map((q, ye) => /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": he === ye, onClick: () => he === ye ? v.clear() : v.pin(ye), children: q.label }, q.label)) }),
          /* @__PURE__ */ e("p", { className: "sd-boxplot__read", id: fe, "aria-live": "polite", children: he === null ? ha.pickHint(W) : `${ne(he)}${d ? " (example)" : ""}` })
        ] }),
        !le && w,
        !I && H,
        !W && /* @__PURE__ */ e(la, { mode: "panel", id: fe, hidden: b === "tooltip", data: he !== null ? k(he) : null, pinned: v.pinned, onClose: v.clear, hint: "Pick a group to read its middle and spread." })
      ] }),
      children: le && j ? /* @__PURE__ */ a("div", { className: "sd-boxplot__twin", children: [
        /* @__PURE__ */ a("ul", { className: "sd-boxplot__text", children: [
          r.map((q, ye) => /* @__PURE__ */ e("li", { children: ne(ye) }, q.label)),
          /* @__PURE__ */ e("li", { children: he === null ? ha.textNone(W ?? "group") : ha.textPicked(r[he].label) })
        ] }),
        w
      ] }) : /* @__PURE__ */ e(sa, { plotRef: de, label: t, onKeyDown: v.onKeyDown, describedBy: fe, children: /* @__PURE__ */ a("svg", { width: K, height: M, role: "img", "aria-label": `${t}. ${r.length} groups in the ${oe} view on one scale; ${r.map((q, ye) => `${q.label} median ${A(P[ye].median)}`).join(", ")}.`, children: [
        /* @__PURE__ */ e(Ds, { id: G }),
        /* @__PURE__ */ e(ka, { chart: "BoxPlot", orient: "bottom", kind: "position", scale: U, ticks: ee, format: A, at: O, grid: O - se, skipZero: Q > 0 ? ve ?? `Starts at ${A(Q)}` : void 0, title: _ }),
        r.map((q, ye) => {
          const n = P[ye], V = ge(ye), we = he === ye, ke = o * 0.3;
          return /* @__PURE__ */ a("g", { className: F("sd-boxplot__row", we && "is-active"), ...na(v, ye), "data-group": q.label, children: [
            /* @__PURE__ */ e("title", { children: ha.rowName(q.label, E(n.median), !!d) }),
            /* @__PURE__ */ e("rect", { className: "sd-rowhit", x: 0, y: se + ye * o, width: K, height: o }),
            /* @__PURE__ */ e("text", { className: "sd-name", x: c ? $ : R - 6, y: c ? se + ye * o + 18 : V + 5, textAnchor: c ? "start" : "end", children: q.label }),
            /* @__PURE__ */ e("text", { className: "sd-axis__label", x: c ? K - 14 : R - 6, y: c ? se + ye * o + 18 : V + 22, textAnchor: "end", children: `${n.n} ${ae[1]}` }),
            oe === "box" && /* @__PURE__ */ a(Me, { children: [
              /* @__PURE__ */ e("line", { className: "sd-boxplot__whisker", x1: U(n.lo), x2: U(n.q1), y1: V, y2: V }),
              /* @__PURE__ */ e("line", { className: "sd-boxplot__whisker", x1: U(n.q3), x2: U(n.hi), y1: V, y2: V }),
              /* @__PURE__ */ e("line", { className: "sd-boxplot__whisker", x1: U(n.lo), x2: U(n.lo), y1: V - 8, y2: V + 8 }),
              /* @__PURE__ */ e("line", { className: "sd-boxplot__whisker", x1: U(n.hi), x2: U(n.hi), y1: V - 8, y2: V + 8 }),
              /* @__PURE__ */ e("rect", { className: "sd-boxplot__box", x: U(n.q1), y: V - ke * 0.75, width: Math.max(1, U(n.q3) - U(n.q1)), height: ke * 1.5 }),
              /* @__PURE__ */ e("line", { className: "sd-boxplot__median", x1: U(n.median), x2: U(n.median), y1: V - ke * 0.75, y2: V + ke * 0.75 }),
              n.outliers.map((Te, p) => /* @__PURE__ */ e("circle", { className: "sd-scatter__ring", cx: U(Te), cy: V, r: 6 }, p))
            ] }),
            oe === "violin" && /* @__PURE__ */ a(Me, { children: [
              /* @__PURE__ */ e("path", { className: "sd-boxplot__violin", d: _e(q.values, n, V) }),
              /* @__PURE__ */ e("line", { className: "sd-boxplot__median", x1: U(n.median), x2: U(n.median), y1: V - 10, y2: V + 10 })
            ] }),
            n.gap && oe !== "strip" && f(n) && /* @__PURE__ */ e(Vt, { id: G, x: U(n.gap[0]), y: V - ke, width: U(n.gap[1]) - U(n.gap[0]), height: ke * 2, className: "sd-boxplot__gap" }),
            n.gap && oe !== "strip" && ce && f(n) && /* @__PURE__ */ e("text", { className: "sd-boxplot__none", x: (U(n.gap[0]) + U(n.gap[1])) / 2, y: V - ke - 4, textAnchor: "middle", children: ha.noneHere(ae[1]) }),
            z && ye === 0 && oe !== "strip" && /* @__PURE__ */ a("g", { className: "sd-boxplot__parts", "aria-hidden": "true", children: [
              /* @__PURE__ */ e("text", { x: U(n.median), y: V - ke - 6, textAnchor: "middle", children: ha.parts.median }),
              /* @__PURE__ */ e("text", { x: U(n.q1) - 4, y: V - ke * 0.75 - 4, textAnchor: "end", children: ha.parts.q1 }),
              /* @__PURE__ */ e("text", { x: U(n.q3) + 4, y: V - ke * 0.75 - 4, children: ha.parts.q3 }),
              oe === "box" && /* @__PURE__ */ a(Me, { children: [
                /* @__PURE__ */ e("text", { x: U(n.lo), y: V + 24, textAnchor: "middle", children: ha.parts.whisker }),
                /* @__PURE__ */ e("text", { x: U(n.hi), y: V + 24, textAnchor: "middle", children: ha.parts.whisker })
              ] })
            ] }),
            z && oe !== "strip" && n.outliers.length > 0 && ye === P.findIndex((Te) => Te.outliers.length > 0) && /* @__PURE__ */ e("text", { className: "sd-boxplot__parts", x: U(n.outliers[0]) + 9, y: V - 8, "aria-hidden": "true", children: ha.parts.outlier }),
            (B || oe === "strip") && q.values.map((Te, p) => /* @__PURE__ */ e("circle", { className: F("sd-dot", "sd-boxplot__dot", oe === "strip" && "is-strip"), cx: U(Te), cy: V + (oe === "strip" ? be(p) * 1.6 : be(p)), r: oe === "strip" ? 3.5 : 2.5 }, p))
          ] }, q.label);
        }),
        b === "tooltip" && he !== null && /* @__PURE__ */ e(la, { mode: "tooltip", data: k(he), at: { x: U(P[he].median), y: ge(he) - o * 0.3 }, bounds: { width: K, height: M } })
      ] }) })
    }
  );
}
function Nn(s, t) {
  const l = s.length, i = s.reduce((h, m) => h + m, 0) / l, d = Math.sqrt(s.reduce((h, m) => h + (m - i) ** 2, 0) / Math.max(1, l - 1)), y = Va(s), C = 0.9 * (Math.min(d, (y.q3 - y.q1) / 1.34) || d || 1) * l ** -0.2;
  return { bw: C, ys: t.map((h) => s.reduce((m, r) => m + Math.exp(-0.5 * ((h - r) / C) ** 2), 0) / (l * C * Math.sqrt(2 * Math.PI))) };
}
function wn(s, t) {
  const l = s.map((y, N) => ({ x: y, i: N })).sort((y, N) => y.x - N.x), i = [], d = new Array(s.length).fill(0);
  for (const y of l) {
    const N = i.filter((h) => y.x - h.x < t);
    let C = 0;
    for (let h = 0; h < 400; h++) {
      const m = h === 0 ? 0 : h % 2 ? (h + 1) / 2 : -h / 2;
      if (!N.some((r) => r.k === m)) {
        C = m;
        break;
      }
    }
    i.push({ x: y.x, k: C }), d[y.i] = C;
  }
  return d;
}
function Vl({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, points: h, unit: m, item: r, min: g, max: _, skipZero: Q, groups: Z, periods: ve, panels: ae, tags: Ne, textToggle: Y, readoutLine: le, stepNames: ce, ridgeCounts: W = !0, sections: z, groupWord: I = "group", periodWord: oe = "period" }) {
  h.length < 3 && Ae("Beeswarm", "a swarm needs at least three values."), h.length > 400 && Ae("Beeswarm", `${h.length} values are too many to show one by one; use a histogram or box plot.`), h.forEach((te) => {
    Xe("Beeswarm", te.value, te.id), (te.value < g || te.value > _) && Ae("Beeswarm", `${te.id} (${te.value}) is off the ${g} to ${_} scale.`);
  });
  const x = h.map((te, Se) => ({ p: te, i: Se })).sort((te, Se) => te.p.value - Se.p.value || te.p.id.localeCompare(Se.p.id)), { tid: B, rid: D, plotRef: j, width: re, pick: J } = ua(h.length, "panel", 720, "swarm"), u = J.active === null ? null : x[J.active], G = (te) => {
    const Se = Math.round(te * 100) / 100;
    return m === "%" ? `${Se}%` : `${Se} ${m}`;
  }, [fe, de] = Pe(!1), K = r[0][0].toUpperCase() + r[0].slice(1), b = (te) => [`${K} ${te.id}`, ...te.group ? [te.group] : [], ...te.period ? [te.period] : []], v = 16, P = re - 16, A = Ie([g, _], [v, P]), c = 4, R = wn(h.map((te) => A(te.value)), 2 * c + 1), U = 30 + Math.max(...R.map(Math.abs)) * (2 * c + 1) + c, o = U * 2 - 20, se = Va(h.map((te) => te.value)), O = Z ?? [...new Set(h.map((te) => te.group).filter((te) => !!te))], M = 40, ee = Math.max(120, re - 32), ge = (te) => te ? { head: ot(te[0], ee / 1.35), cap: ot(te[1], ee) } : { head: [], cap: [] }, X = z ? [ge(z.swarm), ge(z.strip), ge(z.ridge)] : [], _e = z ? 8 + 16 * Math.max(2, ...X.map((te) => te.head.length + te.cap.length)) : 0, E = _e, f = o + 60 + (z ? _e * 2 + 14 : 0), ne = ve ?? [...new Set(h.map((te) => te.period).filter((te) => !!te))], w = 34, be = f + O.length * M + (O.length ? 34 : 0) + _e, he = Array.from({ length: 60 }, (te, Se) => g + (_ - g) * Se / 59), k = ne.map((te) => {
    const Se = h.filter((qe) => qe.period === te).map((qe) => qe.value);
    return { pd: te, vals: Se, shape: Se.length >= 5 ? Nn(Se, he) : null, med: Se.length ? Va(Se).median : null };
  }), H = Math.max(1e-9, ...k.flatMap((te) => {
    var Se;
    return ((Se = te.shape) == null ? void 0 : Se.ys) ?? [];
  })), ue = ne.length ? be + (ne.length + 0.4) * w + 8 : f + O.length * M + (O.length ? 10 : 0), S = Ua(g, _, _, re < 480 ? 4 : 5), q = (te) => x.findIndex((Se) => Se.i === te), ye = (te) => te > se.median ? "above" : te < se.median ? "below" : "at", n = (te) => te.length ? G(Va(te).median) : "–", V = ne.map((te) => h.filter((Se) => Se.period === te).length), we = /* @__PURE__ */ a("ul", { className: "sd-swarm__text", children: [
    /* @__PURE__ */ e("li", { children: xa.textAll(h.length, `${i ? "example test " : ""}${r[1]}`, G(x[0].p.value), G(x[x.length - 1].p.value), G(se.median)) }),
    O.length > 0 && /* @__PURE__ */ e("li", { children: xa.textGroups(I, !!i, O.map((te) => `${te} ${n(h.filter((Se) => Se.group === te).map((Se) => Se.value))}`).join(", ")) }),
    ne.length > 0 && /* @__PURE__ */ e("li", { children: xa.textPeriods(oe, V.every((te) => te === V[0]) ? `${V[0]} ${i ? "example " : ""}${r[1]} each, ` : "", ne.map((te) => `${te} ${n(h.filter((Se) => Se.period === te).map((Se) => Se.value))}`).join(", ")) }),
    /* @__PURE__ */ e("li", { children: u ? xa.textPicked([`${r[0]} ${u.p.id}`, ...b(u.p).slice(1)], G(u.p.value)) : xa.textNone(r[0]) })
  ] }), ke = (te) => `${G(te.value)} · ${r[0]} ${te.id}${te.group ? ` · ${te.group}` : ""}${te.period ? ` · ${te.period}` : ""}`, Te = `${s}: ${h.length} ${r[1]} from ${G(x[0].p.value)} to ${G(x[x.length - 1].p.value)}, median ${G(se.median)}.${u ? ` Picked: ${ke(u.p)}.` : ""}`, p = !!ae, me = ae ? ae({ width: re, points: h, min: g, max: _, median: se.median, fmt: G, cur: u ? { p: u.p, i: u.i } : null, groups: O, periods: ne, sections: z, mark: (te) => na(J, q(te)), dotName: (te) => xa.dotName(b(te), G(te.value), !!i), label: Te }) : null;
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: B,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      tags: p ? void 0 : Ne,
      source: d,
      showText: Y ? !1 : N,
      className: F("sd-swarm", p && "sd-swarm--panels sd-chart--cols", C),
      hideHead: p,
      controls: /* @__PURE__ */ a(Me, { children: [
        Y && /* @__PURE__ */ a("div", { className: "sd-swarm__views", role: "group", "aria-label": xa.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !fe, onClick: () => de(!1), children: xa.pictures }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": fe, onClick: () => de(!0), children: xa.textView })
        ] }),
        /* @__PURE__ */ e(Ha, { what: r[0], onPrev: J.prev, onNext: J.next, onClear: J.clear, canClear: J.active !== null, labels: ce ? [xa.lower(r[0]), xa.higher(r[0])] : void 0 }),
        le && /* @__PURE__ */ e("span", { className: "sd-swarm__read", id: D, "aria-live": "polite", children: u ? xa.readLine(b(u.p), G(u.p.value), !!i, ye(u.p.value)) : xa.pickHint }),
        p && Ne && /* @__PURE__ */ e("span", { className: "sd-chart__tags sd-board__wk-sp", children: Ne })
      ] }),
      text: y ?? /* @__PURE__ */ e(
        aa,
        {
          caption: `${h.length} ${r[1]}, low to high. Median ${G(se.median)}.`,
          columns: [r[0][0].toUpperCase() + r[0].slice(1), "Value", ...O.length ? ["Group"] : [], ...ne.length ? ["Period"] : []],
          rows: x.map(({ p: te }) => [te.id, G(te.value), ...O.length ? [te.group ?? "–"] : [], ...ne.length ? [te.period ?? "–"] : []])
        }
      ),
      after: fe ? void 0 : /* @__PURE__ */ a(Me, { children: [
        !z && /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "One dot per ",
          r[0],
          ". Dots stack only to avoid overlap; height means nothing. Median ",
          G(se.median),
          ".",
          ne.length ? ` Ridges share one height scale; each is smoothed by the spread-based rule (a width that narrows as the count grows), and the count beside each says how few ${r[1]} it rests on.` : ""
        ] }),
        !le && /* @__PURE__ */ e(la, { mode: "panel", id: D, hint: `Pick a ${r[0]} to read it here.`, data: u ? { value: G(u.p.value), label: `${r[0][0].toUpperCase()}${r[0].slice(1)} ${u.p.id}${u.p.group ? `, ${u.p.group}` : ""}${u.p.period ? `, ${u.p.period}` : ""}: ${J.active + 1} of ${h.length} from the lowest.`, status: i ? "illustrative" : l } : null })
      ] }),
      children: Y && fe ? we : p ? /* @__PURE__ */ e(sa, { plotRef: j, label: s, onKeyDown: J.onKeyDown, describedBy: D, children: me }) : /* @__PURE__ */ e(sa, { plotRef: j, label: s, onKeyDown: J.onKeyDown, describedBy: D, children: /* @__PURE__ */ a("svg", { width: re, height: ue, role: "img", "aria-label": Te, children: [
        z && /* @__PURE__ */ e(Ls, { x: v, y: 16, ...X[0] }),
        (z == null ? void 0 : z.strip) && O.length > 0 && /* @__PURE__ */ e(Ls, { x: v, y: f + 4 - _e, ...X[1] }),
        (z == null ? void 0 : z.ridge) && ne.length > 0 && /* @__PURE__ */ e(Ls, { x: v, y: be + 4 - _e, ...X[2] }),
        /* @__PURE__ */ e("line", { className: "sd-swarm__median", x1: A(se.median), x2: A(se.median), y1: 14 + E, y2: o + E }),
        /* @__PURE__ */ a("text", { className: "sd-swarm__mlabel", x: A(se.median) + 4, y: 12 + E, children: [
          "Median ",
          G(se.median)
        ] }),
        h.map((te, Se) => /* @__PURE__ */ e("circle", { className: F("sd-swarm__dot", (u == null ? void 0 : u.i) === Se && "is-on"), "data-id": te.id, cx: A(te.value), cy: U - 10 + E + R[Se] * (2 * c + 1), r: (u == null ? void 0 : u.i) === Se ? c + 2 : c, ...na(J, q(Se)), children: /* @__PURE__ */ e("title", { children: xa.dotName(b(te), G(te.value), !!i) }) }, te.id)),
        /* @__PURE__ */ e(ka, { chart: "Beeswarm", orient: "bottom", kind: "position", scale: A, ticks: S, format: G, at: o + 4 + E, skipZero: g > 0 ? Q ?? `Starts at ${G(g)}` : void 0 }),
        O.map((te, Se) => {
          const qe = h.filter((Re) => Re.group === te).map((Re) => Re.value), L = f + Se * M + 20, Oe = qe.length ? Va(qe).median : null;
          return /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ a("text", { className: "sd-ink", x: v, y: L - 10, children: [
              te,
              Oe !== null ? ` · median ${G(Oe)}` : " · no values"
            ] }),
            /* @__PURE__ */ e("line", { className: "sd-swarm__track", x1: v, x2: P, y1: L + 4, y2: L + 4 }),
            Oe !== null && /* @__PURE__ */ e("line", { className: "sd-swarm__gmed", x1: A(Oe), x2: A(Oe), y1: L - 6, y2: L + 14 }),
            h.map((Re, Ee) => Re.group === te ? /* @__PURE__ */ e("circle", { className: F("sd-swarm__sdot", (u == null ? void 0 : u.i) === Ee && "is-on"), cx: A(Re.value), cy: L + 4, r: (u == null ? void 0 : u.i) === Ee ? 5.5 : 3.5, ...na(J, q(Ee)) }, Re.id) : null)
          ] }, te);
        }),
        ne.length > 0 && !(z != null && z.ridge) && /* @__PURE__ */ e("text", { className: "sd-ink", x: v, y: be - 14, children: "By period · one height scale" }),
        k.map((te, Se) => {
          const qe = be + (Se + 1) * w, L = !!u && u.p.period === te.pd, Oe = te.shape ? `M${A(g)} ${qe}${he.map((Re, Ee) => `L${A(Re).toFixed(1)} ${(qe - te.shape.ys[Ee] / H * w * 1.2).toFixed(1)}`).join("")}L${A(_)} ${qe}Z` : "";
          return /* @__PURE__ */ a("g", { className: F("sd-swarm__ridge", L && "is-on"), "data-period": te.pd, children: [
            Oe ? /* @__PURE__ */ e("path", { className: "sd-swarm__rshape", d: Oe }) : /* @__PURE__ */ e("line", { className: "sd-swarm__track", x1: v, x2: P, y1: qe, y2: qe }),
            /* @__PURE__ */ e("line", { className: "sd-swarm__rbase", x1: v, x2: P, y1: qe, y2: qe }),
            te.med !== null && /* @__PURE__ */ e("line", { className: "sd-swarm__gmed", x1: A(te.med), x2: A(te.med), y1: qe - 10, y2: qe + 4 }),
            /* @__PURE__ */ a("text", { className: "sd-swarm__rlabel", x: v + 2, y: qe - 4, children: [
              te.pd,
              W ? ` · ${te.vals.length} ${te.vals.length === 1 ? r[0] : r[1]}` : "",
              Oe ? "" : ", too few for a shape"
            ] }),
            L && /* @__PURE__ */ e("circle", { className: "sd-swarm__sdot is-on", cx: A(u.p.value), cy: qe, r: 5.5 })
          ] }, te.pd);
        })
      ] }) })
    }
  );
}
function ot(s, t) {
  const l = [];
  let i = "";
  for (const d of s.split(" ")) {
    const y = i ? `${i} ${d}` : d;
    i && De(y) > t ? (l.push(i), i = d) : i = y;
  }
  return i && l.push(i), l;
}
function Ls({ x: s, y: t, head: l, cap: i }) {
  return /* @__PURE__ */ a("g", { className: "sd-swarm__sec", children: [
    /* @__PURE__ */ e("text", { className: "sd-swarm__sech", x: s, y: t, children: l.map((d, y) => /* @__PURE__ */ e("tspan", { x: s, dy: y ? 16 : 0, children: d }, y)) }),
    i.length > 0 && /* @__PURE__ */ e("text", { className: "sd-swarm__secc", x: s, y: t + 16 * l.length, children: i.map((d, y) => /* @__PURE__ */ e("tspan", { x: s, dy: y ? 16 : 0, children: d }, y)) })
  ] });
}
function vn(s, t) {
  return s === void 0 ? "first month" : s === t ? "same" : s > t ? `up ${s - t}` : `down ${t - s}`;
}
function $n(s, t) {
  const l = s.map((d, y) => ({ i: y, v: d.values[t], l: d.label })).sort((d, y) => y.v - d.v || d.l.localeCompare(y.l)), i = new Array(s.length);
  return l.forEach((d, y) => {
    i[d.i] = y > 0 && l[y - 1].v === d.v ? i[l[y - 1].i] : y + 1;
  }), i;
}
function yn(s, t) {
  const l = s.map((d) => d.values[t]).sort((d, y) => y - d), i = l.slice(1).map((d, y) => l[y] - d).filter((d) => d > 0);
  return i.length > 1 && Math.max(...i) >= 3 * Math.min(...i);
}
function Ul(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, className: h, series: m, periods: r, periodsLong: g = r, unit: _, tags: Q, textToggle: Z, rankLabels: ve = "number", gapNote: ae = "list", monthControl: Ne = "buttons", pickable: Y, endLabel: le = "detail", phoneToggle: ce = !0, monthTitle: W, periodYear: z = "" } = s;
  m.length < 2 && Ae("BumpChart", "ranks need at least two series."), Is("BumpChart", m);
  for (const xe of m)
    xe.values.length !== r.length && Ae("BumpChart", `"${xe.label}" has ${xe.values.length} values for ${r.length} periods.`), xe.values.forEach((Ce, Ve) => {
      Xe("BumpChart", Ce, `${xe.label}, ${r[Ve]}`), Ce < 0 && Ae("BumpChart", `"${xe.label}" is below zero in ${r[Ve]}.`);
    });
  const I = r.length - 1, oe = yn(m, I), [x, B] = Pe(s.view ?? (oe ? "values" : "ranks")), [D, j] = Pe(Math.max(0, Math.min(I, s.initialMonth ?? I))), [re, J] = Pe(!1), [u, G] = Pe(Math.max(0, Math.min(m.length - 1, s.initialPick ?? m.length - 1))), fe = (xe) => ve === "ordinal" ? _a.ordinal(xe) : String(xe), { tid: de, plotRef: K, width: b, pick: v } = ua(r.length, "panel", 640, "bump"), P = r.map((xe, Ce) => $n(m, Ce)), A = m.map((xe, Ce) => Ce + 1), c = (xe) => ea(xe), R = Math.max(...m.flatMap((xe) => xe.values)), $ = b < 520, U = $ ? 44 : Math.min(220, Math.max(...m.map((xe) => xe.label.length)) * 7 + 50), o = x === "ranks" ? 40 : 48, se = b - U, O = 16, M = Math.max(180, m.length * 44), ee = O + M, ge = Ie([0, Math.max(1, I)], [o + 8, se - 10]), X = ba(0, R, 4), _e = X[X.length - 1], E = x === "ranks" ? Ie([1, m.length], [O + 8, ee - 8]) : Ie([0, _e], [ee, O]), f = (xe, Ce) => E(x === "ranks" ? P[Ce][xe] : m[xe].values[Ce]), ne = as(m.map((xe, Ce) => f(Ce, I)), 16, O, ee), w = m.map((xe, Ce) => ({ s: xe, i: Ce, r: P[D][Ce], v: xe.values[D] })).sort((xe, Ce) => xe.r - Ce.r), be = w.slice(1).map((xe, Ce) => `${w[Ce].s.label} ${c(w[Ce].v)}, ${xe.s.label} ${c(xe.v)} (${c(w[Ce].v - xe.v)} apart)`).join("; "), he = w.slice(1).map((xe, Ce) => w[Ce].v - xe.v), k = Math.max(...he), H = Math.min(...he), ue = he.indexOf(k), S = he.indexOf(H), q = ae === "pairs" ? _a.gapPairs(g[D], fe(S + 1), fe(S + 2), c(H), fe(ue + 1), fe(ue + 2), c(k)) : `In ${g[D]}: ${be}.`, ye = (xe) => r.map((Ce, Ve) => fe(P[Ve][xe])), n = /* @__PURE__ */ a("ul", { className: "sd-bump__text", children: [
    m.map((xe, Ce) => /* @__PURE__ */ e("li", { children: _a.textRow(xe.label, ye(Ce).join(", "), g[0], g[I], xe.values.map(c).join(", ")) }, xe.label)),
    /* @__PURE__ */ e("li", { children: q })
  ] }), V = Y ? _a.picked(m[u].label, !!d, ye(u).join(", "), m[u].values.map(c).join(", ")) : "", we = Ie([0, _e], [12, Math.max(200, b) - 12]), [ke, Te] = Pe(!1), p = s.layout ?? "auto", me = p === "auto" && !ce, te = !me && (p === "month" || p === "auto" && $ && !ke), Se = Math.max(100, Math.min(360, b - 180)), qe = Ie([0, _e], [0, Se]), L = ee + 40, Oe = ks({ pick: v, xs: r.map((xe, Ce) => ge(Ce)), left: o }), Re = js({ id: de, title: t, periods: r, periodsLong: g, words: (xe) => m.map((Ce, Ve) => `${Ce.short ?? Ce.label} ${c(Ce.values[xe])} (${fe(P[xe][Ve])})`).join(" · ") }), { active: Ee, onKeyDown: je } = Ks(Re, v, r.length);
  es(() => {
    Ee !== null && j(Ee);
  }, [Ee]);
  const ie = m.map((xe, Ce) => Ce).sort((xe, Ce) => Y ? +(xe === u) - +(Ce === u) : 0), T = (xe) => {
    const Ce = m[xe];
    return le === "name" ? Ce.short ?? Ce.label : $ ? x === "ranks" ? fe(P[I][xe]) : c(Ce.values[I]) : `${x === "ranks" ? `${fe(P[I][xe])}. ` : ""}${Ce.label}${x === "values" ? ` ${c(Ce.values[I])}` : ""}`;
  }, pe = Math.max(200, ae === "pairs" ? Math.min(b, 460) : b), Be = ae === "pairs" ? Ie([0, _e], [12, pe - 12]) : we, Le = /* @__PURE__ */ a("div", { className: "sd-bump__line", children: [
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: ae === "pairs" ? _a.numberLine(g[D], _, c(_e)) : `${g[D]} as a number line: the real distances between the ranks (${_}, 0 to ${c(_e)}).` }),
    /* @__PURE__ */ a("svg", { width: pe, height: 64, "aria-hidden": "true", focusable: "false", children: [
      /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 12, x2: pe - 12, y1: ae === "pairs" ? 34 : 30, y2: ae === "pairs" ? 34 : 30 }),
      ae === "pairs" ? /* @__PURE__ */ a(Me, { children: [
        X.map((xe) => /* @__PURE__ */ a("g", { className: "sd-bump__tick", children: [
          /* @__PURE__ */ e("line", { x1: Be(xe), x2: Be(xe), y1: 31, y2: 37 }),
          /* @__PURE__ */ e("text", { x: Be(xe), y: 52, textAnchor: "middle", children: c(xe) })
        ] }, xe)),
        w.slice(1).map((xe, Ce) => {
          const Ve = Be(xe.v), $e = Be(w[Ce].v);
          return /* @__PURE__ */ a("g", { className: "sd-bump__gapmark", children: [
            /* @__PURE__ */ e("path", { d: `M${Ve} 24V18H${$e}V24` }),
            /* @__PURE__ */ a("text", { x: (Ve + $e) / 2, y: 12, textAnchor: "middle", children: [
              "+",
              c(he[Ce])
            ] })
          ] }, xe.i);
        }),
        w.map((xe) => /* @__PURE__ */ e("g", { className: F("sd-bump__s", Y && xe.i === u && "is-picked"), children: /* @__PURE__ */ e(cs, { shape: "circle", x: Be(xe.v), y: 34, r: 6 }) }, xe.i))
      ] }) : /* @__PURE__ */ a(Me, { children: [
        w.map((xe, Ce) => /* @__PURE__ */ a("g", { className: Ea(A[xe.i]), children: [
          /* @__PURE__ */ e(cs, { shape: Ns(A[xe.i]), x: we(xe.v), y: 30, r: 5 }),
          /* @__PURE__ */ e("text", { x: we(xe.v), y: Ce % 2 ? 54 : 16, textAnchor: "middle", children: xe.r })
        ] }, xe.i)),
        /* @__PURE__ */ e("text", { x: 12, y: 54, children: "0" })
      ] })
    ] })
  ] });
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: de,
      temporal: !0,
      title: t,
      subtitle: l,
      status: i,
      example: d,
      source: y,
      tags: Q,
      hideHead: s.hideHead,
      showText: Z ? !1 : C,
      className: F("sd-bump", Y && "sd-bump--pick", h),
      controls: /* @__PURE__ */ a(Me, { children: [
        Z && /* @__PURE__ */ a("div", { className: "sd-bump__views", role: "group", "aria-label": _a.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !re, onClick: () => J(!1), children: _a.chart }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": re, onClick: () => J(!0), children: _a.textView })
        ] }),
        p === "auto" && $ && ce && /* @__PURE__ */ e(ze, { label: "View", value: te ? "month" : "lines", onChange: (xe) => Te(xe === "lines"), options: [{ value: "month", label: "One month" }, { value: "lines", label: "All months" }] }),
        !te && ae === "list" && /* @__PURE__ */ e(ze, { label: "Show", value: x, onChange: (xe) => B(xe), options: [{ value: "values", label: "Values" }, { value: "ranks", label: "Ranks" }] }),
        !te && Ne === "buttons" && /* @__PURE__ */ e(ze, { label: "Month", value: String(D), onChange: (xe) => j(Number(xe)), options: r.map((xe, Ce) => ({ value: String(Ce), label: xe })) })
      ] }),
      text: N ?? /* @__PURE__ */ e(aa, { columns: ["", ...r], rows: m.map((xe, Ce) => [xe.label, ...xe.values.map((Ve, $e) => `${c(Ve)} (rank ${P[$e][Ce]})`)]), caption: `${_} per period, with the rank in brackets.` }),
      after: re ? void 0 : /* @__PURE__ */ a(Me, { children: [
        $ && !te && !Y && /* @__PURE__ */ e(kt, { label: "Lines", items: m.map((xe, Ce) => ({ label: xe.label, slot: A[Ce], kind: "line" })) }),
        ae === "list" && /* @__PURE__ */ a("p", { className: "sd-chart__note", "aria-live": "polite", children: [
          /* @__PURE__ */ e("strong", { children: "Ranks hide the size of the gaps." }),
          " ",
          q,
          oe ? " The gaps are uneven, so the chart opens on values." : ""
        ] }),
        !te && /* @__PURE__ */ e("div", { className: F(me && "sd-bump__wide"), children: Ne === "slider" ? /* @__PURE__ */ a("div", { className: "sd-bump__under", children: [
          /* @__PURE__ */ a("div", { className: "sd-bump__slider", children: [
            /* @__PURE__ */ e("label", { htmlFor: `${de}-m`, children: _a.monthLabel(g[D]) }),
            /* @__PURE__ */ e("input", { id: `${de}-m`, type: "range", min: 0, max: I, step: 1, value: D, "aria-valuetext": `${g[D]}${z}`, onChange: (xe) => j(Number(xe.target.value)) })
          ] }),
          Le
        ] }) : Le }),
        Y && !te && /* @__PURE__ */ a("div", { className: F(me && "sd-bump__wide"), children: [
          /* @__PURE__ */ e("div", { className: "sd-bump__picker", role: "group", "aria-label": _a.pickGroup, children: m.map((xe, Ce) => /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": Ce === u, onClick: () => G(Ce), children: xe.label }, xe.label)) }),
          /* @__PURE__ */ e("p", { className: "sd-chart__note", "aria-live": "polite", children: V })
        ] })
      ] }),
      children: Z && re ? n : /* @__PURE__ */ a(sa, { plotRef: K, label: t, onKeyDown: te ? void 0 : je, children: [
        (te || me) && /* @__PURE__ */ a("div", { className: F("sd-bump__month", me && "sd-bump__narrow"), children: [
          W && /* @__PURE__ */ e("p", { className: "sd-bump__mtitle", children: W }),
          /* @__PURE__ */ a("div", { className: "sd-bump__mhead", children: [
            /* @__PURE__ */ e(Ja, { label: "Previous month", icon: /* @__PURE__ */ e(ga, { name: "chevronLeft" }), onClick: () => j(Math.max(0, D - 1)), disabled: D === 0 }),
            /* @__PURE__ */ a("p", { className: "sd-bump__mname", "aria-live": "polite", children: [
              g[D],
              z,
              d ? " · example" : ""
            ] }),
            /* @__PURE__ */ e(Ja, { label: "Next month", icon: /* @__PURE__ */ e(ga, { name: "chevronRight" }), onClick: () => j(Math.min(I, D + 1)), disabled: D === I })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: ae === "pairs" ? _a.monthKey : `Rank · area · value bar to scale (${_}, 0 to ${c(_e)}) · change since the month before` }),
          /* @__PURE__ */ e("ol", { className: "sd-bump__rows", children: w.map((xe) => /* @__PURE__ */ a("li", { className: F("sd-bump__row", Y ? xe.i === u && "is-picked" : Ea(A[xe.i])), children: [
            /* @__PURE__ */ e("span", { className: "sd-bump__rank", children: xe.r }),
            /* @__PURE__ */ a("span", { className: "sd-bump__body", children: [
              /* @__PURE__ */ e("span", { className: "sd-bump__rname", children: xe.s.label }),
              /* @__PURE__ */ a("span", { className: "sd-bump__bar", children: [
                /* @__PURE__ */ e("svg", { width: Se, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-sfill--cat", x: 0, y: 2, width: Math.max(1, qe(xe.v)), height: 10 }) }),
                /* @__PURE__ */ e("span", { className: "sd-bump__v", children: c(xe.v) })
              ] })
            ] }),
            /* @__PURE__ */ e("span", { className: "sd-bump__chg", children: vn(D > 0 ? P[D - 1][xe.i] : void 0, xe.r) })
          ] }, xe.i)) }),
          Y && /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: _a.pickStrip(m[u].label, g[0], g[I], ye(u).join(" · ")) })
        ] }),
        !te && /* @__PURE__ */ a("div", { className: F(me && "sd-bump__wide"), children: [
          ae === "pairs" && /* @__PURE__ */ a("div", { className: "sd-bump__gap", children: [
            /* @__PURE__ */ a("p", { className: "sd-bump__gapnote", "aria-live": "polite", children: [
              /* @__PURE__ */ e("strong", { children: _a.gapHead }),
              " ",
              q
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-bump__views", role: "group", "aria-label": _a.drawGroup, children: [
              /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": x === "ranks", onClick: () => B("ranks"), children: _a.ranks }),
              /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": x === "values", onClick: () => B("values"), children: _a.values })
            ] })
          ] }),
          /* @__PURE__ */ a("svg", { width: b, height: L, role: "img", "aria-label": `${t}. ${x === "ranks" ? "Ranks" : `Values in ${_}`} for ${m.length} series over ${r.length} periods. ${q}`, children: [
            x === "values" ? /* @__PURE__ */ e(ka, { chart: "BumpChart", orient: "left", kind: "position", scale: E, ticks: X, format: c, at: o, grid: se - o, title: _ }) : m.map((xe, Ce) => /* @__PURE__ */ e("text", { className: "sd-axis__label", x: o - 8, y: E(Ce + 1) + 4.5, textAnchor: "end", children: fe(Ce + 1) }, Ce)),
            /* @__PURE__ */ e("line", { className: "sd-cursor", x1: ge(D), x2: ge(D), y1: O, y2: ee }),
            r.map((xe, Ce) => (!$ || Ce % 2 === 0 || Ce === D) && (Ce === D || Math.abs(Ce - D) !== 1 || !$) && !(Ee !== null && Ce !== Ee && Math.abs(ge(Ce) - ge(Ee)) < Vs(r[Ee]) / 2 + 16) && /* @__PURE__ */ e("text", { className: F("sd-axis__label", Ce === D && "sd-strong"), x: ge(Ce), y: ee + 24, textAnchor: "middle", children: xe }, xe)),
            ie.map((xe) => {
              const Ce = m[xe], Ve = Y && xe === u;
              return /* @__PURE__ */ a("g", { className: Y ? F("sd-bump__s", Ve && "is-picked") : Ea(A[xe]), "data-series": Ce.label, children: [
                /* @__PURE__ */ e("path", { className: F("sd-line", Y ? Ve ? "sd-line--picked" : "sd-line--thin" : `sd-d-${Os(A[xe])}`), d: r.map(($e, He) => `${He ? "L" : "M"}${ge(He)} ${f(xe, He)}`).join("") }),
                r.map(($e, He) => /* @__PURE__ */ e(cs, { shape: Y ? "circle" : Ns(A[xe]), x: ge(He), y: f(xe, He), r: Ve ? 6.5 : 4 }, He)),
                /* @__PURE__ */ e("text", { className: "sd-ink", x: se + 4, y: ne[xe] + 4.5, children: T(xe) })
              ] }, Ce.label);
            }),
            Ee !== null && /* @__PURE__ */ e(Ms, { x: ge(Ee), top: O, bottom: ee }),
            Ee !== null && /* @__PURE__ */ e(us, { x: ge(Ee), y: ee + 24, text: r[Ee] }),
            Ee !== null && /* @__PURE__ */ e(Cs, { points: m.map((xe, Ce) => ({ x: ge(Ee), y: f(Ce, Ee), slot: Y ? void 0 : A[Ce] })) }),
            /* @__PURE__ */ e("rect", { className: "sd-hitzone", x: o, y: O, width: Math.max(0, se - o), height: M, ...Oe.zone })
          ] })
        ] })
      ] })
    }
  );
}
function kn(s) {
  const t = [];
  for (let l = 0; l < s.length; l++) for (let i = l + 1; i < s.length; i++) s[l][i] > 0 && t.push({ i: l, j: i, v: s[l][i] });
  return t;
}
function bs(s, t, l) {
  return s.length ? s.length === 1 ? s.includes(t) || s.includes(l) : s.includes(t) && s.includes(l) : !0;
}
function Yl({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, groups: h, matrix: m, unit: r, tags: g, readoutBox: _, twin: Q }) {
  const Z = h.length;
  (Z < 3 || Z > 8) && Ae("ChordDiagram", `use three to eight groups (got ${Z}); two groups are one number, and more cannot be read apart.`), (m.length !== Z || m.some((X) => X.length !== Z)) && Ae("ChordDiagram", `the matrix must be ${Z} by ${Z}, one row and column per group.`);
  for (let X = 0; X < Z; X++) for (let _e = 0; _e < Z; _e++) {
    const E = m[X][_e];
    (!Number.isInteger(E) || E < 0) && Ae("ChordDiagram", `${h[X].name} and ${h[_e].name}: ${E} is not a count.`), X === _e && E !== 0 && Ae("ChordDiagram", `${h[X].name} shares ${E} with itself; the diagonal must be 0 (a dash in the table).`), m[_e][X] !== E && Ae("ChordDiagram", `${h[X].name} and ${h[_e].name} disagree (${E} one way, ${m[_e][X]} the other); shared counts are the same both ways.`);
  }
  const ve = kn(m);
  ve.length || Ae("ChordDiagram", "no pair shares anything; say so in words instead of drawing an empty ring.");
  const [ae, Ne] = Pe([]), { tid: Y, rid: le, plotRef: ce, width: W, pick: z } = ua(ve.length, "panel", 680, "chord"), I = (X) => h[X].short ?? h[X].name, oe = (X) => `${X} ${X === 1 ? r[0] : r[1]}`, x = m.map((X) => X.reduce((_e, E) => _e + E, 0)), B = x.reduce((X, _e) => X + _e, 0), D = Math.max(80, Math.min(200, (W - 164) / 2)), j = D - 18, re = 2 * D + 160, J = 2 * D + 90, u = re / 2, G = J / 2, fe = 0.07, de = (2 * Math.PI - fe * Z) / B, K = (X, _e) => `${(u + _e * Math.cos(X)).toFixed(1)} ${(G + _e * Math.sin(X)).toFixed(1)}`, b = [], v = {};
  let P = -Math.PI / 2 + fe / 2;
  for (let X = 0; X < Z; X++) {
    b[X] = P;
    let _e = P;
    for (let E = 1; E < Z; E++) {
      const f = (X + E) % Z, ne = m[X][f] * de;
      v[`${X}-${f}`] = [_e, _e + ne], _e += ne;
    }
    P += x[X] * de + fe;
  }
  const A = (X, _e) => {
    const E = v[`${X}-${_e}`], f = v[`${_e}-${X}`];
    return `M${K(E[0], j)}A${j} ${j} 0 0 1 ${K(E[1], j)}Q${u} ${G} ${K(f[0], j)}A${j} ${j} 0 0 1 ${K(f[1], j)}Q${u} ${G} ${K(E[0], j)}Z`;
  }, c = (X) => {
    const _e = b[X], E = _e + x[X] * de, f = E - _e > Math.PI ? 1 : 0;
    return `M${K(_e, D)}A${D} ${D} 0 ${f} 1 ${K(E, D)}L${K(E, j)}A${j} ${j} 0 ${f} 0 ${K(_e, j)}Z`;
  }, R = (X) => {
    z.clear(), Ne(ae.includes(X) ? ae.filter((_e) => _e !== X) : [...ae, X].sort((_e, E) => _e - E));
  }, $ = z.active === null ? null : ve[z.active], U = ve.filter((X) => bs(ae, X.i, X.j)), o = $ ? `${h[$.i].name} and ${h[$.j].name} share ${oe($.v)}${i ? " (example)" : ""}. A weak one among them would need checking once, for both.` : ae.length === 0 ? `${Z} groups, ${ve.length} pairs that share anything, ${oe(B / 2)} shared in all. Pick a group to isolate its ribbons.` : ae.length === 1 ? `${h[ae[0]].name} shares ${oe(x[ae[0]])} with the others: ${ve.filter((X) => X.i === ae[0] || X.j === ae[0]).map((X) => `${I(X.i === ae[0] ? X.j : X.i)} ${X.v}`).join(", ")}.` : U.length ? `Bridges between ${ae.map(I).join(", ")}: ${U.map((X) => `${I(X.i)} and ${I(X.j)} ${X.v}`).join("; ")}.` : `${ae.map(I).join(", ")} share no ${r[1]} with each other.`, se = !!i, O = _ && $ ? [$.i, $.j] : ae, M = (() => {
    if (!O.length) {
      const f = [...ve].sort((ne, w) => w.v - ne.v)[0];
      return { k: Na.allKicker(Z, se), t: Na.allText(Z, oe(B / 2), h[f.i].name, h[f.j].name, oe(f.v)) };
    }
    if (O.length === 1) {
      const f = O[0], ne = h.map((w, be) => ({ j: be, v: m[f][be] })).filter((w) => w.v).sort((w, be) => be.v - w.v);
      return { k: Na.oneKicker(h[f].name, se), t: Na.oneText(h[f].name, oe(x[f]), ne.length, h[ne[0].j].name, ne[0].v, h[ne[ne.length - 1].j].name, ne[ne.length - 1].v) };
    }
    const X = ve.filter((f) => O.includes(f.i) && O.includes(f.j)), _e = X.reduce((f, ne) => f + ne.v, 0);
    if (O.length === 2) return { k: Na.manyKicker(2, se), t: Na.twoText(h[O[0]].name, h[O[1]].name, oe(_e)) };
    const E = O.map(I);
    return { k: Na.manyKicker(O.length, se), t: Na.manyText(`${E.slice(0, -1).join(", ")} and ${E[E.length - 1]}`, `${_e} shared ${r[1]}`, X.map((f) => `${I(f.i)} with ${I(f.j)}: ${f.v}`).join("; ")) };
  })(), ee = /* @__PURE__ */ e(Tt, { label: Na.tableFrame, className: "sd-frame--flat", children: /* @__PURE__ */ a("table", { className: "sd-chord__table", children: [
    /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
      /* @__PURE__ */ e("th", { scope: "col", children: Na.areaHead }),
      h.map((X, _e) => /* @__PURE__ */ e("th", { scope: "col", children: X.column ?? I(_e) }, X.name))
    ] }) }),
    /* @__PURE__ */ e("tbody", { children: h.map((X, _e) => /* @__PURE__ */ a("tr", { className: F(O.includes(_e) && "is-on"), children: [
      /* @__PURE__ */ e("th", { scope: "row", children: I(_e) }),
      m[_e].map((E, f) => /* @__PURE__ */ e("td", { className: F(_e !== f && O.length > 0 && bs(O, _e, f) && "is-lit", _e === f && "is-selNowf"), children: _e === f ? "–" : E }, f))
    ] }, X.name)) })
  ] }) }), ge = /* @__PURE__ */ a(Me, { children: [
    /* @__PURE__ */ e("div", { className: "sd-v3__chips", role: "group", "aria-label": _ ? Na.pickGroups : "Pick groups", children: h.map((X, _e) => /* @__PURE__ */ a("button", { type: "button", className: "sd-v3__chip", "aria-pressed": ae.includes(_e), onClick: () => R(_e), children: [
      ae.includes(_e) && /* @__PURE__ */ e("span", { "aria-hidden": "true", children: "✓ " }),
      I(_e)
    ] }, X.name)) }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", disabled: !ae.length && z.active === null, onClick: () => {
      Ne([]), z.clear();
    }, children: Na.showAll }),
    !_ && /* @__PURE__ */ e(Ha, { what: "pair", onPrev: z.prev, onNext: z.next, onClear: z.clear, canClear: z.active !== null })
  ] });
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: Y,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      tags: _ ? void 0 : g,
      source: d,
      showText: Q ? !1 : N,
      className: F("sd-chord sd-v3", _ && "sd-chord--drawn sd-chart--ctlgrid", C),
      hideHead: _,
      controls: _ ? void 0 : ge,
      text: y ?? /* @__PURE__ */ e(
        aa,
        {
          caption: `${r[1][0].toUpperCase()}${r[1].slice(1)} shared by each pair. A dash is a group with itself.`,
          columns: ["Group", ...h.map((X, _e) => I(_e)), "All"],
          rows: h.map((X, _e) => [X.name, ...m[_e].map((E, f) => _e === f ? "–" : String(E)), String(x[_e])])
        }
      ),
      after: _ ? /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e("div", { className: "sd-chart__controls", children: ge }),
        /* @__PURE__ */ a("div", { className: "sd-board__cell", children: [
          /* @__PURE__ */ a("div", { className: "sd-chord__box", id: le, "aria-live": "polite", children: [
            /* @__PURE__ */ e("span", { className: "sd-chord__kicker", children: M.k }),
            /* @__PURE__ */ e("span", { className: "sd-chord__said", children: M.t })
          ] }),
          Q && /* @__PURE__ */ a("div", { className: "sd-chord__twin", children: [
            /* @__PURE__ */ e("p", { className: "sd-chord__twinh", children: Q.title }),
            ee,
            /* @__PURE__ */ e("p", { className: "sd-chord__twinn", children: Q.note })
          ] }),
          /* @__PURE__ */ a("p", { className: "sd-chord__key", children: [
            /* @__PURE__ */ e("svg", { width: 44, height: 22, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: F("sd-chord__ribbon", i && "is-example"), d: "M2 4 C22 4 22 18 42 18 L42 10 C22 10 22 -2 2 12Z" }) }),
            /* @__PURE__ */ e("span", { children: Na.keyLine })
          ] })
        ] })
      ] }) : /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "A ribbon’s width is drawn to its shared count and an arc to its group’s links, on one scale. A ribbon of 1 is drawn as thin as 1 is; no size floor." }),
        /* @__PURE__ */ e(la, { mode: "panel", id: le, hint: o, data: $ ? { value: oe($.v), label: o, status: i ? "illustrative" : l, statusText: i ? "Example count" : void 0 } : null, pinned: z.pinned, onClose: z.clear }),
        /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-chord__ribbon", x: 1, y: 1, width: 20, height: 12 }) }),
            i ? "Muted and outlined: example count" : "Shared count"
          ] }),
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-chord__ribbon is-hot", x: 1, y: 1, width: 20, height: 12 }) }),
            "Picked"
          ] })
        ] })
      ] }),
      children: /* @__PURE__ */ a(sa, { plotRef: ce, label: s, onKeyDown: z.onKeyDown, describedBy: le, className: "sd-v3__plot", children: [
        _ && g && /* @__PURE__ */ e("span", { className: "sd-chord__tag", children: g }),
        /* @__PURE__ */ a("svg", { width: re, height: J, role: "img", "aria-label": `${s}: ${Z} groups around a ring; ${ve.length} ribbons. ${o}`, children: [
          ve.map((X, _e) => {
            const E = bs(ae, X.i, X.j), f = ae.length > 0 && E || z.active === _e;
            if (_) {
              const ne = bs(O, X.i, X.j);
              return /* @__PURE__ */ e("path", { className: F("sd-chord__ribbon", i && !_ && "is-example", O.length > 0 && ne && "is-hot", !ne && "is-faded"), d: A(X.i, X.j), "data-pair": `${X.i}-${X.j}`, onClick: () => {
                z.clear(), Ne([X.i, X.j]);
              }, children: /* @__PURE__ */ e("title", { children: Na.ribbonName(h[X.i].name, h[X.j].name, `${X.v} ${r[1]}`, se) }) }, `${X.i}-${X.j}`);
            }
            return /* @__PURE__ */ e("path", { className: F("sd-chord__ribbon", i && "is-example", f && "is-hot", !E && "is-faded"), d: A(X.i, X.j), "data-pair": `${X.i}-${X.j}`, ...na(z, _e) }, `${X.i}-${X.j}`);
          }),
          h.map((X, _e) => {
            const E = b[_e] + x[_e] * de / 2, f = Math.cos(E), ne = u + (D + 14) * f, w = G + (D + 14) * Math.sin(E), be = Math.abs(f) < 0.3 ? "middle" : f > 0 ? "start" : "end", he = Math.sin(E) < -0.3;
            return /* @__PURE__ */ a("g", { children: [
              /* @__PURE__ */ e("path", { className: F("sd-chord__arc", ae.includes(_e) && "is-on"), d: c(_e) }),
              /* @__PURE__ */ e("text", { className: "sd-v3__strong", x: ne, y: he ? w - 18 : w + 6, textAnchor: be, children: I(_e) }),
              /* @__PURE__ */ a("text", { className: "sd-v3__muted", x: ne, y: he ? w - 2 : w + 22, textAnchor: be, children: [
                x[_e],
                " links"
              ] })
            ] }, X.name);
          })
        ] })
      ] })
    }
  );
}
function dt(s, t = 4) {
  const l = s.map((m, r) => ({ r: m, i: r })).sort((m, r) => r.r - m.r || m.i - r.i), i = [];
  for (const { r: m, i: r } of l) {
    let g = null;
    for (let _ = 0; !g && _ < 4e3; _ += 1) {
      const Q = _ === 0 ? 1 : Math.max(12, Math.ceil(_ / 2));
      for (let Z = 0; Z < Q; Z++) {
        const ve = Z / Q * 2 * Math.PI + _ * 0.37, ae = _ * Math.cos(ve), Ne = _ * Math.sin(ve);
        if (i.every((Y) => Math.hypot(Y.x - ae, Y.y - Ne) >= Y.r + m + t)) {
          g = { x: ae, y: Ne };
          break;
        }
      }
    }
    i.push({ ...g ?? { x: 0, y: 0 }, r: m, i: r });
  }
  const d = Math.min(...i.map((m) => m.x - m.r)), y = Math.max(...i.map((m) => m.x + m.r)), N = Math.min(...i.map((m) => m.y - m.r)), C = Math.max(...i.map((m) => m.y + m.r)), h = new Array(s.length);
  for (const m of i) h[m.i] = { x: m.x - (d + y) / 2, y: m.y - (N + C) / 2 };
  return h;
}
const Mn = 13, rt = 2.6;
function Gl({ title: s, subtitle: t, status: l, example: i, source: d, showText: y, className: N, areas: C, item: h, kickerReadout: m, rootTitle: r, circleLabels: g, stackedLabels: _, pickButtons: Q = !0, twin: Z, sizeKey: ve, tags: ae, boardLayout: Ne }) {
  var q, ye;
  C.length || Ae("CirclePack", "nothing to pack: give at least one area.");
  for (const n of C) {
    n.topics.length || Ae("CirclePack", `the area "${n.name}" holds no topics; leave it out and say so.`);
    for (const V of n.topics)
      (!Number.isInteger(V.count) || V.count < 1) && Ae("CirclePack", `"${V.name}" has ${V.count} ${h[1]}; each topic needs a whole count of 1 or more.`), (((q = V.findings) == null ? void 0 : q.length) ?? 0) > V.count && Ae("CirclePack", `"${V.name}" names ${V.findings.length} ${h[1]} but counts ${V.count}.`);
  }
  const [Y, le] = Pe({}), ce = C.map((n) => {
    const V = n.topics.map((Te) => Mn * Math.sqrt(Te.count)), we = dt(V, 5), ke = Math.max(...we.map((Te, p) => Math.hypot(Te.x, Te.y) + V[p])) + 12;
    return { rs: V, ps: we, R: ke };
  }), W = dt(ce.map((n) => n.R), 10), z = Math.max(...W.map((n, V) => Math.hypot(n.x, n.y) + ce[V].R)) + 6, I = (n) => n.topics.reduce((V, we) => V + we.count, 0), oe = C.reduce((n, V) => n + I(V), 0), x = [{ kind: "root", name: "All areas", x: 0, y: 0, r: z, count: oe }];
  C.forEach((n, V) => {
    const we = W[V];
    x.push({ kind: "area", name: n.name, x: we.x, y: we.y, r: ce[V].R, count: I(n), area: V }), n.topics.forEach((ke, Te) => {
      const p = ce[V].ps[Te];
      x.push({ kind: "topic", name: ke.name, x: we.x + p.x, y: we.y + p.y, r: ce[V].rs[Te], count: ke.count, area: V, topic: Te });
    });
  });
  const B = Y.topic !== void 0 ? x.find((n) => n.area === Y.area && n.topic === Y.topic) : Y.area !== void 0 ? x.find((n) => n.kind === "area" && n.area === Y.area) : x[0], D = B.kind === "root" ? x.filter((n) => n.kind === "area") : B.kind === "area" ? x.filter((n) => n.kind === "topic" && n.area === B.area) : [], { tid: j, rid: re, plotRef: J, width: u, pick: G } = ua(D.length, "panel", 720, "pack"), fe = u < 560, de = Math.min(560, u - 8), K = Ne ? Math.max(300, Math.floor(u) - 3) : de, b = Ne ? 480 : de, v = (Math.min(K, b) / 2 - 10) / B.r, P = (n) => K / 2 + (n.x - B.x) * v, A = (n) => b / 2 + (n.y - B.y) * v, c = G.active === null ? null : D[G.active] ?? null, R = (n) => {
    G.clear(), n.kind === "area" ? le({ area: n.area }) : n.kind === "topic" && le({ area: n.area, topic: n.topic });
  }, $ = () => {
    G.clear(), le(Y.topic !== void 0 ? { area: Y.area } : {});
  }, U = (n) => {
    if (n.key === "Enter" && c) {
      n.preventDefault(), R(c);
      return;
    }
    if (n.key === "Escape" && G.active === null && B.kind !== "root") {
      n.preventDefault(), $();
      return;
    }
    G.onKeyDown(n);
  }, o = (n) => `${n} ${n === 1 ? h[0] : h[1]}`, se = [{ name: "All areas", to: {} }];
  Y.area !== void 0 && se.push({ name: C[Y.area].short ?? C[Y.area].name, to: { area: Y.area } }), Y.topic !== void 0 && se.push({ name: C[Y.area].topics[Y.topic].name, to: Y });
  const O = (n) => C[n.area].topics[n.topic], M = B.kind === "topic" ? O(B).findings ?? [] : [], ee = B.kind === "topic" ? [] : D.map((n) => ({ name: n.kind === "area" ? C[n.area].name : n.name, n: n.count })), ge = 18, X = Math.min(fe ? u - 40 : 300, Math.max(...ee.map((n) => n.n), 1) * ge), _e = Math.min(ge, X / Math.max(1, ...ee.map((n) => n.n))), E = (n) => {
    const V = O(n), we = n.count;
    if (we > 30) return null;
    const ke = (n.r - rt - 2) / Math.sqrt(we);
    return Array.from({ length: we }, (Te, p) => {
      var Se;
      const me = ke * Math.sqrt(p + 0.5), te = p * 2.39996;
      return { x: n.x + me * Math.cos(te), y: n.y + me * Math.sin(te), named: p < (((Se = V.findings) == null ? void 0 : Se.length) ?? 0) };
    });
  }, f = B.kind === "root" ? { kicker: oa.allKicker, head: r ?? `${C.length} areas`, line: oa.rootLine(h[0]) } : B.kind === "area" ? { kicker: oa.areaKicker, head: B.name, line: oa.areaLine(o(B.count), D.length) } : { kicker: oa.topicKicker(C[B.area].short ?? C[B.area].name), head: B.name, line: oa.topicLine(o(B.count)) }, ne = /* @__PURE__ */ a("div", { className: "sd-v3__box", children: [
    Z ? /* @__PURE__ */ a("div", { className: "sd-pack__twinhead", children: [
      /* @__PURE__ */ e("span", { className: "sd-pack__twint", children: B.kind === "root" ? oa.byArea(h[1]) : B.kind === "area" ? oa.byTopic(h[1]) : oa.inTopic(h[1], B.name) }),
      i && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: oa.example })
    ] }) : /* @__PURE__ */ e("p", { className: "sd-v3__kicker", children: B.kind === "topic" ? `${B.name} · ${o(B.count)}` : `${B.kind === "root" ? "Areas" : `Topics in ${B.name}`} · bars to scale` }),
    B.kind === "topic" ? /* @__PURE__ */ a("ul", { children: [
      M.map((n) => /* @__PURE__ */ a("li", { children: [
        n.text,
        " ",
        /* @__PURE__ */ e(Fe, { kind: n.status })
      ] }, n.text)),
      B.count > M.length && /* @__PURE__ */ a("li", { children: [
        o(B.count - M.length),
        " with example wording only"
      ] })
    ] }) : /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ e("ul", { children: ee.map((n) => /* @__PURE__ */ a("li", { className: "sd-pack__bar", children: [
        /* @__PURE__ */ e("span", { children: n.name }),
        /* @__PURE__ */ a("svg", { width: X + 40, height: 16, "aria-hidden": "true", focusable: "false", children: [
          /* @__PURE__ */ e("rect", { className: "sd-pack__barfill", x: 0, y: 2, width: n.n * _e, height: 12 }),
          /* @__PURE__ */ e("text", { x: n.n * _e + 6, y: 13, children: n.n })
        ] }),
        /* @__PURE__ */ e("span", { className: "sd-vh", children: o(n.n) })
      ] }, n.name)) }),
      /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: Z ? oa.barNote(h[0], +_e.toFixed(1)) : `One ${h[0]} is ${+_e.toFixed(1)} px of bar, at every level.` })
    ] })
  ] }), w = /* @__PURE__ */ e(sa, { plotRef: J, label: s, onKeyDown: U, describedBy: re, className: "sd-v3__plot", children: /* @__PURE__ */ a("svg", { width: K, height: b, role: "img", "aria-label": `${s}: ${B.name}, ${o(B.count)}${D.length ? `, in ${D.length} ${B.kind === "root" ? "areas" : "topics"}` : ""}.${c ? ` Picked: ${c.name}.` : ""}`, children: [
    x.filter((n) => n.kind === "area").map((n) => /* @__PURE__ */ e("circle", { ...g && B.kind === "root" ? { role: "img", "aria-label": oa.zoomArea(n.name, o(n.count), C[n.area].topics.length) } : {}, className: F("sd-pack__area", B.kind === "root" && G.active === D.indexOf(n) && "is-on"), cx: P(n), cy: A(n), r: n.r * v, "data-area": n.name, ...B.kind === "root" ? { ...na(G, D.indexOf(n)), onClick: () => R(n) } : {} }, `a${n.area}`)),
    x.filter((n) => n.kind === "topic").map((n) => {
      var V;
      return /* @__PURE__ */ a("g", { children: [
        /* @__PURE__ */ e("circle", { ...g && B.kind === "area" && n.area === B.area ? { role: "img", "aria-label": oa.zoomTopic(n.name, o(n.count)) } : {}, className: F("sd-pack__topic", B.kind === "area" && D.indexOf(n) === G.active && "is-on"), cx: P(n), cy: A(n), r: n.r * v, "data-topic": n.name, ...B.kind === "area" && n.area === B.area ? { ...na(G, D.indexOf(n)), onClick: () => R(n) } : B.kind === "root" ? { onClick: () => R(x.find((we) => we.kind === "area" && we.area === n.area)) } : {} }),
        (V = E(n)) == null ? void 0 : V.map((we, ke) => /* @__PURE__ */ e("circle", { className: F("sd-pack__dot", we.named && "is-named"), cx: K / 2 + (we.x - B.x) * v, cy: b / 2 + (we.y - B.y) * v, r: rt * v }, ke)),
        !E(n) && /* @__PURE__ */ e("text", { x: P(n), y: A(n) + 5, textAnchor: "middle", children: n.count })
      ] }, `t${n.area}-${n.topic}`);
    }),
    _ && B.kind !== "topic" && D.map((n) => /* @__PURE__ */ a("g", { className: "sd-pack__stack", children: [
      /* @__PURE__ */ e("text", { className: "sd-v3__strong sd-pack__label", x: P(n), y: A(n) - n.r * v + 20, textAnchor: "middle", children: n.kind === "area" ? C[n.area].short ?? n.name : n.name }),
      /* @__PURE__ */ e("text", { className: "sd-pack__label sd-pack__count", x: P(n), y: A(n) + n.r * v - 9, textAnchor: "middle", children: o(n.count) })
    ] }, `s${n.area}-${n.topic ?? ""}`)),
    !_ && B.kind === "root" && x.filter((n) => n.kind === "area").map((n) => /* @__PURE__ */ a("text", { className: "sd-v3__strong sd-pack__label", x: P(n), y: Math.max(16, A(n) - n.r * v - 6), textAnchor: "middle", children: [
      C[n.area].short ?? n.name,
      " · ",
      n.count
    ] }, `l${n.area}`)),
    !_ && B.kind === "area" && D.map((n) => /* @__PURE__ */ a("text", { className: "sd-v3__strong sd-pack__label", x: P(n), y: A(n) - n.r * v - 6, textAnchor: "middle", children: [
      n.name,
      " · ",
      n.count
    ] }, `l${n.topic}`))
  ] }) }), be = !fe && /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("svg", { width: 14, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-pack__dot is-named", cx: 7, cy: 7, r: 5 }) }),
      h[0][0].toUpperCase(),
      h[0].slice(1),
      " with its own wording"
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("svg", { width: 14, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-pack__dot", cx: 7, cy: 7, r: 5 }) }),
      "Example ",
      h[0]
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("svg", { width: 22, height: 22, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-pack__topic", cx: 11, cy: 11, r: 9 }) }),
      "Topic, area to scale"
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("svg", { width: 22, height: 22, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-pack__area", cx: 11, cy: 11, r: 9 }) }),
      "Area, a container only"
    ] })
  ] }), he = !fe && ve && /* @__PURE__ */ a("div", { className: "sd-pack__sizekey", children: [
    /* @__PURE__ */ e("p", { className: "sd-icicle__lab", children: oa.sizeKeyHead }),
    /* @__PURE__ */ a("div", { className: "sd-pack__skrow", children: [
      /* @__PURE__ */ a("svg", { width: 104, height: 76, viewBox: "0 0 104 76", "aria-hidden": "true", focusable: "false", children: [
        /* @__PURE__ */ e("circle", { className: "sd-pack__topic", cx: 18, cy: 56, r: 12 }),
        /* @__PURE__ */ e("circle", { className: "sd-pack__topic", cx: 72, cy: 38, r: 26.8 }),
        /* @__PURE__ */ e("text", { className: "sd-pack__sk", x: 18, y: 61, textAnchor: "middle", children: "1" }),
        /* @__PURE__ */ e("text", { className: "sd-pack__sk", x: 72, y: 43, textAnchor: "middle", children: "5" })
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-pack__sktext", children: oa.sizeKeyText })
    ] })
  ] }), k = !fe && m && /* @__PURE__ */ a("div", { className: "sd-icicle__ro", id: re, "aria-live": "polite", children: [
    /* @__PURE__ */ e("span", { className: "sd-icicle__rok", children: f.kicker }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__roh", children: f.head }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__rol", children: f.line })
  ] }), H = B.kind === "root" ? oa.byArea(h[1]) : B.kind === "area" ? oa.byTopic(h[1]) : oa.inTopic(h[1], B.name), ue = B.kind === "topic" ? `Back to ${C[B.area].short ?? C[B.area].name}` : "Back to all areas", S = /* @__PURE__ */ a("div", { className: "sd-pack__phone", children: [
    /* @__PURE__ */ a("div", { className: "sd-pack__twinhead", children: [
      /* @__PURE__ */ e("span", { className: "sd-pack__twint", children: H }),
      i && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: oa.example })
    ] }),
    B.kind === "topic" ? /* @__PURE__ */ a("ul", { className: "sd-pack__finds", children: [
      M.map((n) => /* @__PURE__ */ a("li", { children: [
        n.text,
        " ",
        /* @__PURE__ */ e(Fe, { kind: n.status })
      ] }, n.text)),
      B.count > M.length && /* @__PURE__ */ a("li", { children: [
        o(B.count - M.length),
        " with example wording only"
      ] })
    ] }) : /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ e("ul", { className: "sd-pack__rows", children: ee.map((n) => /* @__PURE__ */ a("li", { className: "sd-pack__row", children: [
        /* @__PURE__ */ e("span", { children: n.name }),
        /* @__PURE__ */ e("svg", { width: "100%", height: 16, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-pack__barex", x: 0, y: 2, width: n.n * 18, height: 12 }) }),
        /* @__PURE__ */ e("span", { className: "sd-pack__rn", children: n.n }),
        /* @__PURE__ */ e("span", { className: "sd-vh", children: o(n.n) })
      ] }, n.name)) }),
      /* @__PURE__ */ e("p", { className: "sd-pack__scale", children: oa.barNote(h[0], 18) })
    ] })
  ] });
  return Ne ? /* @__PURE__ */ a(Qe, { tid: j, title: s, subtitle: t, text: ne, showText: !1, className: F("sd-pack sd-v3 sd-pack--board", N), children: [
    /* @__PURE__ */ a("div", { className: "sd-pack__bgrid", children: [
      /* @__PURE__ */ a("div", { className: "sd-pack__bmain", children: [
        /* @__PURE__ */ a("div", { className: "sd-pack__tool", children: [
          /* @__PURE__ */ a("div", { className: "sd-pack__nav", children: [
            /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", disabled: B.kind === "root", onClick: $, children: ue }),
            /* @__PURE__ */ e("nav", { className: "sd-icicle__crumbs", "aria-label": "Where you are", children: /* @__PURE__ */ e("ol", { children: se.map((n, V) => /* @__PURE__ */ e("li", { children: V === se.length - 1 ? /* @__PURE__ */ e("span", { "aria-current": "true", children: n.name }) : /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => {
              G.clear(), le(n.to);
            }, children: n.name }) }, n.name)) }) })
          ] }),
          ae
        ] }),
        fe ? S : /* @__PURE__ */ a(Me, { children: [
          w,
          be
        ] })
      ] }),
      !fe && /* @__PURE__ */ a("div", { className: "sd-pack__bside", children: [
        k,
        he,
        /* @__PURE__ */ e("p", { className: "sd-icicle__lab", children: oa.twinLab }),
        S
      ] })
    ] }),
    /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
      "A topic circle’s area is drawn to its ",
      h[1],
      "; area circles are containers only, not to scale. Eyes read width, not area, so read exact sizes from the bars."
    ] })
  ] }) : /* @__PURE__ */ e(
    Qe,
    {
      tid: j,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      tags: ae,
      source: d,
      showText: fe || Z ? !1 : y,
      className: F("sd-pack sd-v3", N),
      controls: /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", disabled: B.kind === "root", onClick: $, children: B.kind === "topic" ? `Back to ${C[B.area].short ?? C[B.area].name}` : "Back to all areas" }),
        /* @__PURE__ */ e("nav", { className: "sd-icicle__crumbs", "aria-label": "Where you are", children: /* @__PURE__ */ e("ol", { children: se.map((n, V) => /* @__PURE__ */ e("li", { children: V === se.length - 1 ? /* @__PURE__ */ e("span", { "aria-current": "true", children: n.name }) : /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => {
          G.clear(), le(n.to);
        }, children: n.name }) }, n.name)) }) }),
        !fe && Q && D.length > 0 && /* @__PURE__ */ e(Ha, { what: "circle", onPrev: G.prev, onNext: G.next, onClear: G.clear, canClear: G.active !== null })
      ] }),
      text: ne,
      after: /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "A topic circle’s area is drawn to its ",
          h[1],
          "; area circles are containers only, not to scale. Eyes read width, not area, so read exact sizes from the bars."
        ] }),
        k,
        !fe && !m && /* @__PURE__ */ e(la, { mode: "panel", id: re, hint: "Pick a circle; Enter zooms in, Escape goes out.", data: c ? { value: o(c.count), label: c.kind === "area" ? `${c.name}: ${C[c.area].topics.length} topics. The area circle is a container, not to scale.` : `${c.name}, in ${C[c.area].name}. Its area is drawn to scale.${((ye = O(c).findings) == null ? void 0 : ye.length) ?? 0 ? ` ${O(c).findings.length} with their own wording.` : ""}`, status: i ? "illustrative" : l, statusText: i ? "Example count" : void 0 } : null, pinned: G.pinned, onClose: G.clear }),
        he,
        Z && !fe && ne,
        be
      ] }),
      children: fe ? ne : /* @__PURE__ */ a("div", { className: "sd-v3__body", children: [
        w,
        /* @__PURE__ */ a("div", { className: "sd-v3__side", children: [
          B.kind === "topic" ? ne : null,
          /* @__PURE__ */ e("p", { className: "sd-chart__note", children: B.kind === "topic" ? `Every dot is one ${h[0]}.` : "Click a circle, or pick it and press Enter, to zoom one level in." })
        ] })
      ] })
    }
  );
}
function Zl({ title: s, nodes: t, subject: l, proposal: i = !0, onDecide: d, className: y, drawn: N, aside: C }) {
  const h = new Map(t.map((c) => [c.id, c]));
  h.size !== t.length && Ae("DecisionTree", "every node needs its own id.");
  const m = /* @__PURE__ */ new Set();
  for (const c of t) if (c.kind === "question") for (const R of c.answers)
    h.has(R.to) || Ae("DecisionTree", `the answer "${R.label}" to "${c.text}" leads to "${R.to}", which is not drawn.`), m.has(R.to) && Ae("DecisionTree", `"${R.to}" is reached from two answers. Each node sits in one place in the tree; repeat an outcome with its own id.`), m.add(R.to);
  const r = t[0];
  r.kind !== "question" && Ae("DecisionTree", "the walk starts on a question.");
  const g = ia(void 0, "dtree"), [_, Q] = ma(900), [Z, ve] = ma(600), ae = Q < 640, [Ne, Y] = Pe([]), le = Ne.length ? h.get(Ne[Ne.length - 1].node).answers[Ne[Ne.length - 1].answer].to : r.id, ce = h.get(le), W = Ne.map((c) => {
    const R = h.get(c.node);
    return { question: R.text, answer: R.answers[c.answer].label };
  }), z = /* @__PURE__ */ new Set([r.id, ...Ne.map((c) => h.get(c.node).answers[c.answer].to)]), I = (c) => {
    if (ce.kind !== "question") return;
    const R = [...Ne, { node: ce.id, answer: c }];
    Y(R);
    const $ = h.get(ce.answers[c].to);
    $.kind === "outcome" && (d == null || d($.word, [...W, { question: ce.text, answer: ce.answers[c].label }]));
  }, oe = (c) => c.kind === "outcome" ? 1 : c.answers.reduce((R, $) => R + oe(h.get($.to)), 0), x = (c) => c.kind === "outcome" ? 0 : 1 + Math.max(...c.answers.map((R) => x(h.get(R.to)))), B = !!N && t.every((c) => c.at), D = oe(r), re = B ? 700 : Math.max(ve - 20, D * 100 + 20), J = (re - 20) / D, u = 96, G = /* @__PURE__ */ new Map(), fe = (c, R, $) => {
    const U = oe(c) * J;
    if (G.set(c.id, { x: R + U / 2, y: 24 + $ * u }), c.kind === "question") {
      let o = R;
      for (const se of c.answers) {
        const O = h.get(se.to);
        fe(O, o, $ + 1), o += oe(O) * J;
      }
    }
  };
  B ? t.forEach((c) => G.set(c.id, { x: c.at.x, y: c.at.y })) : fe(r, 10, 0);
  const de = B ? 458 : 24 + x(r) * u + 40, K = (c) => {
    if (B) {
      const $ = c.at;
      return { w: $.w, h: $.h, lines: c.kind === "outcome" ? [c.word.toUpperCase()] : ss(c.text, $.w - 20, 15, 3) ?? [c.text] };
    }
    if (c.kind === "outcome") return { w: Math.max(86, De(c.word.toUpperCase(), 14) + 28), h: 36, lines: [c.word.toUpperCase()] };
    const R = ss(c.text, Math.min(200, Math.max(110, J * Math.min(2, oe(c)) - 24)), 14, 3) ?? [c.text];
    return { w: Math.min(220, Math.max(...R.map(($) => De($, 14))) + 24), h: R.length * 18 + 18, lines: R };
  }, b = t.filter((c) => c.kind === "outcome").filter((c, R, $) => $.findIndex((U) => U.word === c.word) === R), v = /* @__PURE__ */ e("div", { ref: Z, className: B ? void 0 : "sd-dtree__map", tabIndex: 0, role: "region", "aria-label": `${s}: the map. The walk beside it asks the same questions.`, children: /* @__PURE__ */ a("svg", { width: re, height: de, "aria-hidden": "true", focusable: "false", children: [
    t.filter((c) => c.kind === "question").flatMap((c) => c.answers.map((R) => {
      const $ = G.get(c.id), U = G.get(R.to), o = K(c), se = z.has(c.id) && z.has(R.to), O = ($.y + o.h + U.y) / 2;
      return /* @__PURE__ */ a("g", { className: F("sd-dtree__edge", se && "is-lit"), children: [
        /* @__PURE__ */ e("path", { d: `M${$.x} ${$.y + o.h}C${$.x} ${O} ${U.x} ${O} ${U.x} ${U.y}` }),
        B && /* @__PURE__ */ e("rect", { fill: "var(--paper)", x: ($.x + U.x) / 2 - De(R.label, 13) / 2 - 6, y: O - 9, width: De(R.label, 13) + 12, height: 18 }),
        /* @__PURE__ */ e("text", { x: B ? ($.x + U.x) / 2 : ($.x + U.x) / 2 + (U.x < $.x - 1 ? -6 : 6), y: B ? O + 4 : O - 2, textAnchor: B ? "middle" : U.x < $.x - 1 ? "end" : "start", children: R.label })
      ] }, `${c.id}-${R.to}`);
    })),
    t.map((c) => {
      const R = G.get(c.id), $ = K(c);
      return /* @__PURE__ */ a("g", { className: F("sd-dtree__node", c.kind === "outcome" ? "is-outcome" : "is-question", z.has(c.id) && "is-path", c.id === le && "is-now"), "data-node": c.id, children: [
        /* @__PURE__ */ e("rect", { x: R.x - $.w / 2, y: R.y, width: $.w, height: $.h, rx: c.kind === "outcome" ? $.h / 2 : 6 }),
        $.lines.map((U, o) => /* @__PURE__ */ e("text", { x: R.x, y: B ? R.y + $.h / 2 - $.lines.length * 19 / 2 + 14 + o * 19 : R.y + 22 + o * 18 - (c.kind === "outcome" ? 1 : 0), textAnchor: "middle", children: U }, o))
      ] }, c.id);
    })
  ] }) }), P = /* @__PURE__ */ a("div", { className: "sd-dtree__walk", children: [
    l && /* @__PURE__ */ a("div", { className: "sd-dtree__subject", children: [
      /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: "Deciding for" }),
      l
    ] }),
    /* @__PURE__ */ a("ol", { className: "sd-dtree__trail", "aria-label": "Your answers so far", children: [
      /* @__PURE__ */ e("li", { children: "Start" }),
      W.map((c, R) => /* @__PURE__ */ a("li", { children: [
        c.question,
        " ",
        /* @__PURE__ */ e("strong", { children: c.answer })
      ] }, R))
    ] }),
    /* @__PURE__ */ e("div", { "aria-live": "polite", className: "sd-dtree__step", children: ce.kind === "question" ? /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ a("p", { className: "sd-fish__kicker", children: [
        "Question ",
        Ne.length + 1
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-dtree__q", children: ce.text }),
      ce.help && /* @__PURE__ */ e("p", { className: "sd-dtree__help", children: ce.help }),
      /* @__PURE__ */ e("div", { className: "sd-dtree__answers", children: ce.answers.map((c, R) => {
        const $ = h.get(c.to);
        return /* @__PURE__ */ a("button", { type: "button", className: "sd-dtree__answer", onClick: () => I(R), children: [
          /* @__PURE__ */ e("span", { children: c.label }),
          /* @__PURE__ */ e("span", { className: "sd-dtree__leads", children: $.kind === "outcome" ? `leads to ${$.word}` : "leads to a question" })
        ] }, c.label);
      }) })
    ] }) : /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ e("p", { className: "sd-fish__kicker", children: "Next action" }),
      /* @__PURE__ */ e("p", { className: "sd-dtree__word", children: ce.word }),
      /* @__PURE__ */ e("p", { className: "sd-dtree__help", children: ce.meaning }),
      /* @__PURE__ */ a("p", { className: "sd-dtree__because", children: [
        /* @__PURE__ */ e("strong", { children: "Because" }),
        " ",
        W.map((c) => `${c.question.replace(/\?$/, "")}: ${c.answer.toLowerCase()}`).join("; "),
        "."
      ] }),
      ce.note && /* @__PURE__ */ e("p", { className: "sd-dtree__note", children: ce.note })
    ] }) }),
    /* @__PURE__ */ a("div", { className: "sd-dtree__nav", children: [
      /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: () => Y(Ne.slice(0, -1)), disabled: !Ne.length, children: "Back one step" }),
      /* @__PURE__ */ e(Ue, { variant: "quiet", onClick: () => Y([]), disabled: !Ne.length, children: "Start again" })
    ] })
  ] }), A = /* @__PURE__ */ e("ul", { className: "sd-dtree__outcomes", children: b.map((c) => /* @__PURE__ */ a("li", { children: [
    /* @__PURE__ */ e("strong", { children: c.word }),
    " ",
    c.meaning
  ] }, c.word)) });
  return B ? /* @__PURE__ */ a("section", { className: F("sd-dtree sd-dtree--drawn", y), "aria-labelledby": g, ref: _, children: [
    /* @__PURE__ */ e("h2", { className: "sd-vh", id: g, children: s }),
    /* @__PURE__ */ a("div", { className: "sd-board__cols sd-board__cols--2phone", children: [
      /* @__PURE__ */ a("div", { className: "sd-board__cell", children: [
        i && /* @__PURE__ */ a("p", { className: "sd-dtree__tag", children: [
          /* @__PURE__ */ e(Fe, { kind: "proposal" }),
          " questions to agree"
        ] }),
        /* @__PURE__ */ e("div", { className: "sd-board__cell--framed sd-dtree__panel", children: v }),
        A
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-board__cell", children: [
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: "Walk it · phone width (390)" }),
        P,
        C
      ] })
    ] })
  ] }) : /* @__PURE__ */ a("section", { className: F("sd-dtree", y), "aria-labelledby": g, ref: _, children: [
    /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: g, children: s }),
      i && /* @__PURE__ */ a("p", { className: "sd-dtree__tag", children: [
        /* @__PURE__ */ e(Fe, { kind: "proposal" }),
        " questions to agree"
      ] })
    ] }),
    /* @__PURE__ */ a("div", { className: F("sd-dtree__body", ae && "is-phone"), children: [
      !ae && v,
      P
    ] }),
    A
  ] });
}
function Xl({ answer: s = "Yes", back: t = "Back", className: l }) {
  return /* @__PURE__ */ a("div", { className: F("sd-dtree__states", l), children: [
    /* @__PURE__ */ a("span", { className: "sd-dtree__state", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtree__answer", children: s }),
      "default"
    ] }),
    /* @__PURE__ */ a("span", { className: "sd-dtree__state", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtree__answer", "data-force": "hover", children: s }),
      "hover"
    ] }),
    /* @__PURE__ */ a("span", { className: "sd-dtree__state", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtree__answer", "data-force": "focus", children: s }),
      "focus"
    ] }),
    /* @__PURE__ */ a("span", { className: "sd-dtree__state", children: [
      /* @__PURE__ */ e("button", { type: "button", className: "sd-dtree__answer", disabled: !0, children: t }),
      "disabled"
    ] })
  ] });
}
const Cn = [0.25, 0.5, 1, 2, 3], is = [10, 14, 20];
function ct(s) {
  const t = s.reduce((i, d) => i + d, 0) / s.length;
  return (Math.sqrt(s.reduce((i, d) => i + (d - t) ** 2, 0) / s.length) || 1) * s.length ** (-1 / 6);
}
function ht(s, t, l, i, d) {
  let y = "", N = null, C = null;
  const h = (m, r) => m === r ? 0.5 : (t - m) / (r - m);
  for (let m = 0; m < s.length - 1; m++) for (let r = 0; r < s[0].length - 1; r++) {
    const g = s[m][r], _ = s[m][r + 1], Q = s[m + 1][r + 1], Z = s[m + 1][r], ve = (g >= t ? 8 : 0) | (_ >= t ? 4 : 0) | (Q >= t ? 2 : 0) | (Z >= t ? 1 : 0);
    if (ve === 0 || ve === 15) continue;
    const ae = l + r * d, Ne = i + m * d, Y = {
      t: [ae + h(g, _) * d, Ne],
      r: [ae + d, Ne + h(_, Q) * d],
      b: [ae + h(Z, Q) * d, Ne + d],
      l: [ae, Ne + h(g, Z) * d]
    }, le = {
      1: [["l", "b"]],
      2: [["b", "r"]],
      3: [["l", "r"]],
      4: [["t", "r"]],
      5: [["l", "t"], ["b", "r"]],
      6: [["t", "b"]],
      7: [["l", "t"]],
      8: [["l", "t"]],
      9: [["t", "b"]],
      10: [["l", "b"], ["t", "r"]],
      11: [["t", "r"]],
      12: [["l", "r"]],
      13: [["b", "r"]],
      14: [["l", "b"]]
    };
    for (const [ce, W] of le[ve]) {
      const z = Y[ce], I = Y[W];
      y += `M${z[0].toFixed(1)} ${z[1].toFixed(1)}L${I[0].toFixed(1)} ${I[1].toFixed(1)}`;
      for (const oe of [z, I])
        (!N || oe[1] < N[1]) && (N = oe), (!C || oe[1] > C[1]) && (C = oe);
    }
  }
  return { d: y, top: N, bottom: C };
}
function Sn(s, t, l, i) {
  const d = Math.sqrt(3) * t, y = 1.5 * t, N = /* @__PURE__ */ new Map();
  for (const C of s) {
    const h = Math.round((C[1] - i) / y), m = Math.round((C[0] - l) / d);
    let r = null;
    for (let _ = h - 1; _ <= h + 1; _++) {
      const Q = (_ % 2 + 2) % 2 ? d / 2 : 0;
      for (let Z = m - 1; Z <= m + 1; Z++) {
        const ve = l + Q + Z * d, ae = i + _ * y, Ne = (C[0] - ve) ** 2 + (C[1] - ae) ** 2;
        (!r || Ne < r.dd) && (r = { dd: Ne, cx: ve, cy: ae, k: `${_},${Z}` });
      }
    }
    const g = N.get(r.k) ?? { cx: r.cx, cy: r.cy, n: 0 };
    g.n++, N.set(r.k, g);
  }
  return [...N.values()].sort((C, h) => C.cx - h.cx || C.cy - h.cy);
}
const An = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"];
function Ql({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, points: h, x: m, y: r, item: g, tags: _, textToggle: Q, hexPicker: Z, maxPlotWidth: ve, readoutNames: ae, viewLabels: Ne = ["Dots only", "Dots and contours", "Hexbin"], widthWords: Y, okText: le, boardLayout: ce, subject: W }) {
  h.length < 30 && Ae("DensityPlot", `${h.length} points are few enough to show one by one; use a scatter plot.`);
  for (const ie of [m, r]) ie.max > ie.min || Ae("DensityPlot", `the ${ie.label} scale must run from low to high.`);
  h.forEach((ie, T) => {
    Xe("DensityPlot", ie[0], `point ${T + 1} across`), Xe("DensityPlot", ie[1], `point ${T + 1} up`), (ie[0] < m.min || ie[0] > m.max || ie[1] < r.min || ie[1] > r.max) && Ae("DensityPlot", `point ${T + 1} (${ie[0]}, ${ie[1]}) is off the drawn scales; nothing is clipped silently.`);
  });
  const { tid: z, rid: I, plotRef: oe, width: x } = ua(0, "panel", 720, "dens"), B = x < 560, [D, j] = Pe(null), re = D ?? (B ? "hex" : "contour"), [J, u] = Pe(2), [G, fe] = Pe(!1), [de, K] = Pe(1), b = 56, v = 16, P = Math.max(240, Math.min(ve ?? 1 / 0, x - b - (ce ? 16 : 20))), A = B && !ce ? 260 : 300, c = Ie([m.min, m.max], [b, b + P]), R = Ie([r.min, r.max], [v + A, v]), $ = Xa(() => h.map((ie) => [c(ie[0]), R(ie[1])]), [h, P, A]), U = Xa(() => [ct($.map((ie) => ie[0])), ct($.map((ie) => ie[1]))], [$]), o = Xa(() => {
    const ie = Cn[J], T = U[0] * ie, pe = U[1] * ie, Be = (Ke, ra) => {
      let Aa = 0;
      for (const La of $) {
        const Ia = (Ke - La[0]) / T, ps = (ra - La[1]) / pe, Zs = Ia * Ia + ps * ps;
        Zs < 30 && (Aa += Math.exp(-0.5 * Zs));
      }
      return Aa;
    }, Le = $.map((Ke) => Be(Ke[0], Ke[1])).sort((Ke, ra) => Ke - ra), xe = 8, Ce = b - xe, Ve = v - xe, $e = Math.ceil((P + 2 * xe) / xe), He = Math.ceil((A + 2 * xe) / xe), We = [];
    for (let Ke = 0; Ke <= He; Ke++) {
      const ra = [];
      for (let Aa = 0; Aa <= $e; Aa++) ra.push(Be(Ce + Aa * xe, Ve + Ke * xe));
      We.push(ra);
    }
    return { c50: ht(We, Le[Math.floor(Le.length * 0.5)], Ce, Ve, xe), c90: ht(We, Le[Math.floor(Le.length * 0.1)], Ce, Ve, xe) };
  }, [$, J, U, P, A]), se = is[de], O = Xa(() => Sn($, se, b, v), [$, se]), M = O.reduce((ie, T, pe) => T.n > O[ie].n ? pe : ie, 0), [ee, ge] = Pe(null), X = ee !== null && ee < O.length ? ee : M, _e = O[X], E = O[M].n, f = 5, ne = (ie) => Math.min(f - 1, Math.floor((ie - 1) / E * f)), w = (ie) => {
    const T = Math.floor(ie * E / f) + 1, pe = Math.floor((ie + 1) * E / f);
    return T >= pe ? `${pe}` : `${T}–${pe}`;
  }, be = (ie) => m.unit === "%" ? `${ea(ie, "international", m.digits ?? 0)}%` : `${ea(ie, "international", m.digits ?? 0)} ${m.unit}`, he = (ie) => r.unit === "%" ? `${ea(ie, "international", r.digits ?? 1)}%` : `${ea(ie, "international", r.digits ?? 1)} ${r.unit}`, k = (ie) => `M${[0, 1, 2, 3, 4, 5].map((T) => {
    const pe = (-90 + T * 60) * Math.PI / 180;
    return `${(ie.cx + Math.cos(pe) * se).toFixed(1)} ${(ie.cy + Math.sin(pe) * se).toFixed(1)}`;
  }).join("L")}Z`, H = (ie) => ge((ie % O.length + O.length) % O.length), ue = (ie, T) => {
    let pe = null;
    O.forEach((Be, Le) => {
      if (Le === X) return;
      const xe = Be.cx - _e.cx, Ce = Be.cy - _e.cy, Ve = xe * ie + Ce * T, $e = Math.abs(xe * T - Ce * ie);
      if (Ve <= 0 || $e > Ve * 1.2) return;
      const He = Ve + $e * 2;
      (!pe || He < pe.dd) && (pe = { dd: He, i: Le });
    }), pe && H(pe.i);
  }, S = (ie) => {
    if (re !== "hex" && !Z) return;
    const T = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (T[ie.key]) ue(...T[ie.key]);
    else if (ie.key === "Home") H(0);
    else if (ie.key === "End") H(O.length - 1);
    else if (ie.key === "Enter" || ie.key === " ") H(M);
    else return;
    ie.preventDefault();
  }, q = h.length, ye = i ? " example" : "", n = `${(An[_e.n] ?? String(_e.n)).replace(/^./, (ie) => ie.toUpperCase())} ${_e.n === 1 ? g[0] : g[1]} in this hex`, V = `${Mt(_e.n, q)} of the ${q}${ye} ${g[1]}. ${(ae == null ? void 0 : ae[0]) ?? m.label} about ${be(Math.max(m.min, c.domain[0] + (_e.cx - se - b) / P * (m.max - m.min)))}–${be(Math.min(m.max, c.domain[0] + (_e.cx + se - b) / P * (m.max - m.min)))}, ${(ae == null ? void 0 : ae[1]) ?? r.label.toLowerCase()} about ${he(Math.max(r.min, r.max - (_e.cy + se - v) / A * (r.max - r.min)))}–${he(Math.min(r.max, r.max - (_e.cy - se - v) / A * (r.max - r.min)))}. ${X === M ? "This is the busiest hex." : `The busiest hex holds ${E}.`}`, we = (Y ?? ["a quarter of the standard rule", "half the standard rule", "the standard rule (default)", "twice the standard rule", "three times the standard rule"])[J], ke = J === 2 ? null : J < 2 ? `Narrow: contours start to circle single ${Z ? g[1] : "points"}. Small islands here are likely noise, not bunches.` : "Wide: bunches blur into one. A real gap between them can vanish from the picture.", Te = de === 1 ? null : de === 0 ? "Small hexes: counts split into noise, and most hexes hold one or two." : "Large hexes: nearby bunches merge into one hex, and a gap between them can vanish.", p = Array.from({ length: 5 }, (ie, T) => [m.min + (m.max - m.min) * T / 5, m.min + (m.max - m.min) * (T + 1) / 5]), me = Array.from({ length: 6 }, (ie, T) => [r.max - (r.max - r.min) * (T + 1) / 6, r.max - (r.max - r.min) * T / 6]), te = (ie, T, pe) => ie >= T[0] && (ie < T[1] || pe && ie <= T[1]), Se = ba(m.min, m.max, B ? 3 : 5).filter((ie) => ie <= m.max), qe = ba(r.min, r.max, 4).filter((ie) => ie <= r.max), L = { dots: Ne[0], contour: Ne[1], hex: Ne[2] }[re], Oe = y ?? /* @__PURE__ */ e(
    aa,
    {
      caption: `${g[1][0].toUpperCase()}${g[1].slice(1)} in each band of ${m.label.toLowerCase()} (across) and ${r.label.toLowerCase()} (up).${i ? " Example data," : ""} ${q} ${g[1]}.`,
      columns: [r.label, ...p.map((ie) => `${be(ie[0])}–${be(ie[1])}`)],
      rows: me.map((ie, T) => [`${he(ie[0])}–${he(ie[1])}`, ...p.map((pe, Be) => String(h.filter((Le) => te(Le[0], pe, Be === 4) && te(Le[1], ie, T === 0)).length))])
    }
  ), Re = re === "hex" || !!Z, Ee = /* @__PURE__ */ a("div", { className: "sd-v3__row", children: [
    /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => H(X - 1), children: "Previous hex" }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => H(M), children: "Busiest hex" }),
    /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => H(X + 1), children: "Next hex" })
  ] }), je = Q && G ? /* @__PURE__ */ e("div", { className: "sd-dens__twin", children: Oe }) : /* @__PURE__ */ e(sa, { plotRef: oe, label: `${s}, ${L}${Re ? ". Arrow keys move between hexes, Home and End go to the ends, Enter goes to the busiest" : ""}`, onKeyDown: S, describedBy: Re ? I : void 0, className: "sd-v3__plot", children: /* @__PURE__ */ a("svg", { width: b + P + (ce ? 16 : 20), height: v + A + (ce ? 24 : 46), role: "img", "aria-label": `${L} of ${q}${ye} ${g[1]}: ${m.label.toLowerCase()} ${be(m.min)} to ${be(m.max)} across, ${r.label.toLowerCase()} ${he(r.min)} to ${he(r.max)} up.${re === "hex" ? ` ${n}.` : ""}`, children: [
    Se.map((ie) => /* @__PURE__ */ a("g", { children: [
      /* @__PURE__ */ e("line", { className: "sd-dens__grid", x1: c(ie), x2: c(ie), y1: v, y2: v + A }),
      /* @__PURE__ */ e("text", { className: "sd-v3__muted", x: c(ie), y: v + A + 18, textAnchor: "middle", children: be(ie) })
    ] }, `x${ie}`)),
    qe.map((ie) => /* @__PURE__ */ a("g", { children: [
      /* @__PURE__ */ e("line", { className: "sd-dens__grid", x1: b, x2: b + P, y1: R(ie), y2: R(ie) }),
      /* @__PURE__ */ e("text", { className: "sd-v3__muted", x: b - 6, y: R(ie) + 4, textAnchor: "end", children: he(ie) })
    ] }, `y${ie}`)),
    ce && /* @__PURE__ */ e("path", { className: "sd-dens__axis", d: `M${b} ${v}V${v + A}H${b + P}` }),
    !ce && /* @__PURE__ */ a("text", { className: "sd-v3__muted", x: b, y: v + A + 40, children: [
      m.label,
      " across · ",
      r.label.toLowerCase(),
      " up",
      r.min > 0 ? ` · up starts at ${he(r.min)}` : ""
    ] }),
    re === "hex" ? /* @__PURE__ */ a(Me, { children: [
      O.map((ie, T) => /* @__PURE__ */ e("path", { className: F("sd-dens__hex", `sd-dens__hex--${ne(ie.n) + 1}`), d: k(ie), onClick: () => H(T), "data-n": ie.n }, T)),
      /* @__PURE__ */ e("path", { className: "sd-dens__picked", d: k(_e) })
    ] }) : /* @__PURE__ */ a(Me, { children: [
      $.map((ie, T) => /* @__PURE__ */ e("circle", { className: F("sd-dens__dot", re === "contour" && "is-under"), cx: ie[0], cy: ie[1], r: 2.4 }, T)),
      re === "contour" && /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e("path", { className: "sd-dens__c90", d: o.c90.d }),
        /* @__PURE__ */ e("path", { className: "sd-dens__c50", d: o.c50.d }),
        o.c90.top && /* @__PURE__ */ a("text", { className: "sd-dens__clabel", x: o.c90.top[0], y: Math.max(v + 12, o.c90.top[1] - 6), textAnchor: "middle", children: [
          "9 in 10 ",
          g[1]
        ] }),
        o.c50.bottom && /* @__PURE__ */ a("text", { className: "sd-dens__clabel", x: o.c50.bottom[0], y: Math.min(v + A - 4, o.c50.bottom[1] + 16), textAnchor: "middle", children: [
          "half of ",
          g[1]
        ] })
      ] })
    ] }),
    Z && re !== "hex" && /* @__PURE__ */ e("path", { className: "sd-dens__picked", d: k(_e) })
  ] }) });
  if (ce) {
    const ie = W ? `${W} ` : "", T = Array.from({ length: f }, (pe, Be) => /* @__PURE__ */ a("span", { className: "sd-dens__sw", children: [
      /* @__PURE__ */ e("svg", { width: 24, height: 26, viewBox: "0 0 24 26", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: F("sd-dens__hex", `sd-dens__hex--${Be + 1}`), d: "M12 1 23 7.5V19.5L12 26 1 19.5V7.5Z" }) }),
      w(Be)
    ] }, Be));
    return /* @__PURE__ */ e(
      Qe,
      {
        tid: z,
        title: s,
        subtitle: t,
        showText: !1,
        hideHead: !0,
        className: F("sd-dens sd-v3 sd-dens--board", C),
        controls: /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ a("div", { className: "sd-dens__views", role: "group", "aria-label": da.viewGroup, children: [
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !G, onClick: () => fe(!1), children: da.picture }),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": G, onClick: () => fe(!0), children: da.textView })
          ] }),
          /* @__PURE__ */ e(ze, { label: "View", value: re, onChange: (pe) => j(pe), options: [{ value: "dots", label: Ne[0] }, { value: "contour", label: Ne[1] }, { value: "hex", label: Ne[2] }] }),
          /* @__PURE__ */ a("div", { className: "sd-dens__step", role: "group", "aria-label": da.hexLabel, children: [
            /* @__PURE__ */ e("span", { className: "sd-seg__label", "aria-hidden": "true", children: da.hexLabel }),
            /* @__PURE__ */ e(Ja, { label: "Previous hex", icon: /* @__PURE__ */ e(ga, { name: "chevronLeft" }), onClick: () => H(X - 1) }),
            /* @__PURE__ */ e(Ja, { label: "Next hex", icon: /* @__PURE__ */ e(ga, { name: "chevronRight" }), onClick: () => H(X + 1) })
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-dens__tag", children: _ })
        ] }),
        text: Oe,
        children: /* @__PURE__ */ a("div", { className: "sd-dens__bgrid", children: [
          /* @__PURE__ */ a("div", { className: "sd-dens__bleft", children: [
            /* @__PURE__ */ a("section", { className: "sd-dens__pn sd-dens__pn--key", children: [
              /* @__PURE__ */ a("div", { className: "sd-dens__ph", children: [
                /* @__PURE__ */ e("span", { className: "sd-dens__lab", children: `${L} · ${q}${ye} ${ie}${g[1]}` }),
                /* @__PURE__ */ e("span", { className: "sd-dens__anat", children: da.axesNote(m.label, r.label, r.unit) })
              ] }),
              je
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-dens__bpair", children: [
              /* @__PURE__ */ e("section", { className: "sd-dens__pn", children: re !== "hex" ? /* @__PURE__ */ a(Me, { children: [
                /* @__PURE__ */ a("label", { className: "sd-dens__bw", children: [
                  "Smoothing width: ",
                  we,
                  /* @__PURE__ */ e("input", { type: "range", min: 0, max: 4, step: 1, value: J, onChange: (pe) => u(Number(pe.target.value)), "aria-valuetext": we })
                ] }),
                ke ? /* @__PURE__ */ a("p", { className: "sd-v3__warn", role: "status", children: [
                  /* @__PURE__ */ e("strong", { children: "Smoothing width changed." }),
                  " ",
                  ke,
                  re !== "contour" ? " Turn contours on to see it." : ""
                ] }) : /* @__PURE__ */ a("p", { className: "sd-dens__okline", children: [
                  /* @__PURE__ */ e(ga, { name: "check" }),
                  le
                ] })
              ] }) : /* @__PURE__ */ a(Me, { children: [
                /* @__PURE__ */ e(ze, { label: "Hex size", value: String(de), onChange: (pe) => K(Number(pe)), options: [{ value: "0", label: "Small" }, { value: "1", label: "Standard" }, { value: "2", label: "Large" }] }),
                Te ? /* @__PURE__ */ a("p", { className: "sd-v3__warn", role: "status", children: [
                  /* @__PURE__ */ e("strong", { children: "Hex size changed: the picture changes with it." }),
                  " ",
                  Te,
                  " Standard is ",
                  is[1],
                  " px."
                ] }) : /* @__PURE__ */ a("p", { className: "sd-dens__okline", children: [
                  /* @__PURE__ */ e(ga, { name: "check" }),
                  "Hex size: standard (",
                  is[1],
                  " px across each side). Changing it changes the picture, and the chart will say so."
                ] })
              ] }) }),
              /* @__PURE__ */ a("section", { className: "sd-dens__pn", "aria-label": "Key", children: [
                /* @__PURE__ */ e("span", { className: "sd-dens__lab", children: da.keyLab }),
                /* @__PURE__ */ a("ul", { className: "sd-dens__ky", children: [
                  /* @__PURE__ */ a("li", { children: [
                    /* @__PURE__ */ e("svg", { width: 34, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-dens__c50", d: "M2 7h30" }) }),
                    "Half of ",
                    g[1],
                    " lie inside"
                  ] }),
                  /* @__PURE__ */ a("li", { children: [
                    /* @__PURE__ */ e("svg", { width: 34, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-dens__c90", d: "M2 7h30" }) }),
                    "9 in 10 ",
                    g[1],
                    " lie inside"
                  ] })
                ] }),
                /* @__PURE__ */ a("div", { className: "sd-dens__swrow", role: "img", "aria-label": `Key: ${g[1]} in each hex`, children: [
                  T,
                  /* @__PURE__ */ a("span", { className: "sd-dens__swnote", children: [
                    g[1],
                    " in each hex"
                  ] })
                ] })
              ] })
            ] })
          ] }),
          /* @__PURE__ */ a("div", { className: "sd-dens__phone", "aria-label": da.phoneLab, children: [
            /* @__PURE__ */ a("div", { className: "sd-dens__ph", children: [
              /* @__PURE__ */ e("span", { className: "sd-dens__lab", children: da.phoneLab }),
              /* @__PURE__ */ e("span", { className: "sd-dens__lab", children: da.exampleLab })
            ] }),
            !G && /* @__PURE__ */ a("svg", { className: "sd-dens__mini", width: "100%", viewBox: `0 0 ${b + P + 16} ${v + A + 24}`, role: "img", "aria-label": `${da.phoneSay} ${n}.`, children: [
              O.map((pe, Be) => /* @__PURE__ */ e("path", { className: F("sd-dens__hex", `sd-dens__hex--${ne(pe.n) + 1}`), d: k(pe), onClick: () => H(Be) }, Be)),
              /* @__PURE__ */ e("path", { className: "sd-dens__picked", d: k(_e) }),
              /* @__PURE__ */ e("path", { className: "sd-dens__axis", d: `M${b} ${v}V${v + A}H${b + P}` })
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-dens__ends", children: [
              /* @__PURE__ */ e("span", { children: da.loadStart(m.label, be(m.min)) }),
              /* @__PURE__ */ e("span", { children: da.effNote(r.label, he(r.min), he(r.max)) }),
              /* @__PURE__ */ e("span", { children: be(m.max) })
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-icicle__ro", id: I, "aria-live": "polite", children: [
              /* @__PURE__ */ e("span", { className: "sd-icicle__rok", children: da.readoutKick }),
              /* @__PURE__ */ e("span", { className: "sd-icicle__roh", children: n }),
              /* @__PURE__ */ e("span", { className: "sd-icicle__rol", children: V })
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-dens__btns", children: [
              /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => H(X - 1), children: "Previous hex" }),
              /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => H(M), children: "Busiest hex" }),
              /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => H(X + 1), children: "Next hex" })
            ] }),
            /* @__PURE__ */ e("p", { className: "sd-dens__cap", children: da.phoneNote })
          ] })
        ] })
      }
    );
  }
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: z,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      tags: _,
      source: d,
      showText: Q ? !1 : N,
      className: F("sd-dens sd-v3", C),
      controls: /* @__PURE__ */ a(Me, { children: [
        Q && /* @__PURE__ */ a("div", { className: "sd-dens__views", role: "group", "aria-label": da.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !G, onClick: () => fe(!1), children: da.picture }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": G, onClick: () => fe(!0), children: da.textView })
        ] }),
        /* @__PURE__ */ e(ze, { label: "View", value: re, onChange: (ie) => j(ie), options: [{ value: "dots", label: Ne[0] }, { value: "contour", label: Ne[1] }, { value: "hex", label: Ne[2] }] }),
        Z && /* @__PURE__ */ a("div", { className: "sd-dens__step", role: "group", "aria-label": da.hexLabel, children: [
          /* @__PURE__ */ e("span", { className: "sd-seg__label", "aria-hidden": "true", children: da.hexLabel }),
          /* @__PURE__ */ e(Ja, { label: "Previous hex", icon: /* @__PURE__ */ e(ga, { name: "chevronLeft" }), onClick: () => H(X - 1) }),
          /* @__PURE__ */ e(Ja, { label: "Next hex", icon: /* @__PURE__ */ e(ga, { name: "chevronRight" }), onClick: () => H(X + 1) })
        ] }),
        re !== "hex" && /* @__PURE__ */ a("label", { className: "sd-v3__field", children: [
          "Smoothing width: ",
          we,
          /* @__PURE__ */ e("input", { type: "range", min: 0, max: 4, step: 1, value: J, onChange: (ie) => u(Number(ie.target.value)), "aria-valuetext": we })
        ] }),
        re === "hex" && /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e(ze, { label: "Hex size", value: String(de), onChange: (ie) => K(Number(ie)), options: [{ value: "0", label: "Small" }, { value: "1", label: "Standard" }, { value: "2", label: "Large" }] }),
          !Z && Ee
        ] })
      ] }),
      text: Oe,
      after: G ? void 0 : /* @__PURE__ */ a(Me, { children: [
        re !== "hex" && (ke ? /* @__PURE__ */ a("p", { className: "sd-v3__warn", role: "status", children: [
          /* @__PURE__ */ e("strong", { children: "Smoothing width changed." }),
          " ",
          ke,
          re !== "contour" ? " Turn contours on to see it." : ""
        ] }) : /* @__PURE__ */ e("p", { className: "sd-v3__ok", children: le ?? /* @__PURE__ */ e(Me, { children: "Smoothing width: the standard rule, which takes each axis’s spread and narrows it as the count grows (spread times the count to the minus one-sixth). An author may change it only with a stated reason." }) })),
        re === "hex" && (Te ? /* @__PURE__ */ a("p", { className: "sd-v3__warn", role: "status", children: [
          /* @__PURE__ */ e("strong", { children: "Hex size changed: the picture changes with it." }),
          " ",
          Te,
          " Standard is ",
          is[1],
          " px."
        ] }) : /* @__PURE__ */ a("p", { className: "sd-v3__ok", children: [
          "Hex size: standard (",
          is[1],
          " px across each side). Changing it changes the picture, and the chart will say so."
        ] })),
        Re ? /* @__PURE__ */ a(Me, { children: [
          Z && re !== "hex" && /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-dens__c50", d: "M1 5H33" }) }),
              "Half of ",
              g[1],
              " lie inside"
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-dens__c90", d: "M1 5H33" }) }),
              "9 in 10 ",
              g[1],
              " lie inside"
            ] })
          ] }),
          /* @__PURE__ */ e(la, { mode: "panel", id: I, data: { value: n, label: V, status: i ? "illustrative" : l, statusText: i ? "Example data" : void 0 } }),
          /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": `Key: ${g[1]} in each hex`, children: [
            Array.from({ length: f }, (ie, T) => /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 18, height: 18, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: F("sd-dens__hex", `sd-dens__hex--${T + 1}`), x: 1, y: 1, width: 16, height: 16 }) }),
              w(T)
            ] }, T)),
            /* @__PURE__ */ a("li", { children: [
              g[1],
              " in each hex"
            ] })
          ] }),
          Z && Ee
        ] }) : /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-dens__c50", d: "M1 5H33" }) }),
            "Half of ",
            g[1],
            " lie inside"
          ] }),
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: 34, height: 10, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { className: "sd-dens__c90", d: "M1 5H33" }) }),
            "9 in 10 ",
            g[1],
            " lie inside"
          ] })
        ] })
      ] }),
      children: je
    }
  );
}
function mt(s, t, l, i) {
  if (s.before === null || s.after === null) return { short: Ze.notStated, long: `${s.before === null ? "Before" : "After"} value not stated` };
  const d = s.after - s.before, y = t.unit === "%" ? `${ea(Math.abs(d))} points` : t.words(Math.abs(d));
  if (d === 0) return { short: "no change", long: "No change" };
  const N = d > 0, C = N && l === "higher" || !N && l === "lower";
  return i ? { short: Sa.pts(`${N ? "+" : "−"}${ea(Math.abs(d))}`), long: Sa.moved(N, y, C) } : { short: `${N ? "+" : "−"}${t.unit === "%" ? ea(Math.abs(d)) : t.num(Math.abs(d))}`, long: `${N ? "Rose" : "Fell"} ${y}, ${C ? "better" : "worse"}` };
}
function Jl(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, rows: r, better: g, beforeLabel: _ = "Before", afterLabel: Q = "After", min: Z = 0, max: ve, ticks: ae, skipZero: Ne, allowSort: Y, sortKeys: le = ["given", "gap", "start"], startLowFirst: ce, sortNote: W, textToggle: z, tableHead: I = "Row", tableCaption: oe, pointWords: x, pickedLine: B, phoneRows: D, large: j, drawn: re } = s, J = Fa(s), [u, G] = Pe(s.initialSort ?? "given"), [fe, de] = Pe(!1), { tid: K, rid: b, plotRef: v, width: P, mode: A, pick: c } = ua(r.length, h), R = Lt(), $ = re && R !== "phone" ? re : void 0;
  Ya("Dumbbell", J.unit, r);
  const U = r.flatMap((L) => [L.before, L.after]).filter((L) => L !== null);
  U.forEach((L) => Xe("Dumbbell", L, "A value"));
  const o = ae ?? Ua(Z, ve, J.unit === "%" ? 100 : Math.max(Z + 1, ...U), P < 440 ? 3 : 5), se = ve ?? o[o.length - 1];
  U.forEach((L) => Ra("Dumbbell", L, Z, se, "A value"));
  const O = (L) => L.before === null || L.after === null ? -1 / 0 : (L.after - L.before) * (g === "higher" ? 1 : -1), M = r.map((L, Oe) => Oe);
  u === "gap" && M.sort((L, Oe) => O(r[Oe]) - O(r[L])), u === "start" && M.sort((L, Oe) => ce ? (r[L].before ?? 1 / 0) - (r[Oe].before ?? 1 / 0) : (r[Oe].before ?? -1 / 0) - (r[L].before ?? -1 / 0));
  const ee = M.map((L) => r[L]), ge = P < 440 && !j, X = ge ? 0 : Math.min(200, Math.round(P * 0.3)), _e = ge ? 0 : 64, E = $ && !j ? 142 : 0, f = $ ? j ? 20 : 10 : X + (ge ? 6 : 16), ne = $ ? j ? 660 : 460 : P - _e - 12, w = Ie([Z, se], [f, ne]), be = $ && j ? 68 : j ? 70 : ge ? 60 : 44, he = 0, k = ee.length * be + 6, H = $ ? j ? 78 : ee.length * be : k + (Ne ? 48 : 30), ue = $ ? j ? 670 : 470 : P, S = g === "higher" ? "Higher is better." : `${$a.lowerIsBetter}.`, q = (L) => ({
    value: `${L.before === null ? Ze.notStated : J.words(L.before)} → ${L.after === null ? Ze.notStated : J.words(L.after)}`,
    label: `${L.label}: ${mt(L, J, g).long}. ${S}`,
    status: d ? "illustrative" : L.status ?? i
  }), ye = c.active ?? (s.initialPick !== void 0 ? M.indexOf(s.initialPick) : null), n = ye === null || ye < 0 ? null : ee[ye] ?? null, V = (L) => mt(L, J, g, x), we = (L) => L.before !== null && L.after === null ? Sa.sayMissing(!!d, J.unit === "%" ? `${ea(L.before)} percent` : J.words(L.before)) : Sa.say(L.label, !!d, L.before === null ? Ze.notStated : J.num(L.before), L.after === null ? Ze.notStated : J.num(L.after), V(L).long), ke = (L) => ea(L), Te = (L) => L.after === null ? `${L.before === null ? Ze.notStated : J.num(L.before)} → ${Ze.notStated}` : `${L.before === null ? Ze.notStated : ke(L.before)} → ${J.num(L.after)}${L.before !== null ? ` · ${V(L).short}` : ""}`, p = N ?? /* @__PURE__ */ e(
    aa,
    {
      caption: oe ?? `${S} Same order as the chart.`,
      columns: [I, _, Q, "Change", "In words"],
      rows: ee.map((L) => [L.label, L.before === null ? Ze.notStated : J.num(L.before), L.after === null ? Ze.notStated : J.num(L.after), V(L).short, V(L).long])
    }
  ), me = { given: "As given", gap: "By gap", start: "By start value" }, te = (L, Oe) => {
    const Ee = Ie([Z, se], [8, 348]), je = L.before !== null && L.after !== null && L.after < L.before;
    return /* @__PURE__ */ a("li", { className: "sd-dumbbell__prow", children: [
      /* @__PURE__ */ a("span", { className: "sd-dumbbell__ptop", children: [
        /* @__PURE__ */ e("span", { children: L.label }),
        /* @__PURE__ */ e("span", { className: "sd-dumbbell__pval", children: Te(L) })
      ] }),
      /* @__PURE__ */ a("svg", { width: 356, height: 24, role: "img", "aria-label": we(L), children: [
        /* @__PURE__ */ e("line", { className: "sd-row-rule", x1: 8, x2: 348, y1: 12, y2: 12 }),
        L.before !== null && L.after !== null && /* @__PURE__ */ e("line", { className: F("sd-link", je && "sd-link--fall"), x1: Ee(Math.min(L.before, L.after)), x2: Ee(Math.max(L.before, L.after)), y1: 12, y2: 12 }),
        L.before !== null && /* @__PURE__ */ e("circle", { className: "sd-dot--open", cx: Ee(L.before), cy: 12, r: 6 }),
        L.after !== null ? /* @__PURE__ */ e("circle", { className: "sd-dot", cx: Ee(L.after), cy: 12, r: 6 }) : /* @__PURE__ */ e("rect", { className: "sd-notstated", x: (L.before !== null ? Ee(L.before) : 8) + 14, y: 5, width: 22, height: 14, rx: 2 })
      ] })
    ] }, Oe);
  }, Se = $ != null && $.phone ? /* @__PURE__ */ a("div", { className: "sd-dumbbell__phone", children: [
    /* @__PURE__ */ e("span", { className: "sd-chart__dlabel", children: $.phone.label }),
    /* @__PURE__ */ e("span", { className: "sd-dumbbell__an", children: $.phone.hint }),
    /* @__PURE__ */ e("ul", { className: "sd-dumbbell__plist is-drawn", children: ee.map((L) => te(L, L.label)) }),
    /* @__PURE__ */ a("div", { className: "sd-dumbbell__pstate", children: [
      /* @__PURE__ */ e("span", { className: "sd-chart__dlabel", children: $.phone.stateLabel }),
      /* @__PURE__ */ e("ul", { className: "sd-dumbbell__plist is-drawn", children: te($.phone.state, "state") }),
      /* @__PURE__ */ e("p", { className: "sd-dumbbell__an", children: $.phone.stateNote })
    ] })
  ] }) : null, qe = /* @__PURE__ */ e(
    Qe,
    {
      drawn: $ ? { label: $.label, lead: $.lead, tagsInCard: $.tagsInCard, above: $.above, aside: fe ? void 0 : Se, asideLabel: void 0 } : void 0,
      tid: K,
      title: t,
      subtitle: /* @__PURE__ */ a(Me, { children: [
        l,
        " ",
        S
      ] }),
      status: i,
      example: d,
      source: y,
      showText: z ? !1 : C,
      className: F("sd-dumbbell", D && "sd-dumbbell--prows", m),
      controls: Y || z ? /* @__PURE__ */ a(Me, { children: [
        Y && /* @__PURE__ */ e(ze, { label: Sa.sortLabel, value: u, onChange: (L) => {
          G(L), c.clear();
        }, options: le.map((L) => ({ value: L, label: me[L] })) }),
        z && /* @__PURE__ */ a("div", { className: "sd-dumbbell__views", role: "group", "aria-label": Sa.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !fe, onClick: () => de(!1), children: Sa.chart }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": fe, onClick: () => de(!0), children: Sa.tableView })
        ] }),
        W && /* @__PURE__ */ e("span", { className: "sd-dumbbell__sortnote", children: u === "gap" ? Sa.sortGapNote(S) : u === "start" ? Sa.sortStartNote(S, !!ce) : S })
      ] }) : void 0,
      text: p,
      after: fe ? void 0 : /* @__PURE__ */ a(Me, { children: [
        D && !$ && /* @__PURE__ */ e("ul", { className: "sd-dumbbell__plist", children: ee.map((L) => {
          const Re = Ie([Z, se], [8, 348]), Ee = L.before !== null && L.after !== null && L.after < L.before;
          return /* @__PURE__ */ a("li", { className: "sd-dumbbell__prow", children: [
            /* @__PURE__ */ a("span", { className: "sd-dumbbell__ptop", children: [
              /* @__PURE__ */ e("span", { children: L.label }),
              /* @__PURE__ */ e("span", { className: "sd-dumbbell__pval", children: Te(L) })
            ] }),
            /* @__PURE__ */ a("svg", { width: 356, height: 24, role: "img", "aria-label": we(L), children: [
              /* @__PURE__ */ e("line", { className: "sd-row-rule", x1: 8, x2: 348, y1: 12, y2: 12 }),
              L.before !== null && L.after !== null && /* @__PURE__ */ e("line", { className: F("sd-link", Ee && "sd-link--fall"), x1: Re(Math.min(L.before, L.after)), x2: Re(Math.max(L.before, L.after)), y1: 12, y2: 12 }),
              L.before !== null && /* @__PURE__ */ e("circle", { className: "sd-dot--open", cx: Re(L.before), cy: 12, r: 6 }),
              L.after !== null ? /* @__PURE__ */ e("circle", { className: "sd-dot", cx: Re(L.after), cy: 12, r: 6 }) : /* @__PURE__ */ e("rect", { className: "sd-notstated", x: (L.before !== null ? Re(L.before) : 8) + 14, y: 5, width: 22, height: 14, rx: 2 })
            ] })
          ] }, L.label);
        }) }),
        ($ == null ? void 0 : $.foot) && /* @__PURE__ */ e("p", { className: "sd-dumbbell__foot", children: $.foot }),
        !$ && /* @__PURE__ */ a("ul", { className: "sd-ckey__list sd-dumbbell__key", "aria-label": "Key", children: [
          /* @__PURE__ */ a("li", { className: "sd-ckey__item", children: [
            /* @__PURE__ */ e("svg", { width: "16", height: "16", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-dot--open", cx: "8", cy: "8", r: "6" }) }),
            _
          ] }),
          /* @__PURE__ */ a("li", { className: "sd-ckey__item", children: [
            /* @__PURE__ */ e("svg", { width: "16", height: "16", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("circle", { className: "sd-dot", cx: "8", cy: "8", r: "6.5" }) }),
            Q
          ] }),
          /* @__PURE__ */ a("li", { className: "sd-ckey__item", children: [
            /* @__PURE__ */ e("svg", { width: "28", height: "16", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("line", { className: "sd-dlink sd-dlink--fall", x1: "2", x2: "26", y1: "8", y2: "8" }) }),
            "Dashed: fell"
          ] })
        ] }),
        B ? n && /* @__PURE__ */ a("p", { className: "sd-dumbbell__said", id: b, "aria-live": "polite", children: [
          /* @__PURE__ */ e("span", { className: "sd-seg__label", children: Sa.picked }),
          " ",
          we(n)
        ] }) : /* @__PURE__ */ e(la, { mode: "panel", id: b, hidden: A === "tooltip", data: n ? q(n) : null, pinned: c.pinned, onClose: c.clear, hint: "Pick a row to read it here." })
      ] }),
      children: z && fe ? /* @__PURE__ */ e("div", { className: "sd-dumbbell__twin", children: p }) : /* @__PURE__ */ e(sa, { plotRef: v, className: F(D && "sd-dumbbell__wide"), label: t, onKeyDown: c.onKeyDown, describedBy: b, children: /* @__PURE__ */ a("svg", { className: F($ && "sd-dumbbell__dsvg", $ && !j && "sd-dumbbell__dsvg--main"), width: ue, height: H, role: "img", "aria-label": `${t}. ${S} ${ee.map((L) => `${L.label}: ${L.before === null ? Ze.notStated : J.words(L.before)} to ${L.after === null ? Ze.notStated : J.words(L.after)}`).join("; ")}.`, children: [
        $ && !j && /* @__PURE__ */ e("g", { className: "sd-dumbbell__dgrid", "aria-hidden": "true", children: [0, 25, 50, 75, 100].map((L, Oe) => /* @__PURE__ */ a("g", { children: [
          /* @__PURE__ */ e("line", { className: Oe === 0 ? "sd-dumbbell__axl" : "sd-dumbbell__gl", x1: w(L), x2: w(L), y1: he, y2: he + ee.length * be }),
          /* @__PURE__ */ e("text", { className: "sd-axis__label", x: w(L), y: -9, textAnchor: "middle", children: J.num(L) })
        ] }, L)) }),
        $ && j && /* @__PURE__ */ a("g", { className: "sd-dumbbell__dgrid", "aria-hidden": "true", children: [
          /* @__PURE__ */ e("line", { className: "sd-dumbbell__gl", x1: 20, x2: 660, y1: 34, y2: 34 }),
          [0, 25, 50, 75, 100].map((L, Oe) => /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ e("line", { className: Oe === 0 || Oe === 4 ? "sd-dumbbell__axl" : "sd-dumbbell__gl", x1: w(L), x2: w(L), y1: Oe === 0 || Oe === 4 ? 28 : 30, y2: Oe === 0 || Oe === 4 ? 40 : 38 }),
            /* @__PURE__ */ e("text", { className: "sd-axis__label", x: Oe === 4 ? 668 : w(L), y: 66, textAnchor: Oe === 4 ? "end" : "middle", children: J.num(L) })
          ] }, L))
        ] }),
        ee.map((L, Oe) => {
          const Re = he + Oe * be, Ee = Re + (ge ? 40 : be / 2), je = V(L), ie = L.before !== null && L.after !== null && L.after < L.before, T = ye === Oe;
          return /* @__PURE__ */ a("g", { className: "sd-dbrow", ...na(c, Oe), children: [
            /* @__PURE__ */ e("title", { children: we(L) }),
            /* @__PURE__ */ e("rect", { className: F("sd-rowhit", T && "is-active"), x: -E, y: Re, width: $ && j ? ue : P, height: be, rx: "4" }),
            /* @__PURE__ */ e("line", { className: "sd-row-rule", x1: f, x2: ne, y1: Ee, y2: Ee }),
            ge ? /* @__PURE__ */ a("text", { className: "sd-name", x: 0, y: Re + 17, children: [
              L.label,
              /* @__PURE__ */ a("tspan", { className: "sd-strong", dx: "8", children: [
                L.before === null ? Ze.notStated : J.num(L.before),
                " → ",
                L.after === null ? Ze.notStated : J.num(L.after),
                L.before !== null && L.after !== null ? ` · ${je.short}` : ""
              ] })
            ] }) : $ ? j ? null : (() => {
              const pe = ss(L.label, 128, 15, 2) ?? [L.label];
              return /* @__PURE__ */ e("text", { className: "sd-name sd-dumbbell__dname", x: 6 - E, y: Ee + 5 - (pe.length - 1) * 9, textAnchor: "start", children: pe.map((Be, Le) => /* @__PURE__ */ e("tspan", { x: 6 - E, dy: Le ? 18 : 0, children: Be }, Le)) });
            })() : /* @__PURE__ */ e("text", { className: "sd-name", x: X, y: Ee + 5, textAnchor: "end", children: L.label }),
            L.before !== null && L.after !== null && /* @__PURE__ */ e("line", { className: F("sd-dlink", "sd-anim", ie && "sd-dlink--fall"), x1: w(L.before), x2: w(L.after) + (L.after > L.before ? -7 : 7), y1: Ee, y2: Ee }),
            $ && !j && L.before !== null && L.after !== null && (() => {
              const pe = w(L.after), Be = L.after >= L.before ? 1 : -1;
              return /* @__PURE__ */ e("path", { className: "sd-dumbbell__chev", d: `M${pe - Be * 16} ${Ee - 6}L${pe - Be * 10} ${Ee}L${pe - Be * 16} ${Ee + 6}` });
            })(),
            $ && j && L.before !== null && L.after !== null && /* @__PURE__ */ e("path", { className: "sd-dumbbell__chev sd-dumbbell__chev--big", d: `M${w(L.after) - 10} ${Ee - 7}L${w(L.after) - 2} ${Ee}L${w(L.after) - 10} ${Ee + 7}` }),
            L.before !== null && /* @__PURE__ */ e("circle", { className: "sd-dot--open sd-anim", cx: w(L.before), cy: Ee, r: $ && j ? 9 : $ ? 7 : 6, "data-value": L.before }),
            L.after !== null ? /* @__PURE__ */ e("circle", { className: F("sd-dot", "sd-anim", T && !$ && "sd-dot--active"), cx: w(L.after), cy: Ee, r: $ && j ? 9 : 7, "data-value": L.after }) : /* @__PURE__ */ a("g", { className: "sd-notstated-mark", children: [
              /* @__PURE__ */ e("rect", { className: "sd-notstated", x: (L.before !== null ? w(L.before) : f) + 14, y: Ee - 11, width: 80, height: 22, rx: "3" }),
              /* @__PURE__ */ e("text", { className: "sd-ink", x: (L.before !== null ? w(L.before) : f) + 54, y: Ee + 4.5, textAnchor: "middle", children: Ze.notStated })
            ] }),
            $ && !j && L.before !== null && L.after !== null && /* @__PURE__ */ a(Me, { children: [
              /* @__PURE__ */ e("text", { className: "sd-value", x: w(Math.min(L.before, L.after)) - 12, y: Ee + 5, textAnchor: "end", children: J.num(Math.min(L.before, L.after)) }),
              /* @__PURE__ */ e("text", { className: "sd-value", x: w(Math.max(L.before, L.after)) + 12, y: Ee + 5, children: J.num(Math.max(L.before, L.after)) })
            ] }),
            $ && !j && /* @__PURE__ */ e("text", { className: "sd-value", x: P - 8 - E, y: Ee + 5 - (je.short.includes(" ") ? 9 : 0), textAnchor: "end", children: je.short.split(" ").map((pe, Be) => /* @__PURE__ */ e("tspan", { x: P - 8 - E, dy: Be ? 18 : 0, children: pe }, Be)) }),
            !$ && !ge && !j && /* @__PURE__ */ e("text", { className: "sd-value", x: P, y: Ee + 5, textAnchor: "end", children: je.short }),
            j && L.before !== null && /* @__PURE__ */ e("text", { className: "sd-strong", x: w(L.before), y: Ee - 16, textAnchor: "middle", children: `${J.num(L.before)} ${_.toLowerCase()}` }),
            j && L.after !== null && (() => {
              const pe = `${J.num(L.after)} ${Q.toLowerCase()}${L.before !== null ? ` · ${(L.after >= L.before ? Sa.up : Sa.down)(`${ea(Math.abs(L.after - L.before))} points`)}` : ""}`, Be = w(L.after) + 14 + De(pe, 15) > P;
              return /* @__PURE__ */ e("text", { className: "sd-strong", x: Be ? P : w(L.after) + 14, y: Be ? Ee + 30 : Ee + 5, textAnchor: Be ? "end" : void 0, children: pe });
            })()
          ] }, L.label);
        }),
        !$ && /* @__PURE__ */ e(ka, { chart: "Dumbbell", orient: "bottom", kind: "position", scale: w, ticks: o, format: J.num, at: k, skipZero: Ne }),
        A === "tooltip" && n && c.active !== null && /* @__PURE__ */ e(la, { mode: "tooltip", data: q(n), at: { x: w(n.after ?? n.before ?? Z), y: c.active * be + (ge ? 30 : be / 2 - 8) }, bounds: { width: P, height: H } })
      ] }) })
    }
  );
  return re && !$ ? /* @__PURE__ */ a(Me, { children: [
    re.above,
    qe
  ] }) : qe;
}
function ei({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, stages: h, numberFormat: m, allowZoom: r, rowsLayout: g, twinItems: _, barWidth: Q, phoneCopy: Z, hideHead: ve }) {
  const ae = ia(void 0, "funnel"), [Ne, Y] = ma(640), [le, ce] = Pe(null), [W, z] = Pe(!1), [I, oe] = Pe(!1);
  h.length || Ae("Funnel", "no stages to draw."), h.forEach((b, v) => {
    b.count !== null && (Xe("Funnel", b.count, b.label), (b.count < 0 || !Number.isInteger(b.count)) && Ae("Funnel", `"${b.label}" must be a whole count from zero.`));
    const P = h[v - 1];
    P && P.unit !== b.unit && !b.newUnit && Ae("Funnel", `the unit changes from ${P.unit} to ${b.unit} at "${b.label}". Mark it with newUnit: there is no rate across a change of unit.`), P && P.unit === b.unit && b.newUnit && Ae("Funnel", `"${b.label}" is marked as a new unit but counts ${b.unit} like the stage before.`);
  });
  const x = (b) => {
    for (let v = b - 1; v >= 0; v--) {
      if (h[v].unit !== h[b].unit) return null;
      if (h[v].count !== null) return h[v];
    }
    return null;
  };
  h.forEach((b, v) => {
    const P = x(v);
    b.count !== null && P && b.count > P.count && Ae("Funnel", `"${b.label}" (${b.count}) holds more than "${P.label}" (${P.count}). A funnel stage is a subset of the one before.`);
  });
  const B = (b, v) => {
    var P;
    return b.atMost ?? (b.newUnit ? void 0 : ((P = x(v)) == null ? void 0 : P.count) ?? void 0);
  }, D = [...new Set(h.map((b) => b.unit))], j = le ? h.filter((b) => b.unit === le) : h, re = Math.max(1, ...j.map((b) => b.count ?? B(b, h.indexOf(b)) ?? 0)), J = (b) => Fa({ unit: b.unit, unitSingular: b.unitSingular, numberFormat: m }), u = Y < 440, G = u ? 0 : Math.min(230, Math.round(Y * 0.34)), fe = Ie([0, re], [G + (u ? 0 : 14), Y - 80]), de = (b) => {
    const v = h[b], P = x(b);
    if (v.newUnit) return `Unit changes here, ${h[b - 1].unit} above, ${v.unit} below. No rate across this step.`;
    if (v.count === null) {
      const A = B(v, b);
      return A !== void 0 ? `Not measured: at most ${J(v).words(A)}.` : "Not measured.";
    }
    return !P || b === 0 ? "" : `${J(v).num(v.count)} of ${J(P).words(P.count)} (${zt(v.count, P.count)}%, ${xs(v.count, P.count)}).`;
  }, K = u ? 76 : 58;
  if (g) {
    const b = D[D.length - 1], v = Math.max(1, ...h.map((o, se) => o.count ?? B(o, se) ?? 0)), P = Math.max(1, ...h.filter((o) => o.unit === b).map((o) => o.count ?? o.atMost ?? 0)), A = Q ?? Math.max(160, Math.min(Y, 900) - 300), c = (o) => le && o.unit === le ? A * 0.6 / P : A / v, R = (o) => {
      var se;
      return ((se = h.find((O) => O.unit === o)) == null ? void 0 : se.unitSingular) ?? o.replace(/s$/, "");
    }, $ = (o) => o.count === null ? /* @__PURE__ */ e("span", { className: "sd-funnel__nm", children: Ta.notMeasured }) : o.example ? /* @__PURE__ */ e(Fe, { kind: "illustrative", children: o.tagText ?? ms.illustrative }) : o.status ? /* @__PURE__ */ e(Fe, { kind: o.status, children: o.tagText }) : null, U = 340;
    return /* @__PURE__ */ e(
      Qe,
      {
        tid: ae,
        title: s,
        subtitle: t,
        status: l,
        example: i,
        source: d,
        showText: _ || Z ? !1 : N,
        hideHead: ve || Z,
        className: F("sd-funnel", "sd-funnel--rows", Z && "sd-funnel--phone", C),
        controls: Z ? void 0 : /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": W, onClick: () => z(!W), children: Ta.convWords }),
          r && D.length > 1 && /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": le !== null, onClick: () => ce(le ? null : b), children: Ta.zoomTo(b) }),
          _ && /* @__PURE__ */ a("div", { className: "sd-funnel__views", role: "group", "aria-label": Ta.viewGroup, children: [
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !I, onClick: () => oe(!1), children: Ta.picture }),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": I, onClick: () => oe(!0), children: Ta.textView })
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-funnel__scale", children: le ? Ta.scaleZoomed(R(le), ut(c(h.find((o) => o.unit === le))), R(D[0])) : Ta.scaleOne(D.map(R), ut(A / v)) })
        ] }),
        text: y ?? /* @__PURE__ */ e(aa, { columns: ["Stage", "Count"], rows: h.map((o) => [o.label, o.count === null ? o.atMostWords ?? $a.notMeasured : J(o).words(o.count)]) }),
        children: _ && I ? /* @__PURE__ */ e("ul", { className: "sd-funnel__twin", children: _.map((o) => /* @__PURE__ */ a("li", { children: [
          /* @__PURE__ */ e("span", { children: o.text }),
          o.tag === "notMeasured" ? /* @__PURE__ */ e("span", { className: "sd-funnel__nm", children: Ta.notMeasured }) : /* @__PURE__ */ e(Fe, { kind: o.tag, children: o.tagText })
        ] }, o.text)) }) : /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e(sa, { plotRef: Ne, label: s, className: "sd-funnel__wide", children: /* @__PURE__ */ e("ol", { className: "sd-funnel__rows", children: h.map((o, se) => {
            const O = J(o), M = B(o, se), ee = o.count === null ? (M ?? o.atMost ?? 0) * c(o) : o.count * c(o);
            return [
              o.newUnit && se > 0 ? /* @__PURE__ */ e("li", { className: "sd-funnel__break", "aria-hidden": "false", children: Ta.unitBreak(h[se - 1].unit, o.unit) }, `b${se}`) : null,
              se > 0 && (o.gapNotMeasured || W && o.gapNote) ? /* @__PURE__ */ a("li", { className: "sd-funnel__gap", children: [
                o.gapNotMeasured && /* @__PURE__ */ e("span", { className: "sd-funnel__nm", children: Ta.gapNotMeasured }),
                W && o.gapNote && /* @__PURE__ */ e("span", { className: "sd-funnel__conv", children: o.gapNote })
              ] }, `g${se}`) : null,
              /* @__PURE__ */ a("li", { className: F("sd-funnel__row", o.count === null && "is-unmeasured"), children: [
                /* @__PURE__ */ a("div", { className: "sd-funnel__name", children: [
                  /* @__PURE__ */ e("span", { children: o.label }),
                  o.count === null && /* @__PURE__ */ e("span", { className: "sd-funnel__nr", children: Ta.countNotRecorded }),
                  /* @__PURE__ */ e("span", { children: $(o) })
                ] }),
                /* @__PURE__ */ a("svg", { width: A + 160, height: 40, role: "img", "aria-label": `${o.label}: ${o.count === null ? o.atMostWords ?? (M !== void 0 ? $a.atMost(O.words(M)) : $a.notMeasured) : O.words(o.count)}${o.example ? ", an example count" : ""}.`, children: [
                  /* @__PURE__ */ e("line", { className: "sd-funnel__base", x1: 1, x2: 1, y1: 2, y2: 38 }),
                  o.count === null ? /* @__PURE__ */ e("rect", { className: "sd-bar--ceiling", x: 1, y: 6, width: Math.max(12, ee), height: 28 }) : o.count > 0 && /* @__PURE__ */ e("rect", { className: F("sd-bar", o.example && "sd-bar--example"), x: 1, y: 6, width: Math.max(2, ee), height: 28, rx: 2 }),
                  o.count === null ? /* @__PURE__ */ e("text", { className: "sd-strong", x: Math.max(12, ee) + 11, y: 26, children: o.atMostWords ?? (M !== void 0 ? $a.atMost(O.words(M)) : $a.notMeasured) }) : /* @__PURE__ */ a(Me, { children: [
                    /* @__PURE__ */ e("text", { className: "sd-funnel__count", x: ee + 11, y: 27, children: O.num(o.count) }),
                    /* @__PURE__ */ e("text", { className: "sd-funnel__unit", x: ee + 17 + String(O.num(o.count)).length * 13, y: 26, children: o.unitText ?? o.unit })
                  ] })
                ] })
              ] }, `s${se}`)
            ];
          }) }) }),
          /* @__PURE__ */ e("ul", { className: "sd-funnel__plist", children: h.map((o, se) => {
            const O = B(o, se), M = U / v * (le && o.unit === le ? v / P * 0.6 : 1), ee = (o.count ?? O ?? o.atMost ?? 0) * M;
            return /* @__PURE__ */ a("li", { className: "sd-funnel__prow", children: [
              /* @__PURE__ */ a("span", { className: "sd-funnel__ptop", children: [
                /* @__PURE__ */ e("span", { children: o.label }),
                /* @__PURE__ */ e("span", { className: "sd-funnel__pcount", children: o.phoneCount ?? (o.count === null ? O !== void 0 ? `≤ ${O}` : "–" : J(o).num(o.count)) })
              ] }),
              /* @__PURE__ */ a("svg", { width: U + 2, height: 14, "aria-hidden": "true", focusable: "false", children: [
                /* @__PURE__ */ e("line", { className: "sd-funnel__base", x1: 1, x2: 1, y1: 0, y2: 14 }),
                ee > 0 && /* @__PURE__ */ e("rect", { className: o.count === null ? "sd-bar--ceiling" : F("sd-bar", o.example && "sd-bar--example"), x: 1, y: 2, width: ee, height: 10, rx: 1.5 })
              ] }),
              (o.phoneNote || o.phoneNoteConv) && /* @__PURE__ */ e("span", { className: "sd-funnel__pnote", children: W ? o.phoneNoteConv ?? o.phoneNote : o.phoneNote })
            ] }, se);
          }) })
        ] })
      }
    );
  }
  return /* @__PURE__ */ a(
    Qe,
    {
      tid: ae,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      source: d,
      showText: N,
      className: F("sd-funnel", C),
      controls: r && D.length > 1 ? /* @__PURE__ */ e(ze, { label: "Scale", value: le ?? "full", onChange: (b) => ce(b === "full" ? null : b), options: [{ value: "full", label: "Full scale" }, ...D.slice(1).map((b) => ({ value: b, label: `Zoom to ${b}` }))] }) : void 0,
      text: y ?? /* @__PURE__ */ e(aa, { columns: ["Stage", "Count", "Status", "In words"], rows: h.map((b, v) => [b.label, b.count === null ? $a.notMeasured : `${J(b).words(b.count)}${b.example ? " (example)" : ""}`, b.example ? "Example" : b.status ? b.status : "", de(v) || b.note || ""]) }),
      children: [
        le && /* @__PURE__ */ a("p", { className: "sd-chart__warn", role: "note", children: [
          /* @__PURE__ */ e("b", { children: "Zoomed, not to full scale." }),
          " Only the ",
          le,
          " stages are drawn, on their own scale. Switch back to the full scale to see how little reaches this part."
        ] }),
        /* @__PURE__ */ e(sa, { plotRef: Ne, label: s, children: /* @__PURE__ */ e("ol", { className: "sd-funnel__list", children: j.map((b) => {
          const v = h.indexOf(b), P = J(b), A = B(b, v);
          return /* @__PURE__ */ a("li", { className: F("sd-funnel__stage", b.newUnit && "is-newunit", b.count === null && "is-unmeasured"), children: [
            b.newUnit && !le && /* @__PURE__ */ a("p", { className: "sd-funnel__break", children: [
              "Unit changes here · ",
              h[v - 1].unit,
              " above, ",
              b.unit,
              " below"
            ] }),
            /* @__PURE__ */ a("svg", { width: Y, height: K, role: "img", "aria-label": `${b.label}: ${b.count === null ? A !== void 0 ? `${$a.notMeasured}, ${$a.atMost(P.words(A))}` : $a.notMeasured : P.words(b.count)}${b.example ? ", an example count" : ""}.`, children: [
              u ? /* @__PURE__ */ e("text", { className: "sd-name", x: 0, y: 16, children: b.label }) : /* @__PURE__ */ e("text", { className: "sd-name", x: G, y: K / 2 - 2, textAnchor: "end", children: b.label.length * 7.4 > G ? `${b.label.slice(0, Math.floor(G / 7.4) - 1)}…` : b.label }),
              b.count === null ? /* @__PURE__ */ a(Me, { children: [
                /* @__PURE__ */ e("rect", { className: "sd-bar--ceiling", x: fe(0), y: u ? 26 : 12, width: Math.max(12, (A !== void 0 ? fe(A) : fe(0) + 40) - fe(0)), height: 24 }),
                /* @__PURE__ */ e("text", { className: "sd-strong", x: fe(0) + Math.max(12, (A !== void 0 ? fe(A) : fe(0) + 40) - fe(0)) + 8, y: (u ? 26 : 12) + 17, children: A !== void 0 ? $a.atMost(P.words(A)) : $a.notMeasured })
              ] }) : /* @__PURE__ */ a(Me, { children: [
                /* @__PURE__ */ e("rect", { className: F("sd-bar", "sd-anim", b.example && "sd-bar--example", b.count === 0 && "sd-bar--none"), x: fe(0), y: u ? 26 : 12, width: b.count === 0 ? 2 : Math.max(2, fe(b.count) - fe(0)), height: 24, "data-count": b.count }),
                /* @__PURE__ */ a("text", { className: "sd-value", x: fe(b.count) + 8, y: (u ? 26 : 12) + 17, children: [
                  P.num(b.count),
                  b.example ? " · example" : ""
                ] })
              ] }),
              !u && /* @__PURE__ */ e("text", { className: "sd-axis__label", x: G, y: K / 2 + 16, textAnchor: "end", children: P.unit })
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-funnel__words", children: [
              (de(v) || b.note) && /* @__PURE__ */ e("p", { className: "sd-chart__note", children: [b.note, de(v)].filter(Boolean).join(" ") }),
              b.example ? /* @__PURE__ */ e(Fe, { kind: "illustrative" }) : b.count === null ? /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Not measured" }) : b.status ? /* @__PURE__ */ e(Fe, { kind: b.status }) : null
            ] })
          ] }, v);
        }) }) }),
        /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "Bars on one scale",
          le ? " (zoomed)" : "",
          ", from zero. Dashed boxes are stages nobody counted."
        ] })
      ]
    }
  );
}
function ut(s) {
  return String(Math.round(s * 100) / 100);
}
function pt(s, t) {
  const l = (s.length - 1) * t, i = Math.floor(l), d = Math.ceil(l);
  return s[i] + (s[d] - s[i]) * (l - i);
}
function Tn(s) {
  const t = [...s].sort((d, y) => d - y);
  if (t.length < 2) return 1;
  const l = pt(t, 0.75) - pt(t, 0.25), i = l > 0 ? 2 * l / Math.cbrt(t.length) : (t[t.length - 1] - t[0]) / 5 || 1;
  return jt(i * 1, 1);
}
function Ps(s, t, l = !1) {
  const i = Math.min(...s), d = Math.max(...s), y = l ? t / 2 : 0;
  let N = Math.floor((i - y) / t + 1e-9) * t + y;
  N > i && (N -= t);
  const C = [];
  for (let h = N; h <= d + 1e-9; h += t) {
    const m = Math.round(h * 1e9) / 1e9;
    C.push({ from: m, to: Math.round((h + t) * 1e9) / 1e9, count: 0 });
  }
  for (const h of s) {
    const m = Math.min(C.length - 1, Math.floor((h - N) / t + 1e-9));
    C[m].count += 1;
  }
  return C;
}
function ai(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, values: r, countUnit: g, binWidth: _, binReason: Q, widths: Z, allowShift: ve = !0, widthControl: ae = "buttons", textToggle: Ne, tags: Y, rugLabel: le, pickLabels: ce, pickHint: W, xTitle: z, initialWidth: I, density: oe, skipZero: x, domain: B, drawn: D } = s, j = Fa(s);
  r.length || Ae("Histogram", 'no values to draw. Say "not recorded" instead of drawing an empty chart.'), r.forEach((pe, Be) => Xe("Histogram", pe, `Value ${Be + 1}`)), _ !== void 0 && !Q && Ae("Histogram", "a bin width set by hand needs a reason (binReason); the default comes from the Freedman–Diaconis rule."), _ !== void 0 && !(_ > 0) && Ae("Histogram", "the bin width must be above zero.");
  const re = Xa(() => Tn(r), [r]), J = _ ?? re, u = Z ?? [J / 2, J, J * 2].map((pe) => Math.round(pe * 1e6) / 1e6), [G, fe] = Pe(I ?? J), [de, K] = Pe(!1), [b, v] = Pe(!1), P = Xa(() => Ps(r, G, de), [r, G, de]), { tid: A, rid: c, plotRef: R, width: $, mode: U, pick: o } = ua(P.length, h), se = (pe) => j.unit === "%" ? `${ea(pe, "international", 3)}-point` : `${ea(pe, "international", 3)} ${j.unit}`, O = oe ? oe.label : `${g[1]} in each ${se(G)} band`, M = (pe) => oe ? pe * oe.per / G : pe, ee = (B == null ? void 0 : B[0]) ?? P[0].from, ge = (B == null ? void 0 : B[1]) ?? P[P.length - 1].to, X = Math.max(1, ...P.map((pe) => pe.count)), _e = oe ? Math.max(...u.flatMap((pe) => [!1, !0].flatMap((Be) => Ps(r, pe, Be).map((Le) => Le.count * oe.per / pe)))) : X, E = D && oe ? [0, 1, 2, 3, 4].map((pe) => Math.ceil(_e / 4) * 4 * pe / 4) : oe ? ba(0, _e, 4) : ba(0, X, 3).filter((pe) => Number.isInteger(pe)), f = E[E.length - 1], ne = D ? 48 : 40, w = Ie([ee, ge], [D ? ne : ne + 10, D ? $ - 12 : $ - 10]), be = D ? 26 : 28, he = D ? 224 : $ < 440 ? 160 : 200, k = be + he, H = Ie([0, f], [k, be]), ue = k + (D ? 6 : z ? 64 : 50), S = D ? k + 68 : ue + 30, q = ba(ee, ge, D ? 9 : $ < 440 ? 3 : 6).filter((pe) => pe >= ee && pe <= ge), ye = ee > 0 ? x ?? $a.startsAt(j.num(ee)) : void 0, n = (pe) => `${j.num(pe.from)} to under ${j.num(pe.to)}`, V = P.filter((pe, Be) => {
    var Le, xe;
    return pe.count >= 2 && pe.count > (((Le = P[Be - 1]) == null ? void 0 : Le.count) ?? 0) && pe.count >= (((xe = P[Be + 1]) == null ? void 0 : xe.count) ?? 0);
  }).length, we = (pe) => ({
    value: `${pe.count} ${pe.count === 1 ? g[0] : g[1]}`,
    label: `in the ${n(pe)} band`,
    status: d ? "illustrative" : i
  }), ke = o.active === null ? null : P[o.active] ?? null, Te = (pe) => ea(pe, "international", 3), p = (pe) => j.unit === "%" ? pa.points(Te(pe), pe === 1) : `${Te(pe)} ${j.unit}`, me = (pe) => {
    fe(pe), o.clear();
  }, te = (pe) => `${pe} ${pe === 1 ? g[0] : g[1]}`, Se = Math.max(0, u.indexOf(G)), qe = /* @__PURE__ */ e(ze, { label: "Bin width", value: String(G), onChange: (pe) => me(Number(pe)), options: u.map((pe) => ({ value: String(pe), label: se(pe).replace("-point", "") + (pe === re && _ === void 0 ? " (rule)" : "") })) }), L = /* @__PURE__ */ e(la, { mode: "panel", id: c, hidden: U === "tooltip", data: ke ? we(ke) : null, pinned: o.pinned, onClose: o.clear, hint: W ?? "Pick a bin to read its count in words." }), Oe = Ps(r, G, de), Re = oe ? Math.ceil(_e / 4) * 4 : Math.max(1, ...Oe.map((pe) => M(pe.count))), Ee = Ie([ee, ge], [4, 352]), je = (pe) => Math.min(338, Math.max(16, Ee(pe))), ie = Ie([0, Re], [132, 12]), T = D ? /* @__PURE__ */ a(Me, { children: [
    /* @__PURE__ */ a("div", { className: "sd-histogram__phone", children: [
      /* @__PURE__ */ a("span", { className: "sd-chart__dlabel", children: [
        t.includes("·") ? t : `${g[1][0].toUpperCase()}${g[1].slice(1)}`,
        " · efficiency ",
        j.unit
      ] }),
      /* @__PURE__ */ a("svg", { width: "356", height: "170", viewBox: "0 0 356 170", focusable: "false", children: [
        Oe.map((pe) => pe.count > 0 && /* @__PURE__ */ e("rect", { className: "sd-bin", x: Ee(pe.from), y: ie(M(pe.count)), width: Math.max(1, Ee(pe.to) - Ee(pe.from)), height: 132 - ie(M(pe.count)) }, pe.from)),
        /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 4, x2: 352, y1: 132, y2: 132 }),
        r.map((pe, Be) => /* @__PURE__ */ e("line", { className: "sd-rug", x1: Ee(pe), x2: Ee(pe), y1: 136, y2: 146 }, Be)),
        [ee, ee + 1, ee + 2, ee + 3, ge].map((pe) => /* @__PURE__ */ e("text", { className: "sd-axis__label", x: je(pe), y: 164, textAnchor: "middle", children: j.num(pe) }, pe))
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-histogram__pl", children: pa.binWidth }),
      /* @__PURE__ */ e("div", { className: "sd-histogram__pbtns", children: u.map((pe) => /* @__PURE__ */ e("span", { className: "sd-histogram__pb", "data-on": pe === G, children: String(pe) }, pe)) }),
      /* @__PURE__ */ e("p", { className: "sd-histogram__pread", children: W ?? "Pick a bar to read it." }),
      /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: pa.phoneNote })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: pa.peakRule(g[1]) })
  ] }) : null;
  return /* @__PURE__ */ e(
    Qe,
    {
      drawn: D ? { label: l ? String(l) : t, note: /* @__PURE__ */ a(Me, { children: [
        pa.peaksAt,
        " ",
        /* @__PURE__ */ e("b", { children: V })
      ] }), below: /* @__PURE__ */ a("div", { className: "sd-histogram__binnote", children: [
        /* @__PURE__ */ e("span", { className: "sd-boxplot__disc", "aria-hidden": "true", children: /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", fill: "none", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M3 20h18M6 20V12M10 20V6M14 20V10M18 20V15" }) }) }),
        /* @__PURE__ */ a("div", { children: [
          /* @__PURE__ */ e("span", { className: "sd-chart__dlabel sd-histogram__binlab", children: pa.binCanDo }),
          /* @__PURE__ */ e("p", { className: "sd-chart__note", children: pa.binNote })
        ] })
      ] }), aside: b ? void 0 : T, asideLabel: "Phone · 390 wide" } : void 0,
      tid: A,
      title: t,
      subtitle: l,
      status: i,
      example: d,
      source: y,
      tags: Y,
      showText: Ne ? !1 : C,
      className: F("sd-histogram", ae === "slider" && "sd-histogram--slider", m),
      controls: /* @__PURE__ */ a(Me, { children: [
        Ne && /* @__PURE__ */ a("div", { className: "sd-histogram__views", role: "group", "aria-label": pa.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !b, onClick: () => v(!1), children: pa.picture }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": b, onClick: () => v(!0), children: pa.textView })
        ] }),
        ae === "slider" ? /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ a("span", { className: "sd-histogram__slider", children: [
            /* @__PURE__ */ e("label", { className: "sd-histogram__flab", htmlFor: `${A}-bw`, children: pa.binWidth }),
            /* @__PURE__ */ e("input", { className: "sd-histogram__range", id: `${A}-bw`, type: "range", min: 0, max: u.length - 1, step: 1, value: Se, "aria-valuetext": p(G), onChange: (pe) => me(u[Number(pe.target.value)]) }),
            /* @__PURE__ */ e("span", { className: "sd-histogram__read", children: p(G) })
          ] }),
          /* @__PURE__ */ e("span", { className: "sd-histogram__phonew", children: qe })
        ] }) : qe,
        ve && /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": de, onClick: () => {
          K(!de), o.clear();
        }, children: "Shift bin edges by half a bin" }),
        !D && !(Ne && b) && /* @__PURE__ */ e(Ha, { what: "bin", labels: ce, onPrev: o.prev, onNext: o.next, onClear: o.clear, canClear: o.active !== null })
      ] }),
      text: N ?? /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ a("p", { children: [
          r.length,
          " ",
          g[1],
          ", from ",
          j.words(Math.min(...r)),
          " to ",
          j.words(Math.max(...r)),
          ". Bins of ",
          se(G),
          " width",
          de ? ", edges shifted by half a bin" : "",
          ". Peaks at this width: ",
          V,
          "."
        ] }),
        /* @__PURE__ */ e("ul", { children: P.map((pe, Be) => /* @__PURE__ */ a("li", { children: [
          n(pe),
          ": ",
          pe.count,
          " ",
          pe.count === 1 ? g[0] : g[1]
        ] }, Be)) })
      ] }),
      after: /* @__PURE__ */ a(Me, { children: [
        D && !b && /* @__PURE__ */ a("div", { className: "sd-histogram__pickrow", children: [
          /* @__PURE__ */ e(Ha, { what: "bin", labels: ce, onPrev: o.prev, onNext: o.next, onClear: o.clear, canClear: o.active !== null }),
          D && /* @__PURE__ */ e("p", { className: "sd-histogram__pickread", id: c, "aria-live": "polite", children: ke ? `${we(ke).value} ${we(ke).label}` : W ?? "Pick a bin to read its count in words." })
        ] }),
        /* @__PURE__ */ a("p", { className: F("sd-chart__note sd-chart__note--muted", D && "sd-vh"), children: [
          _ === void 0 ? `Bin width ${se(re)} by the Freedman–Diaconis rule.` : `Bin width set by the author: ${Q}`,
          " Height: ",
          O,
          ". Peaks at this width: ",
          V,
          " (a reading aid, not a test). Check two widths, and the rug, before naming a shape."
        ] }),
        !D && L
      ] }),
      children: Ne && b ? /* @__PURE__ */ a("ul", { className: "sd-histogram__text", children: [
        /* @__PURE__ */ e("li", { children: pa.textAll(r.length, g[1], j.words(Math.min(...r)), j.words(Math.max(...r))) }),
        /* @__PURE__ */ e("li", { children: pa.textShape(p(G), de, P.length, V) }),
        /* @__PURE__ */ e("li", { children: pa.textBins(P.map((pe) => `${n(pe)}, ${te(pe.count)}`).join("; ")) }),
        /* @__PURE__ */ e("li", { children: ke ? pa.textPick(n(ke), te(ke.count)) : pa.textNoPick })
      ] }) : /* @__PURE__ */ e(sa, { plotRef: R, label: t, onKeyDown: o.onKeyDown, describedBy: c, children: /* @__PURE__ */ a("svg", { width: $, height: S, role: "img", "aria-label": `${t}. ${r.length} ${g[1]} in ${P.length} bins of ${se(G)} width; the tallest holds ${X}.`, children: [
        /* @__PURE__ */ e(ka, { chart: "Histogram", orient: "left", kind: "bar", scale: H, ticks: E, format: (pe) => String(Math.round(pe * 100) / 100), at: ne, grid: D ? $ - 12 - ne : 0, title: O }),
        P.map((pe, Be) => {
          const Le = o.active === Be;
          return /* @__PURE__ */ a("g", { ...na(o, Be), children: [
            /* @__PURE__ */ e("rect", { className: "sd-hit", x: w(pe.from), y: be, width: Math.max(1, w(pe.to) - w(pe.from)), height: he }),
            pe.count > 0 && /* @__PURE__ */ e("rect", { className: F("sd-bin", "sd-anim", Le && "is-active"), x: w(pe.from), y: H(M(pe.count)), width: Math.max(1, w(pe.to) - w(pe.from)), height: k - H(M(pe.count)), "data-count": pe.count })
          ] }, `${pe.from}`);
        }),
        D ? /* @__PURE__ */ a("g", { children: [
          /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: ne, x2: $ - 12, y1: k, y2: k }),
          q.map((pe) => /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: w(pe), x2: w(pe), y1: k + 28, y2: k + 33 }),
            /* @__PURE__ */ e("text", { className: "sd-axis__label", x: w(pe), y: k + 44, textAnchor: "middle", children: j.num(pe) })
          ] }, pe)),
          z && /* @__PURE__ */ e("text", { className: "sd-axis__label", x: $ - 12, y: k + 64, textAnchor: "end", children: z }),
          /* @__PURE__ */ e("text", { className: "sd-histogram__note", x: $ - 12, y: 14, textAnchor: "end", children: pa.ghostNote })
        ] }) : /* @__PURE__ */ e(ka, { chart: "Histogram", orient: "bottom", kind: "position", scale: w, ticks: q, format: j.num, at: k, skipZero: ye, title: z }),
        /* @__PURE__ */ a("g", { className: "sd-rugs", "aria-hidden": "true", children: [
          r.map((pe, Be) => /* @__PURE__ */ e("line", { className: "sd-rug", x1: w(pe), x2: w(pe), y1: ue, y2: ue + (D ? 16 : 10) }, Be)),
          /* @__PURE__ */ e("text", { className: D ? "sd-histogram__note" : "sd-axis__label", x: D ? ne : $ - 10, y: D ? k + 64 : ue + 26, textAnchor: D ? "start" : "end", children: le ?? `Rug: one line per ${g[0]}` })
        ] }),
        U === "tooltip" && ke && /* @__PURE__ */ e(la, { mode: "tooltip", data: we(ke), at: { x: (w(ke.from) + w(ke.to)) / 2, y: H(M(ke.count)) }, bounds: { width: $, height: S } })
      ] }) })
    }
  );
}
function Ws(s, t, l) {
  var i, d;
  if ((i = t.children) != null && i.length) {
    const y = t.children.map((N) => Ws(s, N, l));
    return Object.fromEntries(l.map((N) => [N, y.reduce((C, h) => C + h[N], 0)]));
  }
  for (const y of l) {
    const N = (d = t.values) == null ? void 0 : d[y];
    (typeof N != "number" || !Number.isFinite(N) || N < 0) && Ae(s, `"${t.name}" has no count for "${y}". A gap is not a zero; leave the part out and say so.`);
  }
  return Object.fromEntries(l.map((y) => [y, t.values[y]]));
}
function Ln(s, t, l, i) {
  const d = [], y = (N, C, h, m, r, g) => {
    const _ = Ws(i, N, t), Q = { n: N, depth: C, a0: h, a1: m, path: r, parent: g, v: _ };
    d.push(Q);
    let Z = h;
    (N.children ?? []).forEach((ve, ae) => {
      const Ne = Ws(i, ve, t)[l], Y = _[l] ? (m - h) * Ne / _[l] : 0;
      y(ve, C + 1, Z, Z + Y, [...r, ae], Q), Z += Y;
    });
  };
  return y(s, 0, 0, 1, [], null), d;
}
function si({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, root: h, measures: m, directionLabels: r = ["Rows", "Upright"], stacked: g, pickButtons: _ = !0, kickerReadout: Q, blockLabels: Z, ruler: ve, twin: ae, scale: Ne, keyLabels: Y = ["Picked, and the levels above it", "Example count", "Counted"], tags: le, shareStyle: ce = "in" }) {
  var Te;
  const W = ce === "fraction" ? Zt : Mt;
  m.length || Ae("Icicle", "name at least one measure to size by."), (Te = h.children) != null && Te.length || Ae("Icicle", "an icicle needs parts under the whole.");
  const z = m.map((p) => p.key), [I, oe] = Pe(z[0]), [x, B] = Pe(null), [D, j] = Pe([]), re = Ln(h, z, I, "Icicle");
  re[0].v[I] === 0 && Ae("Icicle", "the whole is 0; there is nothing to divide.");
  const J = (p, me) => p.length === me.length && p.every((te, Se) => te === me[Se]), u = re.find((p) => J(p.path, D)) ?? re[0], G = (p) => p.path.length >= D.length && D.every((me, te) => me === p.path[te]), fe = (p) => p.path.length < D.length && p.path.every((me, te) => me === D[te]), de = re.filter((p) => G(p) && p !== u), { tid: K, rid: b, plotRef: v, width: P, pick: A } = ua(de.length, "panel", 720, "icicle"), c = x ?? (P < 560 ? "cols" : "rows"), R = m.find((p) => p.key === I), $ = (p) => `${p} ${p === 1 ? R.unit[0] : R.unit[1]}`, U = (p) => p.n.short ?? p.n.name, o = (p) => p === u ? "all" : G(p) ? W(p.v[I], u.v[I], u === re[0] ? void 0 : U(u)) : "", se = Math.max(...re.map((p) => p.depth)), O = c === "rows" ? 76 : Math.max(96, Math.floor((P - 4) / (se + 1))), M = c === "rows" ? P : 480, ee = (p) => Math.max(0, Math.min(M, (p - u.a0) / (u.a1 - u.a0) * M)), ge = (p) => c === "rows" && Q ? 64 * 2 ** Math.min(p, 2) : O, X = (p) => c === "rows" && Q ? 64 * (2 ** Math.min(p, 3) - 1) : p * O, _e = c === "rows" ? P : O * (se + 1), E = c === "rows" ? X(se + 1) : M, f = A.active === null ? null : de[A.active] ?? null, ne = (p) => {
    A.clear(), j(p === u ? D.slice(0, -1) : p.path);
  }, w = () => {
    A.clear(), j(D.slice(0, -1));
  }, be = (p) => {
    if (p.key === "Enter" && f) {
      p.preventDefault(), ne(f);
      return;
    }
    if (p.key === "Escape" && A.active === null && D.length) {
      p.preventDefault(), w();
      return;
    }
    A.onKeyDown(p);
  }, he = re.filter((p) => fe(p) || p === u), k = (p) => {
    var me;
    return {
      value: $(p.v[I]),
      label: `${p.n.name}: ${o(p)}. ${(me = p.n.children) != null && me.length ? `Holds ${p.n.children.length} parts.` : "No parts below."} ${m.filter((te) => te.key !== I).map((te) => `${p.v[te.key]} ${p.v[te.key] === 1 ? te.unit[0] : te.unit[1]}`).join(", ")}`.trim(),
      status: p.n.counted && !i ? l : p.n.counted ? "reading" : "illustrative",
      statusText: p.n.counted ? "Counted, our reading" : "Example count"
    };
  }, H = (p) => re.filter((me) => me.parent === p), ue = (p) => p === re[0] ? "all" : U(p), S = (p) => ce === "fraction" ? p.parent ? W(p.v[I], p.parent.v[I], ue(p.parent)) : "all" : p === u ? "all" : fe(p) ? Ge.levelAbove : W(p.v[I], u.v[I], ue(u)), q = (p) => p.n.counted && (ce !== "fraction" || I !== z[0]), ye = (p) => `${p.n.name}: ${$(p.v[I])}, ${S(p)}, ${q(p) ? Ge.countedReading : Ge.exampleWord}. ${p === u ? Ge.picked : Ge.pressToPick}`, n = m.find((p) => p.key !== I), V = (p) => p === re[0] ? { kicker: Ge.nothingPicked, head: m.map((me) => `${p.v[me.key]} ${me.unit[1]}`).join(" from "), line: Ge.pickHint(R.label) } : {
    kicker: `${p.depth === 1 ? Ge.area : Ge.topic} · ${p.n.counted ? Ge.sourcesCounted : Ge.exampleCounts}`,
    head: p.n.name,
    line: `${$(p.v[I])}, ${W(p.v[I], p.parent.v[I], p.parent === re[0] ? "all areas" : p.parent.n.name)}.${n ? ` By ${n.unit[1]} it is ${W(p.v[n.key], p.parent.v[n.key])}.` : ""}`
  }, we = (p, me, te, Se, qe) => {
    const L = Se - 16, Oe = [], Re = p.depth === 1 && De(p.n.name, 14) > L ? U(p) : p.n.name;
    De(Re, 14) <= L && Oe.push(Re);
    const Ee = $(p.v[I]);
    De(Ee, 13) <= L ? Oe.push(Ee) : L >= 12 && Oe.push(String(p.v[I]));
    const je = te ? Ge.levelAbove : p === u ? "all" : W(p.v[I], u.v[I]);
    return De(je, 13) <= L && qe > 50 && Oe.push(je), Oe.slice(0, Math.max(0, Math.floor((Math.min(qe, me.height) - 8) / 18)));
  }, ke = re.filter((p) => (fe(p) || p === u || G(p)) && ee(p.a1) - ee(p.a0) > 2);
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: K,
      tags: le,
      title: s,
      subtitle: t,
      status: l,
      example: i,
      source: d,
      showText: N,
      className: F("sd-icicle sd-v3", Q && "sd-icicle--board", C),
      hideHead: Q,
      controls: /* @__PURE__ */ a(Me, { children: [
        m.length > 1 && /* @__PURE__ */ e(ze, { label: "Size by", value: I, onChange: (p) => {
          oe(p), A.clear();
        }, options: m.map((p) => ({ value: p.key, label: p.label })) }),
        /* @__PURE__ */ e(ze, { label: "Direction", value: c, onChange: (p) => B(p), options: [{ value: "rows", label: Q ? /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e(gt, { cols: !1 }),
          r[0]
        ] }) : r[0] }, { value: "cols", label: Q ? /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e(gt, { cols: !0 }),
          r[1]
        ] }) : r[1] }] }),
        /* @__PURE__ */ a("button", { type: "button", className: "sd-v3__btn", disabled: !D.length, onClick: w, children: [
          Q && /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M15 5l-7 7 7 7" }) }),
          "Step out"
        ] }),
        _ && /* @__PURE__ */ e(Ha, { what: "block", onPrev: A.prev, onNext: A.next, onClear: A.clear, canClear: A.active !== null })
      ] }),
      text: y ?? /* @__PURE__ */ e(
        aa,
        {
          caption: `${u.n.name}, sized by ${R.label.toLowerCase()}. Shares are of ${u === re[0] ? "the whole" : U(u)}.`,
          columns: ["Part", ...m.map((p) => p.label), "Share"],
          rows: [u, ...de].map((p) => [`${"· ".repeat(Math.max(0, p.depth - u.depth))}${p.n.name}`, ...m.map((me) => String(p.v[me.key])), o(p)])
        }
      ),
      after: /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e("nav", { className: F("sd-icicle__crumbs", Q && "sd-vh"), "aria-label": "Where you are", children: /* @__PURE__ */ e("ol", { children: he.map((p) => /* @__PURE__ */ e("li", { children: p === u ? /* @__PURE__ */ e("span", { "aria-current": "true", children: p.n.name }) : /* @__PURE__ */ e("button", { type: "button", className: "sd-v3__btn", onClick: () => {
          A.clear(), j(p.path);
        }, children: p.n.name }) }, p.path.join("."))) }) }),
        /* @__PURE__ */ a("p", { className: F("sd-chart__note sd-chart__note--muted", Q && "sd-vh"), children: [
          "Lengths are drawn to scale by ",
          R.label.toLowerCase(),
          ". Every share is said in words, relative to the picked block (",
          u.n.name,
          "): the nearest “N in M”, with “about” when it is not exact."
        ] }),
        Q ? /* @__PURE__ */ e(Pn, { id: b, ...V(f ?? u) }) : /* @__PURE__ */ e(la, { mode: "panel", id: b, hint: `${u.n.name}: ${$(u.v[I])}. Pick a block to read its share; Enter stretches it across.`, data: f ? k(f) : null, pinned: A.pinned, onClose: A.clear }),
        !Q && /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-icicle__block is-anc", x: 1, y: 1, width: 20, height: 12 }) }),
              Y[0]
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-icicle__block is-example", x: 1, y: 1, width: 20, height: 12 }) }),
              Y[1]
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-icicle__block is-counted", x: 1, y: 1, width: 20, height: 12 }) }),
              Y[2]
            ] })
          ] }),
          Ne && /* @__PURE__ */ e("p", { className: "sd-icicle__lab", children: Ge.scale(R.unit[0], M / u.v[I]) })
        ] }),
        ve && (ce === "fraction" ? /* @__PURE__ */ e(_t, { marks: Gt, note: Ge.rulerNoteFraction }) : /* @__PURE__ */ e(_t, {})),
        ae && Q && /* @__PURE__ */ e("p", { className: "sd-icicle__lab", children: Ge.twinLab }),
        ae && /* @__PURE__ */ a("div", { className: "sd-icicle__twin", children: [
          /* @__PURE__ */ a("div", { className: "sd-icicle__twinhead", children: [
            /* @__PURE__ */ e("span", { className: "sd-icicle__twint", children: u === re[0] ? Ge.byArea : H(u).length ? Ge.inside(U(u)) : u.n.name }),
            i && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: Ge.example })
          ] }),
          /* @__PURE__ */ e(Tt, { label: Ge.tableFrame, className: "sd-frame--flat", children: /* @__PURE__ */ a("table", { className: "sd-icicle__table", children: [
            /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
              /* @__PURE__ */ e("th", { scope: "col", children: Ge.part }),
              m.map((p) => /* @__PURE__ */ e("th", { scope: "col", children: p.label }, p.key)),
              /* @__PURE__ */ e("th", { scope: "col", children: Ge.share })
            ] }) }),
            /* @__PURE__ */ e("tbody", { children: (H(u).length ? H(u) : [u]).map((p) => /* @__PURE__ */ a("tr", { children: [
              /* @__PURE__ */ e("th", { scope: "row", children: p.depth === 1 ? U(p) : p.n.name }),
              m.map((me) => /* @__PURE__ */ e("td", { className: F(me.key === I && "is-on"), children: p.n.counted && me.key !== z[0] ? Ge.counted(p.v[me.key]) : p.v[me.key] }, me.key)),
              /* @__PURE__ */ e("td", { children: p === u ? "all" : W(p.v[I], u.v[I]) })
            ] }, p.path.join("."))) })
          ] }) }),
          /* @__PURE__ */ e("p", { className: "sd-icicle__twinnote", children: I === z[0] ? Ge.twinNote : Ge.twinNoteOther })
        ] })
      ] }),
      children: /* @__PURE__ */ a("div", { className: "sd-icicle__card", children: [
        /* @__PURE__ */ e(sa, { plotRef: v, label: s, onKeyDown: be, describedBy: b, className: "sd-v3__plot", children: /* @__PURE__ */ e("svg", { width: _e, height: E, role: "img", "aria-label": `${s}: ${u.n.name} across the full ${c === "rows" ? "width" : "height"}, sized by ${R.label.toLowerCase()}, ${de.length} blocks below.`, children: ke.map((p) => {
          const me = ee(p.a0), Se = ee(p.a1) - me, qe = X(p.depth), L = 1.5, Oe = c === "rows" ? { x: me + L, y: qe + L, width: Se - 2 * L, height: ge(p.depth) - 2 * L } : { x: qe + L, y: me + L, width: O - 2 * L, height: Se - 2 * L }, Re = de.indexOf(p), Ee = fe(p) || p === u, je = `${p.n.name} · ${p.v[I]}`, ie = c === "rows" ? Se - 12 : O - 12, T = c === "rows" ? ge(p.depth) : Se, pe = De(je, 14) <= ie ? je : De(U(p), 14) <= ie ? U(p) : "", Be = o(p), Le = De(Be, 13) <= ie && T >= 46 ? Be : "";
          return /* @__PURE__ */ a("g", { className: F("sd-icicle__g", Ee && "is-anc", A.active === Re && "is-on"), "data-part": p.n.name, "aria-label": Z ? ye(p) : void 0, ...Re >= 0 ? na(A, Re) : {}, onClick: () => ne(p), children: [
            /* @__PURE__ */ e("rect", { className: F("sd-icicle__block", Ee ? "is-anc" : (Q ? q(p) : p.n.counted) ? "is-counted" : "is-example", p.depth === 1 && "is-d1", A.active === Re && "is-on"), ...Oe }),
            g ? we(p, Oe, Ee && p !== u, c === "rows" ? Se : O, T).map((xe, Ce) => /* @__PURE__ */ e("text", { className: Ce ? "sd-icicle__share" : "sd-icicle__name", x: Oe.x + 8, y: Oe.y + 20 + Ce * 18, children: xe }, Ce)) : /* @__PURE__ */ a(Me, { children: [
              pe && T >= 26 && /* @__PURE__ */ e("text", { className: "sd-icicle__name", x: Oe.x + 6, y: Oe.y + 19, children: pe }),
              pe && Le && /* @__PURE__ */ e("text", { className: "sd-icicle__share", x: Oe.x + 6, y: Oe.y + 38, children: Le })
            ] })
          ] }, p.path.join(".") || "root");
        }) }) }),
        Q && /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ a("ul", { className: "sd-v3__key", "aria-label": "Key", children: [
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-icicle__block is-anc", x: 1, y: 1, width: 20, height: 12 }) }),
              Y[0]
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-icicle__block is-example", x: 1, y: 1, width: 20, height: 12 }) }),
              Y[1]
            ] }),
            /* @__PURE__ */ a("li", { children: [
              /* @__PURE__ */ e("svg", { width: 22, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-icicle__block is-counted", x: 1, y: 1, width: 20, height: 12 }) }),
              Y[2]
            ] })
          ] }),
          Ne && /* @__PURE__ */ e("p", { className: "sd-icicle__lab", children: Ge.scale(R.unit[0], M / u.v[I]) })
        ] })
      ] })
    }
  );
}
function Pn({ id: s, kicker: t, head: l, line: i }) {
  return /* @__PURE__ */ a("div", { className: "sd-icicle__ro", id: s, "aria-live": "polite", children: [
    /* @__PURE__ */ e("span", { className: "sd-icicle__rok", children: t }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__roh", children: l }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__rol", children: i })
  ] });
}
const qn = [[0.1, "1 in 10"], [0.2, "1 in 5"], [0.25, "1 in 4"], [1 / 3, "1 in 3"], [0.5, "1 in 2"], [2 / 3, "2 in 3"], [0.75, "3 in 4"]];
function _t({ title: s = Ge.rulerHead, note: t = Ge.rulerNote, marks: l = qn, className: i }) {
  return /* @__PURE__ */ a("div", { className: F("sd-icicle__ruler", i), children: [
    /* @__PURE__ */ e("p", { className: "sd-icicle__lab", children: s }),
    /* @__PURE__ */ a("svg", { width: "100%", height: "62", role: "img", "aria-label": l.map(([, d]) => d).join(", "), children: [
      /* @__PURE__ */ e("line", { className: "sd-icicle__rline", x1: "2.78%", x2: "97.22%", y1: 31, y2: 31 }),
      /* @__PURE__ */ e("line", { className: "sd-icicle__rline", x1: "2.78%", x2: "2.78%", y1: 24, y2: 38 }),
      /* @__PURE__ */ e("line", { className: "sd-icicle__rline", x1: "97.22%", x2: "97.22%", y1: 24, y2: 38 }),
      l.map(([d, y], N) => {
        const C = `${+((10 + 340 * d) / 360 * 100).toFixed(2)}%`;
        return /* @__PURE__ */ a("g", { children: [
          /* @__PURE__ */ e("line", { className: "sd-icicle__rline", x1: C, x2: C, y1: 25, y2: 37 }),
          /* @__PURE__ */ e("text", { className: "sd-icicle__rtick", x: C, y: N % 2 ? 54 : 17, textAnchor: "middle", children: y })
        ] }, y);
      })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-icicle__twinnote", children: t })
  ] });
}
function gt({ cols: s }) {
  return /* @__PURE__ */ a("svg", { className: "sd-icicle__dir", width: "18", height: "18", viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: [
    /* @__PURE__ */ e("rect", { x: "3", y: "4", width: "18", height: "16", rx: "2" }),
    s ? /* @__PURE__ */ e("path", { d: "M9 4v16M15 4v16" }) : /* @__PURE__ */ e("path", { d: "M3 9h18M3 15h18" })
  ] });
}
function ti({ title: s, rows: t, cols: l, links: i, clusters: d = [], example: y = !0, verb: N = "rests on", kickerReadout: C, twinTitle: h, boardLayout: m, className: r }) {
  for (const o of i) (!t.includes(o.row) || !l.includes(o.col)) && Ae("AdjacencyMatrix", `the link ${o.row} → ${o.col} names a row or column that is not drawn.`);
  const g = ia(void 0, "matrix"), [_, Q] = ma(900), Z = Q < 600, [ve, ae] = Pe("cluster"), [Ne, Y] = Pe(null), [le, ce] = Pe(null), W = (o, se) => i.find((O) => O.row === o && O.col === se), z = (o) => i.filter((se) => se.row === o).length, I = (o) => i.filter((se) => se.col === o).length, oe = (o, se) => ve === "az" ? [...o].sort((O, M) => O.localeCompare(M)) : ve === "count" ? [...o].sort((O, M) => se(M) - se(O) || o.indexOf(O) - o.indexOf(M)) : o, x = oe(t, z), B = oe(l, I), D = Math.max(1, ...t.map(z)), j = Math.max(1, ...l.map(I)), re = i.filter((o) => o.status === "sourced").length, J = (o, se) => {
    if (ve !== "cluster") return "";
    const O = d.find((ge) => ge.rows.includes(o) && ge.cols.includes(se));
    if (!O) return "";
    const M = x.indexOf(o), ee = B.indexOf(se);
    return F("in-cluster", !O.rows.includes(x[M - 1]) && "cl-top", !O.rows.includes(x[M + 1]) && "cl-bottom", !O.cols.includes(B[ee - 1]) && "cl-left", !O.cols.includes(B[ee + 1]) && "cl-right");
  }, u = Ne ? { r: x[Ne[0]], c: B[Ne[1]] } : null, G = (o) => {
    const [se, O] = Ne ?? [0, 0], M = o.key;
    let ee = null;
    if (!Ne && ["ArrowRight", "ArrowLeft", "ArrowUp", "ArrowDown", "Home", "End"].includes(M)) ee = [0, 0];
    else if (M === "ArrowRight") ee = [se, Math.min(B.length - 1, O + 1)];
    else if (M === "ArrowLeft") ee = [se, Math.max(0, O - 1)];
    else if (M === "ArrowDown") ee = [Math.min(x.length - 1, se + 1), O];
    else if (M === "ArrowUp") ee = [Math.max(0, se - 1), O];
    else if (M === "Home") ee = [se, 0];
    else if (M === "End") ee = [se, B.length - 1];
    else if (M === "Escape") {
      Y(null), o.preventDefault();
      return;
    }
    ee && (o.preventDefault(), Y(ee));
  }, fe = (o) => o === "sourced" ? "sourced" : "our reading", de = u ? (() => {
    const o = W(u.r, u.c);
    return o ? `${u.r} ${N} ${u.c} · ${fe(o.status)}${y ? " · example" : ""}.` : `${u.r} does not ${N.replace(/s(\b| )/, "$1")} ${u.c}: a gap, no link.`;
  })() : le ? le.kind === "row" ? `${le.name} ${N} ${i.filter((o) => o.row === le.name).map((o) => o.col).join(", ") || "nothing yet"}.` : `${i.filter((o) => o.col === le.name).map((o) => o.row).join(", ") || "Nothing"} ${N} ${le.name}.` : null, K = /* @__PURE__ */ e("ul", { className: "sd-matrix__twin", children: x.map((o) => /* @__PURE__ */ a("li", { children: [
    /* @__PURE__ */ e("span", { className: "sd-matrix__tname", children: o }),
    /* @__PURE__ */ a("ul", { children: [
      i.filter((se) => se.row === o).map((se) => /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("span", { className: F("sd-matrix__mark", `is-${se.status}`), "aria-hidden": "true" }),
        se.col,
        " · ",
        fe(se.status)
      ] }, se.col)),
      !z(o) && /* @__PURE__ */ e("li", { children: "No link yet" })
    ] })
  ] }, o)) }), b = C ? /* @__PURE__ */ a("div", { className: "sd-icicle__ro sd-matrix__ro", id: `${g}-ro`, "aria-live": "polite", children: [
    /* @__PURE__ */ e("span", { className: "sd-icicle__rok", children: u ? Pa.cellKicker(W(u.r, u.c) ? fe(W(u.r, u.c).status) : Pa.gap) : le ? le.kind === "row" ? Pa.rowKicker(N, z(le.name)) : Pa.colKicker(I(le.name)) : Pa.nothingPicked }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__roh", children: u ? u.r : le ? le.name : Pa.pickHead }),
    /* @__PURE__ */ e("span", { className: "sd-icicle__rol", children: de ?? Pa.idle(t.length, l.length, i.length, re) })
  ] }) : /* @__PURE__ */ e("p", { className: "sd-matrix__readout", id: `${g}-ro`, "aria-live": "polite", children: de ?? `${t.length} rows, ${l.length} columns, ${i.length} links out of ${t.length * l.length}. ${re} sourced; ${i.length - re} our reading. Empty cells are gaps.` }), v = 214, P = 158, A = 42, c = m && /* @__PURE__ */ a("svg", { className: "sd-matrix__lines", "aria-hidden": "true", focusable: "false", width: "100%", height: "100%", children: [
    Array.from({ length: x.length + 1 }, (o, se) => /* @__PURE__ */ e("line", { x1: v, x2: v + B.length * A, y1: P + se * A, y2: P + se * A }, `h${se}`)),
    Array.from({ length: B.length + 1 }, (o, se) => /* @__PURE__ */ e("line", { x1: v + se * A, x2: v + se * A, y1: P, y2: P + x.length * A }, `v${se}`)),
    ve === "cluster" && d.map((o, se) => {
      const O = o.rows.map((ee) => x.indexOf(ee)), M = o.cols.map((ee) => B.indexOf(ee));
      return /* @__PURE__ */ e("rect", { className: "sd-matrix__block", x: v + Math.min(...M) * A, y: P + Math.min(...O) * A, width: (Math.max(...M) - Math.min(...M) + 1) * A, height: (Math.max(...O) - Math.min(...O) + 1) * A }, se);
    })
  ] }), R = /* @__PURE__ */ a("div", { className: "sd-matrix__wrap", tabIndex: 0, role: "group", "aria-label": `${s}. Arrow keys move cell to cell; Home and End jump along a row.`, "aria-describedby": `${g}-ro`, onKeyDown: G, onBlur: () => Y(null), children: [
    c,
    /* @__PURE__ */ a("table", { className: "sd-matrix__table", role: "presentation", children: [
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
        /* @__PURE__ */ e("th", { "aria-hidden": "true" }),
        B.map((o) => /* @__PURE__ */ e("th", { className: F("sd-matrix__col", (le == null ? void 0 : le.kind) === "col" && le.name === o && "is-lit"), children: /* @__PURE__ */ e("button", { type: "button", tabIndex: -1, className: "sd-matrix__name", onClick: () => ce((le == null ? void 0 : le.name) === o ? null : { kind: "col", name: o }), children: o }) }, o)),
        /* @__PURE__ */ e("th", { "aria-hidden": "true" })
      ] }) }),
      /* @__PURE__ */ a("tbody", { children: [
        x.map((o, se) => /* @__PURE__ */ a("tr", { className: F((le == null ? void 0 : le.kind) === "row" && le.name === o && "is-lit"), children: [
          /* @__PURE__ */ e("th", { className: "sd-matrix__row", children: /* @__PURE__ */ e("button", { type: "button", tabIndex: -1, className: "sd-matrix__name", onClick: () => ce((le == null ? void 0 : le.name) === o ? null : { kind: "row", name: o }), children: o }) }),
          B.map((O, M) => {
            const ee = W(o, O);
            return /* @__PURE__ */ e("td", { className: F("sd-matrix__cell", J(o, O), Ne && Ne[0] === se && Ne[1] === M && "is-at", le && (le.kind === "row" ? le.name === o : le.name === O) && "is-lit"), "data-cell": `${o}|${O}`, onClick: () => Y([se, M]), children: ee && /* @__PURE__ */ e("span", { className: F("sd-matrix__mark", `is-${ee.status}`) }) }, O);
          }),
          /* @__PURE__ */ a("td", { className: "sd-matrix__margin", children: [
            /* @__PURE__ */ e("svg", { width: 44, height: 14, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-matrix__count", x: 0, y: 3, width: Math.max(1, 36 * z(o) / D), height: 8 }) }),
            /* @__PURE__ */ e("span", { children: z(o) })
          ] })
        ] }, o)),
        /* @__PURE__ */ a("tr", { children: [
          /* @__PURE__ */ e("th", { "aria-hidden": "true" }),
          B.map((o) => /* @__PURE__ */ a("td", { className: "sd-matrix__margin is-col", children: [
            /* @__PURE__ */ e("svg", { width: 14, height: 30, "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-matrix__count", x: 3, y: 30 - Math.max(1, 26 * I(o) / j), width: 8, height: Math.max(1, 26 * I(o) / j) }) }),
            /* @__PURE__ */ e("span", { children: I(o) })
          ] }, o)),
          /* @__PURE__ */ e("td", {})
        ] })
      ] })
    ] })
  ] }), $ = /* @__PURE__ */ a("ul", { className: "sd-matrix__key", "aria-label": "Key", children: [
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-matrix__mark is-sourced", "aria-hidden": "true" }),
      "Sourced link, solid"
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-matrix__mark is-reading", "aria-hidden": "true" }),
      "Our reading, dashed"
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-matrix__gapkey", "aria-hidden": "true" }),
      "Gap, no link"
    ] }),
    ve === "cluster" && d.length > 0 && /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-matrix__clkey", "aria-hidden": "true" }),
      "Cluster block"
    ] })
  ] }), U = /* @__PURE__ */ e(Me, { children: h ? /* @__PURE__ */ a("div", { className: "sd-matrix__twincard", children: [
    /* @__PURE__ */ a("div", { className: "sd-pack__twinhead", children: [
      /* @__PURE__ */ e("span", { className: "sd-pack__twint", children: h }),
      y && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: Pa.example })
    ] }),
    K
  ] }) : /* @__PURE__ */ a("details", { className: "sd-astext", children: [
    /* @__PURE__ */ e("summary", { className: "sd-astext__summary", children: "The links as a list" }),
    /* @__PURE__ */ e("div", { className: "sd-astext__body", children: K })
  ] }) });
  return m && !Z ? /* @__PURE__ */ a("section", { className: F("sd-matrix sd-matrix--board", r), "aria-labelledby": g, ref: _, children: [
    /* @__PURE__ */ e("h2", { className: "sd-vh", id: g, children: s }),
    /* @__PURE__ */ a("div", { className: "sd-matrix__bgrid", children: [
      /* @__PURE__ */ a("div", { className: "sd-matrix__bmain", children: [
        /* @__PURE__ */ a("div", { className: "sd-matrix__tool", children: [
          /* @__PURE__ */ e(ze, { label: "Order", value: ve, onChange: (o) => {
            ae(o);
          }, options: [{ value: "az", label: "A to Z" }, { value: "cluster", label: "By cluster" }, { value: "count", label: "By count" }] }),
          y && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Example links" })
        ] }),
        R,
        $
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-matrix__bside", children: [
        /* @__PURE__ */ a("div", { className: "sd-matrix__btop", children: [
          b,
          /* @__PURE__ */ a("div", { className: "sd-matrix__tip", children: [
            /* @__PURE__ */ e("p", { className: "sd-pack__lab sd-icicle__lab", children: Pa.tipHead }),
            /* @__PURE__ */ e("p", { children: Pa.tipText })
          ] })
        ] }),
        /* @__PURE__ */ e("p", { className: "sd-icicle__lab", children: Pa.twinLab }),
        U
      ] })
    ] })
  ] }) : /* @__PURE__ */ a("section", { className: F("sd-matrix", r), "aria-labelledby": g, ref: _, children: [
    /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: g, children: s }),
      y && /* @__PURE__ */ e(Fe, { kind: "illustrative", children: "Example links" })
    ] }),
    /* @__PURE__ */ e("div", { className: "sd-chart__controls", children: !Z && /* @__PURE__ */ e(ze, { label: "Order", value: ve, onChange: (o) => {
      ae(o);
    }, options: [{ value: "az", label: "A to Z" }, { value: "cluster", label: "By cluster" }, { value: "count", label: "By count" }] }) }),
    b,
    Z ? K : /* @__PURE__ */ a(Me, { children: [
      R,
      $,
      U
    ] })
  ] });
}
function Gs(s, t, l = String) {
  const [i, d] = s.count >= t.count ? [s, t] : [t, s];
  return i.count === 0 || (i.count - d.count) / i.count > 0.05 ? null : `${i.label} ${l(i.count)} vs ${d.label} ${l(d.count)}, ${l(i.count - d.count)} apart`;
}
function ni({ title: s, subtitle: t, status: l, example: i, source: d, textEquivalent: y, showText: N, className: C, groups: h, parts: m = [], partsShort: r, splitExample: g = !0, unit: _, numberFormat: Q = "international", height: Z = 360, showKey: ve, groupWord: ae = "Group", partWord: Ne = "part", readoutBox: Y, realTotals: le = [], twin: ce, splitToggle: W = !0, gapWords: z = !0, cols: I }) {
  h.length || Ae("Treemap", "no groups to draw."), h.length > 5 && Ae("Treemap", `at most 5 groups can be told apart (got ${h.length}); fold the rest into one "Other" group.`);
  for (const n of h)
    if (Xe("Treemap", n.count, n.label), (n.count < 0 || !Number.isInteger(n.count)) && Ae("Treemap", `"${n.label}" must be a whole count from zero.`), n.split) {
      n.split.length !== m.length && Ae("Treemap", `"${n.label}" has ${n.split.length} parts in its split, but ${m.length} parts are named.`), n.split.forEach((we, ke) => {
        Xe("Treemap", we, `${n.label}, ${m[ke]}`), we < 0 && Ae("Treemap", `"${n.label}, ${m[ke]}" is below zero.`);
      });
      const V = n.split.reduce((we, ke) => we + ke, 0);
      V !== n.count && Ae("Treemap", `the parts of "${n.label}" add to ${V}, not ${n.count}. Add an "Other" part so the total is honest.`);
    }
  const oe = h.every((n) => n.split) && m.length > 0, x = (n) => ea(n, Q), B = h.reduce((n, V) => n + V.count, 0), [D, j] = Pe("tree"), [re, J] = Pe(!g || !W), u = oe && re, G = u ? h.flatMap((n, V) => n.split.map((we, ke) => ({ g: V, p: ke }))) : h.map((n, V) => ({ g: V, p: null })), { tid: fe, rid: de, plotRef: K, width: b, pick: v } = ua(G.length, "panel", 640, "tree"), P = v.active === null ? null : G[v.active] ?? null, A = (n, V) => G.findIndex((we) => we.g === n && we.p === V), c = (n) => (r == null ? void 0 : r[n]) ?? m[n], R = Math.max(200, I ? b - 20 : b), $ = z && h.length === 2 ? Gs(h[0], h[1], x) : null, U = g ? "example" : "", o = P ? (() => {
    const n = h[P.g];
    if (P.p === null)
      return { value: `${x(n.count)} ${_}`, label: `${n.label}: ${xs(n.count, B)} of all ${x(B)} ${_}.`, status: l };
    const V = n.split[P.p], we = h.filter((ke, Te) => Te !== P.g).map((ke) => `${ke.label} ${x(ke.split[P.p])}`).join(", ");
    return {
      value: `${x(V)} ${_}`,
      label: `${n.label}, ${m[P.p]}${U ? ` (${U})` : ""}: ${xs(V, n.count)} of ${n.label}. The same part elsewhere is outlined in rust: ${we}.`,
      status: g ? "illustrative" : l
    };
  })() : null, se = (n, V) => String(Math.round(n / V * 1e3) / 10), O = P ? (() => {
    const n = h[P.g];
    if (P.p === null) return { k: Ma.groupKicker(n.label), big: `${x(n.count)} ${_}`, t: Ma.groupText(se(n.count, B), _, Ne) };
    const V = n.split[P.p], we = h.find((ke, Te) => Te !== P.g);
    return { k: Ma.partKicker(n.label, m[P.p]), big: `${x(V)} ${_}`, t: Ma.partText(String(Math.round(V / n.count * 100)), n.label, _, Ne, (we == null ? void 0 : we.label) ?? "", we ? x(we.split[P.p]) : "") };
  })() : { k: Ma.nothingPicked, big: `${x(B)} ${_}`, t: Ma.hint(h.map((n) => [x(n.count), n.label])) }, M = (n) => h.reduce((V, we) => V + we.split[n], 0), ee = I ? 32 : 28, ge = (() => {
    let n = 0;
    return h.map((V, we) => {
      const ke = B ? R * V.count / B : 0;
      let Te = ee;
      const p = u ? V.split.map((te, Se) => {
        const qe = V.count ? Z * te / V.count : 0, L = { p: Se, x: n, y: Te, w: ke, h: qe, n: te };
        return Te += qe, L;
      }) : [], me = { gi: we, x: n, w: ke, cells: p };
      return n += ke, me;
    });
  })(), X = Math.min(R / 2 - 8, 190), _e = u ? X * 0.62 : X, E = X * 0.3, f = R / 2, ne = X + 8, w = (n, V) => `${(f + V * Math.sin(n)).toFixed(1)} ${(ne - V * Math.cos(n)).toFixed(1)}`, be = (n, V, we, ke) => {
    V - n >= 2 * Math.PI - 1e-6 && (V = n + 2 * Math.PI - 1e-4);
    const Te = V - n > Math.PI ? 1 : 0;
    return `M${w(n, ke)}A${ke} ${ke} 0 ${Te} 1 ${w(V, ke)}L${w(V, we)}A${we} ${we} 0 ${Te} 0 ${w(n, we)}Z`;
  };
  let he = 0;
  const k = h.map((n, V) => {
    const we = he, ke = he + (B ? 2 * Math.PI * n.count / B : 0);
    he = ke;
    let Te = we;
    const p = u ? n.split.map((me, te) => {
      const Se = Te + (B ? 2 * Math.PI * me / B : 0), qe = { p: te, a0: Te, a1: Se, n: me };
      return Te = Se, qe;
    }) : [];
    return { gi: V, a0: we, a1: ke, segs: p };
  }), H = D === "tree" ? ee + Z + (I ? 0 : 4) : ne + X + 8, ue = (n, V) => F("sd-treemap__cell", `sd-treemap__cell--g${n % 2}`, g && !I && "is-example", (P == null ? void 0 : P.p) === V && (P.g === n ? "is-on" : "is-twin")), S = (n, V) => `${h[n].label}, ${m[V]}: ${x(h[n].split[V])} ${_}${g ? ", example split" : ""}.`, q = (n) => F("sd-treemap__group", (P == null ? void 0 : P.g) === n && P.p === null && "is-on"), ye = /* @__PURE__ */ a(Me, { children: [
    Y ? /* @__PURE__ */ a("div", { className: "sd-tmap__box", id: de, role: "status", "aria-live": "polite", children: [
      /* @__PURE__ */ e("span", { className: "sd-tmap__kicker", children: O.k }),
      /* @__PURE__ */ e("span", { className: "sd-tmap__big", children: O.big }),
      /* @__PURE__ */ e("span", { className: "sd-tmap__said", children: O.t })
    ] }) : /* @__PURE__ */ e(la, { mode: "panel", id: de, hint: `Pick a block to read it here. ${x(B)} ${_} in all.`, data: o }),
    ce && /* @__PURE__ */ a("div", { className: "sd-tmap__twin", children: [
      /* @__PURE__ */ e("p", { className: "sd-tmap__twinh", children: ce.title }),
      /* @__PURE__ */ a("table", { className: "sd-tmap__table", children: [
        /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
          /* @__PURE__ */ e("th", { scope: "col", children: ce.partHead }),
          h.map((n) => /* @__PURE__ */ e("th", { scope: "col", children: n.label }, n.label)),
          /* @__PURE__ */ e("th", { scope: "col", children: "Total" })
        ] }) }),
        /* @__PURE__ */ a("tbody", { children: [
          oe && m.map((n, V) => /* @__PURE__ */ a("tr", { className: F("is-example", (P == null ? void 0 : P.p) === V && "is-on"), children: [
            /* @__PURE__ */ e("th", { scope: "row", children: n }),
            h.map((we) => /* @__PURE__ */ e("td", { children: x(we.split[V]) }, we.label)),
            /* @__PURE__ */ a("td", { className: F("sd-strong", le.includes(V) && "is-real"), children: [
              x(M(V)),
              le.includes(V) ? ` ${Ma.real}` : ""
            ] })
          ] }, n)),
          /* @__PURE__ */ a("tr", { className: "sd-tmap__all", children: [
            /* @__PURE__ */ e("th", { scope: "row", children: Ma.allRow(_) }),
            h.map((n) => /* @__PURE__ */ e("td", { children: x(n.count) }, n.label)),
            /* @__PURE__ */ e("td", { children: x(B) })
          ] })
        ] })
      ] }),
      /* @__PURE__ */ a("p", { className: "sd-tmap__tagline", children: [
        /* @__PURE__ */ e(Fe, { kind: "reading", children: Ma.realTag }),
        " ",
        /* @__PURE__ */ e("span", { children: ce.realNote })
      ] }),
      oe && /* @__PURE__ */ a("p", { className: "sd-tmap__tagline", children: [
        /* @__PURE__ */ e(Fe, { kind: "illustrative", children: Ma.exampleTag }),
        " ",
        /* @__PURE__ */ e("span", { children: ce.exampleNote })
      ] })
    ] })
  ] });
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: fe,
      title: s,
      subtitle: t,
      status: l,
      statuses: u && g && W ? ["illustrative"] : void 0,
      example: i,
      source: d,
      showText: ce ? !1 : N,
      className: F("sd-treemap", I && "sd-treemap--cols", C),
      hideHead: I,
      controls: /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e(ze, { label: "Show as", value: D, onChange: (n) => j(n), options: [{ value: "tree", label: "Treemap" }, { value: "sun", label: "Sunburst" }] }),
        oe && g && W && /* @__PURE__ */ e(Bs, { label: Wa.showExampleSplit, checked: re, onChange: (n) => {
          J(n.target.checked), v.clear();
        } })
      ] }),
      text: y ?? /* @__PURE__ */ e(
        aa,
        {
          caption: `${_[0].toUpperCase()}${_.slice(1)} by ${oe ? "part and " : ""}group. ${oe && g ? "The group totals are counted; the split inside them is an example." : ""}`,
          columns: ["", ...h.map((n) => n.label), "Total"],
          rows: [
            ...oe ? m.map((n, V) => [`${n}${g ? " (example)" : ""}`, ...h.map((we) => x(we.split[V])), x(h.reduce((we, ke) => we + ke.split[V], 0))]) : [],
            [`All ${_}`, ...h.map((n) => x(n.count)), x(B)]
          ]
        }
      ),
      after: /* @__PURE__ */ a(Me, { children: [
        $ && /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
          /* @__PURE__ */ a("strong", { children: [
            $,
            "."
          ] }),
          " Near-equal parts: read the gap in the words, not the areas."
        ] }),
        /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          D === "tree" ? `Drawn to scale: one ${_ === "%" ? "point" : _.replace(/s$/, "")} is the same area everywhere.` : `The extra view: one ${_.replace(/s$/, "")} is the same angle in each ring. Angles are harder to compare than areas; the treemap is the default.`,
          oe && !u ? ` The split inside each group is ${g ? "an example, hidden until asked for" : "hidden"}.` : ""
        ] }),
        ve && oe && /* @__PURE__ */ a("ul", { className: "sd-tmap__key", children: [
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: "26", height: "18", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: "sd-tmap__kframe", x: "1.5", y: "1.5", width: "23", height: "15" }) }),
            Ma.keyGroup(ae)
          ] }),
          h.slice(0, 2).map((n, V) => /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: "26", height: "18", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("g", { className: F("sd-treemap__cell", `sd-treemap__cell--g${V}`, g && V === 1 && "is-example"), children: /* @__PURE__ */ e("rect", { x: "1", y: "1", width: "24", height: "16" }) }) }),
            Ma.keyPart(n.label, Ne)
          ] }, n.label)),
          /* @__PURE__ */ a("li", { children: [
            /* @__PURE__ */ e("svg", { width: "26", height: "18", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("g", { className: "sd-treemap__cell is-on", children: /* @__PURE__ */ e("rect", { x: "1", y: "1", width: "24", height: "16" }) }) }),
            Ma.keyPicked(Ne, ae.toLowerCase())
          ] })
        ] }),
        I ? /* @__PURE__ */ e("div", { className: "sd-tmap__side", children: ye }) : ye
      ] }),
      children: /* @__PURE__ */ e(sa, { plotRef: K, label: s, onKeyDown: v.onKeyDown, describedBy: de, children: /* @__PURE__ */ a("svg", { width: R, height: H, role: "img", "aria-label": `${D === "tree" ? "Treemap" : "Sunburst"} of ${x(B)} ${_}: ${h.map((n) => `${n.label} ${x(n.count)}`).join(", ")}.${u ? ` Each split by ${m.length} parts${g ? ", an example split" : ""}.` : ""} The table gives every value.`, children: [
        D === "tree" ? /* @__PURE__ */ a(Me, { children: [
          ge.map((n) => {
            const V = h[n.gi], we = I ? `${V.label} · ${x(V.count)} ${_}` : `${V.label} · ${x(V.count)}`;
            return /* @__PURE__ */ a("g", { children: [
              /* @__PURE__ */ e("text", { className: "sd-ink sd-strong", x: n.x + 4, y: I ? 20 : 18, children: De(we) < n.w - 6 ? we : x(V.count) }),
              u ? n.cells.map((ke) => {
                const Te = `${c(ke.p)} · ${x(ke.n)}`, p = ke.h >= 22 && De(Te) < ke.w - 14, me = ke.h >= 22 && De(x(ke.n)) < ke.w - 14;
                return /* @__PURE__ */ a("g", { className: ue(n.gi, ke.p), "data-cell": `${n.gi}-${ke.p}`, ...na(v, A(n.gi, ke.p)), children: [
                  /* @__PURE__ */ e("title", { children: S(n.gi, ke.p) }),
                  /* @__PURE__ */ e("rect", { x: I ? ke.x : ke.x + 1, y: I ? ke.y : ke.y + 1, width: Math.max(0, I ? ke.w : ke.w - 2), height: Math.max(0, I ? ke.h : ke.h - 2) }),
                  (p || me) && /* @__PURE__ */ e("text", { className: "sd-ink", x: ke.x + (I ? 12 : 8), y: ke.y + Math.min(ke.h / 2 + 5, I ? 24 : 22), children: p ? Te : x(ke.n) })
                ] }, ke.p);
              }) : /* @__PURE__ */ e("g", { className: q(n.gi), "data-group": n.gi, ...na(v, A(n.gi, null)), children: /* @__PURE__ */ e("rect", { x: n.x + 1, y: ee + 1, width: Math.max(0, n.w - 2), height: Z - 2 }) })
            ] }, n.gi);
          }),
          I && u && ge.map((n) => /* @__PURE__ */ e("rect", { fill: "none", stroke: "var(--ink)", strokeWidth: 3, pointerEvents: "none", x: n.x + 1.5, y: ee, width: Math.max(0, n.w - 3), height: Z }, `f${n.gi}`))
        ] }) : k.map((n) => {
          const V = h[n.gi], we = (n.a0 + n.a1) / 2, ke = (E + _e) / 2;
          return /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ a("g", { className: F(q(n.gi), "sd-treemap__ring"), "data-group": n.gi, ...u ? {} : na(v, A(n.gi, null)), children: [
              /* @__PURE__ */ e("path", { d: be(n.a0, n.a1, E, _e) }),
              n.a1 - n.a0 > 0.5 && /* @__PURE__ */ e("text", { className: "sd-treemap__ringtext", x: f + ke * Math.sin(we), y: ne - ke * Math.cos(we) + 5, textAnchor: "middle", children: `${V.label} · ${x(V.count)}`.length * 6.5 < (n.a1 - n.a0) * ke ? `${V.label} · ${x(V.count)}` : x(V.count) })
            ] }),
            n.segs.map((Te) => {
              const p = (Te.a0 + Te.a1) / 2, me = (_e + X) / 2;
              return /* @__PURE__ */ a("g", { className: ue(n.gi, Te.p), "data-cell": `${n.gi}-${Te.p}`, ...na(v, A(n.gi, Te.p)), children: [
                /* @__PURE__ */ e("title", { children: S(n.gi, Te.p) }),
                /* @__PURE__ */ e("path", { d: be(Te.a0, Te.a1, _e + 2, X) }),
                (Te.a1 - Te.a0) * me > 30 && /* @__PURE__ */ e("text", { className: "sd-ink", x: f + me * Math.sin(p), y: ne - me * Math.cos(p) + 5, textAnchor: "middle", children: x(Te.n) })
              ] }, Te.p);
            })
          ] }, n.gi);
        }),
        D === "sun" && /* @__PURE__ */ a("text", { className: "sd-strong", x: f, y: ne + 5, textAnchor: "middle", children: [
          x(B),
          " ",
          _
        ] })
      ] }) })
    }
  );
}
function li({ title: s, subtitle: t, status: l, example: i, source: d, className: y, groups: N, parts: C, unit: h, numberFormat: m = "international", splitExample: r = !0, height: g = 300, controlStyle: _ = "switch", tags: Q, hiddenText: Z = fa.splitHidden, caption: ve, partHead: ae = "Part", allHead: Ne = "All", totalRow: Y = "All parts", nearAsBars: le = !0, drawn: ce, drawnWords: W }) {
  N.length < 2 && Ae("Mosaic", "a mosaic splits a total two ways; it needs at least two groups.");
  for (const w of N)
    if ((!Number.isInteger(w.count) || w.count < 0) && Ae("Mosaic", `"${w.label}" must be a whole count from zero.`), w.split) {
      w.split.length !== C.length && Ae("Mosaic", `"${w.label}" has ${w.split.length} parts for ${C.length} named parts.`);
      const be = w.split.reduce((he, k) => he + k, 0);
      be !== w.count && Ae("Mosaic", `the parts of "${w.label}" add to ${be}, not ${w.count}. Add an "Other" part so the total is honest.`);
    }
  const z = (w) => ea(w, m), I = N.reduce((w, be) => w + be.count, 0), oe = N.every((w) => w.split), [x, B] = Pe(!r), [D, j] = Pe(!1), re = oe && x, J = N.flatMap((w, be) => C.map((he, k) => ({ gi: be, p: k }))), { tid: u, rid: G, plotRef: fe, width: de, pick: K } = ua(J.length, "panel", 640, "mosaic"), b = K.active === null ? null : J[K.active], v = N.length === 2 && le ? Gs(N[0], N[1], z) : null, P = !!v, A = de < 520 || P, c = Math.max(240, de), R = r ? " (example)" : "", $ = ia(void 0, "mosaichatch"), U = (w, be) => w * C.length + be, o = b && re ? (() => {
    const w = N[b.gi], be = w.split[b.p];
    return { value: `${z(be)} ${h}`, label: `${w.label}, ${C[b.p]}${R}: ${xs(be, w.count)} of ${w.label}.`, status: r ? "illustrative" : l };
  })() : null, se = Math.max(...N.map((w) => w.count)), O = Ie([0, se], [0, c - 2]), M = 22, ee = 34, ge = N.map((w, be) => {
    if (A) {
      const S = be * (ee + M + 10) + M, q = O(w.count);
      let ye = 1;
      const n = C.map((V, we) => {
        const ke = re && w.count ? q * w.split[we] / w.count : 0, Te = { p: we, x: ye, y: S, w: ke, h: ee };
        return ye += ke, Te;
      });
      return { gi: be, x: 1, y: S, w: q, h: ee, segs: n, head: { x: 1, y: S - 7 } };
    }
    const he = N.slice(0, be).reduce((S, q) => S + (c - 2) * q.count / I, 1), k = (c - 2) * w.count / I;
    let H = M + 6;
    const ue = C.map((S, q) => {
      const ye = re && w.count ? g * w.split[q] / w.count : 0, n = { p: q, x: he, y: H, w: k, h: ye };
      return H += ye, n;
    });
    return { gi: be, x: he, y: M + 6, w: k, h: g, segs: ue, head: { x: he + 4, y: M - 4 } };
  }), X = A ? N.length * (ee + M + 10) + 6 : M + 6 + g + 4, _e = /* @__PURE__ */ a("p", { className: ce ? "sd-board__note" : "sd-chart__note sd-chart__note--muted", children: [
    P ? "Bar length is the count; " : A ? "Turned on its side for a phone, bar length is the count; " : "Column width is each group’s share of all; ",
    re ? `${P || A ? "segment length" : "height"} inside is each part’s share of its group.` : oe ? `the split inside is ${r ? "an example, hidden until asked for" : "hidden"}.` : "no split yet.",
    D && re ? " Dashed lines mark an even split." : ""
  ] }), E = /* @__PURE__ */ e(la, { mode: "panel", id: G, hidden: !!ce, hint: `Pick a cell, in the picture or the table. ${z(I)} ${h} in all.`, data: o }), f = /* @__PURE__ */ e("div", { className: "sd-ttwrap", children: /* @__PURE__ */ a("table", { className: "sd-ttable sd-mosaic__twin", children: [
    /* @__PURE__ */ e("caption", { children: ve ?? /* @__PURE__ */ a(Me, { children: [
      "Table twin: ",
      h,
      " by part and group. ",
      N.length > 1 ? "Totals are counted" : "",
      oe && r ? "; part rows are an example split." : "."
    ] }) }),
    /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
      /* @__PURE__ */ e("th", { scope: "col", children: ae }),
      N.map((w) => /* @__PURE__ */ e("th", { scope: "col", children: w.label }, w.label)),
      /* @__PURE__ */ e("th", { scope: "col", children: Ne })
    ] }) }),
    /* @__PURE__ */ a("tbody", { children: [
      C.map((w, be) => /* @__PURE__ */ a("tr", { className: F((b == null ? void 0 : b.p) === be && "is-lit"), children: [
        /* @__PURE__ */ e("th", { scope: "row", children: w }),
        N.map((he, k) => /* @__PURE__ */ e("td", { children: re ? /* @__PURE__ */ e("button", { type: "button", className: "sd-mosaic__cellbtn", "aria-pressed": K.active === U(k, be), "aria-label": _ === "buttons" ? fa.cellAria(he.label, w, z(he.split[be]), h, r) : void 0, onClick: () => K.pin(U(k, be)), children: z(he.split[be]) }) : _ === "buttons" && oe ? /* @__PURE__ */ e("button", { type: "button", className: "sd-mosaic__cellbtn sd-mosaic__cellbtn--hidden", "aria-label": fa.showSplitFor(he.label, w), onClick: () => {
          B(!0), K.pin(U(k, be));
        }, children: fa.hidden }) : fa.hidden }, he.label)),
        /* @__PURE__ */ e("td", { children: re ? z(N.reduce((he, k) => he + k.split[be], 0)) : _ === "buttons" ? "" : fa.hidden })
      ] }, w)),
      /* @__PURE__ */ a("tr", { children: [
        /* @__PURE__ */ e("th", { scope: "row", children: Y }),
        N.map((w) => /* @__PURE__ */ e("td", { children: z(w.count) }, w.label)),
        /* @__PURE__ */ e("td", { children: z(I) })
      ] })
    ] })
  ] }) }), ne = /* @__PURE__ */ e("div", { ref: fe, className: ce ? void 0 : "sd-chart__plot", tabIndex: re ? 0 : void 0, role: re ? "group" : void 0, "aria-label": re ? `${s}. Arrow keys move cell to cell.` : void 0, onKeyDown: re ? K.onKeyDown : void 0, children: /* @__PURE__ */ a("svg", { width: c, height: X, role: "img", "aria-label": `${s}: ${N.map((w) => `${w.label} ${z(w.count)}`).join(", ")}${re ? `, each split by ${C.length} parts${R}` : ""}. The table gives every value.`, children: [
    ce && !re && /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("pattern", { id: $, width: "8", height: "8", patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)", children: /* @__PURE__ */ e("path", { className: "sd-mosaicst__hatch", d: "M0 0V8" }) }) }),
    ge.map((w) => {
      const be = N[w.gi];
      return /* @__PURE__ */ a("g", { children: [
        /* @__PURE__ */ e("text", { className: "sd-strong", x: w.head.x, y: w.head.y, children: `${be.label} · ${z(be.count)} ${h}` }),
        re ? w.segs.map((he) => {
          const k = be.split[he.p], H = `${C[he.p]} · ${z(k)}`, ue = he.h >= 22 && De(H) < he.w - 12 ? H : he.h >= 22 && De(z(k)) < he.w - 8 ? z(k) : null;
          return /* @__PURE__ */ a("g", { children: [
            /* @__PURE__ */ e(
              "rect",
              {
                className: F("sd-treemap__cell", `sd-treemap__cell--g${ce ? he.p % 2 : w.gi % 2}`, r && !ce && "is-example", (b == null ? void 0 : b.p) === he.p && (b.gi === w.gi ? "is-on" : "is-twin")),
                "data-cell": `${w.gi}-${he.p}`,
                x: ce ? he.x : he.x + 0.75,
                y: ce ? he.y : he.y + 0.75,
                width: Math.max(0, ce ? he.w : he.w - 1.5),
                height: Math.max(0, ce ? he.h : he.h - 1.5),
                strokeDasharray: ce ? "5 3" : void 0,
                onClick: () => K.pin(U(w.gi, he.p))
              }
            ),
            ue && /* @__PURE__ */ e("text", { className: "sd-ink sd-mosaic__lab", x: he.x + (ce ? 10 : 6), y: he.y + Math.min(he.h / 2 + (ce ? 5 : 4.5), ce ? 22 : 19), children: ue })
          ] }, he.p);
        }) : /* @__PURE__ */ a("g", { className: ce ? void 0 : "sd-mosaic__empty", children: [
          /* @__PURE__ */ e("rect", { x: w.x + 0.75, y: w.y + 0.75, width: Math.max(0, w.w - 1.5), height: w.h - 1.5, ...ce ? { fill: `url(#${$})`, stroke: "var(--ink)", strokeWidth: 1.5 } : {} }),
          /* @__PURE__ */ e("text", { className: ce ? "sd-ink" : void 0, x: w.x + w.w / 2, y: w.y + w.h / 2 + 4.5, textAnchor: "middle", children: oe ? Z : fa.notYetIn })
        ] }),
        re && D && !ce && C.slice(1).map((he, k) => {
          const H = (k + 1) / C.length;
          return A ? /* @__PURE__ */ e("line", { className: "sd-mosaic__guide", x1: w.x + w.w * H, x2: w.x + w.w * H, y1: w.y - 2, y2: w.y + w.h + 2 }, k) : /* @__PURE__ */ e("line", { className: "sd-mosaic__guide", x1: w.x, x2: w.x + w.w, y1: w.y + w.h * H, y2: w.y + w.h * H }, k);
        })
      ] }, w.gi);
    }),
    ce && re && D && !A && (() => {
      let w = 0;
      return C.slice(1).map((be, he) => {
        w += N.reduce((H, ue) => H + ue.split[he], 0);
        const k = M + 6 + g * w / I;
        return /* @__PURE__ */ e("line", { className: "sd-mosaic__guide", x1: 0, x2: c, y1: k, y2: k }, he);
      });
    })()
  ] }) });
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: u,
      title: s,
      subtitle: t,
      status: l,
      statuses: re && r ? ["illustrative"] : void 0,
      example: i,
      source: d,
      showText: !1,
      tags: ce ? void 0 : Q,
      className: F("sd-mosaic", ce && "sd-mosaic--drawn sd-chart--cols", y),
      hideHead: ce,
      controls: _ === "buttons" ? /* @__PURE__ */ a(Me, { children: [
        oe && r && /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": x, onClick: () => {
          B(!x), K.clear();
        }, children: Wa.showExampleSplit }),
        oe && /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle sd-mosaic__guidebtn", "aria-pressed": D && re, disabled: !re, onClick: () => j(!D), children: fa.evenGuide }),
        ce && Q && /* @__PURE__ */ e("span", { className: "sd-chart__tags sd-board__wk-sp", children: Q })
      ] }) : /* @__PURE__ */ a(Me, { children: [
        oe && r && /* @__PURE__ */ e(Bs, { label: Wa.showExampleSplit, checked: x, onChange: (w) => {
          B(w.target.checked), K.clear();
        } }),
        re && /* @__PURE__ */ e(Bs, { label: "Even-split guide", checked: D, onChange: (w) => j(w.target.checked) })
      ] }),
      text: null,
      after: ce ? /* @__PURE__ */ a("div", { className: "sd-board__cell sd-board__cell--framed", children: [
        /* @__PURE__ */ a("div", { className: "sd-evr__ch", children: [
          /* @__PURE__ */ e("span", { className: "sd-board__label", children: W == null ? void 0 : W.twin }),
          /* @__PURE__ */ e("span", { className: "sd-board__note", children: h })
        ] }),
        f,
        /* @__PURE__ */ e("p", { className: "sd-board__note", children: W == null ? void 0 : W.table[re ? 1 : 0] })
      ] }) : /* @__PURE__ */ a(Me, { children: [
        v && /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
          /* @__PURE__ */ a("strong", { children: [
            v,
            "."
          ] }),
          " The two are this close, so they are drawn as two bars on one scale, not as a mosaic."
        ] }),
        /* @__PURE__ */ a("p", { className: ce ? "sd-board__note" : "sd-chart__note sd-chart__note--muted", children: [
          P ? "Bar length is the count; " : A ? "Turned on its side for a phone, bar length is the count; " : "Column width is each group’s share of all; ",
          re ? `${P || A ? "segment length" : "height"} inside is each part’s share of its group.` : oe ? `the split inside is ${r ? "an example, hidden until asked for" : "hidden"}.` : "no split yet.",
          D && re ? " Dashed lines mark an even split." : ""
        ] }),
        /* @__PURE__ */ e(la, { mode: "panel", id: G, hidden: !!ce, hint: `Pick a cell, in the picture or the table. ${z(I)} ${h} in all.`, data: o }),
        /* @__PURE__ */ e("div", { className: "sd-ttwrap", children: /* @__PURE__ */ a("table", { className: "sd-ttable sd-mosaic__twin", children: [
          /* @__PURE__ */ e("caption", { children: ve ?? /* @__PURE__ */ a(Me, { children: [
            "Table twin: ",
            h,
            " by part and group. ",
            N.length > 1 ? "Totals are counted" : "",
            oe && r ? "; part rows are an example split." : "."
          ] }) }),
          /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
            /* @__PURE__ */ e("th", { scope: "col", children: ae }),
            N.map((w) => /* @__PURE__ */ e("th", { scope: "col", children: w.label }, w.label)),
            /* @__PURE__ */ e("th", { scope: "col", children: Ne })
          ] }) }),
          /* @__PURE__ */ a("tbody", { children: [
            C.map((w, be) => /* @__PURE__ */ a("tr", { className: F((b == null ? void 0 : b.p) === be && "is-lit"), children: [
              /* @__PURE__ */ e("th", { scope: "row", children: w }),
              N.map((he, k) => /* @__PURE__ */ e("td", { children: re ? /* @__PURE__ */ e("button", { type: "button", className: "sd-mosaic__cellbtn", "aria-pressed": K.active === U(k, be), "aria-label": _ === "buttons" ? fa.cellAria(he.label, w, z(he.split[be]), h, r) : void 0, onClick: () => K.pin(U(k, be)), children: z(he.split[be]) }) : _ === "buttons" && oe ? /* @__PURE__ */ e("button", { type: "button", className: "sd-mosaic__cellbtn sd-mosaic__cellbtn--hidden", "aria-label": fa.showSplitFor(he.label, w), onClick: () => {
                B(!0), K.pin(U(k, be));
              }, children: fa.hidden }) : fa.hidden }, he.label)),
              /* @__PURE__ */ e("td", { children: re ? z(N.reduce((he, k) => he + k.split[be], 0)) : _ === "buttons" ? "" : fa.hidden })
            ] }, w)),
            /* @__PURE__ */ a("tr", { children: [
              /* @__PURE__ */ e("th", { scope: "row", children: Y }),
              N.map((w) => /* @__PURE__ */ e("td", { children: z(w.count) }, w.label)),
              /* @__PURE__ */ e("td", { children: z(I) })
            ] })
          ] })
        ] }) })
      ] }),
      children: ce ? /* @__PURE__ */ a("div", { className: "sd-board__cell", children: [
        /* @__PURE__ */ a("div", { className: "sd-evr__ch", children: [
          /* @__PURE__ */ e("span", { className: "sd-board__label", children: s }),
          /* @__PURE__ */ e("span", { className: "sd-board__note", children: W == null ? void 0 : W.mode[re ? 1 : 0] })
        ] }),
        ne,
        _e,
        E
      ] }) : ne
    }
  );
}
function ii({ groups: s, unit: t, pickedPart: l = 1, className: i }) {
  const d = ia(void 0, "mosaicst"), y = s.reduce((m, r) => m + r.count, 0) || 1, N = 150, C = 96, h = (m, r) => {
    let g = m;
    return s.map((_, Q) => {
      const Z = N * _.count / y, ve = g;
      if (g += Z, r === "plain" || !_.split) return /* @__PURE__ */ e("rect", { className: "sd-mosaicst__plain", fill: `url(#${d})`, x: ve, y: 0, width: Z, height: C }, Q);
      let ae = 0;
      return /* @__PURE__ */ e("g", { children: _.split.map((Ne, Y) => {
        const le = _.count ? C * Ne / _.count : 0, ce = ae;
        ae += le;
        const W = r === "picked" && Q === s.length - 1 && Y === l;
        return /* @__PURE__ */ e("rect", { className: F("sd-mosaicst__cell", Y % 2 ? "is-odd" : "is-even", W && "is-on"), x: ve, y: ce, width: Z, height: le }, Y);
      }) }, Q);
    });
  };
  return /* @__PURE__ */ e("div", { className: F("sd-mosaicst", i), role: "group", "aria-label": fa.statesAria, children: fa.states.map(([m, r], g) => /* @__PURE__ */ a("div", { className: "sd-mosaicst__item", children: [
    /* @__PURE__ */ a("svg", { width: N, height: C, viewBox: `0 0 ${N} ${C}`, "aria-hidden": "true", focusable: "false", children: [
      g === 0 && /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("pattern", { id: d, width: "6", height: "6", patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)", children: /* @__PURE__ */ e("path", { className: "sd-mosaicst__hatch", d: "M0 0V6" }) }) }),
      g === 0 && h(0, "plain"),
      g === 1 && h(0, "split"),
      g === 2 && h(0, "picked"),
      g === 3 && /* @__PURE__ */ e("rect", { className: "sd-mosaicst__empty", x: 0.75, y: 0.75, width: N - 1.5, height: C - 1.5 })
    ] }),
    g === 3 && /* @__PURE__ */ e("span", { className: "sd-mosaicst__in", children: fa.emptyYet(t) }),
    /* @__PURE__ */ e("span", { className: "sd-mosaicst__t", children: m }),
    /* @__PURE__ */ e("span", { className: "sd-mosaicst__t", children: r })
  ] }, m)) });
}
function Rt(s, t) {
  const l = s.reduce((d, y) => d + y.count, 0);
  if (t && s.length === 2) {
    const d = Math.abs(s[0].count - s[1].count);
    if (d / l < 0.025) return { ok: !0, head: Ye.catchHead, why: Ye.catchWhy(s[0].label, s[1].label, d, t.plural, Math.max(1, Math.ceil(d / l * 100))) };
  }
  if (s.length > 3) return { ok: !1, why: `${s.length} parts: past three, angles stop reading. Use the bars to compare and the waffle to show the whole.` };
  const i = s.flatMap((d, y) => s.slice(y + 1).map((N) => [d, N])).find(([d, y]) => Math.abs(d.count - y.count) / l < 0.025);
  return i ? { ok: !1, why: `${i[0].label} and ${i[1].label} differ by ${Math.abs(i[0].count - i[1].count)}, under 1 in 40 of the whole: no reader can see which is larger from the angles. The gap is written instead, and the bars come first.` } : { ok: !0, why: `${s.length} parts that differ clearly in size, each labelled with its share: a donut is fine.` };
}
function En({ title: s, parts: t, unit: l, status: i, example: d, numberFormat: y = "international", showTitle: N = !0, view: C, phoneNote: h, donutWithCatch: m, boardLayout: r, barNote: g, waffleNote: _, className: Q }) {
  t.length < 2 && Ae("PartWhole", "a whole needs at least two parts.");
  for (const c of t) (!Number.isInteger(c.count) || c.count < 0) && Ae("PartWhole", `"${c.label}" must be a whole count from zero.`);
  const Z = ia(void 0, "pw"), [ve, ae] = ma(720), Ne = (c) => ea(c, y), Y = t.reduce((c, R) => c + R.count, 0), le = (c) => `${Math.round(c / Y * 1e3) / 10}%`, ce = Rt(t, m ? { plural: l[1] } : void 0), W = t.length === 2 ? Gs(t[0], t[1], Ne) : null, z = (c) => `sd-pw__p${Math.min(c, 4)}`, I = r ? Math.max(260, Math.min(328, ae - 40)) : Math.max(260, Math.min(300, ae - 40)), oe = r ? 25 : 30, x = r ? 98 : 100, B = ba(0, Math.max(...t.map((c) => c.count)), 3), D = Ie([0, B[B.length - 1]], [0, r ? Math.min(190, I - 138) : I - 150]), j = r ? 80 : 70, re = r ? 54 : 46, J = r ? 176 : 180, u = J / 2;
  let G = 0;
  const fe = t.map((c, R) => {
    const $ = G;
    G += 2 * Math.PI * c.count / Y;
    const U = G, o = (O, M) => `${(u + M * Math.sin(O)).toFixed(1)} ${(u - M * Math.cos(O)).toFixed(1)}`, se = U - $ > Math.PI ? 1 : 0;
    return { i: R, d: `M${o($, j)}A${j} ${j} 0 ${se} 1 ${o(U, j)}L${o(U, re)}A${re} ${re} 0 ${se} 0 ${o($, re)}Z` };
  }), de = r && Y > 300 ? 49 : Y > 300 ? 50 : Y > 100 ? 30 : 10, K = r && Y > 300 ? 5.4 : Y > 300 ? 5 : 8, b = r && Y > 300 ? 6.5 : K + 1, v = t.flatMap((c, R) => Array.from({ length: c.count }, () => R)), P = /* @__PURE__ */ a("div", { className: F("sd-pw__card", r && "sd-pw__card--bars"), children: [
    /* @__PURE__ */ a("p", { className: "sd-pw__kicker", children: [
      "Bars · compare the parts ",
      /* @__PURE__ */ e("span", { className: "sd-pw__badge", children: "Always works" })
    ] }),
    /* @__PURE__ */ e("svg", { width: I, height: t.length * (r ? 25 : 30) + 8, role: "img", "aria-label": `Bars on one scale: ${t.map((c) => `${c.label} ${Ne(c.count)}`).join(", ")}.`, children: t.map((c, R) => /* @__PURE__ */ a("g", { className: z(R), children: [
      /* @__PURE__ */ e("text", { className: "sd-pw__lab", x: 0, y: R * oe + (r ? 17 : 18), children: c.label }),
      /* @__PURE__ */ e("rect", { className: "sd-pw__bar", x, y: R * oe + (r ? 4 : 6), width: Math.max(1, D(c.count)), height: r ? 18 : 16 }),
      /* @__PURE__ */ e("text", { className: "sd-pw__num", x: r ? I - 30 : x + D(c.count) + 6, y: R * oe + (r ? 18 : 19), children: Ne(c.count) })
    ] }, c.label)) }),
    r && g && /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: g })
  ] }), A = ce.ok && /* @__PURE__ */ a("div", { className: "sd-pw__card", children: [
    /* @__PURE__ */ a("p", { className: "sd-pw__kicker", children: [
      "Donut · share of the ring ",
      /* @__PURE__ */ e("span", { className: "sd-pw__badge", children: "Fine" })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-pw__donut", children: [
      /* @__PURE__ */ a("svg", { width: J, height: J, role: "img", "aria-label": `Donut: ${t.map((c) => `${c.label} ${le(c.count)}`).join(", ")}.`, children: [
        fe.map((c) => /* @__PURE__ */ e("path", { className: F("sd-pw__arc", z(c.i)), d: c.d }, c.i)),
        /* @__PURE__ */ e("circle", { className: "sd-pw__hole", cx: u, cy: u, r: re - 1 }),
        /* @__PURE__ */ e("text", { className: "sd-pw__total", x: u, y: u + 2, textAnchor: "middle", children: Ne(Y) }),
        /* @__PURE__ */ e("text", { className: "sd-pw__lab", x: u, y: u + 20, textAnchor: "middle", children: l[1] })
      ] }),
      /* @__PURE__ */ e("ul", { className: "sd-pw__dkey", children: t.map((c, R) => /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("span", { className: F("sd-pw__sw", z(R)), "aria-hidden": "true" }),
        c.label,
        " ",
        /* @__PURE__ */ e("strong", { children: le(c.count) })
      ] }, c.label)) })
    ] })
  ] });
  return /* @__PURE__ */ a("section", { className: F("sd-pw", r && "sd-pw--board", Q), "aria-labelledby": Z, ref: ve, children: [
    N ? /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: Z, children: s }),
      /* @__PURE__ */ a("span", { className: "sd-chart__tags", children: [
        i && /* @__PURE__ */ e(Fe, { kind: i }),
        d && i !== "illustrative" && /* @__PURE__ */ e(Fe, { kind: "illustrative" })
      ] })
    ] }) : /* @__PURE__ */ e("h2", { className: "sd-vh", id: Z, children: s }),
    /* @__PURE__ */ a("p", { className: F("sd-pw__verdict", ce.ok ? "is-ok" : "is-no", r && "sd-pw__verdict--icon"), children: [
      r && /* @__PURE__ */ e("span", { className: "sd-pw__disc", "aria-hidden": "true", children: /* @__PURE__ */ a("svg", { width: "18", height: "18", viewBox: "0 0 24 24", children: [
        /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "8" }),
        /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "3.5" }),
        /* @__PURE__ */ e("path", { d: "M12 4v4.5" })
      ] }) }),
      /* @__PURE__ */ a("span", { children: [
        /* @__PURE__ */ e("strong", { children: ce.head ?? (ce.ok ? "Donut fine." : "No donut.") }),
        " ",
        W && !ce.ok ? `${W}. ` : "",
        ce.why
      ] })
    ] }),
    h && /* @__PURE__ */ e("p", { className: "sd-pw__phonenote", children: h }),
    C === "text" ? /* @__PURE__ */ a("div", { className: "sd-pw__card sd-pw__twin", children: [
      /* @__PURE__ */ e("p", { className: "sd-pw__kicker", children: Ye.textTwinLab }),
      /* @__PURE__ */ a("ul", { className: "sd-pw__tw", children: [
        t.map((c) => /* @__PURE__ */ e("li", { children: Ye.sentence(c.label, Ne(c.count), l[1], le(c.count), !!d) }, c.label)),
        /* @__PURE__ */ e("li", { children: Ye.check(t.length, Ne(Y), Ne(Y), l[1]) })
      ] })
    ] }) : /* @__PURE__ */ a("div", { className: "sd-pw__cards", children: [
      r && A,
      P,
      /* @__PURE__ */ a("div", { className: "sd-pw__card", children: [
        /* @__PURE__ */ a("p", { className: "sd-pw__kicker", children: [
          "Waffle · one cell per ",
          l[0],
          " ",
          /* @__PURE__ */ e("span", { className: "sd-pw__badge", children: "Shows the whole" })
        ] }),
        /* @__PURE__ */ e("svg", { width: de * b, height: Math.ceil(Y / de) * b, role: "img", "aria-label": Ye.waffleAria(Ne(Y), l[0], t.length, t.map((c) => `${c.label} ${Ne(c.count)}`).join(", ")), children: v.map((c, R) => /* @__PURE__ */ e("rect", { className: F("sd-pw__cell", z(c)), x: R % de * b, y: Math.floor(R / de) * b, width: K, height: K }, R)) }),
        /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: r ? Ye.waffleBoard(Ne(Y), Math.ceil(Y / de), de) : `${Ne(Y)} cells, filled part by part in the order of the bars. No empty cells: the whole is ${Ne(Y)}, not 100.` }),
        r && _ && /* @__PURE__ */ e("p", { className: "sd-chart__note", children: _ })
      ] }),
      !r && A
    ] }),
    !r && /* @__PURE__ */ a("p", { className: "sd-pw__check", children: [
      /* @__PURE__ */ e("b", { children: Ye.checkHead }),
      " ",
      Ye.check(t.length, Ne(Y), Ne(Y), l[1])
    ] }),
    /* @__PURE__ */ e(At, { show: C === void 0, children: /* @__PURE__ */ e(aa, { columns: ["Part", l[1][0].toUpperCase() + l[1].slice(1), "Share"], rows: [...t.map((c) => [c.label, Ne(c.count), le(c.count)]), ["All", Ne(Y), "100%"]] }) })
  ] });
}
function oi({ sets: s, initial: t = 0, showRule: l = !0, phoneCard: i, title: d, unit: y, className: N, ...C }) {
  s.length || Ae("PartWholeExplorer", "it needs at least one set of parts.");
  const h = ia(void 0, "pwx"), [m, r] = Pe(Math.min(s.length - 1, Math.max(0, t))), [g, _] = Pe("picture"), Q = s[m], Z = Q.parts.length, ve = s.map((W) => W.parts.length), ae = (W) => {
    const z = ve.indexOf(W);
    z >= 0 && r(z);
  }, Ne = Rt(Q.parts, C.donutWithCatch ? { plural: y[1] } : void 0).ok, Y = (W) => ea(W, C.numberFormat ?? "international"), le = Q.parts.reduce((W, z) => W + z.count, 0), ce = (W) => W === "2 to 3" ? Z <= 3 : W === "4" ? Z === 4 : Z >= 5;
  return /* @__PURE__ */ a("div", { className: F("sd-pwx", N), children: [
    /* @__PURE__ */ a("div", { className: "sd-pwx__bar", children: [
      /* @__PURE__ */ e("label", { className: "sd-pwx__lab", htmlFor: `${h}-k`, children: Ye.parts }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-pwx__step", "aria-label": Ye.fewer, disabled: m === 0, onClick: () => r(m - 1), children: /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M5 12h14" }) }) }),
      /* @__PURE__ */ e("input", { className: "sd-pwx__range", id: `${h}-k`, type: "range", min: ve[0], max: ve[ve.length - 1], step: 1, value: Z, "aria-valuetext": Ye.partsText(Z), onChange: (W) => ae(Number(W.target.value)) }),
      /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-pwx__step", "aria-label": Ye.more, disabled: m === s.length - 1, onClick: () => r(m + 1), children: /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M5 12h14M12 5v14" }) }) }),
      /* @__PURE__ */ e("span", { className: "sd-pwx__k", "aria-hidden": "true", children: Z }),
      (Q.status || Q.example) && /* @__PURE__ */ e(Fe, { kind: Q.example ? "illustrative" : Q.status, children: Q.tag }),
      /* @__PURE__ */ e("span", { className: "sd-pwx__lab sd-pwx__view", id: `${h}-view`, children: Ye.view }),
      /* @__PURE__ */ a("div", { className: "sd-pwx__seg", role: "group", "aria-labelledby": `${h}-view`, children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": g === "picture", onClick: () => _("picture"), children: Ye.picture }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": g === "text", onClick: () => _("text"), children: Ye.textTwin })
      ] })
    ] }),
    /* @__PURE__ */ e(
      En,
      {
        title: d,
        unit: y,
        parts: Q.parts,
        status: Q.status,
        example: Q.example,
        showTitle: !1,
        view: g,
        phoneNote: Ne ? Ye.phoneDonut : Ye.phoneBars,
        boardLayout: i,
        barNote: Q.barNote,
        waffleNote: Q.waffleNote,
        ...C
      }
    ),
    l && !i && /* @__PURE__ */ a("table", { className: "sd-pwx__rule", children: [
      /* @__PURE__ */ e("caption", { className: "sd-pwx__lab", children: Ye.ruleLab }),
      /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ e("tr", { children: Ye.ruleHead.map((W) => /* @__PURE__ */ e("th", { scope: "col", children: W }, W)) }) }),
      /* @__PURE__ */ e("tbody", { children: Ye.ruleRows.map((W) => /* @__PURE__ */ e("tr", { className: F(ce(W[0]) && "is-now"), children: W.map((z, I) => I === 0 ? /* @__PURE__ */ e("th", { scope: "row", children: z }, I) : /* @__PURE__ */ e("td", { children: z }, I)) }, W[0])) })
    ] }),
    i && /* @__PURE__ */ a("div", { className: "sd-pwx__foot", children: [
      /* @__PURE__ */ a("div", { className: "sd-pwx__box", children: [
        /* @__PURE__ */ e("p", { className: "sd-pwx__lab", children: Ye.anatomyLab }),
        /* @__PURE__ */ e("p", { className: "sd-pwx__cap", children: Ye.anatomyNote }),
        /* @__PURE__ */ a("p", { className: "sd-pw__check", children: [
          /* @__PURE__ */ e("b", { children: Ye.checkHead }),
          " ",
          Ye.check(Z, Y(le), Y(le), y[1])
        ] }),
        /* @__PURE__ */ a("table", { className: "sd-pwx__rule", children: [
          /* @__PURE__ */ e("caption", { className: "sd-vh", children: Ye.ruleLab }),
          /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ e("tr", { children: Ye.ruleHead.map((W) => /* @__PURE__ */ e("th", { scope: "col", children: W }, W)) }) }),
          /* @__PURE__ */ e("tbody", { children: Ye.ruleRows.map((W) => /* @__PURE__ */ e("tr", { className: F(ce(W[0]) && "is-now"), children: W.map((z, I) => I === 0 ? /* @__PURE__ */ e("th", { scope: "row", children: z }, I) : /* @__PURE__ */ e("td", { children: z }, I)) }, W[0])) })
        ] })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-pwx__phone", "aria-hidden": "true", ref: (W) => W == null ? void 0 : W.setAttribute("inert", ""), children: [
        /* @__PURE__ */ e("p", { className: "sd-pwx__lab", children: Ye.phoneLab }),
        /* @__PURE__ */ e("p", { className: "sd-pwx__cap", children: Ne ? Ye.phoneDonut : Ye.phoneBars }),
        Q.parts.map((W, z) => /* @__PURE__ */ a("div", { className: "sd-pwx__prow", children: [
          /* @__PURE__ */ e("span", { children: W.label }),
          /* @__PURE__ */ e("svg", { className: `sd-pw__p${Math.min(z, 4)}`, width: "100%", height: "12", children: /* @__PURE__ */ e("rect", { className: "sd-pw__bar", x: "0", y: "1", width: `${Math.max(1, 100 * W.count / 300)}%`, height: "10" }) }),
          /* @__PURE__ */ e("b", { children: Y(W.count) })
        ] }, W.label))
      ] })
    ] })
  ] });
}
function di({ title: s, roles: t, blocks: l, example: i = !0, exampleLabel: d, exampleNote: y, loopLine: N, className: C, drawn: h }) {
  var se, O;
  const m = l.map((M) => M.id);
  for (const M of l)
    M.kind !== "wait" && !t.includes(M.role) && Ae("ProcessLanes", `"${M.label}" names the role "${M.role}", which has no lane.`), M.kind === "decision" && (!m.includes(M.back) || m.indexOf(M.back) >= m.indexOf(M.id)) && Ae("ProcessLanes", `the "${M.no}" exit of "${M.label}" must loop back to an earlier block.`);
  const r = ia(void 0, "proc"), [g, _] = ma(900), [Q, Z] = ma(700), ve = _ < 640, [ae, Ne] = Pe("role"), [Y, le] = Pe(0), [ce, W] = Pe(0), [z, I] = Pe(!1), oe = l[Y], x = Y === l.length - 1, B = (M) => {
    const ee = l[M];
    if (ee.kind !== "wait") return ee.role;
    const ge = l.slice(M + 1).find((X) => X.kind !== "wait");
    return ge ? ge.role : t[t.length - 1];
  }, D = (M) => {
    const ee = l.slice(M + 1).find((ge) => ge.kind !== "wait");
    return ee ? ee.role.toLowerCase() : "next role";
  }, j = ae === "role" ? 100 : 0, re = Math.max(84, Math.min(140, (Z - j - 24) / l.length)), J = 92, u = Math.max(Z - 4, j + l.length * re + 20), G = ae === "role" ? t.length : 1, fe = 34, de = fe + G * J + 10, K = (M) => j + 10 + M * re + re / 2, b = (M) => ae === "role" ? fe + t.indexOf(M) * J + J / 2 : fe + J / 2, v = (M) => {
    const ee = l[M];
    if (ee.kind !== "wait") return b(ee.role);
    if (ae !== "role") return fe + J / 2;
    const ge = [...l.slice(0, M)].reverse().find((_e) => _e.kind !== "wait");
    return (b(ge ? ge.role : B(M)) + b(B(M))) / 2;
  }, P = (M) => {
    const ee = ss(M.label, M.kind === "decision" ? 66 : re - 18, 14, 3) ?? [M.label];
    return { lines: ee, w: M.kind === "decision" ? 84 : Math.min(re - 8, Math.max(...ee.map((ge) => De(ge, 14))) + 20), h: M.kind === "decision" ? 60 : ee.length * 17 + 18 };
  }, A = l.map((M, ee) => M.kind === "decision" ? { i: ee, to: m.indexOf(M.back), b: M } : null).filter((M) => !!M), c = () => le(Math.min(l.length - 1, Y + 1)), R = () => {
    if (oe.kind === "decision") {
      if (ce >= 2) {
        I(!0);
        return;
      }
      W(ce + 1), le(m.indexOf(oe.back));
    }
  }, $ = /* @__PURE__ */ a("div", { className: "sd-proc__walk", children: [
    /* @__PURE__ */ a("div", { className: "sd-proc__now", "aria-live": "polite", children: [
      /* @__PURE__ */ a("p", { className: "sd-fish__kicker", children: [
        "Step ",
        Y + 1,
        " · ",
        oe.kind === "wait" ? "between hands" : B(Y)
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-proc__nowname", children: oe.label }),
      /* @__PURE__ */ e("p", { className: "sd-chart__note", children: oe.kind === "wait" ? `Nobody is working: waiting for the ${D(Y)}.` : oe.kind === "decision" ? `${oe.yes} goes on; ${oe.no.toLowerCase()} goes back to “${l.find((M) => M.id === oe.back).label}”.` : "Work happens here." }),
      z && /* @__PURE__ */ e("p", { className: "sd-proc__talk", children: "Two rounds of changes already. Instead of a third, talk it through with the roles involved." })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-seq__controls", children: [
      oe.kind === "decision" && !z ? /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e(Ue, { variant: "primary", onClick: c, children: oe.yes === "Approved" ? "Approve" : oe.yes }),
        /* @__PURE__ */ e(Ue, { variant: "secondary", onClick: R, children: ce >= 2 ? Wa.talkItThrough : Wa.askForChanges })
      ] }) : z ? /* @__PURE__ */ a(Ue, { variant: "primary", onClick: () => {
        I(!1), W(0);
      }, children: [
        Wa.talkItThrough,
        ": done"
      ] }) : /* @__PURE__ */ e(Ue, { variant: "primary", onClick: c, disabled: x, children: "Finish this step" }),
      /* @__PURE__ */ a(Ue, { variant: h ? "secondary" : "quiet", onClick: () => {
        le(0), W(0), I(!1);
      }, disabled: Y === 0 && ce === 0, children: [
        h && /* @__PURE__ */ e("svg", { width: "18", height: "18", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M3 12a9 9 0 1 0 3-6.7M3 4v5h5" }) }),
        "Start again"
      ] })
    ] }),
    /* @__PURE__ */ e("ol", { className: "sd-proc__list", children: l.map((M, ee) => /* @__PURE__ */ a("li", { className: F(ee === Y && "is-now", ee < Y && "is-done"), "aria-current": ee === Y ? "step" : void 0, children: [
      h && /* @__PURE__ */ e("svg", { className: "sd-proc__ico", width: "18", height: "18", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "2", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("path", { d: ee < Y ? "M5 12l5 5 9-10" : ee === Y ? "M9 6l6 6-6 6" : "M12 12h.01" }) }),
      /* @__PURE__ */ e("span", { children: M.label }),
      /* @__PURE__ */ e("span", { className: "sd-proc__role", children: M.kind === "wait" ? "Between hands" : B(ee) })
    ] }, M.id)) }),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: N ? N(ce) : `Loops so far: ${ce === 0 ? "none yet" : ce === 1 ? "one round of changes" : `${ce} rounds of changes`}.` })
  ] }), U = h && !ve && ae !== "flat" ? h : void 0, o = U && /* @__PURE__ */ a("svg", { width: 720, height: 440, viewBox: "0 0 720 440", "aria-hidden": "true", focusable: "false", children: [
    t.map((M, ee) => /* @__PURE__ */ a("g", { className: F("sd-proc__lane", ee % 2 && "is-alt"), children: [
      /* @__PURE__ */ e("rect", { x: 0, y: ee * 110, width: 720, height: 110 }),
      /* @__PURE__ */ e("text", { className: "sd-proc__lanename sd-proc__dlane", x: 10, y: ee * 110 + 55 + 5, children: M.toUpperCase() })
    ] }, M)),
    /* @__PURE__ */ e("line", { className: "sd-proc__lanerule", x1: 96, x2: 96, y1: 0, y2: 440 }),
    U.arrows.map((M, ee) => /* @__PURE__ */ e("path", { className: "sd-proc__darrow", d: M }, ee)),
    /* @__PURE__ */ e("path", { className: F("sd-proc__dloop", ce > 0 && "is-on"), d: U.loop.d }),
    /* @__PURE__ */ e("text", { className: "sd-proc__dyes", x: U.yesAt[0], y: U.yesAt[1], children: (se = l.find((M) => M.kind === "decision")) == null ? void 0 : se.yes }),
    /* @__PURE__ */ a("text", { className: "sd-proc__dyes", x: U.loop.label[0], y: U.loop.label[1], children: [
      (O = l.find((M) => M.kind === "decision")) == null ? void 0 : O.no,
      ce ? ` · ${ce}x` : ""
    ] }),
    l.map((M, ee) => {
      const ge = U.spots[M.id];
      if (!ge) return null;
      const X = ee === Y ? "is-now" : ee < Y ? "is-done" : "";
      if (M.kind === "decision") {
        const [ne, w] = ge;
        return /* @__PURE__ */ a("g", { className: F("sd-proc__block", "is-decision", X), children: [
          /* @__PURE__ */ e("path", { d: `M${ne} ${w - 35}L${ne + 35} ${w}L${ne} ${w + 35}L${ne - 35} ${w}Z` }),
          /* @__PURE__ */ e("text", { className: "sd-proc__dd", x: ne, y: w + 5, textAnchor: "middle", children: M.label })
        ] }, M.id);
      }
      if (M.kind === "wait") {
        const [ne, w] = ge, be = Math.ceil(De(M.label, 13)) + 22 + 16 + 6 + 4;
        return /* @__PURE__ */ a("g", { className: F("sd-proc__block", "is-wait", X), children: [
          /* @__PURE__ */ e("rect", { x: ne, y: w - 15, width: be, height: 30, rx: 15 }),
          /* @__PURE__ */ a("g", { className: "sd-proc__clock", children: [
            /* @__PURE__ */ e("circle", { cx: ne + 17, cy: w, r: 6 }),
            /* @__PURE__ */ e("path", { d: `M${ne + 17} ${w - 4}v4l3 2` })
          ] }),
          /* @__PURE__ */ e("text", { className: "sd-proc__dw", x: ne + 32, y: w + 4.5, children: M.label })
        ] }, M.id);
      }
      const [_e, E] = ge, f = ss(M.label, 90, 14, 2) ?? [M.label];
      return /* @__PURE__ */ a("g", { className: F("sd-proc__block", "is-step", X), children: [
        /* @__PURE__ */ e("rect", { x: _e - 52, y: E - 24, width: 104, height: 48, rx: 6 }),
        f.map((ne, w) => /* @__PURE__ */ e("text", { className: "sd-proc__dd", x: _e, y: E + 5 + (w - (f.length - 1) / 2) * 16, textAnchor: "middle", children: ne }, w))
      ] }, M.id);
    })
  ] });
  return /* @__PURE__ */ a("section", { className: F("sd-proc", U && "is-drawn", C), "aria-labelledby": r, ref: g, children: [
    /* @__PURE__ */ a("div", { className: F("sd-venn__head", U && "sd-vh"), children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: r, children: s }),
      i && !U && /* @__PURE__ */ a("p", { className: "sd-dtree__tag", children: [
        /* @__PURE__ */ e(Fe, { kind: "illustrative", children: d }),
        " ",
        y ?? "how a finding could move; roles and waits are examples, not an agreed workflow"
      ] })
    ] }),
    U ? /* @__PURE__ */ a("div", { className: "sd-proc__body", children: [
      /* @__PURE__ */ a("div", { className: "sd-proc__main", children: [
        /* @__PURE__ */ a("div", { className: "sd-proc__bar", children: [
          /* @__PURE__ */ e("span", { className: "sd-proc__an", children: U.anatomy }),
          /* @__PURE__ */ e(ze, { label: "Lanes", value: ae, onChange: (M) => Ne(M), options: [{ value: "role", label: "By role" }, { value: "flat", label: "Flat" }] })
        ] }),
        /* @__PURE__ */ e("div", { ref: Q, className: "sd-proc__plan", tabIndex: 0, role: "region", "aria-label": `${s}: the diagram. The walk beside it lists every block in order.`, children: o }),
        i && /* @__PURE__ */ a("p", { className: "sd-dtree__tag", children: [
          /* @__PURE__ */ e(Fe, { kind: "illustrative", children: d }),
          " ",
          y
        ] })
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-proc__side", children: [
        /* @__PURE__ */ e("span", { className: "sd-proc__an sd-proc__walklab", children: U.walkLabel }),
        $
      ] })
    ] }) : /* @__PURE__ */ a(Me, { children: [
      !ve && /* @__PURE__ */ e(ze, { label: "Lanes", value: ae, onChange: (M) => Ne(M), options: [{ value: "role", label: "By role" }, { value: "flat", label: "Flat" }] }),
      /* @__PURE__ */ a("div", { className: F("sd-proc__body", ve && "is-phone"), children: [
        !ve && /* @__PURE__ */ e("div", { ref: Q, className: "sd-proc__plan", tabIndex: 0, role: "region", "aria-label": `${s}: the diagram. The walk beside it lists every block in order.`, children: /* @__PURE__ */ a("svg", { width: u, height: de + (ae === "flat" ? 24 : 0), "aria-hidden": "true", focusable: "false", children: [
          /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ e("marker", { id: `${r}-h`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "8", markerHeight: "8", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: "sd-proc__head", d: "M0 0L10 5L0 10z" }) }) }),
          ae === "role" && t.map((M, ee) => /* @__PURE__ */ a("g", { className: F("sd-proc__lane", ee % 2 && "is-alt"), children: [
            /* @__PURE__ */ e("rect", { x: 0, y: fe + ee * J, width: u, height: J }),
            /* @__PURE__ */ e("text", { className: "sd-proc__lanename", x: 10, y: fe + ee * J + J / 2 + 4.5, children: M.toUpperCase() })
          ] }, M)),
          l.slice(1).map((M, ee) => {
            const ge = ee + 1, X = P(l[ge - 1]), _e = P(l[ge]), E = K(ge - 1) + X.w / 2, f = v(ge - 1), ne = K(ge) - _e.w / 2, w = v(ge), be = (E + ne) / 2, he = l[ge - 1];
            return /* @__PURE__ */ a("g", { className: "sd-proc__arrow", children: [
              /* @__PURE__ */ e("path", { d: `M${E} ${f}H${be}V${w}H${ne - 2}`, markerEnd: `url(#${r}-h)` }),
              he.kind === "decision" && /* @__PURE__ */ e("text", { x: E + 4, y: f - 6, children: he.yes })
            ] }, ge);
          }),
          A.map(({ i: M, to: ee, b: ge }) => {
            const X = K(M), _e = v(M) - P(l[M]).h / 2, E = K(ee), f = v(ee) - P(l[ee]).h / 2, ne = 14;
            return /* @__PURE__ */ a("g", { className: "sd-proc__loop", children: [
              /* @__PURE__ */ e("path", { d: `M${X} ${_e}V${ne}H${E}V${f - 2}`, markerEnd: `url(#${r}-h)` }),
              /* @__PURE__ */ a("text", { x: (X + E) / 2, y: ne - 3, textAnchor: "middle", children: [
                ge.no,
                ce ? ` · ${ce} so far` : ""
              ] })
            ] }, `b${M}`);
          }),
          l.map((M, ee) => {
            const ge = P(M), X = K(ee), _e = v(ee);
            return /* @__PURE__ */ a("g", { className: F("sd-proc__block", `is-${M.kind}`, ee === Y && "is-now", ee < Y && "is-done"), children: [
              M.kind === "decision" ? /* @__PURE__ */ e("path", { d: `M${X} ${_e - ge.h / 2}L${X + ge.w / 2} ${_e}L${X} ${_e + ge.h / 2}L${X - ge.w / 2} ${_e}Z` }) : /* @__PURE__ */ e("rect", { x: X - ge.w / 2, y: _e - ge.h / 2, width: ge.w, height: ge.h, rx: M.kind === "wait" ? ge.h / 2 : 4 }),
              ge.lines.map((E, f) => /* @__PURE__ */ e("text", { x: X, y: _e + 5 + (f - (ge.lines.length - 1) / 2) * 17, textAnchor: "middle", children: E }, f)),
              ae === "flat" && /* @__PURE__ */ e("text", { className: "sd-proc__flatrole", x: X, y: _e + ge.h / 2 + 18, textAnchor: "middle", children: M.kind === "wait" ? "between hands" : B(ee) })
            ] }, M.id);
          })
        ] }) }),
        $
      ] })
    ] })
  ] });
}
function ri({ className: s }) {
  const t = Yt.key;
  return /* @__PURE__ */ a("ul", { className: F("sd-proc__key", s), "aria-label": t.label, children: [
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-proc__kname", children: t.step[0] }),
      /* @__PURE__ */ a("svg", { width: 120, height: 40, viewBox: "0 0 120 40", "aria-hidden": "true", focusable: "false", children: [
        /* @__PURE__ */ e("rect", { className: "sd-proc__kstep", x: 1, y: 1, width: 118, height: 38, rx: 6 }),
        /* @__PURE__ */ e("text", { className: "sd-proc__ktext", x: 60, y: 25, textAnchor: "middle", children: t.verbObject })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-proc__kline", children: t.step[1] })
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-proc__kname", children: t.decision[0] }),
      /* @__PURE__ */ a("svg", { width: 120, height: 40, viewBox: "0 0 120 40", "aria-hidden": "true", focusable: "false", children: [
        /* @__PURE__ */ e("path", { className: "sd-proc__kdec", d: "M60 1 L84 20 L60 39 L36 20 Z" }),
        /* @__PURE__ */ e("text", { className: "sd-proc__kexit", x: 98, y: 16, children: t.yes }),
        /* @__PURE__ */ e("text", { className: "sd-proc__kexit", x: 98, y: 34, children: t.no })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-proc__kline", children: t.decision[1] })
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-proc__kname", children: t.loop[0] }),
      /* @__PURE__ */ a("svg", { width: 120, height: 40, viewBox: "0 0 120 40", "aria-hidden": "true", focusable: "false", children: [
        /* @__PURE__ */ e("path", { className: "sd-proc__kloop", d: "M100 34 V8 H20 V28" }),
        /* @__PURE__ */ e("path", { className: "sd-proc__kloop", d: "M14 22 L20 30 L26 22" })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-proc__kline", children: t.loop[1] })
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-proc__kname", children: t.lane[0] }),
      /* @__PURE__ */ a("svg", { width: 120, height: 40, viewBox: "0 0 120 40", "aria-hidden": "true", focusable: "false", children: [
        /* @__PURE__ */ e("rect", { className: "sd-proc__klane", x: 0, y: 1, width: 120, height: 38 }),
        /* @__PURE__ */ e("line", { className: "sd-proc__klline", x1: 34, y1: 1, x2: 34, y2: 39 }),
        /* @__PURE__ */ e("text", { className: "sd-proc__kexit sd-proc__krole", x: 5, y: 25, children: t.role })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-proc__kline", children: t.lane[1] })
    ] }),
    /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-proc__kname", children: t.wait[0] }),
      /* @__PURE__ */ a("svg", { width: 140, height: 40, viewBox: "0 0 140 40", "aria-hidden": "true", focusable: "false", children: [
        /* @__PURE__ */ e("rect", { className: "sd-proc__kwait", x: 1, y: 6, width: 138, height: 28, rx: 14 }),
        /* @__PURE__ */ e("circle", { className: "sd-proc__kclock", cx: 18, cy: 20, r: 6 }),
        /* @__PURE__ */ e("path", { className: "sd-proc__kclock", d: "M18 16v4l3 2" }),
        /* @__PURE__ */ e("text", { className: "sd-proc__kexit sd-proc__kmuted", x: 30, y: 25, children: t.waitRole })
      ] }),
      /* @__PURE__ */ e("span", { className: "sd-proc__kline", children: t.wait[1] })
    ] })
  ] });
}
function Hn(s, t) {
  const l = s.length, i = s.reduce((h, m) => h + m, 0) / l, d = Math.sqrt(s.reduce((h, m) => h + (m - i) ** 2, 0) / Math.max(1, l - 1)), y = Va(s), C = 0.9 * (Math.min(d, (y.q3 - y.q1) / 1.34) || d || 1) * l ** -0.2;
  return { bw: C, ys: t.map((h) => s.reduce((m, r) => m + Math.exp(-0.5 * ((h - r) / C) ** 2), 0) / (l * C * Math.sqrt(2 * Math.PI))) };
}
function ci(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, groups: r, unit: g, axisLabel: _, min: Q, max: Z, item: ve, digits: ae = 0, tags: Ne, textToggle: Y, countStyle: le = "items", pickNames: ce, heights: W } = s;
  (r.length < 2 || r.length > 8) && Ae("Ridgeline", `use two to eight groups (got ${r.length}); more rows cannot be read apart.`);
  for (const S of r)
    S.values.length < 5 && Ae("Ridgeline", `"${S.label}" has ${S.values.length} values; a ridge from fewer than 5 suggests a shape that is not there.`), S.values.forEach((q, ye) => {
      Xe("Ridgeline", q, `${S.label} value ${ye + 1}`), Ra("Ridgeline", q, Q, Z, `${S.label} value ${ye + 1}`);
    });
  const [z, I] = Pe("median"), [oe, x] = Pe("shared"), B = W ?? oe, [D, j] = Pe(!1), [re, J] = Pe(s.overlap ?? 1), u = r.map((S) => Va(S.values)), G = r.map((S, q) => ({ g: S, i: q, s: u[q] }));
  z === "median" && G.sort((S, q) => S.s.median - q.s.median);
  const { tid: fe, rid: de, plotRef: K, width: b, mode: v, pick: P } = ua(G.length, h, 640, "ridge"), A = (S) => ea(S, "international", ae), c = b < 520 ? 0 : Math.min(240, Math.max(...r.map((S) => S.label.length)) * 8 + 16), R = 64, $ = c + 6, U = Ie([Q, Z], [$, b - R]), o = Array.from({ length: 80 }, (S, q) => Q + (Z - Q) * q / 79), se = r.map((S) => Hn(S.values, o)), O = Math.max(...se.flatMap((S) => S.ys)), M = b < 520 ? 74 : 54, ee = s.overlap === void 0 ? M * 1.1 : M * (b < 520 ? 0.82 : 0.82 * (1 + re * 0.55)), ge = 18 + ee * 0.4, X = ge + G.length * M, _e = X + 56, E = (S) => {
    const q = `${S.g.label} · median ${A(S.s.median)}`;
    return q.length * 8 <= b - $ - 4 ? q : S.g.label;
  }, f = ba(Q, Z, b < 520 ? 3 : 5).filter((S) => S <= Z), ne = P.active === null ? null : G[P.active], w = (S) => ge + (S + 1) * M - 10, be = s.formatUnit ?? ((S) => `${A(S)} ${g}`), he = (S) => wa.line(S.g.label, S.s.n, `${d ? "example " : ""}${ve[1]}`, be(S.s.median), be(S.s.q1), be(S.s.q3), be(Math.min(...S.g.values)), be(Math.max(...S.g.values))), k = /* @__PURE__ */ a("ul", { className: "sd-ridge__text", children: [
    G.map((S) => /* @__PURE__ */ e("li", { children: he(S) }, S.g.label)),
    /* @__PURE__ */ e("li", { children: ne ? wa.textPicked(ne.g.label) : wa.textNone(ce ?? "group") })
  ] }), H = (S) => ({
    value: `Median ${A(S.s.median)} ${g}`,
    label: `${S.g.label} · ${S.s.n} ${ve[1]}`,
    status: d ? "illustrative" : i,
    statusText: d ? "Example data" : void 0,
    extra: `Lowest ${A(Math.min(...S.g.values))} · Q1 ${A(S.s.q1)} · median ${A(S.s.median)} · Q3 ${A(S.s.q3)} · highest ${A(Math.max(...S.g.values))}`
  }), ue = (S) => {
    const q = Math.min(...S.g.values), ye = Math.max(...S.g.values), n = [
      { x: U(q), a: "start", l: A(q) },
      { x: U(S.s.q1), a: "middle", l: A(S.s.q1) },
      { x: U(S.s.median), a: "middle", l: `median ${A(S.s.median)}` },
      { x: U(S.s.q3), a: "middle", l: A(S.s.q3) },
      { x: U(ye), a: "end", l: A(ye) }
    ];
    return n.filter((V, we) => we === 1 ? V.x - n[0].x > 24 && n[2].x - V.x > 44 : we === 3 ? n[4].x - V.x > 24 && V.x - n[2].x > 44 : !0);
  };
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: fe,
      title: t,
      subtitle: l,
      status: i,
      example: d,
      source: y,
      tags: Ne,
      showText: Y ? !1 : C,
      className: F("sd-ridge", m),
      controls: /* @__PURE__ */ a(Me, { children: [
        Y && /* @__PURE__ */ a("div", { className: "sd-ridge__views", role: "group", "aria-label": wa.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !D, onClick: () => j(!1), children: wa.picture }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": D, onClick: () => j(!0), children: wa.textView })
        ] }),
        /* @__PURE__ */ e(ze, { label: "Order", value: z, onChange: (S) => {
          I(S), P.clear();
        }, options: [{ value: "median", label: "Sort by median" }, { value: "given", label: "Site order" }] }),
        !W && /* @__PURE__ */ e(ze, { label: "Heights", value: B, onChange: (S) => x(S), options: [{ value: "shared", label: "One height scale" }, { value: "each", label: "Fit each" }] }),
        s.overlap !== void 0 && b >= 520 && /* @__PURE__ */ a("div", { className: "sd-ridge__ov", children: [
          /* @__PURE__ */ e("label", { htmlFor: `${fe}-ov`, children: wa.overlap }),
          /* @__PURE__ */ e("input", { id: `${fe}-ov`, type: "range", min: 0, max: 2, step: 1, value: re, "aria-valuetext": wa.overlapNames[re], onChange: (S) => J(Number(S.target.value)) }),
          /* @__PURE__ */ e("span", { className: "sd-ridge__ovread", children: wa.overlapNames[re] })
        ] }),
        !ce && /* @__PURE__ */ e(Ha, { what: "row", onPrev: P.prev, onNext: P.next, onClear: P.clear, canClear: P.active !== null })
      ] }),
      text: N ?? /* @__PURE__ */ e(aa, { columns: ["Group", ve[1], "Lowest", "Q1", "Median", "Q3", "Highest"], rows: G.map((S) => [S.g.label, String(S.s.n), A(Math.min(...S.g.values)), A(S.s.q1), A(S.s.median), A(S.s.q3), A(Math.max(...S.g.values))]) }),
      after: D ? void 0 : /* @__PURE__ */ a(Me, { children: [
        ce && /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e("div", { className: "sd-ridge__names", role: "group", "aria-label": wa.pickGroup(ce), children: G.map((S, q) => /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": P.active === q, onClick: () => P.active === q ? P.clear() : P.pin(q), children: S.g.label }, S.g.label)) }),
          /* @__PURE__ */ e("p", { className: "sd-ridge__read", id: de, "aria-live": "polite", children: ne ? wa.pickedLine(he(ne), !!d) : wa.pickHint(ce) })
        ] }),
        W === "each" ? /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: wa.fitEachNote }) : B === "each" ? /* @__PURE__ */ a("p", { className: "sd-chart__note sd-ridge__warn", role: "status", children: [
          /* @__PURE__ */ e("strong", { children: "Fit each is on: heights do not compare." }),
          " Each ridge is scaled to its own peak, so a small group looks as sure as a big one. Compare where the ridges sit, and read the count on the right."
        ] }) : /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "One height scale: a taller ridge means more ",
          ve[1],
          " bunched there. Smoothing width: ",
          se.map((S, q) => `${r[q].label} ${A(S.bw)}`).join(", "),
          " ",
          g,
          "."
        ] }),
        !ce && /* @__PURE__ */ e(la, { mode: "panel", id: de, hidden: v === "tooltip", data: ne ? H(ne) : null, pinned: P.pinned, onClose: P.clear, hint: "Pick a row to drop its ruler." })
      ] }),
      children: Y && D ? k : /* @__PURE__ */ e(sa, { plotRef: K, label: t, onKeyDown: P.onKeyDown, describedBy: de, children: /* @__PURE__ */ a("svg", { width: b, height: _e, role: "img", "aria-label": `${t}. ${G.length} ridges on one ${_} scale, ${z === "median" ? "sorted by median" : "in site order"}; ${B === "shared" ? "one height scale" : "each fitted to its own peak"}.`, children: [
        /* @__PURE__ */ e(ka, { chart: "Ridgeline", orient: "bottom", kind: "position", scale: U, ticks: f, format: A, at: X, grid: X - 10, skipZero: Q > 0 ? `Starts at ${A(Q)}` : void 0, title: _ }),
        [...G].map((S, q) => ({ r: S, k: q })).reverse().map(({ r: S, k: q }) => {
          const ye = se[S.i], n = B === "shared" ? O : Math.max(...ye.ys) || 1, V = w(q), we = `M${U(Q)} ${V}${o.map((Te, p) => `L${U(Te)} ${V - ye.ys[p] / n * ee}`).join("")}L${U(Z)} ${V}Z`, ke = P.active === q;
          return /* @__PURE__ */ a("g", { className: F("sd-ridge__row", ke && "is-active"), ...na(P, q), "data-group": S.g.label, children: [
            /* @__PURE__ */ e("rect", { className: "sd-rowhit", x: 0, y: V - M + 4, width: b, height: M }),
            /* @__PURE__ */ e("path", { className: "sd-ridge__shape", d: we }),
            /* @__PURE__ */ e("line", { className: "sd-ridge__base", x1: U(Q), x2: U(Z), y1: V, y2: V }),
            /* @__PURE__ */ e("line", { className: "sd-boxplot__median", x1: U(S.s.median), x2: U(S.s.median), y1: V - 12, y2: V + 4 }),
            /* @__PURE__ */ a("text", { className: "sd-name", x: c ? c - 4 : $, y: c ? V - 4 : V - M + 20, textAnchor: c ? "end" : "start", children: [
              S.g.label,
              c || E(S) === S.g.label ? "" : E(S).slice(S.g.label.length)
            ] }),
            /* @__PURE__ */ e("text", { className: "sd-axis__label", x: b - 4, y: V - 4, textAnchor: "end", children: le === "n" ? wa.count(S.s.n) : `${S.s.n} ${S.s.n === 1 ? ve[0] : ve[1]}` }),
            ke && /* @__PURE__ */ a("g", { className: "sd-ridge__ruler", "aria-hidden": "true", children: [
              /* @__PURE__ */ e("line", { x1: U(Math.min(...S.g.values)), x2: U(Math.max(...S.g.values)), y1: V + 8, y2: V + 8 }),
              /* @__PURE__ */ e("rect", { x: U(S.s.q1), y: V + 3, width: Math.max(1, U(S.s.q3) - U(S.s.q1)), height: 10 }),
              ce && ue(S).map((Te, p) => /* @__PURE__ */ e("text", { className: "sd-ridge__rnum", x: Te.x, y: V + 26, textAnchor: Te.a, children: Te.l }, p))
            ] })
          ] }, S.g.label);
        })
      ] }) })
    }
  );
}
const qs = (s) => s.count === null ? s.atMost : s.count;
function ft(s, t) {
  return s.count === null ? `${s.label}: not recorded. It cannot be more than ${t(s.atMost)}.` : `${s.label}: ${t(s.count)} ${s.unit}.`;
}
function On(s, t, l) {
  const i = (N) => N.count === null ? `an uncounted number of ${N.unit} (at most ${l(N.atMost)})` : `${l(N.count)} ${N.unit}`, d = s.unit !== t.unit ? ` The unit changes here: ${s.unit} in, ${t.unit} out.` : "", y = t.count === 0 ? " The flow ends here." : "";
  return `From ${i(s)} to ${i(t)}.${d}${y}`;
}
function hi({ title: s, subtitle: t, example: l, source: i, textEquivalent: d, showText: y, className: N, scopes: C, numberFormat: h = "international", height: m = 260, initialPick: r = 0, twin: g, hideHead: _, drawn: Q }) {
  C.length || Ae("SankeyFlow", "no scope to draw.");
  const Z = C[0].stages.length;
  Z < 2 && Ae("SankeyFlow", "a flow needs at least two stages.");
  for (const H of C)
    H.stages.length !== Z && Ae("SankeyFlow", `"${H.label}" has ${H.stages.length} stages; every scope needs the same ${Z}.`), H.stages.forEach((ue, S) => {
      ue.label !== C[0].stages[S].label && Ae("SankeyFlow", `stage ${S + 1} is "${ue.label}" in "${H.label}" but "${C[0].stages[S].label}" in "${C[0].label}".`), ue.count === null ? (ue.atMost === void 0 && Ae("SankeyFlow", `"${ue.label}" (${H.label}) was not recorded. Give atMost, the most it could be; a dashed box is drawn at that ceiling, never at a guess.`), Xe("SankeyFlow", ue.atMost, `${ue.label} ceiling`), ue.atMost < 0 && Ae("SankeyFlow", `the ceiling of "${ue.label}" is below zero.`)) : (Xe("SankeyFlow", ue.count, ue.label), (ue.count < 0 || !Number.isInteger(ue.count)) && Ae("SankeyFlow", `"${ue.label}" (${H.label}) must be a whole count from zero.`), ue.atMost !== void 0 && ue.count > ue.atMost && Ae("SankeyFlow", `"${ue.label}" (${ue.count}) is above its own ceiling (${ue.atMost}).`));
    });
  const ve = (H) => ea(H, h), [ae, Ne] = Pe(C[0].id), [Y, le] = Pe(!1), ce = Math.max(0, C.findIndex((H) => H.id === ae)), W = C[ce], z = W.stages, I = z.flatMap((H, ue) => ue < Z - 1 ? [{ kind: "stage", i: ue }, { kind: "band", i: ue }] : [{ kind: "stage", i: ue }]), { tid: oe, rid: x, plotRef: B, width: D, pick: j } = ua(I.length, "panel", 640, "sankey", r), re = Y && ce > 0, J = Math.max(1, ...C.flatMap((H) => H.stages.map(qs))), u = re ? Math.max(1, ...z.map(qs)) : J, G = m / u, fe = D < 520, de = 16, K = 4, b = D - 4, v = z.map((H, ue) => K + ue * (b - K - de) / (Z - 1)), P = z.map((H) => ss(H.label, fe ? Math.max(60, (b - K) / Z - 8) : 180, 13, 2) ?? [H.label]), c = 18 * Math.max(...P.map((H) => H.length)) + 44 + 8, R = (H) => H.count === 0 ? 2 : Math.max(2, qs(H) * G), $ = c + m + 16, U = (H) => {
    var ue, S;
    return H.kind === "stage" ? ((ue = W.stageSentences) == null ? void 0 : ue[H.i]) ?? ft(z[H.i], ve) : ((S = W.bandSentences) == null ? void 0 : S[H.i]) ?? On(z[H.i], z[H.i + 1], ve);
  }, o = (H) => H.unitShort ?? H.unit, se = (H) => H.count === null ? Qa.notRecorded : `${ve(H.count)} ${H.unit}`, O = (H) => Qa.stageAria(H.label, se(H), H.count === null ? ve(H.atMost) : null), M = j.active, ee = M === null ? null : I[M], ge = (H, ue) => !!ee && ee.kind === H && ee.i === ue, X = (H, ue) => I.findIndex((S) => S.kind === H && S.i === ue), _e = (H) => H.count === null ? "?" : ve(H.count), E = W.status, f = /* @__PURE__ */ a(Me, { children: [
    C.length > 1 && /* @__PURE__ */ e(ze, { label: "Scope", value: ae, onChange: (H) => {
      Ne(H), le(!1), j.clear();
    }, options: C.map((H) => ({ value: H.id, label: H.label })) }),
    ce > 0 && /* @__PURE__ */ e(ze, { label: "Scale", value: Y ? "zoom" : "full", onChange: (H) => le(H === "zoom"), options: [{ value: "full", label: "Full scale" }, { value: "zoom", label: Wa.zoomToSignal }] })
  ] }), ne = re && /* @__PURE__ */ a("p", { className: "sd-sankey__zoom", role: "note", children: [
    "Zoomed, not to full scale: ",
    W.label,
    " is drawn ",
    Math.round(J / u),
    " times taller than on the ",
    C[0].label,
    " scale."
  ] }), w = /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
    "One scale for every stage",
    re ? " in this zoomed view" : ` and scope: the tallest is ${ve(u)}`,
    ". Dashed: not recorded, drawn at its ceiling. A hairline: zero."
  ] }), be = ee ? { value: ee.kind === "stage" ? z[ee.i].count === null ? "Not recorded" : `${ve(z[ee.i].count)} ${z[ee.i].unit}` : `${_e(z[ee.i])} → ${_e(z[ee.i + 1])}`, label: `${W.label}. ${U(ee)}`, status: E, statusText: g == null ? void 0 : g.tagText } : null, he = Q ? /* @__PURE__ */ a("div", { className: "sd-tmap__box", id: x, role: "status", "aria-live": "polite", children: [
    /* @__PURE__ */ a("span", { className: "sd-tmap__kicker", children: [
      W.label,
      (ee == null ? void 0 : ee.kind) === "band" && " · between stages"
    ] }),
    /* @__PURE__ */ e("span", { className: "sd-tmap__big", children: be == null ? void 0 : be.value }),
    /* @__PURE__ */ e("span", { className: "sd-tmap__said", children: be ? be.label.replace(`${W.label}. `, "") : "Pick a stage or a band to read it here." })
  ] }) : /* @__PURE__ */ e(la, { mode: "panel", id: x, hint: "Pick a stage or a band to read it here.", data: be }), k = g && /* @__PURE__ */ a("section", { className: "sd-sankey__twin", "aria-labelledby": `${oe}-twin`, children: [
    /* @__PURE__ */ e("p", { className: "sd-sankey__twinh", id: `${oe}-twin`, children: g.title }),
    g.intro && /* @__PURE__ */ e("p", { className: "sd-sankey__twinp", children: g.intro }),
    /* @__PURE__ */ a("div", { className: "sd-sankey__tr sd-sankey__tr--head", "aria-hidden": "true", children: [
      /* @__PURE__ */ e("span", { children: Qa.stage }),
      C.map((H) => /* @__PURE__ */ e("span", { children: H.label }, H.id))
    ] }),
    C[0].stages.map((H, ue) => /* @__PURE__ */ a("button", { type: "button", className: "sd-sankey__tr sd-sankey__row", "aria-pressed": ge("stage", ue), onClick: () => j.pin(X("stage", ue)), children: [
      /* @__PURE__ */ e("span", { className: "sd-sankey__rstage", children: H.label }),
      C.map((S) => {
        const q = S.stages[ue];
        return /* @__PURE__ */ e("span", { children: q.count === null ? Qa.notRecorded : `${ve(q.count)} ${o(q)}` }, S.id);
      })
    ] }, H.label)),
    (g.tagText || g.tagNote) && /* @__PURE__ */ a("p", { className: "sd-sankey__twinkey", children: [
      E && /* @__PURE__ */ e(Fe, { kind: E, children: g.tagText }),
      /* @__PURE__ */ e("span", { children: g.tagNote })
    ] }),
    g.note && /* @__PURE__ */ e("p", { className: "sd-sankey__twinp", children: g.note })
  ] });
  return /* @__PURE__ */ e(
    Qe,
    {
      tid: oe,
      title: s,
      subtitle: t,
      status: g ? void 0 : E,
      example: l,
      source: i,
      showText: g ? !1 : y,
      className: F("sd-sankey", g && "sd-sankey--twin", Q && "sd-sankey--drawn sd-chart--ctlgrid", N),
      hideHead: _,
      controls: Q ? void 0 : f,
      text: d ?? /* @__PURE__ */ e(
        aa,
        {
          caption: 'Every stage in every scope. "Not recorded" means no count was kept; the ceiling is the most it could be.',
          columns: ["Stage", ...C.map((H) => H.label)],
          rows: z.map((H, ue) => [H.label, ...C.map((S) => {
            const q = S.stages[ue];
            return q.count === null ? `Not recorded (at most ${ve(q.atMost)})` : `${ve(q.count)} ${q.unit}`;
          })])
        }
      ),
      after: Q ? /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ e("div", { className: "sd-chart__controls", children: f }),
        /* @__PURE__ */ a("div", { className: "sd-board__cell", children: [
          he,
          k,
          ne
        ] }),
        w,
        /* @__PURE__ */ e(Bn, { className: "sd-sankey__key--below" })
      ] }) : /* @__PURE__ */ a(Me, { children: [
        ne,
        w,
        he,
        k
      ] }),
      children: /* @__PURE__ */ e(sa, { plotRef: B, label: s, onKeyDown: j.onKeyDown, describedBy: x, children: /* @__PURE__ */ a("svg", { width: D, height: $, role: "img", "aria-label": `${s}. ${W.label}. ${z.map((H) => ft(H, ve)).join(" ")}`, children: [
        z.map((H, ue) => {
          const S = ue === Z - 1 ? "end" : ue === 0 ? "start" : "middle", q = S === "end" ? v[ue] + de : S === "start" ? v[ue] : v[ue] + de / 2, ye = P[ue], n = 16;
          return /* @__PURE__ */ a("g", { className: "sd-sankey__head", "aria-hidden": "true", children: [
            ye.map((V, we) => /* @__PURE__ */ e("text", { className: "sd-ink", x: q, y: n + we * 18, textAnchor: S, children: V }, we)),
            /* @__PURE__ */ e("text", { className: "sd-sankey__num", x: q, y: n + ye.length * 18 + 8, textAnchor: S, children: H.count === null ? "Not recorded" : ve(H.count) }),
            /* @__PURE__ */ e("text", { x: q, y: n + ye.length * 18 + 26, textAnchor: S, children: H.count === null ? `at most ${ve(H.atMost)}` : o(H) })
          ] }, `h${ue}`);
        }),
        z.slice(0, -1).map((H, ue) => {
          const S = z[ue + 1], q = v[ue] + de, ye = v[ue + 1], n = (q + ye) / 2, V = R(H), we = R(S), ke = `M${q} ${c}C${n} ${c} ${n} ${c} ${ye} ${c}L${ye} ${c + we}C${n} ${c + we} ${n} ${c + V} ${q} ${c + V}Z`, Te = H.count === null || S.count === null, p = X("band", ue);
          return /* @__PURE__ */ e("path", { className: F("sd-sankey__band", Te && "is-unknown", ge("band", ue) && "is-on"), d: ke, "data-band": ue, ...na(j, p), children: /* @__PURE__ */ e("title", { children: Qa.bandAria(H.label, S.label, se(H), se(S)) }) }, `b${ue}`);
        }),
        z.map((H, ue) => {
          const S = H.count === null, q = X("stage", ue);
          return /* @__PURE__ */ e("rect", { className: F("sd-sankey__node", S && "is-unknown", H.count === 0 && "is-zero", ge("stage", ue) && "is-on"), "data-stage": ue, x: v[ue], y: c, width: de, height: R(H), ...na(j, q), children: /* @__PURE__ */ e("title", { children: O(H) }) }, `n${ue}`);
        })
      ] }) })
    }
  );
}
function Bn({ className: s }) {
  const t = [
    /* @__PURE__ */ e("path", { className: "sd-sankey__band", d: "M0 2 C70 2 70 8 140 8 L140 16 C70 16 70 20 0 20Z" }, "c"),
    /* @__PURE__ */ e("path", { className: "sd-sankey__band is-on", d: "M0 2 C70 2 70 8 140 8 L140 16 C70 16 70 20 0 20Z" }, "h"),
    /* @__PURE__ */ e("path", { className: "sd-sankey__band is-unknown", d: "M1 2 C70 2 70 2 139 2 L139 20 C70 20 70 20 1 20Z" }, "u"),
    /* @__PURE__ */ a("g", { children: [
      /* @__PURE__ */ e("path", { className: "sd-sankey__band", d: "M0 2 C70 2 70 10 136 10 L136 12 C70 12 70 20 0 20Z" }),
      /* @__PURE__ */ e("rect", { className: "sd-sankey__node is-zero", x: "134", y: "9", width: "6", height: "4" })
    ] }, "z")
  ];
  return /* @__PURE__ */ e("div", { className: F("sd-sankey__key", s), children: Qa.keyStates.map(([l, i], d) => /* @__PURE__ */ a("div", { className: "sd-sankey__keyitem", children: [
    /* @__PURE__ */ e("span", { className: "sd-sankey__keylab", children: l }),
    /* @__PURE__ */ e("svg", { width: "140", height: "22", viewBox: "0 0 140 22", "aria-hidden": "true", focusable: "false", children: t[d] }),
    /* @__PURE__ */ e("p", { children: i })
  ] }, l)) });
}
function bt(s) {
  var h;
  const t = s.length;
  if (t < 2) return { slope: 0, intercept: ((h = s[0]) == null ? void 0 : h.y) ?? 0, r: 0 };
  const l = s.reduce((m, r) => m + r.x, 0) / t, i = s.reduce((m, r) => m + r.y, 0) / t;
  let d = 0, y = 0, N = 0;
  for (const m of s)
    d += (m.x - l) * (m.y - i), y += (m.x - l) ** 2, N += (m.y - i) ** 2;
  const C = y ? d / y : 0;
  return { slope: C, intercept: i - C * l, r: y && N ? d / Math.sqrt(y * N) : 0 };
}
function mi(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, points: r, xAxis: g, yAxis: _, item: Q, allowTrend: Z = !0, outlierSpread: ve = 2, brushWidth: ae = 0.2, brushControl: Ne = "buttons", brushPresets: Y, brushStep: le = 5, textToggle: ce, tags: W, pointReadout: z = !0, ruleNote: I = !0, drawn: oe } = s;
  r.length < 3 && Ae("Scatter", "a scatter needs at least 3 points; list fewer in a table.");
  for (const T of r)
    Xe("Scatter", T.x, `${T.id} x`), Xe("Scatter", T.y, `${T.id} y`), Ra("Scatter", T.x, g.min, g.max, `${T.id} x`), Ra("Scatter", T.y, _.min, _.max, `${T.id} y`);
  const x = Xa(() => [...r].sort((T, pe) => T.x - pe.x || T.y - pe.y), [r]), { tid: B, rid: D, plotRef: j, width: re, mode: J, pick: u } = ua(x.length, h, 640, "scatter"), G = z ? J : "tooltip", [fe, de] = Pe(!1), [K, b] = Pe(!0), [v, P] = Pe(!1), A = g.max - g.min, c = A * ae, [R, $] = Pe(null), U = bt(x), o = x.map((T) => T.y - (U.slope * T.x + U.intercept)), se = Math.sqrt(o.reduce((T, pe) => T + pe * pe, 0) / Math.max(1, o.length - 2)), O = new Set(x.filter((T, pe) => se > 0 && Math.abs(o[pe]) > ve * se).map((T) => T.id)), M = R ? x.filter((T) => T.x >= R[0] && T.x <= R[1]) : [], ee = bt(M), ge = (T) => ea(T, "international", g.digits ?? 1), X = (T) => ea(T, "international", _.digits ?? 1), _e = 56, E = 16, f = oe ? 236 : re < 440 ? 220 : 300, ne = E + f, w = Ie([g.min, g.max], [_e + 6, re - 12]), be = Ie([_.min, _.max], [ne, E]), he = ne + (oe ? 38 : 70), k = ba(g.min, g.max, re < 440 ? 3 : 6).filter((T) => T <= g.max), H = ba(_.min, _.max, 4).filter((T) => T <= _.max), ue = (T) => ea(T, "international", 2), S = (T, pe) => {
    const Be = Math.max(g.min, Math.min(g.max - pe, T));
    $([Be, Math.min(g.max, Be + pe)]);
  }, q = u.active === null ? null : x[u.active] ?? null, ye = ks({ pick: u, xs: x.map((T) => w(T.x)), ys: x.map((T) => be(T.y)), left: _e, top: E }), n = `${Q[0][0].toUpperCase()}${Q[0].slice(1)}`, V = R ? Je.selected(M.length, x.length) : Je.noneSelected, we = R ? M.length < 3 ? Je.rBrushFew : Je.rBrush(ue(ee.r)) : Je.rAll(Q[1], ue(U.r)), ke = R ? R[1] - R[0] : c, Te = R ? R[0] : g.min, p = Ne === "slider", me = /* @__PURE__ */ a("ul", { className: "sd-scatter__text", children: [
    /* @__PURE__ */ a("li", { children: [
      x.length,
      " ",
      Q[1],
      ": ",
      g.label,
      " from ",
      ge(Math.min(...x.map((T) => T.x))),
      " to ",
      ge(Math.max(...x.map((T) => T.x))),
      "; ",
      _.label,
      " from ",
      X(Math.min(...x.map((T) => T.y))),
      " to ",
      X(Math.max(...x.map((T) => T.y))),
      "."
    ] }),
    /* @__PURE__ */ e("li", { children: Je.textTrend(ue(U.r), !!d) }),
    /* @__PURE__ */ a("li", { children: [
      "Far from the trend (more than ",
      ve,
      " spreads): ",
      O.size ? x.filter((T) => O.has(T.id)).map((T) => `${Q[0]} ${T.id} (${ge(T.x)} ${g.unit}, ${X(T.y)} ${_.unit})`).join("; ") : "none",
      "."
    ] }),
    /* @__PURE__ */ e("li", { children: R ? `${Je.textSel(M.length, ge(R[0]), ge(R[1]), g.unit)} ${we}.` : Je.textNoSel })
  ] }), te = (T) => ({
    value: `${X(T.y)} ${_.unit} at ${ge(T.x)} ${g.unit}`,
    label: `${Q[0][0].toUpperCase()}${Q[0].slice(1)} ${T.id}${O.has(T.id) ? " · far from the trend" : ""}`,
    status: d ? "illustrative" : i,
    statusText: d ? "Example data" : void 0
  }), Se = /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
    /* @__PURE__ */ e("strong", { children: "Moving together is not a cause." }),
    " A third thing can move both. A slice of the range can hide a link the whole shows, or show one the whole does not."
  ] }), qe = 358, L = 230, Oe = (T) => 30 + (T - g.min) / (g.max - g.min) * (qe - 36), Re = (T) => 8 + (1 - (T - _.min) / (_.max - _.min)) * (L - 50), Ee = oe ? /* @__PURE__ */ a("div", { className: "sd-scatter__phone", children: [
    /* @__PURE__ */ a("span", { className: "sd-chart__dlabel", children: [
      t.replace(/^\d+ example test runs · /, "").replace(/^./, (T) => T.toUpperCase()),
      " · example"
    ] }),
    /* @__PURE__ */ a("svg", { width: qe, height: L, viewBox: `0 0 ${qe} ${L}`, focusable: "false", children: [
      /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 30, x2: 30, y1: 8, y2: L - 42 }),
      /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 30, x2: qe - 6, y1: L - 42, y2: L - 42 }),
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: 24, y: 16, textAnchor: "end", children: X(_.max).replace(/\.0+$/, "") }),
      /* @__PURE__ */ e("text", { className: "sd-axis__label", x: 24, y: L - 40, textAnchor: "end", children: X(_.min).replace(/\.0+$/, "") }),
      /* @__PURE__ */ a("text", { className: "sd-axis__label", x: 30, y: L - 20, children: [
        ge(g.min),
        "%"
      ] }),
      /* @__PURE__ */ a("text", { className: "sd-axis__label", x: qe - 6, y: L - 20, textAnchor: "end", children: [
        ge(g.max),
        "% load"
      ] }),
      x.map((T) => /* @__PURE__ */ e("circle", { className: "sd-dot", cx: Oe(T.x), cy: Re(T.y), r: 3.5 }, T.id))
    ] }),
    Y && /* @__PURE__ */ e("div", { className: "sd-scatter__presets", children: Y.map(([T]) => /* @__PURE__ */ e("span", { className: "sd-scatter__pbtn", children: T }, T)) }),
    /* @__PURE__ */ a("p", { className: "sd-scatter__count", children: [
      V,
      " · ",
      we
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-scatter__pnote", children: "On a phone: the brush becomes four preset bands, outlier names move into the list, and the list opens as a sheet below the chart." })
  ] }) : null, je = `${Q[0][0].toUpperCase()}${Q[0].slice(1)}`, ie = oe ? /* @__PURE__ */ a("div", { className: "sd-scatter__under", children: [
    /* @__PURE__ */ a("div", { className: "sd-scatter__selbox", children: [
      /* @__PURE__ */ a("div", { className: "sd-chart__dhead", children: [
        /* @__PURE__ */ e("span", { className: "sd-chart__dlabel", children: "Selected points" }),
        /* @__PURE__ */ e("span", { className: "sd-scatter__allr", children: we })
      ] }),
      /* @__PURE__ */ a("table", { className: "sd-scatter__seltab", children: [
        /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
          /* @__PURE__ */ e("th", { scope: "col", children: je }),
          /* @__PURE__ */ e("th", { scope: "col", children: "Load" }),
          /* @__PURE__ */ e("th", { scope: "col", children: "Efficiency" })
        ] }) }),
        /* @__PURE__ */ e("tbody", { children: M.map((T) => /* @__PURE__ */ a("tr", { children: [
          /* @__PURE__ */ e("td", { children: T.id }),
          /* @__PURE__ */ e("td", { children: ge(T.x) }),
          /* @__PURE__ */ e("td", { children: X(T.y) })
        ] }, T.id)) })
      ] })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-scatter__cause", children: [
      /* @__PURE__ */ e("span", { className: "sd-boxplot__disc", "aria-hidden": "true", children: /* @__PURE__ */ a("svg", { width: "18", height: "18", viewBox: "0 0 24 24", fill: "none", focusable: "false", children: [
        /* @__PURE__ */ e("circle", { cx: "7", cy: "17", r: "1.5" }),
        /* @__PURE__ */ e("circle", { cx: "12", cy: "12", r: "1.5" }),
        /* @__PURE__ */ e("circle", { cx: "17", cy: "7", r: "1.5" })
      ] }) }),
      /* @__PURE__ */ e("div", { children: Se })
    ] })
  ] }) : void 0;
  return /* @__PURE__ */ e(
    Qe,
    {
      drawn: oe ? { label: t, note: V, below: ie, aside: v ? void 0 : Ee, asideLabel: "Phone · 390 wide" } : void 0,
      tid: B,
      title: t,
      subtitle: l,
      status: i,
      example: d,
      tags: W,
      source: y,
      showText: ce ? !1 : C,
      className: F("sd-scatter", p && "sd-scatter--slider", m),
      controls: /* @__PURE__ */ a(Me, { children: [
        ce && /* @__PURE__ */ a("div", { className: "sd-scatter__views", role: "group", "aria-label": Je.viewGroup, children: [
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !v, onClick: () => P(!1), children: Je.picture }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": v, onClick: () => P(!0), children: Je.textView })
        ] }),
        Z && (oe ? /* @__PURE__ */ e(Qs, { className: "sd-scatter__ck", label: Je.showTrend(!!d), checked: fe, onChange: () => de(!fe) }) : /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": fe, onClick: () => de(!fe), children: Je.showTrend(!!d) })),
        oe ? /* @__PURE__ */ e(Qs, { className: "sd-scatter__ck", label: Je.nameOutliers, checked: K, onChange: () => b(!K) }) : /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": K, onClick: () => b(!K), children: Je.nameOutliers }),
        z && /* @__PURE__ */ e(Ha, { what: Q[0], onPrev: u.prev, onNext: u.next, onClear: p ? void 0 : u.clear, canClear: u.active !== null })
      ] }),
      text: N ?? /* @__PURE__ */ a(Me, { children: [
        /* @__PURE__ */ a("p", { children: [
          x.length,
          " ",
          Q[1],
          ": ",
          g.label,
          " from ",
          ge(Math.min(...x.map((T) => T.x))),
          " to ",
          ge(Math.max(...x.map((T) => T.x))),
          "; ",
          _.label,
          " from ",
          X(Math.min(...x.map((T) => T.y))),
          " to ",
          X(Math.max(...x.map((T) => T.y))),
          "."
        ] }),
        /* @__PURE__ */ a("p", { children: [
          "A straight-line fit gives r = ",
          ue(U.r),
          d ? " (example data; the fit is not a finding)" : "",
          ". Far from the trend (more than ",
          ve,
          " spreads): ",
          O.size ? [...O].join(", ") : "none",
          "."
        ] }),
        /* @__PURE__ */ e(aa, { columns: [Q[0][0].toUpperCase() + Q[0].slice(1), g.label, _.label], rows: x.map((T) => [T.id, ge(T.x), X(T.y)]) })
      ] }),
      after: /* @__PURE__ */ a(Me, { children: [
        I && /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "Outlier rule: a ",
          Q[0],
          " more than ",
          ve,
          " spreads (standard deviations of the distance from the trend) away is named. ",
          O.size,
          " ",
          O.size === 1 ? Q[0] : Q[1],
          " named."
        ] }),
        p ? /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ a("div", { className: "sd-scatter__brush sd-scatter__brush--slider", role: "group", "aria-label": `Brush on ${g.label}`, children: [
            /* @__PURE__ */ e("label", { className: "sd-scatter__flab", htmlFor: `${B}-bs`, children: Je.brushStarts }),
            /* @__PURE__ */ e(
              "input",
              {
                className: "sd-scatter__range",
                id: `${B}-bs`,
                type: "range",
                min: g.min,
                max: g.max - ke,
                step: le,
                value: Te,
                "aria-valuetext": R ? Je.brushRead(ge(R[0]), ge(R[1]), g.unit) : Je.noBrush,
                onChange: (T) => S(Number(T.target.value), ke)
              }
            ),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", disabled: ke <= A * 0.125, onClick: () => S(Te, Math.max(A * 0.125, ke - le)), children: Je.narrower }),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", disabled: ke >= A, onClick: () => {
              const T = Math.min(A, ke + le);
              S(Math.min(Te, g.max - T), T);
            }, children: Je.wider }),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", disabled: !R, onClick: () => $(null), children: Je.clear }),
            /* @__PURE__ */ e("span", { className: "sd-scatter__read", "aria-live": "polite", children: R ? Je.brushRead(ge(R[0]), ge(R[1]), g.unit) : Je.noBrush })
          ] }),
          Y && /* @__PURE__ */ e("div", { className: "sd-scatter__presets", role: "group", "aria-label": Je.presetsLabel, children: Y.map(([T, pe, Be]) => /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !!R && R[0] === pe && R[1] - R[0] === Be, onClick: () => S(pe, Be), children: T }, T)) }),
          !oe && /* @__PURE__ */ a("p", { className: "sd-scatter__count", children: [
            V,
            " · ",
            we
          ] }),
          !oe && M.length > 0 && /* @__PURE__ */ e(aa, { caption: "Selected points", columns: [n, g.unit, _.unit], rows: M.map((T) => [T.id, ge(T.x), X(T.y)]) })
        ] }) : /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ a("div", { className: "sd-scatter__brush", role: "group", "aria-label": `Brush on ${g.label}`, children: [
            /* @__PURE__ */ a("span", { className: "sd-seg__label", children: [
              "Brush on ",
              g.label
            ] }),
            /* @__PURE__ */ a("div", { className: "sd-seg__row", children: [
              /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", onClick: () => S(R ? R[0] - c / 2 : g.min, R ? R[1] - R[0] : c), children: R ? "Move left" : "Start the brush" }),
              /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", disabled: !R, onClick: () => R && S(R[0] + c / 2, R[1] - R[0]), children: "Move right" }),
              /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", disabled: !R || R[1] - R[0] <= A * 0.06, onClick: () => R && S(R[0] + (R[1] - R[0]) * 0.15, (R[1] - R[0]) * 0.7), children: "Narrower" }),
              /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", disabled: !R || R[1] - R[0] >= A, onClick: () => R && S(R[0] - (R[1] - R[0]) * 0.2, Math.min(A, (R[1] - R[0]) * 1.4)), children: "Wider" }),
              /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", disabled: !R, onClick: () => $(null), children: "Clear the brush" })
            ] })
          ] }),
          /* @__PURE__ */ e("div", { className: "sd-scatter__sel", "aria-live": "polite", children: R ? /* @__PURE__ */ a(Me, { children: [
            /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
              /* @__PURE__ */ a("strong", { children: [
                M.length,
                " ",
                M.length === 1 ? Q[0] : Q[1]
              ] }),
              " from ",
              ge(R[0]),
              " to ",
              ge(R[1]),
              " ",
              g.unit,
              M.length >= 3 ? `; r = ${ue(ee.r)} in this slice (r = ${ue(U.r)} for all)` : "",
              "."
            ] }),
            M.length > 0 && /* @__PURE__ */ e(aa, { caption: "Selected points", columns: [Q[0][0].toUpperCase() + Q[0].slice(1), g.unit, _.unit], rows: M.map((T) => [T.id, ge(T.x), X(T.y)]) })
          ] }) : /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
            "No brush. Start it to select a range of ",
            g.label.toLowerCase(),
            " and list the ",
            Q[1],
            " in it."
          ] }) })
        ] }),
        !oe && Se,
        z && /* @__PURE__ */ e(la, { mode: "panel", id: D, hidden: G === "tooltip", data: q ? te(q) : null, pinned: u.pinned, onClose: u.clear, hint: `Pick a ${Q[0]} to read it.` })
      ] }),
      children: ce && v ? me : /* @__PURE__ */ e(sa, { plotRef: j, label: t, onKeyDown: u.onKeyDown, describedBy: z ? D : void 0, children: /* @__PURE__ */ a("svg", { width: re, height: he, role: "img", "aria-label": `${t}. ${x.length} ${Q[1]}. ${fe ? `Trend line on, r = ${ue(U.r)}. ` : ""}${O.size} named as far from the trend.`, children: [
        R && /* @__PURE__ */ e("rect", { className: "sd-scatter__band", x: w(R[0]), y: E, width: Math.max(1, w(R[1]) - w(R[0])), height: f }),
        /* @__PURE__ */ e(ka, { chart: "Scatter", orient: "left", kind: "position", scale: be, ticks: H, format: X, at: _e, grid: re - _e - 12, skipZero: _.min > 0 ? _.skipZero ?? `Starts at ${X(_.min)}` : void 0 }),
        /* @__PURE__ */ e(ka, { chart: "Scatter", orient: "bottom", kind: "position", scale: w, ticks: k, format: ge, at: ne, skipZero: g.min > 0 ? g.skipZero ?? `Starts at ${ge(g.min)}` : void 0, title: g.label }),
        /* @__PURE__ */ e("text", { className: "sd-axis__title", x: _e - 6, y: E - 4, children: _.label }),
        fe && (() => {
          const T = g.min, pe = g.max, Be = Math.max(_.min, Math.min(_.max, U.slope * T + U.intercept)), Le = Math.max(_.min, Math.min(_.max, U.slope * pe + U.intercept));
          return /* @__PURE__ */ a("g", { className: "sd-scatter__trend", children: [
            /* @__PURE__ */ e("line", { x1: w(T), y1: be(Be), x2: w(pe), y2: be(Le) }),
            /* @__PURE__ */ a("text", { className: "sd-ink", x: w(pe) - 4, y: be(Le) - 8, textAnchor: "end", children: [
              d ? "Example fit" : "Straight-line fit",
              ", r = ",
              ue(U.r)
            ] })
          ] });
        })(),
        /* @__PURE__ */ e("rect", { className: "sd-hitzone", x: _e, y: E, width: Math.max(0, re - _e - 12), height: f, ...ye.zone }),
        q && /* @__PURE__ */ a(Me, { children: [
          /* @__PURE__ */ e(Ms, { x: w(q.x), top: be(q.y), bottom: ne }),
          /* @__PURE__ */ e(nn, { y: be(q.y), left: _e, right: w(q.x) }),
          /* @__PURE__ */ e(us, { x: w(q.x), y: ne + 21, text: ge(q.x) }),
          /* @__PURE__ */ e(us, { x: _e - 9, y: be(q.y) + 4.5, text: X(q.y), anchor: "end" }),
          /* @__PURE__ */ e(Cs, { flags: G === "tooltip", bounds: [_e, re - 12], points: [{ x: w(q.x), y: be(q.y), flag: `${n} ${q.id}` }] })
        ] }),
        x.map((T, pe) => {
          const Be = u.active === pe, Le = O.has(T.id), xe = R ? T.x >= R[0] && T.x <= R[1] : !0;
          return /* @__PURE__ */ a("g", { className: F("sd-scatter__pt", Be && "is-active", !xe && "is-dim"), ...na(u, pe), "data-id": T.id, children: [
            /* @__PURE__ */ e("circle", { className: "sd-hit", cx: w(T.x), cy: be(T.y), r: 10 }),
            /* @__PURE__ */ e("circle", { className: "sd-dot", cx: w(T.x), cy: be(T.y), r: 4 }),
            Le && /* @__PURE__ */ e("circle", { className: "sd-scatter__ring", cx: w(T.x), cy: be(T.y), r: 8 }),
            Le && K && (() => {
              const Ce = w(T.x) > re / 2, Ve = be(T.y) > ne - 16;
              return /* @__PURE__ */ e("text", { className: "sd-ink", x: w(T.x) + (Ce ? -11 : 11), y: Ve ? be(T.y) - 10 : be(T.y) + 4, textAnchor: Ce ? "end" : "start", children: Je.outlierName(n, T.id, o[pe] > 0) });
            })()
          ] }, T.id);
        })
      ] }) })
    }
  );
}
function ui(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, x: r, xLong: g, layers: _, max: Q, allowShare: Z, allowLines: ve, exampleSplit: ae, textToggle: Ne, twinLead: Y, tags: le, yTitle: ce, shareTitle: W, boardKey: z, phonePanels: I, viewLabels: oe = ["Stack", "100%", "Separate lines"], monthReadout: x = !0, drawn: B } = s, D = Fa(s), j = r.length, [re, J] = Pe(0), [u, G] = Pe("stack"), [fe, de] = Pe(!1), { tid: K, rid: b, plotRef: v, width: P, mode: A, pick: c } = ua(j, h), R = x ? A : "tooltip";
  Is("StackedArea", _), Ya("StackedArea", D.unit, _), _.forEach(($e) => {
    $e.values.length !== j && Ae("StackedArea", `"${$e.label}" has ${$e.values.length} values for ${j} x positions.`), $e.values.forEach((He, We) => {
      Xe("StackedArea", He, `${$e.label} at ${r[We]}`), He < 0 && Ae("StackedArea", `layers add up to a total, so none can be below zero ("${$e.label}" at ${r[We]} is ${He}).`);
    });
  });
  const $ = ($e) => $e.example || d && !$e.status ? "illustrative" : $e.status ?? i, U = [...new Set(_.map($).filter(($e) => !!$e))], o = U.length > 1, se = [re, ..._.map(($e, He) => He).filter(($e) => $e !== re)], O = r.map(($e, He) => _.reduce((We, Ke) => We + Ke.values[He], 0)), M = P < 440, ee = u === "share", ge = ee ? 100 : Q ?? ba(0, Math.max(1, ...u === "lines" ? _.flatMap(($e) => $e.values) : O), M ? 3 : 4).slice(-1)[0];
  ee || (u === "lines" ? _.flatMap(($e) => $e.values) : O).forEach(($e) => Ra("StackedArea", $e, 0, ge, "A total"));
  const X = ee ? [0, 50, 100] : Ua(0, ge, ge, M ? 3 : 4), _e = 42, E = M ? 12 : 170, f = B ? 54 : _e, ne = B ? 570 : P - E, w = B ? 20 : 18, be = B ? 270 : 220, he = w + be, k = B ? 318 : he + 30, H = Ie([0, Math.max(1, j - 1)], [B ? 60 : f + 6, ne]), ue = Ie([0, ge], [he, w]), S = ($e, He) => ee ? O[He] ? _[$e].values[He] / O[He] * 100 : 0 : _[$e].values[He], q = (() => {
    const $e = r.map(() => 0);
    return se.map((He) => {
      const We = [...$e];
      return r.forEach((Ke, ra) => {
        $e[ra] += S(He, ra);
      }), { li: He, lo: We, hi: [...$e] };
    });
  })(), ye = ($e, He) => `M${He.map((We, Ke) => `${H(Ke).toFixed(1)} ${ue(We).toFixed(1)}`).join("L")}L${$e.map((We, Ke) => ({ v: We, i: Ke })).reverse().map(({ v: We, i: Ke }) => `${H(Ke).toFixed(1)} ${ue(We).toFixed(1)}`).join("L")}Z`, n = q.map(($e) => ue(($e.lo[j - 1] + $e.hi[j - 1]) / 2) + 5), V = as(n, 16, w, he), we = ($e) => _[$e].values.reduce((He, We) => He + We, 0), ke = ($e) => ({
    value: `${D.words(O[$e])} in all`,
    label: `${(g == null ? void 0 : g[$e]) ?? r[$e]}: ${[...se].reverse().map((He) => `${_[He].label} ${D.num(_[He].values[$e])}${o ? ` (${_[He].example ? "example" : ms[$(_[He]) ?? "illustrative"]})` : ""}`).join(", ")}`,
    status: o ? void 0 : d || ae ? "illustrative" : U[0] ?? i,
    statusText: !o && ae && !d ? "Example split" : void 0
  }), Te = ks({ pick: c, xs: Array.from({ length: j }, ($e, He) => H(He)), left: f }), p = js({ id: K, title: t, periods: r, periodsLong: g, words: ($e) => ke($e).value }), { active: me, following: te, onKeyDown: Se } = Ks(p, c, j), qe = p.spoken || te, L = me === null ? null : ke(me), Oe = ee ? W ?? ce : ce, Re = Oe ? f + De(Oe, 13) + 12 : 0, Ee = L !== null && Us(L.value, L.label, L.status) <= P - Re, je = R === "tooltip" && !(x && (Te.touch || !Ee)), ie = O.length > 1 ? `The total runs from ${D.words(O[0])} at ${(g == null ? void 0 : g[0]) ?? r[0]} to ${D.words(O[j - 1])} at ${(g == null ? void 0 : g[j - 1]) ?? r[j - 1]}.` : "", T = [{ value: "stack", label: oe[0] }, ...Z ? [{ value: "share", label: oe[1] }] : [], ...ve ? [{ value: "lines", label: oe[2] }] : []], pe = ($e) => _[$e].total ?? we($e), Be = ($e) => !!($e.example || ae && $e.total === void 0), Le = /* @__PURE__ */ e(
    aa,
    {
      caption: Y ?? `${ie}${ae ? " The split between layers is an example." : ""}`,
      columns: [Y ? "Month" : "", ..._.map(($e) => Y ? $e.short ?? $e.label : $e.label), "All"],
      rows: r.map(($e, He) => [Y ? $e : (g == null ? void 0 : g[He]) ?? $e, ..._.map((We) => ee ? `${Math.round(We.values[He] / (O[He] || 1) * 100)}%` : D.num(We.values[He])), ee ? "100%" : D.num(O[He])])
    }
  ), xe = ba(0, Math.max(1, ..._.flatMap(($e) => $e.values)), 3).slice(-1)[0], Ce = ($e, He) => /* @__PURE__ */ a("div", { className: $e, children: [
    He && /* @__PURE__ */ e("span", { className: "sd-chart__dlabel", children: He }),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: va.phoneNote(D.num(xe), D.unit, !!ae) }),
    _.map((We, Ke) => {
      const ra = Ie([0, Math.max(1, j - 1)], [4, 352]), Aa = Ie([0, xe], [33, 3]), La = `M${We.values.map((Ia, ps) => `${ra(ps).toFixed(1)} ${Aa(Ia).toFixed(1)}`).join("L")}`;
      return /* @__PURE__ */ a("div", { className: "sd-stackarea__panel", children: [
        /* @__PURE__ */ a("p", { className: "sd-stackarea__pname", children: [
          /* @__PURE__ */ e("span", { children: We.label }),
          /* @__PURE__ */ e("span", { className: "sd-stackarea__prange", children: z ? va.range(D.num(We.values[0]), D.num(We.values[j - 1]), z.per) : `${D.num(We.values[0])} to ${D.num(We.values[j - 1])}` })
        ] }),
        /* @__PURE__ */ a("svg", { width: "356", height: "34", viewBox: "0 0 356 34", role: "img", "aria-label": va.panelAria(We.label, Be(We), D.num(We.values[0]), D.unit, (g == null ? void 0 : g[0]) ?? r[0], D.num(We.values[j - 1]), (g == null ? void 0 : g[j - 1]) ?? r[j - 1]), children: [
          /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 0, x2: 356, y1: 33, y2: 33 }),
          /* @__PURE__ */ e("path", { className: "sd-stackarea__parea", d: `${La}L${ra(j - 1).toFixed(1)} 33L${ra(0).toFixed(1)} 33Z` }),
          /* @__PURE__ */ e("path", { className: F("sd-stackarea__pline", Ke === re && "is-floor", `sd-stackarea__pline--k${Ke}`, $(We) && `sd-ln-${$(We)}`), d: La })
        ] })
      ] }, We.key);
    })
  ] });
  return /* @__PURE__ */ a(
    Qe,
    {
      drawn: B ? { label: t, note: B.anatomy, aside: fe || M ? void 0 : Ce("sd-stackarea__phone is-drawn", B.phoneLabel), sideEnd: B.sideEnd } : void 0,
      tid: K,
      temporal: !0,
      title: t,
      subtitle: l,
      status: o ? void 0 : i,
      statuses: o ? U : void 0,
      example: o ? void 0 : d,
      tags: le,
      source: y,
      showText: Ne ? !1 : C,
      className: F("sd-stackarea", ae && "is-example", I && "sd-stackarea--phone", m),
      controls: T.length > 1 || Ne ? /* @__PURE__ */ a(Me, { children: [
        T.length > 1 && /* @__PURE__ */ e(ze, { label: "Shape", value: u, onChange: ($e) => {
          G($e), c.clear();
        }, options: T }),
        Ne && /* @__PURE__ */ a("div", { className: "sd-seg", role: "group", "aria-label": va.view, children: [
          /* @__PURE__ */ e("span", { className: "sd-seg__label", "aria-hidden": "true", children: va.view }),
          /* @__PURE__ */ a("div", { className: "sd-seg__row", children: [
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", "aria-pressed": !fe, onClick: () => de(!1), children: va.picture }),
            /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn", "aria-pressed": fe, onClick: () => de(!0), children: Ne })
          ] })
        ] })
      ] }) : void 0,
      text: N ?? Le,
      after: /* @__PURE__ */ a(Me, { children: [
        z && !M && /* @__PURE__ */ e("div", { className: "sd-stackarea__chips", role: "group", "aria-label": va.keyLabel, children: _.map(($e, He) => /* @__PURE__ */ a("button", { type: "button", className: "sd-stackarea__chip", "aria-pressed": He === re, onClick: () => J(He), children: [
          /* @__PURE__ */ e("svg", { width: "18", height: "14", viewBox: "0 0 18 14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: F("sd-layer", Ea(Za(He, $e.other)), ae && "sd-layer--example", B && `sd-layer--k${He}`), x: "1", y: "1", width: "16", height: "12", rx: "2" }) }),
          $e.label,
          /* @__PURE__ */ e("small", { children: `${D.num(pe(He))}${Be($e) ? ` ${va.exampleShort}` : ""}` }),
          He === re && u !== "lines" && /* @__PURE__ */ e("span", { className: "sd-stackarea__floor", children: va.onFloor })
        ] }, $e.key)) }),
        z && !M && /* @__PURE__ */ a("div", { className: "sd-stackarea__note", children: [
          /* @__PURE__ */ e("span", { className: "sd-stackarea__disc", "aria-hidden": "true", children: /* @__PURE__ */ e("svg", { width: "16", height: "16", viewBox: "0 0 24 24", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M3 20h18M7 16V9M12 16V5M17 16v-4" }) }) }),
          /* @__PURE__ */ e("p", { children: u === "stack" ? va.noteStack(_[re].label, z.per) : u === "share" ? va.noteShare(D.num(Math.min(...O)), D.num(Math.max(...O)), D.unit, z.per) : va.noteLines(z.per) })
        ] }),
        !z && !M && u !== "lines" && /* @__PURE__ */ e(
          kt,
          {
            label: "Pick a layer to move it to the floor",
            items: _.map(($e, He) => ({ label: $e.label, slot: Za(He, $e.other), kind: "fill", edge: $($e), note: `${D.num(we(He))}${$e.example ? " · example" : o && $($e) ? ` · ${ms[$($e)]}` : ""}${He === re ? " · on the floor" : ""}` })),
            picked: re,
            dimOthers: !1,
            onPick: ($e) => J($e ?? 0)
          }
        ),
        ee && !z && /* @__PURE__ */ a("p", { className: "sd-chart__warn", children: [
          /* @__PURE__ */ e("b", { children: "Share view." }),
          " Each month is drawn at 100%, which hides that the total changes. ",
          ie
        ] }),
        ae && !z && /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: "Example split: the total is real, the split between layers is drawn for the design only, until real counts exist." }),
        !M && !z && /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted", children: [
          "Only the floor layer and the top edge read true against the axis. ",
          _[re].label,
          " sits on the floor now (the rust ruler); every layer above starts where the one below ends, so read its thickness, not its height."
        ] }),
        !M && x && /* @__PURE__ */ e(la, { mode: "panel", id: b, hidden: je || p.spoken, live: !p.spoken, data: te ? null : L, pinned: c.pinned, onClose: c.clear, hint: "Point at a month, or use the arrow keys." })
      ] }),
      children: [
        Ne && fe ? /* @__PURE__ */ e("div", { className: "sd-stackarea__twin", children: N ?? Le }) : M && I ? null : M ? /* @__PURE__ */ a(sa, { plotRef: v, label: t, children: [
          /* @__PURE__ */ a("p", { className: "sd-chart__note", children: [
            "On a narrow screen the stack splits into one panel per layer, all on one scale (0 to ",
            D.words(Math.max(..._.flatMap(($e) => $e.values))),
            "), so every line reads true."
          ] }),
          /* @__PURE__ */ e("ul", { className: "sd-multiples sd-multiples--rows", children: _.map(($e, He) => {
            const We = Math.max(1, ..._.flatMap((La) => La.values)), Ke = P, ra = Ie([0, Math.max(1, j - 1)], [2, Ke - 2]), Aa = Ie([0, We], [46, 4]);
            return /* @__PURE__ */ a("li", { className: "sd-multiples__panel", children: [
              /* @__PURE__ */ a("p", { className: "sd-multiples__name", children: [
                /* @__PURE__ */ e("span", { children: $e.label }),
                /* @__PURE__ */ a("span", { className: "sd-multiples__last", children: [
                  D.num(Math.min(...$e.values)),
                  " to ",
                  D.num(Math.max(...$e.values))
                ] })
              ] }),
              /* @__PURE__ */ a("svg", { width: Ke, height: 50, role: "img", "aria-label": `${$e.label}: ${$e.values.map((La, Ia) => `${r[Ia]} ${D.num(La)}`).join(", ")}`, children: [
                /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 0, x2: Ke, y1: 46, y2: 46 }),
                /* @__PURE__ */ e("path", { className: F("sd-line", Ea(Za(He, $e.other)), $($e) && `sd-ln-${$($e)}`), d: `M${$e.values.map((La, Ia) => `${ra(Ia).toFixed(1)} ${Aa(La).toFixed(1)}`).join("L")}` })
              ] })
            ] }, $e.key);
          }) })
        ] }) : /* @__PURE__ */ e(sa, { plotRef: v, label: t, onKeyDown: Se, describedBy: x ? b : void 0, children: /* @__PURE__ */ a("svg", { className: F(B && "sd-stackarea__dsvg"), width: B ? 654 : P, height: k, role: "img", "aria-label": `${t}. ${ie} Layers from the floor up: ${se.map(($e) => `${_[$e].label} ${D.words(we($e))} in all`).join("; ")}.`, children: [
          /* @__PURE__ */ e(Ds, { id: K }),
          B && /* @__PURE__ */ e("defs", { children: /* @__PURE__ */ a("pattern", { id: `${K}-dh`, width: "6", height: "6", patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)", children: [
            /* @__PURE__ */ e("rect", { className: "sd-stackarea__hx", width: "6", height: "6" }),
            /* @__PURE__ */ e("path", { className: "sd-stackarea__hl", d: "M0 0v6" })
          ] }) }),
          /* @__PURE__ */ e(ka, { chart: "StackedArea", orient: "left", kind: "bar", scale: ue, ticks: X, format: ee ? ($e) => `${$e}%` : D.num, at: f, grid: B ? 518 : ne - f, title: ee ? W ?? ce : ce }),
          u === "lines" ? _.map(($e, He) => /* @__PURE__ */ e("path", { className: F("sd-line", Ea(Za(He, $e.other)), $($e) && `sd-ln-${$($e)}`), d: `M${$e.values.map((We, Ke) => `${H(Ke).toFixed(1)} ${ue(We).toFixed(1)}`).join("L")}` }, $e.key)) : q.map(($e, He) => /* @__PURE__ */ e(
            "path",
            {
              className: F("sd-layer", "sd-anim", Ea(Za($e.li, _[$e.li].other)), He === 0 && "is-floor", ae && "sd-layer--example", B && `sd-layer--k${$e.li}`),
              d: ye($e.lo, $e.hi),
              fill: _[$e.li].other ? `url(#${K}-hatch)` : void 0
            },
            _[$e.li].key
          )),
          B && u !== "lines" && q.map(($e, He) => $e.li === _.length - 1 && He !== 0 ? /* @__PURE__ */ e("path", { className: "sd-stackarea__dhatch", d: ye($e.lo, $e.hi), fill: `url(#${K}-dh)` }, `dh${$e.li}`) : null),
          u !== "lines" && q.map(($e) => $(_[$e.li]) === "reading" ? /* @__PURE__ */ e("path", { className: "sd-layer__hatch", d: ye($e.lo, $e.hi), fill: `url(#${K}-hatch)` }, `h${$e.li}`) : null),
          u !== "lines" && q.map(($e, He) => {
            const We = $(_[$e.li]), Ke = `M${$e.hi.map((ra, Aa) => `${H(Aa).toFixed(1)} ${ue(ra).toFixed(1)}`).join("L")}`;
            return /* @__PURE__ */ a("g", { children: [
              /* @__PURE__ */ e("path", { className: "sd-layeredge__casing", d: Ke }),
              /* @__PURE__ */ e("path", { className: F("sd-layeredge", We && `sd-ln-${We}`, He === 0 && "is-floor"), "data-status": We, d: Ke })
            ] }, `e${$e.li}`);
          }),
          u !== "lines" && /* @__PURE__ */ e("rect", { className: "sd-floorruler", x: f - 7, y: ue(q[0].hi[0]), width: 6, height: Math.max(0, he - ue(q[0].hi[0])), "data-floor": _[re].key }),
          u !== "lines" && /* @__PURE__ */ e("path", { className: "sd-topedge", d: `M${q[q.length - 1].hi.map(($e, He) => `${H(He).toFixed(1)} ${ue($e).toFixed(1)}`).join("L")}` }),
          /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: f, x2: ne, y1: he, y2: he }),
          r.map(($e, He) => /* @__PURE__ */ e("text", { className: "sd-axis__label", x: H(He), y: he + 20, textAnchor: "middle", children: $e }, He)),
          u !== "lines" && q.map(($e, He) => /* @__PURE__ */ e("text", { className: "sd-ink", x: ne + 10, y: V[He], children: z ? _[$e.li].short ?? _[$e.li].label : _[$e.li].label }, He)),
          me !== null && /* @__PURE__ */ e(Ms, { x: H(me), top: w, bottom: he }),
          me !== null && /* @__PURE__ */ e(us, { x: H(me), y: he + 20, text: r[me] }),
          me !== null && /* @__PURE__ */ e(
            Cs,
            {
              flags: qe || je && !Ee,
              bounds: [f, ne],
              points: u === "lines" ? _.map(($e, He) => ({ x: H(me), y: ue($e.values[me]), slot: Za(He, $e.other), flag: D.num($e.values[me]) })) : [{ x: H(me), y: ue(ee ? 100 : O[me]), flag: D.num(O[me]) }]
            }
          ),
          /* @__PURE__ */ e("rect", { className: "sd-hitzone", x: f, y: w, width: Math.max(0, ne - f), height: be, ...Te.zone }),
          je && !qe && Ee && L !== null && me !== null && /* @__PURE__ */ e(Et, { x: H(me), width: P, room: w, from: Re, ...L })
        ] }) }),
        I && !(Ne && fe) && Ce("sd-stackarea__phone")
      ]
    }
  );
}
function pi({ className: s }) {
  return /* @__PURE__ */ a("div", { className: F("sd-stackarea__chipstates", s), children: [
    va.chipStates.map((t, l) => /* @__PURE__ */ e("span", { className: F("sd-stackarea__chip", "sd-stackarea__chipstate", ["", "is-hover", "is-focus", "is-on", "is-off"][l]), "aria-hidden": "true", children: t }, t)),
    /* @__PURE__ */ e("span", { className: "sd-vh", children: va.chipStates.join(", ") })
  ] });
}
function Rn(s) {
  const t = s.map((d) => d.id), l = (d) => {
    const y = d.map((N) => s.find((C) => C.id === N).label);
    return d.length === s.length && d.length > 2 ? `All ${s.length === 3 ? "three" : s.length}` : d.length === 1 ? `${y[0]} only` : y.map((N, C) => C ? N.charAt(0).toLowerCase() + N.slice(1) : N).join(" and ");
  }, i = t.map((d) => [d]);
  return t.length === 3 ? i.push([t[0], t[1]], [t[0], t[2]], [t[1], t[2]], t) : i.push(t), i.map((d) => ({ id: d.join("+"), members: d, name: l(d) }));
}
function _i({ title: s, subtitle: t, sets: l, items: i, example: d = !0, itemPlural: y = "findings", itemSingular: N = "finding", exampleLabel: C, note: h, regionNames: m, listCount: r, listNote: g, readout: _ = "plain", idleNote: Q, layout: Z, aside: ve, below: ae, className: Ne }) {
  (l.length < 2 || l.length > 3) && Ae("Venn", `two or three sets only (got ${l.length}). With four or more, use the list alone.`);
  const Y = l.map((b) => b.id);
  for (const b of i) {
    b.sets.length || Ae("Venn", `"${b.title}" belongs to no set. Every item sits in at least one.`);
    for (const v of b.sets) Y.includes(v) || Ae("Venn", `"${b.title}" names the set "${v}", which is not drawn.`);
    new Set(b.sets).size !== b.sets.length && Ae("Venn", `"${b.title}" names a set twice.`);
  }
  const le = Rn(l).map((b) => m != null && m[b.id] ? { ...b, name: m[b.id] } : b), ce = (b) => Y.filter((v) => b.sets.includes(v)).join("+"), W = (b) => i.filter((v) => ce(v) === b), [z, I] = Pe(null), oe = ia(void 0, "venn"), [x, B] = ma(720), D = B < 560, j = (b) => `${b} ${b === 1 ? N : y}`, re = l.length === 3, J = le[le.length - 1].id, u = z ? le.find((b) => b.id === z) : null, G = d ? " (example)" : "", fe = /* @__PURE__ */ a("div", { className: "sd-venn__readout", "aria-live": "polite", children: [
    _ === "kicker" && /* @__PURE__ */ a(Me, { children: [
      /* @__PURE__ */ e("p", { className: "sd-venn__kicker", children: u ? `${u.name}${d ? ` · ${rs.example}` : ""}` : rs.nothingPicked }),
      /* @__PURE__ */ e("p", { className: "sd-venn__big", children: u ? W(u.id).length ? j(W(u.id).length) : rs.noneYet(y) : rs.regions(le.length) })
    ] }),
    u ? /* @__PURE__ */ a(Me, { children: [
      _ === "plain" && /* @__PURE__ */ a("p", { className: "sd-venn__rtitle", children: [
        u.name,
        ": ",
        j(W(u.id).length),
        G
      ] }),
      u.id === J && /* @__PURE__ */ e("p", { className: "sd-venn__rnote", children: re ? "In all three: broader, not stronger." : "In both: broader, not stronger." }),
      W(u.id).length ? /* @__PURE__ */ e("ul", { className: "sd-venn__items", children: W(u.id).map((b) => /* @__PURE__ */ a("li", { children: [
        /* @__PURE__ */ e("span", { children: b.title }),
        (b.status || b.note) && /* @__PURE__ */ a("span", { className: "sd-venn__meta", children: [
          b.note,
          b.status && /* @__PURE__ */ e(Fe, { kind: b.status })
        ] })
      ] }, b.title)) }) : /* @__PURE__ */ a("p", { className: "sd-venn__rnote", children: [
        "No ",
        d ? "example " : "",
        y,
        " sit here yet. An empty region is shown, not hidden, so a gap reads as a gap."
      ] })
    ] }) : /* @__PURE__ */ e("p", { className: "sd-venn__rnote", children: Q ?? /* @__PURE__ */ a(Me, { children: [
      "Pick a region in the circles, or a row in the list. ",
      j(i.length),
      G,
      " placed across ",
      le.length,
      " regions."
    ] }) })
  ] }), de = /* @__PURE__ */ a("div", { className: "sd-venn__list", children: [
    /* @__PURE__ */ a("p", { className: "sd-venn__ltitle", children: [
      "Where each ",
      N,
      " sits"
    ] }),
    /* @__PURE__ */ e("ul", { children: le.map((b) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ a("button", { type: "button", className: "sd-venn__lrow", "aria-pressed": z === b.id, onClick: () => I(z === b.id ? null : b.id), children: [
      /* @__PURE__ */ e("span", { children: b.name }),
      /* @__PURE__ */ e("span", { className: "sd-venn__lcount", children: r ? r(W(b.id).length) : W(b.id).length })
    ] }) }, b.id)) }),
    g && /* @__PURE__ */ e("p", { className: "sd-venn__lnote", children: g })
  ] }), K = /* @__PURE__ */ a("div", { className: F("sd-venn__pic", re ? "sd-venn__pic--3" : "sd-venn__pic--2"), children: [
    /* @__PURE__ */ e("svg", { className: "sd-venn__rings", viewBox: re ? "0 -24 514 526" : "0 -24 514 344", "aria-hidden": "true", focusable: "false", children: (re ? [[182, 182], [332, 182], [257, 312]] : [[182, 160], [332, 160]]).map(([b, v], P) => /* @__PURE__ */ e("circle", { className: F("sd-venn__ring", (u == null ? void 0 : u.members.includes(Y[P])) && "is-on"), cx: b, cy: v, r: 150 }, P)) }),
    l.map((b, v) => /* @__PURE__ */ e("span", { className: F("sd-venn__name", `sd-venn__name--${v}`), children: b.label }, b.id)),
    le.map((b, v) => {
      const P = W(b.id).length;
      return /* @__PURE__ */ e("button", { type: "button", className: F("sd-venn__rb", `sd-venn__rb--${v}`, P === 0 && "is-empty", b.id === J && "is-all"), "aria-pressed": z === b.id, "aria-label": `${b.name}: ${j(P)}`, "data-region": b.id, onClick: () => I(z === b.id ? null : b.id), children: P }, b.id);
    })
  ] });
  return Z === "drawn" && !D ? /* @__PURE__ */ a("section", { className: F("sd-venn", "sd-venn--drawn", Ne), "aria-labelledby": oe, ref: x, children: [
    /* @__PURE__ */ a("div", { className: "sd-vh", children: [
      /* @__PURE__ */ e("h2", { id: oe, children: s }),
      t && /* @__PURE__ */ e("p", { children: t })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-venn__body", children: [
      /* @__PURE__ */ a("div", { className: "sd-venn__left", children: [
        /* @__PURE__ */ a("div", { className: "sd-venn__card", children: [
          K,
          /* @__PURE__ */ a("div", { className: "sd-venn__cfoot", children: [
            d && /* @__PURE__ */ e("span", { children: /* @__PURE__ */ e(Fe, { kind: "illustrative", children: C }) }),
            /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: h })
          ] })
        ] }),
        ae
      ] }),
      /* @__PURE__ */ a("div", { className: "sd-venn__side", children: [
        fe,
        de,
        ve && /* @__PURE__ */ e("div", { className: "sd-venn__aside", children: ve })
      ] })
    ] })
  ] }) : /* @__PURE__ */ a("section", { className: F("sd-venn", Ne), "aria-labelledby": oe, ref: x, children: [
    /* @__PURE__ */ a("div", { className: "sd-venn__head", children: [
      /* @__PURE__ */ e("h2", { className: "sd-venn__title", id: oe, children: s }),
      t && /* @__PURE__ */ e("p", { className: "sd-chart__sub", children: t }),
      d && /* @__PURE__ */ e("span", { children: /* @__PURE__ */ e(Fe, { kind: "illustrative", children: C }) })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: h ?? /* @__PURE__ */ a(Me, { children: [
      "Circles are drawn equal and are not to scale: they show only which ",
      l.length === 3 ? "aims" : "sets",
      " ",
      Fn(N),
      " touches.",
      d ? " Placements are examples, not agreed." : ""
    ] }) }),
    /* @__PURE__ */ e("div", { className: F("sd-venn__body", D && "is-phone"), children: D ? /* @__PURE__ */ a(Me, { children: [
      de,
      K,
      fe
    ] }) : /* @__PURE__ */ a(Me, { children: [
      K,
      /* @__PURE__ */ a("div", { className: "sd-venn__side", children: [
        fe,
        de
      ] })
    ] }) }),
    ae,
    ve
  ] });
}
const Fn = (s) => /^[aeiou]/i.test(s) ? `an ${s}` : `a ${s}`;
function gi({ count: s = 2, className: t }) {
  const l = [["default", ""], ["hover", "is-hover"], ["pressed", "is-press"], ["focus", "is-focus"], ["selected", "is-sel"], ["empty", "is-empty"]];
  return /* @__PURE__ */ e("div", { className: F("sd-venn__states", t), children: l.map(([i, d]) => /* @__PURE__ */ a("span", { className: "sd-venn__state", children: [
    /* @__PURE__ */ e("span", { className: F("sd-venn__dot", d), "aria-hidden": "true", children: i === "empty" ? 0 : s }),
    rs.states[i]
  ] }, i)) });
}
function os(s, t) {
  return F("sd-bar", s === "fall" && "sd-bar--fall", s === "total" && "sd-bar--total", t && s !== "total" && "sd-bar--example");
}
function xt(s, t, l, i) {
  const d = t.map((y, N) => N === 0 && s === null ? i(y) : `${y < 0 ? "−" : "+"} ${i(Math.abs(y))}`);
  return `${s === null ? "" : `${i(s)} `}${d.join(" ")} = ${i(l)}`;
}
function fi(s) {
  const { title: t, subtitle: l, status: i, example: d, source: y, textEquivalent: N, showText: C, readout: h, className: m, build: r = "up", steps: g, total: _, result: Q, max: Z, layout: ve = "auto", initialPick: ae, textToggle: Ne, twinLead: Y, checkNote: le, showKey: ce = !0, partsTag: W, pickPanel: z, drawn: I, resetKey: oe } = s, x = Lt(), [B, D] = Pe(!1), j = Fa(s), re = !!(d && (r === "up" ? _.status : Q != null && Q.status)), J = d ? re ? " · the parts are examples" : " · example" : "", u = (n) => !!d && !(re && n === "total"), G = (n, V = "rise") => `${j.num(n)}${u(V) ? " (example)" : ""}`, fe = g.length + (r === "up" ? 1 : 2), de = ae === void 0 ? null : ae === "total" ? r === "up" ? fe - 1 : 0 : ae, { tid: K, rid: b, plotRef: v, width: P, pick: A } = ua(fe, h, 640, "chart", de), c = ys(!0);
  es(() => {
    if (c.current) {
      c.current = !1;
      return;
    }
    de !== null ? A.pin(de) : A.clear();
  }, [oe]), Ya("Waterfall", j.unit, g), g.forEach((n) => Xe("Waterfall", n.change, n.label)), Xe("Waterfall", _.value, _.label), r === "from-whole" && !Q && Ae("Waterfall", 'a "from the whole" build needs the result it reaches.');
  const R = g.reduce((n, V) => n + V.change, 0), $ = r === "up" ? _.value : Q.value, U = r === "up" ? R : _.value + R, o = Math.abs(U - $) < 1e-9, se = r === "up" ? xt(null, g.map((n) => n.change), R, j.num) : xt(_.value, g.map((n) => n.change), U, j.num);
  let O = r === "up" ? 0 : _.value;
  const M = [];
  r === "from-whole" && M.push({ label: _.label, short: _.label, from: 0, to: _.value, kind: "total", status: _.status });
  for (const n of g) {
    const V = O + n.change;
    V < 0 && Ae("Waterfall", `the running total falls below zero at "${n.label}". Bars stand on zero.`), M.push({ label: n.label, short: n.short ?? n.label, from: O, to: V, kind: n.change < 0 ? "fall" : "rise", change: n.change, status: n.status, note: n.note }), O = V;
  }
  r === "up" ? M.push({ label: _.label, short: _.short ?? _.label, from: 0, to: _.value, kind: "total", status: _.status, note: _.note }) : M.push({ label: Q.label, short: Q.label, from: 0, to: Q.value, kind: "total", status: Q.status });
  const ee = r === "up" ? _.status : Q == null ? void 0 : Q.status, ge = d && ee ? /* @__PURE__ */ a(Me, { children: [
    /* @__PURE__ */ e(Fe, { kind: ee, children: `${r === "up" ? "Total" : "What is left"} · ${ms[ee]}` }),
    /* @__PURE__ */ e(Fe, { kind: "illustrative", children: W ?? `Parts · ${ms.illustrative}` })
  ] }) : void 0;
  if (!o) {
    const n = $ - U;
    return /* @__PURE__ */ a(Qe, { tid: K, title: t, subtitle: l, status: i, tags: ge, example: d, source: y, showText: !1, text: null, className: F("sd-waterfall", m), children: [
      /* @__PURE__ */ a("p", { className: "sd-chart__check sd-chart__check--error", role: "alert", children: [
        /* @__PURE__ */ e("b", { children: "Check failed" }),
        " · parts add to ",
        j.num(U),
        ", ",
        j.num(Math.abs(n)),
        " ",
        n > 0 ? "short of" : "over",
        " the ",
        r === "up" ? "total" : "result",
        " (",
        j.words($),
        "). Not drawn until fixed."
      ] }),
      /* @__PURE__ */ e("div", { ref: v })
    ] });
  }
  const X = Math.max(...M.map((n) => Math.max(n.from, n.to))), _e = Ua(0, Z, X, 4), E = Z ?? _e[_e.length - 1];
  X > E && Ae("Waterfall", `a running total (${X}) is above the top of the scale (${E}).`);
  const f = ve === "rows" || P < (ve === "columns" ? 440 : 560), ne = (n) => ({
    value: n.kind === "total" ? j.words(n.to) : `${n.change < 0 ? "−" : "+"}${j.words(Math.abs(n.change))}`,
    label: n.kind === "total" ? n.label : `${n.label}: running total ${j.num(n.from)} → ${j.num(n.to)}`,
    status: n.kind === "total" && n.status ? n.status : d ? "illustrative" : n.status ?? i,
    extra: n.note
  }), w = A.active === null ? null : M[A.active] ?? null, be = A.active, he = z && w && be !== null ? /* @__PURE__ */ a("div", { className: "sd-waterfall__panel", id: b, "aria-live": "polite", children: [
    /* @__PURE__ */ e("span", { className: "sd-waterfall__plab", children: Oa.pickedStep }),
    /* @__PURE__ */ a("p", { className: "sd-waterfall__phead", children: [
      /* @__PURE__ */ e("span", { className: "sd-waterfall__pamt", children: w.kind === "total" ? j.num(w.to) : `${w.change < 0 ? "−" : "+"}${j.num(Math.abs(w.change))}` }),
      /* @__PURE__ */ e("span", { children: w.label })
    ] }),
    /* @__PURE__ */ e("p", { className: "sd-waterfall__ptext", children: w.kind === "total" ? `${w.note ? `${w.note} ` : ""}${Oa.totalPick}` : w.change < 0 ? Oa.stepDown(j.num(w.from), j.num(w.to)) : Oa.stepUp(j.num(w.from), j.num(w.to), be + 1, M.length - 1) }),
    /* @__PURE__ */ e("span", { children: w.kind === "total" && w.status ? /* @__PURE__ */ e(Fe, { kind: w.status }) : d ? /* @__PURE__ */ e(Fe, { kind: "illustrative", children: Oa.stepsTag }) : w.status ? /* @__PURE__ */ e(Fe, { kind: w.status }) : null })
  ] }) : null, k = (n) => n.kind === "total" ? j.num(n.to) : `${n.change < 0 ? "−" : "+"}${j.num(Math.abs(n.change))}`, H = `${t}. ${M.map((n) => `${n.label} ${k(n)}`).join(", ")}. Check: ${se}.${d ? " Example figures." : ""}`;
  let ue;
  if (f) {
    const we = Ie([0, E], [2, P - 70]), ke = M.length * 50 + 4, Te = ke + 30;
    ue = /* @__PURE__ */ a("svg", { width: P, height: Te, role: "img", "aria-label": H, children: [
      M.map((p, me) => {
        const te = me * 50, Se = A.active === me, qe = Math.min(p.from, p.to), L = Math.max(p.from, p.to);
        return /* @__PURE__ */ a("g", { ...na(A, me), children: [
          /* @__PURE__ */ e("rect", { className: F("sd-rowhit", Se && "is-active"), x: 0, y: te, width: P, height: 50, rx: "4" }),
          /* @__PURE__ */ e("text", { className: "sd-name", x: 2, y: te + 15, children: p.short }),
          /* @__PURE__ */ e("rect", { className: os(p.kind, d), x: we(qe), y: te + 20 + 2, width: Math.max(1.5, we(L) - we(qe)), height: 22 }),
          /* @__PURE__ */ e("text", { className: "sd-value", x: we(L) + 8, y: te + 20 + 18, children: k(p) }),
          u(p.kind) && /* @__PURE__ */ e("text", { className: "sd-axis__label", x: P - 2, y: te + 15, textAnchor: "end", children: "example" })
        ] }, me);
      }),
      /* @__PURE__ */ e(ka, { chart: "Waterfall", orient: "bottom", kind: "bar", scale: we, ticks: Ua(0, E, E, 3), format: j.num, at: ke })
    ] });
  } else if (I && x !== "phone") {
    const we = (me) => 270 - me * 250 / E, ke = 584 / M.length, Te = Math.min(80, Math.round(ke * 0.6)), p = (me) => 60 + me * ke + (ke - Te) / 2;
    ue = /* @__PURE__ */ a("svg", { className: "sd-waterfall__dsvg", width: 654, height: 300, viewBox: "0 0 654 300", role: "img", "aria-label": H, children: [
      /* @__PURE__ */ e(Ds, { id: K }),
      _e.map((me) => /* @__PURE__ */ a("g", { children: [
        /* @__PURE__ */ e("line", { className: "sd-axis__grid", x1: 56, x2: 644, y1: we(me), y2: we(me) }),
        /* @__PURE__ */ e("text", { className: "sd-axis__label", x: 50, y: we(me) + 4, textAnchor: "end", children: j.num(me) })
      ] }, me)),
      M.slice(0, -1).map((me, te) => /* @__PURE__ */ e("line", { className: "sd-waterfall__link", x1: p(te) + Te, x2: p(te + 1), y1: we(me.to), y2: we(me.to) }, `l${te}`)),
      M.map((me, te) => {
        const Se = A.active === te, qe = Math.min(me.from, me.to), L = Math.max(me.from, me.to), Oe = p(te) + Te / 2, Re = me.kind === "fall", Ee = Re ? we(qe) + 18 : we(L) - 24;
        return /* @__PURE__ */ a("g", { ...na(A, te), children: [
          /* @__PURE__ */ e("rect", { className: "sd-hit", x: p(te) - 4, y: 20, width: Te + 8, height: 250 }),
          /* @__PURE__ */ e("rect", { className: F("sd-waterfall__dbar", me.kind === "total" && "is-total", Re && "is-fall", Se && "is-picked"), x: p(te), y: we(L), width: Te, height: Math.max(1.5, we(qe) - we(L)), rx: 2, fill: Re && !Se ? `url(#${K}-hatch)` : void 0 }),
          /* @__PURE__ */ e("text", { className: F("sd-waterfall__dval", Se && "is-picked"), x: Oe, y: Re ? we(qe) + 36 : we(L) - 6, textAnchor: "middle", children: k(me) }),
          me.kind !== "total" && /* @__PURE__ */ e("path", { className: "sd-waterfall__caret", d: Re ? `M${Oe - 4} ${Ee - 4}L${Oe} ${Ee}L${Oe + 4} ${Ee - 4}` : `M${Oe - 4} ${Ee + 4}L${Oe} ${Ee}L${Oe + 4} ${Ee + 4}` }),
          /* @__PURE__ */ e("text", { className: "sd-axis__label", x: Oe, y: 290, textAnchor: "middle", children: me.short })
        ] }, te);
      }),
      /* @__PURE__ */ e("line", { className: "sd-axis__line sd-waterfall__base", x1: 56, x2: 644, y1: 270, y2: 270 })
    ] });
  } else {
    const Te = 304 + (d ? 18 : 0), p = Ie([0, E], [256, 26]), me = (P - 46 - 8) / M.length, te = Math.min(72, me * 0.62);
    ue = /* @__PURE__ */ a("svg", { width: P, height: Te, role: "img", "aria-label": H, children: [
      /* @__PURE__ */ e(ka, { chart: "Waterfall", orient: "left", kind: "bar", scale: p, ticks: _e, format: j.num, at: 46, grid: P - 46 - 8 }),
      /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 46, x2: P - 8, y1: 256, y2: 256 }),
      M.map((Se, qe) => {
        const L = 46 + me * (qe + 0.5), Oe = Math.min(Se.from, Se.to), Re = Math.max(Se.from, Se.to), Ee = A.active === qe, je = M[qe + 1];
        return /* @__PURE__ */ a("g", { ...na(A, qe), children: [
          /* @__PURE__ */ e("rect", { className: F("sd-hit", Ee && "is-active"), x: L - me / 2 + 2, y: 26, width: me - 4, height: 230 }),
          /* @__PURE__ */ e(
            "rect",
            {
              className: F(os(Se.kind, d), "sd-anim", Ee && "sd-bar--picked"),
              x: L - te / 2,
              y: p(Re),
              width: te,
              height: Math.max(1.5, p(Oe) - p(Re)),
              "data-from": Se.from,
              "data-to": Se.to
            }
          ),
          je && je.kind !== "total" && /* @__PURE__ */ e("line", { className: "sd-connector", x1: L + te / 2, x2: L + me - te / 2, y1: p(Se.to), y2: p(Se.to) }),
          je && je.kind === "total" && r === "up" && /* @__PURE__ */ e("line", { className: "sd-connector", x1: L + te / 2, x2: L + me - te / 2, y1: p(Se.to), y2: p(Se.to) }),
          /* @__PURE__ */ e("text", { className: "sd-value", x: L, y: p(Re) - 7, textAnchor: "middle", children: k(Se) }),
          /* @__PURE__ */ e("text", { className: "sd-axis__label", x: L, y: 276, textAnchor: "middle", children: Se.short.length * 7 > me ? `${Se.short.slice(0, Math.max(3, Math.floor(me / 7) - 1))}…` : Se.short }),
          u(Se.kind) && /* @__PURE__ */ e("text", { className: "sd-axis__label", x: L, y: 294, textAnchor: "middle", children: "example" })
        ] }, qe);
      })
    ] });
  }
  const S = I && x !== "phone" && !f ? I : void 0, q = S ? /* @__PURE__ */ a("div", { className: "sd-waterfall__phone", children: [
    /* @__PURE__ */ e("span", { className: "sd-chart__dlabel", children: S.phone.label }),
    /* @__PURE__ */ e("p", { className: "sd-chart__note sd-chart__note--muted", children: S.phone.hint }),
    M.map((n, V) => {
      const we = Math.min(n.from, n.to), ke = Math.max(n.from, n.to);
      return /* @__PURE__ */ a("div", { className: "sd-waterfall__prow", children: [
        /* @__PURE__ */ e("span", { children: n.short }),
        /* @__PURE__ */ a("svg", { width: "200", height: "18", viewBox: "0 0 200 18", focusable: "false", children: [
          /* @__PURE__ */ e("line", { className: "sd-axis__line", x1: 0, x2: 0, y1: 0, y2: 18 }),
          /* @__PURE__ */ e("rect", { className: F("sd-waterfall__dbar", n.kind === "total" && "is-total", n.kind === "fall" && "is-pfall", A.active === V && "is-picked"), x: we * 200 / E, y: 2, width: Math.max(1.5, (ke - we) * 200 / E), height: 14, rx: 2 })
        ] }),
        /* @__PURE__ */ e("span", { className: "sd-waterfall__pval", children: n.kind === "total" ? j.num(n.to) : k(n) })
      ] }, V);
    }),
    /* @__PURE__ */ a("p", { className: "sd-chart__note sd-chart__note--muted sd-waterfall__pfoot", children: [
      "Check: the parts add to ",
      j.num(U),
      ", the total."
    ] })
  ] }) : null, ye = /* @__PURE__ */ e(
    Qe,
    {
      drawn: S ? { label: t, note: S.note, barStart: S.barStart, side: he, aside: B ? void 0 : q, sideEnd: S.sideEnd } : void 0,
      tid: K,
      title: t,
      subtitle: l,
      status: i,
      tags: ge,
      example: d,
      source: y,
      showText: Ne ? !1 : C,
      className: F("sd-waterfall", !f && "sd-waterfall--columns", m),
      controls: Ne ? /* @__PURE__ */ a("div", { className: "sd-waterfall__views", role: "group", "aria-label": Oa.viewGroup, children: [
        /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": !B, onClick: () => D(!1), children: Oa.picture }),
        /* @__PURE__ */ e("button", { type: "button", className: "sd-seg__btn sd-toggle", "aria-pressed": B, onClick: () => D(!0), children: Oa.textView })
      ] }) : void 0,
      text: N ?? /* @__PURE__ */ e(
        aa,
        {
          caption: `Check: ${se}${J}`,
          columns: ["Step", "Change", "Running total"],
          rows: M.map((n) => [n.label, n.kind === "total" ? r === "from-whole" && n === M[0] ? "the whole" : "total" : `${n.change < 0 ? "−" : "+"}${G(Math.abs(n.change))}`, G(n.to, n.kind === "total" ? "total" : "rise")])
        }
      ),
      after: /* @__PURE__ */ a(Me, { children: [
        !f && /* @__PURE__ */ e("ul", { className: "sd-waterfall__steps", "aria-label": "Steps", children: M.map((n, V) => /* @__PURE__ */ e("li", { children: /* @__PURE__ */ a("button", { type: "button", className: "sd-waterfall__step", "aria-pressed": A.active === V, onClick: () => A.pin(V), children: [
          /* @__PURE__ */ e("span", { children: n.short }),
          n.kind !== "total" && /* @__PURE__ */ e("span", { className: "sd-waterfall__stepval", children: k(n) })
        ] }) }, V)) }),
        le ? /* @__PURE__ */ a("p", { className: F("sd-chart__check", S && "sd-waterfall__dcheck"), role: "status", children: [
          S && /* @__PURE__ */ e("span", { className: "sd-boxplot__disc sd-waterfall__eq", "aria-hidden": "true", children: /* @__PURE__ */ e("svg", { width: "16", height: "16", viewBox: "0 0 24 24", fill: "none", focusable: "false", children: /* @__PURE__ */ e("path", { d: "M5 9h14M5 15h14" }) }) }),
          /* @__PURE__ */ a("span", { children: [
            /* @__PURE__ */ e("b", { children: Oa.check }),
            " ",
            se,
            ". ",
            le
          ] })
        ] }) : /* @__PURE__ */ a("p", { className: "sd-chart__check", children: [
          "Check: ",
          se,
          d ? re ? " (the parts are examples)" : " (every figure is an example)" : "",
          ". ",
          r === "up" ? "The parts add up to the total." : "The whole, less what was removed, gives what is left."
        ] }),
        ce && /* @__PURE__ */ a("ul", { className: "sd-ckey__list", "aria-label": "Key", children: [
          g.some((n) => n.change >= 0) && /* @__PURE__ */ a("li", { className: "sd-ckey__item", children: [
            /* @__PURE__ */ e("svg", { width: "22", height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: os("rise", d), "data-kind": "rise", x: "1", y: "1", width: "20", height: "12" }) }),
            d ? "Adds (+), dotted: example" : "Adds (+)"
          ] }),
          g.some((n) => n.change < 0) && /* @__PURE__ */ a("li", { className: "sd-ckey__item", children: [
            /* @__PURE__ */ e("svg", { width: "22", height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: os("fall", d), "data-kind": "fall", x: "1", y: "1", width: "20", height: "12" }) }),
            "Removes (−), dashed"
          ] }),
          /* @__PURE__ */ a("li", { className: "sd-ckey__item", children: [
            /* @__PURE__ */ e("svg", { width: "22", height: "14", "aria-hidden": "true", focusable: "false", children: /* @__PURE__ */ e("rect", { className: os("total", d), "data-kind": "total", x: "1", y: "1", width: "20", height: "12" }) }),
            r === "up" ? "Total, on the right" : "The whole, on the left, and what is left"
          ] })
        ] }),
        z ? S ? null : he : /* @__PURE__ */ e(la, { mode: "panel", id: b, data: w ? ne(w) : null, pinned: A.pinned, onClose: A.clear, hint: f ? "Pick a step to read it." : "Pick a step to see how it adds to the total." })
      ] }),
      children: Ne && B ? /* @__PURE__ */ a("div", { className: "sd-waterfall__twin", children: [
        Y && /* @__PURE__ */ e("p", { className: "sd-waterfall__lead", children: Y }),
        /* @__PURE__ */ a("table", { className: "sd-waterfall__table", children: [
          /* @__PURE__ */ e("thead", { children: /* @__PURE__ */ a("tr", { children: [
            /* @__PURE__ */ e("th", { scope: "col", children: "Step" }),
            /* @__PURE__ */ e("th", { scope: "col", children: "Change" }),
            /* @__PURE__ */ e("th", { scope: "col", children: "Running total" })
          ] }) }),
          /* @__PURE__ */ e("tbody", { children: M.map((n, V) => /* @__PURE__ */ a("tr", { children: [
            /* @__PURE__ */ e("td", { children: n.label }),
            /* @__PURE__ */ e("td", { children: n.kind === "total" ? Oa.equalsTotal : k(n) }),
            /* @__PURE__ */ e("td", { children: j.num(n.to) })
          ] }, V)) })
        ] })
      ] }) : /* @__PURE__ */ e(sa, { plotRef: v, label: t, onKeyDown: A.onKeyDown, describedBy: b, children: ue })
    }
  );
  return I && !S ? /* @__PURE__ */ a(Me, { children: [
    I.barStart,
    ye,
    I.sideEnd
  ] }) : ye;
}
const Nt = ["concept", "paper", "project", "trend", "company", "opportunity"], Es = { concept: "node", paper: "document", project: "flow", trend: "pulse", company: "layers", opportunity: "proposal" }, Wn = {
  concept: "M-22 0a22 22 0 1 0 44 0a22 22 0 1 0-44 0z",
  paper: "M-17 -22H9L17 -14V22H-17z",
  project: "M-14 -20H14Q20 -20 20 -14V14Q20 20 14 20H-14Q-20 20 -20 14V-14Q-20 -20 -14 -20z",
  trend: "M-16 -18H16A18 18 0 0 1 16 18H-16A18 18 0 0 1 -16 -18z",
  company: "M23 0L11.5 20H-11.5L-23 0L-11.5 -20H11.5z",
  opportunity: "M0 -26L26 0L0 26L-26 0z"
}, In = { public: "public", reading: "reading", proposal: "proposal" }, wt = { public: "Public evidence", reading: "Our reading", proposal: "Our proposal" }, Hs = (s) => ta.types[s][0];
function Dn(s) {
  const t = [];
  let l = "", i = 0;
  for (const d of Wn[s.type].match(/[A-Za-z]|-?\d+(?:\.\d+)?/g) ?? []) {
    if (/[A-Za-z]/.test(d)) {
      l = d, i = 0, t.push(d);
      continue;
    }
    const y = parseFloat(d);
    if (l === l.toLowerCase()) t.push(y);
    else if (l === "H") t.push(y + s.x);
    else if (l === "V") t.push(y + s.y);
    else if (l === "A") {
      const N = i % 7;
      t.push(N === 5 ? y + s.x : N === 6 ? y + s.y : y), i++;
    } else
      t.push(i % 2 === 0 ? y + s.x : y + s.y), i++;
  }
  return t.join(" ");
}
function bi({ nodes: s, edges: t, width: l = 760, height: i = 524, defaultSelected: d = "", besideKey: y, beside: N }) {
  const [C, h] = Pe({}), [m, r] = Pe(d), [g, _] = Pe("graph"), Q = ia(), Z = Object.fromEntries(s.map((u) => [u.id, u])), ve = (u) => !C[u.type], ae = s.filter(ve), Ne = t.filter((u) => Z[u.from] && Z[u.to] && ve(Z[u.from]) && ve(Z[u.to])), Y = m && Z[m] && ve(Z[m]) ? m : "", le = (u) => Ne.filter((G) => G.from === u || G.to === u), ce = new Set(le(Y).flatMap((u) => [u.from, u.to])), W = (u) => {
    const G = Z[u.from], fe = Z[u.to], de = fe.x - G.x, K = fe.y - G.y, b = Math.hypot(de, K) || 1;
    return { x1: G.x + de / b * 28, y1: G.y + K / b * 28, x2: fe.x - de / b * 31, y2: fe.y - K / b * 31 };
  }, z = (u) => `${Z[u.from].label} → ${Z[u.to].label}`, I = (u) => r(m === u ? "" : u), oe = (u) => (G) => {
    (G.key === "Enter" || G.key === " ") && (G.preventDefault(), I(u));
  }, x = Y ? Z[Y] : void 0, B = Y ? le(Y) : [], D = Nt.flatMap((u) => ae.filter((G) => G.type === u)), j = (u) => Nt.map((G) => /* @__PURE__ */ a("button", { type: "button", className: "sd-xg__chip", "aria-pressed": !C[G], onClick: () => h({ ...C, [G]: !C[G] }), children: [
    /* @__PURE__ */ e(ga, { name: Es[G] }),
    ta.types[G][1],
    u && /* @__PURE__ */ a(Me, { children: [
      " ",
      /* @__PURE__ */ e("span", { className: "sd-xg__cn", children: s.filter((fe) => fe.type === G).length })
    ] })
  ] }, G)), re = D.map((u) => /* @__PURE__ */ a("button", { type: "button", className: "sd-xg__lb", "aria-pressed": u.id === Y, onClick: () => I(u.id), children: [
    /* @__PURE__ */ e(ga, { name: Es[u.type] }),
    u.label,
    " ",
    /* @__PURE__ */ a("span", { className: "sd-xg__meta", children: [
      "· ",
      Hs(u.type)
    ] })
  ] }, u.id)), J = (u) => /* @__PURE__ */ a("section", { className: "sd-xg__ro", "aria-live": "polite", "aria-labelledby": u ? `${Q}-ro` : void 0, children: [
    /* @__PURE__ */ e("span", { className: "sd-xg__rk", children: x ? ta.kicker(Hs(x.type), B.length) : ta.nonePicked }),
    u ? /* @__PURE__ */ e("h2", { className: "sd-xg__rh", id: `${Q}-ro`, children: x ? x.label : ta.pickHint }) : /* @__PURE__ */ e("span", { className: "sd-xg__rh sd-xg__rh--s", children: x ? x.label : ta.pickHint }),
    u && x && /* @__PURE__ */ e("span", { className: "sd-xg__rt", children: x.about }),
    /* @__PURE__ */ e("ul", { className: "sd-xg__rl", children: B.map((G) => /* @__PURE__ */ a("li", { children: [
      /* @__PURE__ */ e("span", { className: "sd-xg__rw", children: z(G) }),
      u && /* @__PURE__ */ e("span", { className: "sd-xg__rt", children: G.label }),
      /* @__PURE__ */ e("span", { className: "sd-xg__rm", children: `${G.evidence} · ${wt[G.tag]} · ${G.source}` })
    ] }, z(G))) })
  ] });
  return /* @__PURE__ */ a("div", { className: "sd-xg", children: [
    /* @__PURE__ */ a("div", { className: "sd-xg__bar", children: [
      /* @__PURE__ */ e("div", { className: "sd-xg__chips", role: "group", "aria-label": ta.showTypes, children: j(!0) }),
      /* @__PURE__ */ a("div", { className: "sd-xg__seg", role: "group", "aria-label": ta.view, children: [
        /* @__PURE__ */ e("button", { type: "button", "aria-pressed": g === "graph", onClick: () => _("graph"), children: ta.graph }),
        /* @__PURE__ */ e("button", { type: "button", "aria-pressed": g === "list", onClick: () => _("list"), children: ta.list })
      ] }),
      /* @__PURE__ */ e("p", { className: "sd-xg__status", role: "status", children: ta.shown(ae.length, s.length, Ne.length, t.length) })
    ] }),
    /* @__PURE__ */ a("div", { className: F("sd-xg__wide", N && "sd-xg__wide--3"), children: [
      /* @__PURE__ */ a("div", { className: "sd-xg__left", children: [
        N && /* @__PURE__ */ e("span", { className: "sd-board__label", children: N.desktop }),
        /* @__PURE__ */ e("div", { className: "sd-xg__card", children: ae.length === 0 ? /* @__PURE__ */ a("div", { className: "sd-xg__empty", children: [
          /* @__PURE__ */ a("svg", { width: "120", height: "80", viewBox: "0 0 120 80", "aria-hidden": "true", children: [
            /* @__PURE__ */ e("path", { className: "sd-xg__is", d: "M60 30 L110 55 L60 80 L10 55 Z" }),
            /* @__PURE__ */ e("path", { className: "sd-xg__il", d: "M14 45 L60 68 L60 76 L14 53 Z" }),
            /* @__PURE__ */ e("path", { className: "sd-xg__ir", d: "M106 45 L60 68 L60 76 L106 53 Z" }),
            /* @__PURE__ */ e("path", { className: "sd-xg__it", d: "M60 22 L106 45 L60 68 L14 45 Z" })
          ] }),
          /* @__PURE__ */ e("p", { className: "sd-xg__et", children: ta.empty }),
          /* @__PURE__ */ e("button", { type: "button", className: "sd-xg__all", onClick: () => h({}), children: ta.showAll })
        ] }) : g === "graph" ? /* @__PURE__ */ a("svg", { className: "sd-xg__svg", width: l, height: i, viewBox: `0 0 ${l} ${i}`, role: "group", "aria-label": ta.graphLabel(ae.length, Ne.length), children: [
          /* @__PURE__ */ e("defs", { children: ["public", "reading", "proposal"].map((u) => /* @__PURE__ */ e("marker", { id: `${Q}-${u}`, viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "7", markerHeight: "7", orient: "auto-start-reverse", children: /* @__PURE__ */ e("path", { className: `sd-xg__mk sd-xg__mk--${u}`, d: "M0 0L10 5L0 10z" }) }, u)) }),
          Ne.map((u) => {
            const G = W(u), fe = !!Y && (u.from === Y || u.to === Y);
            return /* @__PURE__ */ e("path", { className: F("sd-xg__e", `sd-xg__e--${u.tag}`, fe && "sd-xg__e--on", Y && !fe && "sd-xg__e--fade"), d: `M${G.x1.toFixed(1)} ${G.y1.toFixed(1)} L${G.x2.toFixed(1)} ${G.y2.toFixed(1)}`, markerEnd: `url(#${Q}-${u.tag})` }, z(u));
          }),
          B.map((u) => {
            const G = W(u), fe = (G.x1 + G.x2) / 2, de = (G.y1 + G.y2) / 2, K = u.evidence.length * 7 + 16;
            return /* @__PURE__ */ a("g", { className: `sd-xg__pill sd-xg__pill--${u.tag}`, children: [
              /* @__PURE__ */ e("rect", { x: fe - K / 2, y: de - 10, width: K, height: "20", rx: "10" }),
              /* @__PURE__ */ e("text", { x: fe, y: de + 4.5, textAnchor: "middle", children: u.evidence })
            ] }, `l${z(u)}`);
          }),
          ae.map((u) => {
            const G = u.id === Y, fe = !!Y && !G && !ce.has(u.id), de = u.labelAt === "right" ? u.x + 28 : u.x, K = u.labelAt === "above" ? u.y - 26 : u.labelAt === "right" ? u.y + 36 : u.y + 40;
            return /* @__PURE__ */ a("g", { className: F("sd-xg__n", `sd-xg__n--${u.type}`, G && "sd-xg__n--on", fe && "sd-xg__n--fade"), role: "button", tabIndex: 0, "aria-pressed": G, "aria-label": ta.nodeLabel(u.label, Hs(u.type), le(u.id).length), onClick: () => I(u.id), onKeyDown: oe(u.id), children: [
              /* @__PURE__ */ e("path", { className: "sd-xg__shape", d: Dn(u) }),
              /* @__PURE__ */ e("svg", { x: u.x - 9, y: u.y - 9, width: "18", height: "18", overflow: "visible", children: /* @__PURE__ */ e(ga, { name: Es[u.type], size: 18 }) }),
              /* @__PURE__ */ e("text", { className: "sd-xg__nl", x: de, y: K, textAnchor: u.labelAt === "right" ? "start" : "middle", children: u.label })
            ] }, u.id);
          })
        ] }) : /* @__PURE__ */ e("div", { className: "sd-xg__list", role: "list", "aria-label": ta.listLabel, children: D.map((u, G) => /* @__PURE__ */ a("div", { role: "listitem", children: [
          re[G],
          /* @__PURE__ */ e("ul", { className: "sd-xg__lw", children: le(u.id).map((fe) => /* @__PURE__ */ e("li", { children: `${z(fe)} · ${fe.evidence} · ${wt[fe.tag]}` }, z(fe))) })
        ] }, u.id)) }) }),
        /* @__PURE__ */ a("div", { className: "sd-xg__under", children: [
          /* @__PURE__ */ a("section", { className: "sd-xg__key", "aria-labelledby": `${Q}-k`, children: [
            /* @__PURE__ */ e("h3", { className: "sd-xg__h3", id: `${Q}-k`, children: ta.key }),
            /* @__PURE__ */ e("div", { className: "sd-xg__ky", children: ["public", "reading", "proposal"].map((u) => /* @__PURE__ */ a("span", { className: "sd-xg__kr", children: [
              /* @__PURE__ */ e("svg", { width: "34", height: "14", "aria-hidden": "true", children: /* @__PURE__ */ e("path", { className: `sd-xg__e sd-xg__e--${u}`, d: "M2 7H30" }) }),
              /* @__PURE__ */ a("span", { children: [
                /* @__PURE__ */ e(Fe, { kind: In[u] }),
                " ",
                u === "public" ? ta.keyPublic : u === "reading" ? ta.keyReading : ta.keyProposal
              ] })
            ] }, u)) }),
            /* @__PURE__ */ e("p", { className: "sd-xg__p", children: ta.evidenceLine })
          ] }),
          y
        ] })
      ] }),
      N ? /* @__PURE__ */ a("div", { className: "sd-xg__mid", children: [
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: N.picked }),
        J(!0)
      ] }) : J(!0),
      N && /* @__PURE__ */ a("div", { className: "sd-xg__drawn", "aria-hidden": "true", ref: (u) => u == null ? void 0 : u.setAttribute("inert", ""), children: [
        /* @__PURE__ */ e("span", { className: "sd-board__label", children: N.phone }),
        /* @__PURE__ */ a("div", { className: "sd-xg__ph", children: [
          /* @__PURE__ */ e("div", { className: "sd-xg__chips", children: j(!1) }),
          J(!1),
          /* @__PURE__ */ e("div", { className: "sd-xg__plist", children: re })
        ] })
      ] })
    ] }),
    /* @__PURE__ */ a("div", { className: "sd-xg__phone", children: [
      /* @__PURE__ */ e("div", { className: "sd-xg__chips", role: "group", "aria-label": ta.showTypes, children: j(!1) }),
      J(!1),
      /* @__PURE__ */ e("div", { className: "sd-xg__plist", children: re })
    ] })
  ] });
}
export {
  $l as $,
  ti as A,
  Vl as B,
  ta as C,
  Xl as D,
  Pl as E,
  Il as F,
  ii as G,
  is as H,
  si as I,
  oi as J,
  ri as K,
  Al as L,
  Bl as M,
  di as N,
  ci as O,
  En as P,
  Cn as Q,
  Ml as R,
  Ms as S,
  hi as T,
  Bn as U,
  mi as V,
  nn as W,
  Et as X,
  Fl as Y,
  _t as Z,
  Tl as _,
  Ks as a,
  gl as a$,
  yl as a0,
  kl as a1,
  Rs as a2,
  pi as a3,
  ui as a4,
  El as a5,
  ql as a6,
  ni as a7,
  zl as a8,
  _i as a9,
  vn as aA,
  $n as aB,
  tt as aC,
  bs as aD,
  Us as aE,
  ft as aF,
  ct as aG,
  wn as aH,
  yn as aI,
  an as aJ,
  Rn as aK,
  ol as aL,
  dl as aM,
  _l as aN,
  pl as aO,
  ja as aP,
  Pa as aQ,
  rs as aR,
  il as aS,
  rl as aT,
  hl as aU,
  cl as aV,
  fl as aW,
  Nl as aX,
  vl as aY,
  ul as aZ,
  bl as a_,
  gi as aa,
  fi as ab,
  hn as ac,
  xn as ad,
  bn as ae,
  nt as af,
  On as ag,
  Ps as ah,
  Va as ai,
  kn as aj,
  ht as ak,
  qa as al,
  Rt as am,
  bt as an,
  Tn as ao,
  Sn as ap,
  on as aq,
  lt as ar,
  fn as as,
  Gs as at,
  tn as au,
  dn as av,
  dt as aw,
  Ws as ax,
  $s as ay,
  st as az,
  ks as b,
  wl as b0,
  xl as b1,
  ml as b2,
  Vs as c,
  us as d,
  Cs as e,
  jl as f,
  Ol as g,
  Kl as h,
  Ul as i,
  Wl as j,
  Ll as k,
  Cl as l,
  Sl as m,
  Yl as n,
  Gl as o,
  bi as p,
  Zl as q,
  Ql as r,
  Jl as s,
  Dl as t,
  js as u,
  Hl as v,
  ei as w,
  ai as x,
  Rl as y,
  li as z
};
//# sourceMappingURL=ConnectionGraph-CA11u_cI.js.map
