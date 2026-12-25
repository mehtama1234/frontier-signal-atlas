"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useMemo, useState } from "react";
import {
  Compass,
  Layers3,
  BookOpen,
  ShieldAlert,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
} from "lucide-react";
import ConceptIllustration from "../../components/ConceptIllustration";
import {
  computeBetBarChartLayout,
  computeFlowLimitNodes,
  computeFlowNorthStarNodes,
  DEFAULT_LIMIT_KEY,
  DEFAULT_NORTH_STAR_ID,
  filterCourseNorthStars,
  formatLimitLabel,
  getNorthStarShortName,
  isProceedVerdict,
  selectActiveNorthStar,
  type BetBar,
  type VisionPageData,
  type VisionTab,
} from "../../components/vision/visionHelpers";

const SotaLandscapeMap = dynamic(
  () => import("../../components/SotaLandscapeMap"),
  {
    ssr: false,
    loading: () => (
      <section className="sd-card" aria-busy="true">
        <div className="eyebrow">LOADING SOTA LANDSCAPE TAXONOMY</div>
      </section>
    ),
  },
);

function BetMiniBarChart({ bars }: { bars: BetBar[] }) {
  const layout = computeBetBarChartLayout(bars);
  return (
    <svg
      viewBox={`0 0 560 ${layout.height}`}
      className="sd-bench-svg"
      role="img"
      aria-label="Interactive prototype benchmark comparison"
    >
      {layout.items.map((item) => (
        <g key={item.label}>
          <text
            x={188}
            y={item.y + 14}
            textAnchor="end"
            fontSize="11"
            fill="currentColor"
            opacity={0.82}
          >
            {item.label}
          </text>
          <rect
            x={198}
            y={item.y + 3}
            width={item.width}
            height={14}
            rx={3}
            fill={item.highlight ? "var(--teal, #78e4c1)" : "#d97757"}
            opacity={0.9}
          />
          <text
            x={198 + item.width + 8}
            y={item.y + 14}
            fontSize="11"
            fontWeight={600}
            fill="currentColor"
          >
            {item.display}
          </text>
        </g>
      ))}
    </svg>
  );
}

export default function VisionClientPage({ data }: { data: VisionPageData }) {
  const { northStars, betBySlug, courseNorthStars, summary } = data;
  const [viewTab, setViewTab] = useState<VisionTab>("platform");
  const [selectedId, setSelectedId] = useState<string>(
    northStars[0]?.id ?? DEFAULT_NORTH_STAR_ID,
  );
  const [courseFilter, setCourseFilter] = useState<string>("");

  const active = useMemo(
    () => selectActiveNorthStar(northStars, selectedId),
    [northStars, selectedId],
  );

  const filteredCourseProducts = useMemo(
    () => filterCourseNorthStars(courseNorthStars, courseFilter),
    [courseNorthStars, courseFilter],
  );

  const limitNodes = useMemo(
    () => computeFlowLimitNodes(active?.binding_limits ?? []),
    [active],
  );

  const northStarNodes = useMemo(
    () => computeFlowNorthStarNodes(northStars, active?.id ?? ""),
    [northStars, active],
  );

  return (
    <div className="sd-page-stack" data-testid="vision-page">
      <header className="sd-hero-card">
        <div className="eyebrow">
          UNIFIED PLATFORM ARCHITECTURE · FROM PHYSICAL LIMITS TO WORKING SYSTEMS
        </div>
        <h1 className="sd-h1">Why Hard Physical Limits Decide Which Software Systems Survive</h1>
        <p className="sd-lede">
          Every frontier problem, open failure mode, and reproducible laptop test traced directly to the
          physical bottleneck that governs it—and assembled into composable systems you can verify.
        </p>
        <div className="sd-kpi-row">
          <div className="sd-kpi">
            <strong>Memory Wire</strong>
            <span>Memory wire speed sets word-by-word writing speed</span>
          </div>
          <div className="sd-kpi">
            <strong>Hard Limits</strong>
            <span>Every claim bottoms out in physics</span>
          </div>
          <div className="sd-kpi">
            <strong>Verified Source Fingerprint</strong>
            <span>Primary sources, never unverified quotes</span>
          </div>
          <div className="sd-kpi">
            <strong>Disproof Tests</strong>
            <span>Observable failure rules before shipping</span>
          </div>
        </div>
      </header>

      <div className="sd-pill-row" role="tablist" aria-label="Unified Visionary Views">
        <button
          type="button"
          role="tab"
          aria-selected={viewTab === "platform"}
          className={`sd-pill ${viewTab === "platform" ? "active" : ""}`}
          onClick={() => setViewTab("platform")}
          data-testid="vision-tab-platform"
        >
          <Compass size={14} /> Platform OS Core Product Goals &amp; Benchmarks
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={viewTab === "sota-landscape"}
          className={`sd-pill ${viewTab === "sota-landscape" ? "active" : ""}`}
          onClick={() => setViewTab("sota-landscape")}
          data-testid="vision-tab-sota"
        >
          <Layers3 size={14} /> Frontier Topic &amp; Mechanism Map
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={viewTab === "course-products"}
          className={`sd-pill ${viewTab === "course-products" ? "active" : ""}`}
          onClick={() => setViewTab("course-products")}
          data-testid="vision-tab-course-products"
        >
          <Sparkles size={14} /> Domain Core Product Goals
        </button>
      </div>

      {viewTab === "sota-landscape" ? (
        <SotaLandscapeMap />
      ) : viewTab === "course-products" ? (
        <section className="sd-card" data-testid="vision-course-products-panel">
          <div className="sd-card-head">
            <div>
              <div className="eyebrow">CROSS-COURSE PRODUCT CONSTELLATION</div>
              <h2 className="sd-h2">First-Principles Core Product Goals</h2>
            </div>
            <input
              type="search"
              value={courseFilter}
              onChange={(e) => setCourseFilter(e.target.value)}
              placeholder="Filter by product, course, or physical limit..."
              style={{
                minWidth: 280,
                padding: "7px 11px",
                borderRadius: 7,
                border: "1px solid var(--line)",
                background: "transparent",
                color: "inherit",
              }}
              data-testid="vision-course-filter"
            />
          </div>
          <div className="sd-grid-2">
            {filteredCourseProducts.map((item) => (
              <article key={`${item.repo}-${item.code}`} className="sd-subcard">
                <div className="sd-card-head" style={{ marginBottom: 4 }}>
                  <span className="eyebrow">
                    {item.repo}
                  </span>
                  <span className="sd-badge">{item.limits}</span>
                </div>
                <strong style={{ display: "block", fontSize: 15, marginBottom: 4 }}>{item.name}</strong>
                <p style={{ fontSize: 13, opacity: 0.85, margin: "0 0 10px", lineHeight: 1.55 }}>
                  {item.subtitle}
                </p>
                <div className="sd-pill-row">
                  <a
                    href={item.pagesUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="sd-action-link"
                  >
                    Live Course Desk <ArrowRight size={12} />
                  </a>
                  <a
                    href={item.githubUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="sd-badge"
                  >
                    Source Archive
                  </a>
                </div>
              </article>
            ))}
          </div>
        </section>
      ) : (
        <>
          {/* Interactive 3-Tier Dependency Flow Canvas */}
          <section className="sd-card" aria-label="Interactive Core Product Goal dependency flow">
            <div className="sd-card-head">
              <div>
                <div className="eyebrow">INTERACTIVE ARCHITECTURE LINEAGE</div>
                <h2 className="sd-h2">Course Foundations → Hard Physical Limits → Platform Systems</h2>
              </div>
              <div className="sd-pill-row" role="tablist" aria-label="Select Core Product Goal">
                {northStars.map((ns) => {
                  const short = getNorthStarShortName(ns.name);
                  const isAct = ns.id === active?.id;
                  return (
                    <button
                      key={ns.id}
                      type="button"
                      role="tab"
                      aria-selected={isAct}
                      className={`sd-pill ${isAct ? "active" : ""}`}
                      onClick={() => setSelectedId(ns.id)}
                      data-testid={`vision-pill-${ns.id}`}
                    >
                      {short}
                    </button>
                  );
                })}
              </div>
            </div>

            <svg
              viewBox="0 0 980 340"
              className="sd-flow-svg"
              role="img"
              aria-label="Flow graph connecting fundamental limits to Core Product Goals"
            >
              <text
                x={120}
                y={22}
                textAnchor="middle"
                fontSize="11"
                fontWeight={700}
                fill="currentColor"
                opacity={0.65}
              >
                FIRST-PRINCIPLES FOUNDATIONS
              </text>
              <text
                x={460}
                y={22}
                textAnchor="middle"
                fontSize="11"
                fontWeight={700}
                fill="currentColor"
                opacity={0.65}
              >
                HARD PHYSICAL LIMITS
              </text>
              <text
                x={820}
                y={22}
                textAnchor="middle"
                fontSize="11"
                fontWeight={700}
                fill="currentColor"
                opacity={0.65}
              >
                CORE PRODUCT GOALS (CLICK)
              </text>

              {/* Left Foundation Block */}
              <rect
                x={20}
                y={56}
                width={200}
                height={240}
                rx={10}
                fill="var(--panel)"
                stroke="var(--line)"
                strokeWidth={1.5}
              />
              <text x={120} y={136} textAnchor="middle" fontSize="14" fontWeight={700} fill="currentColor">
                Evidence Base
              </text>
              <text x={120} y={160} textAnchor="middle" fontSize="11.5" fill="currentColor" opacity={0.75}>
                Course Mechanisms
              </text>
              <text x={120} y={184} textAnchor="middle" fontSize="11.5" fill="currentColor" opacity={0.75}>
                Primary Paper Proofs
              </text>
              <text x={120} y={208} textAnchor="middle" fontSize="11.5" fill="var(--teal)">
                CPU Disproof Benchmarks
              </text>

              {/* Center 6 Fundamental Limits */}
              {limitNodes.map((lim) => (
                <g key={lim.key}>
                  <path
                    d={lim.pathD}
                    fill="none"
                    stroke={lim.isBound ? "var(--teal)" : "var(--line)"}
                    strokeWidth={lim.isBound ? 2.5 : 1.2}
                    opacity={lim.isBound ? 0.95 : 0.45}
                  />
                  <rect
                    x={345}
                    y={lim.y}
                    width={230}
                    height={36}
                    rx={7}
                    fill={lim.isBound ? "rgba(120, 228, 193, 0.14)" : "var(--panel)"}
                    stroke={lim.isBound ? "var(--teal)" : "var(--line)"}
                    strokeWidth={lim.isBound ? 2 : 1.2}
                  />
                  <text
                    x={460}
                    y={lim.y + 22}
                    textAnchor="middle"
                    fontSize="12"
                    fontWeight={lim.isBound ? 700 : 500}
                    fill="currentColor"
                  >
                    {lim.label}
                  </text>
                </g>
              ))}

              {/* Right 5 Core Product Goals */}
              {northStarNodes.map((node) => (
                <g
                  key={node.id}
                  onClick={() => setSelectedId(node.id)}
                  style={{ cursor: "pointer" }}
                  role="button"
                  tabIndex={0}
                >
                  {node.edges.map((edge) => (
                    <path
                      key={edge.key}
                      d={edge.pathD}
                      fill="none"
                      stroke={node.isActive ? "var(--teal)" : "var(--line)"}
                      strokeWidth={node.isActive ? 2.6 : 1}
                      opacity={node.isActive ? 0.95 : 0.3}
                    />
                  ))}
                  <rect
                    x={695}
                    y={node.y}
                    width={260}
                    height={44}
                    rx={8}
                    fill={node.isActive ? "rgba(120, 228, 193, 0.16)" : "var(--panel)"}
                    stroke={node.isActive ? "var(--teal)" : "var(--line)"}
                    strokeWidth={node.isActive ? 2.2 : 1.2}
                  />
                  <text
                    x={825}
                    y={node.y + 19}
                    textAnchor="middle"
                    fontSize="12.5"
                    fontWeight={700}
                    fill="currentColor"
                  >
                    {node.shortName}
                  </text>
                  <text
                    x={825}
                    y={node.y + 35}
                    textAnchor="middle"
                    fontSize="10.5"
                    fill="currentColor"
                    opacity={0.75}
                  >
                    Physical-limit architecture
                  </text>
                </g>
              ))}
            </svg>
          </section>

          {/* Active Product Goal Executive Deck */}
          {active && (
            <section className="sd-card" data-testid="vision-active-deck">
              <div className="sd-card-head">
                <div>
                  <div className="eyebrow">
                    {active.category.toUpperCase()} · PLATFORM PRODUCT GOAL
                  </div>
                  <h2 className="sd-h2">{active.name}</h2>
                </div>
                <div className="sd-pill-row">
                  {active.studio_routes.map((r) => (
                    <Link key={r} href={r} className="sd-action-link">
                      Open <code>{r}</code> <ArrowRight size={13} />
                    </Link>
                  ))}
                </div>
              </div>

              <p className="sd-thesis">{active.thesis}</p>

              <div className="sd-grid-3">
                <div className="sd-subcard">
                  <h3 className="sd-h3">
                    <Sparkles size={15} /> Signal-Desk UI Modules &amp; Charters
                  </h3>
                  <ul className="sd-list">
                    {active.signal_desk_ui_modules.map((m) => (
                      <li key={m}>
                        <code>{m}</code>
                      </li>
                    ))}
                  </ul>
                  <div className="eyebrow" style={{ marginTop: 12 }}>
                    CANONICAL CHARTERS
                  </div>
                  <ul className="sd-list">
                    {active.charter_docs.map((c) => (
                      <li key={c}>
                        <code>{c}</code>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="sd-subcard">
                  <h3 className="sd-h3">
                    <Compass size={15} /> Staged Horizon Roadmap
                  </h3>
                  <ul className="sd-list">
                    <li>
                      <strong>Now (2 Weeks):</strong> {active.roadmap.now_2w}
                    </li>
                    <li>
                      <strong>Next (90 Days):</strong> {active.roadmap.next_90d}
                    </li>
                    <li>
                      <strong>Product Goal (12 Months):</strong> {active.roadmap.north_star_12m}
                    </li>
                  </ul>
                  <div className="sd-kill-box">
                    <ShieldAlert size={14} /> <strong>Kill Gate:</strong> {active.kill_gates}
                  </div>
                </div>

                <div className="sd-subcard">
                  <h3 className="sd-h3">
                    <AlertTriangle size={15} /> Anti-Patterns (What Breaks)
                  </h3>
                  <ul className="sd-list">
                    {active.anti_patterns.map((a) => (
                      <li key={a}>{a}</li>
                    ))}
                  </ul>
                  <div className="sd-pill-row" style={{ marginTop: 12 }}>
                    {active.binding_limits.map((l) => (
                      <span key={l} className="sd-badge">
                        {formatLimitLabel(l)}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {/* Live Benchmarked Stress Tests */}
              <div style={{ marginTop: 22 }}>
                <div className="eyebrow">EXECUTABLE INTERACTIVE STRESS TEST BENCHMARKS ({active.bets.length})</div>
                <div className="sd-grid-2">
                  {active.bets.map((b) => {
                    const res = betBySlug[b.slug];
                    const isProceed = isProceedVerdict(b.verdict);
                    return (
                      <article key={b.slug} className="sd-subcard">
                        <div className="sd-card-head" style={{ marginBottom: 6 }}>
                          <strong style={{ fontSize: 14 }}>{b.title}</strong>
                          <span className={`sd-verdict ${isProceed ? "proceed" : "watch"}`}>
                            {isProceed ? <CheckCircle2 size={12} /> : <AlertTriangle size={12} />} {b.verdict}
                          </span>
                        </div>
                        <p style={{ fontSize: 13, opacity: 0.85, margin: "4px 0 8px" }}>{b.summary}</p>
                        {res?.bars && <BetMiniBarChart bars={res.bars} />}
                        {res?.kill_check && (
                          <p style={{ fontSize: 12, opacity: 0.78, marginTop: 6 }}>
                            <strong>Kill check:</strong> {res.kill_check}
                          </p>
                        )}
                      </article>
                    );
                  })}
                </div>
              </div>

              {/* Linked Paper Findings */}
              <div style={{ marginTop: 22 }}>
                <ConceptIllustration limit={active.binding_limits[0] ?? DEFAULT_LIMIT_KEY} />
              </div>
              <div style={{ marginTop: 22 }}>
                <div className="sd-card-head">
                  <div className="eyebrow">PINNED PAPER FINDINGS ({active.papers.length})</div>
                  <div className="sd-pill-row">
                    <Link href="/papers" className="sd-action-link">
                      <BookOpen size={13} /> Open Paper Findings Vault
                    </Link>
                    <Link href="/courses" className="sd-action-link">
                      <Layers3 size={13} /> Open Editorial Course Reader
                    </Link>
                  </div>
                </div>
                <div className="sd-grid-2">
                  {active.papers.map((p) => (
                    <div key={p.slug} className="sd-subcard">
                      <div className="eyebrow">
                        {p.lens} · {formatLimitLabel(p.fundamental_limit)}
                      </div>
                      <strong style={{ display: "block", margin: "4px 0" }}>{p.title}</strong>
                      <p style={{ fontSize: 13, opacity: 0.85, margin: 0 }}>{p.core_claim}</p>
                    </div>
                  ))}
                </div>
              </div>
            </section>
          )}
        </>
      )}
    </div>
  );
}
