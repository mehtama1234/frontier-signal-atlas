"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { ROOFLINEOS_ORIGIN } from "../../components/CommandPalette";
import constellationData from "../../data/course-constellation.json";
import landscapeData from "../../data/frontier-landscape.json";

type CountMode = "data" | "docs";
type FloorState = "populated" | "empty" | "blocked" | "rollback";
type HardwareFamily = "all" | "serving" | "quant" | "edge" | "cluster" | "visual";

interface Station {
  id: string;
  num: string;
  name: string;
  short: string;
  repo: string;
  dataCount: string;
  docsCount: string;
  fileRef: string;
  href: string;
  external?: boolean;
  isGate?: boolean;
  isGhost?: boolean;
  x: number;
  y: number;
  summary: string;
}

interface LandscapeTopic {
  id: string;
  title: string;
  subtopic_count: number;
  limits: string[];
  subtopics: {
    slug: string;
    title: string;
    fundamental_limit: string;
    anchor_repo: string;
    claims_allowed: boolean;
    source_sha256: string;
  }[];
}

const CONSTELLATION = constellationData as {
  summary: {
    total_repos: number;
    total_packets: number;
    total_labs: number;
    deep_surveys_count?: number;
  };
  repos: { name: string; labs_count: number; packet_count: number }[];
};

const LANDSCAPE = landscapeData as {
  summary: {
    total_topics: number;
    total_subtopics: number;
    limit_counts: Record<string, number>;
  };
  topics: LandscapeTopic[];
};

function mapTopicToHardwareFamily(topicId: string): Exclude<HardwareFamily, "all"> {
  if (topicId.includes("serving") || topicId.includes("infrastructure") || topicId.includes("test_time") || topicId.includes("agents")) return "serving";
  if (topicId.includes("efficient") || topicId.includes("representation") || topicId.includes("information")) return "quant";
  if (topicId.includes("physical") || topicId.includes("robotics") || topicId.includes("world_model")) return "edge";
  if (topicId.includes("distributed") || topicId.includes("collective") || topicId.includes("data_flywheels")) return "cluster";
  return "visual";
}

const FAMILY_LABELS: Record<Exclude<HardwareFamily, "all">, { label: string; workspace: string; tab: string }> = {
  serving: { label: "Serving", workspace: "ElasticServe", tab: "serving" },
  quant: { label: "Quantization", workspace: "BitSmith", tab: "quant" },
  edge: { label: "Edge / MCU", workspace: "TinyForge", tab: "edge" },
  cluster: { label: "Cluster", workspace: "ClusterCoPilot", tab: "cluster" },
  visual: { label: "Visual / Multimodal", workspace: "FastGen", tab: "visual" },
};

const EVIDENCE_REGISTER = [
  {
    id: "EV-01",
    claim: `${CONSTELLATION.summary.total_repos} course & systems repos, ${CONSTELLATION.summary.total_packets} Why-Ladder MML packets, ${CONSTELLATION.summary.total_labs} Zero-GPU labs`,
    source: "scripts/build_course_constellation.py -> platform/frontend/src/data/course-constellation.json",
    status: "Verified in repo",
    gate: "0 Layer-1 clichés · 0 circular why-words",
  },
  {
    id: "EV-02",
    claim: `${LANDSCAPE.summary.total_topics} frontier topics and ${LANDSCAPE.summary.total_subtopics} source-pinned subtopics with 3-Lens triangulation`,
    source: "data/taxonomy.json + analysis/trends/*.json -> scripts/build_frontier_landscape.py",
    status: "Verified in repo",
    gate: "SHA-256 pinned · claims_allowed: false",
  },
  {
    id: "EV-03",
    claim: "Zero-copy-paste Atlas -> RooflineOS (?handoff_b64=) and RooflineOS -> Atlas (?drift_b64=) round-trip",
    source: "mit-65940/platform/deploy/verify_unified_stack.py + frontier-signal-atlas/platform/frontend/src/app/blind/ClientPage.tsx",
    status: "Verified in Chromium E2E",
    gate: "Passes desktop + mobile",
  },
  {
    id: "EV-04",
    claim: "Governed canary policy rollout + automatic latency rollback on roofline-router",
    source: "mit-65940/platform/backend/app/services/router_fleet.py + tests/test_governed_rollout.py",
    status: "Verified in local rehearsal",
    gate: "Fails closed without ROOFLINE_ADMIN_TOKEN",
  },
  {
    id: "EV-05",
    claim: "External GPU serving acceptance & independent human Meaning Review promotion",
    source: "mit-65940/vision/acceptance/platform-family-acceptance-matrix.md",
    status: "Open external gate (hold)",
    gate: "Requires external GPU + OIDC/JWKS + human reviewer",
  },
];

export default function FloorClientPage() {
  const [countMode, setCountMode] = useState<CountMode>("data");
  const [floorState, setFloorState] = useState<FloorState>("populated");
  const [selectedStationId, setSelectedStationId] = useState<string>("gate");
  const [familyFilter, setFamilyFilter] = useState<HardwareFamily>("all");

  const stations = useMemo<Station[]>(
    () => [
      {
        id: "constellation",
        num: "01",
        name: "Research Constellation",
        short: "Constellation",
        repo: "44 sibling repos",
        dataCount: `${CONSTELLATION.summary.total_packets} MML briefs · ${CONSTELLATION.summary.total_labs} labs`,
        docsCount: "44 course & systems repos",
        fileRef: "scripts/build_course_constellation.py",
        href: "/studio",
        x: 34,
        y: 120,
        summary: "Source-pinned 3-layer MML briefs, 6-limit SVG mental models, 5-rung Why-Ladders, and Zero-GPU verification labs.",
      },
      {
        id: "landscape",
        num: "02",
        name: "Frontier Landscape & AtlasOS",
        short: "Landscape",
        repo: "frontier-signal-atlas",
        dataCount: `${LANDSCAPE.summary.total_topics} topics · ${LANDSCAPE.summary.total_subtopics} subtopics`,
        docsCount: "20 topics · 95 trends",
        fileRef: "data/taxonomy.json",
        href: "/landscape",
        x: 174,
        y: 120,
        summary: "Maps every research problem to its solution approach, Academia/Lab/Industry 3-Lens triangulation, and disproof test.",
      },
      {
        id: "agents",
        num: "03",
        name: "FabricOS & AgentOS",
        short: "AgentOS",
        repo: "frontier-signal-atlas",
        dataCount: "?handoff_b64= MissionSpec",
        docsCount: "Digest-pinned contracts",
        fileRef: "platform/frontend/src/app/agents/ClientPage.tsx",
        href: "/agents",
        x: 314,
        y: 120,
        summary: "Plans multi-step runs with TaskProgress governance and encodes MissionSpec + EvidenceBundle directly to RooflineOS.",
      },
      {
        id: "roofline",
        num: "04",
        name: "RooflineOS Hardware Plane",
        short: "RooflineOS",
        repo: "mit-65940-efficient-ai",
        dataCount: "5 hardware families · Preflight",
        docsCount: "Serving · Quant · Edge · Cluster · Visual",
        fileRef: "platform/backend/app/services/production_preflight.py",
        href: `${ROOFLINEOS_ORIGIN}/`,
        external: true,
        x: 454,
        y: 120,
        summary: "Compiles MissionSpec against roofline ceilings, runs the fail-closed Preflight Gate, and logs every run to SQLite.",
      },
      {
        id: "fleet",
        num: "05",
        name: "ElasticServe & Audit Ledger",
        short: "Fleet & Ledger",
        repo: "mit-65940-efficient-ai",
        dataCount: "Canary + rollback · ?drift_b64=",
        docsCount: "Immutable draft proposals",
        fileRef: "platform/backend/app/routers/ledger.py",
        href: `${ROOFLINEOS_ORIGIN}/?tab=serving`,
        external: true,
        x: 594,
        y: 120,
        summary: "Executes governed canary rollouts with automatic latency rollback and emits SHA-256 drift proposals back to Atlas.",
      },
      {
        id: "gate",
        num: "06",
        name: "Human Meaning Review Gate",
        short: "Human Gate",
        repo: "frontier-signal-atlas",
        dataCount: "0 reviewed · 95 waiting",
        docsCount: "Accept / Revise / Reject",
        fileRef: "platform/frontend/src/app/blind/ClientPage.tsx",
        href: "/blind",
        isGate: true,
        x: 734,
        y: 120,
        summary: "The single human checkpoint. Machines harvest, compile, and test; only an independent reviewer may flip claims_allowed to true.",
      },
      {
        id: "ghost",
        num: "07",
        name: "External GPU Promotion",
        short: "GPU Promotion",
        repo: "External target",
        dataCount: "HOLD · 0/5 families closed",
        docsCount: "Needs GPU + OIDC + reviewer",
        fileRef: "vision/acceptance/platform-family-acceptance-matrix.md",
        href: "/operations",
        isGhost: true,
        x: 874,
        y: 120,
        summary: "Dashed ghost station: not yet proven in this VM because no NVIDIA GPU, external OIDC/JWKS issuer, or human reviewer is attached.",
      },
    ],
    [],
  );

  const activeStation = stations.find((s) => s.id === selectedStationId) || stations[5];

  const repoLabLookup = useMemo(() => {
    const map = new Map<string, number>();
    for (const r of CONSTELLATION.repos) map.set(r.name, r.labs_count);
    return map;
  }, []);

  const coverageRows = useMemo(() => {
    return LANDSCAPE.topics
      .map((topic) => {
        const family = mapTopicToHardwareFamily(topic.id);
        const anchorRepos = Array.from(new Set(topic.subtopics.map((s) => s.anchor_repo).filter(Boolean)));
        const labsCount = anchorRepos.reduce((sum, r) => sum + (repoLabLookup.get(r) || 0), 0);
        const pinnedCount = topic.subtopics.filter((s) => s.source_sha256.length >= 32).length;
        const reviewedCount = topic.subtopics.filter((s) => s.claims_allowed).length;
        return {
          ...topic,
          family,
          anchorRepos,
          labsCount,
          pinnedCount,
          reviewedCount,
        };
      })
      .filter((row) => familyFilter === "all" || row.family === familyFilter);
  }, [familyFilter, repoLabLookup]);

  return (
    <div className="s2s-platform-floor" data-testid="s2s-platform-floor-page">
      {/* SHEET 00: THE 2.5D PLATFORM FLOOR */}
      <section className="s2s-sheet panel" data-testid="s2s-sheet-00">
        <div className="s2s-sheet-head">
          <div>
            <div className="eyebrow" style={{ color: "var(--teal)" }}>
              Sheet 00 · Platform Floor Model (Sense-to-Silicon Drawing Set)
            </div>
            <h1 style={{ margin: "6px 0 8px", fontFamily: "var(--font-display, Georgia, serif)" }}>
              {CONSTELLATION.summary.total_packets} course briefs &amp; {LANDSCAPE.summary.total_subtopics} frontier subtopics flow to{" "}
              <em>one human gate.</em>
            </h1>
            <p className="muted" style={{ margin: 0, maxWidth: "68ch" }}>
              Breadth across 44 repositories and 20 frontier topics; depth down to 5 hardware families, Zero-GPU labs, and SHA-256 disproof tests. Click any station on the floor to inspect its contract and jump directly in.
            </p>
          </div>
          <div className="s2s-controls">
            <div role="group" aria-label="Show counts as" className="s2s-seg">
              <button
                type="button"
                data-testid="s2s-count-mode-repo"
                aria-pressed={countMode === "data"}
                className={countMode === "data" ? "active" : ""}
                onClick={() => setCountMode("data")}
              >
                In the data
              </button>
              <button
                type="button"
                data-testid="s2s-count-mode-docs"
                aria-pressed={countMode === "docs"}
                className={countMode === "docs" ? "active" : ""}
                onClick={() => setCountMode("docs")}
              >
                Docs say
              </button>
            </div>
            <select
              aria-label="Inspect platform state"
              data-testid="s2s-state-select"
              className="palette-input"
              style={{ width: "auto", minWidth: "150px", padding: "6px 10px", fontSize: "12px" }}
              value={floorState}
              onChange={(e) => setFloorState(e.target.value as FloorState)}
            >
              <option value="populated">State: Populated</option>
              <option value="blocked">State: Preflight Blocked</option>
              <option value="rollback">State: Canary Rollback</option>
              <option value="empty">State: Empty Queue</option>
            </select>
          </div>
        </div>

        {/* Desktop 2.5D Isometric Architectural Floor SVG */}
        <div className="s2s-floor-desk" data-testid="s2s-floor-svg-wrap">
          <svg
            viewBox="0 0 1030 270"
            role="img"
            aria-label="2.5D architectural floor model of the Signal-Desk Studio and RooflineOS platform"
            className="s2s-floor-svg"
          >
            <title>FSA-000 Platform Floor — 6 Active Stations and 1 Ghost External GPU Station</title>
            <defs>
              <marker id="s2s-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                <path d="M 0 1 L 10 5 L 0 9 z" fill="currentColor" />
              </marker>
            </defs>

            {/* Floor grid lines */}
            <line x1="20" y1="226" x2="1010" y2="226" className="s2s-grid-line" />
            <line x1="20" y1="54" x2="1010" y2="54" className="s2s-grid-line" strokeDasharray="4 6" />

            {/* Return feedback arc: Station 05 Fleet & Ledger -> Station 06 Human Gate */}
            <path
              d="M 654 205 C 654 246, 794 246, 794 205"
              fill="none"
              className="s2s-return-arc"
              markerEnd="url(#s2s-arr)"
            />
            <text x="724" y="254" textAnchor="middle" className="s2s-sub-txt">
              ?drift_b64= immutable draft proposal
            </text>

            {stations.map((st, idx) => {
              const isSelected = st.id === activeStation.id;
              const topPts = `${st.x + 14},${st.y - 24} ${st.x + 126},${st.y - 24} ${st.x + 112},${st.y} ${st.x},${st.y}`;
              const rightPts = `${st.x + 112},${st.y} ${st.x + 126},${st.y - 24} ${st.x + 126},${st.y + 52} ${st.x + 112},${st.y + 76}`;
              const cls = st.isGhost
                ? "s2s-station ghost"
                : st.isGate || (floorState === "blocked" && st.id === "roofline") || (floorState === "rollback" && st.id === "fleet")
                  ? "s2s-station gate"
                  : "s2s-station";
              return (
                <g
                  key={st.id}
                  className={`${cls} ${isSelected ? "selected" : ""}`}
                  tabIndex={0}
                  role="button"
                  aria-label={`Station ${st.num}: ${st.name}`}
                  data-testid={`s2s-station-${st.id}`}
                  onClick={() => setSelectedStationId(st.id)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      setSelectedStationId(st.id);
                    }
                  }}
                >
                  {/* 2.5D Isometric Top Face */}
                  <polygon points={topPts} className="s2s-face-top" />
                  {/* 2.5D Isometric Right Depth Face */}
                  <polygon points={rightPts} className="s2s-face-right" />
                  {/* 2.5D Isometric Front Face */}
                  <rect x={st.x} y={st.y} width="112" height="76" rx="2" className="s2s-face-front" />
                  <text x={st.x + 10} y={st.y + 19} className="s2s-num-txt">
                    {st.num}
                  </text>
                  <text x={st.x + 10} y={st.y + 39} className="s2s-name-txt">
                    {st.short}
                  </text>
                  <text x={st.x + 10} y={st.y + 58} className="s2s-sub-txt">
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
                      className="s2s-flow-arrow"
                      markerEnd="url(#s2s-arr)"
                    />
                  )}
                </g>
              );
            })}
          </svg>
        </div>

        {/* Mobile DETAIL A 2:1 Cropped Callout List */}
        <div className="s2s-floor-mobile" data-testid="s2s-floor-mobile">
          <p className="eyebrow" style={{ color: "var(--teal)", margin: "0 0 8px" }}>
            DETAIL A · 2:1 — Platform Stations &amp; Human Gate
          </p>
          <ol className="s2s-crop-key">
            {stations.map((st) => (
              <li key={st.id}>
                <button
                  type="button"
                  className={`s2s-mobile-station ${st.id === activeStation.id ? "active" : ""} ${st.isGate ? "gate" : ""} ${st.isGhost ? "ghost" : ""}`}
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
        <div className="s2s-station-detail" data-testid="s2s-station-detail">
          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "10px" }}>
            <div>
              <div className="eyebrow" style={{ color: activeStation.isGate ? "#ef8a57" : "var(--teal)" }}>
                Station {activeStation.num} · {activeStation.repo} · {countMode === "data" ? activeStation.dataCount : activeStation.docsCount}
              </div>
              <h2 style={{ margin: "4px 0 6px" }}>{activeStation.name}</h2>
              <p style={{ margin: "0 0 6px", fontSize: "13.5px" }}>{activeStation.summary}</p>
              <div className="muted" style={{ fontSize: "12px" }}>
                Source file: <code>{activeStation.fileRef}</code>
                {floorState === "blocked" && " · Simulation: Preflight Gate blocked on missing external OIDC/JWKS & GPU."}
                {floorState === "rollback" && " · Simulation: Canary latency breached SLA; automatic rollback restored prior policy."}
                {floorState === "empty" && " · Simulation: Queue empty — zero pending drafts."}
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

        {/* Architectural Title Block */}
        <div className="s2s-title-block">
          <span>FIG. 1 — Unified Signal-Desk Studio &amp; RooflineOS pipeline. Rust: Human Meaning Review Gate. Dashed: Ghost external GPU promotion.</span>
          <span className="mono">FSA-000 PLATFORM FLOOR · DRAFT · REV A</span>
        </div>
      </section>

      {/* SHEET 01: BREADTH x DEPTH COVERAGE MATRIX */}
      <section className="s2s-sheet panel" data-testid="s2s-sheet-01" style={{ marginTop: "18px" }}>
        <div className="s2s-sheet-head">
          <div>
            <div className="eyebrow" style={{ color: "var(--teal)" }}>
              Sheet 01 · Breadth × Depth Coverage Matrix
            </div>
            <h2 style={{ margin: "4px 0 6px" }}>
              20 Frontier Topics × 5 RooflineOS Hardware Families
            </h2>
            <p className="muted" style={{ margin: 0, fontSize: "13px" }}>
              Every row maps topic breadth (subtopics + SHA-256 pinning) to execution depth (Zero-GPU labs + RooflineOS hardware family + human review gate).
            </p>
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }} role="group" aria-label="Filter by hardware family">
            <button
              type="button"
              className={`journey-step ${familyFilter === "all" ? "active" : ""}`}
              data-testid="s2s-family-all"
              onClick={() => setFamilyFilter("all")}
            >
              All Families (20)
            </button>
            {(Object.keys(FAMILY_LABELS) as Exclude<HardwareFamily, "all">[]).map((fam) => (
              <button
                key={fam}
                type="button"
                className={`journey-step ${familyFilter === fam ? "active" : ""}`}
                data-testid={`s2s-family-${fam}`}
                onClick={() => setFamilyFilter(fam)}
              >
                {FAMILY_LABELS[fam].label}
              </button>
            ))}
          </div>
        </div>

        <div className="s2s-table-scroll">
          <table className="s2s-matrix-table" data-testid="s2s-coverage-table">
            <thead>
              <tr>
                <th>Frontier Topic (Breadth)</th>
                <th>Subtopics</th>
                <th>Zero-GPU Labs (Depth)</th>
                <th>RooflineOS Family</th>
                <th>SHA-256 Pinned</th>
                <th>Human Review</th>
              </tr>
            </thead>
            <tbody>
              {coverageRows.map((row) => {
                const fam = FAMILY_LABELS[row.family];
                return (
                  <tr key={row.id}>
                    <td>
                      <Link href={`/landscape`} style={{ fontWeight: 600, textDecoration: "underline", textUnderlineOffset: "3px" }}>
                        {row.title}
                      </Link>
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
                      <span className="s2s-ghost-cell">
                        {row.reviewedCount}/{row.subtopic_count} · hold
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="s2s-title-block">
          <span>FIG. 2 — Breadth × Depth coverage across all 20 frontier topics. Dashed hold cells await independent human Meaning Review.</span>
          <span className="mono">FSA-001 COVERAGE MATRIX · DRAFT · REV A</span>
        </div>
      </section>

      {/* SHEET 02: LIVE EVIDENCE REGISTER */}
      <section className="s2s-sheet panel" data-testid="s2s-sheet-02" style={{ marginTop: "18px" }}>
        <div className="eyebrow" style={{ color: "var(--teal)" }}>
          Sheet 02 · Live Evidence Register
        </div>
        <h2 style={{ margin: "4px 0 10px" }}>Every platform number names its file and gate</h2>
        <div className="s2s-table-scroll">
          <table className="s2s-matrix-table" data-testid="s2s-evidence-register">
            <thead>
              <tr>
                <th>ID</th>
                <th>Platform Figure / Capability</th>
                <th>Source File &amp; Verification</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {EVIDENCE_REGISTER.map((ev) => (
                <tr key={ev.id}>
                  <td className="mono">{ev.id}</td>
                  <td>{ev.claim}</td>
                  <td className="mono" style={{ fontSize: "11.5px" }}>{ev.source}</td>
                  <td>
                    <span className={ev.status.includes("Open") ? "s2s-ghost-cell" : "palette-group"}>
                      {ev.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="s2s-title-block">
          <span>FIG. 3 — Contract-to-code register. Static Sense-to-Silicon drawing prototype also lives at site/s2s/index.html.</span>
          <span className="mono">FSA-002 EVIDENCE REGISTER · DRAFT · REV A</span>
        </div>
      </section>
    </div>
  );
}
