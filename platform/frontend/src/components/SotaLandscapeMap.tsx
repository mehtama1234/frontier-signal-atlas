"use client";

import { useMemo, useState } from "react";
import { Layers3, Search, ShieldAlert, CheckCircle2 } from "lucide-react";
import sotaData from "../data/sota-taxonomy.json";
import ConceptIllustration from "./ConceptIllustration";

interface SotaSubtopic {
  slug: string;
  title: string;
  maturity: string;
  fundamental_limit: string;
  research_problem: string;
  plain_answer: string;
  what_changed: string;
  solution_academia: string;
  solution_lab: string;
  solution_industry: string;
  open_gap: string;
  disproof_test: string;
  source_repo: string;
  source_sha256: string;
}

interface SotaTheme {
  id: string;
  title: string;
  plain_question: string;
  subtopics: SotaSubtopic[];
}

const THEMES = (sotaData.themes ?? []) as SotaTheme[];

const LIMIT_LABELS: Record<string, string> = {
  all: "All 6 Limits",
  information: "Information",
  waiting_or_movement: "Waiting / Movement",
  feedback_or_delay: "Feedback / Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive / Proxy Gap",
};

const MATURITIES = ["all", "emerging", "inflecting", "deploying", "bottlenecked"] as const;

export default function SotaLandscapeMap() {
  const [selectedThemeId, setSelectedThemeId] = useState<string>("all");
  const [limitFilter, setLimitFilter] = useState<string>("all");
  const [maturityFilter, setMaturityFilter] = useState<string>("all");
  const [query, setQuery] = useState<string>("");

  const filteredThemes = useMemo(() => {
    const q = query.trim().toLowerCase();
    return THEMES.filter((th) => selectedThemeId === "all" || th.id === selectedThemeId)
      .map((th) => ({
        ...th,
        subtopics: th.subtopics.filter((s) => {
          if (limitFilter !== "all" && s.fundamental_limit !== limitFilter) return false;
          if (maturityFilter !== "all" && s.maturity !== maturityFilter) return false;
          if (!q) return true;
          return [
            th.title,
            s.title,
            s.research_problem,
            s.plain_answer,
            s.solution_academia,
            s.solution_lab,
            s.solution_industry,
            s.open_gap,
            s.source_repo,
          ]
            .join(" ")
            .toLowerCase()
            .includes(q);
        }),
      }))
      .filter((th) => th.subtopics.length > 0);
  }, [selectedThemeId, limitFilter, maturityFilter, query]);

  const totalShown = useMemo(
    () => filteredThemes.reduce((acc, th) => acc + th.subtopics.length, 0),
    [filteredThemes],
  );

  const activeLimitForIllust =
    limitFilter !== "all"
      ? limitFilter
      : filteredThemes[0]?.subtopics[0]?.fundamental_limit ?? "information";

  return (
    <div className="sd-page-stack" data-testid="sota-landscape-map">
      <section className="sd-card">
        <div className="sd-card-head">
          <div>
            <div className="eyebrow">
              COMPLETE FRONTIER TAXONOMY · {sotaData.theme_count} TOPICS · {sotaData.subtopic_count} SUBTOPICS
            </div>
            <h2 className="sd-h2">Topics, Subtopics, Research Problems &amp; 3-Lens Solution Approaches</h2>
          </div>
          <span className="sd-badge" data-testid="sota-shown-count">
            {totalShown} / {sotaData.subtopic_count} subtopics shown
          </span>
        </div>

        <div className="sd-filter-bar" style={{ marginBottom: 10 }}>
          <label className="sd-search-box">
            <Search size={15} />
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search topics, research problems, solution approaches, or repos..."
              data-testid="sota-search-input"
            />
          </label>
          <select
            value={selectedThemeId}
            onChange={(e) => setSelectedThemeId(e.target.value)}
            aria-label="Filter by topic"
            className="sd-select"
            data-testid="sota-theme-select"
          >
            <option value="all">All {THEMES.length} Topics ({sotaData.subtopic_count} subtopics)</option>
            {THEMES.map((th, i) => (
              <option key={th.id} value={th.id}>
                {i + 1}. {th.title} ({th.subtopics.length})
              </option>
            ))}
          </select>
        </div>

        <div className="sd-pill-row" style={{ marginBottom: 8 }}>
          {Object.entries(LIMIT_LABELS).map(([k, label]) => (
            <button
              key={k}
              type="button"
              className={`sd-pill ${limitFilter === k ? "active" : ""}`}
              onClick={() => setLimitFilter(k)}
            >
              {label}
            </button>
          ))}
        </div>

        <div className="sd-pill-row">
          <span className="eyebrow" style={{ marginRight: 4 }}>MATURITY:</span>
          {MATURITIES.map((m) => (
            <button
              key={m}
              type="button"
              className={`sd-pill ${maturityFilter === m ? "active" : ""}`}
              onClick={() => setMaturityFilter(m)}
            >
              {m === "all" ? "All stages" : m}
            </button>
          ))}
        </div>

        <div style={{ marginTop: 14 }}>
          <ConceptIllustration limit={activeLimitForIllust} />
        </div>
      </section>

      {filteredThemes.map((th) => (
        <section key={th.id} className="sd-card" data-testid={`sota-theme-${th.id}`}>
          <div className="sd-card-head">
            <div>
              <div className="eyebrow">
                <Layers3 size={12} style={{ display: "inline", marginRight: 4 }} />
                TOPIC · {th.subtopics.length} SUBTOPICS
              </div>
              <h3 className="sd-h2">{th.title}</h3>
              <p className="sd-lede" style={{ margin: "2px 0 0" }}>{th.plain_question}</p>
            </div>
          </div>

          <div style={{ display: "grid", gap: 14 }}>
            {th.subtopics.map((s) => (
              <article key={s.slug} className="sd-subcard" data-testid={`sota-subtopic-${s.slug}`}>
                <div className="sd-card-head" style={{ marginBottom: 6 }}>
                  <strong style={{ fontSize: 15.5, fontFamily: "Georgia, serif" }}>{s.title}</strong>
                  <div className="sd-pill-row">
                    <span className="sd-badge">{LIMIT_LABELS[s.fundamental_limit] ?? s.fundamental_limit}</span>
                    <span className={`sd-verdict ${s.maturity === "bottlenecked" ? "watch" : "proceed"}`}>
                      {s.maturity}
                    </span>
                    <span className="sd-badge">
                      <code>{s.source_repo}</code> · <code>sha256:{s.source_sha256}</code>
                    </span>
                  </div>
                </div>

                <p style={{ fontSize: 14, margin: "4px 0 6px", lineHeight: 1.6 }}>
                  <strong>Research problem:</strong> {s.research_problem}
                </p>
                <p style={{ fontSize: 13.5, opacity: 0.9, margin: "0 0 10px", lineHeight: 1.6 }}>
                  <strong>Plain-language answer:</strong> {s.plain_answer}
                </p>

                <div className="sd-grid-3" style={{ marginBottom: 10 }}>
                  <div className="sd-subcard" style={{ padding: 10 }}>
                    <div className="eyebrow">ACADEMIA APPROACH</div>
                    <p style={{ fontSize: 12.5, margin: "4px 0 0", lineHeight: 1.55 }}>{s.solution_academia}</p>
                  </div>
                  <div className="sd-subcard" style={{ padding: 10 }}>
                    <div className="eyebrow">INDUSTRIAL LAB APPROACH</div>
                    <p style={{ fontSize: 12.5, margin: "4px 0 0", lineHeight: 1.55 }}>{s.solution_lab}</p>
                  </div>
                  <div className="sd-subcard" style={{ padding: 10 }}>
                    <div className="eyebrow">INDUSTRY REALITY</div>
                    <p style={{ fontSize: 12.5, margin: "4px 0 0", lineHeight: 1.55 }}>{s.solution_industry}</p>
                  </div>
                </div>

                <div className="sd-grid-2">
                  <div className="sd-kill-box" style={{ marginTop: 0 }}>
                    <ShieldAlert size={14} style={{ flexShrink: 0, marginTop: 2 }} />
                    <span>
                      <strong>Open gap:</strong> {s.open_gap}
                    </span>
                  </div>
                  <div
                    className="sd-subcard"
                    style={{ padding: "8px 10px", fontSize: 12, display: "flex", gap: 6, alignItems: "flex-start" }}
                  >
                    <CheckCircle2 size={14} color="var(--teal)" style={{ flexShrink: 0, marginTop: 2 }} />
                    <span>
                      <strong>Disproof test:</strong> {s.disproof_test}
                    </span>
                  </div>
                </div>
              </article>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
