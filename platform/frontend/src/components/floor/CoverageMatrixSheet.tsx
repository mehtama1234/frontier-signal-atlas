"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { ROOFLINEOS_ORIGIN } from "../CommandPalette";
import {
  FAMILY_LABELS,
  mapTopicToHardwareFamily,
  type FloorPageData,
  type HardwareFamily,
} from "./floorData";

interface CoverageMatrixSheetProps {
  data: FloorPageData;
}

export function CoverageMatrixSheet({ data }: CoverageMatrixSheetProps) {
  const [familyFilter, setFamilyFilter] = useState<HardwareFamily>("all");
  const [expandedTopicId, setExpandedTopicId] = useState<string>(data.topics[0]?.id ?? "");

  const coverageRows = useMemo(() => {
    return data.topics
      .map((topic) => {
        const family = mapTopicToHardwareFamily(topic.id);
        const anchorRepos = Array.from(new Set(topic.subtopics.map((s) => s.anchor_repo).filter(Boolean)));
        const labsCount = anchorRepos.reduce((sum, r) => sum + (data.repoLabCounts[r] || 0), 0);
        const pinnedCount = topic.subtopics.filter((s) => s.source_sha256.length >= 32).length;
        const reviewedCount = topic.subtopics.filter((s) => s.claims_allowed).length;
        return { ...topic, family, anchorRepos, labsCount, pinnedCount, reviewedCount };
      })
      .filter((row) => familyFilter === "all" || row.family === familyFilter);
  }, [data.repoLabCounts, data.topics, familyFilter]);

  const expandedTopic = useMemo(
    () => coverageRows.find((r) => r.id === expandedTopicId) || coverageRows[0] || null,
    [coverageRows, expandedTopicId],
  );

  return (
    <section className="guide-sheet panel" data-testid="guide-sheet-01" style={{ marginTop: "18px" }}>
      <div className="guide-sheet-head">
        <div>
          <div className="eyebrow" style={{ color: "var(--teal)" }}>
            Sheet 01 · Breadth × Depth Coverage Matrix (Click any topic to drill down)
          </div>
          <h2 style={{ margin: "4px 0 6px" }}>20 Frontier Topics × 5 RooflineOS Hardware Families</h2>
          <p className="muted" style={{ margin: 0, fontSize: "13px" }}>
            Every row maps topic breadth (subtopics + SHA-256 pinning) to execution depth (Interactive labs + RooflineOS hardware family + clickable subtopic drilldown).
          </p>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }} role="group" aria-label="Filter by hardware family">
          <button
            type="button"
            className={`journey-step ${familyFilter === "all" ? "active" : ""}`}
            data-testid="guide-family-all"
            onClick={() => setFamilyFilter("all")}
          >
            All Families (20)
          </button>
          {(Object.keys(FAMILY_LABELS) as Exclude<HardwareFamily, "all">[]).map((fam) => (
            <button
              key={fam}
              type="button"
              className={`journey-step ${familyFilter === fam ? "active" : ""}`}
              data-testid={`guide-family-${fam}`}
              onClick={() => setFamilyFilter(fam)}
            >
              {FAMILY_LABELS[fam].label}
            </button>
          ))}
        </div>
      </div>

      <div className="guide-table-scroll">
        <table className="guide-matrix-table" data-testid="guide-coverage-table">
          <thead>
            <tr>
              <th>Frontier Topic (Breadth)</th>
              <th>Subtopics</th>
              <th>Interactive Labs (Depth)</th>
              <th>RooflineOS Family</th>
              <th>SHA-256 Pinned</th>
              <th>Human Review</th>
            </tr>
          </thead>
          <tbody>
            {coverageRows.map((row) => {
              const fam = FAMILY_LABELS[row.family];
              const isExpanded = expandedTopic?.id === row.id;
              return (
                <tr key={row.id} style={isExpanded ? { background: "rgba(120, 228, 193, 0.08)" } : undefined}>
                  <td>
                    <button
                      type="button"
                      data-testid={`guide-topic-row-${row.id}`}
                      onClick={() => setExpandedTopicId(row.id)}
                      style={{
                        background: "transparent",
                        border: 0,
                        color: isExpanded ? "var(--teal)" : "inherit",
                        fontWeight: 600,
                        textAlign: "left",
                        cursor: "pointer",
                        padding: 0,
                        textDecoration: "underline",
                        textUnderlineOffset: "3px",
                      }}
                    >
                      {isExpanded ? "▾ " : "▸ "}
                      {row.title}
                    </button>
                  </td>
                  <td className="mono">{row.subtopic_count}</td>
                  <td className="mono">{row.labsCount}</td>
                  <td>
                    <a
                      href={`${ROOFLINEOS_ORIGIN}/?tab=${fam.tab}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="palette-group"
                    >
                      {fam.workspace} ↗
                    </a>
                  </td>
                  <td className="mono">
                    {row.pinnedCount}/{row.subtopic_count}
                  </td>
                  <td>
                    <span className="guide-ghost-cell">
                      {row.reviewedCount}/{row.subtopic_count} · hold
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {expandedTopic && (
        <div className="guide-station-detail" data-testid="guide-topic-depth-drawer">
          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "8px", marginBottom: "10px" }}>
            <div>
              <div className="eyebrow" style={{ color: "var(--teal)" }}>
                Topic Depth Drilldown · {expandedTopic.subtopic_count} Subtopics · {expandedTopic.labsCount} Zero-GPU Labs
              </div>
              <strong style={{ fontSize: "15px" }}>{expandedTopic.title}</strong>
            </div>
            <Link href="/landscape" className="journey-switch">
              Open Full 3-Lens Landscape →
            </Link>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "8px" }}>
            {expandedTopic.subtopics.map((sub) => (
              <div key={sub.slug} className="why-rung-card" style={{ cursor: "default" }}>
                <div style={{ fontWeight: 700, fontSize: "13px", marginBottom: "4px" }}>{sub.title}</div>
                <div className="muted" style={{ fontSize: "12px", marginBottom: "6px" }}>
                  {sub.research_problem || sub.solution_approach || "Source-pinned trend packet"}
                </div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "5px", alignItems: "center" }}>
                  <span className="palette-group">{sub.fundamental_limit}</span>
                  {sub.anchor_repo && (
                    <Link href={`/studio?repo=${encodeURIComponent(sub.anchor_repo)}`} className="journey-switch" style={{ fontSize: "11px" }}>
                      Course Briefs →
                    </Link>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="guide-title-block">
        <span>FIG. 2 — Breadth × Depth coverage across all 20 frontier topics with live subtopic drilldown.</span>
        <span className="mono">FSA-001 COVERAGE MATRIX · DRAFT · REV B</span>
      </div>
    </section>
  );
}
