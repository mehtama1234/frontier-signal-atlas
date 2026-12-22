import { describe, expect, it } from "vitest";
import {
  ALL_LIMITS,
  computeBetBarChartLayout,
  computeFlowLimitNodes,
  computeFlowNorthStarNodes,
  DEFAULT_LIMIT_KEY,
  DEFAULT_NORTH_STAR_ID,
  filterCourseNorthStars,
  flattenCourseNorthStars,
  formatLimitLabel,
  getNorthStarShortName,
  isProceedVerdict,
  LIMIT_LABELS,
  projectVisionPageData,
  selectActiveNorthStar,
  type CourseNorthStar,
  type CourseVisionaryItem,
  type NorthStar,
  type RawAcademyData,
  type RawBetResultsData,
  type RawConstellationVisionaryData,
  type RawVisionMapData,
} from "../vision/visionHelpers";

function makeNorthStar(overrides?: Partial<NorthStar>): NorthStar {
  return {
    id: "atlas-os",
    name: "AtlasOS — Evidence & Signal Control Plane",
    category: "platform-os",
    charter_docs: ["docs/atlas-charter.md"],
    studio_routes: ["/atlas", "/papers"],
    signal_desk_ui_modules: ["@mehtama1234/signal-desk-ui/atlas"],
    binding_limits: ["information", "feedback_or_delay"],
    thesis: "Pin every claim to a source hash before publishing.",
    anti_patterns: ["Unpinned summaries without disproof tests"],
    roadmap: {
      now_2w: "Validate source-pinned packets.",
      next_90d: "Run cross-repo replay checks.",
      north_star_12m: "Continuous evidence ledger across all tracks.",
    },
    kill_gates: "Abort if hash verification drifts above 1%.",
    counts: {
      themes: 4,
      trends: 12,
      papers: 5,
      bets: 2,
      proceed_bets: 1,
      watch_bets: 1,
    },
    papers: [
      {
        slug: "paper-1",
        title: "Pinned Verification",
        lens: "Academia",
        fundamental_limit: "information",
        core_claim: "Verification bounds error drift.",
      },
    ],
    bets: [
      {
        slug: "bet-alpha",
        title: "Alpha Benchmark",
        verdict: "PROCEED",
        summary: "Cut tail latency by 30%.",
      },
    ],
    ...overrides,
  };
}

describe("visionHelpers", () => {
  describe("constants and label formatting", () => {
    it("declares all 6 fundamental limits and defaults", () => {
      expect(ALL_LIMITS).toHaveLength(6);
      expect(ALL_LIMITS).toEqual([
        "information",
        "waiting_or_movement",
        "feedback_or_delay",
        "sample_support",
        "boundary_constraint",
        "incentive_or_proxy_gap",
      ]);
      expect(DEFAULT_NORTH_STAR_ID).toBe("atlas-os");
      expect(DEFAULT_LIMIT_KEY).toBe("information");
    });

    it("formats known limit keys and falls back to raw string for unknown keys", () => {
      for (const [key, label] of Object.entries(LIMIT_LABELS)) {
        expect(formatLimitLabel(key)).toBe(label);
      }
      expect(formatLimitLabel("custom_limit")).toBe("custom_limit");
    });

    it("extracts short North-Star name before em-dash", () => {
      expect(getNorthStarShortName("AtlasOS — Evidence Control Plane")).toBe("AtlasOS");
      expect(getNorthStarShortName("WorldOS")).toBe("WorldOS");
    });

    it("identifies PROCEED verdicts strictly", () => {
      expect(isProceedVerdict("PROCEED")).toBe(true);
      expect(isProceedVerdict("WATCH")).toBe(false);
      expect(isProceedVerdict("KILL")).toBe(false);
      expect(isProceedVerdict("proceed")).toBe(false);
    });
  });

  describe("flattenCourseNorthStars", () => {
    it("flattens nested course products with repo links", () => {
      const courses: CourseVisionaryItem[] = [
        {
          repo: "rl-first-principles",
          github_url: "https://github.com/example/rl",
          pages_url: "https://example.github.io/rl",
          products: [
            {
              code: "P-A",
              name: "Credit Auditor",
              subtitle: "Traces delayed reward attribution.",
              limits: "feedback_or_delay",
            },
            {
              code: "P-B",
              name: "Sample Budgeter",
              subtitle: "Measures off-policy coverage.",
              limits: "sample_support",
            },
          ],
        },
        {
          repo: "empty-course",
          github_url: "https://github.com/example/empty",
          pages_url: "https://example.github.io/empty",
        },
      ];

      const flattened = flattenCourseNorthStars(courses);
      expect(flattened).toHaveLength(2);
      expect(flattened[0]).toEqual({
        repo: "rl-first-principles",
        githubUrl: "https://github.com/example/rl",
        pagesUrl: "https://example.github.io/rl",
        code: "P-A",
        name: "Credit Auditor",
        subtitle: "Traces delayed reward attribution.",
        limits: "feedback_or_delay",
      });
      expect(flattened[1].code).toBe("P-B");
    });

    it("handles undefined courses gracefully", () => {
      expect(flattenCourseNorthStars(undefined)).toEqual([]);
    });
  });

  describe("projectVisionPageData", () => {
    it("projects slim north stars, referenced bets, flattened course products, and summary", () => {
      const rawVision: RawVisionMapData = {
        total_papers: 16,
        north_stars: [
          {
            ...makeNorthStar(),
            theme_ids: ["t1", "t2"],
            trend_slugs: ["tr1"],
          },
        ],
      };
      const rawBets: RawBetResultsData = {
        benchmark_count: 20,
        verdicts: { PROCEED: 19, WATCH: 1, KILL: 0 },
        by_slug: {
          "bet-alpha": {
            slug: "bet-alpha",
            verdict: "PROCEED",
            summary: "Dropped in projection because north star already carries summary.",
            kill_check: "Fails if latency rises above 50ms.",
            bars: [
              { label: "Baseline", value: 100, display: "100 ms", highlight: false },
              { label: "Candidate", value: 70, display: "70 ms", highlight: true },
            ],
          },
          "bet-unreferenced": {
            slug: "bet-unreferenced",
            verdict: "WATCH",
            summary: "Not referenced by any north star.",
            kill_check: "N/A",
            bars: [],
          },
        },
      };
      const rawAcademy: RawAcademyData = {
        repo_count: 31,
        total_packets: 709,
      };
      const rawConstellation: RawConstellationVisionaryData = {
        courses: [
          {
            repo: "stanford-aa203",
            github_url: "https://github.com/example/aa203",
            pages_url: "https://example.github.io/aa203",
            products: [
              {
                code: "A1",
                name: "Constraint Shield",
                subtitle: "Keeps trajectories inside safe sets.",
                limits: "boundary_constraint",
              },
            ],
          },
        ],
      };

      const projected = projectVisionPageData(
        rawVision,
        rawBets,
        rawAcademy,
        rawConstellation,
      );

      expect(projected.summary).toEqual({
        totalPapers: 16,
        repoCount: 31,
        totalPackets: 709,
        totalProceed: 19,
        totalWatch: 1,
        benchmarkCount: 20,
      });
      expect(projected.northStars).toHaveLength(1);
      expect("theme_ids" in projected.northStars[0]).toBe(false);
      expect("trend_slugs" in projected.northStars[0]).toBe(false);
      expect(Object.keys(projected.betBySlug)).toEqual(["bet-alpha"]);
      expect(projected.betBySlug["bet-alpha"].bars).toHaveLength(2);
      expect(projected.courseNorthStars).toHaveLength(1);
      expect(projected.courseNorthStars[0].repo).toBe("stanford-aa203");
    });

    it("fills zero defaults when raw inputs are empty", () => {
      const projected = projectVisionPageData({}, {}, {}, {});
      expect(projected).toEqual({
        northStars: [],
        betBySlug: {},
        courseNorthStars: [],
        summary: {
          totalPapers: 0,
          repoCount: 0,
          totalPackets: 0,
          totalProceed: 0,
          totalWatch: 0,
          benchmarkCount: 0,
        },
      });
    });
  });

  describe("selectActiveNorthStar", () => {
    it("returns matching north star, falls back to first, or returns undefined for empty list", () => {
      const list = [
        makeNorthStar({ id: "atlas-os" }),
        makeNorthStar({ id: "world-os", name: "WorldOS — Sim Engine" }),
      ];

      expect(selectActiveNorthStar(list, "world-os")?.id).toBe("world-os");
      expect(selectActiveNorthStar(list, "missing-id")?.id).toBe("atlas-os");
      expect(selectActiveNorthStar([], "atlas-os")).toBeUndefined();
    });
  });

  describe("filterCourseNorthStars", () => {
    const products: CourseNorthStar[] = [
      {
        repo: "mit-game-theory",
        githubUrl: "https://github.com/example/gt",
        pagesUrl: "https://example.github.io/gt",
        code: "GT-1",
        name: "Auction Verifier",
        subtitle: "Checks incentive compatibility.",
        limits: "incentive_or_proxy_gap",
      },
      {
        repo: "eigensteve-concepts",
        githubUrl: "https://github.com/example/es",
        pagesUrl: "https://example.github.io/es",
        code: "ES-2",
        name: "Modal Sensor Placer",
        subtitle: "Selects optimal observation points.",
        limits: "information",
      },
    ];

    it("returns all items when query is blank", () => {
      expect(filterCourseNorthStars(products, "")).toHaveLength(2);
      expect(filterCourseNorthStars(products, "   ")).toHaveLength(2);
    });

    it("filters case-insensitively across name, subtitle, repo, limits, and code", () => {
      expect(filterCourseNorthStars(products, "AUCTION").map((p) => p.code)).toEqual(["GT-1"]);
      expect(filterCourseNorthStars(products, "observation").map((p) => p.code)).toEqual(["ES-2"]);
      expect(filterCourseNorthStars(products, "mit-game").map((p) => p.code)).toEqual(["GT-1"]);
      expect(filterCourseNorthStars(products, "information").map((p) => p.code)).toEqual(["ES-2"]);
      expect(filterCourseNorthStars(products, "es-2").map((p) => p.code)).toEqual(["ES-2"]);
      expect(filterCourseNorthStars(products, "nonexistent")).toEqual([]);
    });
  });

  describe("computeBetBarChartLayout", () => {
    it("computes heights, row offsets, and scaled widths with 8px minimum", () => {
      const layout = computeBetBarChartLayout([
        { label: "Baseline", value: 200, display: "200", highlight: false },
        { label: "Improved", value: 100, display: "100", highlight: true },
        { label: "Zero", value: 0, display: "0", highlight: false },
      ]);

      expect(layout.maxVal).toBe(200);
      expect(layout.rowHeight).toBe(26);
      expect(layout.height).toBe(12 + 3 * 26);
      expect(layout.items[0]).toMatchObject({ y: 6, width: 210, highlight: false });
      expect(layout.items[1]).toMatchObject({ y: 32, width: 105, highlight: true });
      expect(layout.items[2]).toMatchObject({ y: 58, width: 8, highlight: false });
    });

    it("handles empty bars array without dividing by zero", () => {
      const layout = computeBetBarChartLayout([]);
      expect(layout.maxVal).toBe(1);
      expect(layout.height).toBe(12);
      expect(layout.items).toEqual([]);
    });
  });

  describe("flow graph layout helpers", () => {
    it("computes all 6 limit nodes with binding flags and curved SVG paths", () => {
      const nodes = computeFlowLimitNodes(["information", "boundary_constraint"]);
      expect(nodes).toHaveLength(6);
      expect(nodes[0]).toEqual({
        key: "information",
        label: "Information",
        y: 44,
        isBound: true,
        pathD: "M 220 176 C 280 176, 290 62, 345 62",
      });
      expect(nodes[1].isBound).toBe(false);
      expect(nodes[4]).toMatchObject({
        key: "boundary_constraint",
        y: 44 + 4 * 48,
        isBound: true,
      });
    });

    it("computes north star nodes and ignores unknown binding limits", () => {
      const list = [
        makeNorthStar({
          id: "atlas-os",
          name: "AtlasOS — Evidence Control Plane",
          binding_limits: ["information", "unknown_limit"],
        }),
        makeNorthStar({
          id: "world-os",
          name: "WorldOS — Dynamics",
          binding_limits: ["sample_support"],
          counts: { themes: 2, trends: 6, papers: 3, bets: 2, proceed_bets: 2, watch_bets: 0 },
        }),
      ];

      const nodes = computeFlowNorthStarNodes(list, "world-os");
      expect(nodes).toHaveLength(2);
      expect(nodes[0]).toMatchObject({
        id: "atlas-os",
        shortName: "AtlasOS",
        y: 48,
        isActive: false,
      });
      expect(nodes[0].edges).toEqual([
        {
          key: "atlas-os-information",
          pathD: "M 575 62 C 635 62, 645 70, 695 70",
        },
      ]);
      expect(nodes[1]).toMatchObject({
        id: "world-os",
        shortName: "WorldOS",
        y: 104,
        isActive: true,
        papersCount: 3,
        proceedBets: 2,
        watchBets: 0,
      });
      expect(nodes[1].edges).toHaveLength(1);
    });
  });
});
