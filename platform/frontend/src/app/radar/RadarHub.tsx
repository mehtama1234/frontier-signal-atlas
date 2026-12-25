"use client";

import { useMemo, useState } from "react";
import { Compass, ExternalLink, Layers3, Search, ShieldAlert } from "lucide-react";

export type RadarOpportunity = {
  id: string;
  course: string;
  horizon: string;
  limit: string;
  title: string;
  thesis: string;
  disproof: string;
  href: string;
};

export type UnifiedRecord = {
  id: string;
  type: string;
  type_label: string;
  course_slug: string;
  course_short: string;
  title: string;
  limit: string;
  summary: string;
  arxiv_ids: string[];
  href: string;
  github_url: string;
};

export type FleetRepo = {
  slug: string;
  title: string;
  github_url: string;
  packet_count: number;
  lab_count: number;
  linkedin_posts: number;
  frontier_briefs: number;
  surfaces: Record<string, string>;
};

export type RadarHubProps = {
  opportunities: RadarOpportunity[];
  records: UnifiedRecord[];
  courses: { slug: string; short: string; record_count?: number }[];
  fleetRepos: FleetRepo[];
  counts: {
    courses?: number;
    records?: number;
    arxiv_papers?: number;
    labs?: number;
    packets?: number;
  };
};

const LIMITS = [
  "all",
  "incentive_or_proxy_gap",
  "boundary_constraint",
  "feedback_or_delay",
  "waiting_or_movement",
  "sample_support",
  "information",
] as const;

export default function RadarHub({
  opportunities,
  records,
  courses,
  fleetRepos,
  counts,
}: RadarHubProps) {
  const [tab, setTab] = useState<"radar" | "search" | "fleet">("radar");
  const [limitFilter, setLimitFilter] = useState<string>("all");
  const [courseFilter, setCourseFilter] = useState<string>("all");
  const [query, setQuery] = useState<string>("");

  const filteredOpps = useMemo(() => {
    return opportunities.filter((o) => limitFilter === "all" || o.limit === limitFilter);
  }, [opportunities, limitFilter]);

  const filteredRecords = useMemo(() => {
    const q = query.trim().toLowerCase();
    return records
      .filter((r) => {
        if (limitFilter !== "all" && r.limit !== limitFilter) return false;
        if (courseFilter !== "all" && r.course_slug !== courseFilter) return false;
        if (!q) return true;
        return (
          r.title.toLowerCase().includes(q) ||
          r.summary.toLowerCase().includes(q) ||
          r.course_short.toLowerCase().includes(q) ||
          r.arxiv_ids.some((id) => id.toLowerCase().includes(q))
        );
      })
      .slice(0, 60);
  }, [records, limitFilter, courseFilter, query]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
      <section
        className="card"
        style={{
          padding: "1.5rem",
          borderTop: "4px solid var(--accent, #0ea5e9)",
        }}
      >
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "flex-start",
            gap: "1rem",
          }}
        >
          <div>
            <p
              style={{
                fontSize: "0.75rem",
                fontWeight: 700,
                textTransform: "uppercase",
                letterSpacing: "0.08em",
                opacity: 0.75,
                margin: "0 0 0.35rem",
              }}
            >
              Signal-Desk OS · 2027–2031 Horizon &amp; Cross-Course Fleet Index
            </p>
            <h1 style={{ margin: "0 0 0.5rem", fontSize: "1.75rem", lineHeight: 1.2 }}>
              Opportunity Radar, Master Search &amp; Fleet Launcher
            </h1>
            <p style={{ margin: 0, maxWidth: "72ch", opacity: 0.85, fontSize: "0.95rem" }}>
              Explore {opportunities.length} cross-domain 2027–2031 commercial bets anchored to hard
              physical limits and falsifiable disproof tests, search all{" "}
              {counts.records ?? records.length} records ({counts.arxiv_papers ?? 74} arXiv papers)
              across {counts.courses ?? fleetRepos.length} courses, or launch any sibling course site
              directly.
            </p>
          </div>
          <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
            <span className="pill" style={{ fontFamily: "monospace", fontSize: "0.75rem" }}>
              claims_allowed: false
            </span>
            <span className="pill" style={{ fontSize: "0.75rem" }}>
              {counts.courses ?? fleetRepos.length} Courses · {counts.records ?? records.length} Records
            </span>
          </div>
        </div>

        <div
          role="tablist"
          aria-label="Radar Hub sections"
          style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", marginTop: "1.1rem" }}
        >
          <button
            type="button"
            role="tab"
            aria-selected={tab === "radar"}
            className={`btn ${tab === "radar" ? "primary" : ""}`}
            onClick={() => setTab("radar")}
          >
            <Compass size={15} style={{ marginRight: 6, verticalAlign: "-2px" }} />
            2027–2031 Opportunity Radar ({opportunities.length})
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={tab === "search"}
            className={`btn ${tab === "search" ? "primary" : ""}`}
            onClick={() => setTab("search")}
          >
            <Search size={15} style={{ marginRight: 6, verticalAlign: "-2px" }} />
            Cross-Course Master Search ({counts.records ?? records.length})
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={tab === "fleet"}
            className={`btn ${tab === "fleet" ? "primary" : ""}`}
            onClick={() => setTab("fleet")}
          >
            <Layers3 size={15} style={{ marginRight: 6, verticalAlign: "-2px" }} />
            Fleet Launcher ({fleetRepos.length})
          </button>
        </div>
      </section>

      {tab === "radar" && (
        <section style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <div style={{ display: "flex", gap: "0.45rem", flexWrap: "wrap" }}>
            {LIMITS.map((lim) => (
              <button
                key={lim}
                type="button"
                className={`pill ${limitFilter === lim ? "active" : ""}`}
                aria-pressed={limitFilter === lim}
                onClick={() => setLimitFilter(lim)}
                style={{ cursor: "pointer" }}
              >
                {lim === "all" ? `All ${opportunities.length} Bets` : lim}
              </button>
            ))}
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(310px, 1fr))",
              gap: "1rem",
            }}
          >
            {filteredOpps.map((opp) => (
              <article
                key={opp.id}
                className="card"
                style={{
                  padding: "1.15rem",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                  gap: "0.75rem",
                }}
              >
                <div style={{ display: "flex", flexDirection: "column", gap: "0.55rem" }}>
                  <div style={{ display: "flex", gap: "0.4rem", flexWrap: "wrap" }}>
                    <span className="pill">{opp.course}</span>
                    <span className="pill">{opp.horizon}</span>
                    <span className="pill" style={{ fontFamily: "monospace", fontSize: "0.72rem" }}>
                      {opp.limit}
                    </span>
                  </div>
                  <h2 style={{ margin: 0, fontSize: "1.08rem" }}>{opp.title}</h2>
                  <p style={{ margin: 0, fontSize: "0.88rem", opacity: 0.9 }}>
                    <strong>Thesis:</strong> {opp.thesis}
                  </p>
                  <p
                    style={{
                      margin: 0,
                      fontSize: "0.84rem",
                      padding: "0.55rem 0.7rem",
                      borderRadius: "6px",
                      background: "rgba(16, 185, 129, 0.08)",
                      borderLeft: "3px solid #10b981",
                    }}
                  >
                    <ShieldAlert size={13} style={{ marginRight: 5, verticalAlign: "-2px" }} />
                    <strong>Disproof test:</strong> {opp.disproof}
                  </p>
                </div>
                <a
                  href={opp.href}
                  target="_blank"
                  rel="noreferrer"
                  className="btn"
                  style={{ alignSelf: "flex-start", fontSize: "0.82rem" }}
                >
                  Open Source Course <ExternalLink size={13} style={{ marginLeft: 5, verticalAlign: "-2px" }} />
                </a>
              </article>
            ))}
          </div>
        </section>
      )}

      {tab === "search" && (
        <section style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <div
            className="card"
            style={{
              padding: "1rem",
              display: "flex",
              flexWrap: "wrap",
              gap: "0.75rem",
              alignItems: "center",
            }}
          >
            <input
              type="search"
              aria-label="Search cross-course records"
              placeholder="Search 316 records, arXiv IDs, labs, or concepts..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              style={{
                flex: "1 1 260px",
                padding: "0.55rem 0.75rem",
                borderRadius: "6px",
                border: "1px solid var(--border, #cbd5e1)",
                background: "transparent",
                color: "inherit",
              }}
            />
            <select
              aria-label="Filter by course"
              value={courseFilter}
              onChange={(e) => setCourseFilter(e.target.value)}
              style={{
                padding: "0.55rem 0.75rem",
                borderRadius: "6px",
                border: "1px solid var(--border, #cbd5e1)",
                background: "transparent",
                color: "inherit",
              }}
            >
              <option value="all">All Courses ({courses.length})</option>
              {courses.map((c) => (
                <option key={c.slug} value={c.slug}>
                  {c.short}
                </option>
              ))}
            </select>
            <select
              aria-label="Filter by fundamental limit"
              value={limitFilter}
              onChange={(e) => setLimitFilter(e.target.value)}
              style={{
                padding: "0.55rem 0.75rem",
                borderRadius: "6px",
                border: "1px solid var(--border, #cbd5e1)",
                background: "transparent",
                color: "inherit",
              }}
            >
              {LIMITS.map((lim) => (
                <option key={lim} value={lim}>
                  {lim === "all" ? "All 6 Limits" : lim}
                </option>
              ))}
            </select>
          </div>

          <p style={{ margin: 0, fontSize: "0.84rem", opacity: 0.75 }}>
            Showing {filteredRecords.length} matching records (capped at 60 per view for speed).
          </p>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
              gap: "0.85rem",
            }}
          >
            {filteredRecords.map((rec) => (
              <article
                key={rec.id}
                className="card"
                style={{
                  padding: "1rem",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                  gap: "0.55rem",
                }}
              >
                <div>
                  <div style={{ display: "flex", gap: "0.35rem", flexWrap: "wrap", marginBottom: "0.4rem" }}>
                    <span className="pill">{rec.course_short}</span>
                    <span className="pill">{rec.type_label}</span>
                    {rec.limit && (
                      <span className="pill" style={{ fontFamily: "monospace", fontSize: "0.7rem" }}>
                        {rec.limit}
                      </span>
                    )}
                  </div>
                  <h3 style={{ margin: "0 0 0.35rem", fontSize: "0.98rem" }}>{rec.title}</h3>
                  <p style={{ margin: 0, fontSize: "0.84rem", opacity: 0.85 }}>{rec.summary}</p>
                </div>
                <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
                  <a href={rec.href} target="_blank" rel="noreferrer" className="btn" style={{ fontSize: "0.78rem" }}>
                    Open Live Page
                  </a>
                  <a href={rec.github_url} target="_blank" rel="noreferrer" className="btn" style={{ fontSize: "0.78rem" }}>
                    GitHub
                  </a>
                </div>
              </article>
            ))}
          </div>
        </section>
      )}

      {tab === "fleet" && (
        <section
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(310px, 1fr))",
            gap: "1rem",
          }}
        >
          {fleetRepos.map((repo) => (
            <article
              key={repo.slug}
              className="card"
              style={{
                padding: "1.15rem",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                gap: "0.75rem",
              }}
            >
              <div>
                <h2 style={{ margin: "0 0 0.45rem", fontSize: "1.08rem" }}>{repo.title}</h2>
                <div style={{ display: "flex", gap: "0.4rem", flexWrap: "wrap", marginBottom: "0.65rem" }}>
                  <span className="pill">{repo.packet_count} Packets</span>
                  <span className="pill">{repo.lab_count} Labs</span>
                  <span className="pill">{repo.linkedin_posts} Posts</span>
                </div>
              </div>
              <div style={{ display: "flex", gap: "0.45rem", flexWrap: "wrap" }}>
                {Object.entries(repo.surfaces).map(([key, url]) => (
                  <a
                    key={key}
                    href={url}
                    target="_blank"
                    rel="noreferrer"
                    className={`btn ${key === "portal" ? "primary" : ""}`}
                    style={{ fontSize: "0.78rem", textTransform: "capitalize" }}
                  >
                    {key}
                  </a>
                ))}
                <a
                  href={repo.github_url}
                  target="_blank"
                  rel="noreferrer"
                  className="btn"
                  style={{ fontSize: "0.78rem" }}
                >
                  GitHub
                </a>
              </div>
            </article>
          ))}
        </section>
      )}
    </div>
  );
}
