"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { Badge, BoundaryNote, OpeningBand, StatusTag } from "@mehtama1234/signal-desk-ui";
import { StateBanner } from "@mehtama1234/signal-desk-ui/finance";
import { ConceptIllustration } from "../../components/ConceptIllustration";
import { WhyLadderDiagram } from "../../components/WhyLadderDiagram";
import {
  LIMIT_LABELS,
  buildAnchorCourseHref,
  buildConferenceTopicHref,
  countMatchingSubtopics,
  filterLandscapeTopics,
  flattenSubtopics,
  formatLimitLabel,
  formatPinnedSourceHead,
  formatPinnedSourceLine,
  resolveActiveSubtopic,
  type LandscapeDataset,
} from "../../components/landscape/landscapeHelpers";

interface LandscapeClientPageProps {
  data: LandscapeDataset;
}

export default function LandscapeClientPage({ data }: LandscapeClientPageProps) {
  const [selectedTopic, setSelectedTopic] = useState<string>("all");
  const [selectedLimit, setSelectedLimit] = useState<string>("all");
  const [search, setSearch] = useState<string>("");
  const allSubtopics = useMemo(() => flattenSubtopics(data.topics), [data.topics]);
  const [activeSlug, setActiveSlug] = useState<string>(allSubtopics[0]?.slug ?? "");

  const filteredTopics = useMemo(
    () =>
      filterLandscapeTopics(data.topics, {
        selectedTopic,
        selectedLimit,
        search,
      }),
    [data.topics, selectedTopic, selectedLimit, search],
  );

  const matchingCount = useMemo(
    () => countMatchingSubtopics(filteredTopics),
    [filteredTopics],
  );

  const activeSubtopic = useMemo(
    () => resolveActiveSubtopic(allSubtopics, filteredTopics, activeSlug),
    [allSubtopics, activeSlug, filteredTopics],
  );

  return (
    <div className="landscape-page" data-testid="frontier-landscape-page">
      <OpeningBand
        kicker="Frontier Map · Everyday Problems, Design Changes & Real-World Limits"
        title={
          <>
            {data.summary.total_topics} research topics, {data.summary.total_subtopics} subtopics —{" "}
            <em>every problem paired with its fix and physical limit</em>
          </>
        }
        dek="A plain-language map of modern AI, chips, and control systems. See what breaks, what changed, why the fix works, and what test proves it wrong."
      />

      <div style={{ margin: "14px 0" }}>
        <BoundaryNote>
          Every subtopic is locked to a file fingerprint (SHA-256) and separates university theory, lab recipes, and real company results. Unreviewed entries stay drafts waiting for human approval (<code>claims_allowed: false</code>).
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
            placeholder="Search topics, problems, or fixes…"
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
            {filteredTopics.length} Topics · {matchingCount} Subtopics
          </div>
          <div className="courses-list-scroll" style={{ maxHeight: "76vh" }}>
            {filteredTopics.map((topic) => (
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
                          <span>{formatLimitLabel(sub.fundamental_limit)}</span>
                          <span>·</span>
                          <span>{sub.maturity}</span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </aside>

        <section className="courses-reader panel" data-testid="landscape-inspector" aria-label="Selected subtopic research problem and solution approach">
          {activeSubtopic ? (
            <>
              <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "10px", marginBottom: "12px" }}>
                <div>
                  <div className="eyebrow" style={{ color: "var(--teal)" }}>
                    {activeSubtopic.topic_title} · {formatLimitLabel(activeSubtopic.fundamental_limit)}
                  </div>
                  <h2 style={{ margin: "4px 0 6px" }}>{activeSubtopic.title}</h2>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
                    <StatusTag kind={activeSubtopic.claims_allowed ? "company" : "reading"}>
                      {activeSubtopic.claims_allowed
                        ? "Human approved (claims_allowed: true)"
                        : "Draft waiting for human approval (claims_allowed: false)"}
                    </StatusTag>
                    <span className="palette-group">Readiness: {activeSubtopic.maturity}</span>
                    {activeSubtopic.anchor_repo && (
                      <span className="palette-group">Course source: {activeSubtopic.anchor_repo}</span>
                    )}
                  </div>
                </div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
                  <Link
                    href={buildConferenceTopicHref(activeSubtopic.topic_id)}
                    className="journey-switch"
                    data-testid="btn-landscape-open-conference"
                  >
                    Open Whitepaper &amp; Slide Deck →
                  </Link>
                  {activeSubtopic.anchor_repo && (
                    <Link
                      href={buildAnchorCourseHref(activeSubtopic.anchor_repo)}
                      className="journey-switch"
                      data-testid="btn-open-anchor-course"
                    >
                      Open Anchor Course Briefs →
                    </Link>
                  )}
                </div>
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
                  <div className="eyebrow" style={{ color: "var(--teal)", marginBottom: "4px" }}>What Breaks (Research Problem)</div>
                  <p style={{ margin: "0 0 8px", fontSize: "13.5px" }}>{activeSubtopic.research_problem || "Not recorded."}</p>
                  <p style={{ margin: 0, fontSize: "12.5px", color: "var(--muted)" }}>
                    <strong>Plain answer:</strong> {activeSubtopic.plain_answer || "—"}
                  </p>
                </div>
                <div className="drift-banner" style={{ margin: 0 }}>
                  <div className="eyebrow" style={{ color: "var(--teal)", marginBottom: "4px" }}>What Changed (Solution Approach)</div>
                  <p style={{ margin: "0 0 8px", fontSize: "13.5px" }}>{activeSubtopic.solution_approach || "Not recorded."}</p>
                  <p style={{ margin: 0, fontSize: "12.5px", color: "var(--muted)" }}>
                    <strong>Why the fix works:</strong> {activeSubtopic.mechanism || "—"}
                  </p>
                </div>
              </div>

              {/* 3-Lens Triangulation */}
              <div style={{ marginBottom: "16px" }} data-testid="landscape-three-lenses">
                <h3 style={{ margin: "0 0 8px" }}>3-View Reality Check (Universities vs. Research Labs vs. Real Companies)</h3>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "10px" }}>
                  <div className="why-rung-card" style={{ cursor: "default" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>1. University Theory (Academia)</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.academia_signal || "—"}</p>
                  </div>
                  <div className="why-rung-card" style={{ cursor: "default" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>2. Research Lab Recipe (Industrial Lab)</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.industrial_lab_signal || "—"}</p>
                  </div>
                  <div className="why-rung-card" style={{ cursor: "default" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>3. Real Company Reality (Industry)</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.industry_signal || "—"}</p>
                  </div>
                  <div className="why-rung-card" style={{ cursor: "default", borderColor: "#d97745" }}>
                    <div className="eyebrow" style={{ color: "#f5b995" }}>4. Where Theory and Practice Clash (Gap Diagnosis)</div>
                    <p className="why-rung-a" style={{ marginTop: "4px" }}>{activeSubtopic.three_lenses.gap_diagnosis || "—"}</p>
                  </div>
                </div>
              </div>

              {/* Interactive 5-Rung Why-Ladder */}
              <div style={{ marginBottom: "16px" }}>
                <h3 style={{ margin: "0 0 8px" }}>5-Step Plain-Language Proof (Why-Ladder) &amp; Disproof Test</h3>
                <WhyLadderDiagram
                  fundamentalLimitLabel={formatLimitLabel(activeSubtopic.fundamental_limit)}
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
                meaning={
                  activeSubtopic.claims_allowed
                    ? "Human approved (claims_allowed: true)"
                    : "Draft waiting for human approval (claims_allowed: false)"
                }
                head={formatPinnedSourceHead(activeSubtopic.anchor_repo, activeSubtopic.anchor_path)}
                line={formatPinnedSourceLine(activeSubtopic.source_sha256, activeSubtopic.answer_changing_condition)}
              />
            </>
          ) : (
            <p className="muted">Pick any subtopic on the left to read its plain-language problem, fix, and real-world limit.</p>
          )}
        </section>
      </div>
    </div>
  );
}
