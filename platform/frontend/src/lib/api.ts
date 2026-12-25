"use client";
import { useEffect, useState, useSyncExternalStore } from "react";
export const base = "/api/v1";
let reviewerToken = "";
let reviewerSessionVersion = 0;
const reviewerSessionListeners = new Set<() => void>();
function subscribeReviewerSession(listener: () => void) {
  reviewerSessionListeners.add(listener);
  return () => reviewerSessionListeners.delete(listener);
}
function getReviewerSessionVersion() {
  return reviewerSessionVersion;
}
function notifyReviewerSessionChanged() {
  reviewerSessionVersion += 1;
  reviewerSessionListeners.forEach((listener) => listener());
}
export function setReviewerToken(token: string) {
  const nextToken = token.trim();
  if (reviewerToken === nextToken) return;
  reviewerToken = nextToken;
  notifyReviewerSessionChanged();
}
export function clearReviewerToken() {
  if (!reviewerToken) return;
  reviewerToken = "";
  notifyReviewerSessionChanged();
}
function explainApiFailure(status: number, responseBody: string) {
  let detail = responseBody.trim();
  try {
    const payload = JSON.parse(responseBody) as { detail?: unknown };
    if (typeof payload.detail === "string") detail = payload.detail;
    else if (Array.isArray(payload.detail)) {
      detail = payload.detail.map((item) => {
        if (item && typeof item === "object") {
          const issue = item as { loc?: unknown[]; msg?: unknown };
          const location = Array.isArray(issue.loc) ? issue.loc.slice(-1)[0] : undefined;
          return [location, issue.msg].filter((value) => typeof value === "string").join(": ");
        }
        return String(item);
      }).filter(Boolean).join("; ");
    } else if (payload.detail !== undefined) detail = JSON.stringify(payload.detail);
  } catch {
    // Keep plain-text gateway and proxy errors readable.
  }
  detail = detail.slice(0, 350);
  if (status === 401) return "Reviewer session required. Connect a valid reviewer sign-in key in the workspace header, then retry.";
  if (status === 403) {
    return `This action is not allowed for the connected reviewer.${detail ? ` ${detail}` : ""} Check the required permission and reviewer-independence rules.`;
  }
  return detail || `Request failed (${status}).`;
}
async function throwApiFailure(response: Response, limit = 350): Promise<never> {
  const body = (await response.text()).slice(0, limit);
  throw new ApiRequestError(explainApiFailure(response.status, body), response.status, response.headers.get("Retry-After"));
}
export async function uploadArchive(file: File) {
  const response = await fetch(`${base}/atlas/hardware-evidence`, {
    method: "POST",
    cache: "no-store",
    headers: {
      "Content-Type": "application/zip",
      ...(reviewerToken ? { Authorization: `Bearer ${reviewerToken}` } : {}),
    },
    body: file,
  });
  if (!response.ok) await throwApiFailure(response, 500);
  return response.json();
}
export async function downloadArchive(bundleId: string) {
  const response = await fetch(`${base}/atlas/hardware-evidence/${encodeURIComponent(bundleId)}/archive`, {
    cache: "no-store",
    headers: reviewerToken ? { Authorization: `Bearer ${reviewerToken}` } : {},
  });
  if (!response.ok) await throwApiFailure(response);
  return response.blob();
}
export class ApiRequestError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly retryAfter: string | null,
  ) {
    super(message);
    this.name = "ApiRequestError";
  }
}
export async function request<T>(
  path: string,
  method = "GET",
  body?: unknown,
  signal?: AbortSignal,
): Promise<T> {
  const r = await fetch(base + path, {
    method,
    signal,
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      ...(reviewerToken ? { Authorization: `Bearer ${reviewerToken}` } : {}),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!r.ok) await throwApiFailure(r);
  return r.json();
}
/** Opens an authenticated server-sent event stream using the current workspace reviewer. */
export async function streamEvents(
  path: string,
  onEvent: (event: { type: string; data: string; id?: string }) => void,
  signal: AbortSignal,
): Promise<void> {
  const response = await fetch(base + path, {
    cache: "no-store",
    signal,
    headers: {
      Accept: "text/event-stream",
      ...(reviewerToken ? { Authorization: `Bearer ${reviewerToken}` } : {}),
    },
  });
  if (!response.ok) await throwApiFailure(response);
  if (!response.body) throw new Error("The live run stream is unavailable in this browser.");
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  const dispatch = (block: string) => {
    let type = "message";
    let data = "";
    let id: string | undefined;
    for (const line of block.split(/\r?\n/)) {
      if (!line || line.startsWith(":")) continue;
      const separator = line.indexOf(":");
      const field = separator < 0 ? line : line.slice(0, separator);
      const value = separator < 0 ? "" : line.slice(separator + 1).replace(/^ /, "");
      if (field === "event") type = value;
      else if (field === "data") data += (data ? "\n" : "") + value;
      else if (field === "id") id = value;
    }
    if (data) onEvent({ type, data, id });
  };
  try {
    while (!signal.aborted) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      let boundary: number;
      while ((boundary = buffer.search(/\r?\n\r?\n/)) >= 0) {
        const block = buffer.slice(0, boundary);
        const separatorLength = buffer.slice(boundary).startsWith("\r\n\r\n") ? 4 : 2;
        buffer = buffer.slice(boundary + separatorLength);
        dispatch(block);
      }
    }
    buffer += decoder.decode();
    if (buffer.trim()) dispatch(buffer);
  } finally {
    await reader.cancel().catch(() => undefined);
  }
}
/** Sends a request using a feature-specific bearer credential kept by its caller. */
export async function requestWithBearer<T>(
  path: string,
  token: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const r = await fetch(base + path, {
    method,
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!r.ok) await throwApiFailure(r);
  return r.json();
}
export function useData<T>(path: string, body?: unknown, enabled = true) {
  const reviewerSessionVersion = useSyncExternalStore(
    subscribeReviewerSession,
    getReviewerSessionVersion,
    getReviewerSessionVersion,
  );
  const [result, setResult] = useState<{
    path: string;
    key: string;
    sessionVersion: number;
    data?: T;
    error: string;
  }>({ path: "", key: "", sessionVersion: 0, error: "" });
  const [retryVersion, setRetryVersion] = useState(0);
  const key = JSON.stringify(body) ?? "";
  useEffect(() => {
    const c = new AbortController();
    setResult({ path, key, sessionVersion: reviewerSessionVersion, error: "" });
    if (!enabled) return () => c.abort();
    request<T>(
      path,
      key ? "POST" : "GET",
      key ? JSON.parse(key) : undefined,
      c.signal,
    )
      .then((data) => setResult({ path, key, sessionVersion: reviewerSessionVersion, data, error: "" }))
      .catch((e) => {
        if (!c.signal.aborted) setResult({ path, key, sessionVersion: reviewerSessionVersion, error: e.message });
      });
    return () => c.abort();
  }, [path, key, enabled, reviewerSessionVersion, retryVersion]);
  const retry = () => setRetryVersion((version) => version + 1);
  if (!enabled) return { data: undefined, error: "", loading: false, retry };
  const matchesCurrentRequest =
    result.path === path && result.key === key && result.sessionVersion === reviewerSessionVersion;
  if (!matchesCurrentRequest) return { data: undefined, error: "", loading: true, retry };
  return {
    data: result.data,
    error: result.error,
    loading: !result.error && result.data === undefined,
    retry,
  };
}
export const limits = [
  "information",
  "waiting_or_movement",
  "feedback_or_delay",
  "sample_support",
  "boundary_constraint",
  "incentive_or_proxy_gap",
];
export const colors = [
  "#69c5ef",
  "#8e9bff",
  "#6ed4b2",
  "#d59de8",
  "#eebc72",
  "#fb9892",
];
export const words = (s: string) => s.replaceAll("_", " ");
export type Overview = {
  repos_count: number;
  themes_count: number;
  papers_count: number;
  claims_count: number;
  labs_count: number;
  watchlist_count: number;
  limit_distribution: Record<string, number>;
};
export type Lab = {
  id: string;
  topic: string;
  repo_id: string;
  lab_id: string;
  last_metrics_json: Record<string, number>;
  last_takeaway: string;
};
export type LabRun = {
  execution_id: string;
  lab_id: string;
  created_by: string;
  status: "queued" | "running" | "completed" | "rejected" | "failed" | "timed_out" | "interrupted";
  reason?: string | null;
  events: Array<{ status: string; at: string; reason?: string | null }>;
  attempts?: number | null;
  recovery_state?: string | null;
  replay_of_execution_id?: string | null;
  replay_children?: Array<{ execution_id: string; status: string; attempts: number; recovery_state: string }>;
  result?: { metrics: Record<string, unknown>; takeaway: string | null; evidence_class: string } | null;
  disposition?: {
    id: string; replay_execution_id: string; outcome: string; rationale: string;
    created_by: string; created_at: string; source_metrics_sha256: string | null; replay_metrics_sha256: string | null;
  } | null;
  audit_packet_links?: Array<{
    link_id: string; packet_id: string; packet_sha256: string; payload_sha256: string;
    manifest_sha256: string; review_decision_id: string; reviewer: string;
    review_decision_sha256: string; disposition_id: string; disposition_sha256: string;
    link_sha256: string; integrity_valid: boolean; evidence_class: string;
    review_href: string;
  }>;
};
