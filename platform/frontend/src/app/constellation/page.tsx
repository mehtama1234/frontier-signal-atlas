"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { ArrowRight, Compass, Network } from "lucide-react";

interface ConstellationCourse {
  repo: string;
  title: string;
  total_harvested_packets: number;
}

interface ConstellationPaper {
  id: string;
  title: string;
  authors_year: string;
}

interface ConstellationEdge {
  from: string;
  to: string;
}

interface ConstellationKnowledgeData {
  courses: ConstellationCourse[];
  constellation: {
    course_to_limit: ConstellationEdge[];
    limit_to_paper: ConstellationEdge[];
    paper_to_north_star: ConstellationEdge[];
  };
}

interface PaperFindingsData {
  papers: ConstellationPaper[];
}

const EMPTY_KNOWLEDGE: ConstellationKnowledgeData = {
  courses: [],
  constellation: {
    course_to_limit: [],
    limit_to_paper: [],
    paper_to_north_star: [],
  },
};

const EMPTY_PAPERS: PaperFindingsData = {
  papers: [],
};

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
  const [knowledgeData, setKnowledgeData] = useState<ConstellationKnowledgeData>(EMPTY_KNOWLEDGE);
  const [paperData, setPaperData] = useState<PaperFindingsData>(EMPTY_PAPERS);
  const [loadingData, setLoadingData] = useState<boolean>(true);
  const [selectedNode, setSelectedNode] = useState<{ col: number; id: string; label: string } | null>({
    col: 2,
    id: "incentive_or_proxy_gap",
    label: "incentive or proxy gap",
  });

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      import("../../data/studio-knowledge.json"),
      import("../../data/paper-findings.json"),
    ])
      .then(([kMod, pMod]) => {
        if (cancelled) return;
        setKnowledgeData((kMod.default ?? kMod) as unknown as ConstellationKnowledgeData);
        setPaperData((pMod.default ?? pMod) as unknown as PaperFindingsData);
        setLoadingData(false);
      })
      .catch(() => {
        if (!cancelled) setLoadingData(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const courses = knowledgeData.courses;
  const papers = paperData.papers;
  const edges = knowledgeData.constellation;

  const connectedSet = useMemo(() => {
    const active = new Set<string>();
    if (!selectedNode) return active;
    active.add(selectedNode.id);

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

  // Precompute SVG Bézier coordinates for the 4-column interactive visual map
  const W = 980;
  const H = Math.max(520, courses.length * 30 + 80);
  const colX = [120, 380, 650, 890];
  const yPos = (idx: number, total: number) => 46 + (idx / Math.max(1, total - 1)) * (H - 92);

  const courseY = Object.fromEntries(courses.map((c, i) => [c.repo, yPos(i, courses.length)]));
  const limitY = Object.fromEntries(LIMITS.map((l, i) => [l, yPos(i, LIMITS.length)]));
  const paperY = Object.fromEntries(papers.map((p, i) => [p.id, yPos(i, papers.length)]));
  const nsY = Object.fromEntries(NORTH_STARS.map((ns, i) => [ns, yPos(i, NORTH_STARS.length)]));

  function bezier(x1: number, y1: number, x2: number, y2: number) {
    const mx = (x1 + x2) / 2;
    return `M ${x1} ${y1.toFixed(1)} C ${mx} ${y1.toFixed(1)}, ${mx} ${y2.toFixed(1)}, ${x2} ${y2.toFixed(1)}`;
  }

  return (
    <div style={{ display: "grid", gap: "1.25rem" }}>
      <header className="panel" style={{ padding: "1.25rem 1.5rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", opacity: 0.75, fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          <Network size={15} />
          <span>Interactive 4-Column Bézier Causal Path Explorer</span>
        </div>
        <h1 style={{ margin: "0.35rem 0 0.45rem", fontSize: "1.6rem" }}>
          {loadingData
            ? "Loading Limit Constellation (Courses → 6 Limits → Papers → 3 North Stars)…"
            : `Limit Constellation: ${courses.length} Courses → 6 Limits → ${papers.length} Papers → 3 North Stars`}
        </h1>
        <p style={{ margin: 0, opacity: 0.85, maxWidth: "78ch", lineHeight: 1.5 }}>
          {loadingData
            ? "Fetching course repository graph and paper findings…"
            : "Click any node on the SVG constellation or columns below to illuminate its exact causal paths across all four layers."}
        </p>
      </header>

      {selectedNode && (
        <section className="panel" data-testid="constellation-inspector" style={{ padding: "0.9rem 1.2rem", display: "flex", flexWrap: "wrap", gap: "0.75rem", alignItems: "center", justifyContent: "space-between" }}>
          <div>
            <span style={{ fontSize: "0.76rem", opacity: 0.7, textTransform: "uppercase" }}>Active Causal Focus: </span>
            <strong>{selectedNode.label}</strong>{" "}
            <span style={{ fontSize: "0.82rem", opacity: 0.78 }}>({connectedSet.size} connected nodes lit across all 4 columns)</span>
          </div>
          <div style={{ display: "flex", gap: "0.6rem", flexWrap: "wrap", fontSize: "0.82rem" }}>
            <Link href="/courses" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Course Library <ArrowRight size={13} /></Link>
            <Link href="/studio" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Fleet Studio <ArrowRight size={13} /></Link>
            <Link href="/visionary" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Platform Visionary <ArrowRight size={13} /></Link>
            <Link href="/papers" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Paper Findings <ArrowRight size={13} /></Link>
            <Link href="/playground" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem" }}>Interactive Labs <ArrowRight size={13} /></Link>
            <button type="button" onClick={() => setSelectedNode(null)} style={{ fontSize: "0.76rem", padding: "0.2rem 0.55rem", borderRadius: "4px", cursor: "pointer" }}>
              Clear focus
            </button>
          </div>
        </section>
      )}

      <section className="panel" style={{ padding: "1rem", overflowX: "auto" }}>
        <svg viewBox={`0 0 ${W} ${H}`} data-testid="constellation-svg" style={{ width: "100%", minWidth: "700px", height: "auto", display: "block" }}>
          <text x={colX[0]} y="20" textAnchor="middle" fontSize="11" fontWeight="700" fill="currentColor" opacity="0.7">{courses.length} COURSE REPOS</text>
          <text x={colX[1]} y="20" textAnchor="middle" fontSize="11" fontWeight="700" fill="currentColor" opacity="0.7">6 FUNDAMENTAL LIMITS</text>
          <text x={colX[2]} y="20" textAnchor="middle" fontSize="11" fontWeight="700" fill="currentColor" opacity="0.7">{papers.length} PAPER FINDINGS</text>
          <text x={colX[3]} y="20" textAnchor="middle" fontSize="11" fontWeight="700" fill="currentColor" opacity="0.7">3 NORTH STARS</text>

          {edges.course_to_limit.map((e, i) => {
            const lit = isHighlighted(e.from) && isHighlighted(e.to);
            return (
              <path
                key={`cl-${i}`}
                d={bezier(colX[0] + 6, courseY[e.from], colX[1] - 6, limitY[e.to])}
                fill="none"
                stroke={lit ? "#1f5f5b" : "currentColor"}
                strokeOpacity={lit ? 0.72 : 0.1}
                strokeWidth={lit ? 2 : 1}
              />
            );
          })}
          {edges.limit_to_paper.map((e, i) => {
            const lit = isHighlighted(e.from) && isHighlighted(e.to);
            return (
              <path
                key={`lp-${i}`}
                d={bezier(colX[1] + 6, limitY[e.from], colX[2] - 6, paperY[e.to])}
                fill="none"
                stroke={lit ? "#a64b2a" : "currentColor"}
                strokeOpacity={lit ? 0.75 : 0.1}
                strokeWidth={lit ? 2 : 1}
              />
            );
          })}
          {edges.paper_to_north_star.map((e, i) => {
            const lit = isHighlighted(e.from) && isHighlighted(e.to);
            return (
              <path
                key={`pn-${i}`}
                d={bezier(colX[2] + 6, paperY[e.from], colX[3] - 6, nsY[e.to])}
                fill="none"
                stroke={lit ? "#c58b00" : "currentColor"}
                strokeOpacity={lit ? 0.8 : 0.1}
                strokeWidth={lit ? 2.2 : 1}
              />
            );
          })}

          {courses.map((c) => {
            const lit = isHighlighted(c.repo);
            return (
              <g key={c.repo} style={{ cursor: "pointer" }} opacity={lit ? 1 : 0.25} onClick={() => setSelectedNode({ col: 1, id: c.repo, label: c.title })}>
                <circle cx={colX[0]} cy={courseY[c.repo]} r="5" fill="#1f5f5b" />
                <text x={colX[0] - 10} y={courseY[c.repo] + 4} textAnchor="end" fontSize="10" fill="currentColor">{c.title.slice(0, 18)}</text>
              </g>
            );
          })}
          {LIMITS.map((lim) => {
            const lit = isHighlighted(lim);
            return (
              <g key={lim} style={{ cursor: "pointer" }} opacity={lit ? 1 : 0.25} onClick={() => setSelectedNode({ col: 2, id: lim, label: lim.replaceAll("_", " ") })}>
                <circle cx={colX[1]} cy={limitY[lim]} r="7" fill="#a64b2a" />
                <text x={colX[1]} y={limitY[lim] - 11} textAnchor="middle" fontSize="10" fontWeight="600" fill="currentColor">{lim}</text>
              </g>
            );
          })}
          {papers.map((p) => {
            const lit = isHighlighted(p.id);
            return (
              <g key={p.id} style={{ cursor: "pointer" }} opacity={lit ? 1 : 0.25} onClick={() => setSelectedNode({ col: 3, id: p.id, label: p.title })}>
                <circle cx={colX[2]} cy={paperY[p.id]} r="4.5" fill="#c58b00" />
                <text x={colX[2] + 10} y={paperY[p.id] + 3} fontSize="9.5" fill="currentColor">{p.authors_year}</text>
              </g>
            );
          })}
          {NORTH_STARS.map((ns) => {
            const lit = isHighlighted(ns);
            return (
              <g key={ns} style={{ cursor: "pointer" }} opacity={lit ? 1 : 0.25} onClick={() => setSelectedNode({ col: 4, id: ns, label: ns })}>
                <circle cx={colX[3]} cy={nsY[ns]} r="9" fill="#1f5f5b" />
                <text x={colX[3] + 14} y={nsY[ns] + 4} fontSize="12" fontWeight="700" fill="currentColor">{ns}</text>
              </g>
            );
          })}
        </svg>
      </section>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "0.9rem", alignItems: "start" }}>
        <div className="panel" style={{ padding: "0.9rem", display: "grid", gap: "0.45rem" }}>
          <div style={{ fontSize: "0.74rem", fontWeight: 700, textTransform: "uppercase", opacity: 0.7 }}>1 · 10 Course Repos</div>
          {courses.map((c) => {
            const lit = isHighlighted(c.repo);
            const active = selectedNode?.id === c.repo;
            return (
              <button key={c.repo} type="button" data-testid={`node-course-${c.repo}`} onClick={() => setSelectedNode({ col: 1, id: c.repo, label: c.title })} style={{ textAlign: "left", padding: "0.5rem 0.65rem", borderRadius: "6px", border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)", opacity: lit ? 1 : 0.32, cursor: "pointer", fontSize: "0.82rem", background: "transparent", color: "inherit" }}>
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
              <button key={lim} type="button" data-testid={`node-limit-${lim}`} onClick={() => setSelectedNode({ col: 2, id: lim, label: lim.replaceAll("_", " ") })} style={{ textAlign: "left", padding: "0.65rem 0.75rem", borderRadius: "6px", border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)", opacity: lit ? 1 : 0.32, cursor: "pointer", fontSize: "0.84rem", fontWeight: 600, background: "transparent", color: "inherit" }}>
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
              <button key={p.id} type="button" data-testid={`node-paper-${p.id}`} onClick={() => setSelectedNode({ col: 3, id: p.id, label: p.title })} style={{ textAlign: "left", padding: "0.45rem 0.6rem", borderRadius: "6px", border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)", opacity: lit ? 1 : 0.32, cursor: "pointer", fontSize: "0.78rem", background: "transparent", color: "inherit" }}>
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
              <div key={ns} style={{ padding: "0.8rem 0.9rem", borderRadius: "8px", border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)", opacity: lit ? 1 : 0.32, display: "grid", gap: "0.45rem" }}>
                <button type="button" data-testid={`node-ns-${ns}`} onClick={() => setSelectedNode({ col: 4, id: ns, label: ns })} style={{ textAlign: "left", background: "transparent", border: "none", color: "inherit", padding: 0, cursor: "pointer", fontWeight: 700, fontSize: "1rem", display: "flex", alignItems: "center", gap: "0.4rem" }}>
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
