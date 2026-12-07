const s = {
  key: "Key",
  oneSource: "1 source",
  threeSources: "3 sources",
  toExample: "to an example source",
  trail: "trail",
  foldColon: (e, o) => `${o ? "Fold" : "Unfold"} the sources of: ${e}`,
  states: { hover: "Hover", focus: "Focus", picked: "Picked", onTrail: "On trail" }
}, r = {
  causes: (e) => `${e} causes`,
  folded: (e) => `${e} folded`,
  spine: "spine",
  states: { open: "Open", hover: "Hover", focus: "Focus", folded: "Folded" }
}, a = {
  kinds: { service: "Service", store: "Store", external: "External source", person: "Person or role", boundary: "Boundary" },
  keyText: { service: "Does work. Rounded box.", store: "Keeps things. Cylinder.", external: "Not ours. Dashed page, corner folded.", person: "A role, never a name. Pill.", boundary: "What we run. Long dashes." },
  keyLabel: "Key: five shapes",
  insideBoundary: " · inside the boundary",
  trust: "Trust boundaries",
  from: (e) => `From ${e}`,
  to: (e) => `To ${e}`,
  flowsIn: "Flows in",
  flowsOut: "Flows out",
  nothingIn: "Nothing flows in.",
  nothingOut: "Nothing flows out.",
  everyBlock: "Every block",
  blockLabel: (e, o) => `${e}, ${o}. Show its flows.`,
  pictureLabel: (e, o) => `${e} Selected: ${o}. The panel beside it lists every flow in text.`
}, n = {
  twinHead: "Text twin · every allowed move · + means that role or above",
  pair: (e, o) => `${e} to ${o}`,
  idle: "Pick a state and a role, then try the move. Moves not drawn on the diagram are refused.",
  cardHere: "card is here",
  putBack: (e) => `Put the card back in ${e}`,
  strip: {
    activeState: "Active state",
    lastTrigger: "Last trigger",
    transitionLatency: "Transition",
    currentStep: "Current state",
    visitedStep: "Visited",
    upcomingStep: "Upcoming",
    announced: (e, o, t) => `Active state: ${e}${o ? `, triggered by ${o}` : ""}${t !== void 0 ? ` in ${t} ms` : ""}.`
  }
}, i = {
  later: (e) => `${e} later →`,
  states: { hover: "Hover", focus: "Focus", picked: "Picked", offEdge: "Off the edge" }
}, l = {
  phoneNote: "On phones the diagram becomes this numbered list. Same steps, same order, read top to bottom.",
  stepOf: (e, o) => `Step ${e} of ${o}`,
  who: (e, o, t) => `${e}${o === null ? " (to itself)" : ` to ${o}`}${t ? " · reply" : ""}`,
  pass: (e, o) => `(pass ${e} of ${o})`,
  sourcePass: (e, o) => `(source ${e} of ${o})`
}, c = {
  key: {
    label: "The five process blocks",
    step: ["Step", 'name it as work: "Write the finding"'],
    decision: ["Decision", "every exit carries a word"],
    loop: ["Loop", "goes over the top, with a count"],
    lane: ["Lane by role", "roles only, never names"],
    wait: ["Waiting", "dashed: time, not work"],
    verbObject: "Verb + object",
    yes: "Yes",
    no: "No",
    role: "ROLE",
    waitRole: "Waiting · role"
  },
  phoneLoops: (e) => `On phones, lanes become a role label on each row, and the loop becomes a count: ${e === 0 ? "no loops yet" : `${e} ${e === 1 ? "loop" : "loops"}`}.`
};
export {
  a as A,
  r as F,
  s as M,
  c as P,
  n as S,
  i as T,
  l as a
};
//# sourceMappingURL=charts3-DU0U8PEW.js.map
