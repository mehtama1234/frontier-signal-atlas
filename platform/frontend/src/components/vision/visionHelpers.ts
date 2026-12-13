export type VisionTab = "platform" | "sota-landscape" | "course-products";

export type BetVerdict = "PROCEED" | "WATCH" | "KILL";

export interface CourseVisionaryProduct {
  code: string;
  name: string;
  subtitle: string;
  limits: string;
}

export interface CourseVisionaryItem {
  repo: string;
  vision_title?: string;
  github_url: string;
  pages_url: string;
  products?: CourseVisionaryProduct[];
}

export interface CourseNorthStar {
  repo: string;
  githubUrl: string;
  pagesUrl: string;
  code: string;
  name: string;
  subtitle: string;
  limits: string;
}

export interface BetBar {
  label: string;
  value: number;
  display: string;
  highlight: boolean;
}

export interface BetResult {
  slug: string;
  verdict: BetVerdict;
  summary: string;
  kill_check: string;
  bars: BetBar[];
}

export interface ProjectedBetResult {
  slug: string;
  verdict: BetVerdict;
  kill_check: string;
  bars: BetBar[];
}

export interface NorthStarRoadmap {
  now_2w: string;
  next_90d: string;
  north_star_12m: string;
}

export interface NorthStarCounts {
  themes: number;
  trends: number;
  papers: number;
  bets: number;
  proceed_bets: number;
  watch_bets: number;
}

export interface NorthStarPaper {
  slug: string;
  title: string;
  lens: string;
  fundamental_limit: string;
  core_claim: string;
}

export interface NorthStarBet {
  slug: string;
  title: string;
  verdict: string;
  summary: string;
}

export interface NorthStar {
  id: string;
  name: string;
  category: string;
  charter_docs: string[];
  studio_routes: string[];
  signal_desk_ui_modules: string[];
  binding_limits: string[];
  thesis: string;
  anti_patterns: string[];
  roadmap: NorthStarRoadmap;
  kill_gates: string;
  counts: NorthStarCounts;
  papers: NorthStarPaper[];
  bets: NorthStarBet[];
}

export interface RawVisionMapData {
  total_papers?: number;
  north_stars?: Array<NorthStar & { theme_ids?: string[]; trend_slugs?: string[] }>;
}

export interface RawBetResultsData {
  benchmark_count?: number;
  verdicts?: {
    PROCEED?: number;
    WATCH?: number;
    KILL?: number;
  };
  by_slug?: Record<string, BetResult>;
}

export interface RawAcademyData {
  repo_count?: number;
  total_packets?: number;
}

export interface RawConstellationVisionaryData {
  courses?: CourseVisionaryItem[];
}

export interface VisionSummary {
  totalPapers: number;
  repoCount: number;
  totalPackets: number;
  totalProceed: number;
  totalWatch: number;
  benchmarkCount: number;
}

export interface VisionPageData {
  northStars: NorthStar[];
  betBySlug: Record<string, ProjectedBetResult>;
  courseNorthStars: CourseNorthStar[];
  summary: VisionSummary;
}

export interface BetBarLayoutItem {
  label: string;
  display: string;
  highlight: boolean;
  y: number;
  width: number;
}

export interface BetBarChartLayout {
  maxVal: number;
  rowHeight: number;
  height: number;
  items: BetBarLayoutItem[];
}

export interface FlowLimitNode {
  key: string;
  label: string;
  y: number;
  isBound: boolean;
  pathD: string;
}

export interface FlowEdge {
  key: string;
  pathD: string;
}

export interface FlowNorthStarNode {
  id: string;
  shortName: string;
  y: number;
  isActive: boolean;
  papersCount: number;
  proceedBets: number;
  watchBets: number;
  edges: FlowEdge[];
}

export const LIMIT_LABELS: Record<string, string> = {
  information: "Information",
  waiting_or_movement: "Waiting / Movement",
  feedback_or_delay: "Feedback / Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive / Proxy Gap",
};

export const ALL_LIMITS: readonly string[] = Object.keys(LIMIT_LABELS);

export const DEFAULT_NORTH_STAR_ID = "atlas-os";
export const DEFAULT_LIMIT_KEY = "information";

export function formatLimitLabel(limit: string): string {
  return LIMIT_LABELS[limit] ?? limit;
}

export function getNorthStarShortName(name: string): string {
  return name.split(" — ")[0];
}

export function isProceedVerdict(verdict: string): boolean {
  return verdict === "PROCEED";
}

export function flattenCourseNorthStars(
  courses: readonly CourseVisionaryItem[] | undefined,
): CourseNorthStar[] {
  return (courses ?? []).flatMap((course) =>
    (course.products ?? []).map((product) => ({
      repo: course.repo,
      githubUrl: course.github_url,
      pagesUrl: course.pages_url,
      code: product.code,
      name: product.name,
      subtitle: product.subtitle,
      limits: product.limits,
    })),
  );
}

export function projectVisionPageData(
  rawVision: RawVisionMapData,
  rawBets: RawBetResultsData,
  rawAcademy: RawAcademyData,
  rawConstellation: RawConstellationVisionaryData,
): VisionPageData {
  const northStars: NorthStar[] = (rawVision.north_stars ?? []).map((ns) => ({
    id: ns.id,
    name: ns.name,
    category: ns.category,
    charter_docs: ns.charter_docs,
    studio_routes: ns.studio_routes,
    signal_desk_ui_modules: ns.signal_desk_ui_modules,
    binding_limits: ns.binding_limits,
    thesis: ns.thesis,
    anti_patterns: ns.anti_patterns,
    roadmap: {
      now_2w: ns.roadmap.now_2w,
      next_90d: ns.roadmap.next_90d,
      north_star_12m: ns.roadmap.north_star_12m,
    },
    kill_gates: ns.kill_gates,
    counts: {
      themes: ns.counts.themes,
      trends: ns.counts.trends,
      papers: ns.counts.papers,
      bets: ns.counts.bets,
      proceed_bets: ns.counts.proceed_bets,
      watch_bets: ns.counts.watch_bets,
    },
    papers: ns.papers.map((p) => ({
      slug: p.slug,
      title: p.title,
      lens: p.lens,
      fundamental_limit: p.fundamental_limit,
      core_claim: p.core_claim,
    })),
    bets: ns.bets.map((b) => ({
      slug: b.slug,
      title: b.title,
      verdict: b.verdict,
      summary: b.summary,
    })),
  }));

  const referencedBetSlugs = new Set<string>();
  for (const ns of northStars) {
    for (const bet of ns.bets) {
      referencedBetSlugs.add(bet.slug);
    }
  }

  const rawBySlug = rawBets.by_slug ?? {};
  const betBySlug: Record<string, ProjectedBetResult> = {};
  for (const [slug, result] of Object.entries(rawBySlug)) {
    if (referencedBetSlugs.size > 0 && !referencedBetSlugs.has(slug)) continue;
    betBySlug[slug] = {
      slug: result.slug,
      verdict: result.verdict,
      kill_check: result.kill_check,
      bars: (result.bars ?? []).map((bar) => ({
        label: bar.label,
        value: Number(bar.value) || 0,
        display: bar.display,
        highlight: Boolean(bar.highlight),
      })),
    };
  }

  return {
    northStars,
    betBySlug,
    courseNorthStars: flattenCourseNorthStars(rawConstellation.courses),
    summary: {
      totalPapers: rawVision.total_papers ?? 0,
      repoCount: rawAcademy.repo_count ?? 0,
      totalPackets: rawAcademy.total_packets ?? 0,
      totalProceed: rawBets.verdicts?.PROCEED ?? 0,
      totalWatch: rawBets.verdicts?.WATCH ?? 0,
      benchmarkCount: rawBets.benchmark_count ?? 0,
    },
  };
}

export function selectActiveNorthStar(
  northStars: readonly NorthStar[],
  selectedId: string,
): NorthStar | undefined {
  return northStars.find((n) => n.id === selectedId) ?? northStars[0];
}

export function filterCourseNorthStars(
  products: readonly CourseNorthStar[],
  query: string,
): CourseNorthStar[] {
  const q = query.trim().toLowerCase();
  if (!q) return [...products];
  return products.filter((p) =>
    [p.name, p.subtitle, p.repo, p.limits, p.code]
      .join(" ")
      .toLowerCase()
      .includes(q),
  );
}

export function computeBetBarChartLayout(bars: readonly BetBar[]): BetBarChartLayout {
  const rowHeight = 26;
  const maxVal = Math.max(...bars.map((b) => Number(b.value) || 0), 1);
  const height = 12 + bars.length * rowHeight;
  const items: BetBarLayoutItem[] = bars.map((bar, index) => ({
    label: bar.label,
    display: bar.display,
    highlight: bar.highlight,
    y: 6 + index * rowHeight,
    width: Math.max(8, ((Number(bar.value) || 0) / maxVal) * 210),
  }));
  return { maxVal, rowHeight, height, items };
}

export function computeFlowLimitNodes(
  activeBindingLimits: readonly string[],
): FlowLimitNode[] {
  return ALL_LIMITS.map((key, idx) => {
    const y = 44 + idx * 48;
    return {
      key,
      label: LIMIT_LABELS[key],
      y,
      isBound: activeBindingLimits.includes(key),
      pathD: `M 220 176 C 280 176, 290 ${y + 18}, 345 ${y + 18}`,
    };
  });
}

export function computeFlowNorthStarNodes(
  northStars: readonly NorthStar[],
  activeId: string,
): FlowNorthStarNode[] {
  return northStars.map((ns, idx) => {
    const y = 48 + idx * 56;
    const edges: FlowEdge[] = [];
    for (const bl of ns.binding_limits) {
      const lIdx = ALL_LIMITS.indexOf(bl);
      if (lIdx < 0) continue;
      const ly = 44 + lIdx * 48 + 18;
      edges.push({
        key: `${ns.id}-${bl}`,
        pathD: `M 575 ${ly} C 635 ${ly}, 645 ${y + 22}, 695 ${y + 22}`,
      });
    }
    return {
      id: ns.id,
      shortName: getNorthStarShortName(ns.name),
      y,
      isActive: ns.id === activeId,
      papersCount: ns.counts.papers,
      proceedBets: ns.counts.proceed_bets,
      watchBets: ns.counts.watch_bets,
      edges,
    };
  });
}
