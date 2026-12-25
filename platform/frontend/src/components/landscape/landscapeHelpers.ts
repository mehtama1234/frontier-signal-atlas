export interface LandscapeThreeLenses {
  academia_signal: string;
  industrial_lab_signal: string;
  industry_signal: string;
  gap_diagnosis: string;
}

export interface LandscapePlainLanguageAudit {
  cliche_count: number;
  circular_why_count: number;
  avg_sentence_words: number;
  has_sha256: boolean;
  has_disproof_test: boolean;
}

export interface LandscapeSubtopic {
  slug: string;
  topic_id: string;
  topic_title: string;
  title: string;
  maturity: string;
  fundamental_limit: string;
  anchor_repo: string;
  anchor_path: string;
  source_sha256: string;
  review_status: string;
  claims_allowed: boolean;
  research_problem: string;
  plain_answer: string;
  solution_approach: string;
  mechanism: string;
  why_matters: string;
  simple_picture: string;
  disproof_test: string;
  answer_changing_condition: string;
  three_lenses: LandscapeThreeLenses;
  plain_language_audit: LandscapePlainLanguageAudit;
}

export interface LandscapeTopic {
  id: string;
  title: string;
  subtopic_count: number;
  limits?: string[];
  subtopics: LandscapeSubtopic[];
}

export interface LandscapeSummary {
  total_topics: number;
  total_subtopics: number;
  limit_counts: Record<string, number>;
  maturity_counts?: Record<string, number>;
}

export interface LandscapeDataset {
  summary: LandscapeSummary;
  topics: LandscapeTopic[];
}

export interface LandscapeFilterState {
  selectedTopic: string;
  selectedLimit: string;
  search: string;
}

export const LIMIT_LABELS: Record<string, string> = {
  information: "Information",
  waiting_or_movement: "Waiting or Movement",
  feedback_or_delay: "Feedback or Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive or Proxy Gap",
};

export function formatLimitLabel(limit: string): string {
  return LIMIT_LABELS[limit] || limit;
}

export function flattenSubtopics(topics: readonly LandscapeTopic[]): LandscapeSubtopic[] {
  return topics.flatMap((topic) => topic.subtopics);
}

export function matchesSubtopicQuery(
  subtopic: LandscapeSubtopic,
  normalizedQuery: string,
): boolean {
  if (!normalizedQuery) return true;
  return (
    subtopic.title.toLowerCase().includes(normalizedQuery) ||
    subtopic.topic_title.toLowerCase().includes(normalizedQuery) ||
    subtopic.research_problem.toLowerCase().includes(normalizedQuery) ||
    subtopic.solution_approach.toLowerCase().includes(normalizedQuery) ||
    subtopic.mechanism.toLowerCase().includes(normalizedQuery)
  );
}

export function filterLandscapeTopics(
  topics: readonly LandscapeTopic[],
  filters: LandscapeFilterState,
): LandscapeTopic[] {
  const normalizedQuery = filters.search.trim().toLowerCase();
  return topics
    .filter((topic) => filters.selectedTopic === "all" || topic.id === filters.selectedTopic)
    .map((topic) => ({
      ...topic,
      subtopics: topic.subtopics.filter((subtopic) => {
        if (
          filters.selectedLimit !== "all" &&
          subtopic.fundamental_limit !== filters.selectedLimit
        ) {
          return false;
        }
        return matchesSubtopicQuery(subtopic, normalizedQuery);
      }),
    }))
    .filter((topic) => topic.subtopics.length > 0);
}

export function countMatchingSubtopics(topics: readonly LandscapeTopic[]): number {
  return topics.reduce((acc, topic) => acc + topic.subtopics.length, 0);
}

export function collectLimitCounts(topics: readonly LandscapeTopic[]): Record<string, number> {
  const counts: Record<string, number> = {};
  for (const key of Object.keys(LIMIT_LABELS)) {
    counts[key] = 0;
  }
  for (const topic of topics) {
    for (const subtopic of topic.subtopics) {
      counts[subtopic.fundamental_limit] = (counts[subtopic.fundamental_limit] ?? 0) + 1;
    }
  }
  return counts;
}

export function findSubtopicBySlug(
  allSubtopics: readonly LandscapeSubtopic[],
  slug: string,
): LandscapeSubtopic | null {
  if (!slug) return null;
  return allSubtopics.find((subtopic) => subtopic.slug === slug) ?? null;
}

export function resolveActiveSubtopic(
  allSubtopics: readonly LandscapeSubtopic[],
  filteredTopics: readonly LandscapeTopic[],
  activeSlug: string,
): LandscapeSubtopic | null {
  return (
    findSubtopicBySlug(allSubtopics, activeSlug) ??
    filteredTopics[0]?.subtopics[0] ??
    allSubtopics[0] ??
    null
  );
}

export function buildAnchorCourseHref(anchorRepo: string): string {
  return `/studio?repo=${encodeURIComponent(anchorRepo)}`;
}

export function buildConferenceTopicHref(topicId: string): string {
  const trimmed = topicId.trim();
  if (!trimmed) return "/conference";
  return `/conference?topic=${encodeURIComponent(trimmed)}`;
}

export function formatPinnedSourceHead(anchorRepo: string, anchorPath: string): string {
  return `Pinned Source: ${anchorRepo}/${anchorPath}`;
}

export function formatPinnedSourceLine(
  sourceSha256: string,
  answerChangingCondition: string,
): string {
  return `Verified source fingerprint: ${sourceSha256 || "not recorded"} · Condition that changes the answer: ${answerChangingCondition || "see disproof test"}`;
}

export function projectLandscapeDataset(raw: LandscapeDataset): LandscapeDataset {
  return {
    summary: {
      total_topics: raw.summary.total_topics,
      total_subtopics: raw.summary.total_subtopics,
      limit_counts: { ...raw.summary.limit_counts },
    },
    topics: raw.topics.map((topic) => ({
      id: topic.id,
      title: topic.title,
      subtopic_count: topic.subtopic_count,
      subtopics: topic.subtopics.map((subtopic) => ({
        slug: subtopic.slug,
        topic_id: subtopic.topic_id,
        topic_title: subtopic.topic_title,
        title: subtopic.title,
        maturity: subtopic.maturity,
        fundamental_limit: subtopic.fundamental_limit,
        anchor_repo: subtopic.anchor_repo,
        anchor_path: subtopic.anchor_path,
        source_sha256: subtopic.source_sha256,
        review_status: subtopic.review_status,
        claims_allowed: subtopic.claims_allowed,
        research_problem: subtopic.research_problem,
        plain_answer: subtopic.plain_answer,
        solution_approach: subtopic.solution_approach,
        mechanism: subtopic.mechanism,
        why_matters: subtopic.why_matters,
        simple_picture: subtopic.simple_picture,
        disproof_test: subtopic.disproof_test,
        answer_changing_condition: subtopic.answer_changing_condition,
        three_lenses: {
          academia_signal: subtopic.three_lenses.academia_signal,
          industrial_lab_signal: subtopic.three_lenses.industrial_lab_signal,
          industry_signal: subtopic.three_lenses.industry_signal,
          gap_diagnosis: subtopic.three_lenses.gap_diagnosis,
        },
        plain_language_audit: {
          cliche_count: subtopic.plain_language_audit.cliche_count,
          circular_why_count: subtopic.plain_language_audit.circular_why_count,
          avg_sentence_words: subtopic.plain_language_audit.avg_sentence_words,
          has_sha256: subtopic.plain_language_audit.has_sha256,
          has_disproof_test: subtopic.plain_language_audit.has_disproof_test,
        },
      })),
    })),
  };
}
