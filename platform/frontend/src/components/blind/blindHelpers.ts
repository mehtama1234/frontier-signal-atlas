export type BlindPhase = "verify" | "correct" | "escalate";

export type BlindResolution = "accept" | "correct" | "escalated" | "unresolved";

export type BlindReviewItem = {
  session_id: string;
  completed: number;
  total: number;
  item?: string;
  question?: string;
  lines?: Record<string, string>;
  selection?: string;
};

export type IncomingDriftProposal = {
  proposal_id: string;
  proposal_sha256: string;
  source_run_id: number;
  source_module: string;
  hardware_id: string;
  disproof_signal: string;
  target_atlas_slug: string;
  reason: string;
  status: string;
  claims_allowed: false;
};

export type PhaseElapsed = Record<BlindPhase, number>;

export type InterruptionState = {
  count: number;
  seconds: number;
  since: number;
};

export type ClockSnapshot = {
  elapsed: PhaseElapsed;
  phase: BlindPhase;
  interruption: InterruptionState;
};

export type BlindSubmissionPayload = {
  item: string;
  final_selection: string;
  resolution: BlindResolution;
  interruptions: number;
  paused_seconds: number;
  verify_seconds: number;
  correct_seconds: number;
  escalate_seconds: number;
  fallback_cost_usd: number | null;
};

export const BLIND_ENDPOINT = "/decisions/extraction";
export const DEFAULT_DRIFT_STATUS = "draft_awaiting_meaning_review";

const VALID_PHASES: readonly BlindPhase[] = ["verify", "correct", "escalate"];
const BASE64URL_PATTERN = /^[A-Za-z0-9\-_]+=*$/;

export function createEmptyElapsed(): PhaseElapsed {
  return { verify: 0, correct: 0, escalate: 0 };
}

export function createEmptyInterruption(): InterruptionState {
  return { count: 0, seconds: 0, since: 0 };
}

export function buildBlindClockKey(itemId: string): string {
  return `blind-clock:${itemId}`;
}

export function buildBlindSessionKey(runId: string): string {
  return `blind-session:${runId}`;
}

export function encodeDriftProposalParam(proposal: IncomingDriftProposal): string {
  const bytes = new TextEncoder().encode(JSON.stringify(proposal));
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function decodeDriftProposalParam(encoded: string | null | undefined): IncomingDriftProposal | null {
  if (typeof encoded !== "string") {
    return null;
  }
  const trimmed = encoded.trim();
  if (!trimmed || !BASE64URL_PATTERN.test(trimmed)) {
    return null;
  }
  try {
    const normalized = trimmed.replace(/-/g, "+").replace(/_/g, "/");
    const pad = normalized.length % 4 === 0 ? "" : "=".repeat(4 - (normalized.length % 4));
    const binary = atob(normalized + pad);
    const bytes = Uint8Array.from(binary, (c) => c.charCodeAt(0));
    const parsed: unknown = JSON.parse(new TextDecoder().decode(bytes));
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      return null;
    }
    const candidate = parsed as Record<string, unknown>;
    if (
      typeof candidate.proposal_id !== "string" ||
      candidate.proposal_id.trim().length === 0 ||
      typeof candidate.proposal_sha256 !== "string" ||
      candidate.proposal_sha256.trim().length === 0
    ) {
      return null;
    }
    // Enforce Human Meaning Review Gate: reject any incoming draft that asserts claims_allowed: true.
    if (candidate.claims_allowed !== undefined && candidate.claims_allowed !== false) {
      return null;
    }

    const rawRunId = Number(candidate.source_run_id);
    const sourceRunId = Number.isFinite(rawRunId) && rawRunId >= 0 ? rawRunId : 0;

    return {
      proposal_id: candidate.proposal_id.trim(),
      proposal_sha256: candidate.proposal_sha256.trim(),
      source_run_id: sourceRunId,
      source_module:
        typeof candidate.source_module === "string" && candidate.source_module.trim()
          ? candidate.source_module.trim()
          : "unknown",
      hardware_id:
        typeof candidate.hardware_id === "string" && candidate.hardware_id.trim()
          ? candidate.hardware_id.trim()
          : "unknown",
      disproof_signal:
        typeof candidate.disproof_signal === "string" && candidate.disproof_signal.trim()
          ? candidate.disproof_signal.trim()
          : "triggers_disproof",
      target_atlas_slug: typeof candidate.target_atlas_slug === "string" ? candidate.target_atlas_slug.trim() : "",
      reason: typeof candidate.reason === "string" ? candidate.reason.trim() : "",
      status:
        typeof candidate.status === "string" && candidate.status.trim()
          ? candidate.status.trim()
          : DEFAULT_DRIFT_STATUS,
      claims_allowed: false,
    };
  } catch {
    return null;
  }
}

export function formatDriftBannerHead(proposal: IncomingDriftProposal): string {
  return `Incoming RooflineOS Drift Proposal · ${proposal.proposal_id}`;
}

export function formatDriftBannerLine(proposal: IncomingDriftProposal): string {
  const target = proposal.target_atlas_slug || "unspecified";
  return `${proposal.reason} (Source Run #${proposal.source_run_id} · ${proposal.source_module} on ${proposal.hardware_id} · Signal: ${proposal.disproof_signal} · Target: ${target} · Fingerprint: ${proposal.proposal_sha256})`;
}

export function buildRooflineRunHref(origin: string, sourceRunId: number): string {
  return `${origin}/?tab=mission&run_id=${sourceRunId}`;
}

export function buildReceiptHref(sessionId: string): string {
  return `/api/v1${BLIND_ENDPOINT}/blind/${sessionId}/receipt`;
}

export function getSelectableOptions(lines?: Record<string, string>): string[] {
  return [...Object.keys(lines || {}), "ABSENT"];
}

export function isValidSelection(selection: string | undefined, lines?: Record<string, string>): boolean {
  return getSelectableOptions(lines).includes(selection || "");
}

export function getPhaseActionLabel(phase: BlindPhase): string {
  if (phase === "verify") return "verification";
  if (phase === "correct") return "correction";
  return "escalation";
}

export function getFinalSelectionResolution(phase: BlindPhase): "correct" | "escalated" {
  return phase === "correct" ? "correct" : "escalated";
}

export function parseFallbackCostUsd(raw: string): number | null {
  const trimmed = raw.trim();
  if (trimmed === "") {
    return null;
  }
  const parsed = Number(trimmed);
  return Number.isFinite(parsed) ? parsed : null;
}

export function parseClockSnapshot(raw: string | null): ClockSnapshot {
  const defaults: ClockSnapshot = {
    elapsed: createEmptyElapsed(),
    phase: "verify",
    interruption: createEmptyInterruption(),
  };
  if (!raw) {
    return defaults;
  }
  try {
    const parsed = JSON.parse(raw) as Record<string, unknown> | null;
    if (!parsed || typeof parsed !== "object") {
      return defaults;
    }
    const rawElapsed = (parsed.elapsed ?? parsed) as Partial<PhaseElapsed>;
    const elapsed: PhaseElapsed = {
      verify: typeof rawElapsed.verify === "number" && Number.isFinite(rawElapsed.verify) ? rawElapsed.verify : 0,
      correct: typeof rawElapsed.correct === "number" && Number.isFinite(rawElapsed.correct) ? rawElapsed.correct : 0,
      escalate:
        typeof rawElapsed.escalate === "number" && Number.isFinite(rawElapsed.escalate) ? rawElapsed.escalate : 0,
    };
    const rawInterruption = parsed.interruption as Partial<InterruptionState> | undefined;
    const interruption: InterruptionState = {
      count:
        typeof rawInterruption?.count === "number" && Number.isFinite(rawInterruption.count)
          ? rawInterruption.count
          : 0,
      seconds:
        typeof rawInterruption?.seconds === "number" && Number.isFinite(rawInterruption.seconds)
          ? rawInterruption.seconds
          : 0,
      since:
        typeof rawInterruption?.since === "number" && Number.isFinite(rawInterruption.since)
          ? rawInterruption.since
          : 0,
    };
    const phase: BlindPhase =
      typeof parsed.phase === "string" && VALID_PHASES.includes(parsed.phase as BlindPhase)
        ? (parsed.phase as BlindPhase)
        : "verify";
    return { elapsed, phase, interruption };
  } catch {
    return defaults;
  }
}

export function buildBlindSubmissionPayload(params: {
  item: string;
  choice: string;
  resolution: BlindResolution;
  interruption: Pick<InterruptionState, "count" | "seconds">;
  elapsed: PhaseElapsed;
  fallback: string;
}): BlindSubmissionPayload {
  return {
    item: params.item,
    final_selection: params.choice || "ABSENT",
    resolution: params.resolution,
    interruptions: params.interruption.count,
    paused_seconds: params.interruption.seconds,
    verify_seconds: params.elapsed.verify,
    correct_seconds: params.elapsed.correct,
    escalate_seconds: params.elapsed.escalate,
    fallback_cost_usd: parseFallbackCostUsd(params.fallback),
  };
}
