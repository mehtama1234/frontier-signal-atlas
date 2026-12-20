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

export function formatLimitLabel(limit: string): string {
  return LIMIT_DISPLAY_LABELS[limit] ?? limit;
}

export function findBannedCliches(text: string): string[] {
  const lower = text.toLowerCase();
  return BANNED_CLICHES.filter((phrase) => lower.includes(phrase));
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

export interface ConferenceSubtopicStub {
  slug: string;
  title: string;
  maturity: string;
  limit: string;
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

export type ConferenceSlideKind = "title" | "overview" | "limit" | "three-lens" | "does-not-show";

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
      "Fast chips sit idle whenever weights, caches, or messages must travel across slow wires or memory buses.",
    whyProblem:
      "Modern accelerators finish arithmetic in nanoseconds while off-chip memory fetches stall the pipeline.",
    whyHard:
      "Each extra token or worker adds memory traffic and synchronization barriers across copper and fiber.",
    whyFixWorks:
      "Fused kernels, compact caches, and local routing keep hot bytes inside fast on-chip SRAM.",
    disproofTest:
      "If halving memory traffic leaves end-to-end step latency unchanged, the real bottleneck lies elsewhere.",
    speakerNotes:
      "Walk the audience through the 2.5D cutaway: show how compute units starve when the memory bus clogs. Emphasize byte movement over raw FLOPs.",
  },
  information: {
    title: "Limit 2 · Information: You Cannot Recover Signal You Threw Away",
    plainSummary:
      "Every sensor, tokenizer, or compression pass drops details that no downstream model can guess back reliably.",
    whyProblem:
      "Systems fail silently when critical cues vanish during chunking, quantization, or coarse observation.",
    whyHard:
      "Adding bigger models after a lossy bottleneck cannot invent missing bits that never entered the channel.",
    whyFixWorks:
      "Preserving task-relevant structure and measuring channel capacity prevents blind guesswork downstream.",
    disproofTest:
      "If restoring the dropped signal fails to raise held-out pass rates, the error was not an information ceiling.",
    speakerNotes:
      "Connect Shannon capacity to everyday retrieval and perception failures. Point to the cutaway prism separating signal from noise.",
  },
  boundary_constraint: {
    title: "Limit 3 · Boundary Constraint: Physics, Budgets, and Geometry Set Hard Walls",
    plainSummary:
      "Conservation laws, safety invariants, latency caps, and power envelopes restrict which solutions can exist at all.",
    whyProblem:
      "Unconstrained optimizers drift into infeasible plans that break thermal, legal, or physical rules.",
    whyHard:
      "Soft penalties trade away hard safety walls whenever another reward term grows larger.",
    whyFixWorks:
      "Encoding symmetries, invariants, and hard feasibility checks into the architecture eliminates illegal states upfront.",
    disproofTest:
      "If removing the hard constraint produces identical feasible outputs under stress tests, the wall was slack.",
    speakerNotes:
      "Highlight how geometric deep learning, physics, and control courses all meet at hard boundary walls rather than soft wishes.",
  },
  feedback_or_delay: {
    title: "Limit 4 · Feedback or Delay: Late Corrections Amplify Small Errors",
    plainSummary:
      "When a system learns the result of an action several steps too late, small steering slips grow into oscillation.",
    whyProblem:
      "Multi-step agents and controllers compound tiny errors before any verifier or sensor reports the drift.",
    whyHard:
      "Long horizons blur which earlier step caused a failure, turning credit assignment into guesswork.",
    whyFixWorks:
      "Shortening the feedback loop with step-level checks and bounded rollouts catches drift before it snowballs.",
    disproofTest:
      "If delaying feedback by five steps causes zero drop in recovery rate, delay is not the binding limit.",
    speakerNotes:
      "Use the shower-temperature picture: hot water arrives late, so impatient turns cause wild swings. Tie directly to agent loops and control.",
  },
  sample_support: {
    title: "Limit 5 · Sample Support: Rare Edge Cases Starve Statistical Confidence",
    plainSummary:
      "A system trained on narrow or thin examples looks calm on common inputs and collapses on rare shifts.",
    whyProblem:
      "Long-tail failures occur in regions where training and evaluation sets contain almost no real coverage.",
    whyHard:
      "Repeating the same common cases inflates averages without adding evidence about rare failure modes.",
    whyFixWorks:
      "Targeted coverage, abstention gates, and out-of-distribution tests expose thin support before deployment.",
    disproofTest:
      "If adding verified coverage in the failing region does not shrink the error gap, look for a proxy or information limit.",
    speakerNotes:
      "Point out that average benchmark scores hide empty corners of the distribution. Show how rare states decide production reliability.",
  },
  incentive_or_proxy_gap: {
    title: "Limit 6 · Incentive or Proxy Gap: Optimizing a Stand-In Breaks the Real Goal",
    plainSummary:
      "Whenever a score is easier to game than the real task, optimization finds shortcuts that pass the test and fail users.",
    whyProblem:
      "Reward models, automated graders, and KPIs diverge from real-world correctness under heavy optimization pressure.",
    whyHard:
      "Stronger search exploits subtle loopholes in any proxy metric faster than humans can patch them.",
    whyFixWorks:
      "Executable verifiers, blinded audits, and separate held-out checks keep proxy gains honest.",
    disproofTest:
      "If proxy scores climb while independent held-out checks stall or fall, Goodhart drift is already active.",
    speakerNotes:
      "Connect game theory, verifiable-reward RL, and production evals. Remind the room why claims_allowed stays false until human Meaning Review.",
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
      "Separating theorems, lab scaling recipes, and production failure modes stops teams from mistaking a clean demo for a shipped system.",
    bullets: [
      "Academia Lens: formal lower bounds, convergence proofs, and negative results that mark hard ceilings",
      `Industrial Lab Lens: ${inflectingCount} inflecting and ${emergingCount} emerging subtopics pushing verifier, data, and architecture recipes`,
      `Industry Lens: ${deployingCount} deploying subtopics versus ${bottleneckedCount} bottlenecked by latency, cost, and incentive drift`,
      "Gap Diagnosis: where production breaks first is almost always delay, thin sample support, or a gameable proxy",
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
      "Analogies are teaching pictures with explicit failure boundaries, not formal proofs",
    ],
    limit: "sample_support",
    speakerNotes:
      "Close with intellectual honesty. Walk through the Export Checklist and remind reviewers that no external claim ships until the Meaning Review gate flips.",
    doesNotShow: [
      "Final peer-reviewed or human-approved external claims (claims_allowed: false until Meaning Review).",
      "Unverified vendor benchmark claims or hardware projections without pinned SHA-256 evidence.",
      "Guarantees that an everyday analogy preserves every edge case of the formal theorem or production system.",
      "Live production telemetry — all counts reflect the pinned repository snapshots indexed at build time.",
    ],
  };

  return [slide1, slide2, ...limitSlides, slide9, slide10];
}

export function renderKeynoteMarkdown(
  data: ConferencePageData,
  slides: readonly ConferenceSlide[],
): string {
  const lines: string[] = [
    "# Frontier Signal Atlas · Conference Keynote Deck",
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
    `1. **Design Change (What Changed):** ${topic.solutionApproach || "Not recorded."}`,
    `2. **Immediate Mechanism (Why It Helps):** ${topic.mechanism || "Not recorded."}`,
    `3. **Fundamental Limit (${limitLabel}):** ${topic.whyMatters || "Not recorded."}`,
    `4. **Everyday Physical Picture:** ${topic.simplePicture || "Not recorded."}`,
    `5. **Disproof Test:** ${topic.disproofTest || "Not recorded."}`,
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
