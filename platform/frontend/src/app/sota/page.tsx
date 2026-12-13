"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { AlertTriangle, BookOpen, Cpu, Factory, FlaskConical, Layers3, Search } from "lucide-react";
import { LimitIllustration } from "../../components/LimitIllustration";
import { WhyLadderExplorer } from "../../components/WhyLadderExplorer";

interface Subtopic {
  slug: string;
  title: string;
  maturity: string;
  fundamental_limit: string;
  source_repo: string;
  source_path: string;
  source_sha256: string;
  review_status: string;
  claims_allowed: boolean;
  research_problem: string;
  solution_approaches: {
    academia: string;
    industrial_lab: string;
    industry: string;
  };
  why_ladder: {
    what_changed: string;
    why_it_helps: string;
    why_that_matters: string;
    simple_picture: string;
    disproof_test: string;
  };
  plain_summary: {
    question: string;
    plain_answer: string;
    everyday_words: string[];
    answer_changing_condition: string;
    analogy: string;
    what_analogy_does_not_preserve: string;
  };
}

interface Theme {
  id: string;
  title: string;
  plain_question: string;
  primary_limits: string[];
  course_repos: string[];
  subtopics: Subtopic[];
}

interface SotaData {
  summary: {
    total_themes: number;
    total_subtopics: number;
    maturity_counts: Record<string, number>;
    limit_counts: Record<string, number>;
  };
  themes: Theme[];
}

const EMPTY_DATA: SotaData = {
  summary: {
    total_themes: 0,
    total_subtopics: 0,
    maturity_counts: {},
    limit_counts: {},
  },
  themes: [],
};

const MATURITY_COLORS: Record<string, string> = {
  deploying: "#34d399",
  inflecting: "#60a5fa",
  emerging: "#a78bfa",
  bottlenecked: "#f87171",
  maturing: "#fbbf24",
};

const LIMITS = [
  "all",
  "information",
  "waiting_or_movement",
  "feedback_or_delay",
  "sample_support",
  "boundary_constraint",
  "incentive_or_proxy_gap",
] as const;

const MATURITIES = ["all", "emerging", "inflecting", "deploying", "bottlenecked", "maturing"] as const;

export default function SotaLandscapePage() {
  const [data, setData] = useState<SotaData>(EMPTY_DATA);
  const [loadingData, setLoadingData] = useState<boolean>(true);
  const [selectedThemeId, setSelectedThemeId] = useState<string>("");
  const [limitFilter, setLimitFilter] = useState<string>("all");
  const [maturityFilter, setMaturityFilter] = useState<string>("all");
  const [query, setQuery] = useState("");

  useEffect(() => {
    let cancelled = false;
    import("../../data/sota-landscape.json")
      .then((mod) => {
        if (cancelled) return;
        const loaded = (mod.default ?? mod) as unknown as SotaData;
        setData(loaded);
        setSelectedThemeId((prev) => prev || loaded.themes[0]?.id || "all");
        setLoadingData(false);
      })
      .catch(() => {
        if (!cancelled) setLoadingData(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const filteredThemes = useMemo(() => {
    const q = query.trim().toLowerCase();
    return data.themes
      .filter((th) => selectedThemeId === "all" || th.id === selectedThemeId)
      .map((th) => {
        const subs = th.subtopics.filter((s) => {
          if (limitFilter !== "all" && s.fundamental_limit !== limitFilter) return false;
          if (maturityFilter !== "all" && s.maturity !== maturityFilter) return false;
          if (!q) return true;
          return [
            th.title,
            th.plain_question,
            s.title,
            s.research_problem,
            s.solution_approaches.academia,
            s.solution_approaches.industrial_lab,
            s.solution_approaches.industry,
            s.plain_summary.plain_answer,
            s.source_repo,
          ]
            .join(" ")
            .toLowerCase()
            .includes(q);
        });
        return { ...th, subtopics: subs };
      })
      .filter((th) => th.subtopics.length > 0);
  }, [data, selectedThemeId, limitFilter, maturityFilter, query]);

  const visibleCount = useMemo(
    () => filteredThemes.reduce((acc, th) => acc + th.subtopics.length, 0),
    [filteredThemes],
  );

  return (
    <div style={{ display: "grid", gap: "1.25rem" }} data-testid="sota-landscape-page">
      <header className="panel" style={{ padding: "1.35rem 1.5rem", display: "grid", gap: "0.75rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", fontSize: "0.76rem", textTransform: "uppercase", letterSpacing: "0.08em", opacity: 0.78 }}>
          <Layers3 size={15} />
          <span>SOTA Frontier Taxonomy · Topics → Subtopics → Research Problems → Solution Approaches</span>
        </div>
        <h1 style={{ margin: 0, fontSize: "1.65rem", fontFamily: "'Fraunces', Georgia, serif" }}>
          {loadingData
            ? "State-of-the-Art Research Map (Loading…)"
            : `State-of-the-Art Research Map (${data.summary.total_themes} Themes · ${data.summary.total_subtopics} Subtopics)`}
        </h1>
        <p style={{ margin: 0, maxWidth: "80ch", lineHeight: 1.55, opacity: 0.88 }}>
          Every topic below lays out the exact <strong>research problem</strong> (where theory and practice clash),
          the <strong>fundamental limit</strong> driving it, and the <strong>three solution lenses</strong>{" "}
          (Academia, Industrial Labs, and Production Industry) — written in plain words without hype or jargon.
        </p>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", fontSize: "0.8rem" }}>
          <Link href="/courses" className="sd-board-chip" style={{ textDecoration: "none" }}>
            Course Library (Deep Dives) →
          </Link>
          <Link href="/constellation" className="sd-board-chip" style={{ textDecoration: "none" }}>
            4-Layer Constellation →
          </Link>
          <Link href="/studio" className="sd-board-chip" style={{ textDecoration: "none" }}>
            Signal Desk Studio →
          </Link>
          <Link href="/papers" className="sd-board-chip" style={{ textDecoration: "none" }}>
            Paper Findings →
          </Link>
        </div>

        <div style={{ display: "grid", gap: "0.6rem", marginTop: "0.25rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
            <Search size={15} />
            <input
              type="search"
              data-testid="sota-search-input"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search topics, subtopics, research problems, or solution approaches..."
              style={{ width: "100%", padding: "0.5rem 0.75rem", borderRadius: "6px" }}
            />
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
            <span style={{ fontSize: "0.75rem", opacity: 0.7 }}>Limit:</span>
            {LIMITS.map((lim) => (
              <button
                key={lim}
                type="button"
                className="sd-board-chip"
                aria-pressed={limitFilter === lim}
                onClick={() => setLimitFilter(lim)}
              >
                {lim === "all" ? "All 6 limits" : lim.replaceAll("_", " ")}
              </button>
            ))}
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
            <span style={{ fontSize: "0.75rem", opacity: 0.7 }}>Maturity:</span>
            {MATURITIES.map((mat) => (
              <button
                key={mat}
                type="button"
                className="sd-board-chip"
                aria-pressed={maturityFilter === mat}
                onClick={() => setMaturityFilter(mat)}
              >
                {mat === "all"
                  ? `All (${data.summary.total_subtopics})`
                  : `${mat} (${data.summary.maturity_counts[mat] ?? 0})`}
              </button>
            ))}
          </div>
        </div>
      </header>

      <section aria-label="20 SOTA Themes" style={{ display: "grid", gap: "0.65rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem" }}>
          <h2 style={{ margin: 0, fontSize: "1.05rem" }}>1. Choose a Theme ({data.themes.length} Topics)</h2>
          <button
            type="button"
            className="sd-board-chip"
            aria-pressed={selectedThemeId === "all"}
            onClick={() => setSelectedThemeId("all")}
          >
            Show all 20 themes ({visibleCount} subtopics)
          </button>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(230px, 1fr))", gap: "0.6rem" }}>
          {data.themes.map((th, idx) => {
            const active = selectedThemeId === th.id;
            return (
              <button
                key={th.id}
                type="button"
                onClick={() => setSelectedThemeId(th.id)}
                className="panel"
                style={{
                  textAlign: "left",
                  padding: "0.85rem 0.95rem",
                  cursor: "pointer",
                  borderWidth: active ? "2px" : "1px",
                  borderColor: active ? "var(--teal, #2dd4bf)" : undefined,
                  display: "grid",
                  gap: "0.35rem",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: "0.4rem" }}>
                  <span style={{ fontSize: "0.72rem", fontFamily: "var(--font-mono, monospace)", opacity: 0.7 }}>
                    THEME {String(idx + 1).padStart(2, "0")}
                  </span>
                  <span style={{ fontSize: "0.72rem", opacity: 0.78 }}>{th.subtopics.length} subtopics</span>
                </div>
                <strong style={{ fontSize: "0.94rem", lineHeight: 1.3 }}>{th.title}</strong>
                <span style={{ fontSize: "0.78rem", opacity: 0.78, lineHeight: 1.4 }}>{th.plain_question}</span>
              </button>
            );
          })}
        </div>
      </section>

      <section aria-label="Subtopics, Research Problems, and Solution Approaches" style={{ display: "grid", gap: "1.1rem" }}>
        {loadingData ? (
          <div className="panel" style={{ padding: "1.25rem" }}>
            Loading SOTA frontier taxonomy…
          </div>
        ) : (
          filteredThemes.length === 0 && (
            <div className="panel" style={{ padding: "1.25rem" }}>
              No subtopics match the current filter. Try clearing the search box or switching to &ldquo;Show all 20 themes&rdquo;.
            </div>
          )
        )}

        {filteredThemes.map((th) => (
          <div key={th.id} style={{ display: "grid", gap: "0.9rem" }}>
            <div className="panel" style={{ padding: "1rem 1.25rem", borderLeft: "4px solid var(--teal, #2dd4bf)" }}>
              <div style={{ fontSize: "0.74rem", textTransform: "uppercase", letterSpacing: "0.08em", opacity: 0.72 }}>
                Theme · {th.subtopics.length} Subtopics Shown
              </div>
              <h2 style={{ margin: "0.2rem 0 0.35rem", fontSize: "1.35rem", fontFamily: "'Fraunces', Georgia, serif" }}>
                {th.title}
              </h2>
              <p style={{ margin: 0, opacity: 0.86 }}>{th.plain_question}</p>
              {th.course_repos.length > 0 && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: "0.4rem", marginTop: "0.6rem", fontSize: "0.75rem" }}>
                  <span style={{ opacity: 0.7 }}>Linked courses:</span>
                  {th.course_repos.map((r) => (
                    <code key={r}>{r}</code>
                  ))}
                </div>
              )}
            </div>

            {th.subtopics.map((sub) => {
              const matColor = MATURITY_COLORS[sub.maturity] ?? "#94a3b8";
              return (
                <article
                  key={sub.slug}
                  className="panel"
                  data-testid={`sota-subtopic-${sub.slug}`}
                  style={{ padding: "1.2rem 1.35rem", display: "grid", gap: "0.95rem" }}
                >
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem", alignItems: "center", fontSize: "0.75rem" }}>
                    <span style={{ padding: "2px 8px", borderRadius: "999px", border: `1px solid ${matColor}`, color: matColor, fontWeight: 700, textTransform: "uppercase" }}>
                      {sub.maturity}
                    </span>
                    <code>{sub.fundamental_limit}</code>
                    <code>{sub.review_status}</code>
                    {sub.source_sha256 && <code style={{ marginLeft: "auto" }}>sha256:{sub.source_sha256.slice(0, 10)}</code>}
                  </div>

                  <div>
                    <h3 style={{ margin: 0, fontSize: "1.2rem", fontFamily: "'Fraunces', Georgia, serif" }}>{sub.title}</h3>
                    {sub.plain_summary.plain_answer && (
                      <p style={{ margin: "0.45rem 0 0", lineHeight: 1.6, fontFamily: "var(--font-body, 'Source Serif 4', Georgia, serif)" }}>
                        <strong>Plain-language core:</strong> {sub.plain_summary.plain_answer}
                      </p>
                    )}
                  </div>

                  <div style={{ padding: "0.85rem 1rem", borderRadius: "8px", border: "1px solid rgba(248, 113, 113, 0.35)", background: "rgba(248, 113, 113, 0.07)", display: "grid", gap: "0.3rem" }}>
                    <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "0.76rem", fontWeight: 700, textTransform: "uppercase", color: "#f87171" }}>
                      <AlertTriangle size={14} />
                      <span>Research Problem &amp; Gap Diagnosis</span>
                    </div>
                    <p style={{ margin: 0, lineHeight: 1.55, fontSize: "0.94rem" }}>{sub.research_problem}</p>
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(230px, 1fr))", gap: "0.75rem" }}>
                    <div style={{ padding: "0.85rem", borderRadius: "8px", border: "1px solid var(--line, #2a3947)", background: "rgba(96, 165, 250, 0.06)", display: "grid", gap: "0.35rem", alignContent: "start" }}>
                      <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "0.75rem", fontWeight: 700, color: "#60a5fa", textTransform: "uppercase" }}>
                        <BookOpen size={13} />
                        <span>Academia · Theory &amp; Boundaries</span>
                      </div>
                      <p style={{ margin: 0, fontSize: "0.88rem", lineHeight: 1.52 }}>{sub.solution_approaches.academia}</p>
                    </div>

                    <div style={{ padding: "0.85rem", borderRadius: "8px", border: "1px solid var(--line, #2a3947)", background: "rgba(45, 212, 191, 0.06)", display: "grid", gap: "0.35rem", alignContent: "start" }}>
                      <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "0.75rem", fontWeight: 700, color: "#2dd4bf", textTransform: "uppercase" }}>
                        <FlaskConical size={13} />
                        <span>Industrial Lab · Frontier Approach</span>
                      </div>
                      <p style={{ margin: 0, fontSize: "0.88rem", lineHeight: 1.52 }}>{sub.solution_approaches.industrial_lab}</p>
                    </div>

                    <div style={{ padding: "0.85rem", borderRadius: "8px", border: "1px solid var(--line, #2a3947)", background: "rgba(251, 146, 60, 0.06)", display: "grid", gap: "0.35rem", alignContent: "start" }}>
                      <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "0.75rem", fontWeight: 700, color: "#fb923c", textTransform: "uppercase" }}>
                        <Factory size={13} />
                        <span>Industry · Production Reality</span>
                      </div>
                      <p style={{ margin: 0, fontSize: "0.88rem", lineHeight: 1.52 }}>{sub.solution_approaches.industry}</p>
                    </div>
                  </div>

                  <details className="sd-details">
                    <summary>Inspect Mechanism Diagram, 5-Rung Why-Ladder &amp; Disproof Test</summary>
                    <div style={{ display: "grid", gap: "1rem", marginTop: "0.85rem" }}>
                      <LimitIllustration
                        limit={sub.fundamental_limit}
                        simplePicture={sub.why_ladder.simple_picture}
                        flipCondition={sub.plain_summary.answer_changing_condition}
                      />
                      <WhyLadderExplorer
                        fundamentalLimit={sub.fundamental_limit}
                        whatChanged={sub.why_ladder.what_changed}
                        whyItHelps={sub.why_ladder.why_it_helps}
                        whyThatMatters={sub.why_ladder.why_that_matters}
                        simplePicture={sub.why_ladder.simple_picture}
                        disproofTest={sub.why_ladder.disproof_test}
                      />
                      <div style={{ fontSize: "0.78rem", opacity: 0.78, display: "flex", flexWrap: "wrap", gap: "0.5rem", alignItems: "center" }}>
                        <Cpu size={13} />
                        <span>Pinned source: <code>{sub.source_repo}/{sub.source_path}</code></span>
                      </div>
                    </div>
                  </details>
                </article>
              );
            })}
          </div>
        ))}
      </section>
    </div>
  );
}
