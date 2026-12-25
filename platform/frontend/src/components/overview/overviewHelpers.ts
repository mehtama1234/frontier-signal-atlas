import { ROOFLINEOS_ORIGIN } from "../CommandPalette";
import type { Overview } from "../../lib/api";

export type FlywheelTelemetry = {
  runs_count: number;
  completed_runs: number;
  halted_runs: number;
  total_tokens_used: number;
  total_tokens_saved: number;
  total_fabric_ms_saved: number;
  flywheel_alerts: {
    run_id: string;
    blueprint_id: string;
    role: string;
    gate_type: string;
    reason: string;
    decision_run_id?: string | null;
  }[];
  watchlist_audits: {
    run_id: string;
    watchlist_count: number;
    watchlist_signal_ids: string[];
    fabric_ms_saved: number;
  }[];
};

export type OperationsAttention = {
  agent_jobs: { expired_leases: number; failed: number };
  lab_worker: {
    status: string;
    queue: { recovery_items: unknown[] };
  };
  publication: {
    proposals_without_delivery_report: number;
    publisher_failures: number;
    ci_pending: number;
    ci_failures: number;
    event_integrity_failures: number;
    shared_review_ledger_proposals_without_tenant_delivery_report: number;
    shared_review_ledger_publisher_failures: number;
    shared_review_ledger_ci_pending: number;
    shared_review_ledger_ci_failures: number;
    shared_review_ledger_event_integrity_failures: number;
  };
};

export type OverviewAttentionSummary = {
  missingReports: number;
  publisherFailures: number;
  ciPending: number;
  ciFailures: number;
  integrityFailures: number;
  agentNeedsReview: boolean;
  labNeedsReview: boolean;
  publicationNeedsReview: boolean;
  attentionAreas: number;
  statusMessage: string;
};

export const OVERVIEW_KPI_KEYS = [
  "repos",
  "themes",
  "papers",
  "claims",
  "labs",
  "watchlist",
] as const;

export type OverviewKpiKey = (typeof OVERVIEW_KPI_KEYS)[number];

export function formatOverviewKpiLabel(key: OverviewKpiKey): string {
  return key === "repos" ? "Repositories" : key[0].toUpperCase() + key.slice(1);
}

export function getOverviewKpiCount(
  overview: Overview | null | undefined,
  key: OverviewKpiKey,
): number | string {
  return (
    overview?.[(key + "_count") as keyof Omit<Overview, "limit_distribution">] ??
    "—"
  );
}

export function summarizeOperationsAttention(
  ops: OperationsAttention | null | undefined,
): OverviewAttentionSummary {
  const publication = ops?.publication;
  const missingReports = publication
    ? publication.proposals_without_delivery_report +
      publication.shared_review_ledger_proposals_without_tenant_delivery_report
    : 0;
  const publisherFailures = publication
    ? publication.publisher_failures +
      publication.shared_review_ledger_publisher_failures
    : 0;
  const ciPending = publication
    ? publication.ci_pending + publication.shared_review_ledger_ci_pending
    : 0;
  const ciFailures = publication
    ? publication.ci_failures + publication.shared_review_ledger_ci_failures
    : 0;
  const integrityFailures = publication
    ? publication.event_integrity_failures +
      publication.shared_review_ledger_event_integrity_failures
    : 0;

  const agentNeedsReview = Boolean(
    ops && (ops.agent_jobs.expired_leases > 0 || ops.agent_jobs.failed > 0),
  );
  const labNeedsReview = Boolean(
    ops &&
      (ops.lab_worker.status !== "healthy" ||
        ops.lab_worker.queue.recovery_items.length > 0),
  );
  const publicationNeedsReview =
    missingReports + publisherFailures + ciFailures + integrityFailures > 0;
  const attentionAreas =
    Number(agentNeedsReview) +
    Number(labNeedsReview) +
    Number(publicationNeedsReview);

  const statusMessage = attentionAreas
    ? `${attentionAreas} of 3 areas need review in this tenant snapshot.`
    : ciPending
      ? `No recovery or failed publication checks. ${ciPending} CI ${ciPending === 1 ? "check is" : "checks are"} still in progress.`
      : "No recovery items or failed publication checks in this tenant snapshot.";

  return {
    missingReports,
    publisherFailures,
    ciPending,
    ciFailures,
    integrityFailures,
    agentNeedsReview,
    labNeedsReview,
    publicationNeedsReview,
    attentionAreas,
    statusMessage,
  };
}

export function computeLimitBarWidth(
  value: number | undefined,
  distribution: Record<string, number> | null | undefined,
): string {
  const maxVal = Math.max(1, ...Object.values(distribution || {}));
  return `${(100 * (value || 0)) / maxVal}%`;
}

export type PlaneReadinessStatus = "ready" | "degraded" | "offline";

export type PlaneReadiness = {
  plane: "atlas" | "roofline";
  name: string;
  url: string;
  status: PlaneReadinessStatus;
  httpStatus: number | null;
  checkedAt: string;
  detail: string;
  database?: string;
  journalMode?: string | null;
  runCount?: number | null;
};

export type CrossPlaneReadinessResult = {
  atlas: PlaneReadiness;
  roofline: PlaneReadiness;
  overallStatus: PlaneReadinessStatus;
  checkedAt: string;
};

export type ExternalGateStatus = {
  id: string;
  name: string;
  status: "HOLD";
  claims_allowed: false;
  summary: string;
  requiredEvidence: string;
};

export const DEFAULT_ATLAS_READY_URL = "/api/v1/ready";
export const DEFAULT_ROOFLINE_READY_URL = `${ROOFLINEOS_ORIGIN}/api/v1/ready`;
export const READINESS_TIMEOUT_MS = 4000;

function extractStringField(
  record: Record<string, unknown> | null,
  keys: string[],
): string | null {
  if (!record) return null;
  for (const key of keys) {
    const val = record[key];
    if (typeof val === "string" && val.trim()) {
      return val.trim();
    }
  }
  return null;
}

function extractNumberField(
  record: Record<string, unknown> | null,
  keys: string[],
): number | null {
  if (!record) return null;
  for (const key of keys) {
    const val = record[key];
    if (typeof val === "number" && Number.isFinite(val)) {
      return val;
    }
  }
  return null;
}

function extractNestedRecord(
  record: Record<string, unknown> | null,
  key: string,
): Record<string, unknown> | null {
  if (!record) return null;
  const nested = record[key];
  if (nested && typeof nested === "object" && !Array.isArray(nested)) {
    return nested as Record<string, unknown>;
  }
  return null;
}

export function normalizePlaneReadiness(
  plane: "atlas" | "roofline",
  url: string,
  httpStatus: number | null,
  payload: unknown,
  checkedAt: string,
): PlaneReadiness {
  const name = plane === "atlas" ? "Atlas API" : "RooflineOS API";
  const record =
    payload && typeof payload === "object" && !Array.isArray(payload)
      ? (payload as Record<string, unknown>)
      : null;
  const rawStatus =
    typeof record?.status === "string" ? record.status.trim().toLowerCase() : "";
  const dbRecord = extractNestedRecord(record, "database");
  const storageRecord = extractNestedRecord(record, "storage");
  const runsRecord = extractNestedRecord(record, "runs");

  const database =
    extractStringField(record, ["database", "db_status"]) ??
    extractStringField(dbRecord, ["status"]) ??
    "unknown";

  const journalMode =
    extractStringField(record, [
      "journal_mode",
      "sqlite_journal_mode",
      "db_journal_mode",
    ]) ??
    extractStringField(dbRecord, ["journal_mode"]) ??
    extractStringField(storageRecord, ["journal_mode"]);

  const runCount =
    extractNumberField(record, ["run_count", "runs_count", "total_runs"]) ??
    extractNumberField(runsRecord, ["count", "total"]);

  if (
    httpStatus != null &&
    httpStatus >= 200 &&
    httpStatus < 300 &&
    record !== null &&
    (rawStatus === "ready" ||
      rawStatus === "ok" ||
      record.ready === true ||
      rawStatus === "")
  ) {
    const detailParts: string[] = [];
    if (database !== "unknown") {
      detailParts.push(`Database ${database}`);
    } else {
      detailParts.push("Readiness endpoint healthy");
    }
    if (journalMode) {
      detailParts.push(`journal ${journalMode}`);
    }
    if (runCount !== null) {
      detailParts.push(`${runCount} ${runCount === 1 ? "run" : "runs"}`);
    }
    return {
      plane,
      name,
      url,
      status: "ready",
      httpStatus,
      checkedAt,
      detail: detailParts.join(" · "),
      database: database === "unknown" ? "ok" : database,
      journalMode,
      runCount,
    };
  }

  if (
    httpStatus === 503 ||
    rawStatus === "not_ready" ||
    rawStatus === "degraded"
  ) {
    return {
      plane,
      name,
      url,
      status: "degraded",
      httpStatus,
      checkedAt,
      detail:
        database !== "unknown"
          ? `Database ${database} (HTTP ${httpStatus ?? 503})`
          : `Readiness check returned HTTP ${httpStatus ?? 503}`,
      database: database === "unknown" ? "error" : database,
      journalMode,
      runCount,
    };
  }

  return {
    plane,
    name,
    url,
    status: "offline",
    httpStatus,
    checkedAt,
    detail:
      httpStatus != null
        ? `Endpoint unavailable (HTTP ${httpStatus})`
        : "Endpoint unreachable; operating in offline fallback",
    database: "unknown",
    journalMode: null,
    runCount: null,
  };
}

async function probeSinglePlane(
  plane: "atlas" | "roofline",
  url: string,
  fetchImpl: typeof fetch,
  timeoutMs: number,
  checkedAt: string,
): Promise<PlaneReadiness> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetchImpl(url, {
      method: "GET",
      cache: "no-store",
      headers: { Accept: "application/json" },
      signal: controller.signal,
    });
    let payload: unknown = null;
    try {
      payload = await response.json();
    } catch {
      payload = null;
    }
    return normalizePlaneReadiness(
      plane,
      url,
      response.status,
      payload,
      checkedAt,
    );
  } catch (error) {
    const isAbort =
      error instanceof Error &&
      (error.name === "AbortError" ||
        error.message.toLowerCase().includes("abort"));
    const message = isAbort
      ? `Timed out after ${timeoutMs}ms`
      : error instanceof Error && error.message
        ? error.message
        : "Network error";
    return {
      plane,
      name: plane === "atlas" ? "Atlas API" : "RooflineOS API",
      url,
      status: "offline",
      httpStatus: null,
      checkedAt,
      detail: `${message}; offline fallback active`,
      database: "unknown",
      journalMode: null,
      runCount: null,
    };
  } finally {
    clearTimeout(timer);
  }
}

export async function fetchCrossPlaneReadiness(
  atlasReadyUrl: string = DEFAULT_ATLAS_READY_URL,
  rooflineReadyUrl: string = DEFAULT_ROOFLINE_READY_URL,
  fetchImpl: typeof fetch = fetch,
  timeoutMs: number = READINESS_TIMEOUT_MS,
): Promise<CrossPlaneReadinessResult> {
  const checkedAt = new Date().toISOString();
  const [atlasSettled, rooflineSettled] = await Promise.allSettled([
    probeSinglePlane("atlas", atlasReadyUrl, fetchImpl, timeoutMs, checkedAt),
    probeSinglePlane(
      "roofline",
      rooflineReadyUrl,
      fetchImpl,
      timeoutMs,
      checkedAt,
    ),
  ]);

  const atlas: PlaneReadiness =
    atlasSettled.status === "fulfilled"
      ? atlasSettled.value
      : {
          plane: "atlas",
          name: "Atlas API",
          url: atlasReadyUrl,
          status: "offline",
          httpStatus: null,
          checkedAt,
          detail: "Probe failed; offline fallback active",
          database: "unknown",
          journalMode: null,
          runCount: null,
        };

  const roofline: PlaneReadiness =
    rooflineSettled.status === "fulfilled"
      ? rooflineSettled.value
      : {
          plane: "roofline",
          name: "RooflineOS API",
          url: rooflineReadyUrl,
          status: "offline",
          httpStatus: null,
          checkedAt,
          detail: "Probe failed; offline fallback active",
          database: "unknown",
          journalMode: null,
          runCount: null,
        };

  let overallStatus: PlaneReadinessStatus = "degraded";
  if (atlas.status === "ready" && roofline.status === "ready") {
    overallStatus = "ready";
  } else if (atlas.status === "offline" && roofline.status === "offline") {
    overallStatus = "offline";
  }

  return {
    atlas,
    roofline,
    overallStatus,
    checkedAt,
  };
}

export function buildExternalGateStatuses(): ExternalGateStatus[] {
  return [
    {
      id: "external-gpu-hardware",
      name: "External GPU Hardware",
      status: "HOLD",
      claims_allowed: false,
      summary:
        "No external multi-GPU cluster measurement bundle is attached to this environment yet.",
      requiredEvidence:
        "Signed hardware benchmark archive with a verified source fingerprint and raw wait time percentiles.",
    },
    {
      id: "production-oidc-jwks",
      name: "Production OIDC/JWKS",
      status: "HOLD",
      claims_allowed: false,
      summary:
        "Workspace uses local reviewer access keys rather than a live production OIDC/JWKS identity provider.",
      requiredEvidence:
        "Verified production issuer discovery document, rotating JWKS keys, and tenant RBAC audit.",
    },
    {
      id: "independent-human-meaning-review",
      name: "Independent Human Review",
      status: "HOLD",
      claims_allowed: false,
      summary:
        "Draft packets remain gated until an independent human reviewer records Accept, Revise, or Reject.",
      requiredEvidence:
        "Signed meaning-review decision entry in the review ledger before claims_allowed flips to true.",
    },
  ];
}
