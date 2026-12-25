"use client";
import { colors, limits, request, words } from "../../lib/api";
import { AtlasFields } from "./AtlasFeedbackQueue";
import {
  CANONICAL_WATCHLIST_STATUSES,
  isCanonicalWatchlistStatus,
  type AtlasView,
  type Row,
  type Theme,
} from "./atlasHelpers";

export function AtlasRecordGrid({
  tab,
  themes,
  rows,
  edited,
  onOpenTheme,
  onWatchlistStatusChange,
  onError,
}: {
  tab: Exclude<AtlasView, "feedback">;
  themes: Theme[] | undefined;
  rows: Row[] | undefined;
  edited: Record<string, string>;
  onOpenTheme: (themeId: string) => void;
  onWatchlistStatusChange: (signalId: string, status: string) => void;
  onError: (msg: string) => void;
}) {
  const isEmpty = (tab === "themes" ? themes : rows)?.length === 0;

  return (
    <>
      <div className="grid">
        {tab === "themes"
          ? themes?.map((t) => (
              <button
                className="card click"
                key={t.id}
                onClick={() => onOpenTheme(t.id)}
              >
                <span
                  className="eyebrow"
                  style={{ color: colors[limits.indexOf(t.fundamental_limit)] }}
                >
                  {words(t.fundamental_limit || "")}
                </span>
                <h2>{t.title}</h2>
                <AtlasFields
                  items={[
                    ["Academia", t.academia_signal],
                    ["Industrial lab", t.industrial_lab_signal],
                    ["Production", t.industry_signal],
                    ["Gap diagnosis", t.gap_diagnosis],
                  ]}
                />
                <small>{t.repo_id}</small>
              </button>
            ))
          : rows?.map((r) => (
              <section className="card" key={r.id}>
                <div className="eyebrow">{r.lens || r.id}</div>
                <h2>{r.title || r.kpi || r.claim_text}</h2>
                {tab === "papers" ? (
                  <>
                    <p>{r.quantitative_finding}</p>
                    <a
                      className="tag"
                      title={r.source_sha256}
                      href={r.source_url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      Fingerprint · {r.source_sha256?.slice(0, 16)} ↗
                    </a>
                  </>
                ) : tab === "claims" ? (
                  <AtlasFields
                    items={[
                      ["Steelman", r.supporting_evidence],
                      ["Red team", r.counter_evidence],
                      ["2027 flip condition", r.flip_condition],
                    ]}
                  />
                ) : (
                  <>
                    <AtlasFields
                      items={[
                        ["Baseline", r.baseline_dec_2026],
                        ["Bull confirmation", r.bull_confirmation_2027],
                        ["Bear disproof", r.bear_disproof_2027],
                        ["Cadence", r.cadence],
                      ]}
                    />
                    <select
                      aria-label={"Status " + r.id}
                      value={edited[r.id] || r.status}
                      onChange={async (e) => {
                        const status = e.target.value;
                        try {
                          await request("/atlas/watchlist/" + r.id, "PATCH", {
                            status,
                          });
                          onWatchlistStatusChange(r.id, status);
                          onError("");
                        } catch (e) {
                          onError(String(e));
                        }
                      }}
                    >
                      {!isCanonicalWatchlistStatus(r.status) && (
                        <option value={r.status} disabled>
                          {words(r.status)} · legacy state
                        </option>
                      )}
                      {CANONICAL_WATCHLIST_STATUSES.map((v) => (
                        <option key={v} value={v}>
                          {words(v)}
                        </option>
                      ))}
                    </select>
                  </>
                )}
              </section>
            ))}
      </div>
      {isEmpty && <p className="empty">No matching records.</p>}
    </>
  );
}
