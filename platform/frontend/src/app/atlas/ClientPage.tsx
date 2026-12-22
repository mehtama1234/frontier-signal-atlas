"use client";
import { useEffect, useState } from "react";
import { useData, colors, limits, words } from "../../lib/api";
import { AtlasFeedbackQueue } from "../../components/atlas/AtlasFeedbackQueue";
import {
  AtlasDetailDrawer,
  AtlasMeaningReviewPanel,
} from "../../components/atlas/AtlasMeaningReview";
import { AtlasRecordGrid } from "../../components/atlas/AtlasRecordGrid";
import { AtlasWatchlistEvaluator } from "../../components/atlas/AtlasWatchlistEvaluator";
import {
  ATLAS_VIEW_LABELS,
  ATLAS_VIEWS,
  buildAtlasFilterUrl,
  buildAtlasViewUrl,
  getUniqueRepositories,
  parseAtlasLocationParams,
  type AtlasView,
  type Row,
  type Theme,
} from "../../components/atlas/atlasHelpers";

export default function Atlas() {
  const [tab, setTab] = useState<AtlasView>("themes"),
    [repo, R] = useState(""),
    [limit, L] = useState(""),
    [q, Q] = useState(""),
    [open, O] = useState(""),
    [edited, E] = useState<Record<string, string>>({}),
    [err, F] = useState(""),
    [watchlistOverride, setWatchlistOverride] = useState<Row[] | null>(null),
    [evalSignalId, setEvalSignalId] = useState(""),
    [selectedProposalId, setSelectedProposalId] = useState(""),
    [linkedObservationId, setLinkedObservationId] = useState(""),
    [reviewThemeId, setReviewThemeId] = useState("");

  const all = useData<Theme[]>("/atlas/themes"),
    theme = useData<Theme[]>(
      "/atlas/themes?" + new URLSearchParams({ repo_id: repo, limit, q }),
    ),
    rows = useData<Row[]>(
      "/atlas/" +
        (tab === "themes" ? "papers" : tab === "feedback" ? "watchlist" : tab) +
        (tab === "papers"
          ? "?" + new URLSearchParams({ repo_id: repo, limit })
          : ""),
    );

  function syncAtlasLocation() {
    const parsed = parseAtlasLocationParams(window.location.search);
    setTab(parsed.tab);
    setLinkedObservationId(parsed.linkedObservationId);
    setSelectedProposalId(parsed.selectedProposalId);
    setEvalSignalId(parsed.evalSignalId);
    setReviewThemeId(parsed.reviewThemeId);
    R(parsed.repo);
    L(parsed.limit);
    Q(parsed.q);
  }

  useEffect(() => {
    syncAtlasLocation();
    window.addEventListener("popstate", syncAtlasLocation);
    return () => window.removeEventListener("popstate", syncAtlasLocation);
  }, []);

  function navigateAtlasView(view: AtlasView) {
    const nextUrl = buildAtlasViewUrl(window.location.href, view);
    window.history.pushState({}, "", nextUrl);
    setTab(view);
    setLinkedObservationId("");
    setSelectedProposalId("");
    setEvalSignalId("");
    setReviewThemeId("");
  }

  function updateAtlasFilter(name: "repo" | "limit" | "q", value: string, replace = false) {
    const nextUrl = buildAtlasFilterUrl(window.location.href, name, value);
    window.history[replace ? "replaceState" : "pushState"]({}, "", nextUrl);
    if (name === "repo") R(value);
    if (name === "limit") L(value);
    if (name === "q") Q(value);
    setLinkedObservationId("");
    setSelectedProposalId("");
    setEvalSignalId("");
    setReviewThemeId("");
  }

  const displayRows =
    tab === "watchlist" && watchlistOverride ? watchlistOverride : rows.data;

  return (
    <>
      <div className="eyebrow">AtlasOS</div>
      <h1>Evidence radar</h1>
      <p className="intro">
        Inspect source-pinned findings, competing explanations and falsifiable
        thresholds.
      </p>
      <div className="tabs">
        {ATLAS_VIEWS.map((v) => (
          <button
            className={v === tab ? "sel" : ""}
            aria-pressed={tab === v}
            onClick={() => navigateAtlasView(v)}
            key={v}
          >
            {ATLAS_VIEW_LABELS[v]}
          </button>
        ))}
      </div>
      {["themes", "papers"].includes(tab) && (
        <section className="panel">
          <div className="row">
            <select
              aria-label="Repository"
              value={repo}
              onChange={(e) => updateAtlasFilter("repo", e.target.value)}
            >
              <option value="">All repositories</option>
              {getUniqueRepositories(all.data).map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
            {all.error && (
              <div className="error request-error" role="alert">
                <span>Repository filters unavailable: {all.error}</span>
                <button type="button" onClick={all.retry}>
                  Retry repository filters
                </button>
              </div>
            )}
            {tab === "themes" && (
              <input
                aria-label="Search themes"
                placeholder="Find a theme…"
                value={q}
                onChange={(e) => updateAtlasFilter("q", e.target.value, true)}
              />
            )}
          </div>
          <div className="pills">
            {limits.map((v, i) => (
              <button
                key={v}
                style={{
                  color: colors[i],
                  borderColor: limit === v ? colors[i] : undefined,
                }}
                aria-pressed={v === limit}
                onClick={() => updateAtlasFilter("limit", v === limit ? "" : v)}
              >
                {words(v)}
              </button>
            ))}
          </div>
        </section>
      )}
      {tab === "themes" && theme.data && theme.data.length > 0 && (
        <AtlasMeaningReviewPanel
          themes={theme.data}
          selectedId={reviewThemeId}
          onSelectId={setReviewThemeId}
          onError={F}
        />
      )}
      {tab === "feedback" && <AtlasFeedbackQueue onError={F} />}
      {tab === "watchlist" && (
        <AtlasWatchlistEvaluator
          displayRows={displayRows}
          edited={edited}
          evalSignalId={evalSignalId}
          onSelectSignalId={setEvalSignalId}
          linkedObservationId={linkedObservationId}
          selectedProposalId={selectedProposalId}
          onSelectProposalId={setSelectedProposalId}
          onClearEdited={(targetId) =>
            E((old) => {
              const next = { ...old };
              delete next[targetId];
              return next;
            })
          }
          onWatchlistRefresh={setWatchlistOverride}
          onError={F}
        />
      )}
      {err && (
        <p className="error" role="alert">
          {err}
        </p>
      )}
      {tab !== "feedback" && rows.error && (
        <div className="error request-error" role="alert">
          <span>Atlas records unavailable: {rows.error}</span>
          <button type="button" onClick={rows.retry}>
            Retry Atlas records
          </button>
        </div>
      )}
      {tab === "themes" && theme.error && (
        <div className="error request-error" role="alert">
          <span>Theme list unavailable: {theme.error}</span>
          <button type="button" onClick={theme.retry}>
            Retry theme list
          </button>
        </div>
      )}
      {tab !== "feedback" && (
        <AtlasRecordGrid
          tab={tab}
          themes={theme.data}
          rows={displayRows}
          edited={edited}
          onOpenTheme={(themeId) => {
            O(themeId);
            setReviewThemeId(themeId);
          }}
          onWatchlistStatusChange={(signalId, status) =>
            E((old) => ({ ...old, [signalId]: status }))
          }
          onError={F}
        />
      )}
      {open && <AtlasDetailDrawer id={open} close={() => O("")} />}
    </>
  );
}
