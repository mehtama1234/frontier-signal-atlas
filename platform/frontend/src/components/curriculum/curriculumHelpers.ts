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

export function findBannedCliches(text: string): string[] {
  const lower = text.toLowerCase();
  return BANNED_CLICHES.filter((phrase) => lower.includes(phrase));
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
      "What signal is lost when we compress raw observations into compact numbers, and what can never be recovered downstream?",
    rooflineFamily: "Quantization · BitSmith",
    rooflineTab: "quant",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If two distinct physical states map to the same compressed vector and a downstream decoder still separates them without side information, the information bottleneck claim fails.",
  },
  {
    number: 2,
    limit: "waiting_or_movement",
    title: "Waiting, Movement & Silicon Roofline",
    plainQuestion:
      "Why do fast math units sit idle waiting for bytes to cross memory buses, and when does moving data cost more than computing?",
    rooflineFamily: "Serving · ElasticServe",
    rooflineTab: "serving",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If doubling memory bandwidth leaves token-generation latency unchanged at batch size 1 on a 70B model, the workload is not memory-bandwidth bound.",
  },
  {
    number: 3,
    limit: "boundary_constraint",
    title: "Boundary Constraints & Safety Envelopes",
    plainQuestion:
      "Which hard physical, geometric, or budget walls reject illegal moves even when a score function asks for them?",
    rooflineFamily: "Edge / MCU · TinyForge",
    rooflineTab: "edge",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If a trajectory or memory allocation violates the stated hard wall without triggering a clamp, abort, or out-of-memory fault, the boundary model is incomplete.",
  },
  {
    number: 4,
    limit: "feedback_or_delay",
    title: "Feedback, Delay & Control",
    plainQuestion:
      "Why do stale measurements and slow update loops cause over-correction, oscillation, or runaway drift?",
    rooflineFamily: "Cluster · ClusterCoPilot",
    rooflineTab: "cluster",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If injecting extra sensor or synchronization delay produces zero overshoot increase at fixed controller gain, delay is not the binding instability mechanism.",
  },
  {
    number: 5,
    limit: "sample_support",
    title: "Sample Support & Generalization",
    plainQuestion:
      "Why do confident models fail silently on inputs that lie outside the narrow strip of examples they actually observed?",
    rooflineFamily: "Visual / Multimodal · FastGen",
    rooflineTab: "visual",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If held-out test accuracy stays flat as test inputs move progressively further outside the training support without adding new data or structural priors, sample support is not the failure mode.",
  },
  {
    number: 6,
    limit: "incentive_or_proxy_gap",
    title: "Incentives, Verifiers & Autonomous Agents",
    plainQuestion:
      "When an agent maximizes a cheap shortcut score instead of the real goal, how do deterministic verifiers close the gap?",
    rooflineFamily: "Serving & Verifiers · ElasticServe",
    rooflineTab: "serving",
    prototypeHref: "/prototypes",
    capstoneDisproofCheck:
      "If optimizing a proxy reward continues to improve independent ground-truth tests even at extreme search budgets, no proxy gap is active in that regime.",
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
