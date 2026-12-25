"use client";

import { useCallback, useEffect, useState } from "react";
import {
  buildExternalGateStatuses,
  DEFAULT_ATLAS_READY_URL,
  DEFAULT_ROOFLINE_READY_URL,
  fetchCrossPlaneReadiness,
  type CrossPlaneReadinessResult,
  type PlaneReadiness,
  type PlaneReadinessStatus,
} from "./overviewHelpers";

const STATUS_DOT_COLORS: Record<PlaneReadinessStatus | "checking", string> = {
  ready: "#78e4c1",
  degraded: "#efc98d",
  offline: "#fb9892",
  checking: "#7ca8d6",
};

const STATUS_LABELS: Record<PlaneReadinessStatus | "checking", string> = {
  ready: "Ready",
  degraded: "Degraded",
  offline: "Offline",
  checking: "Checking…",
};

function statusToAttentionClass(status: PlaneReadinessStatus | "checking"): string {
  if (status === "ready") return "all-clear";
  if (status === "checking") return "in-progress";
  return "needs-attention";
}

function PlaneReadinessCard({
  title,
  eyebrow,
  plane,
  checking,
}: {
  title: string;
  eyebrow: string;
  plane: PlaneReadiness | null;
  checking: boolean;
}) {
  const status: PlaneReadinessStatus | "checking" =
    checking && !plane ? "checking" : (plane?.status ?? "offline");

  return (
    <article
      className="attention-card"
      data-testid={`cross-plane-card-${eyebrow.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`}
      data-readiness-status={status}
    >
      <div className="row attention-card-label">
        <div className="eyebrow">{eyebrow}</div>
        <span
          className={`attention-state ${statusToAttentionClass(status)}`}
          style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}
        >
          <span
            aria-hidden="true"
            style={{
              width: 8,
              height: 8,
              borderRadius: 999,
              background: STATUS_DOT_COLORS[status],
              display: "inline-block",
            }}
          />
          {STATUS_LABELS[status]}
        </span>
      </div>
      <h3>{title}</h3>
      <p>{plane ? plane.detail : "Probing live readiness endpoint…"}</p>
      <dl>
        <div>
          <dt>HTTP status</dt>
          <dd>{plane?.httpStatus ?? "—"}</dd>
        </div>
        {plane?.plane === "atlas" && (
          <div>
            <dt>Database</dt>
            <dd>{plane.database ?? "unknown"}</dd>
          </div>
        )}
        {plane?.plane === "roofline" && (
          <>
            <div>
              <dt>Journal mode</dt>
              <dd>{plane.journalMode ?? "—"}</dd>
            </div>
            <div>
              <dt>Run count</dt>
              <dd>{plane.runCount != null ? plane.runCount : "—"}</dd>
            </div>
          </>
        )}
      </dl>
    </article>
  );
}

export function CrossPlaneHealthMatrix({
  atlasReadyUrl = DEFAULT_ATLAS_READY_URL,
  rooflineReadyUrl = DEFAULT_ROOFLINE_READY_URL,
}: {
  atlasReadyUrl?: string;
  rooflineReadyUrl?: string;
}) {
  const [readiness, setReadiness] = useState<CrossPlaneReadinessResult | null>(
    null,
  );
  const [checking, setChecking] = useState(true);

  const externalGates = buildExternalGateStatuses();

  const refresh = useCallback(async () => {
    setChecking(true);
    const result = await fetchCrossPlaneReadiness(
      atlasReadyUrl,
      rooflineReadyUrl,
    );
    setReadiness(result);
    setChecking(false);
  }, [atlasReadyUrl, rooflineReadyUrl]);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      setChecking(true);
      const result = await fetchCrossPlaneReadiness(
        atlasReadyUrl,
        rooflineReadyUrl,
      );
      if (!cancelled) {
        setReadiness(result);
        setChecking(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [atlasReadyUrl, rooflineReadyUrl]);

  const overallState: PlaneReadinessStatus | "checking" =
    checking && !readiness ? "checking" : (readiness?.overallStatus ?? "offline");

  return (
    <section
      className="panel"
      data-testid="cross-plane-health-matrix"
      aria-labelledby="cross-plane-health-heading"
      style={{ marginTop: "1rem", marginBottom: "1rem" }}
    >
      <div
        className="row"
        style={{ alignItems: "center", justifyContent: "space-between", gap: "1rem" }}
      >
        <div>
          <div className="eyebrow">Cross-plane readiness &amp; external gates</div>
          <h2 id="cross-plane-health-heading">Cross-plane health matrix</h2>
        </div>
        <div className="row" style={{ alignItems: "center", gap: "0.75rem" }}>
          <span
            className="tag"
            role="status"
            data-testid="cross-plane-overall-status"
            data-readiness-status={overallState}
            style={{ display: "inline-flex", alignItems: "center", gap: "0.45rem" }}
          >
            <span
              aria-hidden="true"
              style={{
                width: 8,
                height: 8,
                borderRadius: 999,
                background: STATUS_DOT_COLORS[overallState],
                display: "inline-block",
              }}
            />
            <span>Planes: {STATUS_LABELS[overallState]}</span>
          </span>
          <button
            type="button"
            disabled={checking}
            onClick={() => void refresh()}
            data-testid="cross-plane-refresh-button"
          >
            {checking ? "Refreshing…" : "Refresh readiness"}
          </button>
        </div>
      </div>

      {readiness && (
        <p className="muted" style={{ marginTop: "0.35rem" }}>
          Last checked {new Date(readiness.checkedAt).toLocaleTimeString()} · 4s
          probe timeout with offline fallback.
        </p>
      )}

      <div
        className="attention-grid"
        style={{ marginTop: "0.85rem", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))" }}
      >
        <PlaneReadinessCard
          eyebrow="Plane 01 · Atlas"
          title="Atlas API readiness"
          plane={readiness?.atlas ?? null}
          checking={checking}
        />
        <PlaneReadinessCard
          eyebrow="Plane 02 · RooflineOS"
          title="RooflineOS API readiness"
          plane={readiness?.roofline ?? null}
          checking={checking}
        />
      </div>

      <div style={{ marginTop: "1rem" }}>
        <div className="row" style={{ alignItems: "center", justifyContent: "space-between" }}>
          <div className="eyebrow">External release gates (honest HOLD)</div>
          <span className="muted">Draft only (awaiting human sign-off) until externally verified</span>
        </div>
        <div className="attention-grid" style={{ marginTop: "0.5rem" }}>
          {externalGates.map((gate) => (
            <article
              key={gate.id}
              className="attention-card"
              data-testid={`external-gate-${gate.id}`}
              data-gate-status={gate.status}
              data-claims-allowed={String(gate.claims_allowed)}
            >
              <div className="row attention-card-label">
                <div className="eyebrow">External gate</div>
                <span className="attention-state needs-attention">
                  {gate.status}
                </span>
              </div>
              <h3>{gate.name}</h3>
              <p>{gate.summary}</p>
              <dl>
                <div>
                  <dt>Claims allowed</dt>
                  <dd className="mono">{String(gate.claims_allowed)}</dd>
                </div>
                <div>
                  <dt>Required evidence</dt>
                  <dd>{gate.requiredEvidence}</dd>
                </div>
              </dl>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
