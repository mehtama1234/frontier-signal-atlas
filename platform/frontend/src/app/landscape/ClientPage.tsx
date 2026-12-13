"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { Badge, BoundaryNote, OpeningBand, StatusTag } from "@mehtama1234/signal-desk-ui";
import { StateBanner } from "@mehtama1234/signal-desk-ui/finance";
import { ConceptIllustration } from "../../components/ConceptIllustration";
import { WhyLadderDiagram } from "../../components/WhyLadderDiagram";

interface Subtopic {
  slug: string;
  topic_id: string;
  topic_title: string;
  title: string;
  maturity: string;
  fundamental_limit: string;
  anchor_repo: string;
  anchor_path: string;
  source_sha256: string;
  review_status: string;
  claims_allowed: boolean;
  research_problem: string;
  plain_answer: string;
  solution_approach: string;
  mechanism: string;
  why_matters: string;
  simple_picture: string;
  disproof_test: string;
  answer_changing_condition: string;
  three_lenses: {
    academia_signal: string;
    industrial_lab_signal: string;
    industry_signal: string;
    gap_diagnosis: string;
  };
  plain_language_audit: {
    cliche_count: number;
    circular_why_count: number;
    avg_sentence_words: number;
    has_sha256: boolean;
    has_disproof_test: boolean;
  };
}

interface Topic {
  id: string;
  title: string;
  subtopic_count: number;
  limits: string[];
  subtopics: Subtopic[];
}

interface LandscapeData {
  summary: {
    total_topics: number;
    total_subtopics: number;
    limit_counts: Record<string, number>;
    maturity_counts: Record<string, number>;
  };
  topics: Topic[];
}

const EMPTY_DATA: LandscapeData = {
  summary: {
    total_topics: 0,
    total_subtopics: 0,
    limit_counts: {},
    maturity_counts: {},
  },
  topics: [],
};

const LIMIT_LABELS: Record<string, string> = {
  information: "Information",
  waiting_or_movement: "Waiting or Movement",
  feedback_or_delay: "Feedback or Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive or Proxy Gap",
};

export default function LandscapeClientPage() {
  const [data, setData] = useState<LandscapeData>(EMPTY_DATA);
  const [loadingData, setLoadingData] = useState<boolean>(true);
  const [selectedTopic, setSelectedTopic] = useState<string>("all");
  const [selectedLimit, setSelectedLimit] = useState<string>("all");
  const [search, setSearch] = useState<string>("");
  const allSubtopics = useMemo(() => data.topics.flatMap((t) => t.subtopics), [data]);
  const [activeSlug, setActiveSlug] = useState<string>("");

  useEffect(() => {
    let cancelled = false;
    import("../../data/frontier-landscape.json")
      .then((mod) => {
        if (cancelled) return;
        const loaded = (mod.default ?? mod) as unknown as LandscapeData;
        setData(loaded);
        setActiveSlug((prev) => prev || loaded.topics[0]?.subtopics[0]?.slug || "");
        setLoadingData(false);
      })
      .catch(() => {
        if (!cancelled) setLoadingData(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const filteredTopics = useMemo(() => {
    const q = search.trim().toLowerCase();
    return data.topics
      .filter((t) => selectedTopic === "all" || t.id === selectedTopic)
      .map((t) => ({
        ...t,
        subtopics: t.subtopics.filter((s) => {
          if (selectedLimit !== "all" && s.fundamental_limit !== selectedLimit) return false;
          if (!q) return true;
          return (
            s.title.toLowerCase().includes(q) ||
            s.topic_title.toLowerCase().includes(q) ||
            s.research_problem.toLowerCase().includes(q) ||
            s.solution_approach.toLowerCase().includes(q) ||
            s.mechanism.toLowerCase().includes(q)
          );
        }),
      }))
      .filter((t) => t.subtopics.length > 0);
  }, [data, selectedTopic, selectedLimit, search]);

  const matchingCount = useMemo(
    () => filteredTopics.reduce((acc, t) => acc + t.subtopics.length, 0),
    [filteredTopics],
  );

  const activeSubtopic = useMemo(
    () => allSubtopics.find((s) => s.slug === activeSlug) || filteredTopics[0]?.subtopics[0] || allSubtopics[0] || null,
    [allSubtopics, activeSlug, filteredTopics],
  );

  return (
    <div className="landscape-page" data-testid="frontier-landscape-page">
      <OpeningBand
        kicker="Frontier Taxonomy · Topics, Subtopics, Research Problems & Solution Approaches"
        title={
          loadingData ? (
            <>
              Loading frontier topics &amp; subtopics —{" "}
              <em>every problem mapped to its solution and physical limit</em>
            </>
          ) : (
            <>
              {data.summary.total_topics} frontier topics, {data.summary.total_subtopics} subtopics —{" "}
              <em>every problem mapped to its solution and physical limit</em>
            </>
          )
        }
        dek="A plain-language, source-pinned map across AI systems, agents, world models, control, optimization, and alignment: what breaks, what changed, why it helps, and what test would disprove it."
      />

      <div style={{ margin: "14px 0" }}>
        <BoundaryNote>
          Every subtopic below is anchored to a SHA-256-pinned trend packet and separates Academic theory, Industrial Lab recipes, and Industry production reality. Unreviewed entries keep <code>claims_allowed: false</code>.
        </BoundaryNote>
      </div>

      {/* Filter Bar */}
      <section className="panel" aria-label="Filter frontier landscape" style={{ marginBottom: "16px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginBottom: "12px" }} role="group" aria-label="Filter by fundamental limit">
          <button
            type="button"
            className={`journey-step ${selectedLimit === "all" ? "active" : ""}`}
            data-testid="landscape-limit-all"
            onClick={() => setSelectedLimit("all")}
          >
            All Limits ({data.summary.total_subtopics})
          </button>
          {Object.entries(LIMIT_LABELS).map(([key, label]) => (
            <button
              key={key}
              type="button"
              className={`journey-step ${selectedLimit === key ? "active" : ""}`}
              data-testid={`landscape-limit-${key}`}
              onClick={() => setSelectedLimit(key)}
            >
              {label} ({data.summary.limit_counts[key] ?? 0})
            </button>
          ))}
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "10px", alignItems: "center" }}>
          <input
            type="search"
            className="palette-input"
            data-testid="landscape-search"
            style={{ maxWidth: "360px" }}
            placeholder="Search topics, research problems, or solution approaches…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            aria-label="Filter by topic"
            data-testid="landscape-topic-select"
            className="palette-input"
            style={{ maxWidth: "380px" }}
            value={selectedTopic}
            onChange={(e) => setSelectedTopic(e.target.value)}
          >
            <option value="all">All {data.summary.total_topics} Frontier Topics</option>
            {data.topics.map((t) => (
              <option key={t.id} value={t.id}>
                {t.title} ({t.subtopic_count})
              </option>
            ))}
          </select>
          <Badge kind="count" label={`${matchingCount} matching subtopics`}>
            {matchingCount}
          </Badge>
        </div>
      </section>

      {/* Master-Detail Layout: Left Structured Taxonomy Tree, Right Deep Subtopic Inspector */}
      <div className="courses-split">
        <aside className="courses-list panel" aria-label="Topics and subtopics" data-testid="landscape-tree">
          <div style={{ fontWeight: 700, marginBottom: "8px", fontSize: "13px" }}>
            {loadingData ? "Loading taxonomy…" : `${filteredTopics.length} Topics · ${matchingCount} Subtopics`}
          </div>
          <div className="courses-list-scroll" style={{ maxHeight: "76vh" }}>
            {loadingData ? (
              <p className="muted" style={{ fontSize: "13px" }}>Loading frontier topics and subtopics…</p>
            ) : (
              filteredTopics.map((topic) => (
                <div key={topic.id} style={{ marginBottom: "10px" }}>
                  <div className="eyebrow" style={{ color: "var(--teal)", margin: "6px 2px 6px", fontWeight: 700 }}>
                    {topic.title} ({topic.subtopics.length})
                  </div>
                  <div style={{ display: "flex", flexDirection: "column", gap: "5px" }}>
                    {topic.subtopics.map((sub) => {
                      const selected = activeSubtopic?.slug === sub.slug;
                      return (
                        <button
                          key={sub.slug}
                          type="button"
                          data-testid={`landscape-subtopic-${sub.slug}`}
                          className={`course-row ${selected ? "active" : ""}`}
                          onClick={() => setActiveSlug(sub.slug)}
                        >
                          <div className="course-row-title">{sub.title}</div>
                          <div className="course-row-meta">
                            <span>{LIMIT_LABELS[sub.fundamental_limit] || sub.fundamental_limit}</span>
                            <span>·</span>
                            <span>{sub.maturity}</span>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))
            )}
          </div>
        </aside>

        <section className="courses-reader panel" data-testid="landscape-inspector" aria-label="Selected subtopic research problem and solution approach">
          {loadingData ? (
            <p className="muted">Loading frontier landscape data…</p>
          ) : activeSubtopic ? (
            <>
              <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "10px", marginBottom: "12px" }}>
                <div>
                  <div className="eyebrow" style={{ color: "var(--teal)" }}>
                    {activeSubtopic.topic_title} · {LIMIT_LABELS[activeSubtopic.fundamental_limit] || activeSubtopic.fundamental_limit}
                  </div>
                  <h2 style={{ margin: "4px 0 6px" }}>{activeSubtopic.title}</h2>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
                    <StatusTag kind={activeSubtopic.claims_allowed ? "company" : "reading"}>
                      {activeSubtopic.claims_allowed ? "claims_allowed: true" : "claims_allowed: false"}
                    </StatusTag>
                    <span className="palette-group">Maturity: {activeSubtopic.maturity}</span>
                    {activeSubtopic.anchor_repo && (
                      <span className="palette-group">Anchor: {activeSubtopic.anchor_repo}</span>
                    )}
                  </div>
                </div>
                {activeSubtopic.anchor_repo && (
                  <Link
                    href={`/studio?repo=${encodeURIComponent(activeSubtopic.anchor_repo)}`}
                    className="journey-switch"
                    data-testid="btn-open-anchor-course"
                  >
                    Open Anchor Course Briefs →
                  </Link>
                )}
              </div>

              {/* Visual 6-Limit Conceptual Illustration */}
              <ConceptIllustration
                title={activeSubtopic.title}
                limit={activeSubtopic.fundamental_limit}
                simplePicture={activeSubtopic.simple_picture}
                whatChanged={activeSubtopic.solution_approach}
              />

              {/* Structured Problem -> Solution Summary Grid */}
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: "12px", marginBottom: "16px" }}>
                <div className="drift-banner" style={{ margin: 0 }}>
                  <div className="eyebrow" style={{ color: "var(--teal)", marginBottom: "4px" }}>Research Problem</div>
                  <p style={{ margin: "0 0 8px", fontSize: "13.5px" }}>{activeSubtopic.research_problem || "Not recorded."}</p>
                  <p style={{ margin: 0, fontSize: "12.5px", color: "var(--muted)" }}>
                    <strong>Plain answer:</strong> {activeSubtopic.plain_answer || "—"}
                  </p>
                </div>
                <div className="drift-banner" style={{ margin: 0 }}>
                  <div className="eyebrow" style={{ color: "var(--teal)", marginBottom: "4px" }}>Solution Approach</div>
                  <p style={{ margin: "0 0 8px", fontSize: "13.5px" }}>{activeSubtopic.solution_approach || "Not recorded."}</p>
                  <p style={{ margin: 0, fontSize: "12.5px", color: "var(--muted)" }}>
                    <strong>Causal mechanism:</strong> {activeSubtopic.mechanism || "—"}
                  </p>
                </div>
              </div>

              {/* 3-Lens Triangulation */}
              <div style={{ marginBottom: "16px" }} data-testid="landscape-three-lenses">
                <h3 style={{ margin: "0 0 8px" }}>3-Lens Triangulation (Academia vs Industrial Lab vs Industry)</h3>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "10px" }}>
                  <div className="why-rung-card" style={{ cursor: "default" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>1. Academia Signal</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.academia_signal || "—"}</p>
                  </div>
                  <div className="why-rung-card" style={{ cursor: "default" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>2. Industrial Lab Signal</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.industrial_lab_signal || "—"}</p>
                  </div>
                  <div className="why-rung-card" style={{ cursor: "default" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>3. Industry Reality</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.industry_signal || "—"}</p>
                  </div>
                  <div className="why-rung-card" style={{ cursor: "default", borderColor: "#d97745" }}>
                    <div className="eyebrow" style={{ color: "#f5b995" }}>4. Gap Diagnosis</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.gap_diagnosis || "—"}</p>
                  </div>
                </div>
              </div>

              {/* Interactive 5-Rung Why-Ladder */}
              <div style={{ marginBottom: "16px" }}>
                <h3 style={{ margin: "0 0 8px" }}>5-Rung Deep Why-Ladder &amp; Disproof Test</h3>
                <WhyLadderDiagram
                  fundamentalLimitLabel={LIMIT_LABELS[activeSubtopic.fundamental_limit] || activeSubtopic.fundamental_limit}
                  whatChanged={activeSubtopic.solution_approach}
                  whyItHelps={activeSubtopic.mechanism}
                  whyThatMatters={activeSubtopic.why_matters}
                  simplePicture={activeSubtopic.simple_picture}
                  disproofTest={activeSubtopic.disproof_test}
                  audit={activeSubtopic.plain_language_audit}
                />
              </div>

              {/* Pinned Source Governance */}
              <StateBanner
                tone={activeSubtopic.claims_allowed ? "calm" : "hold"}
                label={activeSubtopic.review_status}
                meaning={activeSubtopic.claims_allowed ? "claims_allowed: true" : "claims_allowed: false"}
                head={`Pinned Source: ${activeSubtopic.anchor_repo}/${activeSubtopic.anchor_path}`}
                line={`SHA-256: ${activeSubtopic.source_sha256 || "not recorded"} · Condition that changes the answer: ${activeSubtopic.answer_changing_condition || "see disproof test"}`}
              />
            </>
          ) : (
            <p className="muted">Select a subtopic from the taxonomy tree to inspect its research problem and solution approach.</p>
          )}
        </section>
      </div>
    </div>
  );
}
