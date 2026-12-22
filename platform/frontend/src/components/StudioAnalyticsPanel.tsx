"use client";

import { useMemo, useState } from "react";
import {
  ConnectionGraph,
  EvidenceKindMatrix,
  FalsifierGauge,
  type FalsifierGaugeRow,
  type GraphEdge,
  type GraphNode,
  type MatrixFinding,
} from "@mehtama1234/signal-desk-ui/charts";

export interface StudioAnalyticsPacket {
  id: string;
  repo: string;
  repo_label: string;
  slug: string;
  title: string;
  fundamental_limit: string;
  claims_allowed: boolean;
  provenance: { sha256: string };
  why_ladder: { disproof_test: string };
}

export interface StudioAnalyticsRepo {
  name: string;
  label: string;
  packet_count: number;
  labs_count: number;
  limits: string[];
}

const LIMIT_LABELS: Record<string, string> = {
  information: "Information",
  waiting_or_movement: "Waiting or Movement",
  feedback_or_delay: "Feedback or Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive or Proxy Gap",
};

export function StudioAnalyticsPanel({
  repos,
  packets,
  onSelectLimit,
}: {
  repos: StudioAnalyticsRepo[];
  packets: StudioAnalyticsPacket[];
  onSelectLimit: (limit: string) => void;
}) {
  const [view, setView] = useState<"matrix" | "graph" | "falsifier">("matrix");

  const { areas, findings } = useMemo(() => {
    const limitKeys = Object.keys(LIMIT_LABELS);
    const areaRows = limitKeys.map((k) => ({ id: k, name: LIMIT_LABELS[k] }));
    const matrixFindings: MatrixFinding[] = [];
    for (const k of limitKeys) {
      const inLimit = packets.filter((p) => p.fundamental_limit === k);
      const pinned = inLimit.filter((p) => Boolean(p.provenance.sha256)).length;
      const promoted = inLimit.filter((p) => p.claims_allowed).length;
      if (inLimit.length > 0) {
        matrixFindings.push({
          area: k,
          kind: "reading",
          title: `${inLimit.length} MML briefs across ${new Set(inLimit.map((p) => p.repo)).size} courses`,
          href: `#limit-${k}`,
          figure: `${pinned}/${inLimit.length} SHA-256 pinned`,
          note: "Draft evidence awaiting independent human Meaning Review",
        });
      }
      if (promoted > 0) {
        matrixFindings.push({
          area: k,
          kind: "company",
          title: `${promoted} human-reviewed briefs`,
          href: `#limit-${k}`,
          figure: `${promoted} approved`,
          note: "claims_allowed: true",
        });
      }
    }
    return { areas: areaRows, findings: matrixFindings };
  }, [packets]);

  const { nodes, edges } = useMemo(() => {
    const limitKeys = Object.keys(LIMIT_LABELS);
    const topRepos = repos.filter((r) => r.packet_count > 0).slice(0, 8);
    const gNodes: GraphNode[] = [
      ...limitKeys.map((k, idx) => ({
        id: `limit:${k}`,
        type: "concept" as const,
        label: LIMIT_LABELS[k],
        x: 120,
        y: 55 + idx * 66,
        about: `${packets.filter((p) => p.fundamental_limit === k).length} Why-Ladder briefs bottom out in ${LIMIT_LABELS[k]}.`,
        labelAt: "right" as const,
      })),
      ...topRepos.map((r, idx) => ({
        id: `repo:${r.name}`,
        type: "project" as const,
        label: r.label.slice(0, 26),
        x: 520,
        y: 45 + idx * 52,
        about: `${r.label}: ${r.packet_count} Why-Ladder briefs and ${r.labs_count} Zero-GPU labs.`,
        labelAt: "right" as const,
      })),
    ];
    const gEdges: GraphEdge[] = [];
    for (const r of topRepos) {
      for (const lim of r.limits.slice(0, 2)) {
        if (!LIMIT_LABELS[lim]) continue;
        gEdges.push({
          from: `limit:${lim}`,
          to: `repo:${r.name}`,
          label: `${LIMIT_LABELS[lim]} → ${r.label}`,
          evidence: r.labs_count > 0 ? "Laboratory" : "Modelled",
          tag: "reading",
          source: `${r.name}/analysis/why-ladder/`,
        });
      }
    }
    return { nodes: gNodes, edges: gEdges };
  }, [repos, packets]);

  const falsifierRows = useMemo<FalsifierGaugeRow[]>(() => {
    const total = Math.max(1, packets.length);
    const withDisproof = packets.filter((p) => p.why_ladder.disproof_test.trim().length > 10).length;
    const withSha = packets.filter((p) => p.provenance.sha256.trim().length >= 32).length;
    const promoted = packets.filter((p) => p.claims_allowed).length;
    return [
      {
        id: "sha-pinning",
        label: "SHA-256 source pinning < 95%",
        source: `Constellation manifest (${packets.length} briefs)`,
        op: "<",
        threshold: 95,
        latest: Math.round((withSha / total) * 100),
        scale: 100,
        unit: "%",
        status: withSha / total >= 0.95 ? "Holding" : "Tripped",
      },
      {
        id: "disproof-coverage",
        label: "Explicit disproof test < 90%",
        source: `Constellation manifest (${packets.length} briefs)`,
        op: "<",
        threshold: 90,
        latest: Math.round((withDisproof / total) * 100),
        scale: 100,
        unit: "%",
        status: withDisproof / total >= 0.9 ? "Holding" : "Tripped",
      },
      {
        id: "meaning-review",
        label: "Independent Meaning Review sign-off < 50%",
        source: "Human review gate (claims_allowed)",
        op: "<",
        threshold: 50,
        latest: Math.round((promoted / total) * 100),
        scale: 100,
        unit: "%",
        status: promoted > 0 ? "In progress" : "Awaiting human review",
      },
    ];
  }, [packets]);

  return (
    <section className="panel" data-testid="studio-analytics-panel" style={{ marginBottom: "16px" }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "8px", marginBottom: "12px" }}>
        <div>
          <strong style={{ fontSize: "14px" }}>Constellation Evidence &amp; Collision Analytics (<code>@mehtama1234/signal-desk-ui/charts</code>)</strong>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
          <button
            type="button"
            className={`journey-step ${view === "matrix" ? "active" : ""}`}
            data-testid="analytics-tab-matrix"
            onClick={() => setView("matrix")}
          >
            Evidence Matrix
          </button>
          <button
            type="button"
            className={`journey-step ${view === "graph" ? "active" : ""}`}
            data-testid="analytics-tab-graph"
            onClick={() => setView("graph")}
          >
            6-Limit Connection Graph
          </button>
          <button
            type="button"
            className={`journey-step ${view === "falsifier" ? "active" : ""}`}
            data-testid="analytics-tab-falsifier"
            onClick={() => setView("falsifier")}
          >
            Falsifier &amp; Pinning Gauges
          </button>
        </div>
      </div>

      {view === "matrix" && (
        <div data-testid="analytics-view-matrix" style={{ overflowX: "auto" }}>
          <EvidenceKindMatrix
            label="Course Constellation Evidence Kind Matrix across 6 Fundamental Limits"
            areas={areas}
            findings={findings}
          />
        </div>
      )}

      {view === "graph" && (
        <div data-testid="analytics-view-graph" style={{ overflowX: "auto" }}>
          <ConnectionGraph
            nodes={nodes}
            edges={edges}
            width={760}
            height={460}
            defaultSelected="limit:waiting_or_movement"
          />
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginTop: "8px" }}>
            {Object.entries(LIMIT_LABELS).map(([k, label]) => (
              <button key={k} type="button" className="btn-inline" onClick={() => onSelectLimit(k)}>
                Filter briefs by {label}
              </button>
            ))}
          </div>
        </div>
      )}

      {view === "falsifier" && (
        <div data-testid="analytics-view-falsifier">
          <FalsifierGauge rows={falsifierRows} />
        </div>
      )}
    </section>
  );
}
