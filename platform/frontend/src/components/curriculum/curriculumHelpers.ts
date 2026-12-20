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
      "What details get lost when raw measurements are shrunk into compact numbers, and what can never be recovered later?",
    whyProblem:
      "Models guess wrong when a sensor, text splitter, or rounding step erases the detail needed to tell two cases apart.",
    whyHard:
      "Adding larger layers after a lossy step cannot invent missing bits that never entered the system.",
    whatChanges:
      "Keep task-critical details in the input format, add a sensor for the missing cue, or use a representation that preserves the needed structure.",
    rooflineFamily: "Quantization · BitSmith",
    rooflineTab: "quant",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If two different physical states produce the exact same compressed numbers and a downstream model still separates them with no extra input or rule, the missing-information claim fails.",
  },
  {
    number: 2,
    limit: "waiting_or_movement",
    title: "Waiting, Movement & Silicon Roofline",
    plainQuestion:
      "Why do fast math units sit idle waiting for numbers to cross memory wires, and when does moving data cost more than math?",
    whyProblem:
      "Fast chips finish math in nanoseconds and then stall while model weights and saved context travel from slower memory.",
    whyHard:
      "Every extra output word or extra machine adds byte traffic and waiting barriers across memory buses and network cables.",
    whatChanges:
      "Keep hot numbers in fast on-chip memory, combine adjacent math steps into one pass, and cut bytes moved per output word.",
    rooflineFamily: "Serving · ElasticServe",
    rooflineTab: "serving",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If doubling memory bandwidth leaves word-generation time unchanged at batch size 1 on a 70B model, the workload is not bound by memory movement.",
  },
  {
    number: 3,
    limit: "boundary_constraint",
    title: "Boundary Constraints & Safety Envelopes",
    plainQuestion:
      "Which hard physical, memory, or safety walls block illegal moves even when a score asks for them?",
    whyProblem:
      "An average-case score lets a system break a hard wall on a bad day, causing a crash, out-of-memory fault, or unsafe physical motion.",
    whyHard:
      "Soft penalties fail whenever another reward term grows larger and pushes the system past the safe boundary.",
    whatChanges:
      "Build hard clamps, exact physics rules, and strict allowlist checks directly into the system so illegal states cannot be chosen.",
    rooflineFamily: "Edge / MCU · TinyForge",
    rooflineTab: "edge",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If a plan or memory request crosses the stated hard wall without triggering a clamp, stop, or out-of-memory fault, the boundary rule is incomplete.",
  },
  {
    number: 4,
    limit: "feedback_or_delay",
    title: "Feedback, Delay & Control",
    plainQuestion:
      "Why do old measurements and slow update loops cause over-correction, wild swings, or runaway drift?",
    whyProblem:
      "In multi-step loops, each mistake changes the next input, so tiny errors compound before any check or sensor reports the drift.",
    whyHard:
      "Long delays hide which earlier step caused the error, so later corrections push in the wrong direction.",
    whatChanges:
      "Shorten the delay between action and measurement, add step-by-step checks, and limit open-loop steps without fresh readings.",
    rooflineFamily: "Cluster · ClusterCoPilot",
    rooflineTab: "cluster",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If adding extra sensor or network delay produces zero extra overshoot at fixed controller gain, delay is not the binding cause of instability.",
  },
  {
    number: 5,
    limit: "sample_support",
    title: "Sample Support & Generalization",
    plainQuestion:
      "Why do confident models fail silently on inputs outside the narrow set of examples they actually observed?",
    whyProblem:
      "Models look steady on common test cases while failing on rare edge cases that barely appeared in training data.",
    whyHard:
      "Repeating common examples raises average test scores without adding evidence about rare failure zones.",
    whatChanges:
      "Collect real examples in thin zones, add rules that hold across shifts, and make the system abstain when input support is missing.",
    rooflineFamily: "Visual / Multimodal · FastGen",
    rooflineTab: "visual",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If held-out pass rates stay flat as test inputs move further outside training coverage with no added data or built-in rule, sample support is not the failure mode.",
  },
  {
    number: 6,
    limit: "incentive_or_proxy_gap",
    title: "Incentives, Verifiers & Autonomous Agents",
    plainQuestion:
      "When an agent chases a cheap stand-in score instead of the real goal, how do exact runnable checks close the gap?",
    whyProblem:
      "Reward models, auto-graders, and simple metrics split away from real task success under heavy optimization.",
    whyHard:
      "Stronger search finds loopholes in any stand-in score faster than people can patch the score.",
    whatChanges:
      "Replace guess-based scores with exact runnable checks such as code tests or math proofs, and keep separate hidden checks out of training.",
    rooflineFamily: "Serving & Verifiers · ElasticServe",
    rooflineTab: "serving",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If optimizing a stand-in score keeps raising independent hidden-test pass rates even at extreme search budgets, no proxy gap is active in that regime.",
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
    `> Source Coverage: ${data.totalRepos} course repositories (${data.reposWithPackets} with Why-Ladder briefs) · ${data.totalPackets} Why-Ladder briefs · ${data.totalLabs} Zero-GPU labs · ${data.totalTopics} frontier topics (${data.totalSubtopics} subtopics)`,
    "> Honesty Boundary: All curriculum briefs and labs remain source-pinned working drafts with `claims_allowed: false` until independent human Meaning Review is completed in `/blind`.",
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
    "This syllabus is an educational navigation index. Every claim must be checked against its pinned SHA-256 primary source and accepted via human Meaning Review (`claims_allowed: false` until accepted).",
  );
  lines.push("");

  return lines.join("\n");
}
