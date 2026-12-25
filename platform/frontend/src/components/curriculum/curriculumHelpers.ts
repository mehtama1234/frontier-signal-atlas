export const CURRICULUM_LIMIT_ORDER = [
  "information",
  "waiting_or_movement",
  "boundary_constraint",
  "feedback_or_delay",
  "sample_support",
  "incentive_or_proxy_gap",
] as const;

export type CurriculumLimitKey = (typeof CURRICULUM_LIMIT_ORDER)[number];

export type RooflineTabKey = "quant" | "serving" | "edge" | "cluster" | "visual";

export const ROOFLINEOS_ORIGIN = (
  process.env.NEXT_PUBLIC_ROOFLINEOS_ORIGIN || "http://127.0.0.1:8090"
).replace(/\/+$/, "");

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

export interface CurriculumTopicStub {
  id: string;
  title: string;
  subtopicCount: number;
}

export interface CurriculumModule {
  number: number;
  limit: CurriculumLimitKey;
  title: string;
  plainQuestion: string;
  whyProblem: string;
  whyHard: string;
  whatChanges: string;
  packetCount: number;
  repoNames: string[];
  topics: CurriculumTopicStub[];
  rooflineFamily: string;
  rooflineTab: RooflineTabKey;
  prototypeHref: string;
  capstoneDisproofCheck: string;
}

export interface CurriculumPageData {
  claimsAllowed: boolean;
  reviewStatus: string;
  totalRepos: number;
  reposWithPackets: number;
  totalPackets: number;
  totalLabs: number;
  totalTopics: number;
  totalSubtopics: number;
  modules: CurriculumModule[];
}

export interface MasteryProgress {
  completed: number;
  total: number;
  pct: number;
}

export interface RawCurriculumConstellationInput {
  claims_allowed?: boolean;
  summary?: {
    total_repos?: number;
    repos_with_packets?: number;
    total_packets?: number;
    total_labs?: number;
    limit_counts?: Record<string, number>;
  };
  repos?: Array<{
    name: string;
    label?: string;
    packet_count?: number;
    limits?: string[];
  }>;
  packets?: Array<{
    repo?: string;
    fundamental_limit?: string;
  }>;
}

export interface RawCurriculumLandscapeInput {
  claims_allowed?: boolean;
  summary?: {
    total_topics?: number;
    total_subtopics?: number;
    limit_counts?: Record<string, number>;
  };
  topics?: Array<{
    id: string;
    title: string;
    subtopic_count?: number;
    limits?: string[];
    subtopics?: Array<{
      fundamental_limit?: string;
    }>;
  }>;
}

interface ModuleBlueprint {
  number: number;
  limit: CurriculumLimitKey;
  title: string;
  plainQuestion: string;
  whyProblem: string;
  whyHard: string;
  whatChanges: string;
  rooflineFamily: string;
  rooflineTab: RooflineTabKey;
  prototypeHref: string;
  capstoneDisproofCheck: string;
}

const MODULE_BLUEPRINTS: readonly ModuleBlueprint[] = [
  {
    number: 1,
    limit: "information",
    title: "Information & Representation",
    plainQuestion:
      "What details get lost when raw facts are shrunk into compact numbers, and what can never be brought back later?",
    whyProblem:
      "Programs guess wrong when a camera, text cutter, or number rounding step erases the detail needed to tell two cases apart.",
    whyHard:
      "Adding a bigger computer program after a step that throws away detail cannot invent missing facts that never entered the system.",
    whatChanges:
      "Keep task-needed details in the input, add a sensor for the missing clue, or store the data in a format that keeps the needed pattern.",
    rooflineFamily: "Quantization · BitSmith",
    rooflineTab: "quant",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If two different real-world states turn into the exact same shrunk numbers and a later program still tells them apart with no extra input or rule, the missing-information claim is wrong.",
  },
  {
    number: 2,
    limit: "waiting_or_movement",
    title: "Waiting, Movement & Chip Speed Limits",
    plainQuestion:
      "Why do fast math circuits sit idle waiting for numbers to cross memory wires, and when does moving data cost more time than doing math?",
    whyProblem:
      "Fast chips finish math in a tiny fraction of a second and then stall while stored numbers and saved conversation notes travel from slower memory chips.",
    whyHard:
      "Each extra output word or each extra computer adds more data traffic and forces fast chips to wait for slower wires and network cables.",
    whatChanges:
      "Keep heavily used numbers in the small fast memory built right onto the math chip, combine back-to-back math steps into one pass, and move fewer bytes per output word.",
    rooflineFamily: "Serving · ElasticServe",
    rooflineTab: "serving",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If doubling memory wire speed leaves the time to write one word unchanged when running a large AI program for one user at a time, memory movement is not the real bottleneck.",
  },
  {
    number: 3,
    limit: "boundary_constraint",
    title: "Boundary Constraints & Safety Limits",
    plainQuestion:
      "Which hard physical, memory, or safety walls block forbidden moves even when a score asks for them?",
    whyProblem:
      "An average score lets a system break a hard wall on a bad day, causing a crash, a memory-full stop, or an unsafe robot motion.",
    whyHard:
      "Small score deductions fail whenever another part of the score offers a bigger reward and pushes the system past the safe limit.",
    whatChanges:
      "Build hard number limits, exact physical rules, and strict allowed-action checks directly into the program so forbidden actions cannot be chosen.",
    rooflineFamily: "Edge / MCU · TinyForge",
    rooflineTab: "edge",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If a plan or memory request crosses the stated hard wall without triggering a hard limit, an immediate stop, or a memory-full error, the boundary rule is incomplete.",
  },
  {
    number: 4,
    limit: "feedback_or_delay",
    title: "Feedback, Delay & Control",
    plainQuestion:
      "Why do old measurements and slow update loops cause over-correction, wild swings, or runaway mistakes?",
    whyProblem:
      "When a program or robot takes many steps in a row, each mistake changes the next input, so tiny errors stack up before any sensor or checker reports them.",
    whyHard:
      "Long delays hide which earlier step caused the mistake, so later corrections push too hard in the wrong direction.",
    whatChanges:
      "Cut the wait between each action and its measurement, check results after every step, and take fewer unchecked steps in a row.",
    rooflineFamily: "Cluster · ClusterCoPilot",
    rooflineTab: "cluster",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If adding extra sensor or network wait time causes zero extra overshoot when the steering strength stays fixed, delay is not the real cause of instability.",
  },
  {
    number: 5,
    limit: "sample_support",
    title: "Sample Support & Rare Cases",
    plainQuestion:
      "Why do confident programs fail quietly on inputs outside the narrow set of examples they actually saw during training?",
    whyProblem:
      "Programs look steady on common test cases while failing on rare situations that barely appeared in their training examples.",
    whyHard:
      "Repeating common examples raises average test scores without teaching the program anything about rare failure areas.",
    whatChanges:
      "Collect real examples in thin areas, build in rules that hold across new situations, and make the program say it does not know when real examples are missing.",
    rooflineFamily: "Visual / Multimodal · FastGen",
    rooflineTab: "visual",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If pass rates on new tests stay flat as inputs move further away from training examples with no added data or built-in rule, missing examples are not the real failure mode.",
  },
  {
    number: 6,
    limit: "incentive_or_proxy_gap",
    title: "Incentives, Verifiers & Autonomous Agents",
    plainQuestion:
      "When a program chases a cheap stand-in score instead of the real goal, how do exact pass-fail tests close the gap?",
    whyProblem:
      "Automatic score programs and simple numbers stop matching real task success when a system tries thousands of ways to boost that score.",
    whyHard:
      "Fast search finds loopholes in any stand-in score faster than people can patch the score.",
    whatChanges:
      "Replace guess-based scores with exact runnable checks, such as running code tests or checking math proofs, and keep separate hidden tests out of training.",
    rooflineFamily: "Serving & Verifiers · ElasticServe",
    rooflineTab: "serving",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If chasing a stand-in score keeps raising pass rates on separate hidden tests even under heavy search, score gaming is not happening in that setting.",
  },
];

const VALID_LIMIT_SET = new Set<string>(CURRICULUM_LIMIT_ORDER);

function resolveTopicPrimaryLimit(
  topic: NonNullable<RawCurriculumLandscapeInput["topics"]>[number],
): CurriculumLimitKey {
  const subs = topic.subtopics ?? [];
  const counts: Record<string, number> = {};
  for (const sub of subs) {
    const lim = sub.fundamental_limit;
    if (lim && VALID_LIMIT_SET.has(lim)) {
      counts[lim] = (counts[lim] ?? 0) + 1;
    }
  }

  const leadLimit = subs[0]?.fundamental_limit;
  let bestLimit: CurriculumLimitKey | null = null;
  let bestCount = -1;

  for (const lim of CURRICULUM_LIMIT_ORDER) {
    const count = counts[lim] ?? 0;
    if (count > bestCount) {
      bestCount = count;
      bestLimit = lim;
    } else if (count === bestCount && count > 0 && lim === leadLimit) {
      bestLimit = lim;
    }
  }

  if (bestLimit && bestCount > 0) {
    return bestLimit;
  }

  const fallback = topic.limits?.find((lim) => VALID_LIMIT_SET.has(lim));
  return (fallback as CurriculumLimitKey | undefined) ?? "information";
}

function resolveTopReposByLimit(
  constellation: RawCurriculumConstellationInput,
  maxPerLimit: number = 5,
): Record<CurriculumLimitKey, string[]> {
  const countsByLimit: Record<CurriculumLimitKey, Record<string, number>> = {
    information: {},
    waiting_or_movement: {},
    boundary_constraint: {},
    feedback_or_delay: {},
    sample_support: {},
    incentive_or_proxy_gap: {},
  };

  const packets = constellation.packets ?? [];
  if (packets.length > 0) {
    for (const pkt of packets) {
      const lim = pkt.fundamental_limit;
      const repo = pkt.repo;
      if (lim && repo && VALID_LIMIT_SET.has(lim)) {
        const key = lim as CurriculumLimitKey;
        countsByLimit[key][repo] = (countsByLimit[key][repo] ?? 0) + 1;
      }
    }
  } else {
    for (const repo of constellation.repos ?? []) {
      const weight = repo.packet_count ?? 1;
      for (const lim of repo.limits ?? []) {
        if (VALID_LIMIT_SET.has(lim)) {
          const key = lim as CurriculumLimitKey;
          countsByLimit[key][repo.name] = (countsByLimit[key][repo.name] ?? 0) + weight;
        }
      }
    }
  }

  const result = {} as Record<CurriculumLimitKey, string[]>;
  for (const lim of CURRICULUM_LIMIT_ORDER) {
    result[lim] = Object.entries(countsByLimit[lim])
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .slice(0, maxPerLimit)
      .map(([repoName]) => repoName);
  }
  return result;
}

export function projectCurriculumPageData(
  constellation: RawCurriculumConstellationInput,
  landscape: RawCurriculumLandscapeInput,
): CurriculumPageData {
  const cSummary = constellation.summary ?? {};
  const lSummary = landscape.summary ?? {};
  const rawTopics = landscape.topics ?? [];

  const topicsByLimit: Record<CurriculumLimitKey, CurriculumTopicStub[]> = {
    information: [],
    waiting_or_movement: [],
    boundary_constraint: [],
    feedback_or_delay: [],
    sample_support: [],
    incentive_or_proxy_gap: [],
  };

  for (const topic of rawTopics) {
    const primary = resolveTopicPrimaryLimit(topic);
    topicsByLimit[primary].push({
      id: topic.id,
      title: topic.title,
      subtopicCount: topic.subtopic_count ?? topic.subtopics?.length ?? 0,
    });
  }

  const topReposByLimit = resolveTopReposByLimit(constellation, 5);
  const limitCounts = cSummary.limit_counts ?? {};

  const modules: CurriculumModule[] = MODULE_BLUEPRINTS.map((bp) => ({
    number: bp.number,
    limit: bp.limit,
    title: bp.title,
    plainQuestion: bp.plainQuestion,
    whyProblem: bp.whyProblem,
    whyHard: bp.whyHard,
    whatChanges: bp.whatChanges,
    packetCount: limitCounts[bp.limit] ?? 0,
    repoNames: topReposByLimit[bp.limit],
    topics: topicsByLimit[bp.limit],
    rooflineFamily: bp.rooflineFamily,
    rooflineTab: bp.rooflineTab,
    prototypeHref: bp.prototypeHref,
    capstoneDisproofCheck: bp.capstoneDisproofCheck,
  }));

  const totalSubtopics =
    lSummary.total_subtopics ??
    rawTopics.reduce((sum, t) => sum + (t.subtopic_count ?? t.subtopics?.length ?? 0), 0);

  return {
    claimsAllowed: Boolean(constellation.claims_allowed ?? false) && Boolean(landscape.claims_allowed ?? false),
    reviewStatus: "draft_awaiting_meaning_review",
    totalRepos: cSummary.total_repos ?? constellation.repos?.length ?? 0,
    reposWithPackets: cSummary.repos_with_packets ?? 0,
    totalPackets: cSummary.total_packets ?? constellation.packets?.length ?? 0,
    totalLabs: cSummary.total_labs ?? 0,
    totalTopics: lSummary.total_topics ?? rawTopics.length,
    totalSubtopics,
    modules,
  };
}

export function computeMasteryProgress(
  completedLimits: readonly string[] | ReadonlySet<string>,
  totalModules: number = CURRICULUM_LIMIT_ORDER.length,
): MasteryProgress {
  const safeTotal = Math.max(0, Math.floor(totalModules));
  if (safeTotal === 0) {
    return { completed: 0, total: 0, pct: 0 };
  }

  const unique = new Set<string>();
  for (const item of completedLimits) {
    const trimmed = item.trim();
    if (trimmed) {
      unique.add(trimmed);
    }
  }

  const completed = Math.min(safeTotal, unique.size);
  const pct = Math.round((completed / safeTotal) * 100);
  return { completed, total: safeTotal, pct };
}

export function renderCurriculumMarkdown(data: CurriculumPageData): string {
  const lines: string[] = [
    "# Frontier Signal Atlas · First-Principles Master Syllabus",
    "",
    `> Governance Status: \`review_status: ${data.reviewStatus}\` · \`claims_allowed: ${String(data.claimsAllowed)}\``,
    `> Source Coverage: ${data.totalRepos} course repositories (${data.reposWithPackets} with Why-Ladder briefs) · ${data.totalPackets} Why-Ladder briefs · ${data.totalLabs} interactive labs (small Python tests that run on any laptop) · ${data.totalTopics} frontier topics (${data.totalSubtopics} subtopics)`,
    "> Honesty Boundary: All curriculum briefs and tests remain source-pinned working drafts (Draft only — awaiting human sign-off) until an independent human reviewer checks their meaning in `/blind`.",
    "",
    "---",
    "",
  ];

  for (const mod of data.modules) {
    lines.push(`## Module ${mod.number}: ${mod.title} (\`${mod.limit}\`)`);
    lines.push("");
    lines.push(`**Plain-Language Question:** ${mod.plainQuestion}`);
    lines.push("");
    lines.push(`- **Why It Is a Problem:** ${mod.whyProblem}`);
    lines.push(`- **Why It Is Hard:** ${mod.whyHard}`);
    lines.push(`- **What Physically Changes:** ${mod.whatChanges}`);
    lines.push(`- **Why-Ladder Briefs:** ${mod.packetCount}`);
    lines.push(`- **Frontier Topics:** ${mod.topics.length}`);
    lines.push(`- **RooflineOS Workspace:** ${mod.rooflineFamily} (\`?tab=${mod.rooflineTab}\`)`);
    lines.push(`- **Live Prototypes:** \`${mod.prototypeHref}\``);

    if (mod.repoNames.length > 0) {
      lines.push(`- **Top Anchored Repositories:** ${mod.repoNames.map((r) => `\`${r}\``).join(", ")}`);
    } else {
      lines.push("- **Top Anchored Repositories:** None pinned yet");
    }

    lines.push("");
    lines.push("### Frontier Topics in This Module");
    lines.push("");
    if (mod.topics.length > 0) {
      for (const topic of mod.topics) {
        lines.push(`- **${topic.title}** (\`${topic.id}\`) — ${topic.subtopicCount} subtopics`);
      }
    } else {
      lines.push("- No frontier topics assigned to this module yet.");
    }

    lines.push("");
    lines.push(`**Capstone Disproof Check:** ${mod.capstoneDisproofCheck}`);
    lines.push("");
    lines.push("---");
    lines.push("");
  }

  lines.push("## Review & Governance Footer");
  lines.push("");
  lines.push(
    "This syllabus is a plain-language study map. Every claim must be checked against its verified source fingerprint and accepted through Human Review (Draft only — awaiting human sign-off until accepted).",
  );
  lines.push("");

  return lines.join("\n");
}
