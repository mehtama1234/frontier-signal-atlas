"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { BoundaryNote, OpeningBand, StatusTag } from "@mehtama1234/signal-desk-ui";
import { StateBanner } from "@mehtama1234/signal-desk-ui/finance";
import { IsometricTopicIllustration } from "../../components/conference/IsometricTopicIllustration";
import {
  computeMasteryProgress,
  renderCurriculumMarkdown,
  ROOFLINEOS_ORIGIN,
  type CurriculumPageData,
} from "../../components/curriculum/curriculumHelpers";

const STORAGE_KEY = "frontier-signal-atlas:curriculum-reviewed-v1";

function downloadMarkdownFile(filename: string, content: string): void {
  if (typeof window === "undefined") return;
  const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export default function CurriculumClientPage({ data }: { data: CurriculumPageData }) {
  const [completedLimits, setCompletedLimits] = useState<string[]>([]);
  const [hydrated, setHydrated] = useState<boolean>(false);

  useEffect(() => {
    if (typeof window === "undefined") return;
    try {
      const saved = window.localStorage.getItem(STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed)) {
          setCompletedLimits(parsed.filter((item): item is string => typeof item === "string"));
        }
      }
    } catch {
      // Ignore storage read errors in restricted browsing contexts.
    } finally {
      setHydrated(true);
    }
  }, []);

  useEffect(() => {
    if (!hydrated || typeof window === "undefined") return;
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(completedLimits));
    } catch {
      // Ignore storage write errors in restricted browsing contexts.
    }
  }, [completedLimits, hydrated]);

  const progress = useMemo(
    () => computeMasteryProgress(completedLimits, data.modules.length),
    [completedLimits, data.modules.length],
  );

  const completedSet = useMemo(() => new Set(completedLimits), [completedLimits]);

  const toggleModuleReviewed = (limit: string) => {
    setCompletedLimits((prev) =>
      prev.includes(limit) ? prev.filter((item) => item !== limit) : [...prev, limit],
    );
  };

  const handleDownloadSyllabus = () => {
    const markdown = renderCurriculumMarkdown(data);
    downloadMarkdownFile("frontier-signal-atlas-master-syllabus.md", markdown);
  };

  return (
    <div className="courses-studio" data-testid="curriculum-hub-page">
      <OpeningBand
        kicker="Frontier Signal Atlas · Step-by-Step Learning Path"
        title={
          <>
            Six Real-World Limits: <em>Step-by-Step Study Path</em>
          </>
        }
        dek={`Groups ${data.totalRepos} courses, ${data.totalPackets} 5-step plain-language proofs (Why-Ladder), ${data.totalLabs} laptop-ready labs (Zero-GPU), and ${data.totalTopics} topics into six ordered units. Start with basic data limits and build up to self-checking software.`}
      />

      <div style={{ margin: "14px 0" }}>
        <BoundaryNote>
          Every brief, lab, and topic stays a draft waiting for human approval (<code>claims_allowed: false</code>). Each item is locked to a source file fingerprint until independent human review is recorded in{" "}
          <Link href="/blind">/blind</Link>.
        </BoundaryNote>
      </div>

      {/* Mastery Progress & Export Control Bar */}
      <section
        className="panel"
        aria-label="Mastery progress and syllabus export"
        style={{ marginBottom: "18px", display: "grid", gap: "14px" }}
      >
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "center",
            gap: "12px",
          }}
        >
          <div style={{ display: "grid", gap: "4px" }}>
            <span className="eyebrow" style={{ color: "var(--teal)" }}>
              Study Progress · Saved in Your Browser
            </span>
            <div style={{ display: "flex", flexWrap: "wrap", alignItems: "baseline", gap: "10px" }}>
              <strong style={{ fontSize: "1.15rem" }}>
                {progress.completed} / {progress.total} Modules Reviewed ({progress.pct}%)
              </strong>
              <span className="mono muted" style={{ fontSize: "0.82rem" }}>
                {data.totalRepos} courses · {data.totalPackets} proofs · {data.totalLabs} labs ·{" "}
                {data.totalTopics} topics ({data.totalSubtopics} subtopics)
              </span>
            </div>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
            <StatusTag kind="reading">Draft waiting for human approval (claims_allowed: false)</StatusTag>
            <button
              type="button"
              className="btn primary"
              data-testid="btn-download-curriculum-md"
              onClick={handleDownloadSyllabus}
            >
              Download Master Syllabus (.md)
            </button>
          </div>
        </div>

        <div
          role="progressbar"
          aria-label="Curriculum modules reviewed"
          aria-valuenow={progress.pct}
          aria-valuemin={0}
          aria-valuemax={100}
          style={{
            width: "100%",
            height: "10px",
            borderRadius: "999px",
            background: "rgba(255, 255, 255, 0.08)",
            overflow: "hidden",
            border: "1px solid rgba(255, 255, 255, 0.12)",
          }}
        >
          <div
            style={{
              width: `${progress.pct}%`,
              height: "100%",
              background: "var(--teal, #78e4c1)",
              transition: "width 180ms ease",
            }}
          />
        </div>
      </section>

      {/* 6 Progressive Module Cards */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(340px, 1fr))",
          gap: "18px",
          marginBottom: "22px",
        }}
      >
        {data.modules.map((mod) => {
          const isReviewed = completedSet.has(mod.limit);
          const leadTopic = mod.topics[0];
          const conferenceHref = leadTopic
            ? `/conference?topic=${encodeURIComponent(leadTopic.id)}`
            : "/conference";
          const rooflineHref = `${ROOFLINEOS_ORIGIN}/?tab=${encodeURIComponent(mod.rooflineTab)}`;
          const totalModuleSubtopics = mod.topics.reduce((acc, t) => acc + t.subtopicCount, 0);

          return (
            <article
              key={mod.limit}
              className="panel"
              data-testid={`curriculum-module-${mod.limit}`}
              style={{
                display: "grid",
                gap: "14px",
                alignContent: "start",
                borderColor: isReviewed ? "var(--teal, #78e4c1)" : undefined,
              }}
            >
              {/* Module Header & Review Toggle */}
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "flex-start",
                  gap: "10px",
                }}
              >
                <div style={{ display: "grid", gap: "4px" }}>
                  <span className="eyebrow" style={{ color: "var(--teal)" }}>
                    Module 0{mod.number} · {mod.limit}
                  </span>
                  <h2 style={{ margin: 0, fontSize: "1.2rem", lineHeight: 1.25 }}>{mod.title}</h2>
                </div>

                <label
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "6px",
                    fontSize: "0.82rem",
                    cursor: "pointer",
                    whiteSpace: "nowrap",
                    padding: "4px 8px",
                    borderRadius: "6px",
                    border: "1px solid rgba(255, 255, 255, 0.16)",
                    background: isReviewed ? "rgba(120, 228, 193, 0.12)" : "transparent",
                  }}
                >
                  <input
                    type="checkbox"
                    checked={isReviewed}
                    onChange={() => toggleModuleReviewed(mod.limit)}
                    aria-label={`Mark Module ${mod.number} (${mod.title}) Reviewed`}
                  />
                  <span>{isReviewed ? "Reviewed" : "Mark Module Reviewed"}</span>
                </label>
              </div>

              {/* Bespoke 2.5D Isometric Cutaway */}
              <IsometricTopicIllustration limit={mod.limit} topicTitle={mod.title} compact />

              {/* Plain-Language Question */}
              <div style={{ display: "grid", gap: "4px" }}>
                <span className="mono muted" style={{ fontSize: "0.75rem", textTransform: "uppercase" }}>
                  Everyday Starting Question
                </span>
                <p style={{ margin: 0, lineHeight: 1.5 }}>{mod.plainQuestion}</p>
              </div>

              {/* Pinned Counts */}
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  gap: "8px",
                  fontSize: "0.8rem",
                }}
              >
                <span className="tag">{mod.packetCount} plain-language proofs</span>
                <span className="tag">
                  {mod.topics.length} research topics ({totalModuleSubtopics} subtopics)
                </span>
                <span className="tag">{mod.rooflineFamily}</span>
              </div>

              {/* Top Anchored Repos */}
              {mod.repoNames.length > 0 && (
                <div style={{ display: "grid", gap: "4px" }}>
                  <span className="mono muted" style={{ fontSize: "0.75rem", textTransform: "uppercase" }}>
                    Linked Course Repositories
                  </span>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
                    {mod.repoNames.map((repo) => (
                      <Link
                        key={repo}
                        href={`/studio?repo=${encodeURIComponent(repo)}`}
                        className="palette-group"
                        style={{ textDecoration: "none", fontSize: "0.76rem" }}
                      >
                        {repo}
                      </Link>
                    ))}
                  </div>
                </div>
              )}

              {/* Frontier Topics List */}
              {mod.topics.length > 0 && (
                <div style={{ display: "grid", gap: "4px" }}>
                  <span className="mono muted" style={{ fontSize: "0.75rem", textTransform: "uppercase" }}>
                    Research Topics in This Unit
                  </span>
                  <ul style={{ margin: 0, paddingLeft: "18px", display: "grid", gap: "4px", fontSize: "0.86rem" }}>
                    {mod.topics.map((topic) => (
                      <li key={topic.id}>
                        <Link href={`/conference?topic=${encodeURIComponent(topic.id)}`}>
                          {topic.title}
                        </Link>{" "}
                        <span className="mono muted">({topic.subtopicCount} subtopics)</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Capstone Disproof Check */}
              <div
                style={{
                  padding: "10px 12px",
                  borderRadius: "8px",
                  border: "1px solid rgba(255, 255, 255, 0.12)",
                  background: "rgba(255, 255, 255, 0.03)",
                  display: "grid",
                  gap: "4px",
                }}
              >
                <span className="mono muted" style={{ fontSize: "0.74rem", textTransform: "uppercase" }}>
                  Test That Could Prove This Wrong (Disproof Check)
                </span>
                <p style={{ margin: 0, fontSize: "0.86rem", lineHeight: 1.45 }}>
                  {mod.capstoneDisproofCheck}
                </p>
              </div>

              {/* Cross-Workspace Links */}
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  gap: "8px",
                  paddingTop: "6px",
                  borderTop: "1px solid rgba(255, 255, 255, 0.08)",
                }}
              >
                <Link className="btn" href={conferenceHref}>
                  Conference Whitepaper &amp; Deck
                </Link>
                <Link className="btn" href="/studio">
                  Course Briefs
                </Link>
                <Link className="btn" href={mod.prototypeHref}>
                  Live Prototypes
                </Link>
                <a
                  className="btn"
                  href={rooflineHref}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Chip Speed Lab: RooflineOS ({mod.rooflineTab})
                </a>
              </div>
            </article>
          );
        })}
      </div>

      {/* Honesty & Governance Footer */}
      <StateBanner
        tone="hold"
        label={data.reviewStatus}
        meaning="Draft waiting for human approval (claims_allowed: false)"
        head="Human Review Required Before Making Claims"
        line="All 6 study units stay source-locked drafts waiting for human approval until independent review is recorded in /blind."
      />
    </div>
  );
}
