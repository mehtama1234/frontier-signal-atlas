"use client";
import { useEffect, useState } from "react";
export const base = "/api/v1";
let reviewerToken = "";
export function setReviewerToken(token: string) {
  reviewerToken = token.trim();
}
export function clearReviewerToken() {
  reviewerToken = "";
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
  if (!r.ok)
    throw new ApiRequestError(
      (await r.text()).slice(0, 350),
      r.status,
      r.headers.get("Retry-After"),
    );
  return r.json();
}
export function useData<T>(path: string, body?: unknown, enabled = true) {
  const [result, setResult] = useState<{
    path: string;
    key: string;
    data?: T;
    error: string;
  }>({ path: "", key: "", error: "" });
  const key = JSON.stringify(body) ?? "";
  useEffect(() => {
    const c = new AbortController();
    setResult({ path, key, error: "" });
    if (!enabled) return () => c.abort();
    request<T>(
      path,
      key ? "POST" : "GET",
      key ? JSON.parse(key) : undefined,
      c.signal,
    )
      .then((data) => setResult({ path, key, data, error: "" }))
      .catch((e) => {
        if (!c.signal.aborted) setResult({ path, key, error: e.message });
      });
    return () => c.abort();
  }, [path, key, enabled]);
  if (!enabled) return { data: undefined, error: "" };
  return result.path === path && result.key === key
    ? { data: result.data, error: result.error }
    : { data: undefined, error: "" };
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
};
