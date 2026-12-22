import { useEffect, useMemo, useState } from "react";
import { BookOpen, Compass, Flame, FlaskConical, Grid, Search } from "lucide-react";
import { ClaimKey, ClaimMark, FigureRow, StateBanner } from "./sd-ui/finance";
import type { Figure } from "./sd-ui/finance";
import { CommandPalette } from "./components/CommandPalette";
import { ConceptReader } from "./components/ConceptReader";
import { LabExplorer } from "./components/LabExplorer";
import { LimitHeatmap } from "./components/LimitHeatmap";
import { PracticeStudio } from "./components/PracticeStudio";
import { FUNDAMENTAL_LIMITS } from "./types";
import type {
  FleetCatalog,
  FundamentalLimit,
  MasteryGrade,
  StudioTab,
  StudioTheme,
} from "./types";

const THEME_STORAGE = "signal-desk-os.theme.v1";
const MASTERY_STORAGE = "signal-desk-os.mastery.v1";

const LIMIT_COLORS: Record<FundamentalLimit, string> = {
  information: "#c25934",
  waiting_or_movement: "#3b82f6",
  feedback_or_delay: "#d97706",
  sample_support: "#10b981",
  boundary_constraint: "#8b5cf6",
  incentive_or_proxy_gap: "#ec4899",
};

export function App() {
  const [catalog, setCatalog] = useState<FleetCatalog | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [tab, setTab] = useState<StudioTab>("atlas");
  const [theme, setTheme] = useState<StudioTheme>("research-dark");
  const [categoryFilter, setCategoryFilter] = useState<string>("all");
  const [selectedRepo, setSelectedRepo] = useState<string>("all");
  const [selectedLimit, setSelectedLimit] = useState<FundamentalLimit | "all">("all");
  const [selectedUid, setSelectedUid] = useState<string | null>(null);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [mastery, setMastery] = useState<Record<string, MasteryGrade>>({});

  useEffect(() => {
    try {
      const savedTheme = localStorage.getItem(THEME_STORAGE) as StudioTheme | null;
      if (savedTheme === "research-dark" || savedTheme === "research" || savedTheme === "pitch") {
        setTheme(savedTheme);
      }
      const savedMastery = localStorage.getItem(MASTERY_STORAGE);
      if (savedMastery) {
        setMastery(JSON.parse(savedMastery));
      }
    } catch {
      // Ignore storage failures in restricted contexts
    }
  }, []);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem(THEME_STORAGE, theme);
    } catch {
      // Ignore
    }
  }, [theme]);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((v) => !v);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  useEffect(() => {
    let cancelled = false;
    fetch("./fleet-catalog.json", { cache: "no-store" })
      .then((res) => {
        if (!res.ok) throw new Error(`Catalog fetch failed (${res.status})`);
        return res.json() as Promise<FleetCatalog>;
      })
      .then((data) => {
        if (!cancelled) setCatalog(data);
      })
      .catch((err) => {
        if (!cancelled) {
          setLoadError(err instanceof Error ? err.message : "Failed to load fleet catalog.");
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const categories = useMemo(() => {
    if (!catalog) return [];
    return Array.from(new Set(catalog.repos.map((r) => r.category))).sort();
  }, [catalog]);

  const visibleRepos = useMemo(() => {
    if (!catalog) return [];
    return catalog.repos.filter(
      (r) => categoryFilter === "all" || r.category === categoryFilter,
    );
  }, [catalog, categoryFilter]);

  function handleGrade(uid: string, grade: MasteryGrade) {
    setMastery((prev) => {
      const next = { ...prev, [uid]: grade };
      try {
        localStorage.setItem(MASTERY_STORAGE, JSON.stringify(next));
      } catch {
        // Ignore
      }
      return next;
    });
  }

  function openRepoInReader(slug: string) {
    setSelectedRepo(slug);
    setSelectedLimit("all");
    setSelectedUid(null);
    setTab("reader");
  }

  function openConceptInReader(uid: string) {
    const hit = catalog?.concepts.find((c) => c.uid === uid);
    if (hit) {
      setSelectedRepo("all");
      setSelectedLimit("all");
      setSelectedUid(hit.uid);
      setTab("reader");
    }
  }

  const figures: Figure[] = catalog
    ? [
        { label: "Course & research repos", value: String(catalog.summary.repos) },
        { label: "MML & Why-Ladder briefs", value: String(catalog.summary.concepts) },
        { label: "3-Lens frontier trends", value: String(catalog.summary.trends) },
        { label: "Zero-GPU verified labs", value: String(catalog.summary.labs) },
        { label: "Deep surveys", value: String(catalog.summary.surveys) },
        {
          label: "Awaiting meaning review",
          value: String(catalog.summary.draft_concepts),
          hold: catalog.summary.draft_concepts > 0,
        },
      ]
    : [];

  return (
    <div className="sd-os-shell">
      <header className="sd-os-topbar">
        <div className="sd-os-brand">
          <span className="sd-os-brand__mark" aria-hidden="true">
            SD
          </span>
          <div>
            <p className="sd-os-brand__title">Signal-Desk Learning &amp; Research OS</p>
            <p className="sd-os-brand__sub">
              @mehtama1234/signal-desk-ui@0.4.0 · 5-Rung Why-Ladder · 3-Layer MML
            </p>
          </div>
        </div>

        <div className="sd-os-controls">
          <button
            type="button"
            className="sd-os-cmdbtn"
            aria-label="Command palette"
            onClick={() => setPaletteOpen(true)}
          >
            <Search size={15} aria-hidden="true" />
            <span>
              {catalog
                ? `Search ${catalog.summary.repos} courses & ${catalog.summary.concepts} briefs`
                : "Search courses & briefs"}
            </span>
            <kbd>⌘K</kbd>
          </button>

          <div className="sd-os-themes" role="group" aria-label="Color theme">
            <button
              type="button"
              aria-pressed={theme === "research-dark"}
              onClick={() => setTheme("research-dark")}
            >
              Dark
            </button>
            <button
              type="button"
              aria-pressed={theme === "research"}
              onClick={() => setTheme("research")}
            >
              Paper
            </button>
            <button
              type="button"
              aria-pressed={theme === "pitch"}
              onClick={() => setTheme("pitch")}
            >
              Pitch
            </button>
          </div>

          <a href="../s2s/index.html" className="sd-os-pill" style={{ textDecoration: "none" }}>
            S2S Drawing Set
          </a>
          <a href="../index.html" className="sd-os-pill" style={{ textDecoration: "none" }}>
            ← Atlas Home
          </a>
        </div>
      </header>

      <nav className="sd-os-nav" aria-label="Studio workspaces">
        <button
          type="button"
          aria-current={tab === "atlas" ? "page" : undefined}
          onClick={() => setTab("atlas")}
        >
          <Compass size={15} aria-hidden="true" />
          <span>Course Atlas</span>
          {catalog && <span className="sd-os-nav__count">{catalog.summary.repos}</span>}
        </button>
        <button
          type="button"
          aria-current={tab === "heatmap" ? "page" : undefined}
          onClick={() => setTab("heatmap")}
        >
          <Grid size={15} aria-hidden="true" />
          <span>6-Limits Heatmap</span>
          <span className="sd-os-nav__count">6</span>
        </button>
        <button
          type="button"
          aria-current={tab === "reader" ? "page" : undefined}
          onClick={() => setTab("reader")}
        >
          <BookOpen size={15} aria-hidden="true" />
          <span>MML &amp; Why-Ladder Reader</span>
          {catalog && <span className="sd-os-nav__count">{catalog.summary.concepts}</span>}
        </button>
        <button
          type="button"
          aria-current={tab === "practice" ? "page" : undefined}
          onClick={() => setTab("practice")}
        >
          <Flame size={15} aria-hidden="true" />
          <span>Transfer Practice</span>
          <span className="sd-os-nav__count">{Object.keys(mastery).length}</span>
        </button>
        <button
          type="button"
          aria-current={tab === "labs" ? "page" : undefined}
          onClick={() => setTab("labs")}
        >
          <FlaskConical size={15} aria-hidden="true" />
          <span>Zero-GPU Labs</span>
          {catalog && <span className="sd-os-nav__count">{catalog.summary.labs}</span>}
        </button>
      </nav>

      <main className="sd-os-main">
        {loadError && (
          <section className="sd-os-panel" role="alert">
            <h1 className="sd-os-h1">Catalog unavailable</h1>
            <p className="sd-os-muted">{loadError}</p>
          </section>
        )}

        {!catalog && !loadError && (
          <section className="sd-os-panel" aria-busy="true">
            <h1 className="sd-os-h1">Loading Signal-Desk Fleet Catalog…</h1>
            <p className="sd-os-muted">
              Reading SHA-256-pinned MML packets, Why-Ladder briefs, and Zero-GPU lab results.
            </p>
          </section>
        )}

        {catalog && tab === "atlas" && (
          <>
            <section className="sd-os-panel sd-os-panel--accent">
              <div className="sd-os-head">
                <div>
                  <p className="sd-os-eyebrow">
                    Unified First-Principles Fleet · Compiled {catalog.generated_at.slice(0, 10)}
                  </p>
                  <h1 className="sd-os-h1">
                    One interactive studio for all {catalog.summary.repos} courses &amp; research projects
                  </h1>
                </div>
                <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
                  <ClaimMark claim="OBSERVED">SHA-256 pinned sources</ClaimMark>
                  <ClaimMark claim="ABSTAINED">Human meaning review gate</ClaimMark>
                </div>
              </div>

              <FigureRow figures={figures} />

              <StateBanner
                label="Evidence & review boundary"
                meaning="Every draft packet stays claims_allowed: false until human Meaning Review."
                head="Zero invented claims — every brief is pinned to inspected local files"
                line="Explore any course below to step through Layer 1 (Everyday Words), Layer 2 (Analogy & Transfer Puzzle), Layer 3 (Formal Terms & Source SHA-256), and deterministic Zero-GPU lab metrics."
                tone="calm"
                action={{
                  label: "Open 6-Limits Heatmap",
                  onClick: () => setTab("heatmap"),
                }}
              />
            </section>

            <section className="sd-os-panel">
              <div className="sd-os-head">
                <h2 className="sd-os-h2">Browse by discipline</h2>
                <div className="sd-os-filters">
                  <button
                    type="button"
                    className="sd-os-pill"
                    aria-pressed={categoryFilter === "all"}
                    onClick={() => setCategoryFilter("all")}
                  >
                    All ({catalog.repos.length})
                  </button>
                  {categories.map((cat) => (
                    <button
                      key={cat}
                      type="button"
                      className="sd-os-pill"
                      aria-pressed={categoryFilter === cat}
                      onClick={() => setCategoryFilter(cat)}
                    >
                      {cat}
                    </button>
                  ))}
                </div>
              </div>

              <div className="sd-os-grid">
                {visibleRepos.map((repo) => {
                  const total = Math.max(1, repo.concept_count);
                  return (
                    <button
                      key={repo.slug}
                      type="button"
                      className="sd-os-course-card"
                      onClick={() => openRepoInReader(repo.slug)}
                    >
                      <div className="sd-os-course-card__top">
                        <span className="sd-os-eyebrow">{repo.category}</span>
                        <span className="sd-os-code">{repo.concept_count} briefs</span>
                      </div>
                      <h3 className="sd-os-course-card__title">{repo.title}</h3>
                      <div className="sd-os-course-card__stats">
                        <span>{repo.lab_count} labs</span>
                        <span>·</span>
                        <span>{repo.survey_count} surveys</span>
                        {repo.trend_count > 0 && (
                          <>
                            <span>·</span>
                            <span>{repo.trend_count} 3-lens trends</span>
                          </>
                        )}
                      </div>
                      <div
                        className="sd-os-minibar"
                        title="Distribution across the 6 fundamental limits"
                        aria-hidden="true"
                      >
                        {FUNDAMENTAL_LIMITS.map((l) => {
                          const n = repo.limits[l.id] || 0;
                          if (!n) return null;
                          return (
                            <div
                              key={l.id}
                              style={{
                                width: `${(n / total) * 100}%`,
                                background: LIMIT_COLORS[l.id],
                              }}
                            />
                          );
                        })}
                      </div>
                    </button>
                  );
                })}
              </div>
            </section>

            <ClaimKey
              title="Signal Desk evidence claim grammar"
              note="All course briefs, Zero-GPU labs, and 3-Lens trends use Signal Desk's six explicit evidence states."
            />
          </>
        )}

        {catalog && tab === "heatmap" && (
          <LimitHeatmap
            repos={catalog.repos}
            limitTotals={catalog.summary.limit_totals}
            selectedLimit={selectedLimit}
            onSelectCell={(repoSlug, lim) => {
              setSelectedRepo(repoSlug);
              setSelectedLimit(lim);
              setSelectedUid(null);
              setTab("reader");
            }}
          />
        )}

        {catalog && tab === "reader" && (
          <ConceptReader
            concepts={catalog.concepts}
            repos={catalog.repos}
            selectedRepo={selectedRepo}
            selectedLimit={selectedLimit}
            selectedUid={selectedUid}
            onSelectRepo={setSelectedRepo}
            onSelectLimit={setSelectedLimit}
            onSelectConcept={setSelectedUid}
            onPracticeConcept={(uid) => {
              setSelectedUid(uid);
              setTab("practice");
            }}
          />
        )}

        {catalog && tab === "practice" && (
          <PracticeStudio
            concepts={catalog.concepts}
            initialUid={selectedUid}
            mastery={mastery}
            onGrade={handleGrade}
            onOpenReader={openConceptInReader}
          />
        )}

        {catalog && tab === "labs" && (
          <LabExplorer
            labs={catalog.labs}
            selectedRepo={selectedRepo}
            onClearRepo={() => setSelectedRepo("all")}
          />
        )}
      </main>

      {catalog && (
        <CommandPalette
          open={paletteOpen}
          onClose={() => setPaletteOpen(false)}
          repos={catalog.repos}
          concepts={catalog.concepts}
          onPickRepo={openRepoInReader}
          onPickConcept={openConceptInReader}
        />
      )}
    </div>
  );
}
