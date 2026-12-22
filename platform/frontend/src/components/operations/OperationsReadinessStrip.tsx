"use client";
import { useCallback, useEffect, useState } from "react";
import {
  fetchAtlasReadiness,
  type AtlasReadinessResult,
  type AtlasReadinessState,
} from "./operationsHelpers";

const DOT_COLORS: Record<AtlasReadinessState | "checking", string> = {
  ready: "#78e4c1",
  degraded: "#efc98d",
  offline: "#fb9892",
  checking: "#7ca8d6",
};

export function OperationsReadinessStrip() {
  const [readiness, setReadiness] = useState<AtlasReadinessResult | null>(null);
  const [checking, setChecking] = useState(true);

  const checkReadiness = useCallback(async (signal?: AbortSignal) => {
    setChecking(true);
    const result = await fetchAtlasReadiness(fetch, signal);
    if (!signal?.aborted) {
      setReadiness(result);
      setChecking(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void checkReadiness(controller.signal);
    return () => controller.abort();
  }, [checkReadiness]);

  const currentState: AtlasReadinessState | "checking" =
    checking && !readiness ? "checking" : (readiness?.state ?? "offline");
  const label =
    checking && !readiness ? "Checking Atlas API…" : (readiness?.label ?? "Atlas API offline");

  return (
    <div
      className="row"
      style={{ margin: "0.75rem 0", alignItems: "center", justifyContent: "space-between" }}
      aria-label="Atlas API readiness"
    >
      <div className="row" style={{ alignItems: "center" }}>
        <span
          className="tag"
          data-testid="atlas-readiness-pill"
          data-readiness-state={currentState}
          role="status"
          style={{ display: "inline-flex", alignItems: "center", gap: "0.45rem" }}
        >
          <span
            aria-hidden="true"
            style={{
              width: 8,
              height: 8,
              borderRadius: 999,
              background: DOT_COLORS[currentState],
              display: "inline-block",
            }}
          />
          <span>{label}</span>
        </span>
        {readiness && (
          <span className="muted">
            {readiness.detail} · checked {new Date(readiness.checkedAt).toLocaleTimeString()}
          </span>
        )}
      </div>
      <button
        type="button"
        disabled={checking}
        onClick={() => void checkReadiness()}
      >
        {checking ? "Checking readiness…" : "Recheck API readiness"}
      </button>
    </div>
  );
}
