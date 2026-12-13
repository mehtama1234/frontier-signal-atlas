"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import {
  Compass,
  Layers3,
  Cpu,
  Workflow,
  BookOpen,
  ShieldAlert,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
} from "lucide-react";
import visionData from "../../data/vision-map.json";
import betResultsData from "../../data/bet-results.json";
import academyData from "../../data/course-academy.json";
import constellationVisionary from "../../data/course-constellation-visionary.json";
import ConceptIllustration from "../../components/ConceptIllustration";
import SotaLandscapeMap from "../../components/SotaLandscapeMap";

interface CourseVisionaryItem {
  repo: string;
  vision_title: string;
  github_url: string;
  pages_url: string;
  products: Array<{ code: string; name: string; subtitle: string; limits: string }>;
}

const COURSE_NORTH_STARS = (
  (constellationVisionary as { courses?: CourseVisionaryItem[] }).courses ?? []
).flatMap((c) =>
  (c.products ?? []).map((p) => ({
    repo: c.repo,
    githubUrl: c.github_url,
    pagesUrl: c.pages_url,
    ...p,
  })),
);

interface BetBar {
  label: string;
  value: number;
  display: string;
  highlight: boolean;
}

interface BetResult {
  slug: string;
  verdict: "PROCEED" | "WATCH" | "KILL";
  summary: string;
  kill_check: string;
  bars: BetBar[];
}

interface NorthStar {
  id: string;
  name: string;
  category: string;
  charter_docs: string[];
  studio_routes: string[];
  signal_desk_ui_modules: string[];
  binding_limits: string[];
  thesis: string;
  anti_patterns: string[];
  theme_ids: string[];
  roadmap: {
    now_2w: string;
    next_90d: string;
    north_star_12m: string;
  };
  kill_gates: string;
  counts: {
    themes: number;
    trends: number;
    papers: number;
    bets: number;
    proceed_bets: number;
    watch_bets: number;
  };
  trend_slugs: string[];
  papers: {
    slug: string;
    title: string;
    lens: string;
    fundamental_limit: string;
    core_claim: string;
  }[];
  bets: {
    slug: string;
    title: string;
    verdict: string;
    summary: string;
  }[];
}

const NORTH_STARS = visionData.north_stars as NorthStar[];
const BET_BY_SLUG = (betResultsData.by_slug ?? {}) as Record<string, BetResult>;

const LIMIT_LABELS: Record<string, string> = {
  information: "Information",
  waiting_or_movement: "Waiting / Movement",
  feedback_or_delay: "Feedback / Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive / Proxy Gap",
};

const ALL_LIMITS = Object.keys(LIMIT_LABELS);

function BetMiniBarChart({ bars }: { bars: BetBar[] }) {
  const maxVal = Math.max(...bars.map((b) => Number(b.value) || 0), 1);
  const rowH = 26;
  const h = 12 + bars.length * rowH;
  return (
    <svg
      viewBox={`0 0 560 ${h}`}
      className="sd-bench-svg"
      role="img"
      aria-label="Zero-GPU prototype benchmark comparison"
    >
      {bars.map((b, i) => {
        const y = 6 + i * rowH;
        const w = Math.max(8, ((Number(b.value) || 0) / maxVal) * 210);
        return (
          <g key={b.label}>
            <text x={188} y={y + 14} textAnchor="end" fontSize="11" fill="currentColor" opacity={0.82}>
              {b.label}
            </text>
            <rect
              x={198}
              y={y + 3}
              width={w}
              height={14}
              rx={3}
              fill={b.highlight ? "var(--teal, #78e4c1)" : "#d97757"}
              opacity={0.9}
            />
            <text x={198 + w + 8} y={y + 14} fontSize="11" fontWeight={600} fill="currentColor">
              {b.display}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export default function VisionaryNorthStarPage() {
  const [viewTab, setViewTab] = useState<"platform" | "sota-landscape" | "course-products">("platform");
  const [selectedId, setSelectedId] = useState<string>(NORTH_STARS[0]?.id ?? "atlas-os");
  const [courseFilter, setCourseFilter] = useState<string>("");
  const active = useMemo(
    () => NORTH_STARS.find((n) => n.id === selectedId) ?? NORTH_STARS[0],
    [selectedId],
  );
  const filteredCourseProducts = useMemo(() => {
    const q = courseFilter.trim().toLowerCase();
    if (!q) return COURSE_NORTH_STARS;
    return COURSE_NORTH_STARS.filter((p) =>
      [p.name, p.subtitle, p.repo, p.limits, p.code].join(" ").toLowerCase().includes(q),
    );
  }, [courseFilter]);

  const totalProceed = betResultsData.verdicts?.PROCEED ?? 0;
  const totalWatch = betResultsData.verdicts?.WATCH ?? 0;

  return (
    <div className="sd-page-stack" data-testid="vision-page">
      <header className="sd-hero-card">
        <div className="eyebrow">
          UNIFIED PLATFORM VISIONARY · 20 TOPICS · 92 SUBTOPICS · {NORTH_STARS.length} PLATFORM OSES
        </div>
        <h1 className="sd-h1">Product North-Star &amp; SOTA Landscape Command Center</h1>
        <p className="sd-lede">
          Every topic, subtopic, open research problem, 3-lens solution approach, and Zero-GPU benchmark laid out in
          plain language and rolled up into {NORTH_STARS.length} composable Platform OS architectures and{" "}
          {COURSE_NORTH_STARS.length} domain Product North Stars.
        </p>
        <div className="sd-kpi-row">
          <div className="sd-kpi">
            <strong>20 / 92</strong>
            <span>Topics &amp; SOTA Subtopics</span>
          </div>
          <div className="sd-kpi">
            <strong>
              {academyData.repo_count} / {academyData.total_packets}
            </strong>
            <span>Course Repos &amp; Packets</span>
          </div>
          <div className="sd-kpi">
            <strong>{visionData.total_papers}</strong>
            <span>Pinned Paper Findings</span>
          </div>
          <div className="sd-kpi">
            <strong>
              {totalProceed} PROCEED · {totalWatch} WATCH
            </strong>
            <span>Zero-GPU Bet Verdicts</span>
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
          <Compass size={14} /> 5 Platform OS North Stars &amp; 20/20 Benchmarks
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={viewTab === "sota-landscape"}
          className={`sd-pill ${viewTab === "sota-landscape" ? "active" : ""}`}
          onClick={() => setViewTab("sota-landscape")}
          data-testid="vision-tab-sota"
        >
          <Layers3 size={14} /> SOTA Landscape: 20 Topics · 92 Subtopics
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={viewTab === "course-products"}
          className={`sd-pill ${viewTab === "course-products" ? "active" : ""}`}
          onClick={() => setViewTab("course-products")}
          data-testid="vision-tab-course-products"
        >
          <Sparkles size={14} /> {COURSE_NORTH_STARS.length} Course Product North Stars
        </button>
      </div>

      {viewTab === "sota-landscape" ? (
        <SotaLandscapeMap />
      ) : viewTab === "course-products" ? (
        <section className="sd-card" data-testid="vision-course-products-panel">
          <div className="sd-card-head">
            <div>
              <div className="eyebrow">CROSS-COURSE PRODUCT CONSTELLATION</div>
              <h2 className="sd-h2">All {COURSE_NORTH_STARS.length} First-Principles Product North Stars</h2>
            </div>
            <input
              type="search"
              value={courseFilter}
              onChange={(e) => setCourseFilter(e.target.value)}
              placeholder="Filter by product, course repo, or fundamental limit..."
              style={{ minWidth: 280, padding: "7px 11px", borderRadius: 7, border: "1px solid var(--line)", background: "transparent", color: "inherit" }}
              data-testid="vision-course-filter"
            />
          </div>
          <div className="sd-grid-2">
            {filteredCourseProducts.map((item) => (
              <article key={`${item.repo}-${item.code}`} className="sd-subcard">
                <div className="sd-card-head" style={{ marginBottom: 4 }}>
                  <span className="eyebrow">{item.repo} · {item.code}</span>
                  <span className="sd-badge">{item.limits}</span>
                </div>
                <strong style={{ display: "block", fontSize: 15, marginBottom: 4 }}>{item.name}</strong>
                <p style={{ fontSize: 13, opacity: 0.85, margin: "0 0 10px", lineHeight: 1.55 }}>{item.subtitle}</p>
                <div className="sd-pill-row">
                  <a href={item.pagesUrl} target="_blank" rel="noopener noreferrer" className="sd-action-link">
                    Live Course Desk <ArrowRight size={12} />
                  </a>
                  <a href={item.githubUrl} target="_blank" rel="noopener noreferrer" className="sd-badge">
                    GitHub Repo
                  </a>
                </div>
              </article>
            ))}
          </div>
        </section>
      ) : (
        <>
      {/* Interactive 3-Tier Dependency Flow Canvas */}
      <section className="sd-card" aria-label="Interactive North-Star dependency flow">
        <div className="sd-card-head">
          <div>
            <div className="eyebrow">INTERACTIVE ARCHITECTURE LINEAGE</div>
            <h2 className="sd-h2">Course Foundations → 6 Fundamental Limits → 5 Product North Stars</h2>
          </div>
          <div className="sd-pill-row" role="tablist" aria-label="Select Product North Star">
            {NORTH_STARS.map((ns) => {
              const short = ns.name.split(" — ")[0];
              const isAct = ns.id === active.id;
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
          aria-label="Flow graph connecting fundamental limits to Product North Stars"
        >
          <text x={120} y={22} textAnchor="middle" fontSize="11" fontWeight={700} fill="currentColor" opacity={0.65}>
            FOUNDATIONS ({academyData.repo_count} REPOS)
          </text>
          <text x={460} y={22} textAnchor="middle" fontSize="11" fontWeight={700} fill="currentColor" opacity={0.65}>
            6 FUNDAMENTAL LIMITS
          </text>
          <text x={820} y={22} textAnchor="middle" fontSize="11" fontWeight={700} fill="currentColor" opacity={0.65}>
            5 PRODUCT NORTH STARS (CLICK)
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
          <text x={120} y={136} textAnchor="middle" fontSize="15" fontWeight={700} fill="currentColor">
            {academyData.total_packets} Packets
          </text>
          <text x={120} y={160} textAnchor="middle" fontSize="11.5" fill="currentColor" opacity={0.75}>
            {academyData.repo_count} Course Repos
          </text>
          <text x={120} y={184} textAnchor="middle" fontSize="11.5" fill="currentColor" opacity={0.75}>
            {visionData.total_papers} Paper Findings
          </text>
          <text x={120} y={208} textAnchor="middle" fontSize="11.5" fill="var(--teal)">
            {betResultsData.benchmark_count}/20 Bet Benchmarks
          </text>

          {/* Center 6 Fundamental Limits */}
          {ALL_LIMITS.map((lim, idx) => {
            const y = 44 + idx * 48;
            const isBound = active.binding_limits.includes(lim);
            return (
              <g key={lim}>
                <path
                  d={`M 220 176 C 280 176, 290 ${y + 18}, 345 ${y + 18}`}
                  fill="none"
                  stroke={isBound ? "var(--teal)" : "var(--line)"}
                  strokeWidth={isBound ? 2.5 : 1.2}
                  opacity={isBound ? 0.95 : 0.45}
                />
                <rect
                  x={345}
                  y={y}
                  width={230}
                  height={36}
                  rx={7}
                  fill={isBound ? "rgba(120, 228, 193, 0.14)" : "var(--panel)"}
                  stroke={isBound ? "var(--teal)" : "var(--line)"}
                  strokeWidth={isBound ? 2 : 1.2}
                />
                <text
                  x={460}
                  y={y + 22}
                  textAnchor="middle"
                  fontSize="12"
                  fontWeight={isBound ? 700 : 500}
                  fill="currentColor"
                >
                  {LIMIT_LABELS[lim]}
                </text>
              </g>
            );
          })}

          {/* Right 5 Product North Stars */}
          {NORTH_STARS.map((ns, idx) => {
            const y = 48 + idx * 56;
            const isAct = ns.id === active.id;
            const short = ns.name.split(" — ")[0];
            return (
              <g
                key={ns.id}
                onClick={() => setSelectedId(ns.id)}
                style={{ cursor: "pointer" }}
                role="button"
                tabIndex={0}
              >
                {ns.binding_limits.map((bl) => {
                  const lIdx = ALL_LIMITS.indexOf(bl);
                  if (lIdx < 0) return null;
                  const ly = 44 + lIdx * 48 + 18;
                  return (
                    <path
                      key={`${ns.id}-${bl}`}
                      d={`M 575 ${ly} C 635 ${ly}, 645 ${y + 22}, 695 ${y + 22}`}
                      fill="none"
                      stroke={isAct ? "var(--teal)" : "var(--line)"}
                      strokeWidth={isAct ? 2.6 : 1}
                      opacity={isAct ? 0.95 : 0.3}
                    />
                  );
                })}
                <rect
                  x={695}
                  y={y}
                  width={260}
                  height={44}
                  rx={8}
                  fill={isAct ? "rgba(120, 228, 193, 0.16)" : "var(--panel)"}
                  stroke={isAct ? "var(--teal)" : "var(--line)"}
                  strokeWidth={isAct ? 2.2 : 1.2}
                />
                <text x={825} y={y + 19} textAnchor="middle" fontSize="12.5" fontWeight={700} fill="currentColor">
                  {short}
                </text>
                <text x={825} y={y + 35} textAnchor="middle" fontSize="10.5" fill="currentColor" opacity={0.75}>
                  {ns.counts.papers} papers · {ns.counts.proceed_bets} PROCEED / {ns.counts.watch_bets} WATCH
                </text>
              </g>
            );
          })}
        </svg>
      </section>

      {/* Active North-Star Executive Deck */}
      {active && (
        <section className="sd-card" data-testid="vision-active-deck">
          <div className="sd-card-head">
            <div>
              <div className="eyebrow">
                {active.category.toUpperCase()} · {active.counts.themes} THEMES · {active.counts.trends} TRENDS ·{" "}
                {active.counts.papers} PAPERS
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
                  <strong>North Star (12 Months):</strong> {active.roadmap.north_star_12m}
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
                    {LIMIT_LABELS[l] ?? l}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Live Benchmarked Collision Bets */}
          <div style={{ marginTop: 22 }}>
            <div className="eyebrow">EXECUTABLE ZERO-GPU COLLISION BET BENCHMARKS ({active.bets.length})</div>
            <div className="sd-grid-2">
              {active.bets.map((b) => {
                const res = BET_BY_SLUG[b.slug];
                const isProceed = b.verdict === "PROCEED";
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
            <ConceptIllustration limit={active.binding_limits[0] ?? "information"} />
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
                    {p.lens} · {LIMIT_LABELS[p.fundamental_limit] ?? p.fundamental_limit}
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
