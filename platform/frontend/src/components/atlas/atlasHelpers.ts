import type { Lab } from "../../lib/api";

export const ATLAS_VIEWS = [
  "themes",
  "papers",
  "claims",
  "watchlist",
  "feedback",
] as const;

export type AtlasView = (typeof ATLAS_VIEWS)[number];

export const ATLAS_VIEW_LABELS: Record<AtlasView, string> = {
  themes: "Themes & Three-View matrix",
  papers: "Paper findings",
  claims: "Red-team claim audit",
  watchlist: "2027 watchlist",
  feedback: "Feedback proposals",
};

export const WATCHLIST_EVAL_STATUSES = [
  "watching",
  "confirmed",
  "falsified",
  "inconclusive",
] as const;

export type WatchlistEvalStatus = (typeof WATCHLIST_EVAL_STATUSES)[number];

export const CANONICAL_WATCHLIST_STATUSES = ["watch", "on_track"] as const;

export type Theme = {
  id: string;
  slug: string;
  repo_id: string;
  title: string;
  fundamental_limit: string;
  academia_signal: string;
  industrial_lab_signal: string;
  industry_signal: string;
  gap_diagnosis: string;
};

export type Detail = Theme & {
  mml_json: {
    layer_1_plain_answer?: string;
    why_ladder?: Record<string, string>;
    familiar_situation?: { what_analogy_does_not_preserve?: string };
    evidence?: { source_sha256?: string };
    review_status?: string;
    claims_allowed?: boolean;
  } | null;
  deep_survey_md?: string;
  labs: Lab[];
};

export type MeaningReview = {
  id: string;
  theme_id: string;
  decision: "accept" | "revise" | "reject";
  reviewer: string;
  rationale: string;
  disproof_verified: boolean;
  review_status: string;
  claims_allowed: boolean;
  created_at: string;
  review_ledger_entry?: {
    packet_id: string;
    decision: string;
    self_grade: string;
    reviewer_note: string;
    timestamp_utc: string;
    next_revisit_utc: string;
  };
};

export type Row = Record<string, string>;

export type AgentOSRunLink = {
  agent_run_id: string;
  agent_replay_run_id: string | null;
  execution_plan_sha256: string;
  decision_receipt_sha256: string;
  replay_input_sha256: string | null;
  replay_comparison_sha256: string | null;
};

export type EvalResult = Row & {
  evaluation?: {
    signal_id: string;
    previous_status: string;
    proposed_status: string;
    review_status: string;
    observed_value: number;
    unit: string;
    evidence: string;
    source_url: string;
    evaluator: string;
    created_at: string;
    agentos_run_link?: AgentOSRunLink | null;
  };
};

export type MeaningReviewLink = {
  review_id: string;
  theme_id: string;
  reviewer_id?: string;
  source_sha256: string;
  decision: string;
  review_status: string;
  claims_allowed: boolean;
  reviewed_at: string | null;
};

export type WatchlistObservation = {
  id: string;
  signal_id: string;
  proposed_status: string;
  observed_value: number;
  unit: string;
  evidence: string;
  evaluator: string | null;
  source_url: string | null;
  review_status: string;
  created_at: string;
  agentos_run_link?: AgentOSRunLink | null;
  meaning_review_link?: MeaningReviewLink | null;
};

export type WatchlistProposalEntry = {
  observation_id: string;
  signal_id: string;
  proposed_status: string;
  observed_value: number;
  unit: string;
  evidence_sha256: string;
  review_status: string;
  evidence_class: string;
  agentos_run_link?: { agent_run_id: string; agent_replay_run_id: string | null } | null;
  meaning_review_link?: {
    review_id: string;
    reviewer_id: string;
    source_sha256: string;
    decision: string;
  } | null;
};

export type WatchlistProposal = {
  id: string;
  status: string;
  snapshot_sha256: string;
  payload_sha256: string;
  record_sha256: string;
  base_revision: string;
  created_by: string | null;
  created_at: string | null;
  source_observation_ids: string[];
  payload: { version: string; entries: WatchlistProposalEntry[] };
};

export type WatchlistProposalDeliveryEvent = {
  id: string;
  event_sha256: string;
  created_at: string | null;
  recorded_by: string | null;
  event: {
    source?: "github_signed_webhook";
    observation?: string;
    status?: "validated" | "published" | "failed";
    branch?: string;
    commit?: string | null;
    pull_request_url: string | null;
    changed_paths?: string[];
    ci_status: "not_observed" | "pending" | "success" | "failure";
    ci_observed_at: string | null;
    workflow_run_id?: number;
    workflow_name?: string | null;
    workflow_url?: string | null;
    head_sha?: string;
  };
};

export type FeedbackReview = {
  id: string;
  proposal_id: string;
  decision: "accept" | "revise" | "reject";
  reviewed_by: string;
  rationale: string;
  proposal_sha256: string;
  created_at: string;
  claims_allowed: false;
  atlas_promotion_authorized: false;
};

export type FeedbackSourceRef = {
  evidence_bundle_id: string;
  source_id: string;
  repository: string;
  revision: string;
  revision_kind: string;
  source_ref: string;
  source_sha256: string;
  inspection_scope: string;
  access_class: string;
};

export type FeedbackProposal = {
  id: string;
  source_run_id: string;
  proposal_sha256: string;
  created_at: string;
  proposal: {
    status: string;
    review_required: boolean;
    reviewed_by: string | null;
    claims_allowed: false;
    atlas_promotion_authorized: false;
    source: {
      agentos_run_id: string;
      mission_ref?: string;
      mission_sha256?: string;
      plan_ref?: string;
      plan_sha256?: string;
      evidence_bundles?: { id: string; sha256: string }[];
      source_refs?: FeedbackSourceRef[];
      contracts?: Record<string, { id: string; sha256: string }>;
    };
    decision: { value: string; gate_status: string; rationale: string };
    task_quality?: { metric?: string; value?: number; unit?: string; evidence_class?: string };
    observations?: { metric?: string; value?: number; unit?: string; evidence_class?: string }[];
    artifacts?: { id?: string; sha256?: string; uri?: string }[];
  };
};

export type FeedbackQueueItem = { proposal: FeedbackProposal; review: FeedbackReview | null };

export type AtlasLocationState = {
  tab: AtlasView;
  linkedObservationId: string;
  selectedProposalId: string;
  evalSignalId: string;
  reviewThemeId: string;
  repo: string;
  limit: string;
  q: string;
};

export function pinnedSourceHref(source: FeedbackSourceRef): string | null {
  if (source.revision_kind !== "git_commit" || !/^[0-9a-f]{40}$/.test(source.revision)) {
    return null;
  }
  try {
    const repository = new URL(source.repository);
    if (repository.protocol !== "https:" || repository.hostname !== "github.com") {
      return null;
    }
    const repoName = repository.pathname.split("/").filter(Boolean).at(-1);
    if (!repoName) return null;
    const sourcePath = source.source_ref.replace(/^\/+/, "");
    const relativePath = sourcePath.startsWith(repoName + "/")
      ? sourcePath.slice(repoName.length + 1)
      : sourcePath;
    if (
      !relativePath ||
      relativePath.split("/").some((part) => part === ".." || part === ".")
    ) {
      return null;
    }
    const encodedPath = relativePath.split("/").map(encodeURIComponent).join("/");
    return `${repository.origin}${repository.pathname.replace(/\/$/, "")}/blob/${source.revision}/${encodedPath}`;
  } catch {
    return null;
  }
}

export function curatorIdentityError(error: unknown): string {
  const status =
    typeof error === "object" && error !== null && "status" in error
      ? (error as { status?: unknown }).status
      : undefined;
  if (status === 401) {
    return "This signed curator identity is invalid or expired. Connect a current identity with Atlas curator access.";
  }
  if (status === 403) {
    return "This identity lacks Atlas curator access. It needs the atlas_curator role and feedback review read/record permissions.";
  }
  return error instanceof Error ? error.message : String(error);
}

export function formatFeedbackQueueError(error: string): string {
  const normalized = error.toLowerCase();
  if (normalized.includes("scope is missing") || normalized.includes("role is missing")) {
    return "This signed-in identity does not have Atlas curator review access.";
  }
  if (
    normalized.includes("bearer token") ||
    normalized.includes("identity or authorization claims")
  ) {
    return "Sign in with an Atlas curator identity to view this queue.";
  }
  if (normalized.includes("disabled outside explicit local or test")) {
    return "Curator review is disabled in this environment.";
  }
  return error;
}

export function parseAtlasLocationParams(search: string): AtlasLocationState {
  const params = new URLSearchParams(search);
  const requestedView = params.get("view");
  const observationId = params.get("observation") || "";
  const signalId = params.get("signal") || "";
  const themeId = params.get("theme") || "";
  const proposalId = params.get("proposal") || "";
  const view: AtlasView = ATLAS_VIEWS.includes(requestedView as AtlasView)
    ? (requestedView as AtlasView)
    : "themes";
  const tab: AtlasView =
    observationId || signalId || proposalId
      ? "watchlist"
      : themeId
        ? "themes"
        : view;
  return {
    tab,
    linkedObservationId: observationId,
    selectedProposalId: proposalId,
    evalSignalId: signalId,
    reviewThemeId: themeId,
    repo: params.get("repo") || "",
    limit: params.get("limit") || "",
    q: params.get("q") || "",
  };
}

export function buildAtlasViewUrl(currentHref: string, view: AtlasView): string {
  const url = new URL(currentHref);
  if (view === "themes") url.searchParams.delete("view");
  else url.searchParams.set("view", view);
  if (view !== "feedback") url.searchParams.delete("review");
  for (const key of ["observation", "signal", "theme", "proposal"]) {
    url.searchParams.delete(key);
  }
  return url.toString();
}

export function buildAtlasFilterUrl(
  currentHref: string,
  name: "repo" | "limit" | "q",
  value: string,
): string {
  const url = new URL(currentHref);
  if (value) url.searchParams.set(name, value);
  else url.searchParams.delete(name);
  return url.toString();
}

export function buildObservationQueryParams(options: {
  revision: number;
  linkedObservationId?: string;
  selectedSignalId?: string;
}): string {
  const params = new URLSearchParams({
    refresh: String(options.revision),
  });
  if (options.linkedObservationId) {
    params.set("observation_id", options.linkedObservationId);
  } else if (options.selectedSignalId) {
    params.set("signal_id", options.selectedSignalId);
  }
  return params.toString();
}

export function buildProposalDownloadHref(proposal: unknown): string {
  return (
    "data:application/json;charset=utf-8," +
    encodeURIComponent(JSON.stringify(proposal, null, 2))
  );
}

export function getUniqueRepositories(themes: Theme[] | null | undefined): string[] {
  if (!themes?.length) return [];
  return Array.from(new Set(themes.map((t) => t.repo_id)));
}

export function partitionFeedbackQueue(
  items: FeedbackQueueItem[] | null | undefined,
): { pending: FeedbackQueueItem[]; reviewed: FeedbackQueueItem[] } {
  const all = items || [];
  return {
    pending: all.filter((item) => !item.review),
    reviewed: all.filter((item) => Boolean(item.review)),
  };
}

export function resolveActiveThemeId(themes: Theme[], selectedId: string): string {
  if (!themes.length) return "";
  return themes.some((t) => t.id === selectedId) ? selectedId : themes[0].id;
}

export function formatDeliveryEventHeadline(
  event: WatchlistProposalDeliveryEvent["event"],
): string {
  const prefix =
    event.source === "github_signed_webhook"
      ? "GitHub CI"
      : (event.status || "publisher report").replaceAll("_", " ");
  return `${prefix} · CI ${event.ci_status.replaceAll("_", " ")}`;
}

export function isCanonicalWatchlistStatus(status: string): boolean {
  return (CANONICAL_WATCHLIST_STATUSES as readonly string[]).includes(status);
}
