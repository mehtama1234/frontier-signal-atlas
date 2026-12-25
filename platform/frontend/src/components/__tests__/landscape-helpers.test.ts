import { describe, expect, it } from "vitest";
import {
  LIMIT_LABELS,
  buildAnchorCourseHref,
  buildConferenceTopicHref,
  collectLimitCounts,
  countMatchingSubtopics,
  filterLandscapeTopics,
  findSubtopicBySlug,
  flattenSubtopics,
  formatLimitLabel,
  formatPinnedSourceHead,
  formatPinnedSourceLine,
  matchesSubtopicQuery,
  projectLandscapeDataset,
  resolveActiveSubtopic,
  type LandscapeDataset,
  type LandscapeSubtopic,
  type LandscapeTopic,
} from "../landscape/landscapeHelpers";

function makeSubtopic(overrides: Partial<LandscapeSubtopic> = {}): LandscapeSubtopic {
  return {
    slug: overrides.slug ?? "rlvr-verifiable-reasoning",
    topic_id: overrides.topic_id ?? "test_time_compute",
    topic_title: overrides.topic_title ?? "Test-Time Compute & Search",
    title: overrides.title ?? "Verifiable-Reward RL for Reasoning Models",
    maturity: overrides.maturity ?? "inflecting",
    fundamental_limit: overrides.fundamental_limit ?? "incentive_or_proxy_gap",
    anchor_repo: overrides.anchor_repo ?? "rl-first-principles",
    anchor_path: overrides.anchor_path ?? "source-passes/deepseek-r1.md",
    source_sha256: overrides.source_sha256 ?? "a".repeat(64),
    review_status: overrides.review_status ?? "draft_awaiting_meaning_review",
    claims_allowed: overrides.claims_allowed ?? false,
    research_problem:
      overrides.research_problem ??
      "When can a model check its own work against a strict test without gaming the checker?",
    plain_answer:
      overrides.plain_answer ??
      "The system writes several drafts, checks each against a rule, and copies habits from drafts that pass.",
    solution_approach:
      overrides.solution_approach ??
      "Replace a learned preference model with an automated verifier on checkable tasks.",
    mechanism:
      overrides.mechanism ??
      "Scoring each trace against a prompt group baseline reinforces steps that pass an objective check.",
    why_matters:
      overrides.why_matters ??
      "It narrows the proxy gap on checkable tasks unless the checker has loopholes.",
    simple_picture:
      overrides.simple_picture ??
      "A student practicing math against a grading box that checks the final answer.",
    disproof_test:
      overrides.disproof_test ??
      "Verifier reward rises while held-out accuracy under stricter grading stalls.",
    answer_changing_condition:
      overrides.answer_changing_condition ??
      "Flips when the checker is easy to game or diverges from the real task.",
    three_lenses: overrides.three_lenses ?? {
      academia_signal: "Studies group-relative updates and exploration collapse.",
      industrial_lab_signal: "Samples multiple traces per prompt and scores with a deterministic verifier.",
      industry_signal: "Applied to code and SQL where compilers or tests provide pass-fail checks.",
      gap_diagnosis: "Open-ended enterprise tasks often lack airtight verifiers.",
    },
    plain_language_audit: overrides.plain_language_audit ?? {
      cliche_count: 0,
      circular_why_count: 0,
      avg_sentence_words: 18.2,
      has_sha256: true,
      has_disproof_test: true,
    },
  };
}

function makeTopic(overrides: Partial<LandscapeTopic> = {}): LandscapeTopic {
  const subtopics = overrides.subtopics ?? [makeSubtopic()];
  return {
    id: overrides.id ?? "test_time_compute",
    title: overrides.title ?? "Test-Time Compute & Search",
    subtopic_count: overrides.subtopic_count ?? subtopics.length,
    limits: overrides.limits,
    subtopics,
  };
}

function makeFixtureTopics(): LandscapeTopic[] {
  const s1 = makeSubtopic({
    slug: "rlvr-verifiable-reasoning",
    topic_id: "test_time_compute",
    topic_title: "Test-Time Compute & Search",
    title: "Verifiable-Reward RL",
    fundamental_limit: "incentive_or_proxy_gap",
    research_problem: "How to prevent reward hacking on math checks?",
    solution_approach: "Group-relative updates with exact outcome verifiers.",
    mechanism: "Removes critic network and scores against group mean.",
  });
  const s2 = makeSubtopic({
    slug: "repeated-sampling-coverage",
    topic_id: "test_time_compute",
    topic_title: "Test-Time Compute & Search",
    title: "Repeated Sampling Coverage",
    fundamental_limit: "sample_support",
    research_problem: "Why do extra tries raise pass rate on hard prompts?",
    solution_approach: "Draw many candidate solutions and filter with unit tests.",
    mechanism: "Independent draws expand coverage over low-probability valid paths.",
  });
  const s3 = makeSubtopic({
    slug: "kv-cache-bandwidth",
    topic_id: "inference_systems",
    topic_title: "Inference Systems & Memory",
    title: "KV Cache Memory Bandwidth",
    fundamental_limit: "waiting_or_movement",
    research_problem: "Why does token generation stall on memory movement?",
    solution_approach: "Paged block tables and grouped-query key sharing.",
    mechanism: "Shrinks bytes moved from high-bandwidth memory per decode step.",
  });

  return [
    makeTopic({
      id: "test_time_compute",
      title: "Test-Time Compute & Search",
      subtopic_count: 2,
      limits: ["incentive_or_proxy_gap", "sample_support"],
      subtopics: [s1, s2],
    }),
    makeTopic({
      id: "inference_systems",
      title: "Inference Systems & Memory",
      subtopic_count: 1,
      limits: ["waiting_or_movement"],
      subtopics: [s3],
    }),
  ];
}

describe("landscapeHelpers", () => {
  describe("LIMIT_LABELS and formatLimitLabel", () => {
    it("declares all 6 fundamental limits", () => {
      expect(Object.keys(LIMIT_LABELS)).toEqual([
        "information",
        "waiting_or_movement",
        "feedback_or_delay",
        "sample_support",
        "boundary_constraint",
        "incentive_or_proxy_gap",
      ]);
    });

    it("formats known limit keys and falls back to raw key for unknown values", () => {
      expect(formatLimitLabel("waiting_or_movement")).toBe("Waiting or Movement");
      expect(formatLimitLabel("incentive_or_proxy_gap")).toBe("Incentive or Proxy Gap");
      expect(formatLimitLabel("custom_limit")).toBe("custom_limit");
    });
  });

  describe("flattenSubtopics", () => {
    it("flattens subtopics across all topics in order", () => {
      const topics = makeFixtureTopics();
      const flat = flattenSubtopics(topics);
      expect(flat.map((s) => s.slug)).toEqual([
        "rlvr-verifiable-reasoning",
        "repeated-sampling-coverage",
        "kv-cache-bandwidth",
      ]);
    });

    it("returns an empty array when given no topics", () => {
      expect(flattenSubtopics([])).toEqual([]);
    });
  });

  describe("matchesSubtopicQuery", () => {
    const subtopic = makeSubtopic({
      title: "KV Cache Memory Bandwidth",
      topic_title: "Inference Systems",
      research_problem: "Decode stalls on HBM reads.",
      solution_approach: "Paged block tables.",
      mechanism: "Shrinks bytes moved per step.",
    });

    it("returns true for an empty query", () => {
      expect(matchesSubtopicQuery(subtopic, "")).toBe(true);
    });

    it("matches case-insensitively across title, topic_title, research_problem, solution_approach, and mechanism", () => {
      expect(matchesSubtopicQuery(subtopic, "kv cache")).toBe(true);
      expect(matchesSubtopicQuery(subtopic, "inference systems")).toBe(true);
      expect(matchesSubtopicQuery(subtopic, "hbm reads")).toBe(true);
      expect(matchesSubtopicQuery(subtopic, "paged block")).toBe(true);
      expect(matchesSubtopicQuery(subtopic, "bytes moved")).toBe(true);
    });

    it("returns false when query is absent from all searchable fields", () => {
      expect(matchesSubtopicQuery(subtopic, "quantum gravity")).toBe(false);
    });
  });

  describe("filterLandscapeTopics and countMatchingSubtopics", () => {
    it("returns all topics and subtopics when filters are open", () => {
      const topics = makeFixtureTopics();
      const filtered = filterLandscapeTopics(topics, {
        selectedTopic: "all",
        selectedLimit: "all",
        search: "",
      });
      expect(filtered).toHaveLength(2);
      expect(countMatchingSubtopics(filtered)).toBe(3);
    });

    it("filters by selectedTopic", () => {
      const topics = makeFixtureTopics();
      const filtered = filterLandscapeTopics(topics, {
        selectedTopic: "inference_systems",
        selectedLimit: "all",
        search: "",
      });
      expect(filtered.map((t) => t.id)).toEqual(["inference_systems"]);
      expect(countMatchingSubtopics(filtered)).toBe(1);
    });

    it("filters by selectedLimit and drops topics with zero matching subtopics", () => {
      const topics = makeFixtureTopics();
      const filtered = filterLandscapeTopics(topics, {
        selectedTopic: "all",
        selectedLimit: "sample_support",
        search: "",
      });
      expect(filtered).toHaveLength(1);
      expect(filtered[0].id).toBe("test_time_compute");
      expect(filtered[0].subtopics.map((s) => s.slug)).toEqual(["repeated-sampling-coverage"]);
      expect(countMatchingSubtopics(filtered)).toBe(1);
    });

    it("filters by trimmed case-insensitive search query across fields", () => {
      const topics = makeFixtureTopics();
      const filtered = filterLandscapeTopics(topics, {
        selectedTopic: "all",
        selectedLimit: "all",
        search: "  BYTES MOVED  ",
      });
      expect(filtered).toHaveLength(1);
      expect(filtered[0].subtopics.map((s) => s.slug)).toEqual(["kv-cache-bandwidth"]);
    });

    it("combines topic, limit, and search filters without mutating input topics", () => {
      const topics = makeFixtureTopics();
      const filtered = filterLandscapeTopics(topics, {
        selectedTopic: "test_time_compute",
        selectedLimit: "incentive_or_proxy_gap",
        search: "verifier",
      });
      expect(filtered).toHaveLength(1);
      expect(filtered[0].subtopics.map((s) => s.slug)).toEqual(["rlvr-verifiable-reasoning"]);
      expect(topics[0].subtopics).toHaveLength(2);
    });

    it("returns empty array and count 0 when nothing matches", () => {
      const topics = makeFixtureTopics();
      const filtered = filterLandscapeTopics(topics, {
        selectedTopic: "inference_systems",
        selectedLimit: "sample_support",
        search: "",
      });
      expect(filtered).toEqual([]);
      expect(countMatchingSubtopics(filtered)).toBe(0);
    });
  });

  describe("collectLimitCounts", () => {
    it("counts subtopics across all 6 fundamental limits with zero defaults", () => {
      const counts = collectLimitCounts(makeFixtureTopics());
      expect(counts).toEqual({
        information: 0,
        waiting_or_movement: 1,
        feedback_or_delay: 0,
        sample_support: 1,
        boundary_constraint: 0,
        incentive_or_proxy_gap: 1,
      });
    });

    it("also tallies unexpected limit keys if present", () => {
      const custom = [
        makeTopic({
          subtopics: [makeSubtopic({ slug: "s-custom", fundamental_limit: "other_limit" })],
        }),
      ];
      const counts = collectLimitCounts(custom);
      expect(counts.other_limit).toBe(1);
      expect(counts.information).toBe(0);
    });
  });

  describe("findSubtopicBySlug and resolveActiveSubtopic", () => {
    it("finds a subtopic by exact slug or returns null", () => {
      const flat = flattenSubtopics(makeFixtureTopics());
      expect(findSubtopicBySlug(flat, "kv-cache-bandwidth")?.title).toBe(
        "KV Cache Memory Bandwidth",
      );
      expect(findSubtopicBySlug(flat, "missing-slug")).toBeNull();
      expect(findSubtopicBySlug(flat, "")).toBeNull();
    });

    it("resolves activeSlug first, then first filtered subtopic, then first overall subtopic, then null", () => {
      const topics = makeFixtureTopics();
      const flat = flattenSubtopics(topics);
      const filteredOnlyInference = topics.slice(1);

      expect(resolveActiveSubtopic(flat, filteredOnlyInference, "repeated-sampling-coverage")?.slug).toBe(
        "repeated-sampling-coverage",
      );
      expect(resolveActiveSubtopic(flat, filteredOnlyInference, "nonexistent")?.slug).toBe(
        "kv-cache-bandwidth",
      );
      expect(resolveActiveSubtopic(flat, [], "nonexistent")?.slug).toBe(
        "rlvr-verifiable-reasoning",
      );
      expect(resolveActiveSubtopic([], [], "nonexistent")).toBeNull();
    });
  });

  describe("formatting and URL helpers", () => {
    it("builds encoded anchor course studio href", () => {
      expect(buildAnchorCourseHref("rl-first-principles")).toBe(
        "/studio?repo=rl-first-principles",
      );
      expect(buildAnchorCourseHref("owner/repo with space")).toBe(
        "/studio?repo=owner%2Frepo%20with%20space",
      );
    });

    it("builds encoded conference topic href and falls back on blank input", () => {
      expect(buildConferenceTopicHref("test_time_compute")).toBe(
        "/conference?topic=test_time_compute",
      );
      expect(buildConferenceTopicHref("  world_models  ")).toBe(
        "/conference?topic=world_models",
      );
      expect(buildConferenceTopicHref("topic/with space")).toBe(
        "/conference?topic=topic%2Fwith%20space",
      );
      expect(buildConferenceTopicHref("")).toBe("/conference");
      expect(buildConferenceTopicHref("   ")).toBe("/conference");
    });

    it("formats pinned source head and line with safe fallbacks", () => {
      expect(formatPinnedSourceHead("rl-first-principles", "source-passes/r1.md")).toBe(
        "Pinned Source: rl-first-principles/source-passes/r1.md",
      );
      expect(formatPinnedSourceLine("abc123", "When verifier has loopholes.")).toBe(
        "Verified source fingerprint: abc123 · Condition that changes the answer: When verifier has loopholes.",
      );
      expect(formatPinnedSourceLine("", "")).toBe(
        "Verified source fingerprint: not recorded · Condition that changes the answer: see disproof test",
      );
    });
  });

  describe("projectLandscapeDataset", () => {
    it("projects only required fields and strips unused metadata", () => {
      const raw: LandscapeDataset = {
        summary: {
          total_topics: 2,
          total_subtopics: 3,
          limit_counts: {
            waiting_or_movement: 1,
            sample_support: 1,
            incentive_or_proxy_gap: 1,
          },
          maturity_counts: {
            inflecting: 2,
            deploying: 1,
          },
        },
        topics: makeFixtureTopics(),
      };

      const projected = projectLandscapeDataset(raw);

      expect(projected.summary.total_topics).toBe(2);
      expect(projected.summary.total_subtopics).toBe(3);
      expect(projected.summary.limit_counts).toEqual(raw.summary.limit_counts);
      expect("maturity_counts" in projected.summary).toBe(false);
      expect(projected.topics).toHaveLength(2);
      expect("limits" in projected.topics[0]).toBe(false);
      expect(projected.topics[0].subtopics[0].slug).toBe("rlvr-verifiable-reasoning");
      expect(projected.topics[0].subtopics[0].three_lenses).toEqual(
        raw.topics[0].subtopics[0].three_lenses,
      );
      expect(projected.topics[0].subtopics[0].plain_language_audit).toEqual(
        raw.topics[0].subtopics[0].plain_language_audit,
      );
    });
  });
});
