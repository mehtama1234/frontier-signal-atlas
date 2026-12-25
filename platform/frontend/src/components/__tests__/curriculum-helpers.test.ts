import { describe, expect, it } from "vitest";
import rawConstellationData from "../../data/course-constellation.json";
import rawLandscapeData from "../../data/frontier-landscape.json";
import {
  BANNED_ANALOGY_PHRASES,
  BANNED_CLICHES,
  BANNED_VAGUE_WORDS,
  CURRICULUM_LIMIT_ORDER,
  computeMasteryProgress,
  findAnalogyPhrases,
  findBannedCliches,
  findVagueWords,
  projectCurriculumPageData,
  renderCurriculumMarkdown,
  type RawCurriculumConstellationInput,
  type RawCurriculumLandscapeInput,
} from "../curriculum/curriculumHelpers";

function makeFixtureInputs(): {
  constellation: RawCurriculumConstellationInput;
  landscape: RawCurriculumLandscapeInput;
} {
  const constellation: RawCurriculumConstellationInput = {
    claims_allowed: false,
    summary: {
      total_repos: 44,
      repos_with_packets: 37,
      total_packets: 582,
      total_labs: 378,
      limit_counts: {
        information: 145,
        waiting_or_movement: 96,
        boundary_constraint: 130,
        feedback_or_delay: 75,
        sample_support: 73,
        incentive_or_proxy_gap: 63,
      },
    },
    packets: [
      { repo: "eigensteve-concepts-research", fundamental_limit: "information" },
      { repo: "eigensteve-concepts-research", fundamental_limit: "information" },
      { repo: "mit-mmai-concepts-research", fundamental_limit: "information" },
      { repo: "mit-65940-efficient-ai-concepts-research", fundamental_limit: "waiting_or_movement" },
      { repo: "topology-geometry-course-concepts-research", fundamental_limit: "boundary_constraint" },
      { repo: "upenn-cis6280-world-models-concepts-research", fundamental_limit: "feedback_or_delay" },
      { repo: "stanford-aa203-optimal-learning-control-concepts-research", fundamental_limit: "sample_support" },
      { repo: "rl-first-principles", fundamental_limit: "incentive_or_proxy_gap" },
    ],
  };

  const landscape: RawCurriculumLandscapeInput = {
    claims_allowed: false,
    summary: {
      total_topics: 6,
      total_subtopics: 24,
    },
    topics: [
      {
        id: "scientific_discovery_and_structure_recovery",
        title: "Scientific Discovery & Structure Recovery",
        subtopic_count: 3,
        limits: ["information"],
        subtopics: [{ fundamental_limit: "information" }, { fundamental_limit: "information" }],
      },
      {
        id: "efficient_ai_systems_and_hardware_codesign",
        title: "Efficient AI Systems & Hardware Co-Design",
        subtopic_count: 10,
        limits: ["waiting_or_movement"],
        subtopics: [{ fundamental_limit: "waiting_or_movement" }],
      },
      {
        id: "collective_dynamics_and_phase_transitions",
        title: "Collective Dynamics & Phase Transitions",
        subtopic_count: 3,
        limits: ["boundary_constraint"],
        subtopics: [{ fundamental_limit: "boundary_constraint" }],
      },
      {
        id: "physical_ai_control_and_world_models",
        title: "Physical AI, Control & World Models",
        subtopic_count: 6,
        limits: ["feedback_or_delay"],
        subtopics: [{ fundamental_limit: "feedback_or_delay" }],
      },
      {
        id: "information_limits_convexity_and_causal_rigor",
        title: "Information Limits, Convexity & Causal Rigor",
        subtopic_count: 4,
        limits: ["sample_support"],
        subtopics: [{ fundamental_limit: "sample_support" }],
      },
      {
        id: "test_time_compute_and_self_improvement",
        title: "Test-Time Compute, Search & Self-Improvement",
        subtopic_count: 5,
        limits: ["incentive_or_proxy_gap"],
        subtopics: [{ fundamental_limit: "incentive_or_proxy_gap" }],
      },
    ],
  };

  return { constellation, landscape };
}

describe("projectCurriculumPageData", () => {
  it("projects all 6 progressive modules in fundamental limit order from fixture data", () => {
    const { constellation, landscape } = makeFixtureInputs();
    const data = projectCurriculumPageData(constellation, landscape);

    expect(data.claimsAllowed).toBe(false);
    expect(data.reviewStatus).toBe("draft_awaiting_meaning_review");
    expect(data.totalRepos).toBe(44);
    expect(data.totalPackets).toBe(582);
    expect(data.totalLabs).toBe(378);
    expect(data.modules).toHaveLength(6);

    expect(data.modules.map((m) => m.limit)).toEqual([...CURRICULUM_LIMIT_ORDER]);
    expect(data.modules.map((m) => m.number)).toEqual([1, 2, 3, 4, 5, 6]);

    // Module 1: information
    expect(data.modules[0].title).toBe("Information & Representation");
    expect(data.modules[0].packetCount).toBe(145);
    expect(data.modules[0].repoNames[0]).toBe("eigensteve-concepts-research");
    expect(data.modules[0].repoNames[1]).toBe("mit-mmai-concepts-research");
    expect(data.modules[0].topics.map((t) => t.id)).toEqual([
      "scientific_discovery_and_structure_recovery",
    ]);

    // Module 6: incentive_or_proxy_gap
    expect(data.modules[5].title).toBe("Incentives, Verifiers & Autonomous Agents");
    expect(data.modules[5].packetCount).toBe(63);
    expect(data.modules[5].repoNames).toContain("rl-first-principles");
    expect(data.modules[5].prototypeHref).toBe("/prototypes");
  });

  it("organizes the real pinned constellation (44 repos, 582 briefs, 378 labs) and landscape (20 topics, 97 subtopics)", () => {
    const data = projectCurriculumPageData(
      rawConstellationData as RawCurriculumConstellationInput,
      rawLandscapeData as RawCurriculumLandscapeInput,
    );

    expect(data.claimsAllowed).toBe(false);
    expect(data.totalRepos).toBe(44);
    expect(data.totalPackets).toBe(582);
    expect(data.totalLabs).toBe(378);
    expect(data.totalTopics).toBe(20);
    expect(data.totalSubtopics).toBe(97);
    expect(data.modules).toHaveLength(6);

    const assignedTopics = data.modules.reduce((sum, m) => sum + m.topics.length, 0);
    const assignedSubtopics = data.modules.reduce(
      (sum, m) => sum + m.topics.reduce((s, t) => s + t.subtopicCount, 0),
      0,
    );
    const assignedPackets = data.modules.reduce((sum, m) => sum + m.packetCount, 0);

    expect(assignedTopics).toBe(20);
    expect(assignedSubtopics).toBe(97);
    expect(assignedPackets).toBe(582);

    const UNEXPLAINED_JARGON = [
      "kv cache",
      "all-reduce",
      "prefill",
      "decode",
      "rollout drift",
      "covariate shift",
      "proxy overoptimization",
      "actuation",
      "memory bus",
      "off-chip",
      "open-loop",
      "lossy",
      "controller gain",
      "allowlist",
      "batch size 1",
    ];

    for (const mod of data.modules) {
      expect(mod.repoNames.length).toBeGreaterThan(0);
      expect(mod.topics.length).toBeGreaterThan(0);
      expect(mod.plainQuestion.length).toBeGreaterThan(20);
      expect(mod.capstoneDisproofCheck.length).toBeGreaterThan(20);
      expect(mod.prototypeHref).toBe("/prototypes");
      expect(["quant", "serving", "edge", "cluster", "visual"]).toContain(mod.rooflineTab);

      const combinedProse = [
        mod.title,
        mod.plainQuestion,
        mod.whyProblem,
        mod.whyHard,
        mod.whatChanges,
        mod.rooflineFamily,
        mod.capstoneDisproofCheck,
      ].join(" ");
      expect(findBannedCliches(combinedProse)).toEqual([]);
      expect(findVagueWords(combinedProse)).toEqual([]);
      expect(findAnalogyPhrases(combinedProse)).toEqual([]);
      const lower = combinedProse.toLowerCase();
      for (const term of UNEXPLAINED_JARGON) {
        expect(lower).not.toContain(term);
      }
    }
  });
});

describe("computeMasteryProgress", () => {
  it("computes accurate completed counts and percentages across edge cases", () => {
    expect(computeMasteryProgress([], 6)).toEqual({ completed: 0, total: 6, pct: 0 });
    expect(computeMasteryProgress(["information", "waiting_or_movement"], 6)).toEqual({
      completed: 2,
      total: 6,
      pct: 33,
    });
    expect(computeMasteryProgress(["information", "information", "  "], 6)).toEqual({
      completed: 1,
      total: 6,
      pct: 17,
    });
    expect(computeMasteryProgress(new Set(CURRICULUM_LIMIT_ORDER), 6)).toEqual({
      completed: 6,
      total: 6,
      pct: 100,
    });
    expect(
      computeMasteryProgress(["a", "b", "c", "d", "e", "f", "g"], 6),
    ).toEqual({ completed: 6, total: 6, pct: 100 });
    expect(computeMasteryProgress(["information"], 0)).toEqual({
      completed: 0,
      total: 0,
      pct: 0,
    });
  });
});

describe("renderCurriculumMarkdown", () => {
  it("exports all 6 modules with claims_allowed: false and zero banned cliches, analogies, or vague words", () => {
    const data = projectCurriculumPageData(
      rawConstellationData as RawCurriculumConstellationInput,
      rawLandscapeData as RawCurriculumLandscapeInput,
    );
    const md = renderCurriculumMarkdown(data);

    expect(md).toContain("claims_allowed: false");
    expect(md).toContain("draft_awaiting_meaning_review");
    expect(md).toContain("44 course repositories");
    expect(md).toContain("582 Why-Ladder briefs");
    expect(md).toContain("378 interactive labs");
    expect(md).toContain("20 frontier topics (97 subtopics)");

    for (const mod of data.modules) {
      expect(md).toContain(`## Module ${mod.number}: ${mod.title}`);
      expect(md).toContain(mod.limit);
      expect(md).toContain(mod.whyProblem);
      expect(md).toContain(mod.whyHard);
      expect(md).toContain(mod.whatChanges);
      expect(md).toContain(mod.capstoneDisproofCheck);
    }

    expect(BANNED_CLICHES.length).toBe(8);
    expect(BANNED_VAGUE_WORDS.length).toBe(6);
    expect(BANNED_ANALOGY_PHRASES.length).toBeGreaterThan(10);
    expect(findBannedCliches(md)).toEqual([]);
    expect(findVagueWords(md)).toEqual([]);
    expect(findAnalogyPhrases(md)).toEqual([]);

    for (const vague of BANNED_VAGUE_WORDS) {
      expect(findVagueWords(`This model is ${vague} here.`)).toContain(vague);
    }
    for (const analogy of BANNED_ANALOGY_PHRASES) {
      expect(findAnalogyPhrases(`Consider ${analogy} in this case.`)).toContain(analogy);
    }
  });
});
