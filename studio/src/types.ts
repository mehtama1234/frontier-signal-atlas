export type FundamentalLimit =
  | "information"
  | "waiting_or_movement"
  | "feedback_or_delay"
  | "sample_support"
  | "boundary_constraint"
  | "incentive_or_proxy_gap";

export const FUNDAMENTAL_LIMITS: Array<{
  id: FundamentalLimit;
  label: string;
  short: string;
  plain: string;
}> = [
  {
    id: "information",
    label: "Information",
    short: "Info",
    plain: "Noise, compression, entropy, or missing signal.",
  },
  {
    id: "waiting_or_movement",
    label: "Waiting & Movement",
    short: "Wait/Move",
    plain: "Memory bandwidth, latency, communication, or queueing.",
  },
  {
    id: "feedback_or_delay",
    label: "Feedback & Delay",
    short: "Feedback",
    plain: "Control loops, lag, compounding errors, or instability.",
  },
  {
    id: "sample_support",
    label: "Sample Support",
    short: "Samples",
    plain: "Finite data, coverage gaps, symmetry, or distribution shift.",
  },
  {
    id: "boundary_constraint",
    label: "Boundary Constraint",
    short: "Boundary",
    plain: "Hard physical, geometric, convex, or energy limits.",
  },
  {
    id: "incentive_or_proxy_gap",
    label: "Incentive & Proxy Gap",
    short: "Incentive",
    plain: "Metric gaming, misalignment, or principal-agent friction.",
  },
];

export type WhyLadder = {
  what_changed: string;
  why_it_helps: string;
  why_that_matters: string;
  fundamental_limit: FundamentalLimit;
  simple_picture: string;
  disproof_test: string;
};

export type ThreeLenses = {
  academia_signal: string;
  industrial_lab_signal: string;
  industry_signal: string;
  gap_diagnosis: string;
};

export type ConceptRecord = {
  uid: string;
  id: string;
  slug: string;
  repo: string;
  repo_title: string;
  category: string;
  title: string;
  kind: "mml" | "why_ladder" | "trend";
  fundamental_limit: FundamentalLimit;
  review_status: string;
  claims_allowed: boolean;
  source_path: string;
  source_sha256: string;
  inspection_scope: string;
  why_ladder: WhyLadder;
  layer_1: {
    puzzle: string;
    everyday_words: string[];
    plain_answer: string;
    answer_changing_condition: string;
  };
  layer_2: {
    analogy: string;
    analogy_breaks: string;
    transfer_scenario: string;
    transfer_question: string;
    rubric: {
      strong: string;
      partial: string;
      misconception: string;
    };
  };
  layer_3: {
    precise_terms: string[];
    course_anchors: string[];
    evidence_summary: string;
  };
  three_lenses: ThreeLenses | null;
};

export type LabRecord = {
  uid: string;
  repo: string;
  repo_title: string;
  category: string;
  lab_id: string;
  topic: string;
  fundamental_limit: FundamentalLimit;
  metrics: Record<string, string | number | boolean>;
};

export type RepoRecord = {
  slug: string;
  title: string;
  category: string;
  domain_id: string;
  concept_count: number;
  trend_count: number;
  mml_count: number;
  why_ladder_count: number;
  lab_count: number;
  survey_count: number;
  limits: Record<FundamentalLimit, number>;
  surveys: Array<{ slug: string; title: string; path: string }>;
};

export type FleetCatalog = {
  schema_version: string;
  generated_at: string;
  summary: {
    repos: number;
    concepts: number;
    trends: number;
    mml_packets: number;
    why_ladder_packets: number;
    labs: number;
    surveys: number;
    accepted_concepts: number;
    draft_concepts: number;
    limit_totals: Record<FundamentalLimit, number>;
  };
  repos: RepoRecord[];
  concepts: ConceptRecord[];
  labs: LabRecord[];
};

export type MasteryGrade = "strong" | "partial" | "review";
export type StudioTheme = "research-dark" | "research" | "pitch";
export type StudioTab = "atlas" | "heatmap" | "reader" | "practice" | "labs";
