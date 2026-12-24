"use client";

import { REPO_COUNTS } from "../../lib/repoCounts";
import Link from "next/link";
import { useMemo, useState } from "react";
import {
  buildFloorStations,
  buildPlatformPlanes,
  type CountMode,
  type FloorPageData,
  type FloorState,
} from "./floorData";

interface PlatformFloorSheetProps {
  data: FloorPageData;
  onExportSpecJson: () => void;
}

export function PlatformFloorSheet({ data, onExportSpecJson }: PlatformFloorSheetProps) {
  const [countMode, setCountMode] = useState<CountMode>("data");
  const [floorState, setFloorState] = useState<FloorState>("populated");
  const [selectedStationId, setSelectedStationId] = useState<string>("gate");

  const stations = useMemo(() => buildFloorStations(data), [data]);
  const platformPlanes = useMemo(() => buildPlatformPlanes(data), [data]);
  const activeStation = stations.find((s) => s.id === selectedStationId) || stations[5];

  return (
    <section className="guide-sheet panel" data-testid="guide-sheet-00">
      <div className="guide-sheet-head">
        <div>
          <div className="eyebrow" style={{ color: "var(--teal)" }}>
            Sheet 00 · Full Platform Map (From Research Files to Computer Chips)
          </div>
          <h1 style={{ margin: "6px 0 8px", fontFamily: "var(--font-display, Georgia, serif)" }}>
            {data.constellationSummary.total_packets} course briefs &amp; {data.landscapeSummary.total_subtopics} research topics flow to{" "}
            <em>one human approval gate.</em>
          </h1>
          <p className="muted" style={{ margin: 0, maxWidth: "68ch" }}>
            Track {REPO_COUNTS.courseRepos} course repositories across 4 workspaces and {REPO_COUNTS.topics} research areas. Inspect 5 computer chip families, 145 laptop-ready labs (Zero-GPU), chip memory-wire speed limits (Roofline), and file fingerprint (SHA-256) disproof tests.
          </p>
        </div>
        <div className="guide-controls">
          <div role="group" aria-label="Show counts as" className="guide-seg">
            <button
              type="button"
              data-testid="guide-count-mode-repo"
              aria-pressed={countMode === "data"}
              className={countMode === "data" ? "active" : ""}
              onClick={() => setCountMode("data")}
            >
              In the data
            </button>
            <button
              type="button"
              data-testid="guide-count-mode-docs"
              aria-pressed={countMode === "docs"}
              className={countMode === "docs" ? "active" : ""}
              onClick={() => setCountMode("docs")}
            >
              Docs say
            </button>
          </div>
          <select
            aria-label="Inspect platform state"
            data-testid="guide-state-select"
            className="palette-input"
            style={{ width: "auto", minWidth: "150px", padding: "6px 10px", fontSize: "12px" }}
            value={floorState}
            onChange={(e) => setFloorState(e.target.value as FloorState)}
          >
            <option value="populated">State: Normal (Populated)</option>
            <option value="blocked">State: Safety Check Paused (Preflight Blocked)</option>
            <option value="rollback">State: Automatic Undo (Canary Rollback)</option>
            <option value="empty">State: Empty Queue</option>
          </select>
          <button type="button" className="btn-inline" data-testid="btn-export-drawing-set" onClick={onExportSpecJson}>
            Export Spec JSON
          </button>
        </div>
      </div>

      {/* 4-Plane Platform Breadth Strip */}
      <div
        data-testid="guide-four-planes"
        style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: "10px", marginBottom: "14px" }}
      >
        {platformPlanes.map((plane) => (
          <div key={plane.id} className="why-rung-card" style={{ cursor: "default" }}>
            <div className="eyebrow" style={{ color: "var(--teal)" }}>{plane.repo}</div>
            <div style={{ fontWeight: 700, fontSize: "14px", margin: "3px 0" }}>{plane.name}</div>
            <div className="muted" style={{ fontSize: "12px", marginBottom: "6px" }}>{plane.role}</div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "6px", flexWrap: "wrap" }}>
              <span className="mono" style={{ fontSize: "10.5px", color: "var(--muted)" }}>{plane.metrics}</span>
              {plane.external ? (
                <a href={plane.href} target="_blank" rel="noopener noreferrer" className="journey-switch" style={{ fontSize: "11px" }}>
                  Open ↗
                </a>
              ) : (
                <Link href={plane.href} className="journey-switch" style={{ fontSize: "11px" }}>
                  Open →
                </Link>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Desktop 2.5D Isometric Architectural Floor SVG */}
      <div className="guide-floor-desk" data-testid="guide-floor-svg-wrap">
        <svg
          viewBox="0 0 1030 270"
          role="img"
          aria-label="Visual map of the Signal-Desk Studio and chip speed limit (RooflineOS) platform"
          className="guide-floor-svg"
        >
          <title>FSA-000 Platform Map — 6 Active Stations and 1 Optional Graphics Chip Station</title>
          <defs>
            <marker id="guide-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="currentColor" />
            </marker>
          </defs>

          <line x1="20" y1="226" x2="1010" y2="226" className="guide-grid-line" />
          <line x1="20" y1="54" x2="1010" y2="54" className="guide-grid-line" strokeDasharray="4 6" />

          <path
            d="M 654 205 C 654 246, 794 246, 794 205"
            fill="none"
            className="guide-return-arc"
            markerEnd="url(#guide-arr)"
          />
          <text x="724" y="254" textAnchor="middle" className="guide-sub-txt">
            Tamper-proof draft link (?drift_b64=)
          </text>

          {stations.map((st, idx) => {
            const isSelected = st.id === activeStation.id;
            const topPts = `${st.x + 14},${st.y - 24} ${st.x + 126},${st.y - 24} ${st.x + 112},${st.y} ${st.x},${st.y}`;
            const rightPts = `${st.x + 112},${st.y} ${st.x + 126},${st.y - 24} ${st.x + 126},${st.y + 52} ${st.x + 112},${st.y + 76}`;
            const cls = st.isGhost
              ? "guide-station ghost"
              : st.isGate || (floorState === "blocked" && st.id === "roofline") || (floorState === "rollback" && st.id === "fleet")
                ? "guide-station gate"
                : "guide-station";
            return (
              <g
                key={st.id}
                className={`${cls} ${isSelected ? "selected" : ""}`}
                tabIndex={0}
                role="button"
                aria-label={`Station ${st.num}: ${st.name}`}
                data-testid={`guide-station-${st.id}`}
                onClick={() => setSelectedStationId(st.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setSelectedStationId(st.id);
                  }
                }}
              >
                <polygon points={topPts} className="guide-face-top" />
                <polygon points={rightPts} className="guide-face-right" />
                <rect x={st.x} y={st.y} width="112" height="76" rx="2" className="guide-face-front" />
                <text x={st.x + 10} y={st.y + 19} className="guide-num-txt">
                  {st.num}
                </text>
                <text x={st.x + 10} y={st.y + 39} className="guide-name-txt">
                  {st.short}
                </text>
                <text x={st.x + 10} y={st.y + 58} className="guide-sub-txt">
                  {floorState === "empty"
                    ? "0 queued"
                    : (countMode === "data" ? st.dataCount : st.docsCount).slice(0, 17)}
                </text>
                {idx < stations.length - 1 && (
                  <line
                    x1={st.x + 126}
                    y1={st.y + 26}
                    x2={st.x + 140}
                    y2={st.y + 26}
                    className="guide-flow-arrow"
                    markerEnd="url(#guide-arr)"
                  />
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Mobile DETAIL A 2:1 Cropped Callout List */}
      <div className="guide-floor-mobile" data-testid="guide-floor-mobile">
        <p className="eyebrow" style={{ color: "var(--teal)", margin: "0 0 8px" }}>
          DETAIL A · Platform Stations &amp; Human Approval Gate
        </p>
        <ol className="guide-crop-key">
          {stations.map((st) => (
            <li key={st.id}>
              <button
                type="button"
                className={`guide-mobile-station ${st.id === activeStation.id ? "active" : ""} ${st.isGate ? "gate" : ""} ${st.isGhost ? "ghost" : ""}`}
                onClick={() => setSelectedStationId(st.id)}
              >
                <span className="journey-num">{st.num}</span>
                <span>
                  <strong>{st.name}</strong> · {countMode === "data" ? st.dataCount : st.docsCount}
                </span>
              </button>
            </li>
          ))}
        </ol>
      </div>

      {/* Active Station Deep Inspector */}
      <div className="guide-station-detail" data-testid="guide-station-detail">
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "10px" }}>
          <div>
            <div className="eyebrow" style={{ color: activeStation.isGate ? "#ef8a57" : "var(--teal)" }}>
              Station {activeStation.num} · {activeStation.repo} · {countMode === "data" ? activeStation.dataCount : activeStation.docsCount}
            </div>
            <h2 style={{ margin: "4px 0 6px" }}>{activeStation.name}</h2>
            <p style={{ margin: "0 0 6px", fontSize: "13.5px" }}>{activeStation.summary}</p>
            <div className="muted" style={{ fontSize: "12px" }}>
              Source file: <code>{activeStation.fileRef}</code>
              {floorState === "blocked" && " · Simulation: Safety check paused because sign-in keys and graphics chip checks are missing."}
              {floorState === "rollback" && " · Simulation: Test run missed its speed target, so automatic undo restored the earlier safe setting."}
              {floorState === "empty" && " · Simulation: Queue is empty with zero drafts waiting for review."}
            </div>
          </div>
          <div>
            {activeStation.external ? (
              <a href={activeStation.href} target="_blank" rel="noopener noreferrer" className="journey-switch">
                Open {activeStation.short} ↗
              </a>
            ) : (
              <Link href={activeStation.href} className="journey-switch">
                Open {activeStation.short} →
              </Link>
            )}
          </div>
        </div>
      </div>

      <div className="guide-title-block">
        <span>FIG. 1 — Full Signal-Desk Studio and chip speed limit (RooflineOS) pipeline. Rust: Human Approval Gate. Dashed: Optional external graphics chip step.</span>
        <span className="mono">FSA-000 PLATFORM MAP · DRAFT WAITING FOR HUMAN APPROVAL</span>
      </div>
    </section>
  );
}
