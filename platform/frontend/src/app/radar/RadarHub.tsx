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

const HOUSE_SERIF =
  '"Source Serif 4", "Iowan Old Style", Charter, Georgia, serif';
const HOUSE_SANS = 'Inter, "IBM Plex Sans", sans-serif';
const HOUSE_MONO = '"JetBrains Mono", ui-monospace, monospace';
const SHADOW_SHEET =
  "var(--shadow-sheet, 0 1px 0 rgba(42, 31, 25, 0.05), 0 24px 48px -26px rgba(42, 31, 25, 0.38))";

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
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "1.25rem",
        color: "#211a16",
        fontFamily: HOUSE_SANS,
      }}
    >
      <section
        className="card"
        style={{
          padding: "1.5rem",
          borderTop: "4px solid #9b4019",
          background: "#2a1f19",
          color: "#f4ede1",
          border: "1px solid #211a16",
          borderRadius: "14px",
          boxShadow: SHADOW_SHEET,
        }}
      >
        <div style={{ maxWidth: "74ch" }}>
          <p
            style={{
              fontFamily: HOUSE_SANS,
              fontSize: "0.78rem",
              fontWeight: 600,
              letterSpacing: "0.04em",
              color: "#dccfba",
              margin: "0 0 0.35rem",
            }}
          >
            Five-Year Outlook (2027–2031)
          </p>
          <h1
            style={{
              margin: "0 0 0.5rem",
              fontFamily: HOUSE_SERIF,
              fontSize: "1.75rem",
              lineHeight: 1.2,
              color: "#fbf8f2",
            }}
          >
            Commercial Opportunities &amp; Cross-Domain Search
          </h1>
          <p
            style={{
              margin: 0,
              maxWidth: "72ch",
              fontFamily: HOUSE_SERIF,
              color: "#f4ede1",
              fontSize: "0.98rem",
              lineHeight: 1.55,
            }}
          >
            Ten concrete bets across energy, chips, software, robotics, and biology — each paired
            with a clear test that can prove it wrong.
          </p>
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
            style={{
              fontFamily: HOUSE_SANS,
              background: tab === "radar" ? "#9b4019" : "#211a16",
              borderColor: tab === "radar" ? "#9b4019" : "#6b5f54",
              color: tab === "radar" ? "#fbf8f2" : "#f4ede1",
            }}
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
            style={{
              fontFamily: HOUSE_SANS,
              background: tab === "search" ? "#9b4019" : "#211a16",
              borderColor: tab === "search" ? "#9b4019" : "#6b5f54",
              color: tab === "search" ? "#fbf8f2" : "#f4ede1",
            }}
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
            style={{
              fontFamily: HOUSE_SANS,
              background: tab === "fleet" ? "#9b4019" : "#211a16",
              borderColor: tab === "fleet" ? "#9b4019" : "#6b5f54",
              color: tab === "fleet" ? "#fbf8f2" : "#f4ede1",
            }}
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
                style={{
                  cursor: "pointer",
                  fontFamily: HOUSE_SANS,
                  background: limitFilter === lim ? "#9b4019" : "#ece3d3",
                  borderColor: limitFilter === lim ? "#9b4019" : "#dccfba",
                  color: limitFilter === lim ? "#fbf8f2" : "#211a16",
                }}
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
                  background: "#fbf8f2",
                  border: "1px solid #dccfba",
                  boxShadow: SHADOW_SHEET,
                  color: "#211a16",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                  gap: "0.75rem",
                }}
              >
                <div style={{ display: "flex", flexDirection: "column", gap: "0.55rem" }}>
                  <div style={{ display: "flex", gap: "0.4rem", flexWrap: "wrap" }}>
                    <span
                      className="pill"
                      style={{
                        background: "#ece3d3",
                        borderColor: "#dccfba",
                        color: "#2a1f19",
                      }}
                    >
                      {opp.course}
                    </span>
                    <span
                      className="pill"
                      style={{
                        background: "#ece3d3",
                        borderColor: "#dccfba",
                        color: "#2a1f19",
                      }}
                    >
                      {opp.horizon}
                    </span>
                    <span
                      className="pill"
                      style={{
                        fontFamily: HOUSE_MONO,
                        fontSize: "0.72rem",
                        background: "#ece3d3",
                        borderColor: "#dccfba",
                        color: "#54493f",
                      }}
                    >
                      {opp.limit}
                    </span>
                  </div>
                  <h2
                    style={{
                      margin: 0,
                      fontFamily: HOUSE_SERIF,
                      fontSize: "1.12rem",
                      color: "#211a16",
                    }}
                  >
                    {opp.title}
                  </h2>
                  <p
                    style={{
                      margin: 0,
                      fontFamily: HOUSE_SERIF,
                      fontSize: "0.94rem",
                      lineHeight: 1.55,
                      color: "#54493f",
                    }}
                  >
                    <strong style={{ color: "#211a16" }}>Thesis:</strong> {opp.thesis}
                  </p>
                  <p
                    style={{
                      margin: 0,
                      fontFamily: HOUSE_SERIF,
                      fontSize: "0.88rem",
                      lineHeight: 1.52,
                      padding: "0.55rem 0.7rem",
                      borderRadius: "6px",
                      background: "#f6e9dc",
                      borderLeft: "3px solid #9b4019",
                      color: "#211a16",
                    }}
                  >
                    <ShieldAlert
                      size={13}
                      color="#9b4019"
                      style={{ marginRight: 5, verticalAlign: "-2px" }}
                    />
                    <strong>Disproof test:</strong> {opp.disproof}
                  </p>
                </div>
                <a
                  href={opp.href}
                  target="_blank"
                  rel="noreferrer"
                  className="btn"
                  style={{
                    alignSelf: "flex-start",
                    fontFamily: HOUSE_SANS,
                    fontSize: "0.82rem",
                    background: "#ece3d3",
                    borderColor: "#dccfba",
                    color: "#2a1f19",
                  }}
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
              background: "#fbf8f2",
              border: "1px solid #dccfba",
              boxShadow: SHADOW_SHEET,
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
                border: "1px solid #dccfba",
                background: "#f4ede1",
                color: "#211a16",
                fontFamily: HOUSE_SANS,
              }}
            />
            <select
              aria-label="Filter by course"
              value={courseFilter}
              onChange={(e) => setCourseFilter(e.target.value)}
              style={{
                padding: "0.55rem 0.75rem",
                borderRadius: "6px",
                border: "1px solid #dccfba",
                background: "#f4ede1",
                color: "#211a16",
                fontFamily: HOUSE_SANS,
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
                border: "1px solid #dccfba",
                background: "#f4ede1",
                color: "#211a16",
                fontFamily: HOUSE_SANS,
              }}
            >
              {LIMITS.map((lim) => (
                <option key={lim} value={lim}>
                  {lim === "all" ? "All 6 Limits" : lim}
                </option>
              ))}
            </select>
          </div>

          <p style={{ margin: 0, fontSize: "0.84rem", color: "#6b5f54" }}>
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
                  background: "#fbf8f2",
                  border: "1px solid #dccfba",
                  boxShadow: SHADOW_SHEET,
                  color: "#211a16",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                  gap: "0.55rem",
                }}
              >
                <div>
                  <div style={{ display: "flex", gap: "0.35rem", flexWrap: "wrap", marginBottom: "0.4rem" }}>
                    <span
                      className="pill"
                      style={{
                        background: "#ece3d3",
                        borderColor: "#dccfba",
                        color: "#2a1f19",
                      }}
                    >
                      {rec.course_short}
                    </span>
                    <span
                      className="pill"
                      style={{
                        background: "#ece3d3",
                        borderColor: "#dccfba",
                        color: "#2a1f19",
                      }}
                    >
                      {rec.type_label}
                    </span>
                    {rec.limit && (
                      <span
                        className="pill"
                        style={{
                          fontFamily: HOUSE_MONO,
                          fontSize: "0.7rem",
                          background: "#ece3d3",
                          borderColor: "#dccfba",
                          color: "#54493f",
                        }}
                      >
                        {rec.limit}
                      </span>
                    )}
                  </div>
                  <h3
                    style={{
                      margin: "0 0 0.35rem",
                      fontFamily: HOUSE_SERIF,
                      fontSize: "1.02rem",
                      color: "#211a16",
                    }}
                  >
                    {rec.title}
                  </h3>
                  <p
                    style={{
                      margin: 0,
                      fontFamily: HOUSE_SERIF,
                      fontSize: "0.9rem",
                      lineHeight: 1.52,
                      color: "#54493f",
                    }}
                  >
                    {rec.summary}
                  </p>
                </div>
                <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
                  <a
                    href={rec.href}
                    target="_blank"
                    rel="noreferrer"
                    className="btn"
                    style={{
                      fontFamily: HOUSE_SANS,
                      fontSize: "0.78rem",
                      background: "#ece3d3",
                      borderColor: "#dccfba",
                      color: "#2a1f19",
                    }}
                  >
                    Open Live Page
                  </a>
                  <a
                    href={rec.github_url}
                    target="_blank"
                    rel="noreferrer"
                    className="btn"
                    style={{
                      fontFamily: HOUSE_SANS,
                      fontSize: "0.78rem",
                      background: "#ece3d3",
                      borderColor: "#dccfba",
                      color: "#2a1f19",
                    }}
                  >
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
                background: "#fbf8f2",
                border: "1px solid #dccfba",
                boxShadow: SHADOW_SHEET,
                color: "#211a16",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                gap: "0.75rem",
              }}
            >
              <div>
                <h2
                  style={{
                    margin: "0 0 0.45rem",
                    fontFamily: HOUSE_SERIF,
                    fontSize: "1.12rem",
                    color: "#211a16",
                  }}
                >
                  {repo.title}
                </h2>
                <div style={{ display: "flex", gap: "0.4rem", flexWrap: "wrap", marginBottom: "0.65rem" }}>
                  <span
                    className="pill"
                    style={{
                      background: "#ece3d3",
                      borderColor: "#dccfba",
                      color: "#2a1f19",
                    }}
                  >
                    {repo.packet_count} Packets
                  </span>
                  <span
                    className="pill"
                    style={{
                      background: "#ece3d3",
                      borderColor: "#dccfba",
                      color: "#2a1f19",
                    }}
                  >
                    {repo.lab_count} Labs
                  </span>
                  <span
                    className="pill"
                    style={{
                      background: "#ece3d3",
                      borderColor: "#dccfba",
                      color: "#2a1f19",
                    }}
                  >
                    {repo.linkedin_posts} Posts
                  </span>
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
                    style={{
                      fontFamily: HOUSE_SANS,
                      fontSize: "0.78rem",
                      textTransform: "capitalize",
                      background: key === "portal" ? "#9b4019" : "#ece3d3",
                      borderColor: key === "portal" ? "#9b4019" : "#dccfba",
                      color: key === "portal" ? "#fbf8f2" : "#2a1f19",
                    }}
                  >
                    {key}
                  </a>
                ))}
                <a
                  href={repo.github_url}
                  target="_blank"
                  rel="noreferrer"
                  className="btn"
                  style={{
                    fontFamily: HOUSE_SANS,
                    fontSize: "0.78rem",
                    background: "#ece3d3",
                    borderColor: "#dccfba",
                    color: "#2a1f19",
                  }}
                >
                  GitHub
                </a>
              </div>
            </article>
          ))}
        </section>
      )}

      <footer
        data-testid="radar-draft-footer"
        style={{
          padding: "12px 16px",
          borderTop: "1px solid #dccfba",
          fontFamily: HOUSE_MONO,
          fontSize: "11px",
          color: "#6b5f54",
        }}
      >
        Draft awaiting human review · claims_allowed: false
      </footer>
    </div>
  );
}
