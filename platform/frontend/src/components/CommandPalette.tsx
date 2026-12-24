"use client";

import { REPO_COUNTS } from "../lib/repoCounts";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";
import {
  Anchor,
  Compass,
  CornerDownLeft,
  FileSearch,
  Layers3,
  Radar,
  Scale,
  Search,
  X,
} from "lucide-react";
import { request } from "../lib/api";

type PaletteCategory = "Route" | "Operations" | "Theme" | "Signal" | "Decision";

type PaletteItem = {
  id: string;
  category: PaletteCategory;
  title: string;
  subtitle: string;
  href: string;
  keywords: string;
};

type AtlasThemeSummary = {
  id: string;
  slug?: string;
  repo_id?: string;
  title: string;
  fundamental_limit?: string;
};

type WatchlistRow = Record<string, string | undefined>;

type ExtractionDeskSummary = {
  latest?: {
    id: string;
    created_at?: string;
    evidence?: { origin?: string; scope?: string };
    review?: { action?: string } | null;
  } | null;
  history?: Array<{
    id: string;
    created_at?: string;
    origin?: string;
    scope?: string;
    status?: string;
  }>;
};

import visionData from "../data/vision-map.json";
import academyData from "../data/course-academy.json";

export const ROOFLINEOS_ORIGIN = (
  process.env.NEXT_PUBLIC_ROOFLINEOS_ORIGIN || "http://127.0.0.1:8090"
).replace(/\/+$/, "");

const OPEN_EVENT = "signal-desk:open-command-palette";

const STUDIO_ROUTES: PaletteItem[] = [
  {
    id: "route:/overview",
    category: "Route",
    title: "Overview",
    subtitle: "Studio journey map & system attention summary",
    href: "/overview",
    keywords: "overview home start journey map",
  },
  {
    id: "route:/floor",
    category: "Route",
    title: "Platform Floor (Drawing Set)",
    subtitle: "2.5D architectural floor, 20x5 Breadth x Depth matrix & file-and-line evidence register",
    href: "/floor",
    keywords: "floor drawing set architecture breadth depth matrix evidence register",
  },
  {
    id: "route:/vision",
    category: "Route",
    title: "Visionary OS (5 Product North Stars)",
    subtitle: "Interactive dependency canvas, 20/20 bet benchmarks & signal-desk-ui architecture",
    href: "/vision",
    keywords: "vision visionary north star bets benchmark architecture",
  },
  {
    id: "route:/",
    category: "Route",
    title: "Decision desk",
    subtitle: "Extraction policy review, costs & outcomes",
    href: "/",
    keywords: "decision desk extraction policy review costs",
  },
  {
    id: "route:/landscape",
    category: "Route",
    title: `Frontier Landscape (${REPO_COUNTS.topics} topics · ${REPO_COUNTS.landscapeSubtopics} subtopics)`,
    subtitle: "Structured map of research problems, solution approaches, 3-Lens triangulation & limits",
    href: "/landscape",
    keywords: "landscape taxonomy topics subtopics research problems solutions 3-lens frontier",
  },
  {
    id: "route:/studio",
    category: "Route",
    title: `Signal Desk Studio (${REPO_COUNTS.courseRepos} repos)`,
    subtitle: "277 Why-Ladder MML briefs, 6-limit filter, architecture canvas & slide deck exporter",
    href: "/studio",
    keywords: "studio courses constellation mml why ladder repos architecture deck",
  },
  {
    id: "route:/conference",
    category: "Route",
    title: "Conference · Whitepapers & Conference Decks",
    subtitle: "Whitepapers, keynote slide decks, 2.5D architecture diagrams & 5 Whys breakdowns",
    href: "/conference",
    keywords: "conference whitepaper whitepapers slides deck decks keynote 2.5d 5 whys",
  },
  {
    id: "route:/atlas",
    category: "Route",
    title: "AtlasOS",
    subtitle: "Themes, 3-lens triangulation & watchlist signals",
    href: "/atlas",
    keywords: "atlas themes signals watchlist triangulation",
  },
  {
    id: "route:/courses",
    category: "Route",
    title: "Course library (10 repos · 3-Layer Reader)",
    subtitle: "3-Layer MML reader, Recall-First mastery heatmap & NotebookLM podcast kits",
    href: "/courses",
    keywords: "courses library game theory rl control physics topology mml podcast notebooklm",
  },
  {
    id: "route:/curriculum",
    category: "Route",
    title: "Curriculum · 6-Module Master Course Syllabus",
    subtitle: `6 fundamental limits, ${REPO_COUNTS.courseRepos} course repositories & structured study guide`,
    href: "/curriculum",
    keywords: "curriculum syllabus modules study guide 6 limits courses mastery",
  },
  {
    id: "route:/visionary",
    category: "Route",
    title: "Platform visionary portfolio (16 Products)",
    subtitle: "Cross-course Product North Stars (ForgeOS, VeriLoopOS, WorldOS) & kill criteria",
    href: "/visionary",
    keywords: "visionary products north star forgeos veriloopos worldos portfolio kill criteria",
  },
  {
    id: "route:/papers",
    category: "Route",
    title: "Paper findings & North Stars",
    subtitle: "Papers mapped to 6 fundamental limits, Zero-GPU labs & AgentOS/FabricOS/AtlasOS",
    href: "/papers",
    keywords: "papers findings arxiv vickrey myerson distserve north star limits",
  },
  {
    id: "route:/constellation",
    category: "Route",
    title: "Limit Constellation (4-Column Graph)",
    subtitle: "Interactive causal map: 10 Courses -> 6 Fundamental Limits -> 16 Papers -> 3 North Stars",
    href: "/constellation",
    keywords: "constellation graph map limits courses papers north stars agentos fabricos atlasos",
  },
  {
    id: "route:/playground",
    category: "Route",
    title: "Interactive Zero-GPU Lab Playground",
    subtitle: "6 live simulators with Break-the-Theorem presets (Vickrey, Cartel, Proxy Hacking, MPC, HBM, Kuramoto)",
    href: "/playground",
    keywords: "playground interactive labs simulator vickrey cartel mpc kuramoto attention hbm",
  },
  {
    id: "route:/evidence",
    category: "Route",
    title: "Hardware evidence",
    subtitle: "Hardware evidence bundles & archive verification",
    href: "/evidence",
    keywords: "hardware evidence bundles archive",
  },
  {
    id: "route:/blind",
    category: "Route",
    title: "Blinded review",
    subtitle: "Blinded extraction comparison & reviewer rubric",
    href: "/blind",
    keywords: "blinded review comparison",
  },
  {
    id: "route:/fabric",
    category: "Route",
    title: "FabricOS",
    subtitle: "Workload fabric, Pareto frontier & allocation",
    href: "/fabric",
    keywords: "fabric pareto frontier allocation compute",
  },
  {
    id: "route:/agents",
    category: "Route",
    title: "AgentOS",
    subtitle: "Autonomous agent runs, leases & work queues",
    href: "/agents",
    keywords: "agents agentos runs leases",
  },
  {
    id: "route:/prototypes",
    category: "Route",
    title: "OS prototypes",
    subtitle: "Interactive OS prototype sandboxes & working system demonstrations",
    href: "/prototypes",
    keywords: "prototypes os sandboxes demos system architecture",
  },
  {
    id: "route:/labs",
    category: "Route",
    title: "Phase labs",
    subtitle: "Deterministic verification labs & audit packets",
    href: "/labs",
    keywords: "labs phase verification audit",
  },
  {
    id: "route:/operations",
    category: "Route",
    title: "Operations",
    subtitle: "Worker recovery, leases, publication & KPI rules",
    href: "/operations",
    keywords: "operations ops telemetry recovery",
  },
  ...(visionData.north_stars ?? []).map((ns): PaletteItem => ({
    id: `ns:${ns.id}`,
    category: "Theme",
    title: ns.name,
    subtitle: `${ns.counts.papers} papers · ${ns.counts.proceed_bets} PROCEED / ${ns.counts.watch_bets} WATCH bets`,
    href: "/vision",
    keywords: `north star vision ${ns.id} ${ns.name}`,
  })),
  ...(academyData.repos ?? []).map((r): PaletteItem => ({
    id: `repo:${r.repo}`,
    category: "Theme",
    title: r.repo,
    subtitle: `${r.packets_harvested} validated Why-Ladder & MML packets`,
    href: "/courses",
    keywords: `course repo academy ${r.repo}`,
  })),
];

const OPERATIONS_ANCHORS: PaletteItem[] = [
  {
    id: "ops:agentos-work-queue",
    category: "Operations",
    title: "AgentOS Work Queue",
    subtitle: "Operations #agentos-work-queue",
    href: "/operations#agentos-work-queue",
    keywords: "operations agentos work queue",
  },
  {
    id: "ops:lab-worker-recovery",
    category: "Operations",
    title: "Lab Worker Recovery",
    subtitle: "Operations #lab-worker-recovery",
    href: "/operations#lab-worker-recovery",
    keywords: "operations lab worker recovery",
  },
  {
    id: "ops:lab-audit-packets",
    category: "Operations",
    title: "Lab Audit Packets",
    subtitle: "Operations #lab-audit-packets",
    href: "/operations#lab-audit-packets",
    keywords: "operations lab audit packets",
  },
  {
    id: "ops:expired-leases",
    category: "Operations",
    title: "Expired Leases",
    subtitle: "Operations #expired-leases",
    href: "/operations#expired-leases",
    keywords: "operations expired leases queue",
  },
  {
    id: "ops:publication-flow",
    category: "Operations",
    title: "Publication Flow",
    subtitle: "Operations #publication-flow",
    href: "/operations#publication-flow",
    keywords: "operations publication flow",
  },
  {
    id: "ops:review-ledger-activity",
    category: "Operations",
    title: "Review Ledger Activity",
    subtitle: "Operations #review-ledger-activity",
    href: "/operations#review-ledger-activity",
    keywords: "operations review ledger activity",
  },
  {
    id: "ops:evidence-freshness",
    category: "Operations",
    title: "Evidence Freshness",
    subtitle: "Operations #evidence-freshness",
    href: "/operations#evidence-freshness",
    keywords: "operations evidence freshness",
  },
  {
    id: "ops:local-kpi-rules",
    category: "Operations",
    title: "Local KPI Rules",
    subtitle: "Operations #local-kpi-rules",
    href: "/operations#local-kpi-rules",
    keywords: "operations local kpi rules outcomes",
  },
  {
    id: "ops:snapshot-notes",
    category: "Operations",
    title: "Snapshot Notes",
    subtitle: "Operations #snapshot-notes",
    href: "/operations#snapshot-notes",
    keywords: "operations snapshot notes",
  },
];

function CategoryIcon({ category }: { category: PaletteCategory }) {
  switch (category) {
    case "Route":
      return <Compass size={15} />;
    case "Operations":
      return <Anchor size={15} />;
    case "Theme":
      return <Layers3 size={15} />;
    case "Signal":
      return <Radar size={15} />;
    case "Decision":
      return <Scale size={15} />;
  }
}

export default function CommandPalette() {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [activeIndex, setActiveIndex] = useState(0);
  const [dynamicItems, setDynamicItems] = useState<PaletteItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadedOnce, setLoadedOnce] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setOpen((prev) => !prev);
      } else if (event.key === "Escape") {
        setOpen(false);
      }
    };
    const onOpenEvent = () => setOpen(true);

    window.addEventListener("keydown", onKeyDown);
    window.addEventListener(OPEN_EVENT, onOpenEvent);
    return () => {
      window.removeEventListener("keydown", onKeyDown);
      window.removeEventListener(OPEN_EVENT, onOpenEvent);
    };
  }, []);

  useEffect(() => {
    if (!open) return;
    setQuery("");
    setActiveIndex(0);
    const frame = requestAnimationFrame(() => {
      inputRef.current?.focus();
    });
    return () => cancelAnimationFrame(frame);
  }, [open]);

  useEffect(() => {
    if (!open || loadedOnce) return;
    const controller = new AbortController();
    setLoading(true);

    Promise.allSettled([
      request<AtlasThemeSummary[]>("/atlas/themes", "GET", undefined, controller.signal),
      request<WatchlistRow[]>("/atlas/watchlist", "GET", undefined, controller.signal),
      request<ExtractionDeskSummary>("/decisions/extraction", "GET", undefined, controller.signal),
    ])
      .then(([themesRes, watchlistRes, decisionsRes]) => {
        if (controller.signal.aborted) return;
        const collected: PaletteItem[] = [];

        if (themesRes.status === "fulfilled" && Array.isArray(themesRes.value)) {
          for (const theme of themesRes.value) {
            collected.push({
              id: `theme:${theme.id}`,
              category: "Theme",
              title: theme.title || theme.slug || theme.id,
              subtitle: [theme.repo_id, theme.fundamental_limit].filter(Boolean).join(" · ") || "AtlasOS theme",
              href: `/atlas?theme=${encodeURIComponent(theme.id)}`,
              keywords: `theme ${theme.id} ${theme.slug ?? ""} ${theme.repo_id ?? ""} ${theme.fundamental_limit ?? ""}`,
            });
          }
        }

        if (watchlistRes.status === "fulfilled" && Array.isArray(watchlistRes.value)) {
          for (const signal of watchlistRes.value) {
            const id = signal.id || signal.signal_id || "";
            const title = signal.title || signal.name || signal.metric || id || "Watchlist signal";
            collected.push({
              id: `signal:${id || title}`,
              category: "Signal",
              title,
              subtitle: [signal.status, signal.repo_id, signal.unit].filter(Boolean).join(" · ") || "Watchlist signal",
              href: "/atlas#watchlist",
              keywords: `signal watchlist ${id} ${title} ${signal.status ?? ""} ${signal.repo_id ?? ""}`,
            });
          }
        }

        if (decisionsRes.status === "fulfilled" && decisionsRes.value) {
          const seenRunIds = new Set<string>();
          const desk = decisionsRes.value;
          if (desk.latest?.id) {
            seenRunIds.add(desk.latest.id);
            collected.push({
              id: `decision:${desk.latest.id}`,
              category: "Decision",
              title: `Run ${desk.latest.id}`,
              subtitle: [
                "Latest",
                desk.latest.evidence?.origin,
                desk.latest.evidence?.scope,
                desk.latest.review?.action,
              ]
                .filter(Boolean)
                .join(" · "),
              href: `/?run=${encodeURIComponent(desk.latest.id)}`,
              keywords: `decision run ${desk.latest.id} ${desk.latest.evidence?.origin ?? ""} ${desk.latest.evidence?.scope ?? ""}`,
            });
          }
          if (Array.isArray(desk.history)) {
            for (const run of desk.history) {
              if (!run.id || seenRunIds.has(run.id)) continue;
              seenRunIds.add(run.id);
              collected.push({
                id: `decision:${run.id}`,
                category: "Decision",
                title: `Run ${run.id}`,
                subtitle: [run.status, run.origin, run.scope].filter(Boolean).join(" · ") || "Decision run",
                href: `/?run=${encodeURIComponent(run.id)}`,
                keywords: `decision run ${run.id} ${run.status ?? ""} ${run.origin ?? ""} ${run.scope ?? ""}`,
              });
            }
          }
        }

        setDynamicItems(collected);
        setLoadedOnce(true);
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
  }, [open, loadedOnce]);

  const allItems = useMemo(
    () => [...STUDIO_ROUTES, ...OPERATIONS_ANCHORS, ...dynamicItems],
    [dynamicItems],
  );

  const filteredItems = useMemo(() => {
    const terms = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (terms.length === 0) return allItems.slice(0, 40);
    return allItems
      .filter((item) => {
        const haystack = `${item.category} ${item.title} ${item.subtitle} ${item.keywords}`.toLowerCase();
        return terms.every((term) => haystack.includes(term));
      })
      .slice(0, 40);
  }, [allItems, query]);

  useEffect(() => {
    setActiveIndex(0);
  }, [query]);

  useEffect(() => {
    if (!open || !listRef.current) return;
    const activeEl = listRef.current.querySelector<HTMLElement>('[aria-selected="true"]');
    activeEl?.scrollIntoView({ block: "nearest" });
  }, [activeIndex, open, filteredItems.length]);

  if (!open) return null;

  const selectItem = (item: PaletteItem) => {
    setOpen(false);
    router.push(item.href);
  };

  return (
    <div
      className="cmdk-backdrop"
      onClick={(event) => {
        if (event.target === event.currentTarget) setOpen(false);
      }}
    >
      <div
        className="cmdk-dialog"
        role="dialog"
        aria-modal="true"
        aria-label="Command palette"
      >
        <div className="cmdk-input-row">
          <Search size={17} className="cmdk-search-icon" />
          <input
            ref={inputRef}
            type="text"
            className="cmdk-input"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "ArrowDown") {
                event.preventDefault();
                setActiveIndex((prev) =>
                  filteredItems.length === 0 ? 0 : (prev + 1) % filteredItems.length,
                );
              } else if (event.key === "ArrowUp") {
                event.preventDefault();
                setActiveIndex((prev) =>
                  filteredItems.length === 0
                    ? 0
                    : (prev - 1 + filteredItems.length) % filteredItems.length,
                );
              } else if (event.key === "Enter") {
                const chosen = filteredItems[activeIndex];
                if (chosen) {
                  event.preventDefault();
                  selectItem(chosen);
                }
              }
            }}
            placeholder="Jump to route, Operations section, theme, signal, or decision run…"
            aria-label="Search routes, sections, themes, signals, and decision runs"
            aria-controls="cmdk-results"
            aria-activedescendant={filteredItems[activeIndex]?.id}
          />
          <button
            type="button"
            className="cmdk-close"
            onClick={() => setOpen(false)}
            aria-label="Close command palette"
          >
            <X size={16} />
          </button>
        </div>

        <div
          id="cmdk-results"
          ref={listRef}
          className="cmdk-list"
          role="listbox"
          aria-label="Command palette results"
        >
          {loading && (
            <div className="cmdk-status">Loading Atlas themes, signals &amp; decision runs…</div>
          )}
          {filteredItems.length === 0 ? (
            <div className="cmdk-empty">
              <FileSearch size={18} />
              <span>No matching routes, anchors, themes, signals, or runs.</span>
            </div>
          ) : (
            filteredItems.map((item, idx) => {
              const selected = idx === activeIndex;
              return (
                <button
                  key={item.id}
                  id={item.id}
                  type="button"
                  role="option"
                  aria-selected={selected}
                  className={`cmdk-item${selected ? " cmdk-item-active" : ""}`}
                  onMouseEnter={() => setActiveIndex(idx)}
                  onClick={() => selectItem(item)}
                >
                  <span className="cmdk-item-icon">
                    <CategoryIcon category={item.category} />
                  </span>
                  <span className="cmdk-item-text">
                    <span className="cmdk-item-title">{item.title}</span>
                    <span className="cmdk-item-subtitle">{item.subtitle}</span>
                  </span>
                  <span className="cmdk-item-tag">{item.category}</span>
                </button>
              );
            })
          )}
        </div>

        <footer className="cmdk-footer">
          <span>
            <kbd>↑</kbd> <kbd>↓</kbd> navigate
          </span>
          <span>
            <kbd>
              <CornerDownLeft size={11} />
            </kbd>{" "}
            open
          </span>
          <span>
            <kbd>Esc</kbd> close
          </span>
        </footer>
      </div>
    </div>
  );
}
