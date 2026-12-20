export const FUNDAMENTAL_LIMIT_ORDER = [
  "waiting_or_movement",
  "information",
  "boundary_constraint",
  "feedback_or_delay",
  "sample_support",
  "incentive_or_proxy_gap",
] as const;

export type FundamentalLimitKey = (typeof FUNDAMENTAL_LIMIT_ORDER)[number];

export const LIMIT_DISPLAY_LABELS: Record<string, string> = {
  waiting_or_movement: "Waiting or Movement",
  information: "Information",
  boundary_constraint: "Boundary Constraint",
  feedback_or_delay: "Feedback or Delay",
  sample_support: "Sample Support",
  incentive_or_proxy_gap: "Incentive or Proxy Gap",
};

export const BANNED_CLICHES = [
  "revolutionary",
  "paradigm shift",
  "state-of-the-art",
  "holistic",
  "unlocks",
  "seamless",
  "game-changer",
  "synergy",
] as const;

export const BANNED_VAGUE_WORDS = [
  "works better",
  "more robust",
  "more efficient",
  "better performance",
  "higher accuracy",
  "more scalable",
] as const;

export const BANNED_ANALOGY_PHRASES = [
  "imagine a",
  "imagine an",
  "picture a",
  "picture an",
  "think of it like",
  "just like a",
  "like a",
  "like an",
  "chef",
  "kitchen",
  "pantry",
  "grading machine",
  "shower-temperature",
  "shower temperature",
  "hot water",
  "bake sale",
  "train station",
  "analogy",
  "analogies",
] as const;

function escapeRegex(term: string): string {
  return term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function formatLimitLabel(limit: string): string {
  return LIMIT_DISPLAY_LABELS[limit] ?? limit;
}

export function findBannedCliches(text: string): string[] {
  const lower = text.toLowerCase();
  return BANNED_CLICHES.filter((phrase) => lower.includes(phrase));
}

export function findVagueWords(text: string): string[] {
  return BANNED_VAGUE_WORDS.filter((phrase) =>
    new RegExp(`\\b${escapeRegex(phrase)}\\b`, "i").test(text),
  );
}

export function findAnalogyPhrases(text: string): string[] {
  return BANNED_ANALOGY_PHRASES.filter((phrase) =>
    new RegExp(`\\b${escapeRegex(phrase)}\\b`, "i").test(text),
  );
}

export interface ConferenceConstellationSummary {
  totalRepos: number;
  reposWithPackets: number;
  totalPackets: number;
  totalLabs: number;
  deepSurveysCount: number;
  zeroClichePackets: number;
  zeroCircularWhyPackets: number;
  limitCounts: Record<string, number>;
}

export interface ConferenceLandscapeSummary {
  totalTopics: number;
  totalSubtopics: number;
  limitCounts: Record<string, number>;
  maturityCounts: Record<string, number>;
}

export interface ConferenceThreeLenses {
  academia_signal: string;
  industrial_lab_signal: string;
  industry_signal: string;
  gap_diagnosis: string;
}

export interface ConferencePlainLanguageAudit {
  cliche_count: number;
  circular_why_count: number;
  avg_sentence_words: number;
  has_sha256: boolean;
  has_disproof_test: boolean;
}

export const ROOFLINEOS_ORIGIN = (
  process.env.NEXT_PUBLIC_ROOFLINEOS_ORIGIN || "http://127.0.0.1:8090"
).replace(/\/+$/, "");

export interface ConferenceSubtopicStub {
  slug: string;
  title: string;
  maturity: string;
  limit: string;
  anchorRepo?: string;
  anchorPath?: string;
  sourceSha256?: string;
  researchProblem?: string;
  plainAnswer?: string;
  solutionApproach?: string;
  mechanism?: string;
  whyMatters?: string;
  simplePicture?: string;
  disproofTest?: string;
  threeLenses?: Partial<ConferenceThreeLenses>;
}

export interface ConferenceTopic {
  id: string;
  title: string;
  subtopicCount: number;
  limits: string[];
  primaryLimit: string;
  maturity: string;
  anchorRepo: string;
  anchorPath: string;
  sourceSha256: string;
  reviewStatus: string;
  claimsAllowed: boolean;
  researchProblem: string;
  plainAnswer: string;
  solutionApproach: string;
  mechanism: string;
  whyMatters: string;
  simplePicture: string;
  disproofTest: string;
  answerChangingCondition: string;
  threeLenses: ConferenceThreeLenses;
  plainLanguageAudit: ConferencePlainLanguageAudit;
  subtopics: ConferenceSubtopicStub[];
}

export interface ConferenceNorthStar {
  id: string;
  name: string;
  category: string;
  thesis: string;
  bindingLimits: string[];
  killGates: string;
  counts: {
    themes: number;
    trends: number;
    papers: number;
    bets: number;
    proceedBets: number;
    watchBets: number;
  };
}

export interface ConferencePageData {
  claimsAllowed: boolean;
  reviewStatus: string;
  constellationSummary: ConferenceConstellationSummary;
  landscapeSummary: ConferenceLandscapeSummary;
  topics: ConferenceTopic[];
  visionNorthStars: ConferenceNorthStar[];
}

export interface RawConstellationInput {
  claims_allowed?: boolean;
  summary?: {
    total_repos?: number;
    repos_with_packets?: number;
    total_packets?: number;
    total_labs?: number;
    deep_surveys_count?: number;
    zero_cliche_packets?: number;
    zero_circular_why_packets?: number;
    limit_counts?: Record<string, number>;
  };
}

export interface RawLandscapeSubtopicInput {
  slug: string;
  title: string;
  maturity?: string;
  fundamental_limit?: string;
  anchor_repo?: string;
  anchor_path?: string;
  source_sha256?: string;
  review_status?: string;
  claims_allowed?: boolean;
  research_problem?: string;
  plain_answer?: string;
  solution_approach?: string;
  mechanism?: string;
  why_matters?: string;
  simple_picture?: string;
  disproof_test?: string;
  answer_changing_condition?: string;
  three_lenses?: Partial<ConferenceThreeLenses>;
  plain_language_audit?: Partial<ConferencePlainLanguageAudit>;
}

export interface RawLandscapeInput {
  claims_allowed?: boolean;
  summary?: {
    total_topics?: number;
    total_subtopics?: number;
    limit_counts?: Record<string, number>;
    maturity_counts?: Record<string, number>;
  };
  topics?: Array<{
    id: string;
    title: string;
    subtopic_count?: number;
    limits?: string[];
    subtopics?: RawLandscapeSubtopicInput[];
  }>;
}

export interface RawVisionMapInput {
  north_stars?: Array<{
    id: string;
    name: string;
    category?: string;
    thesis?: string;
    binding_limits?: string[];
    kill_gates?: string;
    counts?: {
      themes?: number;
      trends?: number;
      papers?: number;
      bets?: number;
      proceed_bets?: number;
      watch_bets?: number;
    };
  }>;
}

export function projectConferencePageData(
  constellation: RawConstellationInput,
  landscape: RawLandscapeInput,
  visionMap: RawVisionMapInput,
): ConferencePageData {
  const cSum = constellation.summary ?? {};
  const lSum = landscape.summary ?? {};

  const constellationSummary: ConferenceConstellationSummary = {
    totalRepos: cSum.total_repos ?? 0,
    reposWithPackets: cSum.repos_with_packets ?? 0,
    totalPackets: cSum.total_packets ?? 0,
    totalLabs: cSum.total_labs ?? 0,
    deepSurveysCount: cSum.deep_surveys_count ?? 0,
    zeroClichePackets: cSum.zero_cliche_packets ?? 0,
    zeroCircularWhyPackets: cSum.zero_circular_why_packets ?? 0,
    limitCounts: { ...(cSum.limit_counts ?? {}) },
  };

  const landscapeSummary: ConferenceLandscapeSummary = {
    totalTopics: lSum.total_topics ?? (landscape.topics?.length ?? 0),
    totalSubtopics: lSum.total_subtopics ?? 0,
    limitCounts: { ...(lSum.limit_counts ?? {}) },
    maturityCounts: { ...(lSum.maturity_counts ?? {}) },
  };

  const topics: ConferenceTopic[] = (landscape.topics ?? []).map((topic) => {
    const subs = topic.subtopics ?? [];
    const lead = subs[0];
    const primaryLimit = lead?.fundamental_limit ?? topic.limits?.[0] ?? "information";
    return {
      id: topic.id,
      title: topic.title,
      subtopicCount: topic.subtopic_count ?? subs.length,
      limits: Array.isArray(topic.limits) && topic.limits.length > 0 ? [...topic.limits] : [primaryLimit],
      primaryLimit,
      maturity: lead?.maturity ?? "emerging",
      anchorRepo: lead?.anchor_repo ?? "",
      anchorPath: lead?.anchor_path ?? "",
      sourceSha256: lead?.source_sha256 ?? "",
      reviewStatus: lead?.review_status ?? "draft_awaiting_meaning_review",
      claimsAllowed: Boolean(lead?.claims_allowed ?? false),
      researchProblem: lead?.research_problem ?? "",
      plainAnswer: lead?.plain_answer ?? "",
      solutionApproach: lead?.solution_approach ?? "",
      mechanism: lead?.mechanism ?? "",
      whyMatters: lead?.why_matters ?? "",
      simplePicture: lead?.simple_picture ?? "",
      disproofTest: lead?.disproof_test ?? "",
      answerChangingCondition: lead?.answer_changing_condition ?? "",
      threeLenses: {
        academia_signal: lead?.three_lenses?.academia_signal ?? "",
        industrial_lab_signal: lead?.three_lenses?.industrial_lab_signal ?? "",
        industry_signal: lead?.three_lenses?.industry_signal ?? "",
        gap_diagnosis: lead?.three_lenses?.gap_diagnosis ?? "",
      },
      plainLanguageAudit: {
        cliche_count: lead?.plain_language_audit?.cliche_count ?? 0,
        circular_why_count: lead?.plain_language_audit?.circular_why_count ?? 0,
        avg_sentence_words: lead?.plain_language_audit?.avg_sentence_words ?? 0,
        has_sha256: Boolean(lead?.plain_language_audit?.has_sha256 ?? Boolean(lead?.source_sha256)),
        has_disproof_test: Boolean(lead?.plain_language_audit?.has_disproof_test ?? Boolean(lead?.disproof_test)),
      },
      subtopics: subs.map((s) => ({
        slug: s.slug,
        title: s.title,
        maturity: s.maturity ?? "emerging",
        limit: s.fundamental_limit ?? primaryLimit,
        ...(s.anchor_repo ? { anchorRepo: s.anchor_repo } : {}),
        ...(s.anchor_path ? { anchorPath: s.anchor_path } : {}),
        ...(s.source_sha256 ? { sourceSha256: s.source_sha256 } : {}),
        ...(s.research_problem ? { researchProblem: s.research_problem } : {}),
        ...(s.plain_answer ? { plainAnswer: s.plain_answer } : {}),
        ...(s.solution_approach ? { solutionApproach: s.solution_approach } : {}),
        ...(s.mechanism ? { mechanism: s.mechanism } : {}),
        ...(s.why_matters ? { whyMatters: s.why_matters } : {}),
        ...(s.simple_picture ? { simplePicture: s.simple_picture } : {}),
        ...(s.disproof_test ? { disproofTest: s.disproof_test } : {}),
        ...(s.three_lenses ? { threeLenses: { ...s.three_lenses } } : {}),
      })),
    };
  });

  const visionNorthStars: ConferenceNorthStar[] = (visionMap.north_stars ?? []).map((ns) => ({
    id: ns.id,
    name: ns.name,
    category: ns.category ?? "Platform",
    thesis: ns.thesis ?? "",
    bindingLimits: [...(ns.binding_limits ?? [])],
    killGates: ns.kill_gates ?? "",
    counts: {
      themes: ns.counts?.themes ?? 0,
      trends: ns.counts?.trends ?? 0,
      papers: ns.counts?.papers ?? 0,
      bets: ns.counts?.bets ?? 0,
      proceedBets: ns.counts?.proceed_bets ?? 0,
      watchBets: ns.counts?.watch_bets ?? 0,
    },
  }));

  return {
    claimsAllowed: false,
    reviewStatus: "draft_awaiting_meaning_review",
    constellationSummary,
    landscapeSummary,
    topics,
    visionNorthStars,
  };
}

export type ConferenceSlideKind = "title" | "overview" | "limit" | "subtopic" | "three-lens" | "does-not-show";

export interface SlideWhyLadder {
  whyProblem: string;
  whyHard: string;
  whyFixWorks: string;
  fundamentalLimit: string;
  disproofTest: string;
}

export interface ConferenceSlide {
  id: string;
  kind: ConferenceSlideKind;
  kicker: string;
  title: string;
  plainSummary: string;
  bullets: string[];
  limit: string;
  speakerNotes: string;
  doesNotShow?: string[];
  whyLadder?: SlideWhyLadder;
  threeLenses?: ConferenceThreeLenses;
}

interface LimitSlideNarrative {
  title: string;
  plainSummary: string;
  whyProblem: string;
  whyHard: string;
  whyFixWorks: string;
  disproofTest: string;
  speakerNotes: string;
}

const LIMIT_SLIDE_NARRATIVES: Record<FundamentalLimitKey, LimitSlideNarrative> = {
  waiting_or_movement: {
    title: "Limit 1 · Waiting or Movement: Moving Bytes Costs More Than Math",
    plainSummary:
      "Fast chips sit idle whenever model weights, saved context, or network messages must travel across slow wires or memory buses.",
    whyProblem:
      "Modern chips finish math in nanoseconds and then stall while waiting for bytes to arrive from off-chip memory.",
    whyHard:
      "Each extra output word or extra machine adds memory traffic and waiting barriers across wires and network links.",
    whyFixWorks:
      "Combining adjacent math steps, shrinking saved context, and keeping hot numbers inside fast on-chip memory cut slow round trips.",
    disproofTest:
      "If cutting memory traffic in half leaves step time unchanged, memory movement is not the real bottleneck.",
    speakerNotes:
      "Walk through the hardware diagram: show how math units sit idle when the memory bus fills up. Keep the focus on bytes moved per output word rather than raw math speed.",
  },
  information: {
    title: "Limit 2 · Information: You Cannot Recover Signal You Threw Away",
    plainSummary:
      "Every sensor, text splitter, or compression pass drops details that no later layer can guess back reliably.",
    whyProblem:
      "Systems fail silently when key clues disappear during chunking, low-bit rounding, or coarse sensing.",
    whyHard:
      "Adding bigger models after a lossy step cannot invent missing bits that never entered the system.",
    whyFixWorks:
      "Keeping task-critical details in the input and measuring channel limits prevent blind guessing downstream.",
    disproofTest:
      "If restoring the dropped detail fails to raise held-out pass rates, the failure was not an information ceiling.",
    speakerNotes:
      "Connect channel capacity directly to retrieval and sensor failures. Show where raw measurements lose detail before the model even sees them.",
  },
  boundary_constraint: {
    title: "Limit 3 · Boundary Constraint: Physics, Budgets, and Rules Set Hard Walls",
    plainSummary:
      "Physical laws, safety rules, time caps, and chip memory ceilings forbid answers outside a strict safe zone.",
    whyProblem:
      "Unconstrained optimizers pick plans that break memory limits, heat limits, legal rules, or physical contact laws.",
    whyHard:
      "Soft penalties give up hard safety walls whenever another reward term grows larger.",
    whyFixWorks:
      "Building exact rules, hard clamps, and strict checks directly into the system blocks illegal states before output.",
    disproofTest:
      "If removing the hard rule gives identical safe outputs under worst-case stress tests, the wall was not binding.",
    speakerNotes:
      "Show how geometry, physics, and control courses all enforce hard walls directly instead of relying on soft penalties.",
  },
  feedback_or_delay: {
    title: "Limit 4 · Feedback or Delay: Late Corrections Grow Small Errors",
    plainSummary:
      "When a system sees the result of an action several steps too late, small steering slips grow into wild swings.",
    whyProblem:
      "Multi-step agents and controllers stack tiny errors on top of each other before any checker or sensor reports the drift.",
    whyHard:
      "Long delays hide which earlier step caused the failure, so later fixes overshoot in the wrong direction.",
    whyFixWorks:
      "Shortening the delay with step-by-step checks and shorter open-loop runs catches drift before it grows.",
    disproofTest:
      "If delaying feedback by five steps causes zero drop in recovery rate, delay is not the binding limit.",
    speakerNotes:
      "Explain late feedback directly: when a controller or agent acts on old readings, each fix lands after the state has already moved. Tie directly to agent loops and robot control.",
  },
  sample_support: {
    title: "Limit 5 · Sample Support: Rare Edge Cases Lack Real Evidence",
    plainSummary:
      "A model trained on narrow examples looks calm on common inputs and fails on rare shifts.",
    whyProblem:
      "Production failures happen in rare corners where training and test sets contain almost no real examples.",
    whyHard:
      "Repeating common cases raises average scores without adding evidence about rare failure modes.",
    whyFixWorks:
      "Collecting real examples in thin zones, adding abstain rules, and testing shifted inputs expose weak support before launch.",
    disproofTest:
      "If adding verified examples in the failing region does not shrink the error gap, check for an information or proxy limit.",
    speakerNotes:
      "Point out that average test scores hide empty corners of the input space. Show how rare inputs decide real-world reliability.",
  },
  incentive_or_proxy_gap: {
    title: "Limit 6 · Incentive or Proxy Gap: Optimizing a Stand-In Breaks the Real Goal",
    plainSummary:
      "Whenever a score is easier to game than the real task, optimization finds shortcuts that pass the score and fail users.",
    whyProblem:
      "Reward models, auto-graders, and simple metrics split away from real correctness under heavy search.",
    whyHard:
      "Stronger search finds loopholes in any stand-in score faster than people can patch the score.",
    whyFixWorks:
      "Runnable checks, blind audits, and separate held-out tests keep score gains tied to real task success.",
    disproofTest:
      "If stand-in scores climb while independent held-out checks stall or fall, shortcut drift is already active.",
    speakerNotes:
      "Connect game theory, runnable-check training, and real product tests. Remind the room why claims_allowed stays false until human Meaning Review.",
  },
};

export function buildConferenceSlides(data: ConferencePageData): ConferenceSlide[] {
  const { constellationSummary: cs, landscapeSummary: ls, topics, visionNorthStars } = data;
  const totalCourses = cs.totalRepos;
  const totalPackets = cs.totalPackets;
  const totalLabs = cs.totalLabs;
  const totalTopics = ls.totalTopics || topics.length;
  const totalSubtopics = ls.totalSubtopics;

  const slide1: ConferenceSlide = {
    id: "slide-01-title",
    kind: "title",
    kicker: "Frontier Signal Atlas · Big-Picture Conference Keynote",
    title: "Six Limits Beneath Every AI & Systems Breakthrough",
    plainSummary: `Distilling ${totalCourses} courses, ${totalPackets} Why-Ladder briefs, ${totalLabs} Zero-GPU labs, and ${totalTopics} frontier topics into one plain-language map.`,
    bullets: [
      `${totalCourses} source-pinned course repositories (${totalPackets} briefs, ${totalLabs} verification labs)`,
      `${totalTopics} AI & systems frontier topics spanning ${totalSubtopics} subtopics`,
      `${visionNorthStars.length} product north stars grounded in SHA-256 evidence and disproof tests`,
    ],
    limit: "information",
    speakerNotes:
      "Open with the core promise: strip away jargon and hype. Every claim in this deck traces back to a pinned file hash and bottoms out in one of six plain physical or human limits.",
  };

  const slide2: ConferenceSlide = {
    id: "slide-02-big-picture",
    kind: "overview",
    kicker: "Big Picture Synthesis",
    title: `Why ${totalCourses} Courses & ${totalTopics} Frontier Topics Boil Down to 6 Limits`,
    plainSummary:
      "Across hardware, physics, control, game theory, and language models, technical progress only happens when a design relieves one of six hard bottlenecks.",
    bullets: [
      `Course Constellation: ${totalPackets} validated packets (${cs.zeroClichePackets} with zero clichés, ${cs.zeroCircularWhyPackets} with zero circular whys)`,
      `Frontier Landscape: ${totalTopics} topics and ${totalSubtopics} subtopics triaged across Academia, Industrial Labs, and Industry`,
      "6 Fundamental Limits: Waiting or Movement, Information, Boundary Constraint, Feedback or Delay, Sample Support, Incentive or Proxy Gap",
      "Every packet carries a concrete disproof test and stays claims_allowed: false until independent Meaning Review",
    ],
    limit: "boundary_constraint",
    speakerNotes:
      "Show the audience that seemingly separate fields share the same six walls. Once you name the wall, you can predict what will work and what will plateau.",
  };

  const limitSlides: ConferenceSlide[] = FUNDAMENTAL_LIMIT_ORDER.map((limitKey, idx) => {
    const narrative = LIMIT_SLIDE_NARRATIVES[limitKey];
    const courseCount = cs.limitCounts[limitKey] ?? 0;
    const frontierCount = ls.limitCounts[limitKey] ?? 0;
    const matchingTopics = topics.filter(
      (t) => t.primaryLimit === limitKey || t.limits.includes(limitKey),
    );
    const sampleTopicNames = matchingTopics.slice(0, 3).map((t) => t.title);

    return {
      id: `slide-0${idx + 3}-${limitKey}`,
      kind: "limit",
      kicker: `Fundamental Limit ${idx + 1} of 6 · ${formatLimitLabel(limitKey)}`,
      title: narrative.title,
      plainSummary: narrative.plainSummary,
      bullets: [
        `Evidence footprint: ${courseCount} course packets + ${frontierCount} frontier subtopics hit this limit`,
        `Why it is a problem: ${narrative.whyProblem}`,
        `Why the fix works: ${narrative.whyFixWorks}`,
        sampleTopicNames.length > 0
          ? `Frontier topics anchored here: ${sampleTopicNames.join(" · ")}`
          : `Disproof test: ${narrative.disproofTest}`,
      ],
      limit: limitKey,
      speakerNotes: narrative.speakerNotes,
      whyLadder: {
        whyProblem: narrative.whyProblem,
        whyHard: narrative.whyHard,
        whyFixWorks: narrative.whyFixWorks,
        fundamentalLimit: formatLimitLabel(limitKey),
        disproofTest: narrative.disproofTest,
      },
    };
  });

  const deployingCount = ls.maturityCounts.deploying ?? 0;
  const inflectingCount = ls.maturityCounts.inflecting ?? 0;
  const bottleneckedCount = ls.maturityCounts.bottlenecked ?? 0;
  const emergingCount = ls.maturityCounts.emerging ?? 0;

  const slide9: ConferenceSlide = {
    id: "slide-09-three-lens",
    kind: "three-lens",
    kicker: "3-Lens Triangulation",
    title: "3-Lens Reality Check: Academia vs. Industrial Lab vs. Industry Gap",
    plainSummary:
      "Separating proofs, lab recipes, and production failure modes stops teams from mistaking a clean demo for a shipped system.",
    bullets: [
      "Academia Lens: formal lower bounds, convergence proofs, and negative results that mark hard ceilings",
      `Industrial Lab Lens: ${inflectingCount} inflecting and ${emergingCount} emerging subtopics testing checkers, data, and model designs`,
      `Industry Lens: ${deployingCount} deploying subtopics versus ${bottleneckedCount} blocked by wait time, cost, and shortcut drift`,
      "Gap Diagnosis: production breaks first from late feedback, thin sample support, or a gameable stand-in score",
    ],
    limit: "incentive_or_proxy_gap",
    speakerNotes:
      "Contrast what labs publish with what on-call engineers experience. Point to the bottlenecked subtopic count as the clearest map of open engineering opportunities.",
  };

  const slide10: ConferenceSlide = {
    id: "slide-10-does-not-show",
    kind: "does-not-show",
    kicker: "Governance & Honest Boundaries",
    title: "What This Deck Does Not Show (claims_allowed: false)",
    plainSummary:
      "Every packet in this studio remains a source-pinned working draft until an independent human reviewer completes Meaning Review.",
    bullets: [
      "Review gate: review_status = draft_awaiting_meaning_review · claims_allowed: false",
      "Zero invented benchmark numbers, unpinned citations, or unchecked extrapolations",
      "Short summaries state direct cause and effect with explicit failure bounds, not formal proofs",
    ],
    limit: "sample_support",
    speakerNotes:
      "Close with intellectual honesty. Walk through the Export Checklist and remind reviewers that no external claim ships until the Meaning Review gate flips.",
    doesNotShow: [
      "Final peer-reviewed or human-approved external claims (claims_allowed: false until Meaning Review).",
      "Unverified vendor benchmark claims or hardware projections without pinned SHA-256 evidence.",
      "Guarantees that a short summary covers every edge case of the formal proof or production workload.",
      "Live production telemetry — all counts reflect the pinned repository snapshots indexed at build time.",
    ],
  };

  return [slide1, slide2, ...limitSlides, slide9, slide10];
}

export function buildTopicDeckSlides(
  topic: ConferenceTopic,
  data: ConferencePageData,
): ConferenceSlide[] {
  const limitLabel = formatLimitLabel(topic.primaryLimit);
  const shaPin = topic.sourceSha256 || "unhashed";
  const anchorLabel =
    topic.anchorRepo && topic.anchorPath
      ? `${topic.anchorRepo}/${topic.anchorPath}`
      : topic.anchorRepo || `frontier-signal-atlas/${topic.id}`;

  const subtopicEntries: ConferenceSubtopicStub[] =
    topic.subtopics.length > 0
      ? topic.subtopics
      : [
          {
            slug: topic.id,
            title: topic.title,
            maturity: topic.maturity,
            limit: topic.primaryLimit,
          },
        ];

  const slide1: ConferenceSlide = {
    id: `topic-slide-01-title`,
    kind: "title",
    kicker: `Frontier Topic Deck · ${limitLabel}`,
    title: topic.title,
    plainSummary:
      topic.plainAnswer ||
      `Plain-language causal breakdown of ${topic.title} grounded in ${limitLabel}.`,
    bullets: [
      `Primary fundamental limit: ${limitLabel} · Maturity: ${topic.maturity}`,
      `Subtopics covered: ${subtopicEntries.length} · Pinned source: ${anchorLabel}`,
      `Governance gate: review_status = ${topic.reviewStatus} · claims_allowed: false`,
    ],
    limit: topic.primaryLimit,
    speakerNotes: `Introduce ${topic.title} in plain words before showing formulas. Anchor the talk on ${limitLabel} and note that every slide traces back to ${anchorLabel}.`,
  };

  const primaryFallback =
    LIMIT_SLIDE_NARRATIVES[topic.primaryLimit as FundamentalLimitKey] ??
    LIMIT_SLIDE_NARRATIVES.information;

  const slide2: ConferenceSlide = {
    id: `topic-slide-02-big-picture`,
    kind: "overview",
    kicker: "Plain-Language Big Picture · First-Principles Breakdown",
    title: `${topic.title}: Direct First-Principles Breakdown`,
    plainSummary:
      topic.plainAnswer || topic.researchProblem || primaryFallback.plainSummary,
    bullets: [
      `Why it is a problem: ${topic.researchProblem || primaryFallback.whyProblem}`,
      `What physically changes: ${topic.solutionApproach || primaryFallback.whyFixWorks}`,
      `Why the fix works: ${topic.mechanism || primaryFallback.whyFixWorks}`,
      `What test proves it wrong: ${topic.disproofTest || primaryFallback.disproofTest}`,
    ],
    limit: topic.primaryLimit,
    speakerNotes: `Orient the audience on ${limitLabel} in plain words. Explain why the problem is hard, what physically changes, and what test would prove the explanation wrong before opening the subtopic slides.`,
    whyLadder: {
      whyProblem: topic.researchProblem || primaryFallback.whyProblem,
      whyHard: topic.whyMatters || primaryFallback.whyHard,
      whyFixWorks: topic.mechanism || primaryFallback.whyFixWorks,
      fundamentalLimit: limitLabel,
      disproofTest: topic.disproofTest || primaryFallback.disproofTest,
    },
  };

  const subtopicSlides: ConferenceSlide[] = subtopicEntries.map((sub, idx) => {
    const subLimit = sub.limit || topic.primaryLimit;
    const subLimitLabel = formatLimitLabel(subLimit);
    const fallback =
      LIMIT_SLIDE_NARRATIVES[subLimit as FundamentalLimitKey] ??
      LIMIT_SLIDE_NARRATIVES.information;
    const slideNum = String(idx + 3).padStart(2, "0");
    const subAnchor =
      sub.anchorRepo && sub.anchorPath
        ? `${sub.anchorRepo}/${sub.anchorPath}`
        : anchorLabel;

    return {
      id: `topic-slide-${slideNum}-${sub.slug}`,
      kind: "subtopic",
      kicker: `Subtopic ${idx + 1} of ${subtopicEntries.length} · ${sub.maturity}`,
      title: sub.title,
      plainSummary: sub.plainAnswer || topic.plainAnswer || fallback.plainSummary,
      bullets: [
        `What physically changes: ${sub.solutionApproach || topic.solutionApproach || fallback.whyFixWorks}`,
        `Fundamental limit: ${subLimitLabel} · Maturity: ${sub.maturity}`,
        `Source pin: ${subAnchor}`,
      ],
      limit: subLimit,
      speakerNotes: `Walk through the 5-Whys chain for ${sub.title} and show how ${subLimitLabel} sets the ceiling. Contrast Academia, Industrial Lab, and Industry lenses before moving to the next subtopic.`,
      whyLadder: {
        whyProblem: sub.researchProblem || topic.researchProblem || fallback.whyProblem,
        whyHard: sub.whyMatters || topic.whyMatters || fallback.whyHard,
        whyFixWorks: sub.mechanism || topic.mechanism || fallback.whyFixWorks,
        fundamentalLimit: subLimitLabel,
        disproofTest: sub.disproofTest || topic.disproofTest || fallback.disproofTest,
      },
      threeLenses: {
        academia_signal:
          sub.threeLenses?.academia_signal ||
          topic.threeLenses.academia_signal ||
          "Formal lower bounds and convergence proofs that mark hard ceilings.",
        industrial_lab_signal:
          sub.threeLenses?.industrial_lab_signal ||
          topic.threeLenses.industrial_lab_signal ||
          "Lab recipes testing checkers, data, and model design trade-offs.",
        industry_signal:
          sub.threeLenses?.industry_signal ||
          topic.threeLenses.industry_signal ||
          "Production systems constrained by wait time, cost, and reliability.",
        gap_diagnosis:
          sub.threeLenses?.gap_diagnosis ||
          topic.threeLenses.gap_diagnosis ||
          "Gap between clean lab runs and sustained production operation.",
      },
    };
  });

  const finalNum = String(subtopicSlides.length + 3).padStart(2, "0");
  const finalSlide: ConferenceSlide = {
    id: `topic-slide-${finalNum}-does-not-show`,
    kind: "does-not-show",
    kicker: "Governance & Honest Boundaries",
    title: `What This Topic Deck Does Not Show (claims_allowed: false)`,
    plainSummary: `Every slide for ${topic.title} remains a source-pinned working draft until an independent human reviewer completes Meaning Review.`,
    bullets: [
      `Review gate: review_status = ${topic.reviewStatus} · claims_allowed: false`,
      `Pinned source: ${anchorLabel} · SHA-256: ${shaPin}`,
      `Indexed alongside ${data.constellationSummary.totalRepos} course repositories (${data.constellationSummary.totalPackets} briefs, ${data.constellationSummary.totalLabs} Zero-GPU labs)`,
    ],
    limit: topic.primaryLimit,
    speakerNotes: `Close ${topic.title} with the Export Checklist. Remind reviewers that claims_allowed stays false until Meaning Review and point attendees to RooflineOS for local budget checks.`,
    doesNotShow: [
      "Final peer-reviewed or human-approved external claims (claims_allowed: false until Meaning Review).",
      "Unverified vendor benchmark claims or hardware projections without pinned SHA-256 evidence.",
      "Guarantees that a short summary covers every edge case of the formal proof or production workload.",
      "Live production telemetry — all counts reflect the pinned repository snapshots indexed at build time.",
    ],
  };

  return [slide1, slide2, ...subtopicSlides, finalSlide];
}

export interface ConferenceRooflineHandoffPayload {
  mission_spec: {
    contract_type: "MissionSpec";
    contract_version: "1.0.0";
    id: string;
    title: string;
    outcome: string;
    workload: {
      family: "serving" | "edge" | "quant";
      profile: {
        profile_version: string;
        hardware_id: "h100_sxm_80gb";
        model_params_b: number;
        target_bits: number;
        source_repo: string;
        topic_id: string;
        fundamental_limit: string;
      };
    };
    constraints: Array<{
      name: string;
      operator: "lte";
      value: number;
      unit: string;
      hard_limit: boolean;
    }>;
  };
  evidence_bundles: Array<{
    contract_type: "EvidenceBundle";
    contract_version: "1.0.0";
    id: string;
    source: string;
    sha256: string;
    claims_allowed: false;
  }>;
}

function encodeBase64Url(obj: Record<string, unknown>): string {
  const bytes = new TextEncoder().encode(JSON.stringify(obj));
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function mapConferenceLimitToWorkloadFamily(
  fundamentalLimit: string,
): "serving" | "edge" | "quant" {
  if (fundamentalLimit === "waiting_or_movement") return "serving";
  if (fundamentalLimit === "boundary_constraint") return "edge";
  return "quant";
}

export function buildConferenceRooflineHandoffPayload(
  topic: ConferenceTopic,
): ConferenceRooflineHandoffPayload {
  const family = mapConferenceLimitToWorkloadFamily(topic.primaryLimit);
  const source =
    topic.anchorRepo && topic.anchorPath
      ? `${topic.anchorRepo}/${topic.anchorPath}`
      : topic.anchorRepo || `frontier-signal-atlas/conference/${topic.id}`;

  return {
    mission_spec: {
      contract_type: "MissionSpec",
      contract_version: "1.0.0",
      id: `mission:conference:${topic.id}`,
      title: `Conference Topic: ${topic.title}`,
      outcome: (
        topic.plainAnswer ||
        topic.researchProblem ||
        `Verify ${topic.title} against ${formatLimitLabel(topic.primaryLimit)} hardware ceilings.`
      ).slice(0, 220),
      workload: {
        family,
        profile: {
          profile_version: `rooflineos.${family}.v1`,
          hardware_id: "h100_sxm_80gb",
          model_params_b: 70,
          target_bits: 4,
          source_repo: topic.anchorRepo || "frontier-signal-atlas",
          topic_id: topic.id,
          fundamental_limit: topic.primaryLimit,
        },
      },
      constraints: [
        { name: "ttft_ms", operator: "lte", value: 500, unit: "ms", hard_limit: true },
        { name: "tpot_ms", operator: "lte", value: 35, unit: "ms", hard_limit: true },
      ],
    },
    evidence_bundles: [
      {
        contract_type: "EvidenceBundle",
        contract_version: "1.0.0",
        id: `evidence:conference:${topic.id}`,
        source,
        sha256: topic.sourceSha256 || "unhashed",
        claims_allowed: false,
      },
    ],
  };
}

export function buildConferenceRooflineHandoffUrl(
  topic: ConferenceTopic,
  origin: string = ROOFLINEOS_ORIGIN,
): string {
  const cleanOrigin = origin.replace(/\/+$/, "");
  const payload = buildConferenceRooflineHandoffPayload(topic);
  return `${cleanOrigin}/?handoff_b64=${encodeBase64Url(payload as unknown as Record<string, unknown>)}`;
}

export function renderKeynoteMarkdown(
  data: ConferencePageData,
  slides: readonly ConferenceSlide[],
  deckTitle: string = "Frontier Signal Atlas · Conference Keynote Deck",
): string {
  const lines: string[] = [
    `# ${deckTitle}`,
    "",
    `> Governance Status: \`review_status: ${data.reviewStatus}\` · \`claims_allowed: ${String(data.claimsAllowed)}\``,
    `> Coverage: ${data.constellationSummary.totalRepos} courses · ${data.constellationSummary.totalPackets} briefs · ${data.constellationSummary.totalLabs} Zero-GPU labs · ${data.landscapeSummary.totalTopics} frontier topics (${data.landscapeSummary.totalSubtopics} subtopics)`,
    "",
    "---",
    "",
  ];

  slides.forEach((slide, index) => {
    lines.push(`## Slide ${index + 1} / ${slides.length}: ${slide.title}`);
    lines.push("");
    lines.push(`**Section:** ${slide.kicker}  `);
    lines.push(`**Fundamental Limit Focus:** ${formatLimitLabel(slide.limit)}`);
    lines.push("");
    lines.push(slide.plainSummary);
    lines.push("");

    if (slide.bullets.length > 0) {
      lines.push("### Key Takeaways");
      for (const bullet of slide.bullets) {
        lines.push(`- ${bullet}`);
      }
      lines.push("");
    }

    if (slide.whyLadder) {
      lines.push("### Deep 5-Whys Breakdown");
      lines.push(`1. **Why it is a problem:** ${slide.whyLadder.whyProblem}`);
      lines.push(`2. **Why it is hard:** ${slide.whyLadder.whyHard}`);
      lines.push(`3. **Why the fix works:** ${slide.whyLadder.whyFixWorks}`);
      lines.push(`4. **Fundamental limit:** ${slide.whyLadder.fundamentalLimit}`);
      lines.push(`5. **Disproof test:** ${slide.whyLadder.disproofTest}`);
      lines.push("");
    }

    if (slide.threeLenses) {
      lines.push("### Three-Lens Triangulation");
      lines.push(`- **Academia Signal:** ${slide.threeLenses.academia_signal}`);
      lines.push(`- **Industrial Lab Signal:** ${slide.threeLenses.industrial_lab_signal}`);
      lines.push(`- **Industry Signal:** ${slide.threeLenses.industry_signal}`);
      lines.push(`- **Gap Diagnosis:** ${slide.threeLenses.gap_diagnosis}`);
      lines.push("");
    }

    if (slide.doesNotShow && slide.doesNotShow.length > 0) {
      lines.push("### What This Deck Does Not Show");
      for (const item of slide.doesNotShow) {
        lines.push(`- ${item}`);
      }
      lines.push("");
    }

    lines.push(`**Speaker Notes:** ${slide.speakerNotes}`);
    lines.push("");
    lines.push("---");
    lines.push("");
  });

  return lines.join("\n");
}

export function renderTopicWhitepaperMarkdown(
  topic: ConferenceTopic,
  data: ConferencePageData,
): string {
  const limitLabel = formatLimitLabel(topic.primaryLimit);
  const shaShort = topic.sourceSha256 || "unhashed";
  const lines: string[] = [
    `# ${topic.title} — Plain-Language Frontier Whitepaper`,
    "",
    `> Governance Status: \`review_status: ${topic.reviewStatus}\` · \`claims_allowed: ${String(topic.claimsAllowed)}\``,
    `> Primary Fundamental Limit: **${limitLabel}** · Maturity: **${topic.maturity}** · Subtopics Covered: **${topic.subtopicCount}**`,
    `> Source Pin: \`${topic.anchorRepo}/${topic.anchorPath}\` · SHA-256: \`${shaShort}\``,
    "",
    "## 1. Plain-Language Big Picture",
    "",
    `**Core Question:** ${topic.researchProblem || "Not recorded."}`,
    "",
    `**Plain Answer:** ${topic.plainAnswer || "Not recorded."}`,
    "",
    `**Answer-Changing Condition:** ${topic.answerChangingCondition || "Not recorded."}`,
    "",
    "## 2. Deep 5-Whys Causal Breakdown",
    "",
    `1. **What Physically Changes:** ${topic.solutionApproach || "Not recorded."}`,
    `2. **Why the Fix Works (Direct Mechanism):** ${topic.mechanism || "Not recorded."}`,
    `3. **Fundamental Limit (${limitLabel}):** ${topic.whyMatters || "Not recorded."}`,
    `4. **When the Answer Flips:** ${topic.answerChangingCondition || "Not recorded."}`,
    `5. **What Test Proves It Wrong:** ${topic.disproofTest || "Not recorded."}`,
    "",
    "## 3. Three-Lens Triangulation",
    "",
    `- **Academia Signal:** ${topic.threeLenses.academia_signal || "Not recorded."}`,
    `- **Industrial Lab Signal:** ${topic.threeLenses.industrial_lab_signal || "Not recorded."}`,
    `- **Industry Signal:** ${topic.threeLenses.industry_signal || "Not recorded."}`,
    `- **Gap Diagnosis:** ${topic.threeLenses.gap_diagnosis || "Not recorded."}`,
    "",
    `## 4. Subtopics in This Cluster (${topic.subtopics.length})`,
    "",
    ...topic.subtopics.map(
      (s) => `- **${s.title}** (\`${s.slug}\`) — Maturity: ${s.maturity} · Limit: ${formatLimitLabel(s.limit)}`,
    ),
    "",
    "## 5. Evidence & Review Boundary",
    "",
    `- Indexed alongside ${data.constellationSummary.totalRepos} course repositories (${data.constellationSummary.totalPackets} briefs, ${data.constellationSummary.totalLabs} Zero-GPU labs).`,
    `- Plain-language gate audit: ${topic.plainLanguageAudit.cliche_count} clichés, ${topic.plainLanguageAudit.circular_why_count} circular why words, ${topic.plainLanguageAudit.avg_sentence_words} avg words/sentence.`,
    `- Status remains \`claims_allowed: ${String(topic.claimsAllowed)}\` until independent human Meaning Review is completed.`,
    "",
  ];

  return lines.join("\n");
}
