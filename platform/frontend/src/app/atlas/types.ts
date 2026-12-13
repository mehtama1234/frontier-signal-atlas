import type { Lab } from "../../lib/api";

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

export type AgentOSRunLink = {
  agent_run_id: string;
  agent_replay_run_id: string | null;
  execution_plan_sha256: string;
  decision_receipt_sha256: string;
  replay_input_sha256: string | null;
  replay_comparison_sha256: string | null;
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
  meaning_review_link?: { review_id: string; reviewer_id: string; source_sha256: string; decision: string } | null;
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

export type WatchlistProposalDetail = WatchlistProposal & {
  delivery_events?: WatchlistProposalDeliveryEvent[];
};

export type AtlasFeedbackProposal = {
  proposal_id: string;
  source_agent_run_id: string;
  source_workflow_id: string;
  source_artifact_sha256: string;
  proposer_id: string;
  tenant_id: string;
  title: string;
  summary: string;
  target_theme_id: string | null;
  target_signal_id: string | null;
  evidence_class: string;
  review_status: string;
  claims_allowed: boolean;
  proposal_sha256: string;
  created_at: string;
  latest_review: {
    review_id: string;
    curator_id: string;
    decision: string;
    rationale: string;
    proposal_sha256: string;
    review_sha256: string;
    created_at: string;
  } | null;
  reviews: Array<{
    review_id: string;
    curator_id: string;
    decision: string;
    rationale: string;
    proposal_sha256: string;
    review_sha256: string;
    created_at: string;
  }>;
};
