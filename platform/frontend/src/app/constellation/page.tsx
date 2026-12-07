"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { ArrowRight, Compass, Network } from "lucide-react";
import knowledgeData from "../../data/studio-knowledge.json";
import paperData from "../../data/paper-findings.json";

const LIMITS = [
  "information",
  "incentive_or_proxy_gap",
  "feedback_or_delay",
  "boundary_constraint",
  "sample_support",
  "waiting_or_movement",
] as const;

const NORTH_STARS = ["AgentOS", "FabricOS", "AtlasOS"] as const;

const NORTH_STAR_ROUTES: Record<string, string> = {
  AgentOS: "/agents",
  FabricOS: "/fabric",
  AtlasOS: "/atlas",
};

export default function ConstellationPage() {
  const [selectedNode, setSelectedNode] = useState<{ col: number; id: string; label: string } | null>({
    col: 2,
    id: "incentive_or_proxy_gap",
    label: "incentive or proxy gap",
  });

  const courses = knowledgeData.courses;
  const papers = paperData.papers;
  const edges = knowledgeData.constellation;

  const connectedSet = useMemo(() => {
    const active = new Set<string>();
    if (!selectedNode) return active;
    active.add(selectedNode.id);

    // Propagate bidirectionally across all 4 columns
    let changed = true;
    while (changed) {
      changed = false;
      for (const e of edges.course_to_limit) {
        if (active.has(e.from) && !active.has(e.to)) { active.add(e.to); changed = true; }
        if (active.has(e.to) && !active.has(e.from)) { active.add(e.from); changed = true; }
      }
      for (const e of edges.limit_to_paper) {
        if (active.has(e.from) && !active.has(e.to)) { active.add(e.to); changed = true; }
        if (active.has(e.to) && !active.has(e.from)) { active.add(e.from); changed = true; }
      }
      for (const e of edges.paper_to_north_star) {
        if (active.has(e.from) && !active.has(e.to)) { active.add(e.to); changed = true; }
        if (active.has(e.to) && !active.has(e.from)) { active.add(e.from); changed = true; }
      }
    }
    return active;
  }, [selectedNode, edges]);

  const isHighlighted = (id: string) => !selectedNode || connectedSet.has(id);

  return (
    <div style={{ display: "grid", gap: "1.25rem" }}>
      <header className="panel" style={{ padding: "1.25rem 1.5rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", opacity: 0.75, fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          <Network size={15} />
          <span>4-Column Causal Path Explorer</span>
        </div>
        <h1 style={{ margin: "0.35rem 0 0.45rem", fontSize: "1.6rem" }}>
          Limit Constellation: 10 Courses → 6 Limits → 16 Papers → 3 North Stars
        </h1>
        <p style={{ margin: 0, opacity: 0.85, maxWidth: "78ch", lineHeight: 1.5 }}>
          Click any course, fundamental limit, paper finding, or product North Star to illuminate its entire causal path
          across the platform.
        </p>
      </header>

      {selectedNode && (
        <section className="panel" data-testid="constellation-inspector" style={{ padding: "0.9rem 1.2rem", display: "flex", flexWrap: "wrap", gap: "0.75rem", alignItems: "center", justifyContent: "space-between" }}>
          <div>
            <span style={{ fontSize: "0.76rem", opacity: 0.7, textTransform: "uppercase" }}>Active Causal Focus: </span>
            <strong>{selectedNode.label}</strong>{" "}
            <span style={{ fontSize: "0.82rem", opacity: 0.78 }}>({connectedSet.size} connected nodes lit across all 4 columns)</span>
          </div>
          <div style={{ display: "flex", gap: "0.6rem", fontSize: "0.82rem" }}>
            <Link href="/courses" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Course Library <ArrowRight size={13} /></Link>
            <Link href="/papers" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Paper Findings <ArrowRight size={13} /></Link>
            <Link href="/playground" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Interactive Labs <ArrowRight size={13} /></Link>
            <button type="button" onClick={() => setSelectedNode(null)} style={{ fontSize: "0.76rem", padding: "0.2rem 0.55rem", borderRadius: "4px", cursor: "pointer" }}>
              Clear focus
            </button>
          </div>
        </section>
      )}

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "0.9rem", alignItems: "start" }}>
        <div className="panel" style={{ padding: "0.9rem", display: "grid", gap: "0.45rem" }}>
          <div style={{ fontSize: "0.74rem", fontWeight: 700, textTransform: "uppercase", opacity: 0.7 }}>1 · 10 Course Repos</div>
          {courses.map((c) => {
            const lit = isHighlighted(c.repo);
            const active = selectedNode?.id === c.repo;
            return (
              <button
                key={c.repo}
                type="button"
                data-testid={`node-course-${c.repo}`}
                onClick={() => setSelectedNode({ col: 1, id: c.repo, label: c.title })}
                style={{
                  textAlign: "left",
                  padding: "0.5rem 0.65rem",
                  borderRadius: "6px",
                  border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                  opacity: lit ? 1 : 0.32,
                  cursor: "pointer",
                  fontSize: "0.82rem",
                  background: "transparent",
                  color: "inherit",
                }}
              >
                <div style={{ fontWeight: 600 }}>{c.title}</div>
                <div style={{ fontSize: "0.71rem", opacity: 0.72 }}>{c.total_harvested_packets} packets</div>
              </button>
            );
          })}
        </div>

        <div className="panel" style={{ padding: "0.9rem", display: "grid", gap: "0.5rem" }}>
          <div style={{ fontSize: "0.74rem", fontWeight: 700, textTransform: "uppercase", opacity: 0.7 }}>2 · 6 Fundamental Limits</div>
          {LIMITS.map((lim) => {
            const lit = isHighlighted(lim);
            const active = selectedNode?.id === lim;
            return (
              <button
                key={lim}
                type="button"
                data-testid={`node-limit-${lim}`}
                onClick={() => setSelectedNode({ col: 2, id: lim, label: lim.replaceAll("_", " ") })}
                style={{
                  textAlign: "left",
                  padding: "0.65rem 0.75rem",
                  borderRadius: "6px",
                  border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                  opacity: lit ? 1 : 0.32,
                  cursor: "pointer",
                  fontSize: "0.84rem",
                  fontWeight: 600,
                  background: "transparent",
                  color: "inherit",
                }}
              >
                <code>{lim}</code>
              </button>
            );
          })}
        </div>

        <div className="panel" style={{ padding: "0.9rem", display: "grid", gap: "0.4rem" }}>
          <div style={{ fontSize: "0.74rem", fontWeight: 700, textTransform: "uppercase", opacity: 0.7 }}>3 · 16 Paper Findings</div>
          {papers.map((p) => {
            const lit = isHighlighted(p.id);
            const active = selectedNode?.id === p.id;
            return (
              <button
                key={p.id}
                type="button"
                data-testid={`node-paper-${p.id}`}
                onClick={() => setSelectedNode({ col: 3, id: p.id, label: p.title })}
                style={{
                  textAlign: "left",
                  padding: "0.45rem 0.6rem",
                  borderRadius: "6px",
                  border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                  opacity: lit ? 1 : 0.32,
                  cursor: "pointer",
                  fontSize: "0.78rem",
                  background: "transparent",
                  color: "inherit",
                }}
              >
                <div style={{ fontWeight: 600 }}>{p.authors_year}</div>
                <div style={{ opacity: 0.78 }}>{p.title.slice(0, 52)}{p.title.length > 52 ? "…" : ""}</div>
              </button>
            );
          })}
        </div>

        <div className="panel" style={{ padding: "0.9rem", display: "grid", gap: "0.65rem" }}>
          <div style={{ fontSize: "0.74rem", fontWeight: 700, textTransform: "uppercase", opacity: 0.7 }}>4 · 3 Product North Stars</div>
          {NORTH_STARS.map((ns) => {
            const lit = isHighlighted(ns);
            const active = selectedNode?.id === ns;
            return (
              <div
                key={ns}
                style={{
                  padding: "0.8rem 0.9rem",
                  borderRadius: "8px",
                  border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                  opacity: lit ? 1 : 0.32,
                  display: "grid",
                  gap: "0.45rem",
                }}
              >
                <button
                  type="button"
                  data-testid={`node-ns-${ns}`}
                  onClick={() => setSelectedNode({ col: 4, id: ns, label: ns })}
                  style={{ textAlign: "left", background: "transparent", border: "none", color: "inherit", padding: 0, cursor: "pointer", fontWeight: 700, fontSize: "1rem", display: "flex", alignItems: "center", gap: "0.4rem" }}
                >
                  <Compass size={16} /> {ns}
                </button>
                <Link href={NORTH_STAR_ROUTES[ns]} style={{ fontSize: "0.8rem", display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>
                  Open {ns} Workspace <ArrowRight size={13} />
                </Link>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
