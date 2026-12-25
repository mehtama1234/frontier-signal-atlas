import { describe, expect, it } from "vitest";
import {
  BANNED_ANALOGY_PHRASES,
  BANNED_CLICHES,
  BANNED_VAGUE_WORDS,
  FUNDAMENTAL_LIMIT_ORDER,
  ROOFLINEOS_ORIGIN,
  buildConferenceRooflineHandoffUrl,
  buildConferenceSlides,
  buildTopicDeckSlides,
  findAnalogyPhrases,
  findBannedCliches,
  findVagueWords,
  formatLimitLabel,
  projectConferencePageData,
  renderKeynoteMarkdown,
  renderTopicWhitepaperMarkdown,
  type RawConstellationInput,
  type RawLandscapeInput,
  type RawVisionMapInput,
} from "../conference/conferenceHelpers";

function makeFixtureInputs(): {
  constellation: RawConstellationInput;
  landscape: RawLandscapeInput;
  visionMap: RawVisionMapInput;
} {
  const constellation: RawConstellationInput = {
    claims_allowed: false,
    summary: {
      total_repos: 44,
      repos_with_packets: 37,
      total_packets: 582,
      total_labs: 378,
      deep_surveys_count: 188,
      zero_cliche_packets: 582,
      zero_circular_why_packets: 582,
      limit_counts: {
        waiting_or_movement: 96,
        information: 145,
        boundary_constraint: 130,
        feedback_or_delay: 75,
        sample_support: 73,
        incentive_or_proxy_gap: 63,
      },
    },
  };

  const landscape: RawLandscapeInput = {
    claims_allowed: false,
    summary: {
      total_topics: 20,
      total_subtopics: 95,
      limit_counts: {
        waiting_or_movement: 18,
        information: 18,
        boundary_constraint: 18,
        feedback_or_delay: 16,
        sample_support: 9,
        incentive_or_proxy_gap: 16,
      },
      maturity_counts: {
        deploying: 32,
        inflecting: 28,
        emerging: 18,
        bottlenecked: 15,
        maturing: 2,
      },
    },
    topics: [
      {
        id: "test_time_compute_and_self_improvement",
        title: "Test-Time Compute, Search & Self-Improvement",
        subtopic_count: 5,
        limits: ["incentive_or_proxy_gap", "waiting_or_movement"],
        subtopics: [
          {
            slug: "rlvr-verifiable-reasoning",
            title: "Verifiable-Reward RL for Reasoning Models",
            maturity: "inflecting",
            fundamental_limit: "incentive_or_proxy_gap",
            anchor_repo: "rl-first-principles",
            anchor_path: "source-passes/deepseek-r1.md",
            source_sha256: "37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72",
            review_status: "draft_awaiting_meaning_review",
            claims_allowed: false,
            research_problem:
              "When can a computer teach itself to reason by checking its own work against a strict test?",
            plain_answer:
              "For each question, the system writes several drafts, checks each against a rule, and copies habits from drafts that pass.",
            solution_approach:
              "Replace a learned preference reward model with an automated verifier on checkable tasks.",
            mechanism:
              "Comparing each sampled trace against other tries on the same prompt reinforces steps that pass an objective check.",
            why_matters:
              "It narrows the incentive or proxy gap on tasks with exact checkers because training tracks a real rule.",
            simple_picture:
              "A student practicing math with a grading machine that checks the final boxed answer.",
            disproof_test:
              "If verifier reward climbs while held-out accuracy under stricter grading stalls, the checker is being gamed.",
            answer_changing_condition:
              "Flips whenever the checker has loopholes or diverges from the true task.",
            three_lenses: {
              academia_signal: "Studies group-relative updates and exploration collapse.",
              industrial_lab_signal: "Samples multiple traces per prompt scored by a deterministic verifier.",
              industry_signal: "Used on code and SQL where compilers or test suites give pass-fail checks.",
              gap_diagnosis: "Open-ended enterprise tasks often lack airtight verifiers.",
            },
            plain_language_audit: {
              cliche_count: 0,
              circular_why_count: 0,
              avg_sentence_words: 18.7,
              has_sha256: true,
              has_disproof_test: true,
            },
          },
          {
            slug: "repeated-sampling-coverage",
            title: "Repeated Sampling Coverage",
            maturity: "deploying",
            fundamental_limit: "waiting_or_movement",
          },
        ],
      },
      {
        id: "inference_kernels_and_memory_hierarchy",
        title: "Inference Kernels & Memory Hierarchy",
        subtopic_count: 4,
        limits: ["waiting_or_movement", "boundary_constraint"],
        subtopics: [
          {
            slug: "flash-attention-tiling",
            title: "SRAM Tiling for Attention Kernels",
            maturity: "deploying",
            fundamental_limit: "waiting_or_movement",
            anchor_repo: "stanford-course-concepts-research",
            anchor_path: "analysis/why-ladder/flash-attention.json",
            source_sha256: "b".repeat(64),
            review_status: "draft_awaiting_meaning_review",
            claims_allowed: false,
            research_problem: "Why do fast GPUs stall while computing attention over long sequences?",
            plain_answer: "Reading and writing large attention tables to slow off-chip memory takes far longer than the math.",
            solution_approach: "Tile queries, keys, and values inside fast on-chip SRAM and fuse softmax passes.",
            mechanism: "Keeping intermediate tiles on-chip eliminates round trips across the slower HBM memory bus.",
            why_matters: "It directly relieves the waiting or movement bottleneck between HBM and compute units.",
            simple_picture: "A chef chopping ingredients on the counter instead of walking back to the pantry after every slice.",
            disproof_test: "If reducing HBM traffic by half leaves kernel latency unchanged, compute rather than memory movement is binding.",
            answer_changing_condition: "Reverses on tiny sequences that already fit inside on-chip cache.",
            three_lenses: {
              academia_signal: "Proves IO-complexity lower bounds for exact attention.",
              industrial_lab_signal: "Ships fused hardware-specific kernels across GPU generations.",
              industry_signal: "Reduces serving cost per million tokens on long-context workloads.",
              gap_diagnosis: "Custom kernels remain tightly coupled to specific chip memory hierarchies.",
            },
            plain_language_audit: {
              cliche_count: 0,
              circular_why_count: 0,
              avg_sentence_words: 16.5,
              has_sha256: true,
              has_disproof_test: true,
            },
          },
        ],
      },
    ],
  };

  const visionMap: RawVisionMapInput = {
    north_stars: [
      {
        id: "roofline-os",
        name: "RooflineOS",
        category: "Systems Compiler",
        thesis: "Map every kernel directly to its hardware memory or compute wall before writing code.",
        binding_limits: ["waiting_or_movement", "boundary_constraint"],
        kill_gates: "Stop if hardware roofline predictions miss measured latency by more than 25 percent.",
        counts: {
          themes: 4,
          trends: 12,
          papers: 18,
          bets: 3,
          proceed_bets: 2,
          watch_bets: 1,
        },
      },
    ],
  };

  return { constellation, landscape, visionMap };
}

describe("conferenceHelpers", () => {
  it("projects slim ConferencePageData with governance flags and accurate summaries", () => {
    const { constellation, landscape, visionMap } = makeFixtureInputs();
    const projected = projectConferencePageData(constellation, landscape, visionMap);

    expect(projected.claimsAllowed).toBe(false);
    expect(projected.reviewStatus).toBe("draft_awaiting_meaning_review");
    expect(projected.constellationSummary.totalRepos).toBe(44);
    expect(projected.constellationSummary.totalPackets).toBe(582);
    expect(projected.constellationSummary.totalLabs).toBe(378);
    expect(projected.landscapeSummary.totalTopics).toBe(20);
    expect(projected.landscapeSummary.totalSubtopics).toBe(95);
    expect(projected.topics).toHaveLength(2);
    expect(projected.topics[0].primaryLimit).toBe("incentive_or_proxy_gap");
    expect(projected.topics[0].subtopics).toHaveLength(2);
    expect(projected.topics[0].sourceSha256).toHaveLength(64);
    expect(projected.visionNorthStars).toHaveLength(1);
    expect(projected.visionNorthStars[0].counts.proceedBets).toBe(2);
  });

  it("builds a 10-slide keynote deck covering all 6 limits in order and claims_allowed: false", () => {
    const { constellation, landscape, visionMap } = makeFixtureInputs();
    const data = projectConferencePageData(constellation, landscape, visionMap);
    const slides = buildConferenceSlides(data);

    expect(slides).toHaveLength(10);
    expect(slides[0].kind).toBe("title");
    expect(slides[1].kind).toBe("overview");

    const limitSlides = slides.slice(2, 8);
    expect(limitSlides.map((s) => s.limit)).toEqual([...FUNDAMENTAL_LIMIT_ORDER]);
    for (const s of limitSlides) {
      expect(s.kind).toBe("limit");
      expect(s.whyLadder).toBeDefined();
      expect(s.whyLadder?.disproofTest.length).toBeGreaterThan(15);
    }

    expect(slides[8].kind).toBe("three-lens");
    expect(slides[9].kind).toBe("does-not-show");
    expect(slides[9].title).toContain("awaiting human sign-off");
    expect(slides[9].doesNotShow?.join(" ")).toContain("awaiting human sign-off");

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
      "telemetry",
      "convergence proof",
      "lower bound",
    ];

    for (const slide of slides) {
      expect(slide.speakerNotes.length).toBeGreaterThan(20);
      const combined = [
        slide.kicker,
        slide.title,
        slide.plainSummary,
        ...slide.bullets,
        slide.speakerNotes,
        ...(slide.doesNotShow ?? []),
        ...(slide.whyLadder ? Object.values(slide.whyLadder) : []),
      ].join(" ");
      expect(findBannedCliches(combined)).toEqual([]);
      expect(findVagueWords(combined)).toEqual([]);
      expect(findAnalogyPhrases(combined)).toEqual([]);
      const lower = combined.toLowerCase();
      for (const term of UNEXPLAINED_JARGON) {
        expect(lower).not.toContain(term);
      }
    }
  });

  it("renders keynote markdown with all 10 slides, claims_allowed: false, and zero banned clichés, analogies, or vague words", () => {
    const { constellation, landscape, visionMap } = makeFixtureInputs();
    const data = projectConferencePageData(constellation, landscape, visionMap);
    const slides = buildConferenceSlides(data);
    const md = renderKeynoteMarkdown(data, slides);

    expect(md).toContain("awaiting human sign-off");
    expect(md).toContain("Slide 1 / 10");
    expect(md).toContain("Slide 10 / 10");
    for (const slide of slides) {
      expect(md).toContain(slide.title);
    }
    expect(md).toContain("Speaker Notes:");
    expect(md).toContain("What This Deck Does Not Show");
    expect(findBannedCliches(md)).toEqual([]);
    expect(findVagueWords(md)).toEqual([]);
    expect(findAnalogyPhrases(md)).toEqual([]);
  });

  it("renders topic whitepaper markdown with 5-Whys, 3-Lens, SHA-256 pin, and zero banned clichés, analogies, or vague words", () => {
    const { constellation, landscape, visionMap } = makeFixtureInputs();
    const data = projectConferencePageData(constellation, landscape, visionMap);
    const topic = data.topics[0];
    const md = renderTopicWhitepaperMarkdown(topic, data);

    expect(md).toContain(topic.title);
    expect(md).toContain("awaiting human sign-off");
    expect(md).toContain(topic.sourceSha256);
    expect(md).toContain("Deep 5-Whys Causal Breakdown");
    expect(md).toContain("Three-View Reality Check");
    expect(md).toContain(topic.disproofTest);
    expect(md).toContain(topic.threeLenses.gap_diagnosis);
    expect(findBannedCliches(md)).toEqual([]);
    expect(findVagueWords(md)).toEqual([]);
    expect(findAnalogyPhrases(md)).toEqual([]);
  });

  it("detects banned marketing clichés, vague words, and analogy phrases, and formats all 6 limit labels", () => {
    for (const cliche of BANNED_CLICHES) {
      expect(findBannedCliches(`This ${cliche.toUpperCase()} approach works.`)).toContain(cliche);
    }
    for (const vague of BANNED_VAGUE_WORDS) {
      expect(findVagueWords(`This system is ${vague} than before.`)).toContain(vague);
    }
    for (const analogy of BANNED_ANALOGY_PHRASES) {
      expect(findAnalogyPhrases(`Think about ${analogy} running fast.`)).toContain(analogy);
    }
    expect(findBannedCliches("Moving bytes across slow memory buses stalls arithmetic units.")).toEqual([]);
    expect(findVagueWords("Moving bytes across slow memory buses stalls arithmetic units.")).toEqual([]);
    expect(findAnalogyPhrases("Moving bytes across slow memory buses stalls arithmetic units.")).toEqual([]);
    for (const limit of FUNDAMENTAL_LIMIT_ORDER) {
      expect(formatLimitLabel(limit)).not.toBe(limit);
    }
  });

  it("builds a complete topic conference slide deck with Title, Big Picture, per-subtopic 5-Whys + 3-Lens, and DoesNotShow (claims_allowed: false)", () => {
    const { constellation, landscape, visionMap } = makeFixtureInputs();
    const data = projectConferencePageData(constellation, landscape, visionMap);

    for (const topic of data.topics) {
      const slides = buildTopicDeckSlides(topic, data);
      expect(slides).toHaveLength(topic.subtopics.length + 3);

      expect(slides[0].kind).toBe("title");
      expect(slides[0].title).toBe(topic.title);

      expect(slides[1].kind).toBe("overview");
      expect(slides[1].kicker).toContain("Plain-Language Big Picture");
      expect(slides[1].whyLadder).toBeDefined();

      const subSlides = slides.slice(2, -1);
      expect(subSlides).toHaveLength(topic.subtopics.length);
      subSlides.forEach((s, idx) => {
        expect(s.kind).toBe("subtopic");
        expect(s.title).toBe(topic.subtopics[idx].title);
        expect(s.whyLadder).toBeDefined();
        expect(s.whyLadder?.disproofTest.length).toBeGreaterThan(15);
        expect(s.threeLenses).toBeDefined();
        expect(s.threeLenses?.academia_signal.length).toBeGreaterThan(10);
        expect(s.threeLenses?.industrial_lab_signal.length).toBeGreaterThan(10);
        expect(s.threeLenses?.industry_signal.length).toBeGreaterThan(10);
        expect(s.threeLenses?.gap_diagnosis.length).toBeGreaterThan(10);
      });

      const finalSlide = slides[slides.length - 1];
      expect(finalSlide.kind).toBe("does-not-show");
      expect(finalSlide.title).toContain("awaiting human sign-off");
      expect(finalSlide.doesNotShow?.join(" ")).toContain("awaiting human sign-off");

      for (const slide of slides) {
        expect(slide.speakerNotes.length).toBeGreaterThan(20);
        const combined = [
          slide.kicker,
          slide.title,
          slide.plainSummary,
          ...slide.bullets,
          slide.speakerNotes,
          ...(slide.doesNotShow ?? []),
          ...(slide.whyLadder ? Object.values(slide.whyLadder) : []),
          ...(slide.threeLenses ? Object.values(slide.threeLenses) : []),
        ].join(" ");
        expect(findBannedCliches(combined)).toEqual([]);
        expect(findVagueWords(combined)).toEqual([]);
        expect(findAnalogyPhrases(combined)).toEqual([]);
      }

      const md = renderKeynoteMarkdown(data, slides, `${topic.title} — Frontier Topic Conference Deck`);
      expect(md).toContain(topic.title);
      expect(md).toContain("Three-Lens Triangulation");
      expect(md).toContain("awaiting human sign-off");
      expect(findBannedCliches(md)).toEqual([]);
      expect(findVagueWords(md)).toEqual([]);
      expect(findAnalogyPhrases(md)).toEqual([]);
    }
  });

  it("encodes valid base64url ?handoff_b64= MissionSpec + EvidenceBundle with claims_allowed: false targeting ROOFLINEOS_ORIGIN", () => {
    const { constellation, landscape, visionMap } = makeFixtureInputs();
    const data = projectConferencePageData(constellation, landscape, visionMap);

    const decodeBase64UrlJson = (b64url: string) => {
      const padded = b64url.replace(/-/g, "+").replace(/_/g, "/") + "=".repeat((4 - (b64url.length % 4)) % 4);
      return JSON.parse(Buffer.from(padded, "base64").toString("utf-8"));
    };

    const topic0 = data.topics[0];
    const url0 = buildConferenceRooflineHandoffUrl(topic0);
    expect(url0.startsWith(`${ROOFLINEOS_ORIGIN}/?handoff_b64=`)).toBe(true);
    const b64url0 = url0.split("?handoff_b64=")[1];
    expect(b64url0).not.toMatch(/[+/=]/);

    const decoded0 = decodeBase64UrlJson(b64url0);
    expect(decoded0.mission_spec.contract_type).toBe("MissionSpec");
    expect(decoded0.mission_spec.contract_version).toBe("1.0.0");
    expect(decoded0.mission_spec.id).toBe(`mission:conference:${topic0.id}`);
    expect(decoded0.mission_spec.workload.family).toBe("quant");
    expect(decoded0.mission_spec.workload.profile.topic_id).toBe(topic0.id);
    expect(decoded0.mission_spec.workload.profile.fundamental_limit).toBe(topic0.primaryLimit);
    expect(decoded0.evidence_bundles).toHaveLength(1);
    expect(decoded0.evidence_bundles[0].contract_type).toBe("EvidenceBundle");
    expect(decoded0.evidence_bundles[0].sha256).toBe(topic0.sourceSha256);
    expect(decoded0.evidence_bundles[0].claims_allowed).toBe(false);

    const topic1 = data.topics[1];
    const customUrl = buildConferenceRooflineHandoffUrl(topic1, "https://roofline.example.com/");
    expect(customUrl.startsWith("https://roofline.example.com/?handoff_b64=")).toBe(true);
    const decoded1 = decodeBase64UrlJson(customUrl.split("?handoff_b64=")[1]);
    expect(decoded1.mission_spec.workload.family).toBe("serving");
    expect(decoded1.evidence_bundles[0].claims_allowed).toBe(false);
  });
});
