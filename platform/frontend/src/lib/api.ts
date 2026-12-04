"use client";
import { useEffect, useState } from "react";
export const base = "/api/v1";
export async function request<T>(
  path: string,
  method = "GET",
  body?: unknown,
  signal?: AbortSignal,
): Promise<T> {
  const headers = new Headers({ "Content-Type": "application/json" });
  const isFeedbackReview =
    method !== "GET" &&
    path.startsWith("/platform/feedback/proposals/") &&
    path.endsWith("/reviews");
  if (isFeedbackReview) {
    const csrfResponse = await fetch(base + "/platform/feedback/session/csrf", {
      method: "GET",
      credentials: "same-origin",
      signal,
    });
    if (!csrfResponse.ok) {
      throw Error((await csrfResponse.text()).slice(0, 350));
    }
    const { csrf_token: csrfToken } = (await csrfResponse.json()) as {
      csrf_token: string;
    };
    headers.set("X-CSRF-Token", csrfToken);
  }
  const r = await fetch(base + path, {
    method,
    signal,
    headers,
    credentials: "same-origin",
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!r.ok) throw Error((await r.text()).slice(0, 350));
  return r.json();
}
export function useData<T>(path: string, body?: unknown) {
  const [data, set] = useState<T>(),
    [error, fail] = useState("");
  const key = JSON.stringify(body);
  useEffect(() => {
    const c = new AbortController();
    fail("");
    set(undefined);
    request<T>(
      path,
      key ? "POST" : "GET",
      key ? JSON.parse(key) : undefined,
      c.signal,
    )
      .then(set)
      .catch((e) => {
        if (!c.signal.aborted) fail(e.message);
      });
    return () => c.abort();
  }, [path, key]);
  return { data, error };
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
